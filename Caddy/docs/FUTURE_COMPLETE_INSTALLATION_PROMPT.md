# Future complete-installation project prompt

Design a clean replacement for the [accepted Caddy/DNS pair](caddy_plan-v1.1.md).
Stop at design review. Do not implement, contact nodes, register a successor
or change production.

## Required discovery

Start with the [installation owners and partial tools](INSTALLATION.md)
and [rebuild inventory](REPRODUCIBILITY.md). Identify each missing input,
its owner and recovery method. Separate shared inputs from node-specific
names, roles, addresses, VIPs, records, timers and recovery data. Include
Pi-hole prerequisites, service identities, modes, TLS, reciprocal SSH trust,
firewall access and the notification queue.

## Design requirements

1. Verify prerequisites and external inputs before writing. Define a
   deterministic order for identities, directories, configuration, units,
   secrets and trust. Explain how repeated installation converges.
2. Build and validate the standby before touching the preferred node.
   Preserve [protocol-v2 publication through activation](PROTOCOL_V2_RELEASE_LIFECYCLE.md).
   Keep upgrades and routine application changes separate.
3. For each mutation define interruption recovery and reverse rollback.
   Derive uninstall from the same ownership map. Preserve releases, queues,
   dead letters and evidence unless separately approved for disposal.
4. Review which primitives of `install-caddy-ha.sh` to reuse, replace or
   retire. Its bootstrap behavior does not define the future interface.

## Validation design

Prove the [installation acceptance criteria](INSTALLATION.md#installation-acceptance-boundary)
from clean Debian 12 ARM64 Raspberry Pi inputs, including exact source and
accepted-live hashes, systemd dependencies, durable retry and recovery.
Exercise actual installation, activation, interruption, rollback and uninstall.
Check for unexpected residue. Current production state and simulated success
cannot establish recovery. Qualify Debian 13 separately before migration.

## Required deliverables

Return the ownership map, shared and per-node schema, ordered lifecycle,
upgrade and recovery contracts, installer disposition, clean-environment
test plan and separate implementation and live approval boundaries.
