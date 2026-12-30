"""Run the reviewed pilot release as the rootless service account."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import selectors
import select
import subprocess
import sys
import tempfile
import time

from release_transaction import ReleaseBackup, record, update

HOME = Path('/var/lib/nautobot')
RUNTIME = HOME/'protection/runtime'
UNITS = HOME/'.config/containers/systemd'
HERE = Path(__file__).resolve().parent
ROLES = ('web', 'worker', 'scheduler')
TIMERS = ('protection', 'protection-freshness', 'protection-notification', 'release-check')


def run_probe(root, mode, argv, data, secrets, timeout=1210):
    """Save the failed probe before cleanup, without argv, environment or input."""
    limit = 4 * 1024**2

    def detail(raw):
        for value in secrets:
            if value:
                raw = raw.replace(value, b'[redacted]')
        raw = re.sub(rb'(?im)^.*(?:password|secret|token|authorization|cookie|://|^RELEASE=).*$',
                     b'[redacted line]', raw)
        return raw[-8192:].decode('utf8', 'replace'), len(raw) > 8192

    start = time.monotonic()
    code = None
    # Limit only the two pipes. RLIMIT_FSIZE also caps Podman's own files.
    output, errors = bytearray(), bytearray()
    exceeded = False
    try:
        with subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, cwd='/') as process, selectors.DefaultSelector() as streams:
            try:
                streams.register(process.stdout, selectors.EVENT_READ, output)
                streams.register(process.stderr, selectors.EVENT_READ, errors)
                try:
                    process.stdin.write(data)
                    process.stdin.close()
                except BrokenPipeError:
                    pass
                while streams.get_map():
                    ready = streams.select(max(0, start+timeout-time.monotonic()))
                    if not ready or time.monotonic() >= start+timeout:
                        raise subprocess.TimeoutExpired(argv, timeout)
                    for key, _ in ready:
                        chunk = os.read(key.fd, 65536)
                        if not chunk:
                            streams.unregister(key.fd)
                            continue
                        key.data.extend(chunk)
                        if len(key.data) >= limit:
                            exceeded = True
                            del key.data[:-8192]
                code = process.wait(timeout=max(0, start+timeout-time.monotonic()))
            finally:
                if process.poll() is None:
                    process.kill()
        if code == 0 and not exceeded:
            return bytes(output)
        reason = 'exit' if code else 'output_limit'
    except subprocess.TimeoutExpired:
        reason = 'timeout'
    except OSError as exc:
        reason = 'native_errno_' + str(exc.errno)
    stdout, clipped_out = detail(bytes(output))
    stderr, clipped_err = detail(bytes(errors))
    steps = re.findall(rb'^release-step=(pip_check|dns_check|post_upgrade|migration_check)$',
                       errors, re.MULTILINE)
    record(root, 'probe_'+mode, reason=reason, exit_status=code, expected_exit_status=0,
           elapsed_seconds=time.monotonic()-start, stdout=stdout, stderr=stderr,
           step=steps[-1].decode() if steps else 'probe',
           truncated=clipped_out or clipped_err or exceeded)
    raise RuntimeError('release probe failed: '+mode+' '+reason)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    require(path.resolve() == path and path.is_file() and path.stat().st_size < 1048576, 'source')
    return path.read_bytes()


def check_files(directory, hashes):
    for name, expected in hashes.items():
        require(not Path(name).is_absolute() and '..' not in Path(name).parts
                and digest(read(directory/name)) == expected, 'input drift')


def changes(binding, cfg, candidate, metadata, units=UNITS):
    """Derive only image lines, corresponding capture hashes and release metadata."""
    old = json.loads(read(Path(cfg['metadata_files']['qualified-image.json']['path'])))
    new = json.loads(metadata['qualified-image.json'])
    require(new['image_id'] == candidate['image_id']
            and new['reference'] == 'localhost/nautobot-homelab@'+candidate['oci_manifest_digest']
            and new['archive_sha256'] == candidate['archive_sha256'], 'image metadata')
    refreshed = json.loads(read(binding))
    require(refreshed == cfg and set(metadata) == set(cfg['metadata_files']), 'binding drift')
    result = {}
    for role in (*ROLES, 'migration'):
        path = units/('nautobot-'+role+'.container')
        before = read(path)
        line = ('Image='+old['reference']+'\n').encode()
        require(digest(before) == cfg['artifact_sha256'][str(path)] and before.count(line) == 1
                and before.count(b'Image=') == 1, 'quadlet drift')
        after = before.replace(line, ('Image='+new['reference']+'\n').encode())
        refreshed['artifact_sha256'][str(path)] = digest(after)
        result[path] = before, after
    for role in ROLES:
        require(cfg['image_ids'][role].removeprefix('sha256:') == old['image_id'].removeprefix('sha256:'), 'old image')
        refreshed['image_ids'][role] = candidate['image_id'].removeprefix('sha256:')
    refreshed['versions'] = candidate['versions']
    for name, data in metadata.items():
        item = refreshed['metadata_files'][name]
        path = binding.parent/'metadata'/name
        before = read(path)
        require(str(path) == item['path'] and digest(before) == item['sha256'], 'metadata drift')
        result[path] = before, data
        item['sha256'] = digest(data)
    result[binding] = read(binding), (json.dumps(refreshed, sort_keys=True)+'\n').encode()
    return result


def install(files, forward, guard):
    for path, pair in files.items():
        guard()
        expected, target = pair if forward else pair[::-1]
        current = read(path)
        if not forward and current == target:
            continue
        require(current == expected and path.stat().st_mode & 0o777 == 0o600
                and path.stat().st_uid == os.getuid(), 'installation drift')
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
            out.write(target)
            out.flush()
            os.fsync(out.fileno())
        try:
            require(read(path) == expected, 'concurrent edit')
            os.replace(out.name, path)
            fd = os.open(path.parent, os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        finally:
            Path(out.name).unlink(missing_ok=True)
        require(read(path) == target, 'installation failed')


class Release(ReleaseBackup):
    network = 'nautobot-private'
    redis_secret = 'nautobot-redis-config'

    def timers(self):
        rows = {}
        for name in TIMERS:
            unit = 'nautobot-'+name+'.timer'
            row = dict(x.split('=', 1) for x in self.node.system(
                ['show', unit, '-p', 'ActiveState,UnitFileState,FragmentPath,NeedDaemonReload,InvocationID']
            ).decode().splitlines())
            require(row['ActiveState'] == 'active' and row['UnitFileState'] == 'enabled'
                    and row['NeedDaemonReload'] == 'no', 'timer state')
            rows[name] = [row['InvocationID'], digest(Path(row['FragmentPath']).read_bytes())]
        return rows

    def continuity(self):
        require(self.timers() == self.initial_timers, 'timer or boot changed')
        self.data_services()

    def data_services(self):
        require(self.boot == Path('/proc/sys/kernel/random/boot_id').read_text().strip(), 'boot changed')
        states = self.node.states()
        for role in ('postgresql', 'redis'):
            key = 'nautobot-'+role+'.service'
            require(states[key] == self.before['services'][key], 'data service changed')

    def assert_fenced(self):
        super().assert_fenced()
        self.data_services()
        if getattr(self, 'partially_drained', True):
            return
        for path in ('/proc/net/tcp', '/proc/net/tcp6'):
            for row in Path(path).read_text().splitlines()[1:]:
                fields = row.split()
                require(fields[3] != '0A' or int(fields[1].split(':')[1], 16) != 8080, 'web listener remains')

    def sample(self):
        require(not (HERE/'monitor-failure.json').exists(), 'monitor failed')
        sample = json.loads(read(HERE/'sample.json'))
        require(sample['boot'] == self.boot and 0 <= time.monotonic()-sample['start'] <= 15, 'monitor gap')
        return sample

    def observe(self):
        self.continuity()
        require(time.time() < self.op['cutoff'], 'recovery reserve')
        self.sample()
        # A fresh controller response is required at each forward boundary.
        token = os.urandom(12).hex()
        print('observe '+token, flush=True)
        require(select.select([sys.stdin], [], [], 15)[0] and sys.stdin.readline().strip() == token,
                'observer unavailable')

    def admit(self):
        self.boot = self.admission['boot_id']
        self.initial_timers = self.timers()
        require(self.admission['next_trigger'] > self.op['cutoff']+3600, 'backup overlap')
        for unit in ('nautobot-release-check', 'nautobot-protection-freshness'):
            require(self.node.system(['show', unit+'.service', '-p', 'ActiveState', '--value']).strip() == b'inactive',
                    'concurrent maintenance')
            trigger = self.node.system(['show', unit+'.timer', '-p', 'NextElapseUSecRealtime', '--value']).decode().strip()
            require(float(self.node.bounded(['/usr/bin/date', '--date', trigger, '+%s'])) > self.op['cutoff']+3600,
                    'timer overlap')
        self.sample()
        require(time.time()+5400 <= self.op['cutoff'], 'late admission')
        self.prepare()
        self.before = self.node.load(self.root/'recurring-before.json')
        require(self.before['boot_id'] == self.boot, 'admission boot')
        check_files(RUNTIME, self.op['runtime'])
        for role, state in self.admission['services'].items():
            require(self.before['services']['nautobot-'+role+'.service']['InvocationID'] == state['InvocationID'],
                    'service changed')
        self.observe()
        self.files = changes(self.binding, self.cfg, self.op['candidate'],
                             {name: read(HERE/name) for name in self.cfg['metadata_files']})
        for path, (old, _) in self.files.items():
            with (self.root/('original-'+path.name)).open('xb') as out:
                out.write(old)
                out.flush()
                os.fsync(out.fileno())
        archive = Path(self.op['archive'])
        with archive.open('rb') as stream:
            require(archive.resolve() == archive and hashlib.file_digest(stream, 'sha256').hexdigest()
                    == self.op['candidate']['archive_sha256'], 'archive')
        candidate = self.op['candidate']
        run_probe(self.root, 'image_load', ['/usr/bin/podman', 'load', '--input', str(archive)],
                  b'', [], timeout=420)
        pin = candidate['image_id'].removeprefix('sha256:')
        self.node.pod(['tag', pin, 'localhost/nautobot-homelab:'+self.op['token']])
        ref = 'localhost/nautobot-homelab@'+candidate['oci_manifest_digest']
        image, = json.loads(self.node.pod(['image', 'inspect', ref]))
        require(image['Id'].removeprefix('sha256:') == pin and image['Architecture'] == 'arm64'
                and image['Os'] == 'linux' and image['Digest'] == candidate['oci_manifest_digest']
                and ref in image['RepoDigests'], 'loaded image')
        self.observe()
        record(self.root, 'admitted', timers=self.initial_timers, boot=self.boot, sample=self.sample())

    def helpers(self):
        return self.node.pod(['ps', '-aq', '--no-trunc', '--filter', 'label=nautobot.release='+self.op['token']]).decode().split()

    def cleanup(self):
        ids = self.helpers()
        require(len(ids) <= 2 and all(re.fullmatch('[0-9a-f]{64}', i) for i in ids), 'helper scope')
        owned = {}
        for ident in ids:
            actual = self.node.pod(['inspect', '--format', '{{.Name}}', ident]).decode().strip().lstrip('/')
            role = actual.removeprefix(self.op['token']+'-')
            require(role in ('app','broker') and actual == self.op['token']+'-'+role and role not in owned,
                    'unexpected helper')
            owned[role] = ident
        for role in ('app', 'broker'):
            if role in owned:
                self.node.pod(['rm', '--force', '--volumes', owned[role]], timeout=60)
        require(not self.helpers(), 'helper residue')

    def probe(self, mode):
        self.assert_fenced()
        self.node.stopped()
        prefix = self.op['token']
        require(not self.helpers(), 'existing helper')
        base = ['run', '--pull=never', '--http-proxy=false', '--label', 'nautobot.release='+prefix,
                '--log-driver=none', '--timeout', '1200', '--pids-limit=256', '--cpus=2']
        image = (self.op['candidate']['image_id'] if mode in ('migrate', 'candidate')
                 else self.cfg['image_ids']['web']).removeprefix('sha256:')
        try:
            broker = ['/usr/bin/podman', *base, '-d', '--name', prefix+'-broker', '--network='+self.network,
                '--memory=512m', '--memory-swap=512m', '--tmpfs=/data:rw,size=64m,mode=1777',
                '--secret='+self.redis_secret+',type=mount,target=redis.conf,uid=999,gid=999,mode=0400',
                self.cfg['image_ids']['redis'], 'redis-server', '/run/secrets/redis.conf',
                '--bind', '127.0.0.1', '--appendonly', 'no', '--save', '']
            run_probe(self.root, 'broker_'+mode, broker, b'', [], timeout=30)
            args = base+['-i', '--name', prefix+'-app', '--network=container:'+prefix+'-broker',
                '--tmpfs=/prom_cache:rw,size=16m,mode=1777,noexec,nosuid,nodev',
                '-e', 'PROMETHEUS_MULTIPROC_DIR=/prom_cache', '-e', 'prometheus_multiproc_dir=/prom_cache',
                '--user=999:999', '--memory=1536m', '--memory-swap=1536m', '--read-only',
                '--cap-drop=all', '--security-opt=no-new-privileges', '--env-file', str(HOME/'runtime/web.env'),
                '-e', 'NAUTOBOT_REDIS_HOST=127.0.0.1', '-e', 'PYTHONDONTWRITEBYTECODE=1',
                '-e', 'NAUTOBOT_CONFIG=/opt/nautobot/nautobot_config.py',
                '-v', str(HOME/'runtime/nautobot_config.py')+':/opt/nautobot/nautobot_config.py:ro',
                '-v', str(HOME/'runtime/startup-job.py')+':/opt/nautobot/jobs/startup_readiness.py:ro']
            for name in ('release_probe.py', 'server_inventory.py', 'startup-job-probe.py', 'recovery_probe.py', 'inventory.csv'):
                args += ['-v', str(HERE/name)+':/release/'+name+':ro']
            for path in ('/tmp', '/opt/nautobot/git', '/opt/nautobot/static', '/opt/nautobot/media'):
                args += ['--tmpfs', path+':rw,size=256m,mode=1777']
            secrets = [self.password.strip()]
            for line in read(HOME/'runtime/web.env').splitlines():
                key, _, value = line.partition(b'=')
                if re.search(rb'PASSWORD|SECRET|TOKEN|KEY|URL', key, re.I):
                    secrets.append(value.strip(b" '\""))
            command = ['/usr/bin/podman', *args, '--entrypoint=python3', image, '/release/release_probe.py', mode]
            output = run_probe(self.root, mode, command,
                               self.password if mode in ('candidate','predecessor') else b'', secrets)
            if mode != 'migrate':
                result, = [json.loads(line[8:]) for line in output.splitlines() if line.startswith(b'RELEASE=')]
                require(result['versions'] == (self.op['candidate'] if mode == 'candidate' else self.cfg)['versions'],
                        'package drift')
                return result['inventory']
        finally:
            self.cleanup()
            self.node.stopped()

    def capture(self):
        self.observe()
        self.inventory = self.probe('baseline')
        self.observe()
        budget = self.node.load(self.root/'application-backup.json')['timeout_seconds']
        require(time.time()+budget <= self.op['cutoff'], 'capture would consume recovery reserve')
        point = super().capture()
        self.observe()
        return point

    def migrate(self):
        self.probe('migrate')
        self.observe()

    def stop_candidate(self):
        self.cleanup()
        self.node.stopped()
        install(self.files, False, self.assert_fenced)
        self.node.system(['daemon-reload'])

    def verify(self, release):
        self.continuity()
        if self.partially_drained:
            require(release == 'predecessor' and not (self.root/'migration_started.json').exists(), 'partial drain')
            self.verify_partial()
            states = self.node.states()
            for role in ROLES:
                name = 'nautobot-'+role+'.service'
                require(states[name]['ActiveState'] == 'inactive'
                        or states[name] == self.before['services'][name], 'uncertain writer state')
            self.node.capture.reviewed_files(self.cfg['artifact_sha256'])
            require(self.node.binding(self.binding) == self.cfg, 'binding drift')
            return
        self.node.stopped()
        require(not self.helpers(), 'helper residue')
        if release == 'candidate':
            self.observe()
        if (self.root/'migration_started.json').exists():
            require(self.probe(release) == self.inventory, 'data changed')
        require(self.node.media_directories() == self.before['media'], 'media drift')
        if release == 'candidate':
            self.observe()
            install(self.files, True, self.assert_fenced)
            self.node.system(['daemon-reload'])
            self.observe()
        cfg = self.node.binding(self.binding)
        self.node.capture.reviewed_files(cfg['artifact_sha256'])
        for path, pair in self.files.items():
            require(read(path) == pair[int(release == 'candidate')], 'release readback')
        self.logical.probe(self.node.pod, cfg['image_ids']['web'])
        self.continuity()
        if release == 'candidate':
            self.observe()

    def verify_serving(self, release):
        self.node.wait_healthy()
        self.continuity()
        for role in ROLES:
            state = self.node.system(['show', 'nautobot-'+role+'.service', '-p', 'NRestarts', '--value'])
            require(state.strip() == b'0', 'writer restarted')
        versions = json.loads(self.node.pod(['exec','nautobot-web','python3','-c',
            "import importlib.metadata as m,json;print(json.dumps({p:m.version(p) for p in ('nautobot','nautobot-dns-models')}))"]))
        require(versions == (self.op['candidate'] if release == 'candidate' else self.cfg)['versions'], 'serving versions')
        cfg = self.node.binding(self.binding)
        for role, image in cfg['image_ids'].items():
            actual = self.node.pod(['inspect', '--format', '{{.Image}}', 'nautobot-'+role]).decode().strip()
            require(actual.removeprefix('sha256:') == image.removeprefix('sha256:'), 'serving image')
        require(not self.helpers(), 'cleanup incomplete')
        record(self.root, 'readback', timers=self.timers(), release=release, sample=self.sample())


def main(folder, expected):
    os.umask(0o077)
    raw = read(folder/'manifest.json')
    require(digest(raw) == expected, 'bundle')
    check_files(folder, json.loads(raw))
    op = json.loads(read(folder/'operation.json'))
    require(re.fullmatch('nautobot-release-[a-f0-9]{24}', op['token']) and folder.name == op['token'], 'operation')
    check_files(RUNTIME, op['runtime'])
    sys.path.insert(0, str(RUNTIME/'scripts'))
    import recurring_node as node
    import recurring_logical as logical
    spec = importlib.util.spec_from_file_location('producer', RUNTIME/'scripts/application-backup.py')
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    root = HOME/'protection/staging'/('nautobot-recurring.'+op['token'])
    root.mkdir(mode=0o700)
    service = Release(root, RUNTIME/'binding.json', node, producer, logical)
    service.op = op
    service.admission = json.loads(read(folder/'admission.json'))
    require(select.select([sys.stdin], [], [], 20)[0], 'credential unavailable')
    service.password = sys.stdin.buffer.readline(66)
    require(re.fullmatch(b'[a-f0-9]{64}\n', service.password), 'credential')
    try:
        update(root, service)
    except Exception as error:
        if not (root/'fencing.json').exists():
            record(root, 'admission_failed', failure=type(error).__name__)
        raise
    finally:
        # Persist the decision on the node even if the controller disconnected.
        emit_result(root)


def emit_result(root):
    for name in ('manual_intervention', 'reconcile_writes', 'serving', 'upgrade_failed', 'admission_failed', 'attempt'):
        path = root/(name+'.json')
        if path.exists():
            result = json.loads(read(path))
            result['receipts'] = {key: json.loads(read(root/(key+'.json'))) for key in (
                'admitted', 'stop_scheduler', 'stop_web', 'stop_worker', 'checkpoint', 'migration_started', 'candidate_verified',
                'upgrade_failed', 'capture-failure', 'application-capture-result', 'data_recovered', 'predecessor_verified', 'opening',
                'probe_image_load', 'probe_broker_baseline', 'probe_broker_migrate',
                'probe_broker_candidate', 'probe_broker_predecessor',
                'probe_baseline', 'probe_migrate', 'probe_candidate', 'probe_predecessor',
                'readback') if (root/(key+'.json')).is_file()}
            print(json.dumps(result), flush=True)
            break


if __name__ == '__main__':
    main(HERE, sys.argv[1])
