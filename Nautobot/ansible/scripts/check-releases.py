#!/usr/bin/python3
"""Compare the accepted Nautobot stack with stable upstream releases."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import ssl
import stat
import subprocess
import sys
import time
from contextlib import closing
from http.client import HTTPSConnection
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version
import yaml

# Set only after the notification owner approves the proxy and trust chain.
APPRISE_HOST = "apprise.local.theama.co"
GUIDE = "https://github.com/Racerx323/homelab-server-configs/blob/main/Nautobot/docs/OPERATIONS.md#application-upgrades"
STATE = Path.home() / ".local/state/nautobot-release-check/last.json"
HOST = "j2-svpi4mf"


def upstream(url):
    with urlopen(Request(url, headers={"User-Agent": "nautobot-fleet-release-check"}), timeout=20) as response:
        data = response.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError("upstream metadata exceeds limit")
    return json.loads(data)


def platform_digest(repository, tag, fetch):
    data = fetch(f"https://hub.docker.com/v2/repositories/{repository}/tags/{tag}")
    matches = [i["digest"] for i in data["images"] if i["os"] == "linux" and
               i["architecture"] == "arm64" and i.get("variant") in (None, "", "v8")]
    if len(matches) != 1 or not re.fullmatch(r"sha256:[0-9a-f]{64}", matches[0]):
        raise ValueError(f"{repository}:{tag}: expected one Linux ARM64 digest")
    return matches[0]


def database_version(repository, digest, variable):
    token = upstream("https://auth.docker.io/token?service=registry.docker.io&scope=repository:"
                     + repository + ":pull")["token"]
    headers = {"Accept":
               "application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"}
    def blob(kind, identity):
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", identity):
            raise ValueError("invalid registry digest")
        request = Request(f"https://registry-1.docker.io/v2/{repository}/{kind}/{identity}", headers=headers)
        request.add_unredirected_header("Authorization", "Bearer " + token)
        with urlopen(request, timeout=20) as response:
            data = response.read(2_000_001)
        if len(data) > 2_000_000 or "sha256:" + hashlib.sha256(data).hexdigest() != identity:
            raise ValueError("registry digest mismatch")
        return json.loads(data)
    manifest = blob("manifests", digest)
    config = blob("blobs", manifest["config"]["digest"])
    versions = [v.split("=", 1)[1] for v in config["config"]["Env"] if v.startswith(variable + "=")]
    if len(versions) != 1 or not re.fullmatch(r"[0-9][a-zA-Z0-9.+~_-]*", versions[0]):
        raise ValueError(f"unknown {repository} version")
    return versions[0]


def changes(config, fetch=upstream, db_version=database_version):
    rows = []
    images = config["images"]
    app = images["nautobot_base"]
    installed = str(app["accepted_version"])
    release = fetch("https://api.github.com/repos/nautobot/nautobot/releases/latest")
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not re.fullmatch(r"v?\d+\.\d+\.\d+", tag):
        raise ValueError("invalid Nautobot stable release")
    target = max(Version(installed), Version(tag.lstrip("v")))
    python_line = app["source_tag"].split("-py", 1)[1]
    plugin, = config["custom_image"]["python_artifacts"]
    name = plugin["package"]
    package = fetch(f"https://pypi.org/pypi/{name}/json")
    latest = Version(package["info"]["version"])
    if latest.is_prerelease or latest.is_devrelease:
        raise ValueError("PyPI returned a development release")
    def constraints(info):
        reqs = [Requirement(s) for s in info.get("requires_dist") or []]
        specs = [r.specifier for r in reqs if canonicalize_name(r.name) == "nautobot" and r.marker is None]
        if len(specs) != 1:
            raise ValueError("DNS Models Nautobot compatibility is inconclusive")
        return specs[0]
    latest_spec = constraints(package["info"])
    installed_spec = (latest_spec if latest == Version(plugin["version"]) else
                      constraints(fetch(f"https://pypi.org/pypi/{name}/{plugin['version']}/json")["info"]))
    for key, label, image_tag, notes in (
        ("nautobot_base", "Nautobot", f"{target}-py{python_line}",
         f"https://github.com/nautobot/nautobot/releases/tag/v{target}"),
        ("postgresql", "PostgreSQL", images["postgresql"]["source_tag"], "https://www.postgresql.org/docs/release/"),
        ("redis", "Redis", images["redis"]["source_tag"], "https://github.com/redis/redis/releases"),
    ):
        image = images[key]
        repo = image["reference"].split("@")[0].removeprefix("docker.io/")
        digest = platform_digest(repo, image_tag, fetch)
        if digest != image["manifest_digest"] or (key == "nautobot_base" and target > Version(installed)):
            detail = (f"Installed DNS Models {plugin['version']} declares Nautobot {installed_spec}. "
                      f"Candidate {'matches' if target in installed_spec else 'requires plugin review'}."
                      if key == "nautobot_base" else f"Track {image_tag}; review the platform digest.")
            rows.append(dict(component=label, installed=image["resolved_release"], candidate=(str(target) if key == "nautobot_base" else
                                 db_version(repo, digest, "PG_VERSION" if key == "postgresql" else "REDIS_VERSION")),
                             current_id=image["manifest_digest"], candidate_id=digest, detail=detail, notes=notes))
    if latest >= Version(plugin["version"]):
        wheels = [w for w in package["urls"] if not w["yanked"] and w["filename"].endswith("-py3-none-any.whl")]
        if len(wheels) != 1 or not re.fullmatch("[0-9a-f]{64}", wheels[0]["digests"]["sha256"]):
            raise ValueError("missing unique installable DNS Models wheel")
        if latest == Version(plugin["version"]) and wheels[0]["digests"]["sha256"] == plugin["sha256"]:
            return rows
        python_ok = Version(app["python_release"]) in SpecifierSet(package["info"].get("requires_python") or "")
        rows.append(dict(component="DNS Models", installed=plugin["version"], candidate=str(latest),
                         current_id=plugin["sha256"], candidate_id=wheels[0]["digests"]["sha256"],
                         detail=f"Requires Nautobot {latest_spec}. Installed core "
                                f"{'matches' if Version(installed) in latest_spec else 'requires review'}. "
                                f"Python {app['python_release']} {'matches' if python_ok else 'requires review'}. ",
                         notes=f"https://github.com/nautobot/nautobot-app-dns-models/releases/tag/v{latest}"))
    return rows


def message(rows):
    sections = [f"Summary\nHost: {HOST}"]
    for row in rows:
        old = row["current_id"].removeprefix("sha256:")[:12]
        new = row["candidate_id"].removeprefix("sha256:")[:12]
        sections.append(f"{row['component']}\nInstalled: {row['installed']} ({old})\n"
                        f"Available: {row['candidate']} ({new})\nRelease notes\n{row['notes']}")
    sections.append("Next step\nReview compatibility and the full digests in the checker journal before upgrading."
                    "\n\nUpgrade instructions\n" + GUIDE)
    return dict(type="info", format="text", title=f"[Nautobot] Updates available on {HOST}", body="\n\n".join(sections))


class BeforePostError(Exception):
    """A transient connection failure before any HTTP request bytes."""


def notification_url():
    if APPRISE_HOST != "apprise.local.theama.co":
        raise ValueError("unapproved Apprise destination")
    return f"https://{APPRISE_HOST}/notify/apprise"


def sender_authorization():
    directory = os.environ.get("CREDENTIALS_DIRECTORY", "")
    if not Path(directory).is_absolute():
        raise PermissionError("missing service credentials")
    path = Path(directory) / "apprise-password"
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise PermissionError("unsafe sender credential")
        value = source.read(74)
    # One line of printable ASCII, within bcrypt's byte limit.
    password = value.removesuffix(b"\n")
    if not re.fullmatch(rb"[!-~]{24,72}", password):
        raise ValueError("invalid sender credential")
    return "Basic " + base64.b64encode(b"nautobot-weekly:" + password).decode("ascii")


def deliver(payload):
    endpoint = urlsplit(notification_url())
    authorization = sender_authorization()
    body = json.dumps(payload).encode()
    with closing(HTTPSConnection(endpoint.hostname, timeout=15, context=ssl.create_default_context())) as conn:
        try:
            conn.connect()
        except socket.gaierror as error:
            if error.errno != socket.EAI_AGAIN:
                raise
            raise BeforePostError("temporary DNS failure") from error
        except (ConnectionError, TimeoutError) as error:
            raise BeforePostError("connection unavailable") from error

        # Once request() starts, even a lost response can mean accepted delivery.
        conn.request("POST", endpoint.path, body, {"Content-Type": "application/json",
                                                   "Authorization": authorization})
        with conn.getresponse() as response:
            if response.status != 200:
                raise ValueError(f"Apprise HTTP {response.status}")


def report(rows, state, dry=False, send=deliver, now=None, sleep=time.sleep):
    for row in rows:
        print(json.dumps(row), file=sys.stderr, flush=True)
    if dry:
        print(json.dumps(message(rows), indent=2) if rows else "current")
        return
    prior = json.loads(state.read_text()) if state.exists() else {}
    if not rows:
        state.unlink(missing_ok=True)
        print("current")
        return
    key = [[r[k] for k in ("component", "current_id", "candidate_id")] for r in rows]
    now = int(time.time()) if now is None else now
    if prior.get("key") == key and 0 <= now - prior["sent"] < 518400:
        print("already notified")
        return
    state.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    payload = message(rows)
    for attempt in range(1, 5):
        try:
            send(payload)
            break
        except BeforePostError as error:
            print(f"Apprise attempt {attempt} failed: {type(error).__name__}", flush=True)
            if attempt == 4:
                raise
            sleep(900)
    temp = state.with_suffix(".tmp")
    temp.write_text(json.dumps(dict(sent=now, key=key)))
    temp.replace(state)
    print("accepted by Apprise")


def verify_running(config, qualified):
    if socket.gethostname() != HOST:
        raise ValueError("wrong host")
    for role in ("web", "worker", "scheduler", "postgresql", "redis"):
        fmt = "{{.State.Running}} {{.Image}}"
        expected = qualified["image_id"] if role in ("web","worker","scheduler") else config["images"][role]["manifest_digest"]
        raw = subprocess.check_output(["/usr/bin/podman","inspect","--type","container","--format",fmt,
                                       "nautobot-"+role], text=True, timeout=15).strip()
        active, identity = raw.split()
        if role in ("postgresql", "redis"):
            identity = subprocess.check_output(["/usr/bin/podman", "image", "inspect", "--format", "{{.Digest}}",
                                                identity], text=True, timeout=15).strip()
        if active != "true" or identity.removeprefix("sha256:") != expected.removeprefix("sha256:"):
            raise ValueError(f"running {role} differs from accepted baseline")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifests", type=Path)
    parser.add_argument("--check-endpoint", action="store_true", help="validate the configured hostname offline")
    parser.add_argument("--preview", action="store_true", help="compare manifest inputs only; never deliver or write state")
    args = parser.parse_args()
    if not args.preview or args.check_endpoint:
        notification_url()
    if args.check_endpoint:
        sys.exit(0)
    if not args.manifests:
        parser.error("--manifests is required")
    os.umask(0o077)
    config = yaml.safe_load((args.manifests/"desired-state.yaml").read_text())
    qualified = json.loads((args.manifests/"qualified-image.json").read_text())
    if not args.preview:
        sender_authorization()
        verify_running(config, qualified)
    report(changes(config), STATE, args.preview)
