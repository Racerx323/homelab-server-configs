"""Check the Pi 4 mail exception without touching a disk or sending mail."""
import pathlib
import runpy
import subprocess
import unittest


class PilotMail(unittest.TestCase):
    def test_only_pilot_selftest_is_quiet(self):
        policy = runpy.run_path(str(pathlib.Path(__file__).resolve().parents[1] /
                                    'operations/pilot-mail/retire.py'))
        original = b'#!/bin/sh -e\nprintf "delivered"\n'
        name = 'WD_BLACK SN7100 1TB, S/N:101'
        script = policy['render'](original, policy['digest'](name.encode()))
        self.assertTrue(script.endswith(original.split(b'\n', 1)[1]))
        info = name + ', FW:test, 1.00 TB'
        for host, device, kind, quiet in [
            ('j2-svpi4mf', info, 'SelfTest', True),
            ('another', info, 'SelfTest', False),
            ('j2-svpi4mf', info.replace('101', '1010'), 'SelfTest', False),
            ('j2-svpi4mf', '', 'SelfTest', False),
            ('j2-svpi4mf', info, 'Health', False),
            ('j2-svpi4mf', info, 'FailedReadSmartSelfTestLog', False),
        ]:
            with self.subTest(host=host, device=device, kind=kind):
                env = dict(SMARTD_ADDRESS='notify@mailrise.xyz', SMARTD_DEVICEINFO=device,
                           SMARTD_FAILTYPE=kind)
                result = subprocess.run(['/bin/sh', '-e'], check=True, env=env,
                                        input=script.replace(b'/bin/hostname -s', b'echo ' + host.encode()),
                                        capture_output=True, timeout=5)
                self.assertEqual(result.stdout, b'' if quiet else b'delivered')


if __name__ == '__main__':
    unittest.main()
