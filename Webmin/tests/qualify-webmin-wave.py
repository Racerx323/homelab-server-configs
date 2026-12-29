"""Run only against disposable local Podman instances. No live owner or secrets."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_webmin_renew import Controller, controller
from renew_existing import LEGACY


class Lab:
    def __init__(self, package, anchor):
        self.package = package
        self.anchor = anchor
        self.container = None

    def close(self):
        if self.container:
            subprocess.run(['podman', 'stop', '-t', '3', self.container], check=True, timeout=25)
            self.container = None

    def run(self, *args, data=b''):
        return subprocess.check_output(['podman', 'exec', '-i', self.container, *args], input=data, timeout=100, stderr=subprocess.STDOUT)

    def helper(self, action, request=None):
        return self.run('python3', '-IB', '/usr/local/libexec/fleet/webmin_tls.py', action,
                        data=json.dumps(request).encode()).strip()

    def stage(self, row):
        host = row["host"]
        self.close()
        print(host, 'starting disposable lab', flush=True)
        self.container = subprocess.check_output([
            'podman', 'run', '-d', '--systemd=always', '--cgroupns=private', '--network=none', '--pull=never',
            '--rm', '--hostname', host, '--cap-add=NET_ADMIN', '-e', 'W014_LAB=yes', '-e', 'W015_STAGE=yes',
            '-v', f'{controller.ROOT}:/work/Webmin:ro', '-v', f'{self.package}:/webmin.deb:ro',
            '-v', f'{self.anchor}:/wave.crt:ro',
            '--entrypoint', '/lib/systemd/systemd', 'localhost/munin-master-validation:bookworm'],
            text=True, timeout=30).strip()
        self.run('python3', '-IB', '/work/Webmin/tests/qualify-webmin-fleet.py')
        state = json.loads(self.helper('inspect'))
        self.files = ['/etc/webmin/miniserv.users', '/etc/webmin/package-updates/config', '/etc/webmin/config']
        self.original = self.run('sha256sum', *self.files)
        assert state['baseline'] == hashlib.sha256(self.run('cat', '/etc/webmin/miniserv.conf')).hexdigest()
        assert state['host'] == host and state['policy'] == json.loads(
            (controller.ROOT / 'configs/profiles' / (host + '-lan-https.json')).read_bytes())
        row.update(boot=state['boot'], baseline=state['baseline'])
        return True

    def send(self, row, req):
        self.request = {k: req[k] for k in ('identity', 'boot', 'baseline', 'host')}
        return self.helper('install', req).decode()

    def exercise(self, row, identity, outcome):
        assert outcome == "installed"
        self.run('systemctl', 'start', 'webmin')
        self.run('systemctl', 'is-active', 'webmin')
        self.helper('running')
        self.run('python3', '-IB', '/work/Webmin/tests/qualify-webmin-fleet.py', 'access')
        assert self.run('systemctl', 'show', 'webmin', '-p', 'NRestarts', '--value').strip() == b'0'
        assert identity.encode() in self.run('grep', '^certfile=', '/etc/webmin/miniserv.conf')
        assert self.run('sha256sum', *self.files) == self.original
        self.run('systemctl', 'stop', 'webmin')
        if row['host'] in LEGACY:
            import ssl
            pem = self.run('cat', '/etc/webmin/miniserv.cert').decode()
            previous = hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest()
            assert previous != identity
            try:
                self.helper('restore-legacy', dict(self.request, previous='0'*64))
            except subprocess.CalledProcessError as error:
                assert b'legacy credential drift' in error.output
            else:
                raise AssertionError('accepted wrong recovery leaf')
            assert identity.encode() in self.run('grep', '^certfile=', '/etc/webmin/miniserv.conf')
            assert self.helper('restore-legacy', dict(self.request, previous=previous)) == b'restored'
            self.run('systemctl', 'start', 'webmin')
            self.helper('running')
            self.run('python3', '-IB', '/work/Webmin/tests/qualify-webmin-fleet.py', 'access')
            assert previous.encode() in self.run('grep', '^certfile=', '/etc/webmin/miniserv.conf')
            assert self.run('sha256sum', *self.files) == self.original
            print(row['host'], 'prior HTTPS restored on both families', flush=True)
            return True
        assert self.helper('restore-held', self.request) == b'restored-held'
        assert json.loads(self.helper('inspect'))['baseline'] == row['baseline']
        self.run('systemctl', 'start', 'webmin')
        assert self.run('systemctl', 'show', 'webmin', '-p', 'Result', '--value').strip() == b'exec-condition'
        assert not self.run('ss', '-Hlnut', 'sport = :10000')
        assert self.run('sha256sum', *self.files) == self.original
        print(row['host'], 'TLS, protected files and guarded first-migration recovery passed', flush=True)
        return True


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2 or os.getuid() == 0:
        raise SystemExit('require rootless Podman, assertions and a local Webmin package')
    package = Path(sys.argv[1]).resolve(strict=True)
    assert hashlib.sha256(package.read_bytes()).hexdigest() == json.loads(
        (controller.ROOT / 'configs/installation-assets.json').read_bytes())['sha256']
    fixture = Controller()
    try:
        fixture.setUp()
        lab = Lab(package, os.environ['SSL_CERT_FILE'])
        try:
            assert [r['host'] for r in fixture.rows] == list(controller.DESTINATIONS)
            controller.wave(fixture.plan, lambda _: True, lab.stage, lab.exercise,
                            get=fixture.values.__getitem__, send=lab.send)
        finally:
            lab.close()
    finally:
        fixture.doCleanups()
