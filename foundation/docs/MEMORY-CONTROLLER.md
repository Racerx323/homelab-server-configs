# Raspberry Pi memory-controller boot correction

Host foundation owns boot changes. The requesting application's change record
owns approval and acceptance; this procedure is not an automatic fleet policy.
The NTP Phase 3A/3B plan and AB-W-010 own the current J1-SVMF request.

## Admission and exact candidate

Use an approved single-host operation with established SSH host key and hostname.
Capture its current boot ID at admission; do not require an old inspection boot
ID. Require continuity until the explicitly planned reboot. Verify compiled
MEMCG support, effective boot parameters, actual boot mount and the original
command-line and firmware configuration hashes before writing anything.

When the running command line disables memory, the matching kernel supports
MEMCG, and the firmware command-line file contains no conflicting override,
append only `cgroup_enable=memory` to that file's existing single line. Preserve
all original arguments and line ending. Do not add `cgroup_memory=1`, change root
identity, edit device trees or remove vendor firmware arguments. Review the exact
byte diff and refuse unexpected drift, duplicates or conflicting memory tokens.
The [existing maintainer reference](https://github.com/raspberrypi/linux/issues/6980#issuecomment-3149752155)
and [previous owner procedure](../../Nautobot/docs/OPERATIONS.md#raspberry-pi-memory-controller-correction)
explain this override. The Nautobot renderer/playbooks have different host and
storage guards and must not be invoked for J1-SVMF.

## One bounded maintenance operation

Before sealing executable inputs, bind the following commands and decisions to
the exact target, candidate, backup and recovery scope. Preparation alone is not
permission to execute this procedure.

1. Confirm operator console access and ability to restore the boot partition
   independently. Retain the original bytes off-host before mutation. Confirm a
   maintenance window for all co-resident applications; restarting a shared master
   affects monitoring and notification. Preserve J2 time service unchanged.
2. In the authorized operation's admission, collect current hostname, boot ID,
   kernel, boot mounts/configuration and package identities. Check pending reboot
   and installed boot-kernel selection: a different next kernel is a material
   change requiring assessment before reboot, not a silent acceptance.
3. Record running/failed system services and the applicable root/user container
   services, their existing owners and startup configuration. Compare against
   inventory and accepted application records. Include Apache/Munin, cron,
   Apprise/Mailrise and any additional discovered co-resident service. Do not
   assume that the three services inspected previously are a complete inventory.
   Record trusted IPv4/IPv6 Munin HTML/PNG checks and existing listener baseline.
4. Verify original command-line and firmware-config digests. Preserve a root-only
   backup on the Linux filesystem and verified off-host copy. Record original file
   owner, mode, path and boot partition identity. Stage the reviewed candidate in
   the same boot directory, flush it, atomically replace the file and sync the
   filesystem. Respect FAT mount-synthesized permissions; do not invent Unix ACL
   or ownership guarantees on FAT. Read back exact bytes and digest. No changes
   to firmware config, installed packages, units, DNS or existing listeners.
5. If verification fails before reboot, restore only after establishing the live
   file is the owned candidate and backup is the approved original. Read back the
   original hash. Stop on uncertain ownership/drift; never blindly overwrite.
6. Reboot once. Bound reconnect to five minutes and service checks to ten minutes
   after reconnection. These are proposed maintenance deadlines, not claims about
   NTP convergence or the former J2 watchdog contract. Retain disconnect and
   reconnect times, host-key identity, new boot ID and complete command results.
7. Require the expected new boot, unchanged root-device identity and reviewed
   kernel. Read the effective command line and kernel journal; an earlier injected
   disable token may remain textually present, so acceptance depends on effective
   controller availability, not merely absence of that token. Require memory in
   root and system.slice controllers and readable memory interfaces.
8. In two short transient unprivileged units, validate the shared NTP
   `resource_admission.py` with the build and render contracts: 1 GiB MemoryMax,
   50% CPUQuota, MemoryAccounting/CPUAccounting enabled, TasksMax 128 and 64.
   Each unit runs only the admission check, with a 30-second timeout and retained
   journal/result. No compilation, collection, rendering, stress/OOM test or
   publication. Bind the exact helper, command/interpreter, user, temporary paths
   and unit names in the execution bundle. Remove only owned validation objects.
9. Compare admitted service/container/listener state and protected configuration
   with post-boot observations. Repeat trusted dual-stack Munin HTML/PNG checks
   and non-sending notification-service health checks. No synthetic email or
   retries. Operator confirms application access; missing application health
   blocks acceptance rather than being treated as unrelated.

## Recovery and interruption

If SSH does not return, stop automated progression and use the confirmed console
or independent boot-disk recovery to restore the original command line. Preserve
root and partition identity. A second reboot is permitted only if explicitly
included as the rollback reboot in the approved operation. Do not assume another
host's recovery card is usable here.

If controllers or service acceptance fail after reboot, retain diagnostics and
choose reviewed restoration or an explicit operator hold. Restore the exact
original bytes with a verified digest and repeat boot/service checks after the
approved rollback reboot. Rolling back this file cannot undo an unrelated kernel
or package change. If attribution or current state is uncertain, stop and record
manual intervention rather than replaying the operation.

On interruption, reconcile current boot, candidate/original hash, backup and
service state before any further action. No automatic repeat reboot or installer
replay. Retain before/after captures, command statuses, boot transitions and
cleanup results. Keep the verified recovery backup until acceptance and the
owner's retention decision; scratch files and inactive validation units must be
accounted for and removed.

## Acceptance boundary

Controller availability plus successful native admission establishes the
prerequisite for a subsequent ntpviz trial. It does not establish rendering
capacity, refresh/publication, retention, scheduling or browser/DNS acceptance.
Keep all original caps and accepted J2 limitations. Do not replay consumed trials.

## Qualified command inputs

`foundation/scripts/boot-file.py` implements only guarded file publication and
restoration. The operation supplies exact original/candidate hashes, current
phase-admitted boot, hostname and protected backup path. It never reboots or
starts a service. Receipts are exclusive: interrupted or failed stages require
state reconciliation, not replay. The before/after digest and phase are emitted
before mutation; retain stdout, stderr and status even on exceptions.

`foundation/scripts/check-memory-admission.py` calls the NTP-owned shared guard
from the same staged directory. The operation binds both files and exact transient
unit arguments. Local tests cover native user units and real regular files;
DynamicUser isolation and FAT behavior remain target checks. Approval must cover
these bounded native checks and cleanup, not claim they already passed remotely.
