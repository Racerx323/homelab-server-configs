# Pi-hole foundation reconciliation

## Objective and scope

Bring both existing Pi-hole foundations into compliance with the
[fleet requirements](../../foundation/README.md). Aaron identified both as
pre-standard deployments. Preserve working DNS, HA, proxy, management,
monitoring, scheduled maintenance and alert delivery. Do not reinstall
a functioning host to satisfy a fresh-install prerequisite.

## Baseline and unknowns

Use the [host comparison](RESULT.md) and inspect both systems before
choosing corrections. Inventory expresses intent. Pre-standard origin
does not prove every configuration differs. Include installed components
missing from inventory. Resolve conflicts with each application owner.

## Approach

1. Compare packages, sources, ownership, overrides, effective runtime,
   schedules, secrets metadata and recovery inputs on each host. Separate
   compliant settings, defects, justified exceptions and unverified facts.
2. Reuse owner configurations and acceptance checks. Prepare the smallest
   correction for each difference. Include replacement-host reproduction,
   package simulation where applicable, conflict checks, prior-state
   restoration and verification. Qualify changes offline before live use.
3. For authorized work verify both peers, console, actual roles, sync,
   direct and virtual DNS over both families and HTTPS before entry.
   Apply one reviewed change set to standby first. Verify service continuity,
   package state, management, monitoring, scheduled work and delivery as
   affected. Require accepted standby and restored redundancy before
   preparing the preferred host from its own baseline.

## Acceptance criteria

- AC-001. Both host inventories and effective controls reconciled to all
  selected and discovered foundation components. Every variance has
  owner evidence and an action or approved exception with review trigger.
- AC-002. Both hosts meet applicable service, maintenance, notification
  and recovery requirements. Retain evidence per component and per host.
  No silent exception for an unsupported or unobserved control.
- AC-003. Serial recovery qualified, both peers accepted, fresh install
  and operating guidance aligned. Record every incident separately.

## Failure handling and recovery strategy

Stop on unverified identity, role, capacity, drift, impaired redundancy,
unexpected package action or missing recovery. Preserve evidence. Use
only approved correction or restoration of matched changes on the
affected host. Verify the peer, DNS, VIPs, HTTPS, sync and affected
services again. Never replay uncertain operations or mail.

## Execution boundary

Aaron approved the December 20 read-only verification of both hosts
under W-001 and Notification W-040. No package refresh, configuration
change, test notification or service interruption. Inspection completed.
The following sequence is a proposal. Review and qualify each change
before asking for operational authority.

## Serial remediation and recovery proposal

1. **Qualify the guard before a boot change.** On disposable Debian 12
   with systemd 252 and a memory-enabled hierarchy, check the actual
   transient unit properties required by the [observer](../../foundation/scripts/observe-needrestart.py).
   If peak properties remain unavailable, qualify native cgroup peak
   and swap counters for the same invocation and lifetime, including
   cleanup and refusal when unsupported. Preserve all memory, swap,
   observer, time and overlap limits. If equivalent evidence is impossible,
   return the platform decision before changing a serving host.
   Qualify a 2712 list-only profile with vendor configuration preserved,
   kernel detection, APT interaction, success, failure and interrupted
   recovery. Never use the v8 selector on this pair.
2. **Prepare per-host recovery.** Start with pihole00. Verify console
   and offline boot-volume recovery, direct peer capacity, boot identity,
   healthy synchronization, no conflicting jobs or pending unreviewed
   kernel, firmware or package work. Check direct DNS on both hosts and
   both VIP families over TCP and UDP, proxy HTTPS, management access,
   stable standby and preferred ownership. Retain protected original
   files, metadata, absences, hashes and active boot selection. Bind
   each operation to fresh state. No cross-host restoration.
3. **Enable memory accounting only if required and authorized.**
   Follow [the boot procedure](../../foundation/docs/MEMORY-CONTROLLER.md).
   Verify firmware selection and the matching kernel at admission.
   Review the single command-line addition, preserve original bytes
   and verify readback before one approved reboot. Require a new boot
   ID, memory controllers at root and system.slice, working counters,
   stable watchdog, DNS, HA, sync, HTTPS and management recovery.
   On failure stop. Use the approved console or offline recovery path
   for only the matched command line and verify restored service.
   No automatic second reboot or watchdog change.
4. **Enroll mail after guard acceptance.** Apply the [W-040 sequence](../../msmtp/docs/PIHOLE.md#serial-change-and-recovery)
   under separate authority. Preserve the named SMART and Mailgun paths,
   package schedules and exact Webmin file metadata. No new packages
   proposed. Verify each route and actual receipt independently. Revert
   only matched changes in reverse order. Never replay ambiguous mail.
5. **Separate management changes.** Follow [W-009](RESULT.md#w-009-trusted-lan-assessment). W-012 must verify trusted LAN source selection
   and an independent recovery session before narrowing listeners or
   sources. Qualify fixed-address HTTPS, removal of unnecessary UDP
   discovery, denied-source behavior, console recovery and preservation
   of package checks. Restore only the host's prior Webmin configuration
   and listener policy on loss of management under approved recovery.
6. **Preferred host last.** Require accepted standby for the corresponding
   change, stable redundancy and a separately reviewed continuity plan.
   A preferred reboot requires verified capacity and an approved HA
   transition with DNS and proxy checks throughout. Use the [current W-011 criteria](#w-016-startup-readiness)
   only within an approved window. Never change both peers together.
   Reapply the same checks to
   the preferred host's own baseline. Pause to assess any failure.
   Hold final closure for both hosts and all remaining exceptions.

### W-002 qualification boundary

Aaron approved offline profile, guard and recovery qualification only.
[Results and remaining native gates](RESULT.md#w-002-offline-qualification)
govern the next preparation. The boot procedure requires a reviewed
single-host candidate and recovery inputs before operational approval.

### Approval reply

Approved. Prepare the pihole00 standby memory-controller correction
and recovery package. Permit pinned read-only inspection of both peers
for readiness and standby boot inputs. No writes to hosts, reboots,
service changes, package refreshes, notifications or deployment.

## W-008 standby operation proposal

[Consumed December 20 on pihole00](RESULT.md#w-008-standby-acceptance).
The original proposal below is historical. Do not replay it.

December 20. Aaron authorized preparation and read-only verification.
The private operation package covers j1-svpihole00 only. The preferred
host is a read-only reference. No stage, reboot or recovery is authorized
by this record. Use the [foundation boot procedure](../../foundation/docs/MEMORY-CONTROLLER.md)
with the Pi-hole checks below. Do not use an NTP host installer.

### Entry and service continuity

1. Require a single attended window with Aaron at the independent console,
   the ability to mount and repair this standby's NVMe boot partition and
   the verified original available off-host. Confirm independent outage
   visibility and responder availability. Defer if any are unavailable.
   Select a quiet period clear of package, firmware, Gravity Sync and
   backup work. Identify any automatic alerts and routine startup effects
   before admission. No test sends or suppression.
2. Check the independent private approval identity, inventory, SSH pins,
   manifest, seal and approved sources. Recheck both hostnames, boot IDs,
   actual kernel and firmware selection, partition identities, mount options,
   package and timer states, files and resource margins against the reviewed
   baseline. Capture new boot IDs at admission. Require continuity within
   each phase. Stop on unreviewed changes, processes, conflicting staging,
   unclear ownership, boot overrides, insufficient space or pending update.
3. Require healthy direct answers on both hosts and shared DNS, TCP and
   UDP, IPv4 and IPv6. Use the known proxy A and AAAA records. Verify
   [node health and shared login](../../Caddy/docs/QUICK_START.md) and
   Webmin TLS on both families. Check FTL, Unbound, Keepalived, Caddy,
   sync services, timers, journals and failed units. Require stable
   preferred ownership of four VIPs and standby ownership of none.
   Check independent resolution through the preferred host. Keep checking
   preferred and virtual paths during standby absence. Stop progression
   on any regression. Never manipulate ownership or restart the peer.

### Stage, verify and recover

1. Use the private review's exact helper invocations. Create a new root-only
   operation directory on the standby ext4 root. Compare transferred
   files to approved identities. Keep both original copies. Verify the
   original and candidate differ solely by one memory enable argument
   before the original line ending. Stage once through the bound helper.
   Sync filesystems and verify bytes, metadata, partition, unchanged
   firmware configuration, durable backup and stable peer before reboot.
   Never replay an interrupted stage.
2. On failed readback before reboot, reconcile boot, receipts and bytes.
   Restore only a matched owned candidate from the verified original.
   If already original, stop without another write. On third-party drift
   or uncertain state, hold for inspection. No reboot on failed staging.
3. Allow one planned standby reboot only. Bound reconnect to five minutes.
   Require the pinned host, a new boot ID, same partitions and reviewed
   kernel. Within ten minutes of reconnect verify the entire service
   baseline, listeners, time, storage, watchdog, scheduled work and sync,
   both families and original VIP distribution. Classify session-only
   changes separately. Check for failed units, unexpected restarts,
   throttling and journal errors. Verify actual web access with Aaron.
   A login page alone does not prove administrative access.
4. Check effective root and system.slice memory controls and kernel logs.
   Run the two bounded DynamicUser admission checks, then the diagnostic
   guard only after checking the actual list-only configuration, hooks,
   no pending work and the 2712 selector. Require native peaks, zero swap,
   correct kernel reporting, healthy cleanup and no service regression.
   Do not install the W-040 files or enable its producer. Missing guard
   evidence with healthy service holds enrollment for diagnosis.
5. If the standby fails to boot or the change demonstrably compromises
   service, preserve the healthy peer. Under explicit recovery approval
   restore the exact original once, either via the matched online helper
   or independent offline repair. Verify partition identity, current
   candidate and approved original before either route. Permit at most
   one separately covered recovery reboot, then repeat service and
   original-state checks. Preserve the failure even after recovery.
   No speculative reboot or rollback for a tooling failure. Escalate
   uncertain attribution or failed recovery to Aaron.
6. Preserve original and operation receipts through acceptance and
   retention review. Account for temporary directories, units and files.
   Remove only verified inactive operation-owned scratch. No automatic
   preferred-host progression. W-040 delivery and W-003 access changes
   require their own decisions.

### Authorization limits

A future decision may cover one admission through acceptance and the
conditional recovery above. Require operator readiness and a defined
window. No package installation, DNS or HA change, Webmin update,
watchdog adjustment, preferred reboot, live notification or publication.
Any change in target, input, availability or recovery scope needs review.

## Shared Webmin work

Webmin owns reusable safeguards and certificate delivery originating
from this pair. W-014 defines the common startup implementation and
returns its qualified checks to W-012. W-015 automates certificate
deployment after issuance and returns coverage to W-010. Keep each host's access
decision, credentials, change approval and acceptance separate.
Fleet coverage requires a reconciled installed-host inventory. These
extensions do not expand the Pi-hole deployment scope.

The next reissue is the target for every Webmin installation, including
HTTP and self-signed baselines. Inventory all nodes and qualify the
[shared procedure](../../Webmin/docs/OPERATIONS.md#fleet-certificate-replacement)
offline. Require safe startup, serial replacement, unchanged authentication
and update policy, dual-stack trust, refusal on drift and verified recovery.
Use the shared wildcard on all six direct endpoints. Apply the
[trusted LAN and discovery policy](../../Webmin/docs/WEBMIN_ARCHITECTURE.md#direct-fleet-https).
Keep the provider review and production authorization independent.

## W-011 preferred continuity review

**Consumed December 21.** [The correction passed and continuity failed](RESULT.md#w-011-attended-operation).
The following is the historical operation boundary. Do not replay it.
[W-016](RESULT.md#w-016-preferred-proxy-readiness) owns readiness before
another transition. [Separate guard verification passed](RESULT.md#w-011-preferred-guard-acceptance).
W-040 may qualify non-disruptive enrollment under the [mail procedure](../../msmtp/docs/PIHOLE.md).

On December 21 Aaron selected one attended native
takeover and automatic return for the [preferred memory correction](RESULT.md#w-011-preferred-continuity-findings).
This supersedes the earlier manual return restriction for this plan.
[Standby routing passed](RESULT.md#w-011-standby-routing-return).
No further service stop, staging, reboot, recovery or enrollment is authorized.

Use the existing [Keepalived handoff](../../Keepalived/docs/keepalived-dual-stack-runbook.md#phase-9-controlled-service-stop-failover)
with the [four-VIP acceptance criteria](../../Caddy/docs/ARCHITECTURE.md#coupled-failover).
The older runbook checks only the DNS pair. Include both proxy addresses.
Preserve startup enablement, priorities, tracking and preemption delay.
No temporary overrides, forced addresses or separate failover rehearsal.

| Phase | DNS .55 and ::55, proxy .56 and ::56 | Proposed action and required proof |
| --- | --- | --- |
| Admission | Preferred owns all four | Refresh paired baseline, sync, workload, certificates and direct access. Verify both services through the VIPs. |
| Takeover | Standby acquires all four | Stop only preferred Keepalived once. Confirm preferred has none. Require 60 seconds of healthy standby service under real demand before staging. |
| Correction | Standby retains all four | Stage and verify only the preferred memory argument. Recheck standby load and shared paths before one reboot. |
| Return | Preferred reclaims all four | Enabled Keepalived starts at boot. Observe native preemption without a manual start. Confirm standby has none and require 60 seconds of stable service. |

1. Refresh the [verified live baseline](RESULT.md#w-011-live-observer-baseline)
   at admission. Run the [qualified observer](../../foundation/scripts/observe-pihole-ha.py)
   as a separate workstation process throughout. Check its live output
   even while SSH is unavailable. Record all streams in private storage.
   Codex observes from outside the pair using fixed addresses and pinned
   identity. Dispatch the eight shared DNS and two trusted proxy login
   checks in parallel on absolute one-second ticks. Propose 750 ms per
   client with no retry. Require every expected answer and HTTP 200.
   Record dispatch, completion and owner changes. Stop on a missed tick,
   an unfinished round at the next tick or a failed shared check.
   Require at least 60 elapsed seconds and 61 complete successful rounds
   per stable window after confirming ownership. Never average away loss.
   Check direct paths, standby load and management separately without
   delaying shared probes. Correlate both journals after reconnect.
   Preemption can precede SSH. The delay sets no outage allowance.
2. Aaron confirmed console access and a bootable Debian 13 microSD.
   Verify the card is suitable for this Pi 5, local login is available
   and the [verified original](RESULT.md#preferred-recovery-access) is
   reachable independently of preferred DNS and SSH at admission.
   Keep the card out during the planned reboot.
   Aaron attends through recovery. Foundation must revalidate the original,
   partition identities and exact candidate before any write.
   Recheck the tested helper and inputs. Repeat affected rehearsal on
   drift. Never substitute the offline reconstruction for a backup.
   Stop progression on loss of observation, service regression, drift,
   partial or duplicate ownership. Preserve the serving peer. If aborted
   before reboot, reconcile boot bytes first. Include one conditional
   preferred Keepalived start in the approval only for a known healthy
   preferred host with verified original bytes and unambiguous ownership.
   Observe the same native return. Otherwise escalate to Aaron. Never
   force a return or repeat a transition to obtain missing evidence.
3. Propose one preferred reboot with five minutes to reconnect and ten
   more to verify services. Require the expected new boot, kernel,
   storage, watchdog, sync, management access and native guard checks.
   On failed staging do not reboot. Restore only an identified candidate
   from its verified original within explicit recovery authority.
   On boot failure use the console first. If no shell is available,
   use rescue media only under explicit recovery authority. Identify the
   NVMe FAT partition by its retained identity, verify the owned candidate,
   restore only the original command line and verify readback. Remove the
   card before an authorized normal boot. Hold on mismatch. No automatic
   retry, second reboot or peer repair. Escalate uncertain state to Aaron.
4. Return guard and continuity evidence to W-005 and Notification W-040.
   Keep preferred mail installation separate until authorized and verified.

### W-011 attended operation boundary

One proposed 45-minute attended window. Start only after explicit
approval and fresh checks, during waking hours with Aaron at the console.
Codex monitors the shared service from outside the pair and checks both
nodes separately. Allow normal HA alerts. No suppression, mail enrollment,
producer runs, package changes, watchdog changes or standby edits.

- Require verified archive and source identities, synchronized clocks,
  healthy peer and replica comparisons, unchanged roles, boot selection,
  sufficient space and no maintenance conflict. Only the documented
  certificate warning may persist with current trusted endpoints.
- Begin observation before the stop. Require a full healthy baseline.
  Check both owners every five seconds while reachable and immediately
  at handoffs. Allow at most 15 seconds to confirm exclusive standby
  ownership. This gives no grace for a failed shared probe. Require
  stable service before staging. Recheck through native return and
  recovery. Start no reboot after minute 15.
- Stop on the first failed check. Keep observing and protect the serving
  peer. Distinguish expected preferred absence from shared service loss.
  Block advancement on partial, split, duplicate or unknown ownership.
  If a transition fails, use only the approved return or recovery branch.
  Preserve failures even if service returns. Escalate unresolved loss to
  Aaron immediately. No unattended wait or automatic retry.
- After reboot verify both native resource admissions and one guarded
  non-producing scan. Record boot and service acceptance separately.
  Missing guard evidence with healthy service holds enrollment without
  another reboot. Retain protected originals and receipts. Remove only
  verified inactive temporary inputs after reconciliation.

## W-016 startup readiness

Caddy owns the [proposed Pi-hole route](../../Caddy/proposals/10-pihole-admin.caddy).
Only the active health interval changes. Preserve the listener-only
Keepalived check and the notification-only backend monitor. A longer
preemption delay would also slow normal returns without proving recovery.
Making lighttpd a VRRP prerequisite could move DNS on an isolated web fault.

1. Compare the accepted route and the proposal with the same refused
   startup and delayed local listener. Require working dual-stack login
   before the observed 21-second return, separate listener health, active
   exclusion and recovery, failed-password retry and no POST replay.
2. [Both peers now use five seconds](RESULT.md#w-016-attended-release).
   Preserve the accepted release and the [W-015 hold](../2026-12-19-caddy-notification-integration/WORK.md).
   Rebase held definitions on this release before requalification.
3. [Keepalived failover is accepted](RESULT.md#w-011-failover-acceptance).
   Require exclusive ownership of all four VIPs and stable service after
   convergence. Record client failures separately. Aaron retired the
   requirement for zero interruption during transfer. A failed probe
   still warrants checking service and ownership before advancing.

### W-011 cold return after W-016

The attended attempt ended before reboot. Its approval is consumed.
Do not repeat takeover solely to obtain a perfect probe record.

W-016 still owns the cold-start question. At the next separately approved
preferred reboot, compare the time Caddy can serve the real login page
over both families with the time preferred reclaims the VIPs. Use existing
service logs and client observations. Check for recurring HTTP 503s after
return. Preserve any failures and report missing evidence. A warm restart
cannot settle this question.

Hold on uncertain or split ownership, ongoing service loss or an unsafe
peer. Confirm recovery before advancing. Follow the approved operation’s
safety limits and recovery branches. No new transition is authorized.
