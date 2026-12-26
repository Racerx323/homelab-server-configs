"""Retire a reviewed wildcard generation. Run on one host via pinned SSH.

Inspect first. Apply requires the exact digest returned by inspection on the same
boot and service invocations. Retain non-TLS configuration outside selection.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def run(*args, data=None):
    return subprocess.check_output(args, input=data, stderr=subprocess.DEVNULL, timeout=10)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file(path):
    info = path.lstat()
    check(path.resolve() == path and stat.S_ISREG(info.st_mode) and info.st_nlink == 1
          and info.st_size <= 2000000, 'unexpected file')
    return path.read_bytes()


def pair(leaf, key, identity):
    pem = file(leaf)
    der = run('openssl', 'x509', '-outform', 'DER', data=pem)
    check(digest(der) == identity, 'unexpected leaf in ' + leaf.name)
    public = run('openssl', 'x509', '-pubkey', '-noout', data=pem)
    keydata = file(key)
    check(keydata.count(b'PRIVATE KEY-----') == 2 and
          run('openssl', 'pkey', '-passin', 'pass:', '-pubout', data=keydata) == public,
          'pair mismatch')
    return digest(public)


def inventory(host, old, new, revision, manifest):
    etc = Path('/etc')
    proxy = host in ('j1-svpihole00', 'j1-svpihole0')
    check(proxy or host == 'j1-svmf', 'host outside scope')
    check(os.uname().nodename.lower() == host and old != new, 'host or generation drift')
    services = ['webmin', 'netdata'] + (['caddy', 'keepalived', 'lighttpd', 'caddy-lsyncd',
                                       'caddy-sync-reconcile.path'] if proxy else ['apache2', 'apprise-sidecar'])
    state = []
    for svc in services:
        check(run('systemctl', 'is-active', svc).strip() == b'active', 'inactive ' + svc)
        state.append(run('systemctl', 'show', svc, '-p', 'InvocationID', '--value').decode().strip())
    records = {'boot': Path('/proc/sys/kernel/random/boot_id').read_text(), 'units': state}
    targets = []
    trees = []
    web = etc/'webmin'
    active = web/'fleet-tls'/new
    cfg = file(web/'miniserv.conf').decode().splitlines()
    for field, name in [('keyfile', 'key.pem'), ('certfile', 'leaf.pem'), ('extracas', 'issuers.pem')]:
        check([r for r in cfg if r.startswith(field+'=')] == [field+'='+str(active/name)], 'Webmin drift')
    current_key = pair(active/'leaf.pem', active/'key.pem', new)

    def retire(folder, cert, key, chain=None):
        check(pair(folder/cert, folder/key, old) != current_key, 'key reused')
        paths = [folder/key, folder/cert]
        if chain:
            value = file(folder/chain)
            check(value.count(b'BEGIN CERTIFICATE') and not re.sub(
                rb'-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----', b'', value,
                flags=re.S).strip(), 'unexpected chain')
            paths.append(folder/chain)
        for p in paths:
            records[str(p)] = digest(file(p))
        targets.extend((p, records[str(p)]) for p in paths)

    def one(pattern):
        found = list(etc.glob(pattern))
        check(len(found) == 1, 'backup count ' + pattern)
        return found[0]

    for folder in (web, one('.webmin-before-*')):
        retire(folder, 'miniserv.cert', 'miniserv.pem', 'miniserv.ca')
    local = etc/'ssl/local.theama.co'
    stem = 'STAR_local_theama_co'
    if not proxy:
        pair(local/(stem+'.crt'), local/(stem+'.key'), new)
        pair(etc/'netdata/ssl/parent.pem', etc/'netdata/ssl/parent.key', new)
        live = etc/'apprise-sidecar/certs/current'
        pair(live/'fullchain.pem', live/'privkey.pem', new)
        retire(one('ssl/local.theama.co/.forward-*'), 'oldleaf', 'oldkey', 'oldissuers')
        retire(one('netdata/.rotation-*/pair'), 'parent.pem', 'parent.key')
        retire(one('apprise-sidecar/renew-*/certs/current'), 'fullchain.pem', 'privkey.pem')
    else:
        check(b'/etc/ssl/local.theama.co' not in run('lighttpd', '-p', '-f', '/etc/lighttpd/lighttpd.conf'),
              'active legacy reference')
        retire(local, stem+'.crt', stem+'.key', stem+'.ca-bundle')
        base = etc/'caddy/releases'
        sync = Path('/var/lib/caddy-sync')
        for sub in ('incoming', 'quarantine'):
            for p in (sync/sub).rglob('*'):
                check(not p.is_symlink() and (p.is_dir() or
                      (p == sync/'incoming/.reconcile-trigger' and p.is_file())), 'sync busy')
        check((etc/'caddy/current').resolve(strict=True) == base/revision, 'selection drift')
        for root, count in [(base, 26 if host.endswith('00') else 32),
                            (sync/'outbound', 0 if host.endswith('00') else 15)]:
            items = sorted(root.iterdir())
            check(len(items) == count, 'release count drift')
            for d in items:
                check(d.is_dir() and d.resolve() == d, 'release link')
                tls = d/'tls'
                if d.name != 'bootstrap':
                    meta = json.loads(file(d/'release-manifest.json'))
                    check(meta['revision'] == d.name, 'revision mismatch')
                    subprocess.run(['sha256sum', '--quiet', '--strict', '-c', 'manifest.sha256'],
                                   cwd=d, check=True, capture_output=True, timeout=10)
                if d.name == revision:
                    check(digest(file(d/'manifest.sha256')) == manifest, 'active manifest drift')
                    pair(tls/'fullchain.pem', tls/'privkey.pem', new)
                    continue
                check(pair(tls/'fullchain.pem', tls/'privkey.pem', old) != current_key, 'old release mismatch')
                members = sorted(tls.iterdir())
                check({p.name for p in members} in ({'fullchain.pem', 'privkey.pem'},
                      {'certificate-manifest.json', 'fullchain.pem', 'leaf.pem', 'intermediates.pem', 'privkey.pem'}),
                      'unexpected TLS member')
                for p in d.rglob('*'):
                    check(not p.is_symlink(), 'linked release entry')
                    if not p.is_dir():
                        records[str(p)] = digest(file(p))
                trees.append((d, {p.name: records[str(p)] for p in members}))
            if count:
                check((root/revision).is_dir(), 'missing selected revision')
        archive = etc/'caddy-retired-config'
        check(not os.path.lexists(archive), 'archive already exists')
        check(all(d.stat().st_dev == etc.stat().st_dev for d, _ in trees), 'filesystem mismatch')
    return digest(json.dumps(records, sort_keys=True).encode()), targets, trees, state


def main():
    host, old, new, revision, manifest, expected = sys.argv[1:]
    pin, targets, trees, state = inventory(host, old, new, revision, manifest)
    if expected == 'inspect':
        print(host, len(targets), len(trees), pin)
        return
    check(pin == expected, 'inspection drift')
    os.umask(0o077)
    if trees:
        archive = Path('/etc/caddy-retired-config') / old
        check(not archive.parent.is_symlink() and not archive.exists(), 'archive collision')
        archive.parent.mkdir(mode=0o700)
        archive.mkdir(mode=0o700)
        check(all(d.stat().st_dev == archive.stat().st_dev for d, _ in trees), 'different filesystem')
        for d, members in trees:
            check(Path('/etc/caddy/current').resolve(strict=True).name == revision, 'selection changed')
            dest = archive/(d.parent.name+'-'+d.name)
            d.rename(dest)
            check({p.name: digest(file(p)) for p in (dest/'tls').iterdir()} == members,
                  'moved generation drift')
            for name in members:
                (dest/'tls'/name).unlink()
            (dest/'tls').rmdir()
            check(not d.exists() and not (dest/'tls').exists(), 'retirement incomplete')
    for p, claimed in targets:
        check(digest(file(p)) == claimed, 'file drift')
        p.unlink()
    check(not any(p.exists() for p, _ in targets), 'legacy file remains')
    print(host, len(targets), len(trees), 'retired', flush=True)


if __name__ == '__main__':
    main()
