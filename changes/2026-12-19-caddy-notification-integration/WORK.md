# Caddy notification integration

## Current position

December 30, 17:24 CST. [W-069 accepted](RESULT.md#december-30-ntp-route-accepted). The NTP routes are live. The operation is consumed. The [W-018 .51 cutover](../../../homelab-ntp/changes/2026-12-09-source-upgrades/RESULT.md#december-30-https-cutover) passed its attended test. Keep .50 held.

### Prior checks

December 30, 17:12 CST. [W-069 inactive pairing complete](RESULT.md#december-30-second-pair-accepted). Both proxies have both NTP verifiers. Neither route nor sender is active for NTP.

### Earlier position

[Recurring activation](RESULT.md#paired-activation) passed. W-070 has both
machine identities staged. Qualify the sidecar and the mobile site before
publication. Nautobot owns its separate sender switch.

## Previous positions

December 25 evening. W-024 qualification resumed with approval. [W-072 queue hold](RESULT.md#w-024-continuation-and-queue-review) preserves four historical failures.

December 25 evening. W-024. [Reassessed renewal selected](RESULT.md#w-024-reviewed-renewal-definition). Hold pending disconnected matrix and activation authority.

December 25 evening. W-024. Correct phase checks and verify production inputs before release selection.

December 25 evening. W-024. Qualify fresh delivery and hold on failed activation. Preserve both live selections during preparation.

December 25 evening. [W-024 isolated rejection passed](RESULT.md#w-024-recovery-results). Fresh delivery and HA verification remain open.

December 25 evening. [W-070 mobile candidate](RESULT.md#w-070-mobile-registration) registered separately from W-069. The serving stream remains idle.

December 25 evening. W-024 isolation design accepted. Verify changed-key failure separately from inventory repair.

December 25 evening. [W-069 review](RESULT.md#w-069-deployment-review) verified the parent and both host deposits. No proxy selection.

December 25 evening. W-069 [custody confirmed](RESULT.md#w-069-protected-inputs). Both inactive stages remain open.

December 25. W-069 [offline registration passed](RESULT.md#w-069-ntp-replacement).
The serving stream remains inactive. [Custody review](RESULT.md#december-25-evening-w-069-review) found no installed NTP sender credentials.

December 25. [W-068 resolved](RESULT.md#december-25-ha-preflight). Both projects now use the same production checks.

December 24. [W-067 paired activation and archives verified](RESULT.md#w-067-fleet-activation).
Notification owns delivery and client cutover. All three Caddy stages are consumed.

December 24. W-066. [Inactive pairing accepted](RESULT.md#w-066-inactive-pairing). Archive verified. [Paired qualification passed](RESULT.md#w-066-edge-review). [Live edge accepted](RESULT.md#w-066-live-edge). [Archive and handoff verified](RESULT.md#w-066-archive-and-handoff). Never replay staging.

December 22. [W-065 inactive staging accepted](RESULT.md#w-065-inactive-pairing-accepted). [Terminal archive verified](RESULT.md#w-065-terminal-publication). [Both proxies accepted the route](RESULT.md#w-065-live-edge). [Route archive verified](RESULT.md#w-065-edge-archive-verification).

December 22. [Revision 3 deployed](RESULT.md#revision-3-live-results).
Both workers and svmf passed. Aaron confirmed all four tests. Approval spent.
[W-030 archived and verified](RESULT.md#w-030-terminal-publication).

December 22. [W-062 archived and fresh installation reconciled](RESULT.md#w-062-archive-and-replacement). Both proxies use private administration. [W-064 assessed](RESULT.md#w-064-validator-assessment). [W-063 corrected offline](RESULT.md#w-063-standby-finalization).

December 21. [W-015 accepted](RESULT.md#w-015-attended-edge-acceptance).
Both nodes and the VIP passed. The attempt is consumed. [Terminal archive verified](RESULT.md#w-015-archive-verification). [Rebuild inventory reconciled](RESULT.md#w-015-rebuild-inventory). Weekly cutover remains held.

## Next action

W-070. Revalidate the [mobile candidate](RESULT.md#december-29-browser-candidate) against the new eight-account parent before selection. Qualify the sidecar, both role credentials and dual-stack isolation before DNS. No live authority carries forward.

[W-065 closed](RESULT.md#w-065-stream-retirement). Notification W-022 returned delivery proof. Monitoring W-021 retains production qualification.

W-057 remains independent. Check [native isolation](#w-057-debian-validation)
when a compatible runtime is available.

## Standing limits and handoffs

The approved window is closed. No incident, publication, cutover, mutation, send,
reboot, retry or cleanup is authorized. Keep W-021 and the NTP retry held.
Use the [plan](PLAN.md) for incoming dependencies and [results](RESULT.md)
for returned evidence. Preserve IDs from the [origin](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md#service-handoffs).
Link proof back to each requesting owner for independent acceptance.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-015 | AC-001 | Resolved | [Edge accepted](RESULT.md#w-015-attended-edge-acceptance) and returned to [Notification](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md#tasks-and-findings). Archive and inventory verified. Follow [W-058](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#launch-and-reconciliation) before reuse. No replay. |
| W-024 | AC-002 | Resolved | [Deployment accepted](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-024-attended-deployment). [Renewal guide](../../../homelab-notification/apprise-api/docs/CONFIGURATION.md#replace-the-apprise-sidecar-certificate) updated. [Both served chains matched](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-published-archive-and-w-024-public-checks). [Scheduled checks passed](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-024-december-18-timer-results). [Both timers started automatically](RESULT.md#natural-expiry-warnings). B ran after reboot. [A triggered after reboot](RESULT.md#december-22-warning). [Both passed after renewal](RESULT.md#w-024-renewal-accepted). |
| W-030 | AC-003 | Resolved | [Deployment](RESULT.md#revision-3-live-results), [rebuild and exception](RESULT.md#december-22-follow-up) and [archive verification](RESULT.md#w-030-terminal-publication) complete. Notification W-034 retains listener control. |
| W-060 | AC-006 | Resolved | Caddy and msmtp. [Both independent Mailgun receipts confirmed](RESULT.md#revision-3-live-results). [Recovery qualified offline](RESULT.md#w-030-rebase-evidence). |
| W-059 | AC-005 | Resolved | Caddy verified [worker outcomes](RESULT.md#revision-3-live-results), [independent inspection](RESULT.md#december-22-follow-up) and offline uncertainty handling. No automatic paging claim. |
| W-061 | AC-007 | Resolved | [Dormant pair retired on B then A](RESULT.md#december-22-follow-up). Keep recovery files protected and excluded from rebuilds. See [cleanup handoff](../2026-12-10-caddy-cleanup/WORK.md#current-position). |
| W-062 | AC-003 | Resolved | Caddy, high. [Manual acceptance](RESULT.md#w-062-attended-acceptance), [terminal publication and replacement checks](RESULT.md#w-062-archive-and-replacement). Preserve exit 125. No replay. |
| W-063 | AC-003 | Resolved | Caddy, high. [Bounded standby verification and paired finish](RESULT.md#w-063-standby-finalization) qualified offline. Retain original 125. |
| W-064 | AC-003 | Resolved | Caddy, medium. [Validator-only exception](RESULT.md#w-064-validator-assessment). Both serving staples verified. Recheck isolated cache handling on the next receiver change. |
| W-068 | AC-008 | Resolved | [Guidance and drift checks passed](RESULT.md#december-25-ha-preflight). Caddy and Keepalived maintainers, P2. [Recurring parser exit 143](RESULT.md#w-068-recurring-keepalived-parser-check) can derail HA validation. Use the shared preflight for the next HA change. |
| W-073 | AC-008 | Resolved | Caddy P1. [Paired activation](RESULT.md#paired-activation) passed. Nautobot owns live delivery and recovery. |
| W-072 | AC-002 | Resolved | [Switch outage and four successful tests](RESULT.md#w-072-switch-maintenance-and-recovery). Aaron directed disposal without replay. |
| W-070 | AC-008 | In progress | Caddy P1. [Mobile route](RESULT.md#w-070-mobile-registration) for Notification W-045. Require both role credentials, routed denial, existing route continuity and peer checks before DNS. |
| W-069 | AC-008 | Resolved | [Both proxies and VIP passed](RESULT.md#december-30-ntp-route-accepted). NTP W-018 owns delivery. |
| W-067 | AC-003 | Resolved | [Fleet edge accepted](RESULT.md#w-067-fleet-activation). [Notification W-036 and W-037](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md) own client verification. |
| W-066 | AC-003 | Resolved | High. [Kuma verifier](RESULT.md#w-066-kuma-verifier) for [Notification W-035](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md#w-035-sender-separation). Both proxies accepted the release. W-035 confirmed authenticated delivery and resumed the timer. |
| W-065 | AC-003 | Resolved | High. [Separate supervision verifier](RESULT.md#w-065-supervision-verifier). Caddy owns protected staging and release for Monitoring W-021. Paired readback passed. Archive verified. [Edge accepted](RESULT.md#w-065-live-edge). [Archive verified](RESULT.md#w-065-edge-archive-verification). [Inventory reconciled and stream retired](RESULT.md#w-065-stream-retirement). |
| W-057 | AC-004 | Open | Caddy, medium. [Debian root isolation](#w-057-debian-validation) remains unverified in the local test runtime. Independent of W-015. |

### W-015 qualification

High priority, Caddy. [The paired checks passed](RESULT.md#w-015-december-21-rebase).
The Debian publisher regression now provisions the missing validator.
The queue regression checks the installed validator call and passed replay,
activation and ambiguity checks. It uses synthetic files and cannot prove
network isolation. The earlier failure and native limit remain recorded.

[Native root isolation passed on the publisher](RESULT.md#w-015-native-readiness). [W-057](#w-057-debian-validation) owns the separate local limitation. The application test uses
the staged publisher and leaves installed tools alone. Check the installed
validator and both service paths at admission. Stop on drift or failed
validation. Both [W-016 worktrees were retired](../2026-12-20-pihole-foundation/RESULT.md#w-016-retirement). The single approved attempt is consumed.

### W-057 Debian validation

December 25. The [certificate scenarios](../2026-12-19-caddy-workflow-modernization/RESULT.md#certificate-path-reassessment)
passed with an added container capability. That run does not meet W-057.
Keep both checks open under the original restrictions.

Caddy owns this [local regression failure](RESULT.md#w-015-december-21-rebase).
The current Podman runtime denies root network namespace creation. This
prevents full publisher and certificate repair qualification. W-030 uses the
[paired application suite](RESULT.md#w-030-paired-review) independently. Use a compatible
disposable Debian runtime with the existing restrictions. Run the protocol
publisher regression and the neutral certificate repair suite in their
respective supported states. Retain actual isolation, publication, recovery
and cleanup results. Close when both pass. Do not add capabilities, use
serving proxies as test hosts or block the [verified edge path](RESULT.md#w-015-native-readiness).

### W-015 archive staging

Caddy retired `.local-workspaces/w015-archive/homelab-server-configs`
for isolated terminal publication. The same task directory held
`homelab-dns/Unbound/{configs/pihole-local-zone.conf,docs/host-record-deployment.md}`,
`homelab-monitoring-observability/netdata/proposals/20-netdata.caddy`
and `homelab-monitoring-observability/uptime-kuma/{proposals/20-uptime-kuma.caddy,scripts/private-proxy-login.py,scripts/verify-proxy-login.cjs}`.
Verified the tag and receipts, compared all six copies and removed only this staging directory. The main index and staged Foundation edits were unchanged.

### W-059 qualification scope

The old curl substitute represents only success and timeout. Extend the
existing queue regression to distinguish connection refusal, HTTP status,
an interrupted response and local receipt failure. Check persistence,
duplicate suppression and restart on the real worker with no network.
Stop at local queue decisions. Provider delivery needs separate evidence.

### W-060 and W-030 offline qualification

The queue substitute cannot prove SMTP envelope selection, STARTTLS or
the sidecar access boundary. Exercise the typed failure and restart in
the existing regression. Use the installed local validation images with
no external network, disposable credentials and loopback receivers for
the two native protocols. Stop at local acceptance, rejection and recovery.
The images cannot prove deployed versions, access or provider delivery.

### W-030 replacement qualification

The Pi-hole regression cannot exercise denial probes or missing edge imports.
Extend the existing builder and paired recovery checks for the reviewed
Apprise delta. Stop at isolated acceptance and recovery or a native limit.
Keep the live specification inactive and both queues unchanged.

### W-030 paired staging

Caddy retired `.local-workspaces/w030-paired/homelab-server-configs`
and sibling `.local-workspaces/w030-paired/homelab-monitoring-observability`
(Kuma proposal and private login scripts) after checking both cases and
retained sources. No live operation was selected.

### Revision 2 admission

December 21, 2026, 18:12:27 CST. Aaron approved the [bound revision](RESULT.md#w-030-final-operational-decision)
and attended. The decision is spent. No edge runner invocation or live
change occurred. The selected checkout was retired after verification. Caddy retains the approval, readbacks and disposition
in private `w030-execution.YanDtKxN/attempt` through successor review.
The W-016 terminal checkout is the [verified archive](../2026-12-20-pihole-foundation/RESULT.md#w-016-accepted-archive-verification).

All 189 entries and the reviewed runner matched. Both proxies matched
the expected W-015 selection and manifest with stable boot identity,
active checks and no pending, inflight or dead-letter events at inspection.
Both SSH receipts show exit zero with empty stderr and complete readbacks.
The enclosing shells reported one, separately retained as an observation
here. No operation was retried.

**Stop at 18:13:10 CST.** On both hosts caddy-sync and nobody received
HTTP 200 for the HTTP servers configuration on loopback port 2019.
The probes discarded response bodies. A separate network-disabled
adaptation with a disposable value confirmed that the proposed header
becomes literal server configuration. No production secret disclosure
was observed or tested. No svmf contact, staging, sends, queue change,
activation or recovery. The current service remains on its accepted path.

W-062 established the [private admin endpoint](../../Caddy/configs/caddy/Caddyfile). Keep that listener in W-030 admission and recovery. Do not resume revision 2.

Aaron identified a preparation gap. The mail permission check established
neither the external mailbox reference nor the approved custody path
for new workload secrets. The reviewed file contracts describe destinations.
Caddy and Notification must establish the actual source references and
recipient mapping before requesting another window. Keep all values
private. Recheck access and drift at admission.

### W-030 execution staging

December 21. Caddy retired `.local-workspaces/w030-execution` after
[admission stopped](#revision-2-admission). The linked Server Configs
checkout held 50 changes against the base, including the selected graph.
The owner retained the local branch and verified reconstruction from the
base, patch, untracked files and mode record. Seven support files matched
their owners across Monitoring, DNS and Notification.

The [retirement record](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#ac-020-worktree-retirement)
identifies the private archive. For the 51 retired paths in the historical
execution manifest, compare the suffix below `w030-execution/` against
`w030-execution/bound/` there. The original paths are intentionally absent.
The sealed proposal stays historical. The approval remains spent.
Never launch that graph. The [December 22 custody review](RESULT.md#december-22-custody-review) records the later mailbox decision and remaining handoff work.

### W-030 tag publication staging

Caddy used `.local-workspaces/w030-tag/homelab-server-configs` for detached
commit hooks against the executed sources. Link validation used a verified
copy of `.local-workspaces/w030-tag/homelab-dns/Unbound/docs/host-record-deployment.md`.
Both paths were retired after remote readback. Editor settings matched the
original bytes.

### W-066 admission

The accepted supervision stage rejects an existing account and cannot
stage Kuma alongside it. Extend the existing transaction and outer test
to reject mismatched copies, shadow imports, wrong accounts and reuse,
then verify only the new account appears on each peer. Use the existing
coordinator with private synthetic credentials. This can establish local
handoff and preservation only. Stop at native target and approval checks.

The previous replacement checks bind the weekly-only parent. W-066 must
preserve supervision on restoration and require exactly one protected Kuma
import for the child. Extend the existing disposable import checks for
shadow, malformed and missing files. Stop at paired acceptance and recovery
in isolation. Native delivery remains a separate W-035 check.

## Portfolio

```json
{
  "schema": 1,
  "project": "caddy-notification-integration",
  "owner": "homelab-server-configs",
  "status": "in-progress",
  "last_reconciled": "2026-12-30",
  "next_action": "W-070",
  "blocked_by": [],
  "decisions": [],
  "reviews": []
}
```
