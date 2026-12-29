# Repository rules

In Aaron’s workspace, apply the global engineering methodology in
`~/.codex/AGENTS.md` and the shared tooling, discovery, evidence and runtime
rules in `~/code/AGENTS.md`. Read missing instructions when starting inside
this checkout. Follow this file and each applicable component `AGENTS.md`
from the repository root to the affected paths. Where no component file
exists, use this file and the service’s governing documents.

Keep shared policy at its owner. Local rules specify service boundaries,
concrete risks and checks. Explain the risk behind any stricter exception.
If a required instruction is unavailable or authority conflicts, report the
gap and hold only the affected work. These files grant no operational access.

## Routine work and failure handling

Start with the user’s outcome and the smallest check that determines the
next action. For a routine fix, reproduce the issue, correct the maintained
source and verify the affected path in the same session. Use the existing
owner record for tracked work. Skip deployment preparation for ordinary
maintenance. Extend a check only for a specific gap or changed dependency.

On failure, preserve the observation and identify what actually changed.
Keep healthy services running. Fix a broken verifier separately and use
native observations to check service state. Continue authorized corrections
through verification without a new handoff for each step. If blocked, state
what remains safe, who can unblock the affected action and what would allow
it to resume. Continue independent work.

## Architecture and records

- Each deployable component names one governing architecture document. Treat
  that document as the source of truth for accepted architecture, constraints,
  ownership, stages, and acceptance criteria.
- Change a governing architecture document only for an approved architecture
  decision or deviation. Record the rationale, but do not turn the document
  into an operation log, task transcript, evidence store, or current-state
  ledger.
- Keep desired state, accepted live identities, active operation data,
  terminal outcomes, and operator procedures in component-owned manifests,
  history, operation specifications, and operations documentation.
- Do not claim accepted live state until the component's live acceptance
  checks pass. A repository definition or successful local test is not a live
  deployment result.

## Ownership boundaries

- For UniFi controller access, follow the repository-wide
  [UniFi access procedure](../homelab-network/Ubiquiti/UNIFI_ACCESS.md). The canonical local endpoint is
  `https://udmbt.local.theama.co` (`10.1.0.1`); retain normal TLS verification.
  This connection reference does not itself authorize controller access or changes.

- A component may propose changes owned by another repository or component,
  but it must not silently assume authority over them.
- Keepalived and msmtp sources live in this repository. Pi-hole, Unbound, and authoritative DNS sources belong to
  `homelab-dns`. Network-controller sources belong to `homelab-network`.
  Caddy configuration and its release lifecycle belong to `Caddy/`.
  Backblaze B2 bucket, application-key policy, and cloud lifecycle sources
  belong to `backblaze-b2/`.
- Cross-owner changes use the owning project's validation, authorization,
  execution, acceptance, rollback, and history process.
- Do not make inventory events, webhooks, schedules, or generic installers
  directly mutate DNS, networking, Caddy, HA ownership, or another existing
  production deployment.

All fleet DNS changes enter through the
[DNS owner procedure](../homelab-dns/Unbound/docs/host-record-deployment.md),
including changes requested by application or host onboarding.

## Repository state and history

- Keep the main branch limited to current production artifacts, reusable
  automation, neutral validation, and approved future definitions.
- Allow independent operations to be registered, prepared and qualified
  in parallel. Serialize live changes to shared targets. Keep one selected
  execution graph per checkout and preserve terminal evidence until archive.
  An unexecuted definition or hold on another outcome does not reserve
  the targets. Revalidate affected baselines after any intervening change.
  Follow the component's selection, authorization and archive procedure.
- Fix reusable automation, unexecuted definitions, tests, and fixtures in
  place. Do not copy them into action-numbered or attempt-numbered successors.
- Store an operation identifier only in operation state, component history,
  commits, and tags. Do not put individual operation identifiers or outcomes
  in a governing architecture document.
- Retain information for an identifiable operational need. Maintain current
  production configuration, reproducible installation and verified recovery
  inputs. For routine work use normal Git history. After upgrades preserve
  accepted versions, configuration and recovery requirements.
- Record significant decisions, outcomes, incidents and unresolved risks once
  in the owning record. Keep actionable experimental findings and a concise
  account of failures and recovery. For migrations and commissioning preserve
  the recovery baseline and significant acceptance evidence.
- Require an annotated tag only for an active consumer, an explicit release
  milestone, a recovery requirement or an approved retention obligation.
  Verify required archives before retiring their inputs. Preserve existing
  tags and publication approval boundaries. Routine closeout needs no separate
  archive commit, push or permanent evidence manifest.
- Retire superseded patches, fixtures, procedures and consumed definitions
  after reconciling effects, holds, dependencies and recovery. Confirm Git
  history contains any committed material relied on for later reference.
  Keep unique required evidence retrievable. Disposal needs separate authority.
- Keep raw or sensitive evidence outside Git. A committed evidence manifest
  may contain sanitized decisions and required integrity references. Keep
  generated execution hashes private unless required by the history contract.

## Definition and authorization

- Repository edits and local checks need no deployment approval. Use existing
  authority for necessary read-only inspection within the requested outcome.
  Respect explicit offline and no-contact limits. Verify target identity.
  Read access grants no mutation. Reconcile material drift before proceeding.
- Apply global operational authorization once per bounded outcome. Keep
  production effects, transfers, publication and owner-specific gates explicit.
  Reuse covered decisions. A new stage needs separate approval when its
  service contract, risk or authority requires it.
- For deployment bundles verify the reviewed specification and all non-secret
  execution inputs. Supply required digests from the approved private record.
  Reject drift and never modify sealed inputs or replay consumed operations.
  Use external secret references and exclude values from Git and evidence.

## Execution and evidence

- Prefer idempotent, declarative automation. Add a custom transaction or outer
  runner only when it owns a real safety boundary that the chosen automation
  engine cannot express clearly.
- Put the exact preflight, mutation, convergence, postcondition, rollback, and
  residue checks beside the execution path that relies on them.
- Derive expected and observed values independently. Labels printed by the
  execution path are summaries, not evidence by themselves.
- Exercise the real producer and execution path in tests when its behavior is
  material. Do not fabricate command, transport, mutation, rollback,
  acceptance, or success results.
- Keep decision evidence bounded. Distinguish mutation, convergence, recovery,
  acceptance and residue in the same record where practical. Clean up only
  verified operation-owned paths.
- On preflight failure, diagnose the cause and clean up only owned staging. Correct
  maintained sources within scope. After mutation, verify actual state before
  choosing a covered forward correction or required recovery. Preserve rollback
  triggers, order, deadlines and attempt limits. Requalify changes under the
  global rules for correction, supervision and repeated failures.
- Distinguish failed verification from service failure. If effects, recovery
  or authority remain uncertain, stop affected changes and record the risk,
  owner and release condition. Pause dependent rollout until acceptance and
  peer capacity are verified. Continue independent authorized work.

## Validation

- Run the smallest test set that covers the changed behavior and its safety
  boundaries. Documentation and manifest metadata normally need structural
  checks rather than new behavioral suites.
- Run repository validation commands that invoke Ansible through
  `tests/repository/run-with-ansible-local-temp.sh`. The helper owns only a
  unique, protected controller-side temporary directory; it must not add
  inventory, transport, privilege, orchestration, or deployment behavior.
- Reuse existing coverage. Add a focused regression for a changed behavior
  or safety boundary when existing checks cannot settle it. Test current
  entrypoints. Preserve required service checks.

- Treat local checks as partial when they cannot exercise the authoritative
  parser, runtime, target architecture, or service manager. Record the live
  acceptance check that closes each remaining gap.
- Use Podman for container builds and tests. Do not add Docker-specific
  deployment paths or require a Docker daemon.

## Shell and SSH safety

- Invoke Bash entrypoints with `/bin/bash`; do not rely only on executable-bit
  dispatch.
- Do not reuse a script-level readonly variable name as a function-local name.
  Bash dynamic scope can reject the local declaration.
- Use Debian POSIX `awk`; avoid interval quantifiers in awk regular
  expressions. Do not consume a multi-file `grep -c` result as one scalar.
- Never send a multi-command program through `ssh ... /bin/bash -c ...` or
  `ssh ... sudo /bin/bash -c ...`. Stream it on standard input through
  `ssh HOST 'cd / && sudo -n /bin/bash -s -- ARG...' <PROGRAM`. A deliberately
  unprivileged program may omit `sudo -n` but must retain the other boundaries.
- Capture SSH stdout, stderr, and status separately beneath a protected
  temporary directory. Bound and sanitize every captured stream.
- Long-running remote operations need node-local progress and failure evidence
  that survives an SSH disconnect. Use the component’s protected paths and
  retain reviewed receipts under workspace evidence rules.
