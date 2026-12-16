import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("release_check", ROOT / "ansible/scripts/check-releases.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class ReleaseCheck(unittest.TestCase):
    def setUp(self):
        self.config = yaml.safe_load((ROOT / "manifests/desired-state.yaml").read_text())
        self.plugin, = self.config["custom_image"]["python_artifacts"]
        self.images = self.config["images"]
        self.releases = {}
        for key, image in self.images.items():
            repo = image["reference"].split("@")[0].removeprefix("docker.io/")
            self.releases[f"https://hub.docker.com/v2/repositories/{repo}/tags/{image['source_tag']}"] = {
                "images": [dict(os="linux", architecture="arm64", digest=image["manifest_digest"])]}
        self.releases["https://api.github.com/repos/nautobot/nautobot/releases/latest"] = dict(
            tag_name=self.images["nautobot_base"]["resolved_release"], draft=False, prerelease=False)
        self.releases["https://pypi.org/pypi/nautobot-dns-models/json"] = dict(
            info=dict(version=self.plugin["version"], requires_dist=["nautobot>=3.1,<4"]),
            urls=[dict(yanked=False, filename=self.plugin["filename"], digests=dict(sha256=self.plugin["sha256"]))])

    def test_current_rebuild_and_missing_platform(self):
        self.assertEqual(checker.changes(self.config, self.releases.__getitem__), [])
        images = self.releases["https://hub.docker.com/v2/repositories/library/redis/tags/7.4"]["images"]
        images[0]["digest"] = "sha256:" + "a"*64
        row, = checker.changes(self.config, self.releases.__getitem__, lambda *args: "7.4.11")
        self.assertEqual(row["component"], "Redis")
        self.assertNotEqual(row["current_id"], row["candidate_id"])
        images.clear()
        with self.assertRaisesRegex(ValueError, "ARM64"):
            checker.changes(self.config, self.releases.__getitem__)

    def test_failed_delivery_reminder_and_current_reset(self):
        row = dict(component="Redis", installed="7.4.11", candidate="7.4.12", detail="Track 7.4",
                   current_id="old", candidate_id="new", notes="https://github.com/redis/redis/releases")
        sends = Mock(side_effect=OSError("offline"))
        sleep = Mock()
        with tempfile.TemporaryDirectory() as root:
            state = Path(root)/"last.json"
            with self.assertRaises(OSError):
                checker.report([row], state, send=sends, sleep=sleep)
            self.assertFalse(state.exists())
            self.assertEqual(sends.call_count, 4)
            self.assertEqual([c.args for c in sleep.call_args_list], [(900,)]*3)
            send = Mock()
            for t in (1, 2, 518401):
                checker.report([row], state, send=send, now=t)
            self.assertEqual(send.call_count, 2)
            checker.report([], state, send=send)
            self.assertFalse(state.exists())
            body = send.call_args.args[0]["body"].splitlines()
            self.assertIn(row["notes"], body)
            self.assertIn(checker.GUIDE, body)
            checker.report([row], state, dry=True, send=send)
            self.assertEqual(send.call_count, 2)
            self.assertFalse(state.exists())

    def test_notification_transport(self):
        with patch.object(checker, "build_opener") as build:
            for host in ("", "http://example.org", "user@example.org", "example.org/path", "example.org:80"):
                with patch.object(checker, "APPRISE_HOST", host), self.assertRaises(ValueError):
                    checker.deliver({})
            build.assert_not_called()
            opened = build.return_value.open
            opened.return_value.__enter__.return_value.status = 200
            with patch.object(checker, "APPRISE_HOST", "notify.example.org"):
                checker.deliver({})
                self.assertEqual(opened.call_args.args[0].full_url, "https://notify.example.org/notify/apprise")
                self.assertIsInstance(build.call_args.args[0], checker.NoRedirect)
                opened.return_value.__enter__.return_value.status = 302
                with self.assertRaises(ValueError):
                    checker.deliver({})

    def test_running_image_drift(self):
        with patch.object(checker.socket, "gethostname", return_value=checker.HOST), patch.object(
                checker.subprocess, "check_output", return_value="true wrong") as inspect:
            with self.assertRaisesRegex(ValueError, "web"):
                checker.verify_running(self.config, {"image_id":"accepted"})
            self.assertEqual(inspect.call_count, 1)


if __name__ == "__main__":
    unittest.main()
