"""Private input installation for reviewed sender stages."""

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
    with _directory(parent, name, group) as directory:
        yield directory


@contextmanager
def _directory(parent, name, group):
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
    _install(directory, group, name, data)


def _install(directory, group, name, data):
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


def _node_inputs(role, mailbox):
    """Generate on the proxy. Never pass plaintext or a header to the controller."""
    import base64
    import subprocess

    _require(role in ('a', 'b'))
    _require(isinstance(mailbox, bytes) and len(mailbox) <= 254
             and re.fullmatch(rb'[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+[.][A-Za-z]{2,}', mailbox)
             and not mailbox.lower().endswith(b'@mailrise.xyz'))
    passwords = [secrets.token_hex(32).encode('ascii') for _ in range(2)]
    _require(passwords[0] != passwords[1])
    lines, headers = [], []
    for workload, password in zip(('worker', 'edge'), passwords):
        account = f'{workload}-{role}'.encode('ascii')
        result = subprocess.run(['/usr/bin/caddy', 'hash-password', '--algorithm', 'bcrypt',
                                 '--bcrypt-cost', '12'], input=password + b'\n', capture_output=True,
                                env={'PATH': '/usr/bin:/bin', 'HOME': '/nonexistent'}, timeout=15)
        digest = result.stdout.strip()
        _require(result.returncode == 0 and re.fullmatch(rb'\$2[aby]\$12\$[./A-Za-z0-9]{53}', digest))
        lines.append(account + b' ' + digest + b'\n')
        headers.append(b'Basic ' + base64.b64encode(account + b':' + password))
    return (b'Authorization: ' + headers[0] + b'\n',
            b'header_up Authorization "' + headers[1] + b'"\n', b''.join(lines))


def require_private_admin():
    """Check the running service without requesting configuration or verifier data."""
    import errno
    import pwd
    import socket
    import struct
    import subprocess

    user = pwd.getpwnam('caddy')
    directory = '/run/caddy-admin'
    endpoint = directory + '/admin.sock'
    info = os.lstat(directory)
    _require(stat.S_ISDIR(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o700
             and (info.st_uid, info.st_gid) == (user.pw_uid, user.pw_gid))
    _require(stat.S_ISSOCK(os.lstat(endpoint).st_mode))
    with socket.socket(socket.AF_UNIX) as admin:
        admin.settimeout(2)
        admin.connect(endpoint)
        pid, uid, _ = struct.unpack('3i', admin.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        main = subprocess.run(['/usr/bin/systemctl', 'show', 'caddy.service', '-p', 'MainPID', '--value'],
                              capture_output=True, timeout=5)
        _require(main.returncode == 0 and pid > 0 and main.stdout.strip() == str(pid).encode()
                 and uid == user.pw_uid)
    for family, host in ((socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1')):
        with socket.socket(family) as tcp:
            tcp.settimeout(2)
            _require(tcp.connect_ex((host, 2019)) == errno.ECONNREFUSED)


def stage_proxy(role, mailbox):
    import pwd
    import socket

    _require(os.geteuid() == 0)
    _require({'a': 'j1-svpihole0', 'b': 'j1-svpihole00'}.get(role) == socket.gethostname().split('.')[0])
    require_private_admin()
    etc = os.open('/etc', os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        return _stage_proxy(role, mailbox, etc, pwd.getpwnam('caddy').pw_gid, pwd.getpwnam('pi').pw_gid)
    finally:
        os.close(etc)


def _stage_proxy(role, mailbox, etc, caddy_group, worker_group):
    """Owner supplies a verified /etc descriptor after private administration acceptance.

    Return only the two backend verifier lines for private transfer. Partial files
    block retry until the operator reconciles the operation's exact writes.
    """
    worker, edge, verifiers = _node_inputs(role, mailbox)
    parent = os.open('caddy', os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY, dir_fd=etc)
    try:
        with private_directory(parent, 'private', caddy_group) as private:
            _require(not any(re.fullmatch(r'apprise-edge.*\.header', n) for n in os.listdir(private)))
            _require('caddy-alerts' not in os.listdir(etc))
            with _directory(etc, 'caddy-alerts', worker_group) as alerts:
                _require(not os.listdir(alerts))
                _install(alerts, worker_group, 'certificate.to', mailbox + b'\n')
                _install(alerts, worker_group, 'backend.header', worker)
                _install(private, caddy_group, 'apprise-edge.header', edge)
    finally:
        os.close(parent)
    return verifiers

def stage_backend(parent, pairs):
    """Install both private streams under the verified svmf sidecar directory."""
    _require(os.geteuid() == 0 and set(pairs) == {'a', 'b'})
    _validate_pairs(pairs)
    _install_backend(parent, pairs)


def _validate_pairs(pairs):
    _require(set(pairs) == {'a', 'b'})
    seen = set()
    for role, data in pairs.items():
        _require(isinstance(data, bytes) and data.endswith(b'\n'))
        rows = data[:-1].split(b'\n')
        _require(len(rows) == 2)
        for name, row in zip(('worker', 'edge'), rows):
            prefix = f'{name}-{role} '.encode('ascii')
            _require(row.startswith(prefix))
            digest = row[len(prefix):]
            _require(re.fullmatch(rb'\$2[aby]\$12\$[./A-Za-z0-9]{53}', digest) and digest not in seen)
            seen.add(digest)


def _install_backend(parent, pairs):
    info = os.fstat(parent)
    _require(info.st_uid == 0 and not info.st_mode & 0o022
             and 'system.posix_acl_default' not in os.listxattr(parent))
    os.mkdir('auth', 0o700, dir_fd=parent)
    fd = os.open('auth', os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        for role in ('a', 'b'):
            _install(fd, 65532, f'node-{role}.users', pairs[role])
        os.fchown(fd, -1, 65532)
        os.fchmod(fd, 0o710)
        os.fsync(fd)
        os.fsync(parent)
    finally:
        os.close(fd)


def provision(mailbox, proxy, backend):
    """Use bound private transports. No automatic retry after any partial write."""
    _require(isinstance(mailbox, bytes))
    pairs = {}
    for role in ('b', 'a'):
        pairs[role] = proxy(role, mailbox)
        _require(isinstance(pairs[role], bytes) and len(pairs[role]) == 138)
    _validate_pairs(pairs)
    _require(backend(pairs['a'] + pairs['b']) == b'installed\n')


def receive_backend(stream):
    """Read only the two ordered verifier pairs on the intended host."""
    import socket

    _require(os.geteuid() == 0 and socket.gethostname().split('.')[0].lower() == 'j1-svmf')
    data = stream.read(277)
    _require(len(data) == 276)
    parent = os.open('/etc/apprise-sidecar', os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        stage_backend(parent, {'a': data[:138], 'b': data[138:]})
    finally:
        os.close(parent)
    return b'installed\n'

def supervision_phase(parent, group, phase, stream):
    """Stage a single separate verifier alongside the accepted weekly identity."""
    scope, action = phase.split("-", 1)
    accounts = {"supervision": "monitoring-supervision", "kuma": "kuma-weekly",
                "alerts": "kuma-alerts", "reposync": "windows-reposync",
                "ntp51": "ntp-release-51", "ntp50": "ntp-release-50",
                "recurring": "nautobot-recurring"}
    _require(scope in accounts and action in ("preflight", "stage", "verify"))
    account = accounts[scope]
    name = account + ".users"
    directory = os.open("private", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        _check_directory(directory, group)
        entries = os.listdir(directory)
        _require([x for x in entries if x.startswith("apprise-weekly") and x.endswith(".users")]
                 == ["apprise-weekly.users"])
        preserved = []
        for key, identity in accounts.items():
            candidate = identity + ".users"
            if key == scope:
                required = action == "verify"
            elif key == "recurring" or (scope == "recurring" and key in ("ntp51", "ntp50")):
                # Either stream may be staged first. Validate any existing peer.
                required = candidate in entries
            elif scope in ("ntp51", "ntp50"):
                # Stage .51 first. Both require the complete accepted fleet.
                required = key != "ntp50"
            elif key in ("ntp51", "ntp50"):
                required = False
            elif key in ("alerts", "reposync"):
                required = scope in ("alerts", "reposync", "recurring") and candidate in entries
            else:
                required = scope != "supervision"
            _require([x for x in entries if x.startswith(candidate)] == ([candidate] if required else []))
            if required and key != scope:
                preserved.append(identity)

        def read_account(filename):
            fd = os.open(filename, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            try:
                info = os.fstat(fd)
                _require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                         and info.st_uid == os.geteuid() and info.st_gid == group
                         and stat.S_IMODE(info.st_mode) == 0o640
                         and "system.posix_acl_access" not in os.listxattr(fd))
                return os.read(fd, 128)
            finally:
                os.close(fd)

        weekly = read_account("apprise-weekly.users")
        _validate_line(weekly, weekly)
        accepted = {"apprise-weekly.users": weekly}
        for identity in preserved:
            previous = read_account(identity + ".users")
            _require(re.fullmatch(identity.encode() + rb" \$2b\$12\$[./A-Za-z0-9]{53}\n", previous))
            _require(all(previous.split()[1] != value.split()[1] for value in accepted.values()))
            accepted[identity + ".users"] = previous
        if action == "preflight":
            return
        size = len(account) + 62
        data = stream.read(2 * size + 1)
        line = data[:size]
        _require(len(data) == 2 * size and secrets.compare_digest(line, data[size:]))
        _require(re.fullmatch(account.encode() + rb" \$2b\$12\$[./A-Za-z0-9]{53}\n", line))
        _require(all(line.split()[1] != prior.split()[1] for prior in accepted.values()))
        if action == "stage":
            _install(directory, group, name, line)
        _require(secrets.compare_digest(read_account(name), line))
        for filename, original in accepted.items():
            _require(secrets.compare_digest(read_account(filename), original))
    finally:
        os.close(directory)
