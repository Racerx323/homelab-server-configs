"""One attended fresh-key cutover. Stream the reviewed modules over pinned SSH."""
import argparse
import base64
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'Webmin/scripts')]
import wildcard
import webmin_renew


def program(review, values):
    sources = {name: (HERE / (name + '.py')).read_text() for name in ('wildcard', 'svmf_renew')}
    return ("""import sys, types, json, os
os.umask(0o077)
for name, source in %r.items():
    mod = types.ModuleType(name)
    sys.modules[name] = mod
    exec(compile(source, name, 'exec'), vars(mod))
import wildcard as w, svmf_renew as h
r = %r
values = %r
a = h.current()
def check(ok):
    if not ok:
        raise ValueError('SVMF check failed')
check(a['host'] == r['host'] == 'J1-SVMF' and a['sites'] == r['sites'] and a['boot'] and a['invocation'])
check(h.command('/usr/bin/systemctl', 'is-active', 'apache2') == 'active')
lock = h.DIRECTORY / '.wildcard.lock'
check(not os.path.lexists(lock))
paths = w.live_paths(h.DIRECTORY)
old = w.snapshot(paths)
check(w.digests(old) == r['baseline'])
check(h.hashlib.sha256(h.ssl.PEM_cert_to_DER_cert(old['leaf'].decode())).hexdigest() == r['previous'])
check(h.syntax() and h.probe(h.SITES, old['leaf']) and h.current() == a)
print(json.dumps(a), flush=True)
if values is not None:
    backup = h.operate(a, r, can_restore=None, forward_only=True, material=lambda *_: values)
    check(h.current() == a and not os.path.lexists(lock))
    check(w.digests(w.snapshot(paths)) == r['candidate'])
    check(w.digests(w.snapshot({k:backup / ('old'+k) for k in paths})) == r['baseline'])
    print(json.dumps(dict(backup=backup.name, complete=True)), flush=True)
""" % (sources, review, values)).encode()


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review', type=Path)
    parser.add_argument('receipt', type=Path)
    parser.add_argument('--activate', action='store_true')
    args = parser.parse_args()
    os.umask(0o077)
    args.receipt.mkdir(mode=0o700)
    review = json.loads(args.review.read_bytes())
    values = webmin_renew.staged_material(wildcard.SITES, review['identity'], previous=review['previous'])
    decoded = {k: base64.b64decode(v, validate=True) for k, v in values.items()}
    if wildcard.digests(decoded) != review['candidate']:
        raise ValueError('staged files changed')
    payload = program(review, values if args.activate else None)
    compile(payload, '<remote>', 'exec')
    cmd = ['ssh', '-F', '/dev/null', '-T', '-S', 'none', '-oBatchMode=yes', '-oStrictHostKeyChecking=yes',
           '-oUpdateHostKeys=no', '-oClearAllForwardings=yes', '-oForwardAgent=no', '-oConnectTimeout=7',
           '-oIdentitiesOnly=yes', '-i', str(Path.home()/'.ssh/ed25519'), 'pi@10.1.3.83',
           'cd / && sudo -n /usr/bin/python3 -IB -']
    with (args.receipt/'stdout').open('xb') as out, (args.receipt/'stderr').open('xb') as err:
        result = subprocess.run(cmd, input=payload, stdout=out, stderr=err, timeout=200)
    (args.receipt/'status').write_text(str(result.returncode))
    result.check_returncode()
    rows = [json.loads(line) for line in (args.receipt/'stdout').read_bytes().splitlines()]
    if len(rows) != 1 + int(args.activate) or (args.activate and rows[-1]['complete'] is not True):
        raise ValueError('unknown outcome')
    print('SVMF Apache', 'replacement verified' if args.activate else 'read-only admission passed')


if __name__ == '__main__':
    run()
