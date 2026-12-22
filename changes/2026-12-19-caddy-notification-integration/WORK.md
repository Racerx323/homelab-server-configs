# Caddy notification integration

## Terminal archive

[W-065 edge accepted](RESULT.md#w-065-live-edge). Both proxies selected the
authenticated supervision route. Do not replay. Dispatcher, evaluator,
incident activation and live notification tests remain held.

## Previous pairing archive

[W-065 pairing passed](RESULT.md#w-065-inactive-pairing-accepted).
The consumed operation installed inactive supervision credentials only.
Do not replay. Activation, dispatch and incident qualification remain held.

## Previous W-030 archive

[W-030 revision 3 passed](RESULT.md#revision-3-live-results) on both
proxies and svmf. This snapshot preserves the consumed definition.
No further execution is authorized. Weekly cutover and listener
restrictions remain held. Follow the primary ledger for later work.

## Earlier record at the parent commit

## Current position

December 22. [W-062 operational package](RESULT.md#w-062-operational-package) prepared for review. [W-062 paired integration passed in isolation](RESULT.md#paired-integration-result). [VIP baseline](RESULT.md#paired-checkpoint-results) and [native recovery](RESULT.md#native-recovery-result) remain separate evidence. Production remains unchanged. W-024 post-boot warning verified. [Administrative isolation assessment](RESULT.md#administrative-access-qualification) owns the W-030 entry gate.

December 21. [W-015 accepted](RESULT.md#w-015-attended-edge-acceptance).
Both nodes and the VIP passed. The attempt is consumed. [Terminal archive verified](RESULT.md#w-015-archive-verification). [Rebuild inventory reconciled](RESULT.md#w-015-rebuild-inventory). Sender cutover remains held.

[W-030 selected direct HTTPS and email-only certificate alerts](RESULT.md#w-030-transport-selection).
[Offline engineering passed](RESULT.md#w-060-and-w-030-offline-engineering).
Both installed workers remain unchanged. Notification W-034 retains listener ownership.

[Readiness assessed](RESULT.md#w-030-coordinated-readiness).
[Review package verified](RESULT.md#coordinated-review-package).
[Paired replacement and recovery passed offline](RESULT.md#w-030-paired-review). Activation remains held.
Both certificate warnings were 30-day threshold events. Aaron approved revision 2. [Admission stopped before staging](#revision-2-admission).

## Next action

W-062. [Paired and interrupted recovery passed offline](RESULT.md#paired-integration-result). Qualify the selected platform entry point with continuous observation, controlled recovery and interrupted preparation before sealing a live operation. See the [review package](RESULT.md#w-062-operational-package).

W-030. Resolve W-062 and verify the protected source references with
Notification and W-060 before proposing a successor. No replay. The
approved attempt ended at admission. Keep publication, migration,
other sender cutovers and W-061 removal held.

W-024. Review A's next retained scheduled check during waking hours on December 22.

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
| W-024 | AC-002 | In progress | [Deployment accepted](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-024-attended-deployment). [Renewal guide](../../../homelab-notification/apprise-api/docs/CONFIGURATION.md#replace-the-apprise-sidecar-certificate) updated. [Both served chains matched](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-published-archive-and-w-024-public-checks). [Scheduled checks passed](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-024-december-18-timer-results). [Both timers started automatically](RESULT.md#natural-expiry-warnings). B ran after reboot. Check A after its midday reboot and verify successful results on both after renewal. |
| W-030 | AC-003 | Blocked | High. Caddy owns [transport selection](RESULT.md#w-030-transport-selection). Backend authentication passed offline. [Paired recovery verified offline](RESULT.md#w-030-paired-review). [Revision 2 stopped](#revision-2-admission). Require protected custody and W-062 before staging. Require W-060, W-059, legacy caller disposition and outage delivery before cutover. Return proof to [W-034](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md#tasks-and-findings). |
| W-060 | AC-006 | In progress | High. Caddy and msmtp own [certificate coverage](RESULT.md#w-060-certificate-coverage). The monitored TLS endpoint could suppress its own warning. Aaron accepted email alone. The isolated SMTP test passed. Mailgun permission check passed. Confirm the external mailbox reference privately before approval. Verify actual service submission and mailbox receipt under approval. Close on independent receipt from both nodes and verified recovery. |
| W-059 | AC-005 | In progress | High. Caddy owns [worker outcome handling](RESULT.md#w-059-worker-delivery-risk). Offline checks passed. Verify [handoff, recovery and actual delivery](RESULT.md#remaining-acceptance) before closure. No queue replay. |
| W-061 | AC-007 | Open | Caddy and Keepalived, medium. Restoring the old include can reactivate direct HTTP. [Recheck and retire the dormant pair](RESULT.md#legacy-retirement) or document a supported exception for Notification W-034. Removal held. |
| W-062 | AC-003 | Open | Caddy, high. Both local admin APIs expose the HTTP server configuration to unprivileged accounts. [Protect admin access](#revision-2-admission) and prove authorized reload and recovery before introducing a reusable credential. |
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

W-062 owns the [admin endpoint](../../Caddy/configs/caddy/Caddyfile).
Assess existing local access and reload callers. Verify denial to both
unprivileged identities, authorized administration, validation, reload,
recovery and equivalent fresh installation. Check current verifier
exposure separately without retrieving secrets. Do not change the
administrative interface under revision 2.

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
Keep W-062, custody and recipient checks open. Never launch that graph.

## Portfolio

```json
{
  "schema": 1,
  "project": "caddy-notification-integration",
  "owner": "homelab-server-configs",
  "status": "in-progress",
  "last_reconciled": "2026-12-22",
  "next_action": "W-062",
  "blocked_by": [
    "W-024 retained post-boot check on A and successful certificate checks after renewal"
  ],
  "decisions": [],
  "reviews": []
}
```
