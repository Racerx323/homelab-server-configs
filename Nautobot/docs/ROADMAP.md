# Nautobot roadmap and acceptance status

For an existing installation, go directly to [sign-in](OPERATIONS.md#browser-access),
[upgrades](OPERATIONS.md#application-upgrades), [backup incidents](OPERATIONS.md#nightly-protection-and-incident-response)
or [isolated restore](OPERATIONS.md#on-demand-isolated-restore).
Use the [deployment plan](NAUTOBOT_DEPLOYMENT_PLAN.md) for a new host.

## Current next action

December 29. Prepare the [fresh interval](#fresh-observation-interval)
for W-004. Recurring protection needs a dedicated verifier and live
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

### Fresh observation interval

December 29. The pinned Pi 4 returned zero journal entries for December
8 through 14. The oldest listed boot begins December 27. The retained
controller directory has one daily result, with local checks passed
and acceptance withheld. No independent seven-day archive was found
there. Preserve the [producer receipts](#december-19-host-receipts).

1. Before starting, review stage 5 and the [pilot procedure](OPERATIONS.md#production-pilot-observation).
   Record inventory, images, configuration and recovery reference. Confirm
   monitoring, retention, independent snapshot access and automatic
   overnight collection. Aaron owns outage response. The start time remains
   unset. Do not count the December observations toward this interval.
2. Run [observe-pilot.py](../ansible/scripts/observe-pilot.py) baseline
   against the admitted Pi 4. For each of seven consecutive 24-hour periods
   collect the 03:20 Chicago timer trigger, invocation, journal and 04:05
   freshness outcome. Both timers were present on December 29. Read the
   daily result before the next cycle replaces state. Compare snapshots
   independently, older trees, latches, service health and any alerts.
3. Sample an ordinary inventory task outside backup and a natural scheduled
   backup through writer recovery separately. Use five-second samples,
   the fifteen-second gap limit and the resource thresholds in Operations.
   Preserve failures. Missing proof leaves acceptance open. Resolve any
   incident or material runtime change before starting a new interval.
   No replay, timer changes or observation start occurred.

### Recurring sender qualification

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
| Application runtime | Private application startup accepted September 23. Pinned Nautobot 3.2.3 / DNS Models 2.3.0 and service artifacts are recorded. | No version upgrade is implied. Public-route/browser acceptance belongs to Caddy onboarding. |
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
| Caddy and seven-day pilot | The published route, DNS and controller browser login passed. Seven-day pilot acceptance remains open. | Resolve seven-day continuity and independent recovery evidence. Retain the two measured phases. |
| Authority migration and Semaphore | Not accepted. | Exact data-domain reconciliation, explicit ownership cutover and required soak remain gates. |

Full stage 5 remains open. None of the completed backup or restore stages needs
replay to prepare the remaining work. Retained-payload cleanup is separate and is
not a prerequisite without a demonstrated capacity need.

## Retained synthetic workload

The December 7 synthetic trial timed out during replacement and rolled back.
All 3,518 retained objects matched on readback. The inventory import uses its
own host keys and leaves that dataset in place. Both workload failures are
indexed in [HISTORY](../HISTORY.md).

## Historical synthetic workload comparison

Aaron agreed this synthetic profile on November 4. It is a test envelope, not a
discovered production inventory. [The operator procedure](OPERATIONS.md#pilot-workload-profile-and-seven-day-observation)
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

December 20, 2026. The [checker](../ansible/scripts/check-releases.py)
passed offline qualification for discovery and combined alerts. The
installed timer and sender remain unchanged. The [weekly sender handoff](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/WORK.md#tasks-and-findings)
tracks W-015 separately. No release was selected. The
[operation record](../manifests/operation.yaml) remains clean.

**Next independent action.** Select the release combination before
building. The application-only path below passed 15 image, 11 bundle,
nine application restore and 17 recurring protection checks locally.
Another 17 release-check tests passed. These checks qualify the
procedure only. Bind a selected ARM64 build and rehearse the actual
migration, retained data and rollback before live use. Keep the service pilot gates in place.

### W-042 recovery sequence

For an application-only refresh keep the existing database and queue
versions. Bind the shared web, worker and scheduler image to the same
ARM64 identity. Use [image checks](../tests/test_image_build.py), then
[restore bundle checks](../tests/test_restore_bundle.py) and the
[isolated application restore](../tests/test_application_restore.py).
Before migration prove database and media retrieval from one approved
snapshot, preserve the predecessor and check worker queue state.
After migration verify login, DNS Models and a disposable job. On an
incompatible schema restore the matched data and predecessor together.
Local tests passed on December 25. They do not qualify a selected image.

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
   No reviewed end-to-end upgrade of a selected combination was found.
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
weekly checker. December 25. Ten local notification checks passed including the existing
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
only. The [work ledger](../manifests/workload-review.json) records findings and closure evidence. W-004 tracks the production workload and pilot.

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
seven-day gate open.

Private evidence `overdue-20261219.yLvCgh5Y` contains the bounded producer and
journal checks. Nautobot retains them through pilot disposition.

## Check-in handoff

Rotation planning allows a week of lead time. The minute cutoff below rounds the deadline down. If missed, check remaining validity and escalate to Aaron. No credential change is authorized. The [scheduled check-in](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/RESULT.md#standing-reminders) prompts Aaron to resume. Confirm delivery at review.

## Portfolio reviews

```json
[
  {
    "task": "Rotation",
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
```

## Weekly sender readiness

Before the December 22 replacement, [Notification W-015](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/RESULT.md#weekly-sender-dns-return) was on hold. On j2-svpi4mf the checker was idle, timer enabled and active, next trigger December 28 at 09:49:51 CST. The loaded service had no drop-ins or pending reload and zero typed credential bindings. The protected password and both edge verifier files already exist. Preserve them. Metadata cannot establish a password match.

The service user initially received NXDOMAIN for apprise.local.theama.co. Both VIPs passed independent TLS 1.3 verification with the intended hostname. After [the approved DNS update](https://github.com/Racerx323/homelab-dns/blob/main/Unbound/docs/host-record-deployment.md#apprise-weekly-sender-readiness), service-user resolution and TLS passed for both VIPs. No DNS override for service use. [Replacement accepted](https://github.com/Racerx323/homelab-notification/blob/main/changes/2026-12-19-fleet-notification-security/RESULT.md#december-22-weekly-acceptance) on December 22 against W-030. The checker and service changed. Timer, manifests and delivery history matched. One controlled check reached all three destinations. The timer resumed. Use the [replacement procedure](OPERATIONS.md#weekly-checker-transport) for later approved changes. Never reuse the consumed record.
