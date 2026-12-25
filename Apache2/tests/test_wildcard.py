"""Run the Apache file transition on disposable issuance material only."""
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root/'Apache2/scripts'), str(root/'Webmin/tests')]
import wildcard as w
import test_webmin_renew as fixture


class Apache(unittest.TestCase):
    def test_switch(self):
        for mode in ('partial', 'probe', 'success', 'reuse'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                ca = fixture.Controller()
                ca.setUp()
                self.addCleanup(ca.doCleanups)
                directory = Path(tmp)
                old = dict(leaf=fixture.issue('old')[1].public_bytes(fixture.serialization.Encoding.PEM),
                           key=b'old-key', issuers=b'old-chain')
                if mode == 'reuse':
                    old['leaf'] = ca.values[fixture.controller.SECRETS[0]]
                baseline = {k: hashlib.sha256(v).hexdigest() for k, v in old.items()}
                paths = {}
                for k, (ext, perm) in w.FILES.items():
                    paths[k] = directory / ('STAR_local_theama_co' + ext)
                    paths[k].write_bytes(old[k])
                    paths[k].chmod(perm)
                def material(names, identity):
                    return fixture.controller.material(names, identity, ca.values.__getitem__)
                reload_service = Mock(return_value=True)
                def probe(names, leaf):
                    return mode != 'probe' or leaf == old['leaf']
                real = os.replace
                def switch(source, target):
                    if mode == 'partial' and source.name == 'newissuers':
                        raise OSError('interrupted')
                    real(source, target)
                with patch.object(os, 'replace', switch):
                    args = directory, baseline, ca.plan['identity'], material, lambda: True, reload_service, probe
                    if mode == 'success':
                        backup = w.replace(*args)
                        self.assertEqual((backup/'oldkey').read_bytes(), old['key'])
                        self.assertEqual(paths['leaf'].read_bytes(), ca.values[fixture.controller.SECRETS[0]])
                    else:
                        with self.assertRaises(OSError if mode == 'partial' else ValueError):
                            w.replace(*args)
                        self.assertEqual({k: p.read_bytes() for k,p in paths.items()}, old)
                    self.assertEqual(reload_service.call_count, {'success': 1, 'probe': 2}.get(mode, 0))
                    self.assertEqual(paths['key'].stat().st_mode & 0o777, 0o600)


if __name__ == '__main__':
    unittest.main()
