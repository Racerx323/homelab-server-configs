# Keepalived and msmtp repository move

Move both component directories into the server configuration repository. Qualify locally.

| Criterion | Acceptance |
| --- | --- |
| AC-001 | All 15 tracked paths and their modes survive. Configuration and script hashes match the DNS checkout. |
| AC-002 | Current ownership, links, and manifest paths resolve across the ten requested repositories. Historical fixture inputs resolve at their original revisions. |
| AC-003 | Validate affected consumers, shell policy, architecture and whitespace. Record limitations. |

Recover a partial move from the source index and the pre-move working copies. Preserve concurrent worktree edits.
