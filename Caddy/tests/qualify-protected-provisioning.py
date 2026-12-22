"""Offline role-bound W-030 handoff. All credentials expire with the containers."""
import base64
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT/'Caddy'/path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


credentials = load('credentials', 'scripts/weekly_credential.py')


def reject(function, *args):
    try:
        function(*args)
    except (PermissionError, FileExistsError):
        return
    raise AssertionError('unexpected credential acceptance')


def access(path, owner):
    import pwd
    for identity in ('pi', 'caddy', 'caddy-sync', 'nobody', '65532'):
        proc = subprocess.run(['setpriv', '--reuid='+identity, '--regid='+('65532' if identity == '65532' else str(pwd.getpwnam(identity).pw_gid)),
                               '--clear-groups' if identity == '65532' else '--init-groups',
                               '/usr/bin/test', '-r', str(path)])
        assert proc.returncode == (0 if owner == identity else 1)


def isolated(role):
    harness = load('fixture', 'tests/application-onboarding-regression.py')
    harness.release.require_container()
    for user in ('pi', 'caddy-sync'):
        if subprocess.run(['id', user], capture_output=True).returncode:
            subprocess.run(['useradd', '--system', '--user-group', user], check=True)
    if role == 'backend':
        parent = Path('/etc/apprise-sidecar')
        parent.mkdir(mode=0o700)
        data = sys.stdin.buffer.read(277)
        for invalid in (data[138:] + data[:138], data[:-1], data + b'x'):
            reject(credentials.receive_backend, io.BytesIO(invalid))
            assert not (parent/'auth').exists()
        result = credentials.receive_backend(io.BytesIO(data))
        reject(credentials.receive_backend, io.BytesIO(data))
        # The backend sees only the auth directory mounted below /run.
        # Preserve directory metadata without granting traversal of the host parent.
        mount = Path('/run/apprise-auth')
        (parent/'auth').rename(mount)
        assert mount.stat().st_gid == 65532 and mount.stat().st_mode & 0o777 == 0o710
        for offset, node in enumerate(('a', 'b')):
            file = mount/f'node-{node}.users'
            assert file.read_bytes() == data[offset*138:(offset+1)*138]
            access(file, '65532')
        config = b':18080 {\n basic_auth {\n import /run/apprise-auth/*.users\n }\n respond 204\n}\n'
        subprocess.run(['setpriv', '--reuid=65532', '--regid=65532', '--clear-groups',
                        'caddy', 'validate', '--adapter', 'caddyfile', '--config', '-'],
                       input=config, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=10, check=True)
        return result

    import crypt
    mailbox = sys.stdin.buffer.read(255)
    private = Path('/etc/caddy/private')
    private.parent.mkdir(exist_ok=True)
    harness.provision_imports(private, 'node-'+role, False)
    weekly = (private/'apprise-weekly.users').read_bytes()
    with harness.private_listener():
        reject(credentials.stage_proxy, 'b' if role == 'a' else 'a', mailbox)
        reject(credentials.stage_proxy, role, b'unsafe\n@example.invalid')
        data = credentials.stage_proxy(role, mailbox)
        reject(credentials.stage_proxy, role, mailbox)
        with open('/usr/bin/systemctl', 'w') as manager:
            manager.write('#!/bin/sh\necho 1\n')
        reject(credentials.require_private_admin)
        assert weekly == (private/'apprise-weekly.users').read_bytes()
        alerts = Path('/etc/caddy-alerts')
        assert (alerts/'certificate.to').read_bytes() == mailbox + b'\n'
        access(alerts/'certificate.to', 'pi')
        for path, owner, row in zip((alerts/'backend.header', private/'apprise-edge.header'),
                                    ('pi', 'caddy'), data.splitlines(), strict=True):
            access(path, owner)
            token = path.read_bytes().split(b'Basic ')[1].rstrip(b'"\n')
            user, secret = base64.b64decode(token, validate=True).split(b':')
            name, digest = row.split()
            assert name == user and crypt.crypt(secret.decode(), digest.decode()).encode() == digest
    return data


def staging_contract():
    """Intercept SSH at its process boundary. No connection or real credentials."""
    import hashlib
    import json
    import shlex
    import tempfile
    import time
    import uuid
    from unittest.mock import patch

    stage = load('stage', 'scripts/provision-alerts.py')
    calls = []
    mailbox = b'test@example.invalid'
    boots = {role: str(uuid.uuid4()) for role in stage.HOSTS}

    def ssh(argv, *, input, capture_output, timeout):
        assert argv[0] == '/usr/bin/ssh' and '-oStrictHostKeyChecking=yes' in argv
        assert capture_output and timeout == 55 and mailbox.decode() not in str(argv)
        parsed = shlex.split(argv[-1])
        assert parsed[:8] == ['cd', '/', '&&', 'sudo', '-n', '/usr/bin/python3', '-IB', '-c']
        source, role, boot = parsed[8:]
        assert source == stage.MODULE.read_text()+stage.REMOTE and boot == boots[role]
        compile(source, 'remote', 'exec')
        assert argv[-2] == 'pi@'+stage.HOSTS[role]
        calls.append(role)
        if role == 'backend':
            assert len(input) == 276 and input.startswith(b'worker-a ') and input[138:].startswith(b'worker-b ')
            reply = b'installed\n'
        else:
            assert input == mailbox
            reply = b''.join(f'{name}-{role} $2b$12$'.encode() + char*53 + b'\n'
                             for name, char in zip(('worker', 'edge'), (role.encode(), role.upper().encode())))
        return subprocess.CompletedProcess(argv, 0, reply, b'')

    with tempfile.TemporaryDirectory() as tmp, patch.object(subprocess, 'run', ssh):
        root = Path(tmp)
        package = root/'package'
        scripts = package/'scripts'
        scripts.mkdir(parents=True, mode=0o700)
        stage.MODULE = scripts/'weekly_credential.py'
        stage.MODULE.write_bytes((ROOT/'Caddy/scripts/weekly_credential.py').read_bytes())
        (scripts/'recipient.sha256').write_text(hashlib.sha256(mailbox).hexdigest())
        manifest = {str(f.relative_to(package)): [f.stat().st_mode & 0o777, hashlib.sha256(f.read_bytes()).hexdigest()]
                    for f in scripts.iterdir()}
        encoded = json.dumps(manifest).encode()
        (package/'manifest.json').write_bytes(encoded)
        binding = hashlib.sha256(encoded).hexdigest()
        (root/'admission.json').write_text(json.dumps(dict(boots=boots, approval='W-030-r3', package=binding,
            controller_boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
            started_monotonic=time.monotonic())))
        for address, pin in [(b'other@example.invalid', binding), (mailbox, '1'*64)]:
            try:
                stage.stage(root, address, pin)
            except RuntimeError:
                assert not calls and not (root/'provision.attempt').exists()
            else:
                raise AssertionError('wrong recipient or package admitted')
        stage.stage(root, mailbox, binding)
        reject(stage.stage, root, mailbox, binding)
        assert calls == ['b', 'a', 'backend']
        stage.MODULE.write_bytes(b'changed')
        try:
            stage.verify_package(binding)
        except RuntimeError:
            return
        raise AssertionError('package drift accepted')


def controller():
    staging_contract()
    def dispatch(role, data):
        hostname = {'a': 'j1-svpihole0', 'b': 'j1-svpihole00', 'backend': 'j1-svmf'}[role]
        result = subprocess.run(['podman', 'run', '--rm', '--pull=never', '--network=none',
                                 '--log-driver=none', '--hostname', hostname, '-i',
                                 '-v', str(ROOT/'Caddy')+':/repo/Caddy:ro',
                                 '-e', 'CADDY_VALIDATION_CONTAINER=1', '--entrypoint', '/usr/bin/python3',
                                 'localhost/caddy-auth-validation:latest', '-IB',
                                 '/repo/Caddy/tests/'+Path(__file__).name, role],
                                input=data, stdout=subprocess.PIPE, timeout=60, check=True)
        return result.stdout

    calls = []

    def lost_reply(role, mailbox):
        calls.append(role)
        raise TimeoutError

    try:
        credentials.provision(b'test@example.invalid', lost_reply, lambda data: None)
    except TimeoutError:
        assert calls == ['b']
    else:
        raise AssertionError('uncertain provisioning retried')
    credentials.provision(b'test@example.invalid', dispatch, lambda data: dispatch('backend', data))
    print('protected_provisioning=passed')


if __name__ == '__main__':
    assert __debug__
    if len(sys.argv) == 1:
        controller()
    else:
        assert not sys.stdout.isatty()
        sys.stdout.buffer.write(isolated(sys.argv[1]))
