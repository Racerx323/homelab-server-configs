#!/usr/bin/env python3
"""Assemble or execute an exact frozen Ansible image qualification bundle."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import tempfile
import sys
sys.dont_write_bytecode = True
import yaml

ROOT = next((p for p in Path(__file__).resolve().parents
             if (p/'Nautobot/container/Containerfile').is_file()), None)
FILES = {
    'image-build-node.py':'Nautobot/ansible/scripts/image-build-node.py',
    'qualify-image.yaml':'Nautobot/ansible/playbooks/qualify-image.yaml',
    'build.service.j2':'Nautobot/ansible/templates/image-build/build.service.j2',
    'watch.service.j2':'Nautobot/ansible/templates/image-build/watch.service.j2',
    'input/Containerfile':'Nautobot/container/Containerfile',
    'input/requirements.lock':'Nautobot/container/requirements.lock',
    'input-evidence.json':'Nautobot/manifests/image-build-input-evidence.json',
    'test_image_build.py':'Nautobot/tests/test_image_build.py',
    'accepted.yaml':'Nautobot/manifests/accepted-live-state.yaml',
    'desired.yaml':'Nautobot/manifests/desired-state.yaml',
    'operation.yaml':'Nautobot/manifests/operation.yaml',
    'operation.schema.json':'Nautobot/schemas/image-build.schema.json',
    'run-with-ansible-local-temp.sh':'tests/repository/run-with-ansible-local-temp.sh',
    'launcher.py':'Nautobot/ansible/scripts/prepare-image-build.py',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(bundle, expected):
    index = bundle/'SHA256SUMS.json'
    if index.is_symlink() or sha(index) != expected:
        raise ValueError('bundle_hash_mismatch')
    rows = json.loads(index.read_text())
    if set(rows) != set(FILES) | {'spec.json', 'inventory.json', 'ansible.cfg', 'predecessor.json'}:
        raise ValueError('bundle_members')
    entries = list(bundle.rglob('*'))
    if any(p.is_symlink() for p in entries):
        raise ValueError('bundle_symlink')
    if {str(p.relative_to(bundle)) for p in entries if p.is_dir()} != {'input'}:
        raise ValueError('unexpected_bundle_directory')
    actual = {str(p.relative_to(bundle)) for p in entries if not p.is_dir()}
    if actual != set(rows) | {'SHA256SUMS.json'}:
        raise ValueError('unexpected_bundle_file')
    for name, digest in rows.items():
        p = bundle/name
        if any(q.is_symlink() for q in [p, *p.parents]) or not p.is_file() or sha(p) != digest:
            raise ValueError('bundle_member_mismatch')
    return rows


def prepare(destination):
    with tempfile.TemporaryDirectory(prefix='native-build-') as work:
        return assemble(destination, Path(work))


def assemble(destination, work):
    if ROOT is None:
        raise ValueError('prepare_requires_repository_checkout')
    from jsonschema import Draft202012Validator
    operation = yaml.safe_load((ROOT/FILES['operation.yaml']).read_text())
    schema = json.loads((ROOT/FILES['operation.schema.json']).read_text())
    Draft202012Validator(schema).validate(operation)
    accepted = yaml.safe_load((ROOT/FILES['accepted.yaml']).read_text())
    identity = accepted['dual_stack_identity']
    git = lambda *args: subprocess.check_output(['git', '-C', str(ROOT), *args])
    if git('rev-parse', identity['terminal_tag']+'^{}').decode().strip() != identity['definition_commit']:
        raise ValueError('terminal_provenance')
    terminal = git('show', identity['terminal_tag']+':Nautobot/manifests/terminal-identity-evidence.json')
    if hashlib.sha256(terminal).hexdigest() != identity['terminal_evidence_sha256']:
        raise ValueError('terminal_evidence')
    baseline = accepted['provenance']
    if git('rev-parse', baseline['terminal_tag']+'^{}').decode().strip() != baseline['definition_commit']:
        raise ValueError('baseline_provenance')
    if hashlib.sha256(git('show', baseline['terminal_tag']+':Nautobot/manifests/terminal-evidence.yaml')).hexdigest() != baseline['terminal_evidence_sha256']:
        raise ValueError('baseline_evidence')
    spec = operation['build']
    files = FILES.copy()
    desired = yaml.safe_load((ROOT/FILES['desired.yaml']).read_text())
    if spec['base_image'] == desired['images']['nautobot_base']['reference']:
        wheel, = desired['custom_image']['python_artifacts']
        spec['versions'] = {'nautobot': desired['images']['nautobot_base']['accepted_version'],
                            wheel['package']: wheel['version']}
    else:
        candidate = json.loads((ROOT/'Nautobot/proposals/application-upgrade.json').read_text())
        repo = 'networktocode/nautobot'
        arm = candidate['base']['arm64']
        if spec['base_image'] != 'docker.io/'+repo+'@'+arm:
            raise ValueError('desired_base_drift')
        scripts = ROOT/'Nautobot/ansible/scripts'
        version = runpy.run_path(str(scripts/'check-releases.py'))['database_version']
        python = version(repo, arm, 'PYTHON_VERSION')
        if not python.startswith(candidate['python_tag']+'.'):
            raise ValueError('base_python_drift')
        context = work/'context'
        runpy.run_path(str(scripts/'prepare-upgrade.py'))['prepare'](context, 'arm64')
        for name in ('Containerfile', 'requirements.lock'):
            files['input/'+name] = context/name
        spec['versions'] = {k: candidate[k] for k in ('nautobot','nautobot-dns-models')}
        if spec.get('predecessor'):
            if not re.fullmatch('[0-9a-f]{12}', spec['predecessor']['id']):
                raise ValueError('unexpected_prior_identity')
        evidence_path = work/'input-evidence.json'
        evidence_path.write_text(json.dumps(dict(candidate=candidate, python=python,
            base_manifest_sha256=arm.split(':')[1], platform=dict(os='linux',architecture='arm64'),
            validation_test_sha256=sha(ROOT/FILES['test_image_build.py'])), sort_keys=True))
        files['input-evidence.json'] = evidence_path
    for name, digest in spec['input_sha256'].items():
        if sha(ROOT/files['input/'+name]) != digest:
            raise ValueError('stale_build_input')
    evidence = json.loads((ROOT/files['input-evidence.json']).read_text())
    if 'sha256:'+evidence['base_manifest_sha256'] != operation['build']['base_image'].split('@')[1]:
        raise ValueError('registry_manifest_drift')
    if evidence['platform'] != {'os':'linux','architecture':'arm64'}:
        raise ValueError('registry_platform')
    if evidence['validation_test_sha256'] != sha(ROOT/FILES['test_image_build.py']):
        raise ValueError('validation_test_drift')
    predecessor = operation['build'].get('predecessor')
    destination.mkdir(mode=0o700)
    for name, source in files.items():
        p = ROOT/source
        if p.is_symlink() or not p.is_file():
            raise ValueError('unsafe_source')
        target = destination/name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, target)
    (destination/'predecessor.json').write_text(json.dumps(predecessor, indent=2)+'\n')
    spec = operation['build']
    (destination/'spec.json').write_text(json.dumps(spec, indent=2)+'\n')
    inventory = {'all':{'hosts':{'build_target':{'ansible_host':'j2-svpi4mf.local.theama.co',
                 'ansible_user':'ama','ansible_python_interpreter':'/usr/bin/python3',
                 'ansible_ssh_common_args':'-o StrictHostKeyChecking=yes -o HostKeyAlias=10.1.2.170 -o BatchMode=yes -o ConnectTimeout=6'}}}}
    (destination/'inventory.json').write_text(json.dumps(inventory)+'\n')
    (destination/'ansible.cfg').write_text('[defaults]\nhost_key_checking = True\nretry_files_enabled = False\ntimeout = 10\n')
    names = set(FILES) | {'spec.json', 'inventory.json', 'ansible.cfg', 'predecessor.json'}
    rows = {name:sha(destination/name) for name in sorted(names)}
    (destination/'SHA256SUMS.json').write_text(json.dumps(rows, indent=2)+'\n')
    digest = sha(destination/'SHA256SUMS.json')
    verify(destination, digest)
    print(digest)
    return digest


def require_predecessor_archive(bundle, receipt=None):
    prior = json.loads((bundle/'predecessor.json').read_text())
    if prior is None:
        if receipt is not None:
            raise ValueError('unexpected_predecessor')
        return
    if receipt is None or receipt.is_symlink() or not receipt.is_dir():
        raise ValueError('private_predecessor_required')
    old = receipt/'bundle'
    verify(old, prior['bundle_sha256'])
    definition = old/'operation.yaml'
    result = receipt/'result.json'
    if sha(definition) != prior['operation_sha256'] or result.is_symlink() or sha(result) != prior['result_sha256']:
        raise ValueError('predecessor_drift')
    previous = yaml.safe_load(definition.read_text())['build']
    current = json.loads((bundle/'spec.json').read_text())
    status = json.loads(result.read_text())
    if (previous['id'] != prior['id'] or previous['id'] == current['id']
            or previous['host'] != current['host'] or current['predecessor'] != prior
            or status.get('passed') is not False or status.get('stop_confirmed') is not True
            or status.get('runtime_accepted') is not False):
        raise ValueError('unsafe_predecessor')


def execute(bundle, digest, receipt=None):
    verify(bundle, digest)
    require_predecessor_archive(bundle, receipt)
    with tempfile.TemporaryDirectory(prefix='nautobot-image-execute.') as tmp:
        snapshot = Path(tmp)/'bundle'
        shutil.copytree(bundle, snapshot)
        verify(snapshot, digest)
        evidence = Path(tempfile.mkdtemp(prefix='nautobot-image-evidence.'))
        env = {k:os.environ[k] for k in ['HOME','PATH','SSH_AUTH_SOCK'] if k in os.environ}
        env.update(ANSIBLE_CONFIG=str(snapshot/'ansible.cfg'), LC_ALL='C.UTF-8')
        argv = ['/bin/bash', str(snapshot/'run-with-ansible-local-temp.sh'), 'ansible-playbook',
                '-i', str(snapshot/'inventory.json'), str(snapshot/'qualify-image.yaml'),
                '--extra-vars', json.dumps({'bundle_root':str(snapshot),'evidence_root':str(evidence),
                                          'image_bundle_verified':True})]
        print('controller_evidence='+str(evidence), flush=True)
        # Controller timeout is not node cancellation; watchdog remains independent.
        module_spec = importlib.util.spec_from_file_location('bounded_build', snapshot/'image-build-node.py')
        bounded = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(bounded)
        bounded.AUDIT = evidence/'controller-command.jsonl'
        try:
            bounded.capture(argv, timeout=3000, limit=4*1024**2, env=env)
            return 0
        except Exception as exc:
            (evidence/'controller-failure.json').write_text(json.dumps({'error':str(exc)[:200], 'remote_outcome':'requires_node_evidence_review'})+'\n')
            return 69


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['prepare','verify','execute'])
    p.add_argument('bundle', type=Path)
    p.add_argument('hash', nargs='?')
    p.add_argument('--prior-receipt', type=Path)
    a = p.parse_args()
    if a.mode == 'prepare':
        prepare(a.bundle.resolve())
    else:
        if not a.hash or not re.fullmatch('[0-9a-f]{64}', a.hash):
            p.error('exact SHA-256 authorization required')
        if a.mode == 'verify':
            verify(a.bundle.resolve(), a.hash)
            if a.prior_receipt is not None:
                require_predecessor_archive(a.bundle.resolve(), a.prior_receipt)
        else:
            raise SystemExit(execute(a.bundle.resolve(), a.hash, a.prior_receipt))


if __name__ == '__main__':
    main()
