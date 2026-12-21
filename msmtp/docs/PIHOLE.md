# Pi-hole mail enrollment

Use the [fleet mail standard](msmtp-secrets-configuration.md) and the
[W-040 inventory and acceptance record](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-040-pi-hole-enrollment-assessment).
This is an offline candidate. The installed paths and account details
need a fresh comparison before live use.

## Installation decision

Keep the installed Debian msmtp client and the existing sendmail frontend
on each host if verified. No additional package, alternative, daemon,
secret migration or service restart is part of this profile.

| Check | Required evidence before use |
| --- | --- |
| Executable and ownership | Verify installed package, architecture and version, integrity of the package-owned binary, both link chains and owners, alternatives, diversions and actual PATH under each sender. Require sbin sendmail to resolve to /usr/bin/msmtp. Review the standby lib link and preferred absence separately, especially the effective sudo mailer. No bad-password test. |
| Fleet difference | Both sbin links are locally managed. Record each target and metadata. On rebuild use the foundation package-owned frontend where selected. Otherwise explicitly restore and check the host's approved link after installing the client. Never overlay an existing MTA. If ownership must change, review package simulation, conflicts, maintainer scripts, automatic service starts and recovery separately. Verify msmtpd absent or disabled and no incoming listener. |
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
4. Hold j1-svpihole0 until standby delivery, DNS, HA and recovery readiness
   are accepted. Repeat all checks with its own baseline. On failure stop
   progression. Within recovery authority restore only unchanged applied
   paths in reverse order, including the original job name, metadata and
   prior absence. Remove a newly created helper directory only if still
   owned and empty. Stop on concurrent edits. Verify routes, one job,
   peer health and DNS again. Never restart DNS or force a role change
   to test mail.

## W-040 standby transaction

Only j1-svpihole00 may use [standby_mail.py](../scripts/standby_mail.py).
One attended approval covers admission, protected staging, one apply,
verification, ordinary scheduled reporting and conditional recovery in
that window. Obtain it before host contact. Test messages, deliberate
failures, restarts, package operations, changes to access or credentials
and preferred-host writes remain excluded.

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
   Chicago job, 07:51 Webmin action 2, package timers, SMART and sudo.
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
4. **Prepare.** Run the first invocation below with the admitted standby
   boot ID. Save its receipt privately off-host. The root-only JSON in
   /var/lib/pihole-w040 retains the original bytes, candidate digests and
   missing directories. The helper requires absent policy and guard and
   fixed file ownership and modes. Keep the backup on the host. Verify
   its receipt and expected eight changes before applying. No passwords
   or password lookups are needed.
5. **Apply and verify.** Recheck the pair and quiet window. Run apply
   once, then verify. Each replacement is atomic. The group of eight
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
under W-040. A quiet job proves no delivery. Keep W-011 on hold.

### December 20 preparation stop

Before a separately approved successor, compare the old root-only
/var/lib/w040-source tree to the first retained runtime manifest.
Preserve that tree until authorized retirement. Require the original
empty root-only /var/lib/pihole-w040 to have no entries, mount, symlink
or ownership drift. With explicit approval use rmdir only on that
empty directory, then stage the corrected runtime at a new
/var/lib/w040-source-b. Stop on any mismatch. Never reuse the first
source tree or replay an attempted apply.
