# Caddy project handoff, version 1

This document is the restart-safe entry point for a follow-on Caddy project.
It identifies the repositories, current authorities, accepted production
snapshot, operating boundaries, and validation commands needed before work
begins.

The current architecture and authorization authority is
[`caddy_plan-v1.1.md`](caddy_plan-v1.1.md). The Caddy operation-window rules
are in [`DEPLOYMENT_LIFECYCLE.md`](DEPLOYMENT_LIFECYCLE.md).

For route publication and installed tool identities, read the [implementation boundary](APPLICATION_ONBOARDING.md#implementation-boundary).

## Versioned snapshot

The following snapshot records the September 15 baseline. Use the current manifests linked below when resuming work.

```yaml
schema: caddy-project-handoff/v1
document_version: 1.0.1
snapshot_date: "2026-09-15"
primary_repository:
  path: /home/aaron/code/homelab-server-configs
  remote: https://github.com/Racerx323/homelab-server-configs.git
  branch: main
  source_baseline: cfd292e89f9315f6fa88f617d5ce8c99dcaa39a8
related_repositories:
  homelab_dns:
    path: /home/aaron/code/homelab-dns
    remote: https://github.com/Racerx323/homelab-dns.git
    baseline: f33b24e70fe886d5975e19ce58bf3e7e907a9be3
  homelab_docs:
    path: /home/aaron/code/homelab-docs
    remote: https://github.com/Racerx323/homelab-docs.git
    baseline: c9b55d307f24884f1a739dfcb4c9ba9d2ac1ee4c
  homelab_network:
    path: /home/aaron/code/homelab-network
    remote: https://github.com/Racerx323/homelab-network.git
    baseline: 3a29c4ffeca0802191815acfffb1fcf2d67a3d4a
  homelab_notification:
    path: /home/aaron/code/homelab-notification
    remote: https://github.com/Racerx323/homelab-notification.git
    baseline: 8d5b718efe4f73aa7e594f460267c3af70dec8fa
accepted_production:
  last_pushed_archive_tag: caddy-certificate-repair-terminal-2026-09-15
  acceptance_record: Caddy/manifests/current-live-state.tsv
  payload_manifest_sha256: 8bf60cce81615c254262611ad7dde80cf5719e0b30f7679aade2f2556a11d22d
  stream_state: clean
  successor_state: none
current_planned_repository_project:
  prompt: Caddy/docs/FUTURE_REVERSE_PROXY_GENERATOR_PROMPT.md
  authorization: definition-only
```

The baselines record repository state, not a permanent pin. Fetch each
repository and compare its current `HEAD` with `origin/main` before using the
snapshot. Repository manifests describe the last accepted production state;
they do not prove that production has remained unchanged since capture.

## Follow-on project prompt

Use this prompt with the approved objective and the owning change record.

> Read the workspace and Caddy repository instructions. Record the objective, current repository revision, local changes, and open acceptance criteria from the change ledger.
>
> Check [Caddy/manifests/deployment-streams.tsv](../manifests/deployment-streams.tsv) for the operation state. Read the [accepted release on each node](../manifests/current-live-state.tsv), [release sources](../manifests/caddy-release-source.tsv), and [source-to-installed tool identities](../manifests/production-artifacts.tsv). Match each receipt to its revision before using it.
>
> For a routine route, use the [primary-first sequence](APPLICATION_ONBOARDING.md#routine-release-sequence). For platform maintenance, use the [standby-first procedure](OPERATIONS.md#standby-first-maintenance). For a consumed operation, use its [terminal history and tag](../HISTORY.md).
>
> Record the unresolved checks and the authorization granted for this objective before contacting a node or changing production.

## Snapshot maintenance

Use a new document major version only when the handoff schema, authority model,
or deployment lifecycle changes incompatibly. Update `document_version` within
version 1 for repository baselines, production identities, paths, or clarified
instructions.

For a snapshot-only update:

1. Fetch every referenced repository.
2. Confirm that each worktree is clean and synchronized.
3. Reconcile repository baselines with the authoritative manifests.
4. Update only the YAML snapshot values and any instructions invalidated by
   the new state.
5. Run the documentation policy, current repository-policy profile,
   `git diff --check`, and the complete pre-commit suite.
6. Commit the update as a repository-only documentation checkpoint.

Do not claim live parity from Git state. A production identity changes only
after bounded live acceptance and repository bookkeeping establish it.

## Authentication resilience acceptance

The [September authentication history](../HISTORY.md#node-b-authentication-acceptance-2026-09-14) records per-node results and the connectivity limitation. Use the [authentication contract](caddy_plan-v1.1.md#authentication-availability-contract) and [login validation procedure](APPLICATION_ONBOARDING.md#pi-hole-login-validation) for a new change.
