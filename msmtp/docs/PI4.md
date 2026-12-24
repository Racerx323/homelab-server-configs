# Pi 4 Needrestart mail qualification

For j2-svpi4mf, qualify the [cron schedule](../../Needrestart/scripts/needrestart_check)
separately from [shared aliases](../configs/msmtp_aliases).
[Notification W-034](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-034-pi-4-offline-qualification)
owns attribution and acceptance. The [existing-host playbook](../../Needrestart/ansible/reconcile-pi4.yaml) installs the guard and replaces the reporter and schedule. It requires a reviewed private baseline and an absent guard directory. Never replay it on an enrolled host. Retain the installed Apprise default and protected Mailgun
account. No new packages, account switch or daemon restart are proposed.

## Consumer checks before rollout

| Consumer | Required check |
| --- | --- |
| Needrestart | Compare the installed reporter with the [rendered source](../../Needrestart/scripts/render-mailrise-reporter.py). Verify Bash, flock, sendmail, the lock path and single root job. Preserve 05:30 and any existing guard. Stop on drift. |
| Cron and system mail | Send routine output nowhere on success. Retain direct alerts and send cron diagnostics to the explicit failure address. A failed scan can yield both signals. Reconcile them as one incident. |
| APT, listchanges, Webmin | Check each configured recipient and effective user. A routine report to root would become a failure alert. Select the explicit report route for such consumers before adopting aliases. Preserve unrelated settings, schedules and update policy. |
| SMART | Preserve the [pilot device policy and scoped SelfTest exception](../../smartmontools/docs/ALERT_DELIVERY.md#pi-4-pilot-exception), explicit report recipient, executable path and account. Never trigger a disk fault to test mail. |
| Other local and external callers | Map root, sudo, daemon, user jobs, overrides and explicit addresses. Root maps to failures and unmatched local names to reports. Verify destination and confidentiality before changing either. External addresses still need explicit provider selection. Preserve protected lookup permissions. |
| Nautobot and monitoring | Check for local mail callers separately. Leave HTTP notification paths, credentials, backups, application services and Netdata unchanged. |

Do not deploy a global alias change with unresolved recipients. Keep
the existing alias file while assessing the schedule independently.
For new hosts use the [foundation path](../../Needrestart/README.md#raspberry-pi-v8-foundation-profile)
for guarded enrollment. This qualification covers the standalone cron
shell and rendered sender. It does not qualify guard installation.

## Offline regression

From the server repository use the existing disposable mail image.
The fixture replaces files inside the container and uses a loopback
SMTP sink and a substitute scanner. Never run it on a host.

```bash
podman run --pull=never --network=none --rm --cap-drop=all --cap-add=CHOWN \
  --hostname j2-svpi4mf --add-host mailrise.local.theama.co:127.0.0.1 \
  -e W040_DISPOSABLE=yes -v "$PWD/msmtp:/repo/msmtp:ro" \
  -v "$PWD/Needrestart:/repo/Needrestart:ro" \
  --entrypoint /usr/bin/python3 localhost/kuma-foundation-qualification:20261110 \
  -IB /repo/msmtp/tests/pihole_offline.py
```

## Live acceptance and recovery

Obtain separate authority for installation. Verify the target and retain
private backups with ownership and mode. Avoid active scans and cron
reload races. Verify one active job, unchanged dependencies and no
unintended consumer changes. Check a labeled direct report separately
from cron failure routing and the next natural scheduled outcome.
Match sender, relay and destination. Silence alone cannot establish delivery.

Stop on unexpected routing, duplicate jobs or service impact. Under
approved recovery restore only changed files that still match the
candidate, verify original metadata and routes, then recheck job count
and affected consumers. Never replay uncertain mail.
