# Move ledger

## Current position

2026-12-29 review. Component relocation accepted locally. W-001 through W-004 reconciled file modes, references, validation and the scanner finding. Use the pinned DNS dependency for validation. See the [plan](PLAN.md) and [result](RESULT.md).

## Execution history

The [plan](PLAN.md) defines acceptance. The [result](RESULT.md) records verification.

| Item | Criterion | State | Disposition |
| --- | --- | --- | --- |
| W-001 | AC-001 | Resolved | Reconciled the 15 destination files against the DNS index. The source checkout ignored mode changes. Three scripts had workstation executable bits that differed from Git. The destination uses the original Git modes. The msmtp secret guide now invokes Bash directly. |
| W-002 | AC-002 | Resolved | Audited tracked and nonignored untracked artifacts in ten repositories, including hidden metadata, symlinks, split repository/path fields, mail-root variables, ownership prose, and links. Updated the server, DNS, docs, monitoring, network, notification, and NTP repositories. The scripts, personal skills, and frame-and-sample repositories needed no edits. |
| W-003 | AC-003 | Resolved | The first repository-policy run rejected edits to two terminal runners. Restored the exact recorded bytes. The workspace serving-health check then found an existing Unbound source mismatch. Retested using the CI-pinned DNS checkout. A symlinked test checkout failed the formatter's path check, so qualification used a physical checkout. All three focused host profiles passed there. |
| W-004 | AC-003 | Resolved | An additional collision-policy scan of the moved scripts reported “state” in the notifier. Its parser treats a word inside the quoted local impact message as a variable declaration. Source inspection confirmed there is no local variable named state. The policy passed on the edited shell files. |
| W-005 | AC-001 | Resolved | At publication, the destination formatting hook required four spaces. The owner selected two-space validation for the four imported scripts. Both styles are checked by the repository wrapper, and the imported Git blobs still match the DNS baseline. |

## Next action

None.

## Portfolio

```json
{
  "schema": 1,
  "owner": "homelab-server-configs",
  "project": "component-move",
  "status": "resolved",
  "last_reconciled": "2026-12-29",
  "next_action": null,
  "blocked_by": [],
  "decisions": [],
  "reviews": []
}
```
