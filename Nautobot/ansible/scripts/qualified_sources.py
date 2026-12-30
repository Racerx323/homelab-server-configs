"""Bind local stage validation to the reviewed executable inputs."""
import hashlib
import subprocess
import sys

SUITES = {
    'application-restore': ('restore_bundle', 'cycle_readback'),
    'preservation': ('recovery_preservation',),
    'reboot': ('reboot_persistence',),
}


def qualify(root, sources, manifest, stage, operation, *, freeze):
    if not operation['authorization_ready']:
        if not freeze:
            raise ValueError('inactive_operation')
        return
    tests = [f'Nautobot/tests/test_{name}.py' for name in SUITES[stage]]

    def inputs():
        files = {}
        for name, relative in sources.items():
            path = root / relative
            if name == 'PLAN.md':
                # The sealed plan revision is verified against the operation.
                # Later editorial changes in the checkout cannot alter it.
                continue
            if path.resolve() != path or not path.is_file():
                raise ValueError('unsafe_source')
            files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
            if files[name] != manifest['files'][name]:
                raise ValueError('source_drift')
        return {'stage': stage, 'inputs': files,
                'tests': {test: hashlib.sha256((root / test).read_bytes()).hexdigest()
                          for test in tests}}

    expected = inputs()
    if freeze:
        for test in tests:
            subprocess.run([sys.executable, '-B', test], cwd=root, check=True, timeout=300)
        if expected != inputs():
            raise ValueError('validation_drift')
        manifest['local_validation'] = expected
    elif manifest.get('local_validation') != expected:
        raise ValueError('validation_identity')
