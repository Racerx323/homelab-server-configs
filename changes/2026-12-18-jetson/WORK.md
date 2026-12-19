# Jetson work ledger

## Current position

2026-12-18 20:16 CST. Host running. W-009 partial for unmanaged software.

## Next action

W-009 Jetson maintainer to identify compatible vendor upgrade feeds for the custom ML wheels before automating them. Review firmware when offered.

## Tasks and findings

- W-001 Resolved AC-001. Validate dev YAML and login mapping.
- W-002 Resolved AC-002. APP occupies half the card. Growth verified in RESULT. Recheck actual sector order on replacement.
- W-003 Resolved AC-003. Retire unreachable Bionic partner source and refresh.
- W-004 Resolved AC-004. Install the four simulated packages and verify Focal compatibility.
- W-005 Resolved AC-005. Diagnose LZO Snap mount failures and missing printing modules. Check camera and cgroup messages for service impact.

## Execution record

W-003 refresh still failed before installation. The initial source filter omitted deb-src. Together with the earlier whitespace stop this prompted a full review. GPT and ext4 already pass, printing edits persisted, msmtp remains absent. Check both source types, preserve source access on Focal, require warning-free update, inspect installed msmtp syntax and scan results before scheduling. W-004 native KSTA 0 needs investigation.

W-003 clean refresh after correcting both source types. W-004 Focal msmtp 1.8.6 rejects set_from_header. Use literal host identity with the supported LAN settings. Needrestart scans *.img but misses the extlinux Image. Verify a relative discovery link without changing boot selection.

W-005 Three refreshes failed with unsupported compression. Snap Store also requested experimental user daemons. Preserve working revisions and existing confinement. Check independent stable base updates separately. No camera device present. AC-004 mail inspection consumed stream input, so the grouped accept and schedule checks supply the missing evidence.

W-001 through W-004 verified in [results](RESULT.md). Rebuild guidance updated in inventory and Needrestart. W-005 remains open until both desktop refreshes pass. Recheck old initrd reporting, cgroup2 nsdelegate, systemd RestartMode compatibility and Snap Store requirements at platform review. Preserve the working desktop. No reminder or live send requested.

W-005 driver receipt confirms the exact IMX219 initcall and kernel blacklist support. Retain the original boot stanza for recovery. Only squashfuse and libsquashfuse0 are required by simulation. Keep signature checks and native mounts for other snaps. Remove failed overrides if unsupported. Verify reboot by known key, hostname, changed boot ID and native service checks.
W-006 Resolved AC-005. A 2023 pstore aggregate blocks new assembly. Preserve old and new records privately and clear the conflicting name. Check for kernel crashes.

W-007 Resolved AC-005. First boot Oops and watchdog panic in native squashfs_process_blocks, then automatic recovery. No exact image identified. Native mounts remain exposed. Extend the verified FUSE settings to snap mount units, preserving signature checks and nosuid. Confirm effective unit types before reboot, then check no new panic, native mounts or failed units. Check store refresh on stable without enabling experimental features.

W-005 camera and targeted updates pass on recovered boot. W-006 archived and verified old aggregate and crash files. No additional reboot to force another archive. W-007 automatic approval review rejected a wildcard override as a persistent change to security and boot behavior beyond the two revisions. Confirmed absent. No further reboot while native reads remain exposed.
W-008 Resolved AC-005. Snap Store 963 lacks its GNOME 42 provider. After W-007, check the stable Store update and provider connection without experimental features. Close on successful refresh and usable content connection.
W-009 Blocked AC-006. Check missing unattended-upgrades implementation, available archives and other installed software.
W-010 Resolved AC-005. Store change 31 completed, but client re-exec on nosuid FUSE lacked capabilities. SNAP_REEXEC=0 succeeded with the Ubuntu package helper. Verify default PAM login and desktop environment without relaxing mount permissions.

W-010 Reassessment. Global environment override rejected by automatic review. Scoped Store client tests twice blocked the Store FUSE connection during launch. Both connections were recovered, probes exited and no requests remained queued. The stable refresh itself and content links passed. Stop custom client changes. Use Focal GNOME Software with its Snap plugin, disable the conflicting Store frontend and preserve its data for recovery. Check plugin loading and native app discovery.

W-008 and W-010 closed by replacement. See RESULT for the original runtime failure and verified native service. W-009 daily APT and automatic Snap refresh verified. No compatible unattended upgrade path established for custom GPU builds or firmware.

## Standing limits

Preserve the plan’s acceptance and recovery requirements. No operational
authority carries forward from a dated record.

## Portfolio

```json
{
  "schema": 1,
  "project": "jetson",
  "owner": "homelab-server-configs",
  "status": "in-progress",
  "last_reconciled": "2026-12-19",
  "next_action": "W-009",
  "blocked_by": [
    "W-009 vendor compatibility evidence for GPU wheels and firmware"
  ],
  "decisions": [],
  "reviews": []
}
```
