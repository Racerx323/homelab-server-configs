"""Exercise finish-phase decisions and failure retention, not native host capacity."""
import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import yaml

OWNER = Path(__file__).resolve().parents[1]


class BrowserAcceptance(unittest.TestCase):
    def test_confirmations_continuity_and_failed_measurement(self):
        source = yaml.safe_load((OWNER / 'ansible/browser-accept.yaml').read_text())
        block = next(t for t in source if 'block' in t)
        self.assertEqual(sum(t.get('ansible.builtin.import_tasks') == 'accept.yaml' for t in block['block']), 1)
        # Native service/HTTP checks belong to accept.yaml; this test exercises
        # the actual finish gates and receipt writer with controlled results.
        service = ['MainPID=10', 'ActiveEnterTimestampMonotonic=100', 'NRestarts=0']
        profiles = {'pihole00': 'j1-svpihole00', 'pihole0': 'j1-svpihole0', 'ntp1': 'j2-svntp1',
                    'svmf': 'J1-SVMF', 'j2-svpi4mf': 'j2-svpi4mf', 'ntp': 'j2-svntp'}
        for case in [*profiles, 'login_only', 'restarted', 'measurement_failed', 'transport_failed']:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                baseline = root / 'baseline.json'
                baseline.write_text(json.dumps({'host': 'j2-svntp', 'webmin_boot_id': 'boot-a',
                                                'webmin_service': service}))
                tasks = copy.deepcopy(source)
                selected = next(t for t in tasks if 'block' in t)
                native_index = next(i for i, t in enumerate(selected['block']) if t.get('ansible.builtin.import_tasks') == 'accept.yaml')
                selected['block'][native_index] = ({'ansible.builtin.fail': {'msg': 'native measurement failed'}}
                                       if case == 'measurement_failed' else
                                       {'ansible.builtin.debug': {'msg': 'controlled native result'}})
                # Test receipt/control decisions only; native transport is tested separately.
                transport_task = next(t for t in selected['block'] if t.get('register') == 'fleet_webmin_transport_command')
                transport_task.clear()
                transport_task.update({'ansible.builtin.set_fact': {'fleet_webmin_transport_command': {'rc': 1 if case == 'transport_failed' else 0, 'stdout': json.dumps({'accepted': case != 'transport_failed'})}}})
                observed = service if case != 'restarted' else [
                    'MainPID=11', 'ActiveEnterTimestampMonotonic=200', 'NRestarts=0']
                variables = {'ansible_hostname': 'j2-svntp', 'webmin_browser_baseline_file': str(baseline),
                             'operation_evidence_directory': str(root), 'fleet_server_root': str(OWNER.parent),
                             'foundation': {'webmin_access_profile': 'j2-svntp-lan-https'},
                             'webmin_browser_confirmation': {'hostname_dashboard_loaded': True, 'url': 'https://ntp.local.theama.co:10000/',
                                                             'normal_refresh_without_rejection': case != 'login_only'},
                             'fleet_webmin_boot': {'stdout': 'boot-a'},
                             'fleet_webmin_unit': {'stdout_lines': observed},
                             'fleet_webmin_cgroup': {'stdout': '{}'}}
                if case in profiles:
                    host = profiles[case]
                    variables['ansible_hostname'] = host
                    variables['foundation']['webmin_access_profile'] = host.lower() + '-lan-https'
                    variables['webmin_browser_confirmation']['url'] = 'https://' + case + '.local.theama.co:10000/'
                    record = json.loads(baseline.read_bytes())
                    record['host'] = host
                    baseline.write_text(json.dumps(record))
                play = root / 'play.yaml'
                play.write_text(yaml.safe_dump([{'hosts': 'localhost', 'connection': 'local',
                                                'gather_facts': False, 'vars': variables, 'tasks': tasks}]))
                result = subprocess.run(['/bin/bash', str(OWNER.parent / 'tests/repository/run-with-ansible-local-temp.sh'),
                                         'ansible-playbook', '-i', 'localhost,', str(play)],
                                        capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode == 0, case in profiles, result.stdout + result.stderr)
                receipt = root / 'webmin-browser-acceptance.json'
                if case == 'login_only':
                    self.assertFalse(receipt.exists())
                else:
                    self.assertEqual(json.loads(receipt.read_text())['accepted'], case in profiles)


if __name__ == '__main__':
    unittest.main()
