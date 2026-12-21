"""Build a Pi-hole mail change set in memory. No target access or installation."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STANDBY = "j1-svpihole00"
PREFERRED = "j1-svpihole0"
CRON = "/etc/cron.d/needrestart_check"
OLD = "/etc/cron.d/needrestart"
ACCOUNT = "/etc/msmtprc"
ALIASES = "/etc/aliases"
WEBMIN = "/etc/webmin/package-updates/config"
APT = "/etc/apt/listchanges.conf"
REPORTER = "/usr/local/sbin/needrestart.sh"
GUARD = "/usr/local/libexec/fleet/observe-needrestart.py"
POLICY = "/etc/needrestart/conf.d/zzz-fleet-rpi-2712.conf"
SMART = "/usr/local/sbin/mailrise-smartd"
REPORT = b"notify@mailrise.xyz"


def active(data):
    return [line.strip() for line in data.splitlines()
            if line.strip() and not line.lstrip().startswith(b"#")]


def recipient(data, key, section=None):
    """Replace exactly one simple address, retaining all unrelated bytes."""
    lines = data.splitlines(keepends=True)
    current = None
    found = []
    for i, line in enumerate(lines):
        if line.strip().startswith(b"["):
            current = line.strip()
        elif current == section and re.match(rb"\s*" + key + rb"\b", line, re.I):
            found.append(i)
    if len(found) != 1:
        raise ValueError("ambiguous recipient")
    i = found[0]
    match = re.fullmatch(rb"([ \t]*" + key + rb"[ \t]*=[ \t]*)([\w.+-]+@[\w.-]+|root)([ \t]*\r?\n?)", lines[i])
    if not match or (section and match[2] != b"root"):
        raise ValueError("unexpected recipient format or APT destination")
    lines[i] = match[1] + REPORT + match[3]
    return b"".join(lines)


def profile(host, before, *, healthy_pair, kernel, standby_accepted=False):
    """Map absolute names to (bytes, mode) or absence. Caller owns metadata checks."""
    if host not in (STANDBY, PREFERRED) or healthy_pair is not True:
        raise ValueError("unverified DNS pair")
    if host == PREFERRED and standby_accepted is not True:
        raise ValueError("standby acceptance required")
    if not re.fullmatch(r"[0-9][A-Za-z0-9.+~-]*-rpi-2712", kernel):
        raise ValueError("review running kernel before selecting the 2712 policy")
    policy = (ROOT / "Needrestart/configs/profiles/rpi-2712-list-only.conf").read_bytes()
    if POLICY in before and before[POLICY] != policy:
        raise ValueError("review existing 2712 policy")
    if "/etc/needrestart/conf.d/zzz-fleet-rpi-v8.conf" in before:
        raise ValueError("conflicting v8 policy")
    job = CRON if host == STANDBY else OLD
    if {CRON, OLD}.intersection(before) != {job} or [
        line.split() for line in active(before[job])
    ] != [b"30 5 * * * root /usr/local/sbin/needrestart.sh".split()]:
        raise ValueError("review installed schedule")
    if not before.get(REPORTER) or b"RECIPIENT=" not in before[REPORTER] or b"sendmail -t" not in before[REPORTER]:
        raise ValueError("review installed reporter")
    if before[SMART] != (ROOT / "smartmontools/scripts/mailrise-smartd").read_bytes():
        raise ValueError("SMART drift")
    account = (ROOT / "msmtp/configs/msmtprc").read_bytes()
    expected = active(account)
    if expected.pop() != b"account default: apprise":
        raise ValueError("fleet default changed")
    expected.insert(expected.index(b"account apprise"), b"account default: mailgun")
    # Compare the protected lookup literally. Never evaluate a baseline command.
    if active(before[ACCOUNT]) != expected:
        raise ValueError("review account, provider or protected lookup differences")
    aliases = active(before[ALIASES])
    if len(aliases) != 2 or not all(any(re.fullmatch(name + rb":[ \t]*" + value, line)
                                        for line in aliases) for name, value in (
            (b"root", re.escape(REPORT)), (b"default", rb"[\w.+-]+@[\w.-]+"))):
        raise ValueError("review local aliases")
    guard = (ROOT / "foundation/scripts/observe-needrestart.py").read_bytes()
    if GUARD in before and before[GUARD] != guard:
        raise ValueError("review existing guard")
    reporter = subprocess.check_output([sys.executable, "-I", "-B",
                                        ROOT / "Needrestart/scripts/render-mailrise-reporter.py"])
    cron = (ROOT / "Needrestart/scripts/needrestart_check").read_bytes()
    marker = b"/usr/local/sbin/needrestart.sh 2>&1"
    command = (b"/usr/bin/timeout --signal=TERM --kill-after=5s 470s /usr/bin/python3 -I -B "
               + GUARD.encode() + b" --guard --producer")
    if cron.count(marker) != 1 or command not in (ROOT / "Needrestart/ansible/enable-schedule.yaml").read_bytes():
        raise ValueError("review fleet schedule")
    changes = {
        POLICY: (policy, 0o644),
        GUARD: (guard, 0o755),
        REPORTER: (reporter, 0o755),
        WEBMIN: (recipient(before[WEBMIN], b"sched_email"), None),
        APT: (recipient(before[APT], b"email_address", b"[apt]"), None),
        ALIASES: ((ROOT / "msmtp/configs/msmtp_aliases").read_bytes(), 0o644),
        ACCOUNT: (account, 0o644),
    }
    if job == OLD:
        changes[OLD] = None
    changes[CRON] = (cron.replace(marker, command + b" --cgroup-peaks 2>&1"), 0o644)
    return changes
