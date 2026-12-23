import base64
import hashlib
from io import BytesIO
from zipfile import ZipFile
import importlib.util
import os
from pathlib import Path
import ssl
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
        offline = patch.object(checker, "urlopen", side_effect=AssertionError("unexpected upstream call"))
        offline.start()
        self.addCleanup(offline.stop)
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

    def test_controlled_delivery(self):
        with patch.object(checker, "deliver") as send, patch.object(checker, "report") as report:
            checker.delivery_check()
            send.assert_called_once()
            self.assertEqual(send.call_args.args[0]["title"], "TEST W-015 Nautobot weekly sender")
            send.reset_mock()
            send.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                checker.delivery_check()
            send.assert_called_once()
            report.assert_not_called()

    def test_current_rebuild_and_missing_platform(self):
        self.assertEqual(checker.changes(self.config, self.releases.__getitem__), [])
        images = self.releases["https://hub.docker.com/v2/repositories/library/redis/tags/7.4"]["images"]
        images[0]["digest"] = "sha256:" + "a"*64
        row, = checker.changes(self.config, self.releases.__getitem__, lambda *args: "7.4.11")
        self.assertEqual(row["component"], "Redis")
        self.assertNotEqual(row["current_id"], row["candidate_id"])
        images.clear()
        gap, = checker.changes(self.config, self.releases.__getitem__)
        self.assertIn("ARM64", gap["component"])
        with tempfile.TemporaryDirectory() as root:
            state = Path(root) / "last.json"
            state.write_text('{"sent":1}')
            send = Mock()
            with self.assertRaisesRegex(ValueError, "incomplete"):
                checker.report([gap], state, send=send)
            self.assertEqual(state.read_text(), '{"sent":1}')
            send.assert_not_called()

    def candidates(self, deps="Requires-Dist: nautobot>=3.3", python=">=3.12"):
        core = "https://api.github.com/repos/nautobot/nautobot/releases/latest"
        self.releases[core] = dict(tag_name="v3.3.0", draft=False, prerelease=False)
        self.releases["https://hub.docker.com/v2/repositories/networktocode/nautobot/tags/3.3.0-py3.12"] = {
            "images": [dict(os="linux", architecture="arm64", digest="sha256:" + "c"*64)]}
        for version in ("3.3.0", self.images["nautobot_base"]["accepted_version"]):
            self.releases[f"https://pypi.org/pypi/nautobot/{version}/json"] = {
                "info": dict(name="nautobot", version=version, requires_python=">=3.11")}
        index = "https://pypi.org/pypi/nautobot-dns-models"
        self.blobs = {}
        for version, requirements in ((self.plugin["version"], "Requires-Dist: nautobot<3.3"), ("2.4.0", deps)):
            name = "nautobot_dns_models-" + version
            buf = BytesIO()
            with ZipFile(buf, "w") as archive:
                archive.writestr(name + ".dist-info/METADATA",
                                 f"Name: nautobot-dns-models\nVersion: {version}\n"
                                 f"Requires-Python: {python}\n{requirements}\n\n")
            digest = hashlib.sha256(buf.getvalue()).hexdigest()
            filename = name + "-py3-none-any.whl"
            url = "https://files.pythonhosted.org/packages/" + filename
            self.blobs[url] = buf.getvalue()
            key = index + "/json"
            if version == self.plugin["version"]:
                key = f"{index}/{version}/json"
                self.plugin["sha256"] = digest
            self.releases[key] = dict(info=dict(version=version), urls=[
                dict(yanked=False, filename=filename, digests=dict(sha256=digest), url=url)])

    def discover(self, runtime="3.12.15"):
        def version(repo, digest, variable):
            return {"PYTHON_VERSION": runtime, "PG_VERSION": "18.1", "REDIS_VERSION": "7.4.12"}[variable]
        with patch.object(checker, "urlopen", side_effect=lambda url, timeout: BytesIO(self.blobs[url])):
            return checker.changes(self.config, self.releases.__getitem__, version)

    def test_pair_and_databases_in_one_alert(self):
        self.candidates()
        for tag in ("postgres/tags/17", "redis/tags/7.4"):
            self.releases["https://hub.docker.com/v2/repositories/library/" + tag]["images"][0]["digest"] = "sha256:" + "d"*64
        rows = self.discover()
        self.assertEqual([(r["component"], r["status"]) for r in rows], [
            ("Nautobot", "Declared incompatible"), ("DNS Models", "Declared incompatible"),
            ("Nautobot + DNS Models", "Declared compatible"), ("PostgreSQL", "Declared incompatible"),
            ("Redis", "Declared compatible")])
        body = checker.message(rows)["body"]
        for r in rows:
            self.assertIn(r["component"], body)
            self.assertIn(r["detail"], body)
        self.assertIn("outside configured line 17", body)
        self.assertIn("Python 3.12.15", body)
        self.assertEqual(body.count(checker.GUIDE), 1)

    def test_conflict_missing_and_ambiguous_requirements(self):
        self.candidates(python=">=99")
        rows = self.discover()
        self.assertIn("needs Python >=99", checker.message(rows)["body"])
        self.assertEqual(rows[-1]["status"], "Declared incompatible")
        for deps, python in (("", ">=3"), ("Requires-Dist: nautobot>=3", ""),
                             ("Requires-Dist: ???", ">=3"), ("Requires-Dist: nautobot; extra=='test'", ">=3"),
                             ("Requires-Dist: nautobot>=3\nRequires-Dist: other", ">=3")):
            with self.subTest(deps=deps, python=python):
                self.candidates(deps, python)
                self.assertEqual(self.discover()[-1]["status"], "Manual review needed")

    def test_partial_failure_preserves_candidates_and_changes_reminder(self):
        self.candidates()
        rows = self.discover()
        self.blobs.clear()
        broken = self.discover()
        self.assertTrue(any(r.get("incomplete") for r in broken))
        self.assertIn("2.4.0", checker.message(broken)["body"])
        self.assertEqual(broken[-1]["status"], "Manual review needed")
        with tempfile.TemporaryDirectory() as root:
            send = Mock()
            state = Path(root) / "last.json"
            for result in (broken, broken, rows, rows):
                checker.report(result, state, send=send, now=1)
            self.assertEqual(send.call_count, 2)

    def test_bad_hash_and_unknown_core_keep_independent_results(self):
        self.candidates("Requires-Dist: nautobot>=3")
        self.blobs[max(self.blobs)] = b"wrong"
        rows = self.discover()
        self.assertEqual(rows[-1]["status"], "Manual review needed")
        self.candidates("Requires-Dist: nautobot>=3")
        del self.releases["https://pypi.org/pypi/nautobot/3.3.0/json"]
        rows = self.discover()
        self.assertEqual(next(r for r in rows if r["component"] == "DNS Models")["status"], "Declared compatible")
        self.assertEqual(rows[-1]["status"], "Manual review needed")

    def test_independent_rebuild_and_plugin_only(self):
        self.candidates("Requires-Dist: nautobot>=3")
        del self.releases["https://api.github.com/repos/nautobot/nautobot/releases/latest"]
        rows = self.discover()
        self.assertIn("lookup incomplete", checker.message(rows)["body"])
        self.assertEqual(rows[-1]["status"], "Declared compatible")
        self.candidates()
        installed = self.images["nautobot_base"]["accepted_version"]
        self.releases["https://api.github.com/repos/nautobot/nautobot/releases/latest"]["tag_name"] = installed
        tag = self.images["nautobot_base"]["source_tag"]
        self.releases[f"https://hub.docker.com/v2/repositories/networktocode/nautobot/tags/{tag}"]["images"][0]["digest"] = "sha256:" + "b"*64
        index = "https://pypi.org/pypi/nautobot-dns-models"
        self.releases[index + "/json"] = self.releases[f"{index}/{self.plugin['version']}/json"]
        row, = self.discover()
        self.assertIn("Rebuild:", checker.message([row])["body"])
        self.assertEqual(row["status"], "Declared compatible")
        self.assertEqual(self.discover("3.13.1")[0]["status"], "Declared incompatible")

    def test_missing_platform_and_version_keep_known_updates(self):
        self.candidates()
        del self.releases["https://hub.docker.com/v2/repositories/networktocode/nautobot/tags/3.3.0-py3.12"]
        self.releases["https://hub.docker.com/v2/repositories/library/redis/tags/7.4"]["images"][0]["digest"] = "sha256:" + "a"*64
        with patch.object(checker, "urlopen", side_effect=lambda url, timeout: BytesIO(self.blobs[url])):
            rows = checker.changes(self.config, self.releases.__getitem__, Mock(side_effect=TimeoutError))
        body = checker.message(rows)["body"]
        self.assertIn("3.3.0 (unknown)", body)
        self.assertIn("verify ARM64 digest", body)
        self.assertIn("verify release line 7.4", body)
        self.assertIn("Redis image version", body)

    def test_failed_delivery_reminder_and_current_reset(self):
        row = dict(component="Redis", status="Declared compatible", installed="7.4.11", candidate="7.4.12", detail="Track 7.4",
                   current_id="old", candidate_id="new", notes="https://github.com/redis/redis/releases")
        sends = Mock(side_effect=checker.BeforePostError("offline"))
        sleep = Mock()
        with tempfile.TemporaryDirectory() as root:
            state = Path(root)/"last.json"
            with self.assertRaises(checker.BeforePostError):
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

    def test_sender_boundary(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, CREDENTIALS_DIRECTORY=root), \
                patch.object(checker, "HTTPSConnection") as connect:
            path = Path(root) / "apprise-password"
            with self.assertRaises(FileNotFoundError):
                checker.deliver({})
            path.write_bytes(b"x" * 32)
            path.chmod(0o644)
            with self.assertRaises(PermissionError):
                checker.deliver({})
            path.chmod(0o400)
            self.assertEqual(base64.b64decode(checker.sender_authorization().split()[1]),
                             b"nautobot-weekly:" + b"x" * 32)
            path.chmod(0o600)
            for value in (b"", b"x" * 73, b"x" * 32 + b"\nmore"):
                path.write_bytes(value)
                with self.assertRaises(ValueError):
                    checker.deliver({})
            path.unlink()
            path.symlink_to("missing")
            with self.assertRaises(OSError):
                checker.deliver({})
            connect.assert_not_called()

    @patch.object(checker, "sender_authorization", return_value="Basic test")
    def test_notification_transport(self, auth):
        with patch.object(checker, "HTTPSConnection") as build:
            for host in ("", "wrong.example.org", "http://example.org", "user@example.org", "example.org/path", "example.org:80"):
                with patch.object(checker, "APPRISE_HOST", host), self.assertRaises(ValueError):
                    checker.deliver({})
            build.assert_not_called()
            auth.assert_not_called()
            conn = build.return_value
            conn.getresponse.return_value.__enter__.return_value.status = 200
            with patch.object(checker, "APPRISE_HOST", "apprise.local.theama.co"):
                checker.deliver({})
                self.assertEqual(build.call_args.args, ("apprise.local.theama.co",))
                self.assertTrue(build.call_args.kwargs["context"].check_hostname)
                conn.request.assert_called_once_with("POST", "/notify/apprise", b"{}",
                                                     {"Content-Type": "application/json", "Authorization": "Basic test"})
                conn.close.assert_called_once()

    @patch.object(checker, "sender_authorization", return_value="Basic test")
    def test_retry_boundary(self, auth):
        row = dict(component="Redis", status="Declared compatible", installed="1", candidate="2", detail="update",
                   current_id="one", candidate_id="two", notes="https://example.org/")
        with tempfile.TemporaryDirectory() as root, patch.object(checker, "APPRISE_HOST", "apprise.local.theama.co"):
            state = Path(root) / "last.json"
            prior = '{"key": [], "sent": 1}'
            for phase, failure in (("connect", ssl.SSLCertVerificationError()),
                                   ("request", ConnectionResetError()), ("getresponse", TimeoutError()),
                                   ("status", 302), ("status", 401), ("status", 403), ("status", 503)):
                with self.subTest(phase=phase, failure=failure), patch.object(checker, "HTTPSConnection") as build:
                    state.write_text(prior)
                    conn = build.return_value
                    if phase == "status":
                        conn.getresponse.return_value.__enter__.return_value.status = failure
                    else:
                        getattr(conn, phase).side_effect = failure
                    sleep = Mock()
                    with self.assertRaises(ValueError if phase == "status" else type(failure)):
                        checker.report([row], state, sleep=sleep)
                    build.assert_called_once()
                    self.assertEqual(conn.request.call_count, int(phase != "connect"))
                    sleep.assert_not_called()
                    self.assertEqual(state.read_text(), prior)
            with patch.object(checker, "HTTPSConnection") as build:
                conn = build.return_value
                conn.connect.side_effect = [TimeoutError(), None]
                conn.getresponse.return_value.__enter__.return_value.status = 200
                sleep = Mock()
                checker.report([row], state, sleep=sleep)
                sleep.assert_called_once_with(900)
                conn.request.assert_called_once()
                self.assertNotEqual(state.read_text(), prior)

    def test_running_image_drift(self):
        with patch.object(checker.socket, "gethostname", return_value=checker.HOST), patch.object(
                checker.subprocess, "check_output", return_value="true wrong") as inspect:
            with self.assertRaisesRegex(ValueError, "web"):
                checker.verify_running(self.config, {"image_id":"accepted"})
            self.assertEqual(inspect.call_count, 1)


def load_stage(name, path):
    stage_spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(stage_spec)
    stage_spec.loader.exec_module(module)
    return module


class WeeklyStaging(unittest.TestCase):
    def setUp(self):
        self.edge = load_stage("weekly_credential", ROOT.parent / "Caddy/scripts/weekly_credential.py")
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name)
        self.parent = os.open(root.name, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, self.parent)
        self.group = os.getegid()

    def directory(self, name):
        return self.edge.private_directory(self.parent, name, self.group)

    @unittest.skipUnless(importlib.util.find_spec("bcrypt"), "requires sender bcrypt")
    def test_private_handoff(self):
        sender = load_stage("weekly_sender", ROOT / "ansible/scripts/weekly_sender.py")
        with self.directory("nautobot-release") as directory:
            line = sender.stage_sender(directory, self.group, self.edge.install_once)
        path = self.path / "nautobot-release/apprise-password"
        self.assertEqual(path.stat().st_mode & 0o777, 0o640)
        self.assertEqual(path.stat().st_nlink, 1)
        with patch.dict(os.environ, CREDENTIALS_DIRECTORY=str(path.parent)):
            with self.assertRaises(PermissionError):
                checker.sender_authorization()
        copy = self.path / "apprise-password"
        copy.touch(mode=0o600)
        copy.write_bytes(path.read_bytes())
        with patch.dict(os.environ, CREDENTIALS_DIRECTORY=str(self.path)):
            user, password = base64.b64decode(checker.sender_authorization().split()[1]).split(b":")
        self.assertTrue(sender.bcrypt.checkpw(password, line.split()[1]))
        self.assertTrue(line.startswith(user + b" "))
        with self.directory("private") as directory:
            for wrong in (line + line, line.replace(b"weekly", b"other")):
                with self.assertRaises(PermissionError):
                    self.edge.stage_edge(directory, self.group, wrong, wrong)
            with self.assertRaises(PermissionError):
                self.edge.stage_edge(directory, self.group, line, b"mismatch")
            self.edge.stage_edge(directory, self.group, line, line)
            with self.assertRaises(FileExistsError):
                self.edge.stage_edge(directory, self.group, line, line)
        target = self.path / "private/apprise-weekly.users"
        self.assertTrue(target.read_bytes() == line)
        self.assertEqual(list(target.parent.iterdir()), [target])

    @unittest.skipUnless(importlib.util.find_spec("bcrypt"), "requires sender bcrypt")
    def test_runner_handoff(self):
        import subprocess
        sender = load_stage("weekly_sender", ROOT / "ansible/scripts/weekly_sender.py")
        runner = ROOT.parent / "Caddy/scripts/run-serving-health-deployment-outer.sh"
        definition = (runner.parents[1] / "manifests/serving-health-operation.yaml").read_text()
        if "status: inactive" not in definition and "scope: weekly-credential-only" not in definition:
            self.skipTest("another Caddy operation is registered")
        first, second = os.pipe(), os.pipe()
        try:
            with self.assertRaises(PermissionError):
                sender.stage_handoff(self.parent, self.group, self.edge, first[1], first[1])
            self.assertFalse(list(self.path.iterdir()))
            launcher = load_stage("weekly_launcher", ROOT / "ansible/scripts/run-weekly-sender.py")
            digest, inputs = launcher.candidate(launcher.load_owner())
            run = subprocess.run

            def offline_ssh(argv, *, input, **kwargs):
                self.assertEqual(argv[-7:], ("ama@10.1.2.170", "/usr/bin/sudo", "-n",
                                              "/usr/bin/python3", "-I", "-B", "-"))
                self.assertIn("-oStrictHostKeyChecking=yes", argv)
                self.assertIn("-T", argv)
                # Substitute only target admission and service identity in the child.
                wrapper = r"""
import sys, os
payload = sys.stdin.buffer.read()
exec(payload.split(b'\nremote_stage(sys.modules')[0])
admit_sender = lambda: (os.open('.', os.O_RDONLY | os.O_DIRECTORY), os.getegid(), os.getuid(), 'test')
verify_access = lambda *_: os.stat('nautobot-release/apprise-password')
exec(payload[payload.index(b'remote_stage(sys.modules'):])
"""
                return run(["/usr/bin/python3", "-IB", "-c", wrapper], cwd=self.path,
                           input=input, **kwargs)

            env = dict(PATH="/usr/bin:/bin", CADDY_PRODUCTION_PATH_EVIDENCE_ROOT=str(self.path),
                       CADDY_WEEKLY_TEST_HANDOFF="1")
            if "status: inactive" in definition:
                env["CADDY_WEEKLY_OFFLINE_CHECK"] = "1"

            def send(received, retained):
                self.assertTrue((self.path / "decisions/weekly-preflight.tsv").exists())
                if "status: inactive" in definition:
                    launcher.transfer(inputs, received, retained)
                else:
                    launcher.execute(digest, digest, inputs, received, retained)

            with patch.object(subprocess, "run", side_effect=offline_ssh) as ssh:
                with self.assertRaises(PermissionError):
                    launcher.execute("wrong", digest, inputs)
                if "status: inactive" in definition:
                    with self.assertRaises(PermissionError):
                        launcher.execute(digest, digest, inputs)
                ssh.assert_not_called()
                launcher.coordinate(send, "--production-path-test", env)
                ssh.assert_called_once()
            self.assertTrue((self.path / "decisions/weekly-pair.tsv").is_file())
            for path in self.path.glob("raw/*"):
                self.assertFalse(b"$2b$" in path.read_bytes())
        finally:
            for fd in (*first, *second):
                os.close(fd)

    @unittest.skipUnless(importlib.util.find_spec("bcrypt"), "requires sender bcrypt")
    def test_invalid_private_reply(self):
        import subprocess
        launcher = load_stage("weekly_launcher", ROOT / "ansible/scripts/run-weekly-sender.py")
        _, inputs = launcher.candidate(launcher.load_owner())
        line = b"nautobot-weekly $2b$12$" + b"A" * 53 + b"\n"
        first, second = os.pipe(), os.pipe()
        for fd in (*first, *second):
            self.addCleanup(os.close, fd)
        for status, reply, diagnostic in ((1, line * 2, b""), (0, line, b""),
                                          (0, line * 2, b"warning"),
                                          (0, line + line.replace(b"A", b"B"), b"")):
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess(
                    [], status, reply, diagnostic)) as ssh:
                with self.assertRaises((RuntimeError, PermissionError)):
                    launcher.transfer(inputs, first[1], second[1])
                ssh.assert_called_once()
        for reader in (first[0], second[0]):
            os.set_blocking(reader, False)
            with self.assertRaises(BlockingIOError):
                os.read(reader, 1)

    def test_conflict_and_interruption(self):
        with self.directory("private") as directory:
            name = "apprise-weekly.users"
            dest = self.path / "private" / name
            with patch.object(self.edge.os, "link", side_effect=InterruptedError):
                with self.assertRaises(InterruptedError):
                    self.edge.install_once(directory, self.group, name, b"test")
            self.assertFalse(list(dest.parent.iterdir()))
            dest.symlink_to(self.path / "missing")
            with self.assertRaises(FileExistsError):
                self.edge.install_once(directory, self.group, name, b"test")
            self.assertTrue(dest.is_symlink())
        with self.directory("nautobot-release") as directory:
            with patch.object(self.edge.os, "fchown", side_effect=InterruptedError):
                with self.assertRaises(InterruptedError):
                    self.edge.install_once(directory, self.group, "apprise-password", b"test")
            source = self.path / "nautobot-release/apprise-password"
            self.assertEqual(source.stat().st_mode & 0o777, 0o600)
            self.assertEqual(source.stat().st_nlink, 1)
        dest.parent.chmod(0o755)
        with self.assertRaises(PermissionError), self.directory("private"):
            self.fail("unsafe parent accepted")


if __name__ == "__main__":
    unittest.main()
