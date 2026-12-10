# Fresh Raspberry Pi NTP host commissioning

This is the fleet-owned prerequisite procedure for the NTP clockmaker trial.
It is an attended command procedure, not a standalone installer. The requesting
NTP operation binds the image, host, interface, addresses, executable inputs,
permitted reboots, deadline and recovery medium. This document grants no live
permission. Keep the serving peer and its antenna power unchanged.

## Before first boot

Record the verified image release and replacement-card identity. Preserve the
working card intact. Inspect the replacement boot partition and retain exact
`config.txt` and `cmdline.txt` bytes. Publish only the reviewed candidates, then
read back both hashes before inserting the card. A partial save is not ready to
boot: restore both original files and verify them, or leave the replacement card
out. This is offline replacement media; the working server remains running.

For the current Pi 4 / Uputronics revision 6.4 trial, the reviewed additions are
UART enablement, I2C, `disable-bt`, GPIO18 PPS and RV3028. Remove only the serial
login-console token; preserve `console=tty1`, root PARTUUID and all other boot
arguments. Do not copy another host's boot file or add legacy fan/overclock tweaks.
Use the vendor default Raspberry Pi EEPROM release channel and the packaged boot updater. Preserve ordinary signed APT delivery. Inspect staged firmware before scheduling reboots so the operator can account for when the bootloader changes.

## Console and access

At the first-boot KVM, record the actual hostname, image/OS, Ethernet address and
SSH fingerprint. Obtain the DHCP address from the operator. Use native commands:

```sh
hostname
cat /etc/os-release
uname -m
cat /proc/sys/kernel/random/boot_id
findmnt -no SOURCE,FSTYPE,OPTIONS /
findmnt -no SOURCE,FSTYPE,OPTIONS /boot/firmware
ip -j address show
ip -j route show
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
cloud-init status --long
sudo -v
sudo -n true
```

A cloud-init error or incomplete first boot needs assessment before updates.
Do not treat exit status alone as a complete cloud-init result. Confirm Trixie/
VERSION_ID 13, aarch64 and the reviewed hostname. A historical boot ID is not an
admission requirement; bind the new one and permit only declared reboot changes.

If the approved key was not provisioned, install its reviewed **public** line at
KVM as the login user. Preserve any existing authorized keys. Check `.ssh` is an
owned directory, and `authorized_keys` is an owned regular file or absent; reject
unexpected links. Use mode 0700 for the directory and 0600 for the file. Compare
`ssh-keygen -lf ~/.ssh/authorized_keys` with the bound fingerprint. Do not copy a
private key or overwrite an unrelated key. Capture the new host-key fingerprint
through KVM before adding its public host key to an operation-local known-hosts
file. Keep the old card's trusted key separately for fallback.

SSH uses the operator's existing key, `BatchMode=yes`, `IdentitiesOnly=yes`,
`StrictHostKeyChecking=yes`, the operation-local known-hosts file and the admitted
DHCP address. Test the key login before changing password authentication policy.
Interactive sudo through the attended console is acceptable; do not invent a
permanent passwordless-sudo rule to suit an execution wrapper.

## Native package commissioning

Before updates, record time synchronization, storage, source definitions, effective
APT policy and package health. Read configuration without exporting credentials.

```sh
date -u
timedatectl show --property=NTPSynchronized
systemctl status systemd-timesyncd.service --no-pager
df -B1 / /boot/firmware
df -i / /boot/firmware
dpkg --audit
apt-mark showhold
apt-config dump
systemctl show rpi-eeprom-update.service --property=LoadState,UnitFileState,ActiveState,ExecStart
systemctl cat rpi-eeprom-update.service
```

Use the image's signed Raspberry Pi/Debian sources for this base stage; no added
third-party source, disabled signature verification, distribution migration or
unexplained removal. Inspect `/etc/default/rpi-eeprom-update`, the installed
updater and its package hooks. Retain existing hold/control state. A failed
measurement stops progression; it is not permission to run a repair script.

Imager may set `Acquire::Check-Date "false"`. Require synchronized time before
refresh and override both date and expiry checking on every package command:

```sh
sudo apt-get -o Acquire::Check-Date=true -o Acquire::Check-Valid-Until=true update
sudo apt-get -o Acquire::Check-Date=true -o Acquire::Check-Valid-Until=true --simulate full-upgrade
sudo apt-get -o Acquire::Check-Date=true -o Acquire::Check-Valid-Until=true --no-remove full-upgrade
```

Review the simulation first. Record exact versions selected from the validated
metadata and stop for removal, broken dependencies, unsigned sources, unexpected
flash behavior or a concurrent package process. Do not wrap dpkg in a kill timer;
reserve recovery time before starting it. An interrupted package operation is not
authority to replay the command blindly. Retain its logs and use the old-card
fallback if the reviewed recovery cannot complete within the window.

Install the explicit build roots from NTP's bound `source-build-recipe.json`, plus
its Python/compiler/runtime prerequisites, using the same checked metadata,
simulation and `--no-remove` contract. Do not install distribution GPSD, NTPsec,
ntp or chrony alongside the source build. Add no optional fleet application as an
implicit dependency. Recheck `dpkg --audit`, held/pending packages and initramfs/
boot outputs after updates. Record every exception; do not call held updates a
fully updated OS.

For the foundation package transaction, declare `foundation.archive_cache` as
the reviewed absolute archive directory. Preparation requires it before changing
package controls and writes it into `foundation.work_directory/apt-install.conf`.
Use that same `APT_CONFIG` for download, simulation, cache-only qualification and
installation; do not override `Dir::Cache::archives` separately at each call.
Preserve archive hashes, signed metadata and the exact selected package set.
After download, run the intended install arguments with both `--download-only`
and `--no-download` before the one authorized install. This checks native archive
acquisition without invoking dpkg or fetching packages; simulation alone does not.
Failure stops installation. This configuration change does not authorize replay
of a consumed transaction or rewriting a sealed operation's inputs.

For durable validation, retain the existing cloud-init snippet and publish one
owned override, `/etc/apt/apt.conf.d/zz-fleet-date-validation`, containing exactly:

```text
Acquire::Check-Date "true";
Acquire::Check-Valid-Until "true";
```

Require that path absent (including dangling links) at admission. Stage the bound
bytes under protected root-owned storage; install root:root 0644, then hash-read
back and inspect both effective values with `apt-config dump`. Do not proceed if
another snippet overrides either value. The per-command options above protect
this transaction independently. Recovery removes only this owned file after its
current hash matches the candidate, verifies the original effective policy and
records that the prior cloud-init setting was restored. An unexpected pre-existing
file or drift requires assessment; never overwrite or remove it blindly.

## Hardware, account and network readiness

Confirm effective UART/PPS/RTC drivers and device paths after the reviewed boot
changes. Retain console access and disable only a confirmed competing serial
getty/Bluetooth owner. Do not open the watchdog or transmit receiver commands.
Confirm `/dev/serial0` resolves to the intended root-owned UART, `/dev/pps0` to the
GPIO18 source, and the RV3028 binding matches the HAT. Metadata alone does not
establish correct time or PPS/serial pairing.

Create `ntp` as a system group/user only if absent, with `/nonexistent` home and
`/usr/sbin/nologin` shell. If present, inspect and bind it rather than changing its
identity. Record actual UID/GID. The supported native commands for the absent case
are `groupadd --system ntp` and `useradd --system --gid ntp --home-dir /nonexistent
--no-create-home --shell /usr/sbin/nologin ntp`, run as root after admission.
GPSD's actual privilege drop and serial/PPS access must be verified with the
source build; another host's numeric IDs are not inputs.

Bind the actual network manager and active connection before changing DHCP to
production addresses. The network owner supplies the exact candidate, client
checks and restoration. Keep KVM available; do not use a generic network script
or transfer NAT back to the rebuilding host. Core activation requires the bound
fixed IPv4 and IPv6 addresses; a working DHCP SSH session is not that gate.

Any required base-update reboot must be explicitly included in the operation.
Before it, verify exported backups, the vendor updater’s pending firmware state,
boot/initramfs consistency and recovery access. After it, admit the expected new
boot and repeat package, network and device checks. A later NTP persistence reboot
is a separate declared transition, not an uncounted extra reboot.

## Handoff to clockmaker and remaining fleet acceptance

Use the NTP owner's current `FLEET-QUALIFICATION.md` command sequence and its
closed-schema host/configuration/service inputs. Populate package versions and
Python paths from the commissioned OS. Run builds unprivileged; protect the
reviewed release/configuration inputs before root installation. Refresh the
native library cache using `/usr/sbin/ldconfig -X` after installing or restoring
source libraries, then verify actual executable/module resolution.

Commissioning must bind a bounded GPSD observation to derive real serial/PPS SHM
units and credentials before service-profile generation. Do not execute a J2
continuation or fill those fields from a fixture. Keep bootstrap time available
until clockmaker's guarded activation owns the transition.

## Foundation application bindings before clockmaker

Complete baseline installation and verification before the core source build.
The NTP Phase 4 ledger owns preparation and live authority; this procedure is not
an executable blanket installer. Do not invoke the current `foundation/ansible`
tasks unchanged against an unobserved fresh image: their absent-path, installed
vendor-config, package-inventory and watchdog assumptions must first be resolved.

| Component | Owner implementation and installation/configuration | Baseline verification | Failure/recovery |
| --- | --- | --- | --- |
| Package controls | `foundation/ansible/prepare.yaml`: persistent Webmin permit condition, temporary package-start denial, scoped apt-listchanges configuration. Freeze actual selected signed packages and dependency closure; no distro GPSD/NTP service. | Native package simulation, metadata signatures, scripts/hooks, package health and control readback; inspect effective memory controller before a capped workload. | Restore only the matching authored temporary policy; remove Webmin permit and stop/disable its service. Retain packages/records; old-card fallback restores the complete old OS, not EEPROM. |
| Mail | `homelab-server-configs/msmtp/configs/msmtprc` and `msmtp_aliases`; `foundation/ansible/configure.yaml` selects the package-owned sendmail frontend and stops incoming msmtpd. Default is Mailrise; do not install a Mailgun secret for this route. | `readlink -f /usr/sbin/sendmail`; `msmtp --file=/etc/msmtprc --account=default --pretend notify@mailrise.xyz notify.failure@mailrise.xyz`; require the observed hostname-derived sender, Mailrise:8025, no authentication/TLS on the existing LAN relay. Greeting/QUIT only establishes connectivity. | Retain prior bytes/metadata or explicit absence for both files; remove only unchanged owned additions, restore prior files, contain any enabled producer. Never resend an uncertain notification. |
| Needrestart | Owner `configs/profiles/rpi-v8-list-only.conf`, producer and staged scan guard. Preserve the vendor kernel file. Apply the v8 profile only to an observed v8 running kernel; do not silently apply it to 2712. | Native Perl parse and one guarded list-only scan must report the actual running kernel, without automatic service restart or notification. Require effective limits/accounting before the scan and meaningful kernel status. | Keep the daily cron entry absent during commissioning. Restore only owned profile/producer changes; preserve vendor input. On failure, retain the guard receipt and do not retry automatically. |
| Watchdog | Adopt the observed systemd hardware owner if its device, vendor policy and effective values meet the owner policy. `foundation/ansible/accept-watchdog.yaml` expresses the existing 60/120-second adoption checks. | Inspect PID 1 descriptor metadata, device/sysfs and manager values without opening the watchdog. Report absent/conflicting/different ownership as an unresolved input. | Do not install a competing watchdog daemon, disable the existing owner, reexec PID 1 or inject failure during baseline setup. Unchanged adoption has no configuration rollback; later disruptive qualification is separately defined. |
| Webmin | Owner managed-key helper and RAM-selected resource profile; first-start guard and effective policy precede startup. For this rebuild, bind the approved direct HTTP management profile below. | Exact intended LAN listeners on TCP/10000, no UDP discovery, effective service-cgroup limits/accounting and authenticated ama browser access at the approved name. | Remove the start permit and stop/disable Webmin; restore the saved host access configuration. No Caddy release or proxy DNS transaction is included. |
| Munin | Monitoring owner must install a pre-NTP node baseline with explicit fixed listeners, master allowlist and selected generic plugins. Use its explicit `ntp-foundation` profile, protecting systemd-timesyncd before NTPsec exists; retain the `ntp` profile for its original contract. | Native plugin config/fetch, exact listener/allowlist and real protocol queries from J1-SVMF. Keep NTP plugins and their alerts inactive until NTP exists. | Stop/disable only owned node setup on failure, restore package-start policy and matching files; retain package records. Register/restore master entries through the monitoring owner, never by overwriting its entire config. |

For this rebuild, Aaron superseded the earlier Caddy/DNS choice on December 1.
Use direct unencrypted HTTP at `http://ntp.local.theama.co:10000` on replacement
host `j2-svntp`. This is an explicit host-specific exception to the Webmin owner's
normal Caddy HTTPS architecture, not a change to the fleet default. Aaron reports
existing peer access at `ntp1.local.theama.co:10000`; that is operator-reported
state, not a new inspection or acceptance of its configuration.

Do not create `webmin-ntp.local.theama.co`, a Caddy route, proxy credentials or
proxy-VIP DNS records for this rebuild. Verify the existing `ntp.local.theama.co`
name resolves to the intended host; a necessary record correction remains owned
by DNS. Bind the exact direct-listener profile, trusted-LAN access restrictions,
authenticated browser verification and saved-config restoration before execution.
Select `foundation.webmin_access_profile: j2-svntp-lan-http`; the owner configure
and acceptance tasks now bind that explicit profile while retaining loopback as
the default for other hosts. Native miniserv allow-list and denied-source checks
remain required; local managed-key tests do not prove network enforcement. HTTP provides no transport encryption for login or session traffic; retain
the approved trusted-LAN management scope and do not expose it to the WAN.

After foundation baseline acceptance, clockmaker owns the core GPSD/NTPsec
lifecycle. Enable service-dependent Munin readers, maintenance schedules and
ntpviz collection only after their real inputs exist. Needrestart scheduling may
send ordinary notifications: bind that effect and any exact one-send test in the
execution review. SMTP success is not downstream receipt, a standalone send is
not cron-originated evidence, and baseline health is not final host acceptance.

## References and evidence limits

Raspberry Pi documents [APT full-upgrade](https://www.raspberrypi.com/documentation/computers/os.html#update-software)
and [UART configuration](https://www.raspberrypi.com/documentation/computers/configuration.html#configuring-uarts).
Its [EEPROM documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#bootloader_update_stable)
distinguishes automatic boot updates from kernel/package updates. Native image
behavior, installed hooks, filesystem permissions and recovery remain actual-host
checks. A successful command parser or local fixture does not establish them.

## Current owner command bindings

For Webmin, retain complete root-owned mode-0600 copies of miniserv.conf and
system-status/config before configuration. Use the owner configure-miniserv.py
with j2-svntp-lan-http.json and system-status-small-host.json, then run its
--verify path for each. Start only after the persistent first-start guard and
resource admission pass. Owner accept.yaml checks the exact two fixed LAN listeners and
HTTP paths for this profile; ordinary-name browser authentication and denied
source access remain independent live checks. Failure removes the permit,
stops/disables Webmin and restores both saved files after matching the authored
candidate hashes; drift holds restoration for inspection. No proxy transaction.

For Munin, render both stages before package effects using the owner
render_fleet_node.py and canonical node/profiles/ntp/profile.json, explicit
hostname j2-svntp, fixed .50/IPv6 listeners, and fixed J1-SVMF poller addresses.
The foundation output contains all 29 generic readers with munin credentials;
the integrated output adds only the four NTP readers and their two explicit
root identities. Interface plugin instances resolve to their package wildcard
executables. The existing install_ntp_node.py now supports the explicit ntp-foundation profile,
selecting the canonical 29 generic readers without requiring NTPsec files or a
running timeservice.service. Bind the signed selected package closure, native
default-settings hashes, current package inventory and bootstrap time-service
identity in its spec. Its success and configured-failure paths passed in isolated
systemd containers, including policy restoration and service containment. This
does not establish ARM plugin fitness or a complete uninstall: packages remain
contained on failure, and the retained old card is the full-OS fallback.
Actual generic plugin suitability, fixed listeners and independent master polling
remain native acceptance checks. Bind the later four-reader integration through
the monitoring owner before sealing; do not rerun a fresh-only installer.

Foundation package inputs remain a pre-seal requirement: bind the Webmin release
asset with authenticated provenance, package scripts and dependency closure,
and the new image's allowed vendor-watchdog/needrestart branches. Do not use the
Kuma inventory or historical executable operation bundles as installation input.

## Fresh-host phase entrypoint

Use `foundation/ansible/commission-ntp.yaml` with one `ntp_replacement` inventory
member. This entrypoint selects an existing owner phase; package resolution and
installation remain explicit native APT commands. It never installs NTPsec,
starts a watchdog daemon, schedules mail or contacts another inventory group.
The supported branch requires Debian 13/aarch64 with a running `-v8` kernel,
PID 1's already active 60-second watchdog, and effective memory accounting.
An unsupported observation stops commissioning for assessment or old-card
recovery; it is not evidence that the new image is faulty.

Bind `fleet_server_root` and `fleet_mail_root` to the same verified frozen server configuration tree,
`operation_evidence_directory` to a new private controller directory, and the
single inventory entry to the admitted address, ama, pinned new host key and
existing operator identity. Bind `foundation` from actual observations:

- Bind `foundation.expected_hostname` to the reviewed host's short hostname.
  Existing replacement inventories default to `j2-svntp`. Select its matching
  owner file `Webmin/configs/profiles/<hostname>-lan-http.json`. For a new
  host, review its two fixed LAN addresses, canonical DNS name and access
  restrictions in that file before preparation. The play checks the observed
  hostname and the profile together before entering any phase.
- For the existing replacement, `host_components: [webmin, mail, needrestart]`,
  `webmin_access_profile: j2-svntp-lan-http`, `timezone: America/Chicago`.
- `work_directory`: new root-owned 0700 operation directory.
- `package_baseline_sha256`: current `/var/lib/dpkg/status` digest before effects.
- `watchdog_vendor_sha256`: the observed secure vendor watchdog file digest;
  effective values and descriptor ownership must independently pass the owner check.
- `needrestart_vendor_before_sha256`: existing secure file digest, or explicit
  null for verified absence. `needrestart_vendor_sha256`: expected post-install
  bytes from the selected authenticated package, or null if none supplies it.
- `memory_controller.expected_kernel`: actual running kernel after base updates
  and any approved base reboot. Never import another host's kernel or hashes.

Run each phase separately, preserving complete output and exit status. A prior
successful phase does not authorize automatic replay after a failure:

```sh
/bin/bash "$SERVER/tests/repository/run-with-ansible-local-temp.sh" \
  ansible-playbook -i "$INVENTORY" \
  "$SERVER/foundation/ansible/commission-ntp.yaml" \
  --extra-vars "@$INPUTS/foundation.json" --extra-vars foundation_phase=preflight
```

Use the same command with `foundation_phase=prepare`, then install the resolved
packages as described in the reviewed package procedure, then `configure`.
`configure` includes baseline acceptance. Use `accept` for the separately bound
post-reboot readback, and `contain` for failed Webmin startup/configuration.
Containment retains installed packages and the start guard; it is not an uninstall.
Record the result even if containment fails, then use attended old-card recovery.
Do not call contain blindly if a preflight failed before any owned effects.

Before Webmin configuration, save both native miniserv.conf and
system-status/config with owner/mode and digest in the current-run backup.
The helper verifies only managed-key changes and preserves unrelated keys.
On failure, remove its permit, stop/disable Webmin and verify no TCP/UDP listener;
restore saved bytes only when the current files still match this operation's
recorded candidate digests. Preserve drift for assessment. Restore a temporary
policy-rc.d only when its current identity/hash matches the owned control; the
fresh branch admits absence. Retain scoped package-hook inputs through diagnosis.

Munin uses its owner's separate `ntp-foundation` apply/recover entrypoint after
foundation package policy has been restored. Do not install its root packages
in the preceding APT transaction: its installer must establish the persistent
start guard and suppress package autoconfiguration first. NTP-dependent readers,
master registration and producer schedules remain later integration work;
foundation success must not claim those checks or final production acceptance.
The Munin package manifest uses archive basenames; the package root supplies
the directory. On apply failure, inspect its recorded automatic containment
result before choosing a separate recover invocation. Never replay apply or
repeat successful containment to obtain a cleaner receipt.

### Retained Webmin setup state

Initial preflight and configuration share `ansible/webmin-setup-state.yaml`.
`/tmp/.webmin` may be absent or a root-owned directory with mode 0700/0755.
Its optional `webmin-setup.out` must be a root-owned regular single-link file
with mode 0600/0644. The check reads metadata only. It preserves application
cache entries without enumerating, reading or deleting them. Unsafe metadata
on the directory or selected log stops admission. This does not permit an
existing installation through fresh-install admission or prove startup readiness.

Installed continuation admission imports the owner's `inspect-installed.yaml`.
It checks the selected managed settings and safe file metadata, preserving
Webmin-generated settings such as `error_handler_401/403/404`. A root-owned
non-writable configuration may retain its application group, including `bin`;
the atomic helper preserves existing ownership and mode. Whole-file digests
record actual backup and publication baselines, not an assumed pristine file.
Managed-value drift, duplicate managed keys, links and unsafe write permissions
still fail admission.

Run `python3 foundation/tests/test-webmin-setup-state.py` from the server repository
for localhost-only Ansible qualification. The fixture substitutes only its path
and expected owner IDs; it does not contact the deployment host.

### Webmin IPv6 package prerequisite

IPv4 and IPv6 management access are required for foundation acceptance under the
[Webmin owner requirement](../../Webmin/docs/WEBMIN_ARCHITECTURE.md#dual-stack-foundation-requirement).
The direct-browser profile uses only its two fixed LAN listeners.

Include `libsocket6-perl` as an explicit root in the signed foundation package
resolution alongside `webmin`. Webmin 2.680 lists it as a recommendation, so
`--no-install-recommends` does not supply it automatically. Both supported access
profiles require IPv6. Resolve its actual version/architecture/dependency closure
from the approved signed sources; do not change historical package manifests or
assume the previous 61-package set includes it.

The Webmin configure tasks run the native Perl `Socket6` import and retain its
exit/output before changing configuration or granting startup. A module-load
failure stops there. A passing import is not listener acceptance: native service
startup, exact selected listeners, HTTP paths, resource controls and authenticated
hostname dashboard access plus independent dual-stack client measurements remain required.

Bind the selected fleet host YAML to the operation. Its `storage.has_nvme`
value controls the [foundation NVMe package requirement](../README.md#nvme-storage-package).
Both current NTP hosts have microSD-only storage.

The prepare phase requires `foundation.package_roots` (the selected package
arguments, including any approved pins). It invokes the owner
`foundation/scripts/package-roots.py` before target mutation and publishes
`{{ foundation.work_directory }}/package-roots.txt`. Selecting Webmin adds
`libsocket6-perl` automatically, preserving an explicitly selected version or
architecture. NTP host preparation also includes Git for source-upgrade checkout
verification. APT resolves its dependencies in the reviewed transaction. At
foundation handoff, verify `git --version` on the target. Conflicting selections fail without partial output.

In the root-run native package procedure, load this file with
`mapfile -t ROOTS < "$WORK/package-roots.txt"` and use the same `"${ROOTS[@]}"`
for simulation, download, cache-only verification and installation. Do not
reconstruct a separate install list. Package versions still come from signed
metadata and the reviewed closure; this helper neither installs packages nor
relaxes `--no-install-recommends`. Future continuations must bind the corrected
list explicitly; do not rerun consumed preparation to regenerate it.

### Installer-owned needrestart scan

`configure.yaml` imports `accept.yaml`, which imports `guarded-scan.yaml` once.
That task file constructs and executes the exact bounded command for the existing
observer with `--guard`, retaining scan/guard/cleanup evidence before checking
acceptance and the running kernel. It does not use `--producer`, send a message
or enable a schedule. Do not append another manual scan to a configure/resume
procedure that includes this acceptance tail. A stopped procedure resumes only
under its approved phase boundary; do not replay acceptance to fill a record.

### Webmin memory policy

Use current host total-memory facts to select the Webmin owner's resource policy:
at most 1 GiB (1024 MiB) uses the small-host limits; above that threshold uses
no Webmin memory throttle, hard cap or swap cap. This applies across the fleet,
not only to `j2-svntp`. Missing memory facts block selection. Record the observed
RAM and selected policy; verify effective service settings after publication.

`Webmin/configs/resource-profiles.json` and the shared resource guard supply the
same settings to prepare, configure, native startup and acceptance. Do not rerun
package preparation to correct an installed host; bind changed inputs and the
protected baseline in its continuation. Require authenticated status content and
no OOM/restarts during browser use, not just login-page HTTP success. Retain
successful earlier package and scan receipts rather than replaying those phases.

### Canonical hostname and independent transport acceptance

For the direct-LAN profile, begin browser authentication at
`http://ntp.local.theama.co:10000/`. The profile sets `redirect_host` to this
name. Webmin 2.680 issues a host-scoped session cookie and redirects after
login; starting at an IP literal can therefore require a second login at the
hostname. Do not disable session, cookie or referrer protections to avoid that
transition. A hostname dashboard success does not establish which address family
served it.

The owner acceptance path for the next reviewed continuation is:

- Confirm a fresh hostname login, center status content and normal refresh,
  without rejection or unexpected redirects when starting at that hostname.
- Independently verify the hostname's A/AAAA records against the intended LAN
  pair, then make bounded unauthenticated requests from the management client
  through each forced address family with the same hostname/Host header. Record
  the actual remote address, HTTP status and redirect destination; do not follow
  redirects into an unverified path. These checks prove transport, not login.
- Retain the native exact-listener, HTTP, boot/PID continuity, zero-restart/OOM
  and resource checks immediately after browser use, before admitting Munin.
- If authenticated dashboard operation must be proved separately over both
  families, pin the same hostname to each address in turn in an isolated client
  session and record its actual connection. IP-login redirects are not that proof.

This separates browser functionality from dual-stack reachability. The next review must bind the changed owner inputs and executable sources;
existing sealed reviews are unchanged. Do not fill historical IPv4/IPv6 dashboard
booleans from one hostname login.

### Finish authenticated Webmin acceptance without replaying commissioning

A successful configure/accept invocation records startup checks with
`webmin_browser_accepted: false`. It is not full browser acceptance. Retain that
current-run observation as `webmin_browser_baseline_file`. After the operator
confirms a fresh login at `http://ntp.local.theama.co:10000/`, full dashboard
and center status content, and normal refresh without rejection, pass
`webmin_browser_confirmation.url` with that exact URL and true booleans
`hostname_dashboard_loaded` and `normal_refresh_without_rejection` to the existing
`commission-ntp.yaml` entrypoint with `foundation_phase=browser-accept`, the same
inventory, owner roots and evidence directory.

This read-only finish phase first runs the owner
`Webmin/scripts/check-direct-transport.py --profile Webmin/configs/profiles/j2-svntp-lan-http.json`
on the management controller through Ansible delegation. The controller needs
Python 3, getent and curl, DNS and routes to both LAN addresses; inspect these
capabilities at admission. The helper requires each family resolution to match
its configured address, then uses curl with proxies/config disabled, the family
forced and the address pinned while retaining the hostname. Each DNS command
has a five-second bound; each request has a ten-second bound and no redirects,
credentials, cookies or response-body retention. HTTP 200 or a same-origin 302
establishes reachability only. Unexpected DNS/peer/redirect/status fails.
Observations and command status are included in the failure receipt before
Munin can proceed. Local curl qualification does not establish controller DNS
or target reachability.

The phase then repeats native Webmin health checks, compares the
boot, PID and service activation timestamp against the saved baseline, and
writes `webmin-browser-acceptance.json`. Require `accepted: true` before later
foundation acceptance or Munin progression. Missing/false confirmations, native
failure, OOM/restart or changed generation block acceptance. Failed measurements
retain a false receipt. Preserve the original baseline; do not replace it to
hide a restart. No package, configuration, mail, scan or service restart occurs
in this phase. An installed-host continuation must bind this finish step and
its baseline in its execution review; earlier sealed reviews are unchanged.

### Installed-host correction: one execution path

Use `foundation/ansible/correct-webmin.yaml` for a Webmin-only continuation.
Supply `baseline` (kernel, package pins and protected SHA-256 map), a new
`recovery_root` under `/var/lib`, current-operation boot identity, inventory,
owner roots and evidence directory as inputs. Do not copy this play into a new
implementation in an execution bundle. Freeze the repository file and imports.
It preserves the stopped baseline, verifies recovery copies, invokes owner
configure/accept inside containment, and records the browser baseline. It does
not reinstall packages or repeat mail/needrestart acceptance.

Fresh configuration, existing resume tasks and this continuation all reach
`Webmin/ansible/start.yaml` through the owner configure tasks. The native start
transition records loaded/stopped state and restart accounting before a
conditional reset. Zero-counter inactive state requires no reset; a necessary
reset failure stops before permitting startup. Native state remains subject to
actual-host verification; a local parser or predicate test cannot establish it.

The remaining handoffs use existing entrypoints:

| Transition | Owning implementation | Required evidence before proceeding |
| --- | --- | --- |
| Installed baseline → Webmin startup | `foundation/ansible/correct-webmin.yaml` and `Webmin/ansible/start.yaml` | Protected copies, same admitted boot, actual unit state, Socket6, selected limits, dual-stack HTTP, no OOM/restart |
| Startup → authenticated browser finish | `foundation/ansible/browser-accept.yaml` | Full canonical-hostname content and fresh independent family measurements; same boot/PID/activation, native checks, accepted current-run receipt |
| Browser finish → Munin preparation | Monitoring repository `Munin/scripts/prepare_fleet_install.py` | Validate the current-run browser receipt before staging; signed package closure, actual cache paths and target inputs |
| Munin installation → master acceptance | Monitoring repository `Munin/scripts/install_ntp_node.py` and the reviewed master checks | Actual plugins/listeners/master retrieval; inspect automatic containment result before any explicit recovery |

Keep package resolution and Munin execution with their existing owners. Do not
add a foundation transaction engine or recreate those installers. Bind the exact
remaining commands and inputs in the execution review; do not label an unexecuted
handoff accepted. The original failures, recovery copies and browser limitations
remain retained evidence.

Qualification is proportional: use existing regression tests for known package,
stdin, generated-configuration, resource-policy and archive-path defects. The
startup contract test checks real Ansible predicates and import/recovery wiring;
it does not start a service. Browser receipt tests likewise do not prove native
HTTP or dashboard behavior. Native systemd/HTTP/cgroup behavior must be observed
on the authorized host with this same path. Do not build another simulated host
to claim that proof. This does not waive native acceptance or authorize a retry.

### Assembly provenance and review contract

Before sealing a new foundation operation, run
`python3 foundation/scripts/verify-assembly.py BUNDLE --owners OWNERS.json`.
After ordinary archive/seal creation, repeat with `--sealed`. This read-only
check extends the former operation-local integrity verifier; it does not assemble,
seal, approve or execute an operation. Consumed bundles keep their original checks.

`OWNERS.json` maps owner names to explicit repository roots. Source files must be
tracked or staged there and byte-identical to their bundled copy. No commit or
push is performed by verification. Use the intended reviewed checkout; changed
source requires new qualification, not an exemption for an old digest.

The existing `assembly-checks.json` must contain:

- `provenance`: an entry for every manifest member except this record itself.
  A `source` role supplies `owner` and repository-relative `path`; all scripts,
  playbooks, templates and other executable inputs use this role. `input` and
  `record` roles are restricted to non-executable JSON, Markdown, text or public
  key files. Shebangs, executable modes and unsupported extensions require source
  provenance. The manifest binds each file's digest, size and mode as before.
- `qualification`: records with `entrypoint` (bundled source path), `sha256`,
  exact `command`, `result` (`pass` or `native-pending`), and a manifest-bound
  `evidence` path. Identify every execution entrypoint in the review; component
  tests cannot be presented as native transition acceptance.
- `remaining_native_checks`: the explicit list of unproved target transitions.
- `review_commands`: `invocations-only-reviewed`, recorded only after inspecting
  command blocks and input files for embedded code. Reviews invoke bound source;
  they do not contain heredoc programs, inline Python or new shell control logic.
- `reassessment`: `ledger` (a bound snapshot of the existing work ledger),
  `disposition` (the actual repeated-failure assessment), and
  `unresolved_procedure_defects` (must be empty to pass). Native uncertainty stays
  in its own list; do not relabel a known code defect as target uncertainty.

The check enforces file coverage, source digests and required records. It cannot
prove that a JSON value is harmless, discover every dynamic code invocation,
judge test adequacy or establish that a reassessment is correct. Those remain
explicit review duties. Include this limitation and the verifier result in the
execution review, together with tested entrypoints and unresolved native checks.
Do not claim workspace-wide enforcement from this foundation-specific check.

Review the existing ledger before producing the disposition, preserving each
failure across successor versions. Keep its current state and next action in
readiness; retain outcomes in HISTORY. This adds no separate approval stage or
parallel ledger. Signed third-party package verification remains with the package
owner; do not relabel package contents as repository-owned source.

The browser-to-Munin handoff invokes `Webmin/scripts/check-browser-receipt.py`
with explicit observation directory, continuity file and hostname. It verifies
receipt/baseline/boot/confirmation binding; it does not replace the immediately
preceding native health check. The monitoring owner supplies
`Munin/scripts/probe_j2_foundation.py` for the existing fixed-host no-staging SSH
probe. Its embedded module bytes must match the owner modules before freezing.
