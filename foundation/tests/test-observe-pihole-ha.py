"""Prove a missed round or client failure holds progression even after recovery."""

import importlib.util
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

path = Path(__file__).parents[1] / "scripts/observe-pihole-ha.py"
spec = importlib.util.spec_from_file_location("ha", path)
ha = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ha)


class Observation(unittest.TestCase):
    def test_hold_survives_success(self):
        def response(check, due):
            return check[0], 0, 0.1, "failed" if due == 0 else "ok"

        with patch.object(ha, "probe", response), patch.object(ha.time, "sleep"), \
                patch.object(ha.time, "monotonic", side_effect=[0, 0, 0.1, 1, 1.1]), \
                patch("sys.stdout", new_callable=io.StringIO) as log:
            self.assertEqual(ha.observe("shared", 1), 1)
        rows = [json.loads(line) for line in log.getvalue().splitlines()]
        self.assertEqual([(r["ok"], r["hold"]) for r in rows], [(False, True), (True, True)])

    def test_missed_tick_not_replayed(self):
        with patch.object(ha, "probe", return_value=("test", 0, 0.1, "ok")), \
                patch.object(ha.time, "sleep"), \
                patch.object(ha.time, "monotonic", side_effect=[0, 0, 1.2, 2, 2.1]), \
                patch("sys.stdout", new_callable=io.StringIO) as log:
            self.assertEqual(ha.observe("shared", 2), 1)
        self.assertEqual([json.loads(line)["tick"] for line in log.getvalue().splitlines()], [0, 2])

    def test_timeout_and_wrong_record(self):
        case = next(ha.checks("shared"))
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("dig", .75)):
            self.assertEqual(ha.probe(case, 0)[3], "timeout")
        with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"192.0.2.1")):
            self.assertEqual(ha.probe(case, 0)[3], "failed")


if __name__ == "__main__":
    unittest.main()
