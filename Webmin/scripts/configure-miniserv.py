#!/usr/bin/env python3
"""Apply reviewed non-secret Webmin settings without discarding other options."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import ssl
import socket
import subprocess
import tempfile


def render(raw, policy):
    if not policy or any(not isinstance(k, str) or not isinstance(v, str)
                         or not k.replace('_', '').isalnum()
                         or any(c in k + v for c in '\r\n\0') for k, v in policy.items()):
        raise ValueError('invalid policy')
    seen = set()
    lines = []
    for line in raw.decode().splitlines():
        key = line.partition('=')[0]
        if key in policy:
            if key in seen:
                raise ValueError('duplicate managed option: ' + key)
            seen.add(key)
        else:
            lines.append(line)
    return ('\n'.join(lines + [k + '=' + v for k, v in policy.items()]) + '\n').encode()


def read_configuration(path):
    for parent in (path, *path.parents):
        if parent.is_symlink():
            raise ValueError('symlink in configuration path')
    info = path.stat()
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_size > 262144 or info.st_nlink != 1
            or stat.S_IMODE(info.st_mode) & 0o022):
        raise ValueError('unsafe configuration file')
    return info, path.read_bytes()


def verify(path, policy):
    info, raw = read_configuration(path)
    render(raw, policy)  # Reject duplicate managed assignments.
    rows = dict(line.partition('=')[::2] for line in raw.decode().splitlines())
    if any(rows.get(k) != v for k, v in policy.items()):
        raise ValueError('managed Webmin settings differ')
    return {'managed_settings_match': True, 'uid': info.st_uid, 'gid': info.st_gid,
            'mode': format(stat.S_IMODE(info.st_mode), '04o'),
            'sha256': hashlib.sha256(raw).hexdigest()}


def check_https(raw, policy):
    """MiniServ can silently fall back if TLS or both requested binds fail."""
    if policy.get('ssl') != '1' or policy.get('redirect_ssl') != '1':
        raise ValueError('direct HTTPS required')
    values = {}
    for line in raw.decode().splitlines():
        key, _, value = line.partition('=')
        if key in ('keyfile', 'certfile', 'session', 'ssl'):
            if key in values:
                raise ValueError('ambiguous TLS or session settings')
            values[key] = value
    if values.get('ssl') != '1' or values.get('session') != '1':
        raise ValueError('require existing TLS and session authentication')
    subprocess.run(['perl', '-MSocket6', '-MNet::SSLeay', '-e', '1'], check=True, timeout=10)
    key = values['keyfile']
    cert = values.get('certfile') or key
    if not all(Path(n).is_absolute() for n in (key, cert)):
        raise ValueError('absolute TLS files required')
    ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(cert, key, password=b'')
    subprocess.run(['openssl', 'x509', '-in', cert, '-noout', '-checkend', '0'],
                   check=True, timeout=10, stdout=subprocess.DEVNULL)
    for family, address in [(socket.AF_INET, policy['bind']),
                            (socket.AF_INET6, policy['sockets'].rsplit(':', 1)[0])]:
        with socket.socket(family) as probe:
            probe.bind((address, 0))


def recovery_bytes(current, backup, policy):
    """Accept only the reviewed edit or the exact Authentic theme additions."""
    candidate = render(backup, policy)
    if current != candidate:
        handlers = [f'error_handler_{n}={n}.cgi'.encode() for n in (401, 403, 404)]
        lines = candidate.splitlines()
        if (any(line.startswith(b'error_handler_40') for line in lines)
                or sorted(current.splitlines()) != sorted(lines + handlers)):
            raise ValueError('unrelated Webmin drift, preserve for review')
    return backup


def configure(path, policy, restore=None, *, expected=None):
    info, original = read_configuration(path)
    if expected is not None and original != expected:
        raise ValueError('configuration drift before edit')
    if restore is None:
        updated = render(original, policy)
    else:
        saved, backup = read_configuration(restore)
        if (saved.st_uid, saved.st_gid, saved.st_mode) != (info.st_uid, info.st_gid, info.st_mode):
            raise ValueError('backup metadata mismatch')
        updated = recovery_bytes(original, backup, policy)
    fd, temporary = tempfile.mkstemp(prefix='.miniserv-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            os.fchmod(stream.fileno(), stat.S_IMODE(info.st_mode))
            os.fchown(stream.fileno(), info.st_uid, info.st_gid)
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        current = path.stat()
        fields = ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_mode', 'st_uid', 'st_gid')
        if any(getattr(current, k) != getattr(info, k) for k in fields) or path.read_bytes() != original:
            raise ValueError('configuration drift')
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument('--policy', type=Path)
    selection.add_argument('--policy-json')
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument('--verify', action='store_true')
    operation.add_argument('--check-https', action='store_true')
    operation.add_argument('--restore-from', type=Path)
    args = parser.parse_args()
    policy = json.loads(args.policy.read_text() if args.policy else args.policy_json)
    if args.check_https:
        check_https(read_configuration(args.config)[1], policy)
    elif args.verify:
        print(json.dumps(verify(args.config, policy)))
    else:
        configure(args.config, policy, args.restore_from)
