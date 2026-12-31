#!/usr/bin/env python3
"""Offline cross-artifact contracts. Never resolves secrets or contacts targets."""
from pathlib import Path
import hashlib
import json
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[3]


def validate(desired, workload=None):
    schema = json.loads((ROOT / 'Nautobot/schemas/desired-state.schema.json').read_text())
    Draft202012Validator(schema).validate(desired)
    for image in desired['images'].values():
        if image['reference'].split('@')[-1] != image['manifest_digest']:
            raise ValueError('Image reference and manifest digest disagree')
    container = (ROOT / 'Nautobot/container/Containerfile').read_text()
    if container.splitlines()[0] != 'FROM ' + desired['images']['nautobot_base']['reference']:
        raise ValueError('Containerfile base differs from desired state')
    lock = (ROOT / 'Nautobot/container/requirements.lock').read_text()
    actual = ' '.join(line.strip() for line in lock.splitlines() if not line.startswith('#')).replace('\\', '').split()
    expected = []
    for artifact in desired['custom_image']['python_artifacts']:
        expected += [artifact['package'] + '==' + artifact['version'], '--hash=sha256:' + artifact['sha256']]
    if actual != expected:
        raise ValueError('Python lock differs from desired state')
    if workload is not None:
        Draft202012Validator(json.loads((ROOT / 'Nautobot/schemas/workload-test.schema.json').read_text())).validate(workload)
        f = workload['fixture']
        if f['locations'] > f['devices'] or f['ip_assignments'] > 64000 or f['devices'] > 64000:
            raise ValueError('Unsupported fixture cardinality')


def validate_release(desired, accepted, deployed_image=None):
    """Compare installed metadata with the serialization used by release_preview."""
    manifests = ROOT / 'Nautobot/manifests'
    qualified = json.loads((manifests / 'qualified-image.json').read_bytes())
    result = json.loads((manifests / 'image-qualification-result.json').read_bytes())
    if (any(qualified[k] != result[k] for k in ('image_id', 'archive_sha256', 'archive_bytes'))
            or qualified['manifest_digest'] != result['oci_manifest_digest']
            or result['versions'] != accepted['application_release']['versions']
            or result['outcome'] != 'bounded_static_image_qualification_passed'):
        raise ValueError('ARM64 qualification drift')
    runtime = json.loads((manifests / 'runtime-inputs.json').read_bytes())
    if (qualified['reference'] != runtime['custom_image']
            or qualified['reference'] != desired['custom_image']['output_repository']+'@'+qualified['manifest_digest']):
        raise ValueError('Serving image reference drift')
    base = desired['images']['nautobot_base']
    wheel, = desired['custom_image']['python_artifacts']
    if accepted['application_release']['versions'] != {
            'nautobot': base['accepted_version'], wheel['package']: wheel['version']}:
        raise ValueError('Serving package drift')
    hashes = accepted['recurring_logical_promotion']['runtime_sha256']
    # The installed record includes a private trial identity. Keep it out of Git.
    if deployed_image is not None:
        deployed = json.loads(deployed_image)
        if (hashlib.sha256(deployed_image).hexdigest() != hashes['metadata/qualified-image.json']
                or any(deployed[k] != qualified[k] for k in
                       ('platform', 'reference', 'manifest_digest', 'image_id', 'archive_sha256'))):
            raise ValueError('Installed image metadata drift')
    for name, data in {
        'desired-state.yaml': yaml.safe_dump(desired, sort_keys=False).encode(),
        'requirements.lock': (ROOT / 'Nautobot/container/requirements.lock').read_bytes(),
    }.items():
        if hashes['metadata/'+name] != hashlib.sha256(data).hexdigest():
            raise ValueError('Installed metadata drift: '+name)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deployed-image', type=Path)
    args = parser.parse_args()
    desired = yaml.safe_load((ROOT / 'Nautobot/manifests/desired-state.yaml').read_text())
    validate(desired,
             yaml.safe_load((ROOT / 'Nautobot/manifests/workload-test.yaml').read_text()))
    validate_release(desired, yaml.safe_load((ROOT / 'Nautobot/manifests/accepted-live-state.yaml').read_text()),
                     args.deployed_image.read_bytes() if args.deployed_image else None)
    print('Desired state, build inputs, and workload contract agree; no execution authorized.')
