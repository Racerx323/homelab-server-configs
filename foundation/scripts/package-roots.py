#!/usr/bin/env python3
"""Emit explicit APT roots, including prerequisites for fleet access profiles.

This does not contact APT or select versions. Signed resolution and review remain
required before installation. Output is one argument per line for Bash mapfile.
"""
import argparse
import re
import sys


def package_roots(requested, *, ntp_host=False, nvme=False, netdata=False):
    roots = {}
    for value in requested:
        if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9-]+)?(?:=[A-Za-z0-9.+:~_-]+)?', value):
            raise ValueError(f'invalid package root: {value!r}')
        name = value.split('=', 1)[0].split(':', 1)[0]
        if name in roots and roots[name] != value:
            raise ValueError(f'conflicting package roots for {name}')
        roots[name] = value
    if 'webmin' in roots:
        # Both owner access profiles use IPv6; miniserv requires Socket6.
        roots.setdefault('libsocket6-perl', 'libsocket6-perl')
    if ntp_host:
        roots.setdefault('git', 'git')
    if nvme:
        roots.setdefault('smartmontools', 'smartmontools')
    if netdata:
        roots.setdefault('netdata', 'netdata')
    return list(roots.values())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--ntp-host', action='store_true')
    parser.add_argument('--nvme', action='store_true')
    parser.add_argument('--netdata', action='store_true')
    parser.add_argument('packages', nargs='+')
    args = parser.parse_args()
    try:
        print('\n'.join(package_roots(args.packages, ntp_host=args.ntp_host, nvme=args.nvme, netdata=args.netdata)))
    except ValueError as error:
        sys.exit(str(error))
