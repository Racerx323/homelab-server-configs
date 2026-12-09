#!/usr/bin/env python3
"""Exercise the real mail-route tasks with open terminal stdin and a pipe reader.

This proves Ansible input, deadline and receipt handling, not SMTP delivery.
"""
import copy
import json
import os
from pathlib import Path
import pty
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]


class MailRouteTests(unittest.TestCase):
    def test_resume_policy_absence_is_safe_but_foreign_policy_is_preserved(self):
        tasks = yaml.safe_load((ROOT / 'foundation/ansible/configure.yaml').read_text())
        start = next(i for i, t in enumerate(tasks) if t.get('register') == 'fleet_owned_policy')
        for foreign in (False, True):
            with self.subTest(foreign=foreign), tempfile.TemporaryDirectory(prefix='foundation-policy-') as name:
                root = Path(name)
                policy = root / 'policy-rc.d'
                if foreign:
                    policy.write_text('foreign policy\n')
                selected = copy.deepcopy(tasks[start:start + 3])
                selected[0]['ansible.builtin.stat']['path'] = str(policy)
                selected[2]['ansible.builtin.file']['path'] = str(policy)
                play = [{'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                         'vars': {'fleet_server_root': str(ROOT)}, 'tasks': selected}]
                path = root / 'play.yaml'
                path.write_text(yaml.safe_dump(play))
                result = subprocess.run(['/bin/bash', str(ROOT / 'tests/repository/run-with-ansible-local-temp.sh'),
                                         'ansible-playbook', '-i', 'localhost,', str(path)],
                                        capture_output=True, text=True, timeout=45)
                if foreign:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(policy.read_text(), 'foreign policy\n')
                else:
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertFalse(policy.exists())

    def run_route(self, hang=False):
        tasks = yaml.safe_load((ROOT / 'foundation/ansible/configure.yaml').read_text())
        start = next(i for i, t in enumerate(tasks) if t.get('register') == 'fleet_mail_route')
        selected = copy.deepcopy(tasks[start:start + 3])
        argv = selected[0]['ansible.builtin.command']['argv']
        self.assertEqual(argv[:4], ['/usr/bin/timeout', '--signal=TERM', '--kill-after=2s', '10s'])
        self.assertEqual(argv[4:], ['/usr/bin/msmtp', '--file=/etc/msmtprc', '--account=default', '--pretend', 'notify@mailrise.xyz', 'notify.failure@mailrise.xyz'])
        program = ('import time; print("partial", flush=True); time.sleep(30)' if hang else
                   'import sys; assert sys.stdin.read() == "\\n"; print("host = mailrise.local.theama.co\\nport = 8025\\nfrom = node@local.theama.co\\nauth = none\\ntls = off")')
        selected[0]['ansible.builtin.command']['argv'] = argv[:4] + [sys.executable, '-c', program]
        with tempfile.TemporaryDirectory(prefix='mail-route-test-') as name:
            directory = Path(name)
            play = [{'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                     'vars': {'ansible_hostname': 'node', 'operation_evidence_directory': str(directory)}, 'tasks': selected}]
            path = directory / 'play.yaml'
            path.write_text(yaml.safe_dump(play))
            master, slave = pty.openpty()
            try:
                result = subprocess.run(['/bin/bash', str(ROOT / 'tests/repository/run-with-ansible-local-temp.sh'),
                                         'ansible-playbook', '-i', 'localhost,', str(path)],
                                        stdin=slave, capture_output=True, text=True, timeout=45)
            finally:
                os.close(slave)
                os.close(master)
            receipt = json.loads((directory / 'mail-route-foundation-configured.json').read_text())
            return result, receipt

    def test_open_terminal_gets_explicit_input_and_eof(self):
        result, receipt = self.run_route()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(receipt['exit_code'], 0)
        self.assertTrue(all(receipt[key] for key in ['sender_matches', 'host_matches', 'port_matches', 'auth_disabled', 'tls_disabled']))
        self.assertFalse(receipt['messages_sent'])

    def test_stalled_command_retains_failure_before_assertion(self):
        result, receipt = self.run_route(hang=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(receipt['exit_code'], 124)
        self.assertFalse(receipt['host_matches'])
        self.assertFalse(receipt['messages_sent'])


if __name__ == '__main__':
    unittest.main()
