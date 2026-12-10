# Alert content contract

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
