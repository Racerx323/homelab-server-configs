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
   transition with DNS and proxy checks throughout. No implicit failover,
   simultaneous work or automatic failback. Reapply the same checks to
   the preferred host's own baseline. Pause on any single failure.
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
