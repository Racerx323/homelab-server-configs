# Needrestart notifications

`needrestart.sh` runs a noninteractive Debian `needrestart` scan and reports
obsolete kernels, services, and user sessions. It sends actionable alerts through
a sendmail-compatible local mail transfer agent (MTA). The accompanying
`needrestart_check` file runs the script daily from `/etc/cron.d` and retains
stdout and stderr for cron as a second reporting path.

## Requirements

- Root access
- `needrestart`
- `cron` for scheduled execution
- `coreutils` for the bounded `timeout` command
- `util-linux` for `flock`
- A sendmail-compatible MTA; the examples below use `msmtp-mta`
- A working notification destination

Install the Debian packages:

```bash
sudo apt update
sudo apt install needrestart cron coreutils msmtp msmtp-mta ca-certificates util-linux
sudo systemctl enable --now cron
systemctl is-active cron
```

Confirm that the sendmail compatibility path resolves to msmtp:

```bash
readlink -f /usr/sbin/sendmail
msmtp --version
```

Configure the relay before installing the cron job. See
[Configure msmtp for Mailrise](msmtp-mailrise.md).

## Configure the cron job

The fleet Mailrise schedule in `scripts/needrestart_check` uses these addresses:

```cron
MAILTO=notify.failure@mailrise.xyz
RECIPIENT=notify@mailrise.xyz
```

`RECIPIENT` receives direct alerts from `needrestart.sh`. `MAILTO` receives
captured script output from cron only when the command exits unsuccessfully.
Routine successful output is suppressed. These are separate reporting paths,
but both use the same sendmail-compatible MTA and are not independent delivery
channels.

The supplied schedule runs daily at 05:30. Change its five time fields if a
different schedule is required. Keep the `root` user field when installing the
file under `/etc/cron.d`.

### Which recipient does a manual run use?

Cron loads the assignments in `/etc/cron.d/needrestart_check` when it launches
the job. The scan guard passes `RECIPIENT` through to the reporter. An
interactive shell, including one started with `sudo`, does not read that cron
file.

| How you invoke the reporter | Where its direct-alert address comes from |
| --- | --- |
| Scheduled fleet job | Cron supplies `RECIPIENT` to the guard. The installed Mailrise reporter also assigns the same address internally. Keep the two settings aligned. |
| Manual run of the installed Mailrise reporter | The script sets `RECIPIENT=notify@mailrise.xyz` itself. A caller-supplied value is overwritten. |
| Manual run of an older, unrendered template | `RECIPIENT="${RECIPIENT:-}"` uses the caller's environment and defaults to empty. For fleet installation, render the reporter as described below. |

Check both installed files without running a scan or sending mail:

```bash
grep -E '^(MAILTO|RECIPIENT)=' /etc/cron.d/needrestart_check
grep '^RECIPIENT=' /usr/local/sbin/needrestart.sh
```

## Install

For a fleet Mailrise host, the onboarding task renders the reporter from the repository template. The installed reporter sets its own direct-alert recipient, including for manual invocations. For a manual Mailrise installation, run this from the repository root:

```bash
(
  set -e
  reporter=$(mktemp)
  trap 'rm -f -- "$reporter"' EXIT
  python3 Needrestart/scripts/render-mailrise-reporter.py > "$reporter"
  bash -n "$reporter"
  sudo install -o root -g root -m 755 "$reporter" /usr/local/sbin/needrestart.sh
)

sudo install -o root -g root -m 644 \
  Needrestart/scripts/needrestart_check \
  /etc/cron.d/needrestart_check
```

Files under `/etc/cron.d` must be owned by root and must not be group- or
world-writable. They do not need to be executable.

Raspberry Pi hosts may also require a kernel-image filter to prevent false
upgrade reports. Follow [Configure the Raspberry Pi kernel filter](kernel-filter.md)
before installing the supplied host-specific configuration.

## Test delivery

Complete the transport-specific connectivity and delivery tests before relying
on the scheduled job. For the LAN Mailrise configuration, follow
[Configure msmtp for Mailrise](msmtp-mailrise.md#test-mailrise-delivery).

### Test `needrestart.sh` notification output

Use `--test-notification` (or `-t`) to send a representative notification when
the host has no real restart condition:

```bash
sudo /usr/local/sbin/needrestart.sh --test-notification
```

This command sends a real message through `/usr/sbin/sendmail`, but the
subject begins with `[TEST]` and the body states that no action is required. It
includes synthetic kernel, service, and session entries to exercise multiline
formatting. The displayed delivery path ends with `Mailrise -> Apprise` when the
recipient domain is `mailrise.xyz`; other domains are shown as the destination
email host. The path identifies the sending device with `SYSTEM_ID` immediately
after `needrestart.sh`. Domain matching is case-insensitive. Test mode validates
the hostname, recipient, and sendmail path, then exits without running
`/usr/sbin/needrestart`.

Show command usage without requiring root, mail configuration, or installed
dependencies:

```bash
/usr/local/sbin/needrestart.sh --help
```

Run the commissioned reporter manually using its installed recipient:

```bash
sudo /usr/local/sbin/needrestart.sh
```

## Runtime behavior

The script:

1. Determines the host name and sender address.
2. Validates `RECIPIENT`, `/usr/sbin/sendmail`, and `/usr/sbin/needrestart`.
3. Verifies that real scans run as root.
4. Runs `/usr/sbin/needrestart -bkl` in batch mode with a five-minute timeout.
   A process that ignores graceful termination is killed after another 30 seconds.
5. Parses kernel, service, and session results.
6. Sends a direct notification when attention is required.

Configuration and scan failures are written in full to stderr for cron capture.
The cron command buffers stdout and stderr and emits that buffer only for a
nonzero exit status, so successful scans do not generate cron mail. If `flock`
cannot acquire the lock and produces no output, the cron command emits a short
failure message instead.
With the fleet Mailrise report recipient, the script sends direct failures to
`notify.failure@mailrise.xyz`. Cron also sends captured error output to its
`MAILTO` address. A job failure can therefore produce two failure notifications.
Direct failure emails are capped at 12,000 characters; cron captures the
complete report. Direct and cron-generated messages share the configured MTA.

Exit statuses:

- `0`: scan completed and any required notification was submitted successfully
- `1`: notification submission failed
- `2`: required configuration or executable is unavailable, or an option is invalid
- `124`: the scan exceeded five minutes and was terminated
- `137`: the timed-out scan ignored graceful termination and was killed
- Other nonzero values: the original `needrestart` scan failure status

## Troubleshooting

Check the relevant services and paths:

```bash
test -x /usr/sbin/sendmail
test -x /usr/sbin/needrestart
sudo /usr/sbin/needrestart -bkl
```

Cron reads `needrestart_check` independently of `/etc/crontab`; environment
variables in `/etc/crontab` are not inherited. Keep `MAILTO`, `RECIPIENT`, and
`SHELL` in the installed file.

## Raspberry Pi v8 foundation profile

`configs/profiles/rpi-v8-list-only.conf` selects only `*-v8` kernel images, processor microcode checks are disabled, and list-only restart handling is enforced; -b batch mode is implied for kernel checks. Do not select this profile for a 2712 kernel. The [foundation tasks](../foundation/README.md) require native reporting of the actual running kernel before schedule enablement.

`ansible/enable-schedule.yaml` uses the existing producer and daily schedule with
the foundation staged guard and a 96 MiB/no-swap unit for the producer and its children. It is enabled only after combined
host/application acceptance, never during package setup. Normal job notifications
use the fleet Mailrise default; no test message is part of local qualification.

The guarded schedule checks 224 MiB available before starting its separate 32 MiB
observer, then fresh 192 MiB before the scan and at least 96 MiB sampled reserve
while it runs. It preserves the real producer and existing Mailrise/cron behavior.
Insufficient headroom or overlap is a nonzero skipped run, never successful scan
acceptance. The owner foundation README describes deadlines and evidence limits.
No schedule is activated by this repository update.

## Job-success record

On NTP nodes commissioned with the guarded schedule, install the NTP owner’s completion helper and private reporting directory first, then set `ntp_record_reporting_success: true` in the schedule task inputs. Keep the stock fleet reporter. The cron lock covers the guard and the subsequent success write. A guard rejection after the reporter exits must leave the prior record intact. Other fleet hosts keep the ordinary guarded schedule.

The production reporting job publishes `/var/lib/needrestart-reporting/last-success.json`
only after the actual reporter run succeeds. Use a root-owned mode-0600 regular
file under protected, non-symlink directories and atomic publication. The Munin
[producer/reader contract](../../homelab-monitoring-observability/Munin/node/profiles/ntp/README.md#producer-success-record-contract)
owns the shared schema: version 1, `job: reporting`, `status: success`, finite
`completed_epoch`, at most 4096 bytes.

Preserve locking, quiet success, the selected daily schedule, failure status and
existing mail behavior. A lock skip, test invocation, dry run or partial failure
must not advance the record. A genuine quiet successful reporter run does.
Do not synthesize/backdate production evidence or treat sendmail acceptance as
proof of downstream receipt. NTP retention has its own independent producer;
reporter success cannot stand in for its scheduled cleanup completion.

## Raspberry Pi 5 with a 2712 kernel

Use the [2712 list-only profile](configs/profiles/rpi-2712-list-only.conf)
only after verifying the running and next boot kernel family. Install as
`/etc/needrestart/conf.d/zzz-fleet-rpi-2712.conf`, root-owned mode 0644.
Keep the vendor file and compatible kernel filter. Review conflicting or
later overrides first. For a fresh installation apply the same selection
after checking vendor configuration. Do not import the v8 setup task.
The profile sets list-only restart handling, disables ARM microcode checks
and leaves kernel hints alone. Check batch output against the actual
running release and installed 2712 images. Reassess on kernel family change.

For the Pi-hole pair use the [mail profile](../msmtp/docs/PIHOLE.md)
and [Bookworm accounting](../foundation/README.md#bookworm-scan-accounting).
Verify the diagnostic before activating the single guarded schedule.
On recovery restore prior policy bytes or absence along with the matched
schedule and reporter. Never remove a pre-existing kernel configuration.
