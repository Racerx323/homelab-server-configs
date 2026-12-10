# Durable Apprise delivery

The HA nodes use one Caddy-owned, persistent local queue for Caddy
synchronization failures and Keepalived state notifications. Producers enqueue
bounded records and return without contacting Apprise. Notification delivery
never participates in VRRP, Caddy, lsyncd, reconciliation, or health decisions.

## Alert content contract

Production producers use one bounded multiline plain-text layout. The enqueue
helper adds the Apprise severity icon and node identity, then validates the
complete title and body before writing the queue record. Dense pipe-delimited
bodies are prohibited.

| Field | Contract |
| --- | --- |
| Severity | `🚨` failure, `⚠️` warning, `ℹ️` information, or `✅` success/recovery |
| Application | DNS, Proxy, Replication, or Notification Delivery |
| Node | Short hostname and FQDN obtained by the enqueue helper |
| Component and check | Exact service, worker, listener, endpoint, or ownership check |
| Event and state | Failure, transition, failover, recovery, quarantine, retry, or dead-letter, plus the bounded state transition |
| Impact | Serving, ownership, replication, or delivery effect |
| Failure class | Bounded classification such as service inactive, timeout, answer mismatch, TLS failure, HTTP status, listener mismatch, manifest rejection, or ownership mismatch |
| Network and HA context | Relevant address family, endpoint, port, VRRP state, VIP effect, and peer role |
| Status and timing | Bounded command or protocol status, first observation, duration, attempt, or next retry when available |
| Correlation | Stable episode or event identity |
| Evidence and first check | Journald unit/tag or runbook pointer and one safe starting command |

Keepalived supplies the authoritative tracking-script exit or signal result.
The notifier combines that result with cursor-bounded daemon journal evidence
when the evidence identifies a component. It reports a conservative coupled
eligibility failure when the journal cannot distinguish DNS from Caddy; it does
not reuse stale helper snapshots or rerun a probe. Pi-hole/lighttpd monitoring
identifies Proxy backend failures and states that VRRP ownership did not
change. Replication workers identify lsyncd, reconciliation, synchronization
health, or certificate-expiry failures.

The notification-delivery worker records retry, dead-letter, and queue health
events in journald. It does not enqueue an alert about its own delivery failure
because that would recurse through the failed channel.

Alerts exclude secrets, environment dumps, complete HTTP responses, unbounded
journal text, and raw command output. Journald and retained transaction
evidence hold the detailed diagnostic data.

The rendered notification uses this structure:

```text
✅ [DNS] Recovery on j1-svpihole0

Summary
- Node: j1-svpihole0.local.theama.co
- Component: Keepalived PIHOLE_DUALSTACK
- Event: recovery
- State: BACKUP -> MASTER

Impact
Node owns all DNS and Proxy VIPs and serves both applications.

HA and network
- Local role: preferred-node-a
- Peer role: standby-node-b
- Shared VIPs: 4
- DNS: 10.1.0.55 and fd36:5aa8:6971:1::55
- Proxy: 10.1.0.56 and fd36:5aa8:6971:1::56

Details
- Check: ownership-state
- Failure class: none
- Status: keepalived_state=MASTER
- Observed: 2026-08-18T22:15:40Z
- Correlation: bounded-event-id

Next step
- Evidence: journalctl -u keepalived.service -t keepalived-notify
- First check: systemctl status keepalived.service
```

Sections with no meaningful value are omitted rather than rendered as
`not applicable`. Values remain bounded and validated before enqueue. The
layout is plain text so it remains readable across Apprise targets without
depending on target-specific Markdown.

## Accepted notification standardization

Notification standardization is accepted through Actions 35al and 35am. Git
history identifies the exact legacy `[Failover Alert] Pi-hole DNS Cluster`
title and message bodies in notifier revisions `e9fe1bc` and `6063aa3`.
Revision `192b1e1` retired that formatter. Action 35al installed and accepted
the current notifier on both nodes and found no legacy producer or queued
record. Action 35am found no producer, request, replay, or template on the
Apprise API host. The observed legacy notifications are consequently
historical deliveries from the retired notifier, not evidence of a current
second production path.

The accepted producer retains bounded, crash-safe acknowledged and pending
state, reports the actual `previous -> current` transition, and reserves
`unknown` for a proven first observation. Authorized deployment transactions
provide a bounded planned-maintenance context for intentional Keepalived stops
and restarts without affecting VRRP eligibility, source-service success,
delivery, or deduplication. The enqueue helper renders every structured
producer through the shared multiline formatter and preserves the four
severity emojis: `🚨` failure, `⚠️` warning, `ℹ️` information, and `✅` success
or recovery.

## Ownership and paths

| Item | Owner | Path |
| --- | --- | --- |
| Queue schema and enqueue helper | Caddy | `/usr/local/libexec/caddy-apprise-enqueue` |
| Delivery worker | Caddy | `/usr/local/libexec/caddy-apprise-delivery-worker` |
| Persistent queue | Caddy systemd subsystem, runtime user `pi` | `/var/lib/caddy-apprise-queue` |
| Runtime lock and bounded response capture | Caddy systemd subsystem | `/run/caddy-apprise` |
| Keepalived transition producer | `homelab-server-configs/Keepalived` | `/usr/local/bin/keepalived-notify.sh` |
| Endpoint | Operator infrastructure | `http://10.1.3.83:8000/notify/apprise` |

The endpoint remains an IP literal so delivery does not depend on DNS. Queue
directories are `pi:pi:0700`; records are regular, non-symlink files with mode
`0600`. Pending, inflight, delivered-receipt, and dead-letter state survives a
reboot beneath `/var/lib`.

Keepalived transition acknowledgement state is separate from the delivery
queue. `/var/lib/caddy-serving-health/keepalived-notify` is `pi:pi:0700` and
must contain the node's regular `PIHOLE_DUALSTACK.state` file as `pi:pi:0600`.
After the notifier has run it may also contain its regular, zero-length
`PIHOLE_DUALSTACK.lock` as `pi:pi:0600`. A pending transition is valid only
inside the notifier's bounded retry protocol; deployment and controlled-failure
preflight requires a quiescent state and therefore rejects it, along with any
unknown entry, symlink, malformed state, or metadata mismatch.

Controlled serving-failure acceptance keeps notification evidence distinct
from daemon and service evidence. Both captures begin after the same fresh
journal cursor, but notification records are selected by notifier/queue
identifiers while tracking-script and service transitions are selected by
their systemd units. A notification record cannot substitute for a missing
Keepalived or service record, and a fixed test transcript cannot satisfy either
contract.

## Delivery contract

Records use `caddy-apprise-queue/v1` and contain a stable event ID, source,
host, severity, UTC creation time, epoch creation time, retry state, and the
bounded Apprise payload. Producers reject malformed UTF-8, control characters,
oversized values, secret-like content, unsafe keys, unsafe paths, and schema
drift before an atomic same-filesystem link publishes a pending record.

The worker holds an exclusive runtime lock, processes the oldest eligible
record first, and is activated by both a path and persistent timer. Failures
use bounded exponential backoff with deterministic jitter. The eighth failed
attempt moves the complete record to the protected dead-letter directory.
Every transition is summarized in journald without response bodies or secrets.

Delivery is at least once. A record interrupted before a request remains
pending. A record interrupted during a request is requeued after reboot. A
durable receipt prevents another request after local acknowledgement. A crash
after Apprise accepted the request but before the receipt was committed is an
unavoidable distributed-systems ambiguity: the worker retries with the same
`Idempotency-Key`, but duplicate suppression at that boundary depends on the
endpoint honoring that key.

The worker accepts only schema `caddy-apprise-queue/v1`. An upgrade that changes
record fields, path layout, service identity, or retry semantics requires an
explicit compatibility step for pending, inflight, receipt, and dead-letter
records. The installer must not reinterpret an older record as a current one.

The repository has no supported administrator command for replay or purge.
Operators may inspect bounded metadata. A future replay tool must validate the
complete record, preserve the event ID, record the disposition in journald,
and publish the replay atomically. Manual JSON edits are unsupported.

Receipt retention and disk-capacity limits need an operator policy before this
client becomes a generic package. Until then, monitor filesystem capacity and
record counts. A full filesystem can prevent enqueue, retry-state updates, or
receipt creation. Producers report local enqueue failure without changing the
source service's health result.

## Operations

```bash
systemctl status caddy-apprise-worker.path caddy-apprise-worker.timer
systemctl start caddy-apprise-worker.service
journalctl -t caddy-apprise-queue -t caddy-apprise-worker --since today
find /var/lib/caddy-apprise-queue -maxdepth 2 -type f -printf '%M %u:%g %p\n'
df -h /var/lib/caddy-apprise-queue
```

Do not edit queued JSON in place. Resolve the delivery cause, then start the
worker. Dead-letter replay is an explicit operator disposition: validate the
record against the current schema, reset retry state through a separately
reviewed tool or transaction, and atomically return it to `pending`. Never
delete a failed record merely to clear an alert.

Uninstallation removes programs and units but preserves
`/var/lib/caddy-apprise-queue` by default so undelivered evidence is not lost.
Purging it is a separate destructive operator decision.

The accepted Caddy installer owns this client installation. The planned
generic package in `homelab-notification` must provide independent install,
upgrade, inspect, replay, uninstall, and destructive-purge commands before the
Caddy/DNS deployment can pin and consume it.

## Web monitor family results

The revised repository monitor reports `ipv4`, `ipv6`, or `dual-stack` failure
scope and includes both results in notification status and the journal, for
example `IPv4=http-503 IPv6=http-503`. Results distinguish `healthy`,
`http-NNN`, `connection-error`, `tls-error`, `timeout`, `redirect-error`,
`unexpected-terminal`, `invalid-result`, and other bounded `curl-error-N`
values. Service failure uses `not-probed`; Caddy inactivity still defers to
serving-health monitoring. No raw curl error or redirect URL is sent.

One failure and one recovery remain correlated per episode; changing family
results during an episode are visible in the journal without duplicate
failure alerts. Results in a retried enqueue describe that attempt, not a
persisted original probe snapshot. Historical logs from the older monitor can say
`ipv4-path` when both families fail. Both nodes now use independent family
classification; compare installed hashes with the accepted-live registry when
checking drift. This remains notification-only.

See [the governing authentication contract](caddy_plan-v1.1.md#authentication-availability-contract)
for the accepted policy and [Pi-hole login validation](APPLICATION_ONBOARDING.md#pi-hole-login-validation)
for the test procedure.
