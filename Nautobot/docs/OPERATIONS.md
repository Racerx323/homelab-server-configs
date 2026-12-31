# Nautobot operator procedures

Use the [roadmap](ROADMAP.md) for the current task, the [deployment plan](NAUTOBOT_DEPLOYMENT_PLAN.md)
for acceptance criteria, and [HISTORY](../HISTORY.md) for completed changes and recovery evidence.
The [Ansible guide](../ansible/README.md) covers implementation and offline qualification.

## Review a single execution candidate

For a fresh installation or a new stage, use the same reviewed checkout
for preparation and execution. The following launchers under
`Nautobot/ansible/scripts/` support `show-request` wherever their
`show-hash` mode is available.

| Launcher | Scope |
| --- | --- |
| `run-restic-repository-preflight.py` | Read-only absence check |
| `run-restic-initialization.py` | One repository initialization after accepted absence proof |
| `run-weekly-sender.py` | Coordinated inactive password and two edge verifiers |
| `run-runtime.py` | One selected runtime stage |
| `run-startup.py` | Application startup with the reviewed specification path after the mode |

Run from the repository root. Keep the pending JSON in private storage.
Review the target, exact argument list, allowed effects and corrections,
acceptance, expiry and recovery together. The draft identifies a candidate.
It neither grants permission nor certifies readiness. A single explicit reply
bound to that exact proposal suffices for the stage. Record the decision
separately. Pass the retained `execution_argv` as individual arguments from
the same root after checking approval. Never evaluate it as shell text,
pipe preparation into execution or regenerate the digest at execution time.

The launcher independently checks current inputs and stage restrictions.
Stop on drift. Reconcile any partial effects before correcting sources.
Qualify a changed bundle and obtain a fresh decision for that stage.
Existing `show-hash` and `execute` contracts remain available. Preserve
previously sealed commands, credential boundaries and recovery procedures.

## Application upgrades

1. **Discover updates.** Verify the running images and identify available releases
   or changed digests.
2. **Assess declared compatibility.** Evaluate Nautobot alone, DNS Models alone,
   and both together when those choices are available. Check the applicable
   core, plugin and Python requirements and the required ARM64 artifacts. Assess
   PostgreSQL and Redis separately against their configured release lines and
   ARM64 artifacts. Give each choice one result and the evidence behind it:

   - **Declared compatible** — All applicable checks have evidence and pass.
     The candidate can proceed to local qualification.
   - **Declared incompatible** — At least one verified requirement fails.
     Name the conflict so the operator can select a different combination.
   - **Manual review needed** — No conflict has been established, but evidence
     needed for a decision is missing, ambiguous or unavailable. Identify what
     needs verification, such as a registry lookup that failed.

3. **Notify.** Include the compatibility results in the fleet Apprise alert alongside
   installed and available versions, release notes and upgrade instructions.
4. **Review and decide.** Use the alert to defer a candidate or select it for
   qualification. Review the [pinned artifacts](../manifests/desired-state.yaml),
   upstream migration and breaking-change notes, and any unresolved compatibility
   questions. For a Nautobot or plugin change,
   rebuild the custom image. Qualify migrations, startup and recovery on a
   disposable copy. Before approving the release, review when to roll back,
   which commands restore the previous release, and whether the database must
   also be restored. Defer the release or approve the exact versions, commands,
   maintenance window and rollback procedure.
5. **Create the recovery checkpoint automatically.** The approved production
   upgrade must perform this step on every run. Leave the normal timers
   unchanged and exclude concurrent backup or maintenance runs. Block new
   writes, drain active Jobs and stop writers. Capture the database and media
   together in the private, per-attempt staging directory. Run the producer
   in capture-only mode. Check the dump format and table of contents, all
   six file hashes, logical reference and predecessor image identities.
   Pin the capture receipt digest. Keep the configured capture deadline
   within the forward window. Abort on insufficient recovery time.
   Do not publish this checkpoint to the recurring repository or run its
   full read while writers wait. The shared preparation still stages
   credentials and checks the local Restic version. Verify secret cleanup.
   Never allow the scheduled recovery guard to reopen writers during migration.
6. **Upgrade under the same write restriction.** If capture or verification
   fails, abort before mutation and verify the unchanged release resumes.
   Otherwise record the migration boundary before invoking the first command
   that could change persistent state. Apply the rehearsed release.
7. **Validate before reopening.** Verify PostgreSQL, Redis, web, worker and
   scheduler health, login, inventory, DNS Models, media and controlled Job
   execution. Isolate ordinary traffic and queued work during these checks.
8. **Recover or accept.** On failure before persistent changes, restore the
   previous images and configuration and verify the original data. Once
   migration may have started, keep writers stopped and restore the pinned
   database and media with the previous images and configuration. Reconcile
   queues and any side effects before repeating step 7. If recovery cannot
   be verified, keep writes blocked and escalate. Record the failed upgrade
   separately from recovery. Reopen only the verified release. After reopening,
   reconcile any new writes before considering a destructive restore.
   After candidate acceptance verify a normal backup with the new version
   and image metadata, remote integrity and the expected logical reference.
   Use the next scheduled cycle or a separately authorized
   [additional backup](#additional-backup-after-a-successful-cycle).
   Keep the local point until recovery is verified or the new backup and
   required isolated restore pass. Retire it only under cleanup authority.
   No failed attempt should create a new recurring snapshot.

For a local discovery preview, run from the repository root:

```sh
/usr/bin/python3 -IB Nautobot/ansible/scripts/check-releases.py --manifests Nautobot/manifests --preview
```

Preview uses the repository baseline. The weekly user service also verifies the
running containers on j2-svpi4mf before sending.

### Attended production release

Keep the current release serving until the proposed update passes
qualification and Aaron approves the exact bundle. Use the
[workstation launcher](../ansible/scripts/run-release.py) from the server
repository. The production path supports only this directory-only pilot.
A new media object, a nonempty queue or an unexpected device requires review.

1. Prepare a new bundle under a private absolute directory. Supply the
   reviewed trial directory for this candidate with its independent recovery receipts
   and pin preview. Use timezone-aware start and end times three to four
   hours apart. Allow at least 150 minutes at dispatch and keep clear of
   backup, freshness and release discovery. Reserve the last hour for recovery.
   Keep the manifest digest in private review storage. The accepted
   capture helper must match the rehearsed source at build and verification.
   On mismatch, review installation and recovery under backup maintenance.
   Preserve accepted hashes until installation and readback pass.
2. Review the target, plan, source, proposal, backup and discovery metadata,
   archive, timer boundaries and recovery branches together. Compare the
   bundle with the independently reviewed digest. Check the protected
   administrator credential provider and the responder's availability.
   A preview or passing check grants no live authority.
3. Bind Aaron's explicit approval to one private decision file. Include
   `manifest_sha256`, `token`, `host` set to `j2-svpi4mf`, `approved` set to
   true and `action` set to `attended production upgrade and conditional recovery`.
   Run the last command once. Stay connected and reachable through readback.
   A failed launch consumes the attempt. Never resend it after a disconnect.

```bash
python3 -B Nautobot/ansible/scripts/run-release.py "$bundle" --prepare "$trial_evidence" "$start" "$end" >"$private_review"
python3 -B Nautobot/ansible/scripts/run-release.py "$bundle" --check "$private_review"
# After approval only
python3 -B Nautobot/ansible/scripts/run-release.py "$bundle" --decision "$decision"
```

```mermaid
flowchart TD
    A[Admit and monitor] --> B[Stop writers then block starts]
    B --> C{Fresh local checkpoint verified?}
    C -->|No| D[Verify unchanged predecessor]
    C -->|Yes| E[Migrate and test with private broker]
    E -->|Pass| F[Verify pins and open candidate]
    E -->|Fail| G[Restore exact checkpoint and verify predecessor]
    D --> H[Resume verified predecessor]
    G --> H
    G -->|Recovery uncertain| I[Keep writers blocked]
    F --> J[Verify serving state and refresh discovery]
```

The launcher stages with Ansible. A node-local service holds the backup
and recovery locks. The host monitor follows PostgreSQL and Redis through
the planned writer stops. Forward transitions require a fresh sample and
controller response. Keep the generated Podman stop handler loaded.
Stop the scheduler first. Verify an inactive, successful unit, zero
process IDs and no matching Podman container before stopping web.
Apply the same check to web, drain Jobs and stop the worker. Only then
mask all three units. Masking an active Quadlet removes its stop handler.
Check the service masks, stopped writers, closed
listeners, idle broker and database clients before migration. The release
probe uses the actual database, a loopback broker, temporary media and
no published ports. Only the controlled worker runs during validation.
The scheduler starts with normal service after the opening boundary.

Check the adjacent private attempt directory and the node's
`protection/staging/nautobot-recurring.<token>` under the service home.
For capture failures check `application-capture-result.json` and any
`capture-failure.json` alongside controller output. Match the checkpoint
and recovery receipts by `checkpoint_id`. In a section failure inspect
`native_first_to_last` for the original command status and any later
cleanup failures. Keep the output bound on the pipes. A process-wide
file limit can prevent Podman from updating its own database. Compare
the installed helper against the approved runtime before relying on
this behavior. A checkout change alone leaves installed commands unchanged.

For a failed application probe, inspect the private `probe_<mode>.json`
on the node and the corresponding receipt in controller `stdout`.
Check the last command marker, container status or timeout, elapsed
seconds, truncation and redacted output tails. Treat them as sensitive.
Read `stderr` for separate launcher and cleanup exceptions. A missing
receipt leaves the cause open. Never repeat the attempt to collect it.
A recovered predecessor still means the upgrade failed.

On interruption verify the admitted boot, service unit, masks, helpers,
checkpoint, database names and latest durable phase before intervening.
If a stop fails, leave later writers alone. Before checkpointing, the
launcher can clear a failed unit only for the recorded stop of the same
invocation with zero main and control PIDs and no matching container.
Verify the unchanged predecessor and resume stopped services. A stale
container, changed identity or partial mask requires manual reconciliation.
Never remove masks on uncertain recovery. A failed migration preserves
the failed database beside the restored one. Retain the originals and
receipts through recovery review. After `opening`, reconcile new writes
and correct serving or discovery failures without automatic restore.
Verify public HTTPS health and login after internal readiness. Caddy
requires two successful probes at 30-second intervals to return a failed
upstream to service. Record any 503 and the time of the first confirmed
200. If service remains unavailable, check both backend paths and Caddy
before deciding on corrections. Keep new writes intact.

### Release records and replacement hosts

1. Match both installed discovery files to the backup metadata. Compare
   the accepted runtime hashes with an independent readback. Keep the
   deployed bytes in private evidence. The repository YAML uses different
   indentation and the public image record omits the private trial digest.
2. Reconcile the desired state and schema, Containerfile, wheel lock,
   ARM64 build inputs, image qualification result and runtime reference.
   Record the serving versions and migration count in
   [accepted state](../manifests/accepted-live-state.yaml). Keep original
   startup and restore records tied to their own releases. The static
   qualification flags describe the build before activation.
3. Run `python3 -B Nautobot/ansible/scripts/validate-contracts.py` from
   the repository root. Include `--deployed-image` with the independently
   verified private `qualified-image.json` to check its exact digest and
   public fields. Compare the active image ID and archive digest and size
   before relying on the retained OCI archive.
4. Before loading or rendering on a replacement host, verify an annotated
   tag containing the matching `manifests/image-qualification-result.json`.
   Bind its tag, peeled commit and result digest in `qualified-image.json`
   as `terminal_tag`, `terminal_commit` and `terminal_evidence_sha256`.
   Recheck the image loader and runtime renderer against that archive.
   Stop if the tag is missing or belongs to a different image. Preserve
   the old bootstrap tag for historical verification only.
5. Verify the first scheduled upload, logical reference, repository
   integrity and freshness. Retain the local checkpoint until the
   [isolated restore](#on-demand-isolated-restore) passes. Retire staging
   and failed databases only under separate authority. A reminder starts
   no operation and grants no authority.

For an isolated migration diagnosis, check the file size limit inherited
by the application. Keep output bounds on the capture pipes. An inherited
process limit also applies to Django's static files and Podman's database.

Use the [local release check](../tests/qualify-workload-local.py) with
`--release-check`, the reviewed inventory and immutable workstation images.
For W-042 recovery qualification, include `--checkpoint-restic` with the
absolute path to a reviewed local Restic binary. Use disposable data only.
This path checks the binary version and runs the producer in capture-only
mode. The [workstation adapter](../tests/release_capture_local.py) maps
host paths, service state and credentials to private scratch and an
internal Podman network. It exercises the section commands, dump validator
and database restore. It cannot prove host admission or service reopening.

Check that changed media blocks restore, the candidate passes its probes,
and a deliberate rejection before reopening triggers recovery. Match
the checkpoint ID in both receipts. Confirm the preserved candidate,
predecessor data, empty queues and cleanup. Treat any other exception
as a failed rehearsal. The default direct dump check does not cover
this handoff.

For a separate diagnosis, only with specific authorization for the
transfer, supply `--checkpoint-sha256` from the retained checkpoint receipt
and stream the corresponding custom dump on standard input. Keep the
stream out of files and logs. The diagnostic compares the old file limit
and corrected path using a disposable internal network, temporary
PostgreSQL storage and fresh credentials. Check logical restoration,
the original failure receipt and removal of all helpers and the network.
Keep target service activation and public readback separate.

For local shutdown qualification use the immutable workstation predecessor
image and a local image providing `sleep`. The test uses user Quadlets,
Celery Beat with an in-memory broker and no container network. It checks
masking, a clean stop, blocked restart, failed stop and recovery.

```bash
python3 -B Nautobot/tests/release_stop_local.py "$predecessor_id" "$sleep_image_id"
```

### Interpreting the repository checker

The three application roles share one image. Read the combined choice
separately from either single change. A plugin can require a newer core
while the installed plugin excludes that same core. A rebuild changes
an artifact under the same version and still needs qualification.

The checker compares the core Python declaration with the image runtime
and checks the hash and embedded requirements of the DNS Models wheel.
It reads wheels in memory from files.pythonhosted.org without installing
them. Additional plugin dependencies need review against the base image.
For PostgreSQL and Redis a match covers only Linux ARM64 and the tracked
release line. Verify migrations, storage, queues and restore separately.

Check the service journal for full identities and failed lookups. If
discovery is incomplete with no known update, the check fails without
clearing reminder history. Known updates still appear alongside lookup
gaps. Resolve missing evidence before selection. A changed result can
trigger a new combined alert within six days. The first successful alert
after replacing an older artifact-only key establishes the new baseline.
Preserve the state file during replacement.

## Weekly checker transport

Keep the weekly checker on hold for new installations and replacements
until the notification owner confirms a restricted HTTPS proxy on port 443,
the saved Apprise route, backend protection and access controls. Preserve
authentication. Stop if the proxy needs credentials the checker cannot
supply. Never put credentials in the URL. Review DNS, the system CA trust
chain and certificate renewal with the owners. Do not expose the API
directly or use an HTTP redirect to upgrade a POST.

Use the approved `apprise.local.theama.co` endpoint. Before a fresh
installation or replacement, provision a unique random password for
`nautobot-weekly` through an approved private channel. Use 24 to 72
printable non-space ASCII bytes with at most one trailing LF. Keep the
source at `/etc/nautobot-release/apprise-password` as root:nautobot 0640
inside a root:nautobot 0750 directory. Confirm group access is limited
to the intended service. Do not place this directory in a container
mount, bundle or environment file. The playbook checks metadata only.
The [weekly unit](../ansible/templates/release-check/nautobot-release-check.service)
loads the file into its private credential directory. The checker rejects
unsafe copies before release discovery and excludes the password from
preview, reminder state and upstream queries.

Coordinate [edge verifier installation](../../Caddy/docs/APPLICATION_ONBOARDING.md#apprise-weekly-sender)
before the first run. For rotation, pause scheduled delivery under the
approved procedure, confirm no active checker, replace both edge verifiers
and the sender file, then verify the required test delivery before
resuming. Hold on disagreement. Never fall back to an old revoked password.

Run `/usr/bin/python3 -IB Nautobot/ansible/scripts/check-releases.py --check-endpoint`
from the repository root. This checks syntax offline. Preview skips delivery.
Include the checker, manifests and units in the reviewed bundle. The
commissioning playbook expects scripts, templates and manifests beside
playbooks and refuses existing installations or delivery state.

The weekly checker connects directly to the approved HTTPS endpoint.
It retries temporary DNS failures, connection errors and timeouts only
while establishing the connection. Allow at most four connection attempts
15 minutes apart. Certificate validation errors stop immediately. Once
the POST starts, any exception, redirect or non-200 response ends this
check without changing the previous reminder record. The proxy must not
retry a POST either. A failed check does not prove the alert was lost.

For a rejection, correct the authorization or route before the next
approved send. For an uncertain result, reconcile the journal with
Apprise and destination evidence before any manual rerun. Do not mark
the alert delivered without evidence. The next scheduled check is
independent. This change does not affect recurring protection.

For an existing installation compare the script, service, timer and both manifests with the five inputs in the commissioning playbook. Preserve matching files. For the [December baseline](ROADMAP.md#weekly-sender-readiness) the replacement set is the checker and its service only. Revalidate the private baseline and exact candidate before mutation. Stop for unexpected drift, unresolved DNS, or a timer about to fire. Never repeat inactive staging when the credential pair exists.

Before replacement, check the loaded weekly service on the Nautobot
user manager under approved metadata scope. Inspect the typed
`org.freedesktop.systemd1.Service` property `LoadCredential` on the
loaded unit using the user bus. Compare the array count and expected
name and source path privately. Record only the count and match verdict.
A nonempty text rendering from `systemctl show` can represent an empty
array. Stop on any unexplained binding. Verify the new binding again
after reload. Never read credential contents for this check.

Use the [replacement playbook](../ansible/playbooks/replace-release-check.yaml) against the accepted W-030 edge after separate operation review. Bind weekly_before to the six private SHA-256 values in playbook order (checker, service, timer, desired state, qualified image, last.json), weekly_after to the two reviewed replacements, weekly_boot to the admitted boot and weekly_deadline to the approved Unix deadline. Set weekly_admission to approved-replacement only inside the authorized window after checking the next trigger, DNS, TLS, safe parent directories and backups. Verify the effective systemd unit and no concurrent runs. The play stops the enabled timer and leaves it paused on success or after a failed update. Inspect any interrupted operation before recovery. Require the operator to confirm the installed pair, loaded credential, state and next calendar occurrence before the required delivery test and authorized timer start. Persistent timers can catch up immediately. Confirm the previous hashes and empty binding after recovery. Keep the backup through acceptance.

For replacement, use a separately reviewed maintenance operation. Preserve
the previous files, timer settings and delivery state. Verify no run is
active before pausing the timer. Replace only reviewed inputs. Never clear
state to force a message or rerun the fresh installer over an existing unit.
After the approved replacement require exactly one matching typed credential binding. Confirm unchanged timer, manifests and reminder state before the controlled run. On failure stop the timer, preserve possible delivery and restore only the saved script and unit under approved recovery. Reload the user manager and verify previous bindings and timer state. Keep dispatch paused if a retry could duplicate a submission or restore an unauthorized route. Never rewind delivery history.

Use the approved host change and standing authority for required tests on the existing route. Verify DNS and TLS as the service
user, then confirm HTTP 200, journal and reminder state, receipt on email,
Discord and Pushover, and the next enabled timer run. A quiet check does
not prove delivery. On failure retain the journal, stop promotion and
correct the route or trust chain. Restore only an approved secure baseline.
If none exists, keep the affected timer paused under the recovery plan and
arrange manual release reviews until delivery is verified.

### Attended replacement of the weekly sender

W-030 retained the weekly verifier. Only the admitted source addresses can POST to the exact /notify/apprise path. Caddy strips sender authorization and authenticates separately to the backend. Never use a worker password for Nautobot.

1. From the server repository use `python3 -IB Nautobot/ansible/scripts/weekly-replacement.py "$record" "$reviewed_sha256"` for inspection. Use the private reviewed weekly.json and independent review digest. Verify the launcher against that record before use. The record binds the source revision, working files, controller, six predecessors and two replacements. A successful inspection ends before backups.
2. Aaron attends one 30-minute attempt on j2-svpi4mf. Record start and deadline at approval. Check both serving routes, guard, user DNS and TLS, expected 403 for denied requests, journal cursor, idle service, effective paths and no timer trigger in the window. Capture the current boot and require continuity. Stop for drift. Invoke the same command once with `--approved-until "$deadline"` in Unix seconds. Preserve the attempt marker even on failure. Reserve the final ten minutes for reconciliation and recovery.
3. With the timer paused confirm both installed hashes, sole credential binding, original boot and unchanged state. As root use the same user bus as the play. Run once only within the approved stage.

   ```sh
   XDG_RUNTIME_DIR=/run/user/999 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/999/bus \
     runuser -u nautobot -- systemd-run --user --wait --pipe --collect \
     --unit=nautobot-weekly-acceptance -p UMask=0077 -p RuntimeMaxSec=90 \
     -p LoadCredential=apprise-password:/etc/nautobot-release/apprise-password \
     /usr/bin/python3 -IB /usr/local/libexec/nautobot-release/check-releases.py --delivery-check
   ```

4. Correlate the bounded journal and backend response with Aaron's receipt of TEST W-015 on Discord, Pushover and email. Verify no history change or missed trigger. Only then start nautobot-release-check.timer through the same user manager. Verify enabled, active, expected Monday occurrence and idle service. Retain backups and disposition.
5. Stop on interruption, missing receipt or uncertain submission. Never repeat the test. Inspect boot, both file pairs, delivery state and unit status before intervention. The play restores on protected update failure. For a confirmed bad installation after the play, with unchanged boot, idle units, unchanged history and verified old or new files only, restore the two verified backups with original root ownership and 0644 mode, reload the user manager and check all six predecessors and empty binding. Keep the timer paused after failure. It remains enabled across restart, so reconcile before any reboot. Never resume HTTP automatically. Escalate unknown state to Aaron immediately.

### Stage the inactive weekly password

Keep the running checker and its timer unchanged. Use a separate
credential stage before installation. The fresh installer only checks
metadata and cannot replace an existing checker.

1. From the reviewed checkout, use the [sender launcher](../ansible/scripts/run-weekly-sender.py)
   with `show-request` as described in [candidate review](#review-a-single-execution-candidate).
   Keep the draft private. Review the source revision, both edge preflights,
   the clean Nautobot operation and the defined weekly-only Caddy operation.
   The digest covers both runners, the transaction, the owner helper,
   desired state, operation files, [sender](../ansible/scripts/weekly_sender.py)
   and [credential helper](../../Caddy/scripts/weekly_credential.py).
   An inactive edge definition blocks execution.
2. Verify private SSH and sudo transport without payload recording.
   Require explicit authority for the sender and both proxy stages
   before using the retained `stage-pair` argument list. It binds the
   sender bundle and exact Caddy outer runner. The earlier sender-only
   command is retired. Confirm HA roles, capacity and absence of a loaded
   import separately. Never copy verifier data into arguments or evidence.
3. The controller starts the [edge runner](../../Caddy/docs/APPLICATION_ONBOARDING.md#stage-the-inactive-weekly-verifier)
   and waits for both preflights before contacting j2-svpi4mf. The sender
   creates the password exclusively, verifies service read access and
   returns only matching verifier lines over authenticated SSH. The
   controller closes both writers before signalling success. Both edges
   repeat admission before consuming the lines and staging Node A then
   Node B. Confirm the checker and timer are unchanged. Never point the
   checker directly at the group-readable file.
4. On failure record the last confirmed step and path metadata. Stop
   if a file already exists or transfer is uncertain. Verify partial
   files privately before separate continuation. Never regenerate
   automatically. Leave unrelated files and existing credentials alone.

## Browser access

From an allowed client, open `https://nautobot.local.theama.co/` using ordinary
DNS and the browser’s certificate checks. For the administrator account, use
`admin`. The credential used for the controller check is in Doppler project
`homelab-dev`, config `prd_nautobot`, key `NAUTOBOT_INITIAL_ADMIN_PASSWORD`.
Keep the value out of chat and diagnostic output. Verify the authenticated home
page shows the expected account, then sign out. For a failed login, record
whether the client failed at name resolution, TLS, form submission or session
creation, along with the time and displayed error.

## Change and recovery inputs

Use the [accepted state](../manifests/accepted-live-state.yaml) to identify the
installed services, protection schedule and recovery references. Before making a
change, check the [operation slot](../manifests/operation.yaml), confirm the
hostname and SSH host key, compare the current configuration with the reviewed
inputs, and capture the current boot ID at admission. Stop if the host reboots
during the operation outside an approved reboot stage. Execute only the reviewed
bundle and retain the outcome, including partial changes and cleanup failures.
Use the [stage contract](NAUTOBOT_DEPLOYMENT_PLAN.md#execution-stages) for
authorization. A failed check calls for diagnosis within the approved stage.
Preserve independent backup protection while resolving a workload failure.

Keep secret values in Doppler. Supply protected recovery or ownership inputs by
explicit path and verified content identity. Preserve the independent logical
reference for a selected snapshot and the original ownership receipt if retained
objects will be changed. A checksum alone cannot reconstruct either input.

## Workload and persistence qualification

### Repository inventory import

Use a pinned inventory revision. Enumerate each environment’s host membership,
combine group memberships by host key and compare the management FQDN and
declared group and host facts. Review conflicting or missing facts before
mapping them. Read back matching Devices and VMs and applicable role, status,
location and type choices. Record approved mappings and unresolved fields.
Use the scoped import, repeat and export criteria in the deployment plan.
Six columns map
to native attributes or relations: name, location, role, status, manufacturer
and device type. The Device JSON custom field `repository_inventory` stores
inventory key, management FQDN, board revision, groups, functions, components,
OS distribution, OS release and installed RAM in MiB (a JSON integer). All 15 columns are read back from the database.
The production entrypoint creates the reviewed reference objects and custom field together with the devices in one atomic transaction. It refuses a collision with any proposed new reference. Retain
the first import's key-to-UUID receipt for the read-only repeat.

### Pilot workload profile and observation

Use a normal inventory task and a scheduled backup to measure their separate
effects on the deployment host. The [historical workload comparison](ROADMAP.md#historical-synthetic-workload-comparison)
records what the earlier synthetic trials covered.

### Compare membership before cutover

Use [inventory_membership.py](../ansible/scripts/inventory_membership.py)
in the Nautobot shell to obtain snapshot() in a read-only transaction.
Pass only its JSON array on stdin to the same script on the controller,
with the verified server inventory import result path as its argument.
It checks UUIDs, keys and names against the receipt and compares group
targets with production YAML. Investigate any discrepancy before using
the report. Keep connection variables and component selection in Git.

### Retire synthetic inventory

Use the reviewed retained dataset and ownership receipt from the failed
replacement, plus the accepted real inventory export. Verify all input
identities independently. Check host identity, service and backup health,
recent recoverable snapshot and absence of concurrent changes. Stop on
a backup conflict, unknown relationship or mismatch.

Use the workload adapter's retirement operation in one attended database
transaction. Lock the receipt-owned rows, compare the complete fixture and
verify the real export before and after native deletion. Require the exact
approved counts, no remaining owned UUIDs and an unchanged real export.
Never select by name or use replacement to empty the fixture. Any failed
transaction check must roll back. On lost contact reconcile commit state
before doing anything else. After commit repeat the inventory and service
checks independently. Preserve audit history and backups. Escalate any
recovery requiring production restore separately.

### Production pilot observation

Before authority migration or Semaphore, review stage 5 and identify the
inventory, images, configuration and recovery reference. Use retained
records first. Match one normal scheduled cycle to that baseline.

1. Correlate the 03:20 Chicago timer, service invocation and journal with
   the producer receipt and 04:05 freshness result. Verify capture, writer
   recovery, health, upload, integrity, cleanup, latches and alerts.
2. Independently verify repository, snapshot, host, tag and path. Check
   retained trends for recurring failures, capacity pressure and service
   interruptions. Reconcile any failure even if a later backup succeeded.
3. Confirm both workload measurements below and applicable independent
   restore evidence. Record the decision and gaps in the workload ledger.
   Preserve the separate full restore and authority cutover requirements.

Missing evidence holds expansion. Use the next normal cycle only when
retained evidence is insufficient. Resolve incidents and recheck affected
evidence after a material change. Aaron owns outage monitoring and rotation.
No fixed observation duration or manual nightly attendance is required.

For the production inventory pilot, keep inventory work outside the nightly backup
window and confirm protection is idle before starting. Use representative retained measurements
when unchanged. Otherwise measure inventory headroom during an
ordinary inventory task and backup headroom during an ordinary scheduled cycle. The combined load belonged to the historical synthetic profile.
Sample the representative workload and recovery every five seconds,
with no gap over 15 seconds. Require at least 1.5 GiB memory available, no OOM or
throttling, no persistent swap growth, no sustained temperature above 80 C and zero
failed units. Daily summaries cannot replace these measured phases. Report missing
metrics and existing storage/IPv6 limitations explicitly. Pilot acceptance,
authority migration, Caddy onboarding and Semaphore retain their own stage boundaries.

Use the [resource sampler](../ansible/scripts/workload_sampler.py) for scoped host
measurements. Align timestamps with the actual start, completion and recovery of
each task. Record minimum available memory, changes in swap and OOM counters,
temperature, throttling, unit health and storage errors. If coverage is missing,
record which question remains open. Never trigger a backup or write inventory
solely to fill a gap in a daily readback.

## Nightly protection and incident response

All schedule times use America/Chicago. The nightly trigger is 03:20, the latest
start is 03:22 and the freshness check runs at 04:05. Start a readback by checking
the service and journal in the Nautobot user manager:

```sh
systemctl --user status nautobot-protection.service
journalctl --user -u nautobot-protection.service --since today
```

Check capture, writer recovery, upload, full integrity, disposal and notification
separately. The independent guard restores the original writer state and checks
health before upload. A failed resume, health check or credential cleanup
requires manual intervention. Preserve the latch, run directory and receipts.
Verify writer state before authorizing recovery. Notification delivery alone
cannot establish backup success.

For a failed dump section, check whether the run recorded
`logical-before.json` before attributing the failure to PostgreSQL.
The section checks writers, other database clients, media and reviewed files
before starting the logical probe and dump. Diagnostic builds write a
restricted `capture-failure.json` on a section exception. Keep raw command
output and credentials out of the journal.

If media inspection fails, check file type, size, links, creation time and
the web shutdown journal in the rootless namespace. A storage probe can leave
a file under `health_check_storage_test`. Even an empty file blocks the
directory-only capture and restore contract. Preserve it. Confirm ownership
and obtain separate authority for quarantine. Never exclude the directory or
discard other media. A preflight failure has no writer pause and may leave
an empty run. Verify invocation continuity, guard status and original runtime
before considering a new operation.

### Additional backup after a successful cycle

For a fresh recovery point between scheduled runs, use the replacement
launcher below with `purpose: additional_backup` and bind `completed_state`
to the reviewed complete state digest. Supply the operation, accepted runtime
hashes, controller timeout, Chicago date and hour. Omit failed capture,
probe and adapter replacement fields. Freeze and verify as below.
Obtain approval for the writer pause. Keep the regular timers enabled.

The launcher temporarily selects a daytime window and starts the installed
guarded service once. Preserve the binding if recovery is unresolved.
After settlement verify the standing configuration, next timers, services,
HTTP health, snapshot identity, logical reference and freshness. Retain the
private receipt. A manual run cannot prove a scheduled trigger.

### Capture helper maintenance

Use the [maintenance launcher](../ansible/scripts/capture-maintenance.py)
for a reviewed helper-only change. Run from the repository root with
a new absolute private evidence directory. Check the notification timer's
last and next triggers before choosing the window. Allow time for both
verification and rollback. Avoid the backup and freshness windows. Leave
timers enabled. A busy unit stops admission.

1. Run `python3 -B Nautobot/ansible/scripts/capture-maintenance.py "$directory" check`.
   Compare the baseline, old and new source, test results and host identity.
   Save the verified original file privately. Test atomic replacement,
   drift refusal and rollback with `Nautobot/tests/test_capture_maintenance.py`.
2. Use the same command prefix and directory with `seal "$expiry_epoch"`.
   Keep the resulting digest private. Compare the candidate and sources
   against the reviewed check. Bind approval to that operation.
3. Use `install "$reviewed_digest"` once, followed by
   `readback "$reviewed_digest"` after success. Inspect the private
   controller logs and JSON receipts. A failed check after replacement
   restores the original only when the installed file still belongs to
   this operation. On interruption, verify host bytes, boot, backup
   state and services independently. Never replay a consumed operation.
4. After independent verification update the current adapter entry in
   the accepted runtime map. Preserve historical identities and check the
   next normal capture, integrity and freshness separately.

### Attended replacement after writer recovery

For a failed preflight caused by a known abandoned storage check,
preserve the failure receipts and verify the original services and guard.
The [replacement launcher](../ansible/scripts/replacement-bundle.py)
requires a failed preflight with an empty run directory. It cannot restart
an armed or unresolved operation. Bind the current state, prior failed
capture, exact probe identity, accepted runtime, candidate adapter, source
revision and one Chicago date and hour in the private operation. Freeze
with `freeze BUNDLE --operation INPUT`, verify with the recorded digest
and obtain exact stage approval. The one-hour window begins at half past
the specified hour. Admission closes twenty minutes later.

```mermaid
flowchart LR
    A[Verify host and failed state] --> B[Quarantine approved probe]
    B --> C[Start guarded capture once]
    C --> D{Recovery settled?}
    D -->|No| E[Preserve binding for manual recovery]
    D -->|Yes| F[Restore standing schedule]
    F --> G[Verify adapter and receipts]
```

The service preserves the approved zero-byte file by rename into a private
`storage-probe` subdirectory of the replacement directory. The backup
adapter checks media again after one second if a live probe may be active.
During capture, after a clean preflight, stopped writers and an armed
guard, it can quarantine one new interrupted probe in the run directory.
The reserved directory, UUIDv4 filename, owner, mode, link count, times and
empty or exact health-test content must match. The ordinary media check
must then pass. Keep the file and identity receipt for operator review.
Never broaden the directory-only restore contract. Recheck the probe
contract when the application or its storage backend changes.

Stay connected through recovery. If disconnected, inspect
`nautobot-replacement.service`, protection units, state and the protected
replacement directory. Never replay a consumed bundle. If recovery is
unresolved preserve the active binding. Once settled, verify the original
schedule. The adapter remains after service success and reverts on safe
failure. Check all service and timer states, six capture identities,
logical comparison, writer health, snapshot delta, full integrity, disposal,
freshness and notification delivery. Retain the dated configuration
identity until the next normal run. Do not count a replacement as a
scheduled pilot sample. Fresh installation uses the maintained
`recurring_node.py` in the schedule bundle and needs no historic probe.

### Application-backup producer

The reusable Restic entrypoint is `restic/scripts/application-backup.py --root
PROTECTED_DIRECTORY`. Freeze its exact bytes as `application-backup.py` plus a
non-secret `application-backup.json` in the workload bundle. The latter binds the
operation ID, execution UID, required staging filesystem, exact Restic
version/repository URL and ID, snapshot hostname, deadline,
six bounded capture commands and the PostgreSQL archive-list validator. The
launcher rejects a substituted producer or a mismatched operation ID.

Nautobot owns the capture commands and their application meaning:

- `postgresql_custom_dump`: the installed PostgreSQL client's `pg_dump -Fc`,
  using the rootless database container and existing local authentication;
  require custom-format magic and successful `pg_restore --list` on its bytes.
- `media`: a complete archive of the reviewed application media tree.
- `configuration`: reviewed recovery configuration, excluding injected passwords,
  secret-bearing environment files and Podman secret content. Preserve external
  secret references and independent password/key recovery instructions.
- `image_dependency_manifest`: immutable image identities and dependency lock.
- `quadlet_config_hashes`: hashes and recoverable definitions of the actual
  reviewed Quadlets and non-secret application configuration.
- `versions_migrations`: installed core and App versions and the database migration ledger.

Verify the snapshot against the expected repository, host, tag and exact snapshot
ID. Each nightly run includes a full integrity check. Keep the logical reference
with the accepted capture identity. Failed or ambiguous payloads stay retained.
Successful local disposal requires an exact owned-file selection and accepted
upload and integrity receipts. Review remote retention selection separately before
authorizing any snapshot removal or prune.

### First scheduled-cycle readback

This procedure accepts the first cycle of a new schedule installation or promotion;
it is not an outstanding wait for an already accepted installation. Read after the
selected day's 04:05 America/Chicago freshness check has completed. The original
installation-to-cycle boot continuity is specific to that operation, not a permanent
host identity for future operations. Use `ansible/scripts/inspect-recurring-cycle.py` as UID 999 on the reviewed host,
with `--day YYYY-MM-DD` and `--expected-json` containing the approved
`runtime_sha256` map, baseline `boot_id` and PostgreSQL/Redis
`data_service_invocations` map. Supply these from the frozen installation evidence,
never by treating the current target values as expected. Change to a directory accessible to UID 999, such as /, before switching users.
Podman cannot run the health check from a private SSH login directory.
Stream the reader without
installing it; retain its stdout, stderr and status in protected controller evidence.
It reads only fixed nonsecret receipts and runtime inputs, service metadata and
native HTTP health. It does not resolve credentials, start services, take locks,
repair state or send notifications.

The reader checks the capture window, all six capture identities, pause/resume/task
results, readiness before upload, exact snapshot delta, full-integrity success,
successful-only disposal and absent transient credential paths. After disposal,
use retained capture/task/hash receipts; the deleted dump cannot be parsed again.
It also checks unchanged boot and data-service invocations, runtime hashes, inactive
recovery, enabled timers and fresh/recovery notification state. Web, worker and
scheduler invocation IDs are expected to change during normal capture.

Generated Python caches are recorded separately from approved runtime hashes.
Only protected `scripts/__pycache__/<approved-module>.<current-cache-tag>.pyc`
files are permitted; source hashes remain exact. Unknown extras, symlinks, missing
sources and unsafe file permissions fail readback. Do not delete caches to obtain
a passing comparison.

If later cycles have replaced the supervisor state, retain that limitation. Use
the original cycle's producer/task receipts and cursor-bounded manager journal
for its historical timing and outcome; do not invent an earlier supervisor state.
Run the complete current-state reader against the latest completed cycle as well.

Exit zero means these local readback checks passed, not acceptance. Complete the
independent checks before reconciling accepted state:

- Correlate the primary service invocation and timer trigger with cursor-bounded
  user-manager journal evidence from the installation cursor. Manual starts do
  not establish calendar execution. Keep journal collection bounded and exclude
  application environments and secret-bearing output.
- For schedule commissioning or a change that can touch older trees, compare
  every older retained tree and latch with the approved baseline. Permit
  only the new cycle's staging directory and documented recurring state changes.
  Preserve any operation-specific requirement. For routine incident follow-up,
  verify the affected paths, notification state, staging ownership, credential
  cleanup and evidence of unexpected changes. Investigate drift, missing data
  or ambiguous scope before accepting the affected claim. Record unavailable
  history separately. Current metadata cannot prove that a deleted file once
  existed or reconstruct a missing baseline.
  Do not reuse the installation reader's assertions that state is absent or that
  all five application invocation IDs are unchanged.
- Confirm the exact snapshot's repository, host, tag and path through the approved
  credential boundary. Producer receipts and full-check success are retained
  evidence, not an independent current provider inventory.
- Ask Aaron to confirm the recovery correlation on email, Discord and Pushover,
  with receipt times and duplicates. HTTP acknowledgment alone is insufficient.

Missing or failed checks keep the operation pending. Preserve the evidence and
diagnose; do not rerun the backup, freshness or notifier to manufacture a pass,
clear a latch, reset failed units or dispose retained payloads during readback.

### Backup credentials and notifications

Record the config-scoped token expiry from its protected metadata. Aaron owns
rotation at least 14 days before expiry. Review the replacement token, confirm
read-only access to exactly the three backup references, verify protected
delivery and resolution, then revoke the old token under the approved rotation.
The credential directory is `/var/lib/nautobot/protection/credentials`, owned
by the Nautobot service account, mode 0700 with mode 0600 files.

Correlate missed, failed and recovered runs with the local receipts. Verify
Apprise transport and, when qualifying delivery, confirm receipt on email,
Discord and Pushover. Aaron owns external monitoring of host and user-manager
outages. Consult the [recurring bindings](../manifests/recurring-protection.yaml)
when preparing a change to scheduling, recovery or delivery.

## On-demand isolated restore

Use this procedure when an isolated restore is requested. Select the newest accepted recurring snapshot
available at planning time and freeze its full ID, repository identity, capture
hashes, full-integrity receipt and independent logical reference. Never resolve
`latest` during execution. If the recurring snapshot lacks a contemporaneous logical
reference, define and qualify how to obtain one before requesting restore approval;
do not compare it with today's database or substitute the older preservation test.

Bind a daytime attended window outside the backup window and other maintenance,
exact immutable images, isolated storage/network names, capacity limits, phase
deadlines and independent recovery/cleanup supervision in the later restore
operation. Check that recurring protection is idle and that the restore cannot
overlap its next trigger; do not disable or reschedule production protection.
Reuse the existing restore implementation and isolation/acceptance checks below.
Require complete pre-start logical comparison, six section hashes, migrations,
configuration checks, native application health, repeatable exports and unchanged
production identities. The initial pilot remains directory-only media.

Retain fetched payloads, extracted files and failure evidence until separately
approved disposal. Acceptance must account for isolated containers/volumes, guard
and credential cleanup; failure or interrupted supervision cannot imply cleanup.

### Freeze, execute and recover

`application-restore-bundle.py freeze` takes `--operation`, `--preparation`, `--destination`,
`--baseline`, `--members` and `--logical` paths. The destination must be new.
The operation must bind the preparation file through `preparation_sha256`;
freeze refuses a mismatch before creating the destination.
It includes the operation, execution sources, plan revision, accepted and
preparation manifests, private baseline/reference and exact member map. It binds
accepted preservation or archived recurring-promotion provenance and deterministically generates runtime,
retrieval and inventory inputs. Secret values are never frozen or hashed.
`verify --bundle DIRECTORY --approve SHA256` additionally checks current operation
identity, reviewed execution files, stage test results and baseline freshness.
Restore, reboot and preservation run the [affected tests](../ansible/scripts/qualified_sources.py)
when freezing a ready operation. Retain their output with the private review.
The approved manifest binds the source and test digests. A failed test stops
preparation. Changed execution inputs or test files require requalification.
The source commit identifies the starting revision. Local fixes can qualify
before publication. The reviewed plan stays frozen with the operation.
Review any subsequent policy change for applicability before dispatch.
Repository CI remains an independent integration check.
For a recurring snapshot, supply `--source-evidence` with the exact independently
accepted readback. The verifier checks its accepted hash, specification identity,
capture/upload section hashes, full-integrity result and reference/dump binding.
Keep historical bundles unchanged.

For an additional capture, use `source.kind` of `additional_backup`.
Keep the accepted recurring deployment tag, commit and repository ID.
Pin the exact later snapshot, six section hashes, payload path, logical
reference and independently reviewed `postflight_sha256` in preparation.
Pass a private JSON object to `--source-evidence`. Its `postflight` is the
unaltered UTF-8 readback and `files` maps the eleven receipt names to
their original UTF-8 contents. Preserve whitespace. Supply the same
logical reference bytes to `--logical`. Refuse a mismatch or missing
receipt. This path verifies restore inputs only. It cannot replace the
fresh checkpoint required during a production upgrade.

Bind `attended_window.start` and `attended_window.end` as timezone-aware timestamps.
Admission requires at least 4,500 seconds remaining, idle primary/recovery services,
an enabled backup timer and more than 4,500 seconds before its next trigger.
Preparation boot IDs and service invocations remain historical evidence. Recheck
host identity, approved artifacts and healthy service state, then record the current
boot and service invocations in the root-owned admission receipt. The host monitor
pins those observations throughout execution. Node phases, including cleanup,
refuse a changed admitted boot for manual reconciliation; never replay a consumed
trial after reboot. Wrong-host or configuration drift still refuses admission.

`render-controller --bundle DIRECTORY --approve SHA256 --evidence DIRECTORY
--ssh-socket PATH` renders the bounded user service; it does not install or start
it. The supervised controller has a 4,500-second ceiling, its Ansible subprocess
4,200 seconds, and the node guard 3,600 seconds plus bounded cleanup. The host
monitor runs at most 4,200 seconds. A runtime directory on controller tmpfs and
linger are required; manager finalization records exit status and removes that
directory. Ansible results never automatically mark acceptance.

After separate execution approval, the controller resolves only the four named
Doppler references into one mode-0600 delivery file inside its private tmpfs.
Ansible creates exclusive staging directories, verifies copied hashes, and runs
the read-only production comparison from root-owned scripts. It starts the root
monitor and rootless cleanup guard before delivering JSON through protected stdin
with `no_log`. Credentials never appear in command arguments. The node installs
files under the same phase lock and terminal latch used by cleanup; partial
installation removes delivered files. A cleanup latch prevents late delivery from
recreating credentials. Controller credentials are independently removed even
when provider resolution or Ansible fails.

Staging refuses existing roots rather than adopting retained work. Before guard
activation, a staging failure leaves only nonsecret private inputs. After guard
activation, its finalizer owns resource and credential removal independently of
Ansible. The playbook also attempts cleanup, production readback and bounded
receipt collection independently. Missing receipts or failed cleanup require
review; never retry against the same directory. Retain the downloaded database,
recovered configuration and logical reference privately until an explicit disposal
decision. Do not publish raw receipts containing recovered application data.

## Retained host-baseline convergence and acceptance

Use the [host qualification procedure](../ansible/README.md) for a new read-only
baseline. Review unit health, failed units, capacity, boot identity, transport,
firewall and dual-stack exposure against the accepted state. Record unobservable
checks as limitations. Any installation, cleanup, reboot or rollback needs a
separately scoped operation and recovery path.

## Raspberry Pi memory-controller correction

Use the [foundation memory-controller procedure](../../foundation/docs/MEMORY-CONTROLLER.md)
if the required cgroup-v2 memory controller is unavailable. Confirm host identity,
console access, the effective boot configuration and a recoverable original before
approving a boot change. Verify the controller and service limits after reboot.

## Nautobot storage-remediation decision

The accepted transport profile and ownership are defined in the master plan's
host transport section and the shared host-storage component. The earlier
physical-path, power, bridge and UAS alternatives are historical investigation,
not current deployment blockers or permission to change the host.

The original diagnostic, standalone v3 rollback and USB quirk operations
were bound to historical IDs. Their sources remain at Git revision
`e43d647a06a24583205e3ea3cb07a86a2667c7ae` under `Nautobot/ansible/`.
For a new issue start with read-only journal and topology checks. Follow
[host-storage](../../host-storage/docs/OPERATIONS.md) for transport and
[smartmontools](../../smartmontools/README.md) for authorized drive reads.
Preserve boot and transport identities, keep at least 75 seconds delayed-event observation after drive reads, and stop
on reset, timeout or filesystem error. SMART limitations belong to smartmontools.

Any recovery must bind the exact currently installed state, retained backups,
console access and rollback boundary before separate authorization. Never apply
an old baseline rollback or storage quirk simply because an archived command exists.
Historical decision text is preserved in the documentation snapshot indexed by
HISTORY; published terminal tags remain the execution evidence authority.

### Replacement journal boundary

After changing capture or retrieval, repeat the disposable systemd check
in [qualify_replacement_cursor.py](../tests/qualify_replacement_cursor.py).
Require the saved private cursor to exclude a prior event and include a
later one. Stop before mutation on missing or malformed capture. Routine
nightly runs do not exercise this playbook.

## Native build after a stopped failure

Use the private receipt directory with the original bundle and result.json
from the stopped worker. Bind the prior operation, bundle and result hashes
and prior build ID in the new definition. Pass --prior-receipt DIRECTORY
to verify and execute. Ordinary failures do not require publication.
The launcher verifies the private bundle and stopped outcome. The play
checks the same result on the Pi, both failed units and absence of their
control groups. Stop on drift. Only an approved successor may clear those
two failed markers. Never replay an old operation.

Keep command discovery read-only. Use the packaged configuration and
direct temporary Nautobot storage and Prometheus files to the existing
in-memory /tmp mount. Production paths and runtime settings stay unchanged.

## Application upgrade rehearsal

Select a new proposal before rehearsing an upgrade. Compare the core
version, ARM64 base digest, plugin version and wheel hash with the serving
release. Release assembly rejects an unchanged proposal. Check the
predecessor versions in the local and ARM64 probes at every release.

From the server repository use a private scratch destination that does
not exist. Supply the approved wheel and seven-server CSV. Use local
immutable predecessor, PostgreSQL and Redis image IDs. The proposed
AMD64 base must already be available by digest in rootless Podman.

```bash
python3 -B Nautobot/ansible/scripts/prepare-upgrade.py "$destination" --arch amd64 --wheel "$wheel" --rehearse "$inventory" --app-image "$app" --postgres-image "$postgres" --redis-image "$redis"
```

The command compares registry and PyPI metadata with the proposed pins,
builds without network access and runs an isolated migration and restore.
Require exit zero, `test/upgrade.json` and successful `test/cleanup.json`.
Review `test/transition.jsonl` for checkpoint creation, migration and
predecessor recovery. The disposable test checks the dump before restore
and uses an isolated account and worker for login, Job and queue checks.
It always restores the predecessor after exercising the candidate.
Preserve the first error if recovery fails. A local checkpoint cannot
stand in for the production database and media checkpoint.
A seed result alone proves only import. Keep output private. For ARM64
context preparation use a new destination, --arch arm64 and --wheel
without --rehearse or local image IDs. Neither path deploys or reads a live
database. See [W-042](ROADMAP.md#w-042-application-update-assessment)
for the production rehearsal and recovery requirements.

### Attended ARM64 candidate trial

Use the [upgrade launcher](../ansible/scripts/prepare-upgrade.py) from the
repository root with a new private bundle path. Supply the accepted restore
receipt directory, qualified ARM64 build directory, reviewed inventory CSV
and timezone-aware window. Compare the build and snapshot against their
independent receipts before approval. Keep the release decision separate.

```bash
python3 -B Nautobot/ansible/scripts/prepare-upgrade.py trial "$bundle" \
  --restore "$restore" --build "$build" --inventory "$inventory" --window "$start" "$end"
```

Review the bundle, one attempt, 75-minute attendance, available space,
timer exclusion, guard and recovery together. Keep the reviewed digest
private. Only after authorization run the same launcher with
`trial "$bundle" --approve "$reviewed_digest"`. Stop on uncertain state.
Never reuse a consumed bundle or a predecessor approval.

```mermaid
flowchart LR
    A[Verify restore and build] --> B[Check host and timer]
    B --> C[Copy into separate store]
    C --> D[Compare logical data]
    D --> E[Checkpoint and migrate]
    E --> F[Recover predecessor]
    F --> G[Check cleanup and production]
```

The [trial play](../ansible/playbooks/qualify-upgrade.yaml) reuses restore
admission and the host monitor. The rootless worker exports pinned images
read-only, loads the candidate into a fresh store and restores a copied
dump. Only directory-only pilot media is eligible. The worker checks
the logical reference before login or Job writes. A failed checkpoint
stops migration. After migration begins the trial must attempt recovery
from that checkpoint, even after success. A guard failure takes priority
and stops the disposable runtime. No scheduler or production writer runs
in the trial. Review the controller log, phase receipts, automatic cleanup,
service identities, health and admitted boot independently. If interrupted,
inspect the operation units, owned store and retained receipts before any
intervention. Keep the isolated store and protected copies through recovery
review. Retirement requires separate authority.
