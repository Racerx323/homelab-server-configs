# Standalone smartctl comparison history

The October comparison is complete. The published annotated tag
`smartmontools-smartd-observation-v1-accepted` preserves the original
procedure, five experimental scripts, four test modules and operation
records. Inspect them at that revision only. Never replay the consumed trials.

In three alternating pairs the installed 7.5 binary returned one implausible
self-test record. The candidate returned no logged tests on all three reads
using 512 bytes and 18 records. All six commands returned zero. Exit status
alone could not distinguish the results.

## Candidate device-type compatibility follow-up

The bridge shares a USB ID with SATA devices. Keep the [qualified explicit
device policy](JMICRON_NVME_PROFILE.md). The October 6 additive database test
and explicit control both decoded NVMe data without a new counter increment.
That test did not change the production database. See the [Webmin investigation](../../Webmin/docs/DISK_DISCOVERY_DIAGNOSIS.md)
for a separate source of counter changes. Timing alone cannot identify a caller.

The [observation review](SMARTD_OBSERVATION_REVIEW.md) records the bounded
daemon result, its limitations and the original runner failure. [History](../HISTORY.md)
records terminal archival and the October 9 upstream report. Use the
[package transition plan](PRODUCTION_TRANSITION_PLAN.md) for any future change.
