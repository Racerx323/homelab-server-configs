#!/usr/bin/env python3
"""Run the production metadata tasks on disposable local paths, never a target.

Only path and expected owner IDs are substituted for the unprivileged fixture.
This qualifies the path contract, not Webmin startup or target readiness.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]


class SetupStateTests(unittest.TestCase):
    def test_native_metadata_acceptance_and_rejection(self):
        source = (ROOT / 'foundation/ansible/webmin-setup-state.yaml').read_text()
        cases = ('absent', 'accepted', 'directory-link', 'log-link',
                 'unsafe-mode', 'hidden-entry', 'empty', 'wrong-owner', 'hardlink')
        for case in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory(prefix='webmin-setup-') as name:
                root = Path(name)
                setup = root / '.webmin'
                log = setup / 'webmin-setup.out'
                if case != 'absent':
                    setup.mkdir(mode=0o755)
                    log.write_text('retained setup output\n')
                    log.chmod(0o644)
                if case == 'directory-link':
                    setup.rename(root / 'original')
                    setup.symlink_to(root / 'original', target_is_directory=True)
                elif case == 'log-link':
                    log.rename(root / 'original-log')
                    log.symlink_to(root / 'original-log')
                elif case == 'unsafe-mode':
                    setup.chmod(0o777)
                elif case == 'hidden-entry':
                    (setup / '.unexpected').write_text('preserve me')
                elif case == 'empty':
                    log.unlink()
                elif case == 'hardlink':
                    os.link(log, root / 'other-link')
                before = {str(p.relative_to(root)): (p.lstat().st_ino, p.lstat().st_mode)
                          for p in root.rglob('*')}
                expected_uid = os.getuid() + (1 if case == 'wrong-owner' else 0)
                text = source.replace('/tmp/.webmin', str(setup))
                text = text.replace('uid == 0', f'uid == {expected_uid}')
                text = text.replace('gid == 0', f'gid == {os.getgid()}')
                tasks = yaml.safe_load(text)
                play = root / 'play.yaml'
                play.write_text(yaml.safe_dump([{'hosts': 'localhost', 'connection': 'local',
                                                'gather_facts': False, 'tasks': tasks}]))
                result = subprocess.run(
                    ['/bin/bash', str(ROOT / 'tests/repository/run-with-ansible-local-temp.sh'),
                     'ansible-playbook', '-i', 'localhost,', str(play)],
                    capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode == 0, case in ('absent', 'accepted', 'hidden-entry', 'empty'),
                                 result.stdout + result.stderr)
                for relative, metadata in before.items():
                    info = (root / relative).lstat()
                    self.assertEqual((info.st_ino, info.st_mode), metadata)
                if case not in ('absent', 'empty'):
                    self.assertEqual(log.read_text(), 'retained setup output\n')


if __name__ == '__main__':
    unittest.main()
