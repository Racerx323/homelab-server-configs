# Caddy workflow modernization

Make routine changes predictable, reduce maintained code and keep the
HA pair recoverable. Server Configs owns this project. The approved
scope covers assessment and planning. On December 21 Aaron also requested
[parallel registration](RESULT.md#w-006-independent-registration) under W-006.
[Findings](RESULT.md) support the [work queue](WORK.md).

Keep the [architecture](../../Caddy/docs/caddy_plan-v1.1.md), accepted
inventories, coupled VIPs, immutable releases, archive tags and
[registered operations](../../Caddy/manifests/deployment-streams.tsv)
intact. The [integration owner](../2026-12-19-caddy-notification-integration/WORK.md)
owns live selections. W-015 and W-030 are archived. Keep W-069 and
W-070 independent of this review. The [December cleanup](../2026-12-10-caddy-cleanup/PLAN.md)
owns earlier completed retirements.

## Phases and acceptance

| Phase | Owner and work | Evidence required to exit |
| --- | --- | --- |
| AC-001 Assessment | Caddy maintainer. Classify history, consumers, failure boundaries, costs and policy gaps. | Reconcile all 71 terminal tags after the archive boundary. Account for all tracked Caddy files by role. Record uncertainty, registration status and baseline checks. No production inputs changed. |
| AC-002 Retirement review | Server Configs and registry owner. Reconcile enrolled repos, counted revisions and per-language rules. Trace candidate references across repositories, tags and install inventories. | Every proposed deletion has a purpose, replacement or proof of disuse, owner, recovery reference, test and net line delta. Hold unknowns individually. Establish measured fleet headroom before claiming credits. |
| AC-003 First removal batch | Caddy maintainer. With implementation authority remove only cleared items, starting with isolated dead definitions. | No registered or deployed identity changes without its own reviewed successor. Zero dangling references. Affected positive and negative checks pass. Net reduction across the registered set, confirmed at the next comparable scan. Stop if savings require reduced coverage. |
| AC-004 Admission and recovery | Caddy and Notification. Close the permanent-route admission gap within existing entrypoints. | Before any upload, reject one bad peer, wrong parent, unexpected boot, missing import, invalid backend TLS or unhealthy backend. Verify fresh boots before admission are allowed. Reject post-admission changes and lost replies without replay. Prove restored, partial and manual outcomes. |
| AC-005 Qualification and simplification | Caddy maintainer. Separate common invariants from optional modes in the existing selection policy. Retire redundant fixture plumbing where evidence permits. | Each retained scenario names the defect it detects. A permanent-only change selects no unrelated trial cases after independent coverage is proven. Shared-path edits select all affected profiles. Reproduce the archived 204, inventory and observer mismatches with correct and incorrect cases. Compare elapsed time, selected cases and net maintained lines against the same baseline. |
| AC-006 Approval and closeout | Operator and Caddy maintainer. Reconcile instructions, evidence, clean installation and archive handling. | Rehearse one routine addition and one failed platform change offline. One proposal per authorized scope, no checksum transcription, no repeated approved decision, no unowned residual path. Reconstruct the baseline without retired files. Verify terminal transitions and retrieval without publishing. |
| AC-007 Future pilot | Caddy owner and operator. Select an actual needed change under separate authority. | Confirm node and VIP health over both families, unchanged routes, matching releases, recovery coverage and no unintended residue. Record user-visible acceptance independently. Compare operator interventions and retries with the rehearsal. Archive only under publication authority. |
| AC-008 Automated updater | Caddy and fleet maintainers. [W-010](#caddy-automated-updater) can start independently. | Review the package and policy inventory, compatibility matrix, operator flow and recovery decisions. Implementation and live acceptance require later authority. |

## AC-009 Whole-component simplification

December 28. Aaron expanded the assessment and planning scope to all
of Caddy. Use the [inventory](RESULT.md#whole-component-baseline) and
[work queue](WORK.md#tasks-and-findings). For each retained file or
coherent group identify its consumer, trigger, failure prevented, owner
and recovery dependency. Include sibling consumers and dynamic dispatch.
Separate current runtime, replacement installation, maintenance, tests,
history and proposed work. Account for additions and unresolved callers.

Start with the minimum supported operations and the replacement path.
Keep routine publication primary first and platform maintenance standby
first. Preserve coupled VIPs, immutable releases, independent verification
on both nodes, TLS, credentials, backend authentication, health, durable
alerts and recovery after partial changes. Share packaging, transport
and dispatch only where the same failure handling applies. Keep target
authorization independent of controller selection.

Exit requires the W-016 through W-020 checks, AC-002 through AC-006 for
affected paths and a demonstrated decrease in routine steps, repeated
checks or maintained inputs. Compare the same change before and after.
Report Registry volume separately. No new framework, live change,
retirement, publication or acceptance waiver follows from this expansion.

## Caddy automated updater

The [W-010 assessment](RESULT.md#w-010-caddy-package-updates) covers the Debian ARM64 Caddy package on both HA nodes. Keep configuration
publication, credentials, certificates and Nautobot updates under their current owners.
Use the [fleet schedule](../../../homelab-ntp/ntpsec/docs/OPERATIONS.md) and
[attended upgrade precedent](../../../homelab-notification/apprise-api/docs/CONTAINER_UPDATES.md).
[W-011](RESULT.md#w-011-paired-inspection) identified Webmin as the scheduled installer. [W-012](RESULT.md#w-012-isolated-package-qualification) rejected a hold alone. W-014 must qualify package-specific exclusion and signed version discovery before changing that policy. Future qualification must demonstrate the following behavior.

1. Inventory both hosts from maintained sources. Identify signing keys, repository,
   holds, unattended upgrades, existing timers, modules and recoverable packages.
   Record unknown host state. Reuse existing ownership and avoid competing installers.
2. Check weekly on Monday at 09:00 America/Chicago with up to one hour of jitter.
   Send one authenticated, redacted fleet notice per new candidate. Stay silent
   when unchanged. Distinguish failed discovery from current status and verify deduplication.
3. Prepare one workstation command. Verify signed metadata, exact candidate and
   previous package availability, dependencies, service restart behavior, module
   compatibility and validation of both rendered configurations. Reject substitutions.
   Show impact, order, backups and recovery. Default to cancel. One attended decision
   covers the reviewed pair and specified recovery. Verify digests automatically.
4. Require AC-004 and independent monitoring before rollout. Upgrade standby first.
   Compare package, CLI and running executable, check both IP families, health endpoint
   (204), backends and coupled VIP ownership. Recheck roles and capacity before
   touching the active node. Stop on drift or failed checks. No implicit failover.
5. Rehearse cancellation, bad candidate, first-node failure and partial rollout.
   Prove exact package and configuration restoration or stop for manual recovery.
   Record failure separately from recovery. Close only after both nodes agree,
   accepted inventory supports rebuild and private receipts are retrievable.

## Sequence and limits

Start with W-016 and W-017 alongside AC-002. AC-003 can proceed for
cleared items outside the active graph under its own authority. Check
current operation bindings before changing any input. Use the [paired admission and recovery plan](RESULT.md#w-004-deployment-and-recovery-plan) before changing
live behavior. Qualify the revised procedure before any pilot. Do not
run a live change merely to test this plan.

Before each batch record the baseline, intended decrease, remaining
risk and recovery path. Reject moving code between registered repos,
compressing formatting, disabling scans or excluding tests as savings.
Measure net change including tooling and documentation. Security or
correctness work may add lines when justified. Keep it distinct from
retirement savings. Reassess after the second procedural failure on
one objective, including across successor IDs.
