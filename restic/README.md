# Restic

This directory owns reusable Restic configuration, policy, validation,
scripts, templates, schemas, and sanitized metadata for
`homelab-server-configs`.

Read [docs/RESTIC_ARCHITECTURE.md](docs/RESTIC_ARCHITECTURE.md) before adding a
consumer or live operation. Use
[docs/READ_ONLY_PREFLIGHT.md](docs/READ_ONLY_PREFLIGHT.md) to resolve and verify
an existing repository without creating cache or lock objects. Read
[AGENTS.md](AGENTS.md) before changing files in this directory.

The [Backblaze B2 component](../backblaze-b2/README.md) has accepted the
provider bucket, application-key scope, and S3 object transaction for Restic
transport. Use the [initialization contract](docs/REPOSITORY_INITIALIZATION.md)
only for a new repository after a fresh absence check. Never replay the
historical Nautobot fixture or infer absence from its preflight.

## Ownership

Restic owns the shared backup transport and recovery rules. Each consumer owns
its backup contents, schedule, operation manifest, acceptance decision, and
history. For example, Nautobot keeps its active operation in
`Nautobot/manifests/operation.yaml` and references the shared Restic
architecture.

The Backblaze B2 component owns bucket and application-key configuration. The
approved secrets system stores repository passwords and application-key
values. Git stores reviewed non-secret definitions and sanitized evidence
manifests.

## Layout

The [initialization helper](scripts/initialize-repository.py) records intent
before mutation. The [canary producer](scripts/canary-backup.py) and
[canary restore](scripts/restore-canary.py) exercise isolated repository
access. A canary cannot establish application recoverability.

## Restic configuration boundary

Restic accepts the repository through `RESTIC_REPOSITORY` or
`RESTIC_REPOSITORY_FILE`. Supply the repository password through
`RESTIC_PASSWORD_FILE` or an approved password command. S3-compatible Backblaze
B2 access uses `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` at execution
time. Store none of those secret values in this repository.

Set `RESTIC_CACHE_DIR` to an owned path outside Git for automated jobs. Restic
otherwise follows the user's cache directory and keeps persistent cache data.

## Application payload producer

Use the [application producer](scripts/application-backup.py) with the
[Nautobot capture contract](../Nautobot/docs/OPERATIONS.md#application-backup-producer).
The [restore helper](scripts/application-restore.py) retrieves the six files
for one full snapshot ID into new staging. Follow the
[consumer recovery procedure](../Nautobot/docs/OPERATIONS.md#on-demand-isolated-restore)
for independent acceptance. Keep retention and repair separately authorized.
