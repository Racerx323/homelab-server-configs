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
NTP release, weekly, recurring, supervision, dashboard and repository sync routes in `20-apprise.caddy`. Bootstrap copies
the fragment. It cannot supply the [external inputs](../manifests/dependencies.yaml).

Before validation or activation restore [`nautobot-recurring.users`](APPLICATION_ONBOARDING.md#nautobot-recurring-protection), `apprise-weekly.users`,
`monitoring-supervision.users`, [`kuma-weekly.users`](APPLICATION_ONBOARDING.md#kuma-credential-stage),
`kuma-alerts.users`, `windows-reposync.users`, [`ntp-release-51.users` and `ntp-release-50.users`](APPLICATION_ONBOARDING.md#ntp-checker-replacement) and the node-specific `apprise-edge.header`
under `/etc/caddy/private` (root:caddy, directory 0750, files 0640).
Check each verifier against its peer and its approved custody record.
Never copy the other proxy's header or generate a replacement password
for an existing pair. If custody is unavailable, stop for coordinated
recovery. Keep all nine inputs outside release replication and backups
outside the import patterns.

Follow the [supervision checks](APPLICATION_ONBOARDING.md#supervision-route-replacement)
and [backend checks](APPLICATION_ONBOARDING.md#qualify-the-weekly-route).
Confirm private administration before loading secrets. Require all eight
verifiers on both proxies. Check that each import matches exactly its
intended file and that caddy can read it while caddy-sync cannot. Stop
before activation if a file is missing, duplicated or unreadable. A successful parse or a 403 alone
cannot establish authentication. Preserve all nine inputs during recovery.

## HA alert restoration

Use the [accepted script pins](REPRODUCIBILITY.md#restore-accepted-script-versions)
for both node roles. Install the three matched client scripts. Provision
[the protected route inputs](APPRISE_DELIVERY.md#candidate-installation-inputs)
before starting Caddy or the worker. The weekly verifier must match across
peers. Edge and worker credentials differ on each proxy. Verify the backend
auth mount, private administration, Mailgun profile, queue access and
[delivery](APPRISE_DELIVERY.md#installed-routing) before acceptance. Never
restore the legacy Keepalived conf.d/caddy-ha.conf or lsyncd-ha-failover-notify.sh.
Preserve the main configuration and /usr/local/bin/keepalived-notify.sh.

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
Compare each rendered file with the corresponding deployed digest in
the production mapping and the independent accepted identity. Check the
destination owner and mode (root:caddy-tls 0640). The render alone does
not establish group ownership. Never copy a rendered Node A environment
to Node B or the reverse.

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
