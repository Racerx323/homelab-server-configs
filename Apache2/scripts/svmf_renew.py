"""SVMF Apache callbacks for an admitted, attended wildcard operation."""
import base64
import hashlib
import http.client
from pathlib import Path
import socket
import ssl
import subprocess
import time

DIRECTORY = Path('/etc/ssl/local.theama.co')
SITES = ('munin.local.theama.co', 'ntpviz.local.theama.co')
FILES = ('001-munin.theama.co-ssl.conf', '002-ntpviz.local.theama.co-ssl.conf')
ADDRESSES = ('10.1.3.83', 'fd36:5aa8:6971:1:2cf5:3096:c5f:3283')
PNG = b'\x89PNG\r\n\x1a\n'
CHECKS = (
    (('/', 'text/html'), ('/static/style-new.css', 'text/css'),
     ('/munin-cgi/munin-cgi-graph/J1-SVMF/J1-SVMF/apache_accesses-day.png', 'image/png')),
    (('/', 'text/html'), ('/1/local-offset.png', 'image/png'),
     ('/j2-svntp/', 'text/html'), ('/j2-svntp/1/local-offset.png', 'image/png')),
)


def command(*args):
    return subprocess.check_output(args, timeout=20, text=True).strip()


def current():
    return dict(host=socket.gethostname(), boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                invocation=command('/usr/bin/systemctl', 'show', 'apache2', '-p', 'InvocationID', '--value'),
                sites={f: hashlib.sha256((Path('/etc/apache2/sites-enabled') / f).read_bytes()).hexdigest()
                       for f in FILES})


def syntax():
    command('/usr/sbin/apache2ctl', 'configtest')
    rows = [line.strip().split() for line in command('/usr/sbin/apache2ctl', '-S').splitlines()
            if 'port 443 namevhost' in line]
    return len(rows) == 2 and all(row[:4] == ['port', '443', 'namevhost', site]
                                  and row[4].startswith('(/etc/apache2/sites-enabled/' + f + ':')
                                  for row, site, f in zip(rows, SITES, FILES))


def request(context, der, name, address, path, source=None):
    with socket.create_connection((address, 443), 4, source_address=source) as raw:
        with context.wrap_socket(raw, server_hostname=name) as stream:
            if stream.getpeercert(True) != der:
                raise ValueError('unexpected Apache leaf')
            stream.sendall(f'GET {path} HTTP/1.1\r\nHost: {name}\r\nConnection: close\r\n\r\n'.encode())
            with http.client.HTTPResponse(stream) as response:
                response.begin()
                return response.status, response.headers.get_content_type(), response.read(256)


def probe(names, pem):
    if tuple(names) != SITES:
        return False
    ctx = ssl.create_default_context()
    der = ssl.PEM_cert_to_DER_cert(pem.decode())
    deadline = time.monotonic() + 60
    for site, checks in zip(SITES, CHECKS):
        for address in ADDRESSES:
            for path, expected in checks:
                if time.monotonic() >= deadline:
                    return False
                status, mime, body = request(ctx, der, site, address, path)
                if status != 200 or mime != expected or not body.strip():
                    return False
                if mime == 'image/png' and not body.startswith(PNG):
                    return False
                if mime == 'text/html' and b'html' not in body.lower():
                    return False
    return True


def operate(admission, review, *, can_restore, material=None, backup=None, forward_only=False):
    """Use one independently approved input record for switch or interrupted recovery."""
    import wildcard
    if forward_only and (backup is not None or can_restore is not None):
        raise ValueError('old generation excluded')
    if (material is None) == (backup is None):
        raise ValueError('select exactly one operation')

    baseline, candidate = review['baseline'], review['candidate']
    if (review['host'] != admission['host'] or review['sites'] != admission['sites']
            or review['identity'] == review['previous']
            or set(baseline) != set(wildcard.FILES) or set(candidate) != set(wildcard.FILES)):
        raise ValueError('Apache review drift')

    def leaf_id(pem):
        return hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem.decode())).hexdigest()

    def bound_material(names, identity):
        values = material(names, identity)
        decoded = {k: base64.b64decode(v, validate=True) for k, v in values.items()}
        if wildcard.digests(decoded) != candidate or leaf_id(decoded['leaf']) != identity:
            raise ValueError('Apache candidate drift')
        return values

    def admitted():
        if (admission.get('host') != 'J1-SVMF' or not admission.get('invocation')
                or current() != admission or command('/usr/bin/systemctl', 'is-active', 'apache2') != 'active'):
            raise ValueError('Apache admission drift')
        return True

    def reload_service():
        admitted()
        command('/usr/bin/systemctl', 'reload', 'apache2')
        return admitted()

    def check(names, leaf):
        return admitted() and probe(names, leaf) and admitted()

    def permitted(leaf):
        return (admitted() and leaf_id(leaf) == review['previous']
                and can_restore(leaf) is True and admitted())

    admitted()
    if backup is not None:
        return wildcard.recover_interrupted(DIRECTORY, backup, baseline, candidate, syntax,
                                            reload_service, check, can_restore=permitted)
    if forward_only:
        installed = wildcard.snapshot(wildcard.live_paths(DIRECTORY))
        if leaf_id(installed['leaf']) != review['previous']:
            raise ValueError('unexpected previous identity')
    return wildcard.replace(DIRECTORY, baseline, review['identity'], bound_material, syntax, reload_service,
                            check, can_restore=None if forward_only else permitted, forward_only=forward_only)
