# Nautobot roadmap and acceptance status

For an existing installation, go directly to [sign-in](OPERATIONS.md#browser-access),
[upgrades](OPERATIONS.md#application-upgrades), [backup incidents](OPERATIONS.md#nightly-protection-and-incident-response)
or [isolated restore](OPERATIONS.md#on-demand-isolated-restore).
Use the [deployment plan](NAUTOBOT_DEPLOYMENT_PLAN.md) for a new host.

## Current position

The [deployment plan](NAUTOBOT_DEPLOYMENT_PLAN.md) owns acceptance.
This roadmap is the work ledger. [History](../HISTORY.md) and the dated
results below hold evidence. W-042 verified [isolated predecessor restoration](../HISTORY.md#december-29-isolated-restore). Production now serves [Nautobot 3.3.2 and DNS Models 3.1.0](#december-30-production-upgrade).

## Next action

W-042. Review the [first scheduled backup after upgrade](#december-30-production-upgrade)
on December 31, then verify isolated restoration. Complete the [image archive](OPERATIONS.md#release-records-and-replacement-hosts) before replacement deployment. All four production
attempts and both ARM64 trials are consumed.
W-006. Select the [first inventory consumer](#first-authority-transfer) independently.
W-031. Preserve the [staged identity and paired route](../../changes/2026-12-19-caddy-notification-integration/RESULT.md#paired-activation). Qualify service binding, delivery, receipt and queue recovery before switching the recurring sender.

## Current next action

Follow the [portfolio next action](#next-action) for W-042, W-006 and W-031.
Keep Git authoritative until Aaron approves cutover.
Defer Semaphore. See the [duration review](#duration-review). Recurring protection needs a dedicated verifier and live
qualification on both proxies. Keep the existing sender until acceptance.

### December 25 review

December 25. [W-004](../manifests/workload-review.json) reconciled both
December 8 controller starts and sampled writer recovery. All three
writers were active for the last 514 samples. The retained daily check
withheld acceptance. Seek host trigger evidence and independent snapshots
for December 8 through 14. If those records are gone, use a fresh interval.
Keep the ordinary lookup and backup measurements separate.

December 25 evening. The oldest visible host boot journal began December
23. No December 8–14 entries returned. Seek the original controller
archive before counting those dates. The Pi 4 had 5,883 MiB available
and no swap in use at one check. Keep the two measured phases separate.
W-031 passed ten local tests including the loopback TLS pair and transient
user service. Verify dedicated credentials and both edges before live use.

December 25. [W-033](../manifests/workload-review.json) verified the
03:20 scheduled run, guard, integrity, disposal, 04:05 freshness and
independent repository, snapshot, host, tag and path. The notification
latch matched. All eight baseline trees matched. No surviving older object
showed a metadata change during the cycle. Complete historical identity
and missing installation cursor boundaries remain unproven. See the
[scope of retained checks](OPERATIONS.md#nightly-protection-and-incident-response).

December 25. Aaron approved disposal of the failed December 2 capture.
Under the run and state locks, the service owner verified the inactive
services, completed protection state, unchanged receipts, absence of hold
markers and all six single-link payload hashes. Removed 5,427,297 bytes.
Independent readback confirmed the empty directory, retained failure
record and active timer. All 20 supporting files remained unchanged.
The [restore procedure](OPERATIONS.md#on-demand-isolated-restore) uses
an independent snapshot. No repository snapshot or retention policy changed.

Isolated restore, bundle, node, image and release checks passed. Before
accepting an upgrade, restore its independent backup in isolation and
verify the application, workers and data against the pre-upgrade baseline.
Recurring notification tests covered TLS failure and recovery with a
separate sender. Live delivery and recovery remain open.

December 24, [W-033](../manifests/workload-review.json). Backup coverage
recovered at 09:36 CST. The 03:20 capture and 09:00 preflight failures remain
in the incident record. The 09:30 corrective run retained the interrupted
probe, verified one new snapshot and restored the standing schedule. Only
the approved adapter changed. The December 25 review is recorded above.
Both replacement attempts lack a pre-change journal cursor. The corrected
playbook passed isolated capture, retrieval and rejection checks.
The historical gap remains. Both private archives reconciled and [terminal tags verified](../HISTORY.md#december-24-recurring-backup-correction). No replay. The December 25 reminder ran once and was retired.

## Pilot review

### Duration review

December 29. Aaron approved replacing seven consecutive days with
[one independently verified scheduled cycle](OPERATIONS.md#production-pilot-observation)
plus trend, workload and recovery evidence. This tests the actual
protection path without restarting a week for a missing journal.
Record limitations on recurrence. Preserve restore, workload and
incident requirements. No pilot launch or expansion authorized.

The inactive workload contract now uses schema version 2. The contract
validator, 18 operation tests and 25 orchestration tests passed. Missing
supporting evidence and a changed cycle requirement fail validation.
The recurring schedule does not establish pilot acceptance.

W-031. Five local credential tests and 22 binding tests passed after
rerunning with localhost RPC and socket access. The first sandbox runs
failed on those facilities. The dedicated recurring verifier and paired
live delivery remain open. Keep the weekly identity separate.

### Fresh observation interval

W-004 and W-006. Reuse the December 25
independent check first. Correlate its trigger, snapshot and freshness with
[retained trends](#december-19-host-receipts), separate lookup and backup
measurements and independent recovery evidence. Verify that the baseline
still represents the target. Use [observe-pilot.py](../ansible/scripts/observe-pilot.py)
only for missing observations. Withhold acceptance on unresolved incidents
or missing evidence. No replay or new timer.

The December 8–14 journals were unavailable on December 29. The retained
controller directory had one daily result with acceptance withheld. Preserve
that historical gap. The earlier interval below used the superseded rule.

### First authority transfer

W-006, December 29. Start with server identity and group membership.
The accepted December 7 ownership receipt matched its recorded digest.
A read-only production export matched all 105 original values across
seven device UUIDs. The pilot series was [removed](#retained-synthetic-workload). Select
by the seven owned UUIDs only. Never infer ownership from a name or
combine migration with [fixture retirement](#retained-synthetic-workload).

Compared with current production YAML, 101 values match. The only
differences are components missing from Nautobot. Git lists git on both
NTP nodes, munin-node on the Pi 3 and apache2 on SVMF. Keep components
in Git while reconciling these and the five accepted Netdata profiles.
A desired profile alone cannot establish installation.

1. Compare the seven UUIDs, inventory keys, names and complete group
   sets against Git. This comparison passed December 29. Repeat at cutover.
2. Ansible inventory resolved identical target sets for all six groups
   and ten memberships from production YAML and a disposable projection
   of the verified export. This checked membership only. Keep connection
   variables in Git. The [membership report](../ansible/scripts/inventory_membership.py)
   matched a fresh post-cleanup export. Next select the first consumer
   for an approved membership cutover. Stop on duplicate or missing identities, changed
   groups or extra targets. Keep Git authoritative until Aaron approves
   cutover. Retain the prior mapping for recovery and move subsequent
   membership edits to Nautobot at cutover.
3. Reconcile functions, components and OS separately. Leave addresses,
   DNS, application intent and proxy configuration with their owners.

Use the December 25 W-033 cycle for scheduled protection, December 7
and 8 measurements for separate workload headroom, retained daily
trends and the isolated restore for recovery. Check intervening changes
against those measurements before switching. Investigate specific gaps
or incidents only. No new calendar interval or overlapping load test.

Defer [Semaphore](https://github.com/semaphoreui/semaphore-docs/blob/main/docs/getting-started/README.md)
until a recurring job needs delegated execution or a shared run history.
A template could let another operator run the same inventory check with
controlled access and view its output. Existing timers already schedule
jobs. A second service adds ARM64 release checks, database and inventory
plugin maintenance, credentials, TLS, backups, restore tests, monitoring
and competing load on the Pi 4. Revisit with a named operator and job.
Inventory migration can proceed independently.

### Recurring sender qualification

The queue now selects TLS for an explicit authenticated contract. The
December 29 isolated test used the default queue entry point for failure
and recovery with direct delivery forbidden. Both reached the TLS sink.
The installed schedule still selects direct delivery. The schedule bundle
accepts only that contract. Prepare a reviewed transition that includes
recurring_https.py, the authenticated endpoint, user-service LoadCredential
for recurring-password and preservation of queue state. Test the actual
replacement and recovery on a disposable service before switching. Do
not change the installed backup schedule during credential staging.

December 29. Ten local tests passed including the proposed TLS sender
and a separate localhost Ansible and user-service test. The [shared-edge
checks](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/RESULT.md#december-29-edge-checks)
used disposable credentials. Neither live proxy had a dedicated recurring
verifier. W-031 here refers to recurring protection. The workload ledger's
W-031 is a completed test review. Require separate credential provisioning,
both live edges, queue recovery and receipt before changing the sender.

### Earlier pilot review

December 19 review. [Host receipts](#december-19-host-receipts) cover
the seven dates. Acceptance remains open. Seek archived timer, recovery
and continuity evidence before deciding whether a new interval is needed.
Do not replay collection.

The seven-day pilot began December 7 at 17:00:58 CST. Two one-time controller timers were scheduled for December 8. The first targeted the
03:20 CST backup every five seconds from 03:18 to 04:05 CST. The second targeted
cycle receipts at 17:01 CST. Review collection status, timestamp gaps, recovery
and daily evidence before counting the period. The December 7 device lookup provided the separate inventory measurement.
The earliest seven-day review was December 14 at 17:00:58 CST, subject to complete
daily evidence, both measured phases and a stable interval.
[Observation procedure](OPERATIONS.md#production-pilot-observation) · [Baseline and work ledger](../manifests/workload-review.json)

The seven-device production import passed, including a zero-write repeat and
comparison of all 105 exported field values. Both Caddy proxies and the VIP
passed HTTPS checks, both resolvers published the A and AAAA records, and
controller Chromium verified trusted HTTPS, administrator login and logout.
Aaron also confirmed login from his own client.
[Import archive](../HISTORY.md#december-7-production-inventory-import) · [Caddy result](../../Caddy/HISTORY.md#december-7-nautobot-route-publication) · [Browser access](OPERATIONS.md#browser-access)

## Accepted scope and remaining gates

[Accepted live state](../manifests/accepted-live-state.yaml) owns stage identities
and evidence hashes. [HISTORY](../HISTORY.md) indexes published terminal tags.
Earlier stage-specific `false` or remaining-gate fields describe that stage;
later accepted sections supersede them only within their stated scope.

| Gate | Recorded position | Remaining work |
| --- | --- | --- |
| Host baseline and dual-stack identity | Accepted, with recorded storage and external-IPv6 evidence limitations. | Revalidate scoped readiness at the next authorized admission; old boot IDs are historical. |
| Application runtime | Nautobot 3.3.2 and DNS Models 3.1.0 are serving. | Verify the scheduled backup and restore against this release. Preserve the original startup evidence. |
| Application release notifications | Weekly authenticated HTTPS enabled on j2-svpi4mf. [W-015 acceptance](#weekly-sender-readiness) preserved timer and history. | Aaron confirmed email, Discord and Pushover. The next natural check remains distinct from transport acceptance. Aaron selects and approves releases. |
| Historical synthetic workload | September 25 default profile accepted with controller-evidence limitations. | Does not cover the agreed mixed DNS/IP profile or establish general host capacity. |
| Logout and reboot persistence | Bounded September 25 stages accepted and archived. | Do not repeat them merely because another workload trial failed. Preserve recorded limitations. |
| Application restore | September 26 historical snapshot restored with logical equality and directory-only media. | Populated media and restored uWSGI/browser serving remain outside that acceptance. |
| Recurring prerequisites and credentials | October 29 package/directory installation and separate credential stage accepted and archived. | Aaron owns credential rotation; see expiry below. No reinstallation is required. |
| Capture, upload and integrity | November 3 capture/resume and exact-snapshot upload/full check accepted. | New snapshots require their own receipts; historical success is not current provider inventory. |
| Notifications | November 3 simulated delivery accepted; November 4 missed and November 5 recovery messages confirmed on email, Discord and Pushover without duplicates. | Preserve bounded retry policy. Aaron owns existing host/user-manager monitoring; local notification cannot report while offline. |
| Disposal and retention | One successful local payload disposal and remote retention dry run accepted November 3. | No remote deletion/prune authority. Older retained payloads need separately reviewed selection. |
| Independent recovery | Two attended failure cases and marker-timer qualification accepted November 3, archived separately. | Does not waive normal cycle or workload acceptance. |
| Nightly schedule | Installed November 4; first-cycle acceptance recorded November 9. Calendar 03:20 and freshness check 04:05 America/Chicago; latest start 03:22. Nightly full integrity selected. | Preserve schedule, start cutoff, finite notification retries and recovery controls. No first-cycle wait remains. |
| Logical-reference promotion | November 10 scheduled snapshot/reference pair accepted and archived; acceptance recorded November 10 CST (November 11 UTC). | Preserve independently captured reference and provenance for each selected restore pair. |
| Isolated restore | November 24 isolated restore of the accepted November 10 pair passed and is archived. | Complete. Select a new snapshot/reference pair if another drill is requested. |
| Production workload | Seven-device production import and export comparison passed December 7. | Review the remaining stage-5 headroom and pilot criteria. |
| Caddy and pilot | The published route, DNS and controller browser login passed. Pilot acceptance remains open. | Apply the [approved evidence review](#duration-review) before expansion. |
| Authority migration | Comparison in progress. | [First transfer](#first-authority-transfer) requires pilot review and approved ownership cutover. |
| Semaphore | Deferred. | Revisit for a concrete operational need. |

Full stage 5 remains open. None of the completed backup or restore stages needs
replay to prepare the remaining work. Retained-payload cleanup is separate and is
not a prerequisite without a demonstrated capacity need.

## Retained synthetic workload

The December 7 synthetic trial timed out during replacement and rolled back.
W-006 completed the separate inventory removal on December 29. Preserve
the verified result below. Both workload failures remain
indexed in [HISTORY](../HISTORY.md).

The read-only comparison matched the archived fixture digest, 3,518
distinct UUIDs, controlled fields and membership. These cover 500 devices,
2,000 interfaces, 500 addresses, 500 address assignments, ten locations,
two prefixes and one each of namespace, status, role, location type,
manufacturer and device type. The only additional relationships observed
were the seven expected content-type bindings. No synthetic DNS view,
zones or records were found. Preserve the unrelated DNS view, the seven
real servers and their references. The three disabled pilot Job definitions
and 32 Job results are execution history outside the inventory receipt.
Preserve that history and backups.

Aaron approved one [retirement](OPERATIONS.md#retire-synthetic-inventory).
The December 29 backup added one snapshot. Capture, upload, integrity
and freshness passed. No restore of that snapshot was performed.
The transaction committed once. Independent readback found zero of the
3,518 UUIDs, seven real devices, all 105 values unchanged, six groups
and ten assignments matching Git. Boot continuity held, five services
were running and HTTPS health returned 200. Do not replay the candidate.
All 21 workload tests and repository hooks passed. The disposable
Nautobot database verified removal, rollback on a failed postcondition
and preservation of unrelated rows. These tests do not measure production
duration. Nautobot owns the private nautobot-retirement-20261229 candidate
and its execution, verification and test receipts through archive review.

## Historical synthetic workload comparison

Aaron agreed this synthetic profile on November 4. It is a test envelope, not a
discovered production inventory. [The operator procedure](OPERATIONS.md#pilot-workload-profile-and-observation)
owns execution and observation details.

| Dimension | Historical accepted test | November synthetic profile |
| --- | --- | --- |
| Locations / devices | 10 / 500 | One site / 200 devices; actual model/relationship representativeness remains to be checked. |
| Interfaces | 2,000 | 800: 20 devices × 24, 140 × 2, 40 × 1. |
| IP assignments | 500 | 2,000: 1,200 IPv4 and 800 IPv6. Benchmark addresses never become network configuration. |
| DNS | None | 800 A, 800 AAAA, 250 PTR, 100 CNAME, 40 TXT and 10 SRV. |
| Jobs | Ten audits, two slots | Ten inventory/DNS audits submitted together; two slots, no writes, bounded queue/completion time. Imports/exports remain separate phases. |
| Media | Directory-only | No uploads in this initial pilot. Populated-media qualification is separate. |

The `--pilot` profile passed native local model validation, rollback, ownership/drift
refusal, repeat import without writes, deterministic exports and Celery audits at
concurrency two. Existing default/expanded datasets remain historical comparison
inputs. Local workstation timings and synthetic backup/restore results do not
establish ARM64 timing or target capacity. Target headroom and pilot stability remain open.

## W-042 application update assessment

December 29. Selected [Nautobot 3.3.2 and DNS Models 3.1.0](../proposals/application-upgrade.json)
for rehearsal on Python 3.12. Retain PostgreSQL and Redis. Weekly
discovery ran December 28. [Weekly delivery](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/WORK.md#tasks-and-findings)
is independent. The [operation record](../manifests/operation.yaml) remains neutral.

The workstation build passed dependency checks, the DNS collision
check and post_upgrade. All seven device UUIDs and 105 values matched
through migration and predecessor recovery from a disposable dump.
All disposable containers and the network were removed.
The first combined run reversed the Redis and PostgreSQL arguments
and stopped at database readiness. Cleanup passed. Named image options
then passed the full command. Retain private Nautobot receipts
nautobot-w042-dp9e4xpz through the first production upgrade and recovery
review. The native build playbook now binds the boot at admission and
checks continuity before watchdog startup and acceptance. Its former
reference to a missing operation field would have blocked admission. The ARM64
context was prepared and the registry configuration verified Python 3.12.16. The [corrected ARM64 build](../HISTORY.md#december-29-arm64-qualification)
passed after the first worker stopped at command discovery. Reuse the
verified native archive. The [isolated predecessor restore](../HISTORY.md#december-29-isolated-restore) passed. The [ARM64 trial](#december-30-attended-trial) later verified candidate recovery. DNS Models changes zone uniqueness and the registrar
URL field. Production had no zones or registrars at review. Preserve
the existing view when comparing restored data.

### December 29 restore preparation

P1. Nautobot owns the [restore source change](https://github.com/Racerx323/homelab-server-configs/commit/3612872416fa111c60b824bf907ad3df1c797c62).
The previous verifier recognized only the original archived snapshots.
The new path checks the additional capture against its independent readback
and the accepted recurring deployment. The eleven receipt hashes and ARM64
archive matched on the target. No backup replay or database retrieval.

The first baseline comparison used the backup member list alone. It
omitted six runtime scripts. Five matched accepted startup and the sixth
matched the historical migration continuation. The complete seventeen
artifacts passed the existing verifier. The five image IDs matched the
load receipt. Recheck service identity and continuity at admission.

The disposable workstation run verified a new dump, candidate migration
and predecessor recovery, then removed its containers and network. The
failure tests covered capture, migration, changed dump, failed restore and
recovery drift. They cannot establish a production write block. The live
launcher still needs a guarded capture without early writer restart and
a tested production recovery path. Do not use the scheduled backup guard
to resume a predecessor after migration.

Nautobot retains private `nautobot-w042-restore-yucp97a1` for restore
inputs, baseline and workstation results through upgrade and recovery
review. The [restore procedure](OPERATIONS.md#on-demand-isolated-restore)
checks the predecessor first. Its existing boundary excludes worker and
scheduler startup. Candidate migration, login and Jobs need subsequent
qualification. Keep the production operation neutral during preparation.

### December 29 dispatch and recovery

P1. On the workstation the existing seven-device import now runs the
[readiness Job](../ansible/scripts/startup-job-probe.py) on a private
two-process worker. A disposable account authenticated on the original
release, on 3.3.2 with DNS Models 3.1.0 and again after restoring the
checkpoint. The Job finished and the worker reported no active, reserved
or scheduled tasks at each check. Inventory and DNS view comparisons
matched. The disposable network and containers were removed. Keep
`dispatch` with the private restore evidence through recovery review.

The [first-install loader](../ansible/scripts/image-load-node.py) requires
empty container and volume lists. It cannot stage a candidate alongside
the active deployment. Keep that protection. The [restore contract](../schemas/application-restore.schema.json)
excludes worker and scheduler startup. Neither the restore approval nor
the CI branch authorizes candidate staging. The December 30 trial used a
separate rootless runtime for the verified ARM64 archive, pinned database
and Redis images, a fresh copy of the verified data and its own cleanup
guard. Preserve the production store and the original retained files.
Use a dedicated test account and readiness Job. Compare DNS views,
zones, inventory, queue state and recovery against the same predecessor.
The production launcher must hold writes across the migration and
restore the exact checkpoint on failure. Never use the initial loader
or restore operation for that purpose.

### December 30 attended trial

W-042, P1. Aaron confirmed one isolated candidate attempt from 09:50
through 12:00 CST on j2-svpi4mf, latest admission 10:45. No production
change or retry. Seven remote inputs matched the accepted private hashes.
The workstation verified separate Podman storage, image export and import,
a loopback-only database connection, mapped application media writes and
container cleanup. This checks the runtime contract only. It cannot establish
ARM64 capacity. The worker uses a disposable application user and limited
swap. Monitor startup, the phase log and recovery independently. Keep the
normal timers and five serving containers unchanged. Retain private
`nautobot-w042-arm64-trial.1Uh8FLPL` for Nautobot through recovery review.

The controller started at 09:50 CST. Admission and initial monitoring
passed. During the first image export, the three-second Podman PID query
timed out. The guard interrupted export after 20 seconds. No database,
migration, checkpoint or Job ran. Cleanup confirmed no trial containers
or environment remained. The postcheck found the same boot, five running
container IDs, image IDs and start times, zero restarts and HTTP 200.
Continuous observation failed. Retain the failed receipt, staged files
and copied payload for review. The attempt is consumed.

The export and observer both used the production Podman store. Lock
contention is plausible but unproven. Check whether kernel process handles
can keep the five admitted identities under observation during export.
Verify exit detection and service drift without changing the three-second
command limit or 15-second coverage limit. Recheck the entire isolated
path before another attempt. Aaron owns a fresh attended window.
The controller must report production readback even on a monitor stop.

Aaron approved a separate second trial on December 30 from 10:00
until 12:00 CST, latest admission 10:45. Same scope and stops. Retain
`nautobot-w042-arm64-second.ou81DcMR` for Nautobot through recovery
review. The trial monitor resolves container PIDs twice before export
and follows kernel process handles alongside the existing systemd,
cgroup, kernel and resource checks. An exit stops the trial even if a PID
is reused. Endpoint comparison runs independently after monitor failure.

A workstation export passed 69 process observations and detected exit.
The target supported handles for all five serving processes. The new
bundle changes only the token, window, monitor selection, PID observation
and failure readback. All seven retained inputs matched again. Tests
covered service drift, boot changes, staging, monitoring and recovery.

#### Trial result and procedure reassessment

At 10:00 CST the second operation passed admission. The logical database
matched. The predecessor, candidate and restored predecessor each passed
login with a disposable account, HTTP health, migration checks, a controlled
Job and worker queue checks. All seven inventory identities and exported
values matched. DNS views matched and zones remained empty. Pilot media
remained directory-only. The candidate phase took 187 seconds and the
recovered predecessor check took 96 seconds. No production migration.

The worker exited zero. Automatic cleanup failed when Podman tried to
remove PostgreSQL before Redis released its network namespace. Redis and
the disposable environment were gone. The SSH controller stalled and
ultimately returned unreachable after its waiting client was closed.
The frozen cleanup action removed the single verified remaining anchor.
Independent readback confirmed no trial containers, volumes or test
environment. The six receipts, host monitor and endpoint comparison
confirmed recovery, the same boot, five unchanged production containers,
active protection timer and HTTP 200. The monitor stopped after settling.
The controller failed. Do not count this as unattended cleanup acceptance.

Both failures involved lifecycle assumptions around Podman. Monitoring
must survive export and teardown must respect network dependencies.
The maintained cleanup now includes dependents and verifies both lists.
A local shared-network pair passed teardown. The SSH change bounds lost
connections without a shared master. Transport cause remains uncertain.
No third attempt. Retain both consumed bundles and private target stores
until authorized retirement. Use the successful transitions for release
review. Before another live bundle, verify the entire affected workflow
including observer loss, ordered cleanup, receipt retrieval and recovery.

[Release transaction](../ansible/scripts/release_transaction.py) now
verifies the producer snapshot delta, integrity, six sections and retained
logical reference. Local failure checks distinguish failed checkpoint,
interrupted migration, changed recovery inputs, failed recovery and a
post-open failure. On the workstation PostgreSQL 17 recovered a pinned
dump into a new database, swapped the names atomically and preserved
the failed database. A disposable runtime user service stayed masked
through stop. The recurring lease excludes concurrent backup and recovery.
Keep production blocked until the actual host controls
prove traffic exclusion, startup protection and matched data recovery.

### December 29 operating friction

W-042, P1. The December 29 CI run passed. Three launchers compared
declared commit IDs without verifying the result. Restore, preservation
and reboot now run local stage tests at ready freeze and bind their
inputs. Four launchers no longer reject unrelated checkout changes.
Fourteen source lists omit operating prose. Exact archived prerequisites,
approved content, the reviewed plan and current host checks remain.
Preserve prior frozen bundles with their original launchers.

The weekly checker now selects two Nautobot hooks and the restore
launcher selects three. Full validation runs each configured local
command once. During earlier publication an inherited Git environment
redirected a fixture into the main checkout. The worktree setting was
corrected and the fixture now clears inherited Git variables. Keep
historical installer, image and runtime consumers until a replacement
proves the same archive and recovery checks. No deletion or republishing.

[Trial preparation](OPERATIONS.md#attended-arm64-candidate-trial) reuses
the accepted restore metadata, native image receipt and logical comparison.
Private assembly and Ansible syntax passed. Invalid approval and expired
window both stopped before transport. The first local health probe lacked
a configured test host. The disposable run stopped before migration and
cleanup passed. Only the fixture received a local host setting.
The corrected AMD64 run passed login, native health, inventory, DNS,
asynchronous dispatch and idle queues through migration and recovery.
All four cleanup checks passed. Nautobot retains private
`nautobot-w042-trial-xdjn9x2l` through upgrade and recovery review.
The separate store, admitted boot, cleanup unit, copied payload and
resource limits still require native observation. The offline validation
runner completed 585 tests including 17 skips. The configuration, schema,
syntax, private storage and secret checks passed. Keep scheduler
acceptance, write exclusion and conditional production recovery open.

### W-042 recovery sequence

1. [Predecessor restoration passed](../HISTORY.md#december-29-isolated-restore).
   Preserve the exact additional capture and its reference. Never replay
   the consumed restore or select the earlier pre-retirement snapshot.
2. [ARM64 migration and predecessor recovery passed](#december-30-attended-trial).
   Preserve the cleanup failure and independent recovery evidence.
3. The [production launcher](../ansible/scripts/run-release.py) is locally
   qualified. Use the [attended procedure](OPERATIONS.md#attended-production-release)
   only with a separate production decision. The rehearsal snapshot cannot
   serve as the rollback point.

#### December 30 production review

Nautobot owns W-042, P1. The first AMD64 release probe stopped before
migration because the metrics directory was read-only. Cleanup passed.
With the deployed temporary metrics mount, the disposable run passed
baseline, migration, login, health, controlled Job, queue and inventory
checks, PostgreSQL 17 recovery from the exact dump, predecessor checks
and ordered cleanup. This used a local account and disposable broker.
The production scheduler did not run. Its implementation resolved in the
probe. Actual scheduler operation requires serving readback.

The local suite passed. Focused checks covered checkpoint failure,
partial drain, interrupted migration and metadata replacement, changed
recovery input, failed recovery, lost observer, timer drift, post-open
reconciliation and one-use rejection. Both plays rejected a local target
without changes. The launcher rejected altered input. Read-only host checks
matched installed backup hashes and discovery pins. Five services were
active with zero restarts. Four timers were enabled.

Retain private review `nautobot-w042-release.6CrR8DXx` through release
and recovery review. It binds the reviewed second trial, candidate,
operator window and sources. Aaron explicitly approved one attended production upgrade and conditional
recovery on j2-svpi4mf for December 30 from 12:00 to 16:00 CST.
Aaron requested immediate start. The revised 11:28 to 15:28 CST window
superseded noon without dispatch of the original bundle. Only the window,
cutoff and one-use token changed. Retain the revised review, decision,
controller and readbacks in the same private record under `early`.

#### December 30 production stop

W-042, P1. The 11:28 CST production attempt failed and is consumed.
Staging, admission and image load passed. During writer shutdown the
scheduler timed out. The journal confirms systemd killed conmon and the
scheduler with SIGKILL. Podman still reported running
after both scheduler and conmon PIDs had disappeared. The scheduler
cgroup was absent. The stop command returned success. Web stopped,
the worker drained and stopped, then the inactive-state check failed.
The partial-drain guard refused to unmask the failed scheduler.
All three writers were unavailable. No checkpoint, upload, migration,
release file replacement or database restore occurred.

Aaron explicitly authorized immediate recovery of the unchanged
predecessor. Readback confirmed the admitted boot, data service
invocations, original files, zero database clients and no credential
residue. The initial readback consumed the rest of the SSH input at
the database query. Removing interactive stdin restored command
delivery. Podman sync still reported running. Forced removal of the
verified dead container reported missing conmon exit status. A fresh
inspection showed exited with zero PIDs. Ordinary removal by the same
full ID succeeded without volume removal. Reset only the failed unit,
removed the three operation masks and requested original service startup.

Recovery passed separately. At 11:38 CST the original services started.
All five image identities matched and restart counters were zero.
The readiness checks initially failed during startup. Worker readiness,
scheduler startup, web startup and internal HTTP 200 followed. At 11:41
both backend addresses and workstation HTTPS returned 200 with TLS
verification on the HTTPS route after initial 503s. All four timer
invocations and unit hashes matched. No controller replay, database
restore, volume removal, reboot or production release change.
The read-only operation monitor has a four-hour limit and remains
separate from writer recovery. Verify expiry before staging retirement.

#### December 30 writer stop qualification

Nautobot, W-042, P1. A disposable active Quadlet lost its Podman
stop handler when masked. This explains why relying on a masked unit
to stop the scheduler was unsafe. The failed production unit's loaded
handler was not captured. The corrected [release transaction](../ansible/scripts/release_transaction.py)
checks the stop handler and admitted writer identities. It stops and
checks the scheduler before web, then drains and stops the worker.
Only after all three containers are absent does it install persistent
masks. Checkpoint and migration still require the full block.

The workstation's Podman 4.9.3 generator required the user configuration
directory and PodmanArgs for the entrypoint. These test adaptations leave
the target Quadlets unchanged. An initial sleep process exited 137
despite a successful stop command. The corrected path detected the
failed unit, checked the original invocation, zero PIDs and no container,
cleared that failure and resumed the same image. A stale container
instead requires manual reconciliation before restart. The regression
checked that this stops before web shutdown or checkpoint.

The [native test](../tests/release_stop_local.py) passed Celery Beat
shutdown and restart using the local predecessor image, in-memory broker
and no network. A start while masked failed as required. The adverse
case also passed. All 15 focused tests passed. Retain the private
`writer-stop` receipts under the production review reference through
recovery review. Local qualification excludes ARM64, production Jobs
and the live manager. The following live result supersedes the local readiness decision.

#### December 30 production migration and recovery

W-042, P1. Upgrade failed. Automatic recovery passed. Retain private
`nautobot-w042-writer-release.aENsdNLW` for Nautobot through recovery
review. Aaron approved one corrected production upgrade and conditional
recovery on j2-svpi4mf, December 30 11:58–15:58 CST. Dispatch at 11:59
consumed it. Only writer handling, tests, window, cutoff and token changed.
Fifteen tests, syntax, bundle and host checks passed. No replay.

At 12:04 CST scheduler and web stopped cleanly. Worker drain and stop
passed by 12:05. Writer masks, fresh checkpoint and verification passed.
Migration started at 12:07:31. The migration container exited 1 and the
controller recorded failure at 12:09:36. The preserved failed database
has 498 migration records versus 481 on the predecessor. Candidate
acceptance and release metadata refresh did not run.

The exact checkpoint restored at 12:09:54. Logical identity and media
matched. The predecessor passed isolated login, Job, queue and inventory
checks before reopening at 12:12:05. Serving readback passed at 12:14:58.
The controller exited 1 to preserve the failed upgrade. The new monitor
exited successfully. Independent checks confirmed Nautobot 3.2.3 and DNS
Models 2.3.0, five original images, zero restarts, unchanged data service
invocations, boot, artifacts, backup binding and four timers. No release
helpers, writer masks or transient checkpoint credentials remained.
Both backend addresses returned 200. Workstation HTTPS recovered from
503 to 200 with verified TLS at 12:15. Check the next scheduled backup
separately. Retain both databases, checkpoint, candidate and prior
staging pending separately authorized retirement.

#### December 30 procedure reassessment

Nautobot owns W-042, P1. Hold new bundles and approval requests.
The export monitor, helper cleanup, masked scheduler stop and migration
failures span one objective. Each review credited the most recent fix
without checking the next command and its error path through recovery.
The generic runner closed both temporary streams on failure. The release
container disabled logging. An outer log could only retain the generic
exception. The failed database adds 17 migration rows, ending at
virtualization 0031 at 12:09:26 CST. Only `post_upgrade` writes migrations
in this sequence. A recorded migration cannot distinguish a later migration,
a signal or a subsequent management task. The failed database has both new DNS tables
and permission rows for the new DNS and archive models. The exact
error remains unknown.

| Transition | Evidence and limit |
| --- | --- |
| Export and rehearsal | The second ARM64 copy migrated and restored. It used a writable application container and isolated credentials. Cleanup needed intervention. |
| Admission through checkpoint | Production demonstrated monitoring, ordered stops, fencing and a new verified checkpoint on the corrected attempt. The local probe substitutes a client count for real fencing and skips the lease and upload. |
| Migration and checks | Production used a read-only container with temporary writable mounts and the actual database. Local seeded data and workstation images cannot establish compatibility with that state. |
| Recovery and reopening | Production restored and reopened the predecessor. Failed recovery containment and post-open failure handling have simulated coverage. Never restore automatically after opening. |
| Candidate acceptance | Candidate metadata installation, service reopening, discovery refresh and the next backup remain unproved together. Source identity and syntax checks cannot establish those outcomes. |

During local verification, Podman exited 125 creating the baseline
container. The saved error showed its database write hit the 4 MiB file
limit. That differs from production exit 1. The release runner now bounds
each output stream directly for image loading, broker creation and application
probes. It saves the command marker, status, timing and redacted output
before cleanup. The controller identified the failed upgrade and serving
predecessor from the retained production result without replaying it.
The 19 focused checks include timeout, output overflow, native file writes,
cleanup after failure, private receipt readback and recovery status.

The successful workstation candidate and failed production database
each recorded 498 migrations. All 17 new names matched in order.
The candidate runs cache clearing, path tracing, static collection,
stale type removal and other tasks after migration. The records cannot
show which tasks completed. The workstation seed omits production history.

Both disposable restores passed. With only the local database set to
read-only, the real probe recorded `post_upgrade`, exit 1 and the
rejected ALTER TABLE statement. The original receipt matched after
restoration, predecessor checks and helper removal. Final cleanup
passed. This deliberate failure tests diagnostics only. Full local
validation passed with its configured skips. Retain the private
`nautobot-w042-diagnostics` receipts under Nautobot ownership until
the release review and separately authorized retirement.

#### December 30 checkpoint comparison

Nautobot, W-042, P1. The old launcher limited every file its child
processes could write to 4 MiB. A networkless test confirmed Podman passed
that limit into the application. Two packaged source maps are about 8 and
13 MiB. With the limit, Django static collection failed with errno 27.
With the corrected pipe capture it copied 1,928 files. Both used the same
candidate and 256 MiB temporary static directory. Changing the directory
size would leave the per-file limit in place.

Aaron authorized streaming the retained pre-upgrade dump into an isolated
workstation database. No production passwords or environment files were
needed. The initial input failed validation before restore. Moving the
digest check ahead of container startup verified the complete stream.
PostgreSQL used temporary memory storage and fresh local credentials.
Only the disposable admin password was replaced in the restored data.

| Observation | Migration rows | Expired sessions | Job results | Content types | Permissions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Checkpoint before migration | 481 | 2 | 35 | 204 | 818 |
| Retained failed production database | 498 | 2 | 35 | 212 | 842 |
| Disposable migration with inherited file limit reproduced inside the app | 498 | 2 | 35 | 212 | 842 |
| Corrected migration before the test Job | 498 | 0 | 35 | 212 | 842 |

The restricted run exited 1 inside `post_upgrade` at `collectstatic` with
“File too large”. It matched all 17 new production migrations in order.
The full local migration histories matched across both paths. The original
production exception was lost. This is a reproduced cause consistent with
the retained evidence, not a recovered production traceback.

The host uses ARM64 and the workstation uses AMD64. Configuration and Job
source files matched by hash. The app ran as UID 999 with a read-only root,
the release mounts, 1,536 MiB memory limit, two CPUs and 256-process limit.
The earlier ARM64 rehearsal used a different launcher and a writable root.
The service and system manager defaults on the host allow unrestricted
file sizes. The corrected runner bounds each output pipe separately.

Four rendered Quadlets and three metadata files matched host hashes.
Local installation and reversal verified all seven files and a temporary
backup binding. In a network-disabled user namespace the discovery playbook
refused a mismatched prior digest before writes and refreshed both files
with matching digests. The test used local transport and a private directory.
The first configuration check rejected a path without a supported extension.
The successful run used the release configuration.

The candidate passed inventory, versions, DNS, login, health, worker,
readiness Job, queue and logical database checks. The failed run and the
successful run each restored the local checkpoint into a new database.
The logical comparisons covered table contents, definitions and sequences
before the predecessor probes could write. The test exercised the real
database swap and verification in isolation. The launcher’s decisions
on failed restore, observer loss and post-open failures retain separate
test coverage.

Predecessor verification, diagnostic readback and cleanup passed.
No test containers, networks, secrets or private image store remained.
All four host timers retained their unit hashes and invocations. The five
services were active. Local validation passed with configured skips,
including all 20 focused release tests. The workspace verifier covered
the five changed paths. The evidence audit found no coverage gaps.
Nautobot retains private `nautobot-w042-limit-comparison-kwkswhjs`
through release review and separately authorized retirement.

The installed recurring helper still limits native files for other calls.
Its identity checks and logical reads do not collect static files. The
restore streams dump bytes to PostgreSQL, which writes in its own process.
A large Podman store write can still fail and shared helper errors remain
generic. Keep that risk with Nautobot when reviewing the remaining command
paths. No installed backup service changed.

#### December 30 corrected release review

W-042, P1. Nautobot reviewed the corrected launcher against the serving
predecessor from 13:12 to 13:15 CST. The six changed inputs match the
checkpoint comparison record. Three affect execution or reporting and
three are tests. The release archive, five running images, 17 service
artifacts and 32 backup runtime files matched. The five services showed
zero restarts. All backend health checks and workstation TLS passed.
Seven devices, no DNS zones, no media files and idle queues matched the
pilot. Four timers were scheduled. The backup and recovery services were
idle after success. The notification timer remains in service.

The old process limit no longer reaches the release application, temporary
broker or image loader. Their captured streams still fail at 4 MiB each.
The shared backup helper retains a per-file limit on other calls. Its
largest observed Podman database file was below that limit at review.
A failure can still interrupt a backup or recovery. The logical comparison
and capture ceilings apply independently of free disk space.

| Measurement | December 30 observation | Current boundary |
| --- | ---: | ---: |
| Serialized database rows | 4,948 | 1,000,000 |
| Serialized row data | 31.55 MiB | 256 MiB |
| Previous checkpoint logical scans | 4.59 and 4.69 seconds | 20 seconds per scan |
| Previous checkpoint custom dump | 4.98 MiB | 1 GiB |
| Local retained payloads | 20.24 MiB | 8 GiB including the next capture allowance |

Nautobot owns a P1 follow-up before inventory expansion. Compare measured
growth and duration with the capture and restore bounds, review shared
process limits and prove early warning and recovery on larger inputs.
No automatic growth adjustment or advance warning was demonstrated.
Keep this open after release acceptance. The pilot still requires empty
media and exactly seven devices.

The offline launcher verified the reviewed bundle. Both playbook syntax
checks and 20 focused tests passed. Aaron owns the decision for one
attended attempt from 13:15 to 17:15 CST on December 30. Begin staging by
14:30 and verify at least 150 minutes remain at dispatch. Reserve the last
hour for recovery. Recheck readiness at admission. A missed window or
changed candidate requires a new review. The decision and outcome follow below.

Only live execution can establish candidate service activation, external
access, timer continuity through the change, discovery refresh and the
next scheduled backup. Keep the original failures and both databases.
Retain the private `nautobot-w042-review-4rMVW63o` receipts under Nautobot
ownership through release review and separately authorized retirement.

#### December 30 checkpoint timeout

W-042, P1. Aaron approved the corrected release and conditional recovery.
The 13:17 CST launch consumed the decision. The monitored scheduler,
web and worker stops passed. Capture began at 13:24:43. The producer
started upload at 13:25:38. Restic reported repeated “internal incident”
errors reading a repository index. Upload eventually exited zero and
one new snapshot appeared by 13:29:23. Only about 20 seconds of the
shared 300-second budget remained for the full repository read.
The producer recorded an integrity command timeout at 13:29:44.
Verification was incomplete at reopening. See the independent readback below.

The migration never started. No database restore or pin change occurred.
The launcher verified the unchanged predecessor and reopened at 13:29:50.
Serving readback passed at 13:32:43. The controller exited 1 and the
monitor exited successfully. External HTTPS returned 503 during startup
and 200 with verified TLS at 13:33:40. All five original images, runtime
hashes, backup and discovery pins, boot, data service invocations and
timers matched. Checks found zero restarts, empty queues, seven devices,
481 migrations and no helper, mask or transient credential residue.
Retain the new snapshot, payload and private review evidence with the
earlier attempts. No replay or automatic deletion.

The verifier indexed an exit status that the timed-out producer could
never record. A local correction now reports the producer phase and
recognized reason first. Missing evidence still blocks migration. The
consumed bundle remains unchanged. The backup helper itself discards
temporary command errors. The read-only observation captured the index
retries while the command was running.

#### Checkpoint and retention design

December 30, W-042, P1. An independent read-only check on j2-svpi4mf
matched the one added snapshot among 63 to its repository, host, tag
and path. All six streamed files matched the retained payload and receipt
hashes. The full repository read passed in 16.31 seconds. No locks were
visible before or after. This establishes availability at readback only.
It does not establish the cause of the index errors or prove an application
restore. Nautobot owns private evidence `nautobot-w042-integrity-uF7Jdx8p`
and the earlier review through release review and authorized retirement.

The release used the installed template's 300 seconds for one combined
operation. The scheduled path budgets capture and upload separately.
Host receipts show the following elapsed seconds. The split upload starts
with a completed local capture. Its first column excludes capture time.

| Host observations | Before upload | Upload and listing | Integrity and close |
| --- | ---: | ---: | ---: |
| 57 successful split uploads | 4.07–8.83 | 5.22–16.95 | 4.93–25.93 |
| Earlier combined success | 31.23 | 10.69 | 19.35 |
| December 30 timeout | 54.44 | 225.60 | 20.10 interrupted |

Seven index retries preceded successful publication. Combining the observed
delay and initial work with the longest successful final interval would
take 305.97 seconds. A December 2 upload also exhausted its budget without
a new snapshot. Neither observation supports a fixed increase.

Aaron clarified that W-042 covers failed migration recovery. I incorrectly
made disk loss a release requirement. The automatic restore already reads
the private local dump. Scheduled protection owns off-host recovery.
The previous release shared the nightly host and tag. The retention preview
groups by host and tags with seven daily, five weekly and twelve monthly
points. A disposable Restic 0.16.4 preview with an older day present
selected the later same-tag attempt over the morning backup. A different
tag left the morning selection intact. This was a local policy test.
No live deletion or retention change occurred. Protect previously mixed
points during any later cleanup review.

The workstation updater now requests capture only. Verification binds
the producer receipt, payload, logical reference and original images.
The existing 300-second ceiling now covers local production of the files,
including dump validation. No remote retry or full repository read runs
under that clock. On the Pi, 53 successful capture-only receipts using
logical references and the same ceiling took 22.99–24.30 seconds from
request through completion (median 23.40). These observations support
current use, without establishing a growth limit or total downtime.
Review actual capture duration and bytes from scheduled receipts
before release and after growth. Hold on inadequate margin against the
configured budget, section sizes, free space or remaining recovery time.
Shared preparation still resolves credentials and checks the Restic binary.
The repository service incident and recurring upload retry budget remain
separate follow-up for Nautobot protection at the next scheduled review.

Local checks passed for capture and rejection of drift, replay, mixed
receipts and insufficient recovery time. The disposable PostgreSQL
rehearsal migrated from 481 to 498 entries, validated the candidate and
restored the original state. A forced read-only failure preserved the
diagnostic through recovery and cleanup. The rehearsal uses a direct
dump. The capture test substitutes the section commands. Verify the
handoff with the real section commands before another production review.

Qualification scope. Use the existing disposable seven-device rehearsal.
Run the real section encoders and validator, verify the private capture,
reject a changed file, then force a failure after candidate verification.
Stop when the updater restores the exact local point, independently
confirms predecessor data, preserves the failed database and completes
cleanup, or when the first unresolved difference blocks that proof.
Workstation checks cannot establish host capacity or live service control.

December 30 local rehearsal. The first run stopped during the pre-dump
logical check. The predecessor verified without migration. A networkless
container reproduced Podman exit 125 on a database write and the next
listing under the helper's inherited 4 MiB limit. Both commands passed
without that limit. This reproduces a workstation failure mechanism.
The original error text was unavailable. The earlier production Restic
timeout is a separate incident.

The maintained capture helper now limits each output pipe and records
safe native diagnostics in failure order. A fresh schedule uses that
source. At rehearsal the host still ran the earlier helper.
Nautobot owns review of the adapter update and the exact installed
runtime before any new upgrade. Preserve accepted hashes until verified
installation. The failed-preflight replacement procedure requires its
own qualifying incident. Never manufacture that state to install a fix.
Nautobot retains private `nautobot-w042-capture.ZDwApTUq` for comparison
through release review and separately authorized retirement.

December 30 corrected workstation run. All six encoders, pre/post logical
checks and dump validation passed in 16.8 seconds including local verification.
Truncated media blocked restore. After rechecking the original point, migration,
login, inventory, DNS, worker, Job and idle queue checks passed. Deliberate
candidate rejection triggered the real conditional recovery branch. The local
receipt IDs matched. PostgreSQL preserved the candidate with 498 migrations
and restored 481 with the predecessor logical identity. Predecessor checks
and disposable cleanup passed. No remote upload occurred.

The adapter used synthetic data, a private network, local metadata, a sample
network Quadlet and workstation Restic 0.16.4 for the version check. It
replaced host identity, provider, service control, lease and reopening with
local checks. The launcher now rejects a mismatched accepted helper.
A separate audit found process limits on admission and monitor Podman
queries. The maintained collectors bound their pipes instead. Their tests
cover large child files, oversized streams and known error diagnostics.
The rehearsal did not exercise host admission or monitored service transitions.
Keep any production change separate from this workstation result.

December 30 adapter maintenance. W-042 covers one attended atomic
replacement of the backup helper on j2-svpi4mf. Check the full runtime,
completed state, idle backup, service and timer identities under the
three existing locks. Verify health before and after and independently
read back the installed bytes. Restore the original only after this
operation's own swap fails verification. Stop on drift. No service
restart, timer change, backup, application update or replay. Retain
the original identity and receipts privately through maintenance review.

At 14:52 CST the first installation stopped before replacement. The
notification service ran from 14:52:43 to 14:52:44 and exited successfully.
All 32 original files matched and no temporary file remained. The
one-use attempt is consumed. A fresh check between timer triggers found
unchanged service identities, state and source. Keep the private
`nautobot-w042-maintenance.MU3vjeKV` receipts and verified original under
Nautobot ownership through the scheduled review and authorized retirement.

At 14:55 CST Aaron's fresh approval covered one helper-only installation
and conditional rollback. The reviewed adapter passed the ARM64 check
in memory. The launcher held the existing locks, replaced only the helper
and verified health. Independent readback confirmed the same boot, all
32 runtime identities, completed backup state, unchanged five service and
four timer invocations, zero restarts and no staging residue. No rollback,
backup, upgrade, timer edit or service restart occurred. Installation is
accepted. The live scheduled cycle and upgrade remain separate.

On December 31 review the retained 03:20 CST capture and 04:05 freshness
receipts during waking hours. Nautobot owns the check. Confirm six
section identities, logical reference, writer recovery, upload, snapshot
and full integrity. Investigate any observed failure under W-033.
Do not repeat the capture to fill missing evidence.

Retain prior uploaded snapshots and local payloads. Keep the new local
checkpoint through verified recovery or acceptance. After success,
verify a backup with candidate metadata and test isolated restore before
considering retirement of the predecessor. Do not automatically delete
on either outcome. Reconcile the December 31 03:20 CST scheduled capture
and 04:05 freshness independently. The overnight review is separate from
release admission. W-042 remains open.

#### December 30 afternoon release review

At 15:04 CST the read-only baseline on j2-svpi4mf matched the installed
adapter, all 32 runtime files, current discovery metadata and the reviewed
ARM64 archive. The five services had zero restarts. Four timers were
active. The revised admission collector and two-service monitor sample
passed. Available memory was 5,865 MiB. The local payloads used 25.4 MiB
with room for the configured checkpoint allowance. Seven devices, zero
zones, 481 migrations, directory-only media and an empty broker matched
the pilot. HTTPS and administrator credential access passed. The host
credential check covered metadata only. Recheck the worker during drain.

The 34-input release proposes Nautobot 3.3.2 and DNS Models 3.1.0.
The eight application and backup file changes were derived in memory.
The controller recognized the disposable local recovery receipts. Both
playbook syntax checks and 93 focused tests passed. Preserve the private
`nautobot-w042-review-jFppYsPw` review with Nautobot until release
review and separately approved retirement. No decision or dispatch yet.

One attended operation is proposed for December 30 from 15:00 through
19:00 CST. Start staging by 16:15. Require at least 150 minutes left
at dispatch. Reserve the last hour for recovery. Recheck host, current
boot continuity, monitoring, timers, credentials and capacity. Stop on
drift. Follow the [release procedure](OPERATIONS.md#application-upgrades)
for writer isolation, local checkpoint, migration, acceptance and recovery.
Only a live operation can establish activation, reopening, discovery refresh
and externally verified availability together. No replay or automatic
restore after reopening. No approval carries to another bundle.

#### December 30 production upgrade

Aaron approved the reviewed operation and conditional recovery. The
15:12 CST launch on j2-svpi4mf succeeded. The scheduler, web and worker
stopped. All six checkpoint sections passed locally without an upload.
The candidate passed isolated verification and reopened without recovery.
The controller exited successfully and refreshed both discovery files.

Public HTTPS returned 503 during reopening, including after internal
readiness. Health and login returned 200 through Caddy at 15:28 CST.
A second trusted health request passed. Independent readback confirmed
Nautobot 3.3.2, DNS Models 3.1.0, five running services with zero restarts,
unchanged PostgreSQL and Redis invocations, seven devices, zero zones,
498 migrations, matching media directories and an empty broker. The
admitted boot and timers matched. No release helpers, masks or temporary
credentials remained in the checked paths. Both discovery files and all
32 runtime files matched the derived candidate. The first independent
comparison had a quoting error and the second retained the old migration
count. Corrected read-only checks passed without replay.

Nautobot owns the private review above through release reconciliation.
Use its `accepted3/cycle-expected.json` for the December 31 03:20 CST
backup and 04:05 freshness [review](OPERATIONS.md#nightly-protection-and-incident-response).
Check upload, snapshot identity, integrity, service recovery and cleanup.
The desired state, schema, ARM64 build inputs, lockfile, runtime image,
qualification result and serving record now reflect the deployed pair.
Independent archive readback verified 378,742,784 bytes and the digest.
The build record preserves the original native test identity separately
from the updated local suite. The offline build selected the serving pair.
The independent runtime map matched all 32 entries. The release validator
matched the private image record and reproduced the deployed YAML.
All 37 applicable hooks passed across runs. The reboot hook detected
concurrent source edits and passed again on stable inputs. No new build,
replacement installation or production upgrade ran during reconciliation.
The deployment and scheduled protection records remain distinct.

Nautobot owns the remaining W-042 work. Review the scheduled receipts
and independently confirm the snapshot before preparing an isolated
restore under separate authority. Keep the checkpoint until restore
acceptance. For replacement deployment, archive the reviewed qualification
result under an annotated tag and verify the [loader and renderer](OPERATIONS.md#release-records-and-replacement-hosts).
The old tag certifies only the predecessor. Preserve both release inputs
through archive verification. No publication or new live action is implied.
Retain local staging for separate retirement approval.

Aaron's one-time Apprise check-in for December 31 at 07:15 CST was
verified under standing authority. The private review holds
`checkin-receipt.json` through delivery review and retirement. If missed,
resume Codex before the next nightly cycle replaces current state.
No console or overnight attendance is required for this review.

### Upgrade readiness before inventory cutover

W-006 continues read-only comparisons. Git owns membership until the
first consumer decision after upgrade and recovery qualification.
The [workstation rehearsal](OPERATIONS.md#application-upgrade-rehearsal)
uses the reviewed inventory export and cannot close the production check.

### Component coverage and gaps

The [desired baseline](../manifests/desired-state.yaml) supplies versions,
release lines and digests. Scheduled discovery checks running identities
for all five containers against that baseline and the qualified application
image. The three application roles share one custom build. Refresh the
checker copies after acceptance or a later check can flag baseline drift.
Host packages stay under fleet APT maintenance.

| Candidate | Current coverage | Required before qualification |
| --- | --- | --- |
| Nautobot alone | Candidate ARM64 image Python, version-specific core requirement and pinned DNS Models wheel. | Verify build dependencies, plugin behavior and migration notes. |
| DNS Models alone | Hash and metadata of the candidate wheel against installed Nautobot and Python. | Pin additional dependencies and rebuild the shared application image. |
| Core and plugin together | Candidate wheel against the candidate core and image Python, independent of either single change. | Qualify the selected pair as one image. |
| PostgreSQL | ARM64 digest and image version on line 17. | Verify database support, extensions, storage, migrations and restore. |
| Redis | ARM64 digest and image version on line 7.4. | Verify client, queue, authentication and persistence across restart. |

### Acceptance gaps

1. **Discovery and notification.** The December 19 review found hidden
   Python conflicts, missing requirements treated as matches and a
   dependency error that stopped discovery. The [offline tests](../tests/test_release_check.py)
   now use hashed in-memory wheels and independent registry responses
   to exercise those cases without upstream calls. They cover a pair
   that passes while each single choice fails, database line changes,
   rebuilds, incomplete discovery and changed reminder decisions. The
   existing tests also cover sender retries and failed delivery. The
   separate staging handoff skipped because another Caddy operation
   is registered. Real upstream metadata, channel rendering and receipt
   remain unverified for this revision.
2. **Release qualification.** Reuse [image qualification](../ansible/playbooks/qualify-image.yaml)
   and [isolated restore](OPERATIONS.md#on-demand-isolated-restore).
   The selected pair passed the inventory rehearsal. The [isolated predecessor restore](../HISTORY.md#december-29-isolated-restore) passed. The [ARM64 trial](#december-30-attended-trial) later verified candidate recovery.
   Bind pinned ARM64 images, wheel and dependency hashes, configuration
   and prior accepted identities. Rehearse against a disposable restored
   copy, including migration failure, populated media, restored serving,
   login, DNS Models data, Job execution and recovery. Prior snapshot
   restoration cannot establish reversibility of a new schema.
3. **Approval.** The [operator procedure](OPERATIONS.md#application-upgrades)
   defines selection, review and recovery. A release alert permits no
   mutation. Present one exact reviewed stage, target, changes, outage,
   checkpoint, stop conditions and conditional recovery per proposal.
   Recheck the approved bundle and baseline before execution. Return for
   a new decision if the candidate, migration or recovery scope changes.
4. **Deployment.** The [checker installer](../ansible/playbooks/install-release-check.yaml)
   refuses existing installations and retained delivery state. W-015
   uses the [two-file replacement](../ansible/playbooks/replace-release-check.yaml) to preserve timer and reminder history.
   Separately, use the existing Ansible and rootless Quadlet lifecycle
   for an application upgrade. Bind writer quiescence, backup schedule
   coordination, database and cache readiness, selected image changes,
   explicit post_upgrade and ordered restart to the reviewed stage.
   Keep migration out of routine startup. Verify all five roles, access,
   Jobs, data integrity and readiness for the next backup before acceptance.
5. **Recovery and closeout.** Record the exact restorable snapshot and
   matching logical reference, previous images, configuration and media.
   Establish the last safe image-only rollback point. Once schema or data
   compatibility is lost, keep writers stopped and use the rehearsed,
   authorized data restoration path. Reconcile queued work and writes
   since the checkpoint before reopening. Repeat service and backup
   checks after recovery. Hold for manual intervention on uncertain
   state. Preserve the original failure. On success reconcile desired,
   qualified and accepted identities, installed checker inputs and
   terminal evidence before declaring the update complete.

## Operational follow-ups

W-031 is open for Nautobot recurring protection, separate from the
weekly checker. December 29. The [paired route](../../changes/2026-12-19-caddy-notification-integration/RESULT.md#paired-activation)
is live. Preserve the current sender until the service binding, controlled
HTTPS delivery, destination receipt and queue recovery are verified.

December 25. Ten local notification checks passed including the existing
user service and a disposable TLS failure and recovery pair. The first
test patched the global connection class, breaking its constructor.
The corrected test substitutes only the candidate connection binding.
No live submission or destination evidence. Keep the installed path
until the proposed recurring identity, unit credentials, both edges and
delivery are verified. The HTTP sender cannot qualify HTTPS. Exercise the proposed
[dedicated transport](../ansible/scripts/recurring_https.py) with the existing
queue and a local TLS endpoint. Check failure, recovery and rejection
without using live credentials or destinations. Return verified secure
delivery and recovery or an explicit exception to [Notification W-034](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/WORK.md).
See [original scope](https://github.com/Racerx323/personal-codex-skills/blob/main/changes/2026-12-15-engineering-methodology/WORK.md#service-handoffs). No cutover authorized.

- **Credential rotation:** Aaron owns rotation by January 13, 2027 at 21:17:52 UTC;
  the accepted token expires January 27, 2027 at 21:17:52 UTC. Provider state was
  not refreshed in this audit. Use the protected credential procedure.
- **Recovery inputs:** use the accepted snapshot/reference contract, not a new
  workstation store. Preserve the historical ownership receipt until retained
  fixture disposition is resolved. W-017 tracks verification for that conditional
  future operation, not a general deployment gate.
- **Historical failures and payloads:** keep consumed definitions and evidence;
  cleanup requires verified ownership and separate scope. Historical controller
  interruption and credential-finalizer evidence limits remain recorded.
- **Storage handoff.** Retired the old standalone diagnostic, UAS and
  rollback launchers, playbooks and their self-tests. Use host-storage
  for future transport work. Keep the baseline's inline rollback tasks.
- **Validation cost:** W-019/W-020 record narrowed pre-commit selectors and the
  repository-test audit. W-018 now shares the upload tree definition and
  provider acceptance across the two Restic preflights. Retain distinct
  mutation scopes. The clean operation slot supersedes the old convergence
  handoff. Check historical stage pins before preparing any successor.
- **Migration continuation.** Version 2 derives progress identities from
  the reviewed modules. All 493 keys and source hashes matched the earlier
  manifest. The 423 applied rows and non-atomic exceptions remain separate.
  Bind both verifiers and the manifest together for future operations.
  Require native graph, source and cold-copy checks before continuation.
- **December 28 test review.** The startup suite now shares one local Ansible
  loop for start failure, terminal readiness and retry exhaustion. All three
  stop before the next role. Both readiness failures preserve diagnostics.
  The suite ran 49 tests with one optional wheel test skipped. Next compare
  workload orchestration with session checks before retiring any overlap.
  Keep real startup, backup, restore, credential and failure-path coverage.

## Record ownership

The [master plan](NAUTOBOT_DEPLOYMENT_PLAN.md) owns architecture and acceptance;
[OPERATIONS](OPERATIONS.md) owns repeatable procedures; manifests own desired,
accepted and active state. HISTORY owns terminal outcomes. CHECKPOINT is navigation
only. The [workload ledger](../manifests/workload-review.json) records findings and closure evidence. W-004 tracks the production workload and pilot.

The pre-audit roadmap at commit `7617734` retains detailed historical narratives;
current instructions do not require private preparation notes or approval files.
SMART, Webmin, host transport and Caddy remain owner-controlled components.

## December 19 pilot evidence review

The December 7 inventory capture contains 120 samples. The December 8
backup window contains 564 samples from 03:18 to 04:05 CST, on the
baseline boot. The largest sample gap in either capture was under 5.01
seconds. Minimum available memory was at least 5.73 GiB in both, with
no sampled swap use, OOM kills or throttling. Peak temperature was under
62 C. These results address observed headroom only.

The December 8 primary receipt spans 03:20 to 03:25:43 CST. Local checks
passed but the receipt explicitly withheld acceptance. Correlate the
scheduled invocation and journal, retained trees, repository and snapshot
identity, alert receipt and recovery. Seven consecutive complete daily
records were unavailable in the reviewed pilot evidence. The owner must
resolve gaps before counting the interval. No live inspection occurred.

## December 19 host receipts

Nautobot recovered December 8–14 producer records from the seven
staging trees. Each showed matching capture and upload identities and
six content hashes, successful pause, resume, health, upload and
integrity checks, one new snapshot, completed disposal and logical
equality. The seven snapshot IDs were distinct. December 8 matched
the original controller receipt. December 16 and 17 also passed
these checks for the Netdata review.

The host journal starts December 16 at 20:05 CST. The observed boot
differs from the pilot baseline. These records cannot establish the
original timer triggers, continuous operation or recovery. Seek archived
manager journals and compare older trees and latches. Verify repository
and snapshot identity under the approved credential boundary and
reconcile any state-change alerts with recipient evidence. Keep the
historical seven-day result incomplete. Use the [current criterion](#duration-review) for expansion.

Private evidence `overdue-20261219.yLvCgh5Y` contains the bounded producer and
journal checks. Nautobot retains them through pilot disposition.

## Check-in handoff

Rotation planning allows a week of lead time. The minute cutoff below rounds the deadline down. If missed, check remaining validity and escalate to Aaron. No credential change is authorized. The [scheduled check-in](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/RESULT.md#standing-reminders) prompts Aaron to resume. Confirm delivery at review.

## Portfolio reviews

W-043. Rotation remains with Aaron. The [portfolio summary](#portfolio) owns the scheduled review.

## Weekly sender readiness

Before the December 22 replacement, [Notification W-015](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/RESULT.md#weekly-sender-dns-return) was on hold. On j2-svpi4mf the checker was idle, timer enabled and active, next trigger December 28 at 09:49:51 CST. The loaded service had no drop-ins or pending reload and zero typed credential bindings. The protected password and both edge verifier files already exist. Preserve them. Metadata cannot establish a password match.

The service user initially received NXDOMAIN for apprise.local.theama.co. Both VIPs passed independent TLS 1.3 verification with the intended hostname. After [the approved DNS update](https://github.com/Racerx323/homelab-dns/blob/main/Unbound/docs/host-record-deployment.md#apprise-weekly-sender-readiness), service-user resolution and TLS passed for both VIPs. No DNS override for service use. [Replacement accepted](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/RESULT.md#december-22-weekly-acceptance) on December 22 against W-030. The checker and service changed. Timer, manifests and delivery history matched. One controlled check reached all three destinations. The timer resumed. Use the [replacement procedure](OPERATIONS.md#weekly-checker-transport) for later approved changes. Never reuse the consumed record.

## Portfolio

```json
{
  "schema": 1,
  "owner": "homelab-server-configs",
  "project": "nautobot",
  "status": "in-progress",
  "last_reconciled": "2026-12-30",
  "next_action": "W-042",
  "blocked_by": [
    "W-042 awaits the first scheduled backup, freshness review and isolated restore for Nautobot 3.3.2. Replacement deployment needs the matching annotated image archive.",
    "W-031 needs service binding, controlled HTTPS delivery, receipt and queue recovery before sender replacement.",
    "W-006 keeps Git authoritative until Aaron approves membership cutover."
  ],
  "decisions": [],
  "reviews": [
    {
      "task": "W-042",
      "due": "2026-12-31",
      "kind": "review",
      "resume": "2026-12-31T07:15-06:00",
      "reminder": "verified",
      "owner": "Aaron",
      "step": "Resume Codex to verify backup and freshness and reconcile release records",
      "deadline": "2027-01-01T03:20-06:00",
      "evidence": "December 31 scheduled cycle, snapshot integrity and freshness receipts"
    },
    {
      "task": "W-043",
      "due": "2027-01-06",
      "kind": "review",
      "resume": "2027-01-06T09:00-06:00",
      "reminder": "verified",
      "owner": "Aaron",
      "step": "Arrange credential rotation before the deadline",
      "evidence": "Protected credential procedure and provider expiry",
      "deadline": "2027-01-13T15:17-06:00"
    }
  ]
}
```
