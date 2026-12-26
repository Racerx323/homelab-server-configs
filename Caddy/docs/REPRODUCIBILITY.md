# Caddy HA reproducibility boundary

This document identifies what can be rebuilt from source control and what must
be supplied or captured separately. It does not claim that unobserved runtime
state matches a repository file.

## Repository-owned exact state

The current Caddy HA layer is defined by these contracts:

- `Caddy/manifests/production-artifacts.tsv` records accepted deployed
  identities for both nodes.
- `Caddy/manifests/caddy-release-source.tsv` pins every repository-owned file in the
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

### Restore accepted script versions

From a checkout containing the commits in
[accepted-script-sources.tsv](../manifests/accepted-script-sources.tsv), stage
the scripts into a disposable root. Run from the server-configs repository:

```bash
restore_root=$(mktemp -d)
Caddy/scripts/install-caddy-ha.sh --node node-a --root "$restore_root" \
    --component scripts --accepted-scripts
```

Repeat with a separate root for Node B. Both nodes require the persistent
isolated validator and current reconciler. Confirm both hashes against
the role inventory. The installed finalizer still validates directly.

The installer resolves each historical
Git object and checks its bytes against the role’s accepted installed digest
before writing. The lifecycle registry supplies its installed name and mode.
For a complete accepted bootstrap, select `--component all` with
`--accepted-scripts`. This restores the matching certificate timer
service alongside its checker. A scripts-only restore leaves units alone.
Default bootstrap uses working-tree scripts and units. For a populated bootstrap root,
pass the same `--accepted-scripts` flag to `validate-caddy-ha.sh` for readback.
An exported tree or shallow clone may lack the required Git objects.

### Private administration

Install the [Caddyfile](../configs/caddy/Caddyfile) and [reload drop-in](../systemd/caddy.service.d/private-admin.conf) together before first start. Reload systemd, start Caddy and check that /run/caddy-admin is owned by caddy:caddy with mode 0700. Confirm the running socket reports the private address, TCP 2019 is absent, caddy can administer and nobody and caddy-sync cannot. Verify a service reload and both address families. Repeat after restart.

For an older TCP release, stop before a unit-only refresh. Follow the [coordinated transition](APPRISE_DELIVERY.md) with the current listener for the first reload. Preserve the private listener and its matching drop-in during later recovery. Keep persistence disabled.

## Package-owned state

Debian packages own the base Caddy, lighttpd, Keepalived, and Unbound units and
application trees. The Pi-hole application manages Pi-hole core, web, and FTL.
This repository owns only the listed drop-ins and HA-specific files. Restore
package-owned files from their packages and Pi-hole-owned files through the
Pi-hole application; do not copy either class into this repository.

The retained platform inventory is Debian 12 on arm64. Package versions in
`reproducibility-production.yaml` originate from the identical August 24 captures.
The December 10 paired observation verified the installed Caddy package, CLI
build and running executable on each node. See the dated reconciliation in
the manifest for their identities. Other package rows retain their capture dates. The
current complete-package digest and equality across nodes remain unknown.
Pi-hole manages FTL separately from Debian packages.

### Determine the installed Caddy version

During an approved observation, run these read-only commands locally on each
node. Record the hostname and UTC time with the results.

```bash
hostname
date -u
dpkg-query -W -f='${Version}\n' caddy
/usr/bin/caddy version
systemctl show --property=MainPID --value caddy.service
```

The package revision, installed CLI build and running service answer different
questions. To verify which executable the service is using, read its positive
`MainPID`, compare the SHA-256 of `/proc/<MainPID>/exe` with
`/usr/bin/caddy`, and confirm the PID is still current after the comparison.
Record a missing PID, denied read, or mismatch explicitly. A package update
can leave an older process running.

Use each environment’s installed binary for configuration and behavior tests.
Record the fixture version with its results. When reproducing a production
issue, select the observed node build and confirm its identity inside the fixture.
After a fleet update, reconcile the dated package and per-node observations in
`reproducibility-production.yaml` and `current-live-state.tsv` through the
existing deployment lifecycle, including dependent manifest digests. Keep
earlier receipts tied to the versions that produced them.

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
- A separate [weekly verifier](APPLICATION_ONBOARDING.md#apprise-weekly-sender)
  on each proxy. Restore it from approved custody before loading the edge.
  If unavailable, stop for coordinated credential recovery. Release replication
  and rollback cannot restore this file.
- The [supervision verifier and node-specific edge header](INSTALLATION.md#weekly-edge-prerequisite)
  on both proxies. Restore them separately from the replicated fragment.
- Apprise API configuration and credentials owned by `homelab-notification`.
- Network and firewall configuration owned by `homelab-network`.

Provision these inputs through their owning systems. Do not add secrets or
private keys to a production manifest.

## Inventory reconciliation

The bounded dual-node inventory on 2026-08-24 proved the installed
`pihole.conf` on both nodes matches the repository SHA-256. On December 7 the DNS owner recorded the new local-zone digest after the
paired Nautobot DNS gate. Use the DNS commit in the reproducibility manifest
for the zone fragment when reconstructing that acceptance.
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

The December 10 offline rehearsal restored both roles in separate disposable
Debian 12 containers and validated the Caddy configuration with synthetic TLS.
The fixture supplied amd64 packages and Caddy 2.11.4. Recovery of the recorded
arm64 package and Pi-hole versions, the transformed lighttpd tree, private
trust material, and a working pair with the accepted release remains open.
The [work ledger](../../changes/2026-12-10-caddy-cleanup/WORK.md) records the
scope of the rehearsal.

Never restart or reload both HA nodes together.
