"""Keep first installs separate from already trusted Webmin installations."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from renew_existing import FIRST, LEGACY, order, w


class Enrollment(unittest.TestCase):
    def test_scope(self):
        for scope, hosts in [('current-wildcard', LEGACY), ('first-wildcard', FIRST)]:
            targets = [dict(host=h, destination=w.DESTINATIONS[h]) for h in hosts]
            self.assertEqual(order(dict(scope=scope, targets=targets)), hosts)
            with self.assertRaises(ValueError):
                order(dict(scope=scope, targets=targets[::-1]))
            with self.assertRaises(ValueError):
                order(dict(scope=scope, targets=targets[:2]))
            targets[0]['destination'] = targets[1]['destination']
            with self.assertRaises(ValueError):
                order(dict(scope=scope, targets=targets))
