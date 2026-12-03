"""Check task wiring and recorded-state decisions; never claim native startup."""
from pathlib import Path
import subprocess
import tempfile
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[2]


class StartContract(unittest.TestCase):
    def test_shared_transition_and_containment(self):
        fresh = yaml.safe_load((ROOT / 'foundation/ansible/configure.yaml').read_text())
        imports = [task.get('ansible.builtin.import_tasks', '') for task in fresh]
        self.assertEqual(sum(path.endswith('/Webmin/ansible/configure.yaml') for path in imports), 1)
        self.assertIn('webmin-setup-state.yaml', imports)
        self.assertIn('accept.yaml', imports)
        acceptance = yaml.safe_load((ROOT / 'foundation/ansible/accept.yaml').read_text())
        self.assertEqual(sum(task.get('ansible.builtin.import_tasks', '').endswith('/Webmin/ansible/accept.yaml')
                             for task in acceptance), 1)
        self.assertIn('webmin_browser_accepted', yaml.safe_dump(acceptance))
        configure = yaml.safe_load((ROOT / 'Webmin/ansible/configure.yaml').read_text())
        self.assertEqual(configure[-1]['ansible.builtin.import_tasks'], 'start.yaml')
        play = yaml.safe_load((ROOT / 'foundation/ansible/correct-webmin.yaml').read_text())[0]
        transition = next(task for task in play['tasks'] if 'block' in task)
        self.assertTrue(transition['block'][0]['ansible.builtin.import_tasks'].endswith('/Webmin/ansible/configure.yaml'))
        self.assertTrue(transition['rescue'][0]['ansible.builtin.import_tasks'].endswith('/foundation/ansible/contain.yaml'))
        self.assertNotIn('reset-failed', yaml.safe_dump(play))
        self.assertNotIn('.local-evidence', yaml.safe_dump(play))
        start = yaml.safe_load((ROOT / 'Webmin/ansible/start.yaml').read_text())
        self.assertIn('ansible.builtin.systemd_service', start[0])
        reset = next(task for task in start if task.get('ansible.builtin.command', {}).get('argv', [])[:2] == ['systemctl', 'reset-failed'])
        self.assertNotIn('failed_when', reset)  # Never suppress an actual reset failure.
        permit = next(i for i, task in enumerate(start) if task.get('ansible.builtin.copy', {}).get('dest') == '/etc/webmin/.installation-accepted')
        self.assertLess(start.index(reset), permit)

    def test_actual_ansible_predicates_for_stopped_and_failed_states(self):
        source = yaml.safe_load((ROOT / 'Webmin/ansible/start.yaml').read_text())
        admission = next(task for task in source if 'ansible.builtin.assert' in task)
        reset = next(task for task in source if 'when' in task)
        # Decisions only: inactive/zero matches retained closeout. Failed/nonzero
        # and missing-unit are explicit negative/conditional inputs, not host proof.
        cases = [('loaded', 'inactive', '0', True, False),
                 ('loaded', 'failed', '2', True, True),
                 ('not-found', 'inactive', '0', False, False)]
        with tempfile.TemporaryDirectory(prefix='webmin-start-contract-') as directory:
            for load, active, count, admitted, should_reset in cases:
                lines = [f'LoadState={load}', f'ActiveState={active}', f'NRestarts={count}']
                play = [{'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                         'vars': {'fleet_webmin_before_start': {'rc': 0, 'stdout': '\n'.join(lines), 'stdout_lines': lines}},
                         'tasks': [admission, {'ansible.builtin.assert': {'that': [reset['when'] if should_reset else 'not (' + reset['when'] + ')']}}]}]
                path = Path(directory) / 'check.yaml'
                path.write_text(yaml.safe_dump(play))
                result = subprocess.run(['/bin/bash', str(ROOT / 'tests/repository/run-with-ansible-local-temp.sh'),
                                         'ansible-playbook', '-i', 'localhost,', str(path)], capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode == 0, admitted, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
