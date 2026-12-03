#!/usr/bin/python3
"""Check the actual pre-start predicate; fixtures do not prove host enforcement."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('admission', Path(__file__).parents[1] / 'scripts/check-service-resources.py')
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class AdmissionTests(unittest.TestCase):
    def test_limits_and_missing_native_accounting(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            group = root / 'webmin.service'
            group.mkdir()
            membership = root / 'membership'
            membership.write_text('0::/webmin.service\n')
            values = {'memory.high': '134217728', 'memory.max': '201326592',
                      'memory.swap.max': '0', 'memory.current': '1000',
                      'memory.peak': '2000', 'memory.events': 'oom_kill 0\n'}
            for name, value in values.items():
                (group / name).write_text(value)
            self.assertTrue(m.check(root, membership)['accepted'])
            (group / 'memory.peak').unlink()
            failure = m.check(root, membership)
            self.assertFalse(failure['accepted'])
            self.assertEqual(failure['observed']['memory.max'], '201326592')
            self.assertIn('memory.peak', failure['error'])
            (group / 'memory.peak').write_text('2000')
            (group / 'memory.max').write_text('max')
            self.assertFalse(m.check(root, membership)['accepted'])

    def test_uncapped_host_policy_rejects_retained_cap_and_oom(self):
        import json
        policies = json.loads((Path(__file__).parents[1] / 'configs/resource-profiles.json').read_text())
        selected = policies['uncapped']
        expected = {'memory.high': selected['high'], 'memory.max': selected['max'],
                    'memory.swap.max': selected['swap_max']}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            group = root / 'webmin.service'
            group.mkdir()
            membership = root / 'membership'
            membership.write_text('0::/webmin.service\n')
            values = dict(expected, **{'memory.current': '175120384', 'memory.peak': '175120384',
                                     'memory.events': 'oom_kill 0\n'})
            for name, value in values.items():
                (group / name).write_text(value)
            self.assertTrue(m.check(root, membership, expected)['accepted'])
            (group / 'memory.max').write_text('201326592')
            self.assertFalse(m.check(root, membership, expected)['accepted'])
            (group / 'memory.max').write_text('max')
            (group / 'memory.events').write_text('oom_kill 1\n')
            self.assertFalse(m.check(root, membership, expected)['accepted'])
            self.assertEqual(policies['small-host']['max'], '201326592')

    def test_actual_guard_renders_both_host_policies(self):
        import subprocess
        import yaml
        owner = Path(__file__).parents[1]
        policy = yaml.safe_load((owner / 'ansible/resource-policy.yaml').read_text())
        guard = yaml.safe_load((owner / 'ansible/resource-guard.yaml').read_text())
        content = next(t['ansible.builtin.copy']['content'] for t in guard
                       if 'content' in t.get('ansible.builtin.copy', {}))
        acceptance = yaml.safe_load((owner / 'ansible/accept.yaml').read_text())
        unit_check = next(t for t in acceptance if t.get('name') == 'Require healthy Webmin operation with the selected memory policy')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            plays = []
            for host, memory_mb in [('boundary-small', 1024), ('boundary-large', 1025)]:
                plays.append({'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                              'vars': {'ansible_hostname': 'same-host', 'ansible_memtotal_mb': memory_mb, 'fleet_server_root': str(owner.parent),
                                       'fleet_webmin_unit': {'stdout_lines': ['ActiveState=active', 'SubState=running', 'NRestarts=0'] +
                                           (['MemoryHigh=infinity', 'MemoryMax=infinity', 'MemorySwapMax=infinity'] if memory_mb > 1024
                                            else ['MemoryHigh=134217728', 'MemoryMax=201326592', 'MemorySwapMax=0'])}},
                              'tasks': policy + [unit_check] + [{'ansible.builtin.copy': {
                                  'dest': str(root / host), 'content': content}}]})
            play = root / 'play.yaml'
            play.write_text(yaml.safe_dump(plays))
            result = subprocess.run(['/bin/bash', str(owner.parent / 'tests/repository/run-with-ansible-local-temp.sh'),
                                     'ansible-playbook', '-i', 'localhost,', str(play)],
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for host, high, maximum, swap in [('boundary-large', 'infinity', 'infinity', 'infinity'),
                                              ('boundary-small', '134217728', '201326592', '0')]:
                rendered = (root / host).read_text()
                for name, value in [('MemoryHigh', high), ('MemoryMax', maximum), ('MemorySwapMax', swap)]:
                    self.assertIn(name + '=' + value, rendered)
                self.assertIn('--memory-max=' + ('max' if maximum == 'infinity' else maximum), rendered)


if __name__ == '__main__':
    unittest.main()
