# Nautobot deployment history

This file is the concise terminal-operation index for the Nautobot deployment.
Raw evidence stays private. Keep annotated tags for releases and
consumers that require them.

## December 30 production upgrade

j2-svpi4mf now serves Nautobot 3.3.2 and DNS Models 3.1.0. The local
checkpoint, migration, reopening and independent readback passed.
[W-042](docs/ROADMAP.md#december-30-production-upgrade) tracks the
scheduled backup, isolated restore and replacement-host archive.
The [serving record](manifests/accepted-live-state.yaml) identifies the
running release. The [qualification result](manifests/image-qualification-result.json)
describes the earlier static ARM64 checks. The September image remains
in its original annotated archive.

## December 30 capture helper maintenance

The first admission stopped during a scheduled notification. The fresh
approved installation on j2-svpi4mf passed independent readback without
changing services or timers. The [accepted runtime](manifests/accepted-live-state.yaml)
records the installed adapter. [W-042](docs/ROADMAP.md#checkpoint-and-retention-design)
retains the scheduled-cycle check.

## December 29 isolated restore

Aaron confirmed attendance and approved one `nautobot-application-restore-v4` stage
on j2-svpi4mf. [Source and CI](https://github.com/Racerx323/homelab-server-configs/actions/runs/52645779846)
passed. The controller started at 18:31 CST. It restored the [additional
capture](#december-29-post-retirement-backup) in isolation with Nautobot
3.2.3 and DNS Models 2.3.0. All six sections, complete logical comparison,
native checks, migration ledger and directory-only media passed.

Ansible and controller exited zero. Ten receipts matched independent
readback. The admitted boot, all five production container identities
and startup times held. The backup timer remained active. The isolated
containers, volume, temporary credentials and controller runtime were
absent after cleanup. The temporary unit was retired. The consumed
definition remains private and the operation slot is neutral.

Nautobot owns `nautobot-w042-restore-yucp97a1` and retained host payloads
through upgrade and recovery review. Disposal needs separate authority.
This closes only predecessor restoration. [W-042](docs/ROADMAP.md#w-042-recovery-sequence)
retains candidate migration, access, Jobs and production recovery.

## December 29 post-retirement backup

Aaron approved one additional capture on j2-svpi4mf. The guarded run
completed from 17:32:04 to 17:37:58 CST. Web initially refused connections
during restart, then returned HTTP 200. All five services were active.
Independent readback verified six sections, logical reference, new snapshot,
resume before upload, disposal, freshness and all 32 runtime files.
The next timer events remained December 30 at 03:20 and 04:05 CST.
W-042 retains the private receipt in `nautobot-extra.94H2UCN6/postflight`
through restore and upgrade review. This supplies rehearsal input only.

## December 29 ARM64 qualification

The corrected operation verified the private predecessor and passed
on j2-svpi4mf. The isolated image contains Nautobot 3.3.2 and DNS Models
3.1.0. Both command checks passed with the packaged configuration and
temporary application and metrics directories. The worker verified the
OCI contents. Independent readback matched the archive digest and both
terminal receipts. The watchdog confirmed stop after 51 samples with
a peak of 59.4 °C. All five production units and the backup timer were
active, HTTP health returned 200 and no system unit remained failed.

Nautobot owns private receipt nautobot-332-qualified.2IpJr8JE. Retain
the bundle, worker result and matching isolated archive through restore,
upgrade and recovery acceptance. Never replay either build. No production
image was loaded. No GitHub publication was needed.

## December 29 ARM64 command discovery

The 3.3.2 and DNS Models 3.1.0 image built and passed version and
dependency checks. Startup help tried to create the Git directory on a
read-only filesystem. The watchdog confirmed the stop. The two failed
units had no main process, the five production services and protection
timer stayed active, and HTTP health returned 200. The private Nautobot
receipt nautobot-332-native.DMmH3LMo retains the consumed bundle,
worker commands and result through successor acceptance. No publication
or production image load occurred.

## December 24 recurring backup correction

[W-033](manifests/workload-review.json) records the failed replacement
and successful corrective backup on j2-svpi4mf. The [current adapter](manifests/accepted-live-state.yaml)
retains interrupted storage probes. The original schedule is unchanged.
Both annotated tags and their commits were verified on origin.

| Terminal tag | Commit | Accepted state |
| --- | --- | --- |
| `nautobot-replacement-20261224-failed` | `fe53b91` | Preflight failed. All 32 prior runtime files retained. |
| `nautobot-replacement-20261224-verified` | `eefc193` | Verified snapshot. All 32 files match recurring_logical_promotion with the corrected adapter. |

Exact consumed inputs and receipts remain private. The tags preserve
the executed source and sanitized outcomes before the cursor repair.

## December 7 production inventory import

Seven production Devices and eight supporting objects were created on
j2-svpi4mf. The read-only repeat passed and all 105 exported values matched
the approved CSV. Annotated tag `nautobot-server-inventory-import-v1-accepted`
preserves the executed inputs and sanitized receipt manifest at commit
`5d25fce96da2ace77983b38272abe47c5e1db57b`. Its scope is the inventory import.

## December 7 mixed-workload trial

The first replacement import timed out during creation and rolled back. All
3,518 retained objects matched the pretrial readback. Workload acceptance is
open pending a concrete production task. Annotated tag
`nautobot-mixed-workload-v2-failed` preserves the executed definition,
bundle manifest and terminal evidence hashes under `Nautobot/terminal/workload`.

## Published mixed-workload failure

`nautobot-mixed-workload-v1`: November 25 live admission passed; the first
replacement Job failed after 840 seconds in retained-fixture deletion checks,
before creating the new profile. Independent readback verified all 3,518 retained
objects/controlled fields unchanged and complete transient cleanup. No full
workload or backup-overlap acceptance is claimed. The earlier controller-only
failure is preserved with it in `terminal/workload` at annotated tag
`nautobot-mixed-workload-v1-failed`. Archive commit:
`caf675f567a9ae9507cde5aff3a5154eaef4228c`; tag object:
`3556be9c099ca5a44c55b24a8a47e5a5b3e4b359`. Independent remote fetch verified all archive,
bundle and source hashes, including privately retained inputs. Accepted live state
is unchanged; the operation slot is clean and disabled. Both inactive controller
links were removed; their unit files and receipts remain retained.

## Published baseline operations

| Operation | Result | Terminal tag | Definition commit | Bundle SHA-256 |
| --- | --- | --- | --- | --- |
| `nautobot-host-baseline-v1` | Rolled back | `nautobot-host-baseline-v1-rolled-back` | `33ae47c6baaeba267b4bdcdbfb5725d5a68383e2` | `e06a61318470a8520edf8c05950d3f8915781492d53165eebe9ceeaf6324c0de` |
| `nautobot-host-baseline-v2` | Rolled back | `nautobot-host-baseline-v2-rolled-back` | `fb3e06ecd7990311cf1b10c0a988325b5923c9b7` | `7d98b1179c7f528ce4c9303bbf0674ba3f3f03dc67a90d4e437d9da8b0287097` |
| `nautobot-host-baseline-v3` | Manual intervention | `nautobot-host-baseline-v3-manual-intervention` | `32d899d1d22d4506daa7710384cd75b026e214a1` | `67bd775d73e2bb05fcf9bb64f794a853b28e4d1dba60dec0a66554ee35a06c50` |
| `nautobot-storage-diagnostic-v1` | Diagnostic complete; rollback conditions met | `nautobot-storage-diagnostic-v1-action-required` | `e633c66dba4fc18cad72897a91f30311d3e33fdb` | `575a5cad32cd4f836fb2851d83a0efb7123caa8fff5d4bf683dc3a1c4a212451` |
| `nautobot-uas-quirk-v1` | Rolled back; storage action required | `nautobot-uas-quirk-v1-rolled-back-action-required` | `c8682930bc6906284b1ffa8d2d17d2a4e556bc16` | `14d4f39a672b6b9ca6843948091fe3c6815779a3ae973b9505b0af337fb912ae` |
| `nautobot-uas-quirk-v2` | Rolled back; storage action required | `nautobot-uas-quirk-v2-rolled-back-action-required` | `e3ab01b8431999027d03f00d5c310822f9356279` | `8b55c1371d1dcffa5e76e4c363869328928ec4e472e8b287604ce11a2ff91166` |
| `nautobot-uas-quirk-v3` | Rolled back after ambiguous broad gate; operator remediation immediately effective, soak pending | `nautobot-uas-quirk-v3-rolled-back-operator-applied` | `f5ce8344ab6f4c2035a617cad4684603586b8c9f` | `0899f68448ca28696044174c7a55fe68621ffdcc29c274f6782aa15875322336` |
| `nautobot-storage-diagnostic-v2` | Immediate post-quirk baseline healthy; soak pending | `nautobot-storage-diagnostic-v2-baseline-healthy-soak-pending` | `8728fc88b13b46315fffa0a3af64bd767e90b4c7` | `616772e4ac259cb99bb4e3a27b7b5024ab3c17fdc03eb8ff94a0ff321f49a05a` |
| `nautobot-storage-soak-verification-v1` | 24-hour storage soak healthy; isolated restore pending | `nautobot-storage-soak-verification-v1-passed` | `eb38b4923ba6bfbc4f458870b6555a6e39d91f77` | `e3a94ecd20ee5070b86e92f6cf4e16faa56762cca3cfec4dc4e31492dc538305` |
| `nautobot-host-baseline-convergence-v1` | Stage-3 host baseline accepted with retained limitations | `nautobot-host-baseline-convergence-v1-accepted` | `e55ac4d5922a347bd2502271e1b850b700cf8bb4` | `dd94e06d18d670338a909890bfea13d32f46d20e693de5aaaa6c272447b16838` |
| `nautobot-dual-stack-identity-v1` | Stage-4 identity accepted with retained limitations | `nautobot-dual-stack-identity-v1-accepted` | `0930dc431d73362bff8ffcd87e010c6a29e40d22` | DNS owner bundle `39b472e210a9ff7e95c027e8fdf683b018921e0520a72d517eb6331fe2b9c50c` |

Accepted baseline identity: [accepted-live-state.yaml](manifests/accepted-live-state.yaml),
semantic SHA-256 `7b54a7f61a174368ebfd2b57d9ddd7033ff6010338866d81541586f4d891b820`.
The terminal tag preserves the exact operation and terminal evidence. At the stage-3 archival boundary the active
slot was clean; runtime, Restic and full workload acceptance remain outstanding.

Accepted dual-stack identity is recorded alongside the unchanged stage-3 baseline
in `manifests/accepted-live-state.yaml`. The stage-4 tag retains
`terminal-identity-definition.json` and `terminal-identity-evidence.json`.
The definition references the DNS owner terminal archive and its additional
restart authorizations. No runtime, Restic or Caddy acceptance is implied.

## Image qualification failure

`nautobot-image-qualification-v1`: failed at OCI cgroup process placement; worker
stopped, partial isolated artifacts retained. Terminal tag:
`nautobot-image-qualification-v1-failed`. The tag preserves the exact consumed
operation and `manifests/image-qualification-failure.json`; its peeled commit is
the terminal definition commit. Bundle SHA-256:
`21c15632af42c3e7d1aeb689889a0538a58e58a6b00b2a2f5024ca243f7c06a4`.
Accepted stage-3/stage-4 identities remain unchanged. The reusable build helper in
this archival commit includes the separately tested retry correction; the failed
execution used the frozen bundle identified above, not that corrected helper.

## Successful bounded image qualification

`nautobot-image-qualification-v2`: passed bounded ARM64 build, static package/CLI
checks, OCI integrity verification and delayed storage observation. Terminal tag:
`nautobot-image-qualification-v2-qualified`. The tag preserves the exact executed
operation and `manifests/image-qualification-result.json`; its peeled commit is
the terminal definition commit. Bundle SHA-256:
`09b71931b20200846384fbc3e1217187adcc600fd481674a63d8f928f2a03224`.
The verified image remains an isolated artifact; application runtime, production
store load, credentials, Restic and pilot workload acceptance remain outstanding.

## Credential provisioning and injection

`nautobot-credentials-v1`: Doppler creation and protected host injection verified;
controller temporary payloads cleaned. Terminal tag:
`nautobot-credentials-v1-provisioned`. Its peeled commit preserves the exact
consumed definition and `manifests/credential-result.json`. Bundle SHA-256:
`4097b449a3722e6e7b65f0da9a28a6e066796e13dc2a4b8571a8e226aec10273`.
Bootstrap password remains only in Doppler; no administrator or runtime was
started. Host baseline and image qualification identities remain unchanged;
application configuration/authentication and runtime acceptance remain open.

Credential archival reconciliation: published tag
`nautobot-credentials-v1-provisioned` peels to
`451b82d38906b7b5ca6770010fe924a0a9ce3ca1`. The consumed files retain their original
formatting; the archive commit skipped only Markdown/YAML formatting hooks for
one bare URL and one sequence-indentation finding. Other hooks passed. Current
files correct those findings and return the operation slot to clean. Durable
credential provenance is in `manifests/provisioned-credentials.json`.

## Runtime image-store readiness

`nautobot-image-load-v1`: all three immutable ARM64 images loaded and verified in
nautobot's default rootless store. Terminal tag: `nautobot-image-load-v1-ready`.
Its peeled commit preserves the consumed definition and sanitized
`manifests/image-load-result.json`. Approved bundle:
`f2228436dc8cf2e6f0b9b0714928f94363f7aa0f7a450af9319778f0e3552cde`.
All four bounded steps passed at least 75 seconds of delayed observation; host,
credential metadata and network configuration continuity passed. No application
containers, administrator, database initialization or Restic stage ran. The earlier
preflight failure is retained in `nautobot-mixed-workload-v1-failed:Nautobot/manifests/image-load-preflight-result.json`.

Image-store archival reconciliation: published tag `nautobot-image-load-v1-ready`
peels to `0dd657bc6f7c1a5c742bc8e07e64e3ab6d50d27b`. Durable store provenance is
`manifests/runtime-image-store.json`. The active slot is clean; configuration and
authentication qualification remains a separate, inactive preparation.

## Disposable authentication trial

`nautobot-configuration-auth-v1`: failed at the application-probe step; cause not
retained. All three disposable containers and the private network were removed.
Configuration continuity and 77.733 seconds of delayed observation passed.
Terminal tag: `nautobot-configuration-auth-v1-failed`; its peeled commit preserves
the consumed definition, executable inputs and `nautobot-mixed-workload-v1-failed:Nautobot/manifests/authentication-trial-result.json`.
Bundle: `fda654ad9614e022ecbe9c5f27e7930a9cae21c8ec33fefd44f3680ac5028f04`.
Authentication and production runtime remain unaccepted; baseline and image-store
identities are unchanged.

Failure archive reconciliation: `nautobot-configuration-auth-v1-failed` peels to
`18d5bf8442bbc410272917544d69ae4ac6172ffd`. All frozen source inputs match the tag.
The single active slot now holds the separately approved diagnostic retry v2;
accepted host and runtime identities remain unchanged.

## Diagnostic authentication retry

`nautobot-configuration-auth-v2`: running PostgreSQL tmpfs-set validation failed
before application authentication. All trial containers and the private network
were removed; continuity and 77.778 seconds of delayed observation passed.
Terminal tag: `nautobot-configuration-auth-v2-failed`; its peeled commit retains
the exact consumed inputs and `nautobot-mixed-workload-v1-failed:Nautobot/manifests/authentication-trial-retry-result.json`.
Bundle: `ab01aacd5616c0c13a98766d0feb16b9dbc5c34a92e639c9a9bed41dd5abb426`.
Host baseline and image-store identities remain unchanged; authentication remains
unaccepted.

Diagnostic retry archival reconciliation: `nautobot-configuration-auth-v2-failed`
peels to `2ac53754aabb3a0d15b44656ef3b9a366ac11c2a`. All consumed source inputs match the
published tag. Only YAML indentation lint was skipped to preserve executed bytes;
behavioral, schema and secret checks passed. The successor definition uses canonical
formatting and the corrected socket tmpfs path. No authentication acceptance is
claimed.

## Canonical-path authentication trial

`nautobot-configuration-auth-v3`: all running-container checks passed; Django
shell exited 1 without a valid probe result. All disposable objects were removed,
continuity passed and 77.743 seconds of delayed observation were quiet. Terminal
tag: `nautobot-configuration-auth-v3-failed`; its peeled commit retains the exact
consumed inputs and `nautobot-mixed-workload-v1-failed:Nautobot/manifests/authentication-trial-canonical-result.json`. Bundle:
`98f25b29939fa8a2282374429986f1150ff7039fc8a9f8f46f9b3a87298e22e0`.
Authentication remains unaccepted; baseline and image-store identities unchanged.

Canonical trial archival reconciliation: `nautobot-configuration-auth-v3-failed`
peels to `951fb7edefbc2ef65f48b051124386d324d68601`. All consumed source inputs match
the published tag; all archive hooks passed. The successor is definition-only,
with bounded disposable startup-directory mounts and sanitized startup diagnostics.

## Startup-directory authentication trial

`nautobot-configuration-auth-v4`: container checks passed; the probe rejected its
settings phase without retaining the specific assertion. Cleanup and continuity
passed with 77.769 seconds of quiet delayed observation. Terminal tag:
`nautobot-configuration-auth-v4-failed`; its peeled commit preserves all consumed
source inputs and `nautobot-mixed-workload-v1-failed:Nautobot/manifests/authentication-trial-startup-result.json`. Bundle:
`55c31c6b7531bbc66d9aa5a8961c3ff9238124433218f37aa45075e9186329cd`.
Authentication remains unaccepted; accepted host/image-store identities unchanged.

Startup trial archival reconciliation: `nautobot-configuration-auth-v4-failed`
peels to `3b8e9a73ac5c2386f2eea1970a2adc0aaf290186`. Every consumed source input matches
the published tag; all commit hooks passed. The successor corrects database-port
assumptions and preserves categorical assertion diagnostics. Live authentication
remains unaccepted.

## Settings-qualified authentication trial

`nautobot-configuration-auth-v5`: settings/plugin checks passed; PostgreSQL rejected
with `postgres_unexpected_failure`. The failed attempt and underlying cause remain
unproven; Redis checks were not reached. All disposable objects were removed,
continuity passed and 77.774 seconds of delayed observation were quiet. Terminal
tag: `nautobot-configuration-auth-v5-failed`; its peeled commit retains all consumed
source inputs and `nautobot-mixed-workload-v1-failed:Nautobot/manifests/authentication-trial-settings-result.json`. Bundle:
`a3abb94558e035ae7c6cd1cd56a053e5e8e3c0a05239a8f8378651293acbd808`.
Authentication remains unaccepted; accepted host/image-store identities unchanged.

Settings trial archival reconciliation: `nautobot-configuration-auth-v5-failed`
peels to `6e4f6ca6eb943d584986e5ee7b3aa878c3568c48`. All consumed source inputs match
the published tag; all archive hooks passed. The diagnostic successor is prepared
for separate execution approval. Authentication remains unaccepted.

## PostgreSQL diagnostic authentication trial

`nautobot-configuration-auth-v6`: settings/plugin and positive PostgreSQL checks
passed; the wrong-password attempt raised OperationalError without SQLSTATE.
The negative criterion failed and Redis checks were not reached. All disposable
objects were removed; continuity and 77.804 seconds of delayed observation passed.
Terminal tag: `nautobot-configuration-auth-v6-failed`; its peeled commit retains
all consumed source inputs and `manifests/authentication-trial-postgresql-result.json`.
Bundle: `b2b00f10eea4a7accb65bcd905f5e429467a668303967ab2a3a3aa512ba98cd1`.
No full authentication or production-runtime acceptance is claimed.

PostgreSQL trial archival reconciliation: `nautobot-configuration-auth-v6-failed`
peels to `f55d3a2a77b3a163a23dbe1f7e95786c7c7441e1`. All consumed source inputs match
the published tag; all archive hooks passed. The revised readiness successor uses
native checks and positive connections. Negative security testing remains unresolved.

## Successful disposable readiness qualification

`nautobot-configuration-auth-v7`: all five checks passed: settings/plugin, native
configuration, positive PostgreSQL identity/port, Redis cache and Redis broker.
All disposable objects were removed; continuity and 77.795 seconds of delayed
observation passed. Terminal tag: `nautobot-configuration-auth-v7-ready`; its peeled
commit retains all consumed source inputs and `manifests/configuration-readiness-result.json`.
Bundle: `53bd35086e31f99a414e09a24373eb0a74fd3e3ec52b8fe7126a755c6576b54f`.
Negative security tests remain unresolved; production runtime is not accepted.

Readiness archival reconciliation: `nautobot-configuration-auth-v7-ready` peels to
`cd15ca72e440654012e34593e049b20e9e125d43`. All consumed source inputs match the
published tag; all hooks passed. Durable readiness identity is recorded in
`manifests/configuration-readiness.json`. The active slot is clean; Restic pre-data
and production runtime acceptance remain outstanding.

## Fresh Restic absence preflight

Passed; repository config absent and credential cleanup verified. Terminal tag
`nautobot-restic-absence-20260921-passed`, commit `2d96737d863cea67cc7222e439e0a293db2f0131`.
Approved bundle: `928e084f6a0bdbcd4a713b8bc74e97de08f4048293a52b4b2b25a04dceb0ad79`.
No initialization attempted. Consumed inputs and sanitized result are archived.

## Restic initialization

Accepted repository format 2 and identity, no locks/cache and credential cleanup.
Terminal tag: `nautobot-restic-initialization-v1-accepted`; archive commit:
`08a7e622aa2e15650d8ba1beb0695b10e06cb134`. Bundle:
`faf95642acbcc2c3c370a4e63c91419cda0988489ecaa568cf852cfe4adbb4c4`.
Repository ID: `536d6d1dc29c7c6ea79eed972efb43cc37445fe0be73d0bf8518e2771394f8a9`.
No backup or restore performed. Exact 24 consumed inputs verified in the archive.

## Canary upload and full integrity

Accepted one matching snapshot, full read-data check, unchanged source, 75-second
quiet storage review and credential cleanup. Terminal tag
`nautobot-canary-backup-v1-accepted`, archive commit `7521e023a19c874fd276f36ccbba71840fbf9a3a`.
Bundle: `e8170dbb0f4ebe60c5ace3dccc1b51767bfda453878a57b5806347548117ee98`.
Snapshot: `7a86d7a5d0748ec72d5a99be099be0922958b290662324a4c416b6825a5f5cf3`. Isolated restore remains separate.
All 32 consumed input hashes verified against the terminal archive.

## Accepted isolated canary restore

`nautobot-predata-canary-restore-v1`: accepted exact snapshot/subtree restore,
independent tree comparison, unchanged source, delayed storage review and
credential cleanup. Terminal tag: `nautobot-canary-restore-v1-accepted`, archive
commit `01bb9660fb4f30dcd275fe6301e0a06a92dc6f75` (published and read back).
Bundle: `0260d585cdcd54e90f96e6a6a0b0de6c4f884c1eef25fcd662aa0fdcc402d606`.
The tag preserves the exact consumed definition and
`nautobot-mixed-workload-v1-failed:Nautobot/manifests/canary-restore-result.json`; its archival-pending field describes the
pre-archive review. Source, snapshot and restored tree remain retained. The
pre-data canary gate is satisfied; application recovery and runtime remain
unaccepted. The active operation slot was cleared after remote tag verification.

## Initialization blocked before installation

`nautobot-runtime-initialization-v1` stopped before units, containers, volumes or
migrations were created. Read-only comparison established an inaccessible
inherited working directory; original Ansible task details were not retained.
Terminal tag: `nautobot-runtime-initialization-v1-blocked`; archive commit
`c5040e37dc5b79e16c004f5f8e78904db1318a78` (published and read back).
Bundle: `3f8e0dfcc957d9e5001b6e843c703ada9fd660ef316613dac4d644d293ee3afb`.
All 47 consumed input identities were verified. The exact definition and
`manifests/runtime-initialization-result.json` remain in the tag; its pending
archival field is historical. Accepted live state did not advance. The successor
corrects command working directories and retains sanitized Ansible task events;
its execution requires a new exact-bundle approval.

## Retained partial initialization

`nautobot-runtime-initialization-v2` failed on the native `post_upgrade` timeout.
Independent failure stops succeeded; volumes and installed artifacts remain.
Terminal tag `nautobot-runtime-initialization-v2-failed` points to
`6f11f0c34f4ae10046e875cc4f21e94cffd6e2c4` (published and verified).
All 48 consumed input identities match that archive. Its sanitized result's
pending-archival field is historical. Runtime acceptance did not advance.
Recovery inspection is separate and cannot rerun migration or replace volumes.

## Accepted retained-database inspection

`nautobot-retained-database-inspection-v1`: verified cold copies of both stopped
volumes; read-only ledger inspection; PostgreSQL stopped, Redis stayed stopped,
no containers remained; guard disarmed and 75-second storage review quiet.
Terminal tag `nautobot-database-inspection-v1-accepted`, archive commit
`16835ade6b92376d12b9834286fa57f0a81cbb17` (published and read back).
All 53 consumed input identities were verified, including six bound rendered
artifacts. Bundle `4976dfe6bb7bd005a8e425468a9149eda3f52848a0e32868ac9c35a88588defd`.
The tag preserves the exact operation and `nautobot-mixed-workload-v1-failed:Nautobot/manifests/database-inspection-result.json`;
its pending-archival field is historical. Ledger: 423 applied migrations; static
comparison found 16 core and 10 DNS Models files unrecorded. Initialization and
runtime acceptance did not advance. Originals and protected host copies remain;
no restoration or migration retry occurred. The consumed slot is now clean.

## Accepted runtime initialization

`nautobot-runtime-continuation-v1`: initialization accepted. Published annotated
tag `nautobot-runtime-initialization-v1-accepted` resolves to
`6a31396b0a54868911c294abc586f0beac06f09b`; remote identity verified on
September 22, 2026. Definition commit:
`983cf0b3a09b876dcb3194c045263afd26ef26e3`. Approved bundle:
`ba3bc760d334955a3d56eb743038471a88df43cdea8c011e8b253745c0910677`.
All 57 consumed input identities were verified before archival.

The tag preserves the consumed definition and
`manifests/runtime-initialization-result.json`: five native steps passed, the
native plan covered 58 migrations, and the final check found no pending
migrations. The parser recognized 56 individual completion events; two individual
timings remain unobserved. Data services and migration were stopped, cold copies
remained verified, and the 75-second storage review was quiet. The archived
result's pending Git archival field is historical; publication is now verified.
The operation slot was cleared only after remote verification. Administrator
bootstrap, application startup and full workload acceptance remain outstanding;
accepted stage-3/stage-4 identities are unchanged.

## Failed administrator bootstrap

`nautobot-administrator-bootstrap-v1` failed before administrator creation.
Published annotated tag `nautobot-administrator-bootstrap-v1-failed` resolves to
`d8336e5b65b112d9e1e1d8ec55b2cdec226fb592`, remotely verified September 22, 2026.
It retains the consumed definition and sanitized `administrator-bootstrap-result.json`.
Native configuration and migration checks passed; the account check failed.
Pinned-source reproduction identified the `shell -c` configuration-path collision;
the exact live traceback was not retained. Creation was not attempted. Cleanup,
stopped-state verification and the 75-second storage review passed. Accepted live
state is unchanged. The archived pending-publication field is historical.
The successor uses `--command`, parser regressions and recognized callback task
names; its execution requires separate exact-bundle approval.

## Accepted administrator bootstrap

`nautobot-administrator-bootstrap-v2` is accepted. Published annotated tag
`nautobot-administrator-bootstrap-v2-accepted` resolves to
`17dbc01d45e591ebcbc019865f1ac010df7238bc`; remote identity verified on
September 22, 2026. Definition commit `45e10f33eb9deefc2a2f29d68f12d5d7dcc60e08`;
approved bundle `370f9ea861b96e0923dc3d886ca16560f2b609beefbcefa1930da3b6e1461f5f`.
All 70 frozen inputs were verified. The tag preserves the consumed definition
and `manifests/administrator-bootstrap-result.json`; its pending-archival field
is historical. All five native checks passed, including account absence, native
creation and exact administrator flags/identity with positive authentication.
Transient credentials and the disposable container were removed; data services
stopped; identities/cold copies verified; guard disarmed without activation;
75-second storage review quiet. The administrator is now present: do not rerun
bootstrap. The active slot is clean. Application startup and browser acceptance
remain unperformed; stage-3/stage-4 accepted identities are unchanged.

## Accepted startup database preservation

`nautobot-startup-database-preservation-v1` passed on September 22, 2026.
Bundle `eabbf6cdb678acb38e38019b280ccdc0e310bc1fc54f3c0be2af7333739de074`;
PostgreSQL 3218 entries and Redis 6 entries matched source-before, source-after
and copy content/metadata. Final stopped-state and installed-identity checks
passed. `nautobot-mixed-workload-v1-failed:Nautobot/manifests/startup-preservation-result.json` records sanitized evidence;
`terminal/startup-preservation/` retains the exact consumed bundle. Published annotated tag
`nautobot-startup-preservation-v1-accepted` resolves to
`42b6b18ae476ce3467c9f51f04f515d1b7337fde`; remote identity verified. The tagged pending-publication
field is historical; the exact bundle remains in the tag. No restore or
application startup was performed.

## Failed application startup

`nautobot-application-startup-v1` failed native configuration validation before
migration or application services started. Annotated published tag
`nautobot-application-startup-v1-failed` resolves to
`a39d1391b6b07373a1006f1489a245a8a99862b0`; remote tag object
`4784564b875791c632fae1af7fa78e0bb6946eb5` verified September 22, 2026.
All 47 consumed input hashes are preserved in `terminal/application-startup/`
in that tag, alongside the original definition and approved diagnostic bundle.
The diagnostic identified read-only `/prom_cache` as the configuration failure.
Final cleanup was independently verified: all service PIDs zero, no containers,
both stop timers inactive; migration failed marker retained. The initial armed
guard fields are historical. Accepted application state is unchanged.
The successor binds a bounded per-container metrics tmpfs and the reviewed
processless failed migration state; it requires separate execution approval.

## Second application startup failure

`nautobot-application-startup-v2` exhausted HTTP readiness after successful
native migration. Terminal tag: `nautobot-application-startup-v2-failed`; its
peeled commit identifies this archive. All 48 consumed inputs are preserved
under `terminal/application-startup/objects/`. Bundle:
`93c7f56eb7fc7c57d4ad88b206624e7b96c7a2f516e8e170ed05c6948621a3b3`.
All service processes and containers were stopped; data and recovery copies
were retained. Exit 137 followed cleanup, not a proven initial crash. Exact
HTTP errors were not retained. Accepted application state is unchanged.
Published archive commit `a9b65628bc41bc8f2665be830ec25e963a21b77f`; annotated
tag object `dc90a2cf1b714c74e1ea6d6787ca673744406d46` verified remotely.
Consumed inputs were removed from the current branch only after verification.
The corrected successor remains subject to separate execution approval.

## Third application startup failure

`nautobot-application-startup-v3` passed native migration and web preparation,
but uWSGI failed without master mode. Container logs used k8s-file while readiness
looked in the journal. Worker and scheduler were not started. Final cleanup
verified no service processes or containers; data and recovery copies remain.
All 48 consumed inputs and sanitized results are preserved in the archive
for published tag `nautobot-application-startup-v3-failed`.
The peeled annotated tag identifies the archive commit. Accepted state is unchanged.

Archive commit `332c3dc6ec4aafcd69c36bc181c00f8515d86830` and annotated tag
object `00114c42ba064614221eb852b8f5cd875880aa02` were verified remotely.
Consumed files were removed only after exact archive comparison.

## Fourth application startup failure

`nautobot-application-startup-v4` passed all six readiness gates and native/HTTP
acceptance, then failed its administrator session probe. Remaining acceptance
groups were not run. Independent cleanup verified all services inactive with
zero exit status, no processes/containers, inactive timer and no storage/OOM
events. Data remains. Tag `nautobot-application-startup-v4-failed` preserves all
48 consumed inputs and sanitized results; publication verified. Its peeled commit
identifies the archive. Accepted application state is unchanged. Read-only
diagnosis supports a too-short identity-check deadline; discarded exceptions
prevent proving the exact historical failure branch.

Published archive commit `7932af040294eee4b332a951c63df15ede45de2f` and tag
object `4c7deb721d6f6d5113fa91db8fedb5e7ca44928f` were verified remotely before
removing consumed operation files from the current branch.

## Fifth application startup failure

`nautobot-application-startup-v5` passed all startup gates and native, HTTP,
session, dual-stack network and Job acceptance. Resource acceptance returned
`command_or_output_boundary`; storage acceptance was not run. Independent cleanup
verified inactive successful services, no processes or containers, inactive guard
and no matching kernel storage/OOM events. Data and recovery copies remain.
Tag `nautobot-application-startup-v5-failed` preserves all 48 consumed inputs and
sanitized results; publication verified. Its peeled commit identifies the archive.
Accepted application state is unchanged. Read-only diagnosis confirmed worker
heartbeat-file production was disabled while the probe required its file.

Published archive commit `8eb98fd88593280310bbf3cf049d4707f3f5136b` and annotated
tag object `a5ee7f9129cda22ee72054c31f75f09e93ccdb03` were verified remotely;
consumed files were removed only after exact comparison with the published tag.

## Accepted application startup

`nautobot-application-startup-v6` passed all seven acceptance groups, including
worker heartbeat/resource checks and 76.424 seconds of delayed storage review.
Five services remain running; migration completed, zero restarts, guard disarmed.
Tag `nautobot-application-startup-v6-accepted` preserves the exact consumed
definition, 48 hash-verified inputs and sanitized result. Its peeled commit identifies
the archive. Commit `6e3069f5466c75d6d8aaab4a4b82181fa8447413` and tag object
`b818924f0d9b900d60d56b5004fdc2c19b378a7c` were verified remotely; both CI workflows passed.
Accepted startup identity is reconciled in `manifests/accepted-live-state.yaml`.
Consumed files were removed only after byte-for-byte archive comparison; the
operation slot is clean. The archived publication-pending fields are historical.
Full workload, persistence, Caddy and application recovery remain separate gates.

## Passed temporary workload capture qualification

`nautobot-workload-capture-qualification-v1` passed all six application captures
and PostgreSQL dump listing. Seven between-capture health samples were quiet;
independent readback verified raw-capture removal and unchanged services/boot.
Tag `nautobot-workload-capture-qualification-v1-passed` preserves the exact
consumed nonsecret bundle and sanitized result; its peeled commit identifies
the archive. Published commit `bcf6ae4062bee8f483c4b3ee03dec0c5aa4955b6`
and tag object `c71a5790511bef3dddf9668f02e49c0cd4f022cb` were verified remotely
before byte-matched consumed inputs were removed. Accepted application identity is unchanged;
workload, backup upload, restore and persistence remain separate gates.

## Failed workload qualification

`nautobot-workload-qualification-v1` completed 15 successful Jobs and an application
backup/full check, but failed actual backup/audit overlap. Planned phase coverage
was incomplete. Final readback confirmed unchanged services/boot and cleanup;
fixture, disabled registrations and snapshot remain retained. Application startup
acceptance is unchanged; workload, restore and persistence are not accepted.
Tag `nautobot-workload-qualification-v1-failed` preserves the exact consumed inputs
and sanitized result. Published commit
`5298c9c0000d150d48644a703f271d1ccef79aef` and annotated tag object
`5081e80845df0a18421d670e554757482e4e8c51` were verified remotely. All consumed
archive files were removed from the current branch only after byte comparison
with the published tag. The archived publication-pending fields are historical.

## Accepted synthetic repeat-fixture workload

`nautobot-workload-qualification-v2` passed 15 Jobs, all five phases, actual
application-backup overlap/integrity and resource/storage checks. Acceptance is
limited to the synthetic repeat-fixture workload. Node exit was successful;
controller interruption cause remains unproven. Independent scoped recovery
completed module cleanup with unchanged services. Historical controller cleanup
is unproven; current credential absence is verified. Full stage 5, representativeness,
persistence and application restore remain open. Tag
`nautobot-workload-qualification-v2-accepted` preserves exact consumed inputs,
recovery procedure and sanitized decision; its peeled commit identifies the archive.
Published archive commit `f7fed3ceab25dab6d15dac36eb083f779b047b0f` and tag object
`9210966d11130ea92221aea2c964366add647e6e` were verified remotely.
All 46 consumed archive files were removed only after byte comparison with the
published tag. Accepted synthetic identity is reconciled; the operation is clean.
Archive CI passed: Repository validation `36150423192` and Push on main `36150421944`.
Archived publication-pending fields are historical.

## Documentation consolidation reference

The pre-consolidation roadmap, stage manuals and historical decision narratives
are preserved at [commit 368f93a](https://github.com/Racerx323/homelab-server-configs/tree/368f93a3286f15d0803ae783164fa78414d4b78f/Nautobot/docs).
Use that immutable snapshot to interpret historical prose; it is not a current
operation definition. Terminal execution identities remain the annotated tags
indexed above. Consolidation did not modify those tags or accepted evidence.
The authentication negative-test requirement introduced by `0317261` was later
superseded by native positive readiness; its historical failures remain archived.

## Accepted bounded PAM logout

`nautobot-logout-persistence-v1`: bounded PAM-session logout accepted from retained
evidence; original Ansible exit 2 remains recorded for the redundant final stop
of an unloaded test unit. All 54 samples passed, both owned units were inactive
with PID zero, and dual-stack proxy checks passed. Reboot, interactive SSH logout
and full application restore remain unproven. Terminal tag `nautobot-logout-persistence-v1-accepted`
was verified published: commit `4f6a6204f90fa28854dabccaa553c3547b1b4ea4`, tag object
`849ff189f094a82bcb669ca42878a4f8c60e3deb`. Both frozen bundles (including the earlier
pre-Ansible failure) and the sanitized decision were byte-verified against the
published tag before removal from main. Archived publication-pending fields are
historical. Accepted identity is reconciled and the operation slot is clean.

## Accepted boot-readiness artifact installation

`nautobot-boot-readiness-v1` accepted two-file installation and user daemon-reload
with unchanged services, boot, sessions and HTTP health. The new gate was not run;
reboot persistence remains unproven. Tag `nautobot-boot-readiness-v1-accepted` published and verified:
commit `abbd4c60c4fc854c04fa82b768f285e895991832`, tag object `d1aa697832e9b71d91e5cc711374287affd7a9a6`.
Consumed files were byte-verified against that tag before removal. Original remote
backups remain retained. The two hashes in the current application artifact map
are superseded by this deployment; original startup identities remain in the
startup archive. `boot_readiness` records the before/after hashes and provenance.
The active slot is clean; archived publication-pending fields are historical.

## Failed recovery preservation

`nautobot-recovery-preservation-v1` failed before drain execution: the CLI consumed
`-c` as a configuration path. No logical capture or backup began. Writer recovery,
HTTP health, delayed storage checks and credential cleanup passed. Accepted state
is unchanged. Published tag `nautobot-recovery-preservation-v1-failed` preserves
commit `ae0098298d6f94047fc0d76a8226990c2eb24b6c`, tag object
`158f91a589bb8432a2e1b5b9fbe437e473a25eb9`. All consumed bundle files were
byte-verified against the published tag before removal from main. Remote protected
staging remains retained; the operation slot is clean pending successor preparation.

## Accepted recovery preservation

`nautobot-recovery-preservation-v2` accepted quiesced application backup, full
integrity, exact logical continuity and writer recovery. Node/controller credentials
were removed; boot and data-service invocations remained unchanged. Snapshot and
logical evidence hashes are recorded in accepted state. Restore, current-data
recheck and reboot persistence remain unproven. Published tag
`nautobot-recovery-preservation-v2-accepted`: commit
`2c161602ff40662e71377db6944d4bd4ccbc59b2`, tag object
`f5ec66896b5b9bd42846d3692ef91a9ebf260ae1`. Consumed files were byte-verified
against the tag before removal from main. Archived publication-pending fields are
historical; protected host staging remains retained and the operation slot is clean.

## Accepted bounded reboot persistence

`nautobot-reboot-persistence-v1` accepted one reboot, automatic boot-readiness execution,
logical data continuity, writer recovery and final access/resource/storage checks.
The original controller exit 2 is retained: final collection incorrectly required
two preboot-only tmpfs files; all nine controller receipts were preserved and seven
surviving node receipts matched independently. No repeat reboot or correction
deployment occurred. Published tag `nautobot-reboot-persistence-v1-accepted`:
commit `b3bd5070fa8d0c77be7fe2bc57042eb2e959f33c`, tag object
`f7ae81b25e3c39a0d14ee23563ac35982b39d679`. Consumed public files were byte-verified
against the tag before removal; private logical input remains outside Git with its
hash in the archive. `reboot_persistence` records acceptance and provenance; earlier
stage-local unproven fields remain historical. The operation slot is clean.
Full application restore and full stage-5 acceptance remain open.

## Failed isolated application restore

`nautobot-application-restore-v1` failed during guard arming before target credential
delivery or snapshot retrieval. Rootless Podman inherited an inaccessible working
directory. Controller/Ansible exit 2 is retained. Independent cleanup verified
absent restore resources and credentials, inactive monitor/guard, unchanged
production service identities and HTTP 200 from the service account directory.
Accepted live state is unchanged. The exact consumed bundle and sanitized result
are preserved by published tag `nautobot-application-restore-v1-failed`, commit
`f222493a7cfd54f4ed30010de1b3466a31aede2b`, tag object
`e68dc9db9159b758164a6d5351518a2a67b24580`. The private logical reference
is represented only by its hash. Consumed public files were byte-verified against
the published tag before removal. Protected nonsecret host staging remains retained.
The archival commit also contains the tested correction; frozen terminal files
preserve the actual failed implementation. The active slot is cleared for retry
preparation; accepted live state is unchanged.

## Accepted bounded isolated application restore

`nautobot-application-restore-v2` passed historical snapshot retrieval, isolated
ARM64 database import, complete logical equality, native checks and directory-only
media verification. Controller and Ansible exited zero; nine receipts matched
independent readback. Resource/credential cleanup and production continuity passed.
Published tag: `nautobot-application-restore-v2-accepted`, commit
`9fcc94c5b3ab3453d2dc751bb0ec4742a8fbb332`, tag object
`0dcb5d98f95764d58de55ccf025d943d2e20f3f7`. Consumed public files were byte-verified against the
published tag before removal. The private logical reference remains hash-bound
outside Git. `application_restore` records bounded acceptance and provenance;
the active operation is clean. Archived publication-pending fields are historical. Protected payload
and staging remain retained. Populated media, restored uWSGI/browser serving,
current-data disaster recovery and full stage-5 acceptance remain unqualified.

## Recurring prerequisite installation

`nautobot-recurring-prerequisites-v1`: accepted nine pinned packages and two
service-owned mode 0700 directories. Annotated tag `nautobot-recurring-prerequisites-v1-accepted`
was pushed before the consumed definition was removed from main.
Archive commit: `aa2ec1bbbb4869a5e0633a5441ed9c74a75612d8`; tag object: `a40e1f25bd6588ab3dc13b647565ffe135047558`.
Bundle SHA-256: `4f7e0a4abbade83ade68f305bd0ca51c450fd803e0877402f0a56ed534c313d3`.

The tag preserves `manifests/terminal-prerequisite-definition.json` (exact executed
definition), `terminal-prerequisite-bundle.json` (exact input hash manifest), and
`recurring-prerequisite-review.json` (sanitized qualification and acceptance).
Current identity is in `manifests/accepted-live-state.yaml:recurring_prerequisites`;
private execution-review SHA-256:
`0ca739e73db522164fefe18b461442dfb74df202442abc966eac107a4dd97abc`.
Independent readback verified native service commands, capacity and unchanged
application artifacts, services, mapped media, boot, timers and APT policy.
No rollback was needed; native package-changing rollback remains unqualified.
Credentials, capture/resume and recurring schedules remain later stages.

## Recurring credential provisioning

`nautobot-recurring-credentials-v1`: accepted three canonical references, one
config-scoped read-only service token and protected delivery to UID 999/GID 985.
Native resolution, independent provider/file metadata readback, temporary-value
cleanup and application/host continuity passed. No rollback was needed.

Published annotated tag: `nautobot-recurring-credentials-v1-accepted`; archive commit
`063c70d090e9a9ae2e6ee1276c82123a0913ff2c`; tag object `016c22b7afaafe603819a1081115924acf4b1532`.
Bundle SHA-256: `b53918415b8aa946862ea15ae81a42867ddbf6b2f3824cc523d44dbed96ed6e1`.
The tag preserves `terminal-credential-definition.json`, `terminal-credential-bundle.json`,
`terminal-credential-playbook.json` and `recurring-credential-review.json` beneath
`manifests/`. The executed playbook is retained separately because the reusable
source received an equivalent assertion-filter policy correction after execution.
Consumed records were byte-verified against the published tag before removal.
Current accepted identity and expiry/rotation ownership remain in
`manifests/accepted-live-state.yaml:recurring_credentials`. Raw receipts and token
metadata remain private. The operation slot is clean; capture/resume,
notifications and recurring schedules remain separate later stages.

## Capture/resume launch failure

`nautobot-recurring-capture-resume-v1`: failed before capture on November 3, 2026.
Ansible async temporary-file permissions prevented the primary start. All five
application service invocations remained unchanged; no writer pause or payload.
Protected qualification state and four inactive runtime links remained.

Published annotated tag: `nautobot-recurring-capture-resume-v1-failed`; archive commit
`88301114c3c344e4530864becef8cdbad9a3ffc5`; tag object `97dedbcc441c0b7062e338e6e13be5c608b1e3f2`.
The tag preserves the exact executed bundle and sanitized outcome in
`manifests/terminal-capture-archive.tar`, with its per-file hash manifest.
Archive SHA-256: `22f008cbde8e826a5d0700dbd63cb49a76d3d5af442d36ecc857c0d06b3cc47c`.
Executed bundle SHA-256: `307ef354afe5874d9ff1a9e1626fbe857e8818c4d8b6036209ff13a5ab48f773`.
No capture/recovery acceptance was recorded. The separately approved successor
binds preservation of this residue before a new capture-only trial.

## Capture/resume dump-validation failure

`nautobot-recurring-capture-resume-retry-v1`: failed on November 3, 2026 after
writing six local sections. The dump adapter consumed validator stdin; immediate
post-resume health failed and recovery latched manual intervention. Independent
readback subsequently found healthy services, unchanged database/Redis invocations,
matching payload hashes and a valid dump. This did not establish capture acceptance.

Published annotated tag: `nautobot-recurring-capture-resume-retry-v1-failed`; archive commit
`a4c5826bcf97322873b5b777d66eb4798b07e439`; tag object `325bada1df4b7155eac0f3ce6da03612a34d9b93`.
The tag preserves the exact executed bundle and sanitized outcome in
`manifests/terminal-capture-archive.tar`, with its per-file hash manifest.
Archive SHA-256: `45721421114e466702d9aaa66b0e94c7c62d8d2a991c48fc866550058d381250`.
Executed bundle SHA-256: `bdf8247fd17a372151f54a6cde1451eb0c0c57ee0633da468f9e4771f64bc399`.
The corrected successor separately authorizes preservation of the terminal tree
and latch, retention of the existing payload, and one attended capture-only trial.

## Capture/resume readiness failure

`nautobot-recurring-capture-resume-readiness-v1`: recovered failure on November 3,
2026. Validated local capture passed; the normal 120-second readiness wait was
shorter than observed startup. Independent recovery proved healthy writers;
capture/resume acceptance was not recorded. Payload and terminal state remain retained.

Published annotated tag: `nautobot-recurring-capture-resume-readiness-v1-failed`; archive commit
`12c2b44e901766da7a418859c2aa938534c32d4b`; tag object `4b7455e16a2088be0feb8a8a8079edc7b841560f`.
The tag preserves the exact executed bundle and unchanged sanitized outcome in
`manifests/terminal-capture-archive.tar`, with its per-file hash manifest.
Archive SHA-256: `d93cf33742600b3321c59e1cd12ff211092da2ac72230f0c32c41bc328003151`.
Executed bundle SHA-256: `e007c8d42f73484770ebb3b4e49589152ea9da29d420d4403dd78fac5624baf5`.

## Capture-only qualification accepted

`nautobot-recurring-capture-resume-budget-v1`: accepted normal capture/resume on
November 3, 2026 with directory-only media. Six payload hashes and native dump
parsing passed; all task return codes were zero. Capture took 13.1 seconds, health
159.3 seconds and preparation through verified resume 281.0 seconds. Independent
readback verified healthy writers, unchanged data services/boot, removed transient
credentials/runtime links and unchanged older payloads and retained trees.

Published annotated tag: `nautobot-recurring-capture-resume-budget-v1-accepted`; archive commit
`42b90e219959a6854ec2c18efa98c720fb4f57f8`; tag object `1e0fdf5b2597482cd99180fdf7d333313897d223`.
The tag preserves the exact executed bundle and sanitized accepted outcome in
`manifests/terminal-capture-archive.tar`, with its per-file hash manifest.
Archive SHA-256: `7edc521e3d8f42fa18ffc648eaa2d5146f39de07995151cd2b27db50ebf7d0fc`.
Executed bundle SHA-256: `51ea37acf9bc9cc1fa3abe3f3abd4fb0b982eadca347031f53425439f84ea9af`.
Accepted state: `manifests/accepted-live-state.yaml`, `recurring_capture_resume`.
Successful payload and protected qualification state remain retained. Upload,
production fault injection, populated media, notifications, disposal and schedules
remain separate approvals.

## Recurring upload and integrity accepted

`nautobot-recurring-upload-integrity-v1`: accepted on November 3, 2026. The
accepted capture was uploaded without pausing writers. One snapshot was created;
full `restic check --read-data` passed within 15.0 seconds. Independent readback
verified six unchanged payload hashes, healthy unchanged services, credential
cleanup, inactive transient unit and unchanged older retained state/timers.

Published annotated tag: `nautobot-recurring-upload-integrity-v1-accepted`; archive commit
`2ef1770a455d7bb15afc95c4a25856265e9ee54d`; tag object `ecd34b21d628aa879733cfc7d1f78f03cddf05bd`.
Remote refs, archive bytes and every archived member hash were verified.
The exact approved bundle and acceptance helpers are preserved in
`manifests/terminal-upload-archive.tar`; the adjacent manifest binds every member
and sanitized outcome. Archive SHA-256:
`b760f9ca4bf362a8cee20b8177a71688f9773b4edce477d70015bd6b829ce71b`.
Executed bundle SHA-256:
`6b80008892b0d327c319fe93ba8d97dd6aa6f02e6641484d65715c0f3895e7a3`.
Snapshot: `4aa30449f76dd29b319422dd6e9e525f0bb7036a8979ab3de87931a5ed6b2c24`.
Accepted state: `manifests/accepted-live-state.yaml`, `recurring_upload_integrity`.
Payloads and node evidence remain retained. Notifications, disposal, retention
and schedule enablement are separate stages.

## Recurring notification delivery accepted

`nautobot-recurring-notification-v1`: accepted on November 3, 2026. Both simulated
messages received HTTP 200 on their first attempts; Aaron confirmed failure and
recovery on email, Discord and Pushover within ten minutes. All 57 checks passed,
including unchanged services/retained state/timers and an inactive transient unit.
Duplicate counts were not separately quantified; no exactly-once claim is made.

Accepted state: `manifests/accepted-live-state.yaml`, `recurring_notifications`.
Published annotated tag: `nautobot-recurring-notification-v1-accepted`; archive commit
`dc811fd3c4c5772a1583a3f28caaeed00c0144f1`; tag object `8136784d026dc311ad2f96342b58852f8037e1ea`.
The tag preserves the exact approved definition, acceptance helpers and sanitized
outcome in `manifests/terminal-notification-archive.tar`, with its per-file manifest.
Remote tag identity, archive bytes and all 27 member hashes were verified.
Archive SHA-256: `06f29b1080ca20a452cc7aefc4eb941075241d406266d468bd29b651df60e6c2`.
Executed bundle SHA-256: `b8f23ba87807b194080d0836a44858fef87084d4b49c7ea55d0ba05e26490aed`.
Schedule enablement, disposal, retention and remaining recovery gates stay separate.

## Recurring successful-payload disposal and retention analysis

`nautobot-recurring-disposal-v1`: accepted six-file local disposal and read-only
remote retention analysis; 59 independent checks passed. One eligible snapshot
kept, four historical snapshots excluded, zero remote removals. Accepted identity:
`manifests/accepted-live-state.yaml#recurring_disposal`; bundle
`cd1e1d5f9efded646d71da1dd53448a4ff64c9851cf6625bc06724f6fc2c677e`.
Terminal tag: `nautobot-recurring-disposal-v1-accepted`; archive commit
`b558f4c9980b2bab0aa2e091b706808a6182180a`. The pushed archive and all 31 member
hashes were independently verified before clearing the consumed operation.
Remote deletion/prune and schedules remain unauthorized.

## Recurring independent recovery and timer qualification failure

`nautobot-recurring-recovery-timer-v1`: failed before writer pause because the
service-account journal cursor was unreadable. Runtime inputs and an empty case
directory remain; all 61 preservation checks passed. Accepted live state is
unchanged. Bundle:
`bb2e3c00d26e1bb1610c50ab1a680b835b6124ccdd471765ec198e0b38128043`.
Published annotated tag: `nautobot-recurring-recovery-timer-v1-failed`; archive commit
`4949ce46844886156b0f484167c190ecf8522d13`. The remote tag, archive bytes and all
39 member hashes were independently verified before clearing the consumed
operation. Never replay the consumed claim.

## Recurring independent recovery and timer qualification acceptance

`nautobot-recurring-recovery-timer-v2`: accepted two independent recovery faults
and bounded marker-timer/calendar qualification; all 85 checks passed. Recovery
was 158.5/159.0 seconds within 240 seconds; retained tree and older staging unchanged.
Accepted identity: `manifests/accepted-live-state.yaml#recurring_recovery_timer`.
Bundle: `fbd8efebb45df6a95edebfa65f342cf451add9feef90767fedd8b6d292b35c85`.
Published annotated tag: `nautobot-recurring-recovery-timer-v2-accepted`; archive commit
`2dd59631cd3c94333fbf3f238daa3b55a93a0920`. The independently fetched archive bytes and all
39 member hashes were verified before clearing the consumed operation.
Production schedules remain disabled. Never replay the consumed claim.

## Recurring nightly protection schedule acceptance

`nautobot-recurring-schedule-v1`: accepted five November 5–9 calendar cycles,
including writer recovery, full integrity, independent snapshot identity, credential
cleanup, successful payload disposal and preserved older state. Aaron confirmed
missed/recovery delivery on email, Discord and Pushover without duplicates.
Accepted identity: `manifests/accepted-live-state.yaml#recurring_schedule`.
Bundle: `90607f422af8d4a3c94076bc8a5fe24dab1a2c394ffb36de01b48a50a4c99f56`.
Published annotated tag: `nautobot-recurring-schedule-v1-accepted`; archive commit
`1e96c0a55bc8146c263c7a7c628b92ea6f9d9bba`. Independent remote fetch verified the archive bytes
and all 51 members before clearing the consumed operation. The schedule remains
unchanged. Monthly restore, populated media, remote deletion/prune and seven-day
pilot acceptance remain outside this result. Never replay the consumed claim.

## Recurring logical-reference capture acceptance

`nautobot-recurring-logical-capture-v1`: accepted the November 9 ARM64 capture-only
trial; all 155 independent checks passed. Capture took 23.4 seconds and preparation
through verified resume took 293.3 seconds within 450 seconds. The 245-table logical
reference, native dump, writer recovery and preservation checks passed.
Accepted identity: `manifests/accepted-live-state.yaml#recurring_logical_capture`.
Bundle: `12554de27f6d9780c9af7c68b71ebc743dd27be96a8cdfa638997e2a7fa78980`.
Published annotated tag: `nautobot-recurring-logical-capture-v1-accepted`; archive commit
`a73e50aeb7d4548ca6c46a5d0f74606942ebc2ab`. Independent remote fetch verified archive bytes and all
38 members before clearing the consumed operation. The nightly schedule is unchanged;
the trial payload and reference remain retained. Durable promotion, a new accepted
snapshot/reference pair, monthly restore and disposal remain separate. Never replay
the consumed claim.

## Durable logical-reference promotion acceptance

`nautobot-recurring-logical-promotion-v1`: the approved five-file update and its
November 10 native scheduled cycle are accepted. All 27 independent cycle checks
passed: capture 23.0 seconds, verified resume 292.4 seconds, whole cycle 327.5 seconds;
the exact snapshot/reference covers 245 tables and 481 migrations. All 18 older
retained trees and prior remote snapshots remain preserved.
Accepted identity: `manifests/accepted-live-state.yaml#recurring_logical_promotion`.
Bundle: `a094e815bc69195881094431bc4fce92ff91e24ddf9f45d7225e084883e0d87d`.
Published annotated tag: `nautobot-recurring-logical-promotion-v1-accepted`; archive commit
`20a8c936763ec250ed2cd5eea31a9be61c418cff`. Independent remote fetch verified the exact archive
and all 32 members before clearing the consumed operation. Monthly restore and
retained-payload disposition remain separate. Never replay the consumed claim.

## Monthly recurring-snapshot restore

`nautobot-application-restore-v3`: accepted November 24, 2026; directory-only media.
Published tag: `nautobot-application-restore-v3-accepted`, archive commit
`d0722eabcea32fb7a6f38da664ff84414e65a477`, tag object
`89fe6d9be399b9faf21f6251e8c5fa82c4f45823`. Independent remote fetch verified all 39
publication files and 33 bundle members before clearing the consumed operation.
The tag retains the exact definition and sanitized result; raw baseline, logical
reference and source readback remain hash-bound outside Git.
Accepted identity: `monthly_restore` in `manifests/accepted-live-state.yaml`.

## December 29 synthetic inventory retirement

The [approved cleanup](docs/ROADMAP.md#retained-synthetic-workload) removed
the original pilot inventory. Independent readback verified the seven
servers and complete membership. Keep the consumed receipt for audit.
