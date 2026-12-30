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
Verify required recovery inputs before replacing consumed material.
Do not reinterpret an old operation's approval as approval for the new order.

## Parallel registration and selection

Independent deployments can be registered and tested at the same time.
An operator hold applies to its named effects. Preserve it across
branches. A held publication does not reserve the HA pair.

```text
Registered changes A, B, … → qualify independently → select one reviewed graph
                                                       ↓
New parent → refresh affected candidates ← accept or recover and reconcile
```

1. Record each fragment change in [deployment-candidates.tsv](../manifests/deployment-candidates.tsv)
   with a distinct action, owner ledger, add or replace intent, proposal
   basename and SHA-256 pins for the proposal and accepted release source
   table. Keep proposals under `Caddy/proposals`. For two independent
   changes to the same fragment, the action suffix can select its own
   directory. For example, `73-recurring` selects
   `recurring/20-apprise.caddy` while `69-ntp` uses the top-level file.
   The recipe still verifies the exact proposal and parent. Reconcile
   the other proposal against the new parent after either is accepted.
   The execution graph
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
   hold. Reconcile the outcome before another live operation. Rebase and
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

Record the action and result together in `HISTORY.md`. Keep raw evidence
private. Never replay an operation or reuse its authorization.

- **Accepted** — reconcile live identities, acceptance checks and recovery
  inputs. Routine changes use normal Git history.
- **Failed and reconciled** — record the failed phase, actual effects,
  verified recovery or unchanged state, cleanup and next owner. Verify
  readback of the private definition, runner identity and receipts.
- **Manual intervention** — keep the hold, exact inputs, evidence and
  recovery owner until effects and recovery are verified. A tag cannot
  resolve an incident.

While closeout remains incomplete, use `terminal-pending`. Record `Action:`
with the identifier in backticks and `Status: terminal-pending; result: accepted.`
in the same history entry, substituting `failed-consumed` or `manual-intervention`
as appropriate. Use `archive_tag` of `-` and omit the Tag line unless an
archive is required under “Repository state and history” in the root `AGENTS.md`.

For a required archive, set the planned tag in the registry and add
`Tag:` followed by the same name in backticks and `(planned).` in history.
Under publication authority, commit the exact definition and sanitized
manifest, push the annotated tag and verify the remote tag and commit.
Keep the reference in history.

After reconciliation and any required archival, reset consumed inputs and
registries. Return to `clean` or select a separately qualified successor
with a fresh action. Routine closeout needs no intermediate commit.

## Production-state equivalence

Deployment predicates must distinguish semantic state from one filesystem
representation. If production permits a namespace to be absent or to exist as
a protected empty directory, both states are valid and must be exercised by
the real production-path predicate. Coverage must reject non-empty, symlinked,
malformed, incorrectly owned, and incorrectly mode-set adjacent states. Tests
may construct isolated inputs, but they may not change production merely to
match a narrower test assumption.

## Causal production-path evidence

For the offline controlled exercise, compare source and installed hashes
in [production artifacts](../manifests/production-artifacts.tsv). When they
differ, set `CADDY_ACCEPTED_PUBLISHER_FIXTURE` and
`CADDY_ACCEPTED_FINALIZER_FIXTURE` to absolute regular files from accepted
history. The runner verifies installed hashes independently on both nodes.
Never substitute candidate bytes or change accepted pins to pass a test.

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
