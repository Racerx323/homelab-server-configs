#!/usr/bin/env python3
"""Disposable rootless Podman qualification. No SSH, production inputs or ports."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]

def command(argv, timeout=900):
    result = subprocess.run(argv, capture_output=True, timeout=timeout, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.decode()[-8000:] or result.stdout.decode()[-8000:])
    return result.stdout.decode().strip()


def rehearse_upgrade(pg, app, predecessor, candidate, output):
    import runpy
    runtime = runpy.run_path(str(ROOT/'Nautobot/ansible/scripts/upgrade_runtime.py'))
    return runtime['rehearse_upgrade'](pg, app, predecessor, candidate, output, command)


def main():
    parser = argparse.ArgumentParser()
    profile = parser.add_mutually_exclusive_group()
    profile.add_argument('--expanded', action='store_true', help='One site, 200 devices, 2000 IPs and synthetic A records')
    profile.add_argument('--small', action='store_true', help='Small fixture for native bridge regression')
    profile.add_argument('--pilot', action='store_true', help='Agreed mixed DNS and uneven-interface profile')
    profile.add_argument('--replacement', action='store_true', help='Small native atomic replacement and rollback checks')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--app-image', required=True, help='Locally built image ID, not production image')
    parser.add_argument('--postgres-image', required=True)
    parser.add_argument('--redis-image', required=True)
    profile.add_argument('--inventory-preview', type=Path, help='Qualify a reviewed seven-device inventory CSV')
    parser.add_argument('--upgrade-image', help='Disposable candidate ID for inventory rehearsal')
    parser.add_argument('--release-check', action='store_true', help='Exercise portless production probes and exact dump recovery')
    parser.add_argument('--checkpoint-sha256', help='Verify an authorized custom dump streamed on stdin')
    parser.add_argument('--checkpoint-restic', type=Path,
                        help='Run the capture-only recovery test with this local Restic executable')
    args = parser.parse_args()
    if args.checkpoint_restic:
        if not args.release_check or args.checkpoint_sha256:
            parser.error('local capture requires --release-check and disposable data only')
        args.checkpoint_restic = args.checkpoint_restic.resolve(strict=True)
    if args.checkpoint_sha256 is not None and (not args.release_check or
            not __import__('re').fullmatch('[a-f0-9]{64}', args.checkpoint_sha256)):
        parser.error('checkpoint input requires --release-check and a reviewed digest')
    if args.release_check and not args.upgrade_image:
        parser.error('release probes require both images')
    if args.upgrade_image is not None and not args.inventory_preview:
        parser.error('upgrade rehearsal needs --inventory-preview')
    args.output.mkdir(mode=0o700, parents=False, exist_ok=False)
    for value in (args.app_image, args.postgres_image, args.redis_image, *([] if args.upgrade_image is None else [args.upgrade_image])):
        if not __import__('re').fullmatch('[0-9a-f]{64}|sha256:[0-9a-f]{64}', value):
            raise ValueError('immutable_image_ID_required')
    payload = None
    if args.checkpoint_sha256:
        import sys
        from release_local import checkpoint_input
        payload = checkpoint_input(sys.stdin.buffer, args.checkpoint_sha256)
    prefix = 'nautobot-workload-' + uuid.uuid4().hex[:12]
    network = prefix + '-net'
    containers = []
    created_network = False
    with tempfile.TemporaryDirectory(prefix='nautobot-native-') as temporary:
        work = Path(temporary)/'input'; work.mkdir(mode=0o755); work.chmod(0o755)
        (work/'jobs').mkdir()
        if args.inventory_preview:
            shutil.copyfile(args.inventory_preview, work/'inventory.csv')
            if args.upgrade_image:
                for src, dest in [('startup-job.py', 'jobs/startup_readiness.py'),
                                  ('startup-job-probe.py', 'job_probe.py')]:
                    shutil.copyfile(ROOT/'Nautobot/ansible/scripts'/src, work/dest)
                shutil.copyfile(Path(__file__).with_name('upgrade_native.py'), work/'upgrade.py')
                shutil.copyfile(ROOT/'Nautobot/proposals/application-upgrade.json', work/'candidate.json')
            shutil.copyfile(ROOT/'Nautobot/ansible/scripts/server_inventory.py', work/'server_inventory.py')
            shutil.copyfile(Path(__file__).with_name('server_inventory_native.py'), work/'native.py')
        else:
            for name in ('workload_adapter.py', 'workload_jobs.py'):
                shutil.copyfile(ROOT/'Nautobot/ansible/scripts'/name, work/'jobs'/name)
            shutil.copyfile(ROOT/'Nautobot/ansible/scripts/workload_control.py', work/'workload_control.py')
            shutil.copyfile(Path(__file__).with_name('workload_replacement_native.py' if args.replacement else 'workload_native.py'), work/'native.py')
            spec = importlib.util.spec_from_file_location('fixture', ROOT/'Nautobot/ansible/scripts/make-workload-fixture.py')
            module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
            contract = None
            if args.small or args.expanded or args.replacement:
                import yaml
                contract = yaml.safe_load((ROOT/'Nautobot/manifests/workload-test.yaml').read_text())
                contract['fixture'].update(locations=2, devices=3, interfaces_per_device=2, ip_assignments=3)
                if args.expanded:
                    contract = module.expanded_contract()
            if args.pilot:
                contract = module.pilot_contract()
            (work/'dataset.json').write_bytes(module.canonical(module.dataset(contract)))
        (work/'nautobot_config.py').write_text("from nautobot.core.settings import *\nPLUGINS=['nautobot_dns_models']\nINSTALLATION_METRICS_ENABLED=False\nMETRICS_ENABLED=False\nALLOWED_HOSTS=['testserver']\nJOBS_ROOT='/work/jobs'\n")
        env = Path(temporary)/'test.env'
        env.write_text('NAUTOBOT_SECRET_KEY='+secrets.token_hex(40)+'\nNAUTOBOT_DB_HOST=postgresql\nNAUTOBOT_DB_USER=nautobot\nNAUTOBOT_DB_NAME=workload_disposable\nNAUTOBOT_REDIS_HOST=redis\nNAUTOBOT_CONFIG=/work/nautobot_config.py\nPYTHONDONTWRITEBYTECODE=1\n')
        if args.upgrade_image:
            with env.open('a') as stream:
                stream.write('QUALIFICATION_PASSWORD='+secrets.token_hex(32)+'\n')
        auth = ['-e', 'POSTGRES_HOST_AUTH_METHOD=trust']
        if args.checkpoint_sha256:
            db_password = secrets.token_hex(32)
            pg_env = Path(temporary)/'postgres.env'
            pg_env.write_text('POSTGRES_PASSWORD='+db_password+'\n')
            pg_env.chmod(0o600)
            auth = ['--env-file', str(pg_env)]
            env.write_text('NAUTOBOT_DB_PASSWORD='+db_password+'\n'+env.read_text())
        env.chmod(0o600)
        (work/'jobs').chmod(0o755)
        for path in work.rglob('*'):
            if path.is_file() and path != env: path.chmod(0o644)
        try:
            command(['podman', 'network', 'create', '--internal', network]); created_network = True
            for role, image, options in (
                ('postgresql', args.postgres_image, [*auth, '-e', 'POSTGRES_USER=nautobot', '-e', 'POSTGRES_DB=workload_disposable', '--tmpfs', '/var/lib/postgresql/data:rw,size=1g']),
                ('redis', args.redis_image, [])):
                name=prefix+'-'+role
                command(['podman','run','--pull=never','--log-driver=none','-d','--name',name,'--network',network,'--network-alias',role,'--memory','1536m','--cpus','2',*options,image])
                containers.append(name)
            for _ in range(60):
                ready=subprocess.run(['podman','exec',containers[0],'pg_isready','-U','nautobot'],capture_output=True)
                if ready.returncode == 0: break
                time.sleep(1)
            else: raise RuntimeError('postgres_readiness')
            if args.checkpoint_sha256:
                from release_local import exercise
                if command(['podman', 'network', 'inspect', '--format', '{{.Internal}}', network]) != 'true':
                    raise RuntimeError('network isolation')
                exercise(args, containers[0], network, work, env, prefix, payload)
                return
            name = prefix+'-app'; containers.append(name)
            started=time.time()
            result=subprocess.run(['podman','run','--name',name,'--network',network,'--memory','3g','--cpus','2',
                '--env-file',str(env),'-v',str(work)+':/work:ro','--entrypoint','python3',args.app_image,'/work/native.py'],
                capture_output=True,timeout=1200)
            (args.output/'native.stdout').write_bytes(result.stdout)
            (args.output/'native.stderr').write_bytes(result.stderr)
            summary={'exit_status': result.returncode,'start_utc_epoch':started,'end_utc_epoch':time.time(),
                     'images':{'app':args.app_image,'postgresql':args.postgres_image,'redis':args.redis_image},
                     'input_sha256':{str(p.relative_to(work)):hashlib.sha256(p.read_bytes()).hexdigest() for p in work.rglob('*') if p.is_file() and p.name != 'test.env'}}
            (args.output/('seed.json' if args.upgrade_image else 'result.json')).write_text(json.dumps(summary,indent=2)+'\n')
            if result.returncode: raise RuntimeError('native_qualification_failed; inspect private output')
            if args.upgrade_image:
                import runpy
                if args.release_check:
                    from release_local import exercise
                    exercise(args, containers[0], network, work, env, prefix)
                    return
                runtime = runpy.run_path(str(ROOT/'Nautobot/ansible/scripts/upgrade_runtime.py'))
                original = runtime['exercise'](['podman'], containers[0], ['--network', network],
                                               work, env, args.app_image, args.upgrade_image,
                                               args.output, command)
                summary.update(candidate=args.upgrade_image, membership=original, recovery=True,
                               authentication=True, asynchronous_job=True, queue_idle=True,
                               end_utc_epoch=time.time())
                print('Migration and checkpoint recovery passed.',flush=True)
            else:
                print(result.stdout.decode()[-4000:])
        finally:
            cleanup=[]
            for name in reversed(containers):
                r=subprocess.run(['podman','rm','-f','--volumes',name],capture_output=True)
                cleanup.append({'name':name,'removed':r.returncode==0})
            if created_network:
                r=subprocess.run(['podman','network','rm',network],capture_output=True)
                cleanup.append({'name':network,'removed':r.returncode==0})
            (args.output/'cleanup.json').write_text(json.dumps(cleanup,indent=2)+'\n')
            if not all(r['removed'] for r in cleanup): raise RuntimeError('local_cleanup_incomplete')

        if args.upgrade_image:
            (args.output/'upgrade.json').write_text(json.dumps(summary, indent=2)+'\n')

if __name__=='__main__':main()
