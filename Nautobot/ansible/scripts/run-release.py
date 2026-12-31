"""Build a private release for review, or run the separately approved bundle once."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import select
import subprocess
import sys
import time
import yaml

from release_node import check_files, digest, read, require

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parents[1]
PROBES = ['release_probe.py', 'server_inventory.py', 'startup-job-probe.py', 'recovery_probe.py', 'inventory.csv']
SOURCES = {name: SCRIPTS/name for name in [
    'release_transaction.py', 'release_node.py', 'release_monitor.py', 'restore_host_monitor.py', 'workload_sampler.py', 'run-release.py', 'restore_preflight.py',
    'startup-preflight.py', 'persistence-preflight.py', 'startup-browser-probe.py',
    'provision-credentials.py', 'prepare-upgrade.py', *PROBES[:-1]]}
SOURCES.update({p.name: p for p in [ROOT/'ansible/playbooks/stage-release.yaml', ROOT/'ansible/playbooks/refresh-release.yaml', ROOT/'ansible/ansible.cfg',
    ROOT.parent/'tests/repository/run-with-ansible-local-temp.sh', ROOT/'docs/NAUTOBOT_DEPLOYMENT_PLAN.md',
    ROOT/'manifests/accepted-live-state.yaml', ROOT/'manifests/desired-state.yaml',
    ROOT/'proposals/application-upgrade.json', ROOT/'tests/test_application_upgrade.py',
    ROOT/'tests/release_local.py', ROOT/'tests/release_capture_local.py', ROOT/'tests/qualify-workload-local.py']})
INVENTORY = b'[restore_target]\nj2-svpi4mf ansible_host=10.1.2.170 ansible_user=ama\n'


def validate_slot():
    require(yaml.safe_load(read(ROOT/'manifests/operation.yaml')) == {
        'schema_version': 1, 'operation': {'state': 'clean', 'authorization_ready': False}}, 'pending operation')


def check_capture_helper(runtime):
    require(runtime.get('scripts/recurring_node.py') == digest(read(SCRIPTS/'recurring_node.py')),
            'accepted capture helper differs from the rehearsed source')


def check_successor(current, proposal):
    base = current['images']['nautobot_base']
    wheel, = current['custom_image']['python_artifacts']
    require((base['accepted_version'], base['manifest_digest'], wheel['version'], wheel['sha256'])
            != (proposal['nautobot'], proposal['base']['arm64'],
                proposal['nautobot-dns-models'], proposal['wheel_sha256']),
            'proposal already installed')


def build(bundle, previous, start, end):
    validate_slot()
    trial = previous/'trial'
    reviewed = (previous/'reviewed').read_text().strip()
    require(digest(read(trial/'bundle.json')) == reviewed, 'trial approval')
    hashes = json.loads(read(trial/'bundle.json'))
    check_files(trial, hashes)
    runpy.run_path(str(SCRIPTS/'prepare-upgrade.py'))['review_recovery'](previous/'independent')
    for name in ('application-upgrade.json', 'server_inventory.py', 'startup-job-probe.py'):
        require(digest(read(SOURCES[name])) == hashes[name], 'candidate drift')
    worker = json.loads(read(trial/'worker-result.json'))
    proposal = json.loads(read(SOURCES['application-upgrade.json']))
    require(worker['result'] == 'static_image_checks_passed'
            and worker['versions'] == {k: proposal[k] for k in ('nautobot', 'nautobot-dns-models')}
            and all(re.fullmatch('sha256:[0-9a-f]{64}', worker[k]) for k in ('image_id','oci_manifest_digest')),
            'candidate identity')
    baseline = json.loads(read(trial/'operation.json'))
    require(re.fullmatch('/var/tmp/nautobot-image-[a-f0-9]{12}/work/image.oci.tar', baseline['archive']), 'archive')
    from zoneinfo import ZoneInfo
    begin, finish = (datetime.fromisoformat(x) for x in (start, end))
    require(begin.tzinfo and finish.tzinfo and 10800 <= (finish-begin).total_seconds() <= 14400, 'window')
    local_start, local_end = (v.astimezone(ZoneInfo('America/Chicago')) for v in (begin, finish))
    require(local_start.date() == local_end.date() and local_start.hour >= 7, 'daytime window')
    op = {k: baseline[k] for k in ('baseline', 'restic_version', 'archive')}
    op.update(token='nautobot-release-'+secrets.token_hex(12), candidate=worker, trial=reviewed,
              attended_window=dict(start=start, end=end), cutoff=finish.timestamp()-3600,
              runtime=yaml.safe_load(read(SOURCES['accepted-live-state.yaml']))['recurring_logical_promotion']['runtime_sha256'])
    check_capture_helper(op['runtime'])
    pins = previous/'pins'
    desired = yaml.safe_load(read(pins/'desired-state.yaml'))
    old = yaml.safe_load(read(SOURCES['desired-state.yaml']))
    check_successor(old, proposal)
    base = old['images']['nautobot_base']
    core = proposal['nautobot']
    base.update(accepted_version=core, resolved_release='v'+core, source_tag=core+'-py'+proposal['python_tag'],
                reference='docker.io/networktocode/nautobot@'+proposal['base']['arm64'],
                manifest_digest=proposal['base']['arm64'], python_release=desired['images']['nautobot_base']['python_release'])
    plugin = proposal['nautobot-dns-models']
    wheel, = old['custom_image']['python_artifacts']
    wheel.update(version=plugin, filename='nautobot_dns_models-'+plugin+'-py3-none-any.whl', sha256=proposal['wheel_sha256'])
    require(old == desired and re.fullmatch(re.escape(proposal['python_tag'])+r'\.\d+', base['python_release'])
            and read(pins/'requirements.lock') == ('nautobot-dns-models=='+plugin+' --hash=sha256:'+wheel['sha256']+'\n').encode(),
            'unreviewed metadata changes')
    qualified = dict(schema_version=1, qualification='bounded_static_image_checks_passed', platform='linux/arm64',
                     reference='localhost/nautobot-homelab@'+worker['oci_manifest_digest'],
                     manifest_digest=worker['oci_manifest_digest'], image_id=worker['image_id'],
                     archive_sha256=worker['archive_sha256'], trial_manifest_sha256=reviewed,
                     runtime_store_loaded=False, runtime_accepted=False)
    data = {name: read(path) for name, path in SOURCES.items() if name != 'desired-state.yaml'}
    data.update({'operation.json': json.dumps(op, sort_keys=True).encode(), 'inventory.ini': INVENTORY,
                 'inventory.csv': read(trial/'inventory.csv'), 'qualified-image.json': json.dumps(qualified).encode(),
                 'requirements.lock': read(pins/'requirements.lock'), 'desired-state.yaml': read(pins/'desired-state.yaml'),
                 'previous-desired.yaml': read(SOURCES['desired-state.yaml'])})
    bundle.mkdir(mode=0o700)
    for name, raw in data.items():
        (bundle/name).write_bytes(raw)
    manifest = json.dumps({name: digest(raw) for name, raw in data.items()}, sort_keys=True).encode()
    (bundle/'manifest.json').write_bytes(manifest)
    return digest(manifest)


def verify(bundle, reviewed):
    validate_slot()
    raw = read(bundle/'manifest.json')
    require(digest(raw) == reviewed, 'unreviewed bundle')
    files = json.loads(raw)
    check_files(bundle, files)
    require(set(files) | {'manifest.json'} == {p.name for p in bundle.iterdir()}, 'extra files')
    for name, source in SOURCES.items():
        require(files['previous-desired.yaml' if name == 'desired-state.yaml' else name] == digest(read(source)), 'source drift')
    require(read(bundle/'inventory.ini') == INVENTORY, 'target')
    op = json.loads(read(bundle/'operation.json'))
    check_capture_helper(op['runtime'])
    require(re.fullmatch('nautobot-release-[a-f0-9]{24}', op['token']), 'token')
    return op, files


def controller(process, credential, deadline, log):
    process.stdin.write(credential.encode()+b'\n')
    process.stdin.flush()
    while True:
        left = deadline-time.monotonic()
        require(left > 0 and select.select([process.stdout], [], [], left)[0], 'controller deadline')
        line = process.stdout.readline(65536)
        if not line:
            break
        require(log.tell()+len(line) <= 1048576, 'receipt limit')
        if re.fullmatch(b'observe [0-9a-f]{24}\n', line):
            process.stdin.write(line.split()[1]+b'\n')
            process.stdin.flush()
        else:
            log.write(line)
            log.flush()
    return process.wait(timeout=30)


def local_checkpoint(receipts):
    point = receipts.get('checkpoint', {})
    capture = receipts.get('application-capture-result', {})
    return (point.get('storage') == 'local'
            and re.fullmatch('[0-9a-f]{64}', point.get('checkpoint_id') or '') is not None
            and capture.get('mode') == 'capture' and capture.get('capture_passed') is True
            and capture.get('upload_attempted') is False and capture.get('snapshot_id') is None
            and 'failure_class' not in capture and 'capture-failure' not in receipts
            and capture.get('content_sha256') == dict(point.get('sections', ()))
            and len(point.get('sections', ())) == 6)


def failure_status(result):
    receipts = result['receipts']
    readback = receipts.get('readback', {})
    if (result['phase'] == 'serving' and result.get('release') == 'predecessor'
            and all(key in receipts for key in ('upgrade_failed', 'predecessor_verified', 'opening'))
            and receipts['opening']['release'] == readback.get('release') == 'predecessor'
            and readback['timers'] == receipts['admitted']['timers']
            and readback['sample']['count'] > receipts['admitted']['sample']['count']
            and ('migration_started' not in receipts or
                 local_checkpoint(receipts) and
                 receipts.get('data_recovered', {}).get('checkpoint_id') == receipts['checkpoint']['checkpoint_id'])):
        return 'upgrade failed, predecessor serving, independently verify recovery'
    return 'remote operation failed, reconcile node receipts before any further action'


def run(bundle, decision):
    require(decision.stat().st_uid == os.getuid() and not decision.stat().st_mode & 0o077, 'private decision')
    approval = json.loads(read(decision))
    reviewed = approval['manifest_sha256']
    op, files = verify(bundle, reviewed)
    require(approval.get('approved') is True and approval == dict(manifest_sha256=reviewed, token=op['token'], host='j2-svpi4mf',
                             action='attended production upgrade and conditional recovery', approved=True), 'approval')
    now = datetime.now(timezone.utc)
    window = op['attended_window']
    require(datetime.fromisoformat(window['start']) <= now and op['cutoff']-now.timestamp() >= 5400, 'late admission')
    evidence = bundle.with_name(bundle.name+'-attempt')
    evidence.mkdir(mode=0o700)
    token = op['token']
    args = evidence/'inputs.json'
    args.write_text(json.dumps(dict(token=token, reviewed=reviewed, files=dict(files, **{'manifest.json': reviewed}), probes=PROBES)))
    env = {k:v for k,v in os.environ.items() if k in ('HOME','USER','LOGNAME','LANG','SSH_AUTH_SOCK')}
    ssh = ['-oBatchMode=yes', '-oStrictHostKeyChecking=yes', '-oControlMaster=no', '-oControlPath=none',
           '-oServerAliveInterval=15', '-oServerAliveCountMax=3', '-oConnectTimeout=10']
    env.update(PATH=str(Path.home()/'.local/bin')+':'+os.defpath, ANSIBLE_CONFIG=str(bundle/'ansible.cfg'),
               ANSIBLE_HOST_KEY_CHECKING='True', PYTHONDONTWRITEBYTECODE='1', ANSIBLE_SSH_ARGS=' '.join(ssh))
    status = 'staging failed'
    try:
        with (evidence/'stage.log').open('xb') as stage:
            subprocess.run(['/bin/bash', str(bundle/'run-with-ansible-local-temp.sh'), 'ansible-playbook',
                            '-i', str(bundle/'inventory.ini'), str(bundle/'stage-release.yaml'), '-e', '@'+str(args)],
                           env=env, cwd=bundle, stdout=stage, stderr=subprocess.STDOUT, check=True, timeout=600)
        status = 'admission failed'
        verify(bundle, reviewed)
        credential = runpy.run_path(str(SCRIPTS/'startup-browser-probe.py'))['password']()
        seconds = int(datetime.fromisoformat(window['end']).timestamp()-time.time())
        require(seconds >= 9000, 'insufficient time after staging')
        command = ['ssh', '-T', *ssh, 'ama@10.1.2.170', 'sudo', '-n', '/usr/bin/systemd-run',
                   '--unit='+token, '--uid=nautobot', '--gid=nautobot', '--pipe', '--wait', '--quiet',
                   '--property=UMask=0077', '--property=LimitCORE=0', '--property=RuntimeMaxSec='+str(seconds),
                   '/usr/bin/python3', '-B', '/run/'+token+'/release_node.py', reviewed]
        status = 'reconcile node receipts before any further action'
        with (evidence/'stdout').open('xb') as log, (evidence/'stderr').open('xb') as err:
            process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, bufsize=0, env=env)
            try:
                code = controller(process, credential, time.monotonic()+seconds+60, log)
            finally:
                process.stdin.close()
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=15)
        result = json.loads(read(evidence/'stdout'))
        if code:
            status = failure_status(result)
            raise RuntimeError(status)
        receipts = result['receipts']
        require(receipts['admitted']['timers'] == receipts['readback']['timers']
                and receipts['readback']['release'] == 'candidate'
                and receipts['readback']['sample']['count'] > receipts['admitted']['sample']['count']
                and all(name in receipts for name in ('checkpoint','migration_started','candidate_verified','opening'))
                and local_checkpoint(receipts) and 'upgrade_failed' not in receipts, 'incomplete acceptance evidence')
        require(result['phase'] == 'serving' and result['release'] == 'candidate', 'missing serving result')
        status = 'candidate serving, reconcile weekly discovery metadata'
        verify(bundle, reviewed)
        prior = {k: op['runtime']['metadata/'+k] for k in ('desired-state.yaml', 'qualified-image.json')}
        refresh = evidence/'refresh.json'
        refresh.write_text(json.dumps(dict(token=token, serving=True, prior=prior, files=files)))
        with (evidence/'refresh.log').open('xb') as log:
            subprocess.run(['/bin/bash', str(bundle/'run-with-ansible-local-temp.sh'), 'ansible-playbook',
                            '-i', str(bundle/'inventory.ini'), str(bundle/'refresh-release.yaml'), '-e', '@'+str(refresh)],
                           env=env, cwd=bundle, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
        status = 'candidate serving, review acceptance and next scheduled backup'
    finally:
        (evidence/'result').write_text(status+'\n')


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('bundle', type=Path)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument('--prepare', nargs=3, metavar=('TRIAL_EVIDENCE','START','END'))
    actions.add_argument('--check', type=Path)
    actions.add_argument('--decision', type=Path)
    args = parser.parse_args()
    parent = args.bundle.parent
    require(parent.resolve() == parent and parent.stat().st_uid == os.getuid()
            and not parent.stat().st_mode & 0o077, 'private absolute directory required')
    if args.prepare:
        previous, start, end = args.prepare
        print(build(args.bundle, Path(previous), start, end))
    elif args.check:
        verify(args.bundle, read(args.check).decode().strip())
        print('verified offline')
    else:
        run(args.bundle, args.decision)
