# Pi-hole foundation reconciliation

## Current position

December 29. [W-015 managed renewal](RESULT.md#december-29-managed-renewal) passed local checks on six profiles. Keep .51 read-only.

December 29 CST. [W-015 removal verified December 28](RESULT.md#december-28-follow-up). Keep .51 read-only pending the routed denial test.

[W-010 and W-017 retired the previous wildcard](RESULT.md#wildcard-retirement-complete).
The .51 Webmin read-only restriction remains independent.

## Earlier handoffs

December 25 evening. Promotion consumed. Reconcile presentation and storage by read-only comparison.

December 25 evening. All eleven served the replacement. Verify canonical handoff before Aaron retires the old certificate.

December 25 evening. [Eleven installations reconciled](RESULT.md#eleven-installation-reconciliation). Hold canonical promotion and revocation.

December 25 evening. [Nine of eleven installations migrated](RESULT.md#december-25-sidecar-and-edge-review). Hold Caddy renewal for fresh-only recovery.

December 25 evening. W-015. [All six Webmin installations passed](RESULT.md#december-25-first-webmin-wildcard-installations).
Review the .51 theme exposure before further administration.

December 25 evening. [Netdata recovered](RESULT.md#december-25-netdata-return). All four stream checks passed.

## Previous positions

December 25 evening. [Webmin migrated and signed-in checks passed](RESULT.md#december-25-webmin-production-return). Four installations remain.

December 25 evening. [Apache switched](RESULT.md#december-25-apache-activation).
The exposed key stays excluded. Both proxy releases, Netdata and the
Apprise sidecar still use the previous generation.

December 25 evening. W-017. [Exclude the exposed key from recovery](RESULT.md#december-25-exposed-key-disposition) across all consumers.

December 25 evening. [Webmin baselines and the Apache candidate matched](RESULT.md#december-25-migration-admission).
The three Webmin targets have reviewed inputs. No service changed.

December 25 evening. [Eight fallback identities verified](RESULT.md#december-25-service-recovery-review). Preserve NTP measurement during migration.

December 25 evening. [W-017 live readback and isolated denials passed](RESULT.md#w-017-svmf-operation-binding). No activation.

December 25 evening. [W-015 tightened recovery](RESULT.md#webmin-https-continuity). Keep production on the current leaf.

December 25 evening. W-010, W-015 and W-017.
[Recovery inputs and SVMF packages verified](RESULT.md#december-25-production-recovery).
Keep the existing leaf active. The old leaf needs a fresh status check
at use. [Apache interruption recovery passed in isolation](RESULT.md#w-017-interrupted-reload). No live restore.

W-017. Mocks could not show which leaf Apache serves after a graceful reload. [One disconnected pair of vhosts verified switch and rejection recovery](RESULT.md#december-25-native-callback-checks). Production ACL and service admission remain separate.

[Active TLS and package checks](RESULT.md#december-25-evening-qualification) passed. The staged certificate is still inactive.
[Existing TLS coverage](RESULT.md#fleet-tls-verification) verified.
[Fresh issuance staged](RESULT.md#renewal-baseline). Confirm overlap and bind service activation and recovery before switching any consumer.

December 25. Aaron chose manual renewal. [ACME is a watch item](RESULT.md#w-025-manual-renewal).

December 22. W-005 received the preferred scheduled review. [Cold startup passed](RESULT.md#december-22-cold-return). Natural mail attribution remains open.

December 21, 2026 CST. [W-008 accepted on pihole00](RESULT.md#w-008-standby-acceptance).
Both single-use boot operations are consumed.
Notification [deployed W-040 on standby](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-standby-deployment).
[Standby routing passed December 21](RESULT.md#w-011-standby-routing-return).
W-011 [confirmed the reboot dependency and steady-state headroom](RESULT.md#w-011-preferred-continuity-findings). Aaron selected [native return](RESULT.md#w-011-return-policy).
[Offline timing and boot restoration passed](RESULT.md#w-011-offline-timing-and-recovery).
[Live timing and off-host readback passed](RESULT.md#w-011-live-observer-baseline).
Aaron confirmed the console and a bootable Debian 13 microSD.
[Independent observation passed](RESULT.md#w-011-independent-observation).
[W-011 corrected preferred accounting](RESULT.md#w-011-attended-operation).
DNS stayed available in every sample. Shared HTTPS failed during return
and recovered. [Preferred guard verification passed](RESULT.md#w-011-preferred-guard-acceptance).
[W-040 preferred mail qualification passed](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-preferred-qualification). [Preferred deployed and controlled routes accepted](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-preferred-deployment).
[W-016 released](RESULT.md#w-016-attended-release) the five-second interval on both nodes.
[W-009 assessed direct HTTPS](RESULT.md#w-009-trusted-lan-assessment).
Aaron selected all trusted home LAN devices and confirmed no use of server discovery.

[W-010 and W-012 inspection](RESULT.md#w-010-and-w-012-paired-review)
confirmed working wildcard HTTPS and a startup protection gap.
[W-013 passed](RESULT.md#w-013-bookworm-trust-qualification) on isolated Bookworm.

[W-014 and W-015](RESULT.md#fleet-webmin-qualification) found six
installations across eight hosts. All six have offline HTTPS candidates.
The renewal wave includes both NTP nodes and the self-signed service.

The W-016 runner is consumed. Both [worktrees were retired](RESULT.md#w-016-retirement). [Archive verified](RESULT.md#w-016-accepted-archive-verification). The [Caddy W-015 rebase](../2026-12-19-caddy-notification-integration/RESULT.md#w-015-december-21-rebase)
integrated the five-second rebuild inputs locally. The [weekly edge](../2026-12-19-caddy-notification-integration/RESULT.md#w-015-attended-edge-acceptance) now supersedes the W-016 parent on both proxies. [Cold return verified](RESULT.md#december-22-cold-return).

## Mail frontend convergence

December 21. W-005 owns both locally managed sendmail frontends.
The [fleet target](../../msmtp/docs/PIHOLE.md#fleet-target) applies to
both hosts. Both sbin links resolve to msmtp. Only standby has the lib
link. Package upgrades and rebuilds could otherwise leave different paths.
APT simulation on each proposed msmtp-mta and libsecret-tools with no
removals or upgrades. The cache-only check could not fetch archives.
Before a separate package change, review the minimal install, maintainer
scripts, service starts, link ownership and restoration. Verify consumers
and delivery on standby first, then preferred. Keep W-040 independent
while the existing senders resolve correctly. Any lasting exception needs
a demonstrated dependency and a review trigger.

## Next action

W-015. Verify the managed controller with the attended owner at the next authorized renewal. [Removal confirmed](RESULT.md#december-28-follow-up). Maintain
read-only .51 administration. Webmin and Network need a routed external
IPv4 denial before access acceptance. [SVMF isolation verified](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#december-29-svmf-webmin-isolation).

W-011. [Failover accepted](RESULT.md#w-011-failover-acceptance).
W-005. [Package review](RESULT.md#december-25-evening-qualification) found daemon start hooks. Verify the no-listener controls and next attributable natural report after [cold return](RESULT.md#december-22-cold-return).
Caddy verified the accepted archive and retains responsibility for integration. Use manual renewal under the
[W-025 decision](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md).

## W-016 staging

Caddy [retired both linked checkouts and supporting files](RESULT.md#w-016-retirement).
The terminal archive remains available. The next login readiness observation
uses the accepted service and requires no separate checkout.

## Standing limits and handoffs

[Plan and approval boundary](PLAN.md). Only unresolved mail dependencies
block W-040. Independent issues stay here. Return effective sender and
guard evidence to [Notification W-040](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md).
Keep Caddy package control with [Modernization W-014](../2026-12-19-caddy-workflow-modernization/WORK.md).
No review date or reminder until an observation has a defined trigger.

## Tasks and findings

| ID | Priority and owner | State | Acceptance and next check |
| --- | --- | --- | --- |
| W-001 | High, Foundation | Resolved | AC-001 inspection [completed](RESULT.md#december-20-paired-verification). Remaining decisions assigned below. |
| W-002 | High, Foundation and Needrestart | Resolved | AC-002 [offline qualification](RESULT.md#w-002-offline-qualification) complete. W-008 proved standby enforcement. W-011 retains preferred verification. W-005 retains paired acceptance. |
| W-003 | High, Webmin | Resolved | AC-002 [assessment](RESULT.md#w-003-webmin-access-assessment) complete. W-009 assessed direct access. |
| W-004 | High, Foundation and watchdog | Open | AC-002. Review 15-second daemon ownership, load thresholds and recovery. Record host-specific adoption or qualify a correction before relying on reset coverage. |
| W-005 | High, Foundation | Blocked | AC-003. Both mail enrollments passed controlled checks. [December 22 review](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#december-22-scheduled-review) confirmed scheduled launches. Cold return passed. Await natural report attribution and reproducible installation guidance. [Converge both mail frontends](#mail-frontend-convergence) before closing fleet parity. |
| W-006 | High, Foundation | Open | AC-001 and AC-002. Verify effective package trust, security update history and reboot controls. Preserve unrelated automation and return Caddy dependencies to its updater owner. |
| W-007 | Medium, Monitoring | Open | AC-001 and AC-002. Verify Munin master polling and explicit plugin assignment before replacing any reader. Both proxies are enrolled. Follow the [Netdata pilot decision](../../../homelab-monitoring-observability/changes/2026-12-14-netdata/WORK.md#current-position) and review each further host individually. SMART delivery remains with W-040. |
| W-008 | High, Foundation | Resolved | AC-002 [standby accepted](RESULT.md#w-008-standby-acceptance). Retain recovery material until disposition. No replay. |
| W-009 | High, Webmin | Resolved | AC-002 [offline assessment](RESULT.md#w-009-trusted-lan-assessment) complete. W-012 owns the direct HTTPS profile, qualification and remaining native evidence. |
| W-010 | High, Webmin | Resolved | [Retirement completed](RESULT.md#wildcard-retirement-complete). [Ownership verified](RESULT.md#w-010-and-w-012-paired-review). [Manual renewal selected](RESULT.md#w-025-manual-renewal). Six Webmin installations verified. [Apprise accepted](RESULT.md#december-25-sidecar-and-edge-review). [Both Caddy checks and promotion passed](RESULT.md#canonical-promotion-verified). [Revocation confirmed](RESULT.md#retirement-review). No automatic renewal assumed. |
| W-011 | High, Foundation | Resolved | AC-002. [Accounting active, initial cold return failed](RESULT.md#w-011-attended-operation). [Guard passed](RESULT.md#w-011-preferred-guard-acceptance). [Failover accepted](RESULT.md#w-011-failover-acceptance). [Dual-stack cold return passed](RESULT.md#december-22-cold-return). Evidence returned to W-005. W-040 remains independent. |
| W-012 | High, Webmin | In progress | AC-002 and AC-003. [Inspection](RESULT.md#w-010-and-w-012-paired-review) found no fixed-address or TLS startup gate. Use the qualified W-014 guard, confirm network boundaries and require serial native acceptance. No deployment authority. |
| W-013 | Medium, Webmin | Resolved | AC-002 [Bookworm trust qualification](RESULT.md#w-013-bookworm-trust-qualification) passed. W-012 retains ARM64 and production acceptance. |
| W-014 | High, Webmin and Foundation | In progress | AC-002 and AC-003. [Offline qualification](RESULT.md#fleet-webmin-qualification) returned to W-012. Verify effective guards, recovery and rebuild on each target during approved enrollment. |
| W-015 | High, Webmin | In progress | AC-002. All six installations migrated. [Additional three](RESULT.md#december-25-first-webmin-wildcard-installations) passed. [Six isolated profiles](RESULT.md#fleet-webmin-qualification) passed guarded staging. [Three production sign-ins passed](RESULT.md#december-25-webmin-production-return). [Mapping removed](RESULT.md#december-28-follow-up). Verify routed denial. Notification W-029 owns the SVMF isolation recheck. No permanent HTTP exception. |
| W-016 | High, Caddy and Keepalived | Resolved | AC-002. [Startup exclusion reproduced and shorter interval qualified](RESULT.md#w-016-offline-interval-comparison). [Replacement and restoration passed offline](RESULT.md#w-016-replacement-qualification). [Consumed before activation](RESULT.md#w-016-release-attempt). [Release passed](RESULT.md#w-016-attended-release). [Dual-stack cold return passed](RESULT.md#december-22-cold-return). Evidence returned to W-005. |
| W-017 | High, Apache | Resolved | [Old credentials retired](RESULT.md#wildcard-retirement-complete). [Permission corrected and offline transaction tested](RESULT.md#w-017-apache-key-containment). AC-002. [Automate direct SVMF replacement](../../Apache2/README.md#automated-wildcard-replacement) for W-010. [Native reload and rejection passed](RESULT.md#december-25-native-callback-checks). [Both sites passed production activation](RESULT.md#december-25-apache-activation). Retain evidence through coordinated retirement. |

## Execution record

December 21. W-016. The authentication test starts with a ready backend.
It cannot show how long a refused startup check excludes a recovered
listener. Start the same local backend after Caddy and observe both
login paths and the independent listener check. Compare the accepted
route with a five-second active check against the observed return time.
Reject a candidate that misses that window or changes authentication
or failure isolation. Stop at the timing comparison. Native VRRP and
client continuity remain separate acceptance checks.

December 21. Aaron approved the attended W-011 operation. [Consumed with a continuity failure](RESULT.md#w-011-attended-operation). Recovery verified. No replay.

December 21. Aaron reports bootable Debian 13 microSD media. The
baseline waited on peer SSH between rounds. A slow peer could hide a
shared outage. Keep shared checks in a separate workstation process.
Overlap one local OpenSSH banner timeout with a full shared window.
Require continuous successful rounds across the timeout or hold the
observer. Stop there. No host SSH disruption or takeover rehearsal.

December 21. W-011 offline qualification. The paired snapshots lack
per-round timing and the generic boot tests lack preferred bytes.
Use disposable loopback DNS and TLS to check one-second scheduling,
a full 60-second observation and a missed response. Exercise the
maintained file helper against the retained preferred identity and
reject drift. Stop at local timing and file recovery. Any failure holds
the affected procedure. Target service, FAT and console proof stay open.

December 20. Approved read-only checks complete on both hosts. No operational change approved.

December 20. W-002 isolated runs complete. No host or production authority used.

December 20. W-008 read-only readiness and W-003 access checks complete. No authority to stage or reboot.

The retained W-008 package passed foundation provenance checks before
and after sealing and on extraction from the private archive. Use the
independent review identity in [the private record](RESULT.md#package-disposition).
The archive contains the pre-seal ledger snapshot. This status entry
does not modify the reviewed package or authorize execution.

December 20. W-008 attended standby operation [completed](RESULT.md#w-008-standby-acceptance).
No recovery boot consumed or outstanding authority to proceed.

December 20. W-012 offline only. Existing HTTP and proxy tests cannot
prove direct TLS or denied clients. Exercise the verified MiniServ
package on an isolated network with generated credentials. Stop at
listener, delivery of the login page, rejection and recovery evidence.
The isolated run passed after
[diagnosing the harness and native theme behavior](RESULT.md#w-012-offline-qualification).
No live change or installation approval.

W-013. W-012 used a leaf override and could not establish default trust
or Bookworm compatibility. Use the existing Bookworm lab and verified
package. Stop at actual TLS, denial and restoration results. No shared
trust store modification, external requests or production credentials.

December 20. Read-only checks completed on both hosts. No target
changes or sends. December 22. Aaron approved the January 4 W-010 check-in.
[Creation and occurrence verified](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#svmf-reboot-and-recovery).
Reissue superseded the January 4 check-in. W-028 verified its retirement.

### W-015 offline scope

Aaron approved the shared wildcard for all six direct endpoints, home
LAN only and no UDP discovery. No live authority. Webmin owns a high
priority evidence gap. The draft wave returned unmeasured login and peer
flags and restored during acceptance. Separate lab progression from live
acceptance. Stop extending the lab once serial staging, both source
decisions per family and guarded recovery are observed on each profile.

The [serial exercise](RESULT.md#w-015-serial-qualification) closed the
offline gap. Live callbacks and acceptance remain with Webmin.

## Portfolio

```json
{
  "schema": 1,
  "project": "pihole-foundation",
  "owner": "homelab-server-configs",
  "status": "in-progress",
  "last_reconciled": "2026-12-29",
  "next_action": "W-015",
  "blocked_by": [
    "W-005 awaits natural mail attribution and frontend convergence",
    "W-015 .51 stays read-only. Routed external IPv4 denial remains open"
  ],
  "decisions": [],
  "reviews": []
}
```
