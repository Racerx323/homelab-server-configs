# Caddy HA installation boundary

This document records the current installation boundary. It does not provide a
clean-node installation or disaster-recovery procedure. No current repository
entrypoint installs and configures the complete Caddy/DNS HA environment.

## Authority

| Area | Authority |
| --- | --- |
| Accepted deployed identities | `Caddy/manifests/accepted-live-artifacts.tsv` |
| Source-to-installed mapping | `Caddy/manifests/production-artifacts.tsv` |
| Runtime source/deployed boundary | `Caddy/manifests/runtime-production.tsv` |
| Rebuild inputs and external recovery | [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) |
| Architecture and authorization | [`caddy_plan-v1.1.md`](caddy_plan-v1.1.md) |
| DNS, Unbound, and Pi-hole source | `homelab-dns` |
| Keepalived source | `homelab-server-configs/Keepalived` |
| Network and firewall source | `homelab-network` |

The accepted-live hash is production truth. A different repository-source hash
does not prove production drift and does not authorize installation. Deploying
newer source requires a reviewed operation and a new accepted-live record.

## Required facts

Use the [rebuild inventory](REPRODUCIBILITY.md) to identify the source, owner, and recovery method for each input. Before approving an installation, reconcile each node’s role, generated environment, service identities and group memberships, file modes, and the required Unbound pair. Confirm access to the external TLS, SSH, network, and notification dependencies.

The input inventories are [dependencies.yaml](../manifests/dependencies.yaml) and [reproducibility-production.yaml](../manifests/reproducibility-production.yaml).

## Weekly edge prerequisite

The [release inventory](../manifests/caddy-release-source.tsv) includes
`20-apprise.caddy`. Bootstrap copies the route. It cannot supply the
[private verifier](APPLICATION_ONBOARDING.md#apprise-weekly-sender).
Before validating or activating the release on a replacement, restore the
verifier from approved custody and check the exact match, permissions and
peer equality. A wildcard import can parse without loading an account.
Stop if the serving process cannot read the sole approved file.

Repeat [backend and edge checks](APPLICATION_ONBOARDING.md#qualify-the-weekly-route)
on both proxies and the VIP. Preserve the verifier during recovery. A denial
does not establish sender authentication or authorize sender cutover.

## HA alert restoration

Use the [accepted script pins](REPRODUCIBILITY.md#restore-accepted-script-versions)
for both node roles. The working notifier, enqueue helper and worker are
an offline candidate. Check [route inputs and queue compatibility](APPRISE_DELIVERY.md#candidate-routing)
before any proposed transition. The generic installer cannot restore private
credentials or qualify delivery.

## Partial repository tools

`Caddy/scripts/install-caddy-ha.sh` installs part of the repository-owned
filesystem and identity state. It does not install or reconcile the complete
package, Pi-hole, DNS, network, secret, SSH-trust, activation, or HA ownership
contract. Its Caddy component refuses an existing `/etc/caddy/current` and is
not a production installation, migration, or recovery interface.

The optional `--manifest` argument checks byte equality with the supported
deployment manifest. The renderer uses the repository’s fixed node roles.
For historical script recovery use the
[accepted-script procedure](REPRODUCIBILITY.md#restore-accepted-script-versions).

`Caddy/scripts/render-node-config.sh` renders node-specific repository inputs.
Never copy a rendered Node A environment to Node B or the reverse.

`Caddy/scripts/validate-caddy-ha.sh` checks installed repository-owned files and
Caddy parsing. It does not prove package completeness, service continuity,
protocol-v2 synchronization, notification delivery, or settled VRRP ownership.

Do not combine these tools into an improvised clean-node procedure.

## Current production-change path

Routine production changes use the neutral transaction and outer runner:

- `Caddy/scripts/apply-serving-health-deployment.sh`
- `Caddy/scripts/run-serving-health-deployment-outer.sh`

They become usable only when the reviewed execution specification is selected
and production-path validation passes. The clean stream has no authorized
operation. Caddy configuration moves through the immutable protocol-v2
publisher, receiver, finalizer, and reconciler. See
[`OPERATIONS.md`](OPERATIONS.md).

## Installation acceptance boundary

An installation claim requires all of these results from one approved process:

- exact expected installed hashes, owners, groups, and modes;
- active required services, paths, and timers;
- identical accepted immutable release on both nodes;
- clean incoming, outbound, and quarantine protocol-v2 namespaces;
- healthy managed lsyncd and reconciliation;
- successful IPv4 and IPv6 DNS and trusted HTTPS checks;
- functioning durable enqueue and delivery recovery;
- Node A settled as MASTER with four VIPs; and
- Node B settled as BACKUP with zero VIPs.

Current repository tools do not implement that complete process.
