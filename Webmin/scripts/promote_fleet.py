"""Promote one reviewed wildcard using the existing workstation Doppler login."""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fleet_tls import inventory
from webmin_renew import NEXT, SECRETS, doppler, material, require, staged_material

CONFIG = ['--project', 'homelab-dev', '--config', 'prd_caddy', '--no-read-env',
          '--no-check-version', '--attempts', '1', '--silent']


def names():
    raw = subprocess.check_output(['doppler', 'secrets', '--only-names', '--json', *CONFIG],
                                  stderr=subprocess.DEVNULL, timeout=30)
    return set(json.loads(raw))


def raw(name):
    require(name in SECRETS, 'unexpected canonical name')
    data = subprocess.check_output(['doppler', 'secrets', 'get', name, '--raw', '--json', *CONFIG],
                                   stderr=subprocess.DEVNULL, timeout=30)
    return json.loads(data)[name]['raw'].encode('ascii')


def upload(values):
    require(set(values) == set(SECRETS), 'unexpected upload scope')
    with os.fdopen(os.memfd_create('renewal.json'), 'wb') as stream:
        stream.write(json.dumps({k: v.decode('ascii') for k, v in values.items()}).encode())
        stream.seek(0)
        fd = stream.fileno()
        subprocess.run(['doppler', 'secrets', 'upload', f'/proc/self/fd/{fd}', *CONFIG],
                       check=True, pass_fds=(fd,), stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)


def main(mode, review):
    require(mode in ('check', 'promote', 'verify', 'retire-next'), 'unknown action')
    hosts = sorted({name for group in inventory().values() for _, _, name in group})
    original = names()
    require(set(SECRETS).union(NEXT.values()) <= original, 'missing inputs')
    staged = {k: doppler(NEXT[k]) for k in SECRETS}
    current = {k: doppler(k) for k in SECRETS}
    if mode in ('check', 'promote'):
        material(hosts, review['previous'], get=current.__getitem__)
        sources = {**current, **{NEXT[k]: staged[k] for k in SECRETS}}
        candidate = staged_material(hosts, review['identity'], previous=review['previous'],
                                    get=sources.__getitem__)
    else:
        candidate = material(hosts, review['identity'], get=staged.__getitem__)
    require({k: hashlib.sha256(base64.b64decode(v)).hexdigest() for k, v in candidate.items()}
            == review['candidate'], 'candidate drift')
    print('Reviewed material verified', flush=True)
    if mode == 'check':
        return
    if mode == 'promote':
        require(names() == original and all(doppler(k) == current[k] for k in SECRETS)
                and all(doppler(NEXT[k]) == staged[k] for k in SECRETS), 'drift')
        print('Starting one canonical upload', flush=True)
        upload(staged)
    # The reviewed upload uses --plain output, including its single added LF.
    # Compare stored bytes directly so another rendering cannot append a second LF.
    current = {k: raw(k) for k in SECRETS}
    require(current == staged and names() == original, 'canonical readback mismatch')
    require(all(doppler(NEXT[k]) == staged[k] for k in SECRETS), 'staging drift')
    require(material(hosts, review['identity'], get=current.__getitem__) == candidate, 'mismatch')
    print('Canonical values, NEXT, name set, chain, key and fleet hostnames verified', flush=True)
    if mode == 'retire-next':
        require(len(set(NEXT.values())) == 3 and
                all(NEXT[k] == k.replace('TLS_', 'TLS_NEXT_') for k in SECRETS),
                'unexpected staging scope')
        subprocess.run(['doppler', 'secrets', 'delete', *NEXT.values(), '--yes', *CONFIG],
                       check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=45)
        require(names() == original.difference(NEXT.values()), 'name set drift')
        require({k: raw(k) for k in SECRETS} == current, 'canonical drift')
        print('Three NEXT entries absent and canonical bytes unchanged')


if __name__ == '__main__':
    try:
        action, path = sys.argv[1:]
        main(action, json.loads(Path(path).read_text()))
    except Exception as exc:
        print('Hold for read-only reconciliation:', type(exc).__name__)
        sys.exit(1)
