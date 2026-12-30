# Webmin operations

## Normal fleet access: browser HTTPS

Use the node's own HTTPS hostname on TCP 10000 from the trusted LAN.
Check the certificate and the signed-in dashboard before administering a
host. A login page alone cannot identify the intended node.
Use the same trusted-LAN procedure for .51.

For Pi-hole use the [direct node links](#direct-pi-hole-administration).
The other [LAN profiles](../configs/profiles/) select
[svmf](https://svmf.local.theama.co:10000/),
[Pi 4](https://j2-svpi4mf.local.theama.co:10000/),
[ntp](https://ntp.local.theama.co:10000/) and
[ntp1](https://ntp1.local.theama.co:10000/).

A separately enrolled Caddy host uses its dedicated HTTPS name on port
443. Never append `:10000` to a proxy hostname. That can reach the proxy
node's own Webmin instance. Follow the [proxy procedure](CADDY_ONBOARDING.md)
only for a selected enrollment.

### Verify routed denial

Check the gateway policy from each relevant source zone to the target
network. Verify membership, rule order, new versus return traffic, address
families, exceptions and translation for TCP 10000. Record scope and date
in [W-015](../../changes/2026-12-20-pihole-foundation/RESULT.md#december-29-gateway-review).
A gateway rejection prevents a Webmin response. DNS failure alone says
nothing about direct IP access. Keep the host allowlist and trusted HTTPS
checks. Recheck after policy, routing or translation changes.

If an existing route permits traffic through to Webmin and host enforcement
is in question, check the original source and denial there. Investigate
unexpected access. Never open a route for this test.

## Direct Pi-hole administration

Use [pihole00](https://pihole00.local.theama.co:10000/) for standby
and [pihole0](https://pihole0.local.theama.co:10000/) for preferred.
Connect directly using each node name and Webmin’s installed wildcard
certificate. Preserve authentication, certificate validation, SSH recovery
and package checks. Keep renewal with the existing wildcard handoff and
check both endpoints over both families after replacement. Use the same
direct profile when rebuilding either host. Verify actual host identity
after login, especially when both nodes present the same certificate.
Do not use the shared VIP or onboard these endpoints through Caddy.
Do not fall back automatically to plaintext HTTP.

### Pi-hole wildcard renewal

Aaron coordinates reissue under the [provider review](../../../homelab-docs/docs/ssls-wildcard-renewal-review.md).
Webmin owns [serial installation](#fleet-certificate-replacement) after issuance. The
[Caddy release](../../Caddy/docs/OPERATIONS.md#renew-the-shared-wildcard)
and its expiry timer do not replace these files or verify port 10000.

Before renewal confirm the current leaf, chain, expiry, key ownership,
independent access and protected recovery copy. Use the approved
Webmin certificate workflow for the leaf, intermediates and matching
key. Keep keys private. Do not copy from the running proxy or change
certificate paths during a listener correction. Under separate
authority update standby first. Verify the new public fingerprint,
issuer chain, hostname, expiry and signed-in node identity on each
host. Test TLS over both families independently. Stop on mismatch
before proceeding to the preferred host. Record each result with
the common renewal record and retain the previous valid set until
recovery is no longer needed.

### Direct HTTPS profile and recovery

The [standby profile](../configs/profiles/j1-svpihole00-lan-https.json)
and [preferred profile](../configs/profiles/j1-svpihole0-lan-https.json)
are active on the two Pi-hole nodes. Each permits the trusted home LAN, binds the
node's fixed IPv4 and ULA and turns off UDP server discovery. LAN
clients still need an authenticated session. Keep SMART, disk polling,
the Webmin package job, action and notification configuration unchanged.

1. Before live work verify host identity, actual client sources, trusted
   network boundaries, both assigned addresses and the independent SSH
   and console paths. Stop for shared untrusted segments, unexpected NAT,
   missing addresses, certificate drift or active maintenance. Preserve
   DNS, HA and the peer. Admit standby first under separate authority.
2. On rebuild use the fleet procedure before foundation configure
   and start. Preserve session authentication and user policy.
3. For installed hosts apply only the guard and generation switch.
   Never replay foundation setup, dashboard changes or package actions.
4. Require exactly the two approved TCP listeners, no UDP 10000 and
   no VIP or global listener. Check [both client paths](../scripts/check-direct-transport.py)
   from an independent trusted workstation and test denial on both
   families from an authorized outside source. Confirm the signed-in
   hostname, full dashboard, refresh and package settings. Verify DNS,
   HA and SSH again. Record each result separately before progression.
5. Use the recovery rules below. Recheck DNS, HA, SSH and alerts.

## Fleet certificate replacement

For the six direct HTTPS hosts the [attended controller](../scripts/renew_existing.py)
uses the reviewed record, one host and one phase. The original
`current-wildcard` scope covers standby, preferred and SVMF.
The `first-wildcard` scope covers j2-svntp, j2-svntp1 and j2-svpi4mf
in order. It preserves each existing permit. Neither operation is
replayable after installation. Plan later renewals from the current
managed generation and refresh the recipient list before distribution. Run `preview` before
`activate`. Never repeat activation after a timeout. Reconcile the
retained stage receipts and live state. Only use `confirmed` after the
operator verifies a fresh sign-in, correct dashboard and refresh.
Check the receipt with [the verifier](../scripts/check-browser-receipt.py)
and recheck peer health before advancing. The controller verifies IPv6
denial from a peer. Check IPv4 denial separately. A translated source
can appear inside the LAN. Preserve evidence of the actual source.

For current wildcard renewal, report both served leaf fingerprints in
`ready` and verify them against the previous identity. If recovery is
needed, require the same pair in `recover` with restored service,
authenticated access, controls and peer health. A guarded stop protects
the host but leaves the existing HTTPS service unavailable. Stop the wave
after any failed activation even when recovery succeeds.

Use lowercase for the profile file and helper policy, including
`j1-svmf-lan-https` for J1-SVMF. Preserve the observed hostname in
the browser baseline and receipt. A legacy certificate installation
still needs first-migration staging and guarded recovery. Check both
helpers, the policy and the effective systemd drop-in before sending
any key material.

Use [fleet_tls.py](../scripts/fleet_tls.py) to check the shared wildcard.
Call its replacement function with the reviewed issuance identity and
previous public leaf before distributing material. For each admitted
group run `python3 scripts/fleet_tls.py GROUP SHA256` from Webmin with
the reviewed lowercase DER fingerprint. Use the named Webmin group
only after its HTTPS installation. Check Apache, standby and preferred
Caddy groups and the VIP from a dual-stack client. Check Apprise and
dashboard from both proxies and stream from every Child using the
same SNI and fingerprint from an authorized network path. Do not copy
secrets to a probe client. Stop on the first error. Continue with the
owner’s application, recovery and timer checks after TLS passes.

Target the next reissue for all [installed hosts](../../changes/2026-12-20-pihole-foundation/RESULT.md#fleet-webmin-qualification).
Use one shared wildcard for [direct fleet HTTPS](WEBMIN_ARCHITECTURE.md#direct-fleet-https).
Keep provider issuance independent and retain manual renewal coverage.
For a replacement, bind the host's managed HTTPS profile in
[configure.yaml](../ansible/configure.yaml). Stage the
[startup guard](../ansible/fleet-https.yaml) while stopped. Use the
approved canonical generation. Never recover from the [retired MiniServ
files](../../changes/2026-12-20-pihole-foundation/RESULT.md#wildcard-retirement-complete).
If there is no eligible managed predecessor, keep independent access
and use the guarded first-enrollment failure procedure in step 5.

The [controller](../scripts/webmin_renew.py) requires an attended operation
owner. No live adapter or execution approval accompanies this qualification.

| Order | Profile hosts | Preserve and recheck before advancing |
| --- | --- | --- |
| 1–2 | j1-svpihole00 then j1-svpihole0 | Standby first, DNS, HA, VIP ownership and peer health |
| 3–4 | j2-svntp then j2-svntp1 | Separate startup permits, time service, address pairs and memory limits |
| 5 | j1-svmf | Existing trusted TLS backup, storage polling and co-resident services |
| 6 | j2-svpi4mf | Combined PEM backup, full node hostname and independent SSH route |

```mermaid
flowchart LR
  A[Approve issuance and order] --> B[Admit one host]
  B --> C[Stop and stage guard]
  C --> D[Install and verify]
  D -->|Accepted| E[Record result]
  E -->|More hosts| B
  D -->|Failure| F[Hold wave and reconcile]
  F -->|Covered recovery only| G[Verify restoration or stopped state]
```

1. Review a serial plan with leaf DER SHA-256, ordered hosts, SSH targets,
   profile hashes, key recipients and recovery limits. Start with standby,
   then preferred after acceptance. Separate NTP peers. Verify real client sources and LAN isolation. Reject
   untrusted routing or NAT. Disable discovery on all six. Require console, SSH
   and verified root-only copies of settings, credentials and unit guards.
2. For managed renewal use [deploy(plan, owner)](../scripts/webmin_renew.py)
   with `scope=current-wildcard`, the reviewed previous leaf fingerprint in
   `previous` and the new fingerprint in `identity`. Use the six hosts in
   `DESTINATIONS` order. Both Pi-hole nodes go first, standby before
   preferred, followed by .50, .51, SVMF and the Pi 4. The first-migration
   launcher above expects unmanaged hosts. Do not replay it for renewal.
   Set each target's `baseline` to the reviewed SHA-256 of the raw MiniServ
   configuration. A mismatch stops the wave before staging that host.
   Capture boot identity at admission.
   The controller reads staged NEXT
   material after approval. Stop on a previous leaf or public key mismatch
   with the reviewed transition. The separate six-host plan requires
   its own first-installation authority and canonical secrets. Bind approval to the issuance and targets. Use the existing
   Notification serving-chain helper and workstation cryptography package.
   Only the controller retrieves wildcard inputs from Doppler
   `homelab-dev/prd_caddy`. Never copy from a proxy, log input or give
   hosts Doppler access. Validate chain, hostnames, key and lifetime.
   Reconcile any prior rollout or unchanged host before scheduling
   a stop. Do not replay a partial wave through the six-host entrypoint.
3. In `ready` verify the pinned target and capture current boot ID and
   MiniServ baseline digest before stopping. Check the backup by content.
   In `stage` require the same boot and baseline after staging. Check runtime dependencies, peer health,
   maintenance conflicts and recovery. Under deployment authority stop
   only the selected Webmin. For a new host import [fleet-https.yaml](../ansible/fleet-https.yaml)
   and verify staged files, effective unit and policy. The controller
   rechecks admission before sending the matched set via SSH stdin.
   The host validates a root-only generation and switches one config.
4. In `activate` start under existing permits and limits. Verify exact TCP endpoints,
   no discovery or restarts, trusted new fingerprint on both families,
   allowed and denied paths, authenticated dashboard and refresh, unchanged
   package job and healthy dependencies. Record redacted proof. Stop the
   wave on any failure. Reconcile actual state before considering retry.
5. Under recovery authority stop the affected service. Exclude exposed
   credentials from both managed and legacy restoration. During the
   December wildcard replacement, retain the guard, preserve the evidence
   and use SSH or the console if Webmin must stay stopped. Do not restore
   the old shared key or replay installation. For later renewals
   invoke [webmin_tls.py](../scripts/webmin_tls.py) with `restore` and
   admitted host, boot, failed identity and original baseline on stdin.
   Require a valid previous generation and no unrelated drift. For these six installations the legacy fallback is retired.
   Never use `restore-legacy` or reconstruct the previous shared key.
   After managed restoration, start under the guard, run `running`
   and repeat step 4 with the eligible previous leaf. Reconcile any
   existing generation before proceeding.

   For first enrollment without an eligible existing wildcard use
   `restore-held` with the same request fields. It restores
   the exact unmanaged configuration while retaining the startup guard.
   Verify the baseline, inactive state and empty TCP and UDP listener sets.
   This leaves Webmin unavailable. Use independent access. For managed
   recovery repeat full acceptance on the prior trusted generation.
   Require unchanged controls and healthy peers in either case. Lost
   publication replies require state reconciliation before any recovery.
   Hold stopped on uncertainty or unsafe credentials or listeners. Never
   downgrade automatically. Verify recovery and preserve failure evidence.
   Review old key retention after acceptance before separate removal.

## Onboard another host

Follow the shared [Caddy onboarding procedure](CADDY_ONBOARDING.md). Select one
host and hostname, preserve its existing authentication and unrelated settings,
and use the established Caddy primary-first publication/secondary replication
sequence. DNS remains under its owner. Each host needs its own accepted backend,
route and browser check; the first host's result does not accept another host.

Before deployment, obtain the host's exact installed Webmin unit/drop-in identities
and current per-family route-selected sources from every Caddy node. Follow the
[mandatory readiness requirements](CADDY_ONBOARDING.md#required-readiness-evidence-for-every-host)
for capture, preflight rechecks, ingress binding and real-path acceptance.

Before sealing, define the host's
[safe WebSocket acceptance method](CADDY_ONBOARDING.md#safe-websocket-method-for-each-host),
including effective account permissions, side effects, expected results and cleanup.
Record reusable discoveries in the shared procedure as onboarding progresses;
keep host-specific evidence and unresolved gaps in the existing change record.

Keep the browser URL and observed acceptance in the host's inventory/change
record. Do not introduce an alternative fleet deployer, parallel Caddy replication
mechanism, or a certificate-repair workflow for routine proxy target additions.

## Optional recovery access: SSH tunnel

When a host uses fixed external redirect settings, a successful login through
the localhost tunnel sends the browser back to the fleet HTTPS name. For an
unavailable proxy, use administrative SSH on the backend host. To recover independent
browser access, use the approved Webmin recovery procedure to restore the
pre-change miniserv and Webmin configuration files, preserving ownership and
mode, then restart Webmin and verify its loopback listeners before using the
tunnel below. Keep an administrative shell open during that change. A successful
loopback login should then redirect to the workstation tunnel origin.

SSH tunneling is a fallback for an unavailable or not-yet-onboarded proxy path,
not the normal access method or final browser acceptance. It is optional after
browser onboarding. It does not repair Caddy/DNS, authorize a restart, or replace
ordinary-name HTTPS verification.

For a host with an approved loopback HTTP recovery profile, run this on the workstation, substituting its inventory SSH identity and address.

```sh
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:11000:127.0.0.1:10000 USER@HOST
```

Keep the terminal open and visit <http://127.0.0.1:11000/> on that workstation. Use the host’s configured backend scheme and port. Close the tunnel after recovery.

## Failure and maintenance boundaries

For a browser failure, first distinguish DNS/TLS, Caddy route/backend and Webmin
application login. Record the URL and safe error/status, not credentials or page
contents containing private data. A login rejection is not proof of proxy failure;
an HTTP health response is not proof of successful login or WebSocket operation.
Do not retry login POSTs automatically or remove authentication/source restrictions.

Preserve the existing service, unrelated routes and source configuration during
onboarding and recovery. Use the owning operation's exact backups and prior Caddy
release for rollback; do not replay a consumed deployment. Package upgrades,
account changes, storage/SMART trials and notification tests have separate scopes.

The proposed browser profile's guard must persist across ordinary service starts
and host boots. Use the [guard recovery procedure](CADDY_ONBOARDING.md#guard-lifecycle-and-recovery-qualification)
for the required ordering: restore and verify the saved loopback service before
removing its ingress table. A stopped guard service deliberately retains rules.
Do not flush the ruleset or remove Kuma/Netavark tables to regain Webmin access.

## Selecting memory policy during commissioning

Gather and retain current total-memory facts before publishing Webmin settings.
The shared owner selector applies limits only at or below 1024 MiB (1 GiB);
above that threshold it selects the uncapped profile. Never copy a small-host
limit to another host without this selection. Verify effective settings and
accounting, then authenticated dashboard/status loading over both address
families and absence of new OOM/restart events. Keep the [architecture policy](WEBMIN_ARCHITECTURE.md#ram-based-memory-policy)
and the operation's authorized publication/recovery boundary.

The foundation installer has a separate `browser-accept` finish phase. Startup
HTTP success leaves browser acceptance pending. Supply the current-run startup
receipt and explicit confirmations that authenticated dashboard content loaded
over both families; the finish phase rechecks native health and boot/service
continuity before writing an accepted receipt. Follow the [commissioning finish
procedure](../../foundation/docs/NTP-COMMISSIONING.md#finish-authenticated-webmin-acceptance-without-replaying-commissioning).
Never rerun installation or a successful needrestart scan to obtain that receipt.

## Continuing after browser use

Use `ansible/inspect-installed.yaml` for read-only installed-state admission.
Compare owner-managed settings, preserve Webmin-generated error handlers and
unmanaged settings, and record the actual file hash for backup and subsequent
publication checks. Safe root-owned configuration can retain group `bin`;
blanket root:root ownership or pristine-file hash requirements are inappropriate.
The shared configuration helper rejects links, duplicate managed keys and
unsafe write permissions, and preserves metadata during atomic replacement.

The foundation setup check validates only its directory and optional setup log.
Unrelated application caches remain untouched. This admission does not establish
service readiness; native startup and authenticated dashboard acceptance remain
required before dependent commissioning.
