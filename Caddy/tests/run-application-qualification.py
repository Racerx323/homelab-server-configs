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


def main():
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
