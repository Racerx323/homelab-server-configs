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

## Selecting an operation

Check the [operation slot](../manifests/operation.yaml) before preparing
a change. A clean slot authorizes no execution. Follow the
[convergence procedure](../docs/OPERATIONS.md#retained-host-baseline-convergence-and-acceptance)
for read-only verification and the [roadmap](../docs/ROADMAP.md) for open
acceptance checks. The [Restic fixture](../tests/fixtures/restic-initialization-operation.yaml)
cannot authorize initialization or establish current repository absence.

## Historical host-baseline implementation

`playbooks/host-baseline.yaml` and `scripts/run-host-baseline.sh` remain reusable
historical implementation paths. They do not match the current operation and
must not be used to retry v3. A drift finding requires a reviewed definition of
only the exact correction. The convergence path has no mutation or rollback
sequence.

## Storage and recovery

Use the [storage decision](../docs/OPERATIONS.md#nautobot-storage-remediation-decision)
for diagnosis and [host-storage](../../host-storage/README.md) for new transport
changes. Keep the apply-time rollback tasks paired with the baseline playbook.
The old standalone rollback assumed the exact pre-v3 service and package state.
Never run it against a current deployment.

## Inactive runtime preparation

`render-runtime.py` renders the desired-state Quadlets locally; see
[operator procedures](../docs/OPERATIONS.md) for reviewed inputs, configuration
and workload contracts. `run-runtime.py` and `playbooks/deploy-runtime.yaml`
require a matching reviewed runtime operation. Local generation grants no deployment
authorization and does not change the active operation.

For migration continuation, bind both runners and the version 2 input
manifest together. Each module supplies its source hash and the app and
migration names for progress checks. Verify those names against Django
before adopting new modules. Reject ambiguous mappings. Preserve the
separate applied ledger and any existing sealed inputs.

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
