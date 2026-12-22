"""Destructive only in a disposable networkless Podman root. See PIHOLE.md and PI4.md."""
import contextlib
import io
import os
import socket
import shutil
from unittest.mock import patch
import socketserver
import subprocess
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pihole_profile as p
import standby_mail as deploy

if (__name__ != "__main__" or not __debug__ or not Path("/run/.containerenv").is_file()
        or os.environ.get("W040_DISPOSABLE") != "yes" or os.getuid() != 0
        or {item.name for item in Path("/sys/class/net").iterdir()} != {"lo"}
        or socket.gethostbyname("mailrise.local.theama.co") != "127.0.0.1"):
    raise SystemExit("requires the documented disposable container")

messages = []


class Sink(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(5)
        self.wfile.write(b"220 localhost\r\n")
        recipients = []
        for line in self.rfile:
            verb = line.split()[0].upper()
            if verb == b"MAIL":
                sender = line.split(b"<")[1].split(b">")[0]
            if verb == b"RCPT":
                recipients.append(line.split(b"<")[1].split(b">")[0])
            if verb == b"DATA":
                self.wfile.write(b"354 data\r\n")
                body = b"".join(iter_until_dot(self.rfile))
                messages.append((sender, recipients, body))
            if verb == b"QUIT":
                self.wfile.write(b"221 bye\r\n")
                return
            self.wfile.write(b"250 OK\r\n")


def iter_until_dot(stream):
    for line in stream:
        if line == b".\r\n":
            return
        yield line
    raise EOFError


def run(*args, data=b"", status=0):
    result = subprocess.run(args, input=data, capture_output=True, timeout=12)
    assert result.returncode == status, (args[0], result.returncode, result.stderr[:240])
    return result


def expect(address):
    assert len(messages) == 1, len(messages)
    sender, destinations, body = messages.pop()
    assert sender == socket.gethostname().encode() + b"@local.theama.co", sender
    assert destinations == [address], destinations
    return body


def install(name, item):
    path = Path(name)
    if item is None:
        path.unlink(missing_ok=True)
    else:
        data, mode = item
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        if mode:
            path.chmod(mode)


def snapshot(name):
    path = Path(name)
    return (path.read_bytes(), path.stat().st_mode & 0o7777) if path.exists() else None


def refuse(host, files, **options):
    options.setdefault("kernel", "6.12.119+rpt-rpi-2712")
    try:
        p.profile(host, files, **options)
    except ValueError:
        return
    raise AssertionError("unexpected admission")


def check_routes(apt, webmin):
    failure = b"notify.failure@mailrise.xyz"
    mail = "/usr/sbin/sendmail"
    assert Path(mail).resolve() == Path("/usr/bin/msmtp")
    assert Path(p.CRON).read_bytes().count(b"30 5 * * * root ") == 1 and not Path(p.OLD).exists()
    assert b"MAILTO=" + failure in Path(p.CRON).read_bytes()
    assert b"RECIPIENT=" + p.REPORT in Path(p.CRON).read_bytes()
    assert Path(p.WEBMIN).read_bytes() == webmin.replace(b"legacy@example.invalid", p.REPORT)
    assert Path(p.APT).read_bytes() == apt.replace(b"email_address=root", b"email_address=" + p.REPORT)
    implicit = run(mail, "--pretend", "user@example.invalid")
    assert b"host = mailrise.local.theama.co" in implicit.stdout
    assert b"auth = none" in implicit.stdout and b"tls = off" in implicit.stdout
    install("/etc/msmtp/secrets/mailgun-password", (b"fixture-only\n", 0o600))
    result = run("/usr/bin/msmtp", "--pretend", "--account=mailgun", "user@example.invalid")
    assert b"host = smtp.mailgun.org" in result.stdout and b"tls = on" in result.stdout
    for name, recipient in (("root", failure), ("daemon", p.REPORT)):
        run(mail, "-i", "-FCronDaemon", name, data=b"Subject: cron\n\noutput\n")
        expect(recipient)
    run("sendmail", "-t", data=b"To: " + p.REPORT + b"\nSubject: packages\n\nsummary\n")
    expect(p.REPORT)
    payload = b"change\n" * 12000
    run(mail, p.REPORT, data=b"Subject: apt\n\n" + payload)
    assert expect(p.REPORT).count(b"change\r\n") == 12000
    for part in (b"1/2", b"2/2"):
        run(mail, p.REPORT, data=b"Subject: apt " + part + b"\n\n" + payload[:42000])
        assert part in expect(p.REPORT)
    run(p.SMART, "-s", "disk", p.REPORT, data=b"disk\n")
    expect(p.REPORT)
    run("bash", "-n", p.REPORTER)
    run("perl", "-e", """
        our %nrconf = (kernelhints => 0);
        do $ARGV[0];
        die $@ if $@;
        die unless $nrconf{restart} eq "l" && $nrconf{check_microcode} == 0
            && $nrconf{kernelhints} == 0;
        my $filter = $nrconf{kernelfilter};
        die unless "vmlinuz-6.12.119+rpt-rpi-2712" =~ $filter
            && "/boot/vmlinuz-6.12.119+rpt-rpi-2712" =~ $filter;
        die if grep { /$filter/ } qw(vmlinuz-6.12-rpi-v8 vmlinuz-6.12-rpi-2712.bak);
    """, p.POLICY)
    compile(Path(p.GUARD).read_bytes(), p.GUARD, "exec")
    # Exercise the cron shell around a substitute command, never launch systemd.
    line = Path(p.CRON).read_text().split(" * * * root ")[1].replace(r"\%", "%")
    assert "--guard --producer --cgroup-peaks 2>&1" in line
    start = line.index("/usr/bin/timeout")
    end = line.index(" 2>&1", start)
    for command, status in (("echo quiet", 0), ("/bin/false", 1)):
        result = run("bash", "-c", line[:start] + command + line[end:], status=status)
        assert bool(result.stdout) == bool(status)
    for response, rc, recipient in (("echo NEEDRESTART-KSTA: 1", 0, None),
                                    ("echo NEEDRESTART-KSTA: 3", 0, p.REPORT),
                                    ("exit 7", 7, failure)):
        install("/usr/sbin/needrestart", (b"#!/bin/sh\n" + response.encode() + b"\n", 0o755))
        run(p.REPORTER, status=rc)
        if recipient:
            expect(recipient)
        assert not messages
    Path(mail).rename(mail + ".off")
    run(p.REPORTER, status=2)
    Path(mail + ".off").rename(mail)
    assert not messages


def exercise_transaction(host, before, changes):
    boot = deploy.BOOT.read_text().strip()
    for name in before:
        gid, mode = deploy.metadata(name)
        if gid:
            os.chown(name, 0, gid)
        Path(name).chmod(mode)
    original = {name: deploy.read(name) for name in (*deploy.order(host), p.SMART)}
    missing = [d for d in deploy.DIRS if not d.exists()]

    def deny(phase, *args):
        try:
            deploy.transaction(phase, *args, host=host)
        except (ValueError, FileExistsError):
            return
        raise AssertionError(phase)

    def cli(phase, *args):
        output = io.StringIO()
        argv = ["standby_mail.py", phase, boot, *args, "--pair-and-window-checked"]
        if host == p.PREFERRED:
            argv.append("--preferred-after-standby-acceptance")
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(output):
            deploy.main()
        return output.getvalue().strip()

    with patch.object(deploy.platform, "release", return_value="6.12.119+rpt-rpi-2712"):
        deny("prepare", "wrong-boot")
        for changed in (before[p.APT].replace(b"news", b"both"), before[p.APT] + b"other=true\n"):
            Path(p.APT).write_bytes(changed)
            deny("prepare", boot)
        Path(p.APT).write_bytes(before[p.APT])
        Path(p.WEBMIN).chmod(0o644)
        deny("prepare", boot)
        Path(p.WEBMIN).chmod(0o600)
        other = p.PREFERRED if host == p.STANDBY else p.STANDBY
        try:
            deploy.transaction("prepare", boot, host=other)
        except ValueError as exc:
            assert "identity" in str(exc)
        else:
            raise AssertionError("wrong target accepted")
        conflict = Path(p.CRON if host == p.PREFERRED else p.OLD)
        conflict.symlink_to("missing")
        deny("prepare", boot)
        conflict.unlink()
        if host == p.PREFERRED:
            Path("/usr/lib/sendmail").symlink_to("/usr/bin/msmtp")
            deny("prepare", boot)
            Path("/usr/lib/sendmail").unlink()
        for stop in range(len(changes) + 1):
            receipt = cli("prepare")
            assert deploy.STATE.stat().st_mode & 0o777 == 0o700
            assert deploy.BACKUP.stat().st_mode & 0o777 == 0o600
            deny("apply", boot, "wrong")
            deny("apply", boot + "x", receipt)
            if host == p.PREFERRED and stop == 0:
                Path(p.CRON).write_bytes(b"concurrent")
                deny("apply", boot, receipt)
                assert Path(p.OLD).read_bytes() == before[p.OLD]
                Path(p.CRON).unlink()
            real = deploy.replace

            def interrupt(name, old, new):
                if name == deploy.order(host)[stop]:
                    raise InterruptedError
                real(name, old, new)
                assert not (Path(p.OLD).exists() and Path(p.CRON).exists())

            if stop < len(changes):
                with patch.object(deploy, "replace", interrupt):
                    try:
                        deploy.transaction("apply", boot, receipt, host=host)
                    except InterruptedError:
                        pass
                    else:
                        raise AssertionError("missing interruption")
                deny("verify", boot, receipt)
            else:
                cli("apply", receipt)
                cli("verify", receipt)
                check_routes(before[p.APT], before[p.WEBMIN])
                Path(p.WEBMIN).write_bytes(b"concurrent")
                deny("recover", boot, receipt)
                assert Path(p.WEBMIN).read_bytes() == b"concurrent"
                Path(p.WEBMIN).write_bytes(changes[p.WEBMIN][0])
            if host == p.PREFERRED and stop == len(changes) - 1:
                assert not Path(p.OLD).exists() and not Path(p.CRON).exists()
            cli("recover", receipt)
            deny("apply", boot, receipt)
            deny("recover", boot, receipt)
            assert all(deploy.read(n) == v for n, v in original.items())
            assert all(not d.exists() for d in missing)
            shutil.rmtree(deploy.STATE)
    print(host, "transaction, drift, replay and recovery passed at", len(changes) + 1, "boundaries")


def exercise(host):
    job = p.CRON if host == p.STANDBY else p.OLD
    if host == p.PREFERRED:
        Path("/usr/lib/sendmail").unlink(missing_ok=True)
    conf = (p.ROOT / "msmtp/configs/msmtprc").read_bytes()
    before = {
        job: b"30 5 * * * root /usr/local/sbin/needrestart.sh\n",
        p.ACCOUNT: conf.replace(b"account default: apprise", b"").replace(
            b"account apprise", b"account default: mailgun\naccount apprise"),
        p.ALIASES: b"root: notify@mailrise.xyz\ndefault: legacy@example.invalid\n",
        p.APT: (b"[apt]\nfrontend=pager\nwhich=news\nemail_address=root\nemail_format=text\n"
                b"confirm=false\nheaders=false\nreverse=false\nsave_seen=/var/lib/apt/listchanges.db\n"),
        p.WEBMIN: b"sched_action=2\nsched_email=legacy@example.invalid\n",
        p.REPORTER: b"#!/bin/bash\nRECIPIENT=legacy@example.invalid\n/usr/sbin/sendmail -t\n",
        p.SMART: (p.ROOT / "smartmontools/scripts/mailrise-smartd").read_bytes(),
    }
    if host == p.PREFERRED:
        before[p.WEBMIN] = b"sched_email=legacy@example.invalid\nsched_action=2\n"
    for name in (p.CRON, p.OLD, p.GUARD, p.POLICY):
        install(name, None)
    for name, value in before.items():
        install(name, (value, 0o755 if name.startswith("/usr/") else 0o640))
    options = dict(kernel="6.12.119+rpt-rpi-2712", healthy_pair=True, standby_accepted=host == p.PREFERRED)
    refuse(host, before, healthy_pair=False, standby_accepted=True)
    refuse(p.PREFERRED, before, healthy_pair=True)
    refuse(host, before | {p.OLD: before[job], p.CRON: before[job]}, **options)
    for name, extra in ((p.ACCOUNT, b"account unknown"), (p.ALIASES, b"extra: root"),
                        (p.WEBMIN, b"sched_email=other"), (p.APT, b"email_address=root"),
                        (p.SMART, b"drift"), (job, before[job])):
        refuse(host, before | {name: before[name] + extra}, **options)
    refuse(host, before, **(options | {"kernel": "6.12.119+rpt-rpi-v8"}))
    refuse(host, before | {p.POLICY: b"unknown"}, **options)
    refuse(host, before | {"/etc/needrestart/conf.d/zzz-fleet-rpi-v8.conf": b""}, **options)
    changes = p.profile(host, before, **options)
    assert p.SMART not in changes
    exercise_transaction(host, before, changes)


def check_pi4():
    """Compare cron output and alias effects independently of Pi-hole deployment."""
    import fcntl

    assert Path("/usr/sbin/sendmail").resolve() == Path("/usr/bin/msmtp")
    failure = b"notify.failure@mailrise.xyz"
    legacy = b"legacy@example.invalid"
    install(p.ACCOUNT, ((p.ROOT / "msmtp/configs/msmtprc").read_bytes(), 0o644))
    original = (b"default: " + legacy + b"\n", 0o644)
    install(p.ALIASES, original)
    install(p.REPORTER, (run("python3", "-IB", str(
        p.ROOT / "Needrestart/scripts/render-mailrise-reporter.py")).stdout, 0o755))
    schedule = (p.ROOT / "Needrestart/scripts/needrestart_check").read_text()
    settings = [line for line in schedule.splitlines() if line and not line.startswith("#")]
    assert settings[:-1] == ["SHELL=/bin/bash", "MAILTO=" + failure.decode(),
                             "RECIPIENT=" + p.REPORT.decode()]
    prefix = "30 5 * * * root "
    assert settings[-1].startswith(prefix)
    # Cron consumes the escape before percent signs, then runs the configured shell.
    command = settings[-1][len(prefix):].replace(r"\%", "%")
    assert "%" not in settings[-1].replace(r"\%", "")

    def cron_mail(dest, output, expected):
        assert output
        run("/usr/sbin/sendmail", "-i", "-FCronDaemon", dest,
            data=b"Subject: cron\n\n" + output)
        expect(expected)

    def scan(body):
        install("/usr/sbin/needrestart", (b"#!/bin/sh\n" + body + b"\n", 0o755))

    def job(status):
        result = run("env", *settings[:3], "/bin/bash", "-c", command, status=status)
        return result.stdout + result.stderr

    scan(b"echo NEEDRESTART-KSTA: 1")
    cron_mail("root", run(p.REPORTER).stdout, legacy)
    assert not job(0) and not messages
    scan(b"exit 7")
    output = job(7)
    expect(failure)
    cron_mail(failure.decode(), output, failure)
    scan(b"echo NEEDRESTART-KSTA: 1")
    install(p.ALIASES, ((p.ROOT / "msmtp/configs/msmtp_aliases").read_bytes(), 0o644))
    cron_mail("root", b"failure", failure)
    cron_mail("daemon", b"report", p.REPORT)
    assert not job(0) and not messages
    scan(b"echo NEEDRESTART-KSTA: 3")
    assert not job(0)
    expect(p.REPORT)
    scan(b"exit 7")
    output = job(7)
    expect(failure)
    cron_mail(failure.decode(), output, failure)
    with open("/run/lock/needrestart-check.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        output = job(1)
        assert b"lock" in output and not messages

    # External mail must retain explicit provider selection. Only use a dummy lookup here.
    install("/etc/msmtp/secrets/mailgun-password", (b"fixture-only\n", 0o600))
    external = run("/usr/bin/msmtp", "--pretend", "--account=mailgun", "user@example.invalid")
    assert b"host = smtp.mailgun.org" in external.stdout and b"tls = on" in external.stdout
    # Explicit destinations must survive both alias selections.
    for aliases in (snapshot(p.ALIASES), original):
        install(p.ALIASES, aliases)
        for subject in (b"Webmin", b"APT", b"SMART"):
            run("sendmail", "-t", data=b"To: " + p.REPORT + b"\nSubject: " + subject + b"\n\nreport\n")
            expect(p.REPORT)
        cron_mail("root", b"root", legacy if aliases == original else failure)
        cron_mail("daemon", b"ordinary", legacy if aliases == original else p.REPORT)
        cron_mail("external@example.invalid", b"external", b"external@example.invalid")
    assert snapshot(p.ALIASES) == original and not messages
    print("Pi 4 cron, aliases, explicit reports, failure, overlap and alias restoration passed")


with socketserver.TCPServer(("127.0.0.1", 8025), Sink) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if socket.gethostname() == "j2-svpi4mf":
        check_pi4()
    else:
        exercise(socket.gethostname())
    server.shutdown()
