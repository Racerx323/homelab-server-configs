# Host foundation tasks

Webmin foundation acceptance requires [dual-stack management support](../Webmin/docs/WEBMIN_ARCHITECTURE.md#dual-stack-foundation-requirement),
including explicit IPv6 package prerequisites and native IPv4/IPv6 access checks.
Apply the [fleet startup safeguards](../Webmin/docs/WEBMIN_ARCHITECTURE.md#fleet-startup-safeguards) to every Webmin installation.
Use the approved profile: direct LAN access does not require localhost listeners.
See [the NTP commissioning procedure](docs/NTP-COMMISSIONING.md#webmin-ipv6-package-prerequisite)
for package resolution and the pre-start import check.

These native Ansible tasks provide the host-owned phase of a reviewed application
operation. They are not a standalone fleet installer. Inventory selects the host;
the caller provides exact package payloads, observed baseline identities and its
qualified operation. No inventory flag triggers execution.

Uptime Kuma's [change record](../../homelab-monitoring-observability/changes/2026-11-09-uptime-kuma/WORK.md)
owns its current candidate and approval. The application coordinator imports this
phase; no second transaction runner or parallel project ledger is introduced.

Select optional host services through `foundation.host_components`. Package payloads and installed controls must match the selected host inventory.

## NVMe storage package

Every host with an NVMe drive requires the Debian `smartmontools` package.
This applies to root and data drives, including NVMe drives behind USB bridges.
Record the hardware selection in the fleet host record as `storage.has_nvme`.
Foundation reads that record during package preparation and acceptance. Bind
the record to the operation inputs. If the operation uses a host alias, set
`foundation.inventory_key` to the fleet host key. The default environment is
`prod`; select another with `fleet_inventory_environment`.

Preparation includes `smartmontools` in the reviewed APT roots and preserves an
explicit architecture or version pin. Acceptance checks installed package status
with `dpkg-query` and requires the smartmontools service to be enabled and
active. Commission an explicit selector for every NVMe drive and verify smartd
registered those drives. Route health warnings through fleet Mailrise to
Apprise API. Verify the effective sender account, relay and recipient, and
confirm delivery for each host using the [alert procedure](../smartmontools/docs/ALERT_DELIVERY.md).
The consumer owns device-specific monitoring settings and any self-test schedule.
The X872 host has a [bridge-specific package and monitoring profile](../smartmontools/docs/JMICRON_NVME_PROFILE.md).

## Ownership and selected profiles

- [Needrestart](../Needrestart/README.md) owns the producer and daily 05:30 cron
  policy. Its `rpi-v8-list-only` profile preserves the Raspberry Pi vendor file,
  selects only v8 images and prevents automatic service restarts. Batch mode
  explicitly checks kernels even when the vendor kernelhints setting is zero.
- [Webmin](../Webmin/README.md) owns its pinned installation asset, configuration
  helper and selected access profile. `ssh-loopback` binds localhost; the
  [guarded HTTPS](../Webmin/docs/OPERATIONS.md#fleet-certificate-replacement) `j2-svntp-lan-https` profile binds only its fixed IPv4/IPv6 LAN
  addresses. Require canonical-hostname full-dashboard acceptance and independent
  fixed-family DNS/HTTPS transport checks.
- [Fleet msmtp](../msmtp/docs/FLEET_AUDIT_STANDARDIZATION_PROMPT.md)
  owns mail accounts/aliases. Its desired default is Mailrise (`apprise` account);
  Mailgun is explicitly selected and secret references remain external.
- [Watchdog](../watchdog/readme.md) owns adoption and recovery qualification.
  For the observed Pi, adopt the unchanged vendor systemd owner and 60/120-second
  policy; do not install another daemon or claim tested hardware-expiry recovery.

## Installation and failure boundaries

`preflight.yaml` checks absent application-owned paths, package baseline and
unchanged vendor inputs before the first prerequisite change. `prepare.yaml`
installs a persistent Webmin start condition before its package can request a
direct start, and a temporary package-start denial. Needrestart is suspended only
during package installation; the durable profile remains list-only afterward.

The scoped `APT_CONFIG` selects a private apt-listchanges profile with no email
address. Existing host configuration and hooks are preserved. Do not rely on
`DEBIAN_FRONTEND=noninteractive` or frontend selection alone to suppress email.

After exact package acceptance, `configure.yaml` applies owned mail/Webmin
configuration and removes the temporary package-start policy. `accept.yaml`
checks native sockets, service limits, non-sending SMTP connectivity, actual
needrestart batch reporting and the original watchdog owner/settings. Repeat
these checks after the approved reboot and after application promotion.

The caller enables the Needrestart owner schedule only after combined acceptance
and private administrator setup. A bounded systemd scope caps each daily scan at
96 MiB, no swap and one CPU. Normal daily notifications are an explicit effect
of schedule enablement; this does not authorize synthetic test messages.

On failure, `contain.yaml` removes the owned schedule and Webmin permit, requests
Webmin stop/disable and verifies no TCP listener. Keep the persistent guard.
Packages and configuration may remain. An interrupted installation may retain
`policy-rc.d`; inspect actual state before separately reviewed recovery. Do not
remove packages, change the vendor watchdog or claim whole-host rollback.

Local AMD64 parsing/runtime results are not ARM64 acceptance or proof of hardware
watchdog expiry. Keep raw package, service and qualification evidence private.

## Continue from installed package residue

For the NTP replacement's Webmin-only correction, use
`ansible/correct-webmin.yaml` with explicit `baseline`, `recovery_root`,
`operation_admitted_boot_id` and `operation_evidence_directory` inputs. It owns
admission, protected backup/readback, publication, startup acceptance and failure
containment. Reviews bind this file and its imports; they must not supply a
second reset/start sequence. Existing consumed bundles remain historical evidence.

`Webmin/ansible/start.yaml` is shared by fresh configuration and continuations.
It reloads the installed unit, records actual state, and resets failure counters
only when needed. An inactive unit with zero restarts needs no reset. A failed
reset stops before the permit; it is not ignored. Full browser acceptance remains
a separate operator/native gate before the Munin owner installer can run.

For callers of `installed-preflight.yaml`, `continuation.webmin_baseline_limits`
records observed systemd `high`, `max` and `swap_max` strings (including `infinity`).
These are the admitted old values, not the desired RAM-selected correction.

`installed-preflight.yaml` verifies the reviewed package pins, stopped and disabled
Webmin, absent permit/package-start policy/schedule, and unchanged mail,
needrestart and persistent guard files. It never installs packages. The caller
also verifies accepted boot/address state and absent application state.

`resume.yaml` applies the selected Webmin profiles under a native five-minute
startup containment timer. Foundation acceptance must pass before cancelling the
timer and proceeding to application installation. Failure cleanup verifies the
stopped/disabled service and absent listeners before cancelling an owned fallback;
if the controller disconnects during this phase, PID1 removes the permit and
stops/disables Webmin. Packages and the corrected collection setting may remain.
Needrestart acceptance uses a 96 MiB/no-swap transient service with a 90-second
native runtime bound. Real hardware watchdog and kernel acceptance remain target
checks; disposable containers cannot establish them.

## Measure scan-time headroom

`scripts/observe-needrestart.py` measures one list-only needrestart scan under
the existing 96 MiB/no-swap/one-CPU budget. The caller supplies a fresh protected
volatile directory and runs the observer under its separate 32 MiB/no-swap cap
and 120-second native lifetime. The scan uses a native oneshot service with a
90-second start timeout and five-second stop timeout. RemainAfterExit retains
systemd's exact MemoryPeak until the observer reads it and stops the unit.
This helper does not invoke the notification producer or enable its schedule.

Samples include host MemAvailable and every visible finite ancestor cgroup's
remaining allowance, excluding the observer's own cap. A sample below the 96 MiB
reserve stops the scan. Record the actual sample gaps; gaps above one second,
missing samples while the scan runs, missing native peak/no-swap evidence or
cleanup failure reject the measurement. The nominal interval is 200 ms; this
does not exclude shorter dips between samples. Observer overhead is included,
never estimated away. Retain the receipt on failure as well as success.
Before launching the scan, the already-running observer requires 192 MiB of host
and finite-parent headroom: the scan's full 96 MiB cap plus the 96 MiB reserve.
This fresh check includes the resident observer and orchestration footprint.

The Uptime Kuma measurement playbook owns its target preconditions, three paired
raw/Ansible memory observations, local evidence, staging and cleanup. Its exact
bundle and approval belong in the existing change record. A measurement with
applications stopped does not accept combined application capacity. Later
combined acceptance must repeat scan-time observation with those services running
under the separately approved continuation. `accept.yaml` now invokes the shared guard and retains receipts at every checkpoint.

## Approved staged guard

`observe-needrestart.py --guard DIRECTORY` requires 224 MiB before starting its
32 MiB observer, then the existing observer requires fresh 192 MiB and samples a
96 MiB reserve during its bounded scan. It rejects overlaps, stale unit names,
missing evidence, late samples, scan memory-limit/OOM events and cleanup failure.
`guarded-scan.yaml` retains receipts even on failure before application containment.

The scheduled `--guard --producer` path creates a private volatile directory,
invokes the real owner notification producer within the 96 MiB scan unit and
passes only its explicit recipient environment. Its five-minute internal timeout
and 30-second kill grace remain; native scan/producer lifetime is bounded to 420
seconds, observer to 440 seconds, and cron to 470 seconds, each with bounded stop.
Failures are nonzero and flow through existing cron capture; insufficient capacity
skips that run without a tight retry. Temporary evidence is removed after terminal
cleanup; failed cleanup retains it. No production qualification is claimed by source.

`--admit-mib` is a read-only fresh admission helper for the 416 MiB restore stage
and 160 MiB ingress stage. It emits exact host/finite-parent readings before the
caller evaluates the result. These stages do not overlap the scan observer.

### Combined workload observation without changing the installed guard

For a reviewed temporary trial, `ansible/guarded-scan.yaml` accepts
`fleet_scan_trial` with `installed_sha256`, `source_sha256`, `profile_file` and
`profile_sha256`. It verifies the installed root-owned guard before and after,
stages the reviewed observer and profile privately in a separate input directory,
and skips guard installation. The installed schedule remains unchanged. Evidence
is fetched before owned directories are removed; failed cleanup retains evidence.

The JSON profile contains `duration_seconds` (150–600), `scan_after_seconds`
(at least 30 and at least 100 seconds before the end), and `services`. Each service
maps to its reviewed absolute `cgroup`, `memory.high`, `memory.max` and
`memory.swap.max` strings. Require finite caps and zero swap. Bind actual installed
service/cgroup identities in the parent; do not infer them from a fixture.

The same 32 MiB observer and existing exclusive scan lock cover baseline, workload,
one list-only scan and the remaining observation interval. Admission remains
224 MiB before the observer and 192 MiB before the scan, rechecked after baseline;
96 MiB host/ancestor reserve remains required throughout. Service restart/cgroup
changes, control drift, new hard-limit/OOM events, swap, missing evidence or sample
gaps above one second fail acceptance. Observer cost stays included.

`trial-ready.json` marks completion of the 30-second baseline. Private
`trial-samples.jsonl` retains monotonic and wall timestamps, host/ancestor headroom,
service controls/events/pressure and observer memory. The resource summary is not
application acceptance: the parent must prove actual browser/path activity and
scan overlap from separately retained receipts, stop owned load on failure, and
coordinate backend and paired Caddy restoration. The observer never opens a
browser, changes ACLs or submits a scheduled notification. Unit tests qualify
these controls; only the authorized target trial can establish host headroom.

For Webmin's combined trial, the application parent uses the optional reviewed
`workload_token` profile and private trial directory. After baseline, it supplies
`workload-ready.json` only when both selected browser clients are active;
`scan_after_seconds` bounds this wait rather than forcing a scan before readiness.
`workload-cancelled.json` stops progression. The observer publishes failure
before cleanup so the parent can promptly stop owned browser load. These control
receipts do not add a sampler or replace the unchanged 224/192/96 MiB gates.
See [the Webmin parent contract](../Webmin/docs/CADDY_ONBOARDING.md#execute-through-existing-owners)
for clock brackets, browser acceptance and independent owner recovery outcomes.

## Boot memory-controller prerequisite

[Memory-controller correction](docs/MEMORY-CONTROLLER.md) defines host-owned
preparation, recovery and native acceptance for application resource limits.
It grants no deployment authority; the requesting application retains its ledger.

J1-SVMF's [approved memory-controller correction completed November 27, 2026](../../.local-evidence/homelab-server-configs/current/svmf-memory-boot-20261127-v1/outcome.md).
Native resource admission passed after one reboot; this is a host-specific
accepted result, not automatic fleet enablement or application capacity acceptance.
The NTP Phase 3A/3B ledger retains the next trial and recovery-backup ownership.

### Webmin RAM policy

Webmin memory limits apply only to hosts with at most 1 GiB RAM. Hosts above
1 GiB use no Webmin memory or swap cap, selected from current host facts rather
than hostname. Follow the [Webmin owner policy](../Webmin/docs/WEBMIN_ARCHITECTURE.md#ram-based-memory-policy).
Independent needrestart scan limits and host-reserve requirements are unchanged.

New execution bundles must pass the [assembly provenance check](scripts/verify-assembly.py)
under the [assembly/review contract](docs/NTP-COMMISSIONING.md#assembly-provenance-and-review-contract).
Bind repository code and inputs; do not add operation-only executable logic.

## Base OS maintenance and retained controls

Foundation owns OS/package maintenance; applications supply their service,
continuity and acceptance requirements. Reuse current native package operations
and owner tasks, not a consumed application's maintenance wrapper. A review binds
one outcome with preparation, permitted mutation, conditional reboot, observation
and recovery; it does not add another execution framework.

Before changes, verify current signed source/package selection, native command
capabilities and package-manager state. Use the same declared selection and archive
cache in resolution, preflight and installation. Preserve canonical APT cache
filenames and explicit noninteractive stdin where needed. Capture both streams and
terminal/uncertain status from launch; reconcile uncertain package work before any
retry or policy restoration. Simulation alone does not prove native installation.

Bind effective package-start, needrestart, notification, APT timer/mask and firmware
controls, including ownership and original state. Protect the current boot files
and restore inputs before mutation. For the NTP Pis, leave the packaged EEPROM service enabled and account for pending firmware when scheduling a reboot.
Inherited controls and backups need an explicit owner and retirement condition.

One approved maintenance outcome may include a conditional reboot and acceptance;
there is no automatic second approval solely because initramfs generation finished.
Afterward verify native package audit, effective boot/kernel, co-resident service
health and application-specific continuity. Restore only owned temporary controls
whose original state is known. Use the approved failure/hold/recovery branch;
never blindly replay an uncertain invocation or turn deadline expiry into an
unapproved whole-host rollback.

The NTP application's [maintenance boundary](../../homelab-ntp/ntpsec/docs/BASE-OS-MAINTENANCE.md)
adds serving-peer/antenna continuity and time-service acceptance. Its historical
package counts, inherited records and consumed reviews are not fleet prerequisites.
The [NTP commissioning procedure](docs/NTP-COMMISSIONING.md) remains the executable
owner handoff for fresh foundation installation; this section does not create a
new package installer or claim a newly tested native maintenance transaction.

## Netdata

Complete the [node integration review](../../homelab-monitoring-observability/netdata/docs/OPERATIONS.md#node-integration-review)
before package selection for new, existing and replacement nodes.
Return per-instance results after installation.

Use [the common phase](ansible/netdata.yaml) for both an existing host addition
and a new host after base commissioning. Keep the NTP play's exact component
contract. The selected single-host caller supplies gathered facts, fleet_server_root,
foundation.inventory_key, netdata in foundation.host_components and a reviewed
netdata_version. Run netdata_phase prepare, include netdata_roots.stdout_lines
in signed package resolution, then run accept after controlled installation.
The phase neither installs nor starts a service. Complete the
[Netdata procedure](../../homelab-monitoring-observability/netdata/docs/OPERATIONS.md)
before declaring a selected host commissioned. Recheck the package, updater
and start controls on changes to upstream packaging.

## Bookworm scan accounting

For the Pi-hole profile, add `--cgroup-peaks` to the existing guard
command for diagnostics and scheduled producer runs. Other profiles
retain their systemd property checks. The flag cannot be combined with
a trial or headroom-only check. A manager that removes the transient
cgroup at exit cannot supply the required counters afterward.

The [observer](scripts/observe-needrestart.py) checks its effective cap
before launching. A Python parent inside the original scan unit checks
the unit path, memory and swap limits, CPU quota, kernel peaks and memory
events before invoking the fixed command. It records peaks and events
again when the command returns, before leaving the group. This includes
the parent process overhead through command completion and excludes
subsequent receipt teardown. The outer observation requires the same
systemd invocation while running and at exit. Missing counters, mismatched
receipts, swap, limit or OOM events, failed commands and cleanup errors
reject the run. Keep all guard reserves, deadlines and locking unchanged.

Require cgroup v2 memory accounting, readable memory.peak and
memory.swap.peak and verified enforcement in the transient groups.
Check the actual kernel after [boot correction](docs/MEMORY-CONTROLLER.md).
For an authorized diagnostic use a new root-owned empty 0700 directory
and the installed observer with `--guard --cgroup-peaks DIRECTORY`.
Check guard.json, observation.json, scan-peaks.json and kernel reporting.
Do not add the producer flag or enable cron to test the diagnostic.
If validation fails preserve private receipts and leave the prior
schedule intact. A missing counter requires investigation, never a
sampled substitute or automatic switch to weaker controls.
