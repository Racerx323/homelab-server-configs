#!/usr/bin/env python3
"""Prove the shared APT config resolves cached archives, without installing."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from jinja2 import Environment, StrictUndefined, UndefinedError

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / 'foundation/templates/apt-install.conf.j2'


def render(values):
    return Environment(undefined=StrictUndefined).from_string(TEMPLATE.read_text()).render(foundation=values)


class ArchiveCacheTests(unittest.TestCase):
    def test_cache_is_required(self):
        with self.assertRaises(UndefinedError):
            render({'work_directory': '/var/lib/example'})

    def test_native_acquisition_uses_shared_cache(self):
        with tempfile.TemporaryDirectory(prefix='foundation-cache-') as name:
            root = Path(name)
            cache = root / 'archives'
            cache.mkdir()
            (cache / 'partial').mkdir()
            empty = root / 'wrong-cache'
            empty.mkdir()
            (empty / 'partial').mkdir()
            package = root / 'package'
            (package / 'DEBIAN').mkdir(parents=True)
            (package / 'DEBIAN').chmod(0o755)
            (package / 'DEBIAN/control').write_text(
                'Package: fleet-cache-test\nVersion: 1.0\nArchitecture: all\n'
                'Maintainer: Test <test@example.invalid>\nDescription: offline acquisition test\n')
            (package / 'DEBIAN/control').chmod(0o644)
            archive = cache / 'fleet-cache-test_1.0_all.deb'
            built = subprocess.run(['dpkg-deb', '--build', str(package), str(archive)],
                                   capture_output=True, text=True, timeout=15)
            self.assertEqual(built.returncode, 0, built.stdout + built.stderr)
            (root / 'status').write_text('')
            (root / 'empty.conf').write_text('')
            (root / 'empty-parts').mkdir()
            (root / 'lists/partial').mkdir(parents=True)
            config = root / 'apt.conf'
            base = ('Dir::State::status "' + str(root / 'status') + '";\n'
                    'Dir::State::lists "' + str(root / 'lists') + '";\n'
                    'Dir::Etc::sourcelist "' + str(root / 'empty.conf') + '";\n'
                    'Dir::Etc::sourceparts "' + str(root / 'empty-parts') + '";\n'
                    'Dir::Etc::parts "' + str(root / 'empty-parts') + '";\n'
                    'Dir::Etc::main "' + str(root / 'empty.conf') + '";\n'
                    'Dir::Cache::pkgcache "' + str(root / 'pkgcache.bin') + '";\n'
                    'Dir::Cache::srcpkgcache "' + str(root / 'srcpkgcache.bin') + '";\n'
                    'Dir::Cache::archives "' + str(empty) + '";\n'
                    'Debug::NoLocking "true";\n')
            command = ['apt-get', '--download-only', '--no-download', '--yes',
                       '--no-remove', '--no-install-recommends', 'install', str(archive)]
            env = dict(os.environ, APT_CONFIG=str(config), LC_ALL='C')
            config.write_text(base)
            before = subprocess.check_output(['apt-config', 'shell', 'CACHE', 'Dir::Cache::archives/d'],
                                             env=env, text=True)
            self.assertIn(str(empty), before)
            config.write_text(base + render({'archive_cache': str(cache), 'work_directory': str(root)}))
            effective = subprocess.check_output(['apt-config', 'shell', 'CACHE', 'Dir::Cache::archives/d'],
                                                env=env, text=True)
            self.assertIn(str(cache), effective)
            self.assertNotIn(str(empty), effective)
            fixed = subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(fixed.returncode, 0, fixed.stdout + fixed.stderr)
            self.assertEqual((root / 'status').read_text(), '')
            self.assertTrue(archive.is_file())


if __name__ == '__main__':
    unittest.main()
