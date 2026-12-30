"""Offline candidate rehearsal. All writes are confined to a new disposable store."""
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import time


def rehearse_upgrade(pg, app, predecessor, candidate, output, command):
    """Exercise an automatic checkpoint and forced rollback on the disposable database."""
    original = app(predecessor, 'baseline')
    dump = '/var/lib/postgresql/data/checkpoint.dump'
    def identity():
        return command(pg+['sha256sum', dump]).split()[0]

    def note(phase, **values):
        with (output/'transition.jsonl').open('a') as stream:
            stream.write(json.dumps(dict(phase=phase, **values))+'\n')
            stream.flush()
            os.fsync(stream.fileno())

    try:
        command(pg+['pg_dump','-U','nautobot','-Fc','-f',dump,'workload_disposable'])
        command(pg+['pg_restore','--list',dump])
        digest = identity()
        note('checkpoint', sha256=digest)
    except Exception:
        note('checkpoint_failed')
        if app(predecessor, 'recovery') != original:
            raise RuntimeError('predecessor drift before migration')
        note('predecessor_verified')
        raise

    note('migration_started')
    try:
        if app(candidate, 'upgrade') != original:
            raise RuntimeError('inventory drift')
        note('candidate_verified')
    except Exception:
        note('migration_failed')
        raise
    finally:
        # Rehearsal always proves recovery, including on the successful path.
        # The production decision to reopen writers is outside this runtime.
        try:
            if identity() != digest:
                raise RuntimeError('checkpoint changed')
            command(pg+['pg_restore','-U','nautobot','--exit-on-error','--clean','--create',
                        '-d','postgres',dump])
            if app(predecessor, 'recovery') != original:
                raise RuntimeError('recovery drift')
        except Exception:
            note('recovery_failed')
            raise
        note('predecessor_verified')
    return original


def exercise(engine, database, network, work, env, predecessor, candidate, output, command):
    def app(image, phase):
        result = command(engine+['run', '--rm', '--pull=never', '--http-proxy=false', *network,
                         '--memory=2g', '--cpus=2', '--pids-limit=256', '--cap-drop=all',
                         '--security-opt=no-new-privileges', '--env-file', str(env),
                         '-v', str(work)+':/work:ro', '--entrypoint=python3', image,
                         '/work/upgrade.py', phase], timeout=900)
        digest = result.splitlines()[-1]
        if not re.fullmatch('[0-9a-f]{64}', digest):
            raise RuntimeError('missing native comparison')
        return digest

    return rehearse_upgrade(engine+['exec', database], app, predecessor, candidate, output, command)


def digest(path):
    if path.resolve() != path or not path.is_file():
        raise ValueError('unsafe input')
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def stage_payload(source, destination, preparation, members, reference):
    """Copy only the six accepted sections. Never mount the retained tree."""
    from restore_payload import ARCHIVES, extract
    receipt = preparation['source']
    hashes = receipt['content_sha256']
    if (set(hashes) != set(ARCHIVES) | {'postgresql_custom_dump', 'versions_migrations'}
            or digest(reference) != receipt['logical_reference_sha256']
            or digest(members) != preparation['configuration']['archive_member_map_sha256']):
        raise ValueError('restore evidence drift')
    payload = destination/'payload'
    payload.mkdir(mode=0o700)
    for name, expected in hashes.items():
        path = source/name
        if path.resolve() != path or not path.is_file() or path.stat().st_size > 268435456:
            raise ValueError('unsafe section')
        shutil.copyfile(path, payload/name)
        if digest(payload/name) != expected:
            raise ValueError('section drift')
    extract(payload, destination/'extracted', json.loads(members.read_text()), reference)
    return payload/'postgresql_custom_dump'


def engine_for(root):
    if root.resolve() != root or root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        raise ValueError('private runtime required')
    return ['/usr/bin/podman', '--root='+str(root/'store'), '--runroot='+str(root/'run'),
            '--storage-driver=overlay', '--events-backend=file']


def load_images(engine, root, images, archive, candidate, command):
    if (engine != engine_for(root) or set(images) != {'postgresql', 'redis', 'application'}
            or digest(archive) != candidate['archive_sha256']):
        raise ValueError('image source mismatch')
    pins = [*images.values(), candidate['image_id'].removeprefix('sha256:')]
    if len(set(pins)) != 4 or not all(re.fullmatch('[0-9a-f]{64}', pin) for pin in pins):
        raise ValueError('image pin')
    for path in ('store', 'run'):
        (root/path).mkdir(mode=0o700)
    for pin in pins:
        source = archive
        if pin in images.values():
            source = root/(pin+'.tar')
            command(['/usr/bin/podman', 'save', '--format=oci-archive', '--output', str(source), pin])
        command(engine+['load', '--input', str(source)])
        info, = json.loads(command(engine+['image', 'inspect', pin]))
        if (info['Id'].removeprefix('sha256:') != pin or info['Architecture'] != 'arm64'
                or info['Os'] != 'linux'):
            raise ValueError('loaded image mismatch')
    return pins[-1]


def isolated_trial(root, inputs, retained, archive, guard, command):
    """Called by the attended worker after admission with a new private root."""
    import logical_database
    guard()
    engine = engine_for(root)
    prep = json.loads((inputs/'preparation.json').read_text())
    reference = inputs/'logical-reference.json'
    dump = stage_payload(retained, root, prep, inputs/'members.json', reference)
    images = prep['runtime']['image_ids']
    candidate = load_images(engine, root, images, archive,
                            json.loads((inputs/'worker-result.json').read_text()), command)
    guard()
    work = root/'app'
    work.mkdir(mode=0o755)
    (work/'jobs').mkdir()
    for name, dest in [('startup-job.py', 'jobs/startup_readiness.py'),
                       ('startup-job-probe.py', 'job_probe.py'), ('upgrade_native.py', 'upgrade.py'),
                       ('server_inventory.py', 'server_inventory.py'), ('inventory.csv', 'inventory.csv'),
                       ('application-upgrade.json', 'candidate.json'), ('restore_probe.py', 'restore_probe.py'),
                       ('logical_database.py', 'logical_database.py')]:
        shutil.copyfile(inputs/name, work/dest)
    config = root/'extracted/configuration/var/lib/nautobot/runtime/nautobot_config.py'
    (work/'nautobot_config.py').write_text(config.read_text()+"\nJOBS_ROOT='/work/jobs'\n")
    for path in [work, *work.rglob('*')]:
        path.chmod(0o755 if path.is_dir() else 0o644)
    # A fresh secret and test account exist only in this loopback namespace.
    env = root/'test.env'
    env.write_text('NAUTOBOT_SECRET_KEY='+secrets.token_hex(48)+'\nQUALIFICATION_PASSWORD='
                   +secrets.token_hex(32)+'\nNAUTOBOT_DB_NAME=workload_disposable\n'
                   'NAUTOBOT_DB_USER=nautobot\nNAUTOBOT_DB_HOST=127.0.0.1\nNAUTOBOT_DB_PASSWORD=\n'
                   'NAUTOBOT_REDIS_HOST=127.0.0.1\nNAUTOBOT_CONFIG=/work/nautobot_config.py\n'
                   'PYTHONDONTWRITEBYTECODE=1\n')
    env.chmod(0o600)
    run = engine+['run', '-d', '--pull=never', '--http-proxy=false', '--image-volume=ignore',
                  '--log-driver=none', '--pids-limit=128', '--cpus=1']
    pg = command(run+['--network=none', '--memory=1g', '--memory-swap=1g', '--tmpfs=/var/lib/postgresql/data:rw,size=768m',
                      '-e', 'POSTGRES_USER=nautobot', '-e', 'POSTGRES_DB=workload_disposable',
                      '-e', 'POSTGRES_HOST_AUTH_METHOD=trust', images['postgresql']])
    if not re.fullmatch('[a-f0-9]{64}', pg):
        raise ValueError('missing anchor')
    network = ['--network=container:'+pg]
    command(run+network+['--memory=128m', '--memory-swap=128m', images['redis'], 'redis-server', '--bind', '127.0.0.1',
                         '--save', '', '--appendonly', 'no'])
    command(engine+['exec', pg, 'timeout', '60', 'sh', '-c',
                    'until pg_isready -h 127.0.0.1 -U nautobot -d workload_disposable; do sleep 1; done'])
    guard()
    command(engine+['exec', '-i', pg, 'pg_restore', '-U', 'nautobot', '-d', 'workload_disposable',
                    '--exit-on-error', '--single-transaction'], data=dump.read_bytes(), timeout=600)
    raw = command(engine+['run', '--rm', '--pull=never', '--http-proxy=false', *network,
                         '--memory=1g', '--memory-swap=1g', '--cpus=1', '--log-driver=none', '--env-file', str(env), '-v', str(work)+':/work:ro',
                         '--entrypoint=python3', images['application'], '/work/restore_probe.py', 'logical'])
    observed = json.loads(raw.split('RESTORE_RESULT=')[-1])
    if not logical_database.compare(json.loads(reference.read_text()), observed)['equal']:
        raise ValueError('pre-migration logical drift')
    guard()
    media = root/'extracted/media'
    # Only directory-only pilot media is supported. Run checks against this
    # copy and refuse to carry any newly created file into recovery.
    def media_tree():
        entries = {}
        for path in media.rglob('*'):
            if not path.is_dir() or path.is_symlink():
                raise ValueError('unexpected pilot media')
            entries[str(path.relative_to(media))] = 'directory'
        return entries
    expected = media_tree()
    # Only this fresh directory tree is mapped to the application UID.
    # Keep it traversable for independent directory-only readback.
    for path in [media, *media.rglob('*')]:
        path.chmod(0o755)
    app_options = [*network, '--memory-swap=2g', '--log-driver=none',
                   '-v', str(media)+':/opt/nautobot/media:rw,U']
    result = exercise(engine, pg, app_options, work, env, images['application'], candidate, root, command)
    if media_tree() != expected:
        raise ValueError('pilot media drift')
    return result


def cleanup_store(root):
    """Remove dependents before their network anchor in this private store."""
    engine = engine_for(root)
    ids = subprocess.check_output(engine+['ps', '-aq', '--no-trunc'], timeout=20).decode().split()
    if ids:
        if not all(re.fullmatch('[0-9a-f]{64}', item) for item in ids):
            raise ValueError('container identity')
        subprocess.run(engine+['rm', '-f', '--volumes', '--depend', '--ignore', *ids],
                       check=True, timeout=90)
    for query in (['ps', '-aq'], ['volume', 'ls', '-q']):
        if subprocess.check_output(engine+query, timeout=20).strip():
            raise RuntimeError('container or volume cleanup incomplete')


def supervised(root, token, stop=False):
    """The user service runs cleanup even if its worker or transport dies."""
    from restore_node import Restore, save
    if (os.getuid() != 999 or os.uname().machine != 'aarch64' or os.uname().nodename != 'j2-svpi4mf'
            or not re.fullmatch('nautobot-restore-[a-f0-9]{24}', token)
            or root != Path('/var/lib/nautobot/restore-tests')/token):
        raise ValueError('target scope')
    engine = engine_for(root)
    state = Restore(root)
    if state.token != token or state.spec['context'] != 'target':
        raise ValueError('wrong runtime')
    if stop:
        (root/'test.env').unlink(missing_ok=True)
        if (root/'store').exists() and (root/'run').exists():
            for path in (root/'store', root/'run'):
                if path.resolve() != path or not path.is_dir():
                    raise ValueError('store drift')
            # Only the exclusive, operation-specific store can be addressed.
            cleanup_store(root)
        save(root/'cleanup.json', {'containers_absent': True, 'environment_absent': True})
        return
    os.umask(0o077)
    with (root/'attempt').open('x') as stream:
        stream.write(token)
    boot = Path('/proc/sys/kernel/random/boot_id')
    original = boot.read_text()
    before = state.production()
    save(root/'before.json', {'boot_id': original.strip(), 'production': before})

    def guard():
        state.host_health()
        if boot.read_text() != original or shutil.disk_usage(root).free < 8*1024**3:
            raise RuntimeError('boot or storage drift')

    def command(argv, timeout=600, data=None):
        guard()
        phase = next((arg for arg in argv if arg in {
            'save','load','inspect','baseline','upgrade','recovery','logical',
            'pg_restore','pg_dump','sha256sum','redis-server','--network=none'}), 'readiness')
        if argv[-1] in ('baseline', 'upgrade', 'recovery', 'logical'):
            phase = argv[-1]
        start = time.monotonic()
        def report(status):
            record = {'phase': phase, 'status': status, 'seconds': round(time.monotonic()-start, 2)}
            with (root/'progress.jsonl').open('a') as stream:
                stream.write(json.dumps(record)+'\n')
        report('started')
        end = time.monotonic() + timeout
        with subprocess.Popen(argv, stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            try:
                while True:
                    try:
                        out, _ = process.communicate(input=data, timeout=5)
                        break
                    except subprocess.TimeoutExpired:
                        data = None
                        guard()
                        if time.monotonic() >= end:
                            raise RuntimeError('command deadline')
            except BaseException:
                process.kill()
                report('interrupted')
                raise
        report(process.returncode)
        guard()
        if process.returncode:
            raise RuntimeError('isolated command failed', process.returncode)
        return out.decode().strip()

    inputs = root/'scripts'
    operation = json.loads((inputs/'operation.json').read_text())
    if operation['stage'] != 'isolated_candidate' or operation['token'] != token:
        raise ValueError('candidate admission')
    retained = Path(operation['retained'])
    archive = Path(operation['archive'])
    if (not re.fullmatch('/var/lib/nautobot/restore-tests/nautobot-restore-[a-f0-9]{24}/retrieval/retrieved', str(retained))
            or not re.fullmatch('/var/tmp/nautobot-image-[a-f0-9]{12}/work/image[.]oci[.]tar', str(archive))):
        raise ValueError('retained input scope')
    try:
        result = isolated_trial(root, inputs, retained, archive, guard, command)
        save(root/'trial.json', {'membership': result, 'recovered': True})
    finally:
        # A failed monitor still stops the trial. Independently collect the
        # endpoint comparison without treating it as continuous observation.
        unchanged = before == state.production()
        continuous = boot.read_text() == original
        save(root/'unchanged.json', {'production_unchanged': unchanged, 'boot_continuous': continuous})
        if not unchanged or not continuous:
            raise RuntimeError('production changed')
    guard()


if __name__ == '__main__':
    import sys
    action, identifier = sys.argv[1:]
    if action not in ('run', 'cleanup'):
        raise ValueError('unknown action')
    supervised(Path(__file__).resolve().parents[1], identifier, action == 'cleanup')
