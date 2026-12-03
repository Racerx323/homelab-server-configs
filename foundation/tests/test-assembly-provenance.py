"""Real files/Git index: bundle provenance and review-record rejection only."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/verify-assembly.py'
spec = importlib.util.spec_from_file_location('verify_assembly', SCRIPT)
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


class Provenance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='foundation-provenance-')
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.repo, self.bundle = root / 'owner', root / 'bundle'
        self.repo.mkdir(); self.bundle.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True)
        (self.repo / 'run.py').write_text('print("owner")\n')
        subprocess.run(['git', '-C', str(self.repo), 'add', 'run.py'], check=True)
        (self.bundle / 'run.py').write_bytes((self.repo / 'run.py').read_bytes())
        (self.bundle / 'review.md').write_text('Invoke run.py; native startup remains pending.\n')
        self.checks = {
            'provenance': {'run.py': {'role': 'source', 'owner': 'fleet', 'path': 'run.py'}, 'review.md': {'role': 'record'}},
            'qualification': [{'entrypoint': 'run.py', 'sha256': verifier.digest((self.repo / 'run.py').read_bytes()), 'command': 'python3 run.py', 'result': 'native-pending', 'evidence': 'review.md'}],
            'remaining_native_checks': ['target startup'],
            'review_commands': 'invocations-only-reviewed',
            'reassessment': {'ledger': 'review.md', 'disposition': 'No known unresolved code defect; target check pending.', 'unresolved_procedure_defects': []}}

    def manifest(self):
        (self.bundle / 'assembly-checks.json').write_text(json.dumps(self.checks))
        files = [p for p in self.bundle.iterdir() if p.name not in ('manifest.json', 'sealing.json', 'bundle.tar')]
        manifest = {p.name: {'sha256': verifier.digest(p.read_bytes()), 'size': p.stat().st_size, 'mode': p.stat().st_mode & 0o777} for p in files}
        (self.bundle / 'manifest.json').write_text(json.dumps(manifest))
        return manifest

    def verify(self, sealed=False):
        return verifier.verify(self.bundle, {'fleet': str(self.repo)}, sealed)

    def test_matched_source_and_sealed_archive(self):
        manifest = self.manifest()
        self.assertTrue(self.verify()['verified'])
        archive = self.bundle / 'bundle.tar'
        with tarfile.open(archive, 'w') as tar:
            for name in [*manifest, 'manifest.json']:
                tar.add(self.bundle / name, arcname=name)
        (self.bundle / 'sealing.json').write_text(json.dumps({'manifest_sha256': verifier.digest((self.bundle / 'manifest.json').read_bytes()), 'archive': archive.name, 'archive_sha256': verifier.digest(archive.read_bytes())}))
        self.assertTrue(self.verify(True)['sealed'])
        (self.repo / 'run.py').write_text('print("changed")\n')
        with self.assertRaisesRegex(ValueError, 'owner source mismatch'):
            self.verify(True)

    def test_unowned_code_and_missing_or_blocked_records(self):
        self.checks['provenance']['run.py'] = {'role': 'input'}
        self.manifest()
        with self.assertRaisesRegex(ValueError, 'source provenance'):
            self.verify()
        self.checks['provenance']['run.py'] = {'role': 'source', 'owner': 'fleet', 'path': 'run.py'}
        self.checks['qualification'] = []
        self.manifest()
        with self.assertRaisesRegex(ValueError, 'qualification records'):
            self.verify()
        self.checks['qualification'] = [{'entrypoint': 'run.py', 'sha256': verifier.digest((self.repo / 'run.py').read_bytes()), 'command': 'python3 run.py', 'result': 'native-pending', 'evidence': 'review.md'}]
        self.checks['reassessment']['unresolved_procedure_defects'] = ['startup bug']
        self.manifest()
        with self.assertRaisesRegex(ValueError, 'unresolved procedure defects'):
            self.verify()


if __name__ == '__main__':
    unittest.main()
