# Caddy HA operations

This runbook covers the accepted production operating model. Read-only checks
are copyable. Every publication, service change, failover, or rollback requires
a reviewed operation, exact authorization boundary, and retained evidence.

For a new proxy target, start with
[application onboarding](APPLICATION_ONBOARDING.md#routine-release-sequence).
For the staged publisher and installed tool identities, see the [implementation boundary](APPLICATION_ONBOARDING.md#implementation-boundary).

## Keepalived preflight

Do not run a Keepalived parser against the live pair. This includes
unrelated monitoring work. [Commissioning history](../../Keepalived/docs/keepalived-dual-stack-runbook.md#phase-6-parse-test-keepalived)
explains the inconclusive SIGTERM. Continue to validate Caddy separately.

1. Verify the two SSH identities and admitted boots. Compare each
   installed /etc/keepalived/keepalived.conf SHA-256 to the corresponding
   node_a_keepalived_main or node_b_keepalived_main in
   [accepted artifacts](../manifests/accepted-live-artifacts.tsv).
   Review any operation-specific includes and probes as well.
2. Read keepalived.service ActiveState, MainPID, InvocationID and
   ExecMainStartTimestampMonotonic with systemctl show. Require active
   service, a live PID and the approved arguments from /proc/PID/cmdline.
   The normal invocation is `/usr/sbin/keepalived --dont-fork`.
3. Compare both eth0 VRRP states (100 IPv4 and 101 IPv6) via D-Bus with
   the operation's expected roles and `ip -o addr show dev eth0`.
   Require one dual-stack Master holding exactly the four expected VIPs
   (.55 and .56 with /22, ::55 and ::56 in the fleet ULA with /128)
   and a dual-stack Backup holding none. Verify each address by value.
4. Repeat across the observation window. Stop on missing evidence,
   configuration mismatch, unexpected restart, wrong owner or split
   families. Reconcile any planned transition against its approved
   sequence. These checks do not replace live convergence or recovery.

## Authorities

- [`caddy_plan-v1.1.md`](caddy_plan-v1.1.md) owns architecture and lifecycle
  decisions.
- `Caddy/manifests/accepted-live-artifacts.tsv` owns deployed identities.
- `Caddy/manifests/current-live-state.tsv` owns the accepted semantic baseline.
- `Caddy/manifests/synchronization-protocol-v2.yaml` owns release transport and
  reconciliation.
- [`APPRISE_DELIVERY.md`](APPRISE_DELIVERY.md) owns notification delivery.
- [`APPLICATION_ONBOARDING.md`](APPLICATION_ONBOARDING.md) owns the backend
  inventory and reverse-proxy fragment review contract.

Do not treat a newer repository source hash as installed production. Compare
repository and accepted-live identities through
`Caddy/manifests/runtime-production.tsv`.

## Routine inspection

Use [`QUICK_START.md`](QUICK_START.md) for node, endpoint, synchronization,
timer, and queue checks. Require Node A MASTER with four shared VIPs and Node B
BACKUP with none during normal operation.

## Platform production change gate

For platform installation, certificate repair or HA maintenance, before mutation:

1. select the [independently registered operation](DEPLOYMENT_LIFECYCLE.md#parallel-registration-and-selection)
   in a clean synchronized checkout and exclude concurrent live work on the pair;
2. record the accepted-live and semantic baseline;
3. define one small operation specification against the neutral transaction;
4. run the exact production-path coverage and repository checks;
5. obtain authorization for the reported outer-runner SHA-256; and
6. apply and accept Node B before changing Node A.

The neutral entrypoints are:

```text
Caddy/scripts/apply-serving-health-deployment.sh
Caddy/scripts/run-serving-health-deployment-outer.sh
```

Do not copy or rename them for a new operation. A clean stream rejects live
execution and `--authorization-ready`.

## Normal protocol-v2 publication

[`PROTOCOL_V2_RELEASE_LIFECYCLE.md`](PROTOCOL_V2_RELEASE_LIFECYCLE.md)
documents prepared-release construction, publisher validation, manifest and
marker ownership, managed transfer, finalization, activation, rollback, and
accepted-record reconciliation.

Node A is the normal publisher. The installed interface is:

```text
sudo /usr/local/libexec/publish-release-v2.sh \
  --source PREPARED_RELEASE_DIRECTORY --node-role node-a
```

Use this interface only within an authorized platform operation with reviewed configuration and TLS inputs. Follow the protocol guide above for receiver, finalizer, and reconciler checks.

Do not copy files into `/etc/caddy/current`, create completion markers, invoke a
remote finalizer through an ad hoc SSH command, or edit an immutable release.

## Application backends

Use [`APPLICATION_ONBOARDING.md`](APPLICATION_ONBOARDING.md) for fragment review, primary activation, independent secondary acceptance, and partial recovery. The DNS owner publishes the approved records after route acceptance.

## Emergency Node B publication

Node B may publish only during a separately authorized emergency while it owns
both VRRP families and all four shared VIPs. The installed interface adds
`--emergency`:

```text
sudo /usr/local/libexec/publish-release-v2.sh \
  --source PREPARED_RELEASE_DIRECTORY --node-role node-b --emergency
```

The publisher rejects Node B without coupled MASTER ownership. Emergency
publication retains the same manifest, finalization, reconciliation, evidence,
and rollback rules as normal publication.

## Standby-first maintenance

1. Prove the preferred peer is healthy and owns all four VIPs.
2. Capture service, journal-cursor, endpoint, and ownership baselines.
3. Change one component on Node B.
4. Require repeated healthy service and BACKUP observations on Node B.
5. Change Node A only after Node B acceptance.
6. Require Node A MASTER, Node B BACKUP, dual-stack continuity, and clean
   protocol-v2 residue.

Never restart or reload both nodes together. Planned Keepalived stops require
the accepted maintenance context so notifications do not describe them as
unexpected failures.

## Rollback and status 125

Rollback restores mutations in reverse order and revalidates services,
endpoints, synchronization, and settled ownership. A pre-mutation rejection
uses cleanup only. Status 125 means a mutation occurred and recovery could not
be proven; stop further work and retain all bounded evidence.

## Certificates

### Renew the shared wildcard

The proxy release updates the two HA nodes only. The Apprise sidecar
on svmf has its own key and certificate files. Doppler supplies the
renewal to both procedures. Updating Doppler alone changes no listener.

Track both steps in the same renewal record. Keep their approvals and
acceptance separate.

1. Use the proxy release procedure below. Record the new leaf and expiry
   privately. Verify the served certificate and expiry checker on both nodes.
2. Coordinate the [Apprise sidecar replacement](https://github.com/Racerx323/homelab-notification/blob/main/apprise-api/docs/CONFIGURATION.md#replace-the-apprise-sidecar-certificate)
   with Notification. Use the same approved issuance. Check the backend
   on port 8443 from each proxy with the backend hostname and verify
   the served leaf, ordered chain, expiry and non-sending status response.

Record each outcome independently. If the sidecar still serves the
previous valid certificate, leave its replacement open with its own
deadline. The proxy timer cannot establish backend expiry coverage.
Do not close the shared renewal based on VIP checks alone.

A future single renewal command should coordinate these steps from
the workstation. Validate one issuance, show all targets and their
planned effects, then use the approved release and sidecar procedures.
Keep the service boundaries intact. Stop on an unexpected identity
or failed check. After partial success, recheck served identities
and resume only the outstanding work under applicable authority.
Report both proxies and the sidecar individually. Certificate inventory
repair preserves the existing key and chain and cannot renew them.

### Check the proxy certificates

The accepted daily timer checks `/etc/caddy/current/tls/leaf.pem`.
The reviewed extension requires the updated checker, failure notifier
and service on each proxy. Confirm the installed service uses
`--with-backend` before counting backend coverage. Running the checker
without arguments checks only the local leaf.

The extension checks the local leaf and the certificate served at
`10.1.3.83:8443` independently. It uses `apprise-backend.local.theama.co`
for SNI and hostname verification. Check both journal entries for a
successful result and expected expiry after each renewal. A TLS failure
leaves the backend lifetime unknown. Expiry within 30, 14 or 7 days
triggers the existing [failure queue](APPRISE_DELIVERY.md). Neither
failure changes proxy ownership. Keep the existing proxy-only ingress.

Inspect the timer and local leaf with the following commands.

```bash
systemctl --no-pager --full status caddy-cert-expiry.timer
journalctl -u caddy-cert-expiry.service --since today --no-pager
openssl x509 -in /etc/caddy/current/tls/leaf.pem \
  -noout -subject -issuer -dates
```

For the exposed key transition, never use the inventory repair path.
It preserves the key. Both installed reconcilers now isolate a rejected
key transition. Never select an old release or invoke rollback to the
exposed generation. The archived renewal cannot be replayed. Before renewal, qualify both
recovery branches on the reviewed versions. Verify the surviving peer
can take both DNS and both web VIPs. If a key change fails, keep the
failed node out of service and prove service on its peer. Stop on
uncertain selection or ownership. Never withdraw the healthy peer or
advance to preferred while standby acceptance is incomplete. See
[W-024](../../changes/2026-12-19-caddy-notification-integration/RESULT.md#w-024-renewal-accepted).

The neutral certificate runner selects fresh-key handling only with
the reviewed renewal leaf, issuer and metadata pins. Review the whole
outbound inventory, the installed publisher and the separate recovery
and validator identities. Use the approved renewal review file in
`CADDY_RENEWAL_REVIEW`, with the reviewed public `edge-leaf.json`
beside it. The only key transfer uses a protected pipe over pinned SSH.
Keep private material out of the upload archive and evidence. Require
the accepted publisher and reconciler fixtures for disconnected checks
and pass the verified certificate evidence directory through
`CADDY_CERTIFICATE_QUALIFICATION_ROOT` before authorization.

1. Verify both peers and their DNS and HTTPS coverage. Transfer the
   approved generation to private staging on the publisher. Install
   standby recovery support before publishing one new child.
2. Verify the child, fresh selection, served identities, expiry journal
   and four VIPs before changing preferred recovery support. Promote
   that same child to preferred and repeat acceptance. Verify all
   existing routes, including shared names, from a separate client.
3. On a rejected key transition the candidate reconciler stops Caddy
   on the failed node. Verify the surviving peer and all four VIPs.
   On any other uncertain outcome preserve evidence and inspect both
   nodes. Do not issue another release or restore the old selection.
   Require a separate reviewed repair for an incomplete transition.

Certificate replacement is a new immutable release. Do not overwrite TLS files
inside the active release.

Every prepared release must retain `tls/leaf.pem`, `tls/intermediates.pem`,
`tls/fullchain.pem`, `tls/privkey.pem`, and `tls/certificate-manifest.json`,
including configuration-only releases. The monitored leaf must match the first
certificate in the serving full chain. Keeping only the full chain and private
key leaves Caddy serving but breaks the scheduled expiry check.

Release acceptance must run `caddy-cert-expiry.service` on the selected release
and verify its exit status and cursor-bounded journal on Node B before proceeding
to Node A. An enabled, active timer does not prove its checker succeeds. Include
this service invocation in the reviewed deployment operation; do not use a
diagnostic instruction as authorization for a service transition.

### Deploy expiry monitoring separately

Use the [platform gate](#platform-production-change-gate) with
`expiry-monitoring-only`. Bind `expiry_revision` and
`expiry_manifest_sha256` to the accepted release common to both nodes.
Bind `expiry_inventory_sha256` to the reviewed production artifact table.
Verify the two roles' deployed and source identities before defining the
operation. Register expiry-preflight, expiry-rejection, expiry-accept and
expiry-pair in successor coverage. Keep credential work in another window.

Use the current serving health profile and the exact installation regression
on the host and in the Python-enabled Debian validation image. The regression
uses the accepted Git revisions for the predecessors. Make those objects
available in the checkout. Offline tests exercise file replacement, recovery
and ordering. Verify the actual systemd, TLS and HA results during rollout.

Allow 30 attended minutes, reserving ten for recovery. Start away from
the daily timer and other changes. Verify peer health and both VIP families.
Admit both nodes before installing the notifier, checker and service on B.
Verify the loaded command and failure route after daemon reload. Invoke the
unit once and compare both journal expiry dates with the approved leaf.
Include existing automatic failure alerts in authorization. Advance only
after B passes. Repeat on A and check B again. Leave the timer, Caddy,
Keepalived, certificate files and published routes unchanged.

Stop on drift or missing evidence. On a verified installation defect,
restore the affected node's files from verified backups while continuity
holds. Preserve a genuine certificate warning and reconcile uncertain
state before touching anything else. Inspect retained staging on failure.
After acceptance reconcile both inventories and accepted bootstrap pins.
Check the next scheduled results and verify persistence after an approved
reboot.

### Prepare the fleet certificate chain

Use this procedure for first installation and renewal. The
[fleet manifest](../manifests/deployment.yaml) identifies the Doppler
source. Each service owns its transfer, permissions and activation.

1. Under public inspection authority, read only `CADDY_TLS_CERT_PEM`
   and `CADDY_TLS_CA_BUNDLE_PEM` in memory. Require one leaf and
   certificate-only PEM input. Match the leaf SHA-256 fingerprint
   against the independently approved issuance. For renewal, use the
   approved new identity even when the installed leaf differs.
2. Starting at the leaf, identify each issuer by name and verify the
   child's signature with that issuer. Require one unambiguous path.
   Stop on duplicate, unrelated or unexplained certificates. A matching
   subject and issuer alone cannot identify a trusted root.
3. A supplier bundle can include a root. Exclude a terminal self-signed
   root after verifying its signature and matching its certificate to
   an independently trusted anchor. Never grant trust from the bundle
   itself. If the root is absent, verify the path against existing trust.
   Do not drop an intermediate by position or assume a fixed count.
4. Keep only the ordered issuing intermediates in `intermediates.pem`.
   Build `fullchain.pem` from `leaf.pem` followed by those intermediates.
   For each approved service name, check the serving chain against the
   system trust store using the intermediates as untrusted input.

   ```sh
   openssl verify -purpose sslserver -verify_hostname "$name" -untrusted intermediates.pem leaf.pem
   openssl x509 -in leaf.pem -checkend 86400 -noout
   ```

   The release minimum is one day. The 30, 14 and 7 day warnings still
   apply. A release check does not clear a renewal warning.
   Review any failure before key retrieval. Record the failing step,
   certificate position and sanitized result. Keep fingerprints private.
5. With separate key authority, verify the service key matches the leaf
   and repeat chain and identity checks at the destination. Preserve
   the complete Caddy release inventory and immutable release process.

### Certificate-inventory repair qualification

No certificate repair is currently defined. For a future repair, define and
qualify one operation in
[`serving-health-operation.yaml`](../manifests/serving-health-operation.yaml).
Populate the empty release recipe with freshly verified identities. The recipe pins the current and retained TLS-source manifests and checks
that the serving full chain and private key are unchanged before copying the
three missing files. It does not retrieve TLS secrets to the workstation.

Run the `certificate-release` container profile, retain its evidence outside
workstation `/tmp`, then set `CADDY_CERTIFICATE_QUALIFICATION_ROOT` to the retained
`certificate-release` directory when running
`tests/deployable-successor-policy.sh --authorization-ready`. Qualification
checks the current source graph and raw results; definition checks alone do not
permit deployment. The live command, from the repository root, is:

```bash
/bin/bash Caddy/scripts/run-serving-health-deployment-outer.sh
```

Bind live authorization to that runner's exact SHA-256 after qualification.
The operation verifies workstation IPv4/IPv6 connectivity before remote changes,
accepts Node B before changing Node A's installed publisher or serving release,
and checks for ownership transitions in cursor-bounded journals. A rollback
restores the previous serving release and publisher scripts, but the old release
still has the known missing-leaf defect. Status 125 means recovery was not proven;
retain the evidence and do not repeat the mutation command.

## Synchronization and release retention

```bash
sudo /usr/local/libexec/validate-sync-health.sh
systemctl --no-pager --full status \
  caddy-lsyncd.service caddy-sync-reconcile.path
journalctl -u caddy-lsyncd.service \
  -u caddy-sync-reconcile.service --since today --no-pager
```

Inspect complete incoming, outbound, and quarantine inventories before service
control. Preserve active releases, their ancestors required by policy, queue
records, and failure evidence. Remove only exact validated, unreferenced state
through a reviewed transaction. Exclude /etc/caddy-retired-config
from selection, replication and rollback. It retains configuration
without TLS material. Compare parent identifiers in release metadata
without attempting to restore the revoked parent.

## Authentication acceptance after proxy changes

For a new authenticated web interface, or a change to authentication, upstream
transport, or proxy health policy, include the
[onboarding authentication gate](APPLICATION_ONBOARDING.md#authentication-rejection-and-retry-gate)
in the reviewed acceptance sequence. Validate incorrect-password rejection,
immediate allowed retry, successful login, and continued service to other
clients over both families. Do not replay login POSTs automatically or treat
expected authentication rejection as backend unavailability.

Both nodes retain the accepted Pi-hole transport and health fix. Use
[the governing authentication contract](caddy_plan-v1.1.md#authentication-availability-contract)
and [Pi-hole login validation](APPLICATION_ONBOARDING.md#pi-hole-login-validation)
for current policy and validation. Current manifests record deployed identities;
[HISTORY.md](../HISTORY.md) indexes the accepted rollout and its archive. The
completed migration has no pending deployment or rollback operation.
