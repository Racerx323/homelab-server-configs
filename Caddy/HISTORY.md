# Caddy deployment history

Each entry records a terminal outcome. Follow the listed tag for published
archives. Reconciled failures may retain their executed inputs privately.

## December 30 NTP route

Action: `69-ntp`

Accepted on both proxies and the shared VIP. [Paired results](../changes/2026-12-19-caddy-notification-integration/RESULT.md#december-30-ntp-route-accepted)
include monitor, release and denial checks. Sender migration remains separate.

## December 30 second NTP verifier

Action: `20261230-ntp50-pair`

Accepted on A and B. [The .50 verifier](../changes/2026-12-19-caddy-notification-integration/RESULT.md#december-30-second-pair-accepted)
is staged alongside .51. The recurring release remains active.

## December 30 inactive NTP pairing

Action: `20261230-ntp51-pair`

Accepted on A and B. [The .51 verifier](../changes/2026-12-19-caddy-notification-integration/RESULT.md#december-30-inactive-pairing)
is staged. Both retained the recurring release. No route activation.

## December 29 recurring route

Action: `20261229-recurring-route`

Accepted on both peers with the weekly route preserved. See
[paired activation](../changes/2026-12-19-caddy-notification-integration/RESULT.md#paired-activation).
Sender delivery remains with Nautobot.

## December 29 inactive recurring pairing

Action: `20261229-recurring-pair`

Both proxies verified the new recurring credential and retained the
accepted release. All payload dispositions passed. No route was activated.
See the [installation record](../changes/2026-12-19-caddy-notification-integration/RESULT.md#recurring-installation).

## December 25 wildcard renewal

Action: `71-renewal`
Status: archived; result: accepted.
Tag: `caddy-wildcard-terminal-2026-12-25`.

Standby then preferred accepted the same new-key release. Both expiry
checks passed. Preferred retained all four VIPs. The archive preserves
the consumed definition. Never restore the exposed generation.
See [W-024](../changes/2026-12-19-caddy-notification-integration/RESULT.md#w-024-renewal-accepted).

## December 24 fleet sender activation

Action: `20261224-fleet-senders`
Status: archived; result: accepted.
Tag: `caddy-fleet-edge-terminal-2026-12-24`.

Both peers accepted the Kuma and Windows routes. Six dual-stack GET
checks returned 403. Sender delivery remains a separate check.

## December 24 inactive reposync pairing

Action: `20261224-reposync-pair`
Status: archived; result: accepted.
Tag: `caddy-reposync-pair-terminal-2026-12-24`.

Both peers retained the accepted release. The new verifier matched on
both nodes and the sync user could not read it. No route activation.

## December 24 inactive alerts pairing

Action: `20261224-alerts-pair`
Status: archived; result: accepted.
Tag: `caddy-alerts-pair-terminal-2026-12-24`.

Both peers retained the accepted release. The new verifier matched on
both nodes and the sync user could not read it. No route activation.

## December 24 Kuma weekly HTTPS route

Action: `20261224-kuma-edge`
Status: archived; result: accepted.
Tag: `caddy-kuma-edge-terminal-2026-12-24`.

[W-066 paired acceptance](../changes/2026-12-19-caddy-notification-integration/RESULT.md#w-066-live-edge)
covers the edge. W-035 owns checker activation and delivery.

## December 24 inactive Kuma pairing

Action: `20261224-kuma-pair`
Status: archived; result: accepted.
Tag: `caddy-kuma-pair-terminal-2026-12-24`.

[W-066 evidence](../changes/2026-12-19-caddy-notification-integration/RESULT.md#w-066-inactive-pairing)
covers the inactive credentials only. The existing release remains active.

## December 22 supervision HTTPS route

Action: `20261222-supervision-edge`
Status: archived; result: accepted.
Tag: `caddy-supervision-edge-terminal-2026-12-22`.

[Paired edge accepted](../changes/2026-12-19-caddy-notification-integration/RESULT.md#w-065-live-edge). The attempt is consumed. Dispatcher, evaluator and live sends remain held.

## December 22 inactive supervision pairing

Action: `20261222-supervision-pair`
Status: archived; result: accepted.
Tag: `caddy-supervision-pair-terminal-2026-12-22`.

[Pairing verified](../changes/2026-12-19-caddy-notification-integration/RESULT.md#w-065-inactive-pairing-accepted). Route activation remains separate. Do not replay.

## December 22 authenticated notification delivery

Action: `20261221-apprise-upstream-auth`
Status: archived; result: accepted.
Tag: `caddy-apprise-upstream-auth-terminal-2026-12-22`.

[Archive verified](../changes/2026-12-19-caddy-notification-integration/RESULT.md#w-030-terminal-publication). The runner succeeded
despite the enclosing shell status. Four deliveries were confirmed.
No weekly sender activation or listener restriction. Do not replay.

## December 22 private administration

Action: `20261222-private-administration`
Status: archived; result: accepted.
Tag: `caddy-private-administration-terminal-2026-12-22`.

Aaron accepted both proxies after independent checks confirmed the same
release, restricted socket, nine discarded exact replays and 108 successful
requests. Standby verification returned 125 before reconciliation finished.
No transfer, restoration or sender change occurred.

## December 21 weekly Apprise edge

Action: `20261219-apprise-weekly-edge-v4`
Status: archived; result: accepted.
Tag: `caddy-apprise-weekly-edge-terminal-2026-12-21`.

Both nodes selected the same child of the five-second Pi-hole release.
Verified TLS GET denial on both nodes and the shared VIP over IPv4 and
IPv6. Aaron accepted only the three repeated HTTP listener warnings.
The [terminal record](https://github.com/Racerx323/homelab-server-configs/blob/caddy-apprise-weekly-edge-terminal-2026-12-21/Caddy/manifests/serving-health-terminal-result.yaml)
distinguishes runner and enclosing session status. No replay, DNS change,
POST, client switch or authenticated delivery test.

## December 17 inactive weekly credential

Action: `20261217-weekly-post-reset`
Status: archived; result: accepted.
Tag: `caddy-weekly-credential-terminal-2026-12-17`.

Both proxies passed admission before Nautobot created the inactive
password. Both passed repeat admission and verified the staged
verifiers in order A then B. The weekly checker remained unbound.
Service invocations and VIP ownership stayed unchanged. Route
publication and sender activation remain separate.

## December 17 expiry monitoring

Action: `20261217-expiry-monitoring`
Status: archived; result: accepted.
Tag: `caddy-expiry-monitoring-terminal-2026-12-17`.

Both nodes accepted the notifier, checker and expiry service. Standby B
passed before installation on A. Both reported healthy local and backend
leaves expiring January 19, 2027 at 23:59:59 UTC. The failure handler
remained configured. No delivery was exercised. Check the next daily
invocations and verify persistence at the next approved reboot.

## December 14 Netdata route

Action: `20261214-netdata-route`
Status: archived; result: accepted.
Tag: `caddy-netdata-route-terminal-2026-12-14`.

Both proxies selected `20261214T234326Z-31a46b04-7c7e-440f-aa10-4d257bd5c612` from
`20261207T233049Z-29c3cd1b-1161-406b-8f66-142eaa5ca7f6`. The runner exited zero.
The dashboard returned 200 and signed-out protected requests returned
412 on both nodes and the shared VIP over IPv4 and IPv6. DNS publication
and authenticated browser acceptance remain with the Netdata owner.
See the [terminal receipt](https://github.com/Racerx323/homelab-server-configs/blob/caddy-netdata-route-terminal-2026-12-14/Caddy/manifests/serving-health-terminal-result.yaml).

## December 10 production Caddy version observation

At 21:11:48 UTC both HA nodes reported arm64 package revision 2.11.9 and
the same CLI build. On each node the active service kept the same MainPID
through the check and its executable matched the installed binary by SHA-256.
The [fleet inventory](manifests/reproducibility-production.yaml) records the
identities. This read-only observation covered the Caddy package and service.

## December 7 Nautobot route publication

Action: `20261207-nautobot-route`
Status: archived; result: accepted.
Tag: `caddy-nautobot-route-terminal-2026-12-07`.

Both proxies accepted `20261207T233049Z-29c3cd1b-1161-406b-8f66-142eaa5ca7f6` from parent `20261123T210601Z-6adc3846-6e12-4cf1-b24d-6087fb78ff6b`.
The runner exited zero. Both node endpoints and the shared VIP returned HTTPS 200
for the Nautobot health route over IPv4 and IPv6. Both readbacks recorded payload
manifest SHA-256 `e9d6767b0ee49739fb38f2b51c68254cdfffdaace420f53bfca8121d326e4dcc`. DNS and browser acceptance followed in the [Nautobot owner record](../Nautobot/docs/ROADMAP.md#current-next-action).

## November 23 route withdrawal

Status: terminal-pending; result: accepted.
Tag: `caddy-route-withdrawal-terminal-2026-11-23`.

Both proxies accepted child `20261123T210601Z-6adc3846-6e12-4cf1-b24d-6087fb78ff6b` against parent `20261123T164945Z-33bab0b3-a689-4007-922b-01b94415ca02`. The retired route returned 421 and Kuma returned 200 on both nodes and the VIP over both address families. The owner operation exited 0. The deployment stream awaits its terminal archive.

## November 17 diagnostic authorization bindings (not deployed)

The owner gate now selects an explicit, strictly bound primary-validation-diagnostic
profile for the approved narrow Webmin trial. Fresh exact-candidate execution and
negative evidence tests pass through the existing authorization gate. Previous
focused summaries cannot authorize it; paired onboarding retains full coverage.
The definition exists only in a private review projection. The main stream remains
clean/inactive, with no live authority or production identity change. W-200 records
the parent bindings, retained evidence and remaining sealing boundary.

## November 17 primary-only tool-delivery qualification (not deployed)

The existing owner qualification now selects the validation-tool option for three
primary-only whole-path cases: request success, HTTP failure and installation
failure before a release ID. Actual payload, command dispatch, file replacement
and restoration passed with current sources. Explicit transport/service/namespace
substitutes limit this to orchestration correctness; W-197 retains target capability
provenance. Focused evidence has its own verifier and cannot satisfy the full
successor gate. No production code, installed identity or operation state changed
in this qualification step. W-200 retains the private evidence and limitations.

## November 17 validation-tool trial delivery and recovery (not deployed)

The existing application payload/transaction can temporarily deliver the isolated
validator and two installed callers to the primary for a specifically bound
primary/IPv4 diagnostic. The publisher stays in the payload. Verified originals
precede mutation; helper installation precedes caller replacement, and callers
are restored before helper removal. Recovery handles an explicit empty release-ID
receipt and rejects unknown release/tool state. Existing aggregate deadlines,
normal health checks and service restrictions remain unchanged. Focused local
file/dispatch qualification does not accept writable host execution. The stream
remains clean/inactive with no successor or installed-identity change. W-199 in
the application change record retains the local qualification boundary.

## November 17 validation-isolation caller integration (not deployed)

Publisher, finalizer and reconciler source now call the shared isolation helper
at its fixed owner-installed path. Existing caller failure behavior, full
configuration arguments, environment and runtime reload/health behavior remain.
The primary capability check passed in all three read-only contexts on 2.11.9;
local caller-contract tests cover invocation and error propagation only. The helper
is still a future installation requirement. No production caller or installed
hash is updated, and no live operation is defined. Deployment must include helper
identity, installation order and prior-state recovery before caller activation.

## November 17 production Caddy version reconciliation

Aaron confirmed Caddy was updated on the production hosts and requested inventory
reconciliation to 2.11.9. The W-195 primary-only capture independently returned
that CLI version with status 0; it stopped against the old 2.11.4 prerequisite.
Node B and package-version attribution use Aaron's confirmation. No new capture,
upgrade, reload or acceptance run occurred. Running-process identity and namespace
capability remain unverified. The inventory preserves its August 24 provenance
and historical package-set digest without presenting that digest as current.
Current-state inventory hash is refreshed; consumed bundles remain unchanged.
W-196 in the Uptime Kuma change record tracks this local reconciliation.

## November 16 notifier source correction (not deployed)

The replication notifier preserves observed service state and query exit status
separately, including inactive/failed states. Transition history and VIP movement
are explicitly unobserved. Existing producer tests cover valid, missing and unsafe
responses without live notification delivery. Source-candidate hashes advance;
accepted installed hashes and the neutral operation remain unchanged. W-157 in
the Uptime Kuma change record tracks qualification; rollout requires separate
owner authorization. This is not an accepted production update.

## November 16 trial recovery monitor acceptance (not deployed)

The existing trial transaction records pre-resume monitor identity, sender state
and monotonic time. The outer resumes both nodes before observing a fresh
successful natural health cycle, bounded to 150 seconds from each resume. Monitor
failure preserves restored service and both readbacks without replaying recovery.
Host failure-path tests and all 16 offline application cases pass; no host capacity
claim follows. Neutral operation/transaction pins are refreshed with no successor.
W-166 in the Uptime Kuma record retains qualification and the initial fixture
output mismatch. No live operation or installed-state change is represented.

## Action 35 terminal index

| Action | Terminal result | Annotated tag |
| --- | --- | --- |
| 35 | failed-consumed | `caddy-action35-terminal-2026-08-16` |
| 35a | failed-consumed | `caddy-action35a-terminal-2026-08-16` |
| 35b | failed-consumed | `caddy-action35b-terminal-2026-08-16` |
| 35c | failed-consumed | `caddy-action35c-terminal-2026-08-16` |
| 35d | failed-consumed | `caddy-action35d-terminal-2026-08-16` |
| 35e | failed-consumed | `caddy-action35e-terminal-2026-08-16` |
| 35f | failed-consumed | `caddy-action35f-terminal-2026-08-17` |
| 35g | failed-consumed | `caddy-action35g-terminal-2026-08-17` |
| 35h | failed-consumed | `caddy-action35h-terminal-2026-08-17` |
| 35i | failed-consumed | `caddy-action35i-terminal-2026-08-17` |
| 35j | failed-consumed | `caddy-action35j-terminal-2026-08-17` |
| 35k | failed-consumed | `caddy-action35k-terminal-2026-08-17` |
| 35l | failed-consumed | `caddy-action35l-terminal-2026-08-17` |
| 35m | failed-consumed | `caddy-action35m-terminal-2026-08-17` |
| 35n | failed-consumed | `caddy-action35n-terminal-2026-08-17` |
| 35o | failed-consumed | `caddy-action35o-terminal-2026-08-17` |
| 35p | failed-consumed | `caddy-action35p-terminal-2026-08-17` |
| 35q | failed-consumed | `caddy-action35q-terminal-2026-08-17` |
| 35r | failed-consumed | `caddy-action35r-terminal-2026-08-17` |
| 35s | failed-consumed | `caddy-action35s-terminal-2026-08-17` |
| 35t | failed-consumed | `caddy-action35t-terminal-2026-08-17` |
| 35u | accepted read-only capture | `caddy-action35u-terminal-2026-08-17` |
| 35v | failed-consumed | `caddy-action35v-terminal-2026-08-17` |
| 35w | failed-consumed | `caddy-action35w-terminal-2026-08-18` |
| 35x | failed-consumed | `caddy-action35x-terminal-2026-08-18` |
| 35y | failed-consumed | `caddy-action35y-terminal-2026-08-18` |
| 35z | failed-consumed | `caddy-action35z-terminal-2026-08-18` |
| 35aa | failed-consumed | `caddy-action35aa-terminal-2026-08-18` |
| 35ab | failed-consumed | `caddy-action35ab-terminal-2026-08-18` |
| 35ac | failed-consumed | `caddy-action35ac-terminal-2026-08-18` |
| 35ad | failed-consumed | `caddy-action35ad-terminal-2026-08-18` |
| 35ae | failed-consumed | `caddy-action35ae-terminal-2026-08-18` |
| 35af | failed-consumed | `caddy-action35af-terminal-2026-08-18` |
| 35ag | failed-consumed | `caddy-action35ag-terminal-2026-08-18` |
| 35ah | accepted installation | `caddy-action35ah-terminal-2026-08-18` |
| 35ai | failed-consumed | `caddy-action35ai-terminal-2026-08-18` |
| 35aj | failed-consumed | `caddy-action35aj-terminal-2026-08-18` |
| 35ak | accepted timer repair | `caddy-action35ak-terminal-2026-08-18` |
| 35al | accepted notification standardization | `caddy-action35al-terminal-2026-08-23` |
| 35am | accepted attribution closure | `caddy-action35am-terminal-2026-08-23` |
| 35an | failed-consumed | `caddy-action35an-terminal-2026-08-23` |
| 35ao | failed-consumed | `caddy-action35ao-terminal-2026-08-23` |
| 35ap | manual-intervention, recovered | `caddy-action35ap-terminal-2026-08-24` |
| 35aq | failed-consumed | `caddy-action35aq-terminal-2026-08-24` |
| 35ar | failed-consumed | `caddy-action35ar-terminal-2026-08-24` |
| 35as | accepted controlled exercise and closure | `caddy-action35as-terminal-2026-08-24` |

## Accepted production boundary

Action 35ah installed the accepted coupled serving-health architecture and the
same immutable Caddy release on both nodes. Actions 35ak, 35al, and 35am closed
the Pi-hole web timer and notification contracts. Action 35as accepted the
controlled failure exercise and closed Action 35.

The Action 35 baseline payload manifest SHA-256 was
`2253a491e048c9d670865e3d39efa3c9e9acd92a31ec33219f97ba91428b0133`.
Current inventories and `current-live-state.tsv` describe the production
boundary. Historical quarantine trees, operation specifications, regressions,
and evidence paths remain available through their annotated tags rather than
the working tree.

## Pre-cleanup archive

The annotated pre-cleanup tag recorded by the earlier repository consolidation
preserves the full historical tree that preceded the clean-as-you-go lifecycle.
The governing rule in `AGENTS.md` requires a terminal tag before current-branch
cleanup.

## Node B authentication acceptance, 2026-09-14

- Operation: `20260914-pihole-authentication-node-b`
- Status: archived
- Result: failed-consumed; baseline restoration accepted on both nodes
- Tag: `caddy-authentication-node-b-terminal-2026-09-14`
- Archive: annotated tag pushed for terminal commit `cc2b0db`
- Authorized outer SHA-256: `8a62176be84b6693eef5aec0705ea96a2334b6ffac96e34039b6c74c1b6c25da`

Normal Node A publication and Node B reconciliation completed. The real IPv4
login rejected an incorrect password with HTTP 200 and accepted the configured
password with HTTP 302. The concurrent IPv6 connection failed before HTTP: the
workstation has no IPv6 route to Node B (errno 101, Network is unreachable).
Full login acceptance therefore failed. The runner restored Node B's baseline
release and monitor, withdrew Node A's publication, and proved both nodes'
restoration. Across 320 node-local probes, both families remained healthy;
Node A remained Master with four VIPs and Node B Backup with zero VIPs.
The early failure shortened observation below the full acceptance minimum.

The terminal tag retains the exact executed specification and sanitized
`manifests/serving-health-terminal-result.yaml`, including source and external
evidence hashes. The original workstation `/tmp` evidence and source snapshot
were no longer available at archival, likely following the operator-reported WSL
Ubuntu stop/start. The tag does not contain raw evidence. Consumed data is removed
from the current branch while one replacement operation is registered.
At that operation’s conclusion no candidate was accepted; that consumed bundle must not be rerun.
A later operation must establish workstation dual-stack reachability before mutation.

## Node B authentication connectivity operation

- Operation: `20260914-pihole-authentication-connectivity`
- Result: accepted; outer status 0
- Authorized outer SHA-256: `855f76189cc30b65de1c590b3a8609a3ad2fe430e5b29ef0d381f064fb16f850`
- Node B retained release: `20260914T210529Z-61747c1a-5eaa-42a9-9ded-70310cd4be2a`
- Node A retains its baseline serving release and candidate publication.
- IPv4/IPv6 fresh and idle wrong-password rejection, immediate successful retry,
  authenticated dashboard, and logout passed. All 1208 node-local continuity
  requests succeeded; each node recorded four healthy web checks and zero failures.
  Node A remained MASTER with four VIPs; Node B remained BACKUP with zero.
- Evidence is preserved outside `/tmp`; the sanitized hashes and exact executed
  identities are in `manifests/serving-health-terminal-result.yaml` at the tag below.
- Tag: `caddy-authentication-connectivity-terminal-2026-09-14` (pushed; commit `f32c4b4`).
- Status: archived

The pushed tag retains the exact executed operation and sanitized terminal
manifest. Consumed data is removed from the current branch while Node A activation
and shared-VIP login acceptance are prepared as one replacement operation.
Live execution requires its own exact-bundle authorization.

## Node A authentication activation, 2026-09-14

- Operation: `20260914-pihole-authentication-primary`
- Status: archived
- Archive: annotated tag pushed for terminal commit `f3cafcb`
- Result: failed-consumed; preflight stopped before serving mutation
- Tag: `caddy-authentication-primary-terminal-2026-09-14`
- Authorized outer SHA-256: `0a8f1e4295f1fa38bc4f9316ec6328afba89acd0eaedfdd9d0c73b008ea1a9f8`

Node A and shared-hostname IPv4/IPv6 HTTPS checks passed with verified TLS,
HTTP 200, and the login form. Node B preflight passed. Node A service, residue,
and ownership checks passed, but its release identity predicate rejected the
baseline’s eleven-file inventory because it expected the candidate’s eight files.
Read-only inspection verified the pinned baseline manifest and all eleven file
digests; the three additional files are `tls/leaf.pem`, `tls/intermediates.pem`,
and `tls/certificate-manifest.json`. The retained publication passed the complete
eight-file identity check. The qualification fixture omitted the three baseline
files, explaining why the local scenarios did not expose the predicate defect.

The runner exited 1. It did not install the monitor, activate a release, transition
services, retrieve a password, or attempt login. Both temporary upload dispositions
returned 0. Node A remains on baseline and Node B retains its accepted fix. No new
live acceptance is claimed. The evidence manifest records exact executed hashes;
qualification, source snapshot, and live evidence are protected under
`/home/aaron/code/.caddy-evidence/authentication-primary-0a8f1e4295f1`.

After archive, correct the separately pinned baseline/candidate inventory checks,
model the full baseline in the fixture, and qualify a replacement including
malformed identity rejection and restoration. Node A and shared login acceptance
require that replacement’s exact authorization.

## Node A authentication inventory correction and acceptance, 2026-09-14

- Operation: `20260914-pihole-authentication-inventory`
- Status: archived
- Archive: annotated tag pushed for terminal commit `6a3e9b3`
- Result: accepted; both nodes retain the fixed release and monitor
- Tag: `caddy-authentication-inventory-terminal-2026-09-14`
- Authorized outer SHA-256: `c787b411b066eeb9647943cecf0ae2eb4b8cb61edc366630ac382c0b1d705f72`
- Authorized source commit: `c091a48`

The corrected baseline predicate passed live preflight. Node A installed the
updated monitor and activated the retained publication through its installed
finalizer/reconciler. Real Node A and shared-URL login acceptance passed over
IPv4 and IPv6 with fresh and idle sessions: wrong password rejected, immediate
correct password accepted, dashboard accessible, logout successful, and dashboard
access denied after logout. No login POST was replayed.

All 2,224 availability probes passed (Node A 1,128; Node B 1,096). Cursor-bounded
web-health checks recorded seven healthy results on Node A and eight on Node B,
with zero failures. Node A remained MASTER with four VIPs; Node B remained BACKUP
with zero. All execution phases returned 0; rollback was not needed. Node B's
accepted release and monitor were unchanged.

Both nodes now serve revision `20260914T210529Z-61747c1a-5eaa-42a9-9ded-70310cd4be2a`,
payload manifest `6a1385491cbc36d4fcb07a794553316d0f4bc8193465e45c5fa42b350ea35f88`.
Node A retains its existing publication. Accepted identities and production sources
are updated. Exact executed entrypoints and the operation specification remain
for terminal archival; the original 34-file graph is recorded in the evidence
manifest and preserved by source commit `c091a48` and its workstation snapshot.

Protected qualification and live evidence:
`/home/aaron/code/.caddy-evidence/authentication-primary-c787b411b066`.
Archive cleanup removed consumed inputs and authentication migration tools/tests.
Current tests cover accepted production behavior only. The stream is clean; no
deployment operation is registered.

## Certificate inventory repair preflight, 2026-09-15

- Operation: `20260915-certificates`
- Status: archived
- Archive: annotated tag pushed for terminal commit `0613b89`
- Result: failed-consumed; workstation preflight stopped before any upload or mutation
- Tag: `caddy-certificate-preflight-terminal-2026-09-15`
- Authorized outer SHA-256:
  `9fa87ce665be57789686e18ae4149cfd2ee719ce2307be2768163dc8f79d1319` <!-- gitleaks:allow public deployment SHA-256 -->

Node A IPv4 HTTPS `/healthz` returned HTTP 204 with curl status 0. The
runner incorrectly required 200, although accepted production configuration
explicitly responds 204. The node transaction and qualification substitute
repeat this incorrect expectation. All 16 local scenarios passed against that
inaccurate substitute; they did not establish compatibility with this endpoint.

Execution returned 1 before SSH upload, publication, installation, reload, or
certificate-service invocation. No rollback was needed. The certificate inventory
defect remains unresolved. Exact executed sources are retained unchanged for
archive, with sanitized result hashes in `manifests/serving-health-terminal-result.yaml`.
Protected source, qualification and live evidence are under
`/home/aaron/code/.caddy-evidence/certificate-repair-9fa87ce665be`.

After archival, correct the expected HTTP status in both entrypoints and derive
the fixture response from the accepted production endpoint contract, then
qualify a replacement bundle before requesting its exact live authorization.

Archive cleanup registers one replacement operation with corrected HTTP 204
serving checks. Its live execution requires its own exact bundle authorization.

## Certificate inventory restoration, 2026-09-15

- Operation: `20260915-certificate-health-contract`
- Status: archived
- Archive: annotated tag pushed for terminal commit `43d61b4`
- Result: accepted; standby Node B before primary Node A
- Tag: `caddy-certificate-repair-terminal-2026-09-15`
- Authorized outer SHA-256:
  `b8b7ef083dfbddfb8519705b7a40d4f0765043f11a1391575ad0ee168c6d025f` <!-- gitleaks:allow public deployment SHA-256 -->
- Authorized source commit: `1b7d92e`

Both nodes now select `20260915T145938Z-ac83de9a-42dd-4c8f-8d87-582ce52c7c85`,
payload manifest `8bf60cce81615c254262611ad7dde80cf5719e0b30f7679aade2f2556a11d22d`.
The release restores leaf.pem, intermediates.pem and certificate-manifest.json
from the verified prior release. Current configuration, fullchain and private
key bytes were preserved. Both publishers now enforce complete TLS inventory.

The actual certificate service passed on both nodes with Result=success and
ExecMainStatus=0. IPv4 and IPv6 HTTPS /healthz returned 204 on both nodes.
Node A remained master with all four VIPs; Node B remained backup with zero.
Cursor-bounded journals recorded no ownership transition. Every outer phase
and temporary payload disposition returned 0. Rollback was not needed.

Protected source, qualification and live evidence: `/home/aaron/code/.caddy-evidence/certificate-repair-b8b7ef083dfb`.
The exact executed operation remains unchanged for archival; accepted identities
and current release records reflect the successful repair.

Archive cleanup removed the terminal result and consumed recipe values, reset
the operation to inactive, and returned the deployment stream to clean. Neutral
repair tools and qualification tests remain; there is no deployable operation.

## Uptime Kuma application onboarding — November 11, 2026

Status: archived; result: failed-consumed.
Tag: `caddy-uptime-kuma-onboarding-terminal-2026-11-11` (published; commit `8999dde79a4bc3ad202876ee98a7a4bbe89221ce`).
Authorized outer SHA-256: `8e9e63a4a6c03a7d5e3d1fd5b50e4c60fa7a52db2b65d287798c8c671e47d818`.

One approved attempt exited 1 at standby certificate preflight. Workstation
trusted node health checks passed over both families. Temporary payload staging
completed, then both disposition commands passed after rejection. Publication,
activation, private login and DNS were not reached. The exact failed file check
was not retained; cause remains unconfirmed. No replay is authorized.
The exact executed specification is retained in the terminal archive; the
sealed graph and raw evidence remain in private storage.
The application WORK.md owns follow-up W-091; no project acceptance is claimed.

Retained-evidence follow-up (W-091): the consumed recipe used the repository
reconciler identity where preflight required its accepted installed identity.
The sealed owner manifests already distinguished them. An isolated execution
of the frozen hash predicate reproduces the rejection with archived accepted
bytes. The fixture had installed repository bytes and derived its expected hash
from them. Exact live failed-file identity remains unrecorded. W-092/W-093 own
the correction and diagnostic coverage; the consumed operation stays unchanged.

The W-092/W-093 correction was qualified outside the current tree before
terminal archival. Its patch and qualification are indexed in the application
WORK.md. The published terminal archive preserves the consumed operation;
it does not authorize another live attempt.

Archive cleanup reset the operation to inactive, cleared its consumed recipe
and terminal result, and returned the local deployment stream to clean while
retaining the published tag. The W-092/W-093 neutral correction is applied in
place: installed reconciler identity is distinct from repository source, and
failed file checks retain bounded metadata on captured stderr. Qualification
uses independently verified accepted runtime bytes. Current local validation
and remaining work are recorded in the application WORK.md. No successor or
live authority is created by this cleanup.

## Uptime Kuma application candidate — November 11, 2026

Operation `20261111-uptime-kuma-application-onboarding` is defined locally in the
existing neutral entrypoints after the archived attempt's cleanup. All 22 release
cases, six native application cases and independent authorization-readiness checks
pass against its current graph. The application WORK.md records the sealed bundle,
command and scope under W-095. This is local qualification only: no live approval,
execution or production acceptance. Changes remain uncommitted; the consumed
predecessor and its published tag are unchanged.

### Application candidate terminal result

Status: archived; result: failed-consumed.
Tag: `caddy-uptime-kuma-application-onboarding-terminal-2026-11-11` (published and remote-verified).

The approved operation above ran once. Standby preflight passed; primary preflight
exited 1 after the incoming namespace checks and before the certificate-service
capture. No failed-file metadata was emitted, so the exact remaining assertion
is unconfirmed. Both node readbacks and staging dispositions passed. Publication,
activation, private login and DNS were not reached. No rollback was required.

The exact executed operation and neutral entrypoints remain unchanged. The
successor/coverage registries are cleared and the sanitized terminal manifest
records the retained evidence index hash. W-096 in the application WORK.md owns
local diagnosis and the remaining evidence gap. No retry or successor is authorized.
The previous published archive is unchanged; this new terminal archive still
requires its own publication authorization.

Owner-directed follow-up: W-096 investigation is deferred in favor of the approved
primary-first routine-onboarding redesign. The exact failure remains unconfirmed;
no old check is retroactively accepted. The governing plan and onboarding guide
record the new contract, and W-098 in the application WORK.md owns implementation
and qualification. Executed artifacts and the terminal archive boundary remain
unchanged; no successor or live authority is created by the documentation revision.

### Primary-first integration after terminal archival

The terminal archive was published at commit `54eb788e01b244baaf029b7595540a97b5ebdb24`.
The consumed operation and recipe are now inactive/empty, its terminal manifest
is retained only in the archive, and the local stream is clean with the tag
retained. W-096 remains deferred; its unexplained failure is not accepted state.

W-098 integrates preparation-before-exposure into the existing publisher and
application coordinator. Node A activates and passes route checks before the
same revision is exposed to replication. Node B independently validates and
accepts it; secondary failure preserves the healthy primary and reports partial
completion. Qualification and exact local identities are recorded in the
application WORK.md. No successor, publication or live authority is created.

### Primary-first application successor prepared

Operation `20261111-uptime-kuma-primary-first` is defined locally after the published
consumed-attempt archive. It uses the pinned candidate publisher from protected
temporary payloads, verifies Node A before exposure, then accepts Node B through
existing replication/finalization/reconciliation. Installed publisher/reconciler
files remain unchanged. Application authorization uses primary-first evidence;
certificate-repair qualification retains its separate contract.

The application WORK.md records exact candidate qualification, source identities
and review status. This definition is unexecuted and grants no live authority.
Private login/WebSocket acceptance and DNS remain subsequent work.

### Primary-first application terminal result

Status: terminal-pending; result: accepted.
Tag: `caddy-uptime-kuma-primary-first-terminal-2026-11-11` (planned; not published).

Operation `20261111-uptime-kuma-primary-first` ran once under Aaron's exact-bundle approval.
Node A activated and passed trusted IPv4/IPv6 route checks before exposure;
managed replication and Node B acceptance completed with the same manifest.
Both nodes returned 200 for the application and 204 for existing health;
shared endpoints returned 200 in both families. All phase/readback/disposition
statuses were zero. No rollback was needed. Installed publisher/reconciler
files were not replaced. The terminal manifest records release and evidence
identities; raw evidence remains private. Executed artifacts are preserved.

Private login/WebSocket and repeated application acceptance, DNS progression,
and production source-inventory reconciliation remain subsequent work. The
consumed operation cannot be replayed. Archive publication is not authorized.

Production inventory reconciliation: accepted payload identities now match both
retained node readbacks. The production configuration includes the exact executed
Kuma fragment; all parent source bytes remain unchanged. The source manifest pins
those inputs to the accepted payload. Installed tool hashes remain unchanged.
The terminal lifecycle uses `accepted-executed-definition`; no executed input was
rewritten. Archive preparation is local only; publication still requires approval.

Archive qualification also replaced the local release-source validator's fixed
five-file assumption with exact configuration/registry equality. The current
six-file release passes; missing and unregistered sources reject. The focused
repository-policy profile passes. This is a local policy correction; the executed
publisher, transaction, outer runner, operation and recipe remain byte-identical.
Private application acceptance and DNS remain pending.

### Primary-first terminal archive and neutral cleanup

Tag: `caddy-uptime-kuma-primary-first-terminal-2026-11-11` (published and remote-verified).
Commit: `e6fa5310d292e6cce2209902dc2c7e70b05adde7`.

The local working tree now returns the archived operation to neutral: inactive
operation, empty recipe and coverage, no successor, clean stream and current
hash bindings. The consumed terminal manifest remains in the archive; accepted
release state links that tag. Accepted production configuration and installed
identities are unchanged. Cleanup is uncommitted and grants no live authority.
Private login/WebSocket acceptance and DNS remain pending.

## Repository documentation, architecture model, and onboarding checkpoints

Checkpoint 1 is complete. The operator documents, README index, and neutral
`operator-documentation-policy.sh` now enforce the current authority,
entrypoint, accepted-live, and operational boundaries. No node contact or live
change occurred.

Checkpoint 2 is complete at `homelab-docs` commit
`a0562883357796c392690fd54177a87f3dbf1f25`. The canonical model retains the
production Pi-hole v5 versions and now records coupled four-VIP ownership,
both node deployments, protocol-v2 publication, durable notification delivery,
external inputs, and repository ownership. Validation passed with the
CI-pinned LikeC4 1.59.1 focused command, `likec4 format --check`, full
`likec4 validate`, and `pre-commit run --all-files`. LikeC4 1.59.1 calculates
`filteredFiles` from files containing reported errors, so the valid focused
run returned `filteredFiles=0` and `filteredErrors=0`; its repeated `--file`
arguments identify the five edited `.c4` sources. No generated export was
committed, no node was contacted, and no deployment successor was created.

Onboarding documentation and the supported, non-deployable example were introduced in `04152ad`. The existing template-lifecycle policy renders HTTP and verified-HTTPS forms
from the exact token allowlist. The network-disabled Debian 12 batch adapted
and validated both forms with Caddy 2.11.4. The operator-documentation policy
now enforces the guide, its authority links, current entrypoints, future-prompt
isolation, and the absence of historical Action commands. Markdown lint, the
current repository-policy host profile, the Debian profile, and the complete
pre-commit suite form this checkpoint's repository acceptance.

No application, endpoint, or DNS record was inferred or registered. No HA node
was contacted, no accepted-live production file or inventory changed, and no
operation specification or deployment successor was created. A later backend
requires an approved inventory, repository and DNS reconciliation, an
immutable protocol-v2 release, production-path validation, and separate live
authorization.
