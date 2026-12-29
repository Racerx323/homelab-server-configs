"""Offline controller qualification with a disposable CA and no live credentials."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import webmin_renew as controller


def issue(name, parent=None):
    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, name)])
    signer, issuer = parent if parent else (key, None)
    now = datetime.datetime.now(datetime.timezone.utc)
    ca = not name.startswith('*')
    cert = (x509.CertificateBuilder().subject_name(subject).issuer_name(issuer.subject if issuer else subject)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - datetime.timedelta(minutes=1)).not_valid_after(now + datetime.timedelta(days=2))
            .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True))
    if not ca:
        cert = cert.add_extension(x509.SubjectAlternativeName([x509.DNSName(name)]), critical=False)
    return key, cert.sign(signer, hashes.SHA256())


class Controller(unittest.TestCase):
    def setUp(self):
        root = issue('offline root')
        issuer = issue('offline issuer', root)
        key, leaf = issue('*.local.theama.co', issuer)
        pem = serialization.Encoding.PEM
        cert = root[1].public_bytes(pem)
        self.values = dict(zip(controller.SECRETS, [leaf.public_bytes(pem), cert + issuer[1].public_bytes(pem),
                                key.private_bytes(pem, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())]))
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        anchor = Path(tmp) / 'roots.pem'
        anchor.write_bytes(cert)
        self.enterContext(patch.dict(os.environ, SSL_CERT_FILE=str(anchor)))
        self.rows = []
        for host, dest in controller.DESTINATIONS.items():
            raw = (controller.ROOT / 'configs/profiles' / (host + '-lan-https.json')).read_bytes()
            self.rows.append(dict(host=host, destination=dest, profile_sha256=hashlib.sha256(raw).hexdigest(),
                                  key_distribution_approved=True, boot='current', baseline='baseline'))
        self.plan = dict(identity=leaf.fingerprint(hashes.SHA256()).hex(), targets=self.rows)
        self.events = []

    def execute(self, accept=True, approve=True):
        def get(name):
            self.events.append(name)
            return self.values[name]

        def send(row, req):
            self.events.append(row['host'])
            self.assertEqual(req['identity'], self.plan['identity'])
            self.assertTrue(req['material']['issuers'])
            return 'installed'

        controller.wave(self.plan, lambda _: approve, lambda _: True, lambda *_: accept, get=get, send=send)

    def test_fleet_names_and_fresh_key(self):
        import fleet_tls
        groups = fleet_tls.inventory()
        self.assertEqual(len(groups), 13)
        self.assertEqual(len(groups['apache']), 4)
        self.assertEqual(len(groups['vip']), 12)
        for host in ('j1-svpihole00', 'j1-svpihole0'):
            self.assertEqual(len(groups['caddy-' + host]), 10)
        old = issue('*.local.theama.co')[1].public_bytes(serialization.Encoding.PEM)
        fleet_tls.replacement(self.plan['identity'], old, self.values.__getitem__)
        with self.assertRaisesRegex(ValueError, 'wildcard key reused'):
            fleet_tls.replacement(self.plan['identity'], self.values[controller.SECRETS[0]], self.values.__getitem__)

    def test_order_and_stop(self):
        self.execute()
        self.assertEqual(self.events, list(controller.SECRETS) + list(controller.DESTINATIONS))
        self.events.clear()
        with self.assertRaisesRegex(ValueError, 'hold'):
            self.execute(accept=False)
        self.assertEqual(self.events, list(controller.SECRETS) + [self.rows[0]['host']])

    def test_boundaries(self):
        with self.assertRaisesRegex(ValueError, 'cancelled'):
            self.execute(approve=False)
        for update in (dict(destination='pi@wrong'), dict(key_distribution_approved=False), dict(profile_sha256='')):
            with patch.dict(self.rows[0], update), self.assertRaises(ValueError):
                self.execute()
        self.assertFalse(self.events)
        with patch.dict(self.plan, identity='bad'), self.assertRaisesRegex(ValueError, 'issuance'):
            self.execute()
        self.assertEqual(self.events, [controller.SECRETS[0]])
        self.values[controller.SECRETS[2]] = issue('other')[0].private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
        with self.assertRaisesRegex(ValueError, 'key mismatch'):
            self.execute()

    def test_other_wildcard_stops_before_key_read(self):
        _, leaf = issue('*.other.invalid', issue('other issuer'))
        self.values[controller.SECRETS[0]] = leaf.public_bytes(serialization.Encoding.PEM)
        self.plan['identity'] = leaf.fingerprint(hashes.SHA256()).hex()
        with self.assertRaisesRegex(ValueError, 'shared wildcard'):
            self.execute()
        self.assertEqual(self.events, [controller.SECRETS[0]])

    def test_fleet_progression(self):
        owner = Mock()
        owner.approve.return_value = True
        events = []

        def ready(host):
            events.append(('ready', host))
            return dict(host=host, boot=host, baseline='before', peer=True, recovery=True,
                        backup_verified=True, controls=True)

        def activate(row, identity):
            events.append(('verify', row['host']))
            return dict(row, served=[identity, identity], listeners=True, access=True, updates=True,
                        authentication=True, service=True, controls=True, peer=True)

        owner.ready.side_effect = ready
        owner.stage.side_effect = lambda host: dict(host=host, boot=host, baseline='before', inactive=True,
                                                    guard_verified=True, controls=True)
        owner.activate.side_effect = activate
        hosts = controller.deploy(self.plan, owner, get=self.values.__getitem__, send=Mock(return_value='installed'))
        self.assertEqual(hosts, list(controller.DESTINATIONS))
        self.assertEqual(events, [(action, host) for host in hosts for action in ('ready', 'verify')])
        owner.recover.assert_not_called()
        previous = issue('*.local.theama.co')[1]
        from renew_existing import LEGACY
        legacy = [row for row in self.rows if row['host'] in LEGACY]
        plan = dict(self.plan, targets=legacy, scope='current-wildcard',
                    previous=previous.fingerprint(hashes.SHA256()).hex())
        send = Mock(return_value='installed')
        values = {controller.NEXT[k]: v for k, v in self.values.items()}
        values[controller.SECRETS[0]] = previous.public_bytes(serialization.Encoding.PEM)
        with self.assertRaisesRegex(ValueError, 'existing wildcard'):
            controller.deploy(plan, owner, get=values.__getitem__, send=send)
        send.assert_not_called()
        plan['targets'] = [dict(row, baseline='before') for row in self.rows if row['host'] in controller.RENEWAL]
        with self.assertRaisesRegex(ValueError, 'unknown renewal endpoint'):
            controller.staged_material(['unreviewed.local.theama.co'], plan['identity'],
                                       previous=plan['previous'], get=Mock(side_effect=AssertionError))
        owner.ready.side_effect = lambda host: dict(ready(host), served=[plan['previous']] * 2)
        self.assertEqual(controller.deploy(plan, owner, get=values.__getitem__, send=send),
                         list(controller.RENEWAL))
        self.assertEqual(send.call_count, 6)
        with patch.object(owner, 'approve', return_value=False), self.assertRaisesRegex(ValueError, 'cancelled'):
            controller.deploy(plan, owner, get=Mock(side_effect=AssertionError), send=send)
        plan['previous'] = '0'*64
        with self.assertRaisesRegex(ValueError, 'rollback identity'):
            controller.deploy(plan, owner, get=values.__getitem__, send=send)
        self.assertEqual(send.call_count, 6)

    def test_serial_admission_and_recovery(self):
        # Test callback decisions only. Never treat these values as host observations.
        owner = Mock()
        owner.approve.return_value = True
        first = self.rows[0]['host']
        state = dict(host=first, boot='admitted', baseline='original')
        owner.ready.return_value = dict(state, peer=True, recovery=True, backup_verified=True, controls=True)
        owner.stage.return_value = dict(state, guard_verified=True, inactive=True, controls=True)
        owner.recovery_authorized.return_value = True
        owner.recover.return_value = dict(state, controls=True, peer=True, result='restored-held',
                                          inactive=True, listeners=[])
        send = Mock(return_value='installed')

        def run():
            controller.deploy(self.plan, owner, get=self.values.__getitem__, send=send)

        with patch.dict(owner.stage.return_value, boot='changed'), self.assertRaisesRegex(ValueError, 'staging'):
            run()
        send.assert_not_called()
        owner.activate.return_value = dict(state, served=[self.plan['identity']] * 2, listeners=True,
                                           access=True, updates=True, authentication=False, peer=True,
                                           service=True, controls=True)
        with self.assertRaisesRegex(ValueError, 'acceptance'):
            run()
        self.assertEqual(owner.recover.call_count, 1)
        self.assertEqual(send.call_args.args[1]['boot'], 'admitted')
        with patch.dict(owner.recover.return_value, listeners=['unexpected']), self.assertRaisesRegex(
                ValueError, 'unverified recovery'):
            run()
        send.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            run()
        self.assertEqual(owner.recover.call_count, 2)
        self.assertTrue(all(c.args == (first,) for c in owner.stage.call_args_list))
        self.rows.reverse()
        with self.assertRaisesRegex(ValueError, 'six-host order'):
            run()

    def test_existing_https_requires_serving_recovery(self):
        old = issue('*.local.theama.co')[1]
        previous = old.fingerprint(hashes.SHA256()).hex()
        values = {controller.NEXT[k]: self.values[k] for k in controller.SECRETS}
        values[controller.SECRETS[0]] = old.public_bytes(serialization.Encoding.PEM)
        rows = [dict(r, baseline='old') for r in self.rows if r['host'] in controller.RENEWAL]
        plan = dict(self.plan, targets=rows, scope='current-wildcard', previous=previous)
        state = dict(host=rows[0]['host'], boot='current', baseline='old', controls=True, peer=True)
        owner = Mock()
        owner.approve.return_value = owner.recovery_authorized.return_value = True
        owner.ready.return_value = dict(state, recovery=True, backup_verified=True)
        owner.stage.return_value = dict(state, inactive=True, guard_verified=True)
        owner.activate.side_effect = RuntimeError('activation rejected')
        owner.recover.return_value = dict(state, result='restored-held', inactive=True, listeners=[])
        send = Mock(return_value='installed')

        def run():
            controller.deploy(plan, owner, get=values.__getitem__, send=send)

        with self.assertRaisesRegex(ValueError, 'previous service drift'):
            run()
        owner.stage.assert_not_called()
        owner.ready.return_value.update(served=[previous] * 2)
        with patch.dict(owner.ready.return_value, baseline='drift'), self.assertRaisesRegex(ValueError, 'baseline drift'):
            run()
        owner.stage.assert_not_called()
        send.assert_not_called()
        with self.assertRaisesRegex(ValueError, 'unverified recovery'):
            run()
        owner.recover.return_value = dict(state, result='restored-verified', accepted=True,
                                          served=[previous, plan['identity']])
        with self.assertRaisesRegex(ValueError, 'unverified recovery'):
            run()
        owner.recover.return_value.update(served=[previous] * 2)
        with self.assertRaisesRegex(RuntimeError, 'activation rejected'):
            run()
        self.assertTrue(all(c.args[0]['host'] == rows[0]['host'] for c in send.call_args_list))

    def test_transport(self):
        row = self.rows[0]
        policy = json.loads((controller.ROOT / 'configs/profiles' / (row['host'] + '-lan-https.json')).read_bytes())
        admission = {k: row[k] for k in ('host', 'boot', 'baseline')}
        with patch.object(subprocess, 'check_output', return_value=b'{}') as inspect, patch.object(subprocess, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'admission drift'):
                controller.install(row, {})
            run.assert_not_called()
            inspect.return_value = json.dumps(dict(admission, policy=policy))
            run.return_value = subprocess.CompletedProcess([], 0, stdout=b'installed')
            self.assertEqual(controller.install(row, {'material': 'test-input'}), 'installed')
            args = run.call_args.args[0]
            self.assertIn('-oStrictHostKeyChecking=yes', args)
            self.assertNotIn('test-input', ' '.join(args))


if __name__ == '__main__':
    unittest.main()
