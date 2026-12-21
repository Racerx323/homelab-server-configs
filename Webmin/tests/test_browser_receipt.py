"""Receipt gating only, not native browser or service acceptance."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('gate', Path(__file__).resolve().parents[1] / 'scripts/check-browser-receipt.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class Receipt(unittest.TestCase):
    def test_success_failure_and_wrong_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'webmin-startup.json').write_text('{}')
            continuity = root / 'continuity.json'
            continuity.write_text(json.dumps({'operation_admitted_boot_id': 'current'}))
            result = {'accepted': True, 'host': 'j2-svntp', 'baseline_sha256': hashlib.sha256(b'{}').hexdigest(), 'boot_id': 'current', 'operator_confirmation': {'hostname_dashboard_loaded': True, 'normal_refresh_without_rejection': True, 'url': 'https://ntp.local.theama.co:10000/'}}
            result.update(canonical_url='https://ntp.local.theama.co:10000/', transport={'scheme': 'https', 'hostname': 'ntp.local.theama.co', 'port': 10000, 'accepted': True, 'checks': [{'family': 4, 'accepted': True}, {'family': 6, 'accepted': True}]})
            path = root / 'webmin-browser-acceptance.json'
            path.write_text(json.dumps(result))
            self.assertTrue(gate.verify(root, continuity, 'j2-svntp')['accepted'])
            for key, value in [('accepted', False), ('boot_id', 'old'), ('canonical_url', 'http://wrong.invalid/'), ('transport', {'accepted': False, 'checks': []})]:
                changed = dict(result); changed[key] = value
                path.write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    gate.verify(root, continuity, 'j2-svntp')

            host = 'j1-svpihole00'
            name = 'pihole00.local.theama.co'
            result['host'] = host
            result['transport'].update(hostname=name, scheme='https')
            for scheme in ('https', 'http'):
                url = scheme + '://' + name + ':10000/'
                result['canonical_url'] = result['operator_confirmation']['url'] = url
                path.write_text(json.dumps(result))
                if scheme == 'https':
                    self.assertTrue(gate.verify(root, continuity, host)['accepted'])
                else:
                    with self.assertRaises(ValueError):
                        gate.verify(root, continuity, host)


if __name__ == '__main__':
    unittest.main()
