#!/usr/bin/env python3
"""Offline documentation, bundle-reference and validation-wiring contracts."""
import json
from pathlib import Path
import re
import subprocess
import unittest

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
COMPONENT = ROOT / 'Nautobot'
# These require explicitly selected local runtimes and must not silently execute
# Podman or install dependencies in the offline CI entrypoint.
OPT_IN_TESTS = {
    'test_metrics_tmpfs.py': 'NAUTOBOT_TMPFS_TEST_IMAGE',
    'test_startup_journal.py': 'NAUTOBOT_JOURNAL_TEST_IMAGE',
    'test_startup_server.py': 'NAUTOBOT_SERVER_TEST_PYTHON',
}


# These schema constants and the byte-preserved inactive template describe
# historical contracts. Resolve their document paths at the documented snapshot,
# never treat those strings as current bundle inputs.
HISTORICAL_DOCUMENT_REFERENCES = {
    ('tests/fixtures/restic-initialization-operation.yaml', 'ISOLATED_BACKUP_RESTORE.md'),
    ('schemas/repository-initialization.schema.json', 'ISOLATED_BACKUP_RESTORE.md'),
    ('schemas/operation.schema.json', 'ISOLATED_BACKUP_RESTORE.md'),
}
DOCUMENT_SNAPSHOT = '368f93a3286f15d0803ae783164fa78414d4b78f'


def headings(text):
    result = set()
    seen = {}
    fenced = False
    for line in text.splitlines():
        if line.startswith('```'):
            fenced = not fenced
        if fenced or not re.match(r'^#{1,6} ', line):
            continue
        title = re.sub(r'^#+ ', '', line).lower()
        anchor = re.sub(r'[^\w\- ]', '', title).replace(' ', '-')
        count = seen.get(anchor, 0)
        seen[anchor] = count + 1
        result.add(anchor + (f'-{count}' if count else ''))
    return result


class DocumentationContracts(unittest.TestCase):
    def test_local_hook_selection_separates_docs_from_behavior(self):
        import yaml
        config = yaml.safe_load((ROOT/'.pre-commit-config.yaml').read_text())
        hooks = [h for repository in config['repos'] for h in repository['hooks']
                 if h['id'].startswith(('nautobot-', 'restic-'))]
        def selected(path):
            return {h['id'] for h in hooks if re.search(h.get('files', ''), path)
                    and not re.search(h.get('exclude', '^$'), path)}
        self.assertEqual(selected('Nautobot/docs/ROADMAP.md'), {'nautobot-documentation-contracts'})
        self.assertIn('nautobot-workload-orchestration', selected('Nautobot/ansible/scripts/workload_adapter.py'))
        self.assertNotIn('nautobot-reboot-persistence', selected('Nautobot/tests/test_workload_orchestration.py'))
        for script, affected in {
            'check-releases': {'release-check'},
            'application-restore-bundle': {'restore-bundle', 'cycle-readback'},
            'qualified_sources': {'restore-bundle', 'cycle-readback', 'reboot-persistence', 'recovery-preservation'},
        }.items():
            self.assertEqual(selected(f'Nautobot/ansible/scripts/{script}.py'),
                             {'nautobot-' + name for name in affected | {'documentation-contracts'}})
        for hook in hooks:
            for path in re.findall(r'(?:Nautobot|restic)/tests/test_[A-Za-z0-9_]+\.py', hook['entry']):
                self.assertIn(hook['id'], selected(path), path)

    def test_document_responsibilities_stay_consolidated(self):
        self.assertEqual({p.name for p in (COMPONENT/'docs').glob('*.md')}, {
            'NAUTOBOT_DEPLOYMENT_PLAN.md', 'OPERATIONS.md', 'ROADMAP.md', 'CHECKPOINT.md'})
        plan = (COMPONENT/'docs/NAUTOBOT_DEPLOYMENT_PLAN.md').read_text()
        self.assertNotRegex(plan, r'nautobot-[a-z-]+-v[0-9]+-(?:accepted|failed)')
        self.assertNotRegex(plan, r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])')
        checkpoint = (COMPONENT/'docs/CHECKPOINT.md').read_text()
        self.assertLessEqual(len(checkpoint.splitlines()), 15)
        self.assertIn('NAUTOBOT_DEPLOYMENT_PLAN.md', checkpoint)
        self.assertIn('ROADMAP.md', checkpoint)

    def test_current_manual_links_and_sections_resolve(self):
        for path in (COMPONENT / 'docs').glob('*.md'):
            for link in re.findall(r'\]\(([^)\s]+)\)', path.read_text()):
                if '://' in link:
                    continue
                filename, _, anchor = link.partition('#')
                target = path.parent / filename if filename else path
                with self.subTest(document=path.name, link=link):
                    self.assertTrue(target.resolve().is_relative_to(ROOT.resolve()),
                                    f'Cross-repository links must use a portable URL: {link}')
                    self.assertTrue(target.exists(), f'Missing local link: {target}')
                    if anchor and target.suffix == '.md':
                        self.assertIn(anchor, headings(target.read_text()))

    def test_executable_and_schema_document_paths_exist(self):
        for directory in ('ansible', 'schemas', 'manifests', 'tests'):
            for path in (COMPONENT / directory).rglob('*'):
                if not path.is_file() or '__pycache__' in str(path) or 'fixtures' in path.parts:
                    continue
                if path.suffix not in ('.py', '.sh', '.json', '.yaml', '.md'):
                    continue
                for reference in re.findall(r'Nautobot/docs/[A-Z_]+\.md', path.read_text()):
                    with self.subTest(source=str(path.relative_to(ROOT)), reference=reference):
                        historical = (str(path.relative_to(COMPONENT)), Path(reference).name)
                        if historical in HISTORICAL_DOCUMENT_REFERENCES:
                            subprocess.run(['git', 'cat-file', '-e', DOCUMENT_SNAPSHOT + ':' + reference],
                                           cwd=ROOT, check=True, capture_output=True)
                        else:
                            self.assertTrue((ROOT / reference).is_file())

    def test_schemas_and_local_references_are_valid(self):
        def references(value):
            if isinstance(value, dict):
                if '$ref' in value:
                    yield value['$ref']
                for child in value.values():
                    yield from references(child)
            elif isinstance(value, list):
                for child in value:
                    yield from references(child)
        for path in (COMPONENT / 'schemas').glob('*.json'):
            schema = json.loads(path.read_text())
            Draft202012Validator.check_schema(schema)
            for reference in references(schema):
                filename = reference.split('#')[0]
                if filename and '://' not in filename:
                    self.assertTrue((path.parent / filename).is_file(), reference)

    def test_every_test_has_an_offline_entry_or_explicit_opt_in(self):
        hooks = (ROOT / '.pre-commit-config.yaml').read_text()
        runner = (COMPONENT / 'tests/run-validation.py').read_text()
        self.assertIn("h['id'].startswith('nautobot-')", runner)
        self.assertIn('python Nautobot/tests/run-validation.py',
                      (ROOT / '.github/workflows/validation.yml').read_text())
        for path in (COMPONENT / 'tests').glob('test_*.py'):
            with self.subTest(test=path.name):
                if path.name in OPT_IN_TESTS:
                    text = path.read_text()
                    self.assertIn('@unittest.skipUnless', text)
                    self.assertIn(OPT_IN_TESTS[path.name], text)
                else:
                    self.assertIn(path.name, hooks + runner)


if __name__ == '__main__':
    unittest.main()
