"""Attended, single-node W-005 frontend convergence. Caller checks peer and VIPs."""
import base64
import hashlib
import os
from pathlib import Path
import socket
import stat
import subprocess
import sys
import tempfile


def require(value, reason):
    if not value:
        raise RuntimeError(reason)


def output(*args):
    return subprocess.check_output(args, text=True, timeout=20).strip()


def check_routes():
    require('Path to mail program: /usr/sbin/sendmail' in output('sudo', '-V'), 'sudo mailer')
    for user in ('root', 'munin'):
        for account in ([], ['--account=apprise']):
            lines = output('runuser', '-u', user, '--', '/usr/sbin/sendmail',
                           '--pretend', *account, 'root').splitlines()
            require({'host = mailrise.local.theama.co', 'port = 8025', 'auth = none',
                     'tls = off', 'aliases = /etc/aliases'} <= set(lines), 'mail route')
    require(output('getent', 'ahostsv4', 'mailrise.local.theama.co').split()[0] == '10.1.3.83',
            'relay address')


def install(package, guard):
    # Link a complete file without replacing any concurrent policy. Keep the
    # original inode linked through cleanup to detect a replacement.
    path = Path('/usr/sbin/policy-rc.d')
    with tempfile.TemporaryDirectory(dir=path.parent, prefix='.frontend-') as folder:
        source = Path(folder) / 'guard'
        source.write_bytes(guard)
        source.chmod(0o755)
        os.link(source, path)
        try:
            require(subprocess.run([str(path), 'msmtpd.service', 'start']).returncode == 101, 'guard')
            subprocess.run(['dpkg', '--install', str(package)], check=True,
                           stdin=subprocess.DEVNULL, env=dict(os.environ, DEBIAN_FRONTEND='noninteractive'))
        finally:
            info = path.lstat()
            require(os.path.samestat(info, source.stat()) and info.st_uid == 0
                    and info.st_gid == 0 and stat.S_IMODE(info.st_mode) == 0o755
                    and path.read_bytes() == guard, 'foreign guard; inspect manually')
            path.unlink()


def main(host, boot, mode, version, digest, policy, config, aliases):
    os.environ.update(LC_ALL='C', PATH='/usr/sbin:/usr/bin:/sbin:/bin')
    require(host in ('j1-svpihole00', 'j1-svpihole0') and mode in ('check', 'install', 'verify')
            and os.geteuid() == 0, 'scope')
    guard = base64.b64decode(policy, validate=True)
    links = [Path('/usr/sbin/sendmail'), Path('/usr/lib/sendmail')]
    def baseline():
        require(socket.gethostname() == host and Path('/proc/sys/kernel/random/boot_id').read_text().strip()
                == boot, 'identity')
        require(output('systemctl', 'is-active', 'keepalived', 'caddy', 'pihole-FTL', 'unbound')
                .splitlines() == ['active'] * 4, 'service')
        require(not output('ss', '-Hlnt', 'sport = :25 or sport = :8025'), 'listener')
        require(not os.path.lexists('/usr/sbin/policy-rc.d'), 'policy present')
        require(not output('dpkg', '--audit') and not output('dpkg', '-V', 'msmtp'), 'package state')
        for name, expected in [('/etc/msmtprc', config), ('/etc/aliases', aliases)]:
            require(hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected, name)
        check_routes()

    baseline()
    if mode != 'verify':
        for link in links:
            require(not output('dpkg-divert', '--list', str(link)), 'diversion')
            if host == 'j1-svpihole0' and link == links[1]:
                require(not os.path.lexists(link), 'unexpected link')
                print(link, 'absent')
                continue
            info = link.lstat()
            print(link, os.readlink(link), info.st_uid, info.st_gid, oct(info.st_mode), info.st_mtime_ns)
            require(info.st_uid == info.st_gid == 0 and os.readlink(link) == '/usr/bin/msmtp', 'link drift')
        require(output('systemctl', 'show', 'msmtpd.service', '-p', 'LoadState', '--value') == 'not-found'
                and not any(os.path.lexists(p) for p in ('/etc/default/msmtpd', '/etc/init.d/msmtpd',
                '/etc/msmtpd.conf', '/etc/systemd/system/msmtpd.service.d')), 'daemon configuration')
        require(subprocess.run(['getent','passwd','msmtpd'],stdout=subprocess.DEVNULL).returncode == 2,
                'daemon account')
        require(not set(output('ps', '-eo', 'comm').splitlines()).intersection(
            ('apt', 'apt-get', 'unattended-upgr', 'dpkg', 'needrestart', 'msmtp', 'sendmail')), 'busy')
        spec = 'msmtp-mta=' + version
        plan = output('apt-get', '-s', '--no-install-recommends', 'install', spec)
        require([line.split()[:2] for line in plan.splitlines() if line.startswith(('Inst ', 'Conf ', 'Remv '))]
                == [['Inst', 'msmtp-mta'], ['Conf', 'msmtp-mta']], 'package plan')
        require('SHA256: ' + digest in output('apt-cache', 'show', spec).splitlines(), 'archive index')
        print('preflight passed', flush=True)
        if mode == 'check':
            return
        with tempfile.TemporaryDirectory(dir='/var/cache/apt/archives') as tmp:
            os.chown(tmp, int(output('id', '-u', '_apt')), 0)
            subprocess.run(['apt-get','-o','Acquire::Retries=0','-o','Acquire::http::Timeout=15',
                            'download',spec],cwd=tmp,check=True,timeout=60)
            package, = Path(tmp).glob('*.deb')
            require(stat.S_ISREG(package.lstat().st_mode), 'download type')
            archive = package.read_bytes()
            require(hashlib.sha256(archive).hexdigest() == digest, 'download')
            with tempfile.TemporaryDirectory() as protected:
                reviewed = Path(protected) / 'msmtp-mta.deb'
                reviewed.write_bytes(archive)
                main(host, boot, 'check', version, digest, policy, config, aliases)
                print('verified archive; starting guarded installation', flush=True)
                install(reviewed, guard)
    baseline()
    require(output('dpkg-query', '-W', '-f=${Status} ${Version} ${Architecture}', 'msmtp-mta')
            == 'install ok installed ' + version + ' arm64' and not output('dpkg', '-V', 'msmtp-mta'),
            'package acceptance')
    for link in links:
        require(link.is_symlink() and link.resolve(strict=True) == Path('/usr/bin/msmtp')
                and output('dpkg-query','-S',str(link)) == 'msmtp-mta: ' + str(link), 'link owner')
    require(output('systemctl','show','msmtpd.service','-p','ActiveState','--value') == 'inactive'
            and output('systemctl','show','msmtpd.service','-p','UnitFileState','--value') == 'disabled',
            'daemon state')
    print('package, guard removal, links, routes and services verified')


if __name__ == '__main__':
    main(*sys.argv[1:])
