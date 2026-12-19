# Jetson review

Partial. On December 18, 2026, SSH with the existing key confirmed the hostname, Nano 2GB and Focal 20.04.6 on Tegra 4.9.253. Private jetson review records inspect, audit, preview and sources cover the baseline. Preview stopped after the partition dry run on an empty module search. The follow-up isolated the Bionic partner fetch failure. Repository baseline fd1e2e3.
AC-002 Pass. After GPT backup, growth stopped at a whitespace-only comparison difference. A fresh comparison ignoring padding confirmed only APP size changed. GPT verified clean. Online resize reached 15,588,347 blocks of 4096 bytes, leaving 36 GiB available. See growth and filesystem receipts and /root/jetson-review-20261218 on the host.

## Acceptance and recovery

- AC-001 Pass. Development YAML lint and parsed identity checks agree with the SSH session. Workspace vexp verification was unavailable at the non-Git parent. Direct checks covered the modified files.
- AC-003 Pass. The first repair missed source packages. The focal receipt shows a clean refresh after both fixes. No APT upgrades remained. Package audit and dependency checks passed.
- AC-004 Pass for configuration. Installed msmtp, msmtp-mta, libgsasl7 and libntlm0. The accept and schedule receipts verify the Mailrise handshake, file comparisons and active cron with the daily 05:30 Central job. The discovery link changed kernel status from unknown to current. No pending services or reboot. Focal allows sender overrides. No delivery test or scheduled occurrence observed.
- AC-005 Partial. Only the current boot was available. Removed unavailable parallel printer module requests. Next boot verification remains outstanding. No video node corroborates a working IMX219. No camera or boot settings changed. Kernel configuration lacks SquashFS LZO and xattrs. The observer timed out but change 28 completed for snapd and all three bases. Automatic change 29 failed for GNOME and GTK. Cleared only obsolete failed unit states after rollback. Health shows running with both old revisions mounted. Failures may recur. No reboot performed.

## Reproduction

See [inventory](../../inventory/README.md#jetson-development-host) and
[mail setup](../../Needrestart/msmtp-mailrise.md#jetson-nano-on-focal).
These cover the manual replacement procedure. No clean rebuild was performed.
A supported kernel and desktop combination remains outstanding under W-005.

## Follow-up on December 18

The driver and fusepkg receipts show a built-in IMX219 driver and packaged
SquashFUSE with LZO. Change 30 completed. The bootprep check confirmed
GNOME 145 and GTK 1535 were readable by ama. The reboot began at 19:52 CST.
The first SSH attempts timed out or reported no route.

The first boot suffered a native SquashFS workqueue fault followed by a
watchdog panic and automatic reboot. The panic and cause receipts identify
the code path, not a specific Snap. The recovered boot (post5, residue,
storecheck) has no matching panic, no failed units and both updated FUSE
mounts readable as ama. Kernel logs confirm the IMX219 initializer was
skipped. Printing errors cleared. SSH, cron, snapd and Mailrise responded.
The cgroup2 mount succeeded without nsdelegate. Native SquashFS xattr
errors and SPI warnings remain. The 2023 pstore name collision was cleared
after comparing the preserved copies in /root/jetson-review-20261218/pstore.

AC-005 remains partial. The targeted workaround is documented in inventory.
There is no validated fleet-wide or host-wide mount change. The Store update
and disconnected GNOME 42 provider remain open. No further reboot or test
message. See W-007 and W-008.

## Host-wide repair and updates

The owner explicitly authorized the broader policy. The snap-.mount.d
drop-in was applied after checking the earlier targeted settings.
The recovery reboot returned with all 17 mounts on SquashFUSE, no new
pstore crash, no failed units and readable active metadata. See verifyboot2b.
The native kernel code remains unchanged. The cgroup2 fallback remains
mounted without nsdelegate.

The periodic APT settings lacked an installed unattended-upgrades engine.
Installed it, checked configured archive identities, activated both timers
and verified effective origins and a successful dry run (updatepolicy).
No firmware was offered for the SPI device. Custom TensorFlow and Torch
installations are outside APT. No generic pip upgrade was scheduled.

Change 31 updated Store to 1469 with GNOME 46 and Mesa. Both links
connected. The application failed its capability check and twice stalled
on FUSE with the distribution launcher. The blocked connections were
aborted and remounted. No active environment workaround remains. Change
33 disabled the Store frontend without removing its data. Installed
Ubuntu GNOME Software and its Snap plugin. The retireui and last checks
verify desktop D-Bus startup and loaded PackageKit and Snap plugins.
No interactive GUI test. Other Snap applications may encounter similar
launcher restrictions. No failed units, blocked FUSE requests or available
APT or Snap updates at final inspection.

AC-005 host recovery verified with a replacement frontend. AC-006 partial
for software outside the archive and Snap channels. No automatic reboot.
Rebuild and recovery guidance updated in inventory/README.md. Fresh
installation and future scheduled execution remain unobserved.
