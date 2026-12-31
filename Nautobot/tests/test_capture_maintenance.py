"""Exercise real atomic replacement and refusal on private disposable files."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]/'ansible/scripts'
spec = importlib.util.spec_from_file_location('maintenance', HERE/'maintain_capture_helper.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class Maintenance(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/'recurring_node.py'
        self.path.write_bytes(b'old')
        self.path.chmod(0o600)
        self.new = (HERE/self.path.name).read_bytes()

    def verify(self, raw):
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_install_and_replay(self):
        helper.install(self.path, b'old', self.new, self.verify)
        with self.assertRaisesRegex(ValueError,'concurrent edit'):
            helper.install(self.path, b'old', self.new, self.verify)
        self.verify(self.new)

    def test_failure_after_swap_verifies_previous(self):
        calls = []
        def verify(raw):
            calls.append(raw)
            self.verify(raw)
            if raw == self.new:
                raise ValueError('probe')
        with self.assertRaisesRegex(ValueError,'probe'):
            helper.install(self.path, b'old', self.new, verify)
        self.assertEqual(calls,[self.new,b'old'])
        self.verify(b'old')

    def test_drift_and_link_refusal(self):
        with self.assertRaisesRegex(ValueError,'concurrent edit'):
            helper.install(self.path, b'different', self.new, self.verify)
        self.verify(b'old')
        link = self.path.with_name('link')
        link.symlink_to(self.path)
        with self.assertRaisesRegex(ValueError,'concurrent edit'):
            helper.install(link, b'old', self.new, self.verify)
        self.assertEqual(self.path.read_bytes(), b'old')

    def test_staging_error(self):
        with patch.object(helper.os,'replace', side_effect=OSError('failed')), self.assertRaises(OSError):
            helper.install(self.path,b'old',self.new,self.verify)
        self.verify(b'old')


if __name__ == '__main__':
    unittest.main()
