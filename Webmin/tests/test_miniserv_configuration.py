import importlib.util
import os
from pathlib import Path
import tempfile
import subprocess
import sys
import json
import unittest

spec = importlib.util.spec_from_file_location("configuration", Path(__file__).parents[1] / "scripts/configure-miniserv.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class MiniservConfiguration(unittest.TestCase):
    def test_uppercase_svmf_selects_only_its_https_profile(self):
        import yaml
        owner = Path(__file__).parents[1]
        def tasks(name):
            return yaml.safe_load((owner / 'ansible' / (name + '.yaml')).read_text())

        stage = tasks('fleet-https')
        checks = [stage[0], tasks('configure')[0], tasks('inspect-installed')[0], tasks('accept')[1]]
        self.assertTrue(all('ansible.builtin.assert' in task for task in checks))
        content = stage[-2]['ansible.builtin.copy']['content']
        with tempfile.TemporaryDirectory() as directory:
            play = Path(directory) / 'play.yaml'
            for profile, accepted in [('j1-svmf-lan-https', True), ('j1-svpihole0-lan-https', False)]:
                variables = dict(ansible_hostname='J1-SVMF', fleet_server_root=str(owner.parent),
                                 foundation=dict(webmin_access_profile=profile))
                verify = [{'ansible.builtin.set_fact': {'rendered': content}},
                          {'ansible.builtin.assert': {'that': [
                              "(rendered | from_json if rendered is string else rendered).host == 'j1-svmf'"]}}]
                play.write_text(yaml.safe_dump([dict(hosts='localhost', connection='local', gather_facts=False,
                                                      vars=variables, tasks=checks + verify)]))
                result = subprocess.run(['/bin/bash', str(owner.parent / 'tests/repository/run-with-ansible-local-temp.sh'),
                                         'ansible-playbook', '-i', 'localhost,', str(play)],
                                        capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode == 0, accepted, result.stdout + result.stderr)
                if not accepted:
                    self.assertIn('foundation.webmin_access_profile', result.stdout)

    def test_lan_https_recovery_and_drift(self):
        base = b'ssl=1\nlisten=10000\nsession=1\nkeyfile=/preserved\n'
        for host in ('pihole00', 'pihole0'):
            policy = json.loads((Path(__file__).parents[1] / 'configs/profiles' /
                                 f'j1-sv{host}-lan-https.json').read_bytes())
            self.assertEqual(policy['ssl'], '1')
            self.assertEqual(policy['listen'], '')
            candidate = module.render(base, policy)
            self.assertIn(b'keyfile=/preserved', candidate)
            self.assertEqual(module.recovery_bytes(candidate, base, policy), base)
            with self.assertRaises(ValueError):
                module.recovery_bytes(candidate + b'other=changed\n', base, policy)
            with self.assertRaises(ValueError):
                module.render(base + b'ssl=0\n', policy)
            with self.assertRaises(ValueError):
                module.check_https(base.replace(b'session=1', b'session=0'), policy)

    def test_native_ipv6_prerequisite_stops_before_mutation(self):
        import yaml
        owner = Path(__file__).parents[1]
        tasks = yaml.safe_load((owner / 'ansible/configure.yaml').read_text())
        start = next(i for i, task in enumerate(tasks) if task.get('register') == 'fleet_webmin_socket6')
        selected = tasks[start:start + 3]
        helper = next(i for i, task in enumerate(tasks) if task['name'] == 'Install the owner Webmin configuration helper')
        self.assertLess(start + 2, helper)
        argv = selected[0]['ansible.builtin.command']['argv']
        self.assertEqual(argv[:2], ['/usr/bin/perl', '-MSocket6'])
        native = subprocess.run(argv, capture_output=True, text=True, timeout=10)
        with tempfile.TemporaryDirectory(prefix='webmin-ipv6-') as directory:
            marker = Path(directory) / 'would-configure'
            selected = selected + [{'ansible.builtin.copy': {'dest': str(marker), 'content': 'admitted'}}]
            play = Path(directory) / 'play.yaml'
            play.write_text(yaml.safe_dump([{'hosts': 'localhost', 'connection': 'local',
                                            'gather_facts': False, 'tasks': selected}]))
            result = subprocess.run(['/bin/bash', str(owner.parent / 'tests/repository/run-with-ansible-local-temp.sh'),
                                     'ansible-playbook', '-i', 'localhost,', str(play)],
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode == 0, native.returncode == 0, result.stdout + result.stderr)
            self.assertEqual(marker.exists(), native.returncode == 0)
            self.assertIn('exit_code', result.stdout)

    def test_access_profiles_keep_direct_and_loopback_listeners_separate(self):
        import yaml
        owner = Path(__file__).parents[1]
        lan = json.loads((owner / 'configs/profiles/j2-svntp-lan-http.json').read_text())
        loopback = json.loads((owner / 'configs/profiles/ssh-loopback.json').read_text())
        self.assertEqual(lan['bind'], '10.1.0.50')
        self.assertEqual(lan['sockets'], 'fd36:5aa8:6971:1::50:10000')
        self.assertNotIn('127.0.0.1', lan['allow'])
        self.assertNotIn('::1', lan['allow'].split())
        self.assertEqual(loopback['bind'], '127.0.0.1')
        self.assertIn('::1:10000', loopback['sockets'])
        tasks = yaml.safe_load((owner / 'ansible/accept.yaml').read_text())
        listener = next(t['until'] for t in tasks if t.get('register') == 'fleet_webmin_listeners')
        http = next(t['loop'] for t in tasks if t.get('register') == 'fleet_webmin_http')
        # Use Ansible's own expression evaluation, with no SSH or service commands.
        with tempfile.TemporaryDirectory(prefix='webmin-profile-') as directory:
            path = Path(directory) / 'play.yaml'
            plays = []
            for profile, addresses, urls in [
                ('j2-svntp-lan-https', ['10.1.0.50:10000', '[fd36:5aa8:6971:1::50]:10000'],
                 []),
                ('ssh-loopback', ['127.0.0.1:10000', '[::1]:10000'],
                 ['http://127.0.0.1:10000/session_login.cgi', 'http://[::1]:10000/session_login.cgi'])]:
                plays.append({'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                              'vars': {'ansible_hostname': 'example' if profile == 'ssh-loopback' else 'j2-svntp',
                                       'fleet_server_root': str(owner.parent), 'foundation': {'webmin_access_profile': profile},
                                       'fleet_webmin_listeners': {'stdout_lines': ['LISTEN 0 128 ' + a + ' *:*' for a in addresses]},
                                       'actual_urls': http, 'expected_urls': urls},
                              'tasks': tasks[1:4] + [{'ansible.builtin.assert': {'that': [listener, 'actual_urls == expected_urls' if urls else "fleet_webmin_expected.ssl == '1'"]}}]})
            path.write_text(yaml.safe_dump(plays))
            result = subprocess.run(['/bin/bash', str(owner.parent / 'tests/repository/run-with-ansible-local-temp.sh'),
                                     'ansible-playbook', '-i', 'localhost,', str(path)],
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_generated_handlers_and_root_bin_are_valid_continuation_state(self):
        from unittest.mock import patch
        from types import SimpleNamespace
        import stat
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'config'
            generated = b"error_handler_401=/theme/401.cgi\nerror_handler_403=/theme/403.cgi\nerror_handler_404=/theme/404.cgi\n"
            path.write_bytes(b"ssl=0\n" + generated)
            # Metadata contract observed on V4: root:bin, 0600, regular file.
            info = SimpleNamespace(st_mode=stat.S_IFREG | 0o600, st_uid=0, st_gid=2,
                                   st_size=path.stat().st_size, st_nlink=1)
            with patch.object(module.os, 'geteuid', return_value=0), patch.object(Path, 'stat', return_value=info):
                report = module.verify(path, {'ssl': '0'})
                self.assertEqual(report['gid'], 2)
                self.assertTrue(report['managed_settings_match'])
                with self.assertRaisesRegex(ValueError, 'managed Webmin settings differ'):
                    module.verify(path, {'ssl': '1'})
                info.st_mode = stat.S_IFREG | 0o620
                with self.assertRaisesRegex(ValueError, 'unsafe configuration'):
                    module.verify(path, {'ssl': '0'})
            self.assertEqual(module.render(path.read_bytes(), {'ssl': '0'}), generated + b"ssl=0\n")
            self.assertEqual(path.read_bytes(), b"ssl=0\n" + generated)

    def test_verify_inline_policy_reports_metadata_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'config'
            path.write_text('collect_pkgs=0\napplication_setting=retained\n')
            path.chmod(0o600)
            before = path.stat()
            result = subprocess.run([sys.executable, str(Path(__file__).parents[1] / 'scripts/configure-miniserv.py'),
                                     '--config', str(path), '--policy-json', '{"collect_pkgs":"0"}', '--verify'],
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads(result.stdout)['managed_settings_match'])
            self.assertEqual((before.st_ino, before.st_mtime_ns), (path.stat().st_ino, path.stat().st_mtime_ns))

    def test_installed_owner_tasks_verify_managed_keys_without_publication(self):
        import yaml
        owner = Path(__file__).parents[1]
        tasks = yaml.safe_load((owner / 'ansible/inspect-installed.yaml').read_text())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshots = {}
            for item in tasks[1]['loop']:
                policy_name = 'j2-svntp-lan-http.json' if 'miniserv' in item['path'] else 'system-status-small-host.json'
                policy = json.loads((owner / 'configs/profiles' / policy_name).read_text())
                target = root / policy_name
                target.write_bytes(module.render(b'error_handler_401=/theme/401.cgi\n', policy))
                target.chmod(0o600)
                snapshots[target] = (target.read_bytes(), target.stat().st_ino)
                item['path'] = str(target)
            play = root / 'play.yaml'
            play.write_text(yaml.safe_dump([{'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                                            'vars': {'fleet_server_root': str(owner.parent), 'ansible_hostname': 'j2-svntp',
                                                     'foundation': {'webmin_access_profile': 'j2-svntp-lan-http'}},
                                            'tasks': tasks}]))
            result = subprocess.run(['/bin/bash', str(owner.parent / 'tests/repository/run-with-ansible-local-temp.sh'),
                                     'ansible-playbook', '-i', 'localhost,', str(play)],
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for target, before in snapshots.items():
                self.assertEqual((target.read_bytes(), target.stat().st_ino), before)

    def test_preserves_unmanaged_keys_and_replaces_once(self):
        self.assertEqual(module.render(b"port=10000\nroot=/usr/share/webmin\nssl=1\n", {"ssl": "0"}),
                         b"port=10000\nroot=/usr/share/webmin\nssl=0\n")

    def test_duplicate_managed_setting_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            module.render(b"bind=0.0.0.0\nbind=127.0.0.1\n", {"bind": "127.0.0.1"})

    def test_multiline_policy_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid"):
            module.render(b"ssl=1\n", {"ssl": "0\nbind=0.0.0.0"})

    def test_atomic_configuration_preserves_mode_and_other_options(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "miniserv.conf"
            path.write_bytes(b"root=/usr/share/webmin\nssl=1\n")
            path.chmod(0o600)
            module.configure(path, {"ssl": "0"})
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(path.read_bytes(), b"root=/usr/share/webmin\nssl=0\n")
            self.assertEqual(list(path.parent.glob(".miniserv-*")), [])

    def test_symlink_rejected_without_changing_referent(self):
        with tempfile.TemporaryDirectory() as directory:
            real = Path(directory) / "real"
            real.write_bytes(b"ssl=1\n")
            path = Path(directory) / "miniserv.conf"
            path.symlink_to(real)
            with self.assertRaisesRegex(ValueError, "symlink"):
                module.configure(path, {"ssl": "0"})
            self.assertEqual(real.read_bytes(), b"ssl=1\n")

    def test_module_profile_preserves_other_collection_and_temperature_options(self):
        raw = b"collect_interval=5\ncollect_pkgs=1\ncollect_notemp=1\n"
        result = module.render(raw, {"collect_pkgs": "0"})
        self.assertIn(b"collect_interval=5\n", result)
        self.assertIn(b"collect_notemp=1\n", result)
        self.assertEqual(result.count(b"collect_pkgs="), 1)
        self.assertIn(b"collect_pkgs=0\n", result)

    def test_verify_cli_is_read_only_and_rejects_missing_or_duplicate_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config"
            policy = Path(directory) / "policy.json"
            policy.write_text(json.dumps({"collect_pkgs": "0"}))
            for raw, expected in [(b"collect_pkgs=0\n", 0),
                                  (b"collect_interval=5\n", 1),
                                  (b"collect_pkgs=0\ncollect_pkgs=0\n", 1)]:
                config.write_bytes(raw)
                before = config.stat().st_mtime_ns
                result = subprocess.run([sys.executable, "-B", str(Path(module.__file__)),
                                         "--config", str(config), "--policy", str(policy), "--verify"],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, expected)
                self.assertEqual(config.read_bytes(), raw)
                self.assertEqual(config.stat().st_mtime_ns, before)

    def test_reviewed_lan_profile_applies_and_verifies_preserving_unmanaged_settings(self):
        # Real configuration helper/CLI, not a substitute miniserv parser.
        owner = Path(__file__).parents[1]
        policy_path = owner / 'configs/profiles/j2-svntp-lan-http.json'
        policy = json.loads(policy_path.read_text())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'miniserv.conf'
            original = b'root=/usr/share/webmin\nssl=1\nbind=127.0.0.1\n'
            path.write_bytes(original); path.chmod(0o600)
            module.configure(path, policy)
            result = subprocess.run([sys.executable, str(owner/'scripts/configure-miniserv.py'),
                                     '--config', str(path), '--policy', str(policy_path), '--verify'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(b'root=/usr/share/webmin\n', path.read_bytes())
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)



if __name__ == "__main__":
    unittest.main()
