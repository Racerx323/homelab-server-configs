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


def replace(directory, baseline, identity, material, syntax, reload_service, probe):
    """Use webmin_renew.material and a reviewed SHA256 baseline per file."""
    info = directory.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid() and not info.st_mode & 0o022)
    with (directory / '.wildcard.lock').open('xb') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            return transaction(directory, baseline, identity, material, syntax, reload_service, probe)
        finally:
            Path(lock.name).unlink()


def transaction(directory, baseline, identity, material, syntax, reload_service, probe):
    paths = {k: directory / ('STAR_local_theama_co' + ext) for k, (ext, _) in FILES.items()}
    def snapshot():
        for k, path in paths.items():
            s = path.lstat()
            require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_uid == os.geteuid()
                    and s.st_gid == os.getegid() and stat.S_IMODE(s.st_mode) == FILES[k][1])
        return {k: p.read_bytes() for k, p in paths.items()}

    old = snapshot()
    require({k: hashlib.sha256(v).hexdigest() for k, v in old.items()} == baseline)
    require(syntax() and probe(SITES, old['leaf']))
    new = {k: base64.b64decode(v, validate=True) for k, v in material(SITES, identity).items()}
    require(new.keys() == paths.keys() and all(new.values()))
    require(public_key(old['leaf']) != public_key(new['leaf']))
    backup = Path(tempfile.mkdtemp(prefix='.renew-', dir=directory))
    for prefix, data in [('old', old), ('new', new)]:
        for k, value in data.items():
            with (backup / (prefix + k)).open('xb') as stream:
                os.fchmod(stream.fileno(), FILES[k][1])
                stream.write(value)
                stream.flush()
                os.fsync(stream.fileno())
    require(snapshot() == old)
    reloading = False
    try:
        for k, path in paths.items():
            os.replace(backup / ('new' + k), path)
        require(snapshot() == new and syntax())
        reloading = True
        require(reload_service() and probe(SITES, new['leaf']))
    except BaseException:
        for k, path in paths.items():
            os.replace(backup / ('old' + k), path)
        require(snapshot() == old and syntax())
        if reloading:
            require(reload_service())
        require(probe(SITES, old['leaf']))
        raise
    return backup
