#!/usr/bin/env python3
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/package-roots.py'
spec = importlib.util.spec_from_file_location('package_roots', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PackageRootsTests(unittest.TestCase):
    def test_prepare_publishes_the_resolved_roots(self):
        import copy
        import os
        import tempfile
        import yaml
        root = SCRIPT.parents[2]
        tasks = yaml.safe_load((root / 'foundation/ansible/prepare.yaml').read_text())
        with tempfile.TemporaryDirectory(prefix='foundation-roots-') as directory:
            selected = copy.deepcopy(tasks[:3] + [tasks[-1]])
            selected[1]['ansible.builtin.import_tasks'] = str(root / 'foundation/ansible/nvme-inventory.yaml')
            selected[-1]['ansible.builtin.copy']['owner'] = str(os.getuid())
            selected[-1]['ansible.builtin.copy']['group'] = str(os.getgid())
            play = Path(directory) / 'play.yaml'
            for host, hostname, extra in [('j2-svntp', 'j2-svntp', []), ('pihole0', 'j1-svpihole0', ['smartmontools'])]:
                with self.subTest(host=host):
                    play.write_text(yaml.safe_dump([{
                        'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                        'vars': {'fleet_server_root': str(root), 'ansible_hostname': hostname,
                                 'foundation': {'inventory_key': host, 'package_roots': ['webmin=2.680'],
                                                'work_directory': directory}},
                        'tasks': selected}]))
                    result = subprocess.run(['/bin/bash', str(root / 'tests/repository/run-with-ansible-local-temp.sh'),
                        'ansible-playbook', '-i', 'localhost,', str(play)], capture_output=True, text=True, timeout=60)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual((Path(directory) / 'package-roots.txt').read_text().splitlines(),
                                     ['webmin=2.680', 'libsocket6-perl', 'git'] + extra)

    def test_netdata_is_explicit_and_preserves_reviewed_pins(self):
        self.assertEqual(module.package_roots(['msmtp']), ['msmtp'])
        self.assertEqual(module.package_roots(['msmtp'], netdata=True), ['msmtp', 'netdata'])
        pinned = ['netdata:arm64=1.2.3']
        self.assertEqual(module.package_roots(pinned, netdata=True), pinned)

    def test_nvme_preserves_an_explicit_pin(self):
        roots = ['smartmontools:arm64=7.5-2~bpo13+1']
        self.assertEqual(module.package_roots(roots, nvme=True), roots)

    def test_webmin_closure_explicitly_includes_ipv6_dependency(self):
        result = subprocess.run([sys.executable, str(SCRIPT), 'webmin=2.680', 'msmtp'],
                                capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout.splitlines(), ['webmin=2.680', 'msmtp', 'libsocket6-perl'])

    def test_pins_are_preserved_without_duplicate_dependency(self):
        roots = ['webmin=2.680', 'libsocket6-perl:arm64=0.29-3', 'webmin=2.680']
        self.assertEqual(module.package_roots(roots), roots[:2])
        self.assertEqual(module.package_roots(['msmtp']), ['msmtp'])
        self.assertEqual(module.package_roots(['git:arm64=1:2.47.3'], ntp_host=True), ['git:arm64=1:2.47.3'])

    def test_invalid_or_conflicting_roots_fail_without_partial_output(self):
        for roots in [['webmin=2.680', 'webmin=2.681'], ['--allow-unauthenticated'], ['webmin\nfoo']]:
            with self.subTest(roots=roots):
                result = subprocess.run([sys.executable, str(SCRIPT), *roots], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main()
