#!/usr/bin/python3
"""Retire only the reviewed pilot SelfTest mail at Debian's conffile boundary."""

import hashlib
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import sys
import tempfile

HOOK = Path('/etc/smartmontools/run.d/10mail')
BACKUP = Path('/var/backups/smartd-pilot-10mail')
CONFIG = Path('/etc/smartd.conf')
RUNNER = Path('/usr/share/smartmontools/smartd-runner')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, label):
    if not condition:
        raise SystemExit('stop: ' + label)


def render(original, identity):
    require(re.fullmatch('[0-9a-f]{64}', identity), 'device binding')
    header = b'#!/bin/sh -e\n'
    require(original.startswith(header), 'mail frontend')
    guard = r'''
# Keep smartd monitoring and journaling. Missing identity must still notify.
if [ "${SMARTD_FAILTYPE-}" = SelfTest ] &&
   [ "${SMARTD_ADDRESS-}" = notify@mailrise.xyz ] &&
   [ "$(/bin/hostname -s)" = j2-svpi4mf ]; then
    case "${SMARTD_DEVICEINFO-}" in
        "WD_BLACK SN7100 1TB, S/N:"*", FW:"*)
            if fingerprint=$(printf '%s' "${SMARTD_DEVICEINFO%%, FW:*}" | /usr/bin/sha256sum) &&
               [ "${fingerprint%% *}" = "@IDENTITY@" ]; then
                exit 0
            fi
            ;;
    esac
fi
'''
    return header + guard.replace('@IDENTITY@', identity).encode() + original[len(header):]


def verify_route(script, serial):
    # No network or mail. Substitute only the final frontend with a marker.
    require(script.count(b'/usr/bin/mail -s') == 1, 'mail command')
    probe = script.replace(b'/usr/bin/mail -s', b'/usr/bin/echo -s')
    for kind, device, recipient, suppressed in [
        ('SelfTest', serial, 'notify@mailrise.xyz', True),
        ('SelfTest', serial + '0', 'notify@mailrise.xyz', False),
        ('SelfTest', '', 'notify@mailrise.xyz', False),
        ('SelfTest', serial, 'other@example.invalid', False),
        ('Health', serial, 'notify@mailrise.xyz', False),
        ('ErrorCount', serial, 'notify@mailrise.xyz', False),
        ('FailedReadSmartSelfTestLog', serial, 'notify@mailrise.xyz', False),
    ]:
        info = f'WD_BLACK SN7100 1TB, S/N:{device}, FW:example, 1.00 TB' if device else ''
        env = dict(SMARTD_DEVICEINFO=info, SMARTD_FAILTYPE=kind, SMARTD_ADDRESS=recipient,
                   SMARTD_SUBJECT='probe', SMARTD_FULLMESSAGE='probe')
        result = subprocess.run(['/bin/sh', '-e'], input=probe, env=env, capture_output=True, timeout=5)
        expected = b'' if suppressed else f'-s probe {recipient}\n'.encode()
        require(result.returncode == 0 and result.stdout == expected, 'route ' + kind)


def main(identity, expected_boot):
    os.umask(0o077)
    require(socket.gethostname().split('.')[0] == 'j2-svpi4mf' and os.geteuid() == 0, 'host')
    require(Path('/proc/sys/kernel/random/boot_id').read_text().strip() == expected_boot, 'boot')
    for path in (HOOK, RUNNER, CONFIG):
        meta = path.lstat()
        require(stat.S_ISREG(meta.st_mode) and meta.st_uid == meta.st_gid == 0 and meta.st_nlink == 1,
                'protected input')
    require(HOOK.stat().st_mode & 0o7777 == 0o755 and not os.listxattr(HOOK), 'hook metadata')
    require(HOOK.resolve() == HOOK and BACKUP.parent.resolve() == BACKUP.parent, 'paths')
    hook_meta = HOOK.lstat()
    original = HOOK.read_bytes()
    require(digest(original) == 'fb2a6a63dfb6a981191594cc5123348ca7a73dbcfb5284a87cff893d959e5631', '10mail drift')
    require(digest(CONFIG.read_bytes()) == '145745afb2dc6d73b1ca481719762b75d5e3c57ac0079e7ec9706ea88d6763fc', 'policy drift')
    require(digest(RUNNER.read_bytes()) == '9995f52047d024acd4d07c4815b3054438350cf5fed0b6dbe879ba12a8ac5ea2', 'runner drift')
    states = list(Path('/var/lib/smartmontools').glob('smartd.WD_BLACK_SN7100_1TB-*.nvme.state'))
    require(len(states) == 1 and states[0].is_file() and not states[0].is_symlink(), 'state')
    serial = states[0].name.split('-')[1].split('.')[0]
    require(serial.isdigit() and digest(('WD_BLACK SN7100 1TB, S/N:' + serial).encode()) == identity, 'identity')
    candidate = render(original, identity)
    subprocess.run(['/bin/sh', '-n'], input=candidate, check=True)
    verify_route(candidate, serial)
    subprocess.run(['systemctl', 'is-active', '--quiet', 'smartmontools'], check=True)
    print('identity, policy, syntax and seven routing checks passed', flush=True)
    if sys.argv[1] == 'check':
        return
    require(sys.argv[1] == 'apply', 'mode')
    if not BACKUP.exists():
        with BACKUP.open('xb') as backup:
            backup.write(original)
    saved = BACKUP.lstat()
    require(stat.S_ISREG(saved.st_mode) and saved.st_uid == saved.st_gid == 0 and
            saved.st_nlink == 1 and stat.S_IMODE(saved.st_mode) == 0o600, 'backup metadata')
    require(BACKUP.read_bytes() == original, 'backup')
    with tempfile.TemporaryDirectory(dir=HOOK.parent, prefix='.pilot-') as stage:
        path = Path(stage)/'10mail'
        path.write_bytes(candidate)
        path.chmod(0o755)
        require(HOOK.read_bytes() == original and HOOK.lstat().st_ino == hook_meta.st_ino, 'concurrent edit')
        os.replace(path, HOOK)
        try:
            require(HOOK.read_bytes() == candidate, 'readback')
            verify_route(HOOK.read_bytes(), serial)
            selected = subprocess.check_output(['run-parts', '--test', '--lsbsysinit', str(HOOK.parent)])
            require(str(HOOK).encode() in selected.splitlines(), 'hook selection')
        except BaseException:
            if HOOK.read_bytes() == candidate:
                path.write_bytes(original)
                path.chmod(0o755)
                os.replace(path, HOOK)
                require(HOOK.read_bytes() == original, 'restore')
            raise
    print('installed and verified', digest(candidate))


if __name__ == '__main__':
    main(*sys.argv[2:])
