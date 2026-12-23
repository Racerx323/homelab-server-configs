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
import zlib
from contextlib import closing
from email.parser import BytesParser
from http.client import HTTPException, HTTPSConnection
from io import BytesIO
from zipfile import BadZipFile, ZipFile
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
    """Read one version from a verified image config, including base Python."""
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


def wheel_metadata(file, version, digest):
    """Inspect the hashed artifact in memory without installing or importing it."""
    name = f"nautobot_dns_models-{version}"
    url = urlsplit(file["url"])
    if (url.scheme != "https" or url.netloc != "files.pythonhosted.org"
            or not url.path.endswith("/" + file["filename"])):
        raise ValueError("unexpected artifact source")
    with urlopen(file["url"], timeout=20) as response:
        data = response.read(8_000_001)
    if len(data) > 8_000_000 or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("wheel size or hash mismatch")
    with ZipFile(BytesIO(data)) as archive:
        entry, = [i for i in archive.infolist() if i.filename == name + ".dist-info/METADATA"]
        if entry.file_size > 256_000 or entry.compress_type not in (0, 8):
            raise ValueError("unsupported wheel metadata")
        meta = BytesParser().parsebytes(archive.read(entry), headersonly=True)
    if (meta.get_all("Version") != [version] or len(meta.get_all("Name", [])) != 1
            or canonicalize_name(meta["Name"]) != "nautobot-dns-models" or meta.defects):
        raise ValueError("wheel identity mismatch")
    python, = meta.get_all("Requires-Python", [None])
    return python, meta.get_all("Requires-Dist", [])


def assess(row, core, plugin, runtime, core_python, metadata, gaps, line):
    conflicts, evidence = [], []
    missing = list(gaps)
    if not runtime:
        missing.append("verify image Python")
    elif not re.fullmatch(r"\d+\.\d+\.\d+", runtime):
        missing.append("verify image Python version")
        runtime = None
    elif not runtime.startswith(line + "."):
        conflicts.append(f"image Python {runtime} outside configured line {line}")
    for label, requirement in (("Nautobot", core_python), ("DNS Models", metadata[0])):
        try:
            spec = SpecifierSet(requirement or "")
            if not spec:
                raise ValueError
            evidence.append(f"{label} needs Python {spec}")
            if runtime and Version(runtime) not in spec:
                conflicts.append(f"{label} needs Python {spec}, found {runtime}")
        except (TypeError, ValueError):
            missing.append(f"verify {label} Python requirement")
    try:
        deps = [Requirement(item) for item in metadata[1]]
        evidence.extend(str(dep) for dep in deps)
        required, = [dep for dep in deps if canonicalize_name(dep.name) == "nautobot"]
        if required.marker or required.url or required.extras or not required.specifier:
            raise ValueError
        if Version(core) not in required.specifier:
            conflicts.append(f"DNS Models {plugin} needs Nautobot {required.specifier}, found {core}")
        if len(deps) > 1:
            missing.append("verify additional wheel dependencies in the base image")
    except (TypeError, ValueError):
        missing.append("verify DNS Models core dependency")
    row.update(core=core, plugin=plugin, python=runtime, requirements=evidence,
               missing=missing, conflicts=conflicts)
    if conflicts:
        row.update(status="Declared incompatible", detail=", ".join(conflicts))
    elif missing:
        row.update(status="Manual review needed", detail=", ".join(dict.fromkeys(missing)))
    else:
        row.update(status="Declared compatible",
                   detail=f"Nautobot {core}, DNS Models {plugin} and Python {runtime} match declarations")


def changes(config, fetch=upstream, db_version=database_version, read_wheel=wheel_metadata):
    images = config["images"]
    app = images["nautobot_base"]
    installed = str(app["accepted_version"])
    line = app["source_tag"].split("-py", 1)[1]
    plugin, = config["custom_image"]["python_artifacts"]
    current = plugin["version"]
    index = f"https://pypi.org/pypi/{plugin['package']}"
    rows = []

    def lookup(label, action):
        try:
            return action()
        except (OSError, HTTPException, ValueError, TypeError, KeyError, IndexError,
                AttributeError, BadZipFile, EOFError, RuntimeError, zlib.error) as exc:
            # Upstream exception messages may include URLs or response bodies.
            rows.append(dict(component=label, incomplete=True, status="Manual review needed",
                             detail=f"lookup incomplete ({type(exc).__name__})"))

    def stable_core():
        release = fetch("https://api.github.com/repos/nautobot/nautobot/releases/latest")
        tag = release["tag_name"]
        if release["draft"] or release["prerelease"] or not re.fullmatch(r"v?\d+\.\d+\.\d+", tag):
            raise ValueError("invalid stable release")
        return str(max(Version(installed), Version(tag.lstrip("v"))))

    def image_digest(image, label, tag):
        repo = image["reference"].split("@")[0].removeprefix("docker.io/")
        digest = lookup(f"{label} ARM64 digest", lambda: platform_digest(repo, tag, fetch))
        return repo, digest

    def artifact(label, old, new, prior, digest, notes):
        row = dict(component=label, installed=old, candidate=new, current_id=prior,
                   candidate_id=digest, notes=notes)
        rows.append(row)
        return row

    target = lookup("Nautobot release", stable_core)
    core_row = plugin_row = None
    if target:
        repo, digest = image_digest(app, "Nautobot", f"{target}-py{line}")
        if target != installed or (digest and digest != app["manifest_digest"]):
            core_row = artifact("Nautobot", installed, target, app["manifest_digest"], digest,
                                f"https://github.com/nautobot/nautobot/releases/tag/v{target}")
            runtime = lookup("Nautobot image Python", lambda: db_version(repo, digest, "PYTHON_VERSION")) if digest else None

    def latest_plugin():
        package = fetch(index + "/json")
        version = Version(package["info"]["version"])
        if version.is_prerelease or version.is_devrelease:
            raise ValueError("unstable plugin")
        return str(version), package

    def wheel(package, version):
        file, = [w for w in package["urls"] if not w["yanked"] and
                 w["filename"] == f"nautobot_dns_models-{version}-py3-none-any.whl"]
        digest = file["digests"]["sha256"]
        if not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("invalid wheel digest")
        return file, digest

    latest, package = lookup("DNS Models release", latest_plugin) or (None, None)
    if latest and Version(latest) >= Version(current):
        file, sha = lookup("DNS Models wheel", lambda: wheel(package, latest)) or (None, None)
        if Version(latest) > Version(current) or (sha and sha != plugin["sha256"]):
            plugin_row = artifact("DNS Models", current, latest, plugin["sha256"], sha,
                                  f"https://github.com/nautobot/nautobot-app-dns-models/releases/tag/v{latest}")
            candidate_meta = lookup("DNS Models candidate metadata",
                                    lambda: read_wheel(file, latest, sha)) if file else None

    def python_spec(version):
        info = fetch(f"https://pypi.org/pypi/nautobot/{version}/json")["info"]
        if info["version"] != version or canonicalize_name(info["name"]) != "nautobot":
            raise ValueError("unexpected core identity")
        return info["requires_python"]

    if core_row:
        def installed_metadata():
            source = package if latest == current else fetch(f"{index}/{current}/json")
            pinned, checksum = wheel(source, current)
            if checksum != plugin["sha256"]:
                raise ValueError("installed wheel differs")
            return read_wheel(pinned, current, checksum)

        core_spec = lookup("Nautobot candidate requirements", lambda: python_spec(target))
        pinned_meta = lookup("DNS Models installed metadata", installed_metadata)
        gaps = [] if digest else ["verify ARM64 digest"]
        assess(core_row, target, current, runtime, core_spec, pinned_meta or (None, []), gaps, line)
    if plugin_row:
        baseline = lookup("Nautobot installed requirements", lambda: python_spec(installed))
        assess(plugin_row, installed, latest, app["python_release"], baseline, candidate_meta or (None, []), [], line)
        if core_row:
            pair = dict(component="Nautobot + DNS Models")
            rows.append(pair)
            assess(pair, target, latest, runtime, core_spec, candidate_meta or (None, []), gaps, line)

    for key, label, variable, notes in (
        ("postgresql", "PostgreSQL", "PG_VERSION", "https://www.postgresql.org/docs/release/"),
        ("redis", "Redis", "REDIS_VERSION", "https://github.com/redis/redis/releases"),
    ):
        image = images[key]
        track = image["source_tag"]
        repo, digest = image_digest(image, label, track)
        if digest and digest != image["manifest_digest"]:
            version = lookup(f"{label} image version", lambda: db_version(repo, digest, variable))
            row = artifact(label, image["resolved_release"], version, image["manifest_digest"], digest, notes)
            if not version or not re.fullmatch(r"\d+(?:\.\d+)+(?:-.*)?", version):
                row.update(status="Manual review needed", detail=f"verify release line {track}")
            elif not version.startswith(track + "."):
                row.update(status="Declared incompatible", detail=f"outside configured line {track}")
            elif Version(version.split("-")[0]) < Version(image["resolved_release"].split("-")[0]):
                row.update(status="Manual review needed", detail="registry version is older than installed")
            else:
                row.update(status="Declared compatible", detail=f"Linux ARM64 on line {track}")
    return rows


def message(rows):
    sections = [f"Summary\nHost: {HOST}"]
    for row in rows:
        lines = [row["component"]]
        if "current_id" in row:
            old = row["current_id"].removeprefix("sha256:")[:12]
            new = (row["candidate_id"] or "unknown").removeprefix("sha256:")[:12]
            change = "Rebuild" if row["installed"] == row["candidate"] else "Available"
            lines.extend([f"Installed: {row['installed']} ({old})",
                          f"{change}: {row['candidate'] or 'unknown'} ({new})"])
        lines.append(f"{row['status']} — {row['detail']}")
        if "notes" in row:
            lines.extend(["Release notes", row["notes"]])
        sections.append("\n".join(lines))
    sections.append("Next step\nResolve gaps or conflicts before selection. Qualify matching choices locally."
                    "\nSee the journal for full identities.\n\nUpgrade instructions\n" + GUIDE)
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
    if rows and not any("current_id" in row for row in rows):
        raise ValueError("release discovery incomplete, see journal")
    if dry:
        print(json.dumps(message(rows), indent=2) if rows else "current")
        return
    prior = json.loads(state.read_text()) if state.exists() else {}
    if not rows:
        state.unlink(missing_ok=True)
        print("current")
        return
    key = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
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


def delivery_check():
    """One explicit transport check without release discovery or reminder writes."""
    deliver(dict(type="info", format="text", title="TEST W-015 Nautobot weekly sender",
                 body="Controlled authenticated delivery check from j2-svpi4mf."))
    print("W-015 HTTPS 200")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifests", type=Path)
    parser.add_argument("--check-endpoint", action="store_true", help="validate the configured hostname offline")
    parser.add_argument("--preview", action="store_true", help="compare manifest inputs only; never deliver or write state")
    parser.add_argument("--delivery-check", action="store_true", help="submit one controlled transport check")
    args = parser.parse_args()
    if args.delivery_check:
        if args.preview or args.check_endpoint or args.manifests:
            parser.error("--delivery-check must be used alone")
        delivery_check()
        sys.exit(0)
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
