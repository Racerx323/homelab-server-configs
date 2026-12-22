"""One attended Pi-hole transaction. Standby by default. Pair and sender admission are operator gates."""
import argparse
import base64
import fcntl
import hashlib
import json
import os
import platform
import socket
import stat
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pihole_profile as p

STATE = Path("/var/lib/pihole-w040")
BACKUP = STATE / "originals.json"
BOOT = Path("/proc/sys/kernel/random/boot_id")
COMMON = (p.POLICY, p.GUARD, p.REPORTER, p.WEBMIN, p.APT, p.ALIASES, p.ACCOUNT)
DIRS = (Path(p.GUARD).parent.parent, Path(p.GUARD).parent)
V8 = "/etc/needrestart/conf.d/zzz-fleet-rpi-v8.conf"


def order(host):
    return COMMON + ((p.OLD, p.CRON) if host == p.PREFERRED else (p.CRON,))


def digest(data):
    return None if data is None else hashlib.sha256(data).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def parents(path):
    for parent in reversed(path.parents):
        if parent in DIRS and not os.path.lexists(parent):
            continue
        info = parent.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022,
                f"unsafe parent {parent}")


def metadata(name):
    if name == p.WEBMIN:
        return 2, 0o600
    return 0, 0o755 if name in (p.GUARD, p.REPORTER, p.SMART) else 0o644


def read(name):
    path = Path(name)
    parents(path)
    if not os.path.lexists(path):
        return None
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == 0
            and (info.st_gid, stat.S_IMODE(info.st_mode)) == metadata(name)
            and not os.listxattr(path), f"unsafe metadata {name}")
    return path.read_bytes()


def sync(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def record(path, data):
    with path.open("xb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
    sync(STATE)


def replace(name, old, new):
    path = Path(name)
    require(read(name) == old, f"changed {name}")
    if new is None:
        path.unlink()
    else:
        gid, mode = metadata(name)
        fd, filename = tempfile.mkstemp(dir=path.parent, prefix=".w040-")
        staged = Path(filename)
        try:
            with os.fdopen(fd, "wb") as out:
                out.write(new)
                out.flush()
                if os.fstat(out.fileno()).st_gid != gid:
                    os.fchown(out.fileno(), 0, gid)
                os.fchmod(out.fileno(), mode)
                os.fsync(out.fileno())
            require(read(name) == old and not os.listxattr(staged), f"changed {name}")
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)
    sync(path.parent)
    require(read(name) == new, f"readback {name}")


def render(before, host):
    expected = [b"[apt]", b"frontend=pager", b"which=news", b"email_address=root",
                b"email_format=text", b"confirm=false", b"headers=false", b"reverse=false",
                b"save_seen=/var/lib/apt/listchanges.db"]
    require(p.active(before[p.APT]) == expected, "APT drift")
    require([v for v in p.active(before[p.WEBMIN]) if v.startswith(b"sched_action")]
            == [b"sched_action=2"], "Webmin action drift")
    changes = p.profile(host, before, healthy_pair=True, kernel=platform.release(),
                        standby_accepted=host == p.PREFERRED)
    require(tuple(changes) == order(host), "profile order changed")
    for name, item in changes.items():
        if name == p.OLD:
            require(item is None, "old schedule must be retired")
        else:
            require(item and item[0] and item[1] in (None, metadata(name)[1]), "profile data or mode")
    return {n: None if item is None else item[0] for n, item in changes.items()}


def identity(boot, host):
    require(host in (p.STANDBY, p.PREFERRED) and os.geteuid() == 0 and socket.gethostname() == host
            and BOOT.read_text().strip() == boot, "identity or boot mismatch")
    require(not os.path.lexists(V8), "conflicting policy")
    if host == p.STANDBY:
        require(not os.path.lexists(p.OLD), "conflicting schedule")
    else:
        mail = Path("/usr/sbin/sendmail")
        require(mail.is_symlink() and mail.lstat().st_uid == 0 and
                mail.resolve(strict=True) == Path("/usr/bin/msmtp") and
                not os.path.lexists("/usr/lib/sendmail"), "preferred sendmail drift")


def transaction(phase, boot, receipt=None, *, host=p.STANDBY):
    identity(boot, host)
    files = order(host)
    job = p.OLD if host == p.PREFERRED else p.CRON
    kernel = platform.release()
    if phase == "prepare":
        absent = (p.POLICY, p.GUARD, p.CRON) if host == p.PREFERRED else (p.POLICY, p.GUARD)
        require(not receipt and all(read(n) is None for n in absent), "unexpected baseline")
        before = {n: read(n) for n in (*COMMON[2:], job, p.SMART)}
        require(all(before.values()), "missing original")
        after = render(before, host)
        require(all(before.get(n) != after[n] for n in files), "partial baseline")
        data = json.dumps(dict(host=host, boot=boot, kernel=kernel,
                               missing=[str(d) for d in DIRS if not d.exists()],
                               files={n: base64.b64encode(v).decode() for n, v in before.items()},
                               candidate={n: digest(v) for n, v in after.items()}),
                          sort_keys=True).encode()
        record(BACKUP, data)
        require(BACKUP.read_bytes() == data, "backup readback")
        return hashlib.sha256(data).hexdigest()

    data = BACKUP.read_bytes()
    require(hashlib.sha256(data).hexdigest() == receipt, "backup mismatch")
    saved = json.loads(data)
    require((host, boot, kernel) == (saved["host"], saved["boot"], saved["kernel"]), "continuity lost")
    before = {n: base64.b64decode(v) for n, v in saved["files"].items()}
    after = render(before, host)
    require(saved["candidate"] == {n: digest(v) for n, v in after.items()},
            "candidate changed")
    attempted = STATE / "attempted"
    recovering = STATE / "recovering"

    def check(count):
        identity(boot, host)
        for i, name in enumerate(files):
            require(read(name) == (after[name] if i < count else before.get(name)), f"drift {name}")
        require(read(p.SMART) == before[p.SMART], "SMART drift")

    if phase == "apply":
        check(0)
        require([str(d) for d in DIRS if not d.exists()] == saved["missing"], "directory drift")
        record(attempted, b"")
        for d in map(Path, saved["missing"]):
            parents(d)
            d.mkdir()
            d.chmod(0o755)
            record(STATE / d.name, str(d.stat().st_ino).encode())
        for i, name in enumerate(files):
            check(i)
            record(STATE / str(i), b"")
            replace(name, before.get(name), after[name])
        check(len(files))
    elif phase == "verify":
        require(attempted.exists() and not recovering.exists(), "no active deployment")
        check(len(files))
    elif phase == "recover":
        require(attempted.exists(), "no attempt")
        count = sum(read(n) == after[n] for n in files)
        check(count)
        require(all((STATE / str(i)).exists() for i in range(count)), "unowned change")
        record(recovering, b"")
        for i in reversed(range(count)):
            check(i + 1)
            name = files[i]
            replace(name, after[name], before.get(name))
        check(0)
        for d in reversed(list(map(Path, saved["missing"]))):
            if d.exists():
                require(str(d.lstat().st_ino) == (STATE / d.name).read_text(), "directory replaced")
                d.rmdir()
        check(0)
    else:
        raise ValueError("unknown phase")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "apply", "verify", "recover"))
    parser.add_argument("boot")
    parser.add_argument("receipt", nargs="?")
    parser.add_argument("--pair-and-window-checked", required=True, action="store_true")
    parser.add_argument("--preferred-after-standby-acceptance", action="store_true")
    args = parser.parse_args()
    host = p.PREFERRED if args.preferred_after_standby_acceptance else p.STANDBY
    identity(args.boot, host)
    os.umask(0o077)
    parents(STATE)
    if args.phase == "prepare":
        require(not args.receipt and platform.release().endswith("-rpi-2712"), "unexpected preparation")
        STATE.mkdir(mode=0o700)
    info = STATE.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and stat.S_IMODE(info.st_mode) == 0o700,
            "unsafe state")
    fd = os.open(STATE, os.O_DIRECTORY | os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print(transaction(args.phase, args.boot, args.receipt, host=host) or args.phase + " checked")
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
