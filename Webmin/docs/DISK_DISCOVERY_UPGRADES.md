# Webmin drive monitoring across package upgrades

The 2.670 patches are obsolete. Do not apply them to another release or
restore old Perl files into a newer package. The [package candidate](../configs/installation-assets.json)
does not establish the installed version or prove the upstream fix.

1. Before an approved upgrade, identify the installed package and any local
   changes to fdisk, smart-status and system-status. Preserve version-matched
   rollback files, ownership, modes, hashes and Webmin and smartd settings.
   Stop for unexplained drift or a conflicting observer.
2. Review the candidate's partition handling, disk discovery, RAID membership
   and SMART polling against the [original diagnosis](DISK_DISCOVERY_DIAGNOSIS.md).
   Resolve regressions before rollout. Obtain separate approval for the exact
   upgrade and recovery procedure.
3. After the change verify source and configuration integrity, expected drives,
   temperatures, disk usage and smartd health over at least two scheduled
   cycles. Allow at least 75 seconds to settle and review storage faults and
   counter changes. Requalify each changed kernel, source or transport combination.
4. On failure preserve counters and evidence, keep monitoring enabled and use
   only the approved version-consistent recovery path. Recheck identities and
   health. Never exclude a disk or reset counters to pass.
