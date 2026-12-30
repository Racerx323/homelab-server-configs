"""Release checkpoint and conditional recovery. Never use the scheduled restart guard."""
from dataclasses import asdict, dataclass
import json
import os
import re
from pathlib import Path
import time


@dataclass(frozen=True)
class Checkpoint:
    checkpoint_id: str
    storage: str
    reference: str
    sections: tuple
    previous: tuple


def verify_checkpoint(root, producer, logical):
    """Bind recovery to this attempt's private local capture, never a remote snapshot."""
    spec = json.loads((root/'application-backup.json').read_text())
    producer.validate(spec)
    receipt = root/'application-capture-result.json'
    producer.protected(receipt)
    if receipt.stat().st_size >= producer.LIMIT:
        raise ValueError('checkpoint receipt limit')
    result = json.loads(receipt.read_text())
    if 'failure_class' in result:
        phase = result.get('phase')
        if phase not in {'capture_'+k for k in producer.SECTIONS}:
            phase = 'preparation'
        reason = result.get('reason')
        if reason not in ('command_timeout', 'backup_deadline', 'output_limit', 'capture_capacity',
                          'command_failed', 'not_custom_format', 'empty_capture', 'source_mount',
                          *('capture_failed_'+k for k in producer.SECTIONS)):
            reason = 'see private producer receipt'
        raise ValueError(f'checkpoint failed during {phase} ({reason})')
    if (result.get('mode') != 'capture' or result.get('upload_attempted') is not False
            or result.get('snapshot_id') is not None or result.get('operation_id') != spec['operation_id']
            or (root/'application-upload-attempt.json').exists()
            or (root/'application-backup-result.json').exists()):
        raise ValueError('checkpoint incomplete')
    verified = producer.verified_capture(root, spec)
    if verified != result:
        raise ValueError('checkpoint receipt changed')
    hashes = verified['content_sha256']
    logical.verify_retained(root, spec, hashes)
    previous = json.loads((root/'recurring-before.json').read_text())['images']
    if set(previous) != {'web','worker','scheduler','redis','postgresql'}:
        raise ValueError('checkpoint image membership')
    return Checkpoint(producer.digest(receipt), 'local', producer.digest(root/'logical-reference.json'),
                      tuple(sorted(hashes.items())), tuple(sorted(previous.items())))


def capture(root, node, producer, logical):
    """Consume a fresh recurring preparation under the upgrade's writer lock."""
    if any((root/name).exists() for name in ('application-backup-started.json', 'payload',
                                            'application-capture-requested.json', 'application-capture-result.json')):
        raise ValueError('capture already attempted')
    sources = {'password':'source-password', 'credentials.json':'source-credentials.json'}
    try:
        node.stopped()
        spec = node.load(root/'application-backup.json')
        for name, src in sources.items():
            producer.protected(root/src)
            os.link(root/src, root/name, follow_symlinks=False)
        producer.run(root, spec, phase='capture')
        node.stopped()
        return verify_checkpoint(root, producer, logical)
    finally:
        for name, src in sources.items():
            original = root/src
            if original.exists():
                producer.protected(original)
                if (root/name).exists() and os.path.samefile(root/name, original):
                    (root/name).unlink()
                original.unlink()


def record(root, phase, **fields):
    data = json.dumps(dict(phase=phase, at=time.time(), **fields), sort_keys=True).encode()
    fd = os.open(root/(phase+'.json'), os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    fd = os.open(root, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def update(root, service):
    """Hold the exclusive lease through the first post-open observations."""
    with service.lease():
        record(root, 'attempt')
        service.admit()
        point = None
        mutation = False
        service.partially_drained = True
        service.block_writes()
        try:
            service.drain_and_stop()
            service.partially_drained = False
            service.assert_fenced()
            point = service.capture()
            if not isinstance(point, Checkpoint):
                raise ValueError('checkpoint not verified')
            record(root, 'checkpoint', **asdict(point))
            service.assert_fenced()
            record(root, 'migration_started')
            mutation = True
            service.migrate()
            service.verify('candidate')
            service.assert_fenced()
            record(root, 'candidate_verified')
        except Exception as failure:
            # Even when logging fails, attempt covered recovery immediately.
            try:
                record(root, 'upgrade_failed', failure=type(failure).__name__)
            finally:
                try:
                    if mutation:
                        service.assert_fenced()
                        service.stop_candidate()
                        if service.verify_checkpoint() != point:
                            raise RuntimeError('recovery point changed')
                        service.restore(point)
                    service.verify('predecessor')
                    if mutation or not service.partially_drained:
                        service.assert_fenced()
                    record(root, 'predecessor_verified')
                except Exception:
                    record(root, 'manual_intervention')
                    raise
                reopen(root, service, 'predecessor')
            raise
        reopen(root, service, 'candidate')


def reopen(root, service, release):
    # Beyond this boundary, new writes may exist. Never restore automatically.
    record(root, 'opening', release=release)
    try:
        service.open_writes(release)
        service.verify_serving(release)
    except Exception:
        record(root, 'reconcile_writes', release=release)
        raise
    record(root, 'serving', release=release)


class ReleaseBackup:
    """Use the installed backup binding without arming its timed writer restart."""

    def __init__(self, root, binding, node, producer, logical):
        self.root, self.binding = root, binding
        self.node, self.producer, self.logical = node, producer, logical
        self.cfg = node.binding(binding)
        if self.cfg.get('logical_reference') is not True or not self.cfg.get('upload_enabled', True):
            raise ValueError('release requires protected logical backup')
        self.supervisor = node.Supervisor(Path(self.cfg['supervisor_configuration']))
        if root.parent != Path(self.supervisor.config['staging_directory']):
            raise ValueError('wrong release staging directory')

    def lease(self):
        from contextlib import ExitStack
        from recurring_protection import lock
        scope = ExitStack()
        try:
            state = self.supervisor.state_dir
            for name in ('run.lock', 'recovery.lock'):
                scope.enter_context(lock(state/name, blocking=False))
            if self.supervisor.state()['phase'] not in ('idle', 'complete'):
                raise ValueError('unresolved backup state')
            self._lease = scope
            return scope
        except BaseException:
            scope.close()
            raise

    def clear_sources(self):
        for name in ('source-password', 'source-credentials.json'):
            source = self.root/name
            if source.exists():
                self.producer.protected(source)
                source.unlink()

    def prepare(self):
        if set(p.name for p in self.root.iterdir()) != {'attempt.json'}:
            raise ValueError('release staging already used')
        self._lease.callback(self.clear_sources)
        self.node.prepare(self.binding, self.cfg, self.root)

    roles = ('scheduler', 'web', 'worker')

    def writer_units(self):
        return ['nautobot-'+role+'.service' for role in self.roles]

    unit_directory = Path('/var/lib/nautobot/.config/systemd/user')

    def writer_state(self, role):
        name = 'nautobot-'+role
        raw = self.node.system(['show', name+'.service', '-p',
            'LoadState,ActiveState,SubState,Result,MainPID,ControlPID,InvocationID,ExecStop'])
        row = dict(line.split('=', 1) for line in raw.decode().splitlines())
        ids = self.node.pod(['ps', '-aq', '--no-trunc', '--filter', 'name=^'+name+'$']).decode().split()
        if len(ids) > 1 or any(not re.fullmatch('[a-f0-9]{64}', i) for i in ids):
            raise ValueError('writer container identity')
        return row, ids

    def block_writes(self):
        # Reloading a mask on an active Quadlet discards its Podman ExecStop.
        # Reserve override names now. Install masks only on quiescent units.
        parent = self.unit_directory
        self.masks = [parent/name for name in self.writer_units()]
        if parent.resolve() != parent or any(os.path.lexists(p) for p in self.masks):
            raise ValueError('existing writer override')
        self.boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
        if self.boot != self.node.load(self.root/'recurring-before.json')['boot_id']:
            raise ValueError('boot changed')
        self.partially_drained = True
        self.original_writers = {}
        for role in self.roles:
            row, ids = self.writer_state(role)
            if (row['LoadState'] != 'loaded' or row['ActiveState'] != 'active'
                    or row['SubState'] != 'running' or row['Result'] != 'success'
                    or not row['InvocationID'] or len(ids) != 1 or 'podman' not in row['ExecStop']):
                raise ValueError('writer stop unavailable')
            self.original_writers[role] = (row['InvocationID'], ids[0])
        record(self.root, 'fencing', units=self.writer_units(), writers=self.original_writers)

    def check_stopped(self, role, *, receipt=False):
        row, ids = self.writer_state(role)
        if receipt:
            record(self.root, 'stop_'+role, active=row['ActiveState'], result=row['Result'],
                   substate=row['SubState'], containers=ids)
        if (row['ActiveState'] != 'inactive' or row['SubState'] != 'dead'
                or row['Result'] != 'success' or row['MainPID'] != '0'
                or row['ControlPID'] != '0' or ids):
            raise ValueError('writer stop unconfirmed: '+role)

    def stop_writer(self, role):
        row, ids = self.writer_state(role)
        if (Path('/proc/sys/kernel/random/boot_id').read_text().strip() != self.boot
                or row['LoadState'] != 'loaded' or row['ActiveState'] != 'active'
                or 'podman' not in row['ExecStop'] or len(ids) != 1
                or (row['InvocationID'], ids[0]) != self.original_writers[role]):
            raise ValueError('writer changed before stop')
        try:
            self.node.system(['stop', 'nautobot-'+role+'.service'], timeout=120)
        finally:
            self.check_stopped(role, receipt=True)

    def assert_fenced(self):
        if Path('/proc/sys/kernel/random/boot_id').read_text().strip() != self.boot:
            raise ValueError('boot changed')
        for path in self.masks:
            if not path.is_symlink() or os.readlink(path) != '/dev/null':
                raise ValueError('startup block changed')
        states = self.node.system(['show', '--property=LoadState', '--value', *self.writer_units()])
        if states.split() != [b'masked']*len(self.roles):
            raise ValueError('writer start possible')

    def open_writes(self, release):
        if self.partially_drained:
            if release != 'predecessor' or (self.root/'migration_started.json').exists():
                raise ValueError('partial drain')
            self.verify_partial()
        else:
            self.assert_fenced()
            self.node.stopped()
            self.node.system(['unmask', *self.writer_units()])
            self.node.system(['daemon-reload'])
        if any(os.path.lexists(p) for p in self.masks):
            raise ValueError('writer override remains')
        for role in reversed(self.roles):
            self.node.system(['start', 'nautobot-'+role+'.service'], timeout=210)

    def verify_partial(self):
        if any(os.path.lexists(p) for p in self.masks):
            raise ValueError('unexpected override during drain')
        for role in self.roles:
            row, ids = self.writer_state(role)
            if row['LoadState'] != 'loaded':
                raise ValueError('unexpected writer definition')
            if row['ActiveState'] == 'active':
                if (row['SubState'] != 'running' or len(ids) != 1 or
                        (row['InvocationID'], ids[0]) != self.original_writers[role]):
                    raise ValueError('uncertain writer state')
                continue
            if (row['ActiveState'] == 'failed' and row['SubState'] == 'failed'
                    and row['MainPID'] == row['ControlPID'] == '0' and not ids
                    and (self.root/('stop_'+role+'.json')).is_file()
                    and row['InvocationID'] == self.original_writers[role][0]):
                self.node.system(['reset-failed', 'nautobot-'+role+'.service'])
            self.check_stopped(role)

    def drain_and_stop(self):
        node = self.node
        for role in self.roles:
            if role == 'worker':
                code = (node.SCRIPTS/'recovery_probe.py').read_text() + '\nprint(json.dumps(native_drain()))\n'
                node.pod(['exec', '-i', 'nautobot-worker', 'nautobot-server', 'shell', '--interface',
                          'python', '--command', 'import sys;exec(sys.stdin.read())'], data=code.encode(), timeout=210)
            self.stop_writer(role)
        node.stopped()
        for role in self.roles:
            self.check_stopped(role)
        if any(os.path.lexists(p) for p in self.masks):
            raise ValueError('writer override appeared')
        node.system(['mask', *self.writer_units()])
        self.assert_fenced()
        node.stopped()
        self.partially_drained = False

    def capture(self):
        return capture(self.root, self.node, self.producer, self.logical)

    def verify_checkpoint(self):
        return verify_checkpoint(self.root, self.producer, self.logical)

    def restore(self, point):
        """Recover the fenced pilot. Preserve the failed DB for reconciliation."""
        node = self.node
        node.stopped()
        if self.verify_checkpoint() != point:
            raise ValueError('wrong recovery point')
        before = node.load(self.root/'recurring-before.json')
        # Only the accepted directory-only pilot is supported. A new media
        # object requires review, never overwrite or silently discard it.
        if node.media_directories() != before['media']:
            raise ValueError('media reconciliation required')
        node.capture.reviewed_files(self.cfg['artifact_sha256'])
        original = dict(point.previous)
        if any(original[r] != self.cfg['image_ids'][r].removeprefix('sha256:') for r in original):
            raise ValueError('predecessor images changed')

        def pg(args, data=None):
            return node.bounded(node.capture.command(args), data=data, timeout=610)

        def stopped():
            node.stopped()
            self.assert_fenced()

        dump = self.root/'payload/postgresql_custom_dump'
        if dump.stat().st_size > self.cfg['capture_limits']['postgresql_custom_dump']:
            raise ValueError('dump size limit')
        recover_database(pg, stopped, point, dump.read_bytes())
        observed, _ = self.logical.probe(node.pod, original['web'])
        expected = node.load(self.root/'logical-reference.json')
        if not self.logical.compare(expected, observed)['equal'] or node.media_directories() != before['media']:
            raise ValueError('restored data drift')
        stopped()
        record(self.root, 'data_recovered', checkpoint_id=point.checkpoint_id)


def recover_database(pg, fenced, point, data):
    """Restore into a new database before atomically swapping names on PG17."""
    import hashlib
    if (not re.fullmatch('[0-9a-f]{64}', point.checkpoint_id)
            or not data.startswith(b'PGDMP')
            or hashlib.sha256(data).hexdigest() != dict(point.sections)['postgresql_custom_dump']):
        raise ValueError('checkpoint dump changed')
    suffix = point.checkpoint_id[:24]
    shadow = 'w042_restore_' + suffix
    failed = 'w042_failed_' + suffix
    sql = ['psql', '-X', '-q', '-v', 'ON_ERROR_STOP=1', '--no-password', '-U', 'nautobot', '-d', 'postgres', '-c']
    fenced()
    pg(sql + ['CREATE DATABASE '+shadow+' WITH TEMPLATE template0 OWNER nautobot'])
    pg(['pg_restore', '--exit-on-error', '--single-transaction', '--no-password',
        '-U', 'nautobot', '-d', shadow], data)
    fenced()
    # Refuse existing connections and name collisions. Never terminate a
    # client or drop either database on a failed transition.
    pg(sql + ["BEGIN; SET LOCAL lock_timeout='5s'; ALTER DATABASE nautobot RENAME TO "+failed+
              "; ALTER DATABASE "+shadow+" RENAME TO nautobot; COMMIT"])
    fenced()
