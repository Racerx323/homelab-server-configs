"""Verify a proposed application pair and render a separate, unprivileged build context."""
import argparse
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
import re
import os
import secrets
import shutil
import tarfile
import runpy
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]


def prepare(dest, arch, cache=None):
    checker = runpy.run_path(str(ROOT/'ansible/scripts/check-releases.py'))
    fetch = checker['upstream']
    requested = json.loads((ROOT/'proposals/application-upgrade.json').read_text())
    core, plugin = requested['nautobot'], requested['nautobot-dns-models']
    for version in (core, plugin):
        if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version):
            raise ValueError('stable releases only')
    repo = 'networktocode/nautobot'
    tag = core+'-py'+requested['python_tag']
    manifest = fetch('https://hub.docker.com/v2/repositories/'+repo+'/tags/'+tag)
    for platform in ('amd64', 'arm64'):
        digest, = [i['digest'] for i in manifest['images'] if i['architecture']==platform and i['os']=='linux']
        if digest != requested['base'][platform] or not re.fullmatch('sha256:[a-f0-9]{64}',digest):
            raise ValueError('base digest drift')
    wheel, = [i for i in fetch('https://pypi.org/pypi/nautobot-dns-models/'+plugin+'/json')['urls']
              if i['filename']=='nautobot_dns_models-'+plugin+'-py3-none-any.whl' and not i['yanked']]
    if wheel['digests']['sha256'] != requested['wheel_sha256']:
        raise ValueError('wheel drift')
    if cache:
        artifact = cache.read_bytes()
        if hashlib.sha256(artifact).hexdigest() != requested['wheel_sha256']:
            raise ValueError('cached wheel drift')
    else:
        checker['wheel_metadata'](wheel, plugin, requested['wheel_sha256'])
    current = yaml.safe_load((ROOT/'manifests/desired-state.yaml').read_text())
    base = current['images']['nautobot_base']['reference']
    template = (ROOT/'container/Containerfile').read_text()
    if not template.startswith('FROM '+base+'\n'):
        raise ValueError('base template drift')
    dest.mkdir(mode=0o700)
    if cache:
        (dest / wheel['filename']).write_bytes(artifact)
        template = template.replace('RUN python3', 'COPY '+wheel['filename']+' /tmp/\nRUN python3')
        template = template.replace('--index-url=https://pypi.org/simple', '--no-index --find-links=/tmp')
    (dest/'Containerfile').write_text(template.replace(base,'docker.io/'+repo+'@'+requested['base'][arch],1))
    (dest/'requirements.lock').write_text('nautobot-dns-models=='+plugin+' --hash=sha256:'+requested['wheel_sha256']+'\n')
    for path in sorted(dest.iterdir()):
        print(arch, path.name, hashlib.sha256(path.read_bytes()).hexdigest())


def rehearse(dest, wheel, inventory, images):
    if not inventory.is_file() or not all(re.fullmatch(r'(?:sha256:)?[a-f0-9]{64}', i) for i in images):
        raise ValueError('reviewed inventory and immutable local image IDs required')
    dest.mkdir(mode=0o700)
    context = dest/'build'
    prepare(context, 'amd64', wheel)
    iid = dest/'image.id'
    subprocess.run(['podman', 'build', '--pull=never', '--network=none', '--iidfile', str(iid),
                    str(context)], check=True, timeout=900)
    app, pg, redis = images
    subprocess.run([sys.executable, '-B', str(ROOT/'tests/qualify-workload-local.py'),
                    '--app-image', app, '--postgres-image', pg, '--redis-image', redis,
                    '--upgrade-image', iid.read_text().strip(), '--inventory-preview', str(inventory),
                    '--output', str(dest/'test')], check=True)


MONITOR = ('restore_preflight.py', 'restore_host_monitor.py', 'persistence-preflight.py',
           'startup-preflight.py', 'workload_sampler.py', 'operation.json')


def trial_bundle(dest, restore, build, inventory, window):
    from upgrade_runtime import digest
    prior = restore/'bundle'
    approved = (restore/'reviewed-digest').read_text().strip()
    if (dest.parent.resolve() != dest.parent or dest.parent.stat().st_uid != os.getuid()
            or dest.parent.stat().st_mode & 0o077):
        raise ValueError('private staging parent required')
    decision = json.loads((restore/'terminal.json').read_text())
    observation = json.loads((restore/'independent.json').read_text())
    if (digest(prior/'bundle.json') != approved or decision['approval'] != approved
            or decision['verdict'] != 'isolated predecessor restore accepted'
            or not all(observation[key] is True for key in
                       ('clean','volume','credentials','unchanged','guard','monitor','timer','boot','native'))):
        raise ValueError('restore not accepted')
    files = json.loads((prior/'bundle.json').read_text())['files']
    for name in ('operation.json','preparation.yaml','members.json','logical-reference.json','runtime.json'):
        if digest(prior/name) != files[name]:
            raise ValueError('retained input drift')
    previous = json.loads((prior/'operation.json').read_text())
    with tarfile.open(build/'target.tar') as archive:
        spec, result, worker = [json.load(archive.extractfile(name)) for name in
                                ('spec.json','evidence/result.json','work/worker-result.json')]
    proposal = ROOT/'proposals/application-upgrade.json'
    versions = json.loads(proposal.read_text())
    if (not result['passed'] or not result['stop_confirmed'] or not re.fullmatch('[a-f0-9]{12}', spec['id'])
            or worker['result'] != 'static_image_checks_passed'
            or worker['versions'] != {k: versions[k] for k in ('nautobot','nautobot-dns-models')}
            or spec['base_image'] != 'docker.io/networktocode/nautobot@'+versions['base']['arm64']):
        raise ValueError('build mismatch')
    if (digest(inventory.resolve()) != json.loads((restore/'dispatch/upgrade.json').read_text())['input_sha256']['inventory.csv']
            or inventory.is_symlink()):
        raise ValueError('reviewed inventory required')
    token = 'nautobot-restore-'+secrets.token_hex(12)
    operation = dict(stage='isolated_candidate', token=token, baseline=previous['baseline'],
                     attended_window=window, restic_version=previous['restic_version'],
                     retained=previous['root']+'/retrieval/retrieved',
                     archive='/var/tmp/nautobot-image-'+spec['id']+'/work/image.oci.tar')
    runtime = json.loads((prior/'runtime.json').read_text())
    runtime['token'] = token
    runtime.pop('restic_helper', None)
    dest.mkdir(mode=0o700)
    generated = {'operation.json': operation, 'runtime.json': runtime, 'worker-result.json': worker,
                 'preparation.json': yaml.safe_load((prior/'preparation.yaml').read_text())}
    for name, value in generated.items():
        (dest/name).write_text(json.dumps(value, sort_keys=True))
    for name in (*MONITOR[:-1], 'restore_node.py','restore_payload.py','logical_database.py',
                 'restore_probe.py','server_inventory.py','startup-job.py','startup-job-probe.py',
                 'upgrade_runtime.py','prepare-upgrade.py'):
        shutil.copyfile(ROOT/'ansible/scripts'/name, dest/name)
    for path in (proposal, ROOT/'tests/upgrade_native.py', prior/'members.json', prior/'logical-reference.json',
                 ROOT/'ansible/playbooks/qualify-upgrade.yaml', ROOT/'ansible/playbooks/restore-stage.yaml',
                 ROOT/'ansible/ansible.cfg', ROOT.parent/'tests/repository/run-with-ansible-local-temp.sh'):
        shutil.copyfile(path, dest/path.name)
    shutil.copyfile(inventory, dest/'inventory.csv')
    (dest/'inventory.ini').write_text('[restore_target]\nj2-svpi4mf ansible_host=10.1.2.170 ansible_user=ama\n')
    manifest = {p.name: digest(p) for p in dest.iterdir()}
    (dest/'bundle.json').write_text(json.dumps(manifest, sort_keys=True))
    return digest(dest/'bundle.json')


def verify_trial(bundle, approval):
    from upgrade_runtime import digest
    if digest(bundle/'bundle.json') != approval:
        raise ValueError('unreviewed trial')
    files = json.loads((bundle/'bundle.json').read_text())
    if (files != {p.name:digest(p) for p in bundle.iterdir() if p.name != 'bundle.json'}
            or digest(Path(__file__).resolve()) != files['prepare-upgrade.py']
            or digest(ROOT/'ansible/scripts/upgrade_runtime.py') != files['upgrade_runtime.py']):
        raise ValueError('trial drift')
    operation = json.loads((bundle/'operation.json').read_text())
    token = operation['token']
    if operation['stage'] != 'isolated_candidate' or not re.fullmatch('nautobot-restore-[a-f0-9]{24}', token):
        raise ValueError('trial scope')
    root = '/var/lib/nautobot/restore-tests/'+token
    monitor = '/tmp/nautobot-restore-monitor-'+token[-24:]
    copies = []
    def add(name, folder, uid):
        copies.append(dict(source=str(bundle/name), destination=folder+'/'+name, uid=uid, sha256=files[name]))
    for name in MONITOR:
        add(name, monitor, 0)
    for name in files:
        if name == 'runtime.json':
            add(name, root, 999)
        elif name not in (*MONITOR[:-1], 'prepare-upgrade.py') and name.endswith(('.py','.csv','.json')):
            add(name, root+'/scripts', 999)
    return dict(restore_context='target', restore_token=token, restore_stage_uid=999,
                restore_root=root, restore_monitor_scripts=monitor, restore_scripts=root+'/scripts',
                restore_files=copies)


def run_trial(bundle, approval):
    options = verify_trial(bundle, approval)
    window = json.loads((bundle/'operation.json').read_text())['attended_window']
    now = datetime.now(timezone.utc)
    if (now < datetime.fromisoformat(window['start'])
            or (datetime.fromisoformat(window['end']) - now).total_seconds() < 4500):
        raise ValueError('outside attended window')
    if yaml.safe_load((ROOT/'manifests/operation.yaml').read_text()) != {
            'schema_version': 1, 'operation': {'state': 'clean', 'authorization_ready': False}}:
        raise ValueError('another operation is pending')
    evidence = bundle.with_name(bundle.name+'-attempt')
    evidence.mkdir(mode=0o700)
    extras = evidence/'inputs.json'
    extras.write_text(json.dumps(dict(options, restore_evidence=str(evidence), candidate_authorized=True)))
    env = {k:v for k,v in os.environ.items() if k in ('HOME','USER','LOGNAME','LANG','SSH_AUTH_SOCK')}
    env.update(PATH=str(Path.home()/'.local/bin')+':'+os.defpath, ANSIBLE_CONFIG=str(bundle/'ansible.cfg'),
               ANSIBLE_HOST_KEY_CHECKING='True', PYTHONDONTWRITEBYTECODE='1',
               ANSIBLE_SSH_ARGS='-o ControlMaster=no -o ControlPath=none -o ServerAliveInterval=15 -o ServerAliveCountMax=3')
    with (evidence/'controller.log').open('xb') as log:
        subprocess.run(['/bin/bash',str(bundle/'run-with-ansible-local-temp.sh'), 'ansible-playbook',
                        '-i',str(bundle/'inventory.ini'),str(bundle/'qualify-upgrade.yaml'),
                        '--extra-vars','@'+str(extras)], cwd=bundle, env=env, stdout=log,
                       stderr=subprocess.STDOUT, check=True, timeout=4200)
    review_recovery(evidence)


def review_recovery(evidence):
    """Verify application outcomes separately from controller/cleanup success."""
    progress = [json.loads(line) for line in (evidence/'progress.jsonl').read_text().splitlines()]
    expected = ['logical', 'baseline', 'pg_dump', 'pg_restore', 'sha256sum', 'upgrade',
                'sha256sum', 'pg_restore', 'recovery']
    if len(progress) % 2 or [row['phase'] for row in progress[::2]][-len(expected):] != expected:
        raise ValueError('missing recovery sequence')
    for start, end in zip(progress[::2], progress[1::2]):
        if (start['status'] != 'started' or start['phase'] != end['phase']
                or type(end['status']) is not int or end['status'] != 0):
            raise ValueError('trial command failed')
    phases = [json.loads(line)['phase'] for line in (evidence/'transition.jsonl').read_text().splitlines()]
    if (phases != ['checkpoint','migration_started','candidate_verified','predecessor_verified']
            or json.loads((evidence/'trial.json').read_text())['recovered'] is not True
            or json.loads((evidence/'cleanup.json').read_text()) != dict(containers_absent=True, environment_absent=True)
            or json.loads((evidence/'unchanged.json').read_text()) != dict(production_unchanged=True, boot_continuous=True)):
        raise RuntimeError('trial review required')


def release_preview(trial, receipts, reviewed, build, output):
    """Render a private pin change for review, without editing accepted inputs."""
    from jsonschema import Draft202012Validator
    from upgrade_runtime import digest
    if digest(trial/'bundle.json') != reviewed:
        raise ValueError('trial identity')
    manifest = json.loads((trial/'bundle.json').read_text())
    if any(Path(k).name != k or digest(trial/k) != v for k,v in manifest.items()):
        raise ValueError('trial artifact drift')
    if digest(ROOT/'proposals/application-upgrade.json') != manifest['application-upgrade.json']:
        raise ValueError('candidate changed')
    review_recovery(receipts)
    result = json.loads((trial/'worker-result.json').read_text())
    candidate = json.loads((trial/'application-upgrade.json').read_text())
    core, plugin = (candidate[k] for k in ('nautobot','nautobot-dns-models'))
    if (result['versions'] != {'nautobot':core, 'nautobot-dns-models':plugin}
            or result['result'] != 'static_image_checks_passed'):
        raise ValueError('wrong build')
    native = json.loads(build.read_text())
    if (native['candidate'] != candidate or native['platform'] != {'architecture':'arm64','os':'linux'}
            or 'sha256:'+native['base_manifest_sha256'] != candidate['base']['arm64']
            or not re.fullmatch(re.escape(candidate['python_tag'])+r'\.[0-9]+', native['python'])):
        raise ValueError('build evidence mismatch')
    accepted = json.loads((ROOT/'manifests/qualified-image.json').read_text())
    previous = json.loads((receipts/'before.json').read_text())['production']
    if any(previous['nautobot-'+role]['Image'].removeprefix('sha256:') != accepted['image_id'].removeprefix('sha256:')
           for role in ('web','worker','scheduler')):
        raise ValueError('predecessor drift')
    desired = yaml.safe_load((ROOT/'manifests/desired-state.yaml').read_text())
    runpy.run_path(str(ROOT/'ansible/scripts/validate-contracts.py'))['validate'](desired)
    base = desired['images']['nautobot_base']
    reference = 'docker.io/networktocode/nautobot@'+candidate['base']['arm64']
    container = (ROOT/'container/Containerfile').read_text().replace(base['reference'], reference, 1)
    tag = core+'-py'+candidate['python_tag']
    base.update(accepted_version=core, resolved_release='v'+core, source_tag=tag,
                manifest_digest=candidate['base']['arm64'], reference=reference,
                python_release=native['python'])
    wheel, = desired['custom_image']['python_artifacts']
    wheel.update(version=plugin, filename='nautobot_dns_models-'+plugin+'-py3-none-any.whl',
                 sha256=candidate['wheel_sha256'])
    schema = json.loads((ROOT/'schemas/desired-state.schema.json').read_text())
    fields = schema['properties']['images']['properties']['nautobot_base']['allOf'][1]['properties']
    for key in ('accepted_version','source_tag'):
        fields[key]['const'] = base[key]
    for key in ('version','filename'):
        schema['$defs']['pythonArtifact']['properties'][key]['const'] = wheel[key]
    Draft202012Validator(schema).validate(desired)
    output.mkdir(mode=0o700)
    (output/'Containerfile').write_text(container)
    (output/'requirements.lock').write_text('nautobot-dns-models=='+plugin+' --hash=sha256:'+wheel['sha256']+'\n')
    (output/'desired-state.yaml').write_text(yaml.safe_dump(desired, sort_keys=False))
    (output/'desired-state.schema.json').write_text(json.dumps(schema, indent=2)+'\n')
    (output/'worker-result.json').write_bytes((trial/'worker-result.json').read_bytes())
    print('Preview only. Reconcile controller and cleanup results before production review.')


if __name__ == '__main__':
    if sys.argv[1:2] == ['preview']:
        parser = argparse.ArgumentParser(description=release_preview.__doc__)
        for field in ('trial','receipts','reviewed','build','output'):
            parser.add_argument(field, type=Path)
        args = parser.parse_args(sys.argv[2:])
        os.umask(0o077)
        release_preview(args.trial, args.receipts, args.reviewed.read_text().strip(), args.build, args.output)
        raise SystemExit(0)
    if sys.argv[1:2] == ['trial']:
        parser = argparse.ArgumentParser(description='Prepare or run an attended isolated ARM64 trial')
        parser.add_argument('bundle', type=Path)
        parser.add_argument('--approve')
        parser.add_argument('--restore', type=Path)
        parser.add_argument('--build', type=Path)
        parser.add_argument('--inventory', type=Path)
        parser.add_argument('--window', nargs=2)
        args = parser.parse_args(sys.argv[2:])
        inputs = args.restore, args.build, args.inventory, args.window
        os.umask(0o077)
        if args.approve and not any(inputs):
            run_trial(Path(os.path.abspath(args.bundle)), args.approve)
        elif not args.approve and all(inputs):
            print(trial_bundle(Path(os.path.abspath(args.bundle)), Path(os.path.abspath(args.restore)), Path(os.path.abspath(args.build)),
                               args.inventory, dict(zip(('start','end'),args.window))))
        else:
            parser.error('supply all preparation inputs or only the approved digest')
        raise SystemExit(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--arch',choices=('amd64','arm64'),required=True)
    parser.add_argument('--wheel',type=Path)
    parser.add_argument('--rehearse', type=Path, metavar='INVENTORY_CSV')
    for role in ('app', 'postgres', 'redis'):
        parser.add_argument('--'+role+'-image')
    args = parser.parse_args()
    images = args.app_image, args.postgres_image, args.redis_image
    if args.rehearse:
        if not all(images) or not args.wheel or args.arch != 'amd64':
            parser.error('local rehearsal requires --arch amd64, --wheel and all three local image IDs')
        rehearse(args.destination, args.wheel, args.rehearse, images)
    elif any(images):
        parser.error('local image IDs require --rehearse')
    else:
        prepare(args.destination, args.arch, args.wheel)
