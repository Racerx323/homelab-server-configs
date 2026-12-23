"""Verify the private W-015 review record before invoking the two-file play."""
import argparse
import hashlib
import json
from pathlib import Path
import os
import subprocess
import tempfile
import time
import uuid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("reviewed_sha256")
    parser.add_argument("--approved-until", type=int, help="authorized Unix deadline")
    args = parser.parse_args()
    raw = args.record.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.reviewed_sha256:
        raise SystemExit("Review identity mismatch")
    plan = json.loads(raw)
    root = Path(__file__).resolve().parents[3]
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root).decode().strip() != plan["revision"]:
        raise SystemExit("Source revision changed")
    for name, expected in plan["files"].items():
        path = root / name
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit("Input changed: " + name)
    ssh = "-o StrictHostKeyChecking=yes -o BatchMode=yes -o UpdateHostKeys=no -o ControlMaster=no -o ControlPath=none"
    host = "10.1.2.170"
    observed = subprocess.check_output(
        ["ssh", *ssh.split(), "ama@" + host, "hostname -s && cat /proc/sys/kernel/random/boot_id"],
        text=True, timeout=15).splitlines()
    if len(observed) != 2 or observed[0] != "j2-svpi4mf":
        raise SystemExit("Unexpected host")
    now = int(time.time())
    live = args.approved_until is not None
    deadline = args.approved_until if live else now + 1800
    if not 900 <= deadline - now <= 1800:
        raise SystemExit("Outside maintenance window")
    values = dict(weekly_boot=str(uuid.UUID(observed[1])), weekly_deadline=deadline,
                  weekly_before=plan["before"], weekly_after=plan["after"],
                  weekly_admission="approved-replacement" if live else "inspect-only")
    with tempfile.TemporaryDirectory(prefix="weekly-") as tmp:
        env = dict(HOME=str(Path.home()), PATH=os.environ["PATH"], ANSIBLE_LOCAL_TEMP=tmp,
                   ANSIBLE_CONFIG=str(root / "Nautobot/ansible/ansible.cfg"), ANSIBLE_PIPELINING="True")
        if "SSH_AUTH_SOCK" in os.environ:
            env["SSH_AUTH_SOCK"] = os.environ["SSH_AUTH_SOCK"]
        if live:
            with args.record.with_suffix(".attempt").open("x") as marker:
                json.dump(dict(boot=values["weekly_boot"], deadline=deadline, started=now), marker)
        return subprocess.run(
            [plan["controller"], "-i", host + ",", "-u", "ama", "--ssh-common-args=" + ssh,
             "Nautobot/ansible/playbooks/replace-release-check.yaml", "-e", json.dumps(values)],
            cwd=root, env=env, timeout=240, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
