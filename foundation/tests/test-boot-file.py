#!/usr/bin/python3
"""Real local file publication/recovery, not FAT or target boot acceptance."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

s=importlib.util.spec_from_file_location('boot_file',Path(__file__).parents[1]/'scripts/boot-file.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

class BootFile(unittest.TestCase):
    def test_publish_restore_and_consumed_receipts(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);target=root/'cmdline';target.write_bytes(b'root=LABEL=rootfs');target.chmod(0o644)
            before=target.read_bytes();after=before+b' cgroup_enable=memory'
            (root/'cmdline.before').write_bytes(before);(root/'cmdline.candidate').write_bytes(after)
            plan=dict(path=str(target),before_sha256=m.digest(before),after_sha256=m.digest(after),admitted_boot='local')
            backup=root/'backup'
            m.change('stage',plan,root,backup)
            self.assertEqual(target.read_bytes(),after)
            self.assertEqual(target.stat().st_mode & 0o777,0o644)
            with self.assertRaises(FileExistsError):m.change('stage',plan,root,backup)
            m.change('restore',plan,root,backup)
            self.assertEqual(target.read_bytes(),before)
            with self.assertRaises(FileExistsError):m.change('restore',plan,root,backup)

    def test_drift_symlink_and_replace_failure_preserve_original(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);target=root/'cmdline';target.write_bytes(b'original')
            with self.assertRaises(ValueError):m.publish(target,'wrong',b'candidate')
            link=root/'link';link.symlink_to(target)
            with self.assertRaises(ValueError):m.publish(link,m.digest(b'original'),b'candidate')
            with patch.object(m.os,'replace',side_effect=OSError('injected failure')):
                with self.assertRaises(OSError):m.publish(target,m.digest(b'original'),b'candidate')
            self.assertEqual(target.read_bytes(),b'original')
            self.assertEqual(list(root.glob('.memory-cmdline-*')),[])

if __name__=='__main__':unittest.main()
