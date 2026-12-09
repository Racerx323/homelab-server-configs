#!/usr/bin/env python3
"""Emit explicit APT roots, including prerequisites for fleet access profiles.

This does not contact APT or select versions. Signed resolution and review remain
required before installation. Output is one argument per line for Bash mapfile.
"""
import re
import sys


def package_roots(requested, *, ntp_host=False):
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
    return list(roots.values())


if __name__ == '__main__':
    try:
        args = sys.argv[1:]
        ntp_host = args[:1] == ['--ntp-host']
        if ntp_host:
            args = args[1:]
        if not args:
            raise ValueError('provide the selected package roots')
        print('\n'.join(package_roots(args, ntp_host=ntp_host)))
    except ValueError as error:
        sys.exit(str(error))
