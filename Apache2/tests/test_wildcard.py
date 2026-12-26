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
import svmf_renew as host
import test_webmin_renew as fixture


class Apache(unittest.TestCase):
    def test_svmf_binding(self):
        admission = dict(host="J1-SVMF", boot="now", invocation="original", sites={"a": "reviewed"})
        backup, old, new = Path("protected"), dict.fromkeys(w.FILES, "previous"), dict.fromkeys(w.FILES, "candidate")
        review = dict(host=admission["host"], sites=admission["sites"], baseline=old,
                      candidate=new, identity="candidate", previous="previous")
        with patch.object(host, "current", return_value=admission) as current, \
                patch.object(host, "command", return_value="active") as command, \
                patch.object(w, "recover_interrupted") as recover:
            def resume():
                host.operate(admission, review, can_restore=lambda leaf: leaf == b"old", backup=backup)

            resume()
            args = recover.call_args.args
            self.assertEqual(args[:4], (host.DIRECTORY, backup, old, new))
            self.assertIs(args[4], host.syntax)
            self.assertTrue(args[5]())
            command.assert_any_call("/usr/bin/systemctl", "reload", "apache2")
            wrong = fixture.issue("other")[1].public_bytes(fixture.serialization.Encoding.PEM)
            self.assertFalse(recover.call_args.kwargs["can_restore"](wrong))
            with patch.dict(review, sites={}), self.assertRaisesRegex(ValueError, "review drift"):
                resume()
            with patch.object(w, "replace") as switch:
                host.operate(admission, review, can_restore=lambda _: True, material=lambda *_: {})
                with self.assertRaisesRegex(ValueError, "candidate drift"):
                    switch.call_args.args[3](host.SITES, review["identity"])
            for field in ("host", "boot", "invocation", "sites"):
                current.return_value = dict(admission, **{field: "changed"})
                with self.assertRaisesRegex(ValueError, "admission"):
                    resume()
                with self.assertRaisesRegex(ValueError, "admission"):
                    args[5]()
            recover.assert_called_once()

    def test_switch(self):
        for mode in ('partial', 'probe', 'success', 'reuse', 'revoked', 'drift', 'forward'):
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
                    if leaf != old['leaf'] and mode == 'drift':
                        paths['issuers'].write_bytes(b'foreign')
                    return mode not in ('probe', 'revoked', 'drift', 'forward') or leaf == old['leaf']
                real = os.replace
                def switch(source, target):
                    if mode == 'partial' and source.name == 'newissuers':
                        raise OSError('interrupted')
                    real(source, target)
                with patch.object(os, 'replace', switch):
                    args = directory, baseline, ca.plan['identity'], material, lambda: True, reload_service, probe
                    def allowed(leaf):
                        return mode != 'revoked' or not reload_service.called
                    if mode == 'forward':
                        with self.assertRaises(ValueError):
                            w.replace(*args, can_restore=None, forward_only=True)
                        self.assertEqual(paths['leaf'].read_bytes(), ca.values[fixture.controller.SECRETS[0]])
                        self.assertTrue((directory/'.wildcard.lock').read_text().startswith('.forward-'))
                        reload_service.assert_called_once()
                        continue
                    if mode == 'success':
                        backup = w.replace(*args, can_restore=allowed)
                        self.assertEqual((backup/'oldkey').read_bytes(), old['key'])
                        self.assertEqual(paths['leaf'].read_bytes(), ca.values[fixture.controller.SECRETS[0]])
                    else:
                        with self.assertRaises(OSError if mode == 'partial' else ValueError):
                            w.replace(*args, can_restore=allowed)
                        if mode in ('revoked', 'drift'):
                            self.assertNotEqual(paths['leaf'].read_bytes(), old['leaf'])
                            if mode == 'drift':
                                self.assertEqual(paths['issuers'].read_bytes(), b'foreign')
                        else:
                            self.assertEqual({k: p.read_bytes() for k,p in paths.items()}, old)
                        if mode != 'reuse':
                            self.assertEqual(next(directory.glob('.renew-*/oldkey')).read_bytes(), old['key'])
                    self.assertEqual((directory/'.wildcard.lock').exists(), mode in ('revoked', 'drift'))
                    self.assertEqual(reload_service.call_count, {'success': 1, 'probe': 2, 'revoked': 1, 'drift': 1}.get(mode, 0))
                    self.assertEqual(paths['key'].stat().st_mode & 0o777, 0o600)


if __name__ == '__main__':
    unittest.main()
