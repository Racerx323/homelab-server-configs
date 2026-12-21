# Pi-hole foundation reconciliation

## Current position

December 20, 2026 CST. [W-008 accepted on pihole00](RESULT.md#w-008-standby-acceptance).
The single-use deployment is consumed. The preferred host is unchanged.
Notification [deployed W-040 on standby](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-standby-deployment).
Native checks passed. Delivery review remains open.
[W-009 assessed direct HTTPS](RESULT.md#w-009-trusted-lan-assessment).
Aaron selected all trusted home LAN devices and confirmed no use of server discovery.

[W-010 and W-012 inspection](RESULT.md#w-010-and-w-012-paired-review)
confirmed working wildcard HTTPS and a startup protection gap.
[W-013 passed](RESULT.md#w-013-bookworm-trust-qualification) on isolated Bookworm.

[W-014 and W-015](RESULT.md#fleet-webmin-qualification) found six
installations across eight hosts. All six have offline HTTPS candidates.
The renewal wave includes both NTP nodes and the self-signed service.

## Next action

W-015. [Offline serial qualification passed](RESULT.md#w-015-serial-qualification).
Aaron selected the shared wildcard for all six hosts, home LAN only and
no discovery. At reissue bind the actual operation owner, issued leaf,
host safeguards and recovery scope before seeking live approval.
W-010 independently needs a manual renewal
review by January 4, 2027 or at reissue if earlier. W-011 depends
on W-040 standby acceptance and HA planning. Notification retains
the December 21 08:15 CST delivery review.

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
| W-005 | High, Foundation | Blocked | AC-003. After owner qualification and approval, accept standby then preferred. Require W-040 evidence, healthy redundancy, recovery checks and reproducible installation guidance. |
| W-006 | High, Foundation | Open | AC-001 and AC-002. Verify effective package trust, security update history and reboot controls. Preserve unrelated automation and return Caddy dependencies to its updater owner. |
| W-007 | Medium, Monitoring | Open | AC-001 and AC-002. Verify Munin master polling and explicit plugin assignment before replacing any reader. Keep Netdata expansion held. SMART delivery remains with W-040. |
| W-008 | High, Foundation | Resolved | AC-002 [standby accepted](RESULT.md#w-008-standby-acceptance). Retain recovery material until disposition. No replay. |
| W-009 | High, Webmin | Resolved | AC-002 [offline assessment](RESULT.md#w-009-trusted-lan-assessment) complete. W-012 owns the direct HTTPS profile, qualification and remaining native evidence. |
| W-010 | High, Webmin | In progress | [Ownership verified](RESULT.md#w-010-and-w-012-paired-review). Aaron owns provider coordination under W-025. Webmin owns serial installation and dual-stack proof with manual contingency before January 19 expiry. Check the reissue plan January 4 regardless of W-015. No automatic renewal assumed. |
| W-011 | High, Foundation | Blocked | AC-002. Preferred controller and verification require W-040 standby acceptance and reviewed HA continuity. Use preferred baseline and separate authority. No automatic transition. |
| W-012 | High, Webmin | In progress | AC-002 and AC-003. [Inspection](RESULT.md#w-010-and-w-012-paired-review) found no fixed-address or TLS startup gate. Use the qualified W-014 guard, confirm network boundaries and require serial native acceptance. No deployment authority. |
| W-013 | Medium, Webmin | Resolved | AC-002 [Bookworm trust qualification](RESULT.md#w-013-bookworm-trust-qualification) passed. W-012 retains ARM64 and production acceptance. |
| W-014 | High, Webmin and Foundation | In progress | AC-002 and AC-003. [Offline qualification](RESULT.md#fleet-webmin-qualification) returned to W-012. Verify effective guards, recovery and rebuild on each target during approved enrollment. |
| W-015 | High, Webmin | In progress | AC-002. [All six installations](RESULT.md#fleet-webmin-qualification) target the next renewal. Offline staging and guarded recovery passed. Bind live callbacks and return per-host acceptance to W-010 and W-025. No permanent HTTP exception. |

## Execution record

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
changes or sends. Aaron to review W-010 manually before expiry.
January 4 provides fifteen days of lead time. No reminder created
under the no-notifications instruction. If missed, review immediately.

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
  "last_reconciled": "2026-12-20",
  "next_action": "W-015",
  "blocked_by": ["W-011 requires standby W-040 acceptance and a reviewed HA plan"],
  "decisions": [],
  "reviews": [
    {
      "task": "W-010",
      "due": "2027-01-04",
      "kind": "review",
      "resume": "2027-01-04T09:00-06:00",
      "reminder": "manual",
      "owner": "Aaron",
      "step": "Review wildcard reissue readiness or check sooner on reissue. No console needed for planning.",
      "evidence": "Provider status and serial plan for all six Webmin installations. Review immediately if missed.",
      "deadline": "2027-01-19T17:59-06:00"
    }
  ]
}
```
