# Caddy production manifests

Read the window state from `deployment-streams.tsv`. For a failed-consumed
operation, `archive_tag` may be `-`. Keep the definition and receipt until
[closeout](../docs/DEPLOYMENT_LIFECYCLE.md#close-an-operation) is complete.
Production inventories can advance independently of pinned inputs.

| File | Purpose |
| --- | --- |
| `accepted-live-artifacts.tsv` | Canonical deployed identities |
| `accepted-script-sources.tsv` | Git commits for recovering installed scripts whose working-tree and deployed digests differ |
| `production-artifacts.tsv` | Source, target, node, and deployed identity mapping |
| `reproducibility-production.yaml` | Exact package, application, lighttpd-tree, Unbound, and public SSH identities |
| `caddy-release-source.tsv` | Non-secret repository sources pinned to the accepted immutable Caddy payload |
| `config-lifecycle.tsv` | Complete classification of the Caddy configuration tree |
| `runtime-production.tsv` | Neutral current runtime boundary |
| `current-live-state.tsv` | Accepted semantic input for the next transaction |
| `deployment.yaml` | Current topology and application contract |
| `deployment-streams.tsv` | Caddy deployment-window state and terminal archive boundary |
| `dns-records.yaml` | Application DNS contract |
| `synchronization-protocol-v2.yaml` | Release transport and reconciliation |
| `durable-apprise-production.tsv` | Notification queue installation contract |
| `serving-health-production.tsv` | Current accepted serving-health artifacts |
| `deployment-candidates.tsv` | Parallel, independently pinned offline fragment registrations |
| `deployable-successor.tsv` | Selected execution graph in this checkout |
| `deployable-successor-coverage.tsv` | File-backed causal evidence contract for the outer runner and transaction |
| `serving-health-operation.yaml` | Selected versioned intent or inactive definition |
| `certificate-release-inputs.tsv` | Selected release recipe, bound to reviewed inputs |
| `serving-health-quarantine-baseline.tsv` | Canonical empty quarantine inventory; historical trees are retained only in tagged history |
| `dependencies.yaml` | Package, command, cross-repository, external-input, and rebuild-gap contract |

Lifecycle registries classify the complete configurations, manifests, scripts,
systemd units, and templates. See [history](../HISTORY.md) for terminal
dispositions and available archives.

Pi-hole and Unbound paths use the `homelab-dns` repository
identity. Keepalived and Caddy paths use `homelab-server-configs`.

An absent accepted-live row is not evidence that a dependency is unnecessary.
The main Unbound configuration and the non-secret rebuild identities are now
recorded from the bounded dual-node inventory described in
`Caddy/docs/REPRODUCIBILITY.md`.

Run:

```bash
Caddy/tests/accepted-live-hash-policy.sh --check
Caddy/tests/deployment-lifecycle-policy.sh --check
Caddy/tests/deployable-successor-policy.sh --check
```

Use `--authorization-ready` only after the selected successor is
`defined`; it must fail while the stream is clean.
