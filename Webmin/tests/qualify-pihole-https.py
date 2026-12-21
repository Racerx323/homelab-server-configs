"""Disposable network-none Webmin lab only. Never use host keys or DNS."""
import hashlib
import json
import os
from pathlib import Path
import socket
import ssl
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
MINI = Path('/etc/webmin/miniserv.conf')


def run(*args):
    return subprocess.check_output(args, text=True, timeout=20,
                                   stderr=subprocess.PIPE if args[0] == 'openssl' else None).strip()


def sockets(kind):
    return sorted(row.split()[3] for row in run('ss', '-H', kind, 'sport = :10000').splitlines())


def exercise(host, suffix):
    name = host + '.local.theama.co'
    profile = ROOT / 'configs/profiles' / ('j1-sv' + host + '-lan-https.json')
    policy = json.loads(profile.read_bytes())
    assert policy['redirect_host'] == name
    v4, v6 = '10.1.0.' + suffix, 'fd36:5aa8:6971:1::' + suffix
    for address in (v4, v6):
        run('ip', 'addr', 'add', address, 'dev', 'lab0', *(['nodad'] if ':' in address else []))
    with open('/etc/hosts', 'a') as hosts:
        hosts.write(f'\n{v4} {name}\n{v6} {name}\n')
    protected = [Path('/etc/webmin') / name for name in ('config', 'miniserv.users', 'package-updates/config')]
    protected.extend([Path('/tmp/server.pem'), Path('/tmp/test-key')])
    snapshots = [p.read_bytes() for p in protected]
    baseline = MINI.read_bytes()
    metadata = MINI.stat()
    editor = ['python3', '-IB', ROOT / 'scripts/configure-miniserv.py', '--config', MINI, '--policy', profile]
    backup = Path('/tmp/miniserv.' + host)
    backup.write_bytes(baseline)
    backup.chmod(metadata.st_mode)
    os.chown(backup, metadata.st_uid, metadata.st_gid)
    if host == 'pihole00':
        Path('/tmp/test-key').rename('/tmp/held-key')
        try:
            rejected = subprocess.run([*editor, '--check-https'], capture_output=True, timeout=10)
            assert rejected.returncode and b'FileNotFoundError' in rejected.stderr and MINI.read_bytes() == baseline
        finally:
            Path('/tmp/held-key').rename('/tmp/test-key')
        Path('/tmp/server.pem').rename('/tmp/valid.pem')
        Path('/tmp/expired.pem').rename('/tmp/server.pem')
        try:
            rejected = subprocess.run([*editor, '--check-https'], capture_output=True, timeout=10)
            assert rejected.returncode and b'-checkend' in rejected.stderr and MINI.read_bytes() == baseline
        finally:
            Path('/tmp/server.pem').rename('/tmp/expired.pem')
            Path('/tmp/valid.pem').rename('/tmp/server.pem')
    run(*editor, '--check-https')
    run(*editor)
    run(*editor, '--verify')
    candidate = MINI.read_bytes()
    run(*editor)
    assert candidate == MINI.read_bytes()
    assert [line for line in baseline.splitlines() if line.partition(b'=')[0].decode() not in policy] == (
        candidate.splitlines()[:-len(policy)])
    daemon = subprocess.Popen(['perl', '/usr/share/webmin/miniserv.pl', '--nofork', MINI])
    try:
        for _ in range(100):
            if daemon.poll() is not None or len(sockets('-lnt')) >= 2:
                break
            time.sleep(.1)
        assert daemon.poll() is None
        assert sockets('-lnt') == [v4 + ':10000', '[' + v6 + ']:10000'] and not sockets('-lnu')
        for target, allowed, denied in [(v4, '10.1.3.83', '10.1.4.1'),
                                         ('[' + v6 + ']', 'fd36:5aa8:6971:1::83', 'fd36:5aa8:6971:2::83')]:
            for source, expected in [(allowed, b'200'), (denied, b'403')]:
                with socket.create_connection((target.strip('[]'), 10000), 6, (source, 0)) as raw:
                    ctx = ssl.create_default_context()
                    with ctx.wrap_socket(raw, server_hostname=name) as conn:
                        if source == allowed:
                            conn.sendall(f'GET / HTTP/1.0\r\nHost: {name}:10000\r\n\r\n'.encode())
                        # MiniServ rejects untrusted peers before reading the request.
                        response = conn.makefile('rb').readline(256)
                        print(host, source, response[:72], flush=True)
                        assert response.split()[1] == expected
        checker = ['python3', '-IB', ROOT / 'scripts/check-direct-transport.py', '--profile', profile]
        result = subprocess.run(checker, capture_output=True, text=True, timeout=35)
        print(result.stdout, flush=True)
        assert result.returncode == 0
        for family, endpoint in ((4, v4), (6, v6)):
            for ctx, target, reason in [(ssl.create_default_context(), 'wrong.invalid', 62),
                                        (ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT), name, 20)]:
                with socket.create_connection((endpoint, 10000), 6) as raw:
                    try:
                        with ctx.wrap_socket(raw, server_hostname=target):
                            raise AssertionError('invalid TLS session accepted')
                    except ssl.SSLCertVerificationError as error:
                        print(host, family, error.verify_code, error.verify_message, flush=True)
                        assert error.verify_code == reason
    finally:
        daemon.terminate()
        daemon.wait(timeout=12)
    run(*editor, '--verify')
    run(*editor, '--restore-from', backup)
    assert MINI.read_bytes() == baseline and MINI.stat().st_mode == metadata.st_mode
    assert not sockets('-lnt') and not sockets('-lnu')
    assert (MINI.stat().st_uid, MINI.stat().st_gid) == (metadata.st_uid, metadata.st_gid)
    daemon = subprocess.Popen(['perl', '/usr/share/webmin/miniserv.pl', '--nofork', MINI])
    try:
        for _ in range(100):
            if daemon.poll() is not None or sockets('-lnu'):
                break
            time.sleep(.1)
        assert daemon.poll() is None and sockets('-lnu')
        assert run('curl', '-q', '-sS', '--noproxy', '*', '--max-time', '8', '--ipv4',
                   '-o', '/dev/null', '-w', '%{http_code}', 'https://' + name + ':10000/') == '200'
    finally:
        daemon.terminate()
        daemon.wait(timeout=12)
    assert snapshots == [p.read_bytes() for p in protected]
    print(host, 'trust rejection, protected files and restored service passed', flush=True)


def verify_leaf(leaf, expected=None):
    check = subprocess.run(['openssl', 'verify', '-purpose', 'sslserver', '-verify_hostname',
                            'pihole00.local.theama.co', leaf], capture_output=True, text=True, timeout=6)
    print(leaf, check.returncode, expected or 'trusted', flush=True)
    if expected:
        assert check.returncode and expected in check.stderr, check.stderr
    else:
        assert check.returncode == 0, check.stderr


def configure_trust():
    for var in ('CURL_CA_BUNDLE', 'SSL_CERT_FILE', 'SSL_CERT_DIR'):
        os.environ.pop(var, None)
    assert run('dpkg-query', '-W', '-f=${Status}', 'ca-certificates') == 'install ok installed'
    roots = ssl.create_default_context().get_ca_certs(binary_form=True)
    assert roots and Path('/etc/ssl/certs/ca-certificates.crt').stat().st_size
    ca = Path('/usr/local/share/ca-certificates/webmin-lab.crt')
    assert not ca.exists()
    run('openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '2',
        '-subj', '/CN=Disposable Webmin Lab', '-addext', 'basicConstraints=critical,CA:TRUE',
        '-addext', 'keyUsage=critical,keyCertSign,cRLSign', '-keyout', '/tmp/issuer.key', '-out', ca)
    run('openssl', 'req', '-new', '-newkey', 'rsa:2048', '-nodes', '-subj', '/CN=*.local.theama.co',
        '-keyout', '/tmp/test-key', '-out', '/tmp/request.csr')
    Path('/tmp/leaf.ext').write_text('basicConstraints=critical,CA:FALSE\nextendedKeyUsage=serverAuth\n'
                                     'subjectAltName=DNS:*.local.theama.co\n')
    for leaf, days in [('server', '1'), ('expired', '-1')]:
        run('openssl', 'x509', '-req', '-in', '/tmp/request.csr', '-CA', ca, '-CAkey', '/tmp/issuer.key',
            '-extfile', '/tmp/leaf.ext', '-days', days, '-out', '/tmp/' + leaf + '.pem')
    verify_leaf('/tmp/server.pem', 'unable to get local issuer certificate')
    run('update-ca-certificates')
    updated = ssl.create_default_context().get_ca_certs(binary_form=True)
    assert set(roots) < set(updated) and len(updated) == len(roots) + 1
    verify_leaf('/tmp/server.pem')
    verify_leaf('/tmp/expired.pem', 'certificate has expired')
    print('default trust roots', len(roots), 'plus one disposable CA', flush=True)


def setup_webmin():
    assert not MINI.exists(), 'use a clean disposable Bookworm image'
    env = dict(os.environ, config_dir='/etc/webmin', var_dir='/var/webmin', perl='/usr/bin/perl',
               autoos='1', port='10000', login='root', crypt='x', host=socket.gethostname(),
               ssl='1', atboot='0', makeboot='0', nochown='1', autothird='1', noperlpath='1',
               nouninstall='1', nostart='1', nostop='1', nodepsmsg='1')
    subprocess.run(['./setup.sh'], cwd='/usr/share/webmin', env=env, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, timeout=50, check=True)
    assert MINI.is_file() and not sockets('-lnt')


if __name__ == '__main__':
    if not (__debug__ and Path('/run/.containerenv').exists() and os.getenv('W012_LAB') == 'yes'
            and {p.name for p in Path('/sys/class/net').iterdir()} == {'lo'}):
        raise SystemExit('requires disposable network-none lab')
    os.umask(0o077)
    package = Path('/webmin.deb')
    assert hashlib.sha256(package.read_bytes()).hexdigest() == json.loads(
        (ROOT / 'configs/installation-assets.json').read_bytes())['sha256']
    release = run('cat', '/etc/debian_version')
    assert release.startswith('12.')
    print(release, run('dpkg', '--print-architecture'), run('openssl', 'version'), flush=True)
    run('dpkg-deb', '-x', package, '/')
    setup_webmin()
    run('perl', '-MSocket6', '-MNet::SSLeay', '-e', '1')
    run('ip', 'link', 'add', 'lab0', 'type', 'dummy')
    run('ip', 'link', 'set', 'lab0', 'up')
    for address in ['10.1.3.83', '10.1.4.1', 'fd36:5aa8:6971:1::83', 'fd36:5aa8:6971:2::83']:
        run('ip', 'addr', 'add', address, 'dev', 'lab0', *(['nodad'] if ':' in address else []))
    configure_trust()
    run('python3', '-IB', ROOT / 'scripts/configure-miniserv.py', '--config', MINI,
        '--policy-json', json.dumps(dict(keyfile='/tmp/test-key', certfile='/tmp/server.pem', ssl='1',
                                         listen='10000', session='1')))
    exercise('pihole00', '54')
    exercise('pihole0', '53')
