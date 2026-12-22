# HA Caddy governing plan

## Current status

The dual-node Caddy service is accepted in production. Deployment-window state
and any defined operation are recorded in `deployment-streams.tsv` and
`deployable-successor.tsv`; terminal history belongs in `HISTORY.md` and tags.

Node A is the preferred owner. Node B is standby. Both nodes run the same
accepted immutable Caddy release and the same serving-health policy. The
current semantic state is recorded in `current-live-state.tsv`; exact deployed
hashes are recorded in `accepted-live-artifacts.tsv` and
`production-artifacts.tsv`.

No live work is authorized by this document. A future mutation requires one
defined operation, production-path validation, an exact outer-runner SHA-256,
and operator authorization.

## Ownership

| Area | Repository |
| --- | --- |
| Caddy configuration, release tools, systemd units, notification client | `homelab-server-configs` |
| Pi-hole and Unbound | `homelab-dns` |
| Keepalived, DNS health probe, transition producer | `homelab-server-configs/Keepalived` |
| Network-controller configuration | `homelab-network` |
| Generic future durable Apprise framework | `homelab-notification` |

The Caddy installer must not overwrite Keepalived, Pi-hole, or Unbound sources.
Cross-repository deployment operations pin exact reviewed files from their
owning repositories.

## Nodes and addresses

| Role | Host | IPv4 | IPv6 |
| --- | --- | --- | --- |
| Preferred node A | `j1-svpihole0` | `10.1.0.53` | `fd36:5aa8:6971:1::53` |
| Standby node B | `j1-svpihole00` | `10.1.0.54` | `fd36:5aa8:6971:1::54` |
| Shared DNS | `pihole.local.theama.co` | `10.1.0.55` | `fd36:5aa8:6971:1::55` |
| Shared Proxy | `proxy.local.theama.co` | `10.1.0.56` | `fd36:5aa8:6971:1::56` |

`pihole-admin.local.theama.co` resolves to the shared Proxy VIP. The node names
remain available for node-specific administration and health checks.

## Coupled ownership

Keepalived owns four VIPs in one `PIHOLE_DUALSTACK` sync group. The DNS VIPs
remain in `virtual_ipaddress`; the Proxy VIPs remain in
`virtual_ipaddress_excluded`. Excluded affects VRRP advertisement encoding, not
ownership. The sync group still adds and removes all four addresses together.

Node A should converge to IPv4 and IPv6 MASTER with four VIPs. Node B should
converge to BACKUP with zero VIPs. The design rejects split ownership,
simultaneous ownership, one-family ownership, and an owner that cannot serve
DNS or trusted HTTPS.

Keepalived uses:

- `check-dns.sh` for Pi-hole FTL and Unbound serving health.
- `check-caddy.sh` for trusted Caddy HTTPS serving health.

Both scripts run under their configured `keepalived_script` identities. They
fit inside the two-second timeout and terminate with their child processes when
Keepalived sends SIGTERM. Keepalived's exit and signal observation controls
eligibility. Status publication remains best effort.

## Service boundaries

Pi-hole FTL accepts client DNS. Unbound provides recursive resolution and the
internal authoritative zone. lighttpd serves the node-local Pi-hole web
backend. Caddy terminates TLS and proxies web requests. Keepalived assigns the
shared DNS and Proxy addresses.

The Pi-hole/lighttpd monitor runs from a systemd timer. It checks both node
families through Caddy and reports Proxy backend failure and recovery. It never
changes VRRP eligibility.

Caddy uses active reverse-proxy health checks for the sole local Pi-hole web
backend. Passive exclusion is disabled, and the upstream HTTP transport uses
`keepalive off`. The backend check and the node `/healthz` endpoint serve different
purposes: Caddy selects a backend with the first; Keepalived tests the public
node serving path with the second.

## Caddy release contract

`/etc/caddy/current` selects one immutable protocol-v2 release. Each release
contains its payload manifest, release identity, configuration, and protected
TLS material. Caddy starts with:

```text
/usr/bin/caddy run --environ --config /etc/caddy/current/Caddyfile --adapter caddyfile
```

The TLS inventory includes `leaf.pem`, `intermediates.pem`, `fullchain.pem`,
`privkey.pem`, and `certificate-manifest.json`. Configuration-only releases
preserve that inventory. The monitored leaf and the first certificate in the
serving full chain must match. Release acceptance runs the certificate-expiry
service on the selected release, standby first; timer activation alone is
insufficient.

The accepted payload manifest hashes and selected revisions belong in
[`accepted-live-artifacts.tsv`](../manifests/accepted-live-artifacts.tsv) and
[`current-live-state.tsv`](../manifests/current-live-state.tsv).
The [release-source manifest](../manifests/caddy-release-source.tsv) lists every
repository-owned release member, its path and digest, and the accepted payload
to which it belongs. TLS files remain outside Git.

## Publication and synchronization

Normal application onboarding uses primary-first activation. Prepare one
immutable child of the accepted release on Node A, with a fixed revision,
parent and payload manifest. Keep it outside the transport-visible outbound
namespace until Node A has validated, activated and checked that exact candidate.
Only then expose the same revision and bytes to managed lsyncd. Node B's receiver,
finalizer and reconciler independently validate and activate it; final checks
prove the new route and unchanged existing routes on both nodes. Primary activation
does not wait for secondary acceptance. HA completion and subsequent DNS activation
do require secondary convergence.

See the [implementation boundary](APPLICATION_ONBOARDING.md#implementation-boundary) for accepted staged publications and installed tool identities. The [protocol lifecycle](PROTOCOL_V2_RELEASE_LIFECYCLE.md) describes the default publisher interface.

The temporary primary/secondary revision difference is a bounded deployment state,
not completed HA acceptance. Node B must reject incompatible or drifted local state
without overwriting unrelated changes. If Node A passes but Node B cannot accept,
report primary accepted / secondary not accepted and retain each node's proven
release. Do not declare success or automatically undo a healthy primary solely
because secondary verification failed. Any further repair or restoration follows
the reviewed recovery scope. Node A failure before exposure restores its previous
release without sending the candidate to Node B.

Node B can publish with `--emergency` while it owns IPv4 and IPv6 and all four
VIPs. The reviewed emergency procedure must control normal transport and retain
the same manifest, validation, and reconciliation rules. The publisher checks
ownership; it does not stop or restart transport services.

The receiver rejects unsafe paths, symlinks, hard links, special files,
malformed manifests, incomplete markers, wrong source identities, and changed
payloads. The reconciler fails closed on same-parent conflicts and multiple
eligible targets. An exact replay of the active revision is validated against
the installed payload and consumed without reloading Caddy. A changed payload
under the same revision is rejected.

Accepted inventory is role-specific and recorded in `current-live-state.tsv`.
Incoming and quarantine namespaces must match their accepted empty state;
outbound may retain the exact accepted publication. Do not remove an accepted
publication merely to make outbound empty. Where the contract permits an empty
namespace, it may be absent or a protected empty directory; validation must
reject adjacent unsafe forms.

## Protocol-v2 services

| Component | Purpose |
| --- | --- |
| `caddy-lsyncd.service` | Managed release transport |
| `caddy-sync-reconcile.path` | Watches finalized incoming state |
| `caddy-sync-reconcile.service` | Validates and activates one release |
| `caddy-sync-health.timer` | Checks synchronization health |
| `caddy-cert-expiry.timer` | Checks certificate expiry |
| `caddy-sync-failure@.service` | Enqueues bounded replication failures |

The generic `lsyncd.service` remains masked. The managed Caddy unit owns the
transport configuration and runtime directory.

## Durable notification delivery

Producers write bounded `caddy-apprise-queue/v1` records through
`caddy-apprise-enqueue`. The enqueue helper publishes a record atomically under
`/var/lib/caddy-apprise-queue`. The path and persistent timer activate the
delivery worker. The worker retries with bounded backoff, records a local
receipt after acceptance, and moves an exhausted record to dead letter.

Delivery failure cannot change DNS, Caddy, Keepalived, lsyncd, or
reconciliation results. The installed worker may deliver more than once because a
crash can occur after the remote endpoint accepts a request and before the
worker commits its receipt.

Current notifications use one multiline plain-text format and the Apprise
severity icons. Keepalived notifications preserve the prior state. Authorized
transactions mark intentional stops as planned maintenance. See
`APPRISE_DELIVERY.md` for operations and security rules.

## Systemd persistence

Installable units and drop-ins are listed in `systemd-lifecycle.tsv`. The
installer enables the required paths and timers and leaves static services to
their trigger units. Validation checks enablement, active state where required,
unit identities, and the correct environment-file boundary.

The Pi-hole web worker runs as `pi:pi` with supplementary group `caddy-tls`.
Its unit grants write access to the persistent notification queue. Acceptance
requires a direct successful service invocation followed by a separate
timer-owned healthy invocation.

## Security and file modes

- Root owns system configuration and systemd units.
- `caddy-tls` grants bounded read access to protected Caddy environment and TLS
  material.
- `caddy-sync` owns protocol transport namespaces.
- Queue directories use `pi:pi:0700`; queue records use `0600`.
- Protocol namespace roots use the recorded `caddy-sync` ownership and
  protected modes.
- Runtime evidence uses unique `/tmp` roots with bounded UTF-8 files and no
  secrets.

Scripts reject unsafe roots, symlinks, special files, control characters,
oversized streams, malformed identities, and ambiguous state.

## Deployment transaction rules

The repository keeps one neutral transaction and one neutral outer runner. A
small operation specification supplies the selected intent. Independent
[registrations](DEPLOYMENT_LIFECYCLE.md#parallel-registration-and-selection)
may coexist with a held definition. The stream registry records execution
state per checkout. Serialize changes to the HA pair and refresh affected
candidates against each newly accepted baseline.

Platform installation, certificate repair and HA maintenance follow this order:

1. Verify repositories and the deployment stream.
2. Validate the accepted current-production baseline.
3. Validate Node B first; mutate and accept it if the operation changes it.
4. After standby acceptance, mutate and accept Node A if in scope.
5. Prove stable preferred ownership and continuous service.
6. Read back bounded evidence and remove exact temporary programs.

Rollback restores only nodes changed by the operation, in reverse mutation
order, preserving a previously accepted standby when it is outside scope.
Status 125 means mutation or recovery is ambiguous, or required evidence cannot
prove the final outcome. It must not be reported as successful acceptance.

Routine proxy-target onboarding follows the primary-first order in
[Publication and synchronization](#publication-and-synchronization) and the
[onboarding guide](APPLICATION_ONBOARDING.md#routine-release-sequence).
It does not inherit the certificate-repair transaction, historical deployment
checklists, or a timed human-login window. Keep release identity, TLS validation,
bounded convergence, existing-route checks and explicit recovery. Each blocking
check reports the node, check, expected value, observed value and stage. Application
login/WebSocket acceptance remains a separate onboarding completion check; operator
delay alone does not roll back an otherwise healthy release. Platform requalification
is required when the platform changes, rather than on each new proxy target.

Production-path tests execute the same outer and transaction state machines.
They may substitute bounded external commands, but those substitutes must
receive the exact emitted command and create observable causal effects. Tests
cannot fabricate transport, journal, status, mutation, rollback, acceptance,
or success evidence.

## Production manifests

| Manifest | Authority |
| --- | --- |
| `accepted-live-artifacts.tsv` | Accepted deployed hashes |
| `production-artifacts.tsv` | Repository-to-node mappings |
| `current-live-state.tsv` | Accepted semantic cluster state |
| `runtime-production.tsv` | Runtime lifecycle boundary |
| `caddy-release-source.tsv` | Accepted non-secret Caddy release sources |
| `serving-health-production.tsv` | Accepted serving-health files |
| `durable-apprise-production.tsv` | Accepted durable-notification files |
| `config-lifecycle.tsv` | Complete configuration classification |
| `deployable-successor.tsv` | Current successor state |

Lifecycle registries also cover manifests, scripts, systemd units, templates,
and tests.

## Validation

Run host profiles with explicit host-only flags:

```bash
Caddy/tests/run-focused.sh --profile current-repository-policies --phase host --container never
Caddy/tests/run-focused.sh --profile current-serving-health --phase host --container never
Caddy/tests/run-focused.sh --profile current-synchronization --phase host --container never
Caddy/tests/deployable-successor-policy.sh --check
```

Use one network-disabled Debian batch when a change depends on Debian tooling
or systemd behavior:

```bash
Caddy/tests/run-focused-container.sh --profiles current-repository-policies,current-serving-health,current-synchronization
```

The clean stream must reject `--authorization-ready`.

## Rollback invariants

- Keep one healthy owner throughout platform maintenance. Routine application
  onboarding follows the approved primary-first sequence and reports partial
  replication explicitly.
- Do not reload both nodes at once.
- Do not accept split-family or simultaneous ownership.
- Preserve the previous release until the new release passes acceptance.
- Restore exact files, modes, owners, enablement, and release selection.
- Prove final Node A MASTER and Node B BACKUP state after rollback.
- Keep delivery failure outside rollback and serving-health decisions.

## Active deviations

1. The installed Keepalived 2.2.7 parser mode does not provide a sound
   configuration acceptance check. The deployment validates exact source,
   script behavior, daemon-owned results, and bounded journals instead.
2. Proxy VIPs remain under `virtual_ipaddress_excluded` so ownership follows
   the coupled sync group without placing those addresses in VRRP adverts.
3. The installed worker can repeat a POST despite its stable event ID.
   The [offline candidate](APPRISE_DELIVERY.md#w-059-offline-candidate)
   holds ambiguous submissions for review. Deployment remains separate.
4. A generic durable notification framework is a separate planned project in
   `homelab-notification`. No Caddy/DNS adoption or migration is approved.
   Future planning must decide source ownership, version pinning, migration,
   and the disposition of the accepted Caddy/DNS implementation.

## Completed work and archive

Action 35 accepted coupled DNS and Caddy health, immutable publication,
standby-first installation, durable notifications, and controlled failure
behavior. It closed through accepted Action 35as on 2026-08-24. The Action 35
checkpoint is preserved by annotated tag
`caddy-action35as-terminal-2026-08-24`.

The controlled failure exercise proved that owner-node Caddy, Pi-hole FTL,
Unbound, and Keepalived failures cause coupled failover with bounded
dual-stack continuity; a lighttpd failure produces one failure and one
recovery notification without VIP movement; and equivalent standby-node
failures do not take ownership from a healthy preferred node. Every scenario
restored services, release state, ownership, queues, and temporary paths.

`Caddy/HISTORY.md` records terminal outcomes and available archive tags.
Use the [deployment lifecycle](DEPLOYMENT_LIFECYCLE.md#close-an-operation)
for retention requirements. Consumed Action 35 operations must not be
restored or rerun. Action 35 has no pending deployment successor.

## Authentication availability contract

Expected authentication rejection must preserve application availability and
permit retry according to the application's policy. Every authenticated web
interface must pass the rejection/retry gate in
[APPLICATION_ONBOARDING.md](APPLICATION_ONBOARDING.md) during onboarding and
relevant transport, health, or authentication changes. Login POSTs must not be
automatically replayed to mask transport errors. Web-monitor family results
remain notification-only and cannot change VRRP eligibility.

For the sole local Pi-hole backend, retain active health checks without a passive
exclusion interval and use `transport http { keepalive off }`. A failed request
must not impose a passive outage on subsequent login attempts. Review transport
and health policy for each new application; this Pi-hole choice is not a global
connection-reuse policy.

The web monitor reports IPv4 and IPv6 independently, including when both fail,
and distinguishes HTTP status, TLS, connection, timeout, redirect, and other
terminal failures. Keep one correlated failure/recovery episode without changing
VRRP eligibility.

[APPLICATION_ONBOARDING.md](APPLICATION_ONBOARDING.md#pi-hole-login-validation)
owns the Pi-hole validation procedure and secret-reference contract. Current
accepted identities belong in the manifests; acceptance results and archive tags
belong in [HISTORY.md](../HISTORY.md).

## Repository checkpoints and future work

The [checkpoint history](../HISTORY.md#repository-documentation-architecture-model-and-onboarding-checkpoints) records completion of the operator guides, LikeC4 model, and onboarding example. The [DNS record gate](APPLICATION_ONBOARDING.md#dns-record-gate) owns application forward records and the canonical proxy PTR. See the [stream registry](../manifests/deployment-streams.tsv) for current operation status.

### Future reverse-proxy fragment generator project

The next planned Caddy repository project begins from
[`FUTURE_REVERSE_PROXY_GENERATOR_PROMPT.md`](FUTURE_REVERSE_PROXY_GENERATOR_PROMPT.md).
It must define a deterministic noninteractive renderer, its reviewed input
schema, source-of-truth adapter, orchestration boundary, temporary-release
validation, lifecycle transitions, and authorization boundaries before
implementation begins.

The prompt owns the project definition. Current operator
documents and `Caddy/README.md` must not present the proposed generator as an
accepted capability. The planning project must not select a backend, change
DNS, contact a node, register a deployment successor, create an operation
specification, or publish a release.

### Future complete-installation project

The separately planned complete-installation project does not design or
authorize a clean-node installation. It must begin from
[`FUTURE_COMPLETE_INSTALLATION_PROMPT.md`](FUTURE_COMPLETE_INSTALLATION_PROMPT.md).
That prompt owns the future project definition. The current
operator documents, `Caddy/README.md`, `APPRISE_DELIVERY.md`, and
`REPRODUCIBILITY.md` must not link to it or present its proposed work as an
accepted production capability.

The future project remains definition-only until the operator accepts its
dependency map, ownership model, interfaces, tests, and authorization
boundaries. It is separate from the operator documentation, LikeC4, backend
onboarding, and generic durable-notification work.

### Independent durable-notification framework planning

The generic durable Apprise framework is unrelated to these Caddy
checkpoints. Its planning remains in
`homelab-notification/durable-apprise/PLANNING_PROMPT.md`. That project does not
assume migration or replacement of the accepted Caddy/DNS client. Any future
adoption must first decide repository ownership, version pinning, producer
integration, state compatibility, migration, rollback, and the disposition of
the current implementation.
