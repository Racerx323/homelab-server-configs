"""Opt-in workstation qualification of writer shutdown with a private Quadlet."""
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'ansible/scripts'))
from release_transaction import ReleaseBackup


def system(args, timeout=30):
    return subprocess.check_output(['systemctl', '--user', *args], timeout=timeout)


def pod(args, timeout=30):
    return subprocess.check_output(['podman', *args], timeout=timeout)


def main(image, adverse):
    import re
    if os.getuid() in (0, 999) or not re.fullmatch('[0-9a-f]{64}', image):
        raise ValueError('local rootless test and immutable image required')
    role = 'test-'+secrets.token_hex(10)
    name = 'nautobot-'+role
    unit = name+'.service'
    source = Path.home()/'.config/containers/systemd'
    source.mkdir(parents=True, exist_ok=True)
    path = source/(name+'.container')
    mask = Path.home()/'.config/systemd/user'/unit
    if os.path.lexists(mask) or pod(['ps','-aq','--filter','name=^'+name+'$']).strip():
        raise ValueError('test collision')
    command = ('Exec=sleep 600' if adverse else
               'PodmanArgs=--entrypoint=python3\nExec=-m celery -b memory:// beat --loglevel=INFO --pidfile=/tmp/beat.pid --schedule=/tmp/beat.db')
    with path.open('x') as out:
        out.write(f"""[Container]
ContainerName={name}
Image={image}
Pull=never
Network=none
{command}
[Service]
TimeoutStopSec=90
Restart=on-failure
""")
    try:
        system(['daemon-reload'])
        system(['start',unit])
        def ready():
            if adverse:
                return
            deadline = time.monotonic()+45
            while time.monotonic() < deadline:
                if subprocess.run(['podman','exec',name,'test','-s','/tmp/beat.pid'],
                                  timeout=6, capture_output=True).returncode == 0:
                    return
                time.sleep(1)
            raise RuntimeError('Celery Beat did not start')
        ready()

        def stop_command():
            return system(['show',unit,'-p','ExecStop','--value']).strip()
        loaded = stop_command()
        if b'podman' not in loaded:
            raise RuntimeError('missing Quadlet stop')
        system(['mask',unit])
        print('active mask removes ExecStop:', not stop_command(), flush=True)
        system(['unmask',unit])
        if not stop_command():
            raise RuntimeError('stop command did not return')

        with tempfile.TemporaryDirectory() as tmp:
            class Local(ReleaseBackup):
                roles = (role,)
                unit_directory = mask.parent
                def writer_state(self, role):
                    row, ids = super().writer_state(role)
                    print({k:v for k,v in row.items() if k not in ('ExecStop','InvocationID')}, len(ids), flush=True)
                    return row, ids

                def __init__(self):
                    self.root = Path(tmp)
                    self.node = type('Node', (), dict(system=staticmethod(system), pod=staticmethod(pod),
                        stopped=lambda _: self.check_stopped(role),
                        load=lambda _, path: dict(boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip())))()
            service = Local()
            service.block_writes()
            if adverse:
                try:
                    service.drain_and_stop()
                except ValueError as error:
                    if 'writer stop unconfirmed' not in str(error):
                        raise
                else:
                    raise RuntimeError('expected failed stop')
                if mask.exists() or not service.partially_drained:
                    raise RuntimeError('advanced past failed stop')
                service.verify_partial()
            else:
                service.drain_and_stop()
                service.assert_fenced()
                result = subprocess.run(['systemctl','--user','start',unit], capture_output=True, timeout=20)
                if not result.returncode or b'masked' not in result.stderr:
                    raise RuntimeError('startup block failed')
            service.open_writes('predecessor')
            system(['is-active',unit])
            ready()
            if pod(['inspect','--format','{{.Image}}',name]).decode().strip().removeprefix('sha256:') != image:
                raise RuntimeError('wrong predecessor')
            print('failed stop and recovery passed' if adverse else 'native stop, absence, blocked start and recovery passed')
    finally:
        if mask.is_symlink() and os.readlink(mask) == '/dev/null':
            system(['unmask',unit])
        if system(['show',unit,'-p','LoadState','--value']).strip() != b'not-found':
            system(['stop',unit], timeout=110)
            if system(['show',unit,'-p','ActiveState','--value']).strip() == b'failed':
                system(['reset-failed',unit])
        path.unlink()
        system(['daemon-reload'])
        if pod(['ps','-aq','--filter','name=^'+name+'$']).strip() or os.path.lexists(mask):
            raise RuntimeError('test residue')


if __name__ == '__main__':
    scheduler, sleeper = sys.argv[1:]
    main(scheduler, False)
    main(sleeper, True)
