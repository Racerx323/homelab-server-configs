# Webmin

The governing document is [WEBMIN_ARCHITECTURE.md](docs/WEBMIN_ARCHITECTURE.md).
[Operations](docs/OPERATIONS.md) defines browser HTTPS as normal fleet access and
SSH tunneling as optional recovery. See [fleet startup and certificate replacement](docs/OPERATIONS.md#fleet-certificate-replacement) for every installation, including both NTP migrations. For both Pi-hole hosts use
[direct wildcard HTTPS](docs/OPERATIONS.md#direct-pi-hole-administration). Use the shared
[Caddy onboarding procedure](docs/CADDY_ONBOARDING.md) for hosts selected for proxy access. The
first approved hostname is not yet deployed. Existing loopback installations
remain unchanged until their own onboarding is accepted.

Track the six direct HTTPS installations in the
[Pi-hole Foundation ledger](../changes/2026-12-20-pihole-foundation/WORK.md#tasks-and-findings).
W-010 covers renewal, W-012 and W-014 cover startup and access controls,
and W-015 tracks routed denial, address translation and replacement
recovery. Keep .51 read-only pending release of the hold.

The Webmin 2.670 polling trials and disk discovery patches are retired.
Use the [package upgrade and recovery checks](docs/DISK_DISCOVERY_UPGRADES.md).
The [October observation](docs/DISK_DISCOVERY_OBSERVATION_STATUS.md) covers
one host and version. Nautobot and Restic retain independent storage gates.

Run the focused local checks from the repository root:

```sh
tests/repository/run-with-ansible-local-temp.sh python3 -B -m unittest discover -s Webmin/tests -v
node Webmin/tests/test_proxy_statistics_client.cjs
git diff --check
```

## Direct HTTPS qualification

Use the existing [Bookworm lab image](../../homelab-monitoring-observability/Munin/tests/Containerfile.master)
with a clean Webmin state and the distro CA store. Record its local
image ID. Set `PACKAGE` to a private scratch copy of the [verified
Webmin archive](configs/installation-assets.json). From the server
repository root run the [isolated test](tests/qualify-pihole-https.py).

```bash
podman run --network=none --pull=never --rm --cap-add=NET_ADMIN \
  -e W012_LAB=yes -v "$PWD/Webmin:/work/Webmin:ro" \
  -v "$PACKAGE:/webmin.deb:ro" --entrypoint /usr/bin/python3 \
  localhost/munin-master-validation:bookworm -IB /work/Webmin/tests/qualify-pihole-https.py
```

For the serial six-host exercise run
`python3 -B Webmin/tests/qualify-webmin-wave.py "$PACKAGE"` as the
rootless Podman user. It generates one disposable wildcard, verifies
both source decisions on each family and tests guarded first adoption
recovery. Live peer and login checks remain with the operation owner.

Only the disposable network namespace needs address configuration.
The test runs the package setup with service startup disabled. It
checks the existing system roots, adds a temporary issuer inside the
container and exercises MiniServ directly. Never mount real key files
or the workstation trust store. A missing CA package or empty store
fails qualification. The older browser image lacks that package.
Keep its other consumers independent of this lab.

## Small-host dashboard collection

The proposed `system-status-small-host` profile sets only `collect_pkgs=0` in
`/etc/webmin/system-status/config`. Webmin 2.670's native status collector checks
this setting before entering `package-updates::list_possible_updates`. This
removes automatic dashboard package-update collection and its update summary;
it does not disable APT, remove the package-updates module, change collection
intervals or temperature policy, or replace fleet maintenance/needrestart.
Manual package actions remain separately reviewed maintenance.

`ansible/configure.yaml` uses the same atomic owner helper for miniserv and
module configuration. `ansible/accept.yaml` checks the effective collection
setting, the selected IPv4/IPv6 login paths and the RAM-selected resource policy.
Webmin limits apply only to hosts with at most 1 GiB RAM; larger hosts use no
Webmin memory or swap cap. See the [governing policy](docs/WEBMIN_ARCHITECTURE.md#ram-based-memory-policy).
Confirm authenticated dashboard behavior on each selected host under its intended workload.

## Read-only proxy readiness

`scripts/inspect-proxy-readiness.py --expected-hostname HOSTNAME --interface INTERFACE` is the shared
host-side collector for a separately approved inspection. Stream it over existing
strict-host-key SSH with bounded privilege and private controller output; do not
install it or run it across inventory automatically. It verifies exact hostname
and boot continuity, projects only selected non-secret configuration fields,
checks file identity before/after, and reads service/listener/network/firewall
state. It performs no HTTP requests, login, staging, writes or service control.
Whole configuration contents, password/session stores and private keys are excluded.
A zero exit means capture completed, not that proxy deployment is ready.

Run `python3 -I -B Webmin/tests/test_proxy_readiness.py` for privacy, identity,
drift and bounded-failure contracts. Live inspection and browser onboarding
require their own exact reviewed scope.

The shared Caddy backend renderer and fictional input are documented in
[onboarding](docs/CADDY_ONBOARDING.md#render-the-backend-profile). Its local
qualification does not deploy a host or replace native browser acceptance.

For direct LAN access sign in at the canonical hostname. An IP redirect
changes session origin. Confirm authenticated dashboard content and run
the [foundation browser acceptance phase](../foundation/docs/NTP-COMMISSIONING.md#canonical-hostname-and-independent-transport-acceptance).
It checks both address families, boot and service continuity and native
health without repeating installation. A login page alone leaves acceptance open.
