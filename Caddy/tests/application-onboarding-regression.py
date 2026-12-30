#!/usr/bin/env python3
"""Primary-first entrypoint regression in a disposable, offline container.

Reuse the serialized SSH/filesystem adapter, with native Caddy reloads and HTTPS
requests. Network identities and systemd/lsyncd scheduling are isolated substitutes;
real publishers, finalizers and accepted reconciler produce all release effects.
"""
import hashlib
from contextlib import contextmanager
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import re
import shlex
import tempfile
import tarfile

sys.dont_write_bytecode = True
SOURCE = Path(__file__).resolve()
REPO = SOURCE.parents[2]
spec = importlib.util.spec_from_file_location('release_fixture', SOURCE.with_name('certificate-release-regression.py'))
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)
BASE_SWITCH = release.switch
EXPECTED_STATUS = {
    'publisher-boundaries': 0, 'success': 0, 'primary-reload': 1, 'primary-http': 22,
    'secondary-drift': 2, 'secondary-http': 2, 'timeout': 2, 'recovery-failure': 125,
    'exposure-tamper': 2, 'webmin-source': 0,
}
TRIALS = {'trial-success': 0, 'trial-timeout': 1, 'trial-lost-reply': 1, 'trial-secondary-timeout': 1, 'trial-recovery-failure': 125, 'trial-incomplete': 125}
EXPECTED_STATUS.update(TRIALS)
NARROW = {"trial-primary-only-success": 0, "trial-primary-only-http": 1, "trial-primary-only-install-failure": 1}
EXPECTED_STATUS.update(NARROW)
CASES = list(EXPECTED_STATUS)
WITHDRAW = {'withdraw-success': 0, 'withdraw-secondary-failure': 1}
EXPECTED_STATUS.update(WITHDRAW)
REPLACE = {'replace-success': 0, 'replace-secondary-failure': 1}
EXPECTED_STATUS.update(REPLACE)
GRAPH_FILES = [
    'Caddy/scripts/' + name for name in ['publish-release-v2.sh',
    'apply-serving-health-deployment.sh', 'run-serving-health-deployment-outer.sh',
    'validate-caddy-isolated.sh', 'finalize-incoming-release-v2.sh', 'reconcile-release-v2.sh']]
GRAPH_FILES += ['Caddy/tests/' + name for name in ['application-onboarding-regression.py',
    'application-onboarding-regression.sh', 'certificate-release-regression.py',
    'run-application-qualification.py', 'deployable-successor-policy.sh']]
GRAPH_FILES += ['Caddy/manifests/' + name for name in ['serving-health-operation.yaml',
    'certificate-release-inputs.tsv', 'deployable-successor.tsv',
    'deployable-successor-coverage.tsv', 'current-live-state.tsv',
    'serving-health-production.tsv', 'accepted-live-artifacts.tsv', 'production-artifacts.tsv']]
GRAPH_FILES += ['../homelab-monitoring-observability/uptime-kuma/proposals/20-uptime-kuma.caddy',
                'Caddy/proposals/20-apprise.caddy', 'Caddy/proposals/recurring/20-apprise.caddy', 'Webmin/proposals/30-webmin-example.caddy']


def source_graph():
    paths = set(GRAPH_FILES)
    recipe = dict(line.split('\t') for line in (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()[1:])
    if recipe.get('release_kind') == 'application' and recipe.get('application_action') != 'withdraw':
        paths.add('../' + recipe['application_fragment_source'])
    return {name: release.digest(REPO/name) for name in sorted(paths)}


def qualification_cases():
    operation = (REPO/'Caddy/manifests/serving-health-operation.yaml').read_text()
    fields = dict(re.findall(r'^([a-z0-9_]+): (\S+)$', operation, re.M))
    profile = fields.get('qualification_profile', 'paired-application')
    if profile == 'paired-replacement':
        assert 'application_action\treplace' in (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()
        return list(REPLACE)
    if profile == 'paired-withdrawal':
        recipe = (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()
        assert 'application_action\twithdraw' in recipe
        return list(WITHDRAW)
    if profile == 'paired-application':
        return CASES
    assert profile == 'primary-validation-diagnostic', 'unknown qualification profile'
    assert fields.get('status') == 'defined-unexecuted' and fields.get('scope') == 'application-onboarding'
    targets = re.search(r'^targets:\n(.*?)(?=^[a-z_]+:|\Z)', operation, re.M|re.S)
    assert targets and targets[1].splitlines() == ['- pi@10.1.0.53'], 'primary-only target binding'
    entries = [line.split('\t') for line in (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()[1:]]
    recipe = dict(entries)
    assert len(recipe) == len(entries), 'duplicate recipe binding'
    required = {'release_kind': 'application', 'validation_tools_trial': 'primary',
                'application_diagnostic_scope': 'primary-ipv4', 'application_trial_seconds': '660',
                'application_diagnostic_seconds': '240', 'application_http_status': '200',
                'application_probe_path': 'session_login.cgi',
                'application_fqdn': 'webmin-example.local.theama.co',
                'application_fragment_source': 'homelab-server-configs/Webmin/proposals/30-webmin-example.caddy'}
    for key, expected in required.items():
        assert recipe.get(key) == expected, 'diagnostic binding: '+key
    for key, filename in [('helper', 'validate-caddy-isolated.sh'), ('finalizer', 'finalize-incoming-release-v2.sh'), ('reconciler', 'reconcile-release-v2.sh')]:
        assert recipe.get('validation_'+key+'_sha256') == release.digest(REPO/'Caddy/scripts'/filename), key
    return list(NARROW)


def coverage_rows():
    for case in qualification_cases():
        phase = ('pre-mutation' if case == 'publisher-boundaries' else
                 'pre-exposure' if case == 'exposure-tamper' else
                 'convergence' if case.startswith('secondary-') or case == 'timeout' else
                 'accepted-path' if case in ('success', 'webmin-source', 'withdraw-success', 'replace-success') else 'recovery')
        entrypoint = 'outer' if case in REPLACE or case in ['publisher-boundaries', 'timeout', 'trial-primary-only-install-failure', 'withdraw-secondary-failure'] else 'transaction'
        expectation = 'reach' if case == 'publisher-boundaries' else 'accept' if EXPECTED_STATUS[case] == 0 else 'reject'
        yield ['application-' + case, phase, entrypoint, expectation,
               'decisions/application-' + case + '.tsv', 'raw/application-' + case + '.json']


def weekly_route(recipe):
    return (recipe.get('application_action') != 'withdraw' and
            recipe.get('application_fqdn') == 'apprise.local.theama.co')


def definition_check():
    operation = (REPO/'Caddy/manifests/serving-health-operation.yaml').read_text()
    entries = re.findall(r'^([a-z0-9_]+): (\S+)$', operation, re.M)
    fields = dict(entries)
    assert len(fields) == len(entries), 'duplicate operation field'
    assert fields['transaction_sha256'] == release.digest(REPO/fields['transaction'])
    if fields.get('status') == 'inactive':
        assert fields['action'] == 'none'
        return
    assert fields['status'] == 'defined-unexecuted' and fields['scope'] == 'application-onboarding'
    for key, path in [('state_contract_sha256', fields['state_contract']),
                      ('production_contract_sha256', fields['production_contract']),
                      ('certificate_inputs_sha256', 'Caddy/manifests/certificate-release-inputs.tsv'),
                      ('coverage_sha256', 'Caddy/manifests/deployable-successor-coverage.tsv'),
                      ('regression_sha256', 'Caddy/tests/application-onboarding-regression.sh'),
                      ('fixture_sha256', 'Caddy/tests/application-onboarding-regression.py'),
                      ('qualification_launcher_sha256', 'Caddy/tests/run-application-qualification.py'),
                      ('authorization_policy_sha256', 'Caddy/tests/deployable-successor-policy.sh')]:
        assert fields[key] == release.digest(REPO/path), key
    assert 'readonly certificate_inputs_sha256=' + fields['certificate_inputs_sha256'] in (REPO/fields['transaction']).read_text()
    recipe_entries = [line.split('\t') for line in (REPO/fields['certificate_inputs']).read_text().splitlines()[1:]]
    recipe = dict(recipe_entries)
    assert len(recipe) == len(recipe_entries)
    assert recipe['release_kind'] == 'application'
    if 'application_trial_seconds' in recipe:
        assert recipe['application_trial_seconds'] == '660'
    if 'application_diagnostic_seconds' in recipe:
        assert recipe.get('application_trial_seconds') == '660' and recipe['application_diagnostic_seconds'] == '240'
    assert recipe['publisher_candidate_sha256'] == release.digest(REPO/'Caddy/scripts/publish-release-v2.sh')
    assert recipe['reconciler_installed_sha256'] == release.accepted_hash('protocol_v2_reconciler')
    assert recipe['finalizer_sha256'] == release.accepted_hash('protocol_v2_finalizer')
    if recipe.get('application_action') == 'replace':
        assert fields['qualification_profile'] == 'paired-replacement'
        assert recipe['publisher_baseline_sha256'] == release.accepted_hash('protocol_v2_publisher')
        if weekly_route(recipe):
            assert recipe['application_fragment_name'] == '20-apprise.caddy'
        else:
            assert recipe['application_fragment_name'] == '10-pihole-admin.caddy'
            assert recipe['application_fragment_source'] == 'homelab-server-configs/Caddy/proposals/10-pihole-admin.caddy'
            assert recipe['application_fqdn'] == 'pihole-admin.local.theama.co'
            assert recipe['application_probe_path'] == 'admin/login.php' and recipe['application_http_status'] == '200'
        assert not any(k.startswith(('application_diagnostic_', 'application_trial_', 'validation_tools_')) for k in recipe)
        assert recipe['application_installed_validator_sha256'] == release.digest(REPO/'Caddy/scripts/validate-caddy-isolated.sh')
        path = REPO.parent/recipe['application_fragment_source']
        parent = REPO/'Caddy/configs/caddy/conf.d'/path.name
        assert path.resolve() == path and parent.resolve() == parent
        assert recipe['application_previous_sha256'] == release.digest(parent)
        assert recipe['application_fragment_sha256'] == release.digest(path)
        if weekly_route(recipe):
            check_replacement(recipe, parent, path)
        else:
            before = b'\t\t\thealth_interval 30s\n'
            assert parent.read_bytes().count(before) == 1
            assert path.read_bytes() == parent.read_bytes().replace(before, b'\t\t\thealth_interval 5s\n')
    elif 'application_action' in recipe:
        assert recipe['application_action'] == 'withdraw' and 'application_fragment_source' not in recipe
        assert recipe['application_http_status'] == '421'
        assert re.fullmatch(r'[2-7][0-9]-[a-z0-9-]+\.caddy', recipe['application_fragment_name'])
        assert re.fullmatch(r'[0-9a-f]{64}', recipe['application_fragment_sha256'])
    else:
        assert recipe['application_fragment_name'] != '20-apprise.caddy'
        source = recipe['application_fragment_source']
        assert re.fullmatch(r'homelab-[a-z0-9-]+/(?:[A-Za-z0-9_-]+/)+[2-7][0-9]-[a-z0-9-]+\.caddy', source)
        path = REPO.parent/source
        assert path.resolve() == path and path.name == recipe['application_fragment_name']
        assert recipe['application_fragment_sha256'] == release.digest(path)
    assert recipe['baseline_revision'] == recipe['tls_source_revision']
    assert recipe['baseline_manifest_sha256'] == recipe['tls_source_manifest_sha256']
    assert re.fullmatch(r'[a-z0-9-]+\.local\.theama\.co', recipe['application_fqdn'])
    assert re.fullmatch(r'(?:[A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+/?', recipe['application_probe_path'])
    assert not {'.', '..'}.intersection(recipe['application_probe_path'].split('/'))
    if recipe.get('application_action') != 'withdraw':
        if weekly_route(recipe):
            assert recipe['application_installed_validator_sha256'] == release.digest(REPO/'Caddy/scripts/validate-caddy-isolated.sh')
            assert recipe['application_fragment_source'] in ('homelab-server-configs/Caddy/proposals/20-apprise.caddy',
                'homelab-server-configs/Caddy/proposals/recurring/20-apprise.caddy')
            assert recipe['application_probe_path'] == 'notify/apprise'
            assert recipe['application_http_status'] == '403'
        else:
            assert re.fullmatch(r'[23][0-9]{2}', recipe['application_http_status'])
    actual = [line.split('\t') for line in (REPO/'Caddy/manifests/deployable-successor-coverage.tsv').read_text().splitlines()[1:]]
    assert actual == list(coverage_rows()), 'primary-first coverage contract'


def validation_tools_tests():
    """Real file/payload/recovery functions; map privileged paths/ownership locally.

    Service control and process lookup are stand-ins. This proves no target
    capability, writable systemd context or capacity result.
    """
    source = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
    outer = (REPO/'Caddy/scripts/run-serving-health-deployment-outer.sh').read_text()
    names = re.findall(r'^(application_validation_[a-z_]+)\(\) \{', source, re.M)
    names += ['regular_file', 'path_absent', 'release_identifier', 'require', 'require_equal',
              'certificate_setting', 'certificate_hash', 'certificate_release_integrity',
              'application_fragment', 'application_replacement', 'application_paired_change', 'application_weekly_import', 'application_withdrawal', 'application_baseline', 'application_recovery_clock', 'application_restore', 'application_trial_inventory',
              'application_trial_wait_idle', 'application_trial_contain', 'application_trial_quiesce',
              'application_trial_restore', 'application_trial_resume', 'capture_command',
              'require_exact_directory_inventory', 'require_empty_or_absent_sync_directory']
    functions = '\n'.join(re.search(r'^'+name+r'\(\) \{\n.*?^\}', source, re.M|re.S)[0] for name in names)
    primary = re.search(r'^application_primary\(\) \(\n.*?^\)', source, re.M|re.S)[0]
    payload_functions = '\n'.join(re.search(r'^'+name+r'\(\) \{\n.*?^\}', outer, re.M|re.S)[0]
                                  for name in ['credential_account', 'credential_scope', 'build_payload', 'application_payload_validation_tools'])
    cases = ['success', 'publisher-failure', 'install-helper', 'install-finalizer',
             'install-reconciler', 'interrupt', 'backup-failure', 'unexpected-helper',
             'bad-payload', 'restore-failure', 'unknown-current', 'unknown-prepared', 'xattr', 'request-failure', 'absent-prepared',
             'paired-success', 'paired-publisher-failure', 'paired-request-failure']
    for case in cases:
        with tempfile.TemporaryDirectory(prefix='caddy-tool-contract-') as temporary:
            root = Path(temporary); payload = root/'payload'; evidence = root/'evidence'
            scripts = root/'repository/Caddy/scripts'; scripts.mkdir(parents=True)
            libexec = root/'libexec'; libexec.mkdir(); evidence.mkdir()
            (payload/'manifests').mkdir(parents=True)
            prepared = root/'prepared'; prepared.mkdir()
            baseline = root/'releases/baseline'; (baseline/'conf.d').mkdir(parents=True)
            (baseline/'Caddyfile').write_text('fixture configuration\n')
            (baseline/'manifest.sha256').write_text(hashlib.sha256((baseline/'Caddyfile').read_bytes()).hexdigest()+'  ./Caddyfile\n')
            (root/'current').symlink_to(baseline)
            if case == 'absent-prepared':
                prepared.rmdir()
            original = {}
            recipe = dict(validation_tools_trial='primary', application_diagnostic_scope='primary-ipv4',
                          application_diagnostic_seconds='240', application_trial_seconds='660',
                          release_kind='application', baseline_revision='baseline',
                          baseline_manifest_sha256=hashlib.sha256((baseline/'manifest.sha256').read_bytes()).hexdigest(),
                          application_fragment_name='30-test.caddy')
            if case.startswith('paired-'):
                recipe.pop('application_diagnostic_scope')
                recipe.pop('application_diagnostic_seconds')
            for filename, destination, old, new in [
                ('validate-caddy-isolated.sh', 'validate-caddy-isolated.sh', None, 'validation_helper_sha256'),
                ('finalize-incoming-release-v2.sh', 'finalize-incoming-release-v2.sh', 'finalizer_sha256', 'validation_finalizer_sha256'),
                ('reconcile-release-v2.sh', 'reconcile-release.sh', 'reconciler_installed_sha256', 'validation_reconciler_sha256')]:
                data = ('#!/bin/bash\n# '+filename+'\nexit 0\n').encode()
                (scripts/filename).write_bytes(data); recipe[new] = hashlib.sha256(data).hexdigest()
                if old:
                    original[destination] = ('#!/bin/bash\n# original '+filename+'\n').encode()
                    (libexec/destination).write_bytes(original[destination]); (libexec/destination).chmod(0o750)
                    recipe[old] = hashlib.sha256(original[destination]).hexdigest()
            (scripts/'publish-release-v2.sh').write_text('#!/bin/bash\nexit 28\n')
            (payload/'manifests/certificate-release-inputs.tsv').write_text(''.join(k+'\t'+v+'\n' for k,v in recipe.items()))
            (scripts.parent/'manifests').mkdir()
            shutil.copy2(payload/'manifests/certificate-release-inputs.tsv', scripts.parent/'manifests/certificate-release-inputs.tsv')
            controller = root/'systemctl'
            controller.write_text('#!/bin/bash\nprintf "%s\\n" "$*" >>"$CALLS"\nif [[ $1 = show ]]; then echo 0; fi\n')
            controller.chmod(0o700)
            lookup = root/'pgrep'; lookup.write_text('#!/bin/bash\nexit 1\n'); lookup.chmod(0o700)
            prelude = f'''set -Eeuo pipefail
prefix=test
payload_root={shlex.quote(str(payload))}
evidence_root={shlex.quote(str(evidence))}
payload_stage=$payload_root
operation_scope=application-onboarding
payload_archive={root}/payload.tar
repository_root={root}/repository
workstation_evidence=$evidence_root
node_role=node-a
systemctl_command={controller}
sleep_command=/bin/sleep
sync_user=fixture
incoming_root={root}/incoming
outgoing_root={root}/outgoing
releases_root={root}/releases
finalizer_command={libexec}/finalize-incoming-release-v2.sh
target_revision_argument=''
certificate_serving_check() {{ :; }}
release_operation() {{ return 0; }}
application_payload_fragment() {{ printf 'fragment\\n' >"$payload_root/manifests/application.caddy"; }}
'''
            mapped = functions+'\n'+primary
            for old, new in [('/usr/local/libexec', str(libexec)),
                             ('/var/lib/caddy-sync/prepared', str(prepared)),
                             ('/etc/caddy/current', str(root/'current')),
                             ('/usr/bin/pgrep', str(lookup)),
                             ('s.st_uid == 0', f's.st_uid == {os.getuid()}'),
                             ('0:0:755', f'{os.getuid()}:{os.getgid()}:755'),
                             ('-o root -g root', f'-o {os.getuid()} -g {os.getgid()}')]:
                mapped = mapped.replace(old, new)
            env = dict(os.environ, CALLS=str(root/'calls'))
            def run(code):
                return subprocess.run(['/bin/bash','-c',prelude+'\n'+mapped+'\n'+payload_functions+'\n'+code],
                                      env=env,capture_output=True,text=True,timeout=10)
            # Execute the real builder; the application fragment is outside this tool test.
            result = run('build_payload'); assert result.returncode == 0, result.stderr
            with tarfile.open(root/'payload.tar') as archive:
                assert all(any(n.endswith('/'+f) for n in archive.getnames()) for f in
                           ['validate-caddy-isolated.sh','finalize-incoming-release-v2.sh','reconcile-release-v2.sh'])
            with tarfile.open(evidence/'secondary-control.tar') as archive:
                assert archive.getnames() == ['manifests/certificate-release-inputs.tsv']
            if case == 'paired-success':
                # Exercise the secondary control payload with the real validator.
                secondary = root/'secondary'; secondary.mkdir()
                with tarfile.open(evidence/'secondary-control.tar') as archive:
                    archive.extractall(secondary, filter='data')
                child = f'node_role=node-b; payload_root={shlex.quote(str(secondary))}; '
                result = run(child+'application_validation_payload; ! application_validation_enabled')
                assert result.returncode == 0, result.stderr
                (secondary/'repositories').mkdir()
                result = run(child+'application_validation_payload')
                assert result.returncode != 0, 'secondary must reject tool payload'
                (secondary/'repositories').rmdir()
                path = secondary/'manifests/certificate-release-inputs.tsv'
                path.write_text(path.read_text()+'application_diagnostic_seconds\t240\n')
                result = run(child+'application_validation_payload')
                assert result.returncode != 0, 'incomplete diagnostic recipe must reject'
            if case == 'unexpected-helper':
                (libexec/'validate-caddy-isolated.sh').symlink_to(root/'absent')
            if case == 'bad-payload':
                (payload/'repositories/homelab-server-configs/Caddy/scripts/validate-caddy-isolated.sh').write_text('tampered')
            if case == 'xattr':
                os.setxattr(libexec/'reconcile-release.sh', 'user.fixture', b'preserve')
            injection = ''
            if case.startswith('install-') or case == 'interrupt':
                number = {'install-helper':1, 'install-finalizer':2, 'install-reconciler':3, 'interrupt':2}[case]
                action = 'kill -TERM $$' if case == 'interrupt' else 'return 23'
                injection = f'moves=0; mv() {{ moves=$((moves+1)); if ((moves=={number})); then {action}; fi; command mv "$@"; }}\n'
            if case == 'backup-failure':
                injection = 'cp() { return 23; }\n'
            action = 'application_primary' if case in ('publisher-failure', 'paired-publisher-failure') else 'application_validation_install'
            result = run(injection+action)
            failed = case in ['publisher-failure','paired-publisher-failure','install-helper','install-finalizer','install-reconciler',
                              'interrupt','backup-failure','unexpected-helper','bad-payload','xattr']
            assert (result.returncode != 0) == failed, (case,result.returncode,result.stderr)
            if case in ('publisher-failure', 'paired-publisher-failure'):
                assert (evidence/'application-target.tsv').read_bytes() == b''
            if case in ['unexpected-helper','bad-payload','xattr']:
                assert not (root/'calls').exists()
                assert not (payload/'validation-tools').exists()
                continue
            if case == 'unknown-current':
                (libexec/'reconcile-release.sh').write_text('foreign change')
            if case == 'unknown-prepared':
                (prepared/'unknown').mkdir()
            (evidence/'application-trial-outbound.tsv').write_text('')
            if case in ('request-failure', 'paired-request-failure'):
                (root/'releases/candidate').mkdir()
                (root/'current').unlink(); (root/'current').symlink_to(root/'releases/candidate')
                prelude += "target_revision_argument=candidate\n"
            phases = ('contain', 'quiesce', 'restore', 'resume')
            recovery = ''.join(f'mode=application-trial-{phase}; application_trial_{phase}\n' for phase in phases)
            if case == 'restore-failure':
                recovery = 'cp() { return 23; }\n'+recovery
            result = run(recovery)
            rejected = case in ['restore-failure','unknown-current','unknown-prepared']
            assert (result.returncode != 0) == rejected, (case,result.returncode,result.stderr)
            calls = (root/'calls').read_text() if (root/'calls').exists() else ''
            if rejected:
                assert 'start ' not in calls
                assert (payload/'validation-tools/ready').exists()
            else:
                assert all((libexec/name).read_bytes() == data for name,data in original.items()), case
                assert all((libexec/name).stat().st_mode & 0o777 == 0o750 for name in original)
                assert not (libexec/'validate-caddy-isolated.sh').exists()
                assert not list(libexec.glob('*.caddy-validation-stage'))
                assert (evidence/'application-trial-restored.tsv').read_text().strip() == 'restored'
                if case == 'backup-failure':
                    assert not any(line.startswith(('stop ','start ')) for line in calls.splitlines())
    print('application_validation_tools_contract=true cases='+str(len(cases)))


def primary_diagnostic_contract_tests():
    """Exercise actual outer dispatch, recovery scope and failed evidence emission."""
    outer = (REPO/'Caddy/scripts/run-serving-health-deployment-outer.sh').read_text()
    functions = '\n'.join(re.search(r'^'+name+r'\(\) \{\n.*?^\}', outer, re.M|re.S)[0]
                          for name in ('application_trial_recover_pair', 'run_application_onboarding_live'))
    with tempfile.TemporaryDirectory(prefix='caddy-primary-diagnostic-') as name:
        root = Path(name); payload = root/'payload'; (payload/'manifests').mkdir(parents=True)
        recipe = payload/'manifests/certificate-release-inputs.tsv'
        recipe.write_text('application_trial_seconds\t660\napplication_diagnostic_seconds\t240\napplication_diagnostic_scope\tprimary-ipv4\n')
        setup = r'''
set -Eeuo pipefail
workstation_evidence=$1
payload_stage=$1/payload
node_a_host=primary; node_b_host=FORBIDDEN_SECONDARY
node_a_payload=a; node_a_archive=a.tar; node_a_evidence=a-evidence
node_b_payload=b; node_b_archive=b.tar; node_b_evidence=b-evidence
application_forward_deadline=''; application_recovery_deadline=''; application_budget_phase=''
record() { printf '%s\n' "$*" >>"$workstation_evidence/calls"; [[ "$*" != *FORBIDDEN_SECONDARY* ]]; }
upload_payload() { record upload "$@"; }
remote_transaction() { record remote "$@" || return 99; if [[ "$1" = application-primary-a ]]; then return "$PRIMARY_STATUS"; fi; }
readback() { record readback "$@"; }
extract_readback_file() { printf '%s' "${TARGET_TEXT-candidate}" >"$3"; }
cleanup_remote() { record cleanup "$@"; }
'''
        for status in (0, 28):
            calls=root/'calls'; calls.unlink(missing_ok=True)
            run=subprocess.run(['bash','-c',setup+'\n'+functions+'\nrun_application_onboarding_live', 'test',str(root)],
                               env=dict(os.environ, PRIMARY_STATUS=str(status)),capture_output=True,text=True)
            assert run.returncode == (0 if status == 0 else 1), run.stderr
            commands=calls.read_text()
            assert 'FORBIDDEN_SECONDARY' not in commands and 'application-expose' not in commands
            assert 'application-monitor-a' in commands and 'application-restored-a' in commands
            assert commands.rstrip().endswith('cleanup node-a primary a a.tar')
        for opt_in in (False, True):
            if opt_in:
                recipe.write_text(recipe.read_text()+'validation_tools_trial\tprimary\n')
            calls.unlink()
            run = subprocess.run(['bash','-c',setup+'\n'+functions+'\nrun_application_onboarding_live','test',str(root)],
                                 env=dict(os.environ, PRIMARY_STATUS='28', TARGET_TEXT=''),capture_output=True,text=True)
            assert run.returncode == (1 if opt_in else 125), run.stderr
            commands = calls.read_text()
            assert 'FORBIDDEN_SECONDARY' not in commands
            assert ('application-restore-a' in commands) == opt_in
        # Paired trial: before publication only A's tools can have changed.
        paired_setup = setup.replace('FORBIDDEN_SECONDARY', 'secondary').replace(
            '[[ "$*" != *secondary* ]]', 'true')
        recipe.write_text('application_trial_seconds\t660\nvalidation_tools_trial\tprimary\n')
        calls.unlink()
        run = subprocess.run(['bash','-c',paired_setup+'\n'+functions+'\nrun_application_onboarding_live','test',str(root)],
                             env=dict(os.environ, PRIMARY_STATUS='28', TARGET_TEXT=''),capture_output=True,text=True)
        assert run.returncode == 1, run.stderr
        commands = calls.read_text().splitlines()
        assert any('application-admit-b' in c for c in commands)
        assert any('application-restore-a' in c for c in commands)
        assert not any('application-restore-b' in c or 'application-expose' in c for c in commands)
        assert commands[-2:] == ['cleanup node-a primary a a.tar','cleanup node-b secondary b b.tar']
        # After a release exists, retain B-before-A restoration and both monitors.
        calls.unlink()
        run = subprocess.run(['bash','-c',paired_setup+'\n'+functions+'\napplication_trial_recover_pair candidate paired','test',str(root)],
                             env=dict(os.environ, PRIMARY_STATUS='0'),capture_output=True,text=True)
        assert run.returncode == 0, run.stderr
        commands = calls.read_text()
        assert commands.index('application-restore-b') < commands.index('application-restore-a')
        assert 'application-monitor-a' in commands and 'application-monitor-b' in commands
        recipe.write_text('application_trial_seconds\t660\napplication_diagnostic_seconds\t240\napplication_diagnostic_scope\tprimary-ipv4\n')
        recipe.write_text(recipe.read_text().replace('primary-ipv4','invalid'))
        calls.unlink()
        run=subprocess.run(['bash','-c',setup+'\n'+functions+'\nrun_application_onboarding_live','test',str(root)],capture_output=True,text=True)
        assert run.returncode != 0 and not calls.exists()
    # Execute the actual bottom-level dispatch; substitute only payload and live work.
    start=outer.rindex('\nif [[ "$invocation_mode" = --production-path-test ]]; then', 0, outer.index('readonly workstation_evidence'))
    for status in (0, 28, 125):
        preamble=f'''set -Eeuo pipefail
umask 077
invocation_mode=live
operation_scope=application-onboarding
build_payload() {{ :; }}
write_remote_programs() {{ :; }}
run_live() {{ return {status}; }}
'''
        run=subprocess.run(['bash','-c',preamble+outer[start:]],capture_output=True,text=True)
        assert run.returncode==status,run.stderr
        match=re.fullmatch(r'evidence_directory=(/tmp/caddy-ssh-evidence-serving_health\.[A-Za-z0-9]+)\n',run.stdout)
        assert match,run.stdout
        directory=Path(match[1]);assert directory.is_dir() and directory.stat().st_mode & 0o777==0o700
        directory.rmdir()
    print('application_primary_diagnostic_contract=true')


def probe_diagnostic_tests():
    """Check the real shell probe's evidence/exit contract, not host capacity."""
    source = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
    functions = '\n'.join(re.search(r'^'+name+r'\(\) \{\n.*?^\}', source, re.M|re.S)[0]
                          for name in ('capture_command', 'application_failure_journal', 'application_fragment',
                                       'application_probe_allowed', 'application_routes'))
    with tempfile.TemporaryDirectory(prefix='caddy-probe-contract-') as name:
        root = Path(name)
        journal = root/'journal'
        journal.write_text("#!/bin/sh\nprintf '%s\\n' " + shlex.quote(json.dumps({'__REALTIME_TIMESTAMP': '1234', 'MESSAGE': 'timeout password=PRIVATE cookie=PRIVATE'})) + '\n')
        journal.chmod(0o700)
        curl = root/'curl'
        for code, status in [(0, '200'), (28, '000'), (22, '503')]:
            evidence = root/str(code); evidence.mkdir()
            curl.write_text("#!/bin/sh\nprintf '%s\\n' " + shlex.quote(status) + ' ' +
                            shlex.quote('connect=0.01 tls=0.02 first_byte=0 total=5 remote_ip=10.1.0.53 remote_port=443') + '\nexit '+str(code)+'\n')
            curl.chmod(0o700)
            script = functions + '\n' + """
set -Eeuo pipefail
umask 077
evidence_root=$1; journalctl_command=$2; export CADDY_SERVING_HEALTH_CURL_COMMAND=$3
node_role=node-a
application_withdrawal() { return 1; }
application_replacement() { return 1; }
certificate_setting() { case "$1" in application_fqdn) echo webmin.example;; application_probe_path) echo session_login.cgi;; application_http_status) echo 200;; esac; }
require_equal() { [[ "$2" = "$3" ]]; }
certificate_serving_check() { :; }
application_routes
"""
            result = subprocess.run(['bash', '-c', script, 'probe', str(evidence), str(journal), str(curl)], capture_output=True, text=True)
            assert result.returncode == code, result.stderr
            assert (evidence/'application-node-ipv4.stdout').read_text() == status+'\n'
            if code == 0:
                narrow = root/'primary-ipv4'; narrow.mkdir()
                narrow_script = script.replace('in application_fqdn)', 'in application_diagnostic_scope) echo primary-ipv4;; application_fqdn)')
                narrow_run = subprocess.run(['bash', '-c', narrow_script, 'probe', str(narrow), str(journal), str(curl)], capture_output=True, text=True)
                assert narrow_run.returncode == 0, narrow_run.stderr
                assert (narrow/'application-node-ipv4.stdout').read_text() == '200\n'
                assert not (narrow/'application-node-ipv6.stdout').exists()
                mixed = root/'primary-v6-pi-v4'; mixed.mkdir()
                mixed_script = narrow_script.replace('in application_diagnostic_scope)', 'in application_diagnostic_frontend_family) echo 6;; application_diagnostic_scope)')
                argv = root/'curl.argv'
                with_trace = curl.read_text().replace('#!/bin/sh', '#!/bin/sh\nprintf "%s\\n" "$@" >> '+shlex.quote(str(argv)))
                curl.write_text(with_trace)
                run = subprocess.run(['bash', '-c', mixed_script, 'probe', str(mixed), str(journal), str(curl)], capture_output=True, text=True)
                assert run.returncode == 0, run.stderr
                args = argv.read_text().splitlines()
                assert args.count('-6') == 1 and '-4' not in args
                assert args[args.index('--resolve')+1] == 'webmin.example:443:[fd36:5aa8:6971:1::53]'
                assert args[args.index('--max-time')+1] == '5' and args[-1] == 'https://webmin.example/session_login.cgi'
                assert 'X-Homelab-Diagnostic: '+(mixed/'application-node-ipv6.request-id.tsv').read_text().strip() in args
                assert not (mixed/'application-node-ipv4.stdout').exists()
            assert 'total=5' in (evidence/'application-node-ipv4.timing.tsv').read_text()
            if code:
                retained = (evidence/'application-node-ipv4-journal.stdout').read_text()
                assert json.loads(retained) == [{'epoch_us':'1234','category':'timeout'}]
                assert 'PRIVATE' not in ''.join(p.read_text() for p in evidence.iterdir())
                assert not (evidence/'application-node-ipv6.stdout').exists()
        # Run the same probe against the denial-only route without sending a request.
        weekly = script.replace("webmin.example", "apprise.local.theama.co").replace(
            "session_login.cgi", "notify/apprise").replace("echo 200;;", "echo 403;; application_fragment_name) echo 20-apprise.caddy;;")
        for case, probe, response, rc, expected in [
            ("denied", weekly, 403, 0, 0),
            ("replacement", weekly.replace("application_replacement() { return 1;", "application_replacement() { return 0;"), 403, 0, 0),
            ("unexpected-success", weekly, 200, 0, 1),
            ("tls-error", weekly, 403, 60, 60),
            ("other-host", weekly.replace("echo apprise.local.theama.co", "echo other.example"), 403, 0, 1),
            ("other-path", weekly.replace("echo notify/apprise", "echo status"), 403, 0, 1),
            ("other-fragment", weekly.replace("echo 20-apprise.caddy", "echo 20-other.caddy"), 403, 0, 1),
        ]:
            folder = root/case
            folder.mkdir()
            curl.write_text(f"""#!/bin/sh
printf '%s\\n' "$@" >> {shlex.quote(str(folder/'args'))}
echo {response}
exit {rc}
""")
            result = subprocess.run(['bash', '-c', probe, 'probe', str(folder), str(journal), str(curl)],
                                    capture_output=True, text=True)
            assert result.returncode == expected, (case, result.stderr)
            if case.startswith('other-'):
                assert not (folder/'args').exists()
            if case == 'denied':
                args = (folder/'args').read_text().splitlines()
                assert args.count('https://apprise.local.theama.co/notify/apprise') == 2
                assert '-4' in args and '-6' in args and args[0] == '--disable'
                assert not {'--fail', '-k', '-L', '--location', '--data', '--request', 'POST'}.intersection(args)
        curl.write_text("#!/bin/sh\necho 503\nexit 22\n")
        # Diagnostic failure must not replace the original failure or prevent recovery.
        journal.write_text('#!/bin/sh\nexit 1\n')
        unavailable = root/'unavailable'; unavailable.mkdir()
        result = subprocess.run(['bash', '-c', script, 'probe', str(unavailable), str(journal), str(curl)], capture_output=True, text=True)
        assert result.returncode == 22
        assert (unavailable/'application-node-ipv4-journal.status').read_text() != '0\n'
        token = 'a'*32
        message = {'diagnostic_id': token, 'status': 200, 'duration': .4,
                   'upstream_host': '192.0.2.75:10000', 'upstream_duration_ms': '390',
                   'upstream_latency_ms': '380', 'request': {'headers': {'Cookie': 'PRIVATE'}},
                   'resp_headers': {'Set-Cookie': 'PRIVATE'}}
        journal.write_text("#!/bin/sh\nprintf '%s\\n' " + shlex.quote(json.dumps(
            {'__REALTIME_TIMESTAMP': '1234', 'MESSAGE': json.dumps(message)})) + '\n')
        run = subprocess.run(['bash', '-c', functions + '\njournalctl_command=$1; application_failure_journal 1 "$2"',
                              'journal', str(journal), token], capture_output=True, text=True)
        assert run.returncode == 0, run.stderr
        record = json.loads(run.stdout)[0]
        assert record['request_id'] == token and record['upstream_duration_ms'] == 390
        assert record['upstream_latency_ms'] == 380 and record['status'] == 200
        assert 'PRIVATE' not in run.stdout and 'request' not in record and 'resp_headers' not in record
        mismatch = subprocess.run(['bash', '-c', functions + '\njournalctl_command=$1; application_failure_journal 1 "$2"',
                                   'journal', str(journal), 'b'*32], capture_output=True, text=True)
        assert json.loads(mismatch.stdout) == [{'epoch_us': '1234', 'category': 'other'}]
    print('application_probe_diagnostic_contract=true')


def budget_contract_tests():
    """Real timeout/process groups and OpenSSH-style remote shell serialization."""
    source = (REPO/'Caddy/scripts/run-serving-health-deployment-outer.sh').read_text()
    functions = '\n'.join(re.search(r'^'+name+r'\(\) \{\n.*?^\}', source, re.M|re.S)[0]
                          for name in ('credential_account', 'credential_scope', 'application_budget_seconds', 'application_budget_copy', 'ssh_stream'))
    with tempfile.TemporaryDirectory(prefix='caddy-budget-contract-') as name:
        root = Path(name); ssh = root/'ssh'; program = root/'remote'
        ssh.write_text("#!/usr/bin/python3\nimport os,sys\ncommand=sys.argv[-1]\nassert command.startswith('cd / && sudo -n /usr/bin/timeout --signal=TERM --kill-after=5 ')\nassert '/bin/bash -s --' in command\nos.execv('/bin/bash',['bash','-c',command.replace('sudo -n ','',1)])\n")
        ssh.chmod(0o700)
        prelude = functions + "\nset -Eeuo pipefail\noperation_scope=application-onboarding\nssh_command=$1; program=$2\napplication_forward_deadline=$(awk '{printf \"%.0f\\n\", $1+22}' /proc/uptime)\napplication_recovery_deadline=$((application_forward_deadline+600))\n"
        program.write_text('printf \"%s\\n\" \"$1\"\n')
        run = subprocess.run(['bash', '-c', prelude+'ssh_stream fixture "$program" "argument with spaces"', 'budget', str(ssh), str(program)], capture_output=True, text=True, timeout=15)
        assert run.returncode == 0 and run.stdout.strip() == 'argument with spaces', run.stderr
        program.write_text('sleep 30\n')
        run = subprocess.run(['bash', '-c', prelude+'ssh_stream fixture "$program" test', 'budget', str(ssh), str(program)], capture_output=True, text=True, timeout=15)
        assert run.returncode == 124, (run.returncode, run.stderr)
        # Expired forward phase cannot execute, but reserve is not consumed/reset.
        script = prelude + "application_forward_deadline=1\nset +e\napplication_budget_seconds 90\nstatus=$?\nset -e\n[[ $status = 124 ]]\napplication_budget_phase=recovery\n[[ $(application_budget_seconds 170) = 170 ]]\n"
        run = subprocess.run(['bash', '-c', script, 'budget', str(ssh), str(program)], capture_output=True, text=True, timeout=5)
        assert run.returncode == 0, run.stderr
        script += "application_recovery_deadline=1\napplication_budget_seconds 90\n"
        run = subprocess.run(['bash', '-c', script, 'budget', str(ssh), str(program)], capture_output=True, text=True, timeout=5)
        assert run.returncode == 124, run.stderr
        run = subprocess.run(['bash', '-c', prelude+'application_budget_copy sleep 30', 'budget', str(ssh), str(program)], capture_output=True, text=True, timeout=15)
        assert run.returncode == 124, run.stderr
    print('application_diagnostic_budget_contract=true')


def sender_handoff_tests():
    """Run the actual exposure branch; only external owners and systemd are substituted."""
    source = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
    expose = re.search(r'^application_expose\(\) \(\n.*?^\)', source, re.M|re.S)[0]
    funcs = '\n'.join(re.search(r'^'+n+r'\(\) \{\n.*?^\}', source, re.M|re.S)[0]
                      for n in ('application_monitor_value', 'require_equal', 'require'))
    for case in ('success', 'start-error', 'zero-pid', 'ordinary'):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = funcs+'\n'+expose+"""
set -Eeuo pipefail
prefix=test; node_role=node-a; target_revision_argument=child; evidence_root=$1
payload_root=$1; outgoing_root=$1/out; systemctl_command=ctl; scenario=$2
echo child >"$1/application-target.tsv"; echo digest >"$1/application-manifest.tsv"
release_identifier() { :; }
application_selected() { echo selected >>"$1.trace"; }
application_validation_enabled() { [[ $scenario != ordinary ]]; }
path_absent() { [[ ! -e $1 ]]; }
application_restore() { echo restore >>child.trace; }
ctl() {
    echo "$1" >>child.trace
    if [[ $1 = start ]]; then [[ $scenario != start-error ]] || return 7
    else printf 'ActiveState=active\nMainPID=%s\n' "$([[ $scenario = zero-pid ]] && echo 0 || echo 23)"; fi
}
capture_command() {
    local label=$1; shift
    if [[ $label = application-expose ]]; then echo expose >>child.trace
    else "$@" >"$evidence_root/$label.stdout"; fi
}
application_expose
"""
            run = subprocess.run(['bash','-c',script,'test',tmp,case], cwd=root, capture_output=True, text=True)
            trace = (root/'child.trace').read_text().splitlines()
            expected = {'success':['selected','start','show','expose'], 'ordinary':['selected','expose'],
                        'zero-pid':['selected','start','show','restore'], 'start-error':['selected','start','restore']}
            assert trace == expected[case] and (run.returncode == 0) == ('expose' in trace), (case, trace, run.stderr)
            if case == 'start-error': assert 'observed_handoff_sender_start_status=7' in run.stdout
            if case == 'zero-pid': assert 'observed_handoff_sender_pid=0' in run.stdout


def admin_finish_tests():
    source = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
    source += (REPO/'Caddy/scripts/run-serving-health-deployment-outer.sh').read_text()
    functions = '\n'.join(re.search(r'^'+name+r'\(\) \{\n.*?^\}', source, re.M|re.S)[0]
                          for name in ('regular_file', 'path_absent', 'release_identifier',
                                       'certificate_release_integrity', 'private_admin_settle_receiver',
                                       'private_admin_both'))
    script = r"""
set -eu -o pipefail
incoming_root=in quarantine_root=quarantine releases_root=releases
systemctl_command=ctl sleep_command=tick
current_revision(){ echo known; }
ctl(){
    if [[ $4 == Result ]]; then echo success
    elif [[ $1 == show && $scenario == failed ]]; then echo failed
    elif [[ -e in/node-a/known ]]; then echo activating
    else echo inactive; fi
}
tick(){
    if [[ $scenario == stuck ]]; then SECONDS=$((SECONDS+31))
    elif [[ -d in/node-a/known ]]; then mv in/node-a/known discarded; fi
}
mkdir -p in/node-a releases/known quarantine
echo baseline >releases/known/file
(cd releases/known && sha256sum ./file >manifest.sha256)
cp -r releases/known in/node-a/
scenario=$1
case "$scenario" in
    changed) echo drift >in/node-a/known/file ;;
    quarantine) touch quarantine/rejected ;;
esac
private_admin_settle_receiver known "$(sha256sum releases/known/manifest.sha256 | cut -d' ' -f1)"
test -d discarded
node_a_host=a node_b_host=b node_a_payload=x node_b_payload=y node_a_evidence=x node_b_evidence=y
private_admin_remote(){ echo "$4" >>calls; [[ $4 == node-a ]]; }
if private_admin_both finish admin-finish parent digest -; then exit 1; fi
[[ $(cat calls) == $'node-b\nnode-a' ]]
if private_admin_both watch admin-watch parent digest -; then exit 1; fi
[[ $(tail -1 calls) == node-b ]]
"""
    for scenario, expected in [('exact', ''), ('changed', 'changed or incomplete'),
                               ('quarantine', 'unexpected residue'), ('failed', 'receiver=failed'),
                               ('stuck', 'did not settle')]:
        with tempfile.TemporaryDirectory() as root:
            run = subprocess.run(['bash', '-c', functions + script, 'finish', scenario],
                                 cwd=root, text=True, capture_output=True, timeout=6)
            assert (run.returncode == 0) == (scenario == 'exact'), run.stderr
            assert expected in run.stderr, run.stderr
    print('admin_finish_contract=true')


def monitor_contract_tests():
    """Exercise the actual observer and pair coordinator without live commands."""
    source = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
    functions = '\n'.join(re.search(r'^'+name+r'\(\) \{\n.*?^\}', source, re.M|re.S)[0]
                          for name in ('capture_command', 'application_monitor_value', 'application_trial_monitor'))
    cases = ['success', 'failed', 'missing', 'stale', 'boot-change', 'restart', 'timer-off', 'late', 'command-error']
    with tempfile.TemporaryDirectory(prefix='caddy-monitor-contract-') as name:
        root = Path(name)
        ctl = root/'systemctl'
        ctl.write_text("""#!/usr/bin/env python3
import os,sys
case=os.environ['MONITOR_CASE']; unit=sys.argv[2]
if case=='command-error': sys.exit(1)
if sys.argv[1]=='is-active':
 print('inactive' if case=='timer-off' else 'active');sys.exit(3 if case=='timer-off' else 0)
if unit=='caddy-lsyncd.service':
 print('MainPID=99\\nNRestarts='+('1' if case=='restart' else '0')+'\\nActiveState=active\\nSubState=running');sys.exit()
start,end,iid='200','300','b'*32
if case in ('missing','stale'): start,end,iid='10','20','a'*32
if case=='late': end='150000101'
print('InvocationID='+iid+'\\nExecMainStartTimestampMonotonic='+start+'\\nExecMainExitTimestampMonotonic='+end)
print('Result='+('exit-code' if case=='failed' else 'success'))
print('ExecMainStatus='+('1' if case=='failed' else '0')+'\\nActiveState='+('failed' if case=='failed' else 'inactive'))
""")
        ctl.chmod(0o700)
        for case in cases:
            evidence=root/case; evidence.mkdir()
            for file, value in {'application-trial-resumed.tsv':'resumed', 'application-monitor-resume-us.tsv':'100',
                                'application-trial-boot.tsv':'boot', 'application-monitor-before.stdout':'InvocationID='+('a'*32)+'\nExecMainExitTimestampMonotonic=20',
                                'application-monitor-sender-before.stdout':'MainPID=99\nNRestarts=0'}.items():
                (evidence/file).write_text(value+'\n')
            script=functions+"""
set -Eeuo pipefail
evidence_root=$1; systemctl_command=$2; sleep_command=false
require_equal() { [[ "$2" = "$3" ]] || { printf '%s expected=%s observed=%s\n' "$1" "$2" "$3" >&2; return 1; }; }
cat() { if [[ "$1" = /proc/sys/kernel/random/boot_id ]]; then [[ "$MONITOR_CASE" != boot-change ]] && echo boot || echo changed; else command cat "$@"; fi; }
awk() { if [[ "${*: -1}" = /proc/uptime ]]; then echo 150000101; else command awk "$@"; fi; }
application_trial_monitor
"""
            result=subprocess.run(['bash','-c',script,'monitor',str(evidence),str(ctl)],env=dict(os.environ,MONITOR_CASE=case),capture_output=True,text=True)
            assert (result.returncode==0)==(case=='success'), (case,result.stderr)
            assert (evidence/'application-trial-monitor.tsv').read_text()==('passed\n' if case=='success' else 'pending\n')
        outer=(REPO/'Caddy/scripts/run-serving-health-deployment-outer.sh').read_text()
        pair=re.search(r'^application_trial_recover_pair\(\) \{\n.*?^\}',outer,re.M|re.S)[0]
        # Explicit command recording proves an observation failure does not recontain/restart.
        script=pair+"""
set -Eeuo pipefail
node_a_host=a; node_b_host=b; node_a_payload=pa; node_b_payload=pb; node_a_evidence=ea; node_b_evidence=eb
remote_transaction() { echo "$1" >>"$CALL_LOG"; [[ "$1" != application-monitor-b ]]; }
readback() { echo "$1" >>"$CALL_LOG"; }
application_trial_recover_pair candidate
"""
        calls=root/'calls'
        result=subprocess.run(['bash','-c',script],env=dict(os.environ,CALL_LOG=str(calls)),capture_output=True,text=True)
        assert result.returncode==125,result.stderr
        values=calls.read_text().splitlines()
        assert values[-4:]==['application-monitor-b','application-monitor-a','application-restored-a','application-restored-b']
        assert values.count('application-contain-a')==values.count('application-contain-b')==1
        assert values.index('application-resume-a')<values.index('application-monitor-b')
        assert 'restoration=passed monitor_acceptance=incomplete' in result.stderr
    print('application_trial_monitor_contract=true')


def check_replacement(recipe, parent, candidate, *, accept=True):
    source = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
    names = ('certificate_setting', 'certificate_hash', 'application_replacement',
             'application_fragment', 'application_replacement_contract', 'application_verify_replacement')
    functions = '\n'.join(re.search(r'^'+name+r'\(\) \{\n.*?^\}', source, re.M|re.S)[0] for name in names)
    with tempfile.TemporaryDirectory() as directory:
        contract = Path(directory)/'manifests/certificate-release-inputs.tsv'
        contract.parent.mkdir()
        contract.write_text(''.join(k+'\t'+v+'\n' for k,v in recipe.items()))
        result = subprocess.run(['bash', '-euc', functions+'\npayload_root=$1; application_verify_replacement "$2" "$3"',
                                 'replacement', directory, parent, candidate], capture_output=True, timeout=10)
        assert result.returncode == (0 if accept else 1), (result.returncode, result.stderr)


def provision_imports(private, role, replacement):
    # Only the isolated nodes need a disposable import for native parsing.
    import crypt
    salt = crypt.mksalt(crypt.METHOD_BLOWFISH, rounds=4096)
    verifier = crypt.crypt(os.urandom(32).hex(), salt).encode()
    assert verifier.startswith(b'$2b$12$')
    private.mkdir(mode=0o750)
    private.chmod(0o750)
    account = private/'apprise-weekly.users'
    account.write_bytes(b'nautobot-weekly ' + verifier + b'\n')
    account.chmod(0o640)
    for item in (private, account):
        shutil.chown(item, group='caddy')
    if replacement:
        import base64
        supervisor = private/'monitoring-supervision.users'
        unique = crypt.crypt(os.urandom(32).hex(), crypt.mksalt(crypt.METHOD_BLOWFISH, rounds=4096))
        supervisor.write_bytes(b'monitoring-supervision ' + unique.encode() + b'\n')
        supervisor.chmod(0o640)
        shutil.chown(supervisor, group='caddy')
        kuma = private/'kuma-weekly.users'
        unique = crypt.crypt(os.urandom(32).hex(), crypt.mksalt(crypt.METHOD_BLOWFISH, rounds=4096))
        kuma.write_bytes(b'kuma-weekly ' + unique.encode() + b'\n')
        kuma.chmod(0o640)
        shutil.chown(kuma, group='caddy')
        for account_name in ('kuma-alerts', 'windows-reposync', 'ntp-release-50', 'ntp-release-51', 'nautobot-recurring'):
            entry = private/(account_name+'.users')
            unique = crypt.crypt(os.urandom(32).hex(), crypt.mksalt(crypt.METHOD_BLOWFISH, rounds=4096))
            entry.write_text(account_name+' '+unique+'\n')
            entry.chmod(0o640)
            shutil.chown(entry, group='caddy')
        header = private/'apprise-edge.header'
        token = base64.b64encode(('edge-' + role[-1] + ':' + os.urandom(24).hex()).encode())
        header.write_bytes(b'header_up Authorization "Basic ' + token + b'"\n')
        header.chmod(0o640)
        shutil.chown(header, group='caddy')


@contextmanager
def private_listener():
    """Disposable container only. Substitute systemd lookup with the native child PID."""
    release.require_container()
    runtime = Path('/run/caddy-admin')
    runtime.mkdir(mode=0o700)
    shutil.chown(runtime, 'caddy', 'caddy')
    config = runtime/'Caddyfile'
    config.write_text('{\n admin unix//run/caddy-admin/admin.sock\n persist_config off\n}\n:18090 {\n respond 204\n}\n')
    shutil.chown(config, 'caddy')
    listener = subprocess.Popen(['caddy', 'run', '--config', str(config)], user='caddy', group='caddy',
                                extra_groups=[], env={'HOME':str(runtime), 'PATH':'/usr/bin:/bin'},
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            if (runtime/'admin.sock').is_socket():
                break
            time.sleep(.1)
        assert listener.poll() is None and (runtime/'admin.sock').is_socket()
        manager = Path('/usr/bin/systemctl')
        manager.unlink(missing_ok=True)
        manager.write_text('#!/bin/sh\n[ "$*" = "show caddy.service -p MainPID --value" ] || exit 1\necho '+str(listener.pid)+'\n')
        manager.chmod(0o755)
        yield
    finally:
        listener.terminate()
        listener.wait(timeout=15)


def native_import_tests():
    release.require_container()
    replacement_tests()
    with private_listener():
        check_native_imports()


def check_native_imports():
    source = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
    guard = re.search(r'^application_weekly_import\(\) \{\n.*?^\}', source, re.M|re.S)[0]
    admin = re.search(r'^private_admin_check\(\) \{\n.*?^\}', source, re.M|re.S)[0]
    script = admin + '\n' + guard + """
systemctl_command=/usr/bin/systemctl
certificate_setting() {
    if [[ $1 = application_fragment_source ]]; then echo "$fragment_source" ; else echo apprise.local.theama.co ; fi
}
application_withdrawal() { return 1; }
application_replacement() { return 0; }
sync_user=caddy-sync
runuser_command=/usr/sbin/runuser
node_role=$1
mode=$2
fragment_source=$3
application_weekly_import
"""
    if subprocess.run(['id', 'caddy-sync'], capture_output=True).returncode:
        subprocess.run(['useradd', '--system', '--user-group', 'caddy-sync'], check=True)
    private = Path('/etc/caddy/private')
    private.parent.mkdir(exist_ok=True)
    provision_imports(private, 'node-a', True)
    header = private/'apprise-edge.header'
    def verify(role, expected, mode='application-trial-admit', recurring=False):
        source_path = 'homelab-server-configs/Caddy/proposals/' + ('recurring/' if recurring else '') + '20-apprise.caddy'
        result = subprocess.run(['bash','-euc',script,'guard',role,mode,source_path], capture_output=True, timeout=10)
        assert result.returncode == expected and not result.stderr, (role, result.returncode)
        assert all(line.startswith((b'admin_peer ', b'admin_listener_status ')) for line in result.stdout.splitlines())
    verify('node-a', 0)
    verify('node-b', 1)
    duplicate = private/'apprise-edge-old.header'
    duplicate.touch()
    verify('node-a', 1)
    duplicate.unlink()
    original = header.read_bytes()
    header.write_bytes(original + b'header_up Host other\n')
    verify('node-a', 1)
    header.unlink()
    verify('node-a', 1)
    verify('node-a', 1, 'application-trial-resume')
    header.write_bytes(original)
    header.chmod(0o640)
    shutil.chown(header, group='caddy')
    extra = private/'monitoring-supervision.users.old'
    extra.touch()
    verify('node-a', 1)
    extra.unlink()
    verify('node-a', 0)
    supervisor = private/'monitoring-supervision.users'
    kuma = private/'kuma-weekly.users'
    extra = private/'kuma-weekly.users.old'
    extra.touch()
    verify('node-a', 1)
    extra.unlink()
    for account in ('kuma-alerts', 'windows-reposync', 'ntp-release-50', 'ntp-release-51', 'nautobot-recurring'):
        entry = private/(account+'.users')
        saved = private/(account+'.saved')
        entry.rename(saved)
        verify('node-a', 1)
        verify('node-a', int(not account.startswith('ntp-release-')), recurring=True)
        verify('node-a', int(not account.startswith('ntp-release-')), 'application-trial-resume')
        saved.rename(entry)
    kuma.write_bytes(b'x' + kuma.read_bytes()[1:])
    verify('node-a', 1)
    kuma.unlink()
    verify('node-a', 1)
    verify('node-a', 1, 'application-trial-resume')
    supervisor.chmod(0o644)
    verify('node-a', 1)
    supervisor.unlink()
    verify('node-a', 1)
    verify('node-a', 1, 'application-trial-resume')
    print('Native import access and rejection checks passed')


def replacement_tests():
    with tempfile.TemporaryDirectory() as directory:
        for name, host, path, status in [('20-apprise', 'apprise', 'notify/apprise', '403'),
                                         ('10-pihole-admin', 'pihole-admin', 'admin/login.php', '200')]:
            parent = REPO/'Caddy/configs/caddy/conf.d'/(name+'.caddy')
            candidate = REPO/'Caddy/proposals'/parent.name
            if host == 'apprise' and parent.read_bytes() == candidate.read_bytes():
                marker = b'\t\t\t\timport /etc/caddy/private/kuma-alerts.users*\n'
                assert candidate.read_bytes().count(marker) == 1
                parent = Path(directory)/candidate.name
                weekly, tail = candidate.read_bytes().replace(marker, b'').split(b'\t@reposync {')
                assert tail.endswith(b'\trespond 403\n}\n')
                parent.write_bytes(weekly + b'\trespond 403\n}\n')
            if host == 'pihole-admin':
                # The accepted tree already contains the shorter interval.
                parent = Path(directory)/candidate.name
                parent.write_bytes(candidate.read_bytes().replace(b'health_interval 5s', b'health_interval 30s'))
            recipe = dict(application_action='replace', application_fragment_name=parent.name,
                          application_fragment_source=str(candidate.relative_to(REPO.parent)),
                          application_previous_sha256=release.digest(parent), application_fragment_sha256=release.digest(candidate),
                          application_fqdn=host+'.local.theama.co', application_probe_path=path, application_http_status=status)
            check_replacement(recipe, parent, candidate)
            if host == 'apprise':
                recurring = candidate.parent/'recurring'/candidate.name
                source = str(recurring.relative_to(REPO.parent))
                check_replacement(recipe | {'application_fragment_source': source}, parent, candidate, accept=False)
                check_replacement(recipe | {'application_fragment_source': source,
                    'application_fragment_sha256': release.digest(recurring)}, parent, recurring)
            for key, value in [('application_previous_sha256','0'*64), ('application_fragment_sha256','0'*64),
                               ('application_fqdn','other.local.theama.co'), ('application_http_status','204'),
                               ('application_probe_path','status'), ('application_fragment_source','other/'+parent.name)]:
                check_replacement(recipe | {key:value}, parent, candidate, accept=False)
            altered = Path(directory)/'altered'
            altered.write_bytes(candidate.read_bytes()+b'\n')
            check_replacement(recipe | dict(application_fragment_sha256=release.digest(altered)), parent, altered, accept=False)


def payload_tests():
    """Execute the actual builder with local files; no SSH or target fixtures."""
    outer = (REPO/'Caddy/scripts/run-serving-health-deployment-outer.sh').read_text()
    functions = '\n'.join(re.search(r'^' + name + r'\(\) \{\n.*?^\}', outer, re.M | re.S)[0]
                          for name in ('regular_file', 'application_payload_fragment'))
    with tempfile.TemporaryDirectory(prefix='caddy-fragment-') as temporary:
        root = Path(temporary)
        stage = root/'payload'
        (stage/'manifests').mkdir(parents=True)
        workspace = root/'workspace'
        for source in ('homelab-monitoring-observability/netdata/proposals/20-netdata.caddy',
                       'homelab-monitoring-observability/uptime-kuma/proposals/20-uptime-kuma.caddy',
                       'homelab-server-configs/Caddy/proposals/20-apprise.caddy',
                       'homelab-server-configs/Caddy/proposals/recurring/20-apprise.caddy',
                       'homelab-server-configs/Caddy/proposals/10-pihole-admin.caddy',
                       'homelab-server-configs/Webmin/proposals/30-webmin-example.caddy'):
            target = workspace/source
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((REPO.parent/source).read_bytes())
            recipe = root/'inputs.tsv'
            fields = dict(application_fragment_source=source, application_fragment_name=target.name,
                          application_fragment_sha256=release.digest(target))
            def run(overrides=None, duplicate=False):
                values = fields | (overrides or {})
                recipe.write_text('key\tvalue\n' + ''.join(k+'\t'+v+'\n' for k,v in values.items()) +
                                  ('application_fragment_source\t'+source+'\n' if duplicate else ''))
                output = stage/'manifests/application.caddy'
                output.unlink(missing_ok=True)
                script = functions + '\nworkspace_root=$1; payload_stage=$2; application_payload_fragment "$3"\n'
                result = subprocess.run(['/bin/bash', '-euc', script, 'payload-test', str(workspace), str(stage), str(recipe)],
                                        capture_output=True, timeout=10)
                return result.returncode, output
            if target.name in ('10-pihole-admin.caddy', '20-apprise.caddy'):
                assert run()[0] != 0
                fields['application_action'] = 'replace'
                assert run({'application_action': 'withdraw'})[0] != 0
            else:
                assert run({'application_action': 'replace'})[0] != 0
            status, output = run()
            assert status == 0 and output.read_bytes() == target.read_bytes()
            assert output.stat().st_mode & 0o777 == 0o600
            for overrides in ({'application_fragment_sha256': '0'*64},
                              {'application_fragment_source': '../'+source},
                              {'application_fragment_source': source.replace('/proposals/', '/proposals/../proposals/')},
                              {'application_fragment_name': '20-other.caddy'},
                              {'application_fragment_source': source.replace(target.name, '90-default.caddy'),
                               'application_fragment_name': '90-default.caddy'}):
                status, output = run(overrides)
                assert status != 0 and not output.exists(), overrides
            assert run(duplicate=True)[0] != 0
            saved = target.with_suffix('.saved'); target.rename(saved); target.symlink_to(saved)
            assert run()[0] != 0
            target.unlink(); saved.rename(target)
            saved_directory = target.parent.with_name('saved-directory')
            target.parent.rename(saved_directory); target.parent.symlink_to(saved_directory)
            assert run()[0] != 0
            target.parent.unlink(); saved_directory.rename(target.parent)
        print('application payload: owner proposals, exact identity, mode and unsafe-input rejection passed')


def read_evidence(path, limit=1048576):
    assert path.is_file() and not path.is_symlink(), str(path)
    assert not any(parent.is_symlink() for parent in path.parents), str(path)
    data = path.read_bytes()
    assert len(data) <= limit and not re.search(rb'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', data), str(path)
    return data.decode('utf-8')


def case_observation(root, case):
    """Derive acceptance again from retained producers, not the suite's pass label."""
    evidence_hashes = {}
    def read(relative):
        text = read_evidence(root/relative)
        evidence_hashes[relative] = release.digest(root/relative)
        return text
    if case == 'publisher-boundaries':
        record = json.loads(read('publisher.json'))
        assert record['prepared_status'] == record['legacy_status'] == 0
        assert record['early_exposure_status'] != 0 and 'primary_selected' in record['early_exposure_stderr']
        for label, status in [('prepare', 0), ('early-expose', record['early_exposure_status']), ('legacy', 0)]:
            assert int(read('publisher-' + label + '.status')) == status
            read('publisher-' + label + '.stdout'); read('publisher-' + label + '.stderr')
        assert record['primary_selection'] == '/etc/caddy/releases/baseline'
        return {'case': case, 'status': 0, 'expected': 'unexposed-until-primary',
                'observed': 'unexposed-until-primary', 'evidence': evidence_hashes}
    observed = json.loads(read('observed.json'))
    assert observed['scenario'] == case and observed['status'] == EXPECTED_STATUS[case]
    assert int(read('outer.status')) == EXPECTED_STATUS[case]
    read('outer.stdout'); read('outer.stderr')
    calls = [json.loads(line) for line in read('ssh.jsonl').splitlines()]
    tx_hash = release.digest(REPO/'Caddy/scripts/apply-serving-health-deployment.sh')
    commands = [shlex.split(c['command']) for c in calls if c['stdin_sha256'] == tx_hash]
    modes = [next(t for t in c if t.startswith('application-')) for c in commands]
    # Independently inspect what the real builder made available for transfer.
    control = root/'runner-evidence/secondary-control.tar'
    with tarfile.open(control) as archive:
        assert archive.getnames() == ['manifests/certificate-release-inputs.tsv']
    evidence_hashes['runner-evidence/secondary-control.tar'] = release.digest(control)
    if case in WITHDRAW or case in REPLACE:
        exposed = json.loads(read('exposure.json'))
        assert exposed['revision'] != 'baseline' and exposed['primary'].endswith('/'+exposed['revision'])
        assert modes.index('application-primary') < modes.index('application-expose') < modes.index('application-secondary')
        assert read('transport.status') == '0'
        restored = case.endswith('-secondary-failure')
        if case in REPLACE:
            expected_status = dict(line.split('\t') for line in read('inputs.tsv').splitlines()[1:])['application_http_status']
            phases = ['admit-a', 'admit-b', 'primary-a', 'primary-a-readback', 'ready-b',
                      'expose-a', 'result-a-readback', 'result-b-readback']
            if restored:
                phases.extend(phase+'-'+peer for phase in ('contain','quiesce','restore','resume','monitor')
                              for peer in ('a','b'))
                phases.extend(['restored-a-readback', 'restored-b-readback'])
            else:
                phases.extend(['final-a', 'final-b', 'shared-a'])
            for phase in phases:
                assert int(read('runner-evidence/application-'+phase+'.status')) == 0, phase
            secondary = int(read('runner-evidence/application-secondary-b.status'))
            failure = 60 if expected_status == '403' else 22
            assert secondary in ((failure, 125) if restored else (0,))
            primary_path = 'runner-evidence/application-primary-a-readback.stdout'
            read(primary_path)
            primary = release.decode_stream(root/primary_path)
            assert primary['application-target.tsv'].strip() == exposed['revision']
            assert primary['application-manifest.tsv'].strip() == exposed['manifest']
            for family in (4, 6):
                assert primary[f'application-node-ipv{family}.stdout'].strip() == expected_status
        tested = dict(line.split('\t') for line in read('inputs.tsv').splitlines()[1:])
        owner = dict(line.split('\t') for line in (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()[1:])
        for key, value in owner.items():
            if key not in ('baseline_revision','tls_source_revision','baseline_manifest_sha256','tls_source_manifest_sha256'):
                assert tested[key] == value, key
        for role, suffix in [('node-a', 'a'), ('node-b', 'b')]:
            assert observed['nodes'][role]['selection'] == ('baseline' if restored else exposed['revision'])
            if case in REPLACE:
                # The adapter returns the active filesystem view only after both checks.
                installed = f'nodes/{role}/libexec/publish-release-v2.sh'
                read(installed)
                assert evidence_hashes[installed] == owner['publisher_baseline_sha256']
            path = 'runner-evidence/application-' + ('restored-' if restored else 'result-') + suffix + '-readback.stdout'
            read(path)
            records = release.decode_stream(root/path)
            assert records['application-trial-monitor.tsv'].strip() == 'passed'
            if restored:
                assert records['application-trial-restored.tsv'].strip() == 'restored'
            else:
                assert records['application-manifest.tsv'].strip() == exposed['manifest']
            for endpoint in (['node','shared'] if role == 'node-a' else ['node']):
                for family in [4,6]:
                    label = ('monitor' if endpoint == 'shared' else 'restore') if restored else ('shared' if endpoint == 'shared' else 'final')
                    command = read(f'runner-evidence/application-{label}-{suffix}.stdout')
                    if case in REPLACE:
                        assert records[f'application-{endpoint}-ipv{family}.stdout'].strip() == expected_status
                        assert f'serving_health_deployment_observed_application_{endpoint}_ipv{family}={expected_status}' in command.splitlines()
                        continue
                    assert f'serving_health_deployment_observed_retained_dashboard_{endpoint}_ipv{family}=200' in command.splitlines()
                    assert records[f'application-{endpoint}-ipv{family}.stdout'].strip() == ('200' if restored else '421')
        if restored:
            assert modes.count('application-trial-restore') == 2
            failed = read('runner-evidence/application-secondary-b.stderr')
            if case in REPLACE:
                prefix = 'application_probe_failure endpoint=node family=4 '
                if weekly_route(owner):
                    assert prefix + 'expected=403 observed=000 curl_exit=60' in failed.splitlines(), failed
                else:
                    assert prefix + 'expected=200 observed=503' in failed, failed
            else:
                assert 'retained_dashboard_node_ipv4' in failed, failed
        else:
            assert 'application-trial-restore' not in modes
        return dict(case=case, status=EXPECTED_STATUS[case], expected='verified-'+case,
                    observed='verified-'+case, evidence=evidence_hashes)
    if case in NARROW:
        assert all(c['role'] == 'node-a' for c in calls)
        assert 'application-expose' not in modes and 'application-secondary' not in modes
        assert modes.count('application-trial-admit') == modes.count('application-trial-restore') == 1
        assert not (root/'exposure.json').exists()
        records = release.decode_stream(root/'runner-evidence/application-restored-a-readback.stdout')
        read('runner-evidence/application-restored-a-readback.stdout')
        for key in ('application-trial-restored.tsv', 'application-trial-resumed.tsv', 'application-trial-monitor.tsv'):
            assert key in records
        for role in ('node-a', 'node-b'):
            assert observed['nodes'][role]['selection'] == 'baseline'
        assert observed['nodes']['node-b']['reloads'] == 0
        recipe = dict(line.split('\t') for line in read('inputs.tsv').splitlines()[1:])
        assert recipe['validation_tools_trial'] == 'primary'
        primary = release.decode_stream(root/'runner-evidence/application-primary-a-readback.stdout')
        read('runner-evidence/application-primary-a-readback.stdout')
        assert records['application-validation-restored.tsv'] == 'restored\n'
        if case == 'trial-primary-only-install-failure':
            fault = json.loads(read('install-fault.json'))
            assert fault['helper_sha256'] == recipe['validation_helper_sha256']
            assert primary['application-target.tsv'] == ''
            assert not (root/'validation-dispatch.jsonl').exists()
        else:
            assert primary['application-target.tsv'].strip()
            dispatch = [json.loads(line) for line in read('validation-dispatch.jsonl').splitlines()]
            assert dispatch
            for call in dispatch:
                for key, filename in [('helper', 'validate-caddy-isolated.sh'), ('finalizer', 'finalize-incoming-release-v2.sh'), ('reconciler', 'reconcile-release.sh')]:
                    assert call['installed'][filename] == recipe['validation_'+key+'_sha256']
        for role in ('node-a', 'node-b'):
            directory = root/'nodes'/role/'libexec'
            helper = directory/'validate-caddy-isolated.sh'
            if role == 'node-a':
                assert not helper.exists()
            else:
                assert release.digest(helper) == release.accepted_hash('isolated_validator')
            assert not list(directory.glob('*.caddy-validation-stage'))
            for filename, key in [('finalize-incoming-release-v2.sh', 'finalizer_sha256'), ('reconcile-release.sh', 'reconciler_installed_sha256'), ('publish-release-v2.sh', 'publisher_baseline_sha256')]:
                read(f'nodes/{role}/libexec/{filename}')
                assert release.digest(directory/filename) == recipe[key]
                assert (directory/filename).stat().st_mode & 0o777 == 0o755
        return {'case': case, 'status': NARROW[case], 'expected': 'primary-only-restored',
                'observed': 'primary-only-restored', 'evidence': evidence_hashes}
    if case in TRIALS:
        assert modes[:2] == ['application-trial-admit', 'application-trial-admit']
        assert modes.index('application-primary') < modes.index('application-expose')
        assert modes.count('application-trial-contain') == 2
        assert modes.index('application-trial-quiesce') > modes.index('application-trial-contain')
        assert int(read('outer.status')) == TRIALS[case]
        for role in ['node-a', 'node-b']:
            node = root/'nodes'/role
            selected = Path(os.readlink(node/'caddy/current')).name
            state = json.loads(read(f'nodes/{role}/state.json'))
            assert state['checker_runs'] == 0
            if TRIALS[case] != 125:
                assert selected == 'baseline' and state['lsyncd'] and state['reconcile_path']
                assert not list((node/'sync/incoming/node-a').iterdir())
                expected_out = ['baseline'] if role == 'node-a' else []
                assert sorted(p.name for p in (node/'sync/outbound').iterdir()) == expected_out if (node/'sync/outbound').exists() else not expected_out
                label = 'a' if role == 'node-a' else 'b'
                stream = root/f'runner-evidence/application-restored-{label}-readback.stdout'
                records = release.decode_stream(stream); read(str(stream.relative_to(root)))
                assert records['application-trial-restored.tsv'] == 'restored\n'
                assert records['application-trial-resumed.tsv'] == 'resumed\n'
                assert records['application-trial-monitor.tsv'] == 'passed\n'
                recipe = dict(line.split('\t') for line in read('inputs.tsv').splitlines()[1:])
                assert recipe['validation_tools_trial'] == 'primary'
                assert 'application_diagnostic_scope' not in recipe and 'application_diagnostic_seconds' not in recipe
                if role == 'node-a':
                    assert records['application-validation-restored.tsv'] == 'restored\n'
                    dispatch = [json.loads(line) for line in read('validation-dispatch.jsonl').splitlines()]
                    expected_roles = {'node-a'} if case == 'trial-secondary-timeout' else {'node-a', 'node-b'}
                    assert {call['role'] for call in dispatch} == expected_roles
                    for call in dispatch:
                        for key, filename in [('helper', 'validate-caddy-isolated.sh'), ('finalizer', 'finalize-incoming-release-v2.sh'), ('reconciler', 'reconcile-release.sh')]:
                            expected = recipe['validation_'+key+'_sha256']
                            if call['role'] == 'node-b':
                                expected = release.accepted_hash({
                                    'helper': 'isolated_validator', 'finalizer': 'protocol_v2_finalizer',
                                    'reconciler': 'protocol_v2_reconciler'}[key])
                            assert call['installed'][filename] == expected
                else:
                    assert not any(key.startswith('application-validation-') for key in records)
                helper = node/'libexec/validate-caddy-isolated.sh'
                if role == 'node-a':
                    assert not helper.exists()
                else:
                    assert release.digest(helper) == release.accepted_hash('isolated_validator')
                for filename, key in [('finalize-incoming-release-v2.sh', 'finalizer_sha256'), ('reconcile-release.sh', 'reconciler_installed_sha256')]:
                    read(f'nodes/{role}/libexec/{filename}')
                    assert release.digest(node/'libexec'/filename) == recipe[key]
                assert records['application-trial-outbound.tsv'] == records['application-trial-outbound-after.tsv'] == records['application-trial-resume-inventory.tsv']
            else:
                assert not state['lsyncd'] and not state['reconcile_path']
        if case == 'trial-success':
            assert int(read('late-expose.status')) != 0
            read('late-expose.stderr')
        if TRIALS[case] != 125:
            restore_commands = [c for c in commands if 'application-trial-restore' in c]
            assert 'node-b' in restore_commands[0] and 'node-a' in restore_commands[1]
        return {'case': case, 'status': TRIALS[case], 'expected': 'contained' if TRIALS[case] == 125 else 'restored',
                'observed': 'contained' if TRIALS[case] == 125 else 'restored', 'evidence': evidence_hashes}
    assert modes and modes[0] == 'application-primary'
    assert not any('certificate-' in ' '.join(c) for c in commands)
    runner = root/'runner-evidence'
    primary_status = int(read('runner-evidence/application-primary-a.status'))
    assert primary_status == (EXPECTED_STATUS[case] if case in ['primary-reload', 'primary-http', 'recovery-failure'] else 0)
    assert int(read('runner-evidence/application-primary-a-readback.status')) == 0
    primary = release.decode_stream(runner/'application-primary-a-readback.stdout')
    read('runner-evidence/application-primary-a-readback.stdout')
    expected_http = '200\n'
    if case == 'webmin-source':
        owner = dict(line.split('\t') for line in (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()[1:])
        if weekly_route(owner):
            expected_http = '403\n'
    if primary_status == 0:
        for family in [4, 6]:
            assert primary[f'application-node-ipv{family}.status'] == '0\n'
            assert primary[f'application-node-ipv{family}.stdout'] == expected_http
            assert primary[f'certificate-serving-ipv{family}.stdout'] == '204\n'
        assert modes.index('application-primary') < modes.index('application-secondary-ready')
    if case in ['primary-reload', 'primary-http', 'recovery-failure', 'exposure-tamper']:
        assert not (root/'exposure.json').exists()
        if primary_status: assert modes == ['application-primary']
    else:
        exposure = json.loads(read('exposure.json'))
        assert exposure['primary'] == '/etc/caddy/releases/' + exposure['revision']
        assert modes.index('application-secondary-ready') < modes.index('application-expose') < modes.index('application-secondary')
        assert exposure['revision'] == primary['application-target.tsv'].strip()
        assert exposure['manifest'] == primary['application-manifest.tsv'].strip()
    for role in ['node-a', 'node-b']:
        node = root/'nodes'/role/'caddy'
        selection = os.readlink(node/'current')
        selected = Path(selection).name
        assert selection == '/etc/caddy/releases/' + selected
        assert observed['nodes'][role]['selection'] == selected
        expected = ('drift' if role == 'node-b' and case == 'secondary-drift' else
                    'baseline' if case in ['primary-reload', 'primary-http', 'recovery-failure', 'exposure-tamper'] or
                    role == 'node-b' and case in ['timeout', 'secondary-http'] else None)
        if expected: assert selected == expected
        else: assert selected not in ['baseline', 'drift']
        state = json.loads(read('nodes/' + role + '/state.json'))
        assert state['checker_runs'] == observed['nodes'][role]['checker_runs'] == 0
        assert state['reloads'] == observed['nodes'][role]['reloads']
        if selected not in ['baseline', 'drift']:
            release_root = node/'releases'/selected
            manifest = read('nodes/' + role + '/caddy/releases/' + selected + '/manifest.sha256')
            for line in manifest.splitlines():
                sha, relative = line.split('  ', 1)
                assert relative.startswith('./') and '..' not in Path(relative).parts
                file = release_root/relative
                assert file.is_file() and not file.is_symlink() and release.digest(file) == sha
            for name in ['fullchain.pem', 'privkey.pem']:
                assert (release_root/'tls'/name).read_bytes() == (node/'releases/baseline/tls'/name).read_bytes()
    if case in ('success', 'webmin-source'):
        assert modes == ['application-primary', 'application-secondary-ready', 'application-expose',
                         'application-secondary', 'application-final', 'application-final', 'application-shared']
        assert observed['nodes']['node-a']['selection'] == observed['nodes']['node-b']['selection']
        for label in ['application-ready-b', 'application-expose-a', 'application-secondary-b',
                      'application-final-a', 'application-final-b', 'application-shared-a']:
            assert int(read('runner-evidence/' + label + '.status')) == 0
        for role in ['a', 'b']:
            stream = runner/f'application-result-{role}-readback.stdout'
            records = release.decode_stream(stream); read(str(stream.relative_to(root)))
            for family in [4, 6]:
                assert records[f'application-node-ipv{family}.stdout'] == expected_http
                if role == 'a': assert records[f'application-shared-ipv{family}.stdout'] == expected_http
            assert records['application-manifest.tsv'] == primary['application-manifest.tsv']
    if case in ['primary-reload', 'primary-http']:
        assert primary['application-recovery.tsv'] == 'restored\n'
        assert primary['application-restore-reload.status'] == '0\n'
    if case in ['secondary-drift', 'secondary-http', 'timeout']:
        assert int(read('runner-evidence/application-secondary-b.status')) != 0
    if case == 'exposure-tamper':
        assert int(read('runner-evidence/application-expose-a.status')) != 0
    cleanup = json.loads(read('cleanup.json'))
    assert cleanup['staging_retained'] == (case == 'recovery-failure')
    if case != 'recovery-failure':
        for role in ['a', 'b']:
            assert int(read(f'runner-evidence/node-{role}-disposition.status')) == 0
    return {'case': case, 'status': EXPECTED_STATUS[case], 'expected': 'verified-' + case,
            'observed': 'verified-' + case, 'evidence': evidence_hashes}


def write_qualification(evidence, graph):
    assert graph == source_graph(), 'source changed during qualification'
    for directory in ['raw', 'decisions']:
        (evidence/directory).mkdir(mode=0o700)
    for row in coverage_rows():
        case = row[0].removeprefix('application-')
        raw = evidence/row[5]
        raw.write_text(json.dumps(case_observation(evidence/case, case), sort_keys=True, indent=2)+'\n')
        raw.chmod(0o600)
        record = json.loads(raw.read_text())
        decision = evidence/row[4]
        decision.write_text('scenario\texpectation\tstatus\texpected\tobserved\traw-sha256\n' +
            '\t'.join([row[0], row[3], str(record['status']), record['expected'], record['observed'], release.digest(raw)])+'\n')
        decision.chmod(0o600)
    (evidence/'qualification-summary.json').write_text(json.dumps({'source_graph': graph, 'cases': qualification_cases()}, indent=2)+'\n')


def primary_tools_observation(evidence):
    return {'source_graph': source_graph(),
            'cases': {case: case_observation(evidence/case, case) for case in NARROW},
            'namespace_primitive': 'substituted; target capability belongs to W-197',
            'scope': 'primary-only owner delivery and recovery; not full authorization coverage'}


def verify_primary_tools(evidence):
    definition_check()
    actual = json.loads(read_evidence(evidence/'primary-tools-summary.json'))
    assert actual == primary_tools_observation(evidence), 'stale or altered primary tool evidence'


def verify_evidence(evidence):
    definition_check()
    assert evidence.is_dir() and not evidence.is_symlink()
    summary = json.loads(read_evidence(evidence/'qualification-summary.json'))
    assert summary == {'source_graph': source_graph(), 'cases': qualification_cases()}, 'stale or incomplete graph'
    for row in coverage_rows():
        case = row[0].removeprefix('application-')
        actual = case_observation(evidence/case, case)
        raw = evidence/row[5]
        assert json.loads(read_evidence(raw)) == actual, 'raw observation mismatch: ' + case
        expected = [row[0], row[3], str(actual['status']), actual['expected'], actual['observed'], release.digest(raw)]
        lines = read_evidence(evidence/row[4]).splitlines()
        assert len(lines) == 2 and lines[1].split('\t') == expected, 'decision mismatch: ' + case


def verification_tests(evidence):
    verify_evidence(evidence)
    defined = 'status: defined-unexecuted\n' in (REPO/'Caddy/manifests/serving-health-operation.yaml').read_text()
    def check(path):
        try:
            verify_evidence(path)
            accepted = True
        except (AssertionError, ValueError, KeyError, OSError):
            accepted = False
        if defined:
            env = dict(os.environ, CADDY_APPLICATION_QUALIFICATION_ROOT=str(path))
            result = subprocess.run(['/bin/bash', str(REPO/'Caddy/tests/deployable-successor-policy.sh'),
                                     '--authorization-ready'], env=env, capture_output=True)
            assert (result.returncode == 0) == accepted, 'policy/verifier disagreement'
        return accepted
    assert check(evidence)
    with tempfile.TemporaryDirectory(prefix='caddy-application-evidence-negative-') as temporary:
        trial = Path(temporary)/'evidence'
        shutil.copytree(evidence, trial, symlinks=True)
        mutations = [
            ('stale-graph', 'qualification-summary.json', lambda data: data.replace(b'"source_graph":', b'"stale_source_graph":')),
            ('wrong-command-status', 'success/outer.status', lambda data: b'1\n'),
            ('wrong-phase-status', 'success/runner-evidence/application-final-a.status', lambda data: b'1\n'),
            ('forged-observation', 'raw/application-success.json', lambda data: data.replace(b'"status": 0', b'"status": 1')),
            ('missing-command', 'success/ssh.jsonl', lambda data: b'\n'.join(line for line in data.splitlines() if b' application-expose ' not in line)+b'\n'),
            ('missing-decision', 'decisions/application-timeout.tsv', lambda data: b''),
        ]
        control_case = 'success'
        if qualification_cases() == list(REPLACE):
            control_case = 'replace-success'
            mutations = [(name, relative.replace('success', control_case).replace('timeout', 'replace-secondary-failure'), mutate)
                         for name, relative, mutate in mutations]
            mutations.extend([
                ('missing-restore', 'replace-secondary-failure/runner-evidence/application-restore-a.status', lambda data: b'1\n'),
                ('wrong-installed-publisher', control_case+'/nodes/node-a/libexec/publish-release-v2.sh', lambda data: data+b'# altered\n'),
            ])
        if qualification_cases() == list(NARROW):
            control_case = 'trial-primary-only-success'
            mutations = [
                ('stale-graph', 'qualification-summary.json', lambda data: data.replace(b'"source_graph":', b'"stale_source_graph":')),
                ('wrong-command-status', control_case+'/outer.status', lambda data: b'1\n'),
                ('missing-tool-option', control_case+'/inputs.tsv', lambda data: data.replace(b'validation_tools_trial\tprimary', b'validation_tools_trial\tmissing')),
                ('missing-dispatch', control_case+'/validation-dispatch.jsonl', lambda data: b''),
                ('altered-restored-caller', control_case+'/nodes/node-a/libexec/reconcile-release.sh', lambda data: data+b'\n# changed\n'),
                ('missing-decision', 'decisions/application-'+control_case+'.tsv', lambda data: b''),
            ]
        for name, relative, mutate in mutations:
            path = trial/relative; original = path.read_bytes()
            try:
                path.write_bytes(mutate(original))
                assert not check(trial), name
            finally:
                path.write_bytes(original)
            print('application_evidence_reject=' + name)
        path = trial/control_case/'outer.status'; original = path.read_bytes()
        path.unlink(); path.symlink_to(evidence/control_case/'outer.status')
        assert not check(trial), 'symlinked evidence'
        path.unlink(); path.write_bytes(original)
        print('application_evidence_reject=symlinked-evidence')
        directory = trial/'raw'; saved = trial/'raw-saved'
        directory.rename(saved); directory.symlink_to(saved, target_is_directory=True)
        assert not check(trial), 'symlinked evidence directory'
        directory.unlink(); saved.rename(directory)
        print('application_evidence_reject=symlinked-directory')
        path = trial/control_case/'runner-evidence/application-primary-a-readback.stdout'
        original = path.read_bytes(); path.unlink()
        assert not check(trial), 'missing causal readback'
        path.write_bytes(original)
        print('application_evidence_reject=missing-readback')
        assert check(trial), 'restored control'


def native_reload():
    env = dict(os.environ)
    env.update(line.split('=', 1) for line in Path('/etc/default/caddy-ha').read_text().splitlines())
    env['CADDY_CONFIG_ROOT'] = '/etc/caddy/current'
    return subprocess.run(['/usr/bin/caddy', 'reload', '--config', '/etc/caddy/current/Caddyfile'], env=env, capture_output=True).returncode


def switch(role):
    previous = release.active_role() if (release.fixture_root()/'active').exists() else None
    BASE_SWITCH(role)
    if previous != role and (release.fixture_root()/'native-started').exists():
        assert native_reload() == 0


release.switch = switch


def transfer():
    if not release.state()['lsyncd']:
        return  # An exposed directory cannot replicate without its sender.
    root = release.fixture_root()
    children = [p for p in Path('/var/lib/caddy-sync/outbound').iterdir() if p.name != 'baseline']
    assert len(children) == 1
    child = children[0]
    # This assertion independently catches publication before primary activation.
    assert os.readlink('/etc/caddy/current') == '/etc/caddy/releases/' + child.name
    assert json.loads((child/'release-manifest.json').read_text())['parent_revision'] == 'baseline'
    (root/'exposure.json').write_text(json.dumps({'revision': child.name, 'manifest': release.digest(child/'manifest.sha256'), 'primary': os.readlink('/etc/caddy/current')}))
    if os.environ['PRIMARY_CASE'] in ('timeout', 'trial-secondary-timeout'):
        return
    stage = root/'transport'
    subprocess.run(['cp', '-a', str(child), str(stage)], check=True)
    switch('node-b')
    if os.environ['PRIMARY_CASE'] == 'secondary-drift':
        base = Path('/etc/caddy/releases/baseline')
        # Preserve the baseline service group on the restricted TLS key.
        subprocess.run(['cp', '-aT', str(base), str(base.with_name('drift'))], check=True)
        release.manifest(base.with_name('drift'), 'drift', 'baseline')
        Path('/etc/caddy/current').unlink()
        Path('/etc/caddy/current').symlink_to('/etc/caddy/releases/drift')
        assert native_reload() == 0
    receive_transfer(root, stage, child.name)
    switch('node-a')


def receive_transfer(root, stage, revision):
    dest = Path('/var/lib/caddy-sync/incoming/node-a')/revision
    subprocess.run(['cp', '-a', str(stage), str(dest)], check=True)
    subprocess.run(['chown', '-R', 'caddy-sync:caddy-sync', str(dest)], check=True)
    if os.environ.get('PRIMARY_CASE') == 'trial-incomplete':
        (dest/'manifest.sha256').unlink()
        return
    with (root/'transport.log').open('w') as log:
        finalized = subprocess.run(['/usr/sbin/runuser', '-u', 'caddy-sync', '--', '/usr/local/libexec/finalize-incoming-release-v2.sh', '--source-role', 'node-a'], stdout=log, stderr=log)
        reconciled = subprocess.run(['/bin/bash', '/usr/local/libexec/reconcile-release.sh'], stdout=log, stderr=log) if finalized.returncode == 0 else finalized
    (root/'transport.status').write_text(str(reconciled.returncode))
    return reconciled.returncode


def adapter(name, args):
    if name == 'systemctl' and args == ['show', 'caddy.service', '-p', 'MainPID', '--value']:
        print((release.fixture_root()/'native-pid').read_text())
        return 0
    scenario = os.environ['PRIMARY_CASE']
    if name == 'unshare':
        assert os.environ.get('CADDY_VALIDATION_CONTAINER') == '1' and Path('/run/.containerenv').is_file()
        expected_prefix = ['--net', '--'] if os.geteuid() == 0 else ['--user', '--map-current-user', '--net', '--']
        assert args[:len(expected_prefix)] == expected_prefix
        command = args[len(expected_prefix):]
        assert command[:2] == ['/usr/bin/caddy', 'validate']
        installed = {p.name: release.digest(p) for p in Path('/usr/local/libexec').glob('*.sh')}
        record = {'arguments': args, 'installed': installed, 'uid': os.geteuid()}
        if os.geteuid() == 0:
            record['role'] = release.active_role()
            with (release.fixture_root()/'validation-dispatch.jsonl').open('a') as log:
                log.write(json.dumps(record)+'\n')
        else:
            # Retained by the actual finalizer capture; do not relax evidence modes.
            print('fixture_namespace_dispatch='+json.dumps(record), file=sys.stderr)
        return subprocess.run(command).returncode
    if name == 'mv':
        assert os.environ.get('CADDY_VALIDATION_CONTAINER') == '1' and Path('/run/.containerenv').is_file()
        if scenario == 'trial-primary-only-install-failure' and args[-1] == '/usr/local/libexec/finalize-incoming-release-v2.sh' and args[-2].endswith('.caddy-validation-stage'):
            marker = release.fixture_root()/'install-fault.json'
            if not marker.exists():
                marker.write_text(json.dumps({'arguments': args, 'helper_sha256': release.digest('/usr/local/libexec/validate-caddy-isolated.sh')}))
                return 73
        return subprocess.run(['/usr/bin/mv.fixture-original', *args]).returncode
    release.require_container()
    if name == 'ssh':
        command = ' '.join(args)
        rc = release.adapter(name, args)
        if ' application-primary ' in command:
            # At the actual return boundary no transport-visible child may exist.
            assert sorted(p.name for p in Path('/var/lib/caddy-sync/outbound').iterdir()) == ['baseline']
        if scenario == 'trial-success' and ' application-trial-restore node-a ' in command and rc == 0:
            words = shlex.split(command)
            index = words.index('application-trial-restore')
            arguments = words[index + 1:index + 5]
            late = subprocess.run(['/bin/bash', str(REPO/'Caddy/scripts/apply-serving-health-deployment.sh'),
                                   'application-expose', *arguments], capture_output=True, text=True)
            root = release.fixture_root()
            (root/'late-expose.status').write_text(str(late.returncode)+'\n')
            (root/'late-expose.stderr').write_text(late.stderr)
            assert late.returncode != 0
            assert not (Path('/var/lib/caddy-sync/outbound')/arguments[-1]).exists()
        if ' application-expose ' in command and rc == 0:
            transfer()
            if scenario == 'trial-lost-reply':
                return 255
        return rc
    if name == 'systemctl' and args[0] in ('start', 'stop') and 'caddy-sync-reconcile.path' in args:
        value = release.state()
        value['reconcile_path'] = args[0] == 'start'
        if 'caddy-lsyncd.service' in args:
            value['lsyncd'] = args[0] == 'start'
        release.save(value)
        release.event('systemctl ' + ' '.join(args))
        return 0
    if name == 'systemctl' and args == ['is-active', 'caddy-sync-health.timer']:
        print('active')
        return 0
    if name == 'systemctl' and args[:2] == ['show', 'caddy-sync-health.service']:
        now = int(time.monotonic()*1_000_000)
        fields = dict(InvocationID=hashlib.sha256(str(now).encode()).hexdigest()[:32],
                      ExecMainStartTimestampMonotonic=now-1000, ExecMainExitTimestampMonotonic=now,
                      Result='success', ExecMainStatus=0, ActiveState='inactive')
        wanted = next(a.split('=',1)[1].split(',') for a in args if a.startswith('--property='))
        print('\n'.join(k+'='+str(fields[k]) for k in wanted))
        return 0
    if name == 'systemctl' and args[:2] == ['show', 'caddy-sync-reconcile.service']:
        print(0)
        return 0
    if name == 'systemctl' and args[:2] == ['show', 'caddy-lsyncd.service'] and any(a.startswith('--property=') for a in args):
        running = release.state()['lsyncd']
        fields = dict(MainPID=123 if running else 0, NRestarts=0, ActiveState='active' if running else 'inactive', SubState='running' if running else 'dead')
        wanted = next(a.split('=',1)[1].split(',') for a in args if a.startswith('--property='))
        print('\n'.join(k+'='+str(fields[k]) for k in wanted))
        return 0
    if name == 'systemctl' and args == ['reload', 'caddy.service']:
        state = release.state()
        state['reloads'] += 1
        release.save(state)
        selected = Path(os.readlink('/etc/caddy/current')).name
        if release.active_role() == 'node-a' and scenario in ['primary-reload', 'recovery-failure']:
            if selected != 'baseline' or scenario == 'recovery-failure':
                return 1
        if scenario == 'trial-recovery-failure' and release.active_role() == 'node-b' and selected == 'baseline':
            return 1
        return native_reload()
    if name == 'curl':
        # Use the requested real family, destination, SNI, trust and selected route.
        assert '--resolve' in args and '-k' not in args
        env = dict(os.environ)
        selected = Path(os.readlink('/etc/caddy/current')).name
        endpoint = args[-1]
        marker = release.fixture_root()/'backend-fail'
        should_fail = selected != 'baseline' and endpoint.endswith('/dashboard') and (
            scenario == 'primary-http' and release.active_role() == 'node-a' or
            scenario in ('secondary-http', 'withdraw-secondary-failure') and release.active_role() == 'node-b')
        if scenario == 'replace-secondary-failure' and selected != 'baseline' and endpoint.endswith('/admin/login.php') and release.active_role() == 'node-b':
            should_fail = True
        trust = release.fixture_root()/'cert/fullchain.pem'
        if (scenario == 'replace-secondary-failure' and selected != 'baseline'
                and endpoint == 'https://apprise.local.theama.co/notify/apprise' and release.active_role() == 'node-b'):
            # The system roots do not trust the disposable leaf. Keep the emitted probe intact.
            trust = Path('/etc/ssl/certs/ca-certificates.crt')
        if scenario == 'trial-primary-only-http' and selected != 'baseline' and endpoint.endswith('/session_login.cgi'):
            should_fail = True
        if should_fail:
            marker.touch()
        else:
            marker.unlink(missing_ok=True)
        rc = subprocess.run(['/usr/bin/curl', '--cacert', str(trust), *args], env=env).returncode
        if scenario == 'exposure-tamper' and endpoint.endswith('/dashboard') and selected != 'baseline':
            prepared = Path('/var/lib/caddy-sync/prepared')/selected
            if prepared.exists():
                (prepared/'conf.d/20-uptime-kuma.caddy').write_text('tampered\n')
        return rc
    return release.adapter(name, args)


def serve_backend(port, root):
    from http.server import BaseHTTPRequestHandler, HTTPServer
    import socket
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if port == 19998:
                if self.path == '/api/v3/functions' and self.headers.get('Host') == 'svmf.local.theama.co:19998':
                    self.send_response(412)
                    self.send_header('Content-Type', 'text/plain')
                    self.end_headers()
                    self.wfile.write(b'You need to be authorized to access this resource')
                    return
                if self.headers.get('Host') != 'netdata.local.theama.co' or self.path != '/index.html':
                    self.send_error(404)
                    return
            self.send_response(503 if (root/'backend-fail').exists() else 200)
            self.end_headers()
            self.wfile.write(b'fixture application\n')
        def log_message(self, *args):
            pass
    class DualStackServer(HTTPServer):
        address_family = socket.AF_INET6
    server = DualStackServer(('::', port), Handler)
    if port == 19998:
        import ssl
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(root/'cert/fullchain.pem', root/'cert/privkey.pem')
        def require_parent_name(sock, name, ctx):
            if name != 'svmf.local.theama.co':
                return ssl.ALERT_DESCRIPTION_UNRECOGNIZED_NAME
        context.set_servername_callback(require_parent_name)
        server.socket = context.wrap_socket(server.socket, server_side=True)
    server.serve_forever()


def install_validation_adapter():
    Path('/usr/bin/unshare').write_text('#!/bin/bash\n'+
        'if (( EUID != 0 )); then\n'+
        '  [[ $# == 10 && $1 == --user && $2 == --map-current-user && $3 == --net && $4 == -- && $5 == /usr/bin/caddy && $6 == validate ]] || exit 64\n'+
        '  shift 4; exec "$@"\nfi\n'+
        'exec /usr/bin/python3 '+str(SOURCE)+' --adapter unshare "$@"\n')
    Path('/usr/bin/unshare').chmod(0o755)


def admin_probe(role):
    """Only allow a real proxy-root GET inside this isolated owner's namespace."""
    import socket
    release.require_container()
    assert role in ('node-a','node-b')
    with socket.socket(socket.AF_UNIX) as server:
        server.bind('/probes/'+role)
        server.listen(4)
        while True:
            conn, _ = server.accept()
            with conn:
                conn.settimeout(4)
                family = conn.recv(2)
                if family not in (b'4',b'6'):
                    continue
                address = '10.1.0.56' if family == b'4' else '[fd36:5aa8:6971:1::56]'
                reply = subprocess.run(['/usr/bin/curl','-q','--ipv'+family.decode(),'--noproxy','*',
                    '-fsS','--max-time','2','--resolve','proxy.local.theama.co:443:'+address,
                    'https://proxy.local.theama.co/','--output','/dev/null','--write-out',
                    '%{http_code}\t%{time_connect}\t%{time_appconnect}\t%{time_starttransfer}\t%{time_total}\t%{remote_ip}\t%{local_ip}'],
                    capture_output=True,timeout=4)
                conn.sendall(bytes([reply.returncode])+reply.stdout)


def admin_request(family):
    import socket
    release.require_container()
    owner = Path('/pair/owner').read_text().strip()
    assert owner in ('node-a','node-b') and family in ('--ipv4','--ipv6')
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(5)
        client.connect('/probes/'+owner)
        client.sendall(family[-1:].encode())
        with client.makefile('rb') as stream:
            response = stream.read(4096)
        sys.stdout.buffer.write(response[1:])
        raise SystemExit(response[0])


def admin_node(role):
    """Build only inside one of the two network-disabled platform test hosts."""
    release.require_container()
    assert role in ('node-a', 'node-b')
    root = Path('/fixture')
    root.mkdir()
    run = release.run
    run(['systemctl', 'stop', 'caddy'])
    for group in ('caddy-sync', 'caddy-tls'):
        run(['groupadd', '-f', group])
    if subprocess.run(['id', 'caddy-sync'], capture_output=True).returncode:
        run(['useradd', '--system', '-g', 'caddy-sync', 'caddy-sync'])
    run(['usermod', '-aG', 'caddy-tls', 'caddy'])
    run(['install', '-d', '-o', 'caddy-sync', '-g', 'caddy-sync', '-m', '0750',
         '/home/caddy-sync', '/var/lib/caddy-sync', '/var/lib/caddy-sync/incoming',
         '/var/lib/caddy-sync/incoming/node-a', '/var/lib/caddy-sync/outbound',
         '/var/lib/caddy-sync/quarantine'])
    for address in ('10.1.0.53/32', '10.1.0.54/32', '10.1.0.56/32',
                    'fd36:5aa8:6971:1::53/128', 'fd36:5aa8:6971:1::54/128', 'fd36:5aa8:6971:1::56/128'):
        run(['ip', 'address', 'add', address, 'dev', 'lo'])
    ip, suffix = ('53', '0') if role == 'node-a' else ('54', '00')
    Path('/etc/default/caddy-ha').write_text(
        f'NODE_FQDN=pihole{suffix}.local.theama.co\nNODE_IPV4=10.1.0.{ip}\n'
        f'NODE_IPV6=fd36:5aa8:6971:1::{ip}\nCADDY_CONFIG_ROOT=/etc/caddy/current\n')
    base = Path('/etc/caddy/releases/baseline')
    shutil.copytree(REPO/'Caddy/configs/caddy', base)
    # Only the transition fixture starts on the historical TCP listener.
    config = base/'Caddyfile'
    original = config.read_text()
    assert original.count('admin unix//run/caddy-admin/admin.sock') == 1
    config.write_text(original.replace('admin unix//run/caddy-admin/admin.sock', 'admin 127.0.0.1:2019'))
    if role == 'node-a':
        prepared = Path('/var/lib/caddy-sync/prepared')
        prepared.mkdir(mode=0o700)
        (prepared/'.publisher.lock').touch(mode=0o600)
    if (base/'tls').exists():
        (base/'tls').rmdir()  # Permit an empty checkout directory only.
    shutil.copytree('/pair/tls', base/'tls')
    release.manifest(base, 'baseline', 'previous')
    Path('/etc/caddy/current').symlink_to(base)
    provision_imports(Path('/etc/caddy/private'), role, False)
    run(['chmod', '0755', '/etc/caddy'])
    run(['chown', 'root:caddy-tls', '/etc/caddy/releases'])
    run(['chmod', '0750', '/etc/caddy/releases'])
    run(['chown', '-R', 'root:caddy-tls', str(base)])
    run(['chmod', '-R', 'u=rwX,g=rX,o=', str(base)])
    run(['install', '-m', '0644', str(base/'tls/fullchain.pem'), '/usr/local/share/ca-certificates/pair.crt'])
    run(['update-ca-certificates'], stdout=subprocess.DEVNULL)
    finalizer = Path(os.environ['CADDY_ACCEPTED_FINALIZER_FIXTURE'])
    assert release.digest(finalizer) == release.accepted_hash('protocol_v2_finalizer')
    for path, name in [(finalizer, 'finalize-incoming-release-v2.sh'),
                       (release.accepted_reconciler(), 'reconcile-release.sh')]:
        run(['install', '-Dm755', str(path), '/usr/local/libexec/'+name])
    if role == 'node-a':
        run(['install', '-m755', str(REPO/'Caddy/scripts/validate-caddy-isolated.sh'),
             '/usr/local/libexec/validate-caddy-isolated.sh'])
        install_validation_adapter()
    unit = Path('/etc/systemd/system')
    run(['install', '-Dm644', str(REPO/'Caddy/systemd/caddy.service.d/override.conf'),
         str(unit/'caddy.service.d/override.conf')])
    # The transfer adapter explicitly schedules finalization and reconciliation.
    for service in ('keepalived', 'caddy-lsyncd'):
        (unit/(service+'.service')).write_text('[Service]\nType=oneshot\nExecStart=/bin/true\nRemainAfterExit=yes\n')
    (unit/'caddy-sync-reconcile.service').write_text(
        '[Service]\nType=oneshot\nExecStart=/usr/local/libexec/reconcile-release.sh\n')
    shutil.copy2(REPO/'Caddy/systemd/caddy-sync-reconcile.path', unit)
    run(['systemctl', 'daemon-reload'])
    run(['systemctl', 'start', 'keepalived', 'caddy-lsyncd', 'caddy'])
    # The real HTTPS endpoints remain local to each network namespace.
    for name, body in {
        'busctl': 'if [[ $(cat /pair/owner) == '+role+' ]]; then echo \'(us) 2 "Master"\'; else echo \'(us) 1 "Backup"\'; fi',
        'sampler-dig': 'echo "${1#@}"',
        'sampler-curl': 'if [[ "$*" == *time_connect* ]]; then exec python3 -IB /repo/Caddy/tests/application-onboarding-regression.py --admin-request "$1"; else exec /usr/bin/curl "$@"; fi',
        'ip': 'if [[ "$*" == "-o monitor address dev eth0" ]]; then exec sleep 600; fi; if systemctl is-active --quiet keepalived.service && [[ $(cat /pair/owner) == '+role+' ]]; then echo \'' + json.dumps([dict(ifname='eth0', addr_info=[
            dict(local=prefix+end, prefixlen=bits) for prefix,bits in [('10.1.0.',22), ('fd36:5aa8:6971:1::',128)] for end in ('55','56')])]) + '\'; else echo \'[{"ifname":"eth0","addr_info":[]}]\'; fi',
        'dig': 'case "${!#}" in A) echo 10.1.0.56;; AAAA) echo fd36:5aa8:6971:1::56;; *) exit 1;; esac',
    }.items():
        path = root/name
        path.write_text('#!/bin/bash\n' + body + '\n')
        path.chmod(0o755)
    shutil.copyfile(root/'dig', '/usr/bin/dig')
    Path('/usr/bin/dig').chmod(0o755)
    print(release.digest(base/'manifest.sha256'))


def suite(primary_tools_only=False):
    definition_check()
    graph = source_graph()
    release.require_container()
    evidence = Path('/evidence')
    evidence.mkdir(exist_ok=True)
    for address in ['10.1.0.53/32', '10.1.0.54/32', '10.1.0.56/32', '192.0.2.75/32', 'fd36:5aa8:6971:1::53/128', 'fd36:5aa8:6971:1::54/128', 'fd36:5aa8:6971:1::56/128', '2001:db8::75/128']:
        subprocess.run(['ip', 'address', 'add', address, 'dev', 'lo'], check=True)
    # The accepted Kuma route is exercised in additions as well as withdrawals.
    for address in ['10.1.3.75/32', 'fd36:5aa8:6971:1::75/128']:
        subprocess.run(['ip', 'address', 'add', address, 'dev', 'lo'], check=True)
    owner = dict(line.split('\t') for line in (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()[1:])
    netdata = owner.get('application_fragment_name') == '20-netdata.caddy' and 'application_action' not in owner
    if netdata:
        subprocess.run(['ip', 'address', 'add', '10.1.3.83/32', 'dev', 'lo'], check=True)
    if owner.get('application_fragment_name') == '20-nautobot.caddy':
        for address in ['10.1.2.170/32', 'fd36:5aa8:6971:1::170/128']:
            subprocess.run(['ip', 'address', 'add', address, 'dev', 'lo'], check=True)
    for scenario in (NARROW if primary_tools_only else qualification_cases()):
        root = evidence/scenario
        root.mkdir(mode=0o700)
        os.environ.update(CERT_APPLICATION='1', PRIMARY_CASE=scenario)
        env = release.setup(root)
        release.run(['usermod', '-aG', 'caddy-tls', 'caddy'])
        for role in ('node-a', 'node-b'):
            tree = root/'nodes'/role/'caddy/releases'
            release.run(['chgrp', '-R', 'caddy-tls', str(tree)])
            release.run(['chmod', '-R', 'g+rX', str(tree)])
        if scenario in NARROW:
            (root/'bin/mv').touch()
        # Route every substitute through this native-HTTP adapter.
        for script in (root/'bin').iterdir():
            script.write_text('#!/bin/bash\n'+
                ('if (( EUID != 0 )); then exec /usr/bin/mv.fixture-original "$@"; fi\n' if script.name == 'mv' else '')+
                'exec /usr/bin/python3 '+str(SOURCE)+' --adapter '+script.name+' "$@"\n')
            script.chmod(0o755)
        shutil.copy2(root/'bin/systemctl', '/usr/bin/systemctl')
        if scenario in NARROW:
            if not Path('/usr/bin/mv.fixture-original').exists():
                shutil.copy2('/usr/bin/mv', '/usr/bin/mv.fixture-original')
            shutil.copy2(root/'bin/mv', '/usr/bin/mv')
        # Keep real configuration parsing/reload while avoiding production's
        # graceful delay in each synthetic node-view switch.
        for role in ['node-a', 'node-b']:
            for rev in ['baseline', 'tls-source']:
                config = root/'nodes'/role/'caddy/releases'/rev/'Caddyfile'
                config.write_text(config.read_text().replace('grace_period 10s', 'grace_period 100ms').replace('shutdown_delay 5s', 'shutdown_delay 0s'))
                release.manifest(config.parent, rev, '' if rev == 'tls-source' else 'tls-source')
        recipe = root/'inputs.tsv'
        baseline_hash = release.digest(root/'nodes/node-a/caddy/releases/baseline/manifest.sha256')
        rows = dict(line.split('\t') for line in recipe.read_text().splitlines()[1:])
        rows.update(baseline_manifest_sha256=baseline_hash, tls_source_manifest_sha256=baseline_hash)
        recipe.write_text('key\tvalue\n'+''.join(k+'\t'+v+'\n' for k,v in rows.items()))
        if scenario in WITHDRAW or scenario in REPLACE:
            owner_recipe = dict(line.split('\t') for line in (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()[1:])
            installed_finalizer = Path(os.environ['CADDY_ACCEPTED_FINALIZER_FIXTURE'])
            assert release.digest(installed_finalizer) == owner_recipe['finalizer_sha256']
            for role in ['node-a', 'node-b']:
                shutil.copyfile(installed_finalizer, root/'nodes'/role/'libexec/finalize-incoming-release-v2.sh')
            rows['finalizer_sha256'] = owner_recipe['finalizer_sha256']
            for key in ['application_fragment_source','application_operator_sha256','application_client_sha256']:
                rows.pop(key, None)
            if scenario in REPLACE:
                for key in ('application_fragment_source', 'application_previous_sha256'):
                    rows[key] = owner_recipe[key]
            for key in ['application_action','application_fragment_name','application_fragment_sha256','application_fqdn',
                        'application_probe_path','application_http_status','application_installed_validator_sha256']:
                rows[key] = owner_recipe[key]
            recipe.write_text('key\tvalue\n'+''.join(k+'\t'+v+'\n' for k,v in rows.items()))
        else:
            host, probe = ('webmin-example.local.theama.co', 'session_login.cgi') if scenario == 'webmin-source' or scenario in TRIALS or scenario in NARROW else ('uptime.local.theama.co', 'dashboard')
            status = '200'
            if scenario == 'webmin-source' and weekly_route(owner):
                assert rows['application_fragment_sha256'] == owner['application_fragment_sha256']
                status = '403'
                installed = Path(os.environ['CADDY_ACCEPTED_FINALIZER_FIXTURE'])
                assert release.digest(installed) == owner['finalizer_sha256']
                rows['finalizer_sha256'] = owner['finalizer_sha256']
                recipe.write_text('key\tvalue\n'+''.join(k+'\t'+v+'\n' for k,v in rows.items()))
                for role in ('node-a', 'node-b'):
                    shutil.copyfile(installed, root/'nodes'/role/'libexec/finalize-incoming-release-v2.sh')
            if scenario == 'webmin-source' and owner.get('application_installed_validator_sha256'):
                host, probe = owner['application_fqdn'], owner['application_probe_path']
            recipe.write_text(recipe.read_text()+f'application_fqdn\t{host}\napplication_probe_path\t{probe}\napplication_http_status\t{status}\n')
        if weekly_route(owner) and (scenario == 'webmin-source' or scenario in REPLACE):
            for role in ('node-a', 'node-b'):
                provision_imports(root/'nodes'/role/'caddy/private', role, scenario in REPLACE)
        if scenario in TRIALS or scenario in NARROW:
            recipe.write_text(recipe.read_text()+'application_trial_seconds\t660\n')
        if scenario in NARROW:
            recipe.write_text(recipe.read_text()+'application_diagnostic_seconds\t240\n')
        if scenario in NARROW:
            recipe.write_text(recipe.read_text()+'application_diagnostic_scope\tprimary-ipv4\n')
            owner_recipe = (REPO/'Caddy/manifests/certificate-release-inputs.tsv').read_text().splitlines()
            if 'application_diagnostic_frontend_family\t6' in owner_recipe:
                recipe.write_text(recipe.read_text()+'application_diagnostic_frontend_family\t6\n')
        if scenario in TRIALS or scenario in NARROW:
            # Exercise actual tool delivery, not preinstalled candidate tools.
            # A distinct old finalizer makes replacement/restoration observable.
            for role in ('node-a', 'node-b'):
                # Shared certificate setup now preinstalls the helper. These
                # tool trials explicitly exercise first installation on A.
                if role == 'node-a':
                    (root/'nodes'/role/'libexec/validate-caddy-isolated.sh').unlink()
                old = root/'nodes'/role/'libexec/finalize-incoming-release-v2.sh'
                accepted_finalizer = Path(os.environ['CADDY_ACCEPTED_FINALIZER_FIXTURE'])
                assert accepted_finalizer.is_file() and not accepted_finalizer.is_symlink()
                assert release.digest(accepted_finalizer) == release.accepted_hash('protocol_v2_finalizer')
                shutil.copyfile(accepted_finalizer, old)
            rows = dict(line.split('\t') for line in recipe.read_text().splitlines()[1:])
            rows.update(validation_tools_trial='primary',
                        finalizer_sha256=release.digest(root/'nodes/node-a/libexec/finalize-incoming-release-v2.sh'))
            for key, filename in [('helper', 'validate-caddy-isolated.sh'), ('finalizer', 'finalize-incoming-release-v2.sh'), ('reconciler', 'reconcile-release-v2.sh')]:
                rows['validation_'+key+'_sha256'] = release.digest(REPO/'Caddy/scripts'/filename)
            recipe.write_text('key\tvalue\n'+''.join(k+'\t'+v+'\n' for k,v in rows.items()))
        else:
            for role in ('node-a', 'node-b'):
                shutil.copy2(REPO/'Caddy/scripts/validate-caddy-isolated.sh',
                             root/'nodes'/role/'libexec/validate-caddy-isolated.sh')
        # Only the unavailable namespace primitive is substituted. The exact
        # delivered helper and native Caddy validator still execute. W-197
        # owns isolation capability; this fixture cannot accept isolation.
        install_validation_adapter()
        env.update(CADDY_CERTIFICATE_TEST_SCOPE='application', CADDY_CERTIFICATE_TEST_INPUTS_SHA256=release.digest(recipe), PRIMARY_CASE=scenario)
        os.environ.update(env)
        switch('node-a')
        native_env = dict(env, CADDY_CONFIG_ROOT='/etc/caddy/current', NODE_FQDN='pihole0.local.theama.co', NODE_IPV4='10.1.0.53', NODE_IPV6='fd36:5aa8:6971:1::53')
        ports = ['3001', '8080', '10000', '18075']
        if netdata and scenario == 'webmin-source':
            native_env['SSL_CERT_FILE'] = str(root/'cert/fullchain.pem')
            ports.append('19998')
        children = []
        with (root/'native.log').open('wb') as native_log:
            runtime = Path('/run/caddy-admin')
            runtime.mkdir(mode=0o700, exist_ok=True)
            shutil.chown(runtime, 'caddy', 'caddy')
            runtime.chmod(0o700)
            native_env.update(HOME=str(runtime), XDG_CONFIG_HOME=str(runtime), XDG_DATA_HOME=str(runtime))
            children.append(subprocess.Popen(['/usr/bin/setpriv', '--reuid=caddy', '--regid=caddy', '--init-groups',
                                              '--inh-caps=+net_bind_service', '--ambient-caps=+net_bind_service',
                                              '/usr/bin/caddy', 'run', '--config', '/etc/caddy/current/Caddyfile'],
                                             env=native_env, stdout=native_log, stderr=native_log))
            (root/'native-pid').write_text(str(children[0].pid))
            for port in ports:
                children.append(subprocess.Popen([sys.executable, str(SOURCE), '--backend', port, str(root)], stdout=native_log, stderr=native_log))
            try:
                for _ in range(50):
                    if subprocess.run(['/usr/bin/curl', '--silent', '--fail', '--unix-socket', '/run/caddy-admin/admin.sock', 'http://localhost/config/'], capture_output=True).returncode == 0:
                        break
                    time.sleep(.1)
                else:
                    raise AssertionError('native Caddy startup')
                (root/'native-started').touch()
                if scenario == 'publisher-boundaries':
                    publisher = REPO/'Caddy/scripts/publish-release-v2.sh'
                    source = '/etc/caddy/releases/baseline'
                    prepared = subprocess.run(['/bin/bash', str(publisher), '--source', source, '--node-role', 'node-a', '--prepare-only'], env=env, capture_output=True, text=True)
                    assert prepared.returncode == 0, prepared.stderr
                    candidates = [p for p in Path('/var/lib/caddy-sync/prepared').iterdir() if p.is_dir()]
                    assert len(candidates) == 1
                    candidate = candidates[0]
                    rejected = subprocess.run(['/bin/bash', str(publisher), '--node-role', 'node-a', '--expose', candidate.name, '--manifest-sha256', release.digest(candidate/'manifest.sha256')], env=env, capture_output=True, text=True)
                    assert rejected.returncode != 0 and 'primary_selected' in rejected.stderr
                    assert sorted(p.name for p in Path('/var/lib/caddy-sync/outbound').iterdir()) == ['baseline']
                    legacy = subprocess.run(['/bin/bash', str(publisher), '--source', source, '--node-role', 'node-a'], env=env, capture_output=True, text=True)
                    assert legacy.returncode == 0, legacy.stderr
                    for label, process in [('prepare', prepared), ('early-expose', rejected), ('legacy', legacy)]:
                        (root/('publisher-' + label + '.status')).write_text(str(process.returncode)+'\n')
                        (root/('publisher-' + label + '.stdout')).write_text(process.stdout)
                        (root/('publisher-' + label + '.stderr')).write_text(process.stderr)
                    published = [p for p in Path('/var/lib/caddy-sync/outbound').iterdir() if p.name != 'baseline']
                    assert len(published) == 1 and not (published[0]/'.complete').exists()
                    assert os.readlink('/etc/caddy/current') == source
                    assert json.loads((published[0]/'release-manifest.json').read_text())['parent_revision'] == 'baseline'
                    (root/'publisher.json').write_text(json.dumps({'prepared_status':prepared.returncode, 'early_exposure_status':rejected.returncode, 'legacy_status':legacy.returncode, 'early_exposure_stderr':rejected.stderr, 'published_revision':published[0].name, 'primary_selection':os.readlink('/etc/caddy/current')}, indent=2)+'\n')
                    print(scenario+': passed', flush=True)
                    continue
                if scenario in TRIALS and scenario != 'trial-timeout':
                    children.append(subprocess.Popen([sys.executable, str(SOURCE), '--finish-trial'], stdout=native_log, stderr=native_log))
                outer = REPO/'Caddy/scripts/run-serving-health-deployment-outer.sh'
                with (root/'outer.stdout').open('wb') as stdout, (root/'outer.stderr').open('wb') as stderr:
                    result = subprocess.run(['/bin/bash', str(outer), '--production-path-test'], env=env, stdout=stdout, stderr=stderr, timeout=180)
                (root/'outer.status').write_text(str(result.returncode)+'\n')
                expected = EXPECTED_STATUS[scenario]
                calls = [json.loads(line) for line in (root/'ssh.jsonl').read_text().splitlines()]
                runner_roots = sorted(Path('/tmp').glob('caddy-serving-health-outer-test.*'), key=lambda p:p.stat().st_mtime)
                shutil.copytree(runner_roots[-1], root/'runner-evidence')
                assert result.returncode == expected, (scenario, result.returncode, (root/'outer.stderr').read_text())
                if expected == 125:
                    import shlex
                    remote_paths = [token for call in calls for token in shlex.split(call['command']) if token.startswith('/tmp/caddy-serving-health-')]
                    assert any(Path(token).exists() for token in remote_paths)
                else:
                    for call in calls:
                        import shlex
                        for token in shlex.split(call['command']):
                            if token.startswith('/tmp/caddy-serving-health-'):
                                assert not Path(token).exists(), token
                (root/'cleanup.json').write_text(json.dumps({'staging_retained': expected == 125})+'\n')
                observed = {}
                for role in ['node-a', 'node-b']:
                    switch(role)
                    selected = Path(os.readlink('/etc/caddy/current')).name
                    if scenario in REPLACE and weekly_route(owner):
                        source = (REPO/'Caddy/scripts/apply-serving-health-deployment.sh').read_text()
                        guard = re.search(r'^private_admin_check\(\) \{\n.*?^\}', source, re.M|re.S)[0]
                        subprocess.run(['bash', '-euc', guard + '\nsync_user=caddy-sync; '
                                        'runuser_command=/usr/sbin/runuser; systemctl_command=/usr/bin/systemctl; '
                                        'private_admin_check'], check=True, timeout=10)
                    expected_selection = 'drift' if role == 'node-b' and scenario == 'secondary-drift' else 'baseline' if scenario in ['primary-reload', 'primary-http', 'recovery-failure', 'exposure-tamper'] or role == 'node-b' and scenario in ['timeout', 'secondary-http', 'exposure-tamper'] else None
                    if scenario in NARROW:
                        expected_selection = 'baseline'
                    if scenario in TRIALS:
                        expected_selection = 'baseline' if expected != 125 or scenario == 'trial-recovery-failure' and role == 'node-b' or scenario == 'trial-incomplete' and role == 'node-b' else None
                    if scenario in ('withdraw-secondary-failure', 'replace-secondary-failure'):
                        expected_selection = 'baseline'
                    if expected_selection:
                        assert selected == expected_selection, (scenario, role, selected)
                    else:
                        assert selected != 'baseline'
                        assert Path('/etc/caddy/current/tls/fullchain.pem').read_bytes() == Path('/etc/caddy/releases/baseline/tls/fullchain.pem').read_bytes()
                    if scenario in REPLACE:
                        expected_key = 'application_previous_sha256' if expected_selection else 'application_fragment_sha256'
                        assert release.digest(Path('/etc/caddy/current/conf.d')/owner['application_fragment_name']) == owner[expected_key]
                    state = release.state()
                    assert state['checker_runs'] == 0
                    observed[role] = dict(selection=selected, reloads=state['reloads'], checker_runs=state['checker_runs'])
                if scenario in ('success', 'webmin-source'):
                    assert observed['node-a']['selection'] == observed['node-b']['selection']
                if scenario in ['primary-reload', 'primary-http', 'recovery-failure', 'exposure-tamper']:
                    assert not (root/'exposure.json').exists()
                (root/'observed.json').write_text(json.dumps({'scenario':scenario, 'status':result.returncode, 'nodes':observed}, indent=2)+'\n')
                print(scenario+': passed', flush=True)
            finally:
                (root/'native-started').unlink(missing_ok=True)
                for child in children:
                    child.terminate()
                for child in children:
                    try:
                        child.wait(timeout=20)
                    except subprocess.TimeoutExpired:
                        child.kill(); child.wait()
                if (root/'active').exists():
                    role = release.active_role()
                    for name, path in release.VIEWS.items():
                        if path.exists():
                            release.move_tree(path, root/'nodes'/role/name)
                    (root/'active').unlink()
    if primary_tools_only:
        assert graph == source_graph(), 'source changed during qualification'
        (evidence/'primary-tools-summary.json').write_text(json.dumps(primary_tools_observation(evidence), indent=2)+'\n')
        verify_primary_tools(evidence)
    else:
        write_qualification(evidence, graph)
        verify_evidence(evidence)
        if qualification_cases() == list(NARROW):
            verification_tests(evidence)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--admin-probe']:
        admin_probe(sys.argv[2])
    elif sys.argv[1:2] == ['--admin-request']:
        admin_request(sys.argv[2])
    elif sys.argv[1:2] == ['--admin-node']:
        admin_node(sys.argv[2])
    elif sys.argv[1:2] == ['--admin-receive']:
        release.require_container()
        revision = sys.argv[2]
        assert re.fullmatch(r'[0-9]{8}T[0-9]{6}Z-[0-9a-f-]{36}', revision)
        raise SystemExit(receive_transfer(Path('/fixture'), Path('/fixture/transport'), revision))
    elif sys.argv[1:] == ['--source-graph']:
        print(json.dumps(source_graph()))
    elif sys.argv[1:2] == ['--adapter']:
        raise SystemExit(adapter(sys.argv[2], sys.argv[3:]))
    elif sys.argv[1:] == ['--finish-trial']:
        # A separate parent produces only the finish signal after actual readiness.
        start = time.time()
        while time.time() - start < 120:
            for path in Path('/tmp').glob('caddy-serving-health-outer-test.*/application-trial-ready.tsv'):
                if path.stat().st_mtime >= start:
                    finish = path.with_name('application-trial-finish.tsv')
                    with finish.open('x') as stream:
                        os.chmod(finish, 0o600)
                        stream.write(path.read_text().strip()+'\tcomplete\n')
                    raise SystemExit(0)
            time.sleep(.05)
        raise SystemExit(1)
    elif sys.argv[1:2] == ['--backend']:
        serve_backend(int(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1:] == ['--primary-validation-tools']:
        suite(primary_tools_only=True)
    elif sys.argv[1:] == ['--sender-handoff-tests']:
        sender_handoff_tests()
    elif sys.argv[1:] == ['--validation-tools-tests']:
        validation_tools_tests()
    elif sys.argv[1:] == ['--native-import-tests']:
        native_import_tests()
    elif sys.argv[1:] == ['--admin-finish-tests']:
        admin_finish_tests()
    elif sys.argv[1:] == ['--payload-tests']:
        sender_handoff_tests()
        validation_tools_tests()
        primary_diagnostic_contract_tests()
        probe_diagnostic_tests()
        admin_finish_tests()
        monitor_contract_tests()
        budget_contract_tests()
        replacement_tests()
        payload_tests()
    elif sys.argv[1:] == ['--coverage-scenarios']:
        print(' '.join('application-'+case for case in qualification_cases()))
    elif sys.argv[1:] == ['--definition-check']:
        definition_check()
    elif sys.argv[1:2] == ['--verify-primary-validation-tools'] and len(sys.argv) == 3:
        verify_primary_tools(Path(sys.argv[2]))
    elif sys.argv[1:2] == ['--verify-evidence'] and len(sys.argv) == 3:
        verify_evidence(Path(sys.argv[2]))
    elif sys.argv[1:2] == ['--verification-tests'] and len(sys.argv) == 3:
        verification_tests(Path(sys.argv[2]))
    else:
        assert not sys.argv[1:], 'unknown fixture arguments'
        suite()
