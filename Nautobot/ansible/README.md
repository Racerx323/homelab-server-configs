# Nautobot Ansible qualification

`playbooks/qualify-host.yaml` collects the read-only host qualification required
before you define a host-baseline operation. Its target assertion permits only
`j2-svpi4mf`, and the playbook contains no configuration-management tasks. The
collector verifies the permanent ULA and the complete Keepalived ownership
boundary, including any failed-unit registration. It also records APT candidate
versions for the exact host-baseline package specifications.

Review the fixed live command without contacting the host:

```bash
/bin/bash Nautobot/ansible/scripts/run-qualification.sh show-command
```

After separately authorizing that exact read-only execution, run:

```bash
/bin/bash Nautobot/ansible/scripts/run-qualification.sh execute
```

The launcher creates a mode-0700 directory named
`/tmp/nautobot-qualification.*`. It captures up to 4 MiB from each stream,
stores command status in a separate file, and writes a manifest containing
input and evidence hashes. Raw output stays outside Git. The generated manifest
contains no raw host output. Review it before copying it into a later operation.

The launcher makes no host changes. Its Ansible command uses check mode, but
the read-only command tasks still execute. Obtain separate read-only
authorization before running `execute`.

## Active convergence operation

[The active manifest](../manifests/operation.yaml) defines the unready
host-baseline convergence operation. See
[the convergence procedure](../docs/OPERATIONS.md#retained-host-baseline-convergence-and-acceptance) for retained
evidence, the completed 59/59 preflight, pending polling review and terminal
acceptance. [The acceptance map](../docs/ROADMAP.md) separates
those results from later workload and recovery gates.
It does not rerun host-baseline v3 or install anything.

```bash
python3 Nautobot/ansible/scripts/run-host-convergence.py show-command
```

The reviewed Restic initialization definition is preserved unchanged in
[the historical test contract](../tests/fixtures/restic-initialization-operation.yaml).
The Restic launcher still loads only the active manifest and therefore rejects
execution while convergence occupies the stream. A passed historical absence
check is retained evidence, not permission to initialize or replay it.

## Historical host-baseline implementation

`playbooks/host-baseline.yaml` and `scripts/run-host-baseline.sh` remain reusable
historical implementation paths. They do not match the current operation and
must not be used to retry v3. A drift finding requires a reviewed definition of
only the exact correction. The convergence path has no mutation or rollback
sequence.

## Storage diagnostic operation

`playbooks/diagnose-storage.yaml` defines the read-only diagnostic that follows
the host-baseline v3 storage incident. It records the USB/UAS topology and
negotiated driver, kernel storage and power context, Raspberry Pi throttling
state, extended SMART/NVMe health, and mounted ext4 metadata. It does not run a
SMART self-test, filesystem check, repair, surface scan, USB reset, package or
service change, or reboot.

The diagnostic does not use Ansible's per-task become transport. It runs the
play unprivileged, first proves `/usr/bin/sudo -n /usr/bin/true`, and then uses
an exact reviewed `/usr/bin/sudo -n` argument vector for every remote command
probe.
The launcher self-test compares the complete ordered command set and rejects
additional or altered probe commands.

The corrected collector uses `tune2fs -l`, asks journalctl to suppress its
no-entry marker, and independently removes that marker before counting event
lines. These rules prevent an empty kernel query from being reported as one
event.

Review the definition and candidate bundle without contacting the host:

```bash
/bin/bash Nautobot/ansible/scripts/run-storage-diagnostic.sh show-bundle
```

After the operation is checkpoint-bound, marked authorization-ready, reviewed,
and separately authorized with its exact bundle hash, the live command has this
form:

```bash
/bin/bash Nautobot/ansible/scripts/run-storage-diagnostic.sh execute BUNDLE_SHA256
```

The launcher refuses a dirty worktree, an unready operation, or a bundle hash
mismatch. It stores bounded raw evidence outside Git in a mode-0700
`/tmp/nautobot-storage-diagnostic.*` directory and writes a sanitized summary.
Collection does not decide whether to retain or roll back the converged
host-baseline state. That decision requires operator review of the diagnostic
and the observation requirements in the active operation. Any rollback,
hardware remediation, filesystem repair, or later host-baseline acceptance is
a separate operation and authorization.

## Standalone host-baseline rollback

`playbooks/rollback-host-baseline.yaml` defines the separately authorized
rollback from the converged v3 host state to its evidence-backed pre-v3 state.
It does not reuse the original apply-time rollback tasks because their change
registers existed only in the original Ansible process.

The standalone rollback restores the four service states observed before v3,
removes the account, subordinate IDs, lingering state, and only the nine
packages proven absent before v3. It preserves pre-existing `msmtp` and
`dbus-user-session`, never runs APT autoremove, and reports dependency residue.
Before mutation it requires a quiet storage window, exact root source, exact
APT simulation, the expected account state, and local-recovery confirmation in
the reviewed operation.

Historical launcher inspection (requires its matching operation definition):

```bash
/bin/bash Nautobot/ansible/scripts/run-host-baseline-rollback.sh show-bundle
```

After separate read-only authorization, collect the fresh rollback preflight
without entering the mutation block:

```bash
/bin/bash Nautobot/ansible/scripts/run-host-baseline-rollback.sh preflight
```

The preflight uses Ansible check mode, forces only its read commands to run,
writes bounded local evidence, and ends the play before the first systemd,
account, package, or reboot task.

The eventual live command has this form, but must not be used until every
operation blocker is cleared and the final bundle receives scoped approval:

```bash
/bin/bash Nautobot/ansible/scripts/run-host-baseline-rollback.sh execute BUNDLE_SHA256
```

Storage remediation, filesystem work, network changes, DNS changes, and a
forward host-baseline reapply are outside this rollback operation.

## JMicron UAS-quirk remediation

`playbooks/apply-uas-quirk.yaml` and `scripts/run-uas-quirk.sh` define the
single-host transport A/B test for JMicron `152d:0583`. The operation verifies
the exact root device, bridge identity, current `uas` binding, active
`/boot/firmware/cmdline.txt` hash, single-line formatting, and the retained
rollback copy's exact hash before mutation. The corrected successor reuses
that backup without overwriting it.

Review the definition without host contact:

```bash
/bin/bash Nautobot/ansible/scripts/run-uas-quirk.sh show-bundle
```

The separately authorized read-only preflight is:

```bash
/bin/bash Nautobot/ansible/scripts/run-uas-quirk.sh preflight
```

After local-console recovery, backup, fresh preflight, checkpoint, and bundle
gates are satisfied, the mutation command has this form:

```bash
/bin/bash Nautobot/ansible/scripts/run-uas-quirk.sh execute BUNDLE_SHA256
```

The playbook appends `usb-storage.quirks=152d:0583:u` without adding a newline,
records mutation immediately, compares the exact bytes with the original plus
the one reviewed token, reboots once, and requires `usb-storage` rather than
`uas`. Post-reboot read checks do not inherit Ansible privilege escalation; the
journal query uses explicit noninteractive sudo. A reachable acceptance
failure restores the exact backup and reboots again.
Failure to regain SSH requires local-console restoration. Immediate acceptance
remains provisional until the corrected storage diagnostic and 24-hour soak
pass; the rollback copy remains in place until terminal acceptance.

If the first reboot does not restore SSH, use the confirmed local console and
restore only the reviewed boot file:

```bash
sudo /usr/bin/cp --force --preserve=mode,ownership,timestamps -- \
  /boot/firmware/cmdline.txt.nautobot-uas-quirk-v1.bak \
  /boot/firmware/cmdline.txt
/usr/bin/sha256sum /boot/firmware/cmdline.txt
sudo /usr/sbin/reboot
```

The restored hash must be
`c1e8648e70a13b54a7c0e9a3c030838cebdc478d88b8c938ebce67f980d6f22f`.
After reboot, `/proc/cmdline` must omit the quirk, `/` must remain on
`/dev/sda2`, and udev must again report `ID_USB_DRIVER=uas`. Retain the backup
until terminal storage acceptance; do not delete it during immediate cleanup.

## Shared host transport successor

Future boot/USB transport operations use [host-storage](../../host-storage/README.md),
selected explicitly in host inventory. The original UAS remediation playbook and
runner remain historical artifacts with their original guards; do not rerun them
as a fleet installer. Nautobot retains host-baseline and workload acceptance.

## Inactive runtime preparation

`render-runtime.py` renders the desired-state Quadlets locally; see
[operator procedures](../docs/OPERATIONS.md) for reviewed inputs, configuration
and workload contracts. `run-runtime.py` and `playbooks/deploy-runtime.yaml`
reject the current convergence operation. Local generation grants no deployment
authorization and does not change the active operation.

### Focused native regression entrypoints

Use these only when changing the named boundary. They run disposable local
containers, not production acceptance. Use already available images, run Podman
outside the filesystem sandbox, and retain the result and cleanup receipts in a
protected caller-selected temporary directory. Do not use these tests to decide
`j2-svpi4mf` capacity or repeat them while awaiting target observation.

- `tests/qualify-recurring-logical-local.py --app-image APP_ID --postgres-image
  POSTGRES_ID --redis-image REDIS_ID --restic /absolute/path/to/restic --output
  /tmp/UNIQUE_OUTPUT` tests logical capture, real dump/upload/full integrity,
  isolated comparison, disposal refusal and probe cleanup after controller loss.
  Image IDs must be immutable; output must not exist. The app image must contain
  the pinned Nautobot/DNS dependencies. The qualifier imports the agreed pilot
  for functional coverage; it does not measure target headroom.
- `tests/qualify_restore_workdir.py --image IMAGE` tests the restore playbook's
  actual `runuser` prefix from an inaccessible working directory. The already
  available disposable image needs `/usr/local/bin/python3`, `runuser`, and the
  Nautobot UID/account expected by that prefix. It publishes no ports, uses no
  network and removes its container on exit. Use it after changes to privilege
  transitions or command working directories.
- `tests/qualify_schedule_promotion.py --image IMAGE --candidate CANDIDATE
  --previous-runtime PREVIOUS --output /tmp/UNIQUE_OUTPUT` tests actual promotion,
  idempotence, active-service/permission refusal, copy-failure rollback and
  refusal to overwrite foreign bytes. Supply a prepared local promotion bundle
  and its matching non-secret previous runtime tree; neither directory is read
  from an evidence-store default. The existing disposable systemd image needs
  SSH/sudo, the `operator` SSH account, and the Nautobot user manager (UID 999,
  GID 985). Output must not exist. The helper exposes SSH only on localhost and
  adapts application/media/filesystem probes; those remain target checks.

Invoke each script with `python3 -B` from the repository root. Promotion invokes
Ansible through `tests/repository/run-with-ansible-local-temp.sh`; the other two
use Podman directly. These manual qualifiers remain separate because they
exercise different failure boundaries; no combined qualification runner is needed.
