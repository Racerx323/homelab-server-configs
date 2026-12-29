# smartmontools

Use the [architecture](docs/SMARTMONTOOLS_ARCHITECTURE.md) and [component rules](AGENTS.md)
for discovery, exit status, monitoring and self-test boundaries. Each consumer
owns its devices, workload constraints, acceptance and history. Keep raw reports,
device identities and credentials outside Git.

## Production monitoring

The [JMicron NVMe profile](docs/JMICRON_NVME_PROFILE.md) documents the bridge
workaround, retained pilot configuration, and upgrade/validation procedure.
It includes an [explicit-device template](configs/jmicron-nvme.smartd.conf.example)
and [Debian 13 backports source](configs/trixie-backports.sources).
Render and qualify them for each host; they are not a fleet deployment manifest.
No self-test schedule is configured by this profile.

The [alert delivery procedure](docs/ALERT_DELIVERY.md) records the tested package
additions and versions, Debian's mail frontend requirement, recipient/account
qualification, rollback and end-to-end verification. Fleet msmtp configuration
is owned by `homelab-server-configs/msmtp`; the pilot's older mail configuration is not the
fleet standard.

The [Pi-hole installations](HISTORY.md#december-10-2026--pi-hole-monitoring-and-alerts)
use their own device selections. Nautobot owns its read-only storage diagnostic.

## Pilot

Keep the packaged daemon and monitoring policy unchanged. Check the
[package review](docs/PRODUCTION_TRANSITION_PLAN.md#follow-up-action-package-and-upstream-status)
before considering a replacement. The [completed comparison](docs/CI_COMPARISON.md)
and [observation](docs/SMARTD_OBSERVATION_REVIEW.md) do not establish a production fix.
