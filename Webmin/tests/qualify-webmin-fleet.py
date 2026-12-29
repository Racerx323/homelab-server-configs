"""Exercise maintenance entrypoints only on a disposable, networkless lab."""
import base64
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import socket
import ssl
import sys
import subprocess

if (sys.argv[1:] == ['access'] and __debug__ and Path('/run/.containerenv').is_file()
        and os.environ.get('W015_STAGE') == 'yes'
        and {p.name for p in Path('/sys/class/net').iterdir()} == {'lo', 'lab0'}):
    policy = json.loads(Path('/etc/webmin/fleet-https.json').read_bytes())['policy']
    name = policy['redirect_host']
    for dest, allowed, denied in [
            (policy['bind'], '10.1.3.82', '10.1.4.1'),
            (policy['sockets'].rsplit(':', 1)[0], 'fd36:5aa8:6971:1::82', 'fd36:5aa8:6971:2::82')]:
        for source, expected in [(allowed, b'200'), (denied, b'403')]:
            subprocess.run(['ip', 'addr', 'replace', source, 'dev', 'lab0',
                            *(['nodad'] if ':' in source else [])], check=True, timeout=5)
            with socket.create_connection((dest, 10000), 6, (source, 0)) as raw:
                with ssl.create_default_context().wrap_socket(raw, server_hostname=name) as conn:
                    if source == allowed:
                        conn.sendall(f'GET / HTTP/1.0\r\nHost: {name}:10000\r\n\r\n'.encode())
                    status = conn.makefile('rb').readline(256).split()[1]
                    assert status == expected, (source, status, expected)
    raise SystemExit(0)

if not (__name__ == '__main__' and __debug__ and Path('/run/.containerenv').is_file()
        and os.environ.get('W014_LAB') == 'yes' and os.getuid() == 0
        and {p.name for p in Path('/sys/class/net').iterdir()} == {'lo'}):
    raise SystemExit('isolated Podman lab required')

os.umask(0o077)
lab = runpy.run_path(str(Path(__file__).with_name('qualify-pihole-https.py')))
run, root, mini = lab['run'], lab['ROOT'], lab['MINI']
host = socket.gethostname()
policy = json.loads((root / 'configs/profiles' / (host + '-lan-https.json')).read_bytes())
package = Path('/webmin.deb')
assert hashlib.sha256(package.read_bytes()).hexdigest() == json.loads(
    (root / 'configs/installation-assets.json').read_bytes())['sha256']
run('dpkg-deb', '-x', package, '/')
lab['setup_webmin']()
lab['configure_trust']()
run('ip', 'link', 'add', 'lab0', 'type', 'dummy')
run('ip', 'link', 'set', 'lab0', 'up')
v4, v6 = policy['bind'], policy['sockets'].rsplit(':', 1)[0]
run('ip', 'addr', 'add', v4, 'dev', 'lab0')
run('ip', 'addr', 'add', v6, 'dev', 'lab0', 'nodad')
target = Path('/usr/local/libexec/fleet')
target.mkdir(parents=True, exist_ok=True)
for name in ('configure-miniserv.py', 'webmin_tls.py'):
    shutil.copyfile(root / 'scripts' / name, target / name)
mini.with_name('fleet-https.json').write_text(json.dumps(dict(host=host, policy=policy)))
mini.chmod(0o600)
if host.startswith('j2-svntp'):
    run('python3', '-IB', target / 'configure-miniserv.py', '--config', mini, '--policy-json',
        json.dumps(policy | {'ssl': '0', 'redirect_ssl': '0'}))
protected = [mini.parent / n for n in ('miniserv.users', 'package-updates/config', 'config')]
original = [p.read_bytes() for p in protected]
boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()


def call(action, req=None, reject=None):
    proc = subprocess.run(['python3', '-IB', target / 'webmin_tls.py', action],
                          input=json.dumps(req).encode(), capture_output=True, timeout=35)
    if reject:
        assert proc.returncode and reject in proc.stderr, (action, proc.returncode, proc.stderr[-240:])
    else:
        assert proc.returncode == 0, (action, proc.stderr[-360:])
    return proc.stdout.strip()


def request(cert):
    pem = Path(cert).read_bytes()
    values = dict(key=Path('/tmp/test-key').read_bytes(), leaf=pem, issuers=b'')
    return dict(host=host, boot=boot, identity=hashlib.sha256(ssl_der(pem)).hexdigest(),
                baseline=hashlib.sha256(mini.read_bytes()).hexdigest(),
                material={k: base64.b64encode(v).decode() for k, v in values.items()})


def ssl_der(pem):
    import ssl
    return ssl.PEM_cert_to_DER_cert(pem.decode())


def serve():
    call('check')
    daemon = subprocess.Popen(['perl', '/usr/share/webmin/miniserv.pl', '--nofork', mini])
    try:
        call('running')
        assert daemon.poll() is None
    finally:
        daemon.terminate()
        daemon.wait(timeout=10)


if os.environ.get('W015_STAGE') == 'yes':
    shutil.copyfile('/wave.crt', '/usr/local/share/ca-certificates/wave.crt')
    run('update-ca-certificates')
    if host in ('j1-svpihole00', 'j1-svpihole0', 'j1-svmf'):
        for src, dst in [('/tmp/test-key', 'miniserv.pem'), ('/tmp/server.pem', 'miniserv.cert'),
                         ('/usr/local/share/ca-certificates/webmin-lab.crt', 'miniserv.ca')]:
            shutil.copyfile(src, mini.parent / dst)
            (mini.parent / dst).chmod(0o600)
        run('python3', '-IB', target / 'configure-miniserv.py', '--config', mini, '--policy-json',
            json.dumps(dict(keyfile='/etc/webmin/miniserv.pem', certfile='/etc/webmin/miniserv.cert',
                            extracas='/etc/webmin/miniserv.ca', ssl='1')))
    unit = Path('/etc/systemd/system/webmin.service')
    unit.write_text('[Service]\nType=simple\nRestart=on-failure\n'
                    'ExecStart=/usr/bin/perl /usr/share/webmin/miniserv.pl --nofork /etc/webmin/miniserv.conf\n')
    guard = Path('webmin.service.d/40-fleet-https.conf')
    (unit.parent / guard.parent).mkdir(exist_ok=True)
    shutil.copyfile(root / 'systemd' / guard, unit.parent / guard)
    run('systemctl', 'daemon-reload')
    raise SystemExit(0)

first = request('/tmp/server.pem')
call('install', first | dict(boot='old'), b'boot drift')
call('install', first | dict(baseline='wrong'), b'baseline drift')
call('install', first | dict(identity='0' * 64), b'unapproved leaf')
assert call('install', first) == b'installed'
serve()
assert call('install', request('/tmp/server.pem')) == b'unchanged'
run('ip', 'addr', 'del', v6, 'dev', 'lab0')
call('check', reject=b'Cannot assign requested address')
run('ip', 'addr', 'add', v6, 'dev', 'lab0', 'nodad')
# Normal renewal must use only the managed generation for recovery.
for legacy in ('miniserv.pem', 'miniserv.cert', 'miniserv.ca'):
    (mini.parent / legacy).unlink(missing_ok=True)
serve()
saved = mini.read_bytes()
key = mini.parent / 'fleet-tls' / first['identity'] / 'key.pem'
key.rename(key.with_suffix('.held'))
call('check', reject=b'FileNotFoundError')
key.with_suffix('.held').rename(key)
call('install', request('/tmp/expired.pem'), b'CalledProcessError')
assert mini.read_bytes() == saved
call('install', request('/tmp/expired.pem'), b'inactive or incomplete generation')
mini.write_bytes(saved + b'listen=10000\n')
call('check', reject=b'duplicate managed option')
mini.write_bytes(saved)
with socket.socket() as sock:
    sock.bind(('0.0.0.0', 10000))
    sock.listen()
    call('running', reject=b'unexpected listener')
run('openssl', 'x509', '-req', '-in', '/tmp/request.csr', '-CA',
    '/usr/local/share/ca-certificates/webmin-lab.crt', '-CAkey', '/tmp/issuer.key',
    '-extfile', '/tmp/leaf.ext', '-days', '2', '-out', '/tmp/renew.pem')
second = request('/tmp/renew.pem')
assert call('install', second) == b'installed'
serve()
changed = mini.read_bytes()
mini.write_bytes(changed + b'other=drift\n')
call('restore', second, b'unrelated Webmin drift')
mini.write_bytes(changed)
assert call('restore', second) == b'restored'
assert mini.read_bytes() == saved
serve()
assert original == [p.read_bytes() for p in protected]
print(host, 'install, guard, renewal, drift, recovery passed', flush=True)
