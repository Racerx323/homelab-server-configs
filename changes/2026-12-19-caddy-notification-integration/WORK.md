# Caddy notification integration

## Current position

2026-12-19 CST. W-015 is registered and unexecuted. Publication and sender cutover remain
held by Aaron. W-024 awaits normal reboots. W-030 can proceed offline.

## Next action

W-030. Caddy to trace its current alert dependency offline and identify
how alerts survive proxy failure before choosing transport.

## Standing limits and handoffs

Offline only. No incident, publication, cutover, host operation, send,
reboot, retry or cleanup is authorized. Keep W-021 and the NTP retry held.
Use the [plan](PLAN.md) for incoming dependencies and [results](RESULT.md)
for returned evidence. Preserve IDs from the [origin](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md#service-handoffs).
Link proof back to each requesting owner for independent acceptance.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-015 | AC-001 | Blocked | Aaron must release the publication hold. Include [both proxies and backend health](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-attended-edge-scope-review) before upload. Obtain separate execution approval. Return edge results without a send or client switch. |
| W-024 | AC-002 | In progress | [Deployment accepted](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-024-attended-deployment). [Renewal guide](../../../homelab-notification/apprise-api/docs/CONFIGURATION.md#replace-the-apprise-sidecar-certificate) updated. [Both served chains matched](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-published-archive-and-w-024-public-checks). [Scheduled checks passed](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-024-december-18-timer-results). Caddy to verify automatic timer activation and successful scheduled certificate checks after each proxy’s next approved reboot. Close with evidence from both proxies. |
| W-030 | AC-003 | Open | Caddy owner to migrate its own HTTP alerts independently. Verify client support, authenticated delivery and recovery without introducing a dependency on a failed proxy for its own alerts. Close on acceptance or an explicit exception. |

## Portfolio

```json
{
  "schema": 1,
  "project": "caddy-notification-integration",
  "owner": "homelab-server-configs",
  "status": "in-progress",
  "last_reconciled": "2026-12-19",
  "next_action": "W-030",
  "blocked_by": [
    "W-015 publication hold",
    "W-024 next approved reboot of each proxy"
  ],
  "decisions": [
    "W-015 Aaron owns release of the edge hold"
  ],
  "reviews": []
}
```
