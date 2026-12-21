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
