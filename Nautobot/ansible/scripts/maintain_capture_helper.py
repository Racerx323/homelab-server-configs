"""Attended, service-account-only maintenance of the recurring capture adapter."""
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import socket
import stat
import sys
import tempfile
import time
import types

BASE = Path('/var/lib/nautobot/protection')
KEY = 'scripts/recurring_node.py'
BOOT = Path('/proc/sys/kernel/random/boot_id')


def check(value, reason):
    if not value:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def emit(stage, **fields):
    print(json.dumps(dict(stage=stage, time=time.time(), **fields)), flush=True)


def install(path, original, candidate, verify):
    """Keep both exact inputs until postconditions pass. Never overwrite drift."""
    check(original != candidate, 'already installed')
    installed = None
    def replace(expected, new):
        nonlocal installed
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temp = Path(stream.name)
            try:
                stream.write(new)
                stream.flush()
                os.fsync(stream.fileno())
                check(temp.read_bytes() == new, 'staging mismatch')
                check(not path.is_symlink() and path.stat().st_nlink == 1
                      and path.read_bytes() == expected, 'concurrent edit')
                identity = temp.stat().st_ino
                os.replace(temp, path)
                installed = identity
                fd = os.open(path.parent, os.O_DIRECTORY)
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
            finally:
                temp.unlink(missing_ok=True)

    try:
        replace(original, candidate)
        verify(candidate)
    except BaseException as error:
        if installed is not None:
            check(path.lstat().st_ino == installed and path.read_bytes()==candidate,
                  'changed after replacement, manual reconciliation')
            replace(candidate, original)
            check(path.read_bytes() == original, 'rollback mismatch')
            emit('original_restored', cause=type(error).__name__)
            verify(original)
            emit('rollback_verified')
        raise


def observe(node):
    units = ['nautobot-'+role+'.service' for role in node.ROLES]
    timers = ['nautobot-'+name+'.timer' for name in
              ('protection','protection-freshness','protection-notification','release-check')]
    idle = ['nautobot-protection'+suffix for suffix in
            ('.service','-guard.service','-guard.timer','-recovery.service','-freshness.service','-notification.service')]
    props = 'Id,ActiveState,SubState,InvocationID,NRestarts,UnitFileState,NeedDaemonReload,NextElapseUSecRealtime'
    raw = node.system(['show', *units, *timers, *idle, '-p', props]).decode()
    rows = {}
    for group in raw.strip().split('\n\n'):
        row = dict(line.split('=',1) for line in group.splitlines())
        rows[row['Id']] = row
    for name in idle:
        check(rows[name]['ActiveState'] == 'inactive', name+' busy')
    for name in units+timers:
        row = rows[name]
        check(row['ActiveState'] == 'active' and row['NeedDaemonReload'] == 'no'
              and row['InvocationID'], name+' drift')
        if name in timers:
            check(row['UnitFileState'] == 'enabled' and row['SubState'] == 'waiting', name+' timer')
        else:
            check(row['NRestarts'] == '0' and row['SubState'] == 'running', name+' health')
    return {name:rows[name]['InvocationID'] for name in units+timers}


def main(plan, mode):
    check(mode in ('check','install','readback'), 'mode')
    check(os.getuid()==999 and os.getgid()==985 and socket.gethostname()=='j2-svpi4mf'
          and os.uname().machine=='aarch64', 'target')
    boot = BOOT.read_text().strip()
    runtime = BASE/'runtime'
    path = runtime/KEY
    candidate = plan['candidate'].encode()
    check(digest(candidate) == plan['candidate_sha256'], 'candidate drift')
    reader = types.ModuleType('reader')
    exec(compile(plan['reader'],'inspect-recurring-cycle.py','exec'),reader.__dict__)
    with ExitStack() as stack:
        for directory in (BASE, runtime, path.parent, BASE/'state'):
            info = directory.lstat()
            check(stat.S_ISDIR(info.st_mode) and directory.resolve()==directory
                  and info.st_uid==999 and info.st_gid==985 and stat.S_IMODE(info.st_mode)==0o700,
                  'directory '+directory.name)
        for name in ('run.lock','recovery.lock','state.lock'):
            file = BASE/'state'/name
            reader.read(file)
            stream = stack.enter_context(file.open('r+b'))
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        expected = plan['runtime']
        current = dict(expected)
        if mode == 'readback':
            current[KEY] = digest(candidate)
        _, caches = reader.runtime_hashes(runtime, current)
        check(not any('recurring_node.' in k for k in caches), 'adapter bytecode')
        original = reader.read(path)
        check(path.stat().st_gid==985 and digest(original)==current[KEY], 'original')
        state = reader.read(BASE/'state/state.json')
        row = json.loads(state)
        check(row['phase']=='complete' and row['exit_status']==0
              and row['configuration_sha256']==expected['supervisor.json'], 'cycle unresolved')
        sys.path.insert(0,str(path.parent))
        def load(raw):
            module = types.ModuleType('adapter')
            module.__file__ = str(path)
            exec(compile(raw,str(path),'exec'), module.__dict__)
            module.binding(runtime/'binding.json')
            return module
        node = load(candidate)
        initial = observe(node)
        node.health()
        check(node.bounded(['/usr/bin/cat'], data=b'local probe') == b'local probe', 'stdin')
        emit('baseline', boot=boot, invocations=initial, runtime_files=len(current),
             current=digest(original), candidate=digest(candidate), state=digest(state))

        def verify(raw):
            disk = reader.read(path)
            check(disk==raw and path.stat().st_gid==985, 'installed bytes')
            check(BOOT.read_text().strip()==boot, 'boot drift')
            files = dict(expected)
            files[KEY] = digest(raw)
            _, extra = reader.runtime_hashes(runtime, files)
            check(extra==caches and reader.read(BASE/'state/state.json')==state, 'state drift')
            active = load(disk)
            active.health()
            check(observe(active)==initial, 'invocation drift')

        if mode=='install':
            check(time.time()<plan['expires'] and plan['baseline']==initial, 'expired or changed')
            check(BOOT.read_text().strip()==boot, 'boot changed')
            install(path,original,candidate,verify)
        elif mode=='readback':
            check(initial==plan["baseline"], 'continuity')
            verify(candidate)
        emit(mode+'_passed', boot=boot, helper=digest(reader.read(path)), invocations=initial)


if __name__=='__main__':
    try:
        main(globals()["PLAN"],sys.argv[1])
    except Exception as error:
        import traceback
        details = getattr(error,'detail',{})
        emit('failed', failure=type(error).__name__, native=details,
             reason=str(error)[:180] if isinstance(error,(ValueError,OSError)) else 'check receipt',
             frames=[(x.name,x.lineno) for x in traceback.extract_tb(error.__traceback__)[-6:]])
        raise SystemExit(1)
