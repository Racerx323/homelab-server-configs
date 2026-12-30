# Apache2 move ledger

## Current position

2026-12-29 review. Apache relocation accepted locally. The maintained component paths and checks supersede the old layout. No deployment was part of the move. See the [plan](PLAN.md) and [result](RESULT.md).

## Execution history

The [plan](PLAN.md) defines the acceptance criteria. The [result](RESULT.md) records their verification.

| Item | Criterion | State | Disposition |
| --- | --- | --- | --- |
| W-001 | AC-001 | Resolved | Moved the component intact and documented the source checkout expected at the native fixture’s existing mount point. |
| W-002 | AC-002 | Resolved | Updated monitoring, server configs, docs, network, and NTP. DNS, notification, scripts, personal Codex skills, and frame-and-sample required no changes. |
| W-003 | AC-003 | Resolved | Transferred the existing offline test to the owner's pre-commit configuration and CI. The Munin fixture reads the vhost from the server checkout through its existing read-only workspace mount. |

## Next action

None.

## Portfolio

```json
{
  "schema": 1,
  "owner": "homelab-server-configs",
  "project": "apache2-move",
  "status": "resolved",
  "last_reconciled": "2026-12-29",
  "next_action": null,
  "blocked_by": [],
  "decisions": [],
  "reviews": []
}
```
