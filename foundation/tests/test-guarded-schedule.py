#!/usr/bin/env python3
"""Render the real owner schedule task without installing or invoking a job."""
import fcntl
from pathlib import Path
import subprocess
import tempfile
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[2]


class ScheduleTests(unittest.TestCase):
    def test_real_schedule_expression_preserves_transport_and_lock(self):
        tasks = yaml.safe_load((ROOT / 'Needrestart/ansible/enable-schedule.yaml').read_text())
        task = next(t for t in tasks if t['name'] == 'Enable the owner daily schedule with a bounded scan scope')
        with tempfile.TemporaryDirectory(prefix='guarded-schedule-') as name:
            directory = Path(name)
            copy = task['ansible.builtin.copy']
            output = directory / 'cron'
            producer = next(t['ansible.builtin.copy'] for t in tasks
                            if t.get('ansible.builtin.copy', {}).get('dest') == '/usr/local/sbin/needrestart.sh')
            reporter = directory / 'needrestart.sh'
            render_tasks = [{'ansible.builtin.copy': {
                'content': producer['content'], 'validate': producer['validate'],
                'dest': str(reporter), 'mode': '0700'}}]
            for record in (False, True):
                destination = directory / 'cron-ntp' if record else output
                variables = dict(task['vars'])
                if record:
                    variables['ntp_record_reporting_success'] = True
                render_tasks.append({'vars': variables, 'ansible.builtin.copy': {
                    'content': copy['content'], 'dest': str(destination), 'mode': '0600'}})
            play = [{'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                     'vars': {'fleet_server_root': str(ROOT)}, 'tasks': render_tasks}]
            path = directory / 'render.yaml'
            path.write_text(yaml.safe_dump(play))
            run = subprocess.run(['/bin/bash', str(ROOT / 'tests/repository/run-with-ansible-local-temp.sh'),
                                  'ansible-playbook', '-i', 'localhost,', str(path)],
                                 cwd=ROOT, capture_output=True, text=True, timeout=60)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            template = (ROOT / 'Needrestart/scripts/needrestart.sh').read_bytes()
            marker = b'RECIPIENT="${RECIPIENT:-}"\n'
            self.assertEqual(template.count(marker), 1)
            self.assertEqual(reporter.read_bytes(), template.replace(marker, b'RECIPIENT=notify@mailrise.xyz\n'))
            text = output.read_text()
            self.assertIn('30 5 * * * root ', text)
            self.assertIn('/usr/bin/flock -n /run/lock/needrestart-check.lock', text)
            self.assertIn('observe-needrestart.py --guard --producer 2>&1', text)
            self.assertIn('RECIPIENT=notify@mailrise.xyz', text)
            self.assertIn('MAILTO=notify.failure@mailrise.xyz', text)
            self.assertNotIn('systemd-run --scope', text)
            self.assertNotIn('ntp-maintenance-success', text)
            ntp = (directory / 'cron-ntp').read_text()
            guard = task['vars']['guarded_scan']
            self.assertEqual(ntp, text.replace(guard, "/bin/sh -c '" + guard +
                " && /usr/bin/python3 -I -B /usr/local/libexec/ntp-maintenance-success.py reporting'"))
            self.assertIn('470s', text)
            self.assertIn('exit "$needrestart_cron_status"', text)

            lock = directory / 'scan.lock'
            invoked = directory / 'guard-started'
            command = next(line.split(None, 6)[6] for line in text.splitlines()
                           if line.startswith('30 5 ')).replace('\\%', '%')
            self.assertEqual(command.count(guard), 1)
            self.assertEqual(command.count('/run/lock/needrestart-check.lock'), 1)
            command = command.replace(guard, '/usr/bin/touch ' + str(invoked))
            command = command.replace('/run/lock/needrestart-check.lock', str(lock))
            with lock.open('w') as handle:
                fcntl.flock(handle, fcntl.LOCK_EX)
                blocked = subprocess.run(['/bin/bash', '-c', command], capture_output=True, text=True, timeout=5)
            self.assertEqual(blocked.returncode, 1)
            self.assertIn('lock may already be held', blocked.stdout)
            self.assertFalse(invoked.exists())
            subprocess.run(['/bin/bash', '-c', command], check=True, timeout=5)
            self.assertTrue(invoked.exists())


class ReporterTests(unittest.TestCase):
    def test_quiet_actionable_and_failed_scans(self):
        template = (ROOT / 'Needrestart/scripts/needrestart.sh').read_text()
        for scan, expected, status in [
            ('echo "NEEDRESTART-KSTA: 1"', None, 0),
            ('echo "NEEDRESTART-KSTA: 1"; echo "NEEDRESTART-SVC: example.service"', 'notify@mailrise.xyz', 0),
            ('echo "scan failed"; exit 7', 'notify.failure@mailrise.xyz', 7),
        ]:
            with self.subTest(scan=scan), tempfile.TemporaryDirectory() as name:
                root = Path(name)
                scanner = root / 'scanner'
                sender = root / 'sendmail'
                message = root / 'message'
                scanner.write_text('#!/bin/sh\n' + scan + '\n')
                sender.write_text('#!/bin/sh\nset -C\ncat > "$MESSAGE"\n')
                scanner.chmod(0o700)
                sender.chmod(0o700)
                script = template
                for original, replacement in [('/usr/sbin/sendmail', str(sender)),
                                              ('/usr/sbin/needrestart', str(scanner)),
                                              ('if ((EUID != 0)); then', 'if false; then')]:
                    self.assertIn(original, script)
                    script = script.replace(original, replacement)
                result = subprocess.run(['/bin/bash'], input=script, text=True, capture_output=True,
                                        env={'MESSAGE': str(message), 'RECIPIENT': 'notify@mailrise.xyz'},
                                        timeout=10)
                self.assertEqual(result.returncode, status, result.stderr)
                if expected is None:
                    self.assertFalse(message.exists())
                else:
                    self.assertIn('To: ' + expected + '\n', message.read_text())
                    self.assertIn('example.service' if status == 0 else 'scan failed', message.read_text())


class TrialCommandTests(unittest.TestCase):
    def test_real_default_and_trial_command_rendering(self):
        tasks = yaml.safe_load((ROOT / 'foundation/ansible/guarded-scan.yaml').read_text())
        select = next(t for t in tasks if 'ansible.builtin.set_fact' in t)
        for trial in (False, True):
            with self.subTest(trial=trial), tempfile.TemporaryDirectory(prefix='guarded-trial-') as name:
                root = Path(name); output = root / 'argv.json'
                variables = {'fleet_scan_directory': {'path': '/run/fixture-output'}}
                if trial:
                    variables.update(fleet_scan_trial={}, fleet_scan_input_directory={'path': '/run/fixture-input'})
                play = [{'hosts': 'localhost', 'connection': 'local', 'gather_facts': False, 'vars': variables,
                         'tasks': [select, {'ansible.builtin.copy': {'content': '{{ fleet_scan_command | to_json }}',
                         'dest': str(output), 'mode': '0600'}}]}]
                path = root / 'render.yaml'; path.write_text(yaml.safe_dump(play))
                run = subprocess.run(['/bin/bash', str(ROOT / 'tests/repository/run-with-ansible-local-temp.sh'),
                                      'ansible-playbook', '-i', 'localhost,', str(path)],
                                     cwd=ROOT, capture_output=True, text=True, timeout=60)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                import json
                argv = json.loads(output.read_text())
                self.assertIn('/run/fixture-output', argv)
                if trial:
                    self.assertIn('/run/fixture-input/observe-needrestart.py', argv)
                    self.assertEqual(argv[-2:], ['--trial-profile', '/run/fixture-input/trial-profile.json'])
                    self.assertIn('675s', argv)
                else:
                    self.assertIn('/usr/local/libexec/fleet/observe-needrestart.py', argv)
                    self.assertNotIn('--trial-profile', argv)
                    self.assertIn('160s', argv)


if __name__ == '__main__':
    unittest.main()
