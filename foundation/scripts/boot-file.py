#!/usr/bin/python3
"""Publish or restore one reviewed boot file; no reboot or service actions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import socket
import stat
import tempfile


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def regular(path):
    path = Path(path)
    if path.resolve() != path.absolute():
        raise ValueError('indirect path')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > 16384:
            raise ValueError('bounded regular file required')
        raw = stream.read(16385)
    if len(raw) > 16384:
        raise ValueError('file bound exceeded')
    return raw, info


def publish(path, expected, content):
    """Same-directory replace; preserve observed FAT or Unix metadata."""
    raw, info = regular(path)
    if digest(raw) != expected:
        raise ValueError('live file drift')
    fd, name = tempfile.mkstemp(prefix='.memory-cmdline-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            current = os.fstat(stream.fileno())
            if (current.st_uid, current.st_gid) != (info.st_uid, info.st_gid):
                os.fchown(stream.fileno(), info.st_uid, info.st_gid)
            if stat.S_IMODE(current.st_mode) != stat.S_IMODE(info.st_mode):
                os.fchmod(stream.fileno(), stat.S_IMODE(info.st_mode))
            stream.write(content); stream.flush(); os.fsync(stream.fileno())
        again, now = regular(path)
        if digest(again) != expected or (now.st_dev, now.st_ino) != (info.st_dev, info.st_ino):
            raise ValueError('file changed before replacement')
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        actual, after = regular(path)
        if actual != content or (after.st_uid, after.st_gid, stat.S_IMODE(after.st_mode)) != (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)):
            raise ValueError('publication verification failed')
    finally:
        if os.path.exists(name):
            os.unlink(name)


def change(phase, plan, inputs, backup):
    path = Path(plan['path'])
    original, _ = regular(inputs/'cmdline.before')
    candidate, _ = regular(inputs/'cmdline.candidate')
    if digest(original) != plan['before_sha256'] or digest(candidate) != plan['after_sha256']:
        raise ValueError('input digest mismatch')
    # Retain one-use receipts even when mutation fails; never silently replay.
    if phase == 'stage':
        backup.mkdir(mode=0o700)
        with (backup/'stage.json').open('x') as stream:
            json.dump({'phase':'stage','boot':plan['admitted_boot'],'before':digest(original),'after':digest(candidate)}, stream)
            stream.flush();os.fsync(stream.fileno())
        with (backup/'cmdline.before').open('xb') as stream:
            os.fchmod(stream.fileno(),0o600)
            stream.write(original);stream.flush();os.fsync(stream.fileno())
        publish(path, plan['before_sha256'], candidate)
    else:
        saved, _ = regular(backup/'cmdline.before')
        if saved != original:
            raise ValueError('backup drift')
        with (backup/'restore.json').open('x') as stream:
            json.dump({'phase':'restore','before':digest(candidate),'after':digest(original)},stream)
            stream.flush();os.fsync(stream.fileno())
        publish(path, plan['after_sha256'], saved)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=['stage','restore'])
    parser.add_argument('--plan',type=Path,required=True)
    parser.add_argument('--inputs',type=Path,required=True)
    parser.add_argument('--backup',type=Path,required=True)
    args=parser.parse_args()
    plan=json.loads(regular(args.plan)[0])
    if os.geteuid()!=0 or socket.gethostname()!=plan['hostname']:
        raise ValueError('wrong host/root')
    boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    if boot != plan['admitted_boot']:
        raise ValueError('boot changed since this phase admission')
    if args.backup.parent.resolve()!=args.backup.parent or args.backup.is_symlink():
        raise ValueError('unsafe backup path')
    print(json.dumps({'phase':args.phase,'boot':boot,'observed_sha256':digest(regular(plan['path'])[0]),'expected_before':plan['before_sha256'],'expected_after':plan['after_sha256']}),flush=True)
    change(args.phase,plan,args.inputs,args.backup)
    print(json.dumps({'phase':args.phase,'verified':True}),flush=True)


if __name__=='__main__':
    main()
