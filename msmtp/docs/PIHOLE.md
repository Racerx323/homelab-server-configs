# Pi-hole mail enrollment

Use the [fleet mail standard](msmtp-secrets-configuration.md) and the
[W-040 inventory and acceptance record](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-pi-hole-enrollment-assessment).
Check the [current enrollment ledger](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md) before resuming. Compare installed paths and account details before live use.

## Fleet target

Both nodes converge on the same fleet account, aliases, guarded
`/etc/cron.d/needrestart_check`, reporter, 2712 policy, guard and SMART
hook. Compare those files by content. Check the Webmin and APT report
recipients separately. Preserve unrelated settings and staggered maintenance.
The original filename and link checks below protect migration and recovery.
Do not reproduce the old cron name or local links as host profiles.

Use the [fleet installation procedure](msmtp-secrets-configuration.md)
for package-owned sendmail on both rebuilds. [W-005 acceptance](../../changes/2026-12-20-pihole-foundation/RESULT.md#december-29-mail-frontend-acceptance)
covers both hosts. The original enrollment helper enforces pre-migration
link states. Never replay it on the converged pair.

## Frontend package convergence

The [W-005 helper](../scripts/pihole_frontend.py) handles the original local-link migration only. For an approved transaction,
start on standby. Verify the peer, DNS, VIP and HTTPS before and after
each node. Save existing link metadata and targets. Stop if the simulation
changes another package, an SMTP listener exists, msmtpd is enabled or
overridden, or any policy-rc.d entry already exists, including a symlink.

Install the [temporary guard](../../foundation/templates/deny-msmtpd-starts)
as root-owned executable /usr/sbin/policy-rc.d exclusively for the reviewed
msmtp-mta installation without recommends. On every exit remove only the
unchanged guard that this transaction installed. Confirm package ownership
of both links, resolution to /usr/bin/msmtp, disabled and inactive msmtpd,
no new SMTP listener, intact aliases and a working mail route. Stop before
the peer on any failure. Preserve uncertain package state for review.
Do not replay a report to simulate natural delivery.

## Installation decision

Keep the installed Debian msmtp client and the existing sendmail frontend
on each host if verified. No additional package, alternative, daemon,
secret migration or service restart is part of this profile.

| Check | Required evidence before use |
| --- | --- |
| Executable and ownership | Verify installed package, architecture and version, integrity of the package-owned binary, both link chains and owners, alternatives, diversions and actual PATH under each sender. Require sbin sendmail to resolve to /usr/bin/msmtp. Verify the lib link on both hosts and the effective sudo mailer. No bad-password test. |
| Fleet difference | Both hosts use msmtp-mta for the sbin and lib links. Use the package-owned frontend on rebuild. Preserve local links only during migration. Never overlay an existing MTA. If ownership must change, review package simulation, conflicts, maintainer scripts, automatic service starts and recovery separately. Verify msmtpd absent or disabled and no incoming listener. |
| Credentials | Compare effective directives locally without printing them. Verify the lookup, all ancestor permissions, secret owner/group, allowed readers, ACLs, overrides and service confinement. Keep the existing protected file, reader set and named Mailgun TLS account. Do not invoke either account helper. Even pretend mode can execute passwordeval. Never run an unreviewed lookup or use the real Mailgun credential to test selection. |
| Consumers | Check root and user configuration precedence, environment, forwarding, alias maps, package hook overrides, cron and Webmin PATH. Resolve external callers first. An external address alone still uses the default route. Require explicit Mailgun selection for unrelated email. Check sender overrides as well as recipient arguments. |
| Producer | Verify the existing list-only policy, cgroup and transient-unit support, Python, timeout, flock, guard paths and permissions, cron, single daily job and sufficient headroom for the [fleet guard](../../foundation/scripts/observe-needrestart.py). Do not change restart policy or enable the optional session mail hook. |

## Offline preparation

[profile](../scripts/pihole_profile.py) takes an inventory hostname, a map
of absolute path names to original file bytes, the observed running
kernel release and explicit admission
facts. It returns ordered path changes in memory. An absent value retires
the preferred host's old job. A missing mode preserves existing metadata.
Use a private reviewed baseline. Never commit generated copies.
The helper assumes the reviewed legacy shape, including the same protected
Mailgun lookup as the template. It cannot establish that a file is safe
to replace. Bind original files, absence, ownership, links and metadata
to the reviewed host before any installation. Reconcile differing paths,
extra accounts, dynamic overrides and unexpected schedules with the owner
instead of bypassing a mismatch.

Include all existing Needrestart drop-ins in the baseline. Verify the
[2712 policy](../../Needrestart/README.md#raspberry-pi-5-with-a-2712-kernel)
and [Bookworm guard](../../foundation/README.md#bookworm-scan-accounting)
on each host before enabling the producer. Stage policy before the
guard. Restore the original policy or absence last on recovery.

Use the existing local qualification image from the server repository root.
The test overwrites files inside the disposable root. Keep the network
disabled, mounts read-only and the relay mapped to loopback.

```bash
for node in j1-svpihole00 j1-svpihole0; do
  podman run --pull=never --network=none --rm --cap-drop=all --cap-add=CHOWN \
    --hostname "$node" --add-host mailrise.local.theama.co:127.0.0.1 -e W040_DISPOSABLE=yes \
    -v "$PWD/msmtp:/repo/msmtp:ro" \
    -v "$PWD/Needrestart:/repo/Needrestart:ro" \
    -v "$PWD/foundation/scripts:/repo/foundation/scripts:ro" \
    -v "$PWD/smartmontools/scripts:/repo/smartmontools/scripts:ro" \
    --entrypoint /usr/bin/python3 localhost/kuma-foundation-qualification:20261110 -IB /repo/msmtp/tests/pihole_offline.py || exit 1
done
```

This checks actual msmtp envelopes and the maintained SMART and Needrestart
senders with a substitute scan. It exercises representative Webmin, APT
and cron invocations. It does not exercise those applications, remote
delivery, a running service manager or DNS. Review native host results
before enrollment.

## Serial change and recovery

1. Obtain separate live authority. Verify console access, identity,
   stable boot, both direct resolvers and VIP answers over IPv4 and IPv6,
   FTL, Unbound, Keepalived, proxy health and expected 0/4 versus 4/4
   ownership. Do this before, during and after each host. Stop on drift,
   lost redundancy, conflicting producers, package work or inadequate coverage.
2. Start with j1-svpihole00. Use a quiet window clear of cron, Webmin
   and APT execution. Retain each original and metadata or absence,
   including any new helper directory. Stage outside watched directories.
   Verify no other writers or sends can race the multi-file switch.
   Prepare the guard, reporter, Webmin and APT recipients and both fleet
   mail files together. Publish the schedule last. For j1-svpihole0
   withdraw only the matched old entry immediately before publishing the
   canonical one. Never leave a backup file in cron.d. Use same-filesystem
   atomic replacements and verify each installed identity.
3. Verify one guarded 05:30 job and unchanged Webmin schedule, SMART
   hook, system jobs and frontend links. Verify the effective default and
   named apprise routes without dispatch after ruling out credential
   evaluation. Observe the next real events. Match each producer, SMTP
   result, relay outcome and destination receipt separately. A scan error
   can generate both a direct failure and a cron diagnostic. Preserve
   both signals, reconcile them as one incident and never retry an
   uncertain delivery. Quiet successful scans need no message.
4. After standby delivery and [preferred guard acceptance](../../changes/2026-12-20-pihole-foundation/RESULT.md#w-011-preferred-guard-acceptance),
   use the [preferred profile](#preferred-transaction) for j1-svpihole0. Verify recovery inputs, stable paired
   ownership, sync, services, direct and shared DNS and trusted HTTPS on
   both families. Require separate deployment authority. If any step can
   interrupt service or move VIPs, stop for W-016 continuity review.
   Repeat all checks with the preferred baseline. On failure stop
   progression. Within recovery authority restore only unchanged applied
   paths in reverse order, including the original job name, metadata and
   prior absence. Remove a newly created helper directory only if still
   owned and empty. Stop on concurrent edits. Verify routes, one job,
   peer health and DNS again. Never restart DNS or force a role change
   to test mail.

## Preferred transaction

[W-040 qualification](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-preferred-qualification)
covers the existing preferred installation. Use the same
[transaction](../scripts/standby_mail.py) and gates below. The default
target remains standby. On preferred only, append
`--preferred-after-standby-acceptance` to each prepare, apply, verify
and conditional recover command. This attests to standby acceptance.
It does not approve deployment. Use the original reviewed bundle for
any earlier standby receipt.

| Admission or effect | Standby | Preferred |
| --- | --- | --- |
| Host | j1-svpihole00 | j1-svpihole0 |
| Original cron file under /etc/cron.d | needrestart_check | needrestart only |
| Sendmail before W-005 only | Both links were local | Only the sbin link existed |
| Webmin package job, Chicago time | 07:51 | 03:57 |
| Changed paths | Eight | Nine including removal of the legacy filename |

On preferred, check the root alias used by Munin cron and sudo. Their
local diagnostics will follow the fleet failure route. Preserve the
named Mailgun account for explicit external senders and the named
SMART route. Stop on a new external caller relying on the old default.

The last two preferred changes remove the matched old job and install
the canonical guarded job. During this short gap neither entry is active.
Stay clear of the 05:30 run. If interrupted there, restore the old entry
under the recovery procedure. If both entries appear, stop for review.
Verify exactly one job at completion or after recovery.

## W-040 standby transaction

Apply these steps to one reviewed host at a time. A deployment requires
separate attended authority for that host, including recovery. Read-only
checks and required test sends follow the standing methodology. No
package operation, service restart, credential change or HA transition
is part of mail enrollment.

1. **Admit the pair.** Use pinned SSH and verify hostnames. Record both
   current boot IDs privately and check continuity throughout. Confirm
   console fallback and repeat the [paired checks](#serial-change-and-recovery)
   including TCP and UDP A and AAAA over both families, sync, direct
   Webmin HTTPS, Pi-hole admin and proxy. Require all four VIPs on the
   preferred node. Monitor independently through recovery. Stop on drift.
2. **Admit the senders.** Apply every installation check above. Require
   the reviewed Bookworm ARM64 packages, 2712 kernel and W-008 memory
   controls, vendor kernel.conf and kernelhints settings with no conflicting
   overrides. Require the inspected legacy reporter, account order,
   aliases, external recipients and pager/text APT policy. Compare all
   active listchanges lines including news selection, confirmation,
   headers, reverse order and seen database. Require only the recipient
   to change. A filtered inventory cannot establish file equivalence. Review changes
   locally without disclosing recipient values. Confirm the one 05:30
   Chicago job, host-specific Webmin action 2 schedule, package timers, SMART and sudo.
   Leave at least 30 minutes clear of scheduled writers. Verify no package,
   mail, scan or configuration work in progress. Defer on contention.
3. **Bind the candidate.** Verify the retained review identity, seal,
   source and archive with the foundation verifier before staging.
   Use a disposable index outside evidence for uncommitted sources.
   Transfer only verified runtime sources with relative paths to a new
   root-only directory. Exclude tests, receipts and documentation. Verify
   each against the reviewed manifest before every phase. Require absent
   /var/lib/pihole-w040, enough free space for originals and atomic writes,
   safe parents and no conflicting ACLs or links. Use a clean root
   environment in the staged root. The flag attests to external checks.
   The helper cannot observe DNS ownership, sender activity or other
   writers. Do not pass the flag on assumption.
4. **Prepare.** Run the first invocation below with the admitted target
   boot ID. Save its receipt privately off-host. The root-only JSON in
   /var/lib/pihole-w040 retains the original bytes, candidate digests and
   missing directories. The helper requires absent policy and guard and
   fixed file ownership and modes. Keep the backup on the host. Verify
   its receipt and expected host-specific changes before applying. No passwords
   or password lookups are needed.
5. **Apply and verify.** Recheck the pair and quiet window. Run apply
   once, then verify. Each replacement is atomic. The complete set of
   changes is not atomic. Verify the [ordered profile](../scripts/pihole_profile.py)
   including unchanged SMART, root and fallback aliases, named Mailgun,
   Webmin action and APT hooks. Confirm cron reads one guarded entry
   after its next reload interval. Check services and both dashboards.
   In a new empty root-owned 0700 directory run the diagnostic below once.
   Require guard acceptance, recognized kernel, bounded peak, no swap or
   limit events, and clean transient units. Never run the producer by hand.
6. **Recover conditionally.** On an interrupted switch or failed acceptance
   attributable to this change, stop and reconcile the attempt, pair and
   original boot. If the backup, staged sources and applied prefix still
   match and recovery is safe, invoke recover once. It restores the cron
   entry first if installed and policy absence last. Verify original
   bytes, owners, modes, directories, one old job, previous routes and
   paired health. Inspect any interrupted temporary file separately.
   Stop for review on external edits, uncertain ownership, lost access,
   unsafe recovery or incomplete restoration. Never retry apply or mail.
   A failure of evidence alone holds acceptance without automatic rollback.

Run these individually at the indicated gates. BOOT and RECEIPT refer
to private captured values. DIAGNOSTIC is the empty directory above.

```bash
/usr/bin/python3 -IB msmtp/scripts/standby_mail.py prepare "$BOOT" --pair-and-window-checked
/usr/bin/python3 -IB msmtp/scripts/standby_mail.py apply "$BOOT" "$RECEIPT" --pair-and-window-checked
/usr/bin/python3 -IB msmtp/scripts/standby_mail.py verify "$BOOT" "$RECEIPT" --pair-and-window-checked
/usr/bin/python3 -IB /usr/local/libexec/fleet/observe-needrestart.py --guard --cgroup-peaks "$DIAGNOSTIC"
```

Recovery only, after step 6 admission.

```bash
/usr/bin/python3 -IB msmtp/scripts/standby_mail.py recover "$BOOT" "$RECEIPT" --pair-and-window-checked
```

Retain protected receipts and originals through acceptance and explicit
disposition. At deployment verify journal and delivery retention, then
arrange a waking review after both scheduled jobs, normally 08:15 Chicago.
Use the authorized Discord reader for uniquely matching posts. Record
other destinations separately. Explicitly track unobserved event types
under W-040. A quiet job proves no delivery. When direct delivery proof is required,
use the [installed reporter test](../../Needrestart/README.md) to verify
direct delivery without a scan under the [standing test authorization](../../../personal-codex-skills/templates/engineering-methodology.md#required-test-sends). Correlate submission, relay and destination
separately. It does not test cron failure handling or Webmin. Track cold startup independently under W-016.

### December 20 preparation stop

Before a separately approved successor, compare the old root-only
/var/lib/w040-source tree to the first retained runtime manifest.
Preserve that tree until authorized retirement. Require the original
empty root-only /var/lib/pihole-w040 to have no entries, mount, symlink
or ownership drift. With explicit approval use rmdir only on that
empty directory, then stage the corrected runtime at a new
/var/lib/w040-source-b. Stop on any mismatch. Never reuse the first
source tree or replay an attempted apply.

## Webmin mail transport check

Use **Webmin Configuration → Sending Email → Send Test Email** when
available. Verify the existing mail configuration and intended fleet
report address first. Use a minimal labeled test without saving changed
settings. Match the GUI result with relay and destination evidence.
This exercises Webmin mail transport. It does not establish that the
package updater selected its scheduled recipient or generated a report.
Never run the updater for a test. Track both outcomes under W-040.

## Caddy certificate email candidate

The [HA worker](../../Caddy/docs/APPRISE_DELIVERY.md#candidate-routing)
uses the protected named Mailgun account for certificate failures only.
Confirm the existing host trust store and authenticated STARTTLS account,
effective service identity, hardened unit access and exact external envelope
before activation. Keep the default and aliases unchanged. Never use a
production password for an offline check. The [isolated test](../tests/caddy_certificate_offline.py)
uses a disposable system account configuration and a local TLS receiver.
It cannot establish external delivery.
