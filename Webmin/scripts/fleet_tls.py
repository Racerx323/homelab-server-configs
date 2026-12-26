"""Read-only wildcard handoff. Run each group from an admitted network peer."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import socket
import ssl

from webmin_renew import DESTINATIONS, ROOT, material, require, doppler

ZONE = '.local.theama.co'
EDGE = ('proxy', 'pihole-admin', 'nautobot', 'uptime', 'netdata', 'apprise')


def inventory():
    groups = {}
    for host in DESTINATIONS:
        profile = json.loads((ROOT / 'configs/profiles' / (host + '-lan-https.json')).read_bytes())
        addresses = (profile['bind'], profile['sockets'].rsplit(':', 1)[0])
        groups['webmin-' + host] = [(ip, 10000, profile['redirect_host']) for ip in addresses]
        if host == 'j1-svmf':
            groups['apache'] = [(ip, 443, site + ZONE) for site in ('munin', 'ntpviz') for ip in addresses]
            for group, port, name in [('apprise', 8443, 'apprise-backend'),
                                      ('dashboard', 19998, 'svmf'), ('stream', 19999, 'svmf')]:
                groups[group] = [(addresses[0], port, name + ZONE)]
        if host.startswith('j1-svpihole'):
            names = [profile['redirect_host'], *(name + ZONE for name in EDGE[2:])]
            groups['caddy-' + host] = [(ip, 443, name) for name in names for ip in addresses]
    groups['vip'] = [(ip, 443, name + ZONE) for name in EDGE
                     for ip in ('10.1.0.56', 'fd36:5aa8:6971:1::56')]
    return groups


def replacement(identity, previous_pem, get=doppler):
    """Check all names and compare public keys before releasing any new material."""
    from cryptography import x509
    from cryptography.hazmat.primitives import serialization as ser
    import base64
    names = sorted({name for rows in inventory().values() for _, _, name in rows})
    values = material(names, identity, get)
    def public(pem):
        return x509.load_pem_x509_certificate(pem).public_key().public_bytes(
            ser.Encoding.DER, ser.PublicFormat.SubjectPublicKeyInfo)
    require(public(previous_pem) != public(base64.b64decode(values['leaf'])), 'wildcard key reused')
    return values


def verify(group, identity):
    require(re.fullmatch('[a-f0-9]{64}', identity), 'reviewed certificate identity required')
    context = ssl.create_default_context()
    for address, port, name in inventory()[group]:
        with socket.create_connection((address, port), timeout=5) as raw:
            with context.wrap_socket(raw, server_hostname=name) as tls:
                observed = hashlib.sha256(tls.getpeercert(binary_form=True)).hexdigest()
                require(observed == identity, f'unexpected certificate on {address} {port} {name}')
                print(group, address, port, name, 'verified', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group', choices=inventory())
    parser.add_argument('identity')
    args = parser.parse_args()
    verify(args.group, args.identity)
