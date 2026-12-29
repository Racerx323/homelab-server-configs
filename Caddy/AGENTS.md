# Caddy component rules

Apply [repository rules](../AGENTS.md). Start with the requested outcome.
Use [architecture](docs/caddy_plan-v1.1.md) for design and
[history](HISTORY.md) for terminal operations. Preserve required recovery inputs.

## Choose the procedure

| Outcome | Procedure and stopping point |
| --- | --- |
| Review, guidance or metadata | Check current evidence, links and affected policies. Skip deployment setup for documentation. Use scoped read-only checks only when needed to establish the requested facts. |
| Offline fragment | Follow the [lifecycle](docs/DEPLOYMENT_LIFECYCLE.md). Register and prepare against the accepted parent. Qualify only changed behavior and dependencies. No activation. |
| Routine proxy addition | Follow [onboarding](docs/APPLICATION_ONBOARDING.md). Prepare once, activate and verify A, expose the same immutable release, then verify B independently. Hold DNS and HA acceptance until both pass. |
| Platform, certificate or HA maintenance | Verify peer capacity. Accept standby B before changing preferred A. Never reload both together. |
| Existing route or authentication change | Identify the serving impact and select the reviewed procedure explicitly. A new credential does not itself authorize route activation or failover. |

Before primary-first activation verify that the selected hash-bound
publisher in the payload separates preparation from exposure. Check
installed identities against the deployed inventory independently. Stop if publishing would replicate early.
Check TLS, existing routes, bounded convergence and recovery. Separate
interactive application acceptance from service health. Operator delay
alone does not justify rollback.

For a failed local check, isolate the failing policy or service path, fix
its source and rerun it before the affected profile. Reuse unchanged checks.
For live trouble, first verify serving revision, peer ownership and route
health. Keep a working route available during diagnosis. A secondary failure
holds HA acceptance and dependent DNS changes. Apply the approved recovery
branch without waiting for unrelated checks.

## Active deployment window

Read the [lifecycle](docs/DEPLOYMENT_LIFECYCLE.md) before stream work.
Keep one neutral transaction, runner and production manifest. Use the
primary checkout unless selecting around a held definition requires an
isolated worktree. Independent registrations can proceed concurrently.
Serialize live work across the HA pair and all checkouts. Preserve holds.

Use neutral filenames. Keep operation IDs in registries, specifications,
history, commits and tags. Run `tests/deployment-window-policy.sh --check`.
Keep the selected definition until [closeout](docs/DEPLOYMENT_LIFECYCLE.md#close-an-operation).
Apply [repository retention rules](../AGENTS.md#repository-state-and-history).
Keep archives outside current tests and inventories. Never replay a consumed operation.

## Authorization cadence

Use the [repository authorization rules](../AGENTS.md#definition-and-authorization).
Keep transfer, HA, failover and publication decisions explicit. Bind the
reviewed outer runner SHA-256 to the complete pinned graph and readiness
result. Requalify affected paths after drift. Preserve exact attempt limits.

## Source boundaries

- `configs/` contains production configuration only.
- `scripts/` contains current runtime tools, repository tools, and neutral
  reusable deployment entrypoints.
- `systemd/` contains installable current units only.
- `templates/` contains current templates plus approved future examples.
- `manifests/` contains current contracts, accepted identities, the production
  manifest, parallel registrations and the selected execution specification.
- `tests/` contains neutral current-production validation only.
- Keepalived sources live in `homelab-server-configs/Keepalived`. Pi-hole and Unbound sources belong to `homelab-dns`. Network
  controller artifacts belong to `homelab-network`.
- Never make a generic installer modify an existing production deployment.
  Platform migrations use a bounded, standby-first transaction; routine route
  additions follow the onboarding order above.

## Production inventories

- `manifests/accepted-live-artifacts.tsv` is the canonical deployed-hash
  registry.
- `manifests/production-artifacts.tsv` maps repository sources to installed
  paths and accepted deployed identities.
- `manifests/runtime-production.tsv` records the current runtime lifecycle
  boundary without referring to a historical action.
- `manifests/current-live-state.tsv` describes the latest accepted or recovered
  semantic state.
- Keep all current files classified in the relevant lifecycle registry. Keep
  the complete `configs/` tree classified in `config-lifecycle.tsv` and pin the
  accepted immutable release sources in `caddy-release-source.tsv`.
- Bind the selected execution graph in
  `manifests/deployable-successor.tsv`. Populate
  `deployable-successor-coverage.tsv` before reporting an outer-runner hash.
- Every proportional coverage row names a decision record and its raw evidence.
  The decision contains independently obtained expected and observed values,
  command status, and the raw-evidence SHA-256. Stdout labels and manually
  emitted coverage markers are summaries only.
- Coverage proves payload construction, exact transport and command generation,
  the operation's approved phase order, mutation boundaries, convergence,
  rollback, and residue. Do not create one row per ordinary assertion or
  duplicate the production inventory as coverage labels.
- Run `tests/deployable-successor-policy.sh --check` while the stream is clean.
  Run `--authorization-ready` only after a successor is registered and before
  requesting live authorization.
- The inactive operation specification says `action: none`, contains no
  operation-specific baseline or scope, and remains hash-pinned to the neutral
  transaction and outer runner. Clean-state policy rejects stale pins.
- Keep source and rendered identities typed separately.

## Current validation

- Run tests selected by `tests/focused-validation.yaml`. Current tests execute
  current entrypoints and may not delegate behavior to archived action
  regressions.
- Use `tests/run-focused.sh --profile NAME --phase host --container never` for
  host-only validation. Never omit both flags from a host-only run; the default
  `all/auto` mode intentionally launches Podman after the host phase.
- Use `tests/run-focused-container.sh --profiles CSV` for one network-disabled
  Debian 12 batch when Debian behavior is in scope. Invoke this Podman wrapper
  outside the filesystem sandbox on its first attempt.
- Do not reconstruct the archived full suite during current production work.
  Documentation and manifest metadata need structural checks, not a new
  behavioral test.
- Add a neutral regression when executable behavior or a safety boundary
  changes. Host and Debian runs exercise the same contract in two environments;
  they do not count as separate coverage.

## Production-path tests

Apply these checks to the selected deployment. Reuse qualified evidence
for unchanged inputs. Map each new case to a decision that can change
the outcome. Start with a representative success and relevant failure.
Do not rebuild historical scenarios or add an operation-specific runner.

Exercise both real entrypoints in no-network `--production-path-test`
mode. Run payload creation, upload preparation, acceptance and disposition,
exact remote dispatch and the registered phases in order. Check bounded
success and failure readbacks for both nodes, zero live mutation, private
evidence under the caller's temporary directory and cleanup.

Substitute external systems only. Derive observations from the calls they
receive. Never prewrite success, simulate the transaction itself or use
output labels as proof. Verify cursor-bounded events from the actual
service-control path and retain distinct mutation and recovery evidence.

### Deliberate ownership transitions

Continuity evidence across HA ownership changes is per request, never an
aggregate sample. Each record identifies node role, scenario, monotonic
sequence, address family, endpoint and port, attempt type, bounded times,
command status, expected result, network timings, exposed addresses, sanitized
failure class, and nearest VRRP state and VIP count.

A primary failure under settled ownership rejects. During deliberate failover
or failback, a failed primary is accepted only when the same shared endpoint
and address family succeeds within 12 seconds and timestamped kernel
address-monitor evidence on either node proves a VIP transition between the
failed request and recovery. Missing or late recovery, missing transition
evidence, persistent family degradation, ambiguous or simultaneous ownership,
and every settled-owner failure reject. A retry is evidence, not a broad
waiver.

Timestamped kernel address-monitor events span the mutation window on both
nodes, and the workstation outer runner correlates them with request records.
Missing, malformed, duplicate, reordered, oversized, symlinked, incomplete, or
uncorrelatable evidence fails closed. Samplers and observers terminate promptly
on SIGTERM, terminate their children, and leave no temporary or orphaned
process residue.

Fix neutral implementations in place before executing a defined operation.
After execution, reconcile the outcome and define a successor only
when live behavior must change.

## Caddy shell rules

- Every tracked `scripts/*.sh` and `tests/*.sh` entrypoint uses Git mode
  `100755` and is executable in the worktree.
- Use `../tests/repository/shfmt-canonical.sh --write FILE...` for changed
  shell files. Do not run bare `shfmt -w`.
- Use `../tests/repository/multifile-grep-count-policy.sh --check FILE...` for
  changed shell files.
- A production-path test for an SSH runner executes the live transport branch
  through an isolated SSH substitute that reproduces OpenSSH's space-joined
  remote command and remote-shell parsing. Replacing the transport branch with
  direct local commands, or invoking arguments directly without that
  serialization step, is prohibited.
- Preserve ownership transitions and observations for both nodes in the
  transaction evidence.

## Live transaction rules

- Platform installation, certificate repair and HA maintenance validate, apply
  and accept Node B before changing Node A. Routine proxy-target onboarding uses
  the approved primary-first order above. Never reload or restart both nodes at
  the same time.
- Capture a journal cursor before a command and use `journalctl --after-cursor`
  for post-command evidence.
- Keep transaction-owned paths unique and clean up only exact validated paths.
  Roll back in reverse order.
- Return status `125` when a mutation occurred and recovery cannot be proven. A
  failed preflight permits only owned cleanup on the target. Diagnose and
  correct maintained sources separately. Pause dependent HA changes until
  recovery is verified. Continue unrelated qualification.
- Routine notification delivery failure does not block service convergence.
  Loss of required independent supervision follows the approved stop or
  containment procedure. Preserve queued
  notifications and dead letters unless the transaction proves they belong to
  its test record.

## Caddy HA serving contract

- Node A is the preferred owner. Node B is standby.
- The two DNS VIPs and two Caddy VIPs move as one coupled dual-stack ownership
  group.
- Keepalived tracks node-local DNS health and Caddy serving health. A sustained
  Caddy serving failure may move all four VIPs.
- Pi-hole/lighttpd web-backend health generates a durable notification and does
  not change VRRP ownership.
- Shared router, internet, SSH, lsyncd, reconciliation, Apprise, monitoring, and
  certificate timer failures do not change VRRP ownership.
- Keep tracking probes within timeout, synchronous, silent, and limited to
  serving decisions. They create no background schedule, temporary protocol,
  snapshot, handler, or diagnostic. Validate the exact IPv4 and IPv6 paths.
- Retain the default SIGTERM disposition in tracking probes. Keepalived owns
  process-group timeout, termination, escalation, and status collection;
  lifecycle coverage proves prompt group termination and no orphan processes.
- Do not invoke `keepalived --config-test` or another Keepalived parser mode as
  a candidate-acceptance prerequisite on the installed production version.
  Repository validation plus bounded standby-first live convergence and
  rollback are authoritative.
- The generic installer must not deploy a serving-health migration.

## Synchronization contract

- Node A publishes normally to Node B through protocol v2.
- Node B publication is rejected unless `--emergency` is used while Node B
  owns both address families and all four VIPs.
- The receiver, finalizer, and reconciler fail closed on malformed, partial, or
  ambiguous candidates. Reconciliation owns validation, atomic promotion,
  Caddy reload, and rollback.
- Inspect the complete role-based outbound inventory before restarting managed
  lsyncd. Synchronization services cannot move VIPs.

## Systemd contract

Acceptance requires these units enabled and active:

- `caddy.service`;
- `caddy-lsyncd.service`;
- `caddy-sync-reconcile.path`;
- `caddy-cert-expiry.timer`;
- `caddy-sync-health.timer`;
- `caddy-apprise-worker.path`;
- `caddy-apprise-worker.timer`; and
- `caddy-pihole-web-health.timer`.

Timer, path, and `OnFailure` workers remain static and are not enabled directly.
Keep `caddy-api.service` and the distribution `lsyncd.service` masked and
inactive.

Managed-lsyncd acceptance requires an active service, positive MainPID, stable
restart count, successful result, parseable status snapshot, and no new
cursor-bounded transport or quarantine error. Status-file mtime is not a
heartbeat.

## Durable notifications

- Producers validate input and atomically enqueue a local record; they do not
  perform HTTP delivery.
- The persistent queue lives under `/var/lib`; runtime locks live under `/run`.
- A producer persists a stable transition identity before enqueue,
  acknowledges it afterward, and retries local enqueue on later timer runs.
- The delivery worker owns network retry, backoff, deduplication, receipts, and
  dead-letter disposition after a queue record exists.
- Notification success cannot affect Keepalived, Caddy, DNS, synchronization,
  or health acceptance.

## Repository checks

Run the relevant subset:

```bash
tests/accepted-live-hash-policy.sh --check
tests/deployment-lifecycle-policy.sh --check
tests/template-lifecycle-policy.sh --check
tests/test-lifecycle-policy.sh --check
tests/focused-validation-manifest-policy.sh --check
tests/systemd-boot-persistence-policy.sh --check
tests/deployable-successor-policy.sh --check
```

Before live authorization, also run:

```bash
tests/deployable-successor-policy.sh --authorization-ready
```
