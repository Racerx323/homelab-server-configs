# Caddy deployment lifecycle

[`deployment-streams.tsv`](../manifests/deployment-streams.tsv) registers the
Caddy live deployment stream. The Caddy-specific policy in
[`deployment-window-policy.sh`](../tests/deployment-window-policy.sh) enforces
this lifecycle. Do not use its neutral transaction, outer-runner, successor,
or coverage schema for another component.

[`caddy_plan-v1.1.md`](caddy_plan-v1.1.md) remains the governing Caddy
architecture document. It records accepted architecture and approved deviations,
not individual operation identifiers or terminal outcomes.

## Procedure selection

The stream and archive rules below track authority and consumed operations; they
do not require every proxy target to repeat platform-deployment qualification.
Use [application onboarding](APPLICATION_ONBOARDING.md#routine-release-sequence)
for routine route additions and [operations](OPERATIONS.md) for platform changes.
The [implementation boundary](APPLICATION_ONBOARDING.md#implementation-boundary) identifies accepted staged publications and the installed platform tools.
Preserve terminal artifacts before replacing consumed inputs;
do not reinterpret an old operation's approval as approval for the new order.

## Parallel registration and selection

Independent deployments can be registered and tested at the same time.
An operator hold applies to its named effects. Preserve it across
branches. A held publication does not reserve the HA pair.

```text
Registered changes A, B, … → qualify independently → select one reviewed graph
                                                       ↓
New parent → refresh affected candidates ← accept or recover and archive
```

1. Record each fragment change in [deployment-candidates.tsv](../manifests/deployment-candidates.tsv)
   with a distinct action, owner ledger, add or replace intent, proposal
   basename and SHA-256 pins for the proposal and accepted release source
   table. Keep proposals under `Caddy/proposals`. The execution graph
   already has its own registration. Never duplicate its action.
2. From the repository root run
   `/bin/bash Caddy/tests/deployment-window-policy.sh --check`.
   Use `/bin/bash Caddy/tests/deployment-window-policy.sh --prepare ACTION`
   to build one private configuration tree from the accepted sources
   and just that proposal. Use the printed directory for offline tests,
   then retire it. No TLS material, upload, approval or activation is
   included. Refresh stale inputs against the new parent and requalify.
3. To select a different operation while a definition is held, preserve
   the held graph on its branch. Register a separate Git worktree under
   `.local-workspaces/<task>/homelab-server-configs` in the code workspace.
   Keep required sibling inputs in that task directory. Record the owner,
   paths, purpose and retirement trigger before creation. In that checkout move just the selected
   registration into the execution specification, recipe and coverage.
   Retain the prior graph on its original branch and link its owner.
   Reuse the neutral entrypoints. Never carry another operation's
   scope, evidence or authorization forward. A draft tree alone cannot run.
4. Before execution reconcile the latest accepted history, immutable
   parent, live ownership and pending terminal records across branches.
   Require one attended owner of the pair, no competing execution,
   passing production-path checks and explicit approval for the exact
   selected runner. Hold on ambiguity. Selection never releases another
   hold. Archive the outcome before another live operation. Rebase and
   requalify affected candidates before their selection.

## Window states

- `clean`: accepted production state only; the neutral deployment implementation
  remains, the operation specification is inactive, and no successor is
  registered.
- `defined`: the selected specification is bound to the
  stream's neutral transaction and outer runner with real production-path
  coverage.
- `terminal-pending`: execution ended and closeout is incomplete. Clear
  the deployable successor and coverage. Retain the exact definition,
  terminal result and holds until the applicable checks below pass.

## Close an operation

Record the action and result together in `HISTORY.md`. Never reuse the
consumed action or its authorization. Keep raw evidence private.

### Failed and reconciled

For `failed-consumed`, record the failed phase, actual effects, verified
recovery or unchanged state, cleanup and next owner. Preserve the executed
definition, runner identity and receipts in private storage and verify
readback before replacing them. A dedicated commit, annotated tag and
remote publication are all optional. Existing published tags remain valid.

If closeout spans sessions, use `terminal-pending` with `archive_tag` set
to `-` and omit the Tag line in the matching history entry. Record
`Action:` followed by the identifier in backticks and
`Status: terminal-pending; result: failed-consumed.` in that entry.
After reconciliation, mark the failure closed and reset the consumed
specification and registries. Move directly to `clean` or select a separately
qualified successor with a fresh action. No intermediate commit is needed.
Hold on uncertain effects or incomplete recovery. Use `manual-intervention`
for unresolved incidents.

### Accepted or manual intervention

1. Set the stream to `terminal-pending` with the action, result and planned
   annotated tag. Record that tag in the same history entry.
2. Commit the exact executed definition and sanitized evidence manifest.
   Create, push and verify the annotated tag for that commit under the
   applicable publication authority. Archival does not release any hold.
3. After disposition, clear consumed inputs and repository evidence.
   Retain the tag reference in history. Return to `clean` or register a
   validated replacement in the next commit.

## Production-state equivalence

Deployment predicates must distinguish semantic state from one filesystem
representation. If production permits a namespace to be absent or to exist as
a protected empty directory, both states are valid and must be exercised by
the real production-path predicate. Coverage must reject non-empty, symlinked,
malformed, incorrectly owned, and incorrectly mode-set adjacent states. Tests
may construct isolated inputs, but they may not change production merely to
match a narrower test assumption.

## Causal production-path evidence

The neutral outer runner must stream the real transaction for every tested
mode. It may not duplicate transaction behavior or write expected availability,
journal, ownership, mutation, rollback, or acceptance results. Bounded command
substitutes may model unavailable external systems only by changing state in
response to the exact emitted command and returning later observations from
that state. Cursor-based journal coverage must obtain its records from the
service-control events executed after the cursor. A marker, fixed transcript,
or mode-aware result generator cannot authorize a deployment.

An operation that permits bounded convergence must define the window and the
causal event that distinguishes convergence from a settled-state failure.
Acceptance requires independently retained observations across the complete
window. Missing recovery, missing causal evidence, persistent degradation, and
ambiguous ownership reject. Missing, malformed, duplicated, reordered,
oversized, unsafe, or incomplete evidence also rejects. The Caddy architecture
plan defines the endpoints, address families, ownership model, timeout, and
sampler lifecycle.
