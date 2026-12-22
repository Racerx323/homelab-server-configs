# Repository rules

These rules apply across `homelab-server-configs`. A component may add a
scoped `AGENTS.md` that refines its own architecture, deployment, validation,
and history contracts. Component rules must preserve the authorization,
ownership, evidence, and safety boundaries below.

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
- Follow Caddy’s deployment lifecycle for a failed-consumed Caddy operation.
  Its local failure record and verified private evidence suffice for closeout.
  For other terminal outcomes, preserve the exact definition and sanitized
  evidence manifest in a pushed annotated Git tag before removing consumed
  operation data from the main branch. Record the disposition in component history.
- Keep raw or sensitive evidence outside Git. A committed evidence manifest
  may contain sanitized decisions and required integrity references. Keep
  generated execution hashes private unless required by the history contract.

## Definition and authorization

- Repository edits, operation definitions, focused tests, formatters, and
  policy checks need no deployment authorization.
- A definition-only task must not contact a live target unless the user has
  explicitly requested or authorized a read-only inspection.
- Read-only inspection does not authorize mutation. Report material drift and
  re-evaluate the operation before requesting live authorization.
- Require scoped authorization for every live stage that can install, remove,
  transfer, publish, restart, reload, fail over, migrate, or otherwise mutate
  production state.
- Ask once for the reviewed operation. State the command, targets, permitted
  stages and effects, correction classes, expiry, acceptance, recovery limits
  and excluded stages. Keep exact stage gates for migrations, destructive or
  access-sensitive changes and wherever the owner or runner requires them.
- Bind each execution to a verified manifest of the specification and all
  non-secret execution inputs. Where an exact digest is required, associate
  the operator reply with that single reviewed bundle. Supply its SHA-256
  from the approved private record without asking the operator to retype it.
  Reject drift. Never use a fresh hash of current files as authorization.
- Secrets are external inputs. Identify their references and required
  properties without placing their values in Git, hashes, logs, or evidence.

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
- Keep evidence proportional to decisions. Give mutation status, convergence,
  rollback, accepted state, and residue distinct records; group ordinary
  observations instead of emitting one record per assertion.
- Bound captured output, reject secrets and unsafe control data, and use exact,
  mode-checked temporary paths. Clean up only paths whose ownership and scope
  the operation has proved.
- A pre-mutation failure performs cleanup only. Prefer correcting the maintained
  source for the next authorized attempt. After mutation, a forward correction
  may run only through an explicitly approved branch within service limits.
  Honor mandatory rollback triggers and deadlines. Prove acceptance, prove
  required rollback in reverse order, or report manual intervention and stop.
  Changed inputs require a new reviewed and qualified
  bundle. Only expressly covered routine corrections within remaining
  attempts and limits can inherit approval. Record the delta and verified
  identity. Exact gates and material changes require fresh approval.
  Hold the rest of the fleet until acceptance and capacity are verified.

## Validation

- Run the smallest test set that covers the changed behavior and its safety
  boundaries. Documentation and manifest metadata normally need structural
  checks rather than new behavioral suites.
- Run repository validation commands that invoke Ansible through
  `tests/repository/run-with-ansible-local-temp.sh`. The helper owns only a
  unique, protected controller-side temporary directory; it must not add
  inventory, transport, privilege, orchestration, or deployment behavior.
- Add a neutral regression when executable behavior or a durable safety
  boundary changes. Current tests must exercise current entrypoints, not
  archived operation implementations.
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


## vexp - Context-Aware AI Coding <!-- vexp v3.3.0 -->

### Context strategy: call run_pipeline ONCE at task start
If the task already names the files/symbols to touch, SKIP vexp. Otherwise one
`run_pipeline({ "task": "..." })` returns ranked pivot files with line ranges and
blast radius. Do NOT open files one by one to find your way around - every extra
tool call costs a turn. Call it again ONLY when the task moves to a new area.
`get_skeleton` for files to understand, not edit. `verify_done` before calling a
multi-file task complete, then RUN the tests it names.

### Query shape (do this)
Anchor the task on real identifiers (ClassName, functionName) or file paths:
`run_pipeline({ "task": "fix JWT expiry in AuthService.validateToken" })`

vexp runs entirely on this machine, index in `.vexp/`;
`run_pipeline` transmits nothing to any external service.
On `status: "degraded"` or 0 pivots the index is still building - use your own tools.
For literal string sweeps use your native search - do NOT route text sweeps through vexp.
Repo SOURCE only: logs, dist/, node_modules/ and files outside the repo are NOT indexed.
<!-- /vexp -->