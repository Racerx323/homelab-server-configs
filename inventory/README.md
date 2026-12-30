# Server inventory

This directory is the source of truth for server membership, configuration
groups, and host-specific configuration differences. The tool-neutral YAML
layout is suitable for shell scripts and other automation to consume.

## Directory structure

```text
inventory/
├── README.md
├── dev/
│   ├── groups/
│   │   └── all.yaml
│   ├── hosts/
│   │   ├── .gitkeep
│   │   └── j2-svnjn2gbdev.yaml
│   └── hosts.yaml
└── prod/
    ├── groups/
    │   ├── all.yaml
    │   ├── dns.yaml
    │   ├── inventory_automation.yaml
    │   ├── monitoring_hosts.yaml
    │   ├── ntp_servers.yaml
    │   ├── notification_hosts.yaml
    │   └── reverse_proxy.yaml
    ├── hosts/
    │   ├── j2-svntp.yaml
    │   ├── j2-svntp1.yaml
    │   ├── j2-svpi3bmf.yaml
    │   ├── j2-svpi4mf.yaml
    │   ├── pihole0.yaml
    │   ├── pihole00.yaml
    │   └── svmf.yaml
    └── hosts.yaml
```

Each environment is independent:

- `hosts.yaml` declares hosts, connection names, and group membership.
- `groups/all.yaml` contains non-secret defaults shared by every host in the
  environment.
- Other files under `groups/` contain defaults shared by one host group.
- Files under `hosts/` contain only facts or overrides unique to the named host.

The filename of a host-variable file must match its key in `hosts.yaml`.

`svmf` is one host in both `monitoring_hosts` and `notification_hosts`, reached
through `svmf.local.theama.co`. It runs Apache, the native Munin master and Podman
Apprise API/Mailrise services. The former monitoring/notification host keys were
placeholders, not additional hosts or planned DNS names. Keep both functions and
their components in the shared host record; do not duplicate its lifecycle.
Container ownership and privilege mode are not inferred from the SSH account.

For a new or repaired [SVMF](prod/hosts/svmf.yaml), include the
[Apache renewal dependencies](../Apache2/README.md#svmf-renewal-prerequisites).
The host record distinguishes direct packages from Bookworm dependencies
resolved by APT. Inventory alone does not install packages.

## Functions and components

Use `functions` to describe what a host or group does. Examples include `dns`,
`monitoring`, `notification`, and `reverse_proxy`. A host can belong to more
than one functional group; the production Pi-hole pair provides both DNS and
reverse-proxy functions.

Use `components` to list concrete software or configuration bundles deployed
to provide those functions. Examples include `keepalived`, `pihole`, `unbound`,
`caddy`, `lsyncd`, and `mailrise`.

```yaml
functions:
  - dns

components:
  - keepalived
  - pihole
  - unbound
```

Keeping these concepts separate lets automation select hosts by purpose without
mistaking a software package for a server function.

## Host facts

Host-variable files may record stable, non-secret facts needed by automation,
including hardware model and architecture, memory capacity, storage media and
filesystem, and an explicit absence of HA or virtual-IP ownership.

Record installed RAM capacity as an integer in `hardware.memory_mib` (1 GiB = 1024 MiB).
Use the board specification or verified installed capacity. Linux `MemAvailable` and
`MemTotal` describe runtime memory and can differ from installed capacity.

Production host files record board model and revision, OS architecture, installed
memory, OS distribution and release. Under `storage.root`, use `medium`,
`raw_capacity_gb` (nominal whole-device capacity in decimal GB) and `filesystem`.
Use `interface` to distinguish native NVMe from USB-attached SSDs. Record the
boot mount and filesystem under `storage.boot`. Hardware-specific facts such
as an SD card model or USB adapter belong only on the relevant hosts.

For [j2-svntp](prod/hosts/j2-svntp.yaml) and [j2-svntp1](prod/hosts/j2-svntp1.yaml),
record HAT capabilities under [hardware.gnss](schemas/ntp-gnss.schema.json).
Keep PCB and datasheet revisions as separate strings. Use the vendor's
documented default baud as an integer. Recheck both on board replacement.
The [Pinout listing](https://pinout.xyz/pinout/uputronics_gps_expansion_board)
supports a probable chipset identification. It does not establish the
part on either individual board.

Use the [revision 6.3 datasheet](../../homelab-ntp/ntpsec/docs/Uputronics_Raspberry_Pi_GPS_RTC_Board_Datasheet_ntp.pdf)
for j2-svntp and the [revision 2.2 datasheet](../../homelab-ntp/ntpsec/docs/Uputronics%20Raspberry%20Pi%20GPS%20RTC%20Board%20Datasheet-ntp1.pdf)
for j2-svntp1. Record GNSS flash as `unverified` when evidence is missing.
Reserve `absent` for confirmed absence. Backup power and battery-backed RAM
do not guarantee retention after extended power loss. Keep receiver message
rates, startup, calibration and recovery policy in homelab-ntp.
Run `pre-commit run ntp-gnss-inventory --all-files` to check both hosts.

Set `storage.has_nvme` to `true` when any installed drive uses NVMe, including
secondary drives and USB-attached NVMe drives. Set it to `false` for a host
with verified non-NVMe storage only. This selects the
[foundation smartmontools package requirement](../foundation/README.md#nvme-storage-package).
The Pi-hole pair records `storage.smartd_service: enabled`. Each daemon monitors
its native NVMe drive and routes warnings through Mailrise to Apprise API.
[Delivery verification](../smartmontools/HISTORY.md#december-10-2026--pi-hole-monitoring-and-alerts)

Keep kernel and firmware observations in dated operation evidence, package lists
and update schedules in host configuration, and SSH host keys in the SSH trust
store. Fleet inventory requires none of these.

For every dual-stack host with an assigned permanent IPv6 management ULA,
record the host address and prefix length in `management.permanent_ipv6_ula`
and its owner in `management.address_authority`. Omit the field when the host
has no assigned management ULA. Keep floating service addresses and temporary
interface addresses out of this field. Address allocation belongs to
`homelab-network` and DNS records belong to `homelab-dns`.

## Ownership boundaries

Keep the inventory focused on which servers exist, which functions they perform,
and which configuration differences apply to them.

| Information | Source of truth |
| --- | --- |
| Host membership, functions, components, and OS differences | This inventory |
| VLANs, subnets, firewall policy, and address allocation | `homelab-network` |
| A, AAAA, PTR, CNAME, and SRV records | `homelab-dns` |
| Portable application configuration | The application or service repository |
| Architecture and deployment diagrams | `homelab-docs` |
| Passwords, tokens, and private keys | The approved secrets manager |

An inventory may contain the DNS name needed to connect to a host. Do not copy
authoritative DNS zones, address-allocation tables, Terraform resources, or
complete service configurations into it.

## Naming conventions

- Use lowercase host keys containing letters, numbers, and hyphens.
- Prefer stable hostnames over IP addresses for `management_fqdn`.
- Use group names that describe a server function, such as `dns` or
  `reverse_proxy`. Append `_hosts` when the functional name is also a canonical
  hostname, so Ansible does not have a host and group with the same name.
- Use lowercase component identifiers that match their software or
  configuration bundle names.
- Use the same host key in automation, documentation, and monitoring labels.
- Put shared values in `groups`; put only exceptions in `hosts`.

## Adding a host

1. Add the host to the appropriate environment's `hosts.yaml`.
2. Add it to every group representing a function it performs.
3. Create `hosts/<hostname>.yaml` only when the host has unique facts or
   overrides.
4. Update the authoritative network or DNS repository when those
   systems also need a change.
5. Validate the YAML before applying configuration.

## Secrets

Do not commit passwords, API keys, tokens, private keys, or secret URLs.
Inventory files may contain non-secret identifiers that automation uses to
look up values from the approved secrets manager.

## Validation

Run the repository checks from the repository root:

```bash
yamllint --strict inventory
pre-commit run --all-files
```

## Storage transport profiles

`storage.root.transport_profile` in an explicit host file selects a shared
[host-storage profile](../host-storage/README.md). Profiles own the kernel token
and boot strategy; inventory owns host selection and stable hardware facts.
The only production host with a Geekworm X872 board is [j2-svpi4mf](prod/hosts/j2-svpi4mf.yaml).
The host-storage runner explicitly loads this inventory layout; it does not rely
on automatic Ansible `host_vars` discovery. Selection enables classification
by storage type and does not trigger deployment. Unknown hosts remain unselected
until their hardware is verified. Runtime hashes, backups and boot IDs belong
in private operation records, not inventory.

## NTP fleet records

The existing `ntp_servers` group owns the common component list. Use
[j2-svntp](prod/hosts/j2-svntp.yaml) for ntp.local.theama.co and
[j2-svntp1](prod/hosts/j2-svntp1.yaml) for ntp1.local.theama.co. The manual
redirect and DC PASS antenna power are currently on the peer. These records
describe fleet membership; production acceptance is tracked in the
[NTP ledger](../../homelab-ntp/ntpsec/docs/PRODUCTION-READINESS.md#phase-4-work-ledger).

Model, mounts and management addresses were compared with the
[replacement entry](/home/aaron/code/.local-evidence/homelab-ntp/current/phase4-ntp-observation-20261206-v1/run/master-entry.out)
and the [peer entry](/home/aaron/code/.local-evidence/homelab-ntp/current/obs09-observation-20261109-v1-run/entry.json).
Media, HAT revisions and antenna roles use operator and commissioning
records. The [December 6 inspection](/home/aaron/code/.local-evidence/homelab-ntp/current/phase4-inventory-dns-client-20261206-v1/outcome.md) binds both hosts' online core counts to their
Ethernet identities and switch ports. Port draw is a dated measurement.
Aaron confirmed both hosts use the original [Raspberry Pi PoE HAT](https://www.raspberrypi.com/products/poe-hat/) and reports that it is no longer available. The [manufacturer’s product brief](../../homelab-ntp/ntpsec/docs/Raspberry-Pi-PoE_HAT-Product-Brief.pdf)
specifies IEEE 802.3af-2003, a Class 2 device, 37–57 V DC input and 5 V DC
at 2.5 A output. UniFi reported Class 3 on both ports on December 6.
Aaron identifies ports 1 and 3 as PoE+ and the installed HATs as PoE. Neither HAT has a revision identifier. Model and port capability suffice for inventory. On December 6, Aaron
reported that the UniFi Network console showed allocated power varying from
1.8 to 5.9 W. The API capture recorded instantaneous draw for each port and
did not expose an allocation field. The GUI shows the recorded class. A separate allocation measurement is unnecessary for inventory.
Aaron matched each GNSS board to its host-specific datasheet. Both list a
u-blox M8 receiver and a Micro Crystal RV-3028-C7 real-time clock.

| Service and host | Installed PCB revision | Manufacturer's datasheet |
| --- | --- | --- |
| ntp (j2-svntp, .50) | 6.4 | [Revision 6.3, January 2025](../../homelab-ntp/ntpsec/docs/Uputronics_Raspberry_Pi_GPS_RTC_Board_Datasheet_ntp.pdf) |
| ntp1 (j2-svntp1, .51) | 5.9 | [Revision 2.2, December 2020](../../homelab-ntp/ntpsec/docs/Uputronics%20Raspberry%20Pi%20GPS%20RTC%20Board%20Datasheet-ntp1.pdf) |

## Munin profile selection

Both NTP host records explicitly select the monitoring owner's `ntp`
profile and both address families. This is desired configuration, not an accepted
installation by itself. `deployment_status: selected_not_deployed` requires a separate
approved node operation. `installed_contained_not_accepted` records retained
installation artifacts after failed acceptance and containment; it does not
authorize startup or establish functioning monitoring. `node_runtime_accepted`
records accepted installed plugin paths, guarded startup and both literal TCP
paths; it does not accept master polling, graphs, alerts or scheduled job health.
The master and job-success
producers have independent reviews. Address allocation remains in `homelab-network/ipam`; DNS remains in
`homelab-dns`. Host selection must not trigger any of those changes.

## Uptime Kuma host foundation

The [production host record](prod/hosts/j2-svpi3bmf.yaml) identifies the Pi, its hardware, the native fleet foundation, the Podman service, its dashboard and data location. The [deployment manifest](../../homelab-monitoring-observability/uptime-kuma/manifests/deployment.yaml) owns the application release, service interface and limits. Address allocation belongs to the network owner.

See the [installation and operations guide](../../homelab-monitoring-observability/uptime-kuma/docs/OPERATIONS.md) for rebuilding or maintaining the service and the [accepted result](../../homelab-monitoring-observability/changes/2026-11-09-uptime-kuma/RESULT.md) for workload limits. This host uses the shared notification services.

## Server inventory ownership

Git owns production inventory until the [first Nautobot transfer](../Nautobot/docs/ROADMAP.md#first-authority-transfer).
Compare server identity and group membership first. Keep component,
address and DNS changes separate. Exclude synthetic devices.

## Netdata selection

The [service defaults](prod/groups/netdata.yaml) apply to host records with
an explicit native Netdata profile. The profile selects desired monitoring
independently of functional groups and existing Munin roles. Keep deployed
component lists unchanged until acceptance and reconcile Nautobot metadata
through its owner. A repeat import verifies the original receipt.

For each new supported Linux host select child or constrained-child after
completing the [hardware and software review](../../homelab-monitoring-observability/netdata/docs/OPERATIONS.md#node-integration-review). Record exceptions in the commissioning
ledger. Only svmf uses parent. Follow the [foundation procedure](../foundation/README.md#netdata).

## Jetson development host

Use [dev membership](dev/hosts.yaml) for the SSH endpoint and
[board facts](dev/hosts/j2-svnjn2gbdev.yaml) for replacement media.
On a cloned Nano image, compare the partition map with the physical card.
Back up GPT before expanding APP. Only grow into contiguous free space after
APP. Preserve every partition start, identifier and boot partition. Verify
GPT and the kernel's partition size before growing ext4 with resize2fs.

On Focal, review both deb and deb-src. Keep Ubuntu Ports suites aligned
with Focal and disable obsolete Bionic partner entries. Verify NVIDIA and
local package sources separately with a warning-free apt-get update.
If the Tegra kernel lacks lp, ppdev and parport_pc, comment only those
requests in /etc/modules-load.d/cups-filters.conf. Recheck after upgrades.

Follow the [Focal notification notes](../Needrestart/msmtp-mailrise.md#jetson-nano-on-focal)
before enabling the daily job.

### Nano camera and desktop snaps

For a camera-free board running 4.9.253-tegra, verify CONFIG_VIDEO_IMX219=y
and both imx219_i2c_driver_init and initcall_blacklist in /proc/kallsyms.
Back up /boot/extlinux/extlinux.conf and retain the original stanza under
a separate camera-enabled label. Append only
`initcall_blacklist=imx219_i2c_driver_init` to the default APPEND line.
After reboot check /proc/cmdline and the kernel journal for probe failures.
Remove the option before adding an IMX219 camera. Recheck symbols whenever
the kernel changes.

If CONFIG_SQUASHFS_LZO is absent and signed stable Snap mounts fail with
an LZO error, install Focal squashfuse and verify liblzo2 linkage.
On this Nano the native SquashFS read path also caused a boot panic.
Use /etc/systemd/system/snap-.mount.d/tegra-fuse.conf to cover all Snap
mounts, including bases and new revisions. Keep signature checks enabled.

```ini
[Mount]
Type=fuse.squashfuse
Options=nodev,nosuid,ro,allow_other,default_permissions
```

Reload systemd and inspect DropInPaths on every Snap mount. Existing
mounts retain their current type until remounted. During an attended
reboot verify SSH returns, no new panic records appear, and all Snap
mounts use fuse.squashfuse. Verify the desktop user can read the active
revisions. Check snap changes and refresh status. Revisit this exception
after a kernel or systemd change. Only retire it with a verified native
replacement and recovery access. The fallback boot label changes camera
selection only.

### Automatic updates

Install unattended-upgrades and retain Ubuntu's default security origins.
Install [90jetson-updates](dev/files/j2-svnjn2gbdev/90jetson-updates) as
root, mode 0644 under /etc/apt/apt.conf.d/. Verify the origin names against
apt-cache policy, especially after a release change. Enable apt-daily.timer
and apt-daily-upgrade.timer and check unattended-upgrade --dry-run --debug.
Local GPU package archives need new vendor content before newer versions
are available. Check snap refresh --time separately. Review firmware,
custom GPU wheels and reboot requirements during attended maintenance.

Use Focal gnome-software and gnome-software-plugin-snap for the desktop
store on the Nano. Disable the snap-store frontend with snap disable
snap-store if present. Its launcher stalled on SquashFUSE even with the
distribution helper. Keep nosuid. Verify org.gnome.Software starts in
the desktop session and loads both PackageKit and Snap plugins. Review
this choice before installing other Snap applications that require a
privileged launcher. Retest before enabling snap-store again.
