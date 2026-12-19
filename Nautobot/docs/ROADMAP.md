# Nautobot roadmap and acceptance status

## Current next action

December 19 review. Seven-day acceptance remains open. Reconcile the
missing daily receipts, scheduled trigger and recovery evidence under
separate scope. Do not replay collection or infer acceptance from a date.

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
| Application release notifications | Weekly checker enabled on j2-svpi4mf. The first discovery completed and Apprise accepted the combined alert. | Aaron confirmed receipt on email, Discord and Pushover and opened the release notes and upgrade guide. Keep the installed retry behavior distinct from the revised source until replacement. Before replacing the checker, obtain the notification owner’s HTTPS route and [qualify delivery](OPERATIONS.md#weekly-checker-transport). The earlier receipt covers HTTP only. Also implement and locally qualify the compatibility summary for the weekly alert. The current alert reports available updates; release selection and approval remain with the operator. |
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
| Caddy and seven-day pilot | The published route, DNS and controller browser login passed. Seven-day pilot acceptance remains open. | Complete the seven-day observations and the two separate headroom measurements. |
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

## Operational follow-ups

W-031 is open for Nautobot recurring protection, separate from the
weekly checker. Review its HTTP dependency offline. Return verified secure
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
- **Validation cost:** W-019/W-020 record narrowed pre-commit selectors and the
  repository-test audit. W-018 retains the remaining historical schema/manual
  coupling review; no new framework or wholesale test deletion is proposed.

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
