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
If the status is unavailable, inspect the service journal. Certificate warnings use direct Mailgun email.
Apprise outages can delay other alerts. Preserve the queue for recovery.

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
| Installed endpoint | Operator infrastructure | `https://apprise-backend.local.theama.co:8443/notify/apprise` |

The worker pins the backend hostname to 10.1.3.83 and verifies TLS. Queue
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

### Installed routing

Restore the notifier, enqueue helper and worker together. The previous HTTP
worker can misclassify redirects and retry interrupted submissions. Never
give an unresolved claim to that worker.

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

1. Keep the [Pi-hole mail profile](../../msmtp/docs/PIHOLE.md), [existing local secret](../../msmtp/docs/msmtp-secrets-configuration.md#automated-setup), explicit
   Mailgun selection and protected secret lookup. Verify DNS, time, trust,
   outbound SMTP 587 and the worker's effective access as `pi` under its
   existing unit restrictions. Confirm the system account points to the
   approved Mailgun host. Do not change default mail, aliases or group access.
2. Provision `/etc/caddy-alerts` as root:pi 0750 and two regular root:pi
   0640 files without symlinks, extra links, ACL grants or writable parents.
   `certificate.to` contains one approved external mailbox, with no display
   name or alias. `backend.header` contains one Authorization header using
   Basic authentication for this node's worker. Treat it as a password.
   On loss regenerate both roles on the affected proxy and rotate the corresponding backend verifier pair under coordinated approval. Never put either value in
   a release, journal, queue record, process argument or test receipt.
3. Follow the [backend identity contract](https://github.com/Racerx323/homelab-notification/blob/main/apprise-api/docs/CONFIGURATION.md#candidate-ha-authentication)
   for the separate edge credential. Verify one trusted header import per
   node before activation. Confirm the credential for the other node fails.
   Require negative tests and downstream header stripping before cutover.
4. Check [the accepted route](../configs/caddy/conf.d/20-apprise.caddy), effective
   worker, both notifier and enqueue identities, network policy and queue
   state against the reviewed change. Keep port 8000 available pending Notification W-034. No automatic downgrade or replay.

### W-059 delivery handling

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

### Independent queue inspection

From a trusted console or SSH session on each proxy, run this read-only
check as root during handoff, after worker failure or restart, and whenever
an expected alert is missing. It works without Apprise or email. A nonzero
result requires review. A pending or inflight record may still be active.
Check the worker journal and corresponding receipt before classifying it.
Report a hold directly to the operator and keep the record intact.

```bash
set -eu
queue=/var/lib/caddy-apprise-queue
for unit in caddy-apprise-worker.path caddy-apprise-worker.timer; do
    systemctl is-active --quiet "$unit"
done
result=$(systemctl show caddy-apprise-worker.service -p Result --value)
printf 'worker=%s
' "$result"
held=0
for state in dead-letter inflight pending; do
    test -d "$queue/$state" && test ! -L "$queue/$state" || exit 1
    entries=$(find "$queue/$state" -mindepth 1 -maxdepth 1 -printf x)
    printf '%s=%d
' "$state" "${#entries}"
    if test -n "$entries"; then held=1; fi
done
test "$result" = success
test "$held" = 0 || exit 2
```

This is an attended check. It does not page anyone automatically.

### Upgrade and recovery

Before any approved change, verify the installed version on each node.
Quiesce the old worker and both activation paths within the approved
window. Inventory all four directories and producer pending state.
Old pending records may already have been submitted, even with attempt
zero after crash recovery. Require an empty pending and inflight set at
handoff or stop for an individually reviewed migration. Do not drain by
sending, delete evidence or mix worker versions on the same queue.
Preserve existing receipts and dead letters. Check disk space, ownership,
writable paths and the direct network route before enabling the worker.

Use [accepted script recovery](REPRODUCIBILITY.md#restore-accepted-script-versions)
for replacement nodes. Before rollback, reconcile every new claim with activation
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

### Private administration before credential activation

W-062 installed the [private admin drop-in](../systemd/caddy.service.d/private-admin.conf) and [Caddyfile](../configs/caddy/Caddyfile) together. Fresh installs need both before first start. Verify that systemd creates /run/caddy-admin as caddy:caddy 0700, authorized reload works and TCP 2019 is closed. Keep the socket through sender upgrades and recovery. Never restore TCP administration with protected workloads staged.

The following transition and its paired test apply only to the historical TCP baseline. For an existing service use the neutral platform transaction on the healthy non-owner first. A manager reload alone does not create the directory for an already running process. Arrange the protected directory before switching. Use the running listener for the first reload, then the private socket for subsequent reloads. Validate the candidate, test authorized administration and reject access as caddy-sync and nobody. Verify links, synchronization, restart, VIP continuity and client routes before the peer. Stop on drift or loss of service. Keep the private socket during rollback of any credential-bearing configuration. Before restoring any TCP listener, verify the reviewed baseline and obtain explicit disposition of weekly verifier exposure. A reverse hot reload can leave a listening socket that queues connections without answering. Never use a successful connect or a shutdown log as proof of recovery.

For direct email use the operator-confirmed Mailgun destination, independent of Apprise. Pass it privately to the worker file during authorized provisioning. On each proxy generate a distinct random password per role and retain only the protected worker and edge inputs. Transfer only the two corresponding bcrypt verifiers through the reviewed private handoff. On loss regenerate and rotate that node's pair with its backend file under coordinated approval. Never recover a password from evidence.

The [platform runner](../scripts/run-serving-health-deployment-outer.sh) keeps deployment inactive until operation selection. Its paired sequence differs from routine route onboarding. A publishes one platform release for B to receive before A promotes that same release locally.

1. On both hosts verify the accepted parent and manifest, installed tools, service and synchronization state, prior unit, clear transport paths and local routes. Record the two admitted boots and start journal coverage. Verify the isolated validator on A. Check the installed receiver on both nodes.
2. Prepare B and verify the current listener still serves. Build from the accepted parent on A. Change only the global admin directive. Use the reviewed repository publisher with the installed isolated validator. After publication reconcile any uncertain result against both hosts before further action.
3. Wait for B to select the exact child. Compare the entire retained payload, confirm private reload and both local address families, then check the pair. Stop if B fails. Only after B passes may A prepare and promote that exact outbound child through the local finalizer and reconciler.
4. Repeat the paired checks after A accepts. Confirm unchanged client routes, weekly denial, ownership journals, sender and receiver health and exact transport residue. Account for the outbound child before closing.

At admission, after B preparation, after B acceptance and after A acceptance, require three overlapping rounds on the two hosts with A owning both families and all four addresses. Check both DNS VIPs for the Apprise A and AAAA and both proxy VIPs for the verified HTTPS root response. Check journal coverage between samples. During recovery require the identified peer to own the complete set before a stop. Only an authorized primary recovery may stop A’s Keepalived to transfer ownership. Verify A inactive with zero PID and no VIPs, then B serving all four. After A recovers, restart its Keepalived and verify delayed preemption. Recover A first if both changed. Reestablish A ownership and health before recovering B. Never assume that a successful checkpoint guarantees uninterrupted service between samples.

The neutral transaction's private_admin_prepare stages the persistent unit and a temporary TCP reload override. Verify the effective manager command before each transition. Run private_admin_finish immediately after successful activation to remove that override and prove a second reload. If activation is uncertain, first identify the running listener and effective unit. Never infer the listener from the current file link. Keep the socket for credential-bearing recovery. Require the socket peer to match the current systemd MainPID and Caddy UID. Read only the configured admin listener through the socket. Require HTTP 200, the expected address and both loopback TCP refusals. Do not invoke these functions separately.

Qualify these transitions with the [application qualification runner](../tests/run-application-qualification.py) and its existing accepted reconciler and finalizer fixture references. Use the --private-admin mode in disposable Podman only. It uses two network-disabled systemd instances, temporary TLS and weekly inputs, the real publisher and accepted receiver tools. It models ownership, DNS, scheduling and transport. Its successful result covers those substitutions only. The inactive operation binding remains in the checkout.

If the controller loses a reply after standby activation, reconcile the child on both hosts before acting. Keep the primary on its parent. Do not republish. Before restoring a selected child, confirm the sender has no unaccounted transfer and check incoming, quarantine and reconciliation state. Use private_admin_contain on A to stop the sender, retain only the identified outbound revision outside the outbound tree, verify its full manifest and restart the sender. Hold for manual reconciliation on any unknown transfer or uncertain containment. Confirm no delayed copy can reactivate the child. Retain the protected copy through authorized cleanup.

For approved TCP recovery use the following sequence even if interrupted before removing the temporary override.

1. Confirm the peer can serve all clients, drain the affected node and verify VIP ownership. Stop if the window excludes service interruption, protected inputs remain, or the previous release and verifier exposure are unresolved.
2. Stop Caddy through systemd. Require inactive state, zero MainPID, removal of the runtime directory, no corresponding kernel socket and no loopback admin listener. Never unlink a live socket.
3. Restore the reviewed previous release through the owning release procedure while stopped. Verify the release and absence of sensitive upstream credentials before any start. Use private_admin_restore_unit to remove only the matching operation-owned drop-ins and reload the manager. Check the effective unit.
4. Start the approved predecessor, check its listener and authorized reload, then verify serving routes, replication, peer and VIP state before returning the node. Hold on any mismatch. The helper never starts or stops the service.

For W-030 use [the provisioning module](../scripts/weekly_credential.py) only inside a reviewed operation. Pass the recipient as protected bytes to stage_proxy on the matching node. The attended [SSH controller](../scripts/provision-alerts.py) supplies authenticated, host-bound transports to provision. Process B then A. Send the mailbox through protected stdin. Check the systemd MainPID against the socket peer before writing. Each proxy returns only two role-specific bcrypt records over a private pipe. The controller validates the two pairs, then passes A followed by B to receive_backend on svmf. Require successful exit and the exact installation acknowledgement. Never merge diagnostics into the data stream. Do not print, log or persist transfer data on the controller. Verify effective pi, caddy and sidecar access separately. Stop and reconcile partial installations before rotation or retry. Never replace the existing weekly sender files.

### Protected provisioning verification

Run `python3 -IB Caddy/tests/qualify-protected-provisioning.py` from the server repository for disposable checks. It requires the existing offline Caddy qualification image. Keep the host sidecar parent root-only. Validate access through the read-only auth mount as UID 65532. Recheck the actual service identities and mounted paths during attended staging.

On a lost reply, partial write or failed check, stop before activation. Inventory the exact files and their ownership without reading secrets into evidence. Preserve existing Mailgun and weekly files. Reconcile the affected role pair and backend verifier together before any separately authorized rotation. Restore the W-062 release and keep its private socket during edge recovery. Never use revision 2 for a retry.
