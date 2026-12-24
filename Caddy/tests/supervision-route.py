"""Run inside the disposable Caddy validation image with networking disabled."""
import base64
import http.client
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time


def run():
    source = Path(sys.argv[1]).read_text()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        credentials = {}
        accounts = [("monitoring-supervision", "monitoring-supervision.users"),
                    ("nautobot-weekly", "apprise-weekly.users")]
        kuma = "kuma-weekly"
        if "import /etc/caddy/private/kuma-weekly.users*" in source:
            accounts.append((kuma, "kuma-weekly.users"))
        windows, alerts = 'windows-reposync', 'kuma-alerts'
        if '@reposync' in source:
            accounts.extend((name, name + '.users') for name in (windows, alerts))
        for name, filename in accounts:
            password = secrets.token_urlsafe(36)
            digest = subprocess.check_output(["caddy", "hash-password"], input=password.encode() + b"\n").strip()
            (path / filename).write_bytes(name.encode() + b" " + digest + b"\n")
            credentials[name] = password
        (path / "apprise-edge.header").write_text("header_up Authorization synthetic\n")
        config = path / "Caddyfile"
        first = source.index("\t@weekly")
        config.write_text("{\n admin off\n}\nhttp://127.0.0.1:18081 {\n" +
                          source[first:].replace("/etc/caddy/private/", work + "/")
                          .replace("10.1.2.170 fd36:5aa8:6971:1::170", "127.0.0.2")
                          .replace("10.1.3.75 fd36:5aa8:6971:1::75", "127.0.0.3")
                          .replace("10.1.3.141 fd36:5aa8:6971:1:329a:fbf1:cd87:5b72", "127.0.0.5"))
        subprocess.run(["caddy", "validate", "--config", str(config)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Terminate after auth so the real upstream is never contacted.
        data = config.read_text()
        block = data[data.index("\t\t\treverse_proxy"):data.index("\n\t\t}\n\t}")]
        if data.count(block) != 2 + int(windows in credentials):
            raise ValueError("unexpected upstream")
        config.write_text(data.replace(block, "respond 204"))
        proc = subprocess.Popen(["caddy", "run", "--config", str(config)],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(40):
                time.sleep(0.05)
                try:
                    conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=1)
                    conn.connect()
                    conn.close()
                    break
                except ConnectionRefusedError:
                    continue
            def check(node, user, expected, method="POST", suffix="", wrong=False):
                conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=3,
                                                  source_address=("127.0.0." + node, 0))
                headers = {}
                if user:
                    pw = "wrong" if wrong else credentials[user]
                    headers["Authorization"] = "Basic " + base64.b64encode((user + ":" + pw).encode()).decode()
                conn.request(method, "/notify/apprise" + suffix, headers=headers)
                code = conn.getresponse().status
                conn.close()
                if code != expected:
                    raise ValueError((node, user, method, suffix, code, expected))
            weekly, supervisor = "nautobot-weekly", "monitoring-supervision"
            check("2", weekly, 204)
            check("3", supervisor, 204)
            check("2", supervisor, 401)
            check("3", weekly, 401)
            check("3", None, 401)
            check("3", supervisor, 401, wrong=True)
            check("4", supervisor, 403)
            check("3", supervisor, 403, "GET")
            check("3", supervisor, 403, suffix="?test")
            if kuma in credentials:
                check("3", kuma, 204)
                check("2", kuma, 401)
                check("3", kuma, 401, wrong=True)
                check("4", kuma, 403)
                check("3", kuma, 403, "GET")
                check("3", kuma, 403, suffix="?test")
                if windows in credentials:
                    for node, user, other in [('5', windows, alerts), ('3', alerts, windows)]:
                        check(node, user, 204)
                        check(node, other, 401)
                        check(node, None, 401)
                        check(node, user, 401, wrong=True)
                        check('2', user, 401)
                        check('4', user, 403)
                        check(node, user, 403, "GET")
                        check(node, user, 403, suffix="?test")
                    # Translate removal of each verifier into the running test server.
                    for revoked in (alerts, windows):
                        verifier = path / (revoked + '.users')
                        original = verifier.read_bytes()
                        verifier.unlink()
                        for removed in (True, False):
                            if not removed:
                                verifier.write_bytes(original)
                            proc.terminate()
                            proc.wait(timeout=5)
                            proc = subprocess.Popen(["caddy", "run", "--config", str(config)],
                                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                            for _ in range(60):
                                try:
                                    check("2", weekly, 204)
                                    break
                                except ConnectionRefusedError:
                                    time.sleep(0.05)
                            else:
                                raise RuntimeError('Caddy restart failed')
                            check("3", supervisor, 204)
                            check("3", kuma, 204)
                            for node, account in (("3", alerts), ("5", windows)):
                                check(node, account, 401 if removed and account == revoked else 204)
                    print("Individual revocation and restoration passed")
                    print("Five matched accounts and twenty-six denials passed")
                else:
                    print("Three matched accounts and twelve denials passed")
            else:
                print("Two matched accounts and seven denials passed")
        finally:
            proc.terminate()
            proc.wait(timeout=5)


if __name__ == "__main__":
    run()
