"""W-030 attended staging only. The owner checks the sealed package before use."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time

HOSTS = {'a': '10.1.0.53', 'b': '10.1.0.54', 'backend': 'svmf.local.theama.co'}
MODULE = Path(__file__).with_name('weekly_credential.py')
spec = importlib.util.spec_from_file_location('credentials', MODULE)
credentials = importlib.util.module_from_spec(spec)
spec.loader.exec_module(credentials)

# Only source, role and admitted boot identity go on the command line.
REMOTE = """
import sys
role, boot = sys.argv[1:]
def continuity():
    _require(open('/proc/sys/kernel/random/boot_id').read().strip() == boot)
continuity()
if role == 'backend':
    reply = receive_backend(sys.stdin.buffer)
else:
    reply = stage_proxy(role, sys.stdin.buffer.read(255))
continuity()
sys.stdout.buffer.write(reply)
"""


def require(condition):
    if not condition:
        raise RuntimeError('W-030 provisioning hold')


def remote(role, boot, data):
    require(re.fullmatch('[0-9a-f-]{36}', boot))
    command = shlex.join(['sudo', '-n', '/usr/bin/python3', '-IB', '-c',
                          MODULE.read_text() + REMOTE, role, boot])
    result = subprocess.run(['/usr/bin/ssh', '-T', '-oBatchMode=yes', '-oStrictHostKeyChecking=yes',
                             '-oUpdateHostKeys=no', '-oForwardAgent=no', '-oClearAllForwardings=yes',
                             '-oControlMaster=no', '-oControlPath=none', '-oConnectTimeout=7',
                             'pi@'+HOSTS[role], 'cd / && '+command],
                            input=data, capture_output=True, timeout=55)
    require(result.returncode == 0 and not result.stderr)
    return result.stdout


def verify_package(binding):
    root = MODULE.parent.parent
    manifest = root/'manifest.json'
    require(not manifest.is_symlink() and manifest.is_file())
    encoded = manifest.read_bytes()
    require(hashlib.sha256(encoded).hexdigest() == binding)
    expected = json.loads(encoded)
    seen = set()
    for file in root.rglob('*'):
        require(not file.is_symlink() and file.stat().st_uid == os.getuid())
        if file.is_dir():
            require(file.stat().st_mode & 0o777 == 0o700)
            continue
        if file == manifest:
            continue
        name = file.relative_to(root).as_posix()
        require(file.is_file() and file.stat().st_nlink == 1)
        require([file.stat().st_mode & 0o777, hashlib.sha256(file.read_bytes()).hexdigest()] == expected[name])
        seen.add(name)
    require(seen == set(expected))


def stage(directory, mailbox, binding):
    verify_package(binding)
    require(directory.is_absolute() and directory.resolve() == directory)
    info = directory.stat()
    require(info.st_uid == os.getuid() and info.st_mode & 0o777 == 0o700)
    admission = json.loads((directory/'admission.json').read_bytes())
    require(admission['approval'] == 'W-030-r3' and admission['package'] == binding)
    require(admission['controller_boot'] == Path('/proc/sys/kernel/random/boot_id').read_text().strip())
    boots = admission['boots']
    require(set(boots) == set(HOSTS) and len(set(boots.values())) == 3)
    require(all(re.fullmatch('[0-9a-f-]{36}', boot) for boot in boots.values()))
    require(hashlib.sha256(mailbox).hexdigest() == (MODULE.parent/'recipient.sha256').read_text().strip())
    started = admission['started_monotonic']
    require(0 <= time.monotonic() - started < 25*60 - 165)
    with (directory/'provision.attempt').open('x') as marker:
        marker.write(binding+'\n')
        marker.flush()
        os.fsync(marker.fileno())

    def dispatch(role, data):
        require(0 <= time.monotonic() - started < 25*60 - 55)
        reply = remote(role, boots[role], data)
        return reply

    credentials.provision(mailbox, dispatch, lambda data: dispatch('backend', data))


if __name__ == '__main__':
    os.umask(0o077)
    try:
        require(len(sys.argv) == 3 and not sys.stdin.isatty())
        require(re.fullmatch('[a-f0-9]{64}', sys.argv[2]))
        stage(Path(sys.argv[1]), sys.stdin.buffer.read(255), sys.argv[2])
    except Exception:
        sys.exit('Hold. Reconcile each host before any further staging.')
    print('W-030 staged. Verify access before activation.')
