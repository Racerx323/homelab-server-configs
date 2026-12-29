# Backblaze B2

This directory governs Backblaze B2 account integration, buckets,
application-key policy, cloud lifecycle settings, and sanitized identities for
`homelab-server-configs`.

Read [docs/B2_ARCHITECTURE.md](docs/B2_ARCHITECTURE.md) before defining a
bucket or key. Use [docs/B2_CONFIGURATION.md](docs/B2_CONFIGURATION.md) for the
first configuration walkthrough. Read [AGENTS.md](AGENTS.md) before changing
this component.

## Ownership

The B2 component owns bucket identity and settings, endpoint records,
application-key policy, provider lifecycle, and cloud-side acceptance. Backup
tools own repository format and backup execution. Each consumer owns its data,
schedule, retention intent, and restore acceptance.

The approved secrets system owns the application key ID and application key.
Git may store the bucket name, bucket ID, endpoint, region, prefix policy,
capability names, and secret references after an operator verifies them.

## Current state

The dedicated private bucket has the reviewed encryption, Object Lock, and
lifecycle settings. The canonical replacement credential passed exact-scope
authentication and the isolated S3 put, readback, delete, and final-absence
transaction. The B2 transport and credential are accepted for the separately
governed Restic repository work. This does not initialize or accept a Restic
repository, backup, or restore. The accepted non-secret provider identity is
recorded in
[manifests/accepted-live-state.yaml](manifests/accepted-live-state.yaml).

Terminal results are indexed in [HISTORY.md](HISTORY.md) and preserved by the
annotated tags listed there. The B2 operation stream is clean. Restic
initialization and the consumer-owned isolated backup/restore verification
remain separate operations.

## Maintenance and recovery

Validate desired state, accepted provider identity and the operation slot
against their [schemas](schemas/). The slot rejects the retired bootstrap
and key-creation definitions. Consult [the capability decision](docs/CAPABILITY_REMEDIATION_DECISION.md)
and [management credential decision](docs/MANAGEMENT_CREDENTIAL_DECISION.md)
before preparing a new key. Verify current scope and consumer access before
retiring an existing credential. Keep the original failures and terminal
tags in [history](HISTORY.md).

The [master rotation](docs/MASTER_KEY_ROTATION.md) and
[S3 compatibility](docs/S3_COMPATIBILITY_PROBE.md) procedures preserve
protected storage and isolated transaction checks. Their v1 launchers
are bound to completed operations. Reuse requires a new definition,
review of the launcher and schema, offline qualification and separate
authorization. Never replay an archived operation.
