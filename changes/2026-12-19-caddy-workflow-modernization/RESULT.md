# Caddy workflow assessment

**Prioritize paired admission and reduce the cost of maintaining the
two deployment entrypoints.** The strongest evidence points to repeated
mismatches between test assumptions and actual execution. Deleting the
regressions that exposed them would make another long recovery cycle
more likely. Start retirement with unused definitions and repeated setup.
Do not rewrite the HA platform.

December 19, 2026. Reviewed local Server Configs at `3cb5331`, Docs
at `0781117` and current working sources. Caddy was unchanged. The
Nautobot roadmap and earlier Docs work predate this assessment.
Scope covers repository evidence, local Git archives and offline
checks. No host inspection, registry service access, implementation,
deletion, archive publication or acceptance of live behavior.

## Historical failures

The [history index](../../Caddy/HISTORY.md) and local annotated tags
provide the evidence. The August 16 pre-cleanup tag contains 1,753
Caddy paths, including 897 script paths and 603 test paths. Of the
1,753 names, 358 contain retry. Its governing plan ran to 30,146 lines.
Earlier runtime directory, command context, umask and stale suite hash
corrections illustrate the cost of copying procedures per attempt.
Keep that material in Git history. It has already left the current tree.

Reviewed all 46 Action 35 tag histories against the terminal index and
all 25 later tagged terminal result manifests. Classified by terminal
outcome and observed stopping point. These are operation counts, not
outage counts or independent root causes. The earlier archive was sampled
separately. No completeness claim for individual pre-August attempts.

| Actions or family | Evidence and consequence | What should change |
| --- | --- | --- |
| 35 through 35g, 8 failed | Local and SSH preparation, upload, traversal rights, candidate environment, inherited directory metadata and post-publication visibility. By 35g Node B had selected the release before installation dispatch. | Validate with the actual producer, privilege boundary and reader. Distinguish preparation from publication in the receipt. |
| 35h through 35r, 11 failed | Successive baseline, DNS helper, Unbound path, tmpfiles, incoming and quarantine assertions on both nodes. | Collect all safe independent discrepancies in one read-only pass. Report exact missing, mismatched and unobserved states. Do not normalize drift by writing. |
| 35s and 35t, 2 failed, 35u accepted | Parser and execution identity checks stopped progress. A read-only HTTPS capture supplied evidence. | Use supported native checks with representative identity, paths and permissions. |
| 35v through 35ae, 10 failed | Node B installation preceded ownership, health-helper, scheduling and journal failures. Repeated observation of FAULT alone did not identify the reason. | Correlate daemon invocations and helper results after a cursor. Keep transition limits and independent ownership evidence. |
| 35af and 35ag, 2 failed, 35ah accepted | A published revision and incoming namespace violated later absence assumptions. | Model the postcondition of one phase as the next phase's input. Preserve the distinction between an absent and an unsafe directory. |
| 35ai and 35aj, 2 failed, 35ak through 35am accepted | Failures after standby mutation preceded timer repair, notification standardization and attribution closure. | Observe the actual systemd identity and timer execution. Separate service recovery from notification proof. |
| 35an, 35ao, 35aq and 35ar failed, 35ap recovered manually, 35as accepted | Controlled exercises exposed recovery and observation defects, including incomplete notification records. The final exercise covered nine scenarios. | Keep recovery independent of the failed observer and retain causal exercise evidence. Use the terminal index for 35ap despite earlier failure wording. |
| September, 3 failed and 3 accepted | [Observer lacked IPv6](../../Caddy/HISTORY.md#node-b-authentication-acceptance-2026-09-14), baseline had eleven files versus eight candidate files, and a valid health response of 204 failed a 200-only assertion. Sixteen local cases shared that wrong assumption. | Verify the observer first. Keep baseline, candidate and endpoint expectations independent of fixture output. |
| November Kuma, 2 failed and 1 accepted | The first two onboarding attempts lacked decisive file evidence. The primary-first path succeeded. [W-096](../../Caddy/HISTORY.md) remains unexplained. | Capture the failing predicate and safe metadata at first failure. Preserve the unknown cause. |
| November Webmin, 9 failed and 2 accepted, plus 1 accepted withdrawal | Separate timing, primary, browser and restoration attempts. Convergence could precede a timeout. Local forwarding ultimately worked. | Budget from the original start and separate route acceptance from user login. Retain recovery even on lost replies. |
| December, 4 accepted | Nautobot and Netdata routes, expiry monitoring and inactive credential staging. | Reuse these bounded paths. Credential staging did not publish the Apprise route. |

Total across these 71 terminal records is 53 failed-consumed, 17 accepted
and one manual intervention with recovery. The held W-015 definition
is outside this count. Use the exact annotated tags named in history
for 35 and the archived serving-health terminal result for later records.
The current Git checkout alone does not verify remote tag availability.

## Workflow findings

Follow the [methodology](../../../personal-codex-skills/templates/engineering-methodology.md),
[component rules](../../Caddy/AGENTS.md) and
[lifecycle](../../Caddy/docs/DEPLOYMENT_LIFECYCLE.md) together.
The decisions below apply to future changes. None supersedes a registered
contract.

```text
Select operation and accepted baseline
  -> qualify changed behavior and shared dependencies
  -> bind one reviewed candidate and its permitted branches
  -> admit both nodes and observer before upload
  -> activate in the approved order and verify independently
  -> reconcile evidence, handoffs, archive and retirement
On uncertainty stop progression, preserve healthy state and establish
the last proven phase before executing any authorized recovery.
```

### P1 Admission and service continuity

The [active operation](../../Caddy/manifests/serving-health-operation.yaml)
requires both imports, HA health and backend readiness before mutation.
The [outer runner](../../Caddy/scripts/run-serving-health-deployment-outer.sh)
at lines 1158–1168 uploads before trial or withdrawal admission. A
permanent addition goes to primary processing before the secondary
readiness check at line 1218. The latter protects exposure. It cannot
establish earlier peer readiness. The existing [attended review](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-attended-edge-scope-review)
supplies an external preflight. Keep that boundary and the operator hold.
Neither a passing registration check nor a denied GET proves forwarding.

For the next authorized revision use the same read-only admission on
both proxies before upload. Check pinned identity, hostname, fresh boot,
accepted parent, permissions, imports, backend TLS and status, service
health, both families, ownership and observer access. Bind admission
boots through final readback. Recheck mutable facts before exposure.
Never pin a previous operation's boot. Current trial-specific boot
receipt checks do not establish permanent-path continuity.

Retain primary-first routine publication, standby-first platform work
and operation-specific exceptions. DNS and Proxy VIPs move together.
Before exposure, restore the previous primary on activation failure.
After exposure, preserve proven selections on a secondary rejection,
report partial HA and hold DNS. Keep separate login and WebSocket
acceptance. An uncertain write requires reconciliation, never replay.

### P1 Failure handling and supervision

Use one objective across successor IDs. After the second procedure or
tooling failure stop preparing successors. Record actual effects,
unknowns, common causes and the simplest decisive check in the owner
ledger. Requalify the affected transition end to end. Keep the consumed
record immutable. This is a review trigger, not a waiver of consumption.

Distinguish failed observation, admission refusal, degraded service
and uncertain execution. Correct local defects before sealing. In live
work permit only reviewed forward fixes within limits. On ambiguous
ownership, security risk or recovery deadline follow the approved
containment or manual-intervention branch. Never extend a deadline
because a monitor restarted. Preserve the failed result after recovery.

Trial and diagnostic recovery timers have narrower scope than a
permanent rollout. Before exposure identify responder, progress signal,
absolute stop and recovery reserve, observer loss and independent
recovery. Prove recovery without the workstation or shared alert service
when relying on it. Otherwise maintain qualified attendance or defer.
Do not depend solely on an alert traveling through the failing proxy.
[W-030](../2026-12-19-caddy-notification-integration/WORK.md) owns this.
Tie reboot checks to actual reboots. Use daytime reminders for retained
evidence and confirm attendance before urgent overnight intervention.
This project creates no timed operational obligation.

### P2 Qualification cost and fixture quality

The [application coverage table](../../Caddy/manifests/deployable-successor-coverage.tsv)
contains 19 rows including nine trial cases and a Webmin-specific
case for a permanent Apprise operation. The [policy](../../Caddy/tests/deployable-successor-policy.sh)
derives required cases from the [application regression](../../Caddy/tests/application-onboarding-regression.py).
These are required today. Separate neutral regression protection from
candidate authorization only after documenting their shared inputs.
Retain an independent check that a removed case cannot silently weaken
both the generated table and its verifier.

| Change | Keep in focused qualification | Broaden when |
| --- | --- | --- |
| Routine route | Exact fragment, authenticated backend contract, parent and child, existing routes, failed activation, tamper, timeout and partial HA | Shared publisher, transport, selection or recovery changes |
| Trial and withdrawal | Original deadline, observer loss, lost exposure reply, both restorations and residue | Common timer, finalizer or reconciliation changes |
| Credential or expiry | Both node preflights, identity, denial, service invocation, peer consistency and recovery | Shared admission, TLS or delivery behavior changes |
| Platform or ownership | Full applicable HA transitions, health helpers, dual-stack continuity, controlled recovery and reboot | Any affected dependency including Keepalived or Unbound |

Keep real transaction invocation, stateful substitutes driven by emitted
commands and adverse evidence tests. Reject fixtures that emit expected
success by mode. Avoid new orchestration to imitate target networking,
capacity or browser behavior. The [December CI repair](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-regression-scope)
already separated platform and application dispatch. Preserve it.
Host policy checks do not replace the paired execution evidence.

### P2 Authorization, evidence and documentation

The outer digest already binds a reviewed operation and one clear
reply covers declared branches. Preserve independent scope for DNS,
credential staging, transfers, sends, failover and publication. Show
scope, effects, order, exclusions, expiry, recovery, acceptance and a
ready-to-send reply once. Compute the launch comparison from the
reviewed identity. Never bless newly computed bytes at launch.

Derive the proposal, coverage inventory and closeout checklist from
existing manifests. Preserve the distinction between accepted installed
identity and newer repository source. Keep the terminal-result commit,
annotated published tag and following clean or replacement commit. Do
not automate publication. Verify retrieval before retiring transient
state. Store raw receipts privately, retain a sanitized outcome and
document owner and expiry. A lost handle requires state reconciliation.
Local evidence and temporary staging are outside registry savings.
No private record was opened for disposal or declared safe to delete.

Use [quick start](../../Caddy/docs/QUICK_START.md) for routing,
[onboarding](../../Caddy/docs/APPLICATION_ONBOARDING.md) for routine
changes, [operations](../../Caddy/docs/OPERATIONS.md) for maintenance,
[protocol](../../Caddy/docs/PROTOCOL_V2_RELEASE_LIFECYCLE.md) for
publication and [reproducibility](../../Caddy/docs/REPRODUCIBILITY.md)
for reconstruction. Keep the September handoff explicitly historical.
Consolidate repeated approval and recovery instructions by linking to
one owner. Preserve distinct policies and operator checks. Fresh-node
review must reconstruct packages, approved TLS inputs, DNS dependencies,
users, permissions, units, initial release, replication and monitoring
from current owners. A staged publisher used by a successful operation
does not prove the permanent publisher was replaced.

## Line budget

The operator's TheCodeRegistry allowance is **300,000 lines across
all registered repositories**. No authoritative enrollment list, per-file
billing export or counting rules were established offline. Current
headroom and billed savings remain unknown. Do not treat local physical
lines as an overage or the script estimate as unused capacity.

Pre-project baseline from tracked working files using Git's file list.
Skip symlinks and files with NUL bytes. Count physical lines including
blank lines. The second measure counts nonblank lines excluding leading
hash comments in shell, Python and shebang files. It includes embedded
fixtures, misses other languages and is only a prioritization aid.

| Local checkout | Physical lines | Script estimate |
| --- | ---: | ---: |
| Server Configs | 144,947 | 71,012 |
| NTP | 70,192 | 39,873 |
| Monitoring | 43,727 | 23,996 |
| Network | 17,746 | 8,944 |
| DNS | 15,867 | 6,774 |
| Notification | 14,066 | 5,054 |
| Docs | 9,735 | 1,127 |
| Scripts | 5,261 | 81 |
| Eight local homelab checkouts | 321,541 | 156,861 |

Caddy is already included in Server Configs. Other personal repositories
and any additional enrolled projects are outside this estimate.
At the next available comparable registry report record enrolled project,
branch, scan date, revision and charged lines. Calculate headroom as
300,000 less the sum of enrolled charges. Compare the same scope before
and after each batch and separate unrelated growth. Keep one small
ledger entry per batch. Do not commit a duplicate file listing.

| Caddy owner area | Files | Physical lines | Treatment |
| --- | ---: | ---: | --- |
| Scripts | 22 | 14,379 | 12 node-installable entries and 10 other entries, including deployment tooling and README |
| Tests | 45 | 10,089 | Qualification, regression and policy. Review shared setup first |
| Docs | 16 | 3,296 | Consolidate superseded instructions after checking inbound links |
| Manifests | 26 | 1,009 | Distinguish source, deployed state, ownership, operation and coverage |
| Remaining tree | 38 | 1,688 | Configurations, templates, units, proposals, instructions, navigation and history |
| Total | 147 | 30,461 | 21,824 estimated script lines |

## Retirement register

No whole file cleared for deletion. All 147 text files were included
in the inventory. No ignored or untracked Caddy files were reported.
References include policy and documentation, which do not by themselves
prove a runtime consumer. Confirm indirect dispatch and external use.

| Priority and candidate | Measured scope | Decision and proof before removal |
| --- | --- | --- |
| First, unused shell definitions | [Validator](../../Caddy/scripts/validate-caddy-ha.sh) line 58 and [transaction](../../Caddy/scripts/apply-serving-health-deployment.sh) line 235. About 17 lines combined including separators. | Only definitions found in Server Configs by exact word. Check dynamically sourced calls, sibling owners and accepted hashes. Test absent, empty, unsafe and nonempty cases using retained predicates. Hold the transaction while pinned. Do not remove the distinct sync metadata check. |
| First, repeated shell fragments | 295 later line positions in exact repeated spans of at least 12 lines across Caddy shell and Python files. Includes 170 in the transaction and 56 in the outer runner. W-002 corrected the overlap calculation. | Compare transaction lines 3184 and 3750, then repeated setup near 4154–4255. Share only identical behavior under the same privilege and failure rules. Keep independent expected results. Count net lines after helper and test costs. |
| Highest potential, embedded tests | The transaction and [outer runner](../../Caddy/scripts/run-serving-health-deployment-outer.sh) total 10,505 lines. Review test regions starting at 4082 and 1905 respectively alongside external regressions. | Trace cases through the actual invocation and coverage selector. Retire a substitute only when another check catches the same real failure and adjacent invalid state. Moving code into tests alone saves no lines. Preserve executable provenance and graph checks. |
| Conditional, historical and future guides | Two future prompts total 263 lines. The handoff adds 95. | The architecture plan references both future projects. Documentation policy and Nautobot reference this material. Retire only superseded text after preserving unique decisions, open installation work and links. No assumed code quota benefit. |
| Retain, lifecycle machinery | [Script registry](../../Caddy/manifests/script-lifecycle.tsv), [inventory roles](../../Caddy/manifests/README.md), accepted scripts, recovery tools, validator and [test selection](../../Caddy/tests/focused-validation.yaml) | Low call frequency is expected for recovery and reinstall. Require demonstrated equivalent rebuild and recovery before any consolidation. Keep subject and verifier independent. |
| Retain, active and historical obligations | Apprise proposal, paired qualification, current definition, approval evidence, terminal records, DNS and Keepalived dependencies | Unpublished is not obsolete. Never remove material needed by an active candidate, accepted installation or retained recovery obligation. Do not rewrite tags or purge history for quota. |

Duplicate measurement used exact 12-line windows in sorted tracked
paths, counting each later file and line position once across overlapping
windows. These figures overlap other rows and cannot be added as savings.
The two large entrypoints account for roughly 34% of Caddy physical lines.
Start with the smallest safe removal, then prioritize net reductions in
repeated setup over splitting files. Recheck the entire enrolled total
after the next routine scan. Zero lines retired during this assessment.

## Assessment checks

Both deployment-window and successor definition checks passed. Four
direct file pins matched the operation. The Caddy subtree matched HEAD.
No authorization-readiness claim, new paired trial or live test.
Workspace verification covered all three records and the portfolio link
and identified no additional tests. Local links and headings, six
portfolio tests, reader audit, scoped hooks and secret checks passed.
The portfolio reader selects W-002. Pre-existing work remains separate.

## W-002 retirement audit

December 19. Baseline unchanged from AC-001. All 147 tracked Caddy
files are accounted for in the [line budget](#line-budget). Rechecked
script consumers, fixtures, recovery, documentation, CI, registered
scopes and local historical references. No removal performed. No entire
file met the removal threshold. The strongest opportunity is retiring
obsolete branches inside otherwise essential entrypoints.

### Removal order

Locations below use the original lines in the
[transaction](../../Caddy/scripts/apply-serving-health-deployment.sh)
and [outer runner](../../Caddy/scripts/run-serving-health-deployment-outer.sh)
at Server Configs revision `3cb5331`. Counts include blanks and comments.
They bound review scope. They exclude related selector and policy edits,
replacement checks and record changes. Do not budget these as credits.

| Priority and owner | Proposed scope | Physical lines | Release condition |
| --- | --- | ---: | --- |
| 1. Caddy validator | Remove only the unused definition at [58–63](../../Caddy/scripts/validate-caddy-ha.sh#L58). | 6 | Separate removal authority. Recheck references, focused selection, installer, lifecycle and regression checks. Keep the validator and all callers. |
| 2. Caddy transaction | Remove only the generic helper at 235–245. | 11 | After W-015 leaves the graph or an approved replacement is requalified. Keep the sync-specific predicate, including protected empty, absent and unsafe cases. |
| 3. Historical Pi-hole web-unit repair | Review transaction 2112–2248 and 4336–4553 plus outer 635–700 and 1905–2138. | 655 | Best larger candidate. Confirm no supported old baseline requires this conversion. Preserve current timer, service, queue permissions, rollback and maintenance acceptance. Retire the mode and obsolete setup together. |
| 4. Legacy notification conversion | Review transaction 2355–2489 and 4554–4692 plus outer 701–762 and 2869–3055. | 523 | Resolve W-008 first. Demonstrate a supported current installation and recovery route. Keep notification state, multi-node validation and independent alert delivery coverage. |
| 5. Original attribution diagnostic | Review transaction 3967–4081 and 4693–4830 plus outer 763–789 and 2139–2256. | 398 | Confirm with Notification that the historical title investigation is closed and W-029 needs no part of it. Retain general attribution, redaction, ambiguous-result handling and independent queue evidence. |
| 6. Shared quarantine fixture setup | Consolidate repeated invocation setup in transaction 4154–4268 and 5730–5928. | 150 repeated lines | Preserve every rejection, real command, distinct state transition, status and receipt. Measure net reduction after factoring. Hold while pinned. |

Only six lines are proposed for the first isolated change. The two
unused definitions total 17 lines, 13 after excluding blank and comment
lines. The three historic mode reviews span 1,576 lines. Of those,
1,034 are in test regions and 542 in live regions. These are candidates
for selective retirement, not a prediction that all can go. Recheck
all counts after edits. A separate six-line commit may cost more than
it saves. Prefer including it in the next authorized validator cleanup.

### Evidence and dependencies

- **Function screen.** Checked 52 shell files including the extensionless
  receiver and parsed eight Python files. Searched names across Server
  Configs and sibling homelab checkouts. Inspected literal references,
  callback arguments, dispatch, service execution, wrappers, registration
  and content pins. The two named helpers have definition-only matches.
  No direct hash consumer of the validator was found in Server Configs.
  Its lifecycle classification is workstation-side. The transaction is
  pinned in both the operation and outer runner. The isolated validator
  is a different file in the application source graph. Retain the
  Python SecretBoundary class discovered through unittest. External
  private callers cannot be excluded by repository search alone.
- **Web-unit contradiction.** The deployed and candidate pins at
  transaction 46–47 match the current [unit](../../Caddy/systemd/caddy-pihole-web-health.service).
  The old preflight at 2124–2128 additionally requires an obsolete
  writable path absent from that file. Replaying only the fixture's
  text transformation at 4389–4393 in memory produced a different
  digest from the required pin. The same bytes cannot meet both
  expectations. This is a dormant profile defect, not a live outage
  or a reason to change the installed unit. Do not bypass the check.
- **Notification conversion.** All six old and new hash pairs in the
  transaction are equal. That removes evidence of a current conversion
  delta. It does not prove that service recovery no longer needs the
  shared helpers. Queue permission checks serve both repair modes.
  State checks at 2299 and 5332 remain independently relevant.
- **Diagnostic scope.** The attribution capture at 3997 targets one
  historical alert title. Its search and evidence handling differ
  from ongoing fleet inventory. Review the old remote transfer and
  cleanup branches as a unit. Do not remove controlled-failure recovery
  or generic incident evidence because the original investigation ended.
- **Archive.** Local annotated Action 35ak, 35al and 35am tags contain
  both entrypoints for the respective historic operations. Check
  retrieval, provenance and the latest supported rollback path before
  retirement. Tags support investigation. Never replay consumed releases.

### Recovery dependency

See the [completed trace](#w-008-payload-ownership) for all four moved
files and the separate Unbound baseline mismatch.

### Tests, scripts and documents to retain

| Family | Audit disposition |
| --- | --- |
| Release and recovery | Retain publisher, receiver, finalizer, reconciler, sync checks, isolated validation, render, install, lighttpd preparation, validation and uninstall tools. Recovery and rare setup are consumers. Preserve the [three pinned script sources](../../Caddy/manifests/accepted-script-sources.tsv) even when HEAD differs. |
| Service and security | Retain health checks, durable queue, sync failure handler, expiry monitoring, authentication checks and credential staging. Keep service definitions, permissions, defaults, disabled proposals and secret boundaries under their owners. Notification, Nautobot, Monitoring and Webmin have cross-component dependencies. |
| 33 focused and 12 support test entries | The [registry](../../Caddy/tests/test-lifecycle.tsv) includes infrastructure and indirect execution. Keep the three Containerfiles, Python drivers, shell wrappers, network isolation and smoke fixture. Host deferral, secret isolation and runner selection are distinct behavior. The smoke fixture is consumed by the runner regression. |
| Policy and failure tests | Keep lifecycle, window, accepted-hash, template, documentation, boot, shell, transport and successor checks. Their regressions intentionally exercise rejection. Keep protocol finalization, candidate drain, HA continuity, authentication and alert tests. A test outside the current scope can protect the next change. |
| Application and certificate qualification | Keep paired evidence, withdrawal and deadline recovery. The current graph includes external application examples. Move trial-only selection behind an independently verified profile only after W-015 is released. Retiring a mode requires updating both dispatchers, installation regression, successor policy, coverage and documentation together. Reject removed modes explicitly. |
| Documentation and history | Preserve all 16 guides for now. The September snapshot is dated and identified as historical. The future prompts still carry requirements and policy references. Replace repeated onboarding, recovery or approval wording with owner links only after checking heading consumers, operator policy and fresh-install coverage. Preserve tags, history and accepted inventory. |

### Duplicate controls

Corrected the earlier estimate from 250 to 295 repeated physical line
positions. The first pass skipped overlapping windows that extended
a match. The second pass unions all later positions without counting
an overlapping line twice. The 150 setup lines above are part of 295.
Preserve separate node-specific conditions. Keep production rollback
and cleanup, protocol verification in separate executables, argument
validation and independent expected values even when text matches.
No additional Python or standalone shell regression met that exact
12-line threshold. Semantic overlap requires separate review.

### Automated updater ownership

The [Nautobot assessment](../../Nautobot/docs/ROADMAP.md#w-042-application-update-assessment)
tracks weekly release discovery, compatibility and upgrade gaps under
Notification W-042. Caddy handles the protected notification route and
credential handoff under W-015. Keep the weekly credential helper, trial
evidence, registry and both proxy verifiers. Do not interpret a weekly
credential operation as an upgrade of Caddy itself.

For Caddy binaries the [package inventory](../../Caddy/manifests/reproducibility-production.yaml)
and [version procedure](../../Caddy/docs/REPRODUCIBILITY.md#determine-the-installed-caddy-version)
document package ownership and paired readback. The December 10 record
observed 2.11.9. No dedicated Caddy weekly discovery and approved upgrade
launcher was found in maintained sources. Actual host update policy and
external automation were not inspected. Preserve package, CLI and running
binary comparison, service rollback and standby-first maintenance.
[W-010](PLAN.md#caddy-automated-updater) now owns planning. No updater
was created, retired or run.

### Verification and removal safeguards

For every authorized batch bind the exact baseline, confirm no external
callers and verify the pre-change revision is retrievable. Restore only
the reviewed change if validation fails. Never roll back by activating
an archived operation. Require shell and syntax checks, focused selection,
current dispatch acceptance and deliberate rejection of stale modes.
Run the applicable native and paired tests under their owners before
release. Compare charged lines using identical enrolled scope. No
registry export was available in this offline review. W-002 remains
open for accounting and no deployment, removal or quota credit is claimed.

Workspace verification covered WORK and RESULT with no additional tests
identified. Bash parsing, Python syntax, the unit fixture comparison,
window and successor definition checks, links, scoped hooks and portfolio
audit passed. The Caddy tree matched HEAD. No live or container trials.

## W-008 payload ownership

**Hold general installation from this checkout.** Two independent problems
affect assembly and installation. No evidence here establishes live drift.
Line references below use the [outer runner](../../Caddy/scripts/run-serving-health-deployment-outer.sh)
and [transaction](../../Caddy/scripts/apply-serving-health-deployment.sh) at the review baseline.

| Input | Current source and destination | Decision for W-004 and W-013 |
| --- | --- | --- |
| Keepalived scripts | Server Configs owns both. Install dns-check.sh as /etc/scripts/check-dns.sh and keepalived-notify.sh under /usr/local/bin, both 0755. | Use the manifest owner in notification rows, install and identity checks (transaction 2253–55, 2583, 2591, 2730). |
| Keepalived configuration | Server Configs owns keepalived-pihole0.conf for A and keepalived-pihole00.conf for B. Both target /etc/keepalived/keepalived.conf, 0644. | Resolve by role and source, never by destination alone (2568–70, 2595). |
| Unbound local zone | DNS owns Unbound/configs/pihole-local-zone.conf and its 0644 installation (2593, 2728). | Preserve DNS ownership. Reconcile deployed and proposed bytes separately with DNS before including a zone change. |

Static comparison against the [serving manifest](../../Caddy/manifests/serving-health-production.tsv)
matched 13 of 14 files. All four Keepalived files match in Server Configs
and are absent from DNS. Outer 196–208 stages by repository. Transaction
2492 constructs paths under the requested owner, so the old DNS lookups
would fail even with a complete payload. The [component move](../2026-12-10-component-move/RESULT.md)
did not qualify these paths. Avoid duplicate copies. Separate current fixture
reads (4586, 6310) from historical DNS ab9965fd inputs (4588–89 and outer
2903, 2911–13). Older helpers differ and only establish prior state.

The CI DNS revision c65bbdc2 supplies 6,602 bytes matching both source
entries in [production artifacts](../../Caddy/manifests/production-artifacts.tsv).
Both deployed entries match the serving pin and DNS 609bb48c (6,472 bytes).
The outer loop still checks the full manifest after narrowing web or
notification rows at 163–188. It would reject the zone before completing
assembly. Select only required inputs for narrow scopes. For general use,
verify the accepted baseline independently and explicitly review any DNS
delta. Never repin merely to pass. Early returns at 108–161 bypass this
loop, including W-015. Its hold and registered identity remain unchanged.

Before mutation qualify both role layouts and reject missing files, wrong
owner, swapped roles and digest drift. Transaction 2502–55 and 2982 onward
use node-local backup and restore. Verify prior bytes, metadata, services
and VIPs after restoration. Distinguish untouched paths from missing backup
proof and stop for manual recovery if restoration cannot be established.

## W-009 mode decisions

No immediate deletion. The [line estimates](#removal-order) remain gross
and overlap earlier estimates. The following decisions apply only to the
named selectors and their exclusive branches.

| Historical scope | Decision and remaining condition |
| --- | --- |
| 35ak `pihole-web-health-unit-only` | First retirement candidate. The [unit contradiction](#evidence-and-dependencies) makes this repair unsuitable for reuse. Verify supported replacement installation and rollback. Retain timer execution, caddy-tls queue access, rejection checks and protection against unrelated restarts. |
| 35al `notification-standardization-only` | Defer. Six identical pin pairs show no conversion delta. Require W-013 proof and W-030 independent alert coverage before retiring. Preserve queue permissions, state verification and paired recovery. |
| 35am `external-notification-attribution-read-only` | Retire only after Notification confirms the historical title search has no remaining consumer. W-029 inventory cannot substitute for incident attribution. Preserve redaction, endpoint evidence and ambiguity handling. |

For each removal verify archive retrieval, current rollback coverage and
external callers. Wait for W-015 archive or reviewed replacement before
changing its graph. W-005 must reconcile outer 1648–56, 3074–82 and 3564,
transaction 5499–5511 and 6861, deployable-successor-policy.sh (219–228,
356, 389 onward) and serving-health-installation-production-path-regression.sh
(92, 181, 209, 252) with CI selection. Reject retired names before I/O
without falling through to general deployment. Exercise retained paths
independently. Preserve general installation, trial and withdrawal, credential
staging, expiry, certificates, application routes and the 35as recovery exercise.

### Assessment verification

Workspace verification covered PLAN, WORK and RESULT with no additional
tests selected. Link paths, local anchors, whitespace, scoped hooks,
portfolio audit and both window and successor policy checks passed.
Caddy matched HEAD. No assembly, host inspection, recovery trial,
registration change, deletion or registry credit resulted from this review.

## W-010 Caddy package updates

**Automate discovery and preparation. Keep installation attended.** Use
one package owner and one HA transaction. A routine package restart can
affect DNS as well as HTTPS. First establish whether another updater can
already restart either proxy. December 20 offline review at `3cb5331`.
No current candidate, host state or delivery was observed.

### Ownership and gaps

| Boundary | Evidence and consequence |
| --- | --- |
| Package | [Dependencies](../../Caddy/manifests/dependencies.yaml#L8) select the official Caddy APT repository. The package supplies the base unit and executable. Server Configs supplies the [override](../../Caddy/systemd/caddy.service.d/override.conf), HA environment and immutable release selection. Check the merged unit after any package change. |
| Baseline | [December 10 inventory](../../Caddy/manifests/reproducibility-production.yaml#L6) reconciled package 2.11.9, CLI build and running executable on both Debian 12 ARM64 hosts. This supersedes the partial November observation. The executable hash cannot authenticate a package archive. Full package parity, installed modules and present versions remain unverified. |
| Automation | The four [Caddy timers](../../Caddy/systemd) cover synchronization health, certificate expiry, Pi-hole web health and alert delivery. Protocol-v2 publishes configuration. Weekly edge work serves other senders. No binary checker, package transaction or rollback installer surfaced in Caddy scripts. |
| APT policy | Neither production Pi-hole inventory establishes effective sources, key fingerprint, preferences, holds, periodic jobs or restart policy. The [fixture source setup](../../Caddy/tests/Containerfile#L15) and [Kuma policy](../../../homelab-monitoring-observability/uptime-kuma/operations/apt-updates/90kuma-updates) apply elsewhere. External jobs and manual maintenance remain possible. |
| Qualification | [HA validation](../../Caddy/scripts/validate-caddy-ha.sh#L189) exercises the installed executable at the real root. It cannot certify a proposed package. The [recovery rehearsal](../../Caddy/docs/REPRODUCIBILITY.md#recovery-acceptance-boundary) used amd64 and 2.11.4. Neither ARM64 downgrade nor complete replacement is proven. |

### Proposed delivery sequence

**W-011 — establish control.** With separate read-only authority compare
j1-svpihole0 (A) and j1-svpihole00 (B). Record the effective origin, signed
key identity, metadata age, package policy, holds, candidate, recent APT
history, timers, cron, unattended origins, hooks and needrestart behavior.
Check unit and drop-ins, package ownership, build, modules, running binary,
release identity and availability of the exact prior package and dependencies.
Use local records only. Redact credentials, environment and destinations.
Missing cached proof stays unknown. Confirm external controllers with the owner.

If an existing controller already serializes HA updates, integrate its
discovery and approval. If autonomous installation can bypass ordering,
propose a Caddy-only exclusion to its owner before enabling a competing
path. Preserve unrelated security updates. If coverage is absent, reuse
fleet scheduling on one designated checker with no installation rights.
Do not grant it privileged peer access. Label last accepted versions by
date until both nodes are freshly checked.

**Discovery.** Follow [AC-008](PLAN.md#caddy-automated-updater). Compare
signed stable ARM64 Debian revisions using package ordering, including
packaging-only changes. Report available versus qualified separately.
Link release notes, compatibility concerns and the attended command.
Deduplicate by candidate revision and package digest across the pair.
Persist confirmed submission, bound retries and reconcile uncertain sends.
Expose stale metadata, failed runs and a missed schedule independently.
Use Notification's authenticated HTTPS route with a dedicated protected
credential. Keep maintenance observation independent of these proxies
([W-030](../2026-12-19-caddy-notification-integration/WORK.md)).
Verify the next occurrence, dry run, unchanged silence, repeat suppression
and separately authorized receipt before relying on alerts.

**Preparation and admission.** One WSL launcher should show the exact
pair, candidate, change impact and recovery before defaulting to cancel.
Exit without prompting when both are current. Review upstream changes,
supported OS, module differences and TLS, proxy and configuration behavior.
Verify archive digests against authenticated metadata. Simulate the exact
transaction on each baseline, inspect maintainer scripts and reject extra
package changes, prompts, unscheduled restarts or reboot requirements.
Qualify candidate and downgrade on disposable ARM64 with representative
configuration, both roles and the real service override. Validate actual
rendered inputs privately before installation. Preserve the old archives,
unit state, configuration and release pointers independently of APT cache.

Use the [platform procedure](../../Caddy/docs/OPERATIONS.md#standby-first-maintenance)
and existing neutral entrypoints. W-015 occupies the only registered slot.
Wait for terminal archive or explicit replacement before changing bound
inputs. Start from a clean stream. Register one scoped successor with
production-path coverage, excluding unrelated DNS and configuration writes.
Require AC-004. Bind one attempt to the reviewed outer runner, package
artifacts, ordered hosts, limits and permitted recovery. Supply approved
digests automatically. Never retry an uncertain execution.

**HA and recovery.** Admit both peers before upload with trusted host
identity, fresh boot continuity, locks, backups, console and independent
observation. Require A MASTER with all four VIPs and B BACKUP. The
[Keepalived checks](../../Keepalived/configs/keepalived-pihole0.conf#L11)
sample every three seconds with two failures and three successes.
Those counts do not guarantee a restart window. Qualify restart effects
and agree outage bounds before touching A. If ownership transfer is
necessary, include it explicitly in the reviewed operation or defer A.

| Outcome | Required decision |
| --- | --- |
| Admission fails | Clean staging only. Leave both nodes unchanged. |
| B fails or ownership changes unexpectedly | Stop before A. Preserve the healthy owner. Restore affected state under approved recovery and independently verify service. |
| B passes | Require repeated BACKUP observations, package/CLI/running identity, trusted HTTPS health 204, backend checks, dual-stack DNS, synchronization and unchanged routes. Recheck roles, capacity and continuity before A. |
| A fails or result is lost | Reconcile actual ownership and mutations first. Protect the serving peer. Recover in reverse order only where safe and authorized. Record mixed versions. Unproven recovery after mutation requires status 125 and manual intervention. |
| Both pass | Repeat checks on both nodes and VIPs, confirm settled A MASTER and B BACKUP, intact timers, alerts and clean protocol state. Preserve private receipts and reconcile dated inventory and live-state records. Keep publication separate. |

Before release demonstrate one successful transition, cancellation,
candidate drift, failed standby and interrupted primary recovery using
existing checks where possible. Require measured recovery time within
the approved limit. A package rollback cannot establish bare-host recovery.
Keep the [rebuild gap](../../Caddy/docs/REPRODUCIBILITY.md#recovery-acceptance-boundary)
open. Measure net maintained lines against W-002 before adding helpers.

W-010 verification covered all three project records. Workspace verification
selected no additional tests. Link targets, whitespace, scoped hooks,
portfolio audit, deployment window and successor checks passed. Caddy
matched HEAD. Package execution and HA tests remain future work.

## W-011 paired inspection

**Webmin already controls automatic Caddy installation on both proxies.**
Do not add another installer while that path remains open. On December 20
at 02:07–02:10 CST, pinned SSH and hostname checks identified both nodes.
Each successful probe checked local boot and service PID continuity at exit.
This observation grants no future admission or proof of current HA health.

| Observation | A · j1-svpihole0 | B · j1-svpihole00 |
| --- | --- | --- |
| Daily root Webmin package job, host local time | 03:57 | 07:51 |
| November 5 upgrade from 2.11.8 to 2.11.9, local log time | 03:57 | 07:51 |
| Installed package, CLI and cached ARM64 candidate | 2.11.9 | 2.11.9 |
| Service active since December 9, CST | 16:35:33 | 16:37:18 |
| Caddy hold / unattended-upgrades package | absent / absent | absent / absent |

The November 4 and October 2–3 history also follows A before B.
November 5 APT history records automatic confirmation for a Caddy install.
Time correlation supports attribution. No process ancestry was retained.
Root cron invokes Webmin package-updates/update.pl. Both installed
configurations select action 2. Lines 13–24, 61–74 and 181–187 show
discovery, rejection of failed discovery and installation of all eligible
updates without peer admission. Disabling [dashboard collection](../../Webmin/README.md)
does not address this job. Both APT daily timers are enabled and active.
No explicit APT Periodic settings appeared in the filtered configuration.
The unattended-upgrades service is inactive. Additional external automation
cannot be ruled out.

**Trust and availability.** Both binary and source entries select Cloudsmith
Caddy stable with the same dedicated signed-by keyring. The cached InRelease
signature verified with that key on each node and the signer matched across
nodes. This establishes local consistency only. Independently authenticate
the signer before enrollment. Metadata dated November 5 binds each ARM64
Packages index. Both caches contain 2.11.4 and 2.11.6 through 2.11.9.
Every archive digest matched the corresponding index. Both package caches
showed December 19 activity. Repository publication date cannot establish
last successful retrieval. No refresh was performed. A newer upstream
release remains possible.

**Restart and recovery.** dpkg owns /usr/bin/caddy. Installed and running
executables match the December 10 identity on both nodes. Module listing
digests agree. The packaged service uses the HA drop-in, restart on failure
after five seconds and a 30-second stop timeout. The installed postinst
requests daemon reload and try-restart of both Caddy units on upgrade.
The API unit was inactive. Restart helper failures may be ignored. APT
success alone cannot prove process replacement. Inspect each new package
again. The daily 05:30 needrestart script includes a verbose check and a
batch scan. Its automatic restart example is message text. Interactive
defaults do not prove every invocation's effective mode. No historical
restart or VIP outcome is inferred from package history.

Both hosts currently have the exact 2.11.9 recovery archive. No separate
package copy appeared beneath the Caddy backup paths checked. Cache cleanup
could remove every copy. Preserve the verified package, matching metadata,
dependency closure and prior service state under future change authority
before mutation. Restoration on ARM64 remains untested.

### Proposed ownership transition

1. W-012. Qualify a persistent hold limited to the Caddy package on a
   disposable matching image. Installed Webmin package-updates-lib.pl
   570–586 skips held candidates by default. Its APT adapter also supports
   explicit overrides. Verify normal discovery still shows a newer revision
   through APT policy, the scheduled job skips Caddy, unrelated updates
   remain eligible and the scheduled package job cannot replace or restart Caddy.
   Check dependency-driven changes and effective needrestart decisions.
2. Use native APT candidate metadata for the weekly report. Do not rely
   on Webmin's filtered list. Require an exact approved package-only
   transaction, reject extra changes and prove hold persistence after
   success, failure and downgrade. Never grant a general held-package
   override. If isolation fails, stop and review the owner policy.
3. Only after qualification seek a paired policy change with a working
   replacement alert and an explicit security update owner. Preserve other
   package schedules. Verify the next normal job on each node from retained
   records. Restoring automatic eligibility requires an explicit recovery
   decision because it reopens unattended installation. No hold is active
   from this assessment.

Private evidence owner is Caddy. Retain the W-011 receipts through updater
acceptance and resolution of the ownership decision. Under the private
evidence root the caddy-w011 series contains cxfqaMge (sandbox refusal),
46OnR7nu (inventory), ylGEAw0z (privileged identity and history), 1SPVNVNx
(schedule and signature), bPiAFn4l (Webmin policy), DRM5GbQN (restart
and install path) and ClcpEgtk (holds and archive chain). Both outputs,
errors and statuses were readable per set with private modes. The initial
PID read denial was resolved by the privileged comparison. A missing APT
success stamp leaves refresh time unresolved. No raw material belongs in Git.

## W-004 deployment and recovery plan

**Keep the neutral runner and move paired admission ahead of transport.**
This design applies to a future reviewed successor. The registered
[W-015 operation](../../Caddy/manifests/serving-health-operation.yaml)
retains its existing hold, exclusions and external preflight. W-011 observed
package state only. Do not use those observations to authorize a change.

```text
reviewed scope → offline payload check → read both nodes → stage and verify
                                         failure ↓           ↓
                                     no upload         recheck both
                                                  route A → expose → B
                                               platform B → accept → A
                                                      ↓
                                         paired proof or recovery
```

### Entry and timing

1. Bind the operation, source revision, target order, allowed effects,
   stop rules and exact recovery branches to one reviewed decision.
   Check stream availability, source and archive identities, evidence
   capacity and rollback retrieval. Apply the [W-008 mapping](#w-008-payload-ownership)
   before assembly. Select only declared inputs. Reject wrong owners, swapped
   roles, missing or changed files and unreviewed DNS changes locally.
2. Split read-only checks out of transaction application_baseline (1200–1211).
   It currently relies on payload settings. Stream the reviewed check with
   bounded expected values from the sealed operation over the existing SSH
   transport. Keep observations on the workstation. Do not create remote
   state or depend on the pending upload. Require results from both peers
   before outer 1158. Retain the later secondary check at 1218.
3. Check pinned host and hostname, capture fresh per-node boot identities,
   verify parent, manifest, imports, permissions, installed helpers, serving
   and sync services, clean queues for release transport, local DNS and
   trusted HTTPS over both families, all four VIPs on A and B BACKUP.
   Check backend identity, chain and expected non-sending status directly
   from both proxies. Verify independent observer, console and responder.
   Avoid conflicting package windows or prove exclusion. Check clocks
   against the approved window. Refuse ambiguity on either peer.
4. After upload verify exact payload identities. Recheck boot, locks,
   parent or expected child, ownership and health before each transition
   and on resume. Take journal cursors before commands. Capture bounded
   expected and observed values, time and exit status before asserting.
   Preserve alert queues and unrelated residue.
5. Budget the actual profile from measured upper bounds for transport,
   both transitions, convergence and readback. Reserve time for reverse
   restoration, settlement and independent verification before the first
   mutation. Stop forward work when the next step plus reserve cannot fit.
   Use one monotonic deadline across retries and observers. Outer 1140–1154
   binds 240 seconds forward plus 600 recovery to a diagnostic. The 660-second
   trial is separate. Neither sets permanent or package limits. Require
   measured bounds before live approval. Stay attended or defer when
   supervision is inadequate. Never extend a deadline after observer loss.

### Execution and failure decisions

| Last established state | Action and proof |
| --- | --- |
| Rejected locally or by a peer | No upload. After partial staging clean only identified operation paths. Record failed cleanup separately. |
| Routine route prepared on A | Prove exact child and retained routes over both families, then B baseline before exposure. On activation failure verify local restoration of prior selection and serving state. A missing reply requires readback before any recovery. |
| Child exposed | Verify exact replicated manifest on B and both VIP families. On rejection preserve healthy selections, reconcile pointers and pending transfers on both peers, hold DNS and report partial HA. Never infer permission to reverse A or repeat exposure. |
| Platform maintenance | Accept B first with repeated BACKUP, DNS, HTTPS, synchronization and stable A ownership. Recheck capacity before A. Never restart both. Stop after a failed peer. Use the [package branch](#proposed-delivery-sequence) for upgrades. No implicit failover. |
| Failed mutation | Restore only proven changes in reverse order from verified prior state under the approved branch. Recheck bytes, metadata, services, both address families, sync and settled ownership. Preserve failure even after recovery. Return 125 for unproven recovery after mutation. Lost transport alone proves neither failure nor restoration. |
| Paired success | Compare selected releases and manifests, trusted endpoints, retained routes, DNS, ownership, journals and residue. Record application login, WebSocket and notification acceptance separately where applicable. Preserve consumed state and archive through the existing lifecycle. |

### Qualification before implementation acceptance

W-013 owns the future change. Use existing production-path SSH substitution
and focused selection. Demonstrate a legitimate reboot before admission and
one normal transition for each order. Reject wrong identity, changed parent,
missing import, bad backend TLS, unhealthy peer and mismatched source before
either upload. Prove post-admission reboot, lost reply and exhausted forward
budget prevent progression. Exercise A restoration, B rejection after
exposure, failed standby and incomplete restoration. Check command ordering,
zero unintended writes, no replay and independent recovery evidence.
Time the actual end-to-end paths. Preserve trial and withdrawal limits.
No new fixture framework, operation registration or implementation is part
of this plan. AC-004 remains open through qualified implementation.

December 20 verification covered PLAN, WORK and RESULT. Workspace review
identified no extra tests. Link, whitespace, portfolio, scoped hook,
deployment window and successor checks passed. The Caddy tree matched
HEAD. No deployment, package refresh, service action or send was attempted.

## W-012 isolated package qualification

**Reject a hold alone. Prefer a Caddy-only negative APT preference for
native qualification.** No production policy changed. The existing
[Webmin exposure](#w-011-paired-inspection) remains. This supersedes
the hold proposal for future design.

December 20. Rootless, disposable, network-disabled containers used the
cached Debian 12.15 image (APT 2.6.1) and Debian 13.7 Webmin 2.670 image
(APT 3.0.3). Both began with inert architecture-independent packages
named caddy and w012-other at 1.0 and an isolated local index offering
2.0. Debian 12 exercised native APT upgrade. Debian 13 exercised the
installed Webmin scheduled update script with action 2. Its first invocation
rejected a relative script path before selection. The absolute installed
path worked. The images differ from the live combination and the local
index used explicit fixture trust. No real Caddy binary or key was installed.

| Decision | Observed in both environments |
| --- | --- |
| Does a hold isolate ordinary updates? | Yes. Only the unrelated package advanced. APT still offered 2.0. Noninteractive explicit installation without a hold override refused. |
| Does a hold survive a controlled change? | No. Both direct dpkg and explicit APT replacement cleared it in each direction. After rollback the next simulated upgrade immediately selected Caddy again. Reapplying the hold worked but depends on controller survival. |
| Does one preference survive? | Yes. Package caddy, version wildcard, priority minus one. The automatic path advanced only the unrelated package. The preference remained byte-identical after exact-version upgrade and downgrade. A subsequent simulated full upgrade selected neither installation nor removal of Caddy. |
| Can discovery continue? | The default candidate disappeared. The APT version listing still exposed 2.0 before and after recovery. Read authenticated repository versions, filter by approved origin and architecture, compare Debian revisions and verify freshness. Never equate a missing candidate with current status. |
| What happens on failure? | A substituted archive failed hash validation before mutation. A separate package failed configuration after unpack. Both environments reported half-configured 2.0. The simulated recovery selected only 1.0. Exact downgrade restored the original marker, kept the unrelated package at 2.0 and passed dependency and package audits. |

The preference is a scheduling control. Explicit version selection still
works. Require a reviewed, single-package plan without removals, validate
the actual artifact and recheck the policy and installed state after each
transition. Never disable global updates. An unrelated package requiring
a new Caddy version needs review. The independent package test does not
settle reverse dependencies, shared library restarts or other controllers.

**W-014.** Before any live proposal, use a matching disposable Debian 12
ARM64 environment, the installed Webmin revision and verified real package
pair. Prove signed discovery and deduplication, dependency behavior, service
restart effects, loaded modules and configuration, previous package recovery
and continued unrelated updates. Verify a replacement security alert before
excluding Caddy from automatic updates. Preserve the HA and W-015 gates.
No native release, alert delivery, HA outcome or production authority follows.

Caddy retains private caddy-w012.jpl6Yk2s through native qualification
and retirement review. It holds both fixture archives, per-image logs,
statuses and test inputs. The Webmin image warned about unavailable
compressed indexes before using the local plain index. Candidate visibility,
actual package transitions and the deliberate hash rejection verify use.

Workspace verification covered PLAN, WORK and RESULT. No further tests selected. Scoped hooks, link paths, whitespace, portfolio and both deployment policy checks passed. Caddy matched HEAD.

## W-014 ARM64 package qualification

**The explicit ARM64 preference passed in isolation. Native HA qualification
remains open.** December 20. No production hold, update exclusion, restart,
alert, deployment or registered operation change. The [W-011 scheduled
exposure](#w-011-paired-inspection) remains.

### Inputs and boundaries

Read only the approved standby archives, public key, signed repository
metadata and Webmin version over pinned SSH. The keyring and signer match
W-011. Verified InRelease, the ARM64 Packages digest and size, and both
package records and archive digests. The November 5 index is evidence for
these versions only. Verify signer provenance independently at enrollment.
Webmin 2.680 matched the [reviewed asset](../../Webmin/configs/installation-assets.json).
Only the unrelated and dependent fixtures used a separate trusted local
index. No production settings, credentials or certificate copies entered
the containers.

Rootless Podman ran without external networking. Debian 12.15 used APT
2.6.1, systemd and the actual ARM64 Caddy binaries under user-mode QEMU
on x86-64. The container's amd64 Caddy was removed first. The lab moved
its container-only service start blocker aside and used a test unit
override for the emulator. The repository Caddyfile and Pi-hole health
route used loopback bindings, a synthetic certificate and no node-specific
second site. Lighttpd and Unbound were already failed in this disposable
image. Neither backend nor VIP health is established.

Debian 13.7 used the Webmin 2.680 package files extracted over the 2.670
fixture, its scheduled action 2 entrypoint and APT 3.0.3. This tests the
actual selector with the newer module files, not a clean Webmin install
or the exact production combination.

### Evidence and decision

| Boundary | Result |
| --- | --- |
| Discovery | The cached mirror lacked Packages.gz. APT rejected it. Selected the signed plain index without weakening verification. A truncated version pipeline exited 141. Retaining the complete list fixed that check. Version listing exposed 2.11.9 while 2.11.8 was installed even with no default candidate. |
| Architecture | Generic caddy priority minus one still allowed automatic ARM64 selection on the foreign-architecture test system. Use package caddy:arm64, all versions, priority minus one for the next qualification. This failure does not establish native behavior. |
| Webmin | Automatic selection updated the unrelated control from 1.0 to 2.0. A dependent requiring Caddy 2.11.9 remained at 1.0 and Caddy stayed at 2.11.8. Dependency checks passed. Surface deferred dependencies during review. |
| Controlled transition | Each simulation selected only Caddy. Exact 2.11.8 → 2.11.9 → 2.11.8 changed the service PID each time, with successful systemd results. CLI builds, module lists, configuration validation, preference integrity and trusted dual-stack HTTPS 204 passed. The new executable matched the inventory and reversal restored the former digest. |
| Interruption | In a second measured run each family had five unsuccessful requests during each transition. The surrounding successful responses were 1.37–1.43 seconds apart on upgrade and 1.38–1.51 seconds apart on reversal. These are sample brackets in this lab. Seven-second package transactions do not imply seven seconds of outage. |

Before live use, qualify native Debian 12 ARM64 with matching Webmin,
real service override and dependencies. Prove independent monitoring,
coupled VIP behavior, package recovery and the acceptable restart window
under the [paired plan](#w-004-deployment-and-recovery-plan). Test the
replacement release checker for signed fresh inputs, duplicate suppression
and failure reporting before excluding updates. No checker was implemented
and no alert delivery was attempted. Do not infer current availability,
target timing or an unattended safety guarantee from emulation.

Caddy retains caddy-w014.IVY7VxOi privately through native qualification
and retention review. It contains source and lab inputs, signature result,
per-run logs, statuses and timing observations. Earlier failed checks are
preserved. No executable change was made to the deployment source.

Workspace verification covered WORK and RESULT with no additional tests. Scoped hooks, links, whitespace, portfolio and deployment policy checks passed. Caddy matched HEAD.

## W-006 independent registration

December 21. Aaron requested concurrent registration after the held
W-015 definition blocked [Foundation W-016](../2026-12-20-pihole-foundation/RESULT.md#w-016-independent-registration).
The [candidate registry](../../Caddy/manifests/deployment-candidates.tsv)
allows independent preparation. Keep one selected graph per checkout
and serialize live execution on the pair. Revalidate the accepted parent
after any release. W-015 remains held with its original execution inputs.

Host and Debian policies passed. Regression checks covered two proposals
alongside a selected operation, isolated preparation, duplicate and
unknown actions, source drift and stale parents. Registration gives no
execution authority. Caddy retains the private registry and isolation
receipts with the December 21 W-011 review through W-016 disposition.

## Native test placement

December 24. Both inventory proxies are Pi 5B boards with 8 GiB RAM.
The only listed development node is an ARM64 Jetson Nano on Ubuntu Focal.
There is no matching spare in server inventory. Recommend borrowing a Pi
5B with disposable storage for Debian 12 ARM64 package and reversal tests.
Use a second isolated peer for the coupled VIP checks. An existing native
ARM64 hypervisor with two disposable Debian guests could cover service
behavior if available. Verify physical timing on representative hardware.

Match the recorded Webmin revision, package dependencies and unit override.
Use an isolated switch or VLAN with test addresses, synthetic credentials,
independent probes and no route to production VIPs. Never clone live
private keys or enroll the lab in production. One device cannot establish
paired recovery. Keep the existing emulation evidence for package logic.

## December 25 caller check

At 4e9aab8 the two generic helpers in the [removal order](#removal-order)
still have definitions but no local call in their scripts. Keep the
sync-specific predicate. The three old mode selectors remain in the
transaction and outer runner, successor policy and production-path regression.
Artifact manifests also retain historical references. Do not delete a branch in isolation.

W-005 should share quarantine setup first, preserving negative cases,
receipt ownership, old-state checks and restoration. Then retire 35ak only
after current installation and rollback cover its supported callers.
Keep 35al until paired recovery is proven and 35am until Notification
releases its attribution dependency. Requalify pinned consumers before
replacement. [W-013](../../../personal-codex-skills/changes/2026-12-15-code-registry-review/RESULT.md#w-013-capacity-decision-and-manual-sync)
records the 145,214-line Server Configs baseline. No verified credit or
authority to remove production paths follows from this count.

## December 25 deployment method

W-005. The documentation test failed on a real Keepalived link because
its isolated tree omitted the target. Include that one existing runbook
and rerun the existing good and broken link cases. This checks the reader,
without requiring either host.

The [instructions](../../Caddy/AGENTS.md) now separate review, offline
registration, routine application additions, authenticated replacements
and HA maintenance. Keep one scoped approval per operation, supply the
reviewed digest automatically and reserve transition evidence for actual
ownership changes. Do not impose the platform sequence on routine additions.

[W-069](../2026-12-19-caddy-notification-integration/WORK.md) demonstrated
that independent registration alone did not decouple qualification.
The replacement test still required the consumed Apprise digest pair.
An unchanged copy reconstructed a prior parent in the test. The candidate
also changed which accounts must survive recovery. Bind the actual pair
and check both current and proposed imports. Longer term, move the pair
into the reviewed operation specification with independent registration
and parent checks before removing the duplicate constants. Keep rejection
of altered content even if the supplied checksum changes with it.

Separate quarantine setup from its rejection cases. Keep the node-specific
inventory and restore decisions. The generic directory predicate in the
transaction and regular-file predicate in validate-caddy-ha have no
direct local calls. Verify external sourcing and selected payloads before
removal. Keep the sync-specific predicate and historical selectors until
replacement and recovery coverage can run without them. No savings claimed.

### Further simplification

W-069 removed size-based identity selection. Repeated scope checks still
span upload, test dispatch and authorization. Consolidate per executable
at its input boundary. Keep an independent target allowlist so that a
wrong controller selection cannot silently grant access. Use the same
validation in offline and live modes. Retain separate terminal records.

The application transaction already stages a split publisher. Requiring
the installed default to support split publication would introduce an
unrelated platform upgrade. Check the staged path and deployed baseline
separately. For quarantine first share the directory setup and command
invocation in isolated cases. Keep A and B restore decisions separate
because they restore different ownership and inventories. Avoid another
coordinator. Apply changes only to the inactive graph and rerun both
real branches with changed-parent and incorrect-owner rejections.

## Server Configs consolidation

December 25. [Code Registry W-013](https://github.com/Racerx323/personal-codex-skills/blob/main/changes/2026-12-15-code-registry-review/RESULT.md#six-repository-refresh)
measured 153,956 lines at e259f0a. The working-tree census used newline
counts. Nautobot accounted for 65,032, Caddy 34,041 and Webmin 17,026.
Only 68 lines were exact duplicate files. Those are independently owned
application proposals and production fragments. Preserve both contracts.

| Owner | Change | Gross reduction before this ledger |
| --- | --- | ---: |
| W-003 and W-005 | Removed two caller-free predicates. Shared the six A and seven B invocation blocks separately. Reused one Pi-hole payload identity. | 98 |
| Caddy integration | Linked 100 earlier result headings to the published e259f0a record. Retain current outcomes, open work, references and the complete W-067 onward record. | 2,023 |
| Nautobot | Reused one local service schema per boot, logout and workload document. Kept all five required names and closed properties. | 165 |

W-005 retained all 14 quarantine decisions, comparing scenario, expected
and observed state and exit status to the pre-change run. Both initial
runs stopped later at the W-008 obsolete DNS owner lookup. Restoring
Server Configs ownership for the general Keepalived paths exposed a
second failure in publication. Six stale Pi-hole checks disagreed with
both the accepted source and serving manifest. Bound them to one
reviewed value and refreshed the inactive runner pins. All 127 decision
files were produced. Four focused host profiles passed. No operation
was selected. W-013 still owns the separate legacy notification paths,
DNS baseline mismatch and paired qualification.

The Nautobot migration manifest is consumed by runtime continuation,
templates and rollback checks. Keep it. The workload service object
requires memory and invocation fields. The boot and logout objects
require invocation and restart fields. All three retain distinct schema
roots and validate independently. One shared test input was rejected
by the workload schema as expected for the different fields. Matching
inputs passed and invalid, missing and unexpected fields failed.

Preserve the Webmin upstream baseline for patch verification. No charged
reduction is assumed. Compare the same branch after a completed sync.
Do not sum this reduction with the previous documentation estimate.

## Credential scope dispatch

December 25. Six outer runner branches now use one credential scope
expression. The onboarding test originally extracted functions without
their required variable. Both affected fixtures now extract the source
declaration. All four host profiles passed after correction. The .51,
.50 and repository sync paths passed disconnected paired checks.
Keep W-069 inactive until sender custody and HA review are complete.

## Certificate path reassessment

December 25. The initial disconnected run lacked the accepted reconciler
input. The independently retained file matched both owner pins. With
that input mounted read-only, both preflights passed and the first
publication returned 1. No live operation occurred. The expected baseline
comparison during standby rollback did not establish why A failed.
The fixture lost the node publisher diagnostic on container exit.
Preserve that bounded diagnostic in the existing isolated test before
further qualification. Require the complete success and recovery matrix
before relying on this procedure. No replacement approval follows.

The captured publisher error identified a denied nested network namespace.
The disconnected rootless test passed all 20 scenarios with SYS_ADMIN
limited to that disposable container, read-only Caddy source and the pinned
reconciler. Standalone evidence verification also passed. Keep the standard
wrapper unchanged. It still lacks this nested namespace capability here.
The private December 25 certificate-offline receipts retain observations
and the failure diagnostic for Caddy review until qualification closeout.
This proves isolated inventory repair and recovery only. New certificate
rotation and live HA acceptance remain open.

## Credential regression simplification

December 25. W-005 replaced nested scope matches in the isolated
credential setup with one ordered account list. All seven outer runner
paths passed independent paired verification, including the separate
alert and repository sync cases and ordered NTP senders. No change to
live credential custody, deployment selection or recovery authority.
W-003 retains the historical selector holds. W-013 still requires
separate approval for live-path redesign.

## Credential selection

An incomplete local edit omitted the account lookup and stopped the
first offline run. The corrected controller uses one account lookup for
admission and test setup. The target retains independent validation.
All seven paired paths passed. Conflicting offline selectors stop before
staging. The inactive manifest remains unchanged. W-013 and W-057 stay
open. No live authorization or deployment follows.

## December 25 evening selector review

W-005. The three selectors remain in both deployment scripts,
deployable-successor-policy.sh and the production-path regression.
The live pair has active Caddy and Keepalived services. Matching live
release targets do not prove recovery. Keep 35ak pending supported unit
installation, queue access, timer and rollback evidence. Keep 35al for
paired recovery and independent alert coverage. Notification must release
the attribution dependency before retiring 35am. No selector removed.
The two production Pi 5 hosts remain in service. The development inventory
has no matching spare. W-014 still needs the isolated native pair for HA.

## W-013 neutral predecessor

All six predecessor digests matched the published server revision.
The neutral transaction now reads both Keepalived inputs from their
server owner. Outer assembly respects the requested manifest scope.
Refreshed the inactive pins. Syntax, formatting, readonly collisions,
window and successor checks passed. Host and Debian serving health tests
passed. They do not exercise an active paired reversal. Keep 35ak, 35al
and 35am until replacement, recovery and attribution are proven.
Aaron confirmed no spare ARM64 pair for W-014. Exclude serving nodes.

Direct offline assembly selected six notification files and one health
unit in their respective scopes. Each NTP credential archive contained
only the transaction and credential helper. The production regression
took its no-successor branch. Caddy retains fleet-advance-sEIFpdCv through
paired recovery review. No historical selector was removed.

### Certificate runner reassessment

December 25. Standard isolated publication reached the validator and
failed to create a nested network namespace. The separate rootless run
passed Bash twice to the image and exited 126 before any case. No target
contact. The image already starts Bash. Use the wrapper argument shape
and the previously qualified isolated capability with only Caddy and the
pinned reconciler mounted read-only. Require all twenty scenarios and an
independent evidence check. No rotation or production inference.

All twenty disconnected certificate cases passed on the revised source
and the evidence verifier passed. These cover standby-first inventory
repair, containment, rollback failure and drift. They leave new issuance,
independent alert coverage and real paired reversal open. Retain private
fleet-advance-sEIFpdCv under Caddy through production review.

## Whole-component baseline

December 28, e43d647. AC-009 planning baseline only. The Caddy tree
matched Git. The five existing edits elsewhere in the checkout were
outside that inventory. Counts are physical lines, not Registry credits.

| Group | Files | Lines | Review |
| --- | ---: | ---: | --- |
| Scripts | 23 | 15,916 | W-016 and W-017. Only 2,401 lines marked node-installable. |
| Tests | 47 | 11,593 | W-005. Separate behavior, policy enforcement and runner self-tests. |
| Docs and root | 20 | 4,805 | W-019. Keep operator paths short and historical evidence retrievable. |
| Manifests | 27 | 1,020 | W-018. All 78 accepted identities matched the deployed columns in production-artifacts.tsv. Preserve independent checks. |
| Configs, units, templates and proposals | 38 | 996 | W-016. Separate active inputs, rebuild dependencies and proposals even if bytes match. |
| Total | 155 | 34,330 | Recount after each batch. |

The transaction and outer runner account for 11,616 lines. Compare
their shared mechanics first. A size count does not establish disuse.
W-020 found 121 Caddy-named temporary entries, three local validation
images and shared evidence. Some paths were inaccessible. No reclaimable
size or disposal authority established. The [Registry measurement](../../../personal-codex-skills/changes/2026-12-15-code-registry-review/RESULT.md#capacity-reduction-review)
remains independent. No production behavior changed.

## December 28 routine route and rebuild review

W-016. [Registration](../../Caddy/docs/DEPLOYMENT_LIFECYCLE.md) precedes
[five routine steps](../../Caddy/docs/APPLICATION_ONBOARDING.md#routine-release-sequence).
Prepare one candidate, check A, release the same child for replication,
check B and finish acceptance before DNS. Check parent and certificate
at preparation and admission because both can change. Reuse the reviewed
fragment and original parent. Failure before exposure keeps B unchanged.
A secondary rejection holds DNS and records both revisions. Uncertain
recovery stops progression.

W-017. [Platform work](../../Caddy/docs/caddy_plan-v1.1.md) has six stages,
standby first and reverse recovery. A replacement still needs the declared
[owners and inputs](../../Caddy/docs/INSTALLATION.md), including DNS,
Keepalived, trust, service identities and queue recovery. No clean rebuild
or native pair was demonstrated.

W-019. Both planning prompts now reuse those guides. Documentation policy
and its regression passed. Retain the shared collision checker at its
required path while the workspace and Caddy selectors depend on it.

December 28, W-019. [Repository retention](../../AGENTS.md#repository-state-and-history)
now governs tag selection. The host policy suite passed after correcting
a link outside the documentation fixture. All three pending outcomes can
omit a tag. Mismatched history still fails. Incident holds and required
archive verification remain independent of the pending state.

December 28, W-019. The SSH self-test failed on obsolete instruction text.
It now exercises capture and cleanup directly in the focused host suite.
Systemd validation checks the units and worker independently of headings.
Ordinary guide changes select four of ten Caddy policy hooks. Onboarding,
reproducibility and all tracked non-Markdown inputs retain their selections.
Repository and systemd host profiles passed. No live changes.

## December 28 ownership and artifact review

W-016. The transaction now reads both VRRP states and four VIPs in one
function. Routine admission still rejects split families. The controlled
exercise waits for its selected state, including Fault with zero VIPs.
Keep the node checks at admission and before exposure. The controller
can verify the release parent and order but cannot establish local TLS
validity or actual ownership. Keep rollback tied to the original parent.

The application harness expected a removed credential variable. It now
uses the account and scope functions. The exercise also confused source
and installed bytes. It now checks source first and uses separately
retained publisher and finalizer files when deployed hashes differ.
The reconciler matches the accepted inventory. Both offline exercise
entrypoints passed, including stale preflight and reverse restoration.
The inactive manifest and outer pins were refreshed. No live selector changed.

The standard certificate container could not create a nested network
namespace. Use the [previously qualified isolated setup](#certificate-path-reassessment)
for that check only. All 22 scenarios passed on the final runner and the
independent receipt check passed. The host profiles also passed. These
results grant no live acceptance. Keep W-017 open for a clean replacement, paired
convergence and recovery with external trust and notification inputs.

## December 29 paired review

W-016 reassessment. The first certificate image lacked Python. The second
reached setup but lacked the accepted publisher mount. Neither exercised
a transaction. Use the Python image, accepted publisher from the installation
inventory and pinned reconciler. Verify all scenarios and independent readback.
The primary exercise passed routine success and recovered the failed trial.
Its setup deleted both validators for a primary-only trial. Standby now
requires the accepted validator to reconcile. Retain and verify its exact
bytes while still proving first installation and removal on primary.
These are lab failures. No live node or selector changed.

The first edit assertion stopped before writing. A second process loaded
the old fixture before the correction and repeated the same missing-file
failure. The transport logs identify the same missing standby helper.
Neither trial qualifies the corrected source. Keep the physical isolation
check separate from the adapter's simulated namespace and scheduling.

### W-017 replacement inventory

Each role has 39 [production mappings](../../Caddy/manifests/production-artifacts.tsv).
All 38 file sources matched per role. Running the accepted script installer
against two empty temporary roots produced 12 matching deployed files
per role including the historical publisher and finalizer. Temporary
roots retired. The other 27 mappings per role break down as follows.

| Owner | Outside the scripts-only restore | Required proof |
| --- | --- | --- |
| Server Configs | 22 remaining mappings including role environment, units, Keepalived and worker settings | Render role-specific environment and verify installed modes, identities and activation |
| DNS | Four Pi-hole and Unbound files | Verify paired resolution and readiness over both families |
| Caddy | One generated payload manifest | Rebuild a matched release, verify convergence and recovery |

The [external inputs](../../Caddy/docs/INSTALLATION.md#required-facts)
include package provenance, SSH trust, TLS material, five verifiers,
node-specific headers, worker credentials and network policy. Source
coverage cannot establish custody or a clean install. Next prove those
handoffs and installed state on a disposable pair before claiming replacement.

W-016. All 19 application scenarios reached their expected outcomes,
then receipt assembly failed. The log combined primary trial dispatches
with the installed standby finalizer. It lacked the node identity.
Compare each dispatch with the selected node's contract and require
both roles except where the timeout prevents transfer. Keep all three
tool checks. Rerun the full path because the old log lacks this field.

### W-016 order verification

The corrected application suite passed 19 scenarios. Independent
verification rejected nine altered or incomplete records. The standby
validator matched the accepted installation while the primary trial
restored its original state. The certificate suite passed 22 scenarios
and independent verification. Standby acceptance preceded primary
publisher installation and promotion. The application path separated
primary acceptance from exposure and standby verification.

The application test substituted network namespace creation. The
certificate test used a disconnected rootless container with nested
namespace capability. Serialized filesystem and transport substitutes
do not prove native HA, scheduling or clean pair replacement. No live
activation or selector retirement. Retain the private edge-review-llkyyxzs
qualification summaries and failure logs through the W-016 and W-017 review.

### W-016 web-health fixture

The inactive successor check exits before the web-health branch. Compare
both existing test paths using one test-only substitute for systemctl and
journalctl. Preserve per-node logs, cursor progression, node A failure,
recovery and subsequent success. Stop at isolated verification. No new
operation, live authorization or historical replay.

Two isolated checks stopped before acceptance. The original fixture built
the older broken unit against the current deployed pin. Using the current
unit instead passed identity but failed the required broken-path check.
No target was contacted. The dormant migration requires different before
and after states. Keep that distinction in temporary roots, retain the
production pin and decline live reuse. Verify rollback bytes on both nodes,
the failed start, the successful sequence and tamper rejection.

The two test paths now install [one substitute](../../Caddy/tests/web-health-command.sh)
under both command names. The host and network-disabled Debian entrypoints
passed. The enclosing regression then exposed a separate gap. The outer
branch returned before producing nine required notification state decisions.
It now invokes the existing contract check. The unchanged installation
regression passed in both environments with a disposable web-health
selection and updated test-copy manifest binding. The ordinary inactive
check returns early and cannot demonstrate this. Runner output now stays
under the supplied test evidence directory for this scope.

Across both entrypoints, the new fixture and its registrations, the change
saves 25 lines and replaces four embedded command bodies with two shared
behaviors. It adds one test file. The first executable check rejected its
missing index mode. Intent-to-add supplied the mode without staging contents.
Keep the deployed identity for production. The prior unit is a test input
only. The historical migration cannot be reused against the current unit.
No service, sealed bundle or live selection changed. The changed source
identities affect [W-069](../2026-12-19-caddy-notification-integration/WORK.md).

The affected host and Debian profiles passed. Four sibling Notification
tests passed, including both inactive NTP senders through the coordinator.
These results do not renew private review bindings. The line count covers
local code and test registration only. [Registry W-013](../../../personal-codex-skills/changes/2026-12-15-code-registry-review/WORK.md#next-action)
owns provider measurement after any separately authorized publication.

Server Configs retains private service-review-xooi6q75 through W-016 review
and the next Nautobot controller qualification. It contains local profile,
controller, inspection and discovery receipts, including the early failures.
The evidence audit found no Git metadata or coverage errors. The workspace
verifier covered 12 of 16 paths. Direct checks covered the inactive
specification and pins, focused profile, lifecycle table and Nautobot JSON.
Both affected Python suites and the shell substitute ran through their
respective callers.

### W-016 independent test changes

[Methodology AC-029](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/PLAN.md#ac-029-simplify-the-engineering-workflow)
identified two avoidable dependencies. Keep the supported web-health test
bodies outside pinned programs and exercise them from the existing inactive
regression. Use the real entrypoints and reject live use of the offline
selector. Keep indexed modes mandatory for publication. Verify a new local
executable, a missing file and a tracked non-executable separately.

December 29. Moved 342 lines of qualification code into
[web-health-paths.sh](../../Caddy/tests/web-health-paths.sh). The two
operational scripts went from 11,508 to 11,185 lines. This separates test
maintenance from operational hashes. It does not eliminate the test code.
Checked the inactive manifest and both runner bindings. Both entrypoints
rejected conflicting weekly selection with exit 64.

Serving health and the focused runner passed on the host and network-isolated
Debian. Host repository policies and application onboarding passed. The
inactive regression now exercises standby-first order, node failure,
recovery integrity and queue checks. Strict mode rejected the new executable
before Git registration and rejected an incorrect mode in a disposable index.
Local checks allow a new executable only while it is untracked, unignored
and absent from HEAD. Publication checks stay strict.

No activation, sealed bundle changes or native HA acceptance. The
[notification owner](../2026-12-19-caddy-notification-integration/WORK.md)
must bind the current programs before staging. The
[methodology result](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#ac-029-workflow-simplification)
owns the cross-project checks.

## December 29 replacement comparison

W-016 through W-020. Both role renders were 0640 and matched their own
accepted deployed digest, rejected the opposite role by comparison and
matched the installed bytes over pinned SSH. The initial account choice
failed authentication. The inventory account succeeded. Both current
files were root:caddy-tls 0640. The environment self-test and both
deployment policy checks passed. Both services were active through the
readback on each node. No native recovery exercise occurred.

All 78 production keys matched the accepted digest and action with no
extra accepted key. Use the production mapping for paths and ownership.
Keep accepted identities independent. The renderer still hardcodes the
deployment roles. Check its outputs against the inventory before changing
either. The [rebuild guide](../../Caddy/docs/REPRODUCIBILITY.md#required-external-inputs)
now delegates the full verifier list to installation.

Both private directories were root:caddy 0750. All five expected verifier
files and each edge header were root:caddy 0640. Both worker inputs matched root:pi 0640 on each host. No secret read or custody
claim. Verify the worker, peer SSH trust and protected TLS recovery from
their owners before relying on a replacement. No ignored Caddy files
surfaced in the checkout. Tests, docs and manifests are maintained inputs.
External images, backups and private receipts remain outside that check.
No retirement or selector change.
