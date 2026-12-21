#!/usr/bin/env python3
"""Bounded unauthenticated direct-LAN checks from the management controller."""
import argparse
import ipaddress
import json
import re
import socket
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit


def check(profile):
    name, port = profile['redirect_host'], int(profile['port'])
    if not re.fullmatch(r'[a-z0-9]+(?:[.-][a-z0-9]+)*', name) or not 1 <= port <= 65535:
        raise ValueError('invalid direct hostname/port')
    if profile['ssl'] not in ('0', '1') or profile['redirect_ssl'] != profile['ssl']:
        raise ValueError('inconsistent direct transport')
    scheme = 'https' if profile['ssl'] == '1' else 'http'
    addresses = [str(ipaddress.IPv4Address(profile['bind'])),
                 str(ipaddress.IPv6Address(profile['sockets'].rsplit(':', 1)[0]))]
    if profile['sockets'].rsplit(':', 1)[1] != str(port):
        raise ValueError('listener port mismatch')
    result = {'accepted': False, 'hostname': name, 'port': port,
              'scheme': scheme, 'controller': socket.gethostname(), 'started_epoch': time.time(), 'checks': []}
    for family, address in zip((4, 6), addresses):
        row = {'family': family, 'expected_address': address, 'accepted': False}
        result['checks'].append(row)
        try:
            dns = subprocess.run(['getent', 'ahostsv' + str(family), name],
                                 capture_output=True, text=True, timeout=5)
            row['dns_exit'] = dns.returncode
            row['resolved_addresses'] = sorted({str(ipaddress.ip_address(line.split()[0]))
                                                for line in dns.stdout.splitlines()})
            if dns.returncode or row['resolved_addresses'] != [address]:
                row['failure'] = 'dns_address_mismatch'
                continue
            literal = '[' + address + ']' if family == 6 else address
            command = ['curl', '--disable', '--silent', '--show-error', '--noproxy', '*',
                       '--ipv' + str(family), '--connect-timeout', '5', '--max-time', '10',
                       '--resolve', f'{name}:{port}:{literal}', '--output', '/dev/null',
                       '--write-out', '%{remote_ip}\n%{http_code}\n%{redirect_url}\n',
                       f'{scheme}://{name}:{port}/session_login.cgi']
            response = subprocess.run(command, capture_output=True, text=True, timeout=12)
            row['command_exit'] = response.returncode
            fields = response.stdout.splitlines()
            row['remote_address'] = fields[0] if fields else ''
            row['status'] = int(fields[1]) if len(fields) > 1 and fields[1].isdigit() else 0
            redirect = fields[2] if len(fields) > 2 else ''
            parsed = urlsplit(redirect)
            safe = (not redirect or (parsed.scheme == scheme and parsed.hostname == name
                    and parsed.port == port and not parsed.username and not parsed.password
                    and not parsed.query and not parsed.fragment))
            row['redirect'] = redirect if safe else 'rejected_destination'
            row['accepted'] = (response.returncode == 0 and
                               ipaddress.ip_address(row['remote_address']) == ipaddress.ip_address(address)
                               and (row['status'] == 200 or (row['status'] == 302 and bool(redirect))) and safe)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            row['failure'] = type(error).__name__
    result['accepted'] = all(row['accepted'] for row in result['checks'])
    result['finished_epoch'] = time.time()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, required=True)
    args = parser.parse_args()
    result = check(json.loads(args.profile.read_text()))
    print(json.dumps(result), flush=True)
    raise SystemExit(0 if result['accepted'] else 1)
