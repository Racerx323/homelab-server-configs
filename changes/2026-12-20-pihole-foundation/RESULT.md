# Pi-hole foundation comparison

## Initial offline review

Both hosts predate fleet deployment standards. This review compares
[standby](../../inventory/prod/hosts/pihole00.yaml) and
[preferred](../../inventory/prod/hosts/pihole0.yaml) inventory with
[common policy](../../inventory/prod/groups/all.yaml), the
[foundation owner](../../foundation/README.md) and retained host checks.
Neither host record fully describes the effective foundation. Inventory
selection alone does not activate services.

## Work products and evidence

| Area | Evidence on both unless specified | Reconciliation |
| --- | --- | --- |
| Base OS, tools and updates | Bookworm ARM64, Pi 5, 8 GiB, NVMe. [Caddy W-011](../2026-12-19-caddy-workflow-modernization/RESULT.md#w-011-paired-inspection) found active APT timers, no unattended-upgrades package and Webmin action 2. | Verify release, signed sources, package owners, local overrides, time sync, required tools including Git where selected, firmware, security coverage and recovery archives. Do not add a competing updater. Caddy isolation remains with its owner. |
| Needrestart | Legacy scripts, one daily unguarded job per host. Interactive defaults do not establish effective APT behavior. | W-002 checks vendor settings and overrides, running kernel and memory controller. Use [v8 list-only](../../Needrestart/configs/profiles/rpi-v8-list-only.conf) only on a matching kernel. Reconcile 2712 separately if observed. Verify scan guard dependencies before enabling. |
| Mail, cron and APT reports | Confirmed routing differences. Standby has both sendmail links and canonical cron filename. Preferred has sbin only and legacy job name. | [W-040 qualification](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-offline-qualification) owns account, aliases, recipients, scheduler, frontend and delivery. Do not duplicate the migration. |
| Webmin | Package job runs 07:51 on standby and 03:57 on preferred. Action 2 installs eligible packages. | Verify asset, profile, start controls, IPv6 prerequisites, dual-stack dashboard, pollers, limits and independent management recovery. Above 1 GiB the fleet imposes no Webmin memory cap. No NTP-specific listener profile or automatic action change. |
| Watchdog and boot | Fleet selects watchdog. Runtime owner, timers and boot controls unknown. | Confirm effective vendor policy, single owner, persistent settings and recovery. No second daemon, forced expiry or boot edits. |
| SMART | Both have an active explicit mailer matching source. | Check actual drive identity, selectors, daemon registration, self-test policy and health. Preserve explicit account. Hook presence does not establish receipt. |
| Monitoring | Munin cron observed. Both inventories select native Netdata Child. | Verify Munin service, plugins, master polling, gaps and alerts. Check installed Netdata state only. Selection does not authorize rollout or make its pilot a mail dependency. |
| Co-resident services | Standby had zero VIPs and preferred had four. | Verify FTL, Unbound, Caddy, Keepalived, replication, access and alert dependencies under application owners. Do not import DNS or proxy changes into foundation. |

## Initial acceptance results

AC-001 partial. AC-002 and AC-003 open. Reconcile any additional installed
services and per-host exceptions during W-001. Do not infer failure from
missing inventory fields.

## Fresh installation and reproducibility

After inspection, reconcile host selections and owner recipes, required
packages, existing overrides, verification and recovery. Do not replay
fresh-install tasks that assume absent paths against either serving node.

## Failure and recovery

No host operation attempted. The mail profile recovery exercise covers
disposable files only. Hardware, service and paired recovery remain open.

## Residual work and permanent documentation

[Work ledger](WORK.md) owns per-component follow-up and acceptance.
Update affected owner guides as corrections qualify.

## Initial decision

Open pending host comparison, scoped remediation and serial acceptance.

## December 20 paired verification

W-001 inspected pihole00 first, then pihole0 over pinned SSH. Hostnames
matched inventory. Boot identity matched across reads. Each inspection
bracketed FTL, Unbound, Keepalived and Caddy with active states, stable
PIDs and expected VIP counts. This is a series of snapshots. It cannot
prove uninterrupted service, DNS correctness or readiness for failover.

| Observation | Standby pihole00 | Preferred pihole0 |
| --- | --- | --- |
| Coupled DNS and proxy VIPs | 0 of 4 | 4 of 4 |
| Root free, whole GiB | 859 | 856 |
| Webmin daily action 2, local | 07:51 | 03:57 |
| Needrestart root job at 05:30 | needrestart_check | needrestart |
| Local sendmail links | sbin and lib | sbin only |

### Shared findings and disposition

- **W-002, deployment blocker.** Both boot Debian 12 ARM64 kernel
  6.12.119+rpt-rpi-2712. Needrestart 3.6 retains the matching 2712
  filter, kernelhints zero and an interactive program default. No
  explicit list-only override or installed fleet observer was found.
  APT has its separate post-invoke hook. Actual per-invocation behavior
  remains untested. Retain the filter, qualify list-only and ARM
  microcode policy and check native kernel reporting before scheduling.
- **W-002, resource enforcement.** Both use unified cgroups with memory
  disabled on the running command line. Matching kernel configuration
  enables MEMCG. The firmware mount is vfat, the command line is one
  line without a memory override, and the 2712 image exists. No memory
  controller at root or system.slice memory.current. Systemd 252.39
  returned neither MemoryPeak nor MemorySwapPeak for cron or Webmin.
  The [guard](../../foundation/scripts/observe-needrestart.py) requires
  both. Missing fields today cannot establish support after reboot.
  Guard utilities are present. Qualify the manager before proposing
  the [boot correction](PLAN.md#serial-remediation-and-recovery-proposal).
- **W-003, management exposure.** Webmin 2.680, TLS configured, Socket6
  import successful, TCP 10000 wildcard on both families and miniserv
  UDP 10000 on IPv4. No explicit miniserv allow or deny source list
  observed. The nftables listing was empty. Upstream isolation, other
  filtering, TLS identity and authenticated dashboard access were not
  tested. Do not infer Internet reachability. Compare with the
  [access requirement](../../Webmin/docs/WEBMIN_ARCHITECTURE.md#dual-stack-foundation-requirement).
  Recommend retaining HTTPS, fixed management addresses and approved
  sources while preserving independent recovery. Both hosts exceed
  1 GiB so unlimited Webmin memory is appropriate. No collectinfo or
  collect.pl cron match. Other polling behavior remains unverified.
- **W-004, watchdog.** Each active Broadcom device has the watchdog
  daemon as observed holder, 15-second timeout, nowayout off and load
  checks. PID 1 has no watchdog descriptor, runtime zero, reboot ten
  minutes and no matching vendor drop-in. The [watchdog owner](../../watchdog/readme.md)
  permits different backends. Preserve the single daemon, review load
  thresholds and recovery before formal adoption. Do not substitute
  the NTP policy or test expiry. Actual reset recovery remains unproven.
- **W-004, monitoring.** One NVMe disk per host, smartmontools 7.3
  enabled and active, one selector resolving to NVMe, one NVMe in
  the boot monitoring count, state file present and SMART mailer equal
  to source. No startup test. Keep existing monitoring. Munin 2.0.73
  active and enabled with 37 matching plugin names, nine Unbound readers,
  no broken plugin links and recent connections. Master ingestion and
  effective alerting remain unverified. The [Munin owner](../../../homelab-monitoring-observability/Munin/README.md)
  has no accepted generic base assignment. Preserve these readers pending
  explicit selection. Neither Netdata package nor service was observed.
  Inventory intent is deferred under the [pilot hold](../../../homelab-monitoring-observability/changes/2026-12-14-netdata/WORK.md).
- **W-006, OS maintenance.** Time synchronized via timesyncd in
  America/Chicago. Git present, no failed units, no dpkg audit output,
  no reboot marker. Debian security source and both APT timers present.
  Debian and Raspberry Pi list entries lack explicit keyring selection.
  Caddy and Webmin use signed-by entries. No trusted=yes observed.
  No package refresh, full signature audit or proof of security update
  timeliness. Reconcile trust and actual patch outcomes first. Webmin
  already installs eligible updates. Preserve that schedule and avoid
  competing automation. [Caddy W-011](../2026-12-19-caddy-workflow-modernization/RESULT.md#w-011-paired-inspection)
  owns the existing package findings.
- **Service dependencies.** Both DNS families had TCP and UDP listeners
  on 53. Caddy-specific lsyncd, Gravity Sync timer and proxy health
  timers active. Generic lsyncd masked. Do not unmask a duplicate.
  Retain lighttpd, networking, SSH and other platform services. No
  application deployment, reboot, DNS test, update run or synthetic
  mail. [Notification W-040](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-installed-profile-verification)
  owns the full sender comparison and delivery checks.

### Decision and evidence

Read-only inventory complete. AC-001 still requires final disposition
of the listed owner checks and exceptions. AC-002 and AC-003 remain open.
Foundation retains sanitized baseline, mail, detail, compatibility and
policy receipts in private pihole-foundation.aTINHOr4 through acceptance
or retirement. Reverify current facts at admission. No secret contents
or destinations needed. No changes to either host.

## W-002 offline qualification

December 20, 2026. Passed offline. Both hosts remain unchanged.
The [2712 profile](../../Needrestart/README.md#raspberry-pi-5-with-a-2712-kernel)
and [Pi-hole renderer](../../msmtp/scripts/pihole_profile.py) preserve
the vendor policy and apply list-only handling to the selected family.
The [observer](../../foundation/README.md#bookworm-scan-accounting)
has an explicit kernel counter mode for the two candidates. No added
host package, service or recurring job.

### Evidence and limits

The previous mock checks could not establish when Debian 12 removes
a transient cgroup. A networkless disposable x86-64 Bookworm container
with a private cgroup namespace ran systemd 252.39-1~deb12u2 as PID 1.
A retained oneshot had an empty ControlGroup after exit, no peak
properties and no remaining group files. The new mode keeps a parent
within the same limited unit until the scan command returns.

The local Bookworm image lacked Needrestart 3.6. Used controlled scan
output and a file-only mail substitute with the real rendered reporter,
systemd units, observer, locking and kernel counters. The diagnostic
and producer passed. Scan exit 7 failed the guard, cleaned up and
preserved failure status. A new diagnostic succeeded after cleanup.
Captured exactly one report and one failure. Peak charges across these
four tests were 9,351,168 to 11,300,864 bytes with zero swap. These
figures describe the substitute workload only. No target capacity claim.

- The [regressions](../../foundation/tests/test-observe-needrestart.py)
  reject missing counters before producer launch, mismatched invocation,
  swap, excessive peaks and limit events. Existing reserve, overlap,
  timeout and cleanup tests passed. Existing Ansible schedule rendering
  and [boot publication and recovery](../../foundation/tests/test-boot-file.py)
  passed on local regular files, including drift and replacement failure.
- Both [mail candidates](../../msmtp/tests/pihole_offline.py) passed
  Perl filter, policy, conflict rejection, local routing and reversal
  after every file step, eight standby and nine preferred. A separate
  networkless Needrestart 3.11 batch invocation loaded the profile and
  exited zero without a kernel status. It establishes neither Debian 12
  scanner compatibility nor native kernel reporting.
- Foundation retains summarized native outcomes and reviewed input
  identities in private pihole-w002.CpsHnJJl through native disposition.
  Disposable lab roots were retired. No production operation started.

### Native handoff

Both hosts need the memory controller for this guard. The
[paired inspection](#december-20-paired-verification) supports a single
firmware command-line addition, subject to fresh admission. W-008
must verify the actual next boot image, current boot selection, backup
readback, offline restoration access, peer capacity and standby status.
Follow the [serial plan](PLAN.md#serial-remediation-and-recovery-proposal).
Do not edit the legacy boot path, change watchdog ownership or use the
v8 installer. No change to unrelated automatic maintenance.

After separately approved standby correction, require the expected new
boot, native cgroup counters, effective resource controls, current 2712
kernel recognition with installed Needrestart 3.6, one successful guarded
non-producing diagnostic and healthy paired DNS, HTTPS and synchronization.
Missing evidence holds the schedule. Reconcile boot recovery separately
from guard incompatibility. Preserve healthy service and do not repeat
a reboot to resolve missing evidence. W-040 retains consumer delivery
and W-005 retains serial acceptance. AC-002 and AC-003 remain open.

## W-008 readiness review

December 20, 2026 CST. Both pinned hosts retained identity and boot
continuity during inspection. Preferred held all four VIPs. No standby
VIP, recent Keepalived ownership transition, failed unit, package job,
pending reboot marker, active sync transaction or throttle flag observed.
Both service managers reported running. This sample does not reserve
a maintenance window or guarantee current capacity at admission.

- Both firmware kernel and initramfs copies match the installed
  6.12.119+rpt-rpi-2712 release by content. The older installed kernel
  is not the selected copy. No alternative boot file or pending EEPROM
  payload was found at checked paths. Both kernels support MEMCG.
  The live disable argument and missing controller remain. Root is NVMe
  ext4 and the firmware partition is vfat. The standby has about
  444 MiB free there and 859 GiB on root. Its command line selects the
  observed root partition. The candidate appends only the memory enable
  argument, preserving the original line ending. Firmware configuration
  and kernel artifacts stay untouched.
- Both hosts had more than 7 GiB available RAM and all reported swap
  free. Core services, management, cron, SMART, Munin, 15-second
  watchdog, lighttpd, caddy-lsyncd and selected timers were enabled.
  Latest Gravity Sync, proxy sync, web health, certificate and worker
  results were successful. Neither Podman nor Docker executable was
  found. Service results alone do not prove replica equivalence.
- Two passes of 24 DNS checks returned the expected proxy A and AAAA
  over TCP and UDP through each direct resolver and virtual resolver,
  on both address families. Shared administration HTTPS returned 200.
  Using shared SNI against fixed node addresses returned 421 on both
  families as expected for the [listener policy](../../Caddy/docs/APPLICATION_ONBOARDING.md).
  Correct node-specific health requests returned 204 and the shared
  login page returned 200. No deliberate failure or failover.
- Tested actual original and proposed bytes with the maintained
  publication and restoration entrypoint on a disposable filesystem.
  Candidate, backup and restored original matched. Native FAT persistence
  and hardware boot recovery remain unverified. The isolated Bookworm
  systemd 252 lab rejected DynamicUser namespace setup with status 226
  before the helper ran. A minimal identity probe reproduced the namespace
  limitation. Both effective admission contracts passed under a static
  unprivileged identity for diagnostic comparison. That does not qualify
  DynamicUser. Keep the original isolation and collect actual proof on
  the standby. No replacement runner or relaxed production setting.

### Package disposition

Foundation owns the private W-008 record pihole-w008.NFIvhjjs through
acceptance and recovery-retention review. Keep input digests, original
bytes, private target details, archived helpers and check receipts outside
Git. The [operation proposal](PLAN.md#w-008-standby-operation-proposal)
is for review only. Admission must use fresh boot IDs. No console
availability, independent disk restoration, operational window or live
authorization has been established. W-040 remains held.

## W-003 Webmin access assessment

The [direct access decision](#w-009-direct-webmin-access) supersedes the
proxy recommendation below. Preserve the original inspection findings.

Both Webmin 2.680 services were active and enabled with no observed
restart or unit drop-in. The workstation reached each node's management
hostname on TCP 10000 with trusted TLS 1.3 and HTTP 200 over both
families. Both also have wildcard UDP discovery over IPv4. No explicit
miniserv source restriction, fixed bind or active nftables rules were
observed. This identifies a local access gap. Upstream filtering and
reachability from other networks are unknown.

Webmin and Caddy presented the same public key on both hosts and both
families. The observed certificates expire January 19, 2027 UTC.
This is shared key identity, not proof of file location or renewal
automation. No private key was read. Preserve the existing
[renewal review](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md).
The [fleet HTTPS design](../../Webmin/docs/WEBMIN_ARCHITECTURE.md#tls-on-both-connections)
requires separate backend keys. Do not distribute the frontend key.

- Settings show session authentication, configured user and password
  files, Authentic theme, empty path prefix and rejection of missing
  referrers. Effective login, PAM behavior, redirects, WebSocket,
  authenticated dashboard, actual session policy and denied-client
  behavior remain unverified. No credential use or authenticated test.
  No matching collection cron entries were observed. This does not
  rule out other polling. Preserve package action 2 and both schedules.
- Follow [Webmin onboarding](../../Webmin/docs/CADDY_ONBOARDING.md).
  Prefer one dedicated browser hostname per node through the shared
  dual-stack Caddy VIP. Use each fixed IPv4 backend with verified TLS
  identity, independently managed backend key and trusted issuer.
  Route inspection selected the node's own fixed IPv4 locally and
  the peer's fixed IPv4 for cross-host access. The preferred host
  selected the floating DNS IPv6 address toward standby. Do not admit
  that floating source by assumption. Recheck actual source selection
  and local hairpin behavior under both roles before activation.
- Qualify proxy-only and loopback restrictions in both miniserv and
  Webmin-owned firewall rules, preserve other rules and disable unused
  discovery after confirming dependencies. Keep SSH and console recovery.
  Verify proxy TLS, versions, authentication, logout, WebSocket, source
  denials and dual-stack browser access. If dedicated certificates and
  renewal cannot be maintained, assess the owner's supervised SSH
  alternative. No permanent exception for wildcard administration.
- Keep Caddy publication and DNS aliases with their registered owners.
  Preserve W-015 and application ordering. Prepare one backend at a
  time with prior settings, listener and firewall restoration. Do not
  narrow access until an independent recovery path works. W-003 stays
  separate from boot and mail. No live Webmin changes.

## W-008 standby acceptance

December 20, 2026 CST. Aaron approved the reviewed standby operation,
including conditional recovery, and confirmed attendance, console and
independent NVMe access. Verified the package against the retained review
identity. The original bytes matched before staging and the protected
ext4 backup matched the off-host original afterward. The FAT readback
matched the one-argument candidate. No firmware configuration, kernel,
package, DNS, HA, mail or Webmin configuration was changed.

- Planned reboot requested at 16:01:09. Observed the same pinned host
  with a new boot at 16:01:39. One disconnect and two bounded SSH timeouts
  were retained. Five rounds of preferred and virtual DNS and HTTPS checks
  passed during reconnect. Preferred retained its boot and all four VIPs.
  Both standby Keepalived instances entered BACKUP. Discrete checks
  cannot exclude shorter interruptions.
- Root and firmware partitions, running kernel and initramfs matched.
  Kernel logs showed the initial disable followed by enable. Both root
  and system.slice exposed memory with usable counters. The two native
  DynamicUser checks passed at 128 and 64 tasks. No weaker user was used.
- The single guarded non-producing Needrestart 3.6 scan reported the
  running and expected 2712 release with status 1, no upgrade pending.
  Peak memory was 40,648,704 bytes, swap zero, no limit or OOM events.
  Three samples covered the running scan. All temporary units cleared.
  This validates the accounting prerequisite, not production mail delivery.
- Time synchronization settled. Initial transient hostnamed and fsckd
  differences cleared. The two error-priority lines concerned lighttpd
  startup and a closed SSH handshake. Later HTTPS and SSH passed.
  Service, timer, selected listener, watchdog and startup comparisons
  matched, with no failed units or observed service restarts after startup.
  Gravity Sync, proxy sync and web health reported success. Both DNS
  transports, families, shared login, direct health and Webmin HTTPS
  passed again. Aaron confirmed both standby dashboards functional.
- No recovery or second reboot. The operation and conditional recovery
  authority are spent. Preferred host read-only. No test notification
  or job replay. Foundation retains private pihole-w008-live.dYEO65te
  and the original sealed record for recovery through paired acceptance
  and disposition. Temporary helper and input copies were removed after
  verification. Retain the standby recovery backup and diagnostic receipts
  under the protected operation directory until explicit retirement.

Return the standby prerequisite to [W-040](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md).
W-011 owns preferred controller qualification and separate HA approval.

## W-009 direct Webmin access

Aaron prefers direct access after an unsuccessful multi-day proxy trial.
Retain [direct wildcard HTTPS](../../Webmin/docs/OPERATIONS.md#direct-pi-hole-administration)
on both hosts. It already works with trusted certificates. No new proxy
route, dedicated backend certificate or tunnel is planned. HTTP remains
unselected. W-009 concerns only proportionate restrictions on client
access and discovery, preserving the working browser path and independent
recovery. Review intended clients before any narrowing. W-010 retains
wildcard renewal verification. No Webmin settings changed.

## W-009 trusted LAN assessment

December 20, 2026. Aaron wants every device on the trusted home LAN
to reach both Webmin login pages directly by hostname. He does not
use Webmin server discovery or clustering. Retain the [direct wildcard
HTTPS path](../../Webmin/docs/OPERATIONS.md#direct-pi-hole-administration)
and existing login requirements. Disable UDP server discovery when
qualified. Leave disk discovery and SMART polling alone.

| Boundary | Recommendation and evidence |
| --- | --- |
| Destinations | Use each host's fixed IPv4 and ULA on TCP 10000. See the [standby](../../../homelab-network/Ubiquiti/pihole00-ip-configuration.md#address-plan) and [preferred](../../../homelab-network/Ubiquiti/pihole0-ip-configuration.md#address-plan) address plans. Exclude wildcard, floating, global and loopback listeners. Keep both hostname records independent of HA role. |
| Clients | Candidate source ranges are 10.1.0.0/22 and fd36:5aa8:6971:1::/64. The [existing LAN profile](../../Webmin/configs/profiles/j2-svntp-lan-http.json) uses these networks. Confirm trusted segment boundaries and actual browser source addresses before enforcement. Do not add guest, VPN or routed networks by assumption. |
| Remaining exposure | Any device inside the allowed ranges can reach login. If untrusted clients share them or appear behind trusted address translation, a source rule alone cannot distinguish them. Stop and review the network boundary. [W-003](#w-003-webmin-access-assessment) established broad local listeners. External reachability remains unknown. |
| Discovery and dependencies | The maintained Pi-hole access and monitoring references reviewed identify no requirement for UDP 10000. Verify cluster inventory, local callers and monitoring targets before narrowing. Direct browser HTTPS, SSH recovery and local package reporting must continue. |

### W-012 qualification and acceptance

The [configuration tasks](../../Webmin/ansible/configure.yaml) accept
loopback or a host LAN HTTP profile. The NTP example disables TLS and
sets account policy. The [listener checks](../../Webmin/ansible/accept.yaml)
and [browser confirmation](../../Webmin/ansible/browser-accept.yaml)
assume HTTP. Applying these unchanged risks losing HTTPS or rejecting
working endpoints. Prefer the [managed settings editor](../../Webmin/scripts/configure-miniserv.py)
and native Webmin source controls. No proxy, new certificate authority,
additional daemon or parallel firewall manager proposed.

1. Qualify a minimal direct HTTPS profile offline for existing and
   replacement hosts. Preserve certificate references, authentication,
   referrers, package settings and the NTP and loopback paths. Verify
   Socket6, exact two listeners, no UDP discovery, trusted and denied
   clients over each family, verified hostname TLS and restoration.
   Reject duplicate managed keys and drift. Record any limits of the lab.
2. Before live work confirm current DNS, source selection, independent
   SSH and console recovery, package window, paired health and protected
   backup. Obtain separate authority. Start with standby after the W-040
   observation to preserve attribution. Check both families from a real
   allowed client and an authorized denied source. Verify signed-in
   dashboard identity, package automation and HA continuity. A login
   page alone cannot establish the correct authenticated host.
3. On access loss or unintended exposure, stop progression and restore
   only matched Webmin settings under approved recovery. Verify original
   access and pair health. Hold preferred until standby acceptance and
   its own HA review. W-010 independently owns renewal verification.

This assessment used retained records and maintained sources only.
No host contact, profile implementation, certificate change or test.

## W-012 offline qualification

December 20. Aaron approved offline implementation only. The two
[direct profiles and recovery procedure](../../Webmin/docs/OPERATIONS.md#direct-https-profile-and-recovery)
implement the trusted home LAN decision without proxy routing. No
package, account, certificate distribution, updater or production change.
Existing Pi-hole installations need only the reviewed MiniServ settings.
Rebuilds must provide the approved certificate and session configuration
before using the HTTPS branch. Never use the NTP installer for these hosts.

### Isolated results

The [lab](../../Webmin/tests/qualify-pihole-https.py) verified the cached
package against the [maintained asset](../../Webmin/configs/installation-assets.json)
and extracted Webmin 2.680 over a disposable 2.670 Debian 13 image.
Local dummy interfaces, generated wildcard material and hosts entries
isolated the exercise from production. No external network or real secrets.
The [Bookworm procedure](../../Webmin/README.md#direct-https-qualification)
supersedes the original lab command. The results below describe the
earlier Debian 13 run.

| Check | Evidence and disposition |
| --- | --- |
| Ports and sources | Both profiles produced exactly the two fixed TCP listeners and no discovery socket. Each family returned 200 for a trusted client and 403 outside the selected range. The first curl writer saw a closed connection. Reading the actual early response confirmed denial. |
| TLS | Hostname and family checks passed. A missing key blocked preparation. The image lacked a usable default trust store, so the first rejection did not prove a trust mismatch. An explicit unrelated issuer produced certificate rejection on both families and both nodes. |
| Settings and recovery | The editor preserved unrelated settings. Authentic generated 401, 403 and 404 handlers on first use. The package theme source confirms this behavior. Recovery accepts the exact candidate or those specific additions, rejects other drift and restores the original bytes and metadata. Both restored services served HTTPS again with their original discovery socket. User files, general configuration, test certificates, key and package configuration matched the baseline. |

### Before deployment

W-012 remains open. Webmin owns the following checks. Keep the standby
first and wait for the W-040 evidence window. Keep W-010 independent.

- Verify actual client addresses, trusted segment membership, NAT and
  denied test vantage points. Confirm no discovery consumers. Require
  both fixed addresses during startup. Webmin 2.680 can fall back to
  wildcard binding when neither is available or plaintext if TLS is
  unavailable. Review boot ordering, fail-closed startup and certificate
  renewal on each actual host before a live candidate. Do not add a new
  service to solve this without checking existing unit safeguards.
- Verify Bookworm ARM64 prerequisites, effective authentication, session
  and certificate paths, chain, signed-in host identity, normal refresh,
  monitoring, updates, W-040 reporting, DNS, HA and independent recovery.
  The lab exercised the login page and simulated browser confirmations.
  It cannot establish authenticated operation or restart continuity on
  either live host. Require a verified original and authorized recovery.
- Foundation retains private evidence reference `pihole-w012.rmlLnnKF`
  for qualification and failure reconciliation until paired acceptance
  and explicit disposition. No reminder or live observation started.

### Validation record

The Webmin suite reported 136 passes and two unrelated diagnostic
skips for a native Caddy binary and raw packet capability. The saved
suite exit was zero despite an outer wrapper status discrepancy.
Direct reruns confirmed both isolated service restorations, the 14
editor tests and scoped repository hooks. The workspace verifier covered
11 Python and Markdown files. Direct parsing and repository checks
covered the four YAML files and two JSON profiles it omitted.
Portfolio audit and scoped secret scan passed.

## W-010 and W-012 paired review

December 20, 2026 CST. Pinned read-only inspection covered both hosts.
Boot identities and observed service generations stayed stable. The
preferred host held all four VIPs. All 34 endpoint checks passed at
entry and exit. No configuration, restart, authenticated login, test
send, certificate replacement or access to private key contents.

### W-010 certificate handoff

Both Webmin services reference /etc/webmin/miniserv.cert and
/etc/webmin/miniserv.ca with a separate root-owned mode 0600 key.
The local leaf validated with its chain and hostname on each host.
Eight verified TLS sessions across both families, hosts and ports
443 and 10000 presented the same wildcard leaf. It expires January 19,
2027 at 23:59:59 UTC, or 17:59:59 CST. No active Webmin ACME settings
or matching renewal timers or cron commands surfaced in scope.
External automation remains unverified.

Follow the [manual handoff](../../Webmin/docs/OPERATIONS.md#pi-hole-wildcard-renewal).
Aaron owns the provider review. Webmin owns both separate installations.
The Caddy expiry timer was active on both nodes. Its presence cannot
prove Webmin renewal. Check reissue readiness January 4 or earlier at
reissue. W-010 remains open for renewed leaf and access evidence.
No provider account or external network controller was inspected.

### W-012 readiness

- Both nodes run Webmin 2.680 on Bookworm ARM64. The two MiniServ files
  matched the verified package. Perl Socket6 and Net::SSLeay loaded.
  Python TLS, OpenSSL 3, CA certificates and synchronized clocks were
  present. The configuration uses session authentication and has no
  duplicate managed keys. Package action 2 remains at 07:51 on standby
  and 03:57 on preferred. Automatic update timers stayed active.
- Configured fixed networks match the proposed /22 and ULA /64.
  Both workstation paths and parseable source addresses in the last
  MiB of each MiniServ log fell inside those ranges. No server index
  entries surfaced. Both still listen on all IPv4 and IPv6 addresses
  and IPv4 UDP 10000. Both have global IPv6 addresses. The active
  nftables rulesets were empty. This does not establish Internet access
  or exclude guest or translated sources. Confirm segment isolation
  and authorized denied-source paths before changing access.
- Both enabled services order after network-online with NetworkManager
  wait-online active and restart on failure. Neither unit has a preflight
  or drop-in. MiniServ can disable TLS on unreadable key material and
  attempt wildcard binding if all explicit binds fail. Neither fallback
  was established as an incident. W-012 must test an existing-unit
  startup check before rollout, including later boots and recovery.
  Require both assigned addresses, matching valid certificate material,
  session and runtime prerequisites. Refuse unsafe startup, verify
  exact listeners and trusted HTTPS after start, and retain SSH recovery.
- Pinned SSH and noninteractive sudo worked on both. Configuration
  metadata and space permit protected backups. Independent console
  coverage, actual backups, live recovery, authenticated dashboards and
  ARM64 startup under the revised policy remain deployment checks.
  Preserve W-040 observation and serial approval boundaries.

## W-013 Bookworm trust qualification

The previous Debian 13 image omitted ca-certificates. The [current
lab](../../Webmin/README.md#direct-https-qualification) reuses Debian
12.15 amd64 with OpenSSL 3.0.22. The clean package setup used Webmin
2.680 without running package installation scripts or systemd. The
original image and production trust stores remain untouched.

The lab rejected the wildcard before trusting its issuer. It preserved
148 existing roots and added one disposable CA. Both profiles passed
default trust, hostname and fixed-family transport. Each rejected a
wrong hostname and an unknown issuer on IPv4 and IPv6. Chain validation
and the editor preflight rejected the expired leaf. Trusted clients
received 200 and denied clients 403. Both services restored successfully
with protected files unchanged. No new production prerequisite.

Foundation retains private reference `pihole-w013.6cf906xD` for the
paired inspection, image identity and qualification receipts until
renewal and paired acceptance review. W-012 retains native deployment
evidence. No private keys or raw access logs were copied.

## Fleet Webmin handoff

Aaron selected [startup safeguards](../../Webmin/docs/WEBMIN_ARCHITECTURE.md#fleet-startup-safeguards)
for every Webmin installation. This is a fleet requirement. Enforcement
and host coverage remain unverified outside the earlier paired assessment.

W-014 owns shared implementation. Reconcile the [production inventory](../../inventory/prod/hosts.yaml)
with actual installations before claiming coverage. NTP and inventory
automation groups explicitly list Webmin. The DNS nodes demonstrated
why group declarations alone miss installations. Include monitoring
hosts, disabled services and replacements. Qualify each distinct profile
once offline, including unavailable addresses, TLS failure, startup
and recovery. Return reusable evidence to W-012. Keep per-host native
verification with the service owners. No duplicate Pi-hole guard.

W-015 owns automated replacement after issuance. A workstation command
can select eligible hosts from a reviewed inventory and reuse pinned
SSH, protected credential retrieval and native Webmin controls.
Record the hostname, profile, certificate source, key owner, chain,
paths, reload method, expiry and recovery route for each host. Preserve
the [backend key boundary](../../Webmin/docs/WEBMIN_ARCHITECTURE.md#tls-on-both-connections).
The existing direct wildcard pair is the first candidate. The December 20 fleet decision below supersedes the initial HTTP exclusion.

Require a redacted preview and one bounded approval for the selected
wave. Validate identity, lifetime, chain and key pairing before activation.
Skip unchanged material. Stage protected backups and replace the matched
set one host at a time. Check the served fingerprint and authenticated
access over the required paths before continuing. On failure stop the
wave, restore only a known valid set under recovery authority, verify
service and retain the failure. Qualify interrupted updates, bad inputs,
repeat runs and restoration offline. Return rollout results to W-010
and the [W-025 provider review](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md).
Provider issuance and payment remain independent. Do not delay manual
renewal while developing automation.

## Fleet Webmin qualification

December 20, 2026. W-014 and W-015 covered eight inventory nodes over
pinned, read-only SSH. Six had Webmin 2.680 enabled and active, session
authentication and a scheduled package job with action 2. All six had
the required local runtime tools. No production key retrieval, writes,
service control, login tests or notifications.

| Nodes | Observed baseline | Next issuance |
| --- | --- | --- |
| j1-svpihole00, j1-svpihole0, j1-svmf | Debian 12, trusted shared wildcard, separate key, leaf and chain | Retain trusted HTTPS. Protect startup, restrict listeners and remove discovery. |
| j2-svpi4mf | Debian 13, self-signed combined PEM | Move to trusted HTTPS with an approved key and verify clients. |
| j2-svntp, j2-svntp1 | Debian 13, direct HTTP, fixed LAN sources, separate start permits | Migrate both to automated HTTPS. Keep both address families, source rules, limits and permits. |
| j2-svpi3bmf, j2-svnjn2gbdev | No package, configuration, service or listener found | Exclude from this wave. Apply the standard if installed. |

The four existing TLS services expose broad listeners and UDP discovery.
The reviewed profiles use direct node names and fixed LAN addresses.
W-012 retains all trusted home devices on Pi-hole. The [subsequent decision](#w-015-serial-qualification) covers all six.
Controller DNS matched both families. The three trusted services presented
the same leaf expiring January 19, 2027 at 17:59:59 CST. Check readiness
January 4 at 09:00 CST or at reissue if earlier. Aaron retains W-025
issuance. Aaron subsequently approved the three additional recipients. No automatic
issuance, permanent HTTP exemption or new proxy dependency.

### Qualification boundaries

Existing editor tests alone could not establish real startup, served
identity or recovery. The [offline exercise](../../Webmin/tests/qualify-webmin-fleet.py)
used the pinned Webmin package and disposable trust in networkless
Debian 12 amd64 containers. Six profiles passed initial installation,
repeat, actual MiniServ dual-stack TLS, replacement and exact prior
generation restoration. Missing address or key, expired material, partial
retry, unexpected listener, duplicate options, stale boot or baseline
and unrelated recovery drift stopped progression. Authentication and
update files remained unchanged. On the NTP profile a separate isolated
systemd run with a simple MiniServ unit started successfully, then skipped
on missing IPv6 with zero restarts and no listener.

[Controller tests](../../Webmin/tests/test_webmin_renew.py) used generated
certificates, injected Doppler responses and simulated SSH. They covered
chain ordering, hostname and key matching, recipient and profile binding,
cancel, stale admission and stopping after failed acceptance. A combined NTP trial passed the controller's generated
wildcard material over container stdin to the real installer, activated
the guarded service under systemd and verified the new generation on both
addresses. This substituted local transport and test credentials for SSH
and Doppler. It did not exercise live callbacks or signed-in acceptance.

The controller, direct transport, MiniServ and browser suites passed
20 tests. The fleet task import passed Ansible syntax validation. Scoped
repository hooks passed. Workspace vexp covered 16 Python and Markdown
paths without parse or import errors. Direct checks cover the six YAML
and four JSON inputs and the native unit exercise covers the drop-in.

W-014 returns the guard to W-012. W-015 owns the next
[serial operation](../../Webmin/docs/OPERATIONS.md#fleet-certificate-replacement).
See the [serial follow-up](#w-015-serial-qualification) for recovery
and the remaining operation boundaries.

Private receipt set `webfleet.pEQvf3zK` belongs to Webmin. Retain redacted
inspection, test results and source identities through fleet acceptance
and recovery review. No publication or cleanup of historical evidence.

## W-015 serial qualification

December 20, 2026. Aaron approved one shared wildcard for the six
[direct profiles](../../Webmin/docs/WEBMIN_ARCHITECTURE.md#direct-fleet-https),
trusted home LAN only and no UDP discovery. Offline scope only.

The [wave](../../Webmin/tests/qualify-webmin-wave.py) ran in controller
order with one generated wildcard and six isolated Bookworm systemd
containers. The first setup stopped because two new trust anchors
entered a check for one. Importing them separately preserved the check.
The complete rerun passed on all six profiles using pinned Webmin 2.680.

- The lab staged the helpers and additive guard directly. MiniServ
  served the expected trusted leaf on both fixed addresses with zero
  restarts. Each family returned 200 to an allowed source and 403 to
  a denied source. No additional TCP listener or UDP 10000 appeared.
- User, package update and global configuration files retained their
  hashes. Each unmanaged baseline returned byte for byte. A start
  attempt hit the guard and left no listener. This proves containment,
  not restored dashboard availability. The earlier managed renewal
  exercise above covers returning to a trusted serving generation.
- The lab used container stdin and a simple unit. It never credited
  signed-in or peer acceptance. All 23 focused tests passed. Controller tests cover the
  attended callback contract, including boot drift, failure holds,
  recovery evidence and uncertain publication. The explicit wildcard
  SAN check and callback changes were tested separately from the wave.

At reissue Webmin owns the live adapter and separate authorization.
Verify pinned SSH, actual backup and unit controls, NTP permits and limits,
peer health, ARM64 and Debian 13 behavior, independent client paths,
signed-in dashboard refresh and package job survival per host. Return
acceptance to W-010 and W-025. Keep manual contingency until then.
No production contact, credential retrieval, notification or publication.

Webmin retains private set `webmin-w015.XbGCBK12` through fleet acceptance
and recovery review for lab outcomes, failure diagnosis and reviewed source
identities. Keep earlier evidence intact.

## W-011 standby delivery decision

December 21, 2026. **Hold preferred enrollment.** The
[Notification W-040 review](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-december-21-review)
confirmed both scheduled launches and current paired DNS answers.
Neither report has attributable end-to-end delivery evidence. Reminder
delivery is separate. W-008 remains accepted. Notification owns the next
natural report review with Server Configs. Foundation can prepare the HA
continuity and recovery plan independently. Require both returns, the
preferred baseline and separate authorization before any transition.

## W-011 controlled report return

December 21. [W-040 verified the standby Needrestart test](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-controlled-needrestart-report).
Accept this direct path separately. Webmin and cron failure delivery
remain unverified. The recurring rejection points to a separate Pi 4
cron route under W-034. Keep preferred enrollment blocked pending the
remaining W-040 evidence, HA review and separate approval.

## W-011 standby access hold

December 21, 2026. [W-040 could not reach the standby or relay](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-standby-access-hold).
Neither new test ran. Retain the earlier direct Needrestart result.
Notification owns the missing Webmin and cron evidence. Foundation
retains the independent HA review. Preferred enrollment remains blocked.
No preferred-host access or change occurred.

## W-011 standby routing return

December 21. [W-040 satisfied the standby routing prerequisite](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-standby-routing-decision)
with separate Needrestart, Webmin and cron-route evidence. Earlier
access limitations are resolved. Notification retains natural-event
follow-up. DNS and VIP checks passed with the preferred node serving.
They do not demonstrate standby capacity under failover. Foundation
retains the [HA review](PLAN.md#w-011-preferred-continuity-review),
preferred baseline, recovery and separate authorization requirements.
No preferred configuration changed.

## W-011 preferred continuity findings

December 21, 2026, 11:44–11:47 CST. **Partial. Hold preferred enrollment.**
Foundation verified the boot dependency and steady-state headroom.
No transfer, reboot, recovery, notification or configuration change occurred.

### Preferred boot and HA behavior

Pinned SSH, hostnames and boot continuity passed for the pair and the
Munin master. Both kernels support MEMCG. Firmware kernel and initramfs
copies matched the running 6.12.119+rpt-rpi-2712 release on each node.
Neither reported a pending reboot marker. Standby has effective memory
accounting. Preferred has the disable argument, no memory controller at
root or system.slice and no slice counter. Its single firmware command
line has no override or trailing newline. The existing guard requires
the [memory correction](../../foundation/docs/MEMORY-CONTROLLER.md)
and a preferred reboot. Preserve the line ending and recheck boot selection
at admission. No W-008 input or authority carries over.

Both enabled Keepalived configurations matched the maintained
[preferred](../../Keepalived/configs/keepalived-pihole0.conf) and
[standby](../../Keepalived/configs/keepalived-pihole00.conf) files.
Priorities 150 and 100 with a ten-second preemption delay permit
[automatic return](../../Caddy/docs/ARCHITECTURE.md#coupled-failover)
before the operator completes recovery checks. The delay provides no
manual hold. December 9 standby logs show both instances entering MASTER
but lack correlated service proof for the current release and boot.

### Capacity and continuity

Munin supplied 216 complete five-minute averages per series per host
over 18 hours ending 11:35 CST. On four cores per host the sum of both
nodes' worst non-idle estimates was under 37 of 400 CPU ticks per second.
Peak load averages were below 0.70 each. Standby free memory stayed
above 5.9 GiB in those averages. Preferred application memory peaked
below 0.5 GiB. Both showed zero swap use, gigabit links, over 7 GiB
available at inspection and no throttle flags. This supports an attended
trial at comparable demand. Five-minute means can hide bursts and do
not prove service while standby carries both workloads.

- Both snapshots showed all four VIPs on preferred and six active
  services per node. All 24 direct and shared DNS checks returned the
  expected proxy A and AAAA answers over UDP and TCP on IPv4 and IPv6.
  All ten trusted HTTPS checks passed across both families, covering
  node health, Webmin entry pages and shared administration login.
  Authenticated recovery and offline console access remain unverified.
- Gravity Sync, Caddy sync health and web health last succeeded on both.
  Gravity database bytes differed. Logical comparisons matched for list,
  domain, client and group policy and assignments, all 308,706 gravity
  rows and the custom list. Caddy release, Caddyfile and leaf matched.
- The only failed unit on each node was caddy-cert-expiry.service.
  Exit 41 accompanied both proxy and Apprise backend 30-day warnings
  for January 19, 2027 at 17:59:59 CST. Preserve the alerts. Caddy and
  Notification own [renewal checks](../../Caddy/docs/OPERATIONS.md#check-the-proxy-certificates)
  alongside [W-010](WORK.md#tasks-and-findings). Recheck both endpoints
  at admission and after renewal. Hold on changed failures or trust loss.

Foundation retains private W-011 review receipts from December 21
through paired acceptance and recovery review. The first reads stopped
at an absent v1 memory entry and unavailable pressure files. Effective
v2 controllers, counters and retained Munin series resolved the review
questions. No pressure data assumed. See the
[transition plan and remaining proof](PLAN.md#w-011-preferred-continuity-review).

## W-011 return policy

December 21, 2026. Aaron selected the existing production behavior for
[W-011 planning](PLAN.md#w-011-preferred-continuity-review). One attended
handoff lets standby demonstrate service before preferred maintenance.
Normal startup then permits automatic return without changing HA policy.
The planning decision is closed. Live capacity, transition timing,
recovery and preferred guard enforcement remain unverified. No host
contact or operational authorization accompanied this decision.

## W-011 offline timing and recovery

December 21. **Offline checks passed. Preferred enrollment remains
blocked.** No production contact, service action or boot-volume write.

### Timing

The earlier snapshots lacked per-round timestamps. Disposable loopback
listeners exercised ten parallel clients per one-second monotonic tick.
Eight dig requests checked A and AAAA over UDP and TCP on IPv4 and IPv6.
Two curl requests used fixed loopback addresses, certificate verification
and HTTP 200 on the login path. The local success window ran 60.088 seconds
from first dispatch to final completion. All 610 checks passed across
61 rounds. Maximum dispatch delay was 7.1 ms rounded up and the last
client finished within 104 ms of its scheduled tick in every good round.
The longest same-client start interval was 1.004 seconds rounded up.

In a separate fault round both UDP listeners withheld replies. The
750 ms subprocess limit caught all four timeouts, with the other six
checks still passing. The round ended within 761 ms of its tick. The
sandbox denied socket creation, so the test used loopback outside it.
No failed round counts toward a healthy window. Sampling can miss a
short outage. These timings cover client overhead and timeout handling
only. Live latency, full observer load and native transitions remain open.

### Recovery

The retained preferred records contain file identity and partition
metadata. For this rehearsal only, Foundation reconstructed the boot
line from the paired layout and preferred partition identity. Exactly
one reconstruction matched the preferred digests from baseline,
admission and both subsequent reads. The standby original did not match.
Never use reconstructed bytes for production restoration.

The maintained [boot helper](../../foundation/scripts/boot-file.py)
ran through its CLI in a rootless user namespace using local host and
boot admission on disposable files. Staging appended only the memory
enable argument with no final newline. Backup bytes and private modes
matched. Restoration returned the original bytes and mode. A repeated
restore, altered backup, unexpected target and wrong boot were refused
without overwriting the target. Both existing boot unit tests passed.

Foundation retains the private December 21 W-011 offline timing trace,
helper identity and recovery outcomes through paired acceptance and
recovery review. Receipts were read back and scratch files removed.
The earlier broad filename search could not traverse unrelated mapped
fixture paths. Only verified Pi-hole records informed this rehearsal.
Native FAT persistence, actual recovery access and boot success require
the [preferred operation](PLAN.md#w-011-preferred-continuity-review).

## W-011 live observer baseline

December 21, 12:18–12:20 CST. **Normal-load observation passed.**
Read-only checks left preferred serving all four VIPs. No service
transition, boot edit, reboot or enrollment occurred.

- The external observer completed 61 rounds across 60.137 seconds.
  All 610 shared checks passed. Eight DNS checks per round verified
  proxy A and AAAA over UDP and TCP on both families. Both trusted
  proxy login requests returned 200. Maximum dispatch delay was under
  32 ms. Every shared round completed within 141 ms of its scheduled
  tick with a 750 ms client limit and no retries. The largest interval
  between consecutive starts of the same check was under 1.028 seconds.
- Every five seconds, the observer also checked both peers. All 312
  direct DNS, health and Webmin checks passed across 13 rounds. Each
  host retained its pinned identity, boot, six active services and
  expected VIP set in all 13 SSH samples. Both hosts retained over
  7 GiB available memory. No Keepalived role transition appeared in
  either journal. Sync and web checks last succeeded. The previously
  assessed certificate warning remained the sole failed unit per host.
- The direct checks ran concurrently with shared probes but the baseline
  collector waited for SSH between ticks. During an interruption, keep
  unavailable-peer checks off the shared timing path. Expected preferred
  SSH loss must never pause shared observation. This baseline cannot
  establish continuity between samples or standby takeover capacity.

### Preferred recovery access

Aaron confirmed independent console access. Preferred reported an active
local login service. Foundation retrieved the actual single-line firmware
command file using pinned SSH and verified the owner-private off-host
copy against both live reads and the historical preferred identity used
in the rehearsal. Both partition identities matched. The root selector
points to the NVMe ext4 root. The boot partition is FAT. Use only a
freshly revalidated preferred original for recovery.

The observed EEPROM order 0xf461 tries microSD before NVMe under the
[Raspberry Pi boot order definition](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/eeprom-bootloader.adoc#boot_order).
A separate Pi 5 Linux card can provide access if startup fails before
a shell is available. No change to the boot order or disk-removal drill
is needed. Aaron confirmed a spare microSD and reader are available.
Card preparation remains open. No recovery boot or media test occurred.

Foundation retains the private December 21 W-011 baseline trace,
paired observations, partition identities and verified original through
paired acceptance and recovery disposition. Recheck the off-host copy,
current boot selection and recovery access at admission.

## W-011 independent observation

December 21, 12:28–12:30 CST. **Observer passed. Live operation pending.**
The [workstation observer](../../foundation/scripts/observe-pihole-ha.py)
ran independently of the SSH client. A local OpenSSH transport withheld
its banner for seven seconds. No production connection was disrupted.
All 620 shared probes passed over 62 consecutive ticks, including seven
full rounds during the timeout. The slowest round finished within 275 ms.
Both independent direct observers passed all 264 checks combined.
The window tested sampling continuity during SSH loss. It did not
exercise a reboot, workstation failure or VIP transition.

Pinned SSH before and after confirmed stable boots, six active services
per node, preferred ownership of all four addresses and no logged role
change. The known certificate warning remained. Preferred kernel and
initramfs matched the running release. The memory controller was absent.
The backup and measured boot inputs remain subject to fresh admission.

Aaron reports a bootable Debian 13 microSD. This resolves preparation
of media. Confirm Pi 5 compatibility, local credentials and independent
access to the saved file at the window. No recovery boot was attempted.
Foundation retains private W-011 preparation evidence and review identity
through paired acceptance and recovery disposition. The
[attended proposal](PLAN.md#w-011-attended-operation-boundary) requires
separate authorization. No eligibility for preferred enrollment yet.

### W-011 package disposition

The private preferred package passed Foundation provenance checks on
the 20-member manifest before sealing, after sealing and on extraction
from the retained archive. Use the private December 21 W-011 preparation
review identity with the matching archive and owner map. The archive
includes pre-seal ledger snapshots. These checks establish file binding.
They cannot grant approval or establish native recovery. The two new
observer files were staged for provenance. No deployment or publication.

## W-011 attended operation

**Partial, December 21, 2026 CST. Preferred memory accounting is active.
HA continuity failed during automatic return. Service recovered.**
Aaron approved one attended operation with conditional recovery and
confirmed console attendance, Pi 5 rescue media, local access and card
removal. The verified 20-member package and single-use authority are
consumed. No standby edits, mail enrollment or second reboot occurred.

| Time | Observation |
| --- | --- |
| 12:32–12:34 | Verified the retained approval identity and archive, fresh pinned admissions, replicas, protected inputs, timings and recovery access. Only the known certificate warning was present. |
| 12:34:35 | Both standby instances became MASTER after the preferred Keepalived stop. All four VIPs moved. Direct checks and over 60 seconds of shared service passed before staging. |
| 12:35–12:36 | Added only the memory enable argument. Verified the protected backup against the off-host original, FAT readback, kernel, initramfs, firmware configuration and remaining service checks. |
| 12:36:24 | Requested one preferred reboot. Pinned SSH observed a new preferred boot within 30 seconds. Standby retained its admitted boot. |
| 12:37:12–12:37:20 | Both VIP families returned together. The administration login failed nine consecutive one-second samples on both families. Caddy confirmed HTTP 503 for all 18 matching requests. No sampled DNS failure. |
| 12:37:21 onward | Caddy marked its local backend up. Both shared paths recovered without intervention. All 160 remaining rounds passed. Aaron confirmed authenticated Pi-hole and preferred Webmin access. |

The independent observer recorded 389 consecutive rounds, including
3,112 successful DNS checks and 760 of 778 successful HTTPS checks.
These are sample counts. The exact client outage duration is unknown.
The observer retained its failure flag through recovery. It was stopped
intentionally after terminal checks. Direct paths passed on both hosts.

Preferred retained the reviewed kernel and partitions. The boot journal
and root and system.slice controls confirm effective memory accounting
and a readable slice counter. Both nodes returned healthy core services,
watchdog, time sync, replica data and current sync checks. Transient
startup checks failed before reaching BACKUP. The two priority error
entries were a lighttpd startup line and a closed SSH handshake.
The known certificate warning remains tracked. No boot rollback was
indicated. The fault was in the proxy return path.

The shared failure stopped progression before both DynamicUser admission
checks and the guarded non-producing Needrestart diagnostic. These remain
unattempted. W-011 holds [Notification W-040](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md#next-action)
and W-005 pending controller enforcement and HA acceptance.

The process-name filter emitted a length warning. A direct process list
and unit checks confirmed no conflict before reboot. A comparison first
grouped two unlabeled digest lines. Separate partition and release
comparisons passed. Use distinct labels and bounded process checks in
future reviews. Neither issue explains the HTTP responses.

Foundation retains the private December 21 W-011 live receipts, sealed
package, original, backup and phase records through paired acceptance
and explicit recovery disposition. Removed only verified inactive host
helpers and transfer inputs. Verified the archive and removed workstation
scratch. No restoration, rescue boot or remaining automatic authority.

## W-016 preferred proxy readiness

Caddy's first active check of the Pi-hole backend on loopback port 8080
was refused at 12:36:51. Both tracking scripts succeeded at 12:37:00.
VRRP returned ownership at 12:37:12 while Caddy still had no available
upstream. The next active check succeeded at 12:37:21, matching the
[30-second interval](../../Caddy/configs/caddy/conf.d/10-pihole-admin.caddy).
The [listener check](../../Caddy/docs/ARCHITECTURE.md) can pass while
the application route cannot serve. Confirm that distinction before
any further preferred maintenance.

Caddy and Keepalived own the return to W-011. Compare native readiness
options against this timeline offline. Preserve the existing treatment
of isolated backend failure and coupled VIP ownership. Verify both
families can serve the actual login route at return, without hiding
failed probes or assuming a fixed delay solves readiness. No live
change or repeat transition authorized.

## W-016 offline interval comparison

December 21. **Five seconds passed the observed startup case. Native
continuity remains open.** The [proposed fragment](../../Caddy/proposals/10-pihole-admin.caddy)
differs from the pinned release only in the active health interval.
No HA node contact, deployment, hold release or production pin change.

The [authentication integration](../../Caddy/tests/authentication-resilience-integration.py)
reserved the local backend port without listening. Caddy marked the
backend down. Both login paths returned 503 while both listener checks
returned 204. The test then opened the listener after nine seconds.
This models a delayed backend. W-011 did not measure its exact ready time.

| Measured from first observed exclusion | Accepted 30 s | Proposed 5 s |
| --- | ---: | ---: |
| Listener opened | 9.07 s | 9.06 s |
| Both login pages verified | 30.25 s | 10.15 s |
| Time excluded after listener opened | 21.18 s | 1.09 s |

Both network-disabled runs used the retained ARM64 Caddy 2.11.9 executable
matched to the production inventory under QEMU. The proposal overlaid
only the route in the disposable test container. Both full node configs
adapted and validated. Loopback TLS, authentication, immediate retry,
no POST replay, backend exclusion and recovery passed. The workload
used the real proxy and a local HTTP test backend. It did not simulate
VIP movement, ARM hardware, real credentials or native service load.

The observed return occurred about 21 seconds after Caddy started.
The proposal cleared that reference in this trial. A five-second check
does not guarantee readiness or cap all outages at five seconds. It
raises active probes per handler from two to twelve per minute, with
redirects adding backend requests. Check the extra traffic and log volume
during release acceptance. No changes to VRRP, monitoring or login retries.

Foundation retains private December 21 W-016 comparison logs and
candidate identities through live disposition. Initial launches failed
before the test because an output file limit also restricted Podman
database writes. Local runtime checks passed and bounded log capture
replaced that limit. See the [remaining release and HA checks](PLAN.md#w-016-startup-readiness).

Host and Debian authentication profiles, eight lifecycle and release
policies, Markdown checks, portfolio audit and six portfolio tests passed.
Workspace verification covered the six Markdown and Python paths and
reported no parse errors. It omitted the proposed Caddy fragment. Direct
byte comparison and both native Caddy configuration validations covered
that file. The developer test image uses a different Caddy build. The
measured comparison above used the verified ARM64 binary in both runs.

## W-011 preferred guard acceptance

December 21, 2026. Aaron approved a separate guard check on j1-svpihole0.
The preliminary check looked for a counter at the cgroup root. Before
staging, Foundation verified memory controller availability and the
actual system.slice counter. Both native admissions exited successfully
with DynamicUser, 1 GiB memory, 50% CPU and task limits of 128 then 64.

One guarded, list-only Needrestart diagnostic passed on the 2712 kernel.
Peak memory was 39,649,280 bytes with zero swap. Running and expected
kernels matched. Transient units and staging were gone after verification.
Both peers retained their boot identities, healthy services and sync.
Preferred held all four VIPs and standby held none. All 34 direct and
shared probes passed before and after. The existing standby certificate
expiry warning remains. No reboot, takeover, mail change or send occurred.

[Notification W-040](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-preferred-handoff)
can qualify preferred mail independently because its transaction requires
no service interruption or role change. Repeat health and recovery checks
at admission. W-005 still needs W-016 for cold return acceptance.
Foundation retains private W-011 guard receipts through paired acceptance.

## W-016 independent registration

December 21. [Caddy registration](../2026-12-19-caddy-workflow-modernization/RESULT.md#w-006-independent-registration)
prepared the five-second route against the accepted release without
including the held Apprise change. The isolated Debian Caddy 2.11.4
test passed both configurations, authentication, recovery and POST
protection. Login recovered in 10.03 seconds. Keep the earlier ARM64
comparison separate. Neither run proves live continuity.

The serving-health deployment scripts accept additions and withdrawals
of numbered routes starting at 20. The existing 10-pihole-admin route
requires a replacement. Qualify that exact replacement and restoration
against the pinned parent before reviewing a runner. Preserve all other
routes and TLS. No live release or transition occurred.

## W-016 replacement qualification

December 21, 2026. Caddy qualified the five-second Pi-hole check in the
separate branch `w016-route-replacement`. Resume in the workspace checkout
`.local-workspaces/w016/homelab-server-configs`. Preserve its working changes and adjacent
read-only test inputs through integration or withdrawal. Caddy owns their
retirement. The main checkout retains the unexecuted W-015 definition.
Do not merge competing execution selections.

The existing addition tests could not establish safe replacement.
The paired application suite ran the real outer runner and transaction
with isolated Caddy, simulated transport and service control. It checked
the old and new route identities, exact interval delta, unchanged TLS and
other payload records, parentage and matching child manifests. The
primary passed before exposure. Both nodes and the shared name returned
HTTP 200 on the login path over IPv4 and IPv6.

A secondary 503 also affected the immediate local recovery probe. The
outer runner contained replication and verified both original selections,
login routes and resumed monitors. The failed release stayed failed.
No production system was contacted. Authenticated sessions, target
capacity, production timing and cold return remain unproved by this suite.

### Reassessment and evidence

Admission initially rejected the proposal path as a scalar. After that
correction the verifier detected the fixture using the staged publisher
as the installed version. The fixture now retrieves the accepted historical
publisher and verifies it against the installed inventory. The first
readback tried to read the inactive directory while the node was mounted.
Both copies matched after teardown. The verifier now checks the returned
files alongside the retained command, phase and recovery records.

Both paths passed on the final graph. The evidence mutation tests and
authorization readiness check passed, including readback from private
storage. Caddy retains the December 21 W-016 replacement receipts and
runner identity through release disposition and archive. Shell checks,
serving-health regression and repository policies passed.

Before asking Aaron for release approval, confirm the current parent,
both peer identities, tools, stable roles, service and recovery readiness
and absence of competing operations. Repeat the readiness check against
the retained evidence. Preserve the accepted source until deployment.
After live acceptance, update rebuild inputs and the interval assertion.
Require separate authority and observation through a cold return before
closing W-011 continuity. W-040 remains independent.

## W-016 release attempt

December 21, 2026, 13:27 CST. Aaron authorized one attended release
and conditional recovery. The registered runner was consumed. Both
peers matched the pinned parent, route, installed publishers, finalizers
and reconcilers. Only A requires the isolated validator. Its identity and
native validation passed. The initial B helper check assumed symmetry.
The installed B callers were verified independent of that helper.

The readiness review missed the [publisher lifetime requirement](../../Caddy/scripts/publish-release-v2.sh).
The wildcard expires January 19 at 17:59:59 CST. Both leaves failed
the 30-day check. Primary preparation exited 1 before revision creation.
Without a target receipt the outer runner stopped with status 125.
No activation, reload, replication, restoration or HA transition occurred.

Independent readback confirmed unchanged boot identities, releases,
manifests, interval, sync inventories, services and four preferred VIPs.
All ten shared observation samples passed. Direct and shared dual-stack
DNS and HTTPS checks passed after cleanup. The verified disposition
program removed both temporary uploads. No recovery or replay is due.

Caddy retains private December 21 paired readiness, execution and cleanup
receipts through terminal archive and review. Preserve the executed graph
in the w016-route-replacement worktree pending the terminal commit and
annotated tag. The main checkout no longer offers the consumed candidate.
The separate W-015 publication and sender hold remains unchanged.

Aaron owns [W-025 provider coordination](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md#caddy-reissue-handoff).
The [one-day decision](#w-016-certificate-lifetime) supersedes the renewal prerequisite.
Cold return still requires separate authority. W-040 remains independent.

## W-016 certificate lifetime

December 21. Aaron changed the release minimum to one day (86,400
seconds). The previous 30-day rejection remains a failed, consumed
operation. W-025 owns automation review. Manual renewal and expiry
alerts continue independently. The observed January 19 expiry cleared
the new threshold on December 21. Verify the actual leaf again at admission.

Caddy owns the neutral source in the caddy-one-day-lifetime branch
under `.local-workspaces/caddy-policy/homelab-server-configs` in the workspace. Keep its
test inputs through integration or withdrawal. The publisher, paired
admission and certificate repair preflight check the same interval.
The two deployment worktrees retain their original pins. No host
configuration, accepted deployed identity or authorization changed.

The 365-day test leaf could not distinguish either policy. Short-lived
OpenSSL certificates exercised the three checks with less than one day
and two days remaining. The publisher rejected the short input. Host
synchronization, certificate and repository policy profiles passed after
updating the source-only inventory and supplying the linked DNS guide.
A separate network-disabled Debian run passed the lifetime checks.
The full Debian profile could not resolve the linked worktree Git metadata.
The base image lacks Python and the alternate image cannot create the
validator network namespace. Full publication remains unverified.
Caddy retains private policy logs through successor qualification.
The [successor review](#w-016-one-day-qualification) follows.

## W-016 one-day qualification

December 21, 2026. Caddy published and verified only the
[annotated archive](https://github.com/Racerx323/homelab-server-configs/releases/tag/caddy-pihole-readiness-terminal-2026-12-21).
The remote main branch stayed unchanged. The archived operation,
transaction and runner matched their terminal record. Repository checks
and the configured secret scan passed. Five default scanner matches
were existing historical runner hashes. The missing DNS guide was
supplied to the local validation workspace.

Resume in the w016-route-replacement worktree. Its uncommitted successor
uses the one-day publisher and paired admission checks. The initial
fixture selected a different finalizer and the neutral lifecycle row
still described an inactive definition. After matching the installed
tool pins and correcting the row, the isolated application suite passed
replacement and recovery after secondary failure. Mapped-owner access
allowed verification of protected test files. Eleven evidence mutations
were rejected. The retained graph passed authorization readiness, host
profiles and serving-health regression. The earlier general Debian
profile limitation remains separate. Caddy retains the December 21
successor receipts and runner identity privately through disposition
and archive. Temporary test directories were compared and retired.

Both peers selected the expected parent. Manifest checks, tool and
route identities, service state, incoming queues and preferred ownership
passed. Both leaves expire January 19, 2027 at 17:59:59 CST and passed
the one-day check. No competing runner was observed. A direct probe
using the VIP hostname returned 421. Matching each hostname to its
listener returned 200 on both nodes and the VIP over both families.
Both DNS endpoints returned the expected A and AAAA records.

Aaron owns the attended release decision. Recheck the parent, leaves,
roles, queues and reviewed identity before upload. No live change or
failover occurred. Preserve W-015. After release, reconcile rebuild
sources and return separately authorized cold-return evidence to W-011.

### Failed release closeout

Aaron removed mandatory publication for reconciled Caddy failures.
The [closeout procedure](../../Caddy/docs/DEPLOYMENT_LIFECYCLE.md#failed-and-reconciled)
now permits local disposition with a history entry and verified private
evidence. The existing tag stands. No replay or release authority changed.
The registry regression previously covered only planned tags. It now
accepts an untagged failure and rejects conflicting tags, missing tags
for other outcomes and mismatched history. The W-016 runner identity
and retained authorization readiness still pass.

## W-016 attended release

December 21, 2026, 14:32–14:33 CST. Aaron authorized one attended
release and conditional recovery. Preflight matched both hosts, the
approved runner, parent, tools, one-day certificate threshold and VIP
ownership. Caddy activated the five-second Pi-hole backend check on
the preferred node and replicated it to standby. The runner exited
zero. All 20 phase statuses passed, including both monitor completions,
shared verification, evidence readback and cleanup. No recovery ran.

Independent SSH readback verified the same child and manifest on both
nodes, full manifest integrity, the exact route, unchanged boot identities,
active services, empty incoming queues and four preferred VIPs. All six
direct and shared IPv4 and IPv6 login GETs returned 200. Both DNS VIPs
returned the expected A and AAAA records. No cold return, credential
test, DNS change or W-015 action occurred. Foundation W-011 still needs
separate authorization and observed continuity through native return.

The executed definition remains in w016-route-replacement with the
successor cleared. Caddy retains the December 21 attended v2 receipts
privately through archive and review. The accepted terminal tag requires
publication authority. Current rebuild files, inventory and the five-second
assertion are in caddy-one-day-lifetime pending integration. Preserve
the held main checkout. [W-015](../2026-12-19-caddy-notification-integration/WORK.md)
must rebase and requalify before any execution.

### W-016 accepted archive verification

December 21. Aaron authorized publication and verification of the accepted
archive only. The [annotated terminal tag](https://github.com/Racerx323/homelab-server-configs/tree/caddy-pihole-readiness-v2-terminal-2026-12-21)
and [commit](https://github.com/Racerx323/homelab-server-configs/commit/1915c074a936ccbb547db9131e9fa5b030811daa)
matched remote readback. Main and the failed-attempt tag stayed unchanged.
No push workflow ran for the tag. The ten-file tree passed terminal checks,
the staged secret scan and commit hooks. The execution inputs matched
the retained qualification except for the two registries cleared at
closeout. All 20 phase statuses and both independent readbacks agreed.

Caddy retains the private publication receipts under `w016-tag.H0uEl0Gu`
through archive review and staging retirement. Twelve outstanding edits
remain unchanged in the replacement checkout. Preserve both worktrees.
No live action, W-015 release or cold-return acceptance followed.

### W-011 cold return preparation

The three offline observer tests passed. No live transition occurred.
The [revised plan](PLAN.md#w-011-cold-return-after-w-016) isolates the
remaining cold startup question from the completed memory correction.

### W-016 local worktree ownership

Caddy owns two linked checkouts under the workspace root. Both parents
also contain six supporting DNS and monitoring files each, compared
with the source repositories. Neither checkout had staged changes at
review. Keep raw receipts in private evidence storage.

- `.local-workspaces/w016/homelab-server-configs` holds the consumed release and terminal
  record. Retire the worktree after verifying the accepted archive and
  preserving all remaining changes.
- `.local-workspaces/caddy-policy/homelab-server-configs` holds the accepted rebuild inputs.
  Retire after integration and verification of the current source and
  any remaining branch changes.

Use the owning Git repository to retire each worktree. Remove only
verified inactive support copies and empty parents.

December 21. Git moved both checkouts and the supporting files to the
[registered destinations](WORK.md#w-016-staging). Both old directories
are gone. The branch, HEAD, index, status, working files and support
copies matched across each move. Both Caddy policy checks and current
artifact checks passed. Follow the [worktree procedure](../../../personal-codex-skills/docs/engineering-methodology.md#temporary-engineering-worktrees)
at retirement.

## W-011 December 21 takeover and recovery

At 14:56 CST the preferred Keepalived stop transferred all four VIPs
to standby. Both standby instances logged MASTER about 0.31 seconds
after preferred began stopping. The existing external observer recorded
218 consecutive one-second rounds. One round began about 51 ms before
standby logged MASTER. Four DNS probes timed out and both login probes
failed. The next round passed. This does not establish an outage length,
a Caddy failure or a failure to transfer ownership.

The zero-loss criterion stopped advancement before reboot. After over
60 seconds of healthy standby service Aaron authorized a single preferred
Keepalived start for recovery. Both families returned to preferred.
Boot identities stayed unchanged. Direct checks and over 60 seconds
of shared service passed. Aaron confirmed both authenticated dashboards.
Both workstation observers stopped intentionally. No monitoring or
configuration was installed. Foundation retains private December 21
return receipts through continuity review.

Keepalived takeover and warm return passed. Uninterrupted client access
did not pass. Cold startup with the five-second interval remains untested.
Foundation owns the service tolerance review with Aaron. Use these results
before proposing any repeat. No further transition is authorized.

## W-011 failover acceptance

Aaron accepted Keepalived takeover and warm return on December 21 and
retired the zero-interruption criterion for this handoff. The
[original observation](#w-011-december-21-takeover-and-recovery)
stands. One sampling round included four DNS timeouts and two failed
HTTPS checks. The roughly 310 ms measures the interval between service
stop initiation and standby MASTER journal entries. It does not measure
client outage duration or establish a future tolerance.

Exclusive ownership and stable recovery establish the failover outcome.
The earlier cold-start HTTP 503s remain a separate W-016 question.
Caddy will check readiness during the next separately authorized preferred
reboot. No dedicated repeat is needed for Keepalived acceptance.

## W-016 retirement

December 21. The W-016 tag resolves to the consumed checkout's commit.
The [weekly rebase](../2026-12-19-caddy-notification-integration/RESULT.md#w-015-december-21-rebase)
already incorporated the five-second Pi-hole baseline. The current source
includes later deployment, validation and alert changes. Do not overwrite
it with the older manifests or regressions.

The [private retirement record](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#ac-020-worktree-retirement)
covers the 12 W-016 and 36 policy changes, verified against the original
bases, and six matching sibling inputs per task. Git removed the linked
checkouts and both staging directories are gone. Both branch references
remain. This supersedes the earlier retention instruction. The separate
cold-return observation remains open.

## December 22 cold return

Aaron authorized both reboots. Initial degraded status was limited to the documented certificate warning. Both nodes passed baseline DNS, HTTPS and backend checks. Standby j1-svpihole00 returned first on a new boot. Its clock converged before preferred reboot. The preferred node j1-svpihole0 then rebooted once. Standby took all four addresses at 14:32:03 CST. The shared observer failed nine of ten probes in round 100, including both login probes. The next round passed. This sample does not measure outage duration. Preserve the failed observer status. All other 210 rounds passed.

Direct preferred login returned 503 during startup through 14:32:35.935. IPv4 and IPv6 both returned 200 by 14:32:36.427 and remained successful through observation. Keepalived logged MASTER for both families at 14:32:51.39. Standby logged BACKUP by 14:32:51.97. Timestamps compare workstation samples and host clocks, so the roughly 15-second lead is approximate. No sampled shared login failure at preferred return. All 79 additional rounds passed on shared, preferred and standby endpoints. The direct node observer checks health and Webmin. Separate real login GETs established W-016 readiness.

Final ownership was exclusive on preferred. Both new boots retained release and Keepalived configuration, synchronized clocks, active certificate timers, healthy DNS, proxy, Webmin and backend checks. No pending, inflight or dead-letter items remained. The root cgroup lacked memory.current. The system slice confirmed accounting with zero swap on both. No new scan, forced ownership transfer or configuration change. Return W-016 through W-011 to W-005. The accepted transition rule permits brief disruption. Preserve the original failed trial. Foundation retains fleet-dec22 HA observations and journals through review.

## W-010 provider assessment

December 24. The order interpretation was superseded on December 25. Follow
[W-025](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md#december-24-assessment)
on January 4. Keep manual reissue and the existing serial acceptance path.
No automated renewal has been tested.

Aaron approved [ACME qualification](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md#qualification-evidence).
Client capability and public DNS checks passed the assessment stage.
Account entitlement details and record-level authority remain unverified.
Preserve the January 4 contingency review and the existing deployment path.

## W-025 manual renewal

Aaron chose manual renewal on December 25. [Docs watches for availability](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md#w-025-disposition).
Keep W-010, six serial Webmin checks and both Caddy W-024 timer results.
No certificate was issued or installed during this review.

## W-010 fleet inventory

December 25. [Fleet renewal checklist](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md#fleet-renewal-inventory).
Strict SSH and hostname checks covered eight systems. The same wildcard
was observed on three Webmin endpoints, both Apache SNI names over both
families, both Caddy releases and five application names per proxy.
Both proxies verified the Apprise and Netdata backends. Pi 3 verified
Parent stream TLS. Local SVMF probes of the restricted Netdata listeners
did not produce a certificate. Authorized remote peers did. Probe other
Children and every advertised name at replacement. No key was retrieved.
[Direct Apache](../../Apache2/README.md#manual-wildcard-renewal) retains
the original client ACL boundary. No migration or reissue authorized.

## W-017 Apache key containment

December 25. An unprivileged read permission check on svmf succeeded at
0644. No key bytes were read in the investigation. Aaron approved only
the permission change. Verified the root-owned single-link file, changed
it to 0600 and verified unprivileged denial. Apache syntax passed before
and after. The boot and service invocation stayed unchanged. Both Munin
and ntpviz returned 200 with trusted TLS over IPv4 and IPv6. No reload.
Prior copying cannot be excluded. Reissue with a fresh key and plan
revocation. Apache owns the private apache-mode-20261225 receipt through
reissue and incident disposition.

The [offline transaction](../../Apache2/scripts/wildcard.py) passed
disposable CA tests for success, second-file failure, failed serving
checks with restoration and key reuse rejection. Live callbacks,
interruption recovery and reissued material remain outstanding.
