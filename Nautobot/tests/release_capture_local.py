"""Run W-042 rollback against only the workstation's disposable workload."""
import importlib.util
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import subprocess
import sys
import time

COMPONENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(COMPONENT/'ansible/scripts'))
import recurring_logical as logical
import recurring_node as node
from recurring_protection import atomic, lock, protected, require
from release_transaction import ReleaseBackup, update


def local_runtime(base, prefix):
    """Map only host identities, paths and service state into the internal network."""
    require(os.getuid() not in (0, 999) and re.fullmatch('nautobot-workload-[a-f0-9]{12}', prefix),
            'disposable identity')
    protected(base, True)
    network = prefix+'-net'
    runtime = base/'runtime'
    os.environ.update(DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/'+str(os.getuid())+'/bus',
                      HOME=pwd.getpwuid(os.getuid()).pw_dir, XDG_RUNTIME_DIR='/run/user/'+str(os.getuid()))
    require(node.pod(['network', 'inspect', '--format', '{{.Internal}}', network]).strip() == b'true',
            'internal network')
    node.capture.CONFIG = runtime/'nautobot_config.py'
    node.capture.MEDIA = base/'media'
    node.capture.QUADLETS = runtime
    command = node.capture.command

    def local_command(argv):
        args = command(argv)
        args[args.index('nautobot-postgresql')] = prefix+'-postgresql'
        return args

    def states(**kwargs):
        running = node.pod(['ps', '--filter', 'network='+network, '--format', '{{.Names}}']).decode().split()
        require(set(running) == {prefix+'-postgresql', prefix+'-redis'}, 'unexpected workload member')
        return {'nautobot-'+role+'.service': {'ActiveState': 'active' if prefix+'-'+role in running
                                               else 'inactive'} for role in node.ROLES}

    node.states = states
    node.capture.command = local_command
    probe = logical.probe
    logical.probe = lambda pod, image: probe(pod, image, network=network, env_file=runtime/'web.env')


def section():
    # The producer starts each section with a clean environment and cwd=/.
    base = Path(sys.argv[1])
    prefix = sys.argv[2]
    root = base/'checkpoint'
    require(sys.argv[3:-1] == ['--binding', str(root/'local.json'), '--root', str(root),
                              '--logical-reference', 'section'], 'only local sections')
    protected(root, True)
    try:
        local_runtime(base, prefix)
        node.binding = node.load
        sys.argv = [sys.argv[0], *sys.argv[3:]]
        node.main()
    except Exception as error:
        import traceback
        atomic(root/'section-error.json', dict(section=sys.argv[-1], failure=type(error).__name__,
               trace=traceback.format_tb(error.__traceback__)[-8:],
               reason=str(error)[:160] if isinstance(error, ValueError) else type(error).__name__))
        raise


def prepare(args, base, prefix, producer):
    import yaml
    binding = yaml.safe_load((COMPONENT/'tests/fixtures/recurring-bundle-inputs.yaml').read_text())['schedule']['binding']
    root = base/'checkpoint'
    root.mkdir(mode=0o700)
    (base/'media'/'health_check_storage_test').mkdir(parents=True)
    network = node.capture.QUADLETS/'nautobot-private.network'
    template = (COMPONENT/'ansible/templates/runtime/network.j2').read_text()
    network.write_text(template.replace('{{ network.name }}', prefix+'-net'))
    artifacts = {str(p): producer.digest(p) for p in (network, node.capture.CONFIG)}
    images = dict.fromkeys(('web', 'worker', 'scheduler'), args.app_image)
    images.update(postgresql=args.postgres_image, redis=args.redis_image)
    images = {k: v.removeprefix('sha256:') for k, v in images.items()}
    cfg = dict(artifact_sha256=artifacts, logical_reference=True, capture_limits=binding['capture_limits'],
               image_ids=images)
    atomic(root/'local.json', cfg)
    atomic(root/'backup-sources.json', dict(consistency='quiet_pilot_empty_media',
                                           quiet_window_confirmed=True, files=artifacts))
    atomic(root/'recurring-before.json', dict(media=node.media_directories(), images=images,
                                             versions=binding['versions']))
    for name in binding['metadata_files']:
        src = COMPONENT/('container' if name == 'requirements.lock' else 'manifests')/name
        shutil.copyfile(src, root/name)
    argv = ['/usr/bin/python3', '-B', str(Path(__file__).resolve()), str(base), prefix, '--binding',
            str(root/'local.json'), '--root', str(root), '--logical-reference', 'section']
    restic = str(args.checkpoint_restic)
    spec = dict(binding['backup_template'], authorized=True, execution_uid=os.getuid(),
                hostname='disposable', repository_url=str(base/'unused'), restic=restic,
                restic_version=subprocess.check_output([restic, 'version'], text=True).strip(),
                required_filesystem=subprocess.check_output(
                    ['/usr/bin/findmnt', '-n', '-o', 'SOURCE', '-T', str(root)], text=True).strip(),
                source_consistency_reviewed=True, dump_validator=argv+['validate_dump'],
                captures={k: dict(argv=argv+[k], maximum_bytes=v) for k, v in cfg['capture_limits'].items()})
    atomic(root/'application-backup.json', spec)
    for name, value in [('source-password', 'disposable'), ('source-credentials.json', '{}'),
                        ('repository', spec['repository_url'])]:
        (root/name).write_text(value)
        (root/name).chmod(0o600)
    return root, cfg


class CandidateRejected(Exception):
    """Request conditional recovery while the candidate database is still fenced."""


def exercise_capture(args, service, runtime, prefix, baseline):
    base = runtime.parent
    local_runtime(base, prefix)
    loader = importlib.util.spec_from_file_location('producer', COMPONENT.parent/'restic/scripts/application-backup.py')
    producer = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(producer)
    root, cfg = prepare(args, base, prefix, producer)
    service.root = root

    class Trial(ReleaseBackup):
        def lease(self):
            return lock(base/'trial.lock', blocking=False)

        def admit(self):
            node.stopped()

        block_writes = drain_and_stop = assert_fenced = admit

        def capture(self):
            start = time.monotonic()
            point = super().capture()
            print('local capture verified', len(point.sections), 'sections', round(time.monotonic()-start, 2),
                  'seconds', flush=True)
            require(not any((root/n).exists() for n in ('password', 'credentials.json', 'source-password',
                        'source-credentials.json', 'application-upload-attempt.json', 'application-backup-result.json')),
                    'credential or upload residue')
            media = root/'payload/media'
            raw = media.read_bytes()
            try:
                media.write_bytes(raw[:-1])
                try:
                    self.restore(point)
                except producer.Blocked as failure:
                    require(str(failure) == 'payload_changed', 'wrong refusal')
                else:
                    raise RuntimeError('accepted changed media')
            finally:
                media.write_bytes(raw)
            require(self.verify_checkpoint() == point, 'recheck')
            return point

        def migrate(self):
            service.probe('migrate')
            print('migration passed', flush=True)

        def verify(self, role):
            require(service.probe(role) == baseline, 'inventory mismatch')
            print(role, 'verified', flush=True)
            if role == 'candidate':
                raise CandidateRejected()

        def stop_candidate(self):
            service.cleanup()

        def open_writes(self, role):
            require(role == 'predecessor' and not service.helpers(), 'unexpected reopen')
            node.stopped()

        verify_serving = open_writes

    trial = object.__new__(Trial)
    trial.root, trial.cfg, trial.node, trial.logical, trial.producer = root, cfg, node, logical, producer
    try:
        try:
            update(root, trial)
        except CandidateRejected:
            pass
        else:
            raise RuntimeError('missing recovery')
        checkpoint = node.load(root/'checkpoint.json')
        key = checkpoint['checkpoint_id']
        require(node.load(root/'data_recovered.json')['checkpoint_id'] == key
                and node.load(root/'serving.json')['release'] == 'predecessor'
                and node.load(root/'upgrade_failed.json')['failure'] == 'CandidateRejected', 'recovery receipt')
        failed = 'w042_failed_'+key[:24]
        def migrations(name):
            return int(node.bounded(node.capture.command(['psql', '-XAt', '-U', 'nautobot', '-d', name,
                                                         '-c', 'SELECT count(*) FROM django_migrations'])))
        previous = migrations('nautobot')
        candidate = migrations(failed)
        require(previous == len(node.load(root/'payload/versions_migrations')['migrations'])
                and candidate > previous, 'database swap')
        print('preserved candidate and restored predecessor', candidate, previous, flush=True)
    finally:
        for name in ('application-capture-result', 'section-error', 'capture-failure', 'checkpoint', 'migration_started',
                     'upgrade_failed', 'data_recovered', 'predecessor_verified', 'manual_intervention',
                     'probe_migrate', 'probe_candidate', 'probe_predecessor', 'opening', 'serving'):
            path = root/(name+'.json')
            if path.is_file():
                shutil.copyfile(path, args.output/path.name)


if __name__ == '__main__':
    section()
