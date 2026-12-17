"""Prepare only the inactive sender file. Return the private edge input."""

import secrets

import bcrypt


def stage_sender(directory, group, install_once):
    """The reviewed owner bundle supplies weekly_credential.install_once."""
    password = secrets.token_hex(32).encode("ascii")
    verifier = bcrypt.hashpw(password, bcrypt.gensalt(rounds=12, prefix=b"2b"))
    if not bcrypt.checkpw(password, verifier):
        raise ValueError("sender verifier mismatch")
    install_once(directory, group, "apprise-password", password)
    return b"nautobot-weekly " + verifier + b"\n"


def require_pipes(received_fd, retained_fd):
    import fcntl
    import os
    import stat

    descriptors = (received_fd, retained_fd)
    pipes = [os.fstat(fd) for fd in descriptors]
    if (any(fd < 3 or (fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_ACCMODE) != os.O_WRONLY
            or not os.readlink(f"/proc/self/fd/{fd}").startswith("pipe:[") for fd in descriptors)
            or not all(stat.S_ISFIFO(info.st_mode) and info.st_nlink == 1 for info in pipes)
            or os.path.samestat(*pipes)):
        raise PermissionError("distinct private verifier pipes required")


def stage_handoff(parent, group, helper, received_fd, retained_fd):
    """Send verified readback and original reference to separate private pipes."""
    import os
    import stat

    require_pipes(received_fd, retained_fd)
    with helper.private_directory(parent, "nautobot-release", group) as directory:
        original = stage_sender(directory, group, helper.install_once)
        fd = os.open("apprise-password", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                     dir_fd=directory)
        with os.fdopen(fd, "rb") as source:
            info = os.fstat(fd)
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                    or info.st_uid != os.geteuid() or info.st_gid != group
                    or stat.S_IMODE(info.st_mode) != 0o640 or info.st_size != 64):
                raise PermissionError("sender file drift")
            password = source.read(65)
        salt = original.split()[1][:29]
        observed = b"nautobot-weekly " + bcrypt.hashpw(password, salt) + b"\n"
        if not secrets.compare_digest(original, observed):
            raise PermissionError("sender readback mismatch")
        for pipe, line in ((retained_fd, original), (received_fd, observed)):
            if os.write(pipe, line) != len(line):
                raise OSError("incomplete verifier transfer")


def admit_sender():
    """Fixed sender entry point. Only the two verifier lines may reach stdout."""
    import grp
    import os
    from pathlib import Path
    import pwd
    import resource

    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.umask(0o077)
    boot = Path("/proc/sys/kernel/random/boot_id")
    admitted = boot.read_text().strip()
    account = pwd.getpwnam("nautobot")
    group = grp.getgrnam("nautobot")
    if (not admitted or os.geteuid() != 0 or os.uname().nodename != "j2-svpi4mf"
            or account.pw_uid != 999 or group.gr_gid != 985 or account.pw_gid != group.gr_gid
            or os.uname().machine != "aarch64" or set(group.gr_mem) - {"nautobot"}
            or any(p.pw_gid == group.gr_gid and p.pw_name != "nautobot" for p in pwd.getpwall())):
        raise PermissionError("sender identity")
    return os.open("/etc", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW), group.gr_gid, account.pw_uid, admitted


def verify_access(uid, gid, admitted):
    import subprocess
    from pathlib import Path

    boot = Path("/proc/sys/kernel/random/boot_id")

    subprocess.run(["/usr/bin/test", "-r", "/etc/nautobot-release/apprise-password"],
                   user=uid, group=gid, extra_groups=(), check=True,
                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, timeout=5)
    if boot.read_text().strip() != admitted:
        raise PermissionError("sender continuity")


def remote_stage(helper):
    import os

    parent, gid, uid, admitted = admit_sender()
    if "system.posix_acl_access" in os.listxattr(parent):
        raise PermissionError("parent ACL")
    first, second = os.pipe(), os.pipe()
    stage_handoff(parent, gid, helper, first[1], second[1])
    os.close(first[1])
    os.close(second[1])
    verify_access(uid, gid, admitted)
    frame = os.read(first[0], 78) + os.read(second[0], 78)
    if len(frame) != 154 or os.write(1, frame) != 154:
        raise OSError("incomplete private reply")
