# smartmontools operation history

## Candidate smartd single-check admission: failed

On October 6, 2026, the approved bundle
`ea90fc04b9b950d2a5a5db20752da12e54dd9b08dfa53a062832143e84de922e`
ran once and failed before device registration. The candidate rejected combined
debug/PID options and exited 1; controller exit 2 records failed admission.
The 75-second observation and independent production continuity checks passed.
No candidate disk check, production change or automatic retry occurred.

The terminal definition and sanitized result manifest are preserved by annotated
tag `smartmontools-smartd-admission-v1-failed`, published and verified at commit
`fba311539820f0eaca03f45f7c8881fc08c756ee`; the remote annotated tag object matches
`502944d850be72e3e8d16ad5356db47dd3a1341f`. The consumed operation is removed
from the current tree after that verification. Raw baseline,
binary and evidence remain private with their original hashes; the sanitized
archive is not a runnable substitute for that complete private bundle.

The reusable runner omits the incompatible `-p` option. Nineteen focused tests
and affected hooks passed. This correction is local qualification only; native
admission, repeated-check qualification and daemon replacement remain unaccepted.

The retry preparation refreshed the read-only baseline without identity/counter
drift. A native unprivileged check of the corrected option combination used an
anonymous-memory binary/database and a deliberately unreadable configuration
path. It reached configuration loading and exited 6 (`ENOTDIR`), rather than
rejecting arguments. No configuration registration or device access occurred.
The initial local assertion expected missing-file exit 5; retained output showed
the correct unreadable-file exit 6, so no repeated probe was needed. The empty
database also emitted its expected missing-DEFAULT warning. This check qualifies
option compatibility only. The retry needs its own hash-bound approval.

## Corrected single-check admission: accepted and archived

The separately authorized corrected bundle
`6c6846d56e66af89f2d2affe2d4125fee70b15bc9fb39a3caa5d2fcff13d3b45`
ran once on October 6, 2026. Candidate and controller exits were zero. Manual
review accepted registration and one monitoring check, including two successful
self-test-log reads and zero interpreted self-test errors in private state.
The 75-second observation and independent production continuity checks passed;
eight retrieved evidence files matched their remote hashes.

The consumed bundle and original evidence remain private and unchanged, with
the acceptance decision recorded separately in `EXECUTION_REVIEW.json` under
`smartmontools-smartd-retry-20261006`. This is admission only:
intermittent-warning resolution, repeated-check
qualification and production replacement remain unaccepted.

The exact non-sensitive consumed definition and sanitized acceptance manifest
are published at commit `3a236a8f00a9689bdd27f2c242d3ff4d531cca99`, annotated tag
`smartmontools-smartd-admission-v2-accepted`. The remote tag object was verified as
`7961f214fafc974cd9cef2ecd424bf8461c26f89`, with the expected peeled commit.
Consumed operation files are removed from the current tree after verification.
The full raw baseline, binary and reports remain private, identified by their
original hashes in the terminal manifest.

The next observation is defined for 48 hours at 30-minute intervals. Its local
supervision and inactive repository configuration are prepared. Detached launch,
read-only status and identity-bound cancellation are locally qualified. Native
option/runtime checks and a fresh authorized baseline passed. Journald uses
volatile storage, so the observation preserves verified incremental journal
evidence privately. The execution bundle requires separate hash approval. See
the repeated-check preparation in
`docs/CI_COMPARISON.md` for evidence, acceptance bounds and remaining work.

The separately approved repeated-check bundle started October 6, 2026, at
1:34:30 p.m. CDT. Its manifest is
`089f66b50fef200afe9ce104f5682a4f6af0b647aa0b4e399a7d6f3b95b47867`.
The controller exited zero; a new SSH connection confirmed supervisor survival
and one completed monitoring check. Private launch/readiness receipts are retained
under `smartmontools-smartd-observation-preparation-20261006`.

## Repeated-check observation: bounded qualification accepted and archived

The observation completed October 8, 2026, at 1:35:45 p.m. CDT. Independent
October 9 review verified the frozen inputs and launch/terminal identities,
matched 27 retrieved regular files against remote hashes, counted 96 monitoring
checks and confirmed shutdown/settling evidence. All 11,391 journal checkpoint
links, batch counts and hashes matched the still-retained source journal.
Independent production boot/service/configuration/counter endpoints match the
launch baseline. See [the terminal review](docs/SMARTD_OBSERVATION_REVIEW.md) for
evidence hashes and limits.

The separate manual decision accepts bounded single-host qualification. Neither
candidate nor production self-test-log warnings recurred; this is non-reproduction,
not demonstrated elimination. Raw counter/service snapshots for every audit and
absolute transaction completion timestamps were not retained. Production polling
remained active. The original runner's `accepted=false` result and consumed
execution claim remain unchanged. The separately approved terminal archive is published in
annotated tag `smartmontools-smartd-observation-v1-accepted`, at commit
`af93245e1509c2e5a725c96336d2825933baa21b`. The remote annotated tag object
`05fc866eae01cff2888e1bd19b23abb9c2ead3a5` and its peeled commit were
verified before consumed operation files were removed from main. The exact
non-sensitive frozen definition and sanitized result manifest remain in the tag;
the baseline, candidate binary, execution claim and raw evidence remain private.
The sanitized archive cannot be used to replay launch.

After explicit approval of the exact payload and destination, the sanitized
results were posted once to smartmontools issue #648 on October 9, 2026, at
12:13:27 p.m. CDT, as [comment 6085677444](https://github.com/smartmontools/smartmontools/issues/648#issuecomment-6085677444).
Independent API readback matched the complete approved body, SHA-256
`0c52a0c7c4619c55c0fc44e841d836c2de295dd8a4eef1e7fdfa375a86ded3c9`.
The issue remains closed. Private publication receipts are retained alongside
the observation review. No production change or remote evidence cleanup occurred.

## December 10, 2026 — Pi-hole package installation

The December 10 audit identified two NVMe hosts missing the foundation
package. The approved deployment installed Debian Bookworm ARM64
`smartmontools 7.3-1+b1` on standby `pihole00` first, then primary
`pihole0`. Both APT simulations selected one new package with zero upgrades
or removals. The Debian package SHA-256 matched the hosts' package indexes.
Deployment bundle SHA-256:
`e6e59ad124d99555b0532eeed2d6e8945664ae5eae080aaa4fe02a7611264dde`.

Both hosts passed the installed-package check, `smartctl --version`, and
`dpkg --audit`. The installer masked `smartmontools.service` before package
configuration. Independent SSH readback confirmed the version, inactive masked
daemon and removal of the staged archive on each host. Both returned the
expected DNS answers and retained their boot identities. Pi-hole FTL, Unbound,
Caddy and Keepalived remained active at the checks. The primary held all four
virtual addresses before and after installation.

All four production NVMe hosts met the package requirement at closeout. The
earlier same-day audit covered `svmf` and `j2-svpi4mf`. Drive health and
scheduled monitoring were outside this installation. The two host inventory
records own the mask setting. The consumed operation and private receipts are
retained pending archival.

## December 10, 2026 — Pi-hole monitoring and alerts

Standby `pihole00` and primary `pihole0` now run enabled smartd services.
Each daemon registered its one native NVMe drive. The Pi-hole-specific mailer
selects the existing `apprise` msmtp account and sends warnings to
`notify@mailrise.xyz` through fleet Mailrise. DNS, HA ownership and boot
continuity passed on both hosts. The deployment added no drive self-test schedule.

The first bundle stopped during a non-sending route check before any change.
The corrected preflight passed independently on both hosts before execution.
Approved deployment SHA-256:
`ca98c4d387bf4100465763ec34b8a5f6a0efef4b52713ad48625524821bae18a`.
Each host submitted one labeled test through its configured mailer.
Aaron confirmed both host-specific messages in AppriseAPP at 12:05 p.m. Central
and receipt through all notification channels.
