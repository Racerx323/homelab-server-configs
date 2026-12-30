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

## [W-002 offline qualification](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-002-offline-qualification)

December 20. The 2712 list-only profile and guarded observer passed
offline. Both hosts needed the memory controller. W-008 reviewed the
selected firmware command line, recovery copy and peer capacity.
The readiness snapshot expired. See [standby acceptance](#w-008-standby-acceptance)
and the [preferred return](#preferred-return-history). Retain the
private W-008 record pihole-w008.NFIvhjjs through disposition.

### [Evidence and limits](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#evidence-and-limits)

### [Native handoff](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#native-handoff)

## [W-008 readiness review](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-008-readiness-review)

### [Package disposition](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#package-disposition)

## [W-003 Webmin access assessment](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-003-webmin-access-assessment)

The original inspection found shared certificate identity and broader
access. Aaron chose direct LAN HTTPS for these hosts. The six authenticated
installations and remaining access checks supersede the old inventory.
Keep the [theme exposure](#december-25-sidecar-and-edge-review) open.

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

## [W-009 direct Webmin access](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-009-direct-webmin-access)

Aaron selected direct HTTPS on 10000 from Default LAN IPv4 and IPv6
with discovery disabled. The first offline tests exercised both profiles
and recovery. The paired read-only review covered 34 endpoint checks at
entry and exit. Keep [Webmin operations](../../Webmin/docs/OPERATIONS.md#direct-https-profile-and-recovery)
and [fleet renewal](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md)
as current authorities. Later trust, production and login results follow.

## [W-009 trusted LAN assessment](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-009-trusted-lan-assessment)

### [W-012 qualification and acceptance](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-012-qualification-and-acceptance)

## [W-012 offline qualification](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-012-offline-qualification)

### [Isolated results](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#isolated-results)

### [Before deployment](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#before-deployment)

### [Validation record](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#validation-record)

## [W-010 and W-012 paired review](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-010-and-w-012-paired-review)

### [W-010 certificate handoff](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-010-certificate-handoff)

### [W-012 readiness](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-012-readiness)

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

## Preferred return history

W-011 and W-016 closed after standby takeover and preferred return.
The [cold return](#december-22-cold-return) preserves the failed probes,
the tolerated interruption and final ownership. Earlier attempts and
their approvals remain consumed. The links below preserve the full
published evidence for each stage. W-005 still owns mail attribution.

## [W-011 standby delivery decision](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-standby-delivery-decision)

## [W-011 controlled report return](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-controlled-report-return)

## [W-011 standby access hold](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-standby-access-hold)

## [W-011 standby routing return](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-standby-routing-return)

## [W-011 preferred continuity findings](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-preferred-continuity-findings)

### [Preferred boot and HA behavior](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#preferred-boot-and-ha-behavior)

### [Capacity and continuity](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#capacity-and-continuity)

## [W-011 return policy](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-return-policy)

## [W-011 offline timing and recovery](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-offline-timing-and-recovery)

### [Timing](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#timing)

### [Recovery](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#recovery)

## [W-011 live observer baseline](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-live-observer-baseline)

### [Preferred recovery access](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#preferred-recovery-access)

## [W-011 independent observation](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-independent-observation)

### [W-011 package disposition](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-package-disposition)

## [W-011 attended operation](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-attended-operation)

## [W-016 preferred proxy readiness](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-preferred-proxy-readiness)

## [W-016 offline interval comparison](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-offline-interval-comparison)

## [W-011 preferred guard acceptance](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-preferred-guard-acceptance)

## [W-016 independent registration](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-independent-registration)

## [W-016 replacement qualification](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-replacement-qualification)

### [Reassessment and evidence](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#reassessment-and-evidence)

## [W-016 release attempt](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-release-attempt)

## [W-016 certificate lifetime](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-certificate-lifetime)

## [W-016 one-day qualification](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-one-day-qualification)

### [Failed release closeout](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#failed-release-closeout)

## [W-016 attended release](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-attended-release)

### [W-016 accepted archive verification](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-accepted-archive-verification)

### [W-011 cold return preparation](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-cold-return-preparation)

### [W-016 local worktree ownership](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-local-worktree-ownership)

## [W-011 December 21 takeover and recovery](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-december-21-takeover-and-recovery)

## [W-011 failover acceptance](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-failover-acceptance)

## [W-016 retirement](https://github.com/Racerx323/homelab-server-configs/blob/5edf312ed6150295d11bf82ca78505dc5207999d/changes/2026-12-20-pihole-foundation/RESULT.md#w-016-retirement)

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

## Fleet TLS verification

December 25. Trusted TLS matched the current wildcard for both Apache
sites, five names per Caddy node, six VIP names and three existing
Webmin listeners over IPv4 and IPv6. Both proxies matched the Apprise
backend and Netdata dashboard. All four Children matched the Parent
stream. These are current certificate checks only. The disposable CA
test verifies new material against all names and rejects key reuse.
Keep service activation, authenticated application checks, stream
reconnection, overlap, revocation and both W-024 timers open.
Three new Webmin installations remain separate from existing renewal.

W-017. The Apache transaction now requires an explicit old-leaf recovery
decision before staging, publication and rollback. The isolated cases
verified successful activation, partial recovery, rejected probes,
key reuse, revoked fallback and intervening drift. Recovery preserves
original files. Verify live issuer status and service probes before use.

## Renewal baseline

December 25. W-010 verified the staged generation against the downloaded
public leaf, active public key and full inventory. Both proxy nodes and
svmf verified the new public chain against local trust. No key transfer.
The existing leaf matched all 42 public-facing LAN probes across Apache,
Webmin, both nodes and VIP. Both proxies also verified the same previous
leaf across the sidecar and two Parent ports. The six backend reads
agreed on fingerprint and January 19 expiry. Both scheduled expiry
services returned 41 for the current 30-day warning. Neither qualifies
the new generation. Return both post-activation checks to W-024.

W-017 verified syntax, Apache file modes and active services. Webmin
uses the legacy miniserv filenames on all three current hosts. Apache
and Webmin isolated recovery tests passed. Verify actual service
callbacks and recovery paths before a production switch. Keep the
three onboarding hosts separate. Retain private renewqual-fORxWbls
baseline and trust results through the W-010 handoff.

W-010 high priority. Both proxies have secondary keys under
/etc/ssl/local.theama.co readable by www-data. Aaron identified the former Pi-hole
Lighttpd HTTPS installation. Both Lighttpd services remain enabled
on 127.0.0.1 port 8080. Only the disabled external.conf references
these files. The active include selects conf-enabled. The [rebuild
record](../../Caddy/docs/REPRODUCIBILITY.md) excludes that disabled
configuration. Both historical public leaves match current Caddy
exactly. Private key contents were not inspected. Exclude these
copies from renewal. Keep the Pi-hole backend running. Check legacy
rollback needs before authorized restriction or retirement, then
verify denied access, the local backend and the HTTPS route.
Follow [cutover and retirement](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md#cutover-and-retirement).

## December 25 evening qualification

W-005. Verified standby then preferred over pinned SSH. Both root-owned
sbin links point directly to the package-verified msmtp binary. Only
standby has the lib link. Neither path has a package owner or diversion.
Neither host listened on TCP 25 or 8025. With recommendations disabled,
both simulations add only msmtp-mta 1.8.23-1 ARM64, with no removal
or upgrade. The default simulation also included libsecret-tools.

The archive matched the standby APT index. Both relative sendmail links
ship alongside msmtpd. Configuration may create a system account. Init
registration defaults to disabled but maintainer scripts invoke service
start and honor prior enablement. The unit defaults to loopback port 25
and reads an optional override. Before installation inspect that override,
the account, masks, service policy and listener baseline. Prevent daemon
activation through the package transaction. Verify disabled state, no
listener, both link chains, default account, sudo, Munin and a delivery
receipt before advancing. For recovery preserve existing account ownership
and exact links including preferred absence. Review removal effects before
restoration. Do not purge a pre-existing account. No host package change.

W-010 and W-017. All 42 direct and VIP TLS checks and six private backend
checks matched the active Apache public certificate expiring January 19.
Both proxy service sets were active. The Apache transaction and seven
Webmin controller tests passed. The existing Apache test mocks graceful
reload and the Webmin wave uses lab callbacks. Neither proves production
activation. Check the real parser, graceful reload and both served names
with disposable material before considering a production operation.
Keep the existing eight installations separate from three new endpoints.

## December 25 native callback checks

W-017. [Isolated Apache](../../Apache2/tests/native_wildcard.py) passed
with the two repository vhosts, Apache configtest and graceful reload.
Both IP families served the expected trusted leaf at each SNI. Rejection
after the first switch restored the original pair. A subsequent switch
passed with unchanged parent identity. The default ServerName warning
did not affect the explicit mappings. Live vhost selection matched both
names. The pinned container lacked the Python cryptography module so
the workstation transaction operated on disposable files mounted
read-only by Apache. This does not prove unattended recovery, application
content or production ACLs. Qualify those in the host adapter.

W-015. [Webmin wave](../../Webmin/tests/qualify-webmin-wave.py) passed
all six networkless profiles with the pinned package. Startup, both
address families, denied sources, protected files and restoration to
a guarded stop passed. A stopped legacy service is not restored HTTPS.
Require the live owner to bind the admitted boot, operator access,
protected backup, guard and permitted recovery per host. Confirm the
first three active wildcard services have a recovery path before any
switch. Keep Caddy, backend and Webmin activation serial. Aaron requested
deployment after qualification. No complete candidate or live switch.

## Webmin admission correction

W-010 and W-015. All three active wildcard hosts use the legacy MiniServ
files. Pinned SSH found neither helper, the fleet policy nor the startup
guard at their intended paths. Each service was active with zero reported
restarts. The isolated wave had supplied those inputs directly.

The live J1-SVMF name and inventory use uppercase. The Ansible selectors
previously compared it to a lowercase allowlist. Normalize only profile
selection and the helper policy name. Keep the observed identity in
browser evidence. The real Ansible expressions accepted J1-SVMF with
its own profile and rejected the other host. Fifteen configuration tests,
browser acceptance, startup contracts and canonical YAML checks passed.
Fresh configure, inspection, staging and acceptance use the same spelling.
Each of the four enrolled Netdata Children also verified the active stream leaf and hostname.
The [installed-host procedure](../../Webmin/docs/OPERATIONS.md#fleet-certificate-replacement)
requires a guarded stop, protected backup and independent access.
No permission to leave production Webmin stopped was inferred.

## December 25 production recovery

W-010, W-015 and W-017. All eight installations on SVMF and both
Pi-hole hosts matched the same public leaf and local private key.
All three Webmin chains validated. Both Webmin address families on each
host, Caddy node names and both Apache names served that trusted identity.
The existing protected canonical set validated against the served identity
for 15 names. The staged set passed internal trust and key separation checks.
Rebind the reviewed issuance identity before use. The signed Sectigo OCSP
response reported good and lists its next update at December 31, 18:12 CST.
Recheck at deployment and recovery. This establishes no future overlap
or assurance that the previously exposed key remained private.

Apache syntax, vhost selection and denial of key access to www-data
passed. The ntpviz site matched source byte for byte. Munin differed
in raw bytes but matched after excluding comments, blank lines and
outer whitespace. Both address families returned Munin HTML, stylesheet
and a FastCGI graph plus PNG plots for both NTP hosts. Denied client
paths still need independent checks.

The first connection used the wrong SSH account and failed before any
action. The inventory account worked. The system interpreter lacked
cryptography. Aaron authorized installing the module. APT simulation
and installation added only python3-cryptography 38.0.4-3+deb12u1 and
python3-cffi-backend 1.15.1-5+b1. No upgrades or removals. The installed
interpreter parsed the live leaf and exported its public key. Apache,
Webmin and Netdata remained active with unchanged invocations.
Fresh build updated in [SVMF inventory](../../inventory/prod/hosts/svmf.yaml)
and [Apache installation](../../Apache2/README.md#svmf-renewal-prerequisites).
The package step belongs to Apache renewal. No foundation-wide change.

The protected canonical set can supply the old material. Per-service
metadata and recovery still require local preservation at cutover.
Apache exception recovery does not run after abrupt worker death.
Webmin still needs its first guarded migration on three legacy hosts.
Require independent access and restoration of the previous HTTPS service.
Verify Apprise through both proxies, Netdata Child reconnection and Caddy
standby recovery before advancing each stage. No switch or restore occurred.
Server owners retain private renewal-review-8VqFnF6g through renewal
review for SSH checks, package admission, status and custody verification.

## W-017 interrupted reload

The exception handler cannot run after worker death. The existing
[transaction](../../Apache2/scripts/wildcard.py) now binds its protected
backup to the exclusive lock. A separate recovery caller verifies both
generations, old-leaf eligibility and the restored service. Failed
restoration retains the lock. The initial temporary filename type
failed the partial-write test. Passing a path restored that coverage.

December 25. The file transaction suite passed partial replacement,
drift, key reuse, rollback rejection and success. The disconnected
[native check](../../Apache2/tests/native_wildcard.py) killed the worker
after graceful reload, verified the replacement was served, refused
an ineligible rollback and recovered the old certificate on both sites
over IPv4 and IPv6. The subsequent switch passed. Retain interruption-final
with the production recovery review. The test used disposable keys and
an explicit caller. Production orchestration and acceptance remain open.

## Webmin HTTPS continuity

W-015. The three current wildcard hosts must serve the previous leaf on
both families at admission and after recovery. A guarded stop remains a
containment state. Eight controller tests passed after supplying the
missing prior identity in the success case. Missing evidence, a stopped
service and mixed generations all held progression. Native migration
and authenticated legacy recovery remain open on all three hosts.

W-017. Existing TLS tests could pass even if denied clients received
content. Exercise the two actual site policies from disconnected IPv4
and IPv6 sources with allowed controls. Limit this proof to Apache ACLs.

## W-017 SVMF operation binding

[Host callbacks](../../Apache2/scripts/svmf_renew.py) bind the operation
to the current hostname, boot, Apache invocation and enabled site bytes.
Switch and interrupted recovery share the service and application checks.
The first truncated site listing ended with SIGPIPE. Full native parsing
and all fourteen trusted requests then passed read-only on SVMF with the
existing leaf and unchanged admission. Ten Apache tests passed.

In disconnected Apache, permitted sources received 200 and denied sources
403 for Munin CSS and both ntpviz roots on both families before the switch,
after interrupted recovery and after replacement. No live denied client
was available. Keep the authorized target operation separate. It still
needs independent candidate and baseline identities, fresh fallback status,
the protected backup path and external verification. Retain the private
fleet-advance-sEIFpdCv checks through W-017 acceptance.

Hold serial release. All three legacy Webmin services need guarded migration
with verified return to HTTPS. Netdata needs all four streams after switch
and restore. Apprise needs direct and proxied recovery. Both Caddy nodes
need accepted release and fallback identities, peer and VIP checks and
post-renewal expiry evidence. Avoid interrupting W-008B incident delivery.

All six disconnected Webmin profiles passed again on the pinned package.
The tested first-migration fallback leaves the guard active and service
stopped. Do not count that result as restored production HTTPS.

Caddy [verified twenty isolated recovery scenarios](../2026-12-19-caddy-workflow-modernization/RESULT.md#certificate-runner-reassessment).
The tested inventory repair does not switch the fleet to the staged leaf.

## December 25 legacy service recovery

The existing lab ended with blocked startup after first migration.
That cannot establish that an existing HTTPS user can reconnect. Extend
only the three existing wildcard profiles to reselect their prior local
key and leaf under the maintained guard. Require dual-stack trust,
allowed and denied sources and preserved user and package files.
Retain guarded stop for the other three. Stop at native lab proof.

## December 25 service recovery review

Aaron accepts service interruptions during certificate migration provided
the active NTP measurement continues. Apache and Webmin are independent
of the trial. Keep time service, Jetson, supervision and the incident path
available. Avoid sidecar or Caddy interruptions while that route is needed.

W-017. The private apache-review.json in fleet-advance-sEIFpdCv binds
the two downloaded public leaves to the staged generation and current
file hashes to the installed generation. Both downloads matched. One
Munin line differed without changing active directives. Both sites passed
trusted application checks. From the standby host, Munin CSS and both
ntpviz roots returned 200 from an authorized ULA and 403 from a global
IPv6 source. IPv4 denial remains isolated evidence. The local key and
canonical encoding have different file hashes. Both match the same leaf.
Keep the installed bytes and refresh status at transition. Ten Apache
tests and eight Webmin controller tests passed.

W-015. All three isolated legacy profiles rejected an unrelated identity
and restored the prior HTTPS leaf under guard. Both families passed
permitted and denied access checks. User and package settings were stable.
The three additional enrollments stayed guarded and stopped on fallback.
The live hosts use the tested paths and modes. Signed-in recovery and
the real first migration remain untested.

W-010. All eight live key pairs matched the current leaf. Both selected
Caddy releases passed their file manifests and matched each other. The
initial unprivileged selector read ended before probing. The read-only
privileged selector check passed. A broad receipt glob included the
controller log. Rechecking the three named receipts succeeded without
repeating host actions. Both proxies verified Apprise status 200 from
their own addresses and Netdata dashboard TLS. All four Children verified
stream TLS. Netdata rotation and return passed locally, as did seventeen
sidecar checks. Neither proves live service recovery or stream reconnect.
Retain private receipts under Foundation until renewal and recovery review.

## December 25 migration admission

W-015. The browser receipt test covered a Pi-hole alias and NTP only.
The verifier treated uppercase SVMF as HTTP and truncated its lowercase
alias. Compare the six maintained HTTPS profiles including the observed
J1-SVMF hostname. Reject an incorrect alias and a different host. This
check cannot prove a signed-in browser session.

W-010 and W-015. Read-only checks on pihole00, pihole0 and SVMF
verified the previous trusted leaf on IPv4 and IPv6, MiniServ file
permissions, session configuration, Perl dependencies and address binds.
In-memory rendering for both generations returned the original settings
on recovery. Service invocations and configurations stayed unchanged.
The renewal controller now compares each reviewed configuration digest
before staging. Capture the boot ID at live admission. Verify continuity
through staging, signed-in acceptance and any recovery. A mismatch stops
progression. No production stop, authenticated login or restore occurred.

W-017. The shared staged material callback verified the current identity,
distinct replacement key, trust and fleet names. All three decoded Apache
files matched the reviewed candidate. The retained signed response reported
the old leaf good at December 24 18:12 CST. Its next update is December 31
18:12 CST. Recheck at use. Status cannot resolve prior key exposure.
The Apache owner needs Aaron's decision on fallback use before relying
on that key for recovery. Keep the NTP trial and its alert path intact.

Foundation retains the private fleet-advance-sEIFpdCv review records
through migration and recovery review. The Webmin record binds profiles,
configuration digests, source files and the Apache review. It contains
no boot pin or execution approval. One browser receipt test, eight
controller tests and ten Apache tests passed, including refusal before
staging on configuration drift.

The network-disabled Webmin wave passed all six profiles. Both Pi-hole
profiles and SVMF restored prior HTTPS over both address families.
The three first-install profiles verified guarded recovery. All six
temporary containers retired. The eight-file dependency check identified
the tests above. Markdown, whitespace, scoped secret scan and portfolio
checks passed. These results cover preparation only.

## December 25 exposed key disposition

W-017. Treat the previous shared key as potentially copied. Do not
reactivate it on any consumer. The successful unprivileged permission
check establishes exposure. A good certificate status cannot establish
exclusive custody. Keep backups protected for evidence. Coordinate
replacement and revocation across all consumers. Preserve the active
W-008B trial and incident path. The controller reported 358 reports,
PPS reach 377 and no alarms or hold at the start of review.

Existing Apache tests only exercise return to the previous pair.
Use the existing disposable switch to prove a known partial write can
finish with the reviewed new files and that rejection never restores
the exposed generation. Stop at native dual-stack service evidence.
Production identity, external access and application checks remain
separate.

## December 25 Apache activation

Aaron authorized one SVMF Apache activation with new-key-only recovery.
The isolated native test completed a partial switch and verified both sites.
Rejection preserved the replacement and blocked further changes in the
unit test. Read-only admission and the checked production manifest passed.
The single activation installed all three reviewed files, retained the
protected backup, verified its content and performed one graceful reload.
Both families passed Munin and ntpviz content checks including plots.
Nine independent requests from the standby peer matched before and after
including global IPv6 denial. IPv4 denial remains isolated evidence.
W-008B reports advanced from 369 to 370 with PPS selected and no alarm.
No rollback, revocation or incident send. Keep Foundation's private
fleet-advance-sEIFpdCv activation receipts through retirement review.
Seven installations still served the old generation after this switch.

Aaron authorized Webmin serially with a guarded stop on unsafe failure.
The existing lab covers the profile, guard and publication. Verify actual
host backup and continuity, signed-in browser and peer access before
advancing. No recovery to the previous shared key.

The standby backup, guard, install, start, protected settings, exact
listeners and trusted client paths passed. The workstation global
IPv6 connection timed out before TLS. That cannot establish application
denial. A global IPv6 connection from pihole0 verified the replacement
identity and HTTP 403. Use the opposite Pi-hole peer for this read-only
check on subsequent runs. No change to installation or recovery.
W-008B advanced from 379 to 381 without alarms. Do not replay standby.

## December 25 Webmin production return

W-010 and W-015. Aaron attended the three authorized migrations.
Standby, preferred and SVMF each passed the reviewed baseline, protected
backup, stopped-service guard installation, generation publication and
startup. No replays. Both assigned TCP listeners served the new leaf,
with no UDP discovery or service restart. User, package update and
Webmin settings files matched. Aaron confirmed a fresh sign-in, correct
dashboard and normal refresh on each canonical URL. All three receipts
passed the independent checker and native service continuity checks.
The original credentials stayed retired. No live rollback or forced
failure occurred. Recovery to an exposed key remains prohibited.

The peer check verified HTTP 403 from outside the allowed IPv6 prefix
on all three. IPv4 loopback sources received 403 on all three and both
Apache sites. SVMF's local Podman bridge source instead received 200.
Server sockets showed host masquerading to the allowed LAN address.
This local address translation is not evidence of a routed external
client. W-015 remains open for actual external IPv4 denial and review
of trusted workloads behind NAT before expanding access. Do not alter
the Notification bridge during W-008B. Webmin owns the boundary check.

Both HA peers, DNS services, SSH, SVMF services and both .75 supervision
timers passed readback. Both proxies received trusted Apprise status 200
from their expected IPv4 sources. No incident or delivery test was sent.
Retain private fleet-advance-sEIFpdCv receipts and protected backups
under Foundation through retirement review. Four of eight installations
now serve the new leaf. Remaining owners must exclude the old key from
recovery before activation. Keep the canonical secret set stable until
all four and their rebuild paths reconcile.

At handoff W-008B capture had advanced from 358 to 399 reports.
PPS remained selected with reach 377 and no alarms or hold. Aaron
resumes December 28 at 17:30 CST or immediately on incident. No change
to the original supervision, expiry or reminder.

Nineteen focused tests, native Apache replacement, Ansible syntax,
YAML, Markdown, whitespace, scoped secret and portfolio checks passed.
The dependency helper covered eleven of twelve paths. The omitted
stage-renewal play passed syntax and ran on the three named hosts.

## December 25 Netdata return

[Monitoring W-015](../../../homelab-monitoring-observability/changes/2026-12-14-netdata/RESULT.md#december-25-parent-rotation)
verified the fresh key from both proxies and four Children. The first
two-minute check failed. All streams returned automatically within 172
seconds. No old key reuse or Child changes. Keep all backups protected
and defer revocation through the remaining three consumer transitions.

## December 25 first Webmin wildcard installations

Aaron added the three remaining Webmin endpoints to the active
migration and approved first installations in order on j2-svntp,
j2-svntp1 and j2-svpi4mf. The first two use HTTP with separate unit
permits. Pi 4 uses its own combined PEM and discovery. Preserve the
NTP override, time service, resource controls, session authentication
and Pi 4 monitoring. No downgrade. Existing isolated profiles cover
guarded stop. Reuse that evidence. Check the installed permit and
drop-in differences at admission and verify browser access after each
start. The fleet now has eleven intended installations.

Two Pi 4 previews held before backup on a nonempty job queue.
Both NTP previews passed. No target changed. The first two observations
did not retain the job name, so the cause remains unknown. Five
immediate native samples and the same preview with job reporting found
an empty queue. Keep the admission check at staging. Stop if it recurs.
The startup guards, package checks, TLS helper and isolated profile
results remain applicable. Check each live permit and co-resident service
at return, then verify both address families and authenticated access.

Both NTP hosts installed the new key with protected backups, guard,
existing permit and resource settings. Both fixed addresses passed
trusted transport. Global IPv6 peer and host-local loopback IPv4
sources received 403. Aaron confirmed fresh sign-ins, named dashboards
and refreshes. External IPv4 denial remains unverified.

On .51 the browser check detected changes to the main Webmin config.
A set comparison missed a removed duplicate. A complete comparison
proved exactly one identical md5pass duplicate was removed and the
two generated OS fields matched Webmin and Debian versions. All other
lines, user and update files matched. Native checks verified unchanged
Webmin invocation and the subsequently restored time invocation.
The retained failure and the reconciled receipt are distinct.

During diagnostics a theme WebSocket token appeared in tool output.
Aaron signed out. One mapping and listener persisted. Do not assume
invalidation. Webmin owner to retire the affected theme session under
separate authority and check the mapping without printing values.
Keep .51 read-only. The [W-008B incident](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md#w-008b-early-recovery)
paused progression. Aaron approved continuing Pi 4 after verified
recovery. Keep the private webmin-first and w3 receipts in
fleet-advance-sEIFpdCv through acceptance and security review.

After verified NTP recovery, Pi 4 passed admission, protected backup,
guarded activation, unchanged Netdata invocation and connected stream.
Aaron verified dashboard identity and refresh. Local IPv4 and peer IPv6
sources outside policy received 403. The six Webmin installations passed
a final dual-stack identity and transport check. Eight of eleven fleet
installations now use the new certificate. Only the Apprise sidecar and
two Caddy releases remain. Keep both previous operation manifests and
all original failure receipts. Do not replay.

Aaron clarified that closing a window can leave a login active.
The NDBM reader could not open the database. The installed SDBM reader
found one logged-out account record and no unmarked sessions. The
loopback theme listener persisted. This does not prove token invalidation.
Do not sign in again solely to check. Webmin administration on .51
remains read-only.

## December 25 sidecar and edge review

W-010 and W-015. The authenticated Apprise unit, configuration and guard
matched sources. Both proxies trusted the new issuance before activation.
The approved sidecar validation and directory exchange passed. Both
proxies returned 200 with verified chain, expiring July 5, 2027. API and
Mailrise invocations were unchanged. [Notification evidence](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#sidecar-renewal)
covers the backend. Nine of eleven installations have migrated.

Both edge releases still use the January 19, 2027 leaf. The accepted
reconciler restores the previous selection on reload failure. The inventory
repair publisher retains the old pair and its outer runner can restore it.
Neither path qualifies for this rotation. Aaron chose failed-node isolation
and verified peer service. Caddy must verify the shared DNS and web VIP
group, suppress both rollback paths during rotation and prove new-key-only
recovery before standby B, then preferred A. Require a fresh expiry service
result and bounded journal on each. Keep canonical promotion, revocation
and removal pending all eleven checks. Preserve edge-parent-review.

W-015. The .51 theme mapping and 127.0.0.1 listener persisted after logout.
Installed miniserv-lib.pl checks user restrictions, token and origin.
Its one-use cleanup targets ws-link paths. The ordinary stats.cgi route
does not qualify. No token replay or administrative change. Keep .51
read-only. Webmin must show removal or replacement of the affected
mapping and listener before disposition. Retain theme-source2 and
theme-source3 under Webmin until closure.

## Eleven installation reconciliation

All 48 frontend TLS probes matched the expected generation. Six Webmin
installations and both sites on one Apache installation served the new
leaf. Both Caddy nodes and shared VIPs served the old one. Both proxies
verified fresh Netdata and Apprise backends. All four Netdata Children
passed stream and trust checks after correcting the local import path
before contact. Both active expiry timers use the installed backend
check. It returned healthy on each proxy. This cannot satisfy either
post-renewal W-024 result.

Retain fleet-advance-sEIFpdCv fleetaccept1, fleetbackends1 and
streams-late1 through W-010. [Caddy recovery](../2026-12-19-caddy-notification-integration/RESULT.md#w-024-recovery-results)
blocks canonical promotion. After all eleven pass, verify protected
canonical readback and coordinate issuer revocation with Aaron. Review
old copies including Lighttpd and Downloads separately before retirement.

## Canonical handoff scope

Aaron authorized one three-value promotion with readback and retained staging. Aaron owns SSLs.com revocation separately. Source checks verify both generations but cannot prove how the installed CLI handles multiline JSON from an anonymous file. Use synthetic values on loopback only to check one request and exact field preservation. Stop there and require live readback for acceptance.

## Promotion readback reassessment

The synthetic request carried one file field. Decoded JSON matched the three multiline test values. Production accepted one upload. No repeat is authorized. Exact CLI equality failed by one trailing byte on each value. Protected readback confirmed all six names, both key matches, fleet trust and matching leaf and issuer hashes. The first JSON inspection lacked the raw field. Both checks assumed output formats. Use explicit raw JSON for these six names only and compare stored bytes against the approved inputs and CLI rendering. Hold retirement for unexplained differences. No successor write.

## Canonical promotion verified

[W-024 passed](../2026-12-19-caddy-notification-integration/RESULT.md#w-024-renewal-accepted). Both Caddy nodes, six Webmin installations, one Apache serving two sites, Apprise and the Netdata Parent now serve the reviewed replacement. Both proxies verified the backend and dashboard. Four stream checks passed. New expiry is July 5, 2027 at 23:59:59 UTC.

Aaron authorized one canonical Doppler upload. The CLI adds one LF to each plain rendering. All three stored values exactly matched the approved upload, including that LF relative to raw NEXT. Comparing two plain renderings introduced another LF. Explicit raw JSON comparison and the corrected read-only verifier confirmed exact bytes, key match, chain and fleet names. NEXT remains present. No retry or deletion. Keep the original controller and receipts in private fleet-advance-sEIFpdCv through retirement review. Use Webmin/scripts/promote_fleet.py verify with the protected review for readback.

Aaron will revoke only the prior leaf with SSLs.com and confirm disposition. Preserve old release copies, loopback Lighttpd files and protected backups pending separate removal review. Neither old key nor historical selector may be used for recovery. The .51 Webmin hold remains independent.

## Retirement review

December 25. Aaron confirmed SSLs.com revocation of the January 19 leaf. This is operator evidence. [Caddy archived the replacement](../2026-12-19-caddy-notification-integration/RESULT.md#archive-and-production-baseline). Never restore the revoked generation.

The six Webmin backups and the Apache, Netdata and Apprise backup directories were root-owned mode 0700. Caddy retained 26 standby and 32 preferred release key paths under root and caddy-tls, including the active paths. Prior checks identified 24 and 30 January certificates respectively. The preferred outbound tree contained another 15 key paths owned by caddy-sync. Counts describe paths, not unique keys. Both legacy TLS directories retain root:www-data mode 0640 key files. Lighttpd listens on loopback 8080. Reconcile other references and release retention before removing whole generations. Never remove individual files from immutable releases.

Canonical readback verified the three staged NEXT inputs. Keep canonical values. The earlier unencrypted archive was absent from the inspected Windows and Linux Downloads directories. Its disposition remains unverified. W-010 retains the January 4 review for Aaron to confirm download disposition and authorize exact removals after retention checks. No credential or backup deletion. Private fleet-advance-sEIFpdCv holds metadata through retirement.

## Wildcard retirement complete

December 25. Aaron confirmed workstation file deletion and approved removal of historical certificate copies and temporary NEXT credentials. Three canonical values matched the reviewed upload before and after deleting only the corresponding NEXT names in prd_caddy. The remaining name set matched. No claim about provider version history, snapshots or secure media erasure.

Verified the previous leaf and matching key against the reviewed generation before retiring 31 standalone files. SVMF held 13 across Apache, Netdata, Apprise and the two legacy Webmin sets. Both proxies held nine each across disabled Lighttpd and the two legacy Webmin sets. The managed Webmin files remain active. No restore using the legacy paths. The three later Webmin hosts required no change. Aaron's .51 read-only limit remains.

[Caddy retired 70 inactive trees](../2026-12-19-caddy-notification-integration/RESULT.md#retired-wildcard-material). All 48 frontend TLS checks passed after each host. Webmin guards, Apache syntax, both proxy backend checks and Lighttpd syntax passed. The Parent rejected a self-probe to the Child listener. Both authorized Child proxies verified the stream certificate and four established connections remained. No restart or failover required.

[W-028](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-028-wildcard-check-in) retired the January 4 definition after exact receipt comparison. W-010 and W-017 are resolved. Foundation retains the private fleet-advance-sEIFpdCv retirement receipts through the next renewal review.

Workspace verification recognized nine of twelve paths with no parse or import errors. Direct deployment and inventory checks covered the remaining manifests. Shell checks, offline Webmin renewal, Markdown validation and the portfolio audit passed. The inactive baseline was subsequently published in 7b9bf93. [Final validation passed](../../../homelab-docs/changes/2026-12-19-engineering-portfolio/RESULT.md#december-26-pause-handoff).

## December 28 follow-up

The retained theme-recheck1 showed one mapping and port 555 on
IPv4 loopback. Pinned inspection of j2-svntp1 now found zero
websockets_ entries and only port 2947 on IPv4 loopback. Webmin was
active since December 26. This satisfies the removal check without
replaying the token, opening a session or attributing removal to logout.

SVMF has masquerade rules and three workloads on notify-network
(Apprise, Mailrise and the sidecar). The earlier bridge 200 demonstrates
that source translation can confer LAN trust. Do not expand access.
The workstation source 10.1.3.141 is inside the allowed /22. Webmin
needs a genuinely routed external IPv4 client, a 403 and server-side
proof of the untranslated source. Network and Webmin must confirm the
workload trust boundary or require isolation before acceptance.

[Rebuild review](../../Webmin/docs/OPERATIONS.md#fleet-certificate-replacement).
configure.yaml enforces the named HTTPS profile. fleet-https.yaml
stages the editor, policy, TLS helper and systemd drop-in while stopped.
The guard checks the managed generation before startup and both sockets
afterward. Eight controller tests passed. The controller still separates
three-host staged renewal from six-host canonical installation. No
six-host staged renewal or fresh host was exercised. Verify the next
renewal scope and recovery on a disposable replacement before reuse.

## December 29 managed renewal

W-015. The first migration requires legacy files and rejects installed
guards. It cannot exercise routine renewal. Use the existing six profiles
and disposable CA to check staged input order, stop on drift and restore
a valid managed generation after removing legacy certificate files from
the lab. Stop at local service and controller evidence. Browser acceptance,
live recovery and network trust remain separate.

Nine controller and first-installation tests passed, including rejection
of the old subset. Six fresh networkless Podman labs used the pinned
Webmin package. Each served the managed leaf without legacy TLS files,
rejected unrelated configuration drift and restored the previous managed
generation with protected settings intact. Recovery used disposable
trusted material. Never restore the retired fleet key. The six-host
controller tests use simulated owner callbacks. The service checks
exercise the real helper and MiniServ separately. No complete live
wave, production systemd or browser acceptance follows.

### Webmin source comparison

Pinned SSH reads found the same IPv4 /22 and IPv6 ULA /64 on all six.
SVMF alone showed a host bridge and two nftables masquerade rules.
The other five showed neither in the host namespace. This count does
not exclude user-space forwarding or upstream translation. The
[bridge observation](#december-25-webmin-production-return) returned HTTP
200 from a translated request. It did not establish an authenticated
session or prove that every workload can reach every endpoint. Keep
the routed IPv4 denial and workload decision separate.

### First installation regression

The separate six-host networkless systemd exercise passed. The original
three TLS hosts recovered their disposable prior identity. The other
three returned to a guarded stop with no listener. Neither case permits
reuse of the retired production key. Webmin retains the two qualification
logs in private edge-review-llkyyxzs until the next renewal review.

## December 29 foundation readback

W-005 and W-006. The initial SSH account failed. The inventory account
and pinned keys confirmed both hosts. An initial package query stopped
on absent unattended-upgrades. The complete readback confirmed Webmin
jobs at 03:57 preferred and 07:51 standby, with completed APT upgrades
at those times December 26 and 28. Both caches showed zero pending
security candidates and zero untrusted upgrade candidates. Insecure and
downgrade-to-insecure repository settings were off. Neither host showed a
reboot marker. Neither effective APT configuration listed an automatic
reboot directive. Neither root crontab contained a direct reboot or
shutdown command. This does not prove cache freshness, historical security
coverage or exclude indirect reboot paths. Check effective installer policy
before changing automation.

Both hosts run msmtp 1.8.23-1 with the sbin link. Only standby has the lib
link. No listening TCP socket on 25, 465 or 587. Preserve both working
frontends pending a package installation with verified start prevention,
link recovery and natural report attribution. No mail submitted.

W-015. Use the [routed check](../../Webmin/docs/OPERATIONS.md#verify-routed-denial).
The known proxy, Parent and monitoring sources are inside the trusted
prefix. No authorized routed external client was identified among them.
Neither a LAN request nor local isolation qualifies. Keep .51 read-only.

## December 29 routed check and mail readiness

W-015. Network confirmed Default, VLAN 200 and VLAN 400 on the controller.
Aaron’s phone on VLAN 200 used different DNS and could not resolve the
Webmin name. No terminal was available for a scoped address override.
The .51 logs showed no request from that phone. The trusted LAN control
returned HTTPS 200 with normal certificate validation. One new LAN log
entry recorded 401. Neither observation establishes external denial.

Keep .51 read-only. Network needs an existing routed client that can
preserve the canonical TLS name, for example a laptop on VLAN 200 with
a per-request address override. Correlate HTTP 403 and the original
client IPv4 on the host. If upstream policy blocks connection, record
that separately. Never change gateway rules or DNS to force this result.

W-005 and W-006. Both hosts had no msmtpd unit, override, init script,
local daemon account, policy-rc.d or listener on 25 or 8025. The minimal
simulation installed and configured only ARM64 msmtp-mta 1.8.23-1 on
each. No reboot-named timer or direct reboot reference appeared in the
Webmin module settings or update.pl. Indirect package actions remain
unproven. Preserve the [package controls](#december-25-evening-qualification).
Absent start prevention makes an unattended installation unsafe.
Qualify start denial and reversal before a separate standby-first change.
Keep natural delivery attribution open. No host writes or sends.

## December 29 gateway review

W-015. Aaron reports that VLAN 200 uses external DNS and only VLAN 1
uses Pi-hole/Unbound. The phone could not resolve the private name.
The independent read-only UniFi review covered 101 policies. For the
Internal zone pair the ordered exceptions allow Default to IoT and
established or related return traffic, then reject IoT to Default for
both IP families and all protocols before system allow. No schedule or
TCP 10000 translation was present. Both NAT rules concern UDP time.
This resolves the VLAN 200 policy question for .51. No packet arrival,
Webmin 403 or universal isolation across other networks is claimed.
Retire the laptop test. Keep the independent .51 administration hold.

## December 29 mail guard

W-005. In an isolated Bookworm container the first guard missed
parenthesized actions and the inert init stub returned 44. Strip the
optional parentheses before matching start or restart for msmtpd and
msmtpd.service only. With that correction invoke-rc.d --disclose-deny
returned 101 for both actions and deb-systemd-invoke reported both
denied. The policy allowed stop and an unrelated start. No package
was installed. At installation recheck the package hooks and absence
of an existing policy, scope the temporary guard to this transaction,
remove only our unchanged guard on every exit and verify frontend links,
unit state and absence of SMTP listeners before proceeding to the peer.
Bounded journal checks since December 25 found cron activity without
attributable msmtp or needrestart delivery. Keep natural receipt open.

## December 29 Webmin release

Aaron released the .51 Webmin administration hold after mapping removal
and the [gateway review](#december-29-gateway-review). Normal trusted-LAN
HTTPS administration resumes under the usual change controls. The release
changes no host settings or network policy. Renewal remains separate.

## December 29 mail installation review

W-005. Both hosts ran DNS, Unbound, Caddy and Keepalived with no SMTP
listeners, existing service policy or override. Only standby has the lib
link. Both minimal simulations still add only msmtp-mta 1.8.23-1 arm64.
The bounded journal query since December 25 found no msmtp, msmtpd or
needrestart events. Installation remains pending. Use the
[guard](#december-29-mail-guard) standby first. Stop on package drift,
unexpected service activation or degraded peer health.

## December 29 maintained frontend guard

W-005. The [package procedure](../../msmtp/docs/PIHOLE.md#frontend-package-convergence)
now uses a repository-owned guard. In disconnected Bookworm the exact
template denied msmtpd start and restart in invoke-rc.d and
deb-systemd-invoke, while allowing stop and an unrelated service.
Package installation and attributable natural delivery remain open.

## December 29 mail frontend acceptance

W-005. Aaron approved guarded installation on both nodes, standby first.
The [frontend helper](../../msmtp/scripts/pihole_frontend.py) verified
the reviewed ARM64 package and installed only msmtp-mta 1.8.23-1.
Standby passed before preferred began. No service restart or VIP change
was observed. All 884 sampled DNS and HTTPS requests passed during the
two installations. Each node retained its boot identity.

Both Debian helpers logged start denial on each host. Independent checks
found no guard residue, msmtpd disabled and inactive, no TCP 25 or 8025
listener and both package-owned links resolving to /usr/bin/msmtp.
The client, aliases and configuration matched their approved inputs,
including the named Mailgun account. Sudo uses the sbin frontend.
Root and Munin default and explicit Apprise checks selected Mailrise
on 8025 in pretend mode. No external credentials or test delivery were
needed. Natural delivery remains open with W-040. Foundation retains
private pihole-frontend-20261229 admission, link metadata, installation,
sampling and verification receipts through attribution and archive review.

## December 29 natural mail attribution

W-005. [Notification W-040](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#december-29-natural-package-reports)
matched two real Webmin reports per host to APT history, Mailrise route
acceptance and host-specific Discord messages. This completes the outstanding
enrollment attribution. The [frontend installation](#december-29-mail-frontend-acceptance)
was later. Check the next report-producing event as a post-change check.
A quiet scan or a controlled test cannot substitute for that observation.
