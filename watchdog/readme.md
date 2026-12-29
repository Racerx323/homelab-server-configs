# Watchdog fleet management

`watchdog/` owns the fleet watchdog configuration lifecycle in
`homelab-server-configs`: discovery, per-host policy, reviewed adoption,
configuration changes, recovery qualification and ongoing drift review.
This README is the governing component scope and safety contract. Record dated
observations and operation outcomes in [HISTORY.md](HISTORY.md).

The [J2 pilot](HISTORY.md) met its recovery prerequisite with a timing
exception. Fleet deployment and hardware-expiry attribution remain open.
No fleet installer exists. Do not replay the pilot.

## Ownership and inventory

Use the [server inventory](../inventory/README.md) for host membership and
host-specific differences. The existing `common_configuration.watchdog: true`
in [production defaults](../inventory/prod/groups/all.yaml) expresses desired
coverage. It does not prove deployment, select a backend, set a timeout or
approve a reset test. Do not turn this flag into an unconditional daemon install.

Fleet management must account for an existing systemd manager owner as well as
any separately installed watchdog daemon. Adopt or change each host only after
observing its device, driver, descriptor holder, effective settings and recovery
constraints. Do not install a second owner or overwrite working policy merely
because a service named `watchdog` is absent.

Keep these responsibilities separate:

- This component owns reusable watchdog configuration and its lifecycle.
- Inventory owns membership and host overrides; it must not contain raw evidence
  or secrets.
- Service repositories own service-specific readiness and acceptance. For the
  NTP pilot, [Phase 3 readiness](../../homelab-ntp/ntpsec/docs/PRODUCTION-READINESS.md)
  retains the recovery gate and shared-antenna constraints.
- Network, cluster and notification owners retain their existing authority.
  Watchdog automation must not change those systems implicitly.

A host may already have an active watchdog without being repository-managed.
Observed ownership, reviewed desired state, configuration adoption and proven
recovery are separate statuses.

## Required per-host record

Before implementation, define and validate a host policy containing:

| Field | Required distinction |
| --- | --- |
| Host and evidence | Inventory key, inspection date, accepted evidence hashes and scope |
| Device and driver | Observed identity; never assume every host has `/dev/watchdog0` |
| Existing owner | Descriptor holder, executable/service or manager identity, scan gaps |
| Effective policy | Runtime/reboot/kexec timeout and pretimeout behavior where supported |
| Configuration source | Vendor defaults, local overrides, precedence and unresolved inputs |
| Proposed management | Adopt observed policy, reviewed override or explicit exception; backend chosen per host |
| Recovery access | Independent console/media path, operator and maintenance boundary |
| Service dependencies | Peer availability, cluster/failover effects and shared power constraints |
| Acceptance | Required observation, controlled recovery test, boot-loop response and evidence |
| Restoration | Exact prior files/metadata, activation requirements and safe recovery sequence |

Do not populate missing values from another host. A vendor drop-in is an observed
input, not automatically an owned repository artifact. Keep reusable examples
separate from exact accepted configuration mirrors. Do not reconstruct a full
production file from an inspection that exported only selected assignments.

## Lifecycle and approval boundaries

1. **Inspect:** obtain a scoped, hash-bound non-mutating capture. Prefer effective
   settings and descriptor metadata; never open a watchdog device to identify it.
   Retain permission, process-race and namespace limitations.
2. **Define:** reconcile observed ownership with intended fleet policy. Qualify
   the installed platform's configuration/activation/restoration behavior before
   preparing deployment. Preserve vendor files; review any local override.
3. **Adopt or change one host:** bind exact inputs, preflight, mutation boundary,
   acceptance and restoration to separate execution approval. Prefer declarative,
   idempotent automation when implemented. Stop on conflicting ownership or
   unexplained drift. Repository-only adoption does not prove recovery.
4. **Qualify recovery:** prepare a separate controlled test only after independent
   recovery, peer service and shared power continuity are established. Define
   trigger, expected reset/recovery interval, stop conditions, interruption and
   boot-loop/manual-recovery handling. Preserve normal production service outside
   the approved maintenance boundary.
5. **Review fleet state:** record accepted configuration and ongoing observation
   responsibilities. Expand only to explicitly selected hosts; no inventory
   event, schedule or Boolean may trigger a reset or unreviewed deployment.

A live stage may combine steps only when its exact approved review explicitly
covers them. Passive inspection does not authorize feeding, device ioctl, service
or manager changes, reboot, failure injection or notifications. Routine resets
are not a substitute for monitoring or service-specific health acceptance.

## Repository layout

| Path | Purpose |
| --- | --- |
| `readme.md` | Governing scope, ownership and lifecycle contract |
| `HISTORY.md` | Dated observations, outcomes and next checkpoint |
| `docs/` | Proposed fleet policy/adoption and pilot recovery contracts |
| `configs/` | Reserved for reviewed configuration and accepted mirrors |
| `templates/` | Reserved for clearly identified reusable examples |
| `scripts/` | Read-only readiness inspection and guarded pilot recovery |

Keep raw receipts private. Preserve the [original outcomes](HISTORY.md)
and required recovery inputs under [repository policy](../AGENTS.md#repository-state-and-history).

## Policy and recovery design

The [fleet policy/adoption design](docs/FLEET-POLICY.md) proposes systemd hardware
watchdog ownership on qualified hosts, 60/120-second runtime/reboot settings for
qualification, and explicit function-based host exceptions. It explains why the
historical daemon install, load-reset thresholds, 15-second timeout and manual
sendmail symlink are not fleet defaults. No policy values have been deployed.

The [pilot contract](docs/PILOT-RECOVERY-CONTRACT.md) separates adoption,
service recovery and hardware attribution. Use the [evidence procedure](docs/PILOT-EVIDENCE-AND-RECOVERY.md)
for attended recovery and the [reset analysis](docs/PILOT-RESET-ATTRIBUTION.md)
for attribution limits. The [controlled-panic contract](docs/CONTROLLED-PANIC-REVIEW.md)
requires fresh scope and preflight for any new trial.

Offline qualification from this repository: `python3 -I -B watchdog/tests/test_recovery_readiness.py`.
Preparation/checking requires the sibling `homelab-ntp` checkout because the controller
reuses its repository-owned bounded transport, passive and ownership collectors.
The sealed archive includes and verifies every source input; target execution
imports no historical archive code and needs no repository checkout. No dependency
source was changed. Future fleet deployment automation remains pending.

The pilot observation and its limits are recorded in [HISTORY.md](HISTORY.md).
No fleet deployment, timeout change or recovery test is authorized by this README.
