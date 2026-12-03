#!/usr/bin/env python3
"""Verify a current-run authenticated browser receipt before Munin staging."""
import argparse
import hashlib
import json
from pathlib import Path


def verify(directory, continuity, hostname):
    baseline = (directory / 'webmin-startup.json').read_bytes()
    result = json.loads((directory / 'webmin-browser-acceptance.json').read_bytes())
    if not (result['accepted'] is True and result['host'] == hostname
            and result['baseline_sha256'] == hashlib.sha256(baseline).hexdigest()
            and result['boot_id'] == json.loads(continuity.read_bytes())['operation_admitted_boot_id']
            and result['operator_confirmation']['url'] == result['canonical_url']
            and result['transport']['accepted'] is True
            and result['canonical_url'] == 'http://' + result['transport']['hostname'] + ':' + str(result['transport']['port']) + '/'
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
