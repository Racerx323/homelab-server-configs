#!/usr/bin/env python3
"""Verify a current-run authenticated browser receipt before Munin staging."""
import argparse
import hashlib
import json
from pathlib import Path


def verify(directory, continuity, hostname):
    baseline = (directory / 'webmin-startup.json').read_bytes()
    result = json.loads((directory / 'webmin-browser-acceptance.json').read_bytes())
    host = hostname.lower()
    scheme = 'http'
    if host in ('j1-svpihole00', 'j1-svpihole0', 'j2-svntp', 'j2-svntp1', 'j1-svmf', 'j2-svpi4mf'):
        scheme = 'https'
        path = Path(__file__).resolve().parents[1] / 'configs/profiles' / (host + '-lan-https.json')
        profile = json.loads(path.read_bytes())
        transport = result['transport']
        if (profile['ssl'] != '1' or transport.get('scheme') != scheme
                or transport.get('hostname') != profile['redirect_host']
                or transport.get('port') != int(profile['port'])):
            raise ValueError('wrong direct HTTPS identity')
    if not (result['accepted'] is True and result['host'] == hostname
            and result['baseline_sha256'] == hashlib.sha256(baseline).hexdigest()
            and result['boot_id'] == json.loads(continuity.read_bytes())['operation_admitted_boot_id']
            and result['operator_confirmation']['url'] == result['canonical_url']
            and result['transport']['accepted'] is True
            and result['canonical_url'] == scheme + '://' + result['transport']['hostname'] + ':' + str(result['transport']['port']) + '/'
            and [row['family'] for row in result['transport']['checks']] == [4, 6]
            and all(row['accepted'] is True for row in result['transport']['checks'])
            and all(result['operator_confirmation'][key] is True for key in
                    ('hostname_dashboard_loaded', 'normal_refresh_without_rejection'))):
        raise ValueError('browser receipt does not admit Munin')
    return {'accepted': True, 'host': hostname, 'native_recheck_required': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--observations', type=Path, required=True)
    parser.add_argument('--continuity', type=Path, required=True)
    parser.add_argument('--hostname', required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.observations, args.continuity, args.hostname)))
