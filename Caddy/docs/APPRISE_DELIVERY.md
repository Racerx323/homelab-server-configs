# Durable Apprise delivery

The HA nodes use one Caddy-owned, persistent local queue for Caddy
synchronization failures and Keepalived state notifications. Producers enqueue
bounded records and return without contacting Apprise. Notification delivery
never participates in VRRP, Caddy, lsyncd, reconciliation, or health decisions.

## Alert content contract

The [alert content contract](ALERT_CONTENT.md) defines the fields, layout, and size boundaries.

Keepalived supplies the authoritative tracking-script exit or signal result.
The notifier combines that result with cursor-bounded daemon journal evidence
when the evidence identifies a component. It reports a conservative coupled
eligibility failure when the journal cannot distinguish DNS from Caddy; it does
not reuse stale helper snapshots or rerun a probe. Pi-hole/lighttpd monitoring
identifies Proxy backend failures and states that VRRP ownership did not
change. Replication workers identify lsyncd, reconciliation, synchronization
health, or certificate-expiry failures.

With the dual certificate check installed, the failure producer reads
the checker exit status from systemd. The alert distinguishes the proxy
leaf from the Apprise backend and reports the expiry band or failure.
If the status is unavailable, inspect the service journal. Shared
Apprise outages can delay delivery. Preserve the queue for recovery.

The notification-delivery worker records retry, dead-letter, and queue health
events in journald. It does not enqueue an alert about its own delivery failure
because that would recurse through the failed channel.

## Accepted notification standardization

Older deliveries titled `[Failover Alert] Pi-hole DNS Cluster` used the formatter retired in revision `192b1e1`. The accepted checks on both nodes and the Apprise host found no current producer or replay path for that format. See the [terminal history](../HISTORY.md#action-35-terminal-index) for the 35al and 35am archives.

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
| Runtime lock and eligibility list | Caddy systemd subsystem | `/run/caddy-apprise` |
| Keepalived transition producer | `homelab-server-configs/Keepalived` | `/usr/local/bin/keepalived-notify.sh` |
| Installed endpoint | Operator infrastructure | `http://10.1.3.83:8000/notify/apprise` |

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

Both worker versions serialize delivery and process eligible records oldest
first. The path unit and timer drive the queue. A local receipt does not
prove provider delivery or human acknowledgement.

### Installed baseline

The accepted worker retries interrupted requests and treats a successful
curl exit as delivery. This can duplicate a partially delivered event or
record a redirect as success. Do not restart it as a diagnostic step with
unresolved work. The event ID alone provides no server deduplication guarantee.

### Candidate routing

Offline only. Production still uses the [installed baseline](#installed-baseline).
For a replacement host use the accepted script pins until a coordinated
cutover is approved. Never install only one of the notifier, enqueue helper
and worker. The new source value is incompatible with the earlier worker.

| Event source | Sole submission route | Acceptance |
| --- | --- | --- |
| `caddy-certificate` | Named Mailgun account via authenticated SMTP with mandatory verified STARTTLS | msmtp reports success |
| `keepalived`, `pihole-web`, `caddy-sync` | Verified HTTPS to the backend hostname pinned to 10.1.3.83 on 8443 | Completed transfer and HTTP 200 |

The certificate failure hook selects the source from the exact service unit
before formatting. Even an unreadable result or a failure of both certificates
uses direct email. An SMTP error or timeout goes to review. No second route
is tried. The remaining alerts bypass the VIP and both serving processes.
Both routes share local storage and the worker. Mail also needs DNS and
external provider access. A later healthy check does not prove receipt.

#### Candidate installation inputs

1. Keep the [Pi-hole mail profile](../../msmtp/docs/PIHOLE.md), explicit
   Mailgun selection and protected secret lookup. Verify DNS, time, trust,
   outbound SMTP 587 and the worker's effective access as `pi` under its
   existing unit restrictions. Confirm the system account points to the
   approved Mailgun host. Do not change default mail, aliases or group access.
2. Provision `/etc/caddy-alerts` as root:pi 0750 and two regular root:pi
   0640 files without symlinks, extra links, ACL grants or writable parents.
   `certificate.to` contains one approved external mailbox, with no display
   name or alias. `backend.header` contains one Authorization header using
   Basic authentication for this node's worker. Treat it as a password.
   Restore from approved custody on a rebuild. Never put either value in
   a release, journal, queue record, process argument or test receipt.
3. Follow the [backend identity contract](https://github.com/Racerx323/homelab-notification/blob/main/apprise-api/docs/CONFIGURATION.md#candidate-ha-authentication)
   for the separate edge credential. Verify one trusted header import per
   node before activation. Confirm the credential for the other node fails.
   Require negative tests and downstream header stripping before cutover.
4. Check [the registered proposal](../proposals/20-apprise.caddy), effective
   worker, both notifier and enqueue identities, network policy and queue
   state against the reviewed change. Keep the installed HTTP route available
   until acceptance. No automatic downgrade or replay.

### W-059 offline candidate

The [worker](../scripts/caddy-apprise-delivery-worker.sh) flushes the claim
before transmission and commits a local receipt before removing the claim.
Verify coreutils `sync` on the queue files and directories as the service
identity. Journal entries distinguish relay or API acceptance from receipt
commit. Neither establishes provider delivery.

| Observation | Decision |
| --- | --- |
| Direct HTTPS connection failed, curl 7 and HTTP 000 | Retry with the same event ID and bounded backoff. Dead-letter the eighth failed connection. |
| Redirect, rejection, partial response, timeout, SMTP failure or other uncertainty | Hold the complete event in dead letter for review. |
| Interrupted inflight event | Reconcile a matching receipt. Hold if absent. Stop on conflicting evidence. |

Compare event ID and time with submission, provider and destination evidence.
Never retry an entire route to fill a missing destination. Keep new events
distinct. Monitor worker and dead-letter health independently.

### Upgrade and recovery

Before any approved change, verify the installed version on each node.
Quiesce the old worker and both activation paths within the approved
window. Inventory all four directories and producer pending state.
Old pending records may already have been submitted, even with attempt
zero after crash recovery. Require an empty pending and inflight set at
handoff or stop for an individually reviewed migration. Do not drain by
sending, delete evidence or mix worker versions on the same queue.
Preserve existing receipts and dead letters. Check disk space, ownership,
writable paths and the direct network route before enabling the candidate.

Use [accepted script recovery](REPRODUCIBILITY.md#restore-accepted-script-versions)
for a production rebuild until acceptance. Default source includes the
candidate. Before rollback, reconcile every new claim with activation
stopped. Never let the old worker auto-requeue an ambiguous event.
Verify path and timer health, queue counts and independent alert coverage
after a change. Escalate unresolved holds outside this queue.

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
journalctl -t caddy-apprise-queue -t caddy-apprise-worker --since today
find /var/lib/caddy-apprise-queue -maxdepth 2 -type f -printf '%M %u:%g %p\n'
df -h /var/lib/caddy-apprise-queue
```

Do not edit queued JSON in place. Preserve failed records and obtain a
reviewed recovery decision before any replay. Starting the worker can send
real notifications.

Uninstallation removes programs and units but preserves
`/var/lib/caddy-apprise-queue` by default so undelivered evidence is not lost.
Purging it is a separate destructive operator decision.

The accepted Caddy installer owns this client installation. The planned
generic package in `homelab-notification` must provide independent install,
upgrade, inspect, replay, uninstall, and destructive-purge commands before the
Caddy/DNS deployment can pin and consume it.

## Web monitor family results

See [Web monitor family results](TROUBLESHOOTING.md#web-monitor-family-results) to interpret IPv4 and IPv6 outcomes, correlate retries, and distinguish older journal entries.
