# Investigating command errors during disk discovery

On the September 2026 pilot, Webmin called Parted during scheduled polling.
Parted closed a writable disk handle. The resulting udev event ran `ata_id`,
whose ATA IDENTIFY request the USB/NVMe bridge rejected. One command error
was counted. The SMART queries succeeded and the health cache updated.
The trace matched all 2,744 SCSI starts to completions.

For a recurrence, identify the failing process, command, device and event
sequence before assigning cause. A counter change close to a polling cycle
is insufficient. Check kernel storage faults, timeouts, filesystem errors,
drive coverage and health independently. Preserve counters, udev watching
and alerts. Do not suppress a whole USB device class or assume a new
kernel, transport or package behaves the same way.

See the [pilot result and original sources](DISK_DISCOVERY_OBSERVATION_STATUS.md)
and [upgrade checks](DISK_DISCOVERY_UPGRADES.md).
