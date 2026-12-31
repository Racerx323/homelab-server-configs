"""Use only disposable workstation containers on an internal Podman network."""
import hashlib
import json
from pathlib import Path
from unittest.mock import patch
import secrets
import shutil
import subprocess
import sys

SCRIPTS = Path(__file__).resolve().parents[1]/'ansible/scripts'
sys.path.insert(0, str(SCRIPTS))
import release_node as release
from release_transaction import Checkpoint, recover_database


def checkpoint_input(stream, expected):
    data = stream.read(64*1024**2 + 1)
    print('checkpoint bytes', len(data), 'custom format', data.startswith(b'PGDMP'),
          'digest matches', hashlib.sha256(data).hexdigest() == expected, flush=True)
    if (len(data) > 64*1024**2 or not data.startswith(b'PGDMP')
            or hashlib.sha256(data).hexdigest() != expected):
        raise ValueError('unverified checkpoint input')
    return data


def exercise(args, pg, network, work, env, prefix, payload=None):
    def pod(argv, data=None, timeout=90):
        result = subprocess.run(['podman', *argv], input=data, timeout=timeout, capture_output=True)
        if result.returncode:
            if not args.checkpoint_sha256:
                (args.output/'failure').write_bytes(result.stderr[-5000:])
            else:
                # Never copy PostgreSQL's failing row or COPY context into logs.
                print('local', argv[0], 'exit', result.returncode, 'errors',
                      [line.split(b':', 1)[0][:20].decode('ascii', 'replace')
                       for line in result.stderr.splitlines() if line.startswith((b'pg_restore:', b'psql:'))][:4],
                      flush=True)
            raise RuntimeError('local Podman operation failed: '+argv[0])
        return result.stdout

    def database(argv, data=None):
        return pod(['exec', '-i', pg, *argv], data, 620)

    def sql(statement):
        return database(['psql', '-XAt', '-v', 'ON_ERROR_STOP=1', '-U', 'nautobot', '-d', 'postgres', '-c', statement])

    def stopped():
        if sql("SELECT count(*) FROM pg_stat_activity WHERE datname='nautobot'").strip() != b'0':
            raise ValueError('active clients')

    release.HOME = work.parent
    release.HERE = work
    runtime = work.parent/'runtime'
    runtime.mkdir()
    for name in ('startup-job.py', 'startup-job-probe.py', 'release_probe.py', 'recovery_probe.py'):
        dest = (runtime if name == 'startup-job.py' else work)/name
        shutil.copyfile(SCRIPTS/name, dest)
        dest.chmod(0o644)
    shutil.copyfile(SCRIPTS.parent/'templates/runtime/nautobot_config.py', runtime/'nautobot_config.py')
    (runtime/'nautobot_config.py').chmod(0o644)
    password = secrets.token_hex(32)
    redis = secrets.token_hex(32)
    (runtime/'web.env').write_text(env.read_text().split('NAUTOBOT_CONFIG=')[0].replace(
        'workload_disposable', 'nautobot')+'NAUTOBOT_REDIS_PASSWORD='+redis+'\n')
    (runtime/'web.env').chmod(0o600)
    if not args.checkpoint_sha256:
        with (runtime/'web.env').open('a') as stream:
            stream.write('NAUTOBOT_DB_PASSWORD='+secrets.token_hex(32)+'\n')
    if args.checkpoint_sha256:
        if b'tmpfs' != database(['stat', '-f', '-c', '%T', '/var/lib/postgresql/data']).strip():
            raise ValueError('disposable database storage')
        if hashlib.sha256(payload).hexdigest() != args.checkpoint_sha256:
            raise ValueError("checkpoint changed")
        database(['pg_restore', '--exit-on-error', '--single-transaction', '--no-password',
                  '-U', 'nautobot', '-d', 'workload_disposable'], payload)
        del payload
        print('checkpoint verified and restored', flush=True)
        account = ("from django.contrib.auth.hashers import make_password;"
                   "n=get_user_model().objects.filter(username='admin',is_superuser=True,is_active=True)"
                   ".update(password=make_password(sys.stdin.read())); assert n==1")
    else:
        account = ("get_user_model().objects.create_superuser(username='admin',"
                   "email='admin@example.invalid',password=sys.stdin.read())")
    pod(['run', '--rm', '-i', '--pull=never', '--log-driver=none', '--network', network, '--env-file', str(env),
         '-v', str(work)+':/work:ro', '--entrypoint=python3', args.app_image, '-c',
         "import nautobot,sys; nautobot.setup(); from django.contrib.auth import get_user_model;"+account],
        password.encode())
    sql('ALTER DATABASE workload_disposable RENAME TO nautobot')
    # The logical probe uses the long-lived disposable Redis, not the probe broker.
    if pod(['exec', '-i', prefix+'-redis', 'redis-cli', '-x', 'CONFIG', 'SET', 'requirepass'],
           redis.encode()).strip() != b'OK':
        raise RuntimeError('disposable Redis authentication')
    service = object.__new__(release.Release)
    service.network = network
    service.redis_secret = prefix
    service.root = args.output
    service.node = type('Local', (), dict(pod=staticmethod(pod), stopped=staticmethod(stopped)))()
    service.assert_fenced = stopped
    service.cfg = {'image_ids': {'redis': args.redis_image, 'web': args.app_image},
                   'versions': {'nautobot':'3.3.2', 'nautobot-dns-models':'3.1.0'}}
    proposal = json.loads((work/'candidate.json').read_text())
    service.op = {'token':prefix+'-probe', 'candidate':{'image_id':args.upgrade_image,
                  'versions':{key:proposal[key] for key in service.cfg['versions']}}}
    service.password = (password+'\n').encode()
    pod(['secret', 'create', prefix, '-'], ('requirepass '+redis+'\n').encode())
    try:
        baseline = service.probe('baseline')
        print('baseline passed', flush=True)
        if args.checkpoint_restic:
            from release_capture_local import exercise_capture
            exercise_capture(args, service, runtime, prefix, baseline)
            return
        data = database(['pg_dump', '-U', 'nautobot', '-Fc', 'nautobot'])
        digest = hashlib.sha256(data).hexdigest()
        point = Checkpoint(digest, 'local', baseline, (('postgresql_custom_dump',digest),), ())
        def summary(phase):
            counts = database(['psql', '-XAt', '-U', 'nautobot', '-d', 'nautobot', '-c',
                               'SELECT (SELECT count(*) FROM django_migrations),'
                               '(SELECT count(*) FROM django_session WHERE expire_date < now()),'
                               '(SELECT count(*) FROM extras_jobresult),'
                               '(SELECT count(*) FROM django_content_type),'
                               '(SELECT count(*) FROM auth_permission)'])
            values = list(map(int, counts.strip().split(b'|')))
            print(phase, 'migrations, expired sessions, jobs, types, permissions', values, flush=True)
            return values

        from recurring_logical import probe, compare
        def logical(image):
            return probe(pod, image, network=network, env_file=runtime/'web.env')[0]

        def migration_history(name):
            history = database(['psql', '-XAt', '-U', 'nautobot', '-d', 'nautobot', '-c',
                                'SELECT app,name FROM django_migrations ORDER BY id DESC'])
            (args.output/name).write_bytes(history)
            return history

        before = summary('before')
        original = logical(args.app_image)

        def restore(checkpoint):
            recover_database(database, stopped, checkpoint, data)
            if not compare(original, logical(args.app_image))['equal'] or summary('restored') != before:
                raise RuntimeError('logical recovery drift')

        if args.checkpoint_sha256:
            # Reproduce the old inherited limit only inside the disposable app.
            # Never limit the workstation Podman store or modify the release command.
            native = release.run_probe
            limited = args.output/'limited'
            limited.mkdir(mode=0o700)

            def with_limit(root, mode, argv, *args, **kwargs):
                if mode == 'migrate':
                    if argv[:2] != ['/usr/bin/podman', 'run']:
                        raise ValueError('unexpected launch command')
                    argv = argv[:2]+['--ulimit=fsize=4194304:4194304']+argv[2:]
                return native(limited, mode, argv, *args, **kwargs)

            try:
                with patch.object(release, 'run_probe', with_limit):
                    service.probe('migrate')
            except RuntimeError:
                receipt = json.loads((limited/'probe_migrate.json').read_text())
                if (receipt['exit_status'] != 1 or receipt['step'] != 'post_upgrade'
                        or 'File too large' not in receipt['stderr']
                        or 'collectstatic' not in receipt['stderr']):
                    raise
                limited_counts = summary('file limit')
                history = migration_history('limited-migrations')
                print('static collection failed at old limit', flush=True)
            else:
                raise RuntimeError('old file limit did not reproduce')
            finally:
                restore(point)
            point = Checkpoint(secrets.token_hex(32), 'local', baseline, point.sections, ())

        try:
            service.probe('migrate')
            print('migration passed', flush=True)
            after = summary('after migration')
            current = migration_history('candidate-migrations')
            if args.checkpoint_sha256 and (history != current or limited_counts[1] != before[1] or after[1]):
                raise RuntimeError('unexpected migration or session history')
            if service.probe('candidate') != baseline:
                raise RuntimeError('candidate drift')
            logical(args.upgrade_image)
            print('candidate passed', flush=True)
        finally:
            restore(point)
            if service.probe('predecessor') != baseline:
                raise RuntimeError('recovery drift')
            print('recovery passed', flush=True)
        if args.checkpoint_sha256:
            if receipt != json.loads((limited/'probe_migrate.json').read_text()) or service.helpers():
                raise RuntimeError('lost failure or helper residue')
            return
        point = Checkpoint(secrets.token_hex(32), 'local', baseline, point.sections, ())
        # Reject writes only in the disposable database. Exercise the real stderr path.
        sql('ALTER DATABASE nautobot SET default_transaction_read_only = on')
        try:
            service.probe('migrate')
        except RuntimeError:
            failure = json.loads((args.output/'probe_migrate.json').read_text())
            if (failure['step'] != 'post_upgrade' or failure['exit_status'] != 1
                    or 'read-only transaction' not in failure['stderr']):
                raise
        else:
            raise RuntimeError('expected a read-only migration failure')
        finally:
            sql('ALTER DATABASE nautobot RESET default_transaction_read_only')
        recover_database(database, stopped, point, data)
        if service.probe('predecessor') != baseline or service.helpers():
            raise RuntimeError('failure recovery drift')
        if json.loads((args.output/'probe_migrate.json').read_text()) != failure:
            raise RuntimeError('lost original migration failure')
        print('read-only failure, recovery and diagnostic readback passed', flush=True)
    finally:
        try:
            service.cleanup()
        finally:
            pod(['secret', 'rm', prefix])
