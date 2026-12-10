# Future complete-installation project prompt

Resume from the accepted Caddy/DNS production architecture documented in
`Caddy/docs/caddy_plan-v1.1.md`. This task plans a reproducible clean-node
installation. It does not authorize implementation, node contact, production
mutation, or a Caddy deployment successor.

## Objective

Define an ordered, idempotent installation and configuration contract that can
reproduce the accepted dual-node Caddy/DNS environment from a clean compatible
operating-system baseline. Do not build an installer until the operator accepts
the dependency map and ownership model.

## Required discovery

Start with the [rebuild inventory](REPRODUCIBILITY.md) and [partial installation tools](INSTALLATION.md#partial-repository-tools). Map each remaining input to its repository, package, Pi-hole, network, secret, generated, or runtime owner. Cover access, modes, service identities, TLS, reciprocal SSH trust, firewall rules, and the notification queue. Record which hostnames, addresses, roles, timers, VIPs, DNS records, and recovery inputs vary by node.

## Design requirements

Produce a decision-complete installation design that:

1. establishes prerequisites and external inputs before filesystem mutation;
2. installs and validates one standby node before changing the preferred node;
3. creates identities, directories, configuration, units, secrets, and trust in
   a deterministic order;
4. initializes immutable protocol-v2 publication, transfer, finalization,
   reconciliation, and activation without bypassing their contracts;
5. separates idempotent installation from production upgrades;
6. defines interruption recovery and reverse-order rollback at every mutation
   boundary;
7. preserves releases, notification queues, dead letters, and evidence unless a
   separately approved purge contract applies; and
8. defines safe uninstall from the same lifecycle and ownership model.

Evaluate `Caddy/scripts/install-caddy-ha.sh` against the accepted design and
recommend one disposition: replace it, absorb its safe primitives into the new
implementation, or retire it. Do not assume that its current bootstrap behavior
is the future interface.

## Validation design

Qualify recovery against the recorded Debian 12 arm64 and Raspberry Pi
platform before any HA-node use. Qualify a Debian 13 migration separately. The future implementation must prove:

- exact repository and accepted-live hashes;
- package and Pi-hole application prerequisites;
- users, groups, ownership, modes, and systemd dependencies;
- successful service, path, and timer behavior;
- protocol-v2 publication and synchronization;
- trusted IPv4 and IPv6 DNS and HTTPS service;
- Node A preferred MASTER ownership of all four VIPs;
- Node B BACKUP ownership of zero VIPs;
- durable notification enqueue, retry, and recovery; and
- zero unexpected residue after rollback, interrupted installation, and
  uninstall tests.

Use causal production-path tests for installation, activation, rollback, and
recovery. Do not treat emitted labels, prewritten fixture results, or current
production state as proof of a clean installation.

## Required deliverables

Stop after producing:

- the complete dependency and ownership inventory;
- the shared and node-specific input schema;
- the ordered installation and configuration lifecycle;
- the upgrade, interruption-recovery, rollback, and uninstall contracts;
- the proposed installer interface and disposition of
  `install-caddy-ha.sh`;
- the clean-environment test and acceptance design; and
- explicit implementation and live-authorization boundaries.

Do not write the installer, contact either HA node, register a deployment
successor, or mutate production during this planning project.
