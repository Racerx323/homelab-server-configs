"""W-017 local transaction. Caller owns admission, reload and serving probes."""
import base64
import fcntl
import hashlib
import os
from pathlib import Path
import stat
import tempfile

from cryptography import x509
from cryptography.hazmat.primitives import serialization as ser

SITES = ('munin.local.theama.co', 'ntpviz.local.theama.co')
FILES = {'leaf': ('.crt', 0o644), 'issuers': ('.ca-bundle', 0o644), 'key': ('.key', 0o600)}


def require(ok):
    if not ok:
        raise ValueError('Apache renewal admission or verification failed')


def public_key(leaf):
    return x509.load_pem_x509_certificate(leaf).public_key().public_bytes(
        ser.Encoding.DER, ser.PublicFormat.SubjectPublicKeyInfo)


def sync(directory):
    fd = os.open(directory, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def replace(directory, baseline, identity, material, syntax, reload_service, probe, *, can_restore, forward_only=False):
    """An exposed generation may be observed but never reactivated."""
    require(type(forward_only) is bool and (not forward_only or can_restore is None))
    info = directory.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid() and not info.st_mode & 0o022)
    with (directory / '.wildcard.lock').open('xb') as lock:
        os.fchmod(lock.fileno(), 0o600)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            outcome = transaction(directory, baseline, identity, material, syntax, reload_service, probe, can_restore, lock, forward_only)
        except BaseException:
            # Once activation starts, leave unresolved recovery discoverable.
            if os.fstat(lock.fileno()).st_size == 0:
                Path(lock.name).unlink()
            raise
        Path(lock.name).unlink()
        return outcome


def snapshot(paths):
    for k, path in paths.items():
        s = path.lstat()
        require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_uid == os.geteuid()
                and s.st_gid == os.getegid() and stat.S_IMODE(s.st_mode) == FILES[k][1])
    return {k: p.read_bytes() for k, p in paths.items()}


def digests(data):
    return {k: hashlib.sha256(v).hexdigest() for k, v in data.items()}


def live_paths(directory):
    return {k: directory / ('STAR_local_theama_co' + ext) for k, (ext, _) in FILES.items()}


def restore(directory, backup, old, candidate, syntax, reload_service, probe, can_restore):
    paths = live_paths(directory)
    current = snapshot(paths)
    actual = digests(current)
    require(candidate.keys() == paths.keys())
    require(all(current[k] == old[k] or actual[k] == candidate[k] for k in paths))
    require(can_restore(old['leaf']) is True)
    for k, path in paths.items():
        if current[k] == old[k]:
            continue
        with tempfile.NamedTemporaryFile(dir=backup, delete=False) as stream:
            stream.write(old[k])
            stream.flush()
            os.fchmod(stream.fileno(), FILES[k][1])
            os.fsync(stream.fileno())
        os.replace(Path(stream.name), path)
    sync(directory)
    require(snapshot(paths) == old and syntax())
    if reload_service:
        require(reload_service())
    require(probe(SITES, old['leaf']))


def recover_interrupted(directory, backup, baseline, candidate, syntax, reload_service, probe, *, can_restore):
    """Caller supplies admitted old/new digests and the exact protected backup."""
    info = directory.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid() and not info.st_mode & 0o022)
    require(backup.parent == directory and backup.name.startswith('.renew-') and callable(reload_service))
    info = backup.lstat()
    require(info.st_uid == os.geteuid() and info.st_mode == stat.S_IFDIR | 0o700)
    lock = directory / '.wildcard.lock'
    with os.fdopen(os.open(lock, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid() and info.st_nlink == 1
                and not info.st_mode & 0o022 and stream.read(128) == backup.name.encode())
        old = snapshot({k: backup / ('old' + k) for k in FILES})
        require(digests(old) == baseline)
        restore(directory, backup, old, candidate, syntax, reload_service, probe, can_restore)
        lock.unlink()
        sync(directory)


def transaction(directory, baseline, identity, material, syntax, reload_service, probe, can_restore, lock, forward_only):
    paths = live_paths(directory)
    old = snapshot(paths)
    require(digests(old) == baseline)
    require((forward_only or can_restore(old['leaf']) is True) and syntax() and probe(SITES, old['leaf']))
    new = {k: base64.b64decode(v, validate=True) for k, v in material(SITES, identity).items()}
    require(new.keys() == paths.keys() and all(new.values()))
    require(public_key(old['leaf']) != public_key(new['leaf']))
    backup = Path(tempfile.mkdtemp(prefix='.forward-' if forward_only else '.renew-', dir=directory))
    for prefix, data in [('old', old), ('new', new)]:
        for k, value in data.items():
            with (backup / (prefix + k)).open('xb') as stream:
                os.fchmod(stream.fileno(), FILES[k][1])
                stream.write(value)
                stream.flush()
                os.fsync(stream.fileno())
    sync(backup)
    lock.write(backup.name.encode())
    lock.flush()
    os.fsync(lock.fileno())
    sync(directory)
    require(snapshot(paths) == old and (forward_only or can_restore(old['leaf']) is True))
    if forward_only:
        for k, path in paths.items():
            try:
                os.replace(backup / ('new' + k), path)
            except OSError:
                # Finish once only if part of this exact generation was published.
                current = snapshot(paths)
                require(current != old and current != new and
                        all(current[n] in (old[n], new[n]) for n in paths))
                for n, target in paths.items():
                    if current[n] != new[n]:
                        source = backup / ('new' + n)
                        require(snapshot({n: source})[n] == new[n])
                        os.replace(source, target)
                break
        sync(directory)
        require(snapshot(paths) == new and syntax())
        require(reload_service() and probe(SITES, new['leaf']))
        return backup
    reloading = False
    try:
        for k, path in paths.items():
            os.replace(backup / ('new' + k), path)
        sync(directory)
        require(snapshot(paths) == new and syntax())
        reloading = True
        require(reload_service() and probe(SITES, new['leaf']))
    except BaseException:
        restore(directory, backup, old, digests(new), syntax,
                reload_service if reloading else None, probe, can_restore)
        lock.truncate(0)
        raise
    return backup
