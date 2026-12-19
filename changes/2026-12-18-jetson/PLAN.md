# Jetson development host

## Objective and scope

Onboard j2-svnjn2gbdev only. The owner authorized repairs and necessary reboots during this attended session. Exclude fleet changes, external test messages, reimaging and release migrations.

## Baseline and approach

Preserve Tegra boot partitions and working NVIDIA repositories. Verify SSH key, hostname and boot continuity. Back up the partition map before growing APP, then verify ext4. Inspect package impact and logs before corrections.

## Acceptance criteria

- AC-001 Verify development inventory against the host.
- AC-002 Verify GPT, unchanged boot partitions and full root filesystem.
- AC-003 Require clean APT refresh and package audit.
- AC-004 Verify list-only scans, reporter, cron and Mailrise routing without sending.
- AC-005 Review logs and verify repairs against native checks.

## Failure handling and execution boundary

Stop on identity or layout drift. Preserve failed observations. Restore configuration from backups if needed. Never shrink a grown filesystem or replay a table write. Use offline recovery for damaged media.

The owner requested camera suppression and a packaged LZO repair. Use one planned reboot after verifying the extlinux change and a selectable original entry. Check that the active camera probe disappears, SSH returns and the refreshed revisions mount after reboot.

Follow-up authorization covers host-wide Snap FUSE mounts, recovery reboot,
Store repair and automatic software updates on this Jetson only. AC-006
requires enabled package schedules, an origin check, dry run and review
of software outside the configured archives. Preserve the installed release.
