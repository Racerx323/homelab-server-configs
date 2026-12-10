# Caddy HA reproducibility boundary

This document identifies what can be rebuilt from source control and what must
be supplied or captured separately. It does not claim that unobserved runtime
state matches a repository file.

## Repository-owned exact state

The current Caddy HA layer is defined by these contracts:

- `Caddy/manifests/production-artifacts.tsv` records accepted deployed
  identities for both nodes.
- `Caddy/manifests/caddy-release-source.tsv` pins the five source files in the
  accepted immutable Caddy release.
- The lifecycle manifests enumerate every current Caddy configuration,
  manifest, script, systemd unit, and template.
- `Caddy/manifests/dependencies.yaml` records package, command, source, and
  external-input dependencies.
- `Caddy/manifests/reproducibility-production.yaml` records the exact package,
  Pi-hole application, lighttpd-tree, Unbound, and public SSH identities
  originally observed on both nodes on 2026-08-24, with explicitly attributed
  later updates.
- `homelab-server-configs/Keepalived` owns Keepalived, its DNS health probe, and its notifier.
  `homelab-dns` owns Pi-hole and Unbound source files. Paths used by this deployment are listed in
  `dependencies.yaml`.

The generated `/etc/default/caddy-ha` differs by node and is rendered from
`Caddy/templates/caddy-ha.env-v2.in`. The active Caddy tree is built from the
release-source manifest and must be published through protocol v2. Neither
generated file should be copied from another node.

## Package-owned state

Debian packages own the base Caddy, lighttpd, Keepalived, and Unbound units and
application trees. The Pi-hole application manages Pi-hole core, web, and FTL.
This repository owns only the listed drop-ins and HA-specific files. Restore
package-owned files from their packages and Pi-hole-owned files through the
Pi-hole application; do not copy either class into this repository.

The retained platform inventory is Debian 12 on arm64. Package versions in
`reproducibility-production.yaml` originate from the identical August 24 captures.
On November 17 Aaron confirmed Caddy was updated on the production hosts; the
current Caddy inventory is 2.11.9. W-195 independently observed that CLI version
on Node A. Node B and the package version rely on operator confirmation, not a
fresh paired package capture. Other package rows remain historical observations.
The original complete-package hash and equality result are retained as historical
fields; current complete-set hash/equality are unknown. Neither the update nor
the CLI observation proves running-process identity or validation compatibility. Pi-hole
FTL is managed by the Pi-hole application rather than dpkg; its application
versions and binary identity are recorded separately from Debian packages.

The active lighttpd trees were identical. Their exact identity, package and
Pi-hole versions, desired state, and transformation tool are recorded. The
only full-tree difference was the node-specific
`conf-disabled-by-caddy-ha/external.conf`, which is outside the active
configuration and is not a rebuild input.

## Required Unbound configuration pair

The HA resolver requires both repository-owned Unbound fragments on each node:

- `homelab-dns/Unbound/configs/pihole.conf` at
  `/etc/unbound/unbound.conf.d/pihole.conf` owns resolver behavior.
- `homelab-dns/Unbound/configs/pihole-local-zone.conf` at
  `/etc/unbound/unbound.conf.d/pihole-local-zone.conf` owns the internal zone
  policy and records.

Both files must be installed as `root:root:0644`. The canonical reproducibility
manifest records each source hash, deployed hash, path, mode, and dual-node
identity. A rebuild is incomplete if either fragment is absent or differs from
its accepted identity.

## Required external inputs

These inputs are deliberately absent from Git:

- TLS certificate, chain, and private key material supplied from Doppler.
- The `caddy-sync` SSH private keys, peer public keys, and `known_hosts` trust.
  The repository contains the forced-command template, not key material.
- Apprise API configuration and credentials owned by `homelab-notification`.
- Network and firewall configuration owned by `homelab-network`.

Provision these inputs through their owning systems. Do not add secrets or
private keys to a production manifest.

## Inventory reconciliation

The bounded dual-node inventory on 2026-08-24 proved the installed
`pihole.conf` on both nodes matches the repository SHA-256. The previously
accepted `pihole-local-zone.conf` identity remains identical across both nodes.
Both required fragments are recorded in the accepted-live, production, and
canonical reproducibility inventories.

That inventory also proved identical package sets, Pi-hole application and FTL
identities, identical active lighttpd trees, reciprocal synchronization keys,
and reciprocal Ed25519 host trust. The raw bounded evidence remains under the
workstation `/tmp` path reported with the reconciliation; the durable identity
record is `Caddy/manifests/reproducibility-production.yaml`.

Private keys, TLS private-key bytes, environment secrets, and notification
credentials were neither read nor retained. Restoring those external inputs
from their owning systems remains part of a rebuild.

## Recovery acceptance boundary

No current entrypoint performs a complete clean-node installation or disaster
recovery. The inventories above identify required state; they do not define an
executable ordering for packages, Pi-hole application state, cross-repository
configuration, secrets, trust, service activation, or HA convergence.

Do not treat `install-caddy-ha.sh` as a complete recovery tool. It installs part
of the repository-owned filesystem and identity state only. A recovery claim
requires exact installed hashes, active services and timers, matching immutable
releases, protocol-v2 synchronization, durable notifications, dual-stack DNS
and trusted HTTPS, and settled Node A MASTER and Node B BACKUP ownership.

Never restart or reload both HA nodes together.
