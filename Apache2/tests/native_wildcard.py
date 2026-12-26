"""Check W-017 against real Apache in a disconnected rootless container."""
import base64
import hashlib
import os
import signal
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import wildcard


def generation(folder):
    subprocess.run(['openssl', 'req', '-newkey', 'rsa:2048', '-nodes', '-x509',
                    '-days', '2', '-subj', '/CN=*.local.theama.co',
                    '-addext', 'subjectAltName=DNS:*.local.theama.co',
                    '-keyout', 'key', '-out', 'leaf'], cwd=folder, check=True,
                   stderr=subprocess.PIPE, timeout=15)
    leaf = (folder / 'leaf').read_bytes()
    return dict(leaf=leaf, key=(folder / 'key').read_bytes(), issuers=leaf)


def exercise(folder):
    store = folder / 'tls'
    store.mkdir(mode=0o700)
    before, after = generation(folder), generation(folder)
    for name, (suffix, mode) in wildcard.FILES.items():
        target = store / ('STAR_local_theama_co' + suffix)
        target.write_bytes(before[name])
        target.chmod(mode)
    cid = subprocess.check_output([
        'podman', 'run', '--rm', '-d', '--systemd=always', '--network=none',
        '--pull=never', '--cap-add=NET_ADMIN', '-v', f'{store}:/etc/ssl/local.theama.co:ro',
        '-v', f'{ROOT}/configs:/sites:ro', '-v', f'{ROOT}/scripts:/callbacks:ro', 'localhost/svmf-apache-acl:bookworm'
    ], timeout=30, text=True).strip()

    def execute(*args, data=None):
        return subprocess.check_output(['podman', 'exec', '-i', cid, *args],
                                       input=data, timeout=35).strip()

    try:
        execute('bash', '-ec', '''
ip address add 10.1.3.83/32 dev lo
ip address add fd36:5aa8:6971:1:2cf5:3096:c5f:3283/128 dev lo nodad
ip address add 192.0.2.1/32 dev lo
ip address add 2001:db8::1/128 dev lo nodad
a2enmod ssl rewrite fcgid
a2dissite 000-default
mkdir -p /var/www/ntpviz/current /var/cache/munin/www/static /etc/munin/static /usr/lib/munin/cgi
mkdir -p /var/www/ntpviz-j2-svntp/current
for file in /var/www/ntpviz{,-j2-svntp}/current/index.html /var/cache/munin/www/static/style-new.css; do
    echo public > "$file"
done
cp /sites/*-ssl.conf /etc/apache2/sites-enabled/
systemctl restart apache2
''')
        def service():
            return execute('systemctl', 'show', 'apache2', '-p', 'MainPID,InvocationID,ActiveState')

        original = service()

        def syntax():
            execute('apache2ctl', 'configtest')
            sites = execute('apache2ctl', '-S')
            return all(b'port 443 namevhost ' + n.encode() + b' ' in sites for n in wildcard.SITES)

        def reload_service():
            execute('systemctl', 'reload', 'apache2')
            return service() == original

        def probe(names, pem):
            return execute('python3', '-B', '-c', '''
import socket, ssl, sys, time
pem = sys.stdin.read()
ctx = ssl.create_default_context(cadata=pem)
for name in sys.argv[1:]:
    for addr in ('10.1.3.83','fd36:5aa8:6971:1:2cf5:3096:c5f:3283'):
        for attempt in range(10):
            try:
                with socket.create_connection((addr,443),2) as raw, ctx.wrap_socket(raw,server_hostname=name) as conn:
                    if conn.getpeercert(True) != ssl.PEM_cert_to_DER_cert(pem):
                        raise ValueError('wrong generation')
                    break
            except OSError:
                if attempt == 9:
                    raise
                time.sleep(.2)
print('verified')
''', *names, data=pem) == b'verified'

        def access(pem):
            execute('python3', '-IB', '-c', """
import sys, ssl
sys.path.insert(0, '/callbacks')
import svmf_renew as adapter
assert adapter.syntax()
pem = sys.stdin.read()
ctx = ssl.create_default_context(cadata=pem)
der = ssl.PEM_cert_to_DER_cert(pem)
for site, paths in zip(adapter.SITES, (('/static/style-new.css',), ('/', '/j2-svntp/'))):
    for address, denied in zip(adapter.ADDRESSES, ('192.0.2.1', '2001:db8::1')):
        for path in paths:
            for source, expected in ((address, 200), (denied, 403)):
                result = adapter.request(ctx, der, site, address, path, (source, 0))
                assert result[0] == expected, (site, address, path, source, result[:2])
""", data=pem)

        access(before['leaf'])
        baseline = {n: hashlib.sha256(v).hexdigest() for n, v in before.items()}
        def material(names, identity):
            return {n: base64.b64encode(v) for n, v in after.items()}

        def switch(check):
            wildcard.replace(store, baseline, 'disposable', material, syntax,
                             reload_service, check, can_restore=lambda leaf: leaf == before['leaf'])

        observed = []
        def reject(names, leaf):
            assert probe(names, leaf)
            observed.append(leaf)
            return leaf == before['leaf']

        try:
            switch(reject)
        except ValueError:
            assert observed == [before['leaf'], after['leaf'], before['leaf']]
        else:
            raise AssertionError('unexpected acceptance')
        # A truly dead worker cannot run the exception handler.
        def interrupt(names, leaf):
            if leaf == after['leaf']:
                os.kill(os.getpid(), signal.SIGKILL)
            return probe(names, leaf)

        pid = os.fork()
        if pid == 0:
            try:
                switch(interrupt)
            finally:
                os._exit(1)
        assert os.waitpid(pid, 0)[1] == signal.SIGKILL
        assert probe(wildcard.SITES, after['leaf'])
        lock = store / '.wildcard.lock'
        backup = store / lock.read_text()
        for permitted in (False, True):
            try:
                wildcard.recover_interrupted(store, backup, baseline, wildcard.digests(after),
                                             syntax, reload_service, probe,
                                             can_restore=lambda leaf: permitted and leaf == before['leaf'])
            except ValueError:
                assert not permitted and lock.exists()
                assert probe(wildcard.SITES, after['leaf'])
            else:
                assert permitted and not lock.exists()
        assert probe(wildcard.SITES, before['leaf'])
        print('Worker death, revoked fallback hold and attended recovery passed')
        access(before["leaf"])
        from unittest.mock import patch
        replace = os.replace
        interrupted = []
        def partial(source, target):
            if source.name == 'newissuers' and not interrupted:
                interrupted.append(True)
                raise OSError('known partial publication')
            replace(source, target)
        with patch.object(os, 'replace', partial):
            result = wildcard.replace(store, baseline, 'disposable', material, syntax,
                                      reload_service, probe, can_restore=None, forward_only=True)
        assert interrupted and result.name.startswith('.forward-') and not lock.exists()
        access(after["leaf"])
        assert service() == original
        print('Both sites and address families passed rejection, restoration and replacement')
    finally:
        subprocess.run(['podman', 'stop', '-t', '5', cid], timeout=25, check=True)


if __name__ == '__main__':
    if not __debug__ or os.getuid() == 0:
        raise SystemExit('require assertions and rootless Podman')
    with tempfile.TemporaryDirectory() as tmp:
        exercise(Path(tmp))
