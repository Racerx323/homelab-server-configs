#!/usr/bin/env python3
"""Run the primary-first fixture in an offline, disposable Podman container."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import sys

REPO = Path(__file__).resolve().parents[2]


ADMIN_TRANSPORT = r"""#!/bin/bash
set -euo pipefail
while [[ $1 = -o ]]; do shift 2; done
if [[ $0 = */admin-scp ]]; then
    [[ $# = 4 && $1 = -p && $2 = -- ]]
    host=${4%%:*}
else
    host=$1
fi
case "$host" in
    pi@10.1.0.53) node=$fixture_node_a ;;
    pi@10.1.0.54) node=$fixture_node_b ;;
    *) exit 64 ;;
esac
[[ "$node" =~ ^[a-f0-9]{64}$ ]] || { echo "invalid disposable container identity" >&2; exit 64; }
if [[ $0 = */admin-scp ]]; then
    target=${4#*:}
    [[ $target =~ ^/tmp/caddy-serving-health-[[:alnum:]-]+.tar$ ]]
    exec podman exec -i "$node" bash -ec 'umask 077; set -C; cat >"$1"' _ "$target" <"$3"
fi
shift
command_line="$*"
[[ "$command_line" = 'cd / && sudo -n /usr/bin/timeout '* ]]
phase=${command_line#* -s -- }
phase=${phase%% *}
echo "$phase $host" >>transport.log
result=$(podman exec -i -e CADDY_SERVING_HEALTH_PRODUCTION_PATH_TEST=1 \
    -e CADDY_SERVING_HEALTH_BUSCTL_COMMAND=/fixture/busctl \
    -e CADDY_SERVING_HEALTH_IP_COMMAND=/fixture/ip \
    -e CADDY_SERVING_HEALTH_DNS_DIG_COMMAND=/fixture/sampler-dig \
    -e CADDY_SERVING_HEALTH_CURL_COMMAND=/fixture/sampler-curl \
    "$node" bash -c 'sudo(){ [[ $1 = -n ]] && shift && "$@"; }; '"$command_line") || { rc=$?; printf '%s\n' "$result"; exit "$rc"; }
if [[ $phase = admin-prepare && $scenario = unprepared || $phase = admin-accept && $scenario = interrupted ]]; then
    exit 255
fi
if [[ $phase = admin-drain || $phase = admin-return ]]; then
    active=$(podman exec "$node" systemctl show keepalived.service -p ActiveState --value)
    case "$phase:$active" in
        admin-drain:inactive) echo node-b >owner ;;
        admin-return:active) echo node-a >owner ;;
        *) exit 1 ;;
    esac
fi
if [[ $phase = admin-publish ]]; then
    rev=${result%%$'\t'*}
    [[ $rev =~ ^[0-9]{8}T[0-9]{6}Z-[a-f0-9-]{36}$ ]]
    podman exec "$fixture_node_a" test -s /fixture/validation-dispatch.jsonl
    podman exec "$fixture_node_a" test /etc/caddy/current -ef /etc/caddy/releases/baseline
    podman exec "$fixture_node_a" tar -C "/var/lib/caddy-sync/outbound/$rev" -cf - . |
        podman exec -i "$fixture_node_b" bash -ec 'mkdir /fixture/transport; tar -C /fixture/transport -xf -'
    podman exec "$fixture_node_b" python3 -IB /repo/Caddy/tests/application-onboarding-regression.py --admin-receive "$rev" >&2
fi
printf '%s\n' "$result"
"""

ADMIN_CHECK = r"""
for node in "$fixture_node_a" "$fixture_node_b"; do
    podman exec "$node" bash -ec '
        test /etc/caddy/current -ef /etc/caddy/releases/baseline
        test -z "$(find /tmp -name "caddy-serving-health-*" -print -quit)"
        test ! -e /run/caddy-admin
        test ! -e /etc/systemd/system/caddy.service.d/private-admin.conf
        test ! -e /run/systemd/system/caddy.service.d/zz-private-admin-transition.conf
        test -z "$(find /var/lib/caddy-sync/{outbound,incoming/node-a,quarantine} -mindepth 1 -print -quit)"
        systemctl is-active --quiet caddy
        systemctl is-active --quiet caddy-lsyncd
        curl -fsS --max-time 3 http://127.0.0.1:2019/config/admin/listen | grep -Fx "\"127.0.0.1:2019\""
    '
done
"""


def admin_suite():
    """Run the neutral pair with real service managers and isolated transfer."""
    import re
    import shutil
    assert __debug__
    image = subprocess.check_output(['podman', 'image', 'inspect', '--format', '{{.Id}}',
                                     'localhost/caddy-application-validation:local'], text=True).strip()
    outer = (REPO/'Caddy/scripts/run-serving-health-deployment-outer.sh').read_text()
    txn = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
    assert 'readonly transaction_sha256='+hashlib.sha256(txn.encode()).hexdigest() in outer
    assert txn.count('readonly admin_binding=inactive') == 1
    print('image', image, 'outer', hashlib.sha256(outer.encode()).hexdigest(), flush=True)
    for case in ('unprepared', 'interrupted', 'paired'):
        with tempfile.TemporaryDirectory(prefix='admin-pair-') as temp:
            root = Path(temp)
            (root/'owner').write_text('node-a\n')
            (root/'probes').mkdir(mode=0o700)
            (root/'tls').mkdir()
            cert = root/'tls/fullchain.pem'
            subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes',
                            '-days','3','-subj','/CN=*.local.theama.co','-addext','subjectAltName=DNS:*.local.theama.co',
                            '-keyout',str(root/'tls/privkey.pem'),'-out',str(cert)], check=True, stderr=subprocess.DEVNULL)
            for name in ['leaf.pem','intermediates.pem']:
                shutil.copyfile(cert, root/'tls'/name)
            (root/'tls/certificate-manifest.json').write_text('{}\n')
            for var, name in [('RECONCILER','reconciler'), ('FINALIZER','finalizer')]:
                source = Path(os.environ['CADDY_ACCEPTED_'+var+'_FIXTURE'])
                assert source.is_file() and not source.is_symlink()
                shutil.copyfile(source, root/name)
            env = dict(os.environ, scenario=case)
            nodes = []
            test = '/repo/Caddy/tests/application-onboarding-regression.py'
            try:
                for role, host in [('node-a','j1-svpihole0'),('node-b','j1-svpihole00')]:
                    node = subprocess.check_output([
                        'podman','run','-d','--pull=never','--network=none','--cap-add=NET_ADMIN',
                        '--systemd=always','--hostname',host,'--entrypoint','/lib/systemd/systemd',
                        '-v',str(REPO/'Caddy')+':/repo/Caddy:ro','-v',temp+':/pair:ro','-v',temp+'/probes:/probes:rw',
                        '-e','CADDY_VALIDATION_CONTAINER=1','-e','PRIMARY_CASE=admin',
                        '-e','CADDY_ACCEPTED_RECONCILER_FIXTURE=/pair/reconciler',
                        '-e','CADDY_ACCEPTED_FINALIZER_FIXTURE=/pair/finalizer',
                        '-e','CERT_FIXTURE_ROOT=/fixture',image,'--unit=basic.target'], text=True).strip()
                    nodes.append(node)
                    subprocess.run(['podman','exec',node,'timeout','15','systemctl','start','basic.target'],check=True)
                    baseline = subprocess.check_output(['podman','exec',node,'python3','-IB',test,'--admin-node',role],
                                                       text=True,timeout=40).splitlines()[-1]
                    assert re.fullmatch('[0-9a-f]{64}',baseline) and env.get('baseline',baseline)==baseline
                    subprocess.run(['podman','exec','-d',node,'python3','-IB',test,'--admin-probe',role],check=True)
                    env['baseline'] = baseline
                    env['fixture_'+role.replace('-','_')] = node
                # Bind only the disposable copy. No selectable operation is created.
                repo = root/'repo'
                for folder in ('scripts', 'tests', 'manifests', 'systemd/caddy.service.d'):
                    (repo/'Caddy'/folder).mkdir(parents=True, exist_ok=True)
                inputs = ['Caddy/systemd/caddy.service.d/private-admin.conf', 'Caddy/scripts/publish-release-v2.sh']
                for name in inputs:
                    shutil.copyfile(REPO/name, repo/name)
                records = subprocess.check_output(['sha256sum',*inputs],cwd=repo)
                binding = hashlib.sha256(('baseline\t'+baseline+'\n').encode()+records).hexdigest()
                spec = 'Caddy/manifests/serving-health-operation.yaml'
                original = (REPO/spec).read_text()
                assert 'readonly operation_sha256='+hashlib.sha256(original.encode()).hexdigest() in outer
                selected = txn.replace('readonly admin_binding=inactive','readonly admin_binding='+binding)
                selected_hash = hashlib.sha256(selected.encode()).hexdigest()
                (repo/'Caddy/scripts/apply-serving-health-deployment.sh').write_text(selected)
                plan = original.replace('status: inactive','status: isolated-qualification').replace(
                    hashlib.sha256(txn.encode()).hexdigest(), selected_hash)
                plan += 'scope: private-administration\nadmin_parent: baseline\nadmin_baseline: '+baseline+'\n'
                (repo/spec).write_text(plan)
                launcher = repo/'Caddy/scripts/run-serving-health-deployment-outer.sh'
                launcher.write_text(outer.replace(hashlib.sha256(txn.encode()).hexdigest(),selected_hash).replace(
                    hashlib.sha256(original.encode()).hexdigest(),hashlib.sha256(plan.encode()).hexdigest()))
                for name in ('admin-ssh','admin-scp'):
                    adapter = repo/'Caddy/tests'/name
                    adapter.write_text(ADMIN_TRANSPORT)
                    adapter.chmod(0o700)
                completed = subprocess.run(['bash',str(launcher),'--production-path-test'],
                                           cwd=root,env=env,check=False,timeout=320)
                proof, = root.glob('proof.*')
                if completed.returncode:
                    raise RuntimeError(f"{case} driver exited {completed.returncode}")
                assert (proof/'admin-result.tsv').read_text() == case+'\t'+('0' if case=='paired' else '1')+'\n'
                for role in ('node-a','node-b'):
                    for phase in ('upload-prepare','upload-copy','upload-accept','readback','disposition'):
                        assert (proof/f'{role}-{phase}.status').read_text()=='0\n'
                if case != 'paired':
                    label = 'prepare-b' if case=='unprepared' else 'accept-b'
                    assert (proof/(label+'.status')).read_text()=='255\n'
                    assert not (proof/'promote-a.status').exists()
                subprocess.run(['bash','-euo','pipefail','-c',ADMIN_CHECK],cwd=root,env=env,check=True,timeout=30)
                print(case, 'passed', flush=True)
            except BaseException:
                for status in root.glob('proof.*/*.status'):
                    if status.read_text().strip()!='0':
                        print(status.name, status.read_text().strip(), status.with_suffix('.stdout').read_text()[-240:])
                for p in root.glob('proof.*/*.stderr'):
                    if p.stat().st_size:
                        print(p.name,p.read_text()[-700:],file=sys.stderr)
                for log in root.glob("transport.log"):
                    print(log.read_text()[-500:])
                for node in nodes:
                    subprocess.run(['podman','exec',node,'bash','-c',
                        'tail -n 8 /fixture/transport.log /tmp/caddy-serving-health-*/evidence/*.stderr 2>/dev/null; ss -lnt; '
                        'journalctl -u caddy -u caddy-sync-reconcile --no-pager -n 8 | cut -c1-180'],timeout=10)
                raise
            finally:
                if nodes:
                    subprocess.run(['podman','rm','-f',*nodes],check=True,timeout=35,stdout=subprocess.DEVNULL)


def main():
    if sys.argv[1:] == ['--private-admin']:
        admin_suite()
        return
    assert sys.argv[1:] in ([], ['--primary-validation-tools'])
    os.umask(0o077)
    fixture = Path(os.environ['CADDY_ACCEPTED_RECONCILER_FIXTURE'])
    assert fixture.is_absolute() and fixture.is_file() and not fixture.is_symlink()
    assert ':' not in str(fixture) and '\n' not in str(fixture)
    finalizer = Path(os.environ['CADDY_ACCEPTED_FINALIZER_FIXTURE'])
    assert finalizer.is_absolute() and finalizer.is_file() and not finalizer.is_symlink()
    assert ':' not in str(finalizer) and '\n' not in str(finalizer)
    graph = subprocess.check_output([
        sys.executable, '-IB', str(REPO/'Caddy/tests/application-onboarding-regression.py'), '--source-graph',
    ], text=True)
    inputs = {str((REPO/name).resolve()): digest for name, digest in json.loads(graph).items()}
    finalizer_digest = hashlib.sha256(finalizer.read_bytes()).hexdigest()
    reconciler_digest = hashlib.sha256(fixture.read_bytes()).hexdigest()
    evidence = Path(tempfile.mkdtemp(prefix='caddy-application-qualification-', dir='/tmp'))
    name = evidence.name
    image = 'localhost/caddy-auth-validation:latest'
    result = dict(status='failed', network='none', evidence=str(evidence))
    result.update(inputs=inputs, accepted_finalizer_sha256=finalizer_digest,
                  accepted_reconciler_sha256=reconciler_digest,
                  mode='primary-validation-tools' if sys.argv[1:] else 'complete')
    print(evidence, flush=True)
    try:
        result['image'] = subprocess.check_output(['podman', 'image', 'inspect', '--format', '{{.Id}}', image], text=True).strip()
        command = ['podman', 'run', '--rm', '--pull=never', '--name', name, '--network=none', '--cap-add=NET_ADMIN',
                   '--env', 'CADDY_VALIDATION_CONTAINER=1', '--env', 'CADDY_ACCEPTED_RECONCILER_FIXTURE=/accepted-reconciler.sh',
                   '--env', 'CADDY_ACCEPTED_FINALIZER_FIXTURE=/accepted-finalizer.sh',
                   '--volume', str(REPO.parent)+':/workspace:ro', '--volume', str(evidence)+':/evidence',
                   '--volume', str(fixture)+':/accepted-reconciler.sh:ro',
                   '--volume', str(finalizer)+':/accepted-finalizer.sh:ro', result['image'], '-lc',
                   'python3 /workspace/homelab-server-configs/Caddy/tests/application-onboarding-regression.py'+(' --primary-validation-tools' if sys.argv[1:] else '')]
        # Replacement exercises a staged publisher alongside the retained installed one.
        recipe = (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()
        if 'application_action\treplace' in recipe:
            installed = subprocess.check_output([
                'git', 'show', '0613b898de88961c270185534c2e087206bd9173:Caddy/scripts/publish-release-v2.sh',
            ], cwd=REPO)
            result['accepted_publisher_sha256'] = hashlib.sha256(installed).hexdigest()
            assert 'publisher_baseline_sha256\t'+result['accepted_publisher_sha256'] in recipe
            (evidence/'installed-publisher.sh').write_bytes(installed)
        with (evidence/'qualification.log').open('wb') as log:
            completed = subprocess.run(command, stdout=log, stderr=log, timeout=1800)
        result.update(exit=completed.returncode, status='passed' if completed.returncode == 0 else 'failed')
    except (OSError, subprocess.SubprocessError) as error:
        result['launch_error'] = str(error)
        raise
    finally:
        # Exact named test container only, including interrupted fixture runs.
        try:
            exists = subprocess.run(['podman', 'container', 'exists', name], capture_output=True).returncode
            if exists == 0:
                result['cleanup_status'] = subprocess.run(['podman', 'rm', '--force', name], capture_output=True).returncode
            else:
                result['cleanup_status'] = 0 if exists == 1 else exists
        except OSError as error:
            result['cleanup_status'] = None
            result['cleanup_error'] = str(error)
        if result['cleanup_status'] != 0:
            result['status'] = 'failed'
        (evidence/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    raise SystemExit(0 if result['status'] == 'passed' else 1)


if __name__ == '__main__':
    main()
