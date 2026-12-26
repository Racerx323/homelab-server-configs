"""Host-side Webmin TLS generation switch and systemd admission. No service control."""
import argparse
import hashlib
import importlib.util
import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import ssl
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('editor', HERE / 'configure-miniserv.py')
editor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(editor)
CONFIG = Path('/etc/webmin/miniserv.conf')
STORE = CONFIG.parent / 'fleet-tls'
PROFILE = CONFIG.parent / 'fleet-https.json'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(pem):
    return digest(ssl.PEM_cert_to_DER_cert(pem.decode()))


def command(*argv):
    return subprocess.check_output(argv, timeout=8, stderr=subprocess.DEVNULL, text=True).strip()


def profile():
    settings = json.loads(editor.read_configuration(PROFILE)[1])
    require(settings['host'] == socket.gethostname().lower(), 'host mismatch')
    policy = settings['policy']
    require(policy['ssl'] == policy['redirect_ssl'] == policy['ipv6'] == '1'
            and policy['listen'] == policy['deny'] == '' and policy['allow']
            and policy['port'] == policy['redirect_port'] == '10000'
            and policy['bind'] != '0.0.0.0' and policy['sockets'] != ':::10000', 'invalid policy')
    require(set(policy) == {'ssl', 'redirect_ssl', 'ipv6', 'bind', 'sockets', 'port', 'redirect_port',
                            'redirect_host', 'listen', 'allow', 'deny'}, 'unreviewed managed keys')
    networks = [ipaddress.ip_network(n) for n in policy['allow'].split()]
    address, port = policy['sockets'].rsplit(':', 1)
    require(networks == [ipaddress.ip_network('10.1.0.0/22'), ipaddress.ip_network('fd36:5aa8:6971:1::/64')]
            and ipaddress.ip_address(policy['bind']) in networks[0]
            and ipaddress.ip_address(address) in networks[1] and port == '10000', 'unsafe LAN policy')
    return policy


def paths(identity):
    require(re.fullmatch('[a-f0-9]{64}', identity), 'invalid certificate identity')
    base = STORE / identity
    return dict(keyfile=str(base / 'key.pem'), certfile=str(base / 'leaf.pem'),
                extracas=str(base / 'issuers.pem') if (base / 'issuers.pem').exists() else '')


def validate(raw, policy, identity):
    files = paths(identity)
    for directory in (STORE, STORE / identity):
        info = directory.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and stat.S_IMODE(info.st_mode) == 0o700,
                'unprotected TLS directory')
    for name in files.values():
        if name:
            info, data = editor.read_configuration(Path(name))
            require(stat.S_IMODE(info.st_mode) == 0o600, 'unsafe TLS file')
    require(fingerprint(Path(files['certfile']).read_bytes()) == identity, 'wrong leaf')
    editor.check_https(raw, policy)
    chain = ['-untrusted', files['extracas']] if files['extracas'] else []
    command('openssl', 'verify', '-purpose', 'sslserver', '-verify_hostname',
            policy['redirect_host'], *chain, files['certfile'])


def check():
    policy = profile()
    _, raw = editor.read_configuration(CONFIG)
    rows = dict(line.split('=', 1) for line in raw.decode().splitlines() if '=' in line)
    identity = Path(rows['certfile']).parent.name
    require(not any(rows.get(key) not in (None, '', '0') for key in ('trust_real_ip', 'trusted_proxies')),
            'unapproved proxy override')
    editor.verify(CONFIG, policy | paths(identity))
    validate(raw, policy, identity)
    return identity


def running():
    identity = check()
    policy = profile()
    addresses = [policy['bind'], policy['sockets'].rsplit(':', 1)[0]]
    endpoints = sorted([addresses[0] + ':10000', '[' + addresses[1] + ']:10000'])
    for _ in range(40):
        tcp = sorted(row.split()[3] for row in command('ss', '-Hlnt', 'sport = :10000').splitlines())
        require(not command('ss', '-Hlnu', 'sport = :10000'), 'unexpected UDP discovery')
        require(set(tcp) <= set(endpoints), 'unexpected listener')
        if tcp == endpoints:
            break
        time.sleep(.25)
    require(tcp == endpoints, 'incomplete listener set')
    ctx = ssl.create_default_context()
    for addr in addresses:
        with socket.create_connection((addr, 10000), timeout=4) as raw:
            with ctx.wrap_socket(raw, server_hostname=policy['redirect_host']) as conn:
                require(digest(conn.getpeercert(True)) == identity, 'served identity differs')


def save(path, data):
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def legacy_material(raw, previous):
    """Use only the previous local MiniServ files, never a replacement supplied over SSH."""
    files = dict(keyfile='/etc/webmin/miniserv.pem', certfile='/etc/webmin/miniserv.cert',
                 extracas='/etc/webmin/miniserv.ca')
    rows = raw.decode().splitlines()
    for k, v in dict(files, ssl='1').items():
        require([r for r in rows if r.startswith(k + '=')] == [k + '=' + v], 'legacy profile drift')
    key, leaf, issuers = [editor.read_configuration(Path(path)) for path in files.values()]
    require(stat.S_IMODE(key[0].st_mode) == 0o600 and fingerprint(leaf[1]) == previous,
            'legacy credential drift')
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(files['certfile'], files['keyfile'], password=b'')
    return dict(key=key[1], leaf=leaf[1], issuers=issuers[1])


def switch(operation, identity, baseline, payload=None, previous=None):
    policy = profile()
    require(not command('ss', '-Hlnut', 'sport = :10000'), 'stop Webmin first')
    if Path('/run/systemd/system').is_dir():
        require(command('systemctl', 'show', 'webmin.service', '-p', 'ActiveState', '--value') == 'inactive',
                'inactive service required')
    info, raw = editor.read_configuration(CONFIG)
    require(info.st_uid == 0 and stat.S_IMODE(info.st_mode) == 0o600, 'unsafe config')
    files = paths(identity)
    folder = STORE / identity
    backup = folder / 'before.conf'
    if operation in ('restore', 'restore-held', 'restore-legacy'):
        require(digest(editor.read_configuration(backup)[1]) == baseline, 'backup mismatch')
        original = backup.read_text().splitlines()
        prior = dict(l.split('=', 1) for l in original if '=' in l)
        if operation in ('restore-held', 'restore-legacy'):
            require(not prior.get('certfile', '').startswith(str(STORE) + '/'), 'use managed recovery')
            require(command('systemctl', 'show', 'webmin.service', '-p', 'ActiveState', '--value') == 'inactive'
                    and '/etc/systemd/system/webmin.service.d/40-fleet-https.conf' in
                    command('systemctl', 'show', 'webmin.service', '-p', 'DropInPaths', '--value').split(),
                    'guarded stop required')
            if operation == 'restore-legacy':
                require(socket.gethostname().lower() in ('j1-svpihole00', 'j1-svpihole0', 'j1-svmf')
                        and previous != identity and not payload, 'invalid legacy recovery')
                paths(previous)
                recovery = legacy_material(backup.read_bytes(), previous)
                require(not os.path.lexists(STORE / previous), 'reconcile prior generation')
            editor.configure(CONFIG, policy | files, backup, expected=raw)
            require(digest(editor.read_configuration(CONFIG)[1]) == baseline and
                    not command('ss', '-Hlnut', 'sport = :10000'), 'hold verification failed')
            if operation == 'restore-legacy':
                require(switch('install', previous, baseline, recovery) == 'installed', 'legacy recovery')
                return 'restored'
            return 'restored-held'
        require(prior.get('ssl') == '1', 'no automatic HTTP downgrade')
        previous = Path(prior['certfile']).parent.name
        editor.verify(backup, policy | paths(previous))
        validate(backup.read_bytes(), policy, previous)
        editor.configure(CONFIG, policy | files, backup, expected=raw)
        require(check() == previous, 'restore verification')
        return 'restored'
    require(not any(l.startswith(('trust_real_ip=', 'trusted_proxies=')) and l.partition('=')[2] not in ('', '0')
                    for l in raw.decode().splitlines()), 'unapproved proxy override')
    require(operation == 'install' and digest(raw) == baseline, 'baseline drift')
    require(fingerprint(payload['leaf']) == identity, 'unapproved leaf')
    if folder.exists():
        require(check() == identity, 'inactive or incomplete generation, reconcile')
        return 'unchanged'
    STORE.mkdir(mode=0o700, exist_ok=True)
    parent = STORE.lstat()
    require(stat.S_ISDIR(parent.st_mode) and parent.st_uid == 0 and stat.S_IMODE(parent.st_mode) == 0o700,
            'unsafe store')
    folder.mkdir(mode=0o700)
    save(backup, raw)
    os.chown(backup, 0, info.st_gid)
    require(digest(backup.read_bytes()) == baseline, 'backup readback')
    for n in ('key', 'leaf', 'issuers'):
        if payload[n]:
            save(folder / (n + '.pem'), payload[n])
    managed = policy | paths(identity)
    candidate = editor.render(raw, managed)
    validate(candidate, policy, identity)
    for directory in (folder, STORE):
        fd = os.open(directory, os.O_DIRECTORY | os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    require(not command('ss', '-Hlnut', 'sport = :10000'), 'service state changed')
    require(CONFIG.read_bytes() == raw, 'concurrent change')
    editor.configure(CONFIG, managed, expected=raw)
    require(check() == identity, 'publication readback')
    return 'installed'


if __name__ == '__main__':
    import base64
    import fcntl
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['inspect', 'check', 'running', 'install', 'restore', 'restore-held', 'restore-legacy'])
    args = parser.parse_args()
    if args.operation == 'inspect':
        require(command('systemctl', 'show', 'webmin.service', '-p', 'ActiveState', '--value') == 'inactive'
                and '/etc/systemd/system/webmin.service.d/40-fleet-https.conf' in
                command('systemctl', 'show', 'webmin.service', '-p', 'DropInPaths', '--value').split()
                and not command('ss', '-Hlnut', 'sport = :10000'), 'guarded stop required')
        print(json.dumps(dict(host=socket.gethostname().lower(), policy=profile(),
                              boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                              baseline=digest(editor.read_configuration(CONFIG)[1]))))
    elif args.operation in ('check', 'running'):
        check() if args.operation == 'check' else running()
    else:
        lock = os.open(CONFIG.parent, os.O_DIRECTORY | os.O_RDONLY)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        request = json.loads(sys.stdin.buffer.read(524288))
        require(request['boot'] == Path('/proc/sys/kernel/random/boot_id').read_text().strip(), 'boot drift')
        require(request['host'] == socket.gethostname().lower(), 'host drift')
        payload = {k: base64.b64decode(v, validate=True) for k, v in request.get('material', {}).items()}
        print(switch(args.operation, request['identity'], request['baseline'], payload, request.get('previous')))
