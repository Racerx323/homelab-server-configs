"""Inactive weekly credential inputs. Called only inside the owning stage."""

from contextlib import contextmanager
import os
import re
import secrets
import stat


def _require(condition):
    if not condition:
        raise PermissionError("weekly credential staging conflict")


@contextmanager
def private_directory(parent, name, group):
    """Open the final directory relative to an already verified parent."""
    _require(name in ("private", "nautobot-release"))
    owner = os.fstat(parent)
    _require(stat.S_ISDIR(owner.st_mode) and owner.st_uid == os.geteuid()
             and not owner.st_mode & 0o022)
    _require("system.posix_acl_default" not in os.listxattr(parent))
    created = False
    try:
        os.mkdir(name, 0o700, dir_fd=parent)
        created = True
    except FileExistsError:
        pass
    directory = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        if created:
            os.fchown(directory, -1, group)
            os.fchmod(directory, 0o750)
            os.fsync(directory)
            os.fsync(parent)
        _check_directory(directory, group)
        yield directory
    finally:
        os.close(directory)


def _check_directory(directory, group):
    parent = os.fstat(directory)
    _require(stat.S_ISDIR(parent.st_mode) and parent.st_uid == os.geteuid()
             and parent.st_gid == group and stat.S_IMODE(parent.st_mode) == 0o750)
    _require(not {"system.posix_acl_access", "system.posix_acl_default"} & set(os.listxattr(directory)))


def install_once(directory, group, name, data):
    """Install a single input without overwriting an existing entry."""
    _check_directory(directory, group)
    _require(name in ("apprise-password", "apprise-weekly.users"))
    temporary = ".weekly-" + secrets.token_hex(16)
    fd = os.open(temporary, os.O_RDWR | os.O_NOFOLLOW | os.O_CREAT | os.O_EXCL,
                 0o600, dir_fd=directory)
    try:
        try:
            _require(os.write(fd, data) == len(data))
            os.fsync(fd)
            os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory,
                    follow_symlinks=False)
        finally:
            _require(os.path.samestat(os.fstat(fd), os.stat(
                temporary, dir_fd=directory, follow_symlinks=False)))
            os.unlink(temporary, dir_fd=directory)
        _require(os.fstat(fd).st_nlink == 1)
        _require(os.pread(fd, len(data) + 1, 0) == data)
        os.fchown(fd, -1, group)
        os.fchmod(fd, 0o640)
        os.fsync(fd)
        os.fsync(directory)
        final = os.stat(name, dir_fd=directory, follow_symlinks=False)
        _require(os.path.samestat(final, os.fstat(fd)) and final.st_nlink == 1
                 and final.st_gid == group and stat.S_IMODE(final.st_mode) == 0o640)
    finally:
        os.close(fd)


def _validate_line(supplied, approved):
    """Accept only the exact independently retained sender output."""
    _require(re.fullmatch(rb'nautobot-weekly \$2b\$12\$[./A-Za-z0-9]{53}\n', supplied))
    _require(secrets.compare_digest(supplied, approved))


def stage_edge(directory, group, supplied, approved):
    _validate_line(supplied, approved)
    install_once(directory, group, "apprise-weekly.users", supplied)


def edge_phase(parent, group, phase, stream):
    """Check an existing namespace without creating it during admission."""
    parent_info = os.fstat(parent)
    _require(parent_info.st_uid == os.geteuid() and not parent_info.st_mode & 0o022)
    _require("system.posix_acl_default" not in os.listxattr(parent))
    name = "apprise-weekly.users"
    if phase == "weekly-preflight":
        try:
            directory = os.open("private", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                dir_fd=parent)
        except FileNotFoundError:
            return
        try:
            _check_directory(directory, group)
            _require(name not in os.listdir(directory))
        finally:
            os.close(directory)
        return

    _require(phase in ("weekly-stage", "weekly-verify"))
    data = stream.read(155)
    _require(len(data) == 154)
    supplied, approved = data[:77], data[77:]
    _validate_line(supplied, approved)
    if phase == "weekly-stage":
        with private_directory(parent, "private", group) as directory:
            stage_edge(directory, group, supplied, approved)
    directory = os.open("private", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        _check_directory(directory, group)
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        try:
            info = os.fstat(fd)
            _require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                     and info.st_uid == os.geteuid() and info.st_gid == group
                     and stat.S_IMODE(info.st_mode) == 0o640)
            _require("system.posix_acl_access" not in os.listxattr(fd))
            _require(secrets.compare_digest(os.read(fd, 78), approved))
        finally:
            os.close(fd)
    finally:
        os.close(directory)
