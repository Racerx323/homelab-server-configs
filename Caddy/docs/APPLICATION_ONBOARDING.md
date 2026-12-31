# Caddy application onboarding

This is the entry point for adding a proxy target to the existing Caddy service.
It owns the input review, routine release sequence, acceptance and recovery.
It does not authorize production changes or DNS edits.

[`caddy_plan-v1.1.md`](caddy_plan-v1.1.md) owns the architecture. The supported
example is `Caddy/templates/reverse-proxy.caddy.example`. Platform installation,
certificate repair and HA maintenance have separate procedures in
[`OPERATIONS.md`](OPERATIONS.md); their deployment checklists are not the routine
proxy-target onboarding procedure.

Check the [implementation boundary](#implementation-boundary) for accepted routes and installed tool identities, and the [stream registry](../manifests/deployment-streams.tsv) and change ledger for current authority.

## Routine release sequence

1. **Prepare one candidate.** Start from the accepted release and add the reviewed
   application fragment. Preserve unrelated routes and TLS material. Validate
   the complete configuration, certificate coverage, changed inputs and exact
   parent/revision/manifest. Before requesting approval and again at
   admission, check the selected leaf on each node with
   `openssl x509 -in /etc/caddy/current/tls/leaf.pem -checkend 86400 -noout`.
   Require more than one day of remaining validity. Check the selected
   publisher and transaction implement this rule before relying on it.
   Older pinned operations retain their original checks and need fresh
   qualification. Stop before upload on a failing check. Keep renewal
   alerts and certificate trust checks independent of this minimum.
   Keep the candidate outside transport-visible outbound
   state. Record the previous release for recovery.
   Validation provisions modules and can send immediate active-health probes;
   the configured interval does not bound startup probes across validation
   processes. Include publisher/finalizer/reconciler validation and reload in
   the backend workload review. Do not remove validation or change health policy
   without an owner-reviewed correction. The Webmin procedure records the
   [request-evidence boundary](../../Webmin/docs/CADDY_ONBOARDING.md#execute-through-existing-owners).
   Upload the application fragment and publisher only to Node A. Node B receives
   only the control recipe for expected identities, admission and recovery; its
   application files arrive through managed replication after Node A passes.
2. **Activate and check Node A.** Use the existing immutable-release activation
   mechanism. Verify the selected revision, successful reload, trusted HTTPS to
   the new route and representative existing routes over IPv4 and IPv6. Use
   `curl --resolve` to test the hostname before DNS changes. An unverified or
   failed primary activation must never release this candidate for replication.
3. **Release the same candidate to replication.** After Node A passes, expose
   that exact revision and payload to managed lsyncd. Do not rebuild a child
   using Node A's newly selected release as its parent. Preserve the original
   parent so Node B can accept the same child of its prior release.
4. **Accept and check Node B.** Let the receiver/finalizer/reconciler validate
   integrity, local Caddy compatibility, parent identity and safe activation.
   Confirm the selected revision and manifest match Node A, reload succeeded,
   and new/existing routes work on Node B over both families. Reject local drift
   with precise evidence rather than overwriting it or assuming primary success
   proves secondary compatibility.
5. **Complete onboarding.** Record both nodes' release acceptance and shared
   endpoint checks. Complete private login/WebSocket checks where applicable.
   Apply DNS only through its separate owner procedure after Caddy acceptance,
   then verify ordinary name resolution and HTTPS. Update accepted inventories
   only for the state actually proved.

Primary service does not wait for secondary confirmation. Completion of the HA
change does: secondary lag or rejection leaves a visible partial outcome, and
new DNS activation remains pending. Keep a finite replication/convergence deadline
in the reviewed implementation; do not add a deadline for human attendance.

## Approval inventory

Record these inputs in one reviewed change. Reuse confirmed fleet defaults and
existing backend decisions; obtain one review of the completed candidate rather
than a separate approval for each field.

| Field | Required decision |
| --- | --- |
| Application | Exact application and service owner |
| Public FQDN | One approved hostname served through the Proxy VIPs |
| Fragment | Unique `conf.d/20-79` application fragment; exact owner source, destination basename and SHA-256 |
| Backend protocol | `http` or verified `https` |
| Backend upstreams | Exact host or IP and port for each upstream |
| Backend TLS | Certificate name, SNI, and system or release-local CA source |
| Health contract | Method, URI, status, interval, timeout, passes, and failures |
| Passive health | Failure window, failure count, and unhealthy status classes |
| Transport | Dial and response-header timeouts; connection reuse and backend keep-alive compatibility |
| Request headers | Exact backend `Host` value and any approved overrides |
| Authentication | Application-owned, Caddy-owned, or none; rejection and retry acceptance cases |
| Client networks | Exact allowed IPv4 and IPv6 CIDRs |
| Availability | Single backend or multiple backends with a load-balancing policy |
| DNS | Application A and AAAA records for the Proxy VIPs; canonical Proxy PTR records remain unchanged |
| Rollback | The prior immutable release and fragment removal plan |

Do not derive an endpoint from an existing DNS name. Confirm the backend owner,
service listener, health response, authentication boundary, and certificate
identity.

## Fragment layout and ordering

Caddy permits several site blocks in one imported file, but this repository
uses one application per fragment. Closely related hostnames owned, reviewed,
published, and rolled back as one application may share that fragment.
Unrelated applications must use separate files. Every site address must remain
unique in the assembled configuration.

The two-digit prefix is an ordering category, not a sequence number:

| Prefix | Purpose |
| --- | --- |
| `00-09` | Shared health endpoints, snippets, and helpers |
| `10-19` | Platform services, including Pi-hole administration |
| `20-79` | Application reverse proxies |
| `90-99` | Default-deny and fallback routes |

Name a new application fragment `20-<application>.caddy`, for example
`20-homeassistant.caddy`. Multiple application fragments may use `20-`; the
unique application name distinguishes them. Use another number within
`20-79` only when a reviewed ordering dependency requires it.

The current production fragment inventory is:

| Fragment | Role |
| --- | --- |
| `00-health.caddy` | Local and shared Proxy-VIP health endpoints |
| `10-pihole-admin.caddy` | Pi-hole administration proxy and node health |
| `20-apprise.caddy` | Weekly notification edge with a node-local account |
| `20-nautobot.caddy` | Nautobot proxy |
| `20-netdata.caddy` | Netdata proxy |
| `20-uptime-kuma.caddy` | Accepted Uptime Kuma dashboard proxy |
| `90-default-deny.caddy` | Default HTTP and HTTPS `421` response |
| `91-exact-listener-default-deny.caddy` | Exact node, Proxy-VIP, and loopback HTTPS `421` response |

`Caddy/manifests/config-lifecycle.tsv` is the mechanical inventory for the
repository configuration tree. Repository policy fails when a file beneath
`Caddy/configs` has no matching lifecycle row, so manually adding a fragment
also requires updating that registry in the same change. The
`Caddy/configs/caddy` tree represents accepted production configuration; stage
and validate a proposed fragment outside that tree until a reviewed production
change is defined.

The application recipe binds `application_fragment_source` as a workspace-relative
owner path, `application_fragment_name` as its exact basename, and
`application_fragment_sha256`. The payload builder rejects duplicate/missing
bindings, traversal, symlinked files or ancestors, non-application prefixes and
hash drift. It verifies the copied payload before transport. Choose the reviewed
owner proposal; never substitute the previous application's fragment. The current
offline regression covers both Kuma and Webmin inputs. Application authorization
checks the selected source and probe contract, rather than requiring Kuma's name
or dashboard path. A fixture baseline for adding an application excludes that
application only; the Webmin case preserves the accepted Kuma route.

`Caddy/manifests/caddy-release-source.tsv` records the exact sources and hashes
of the accepted immutable Caddy release. Do not add a proposed fragment to that
manifest or change its accepted payload identity before live acceptance. After
an authorized release is accepted, reconcile the fragment, lifecycle row,
release-source row, hashes, and accepted-live inventories together.

Repository policy does not prevent a privileged operator from changing a node.
Adding a file beneath `/etc/caddy/current` with root access creates production
drift and may change routing after the next Caddy reload. Release ownership and
read-only modes prevent ordinary service identities from writing there; root
can bypass those controls. Protocol-v2 manifest validation rejects extra or
changed files while creating and activating a candidate. No daemon continuously
compares the active release with its manifest. The routine installed validator
checks Caddy syntax but does not reject an extra file in the active release by
itself. A bounded production inventory must compare the active file set and
hashes with `manifest.sha256` and the accepted-live records to prove that no
privileged drift exists. Publish every production fragment through the reviewed
immutable-release path.

## Template contract

The current build method is an operator-reviewed copy and token replacement;
there is no repository generator. Copy the supported example to a protected
temporary directory outside the repository production tree and active release.
Use the approved `20-<application>.caddy` name so the application route
precedes the `90-` and `91-` default-deny fragments. Replace every token:

| Token | Value |
| --- | --- |
| `@@PUBLIC_FQDN@@` | Approved application hostname |
| `@@ALLOWED_CLIENT_CIDRS@@` | Space-separated IPv4 and IPv6 CIDRs |
| `@@BACKEND_UPSTREAMS@@` | Space-separated Caddy upstream addresses |
| `@@LB_POLICY@@` | Approved policy such as `random` or `first` |
| `@@HEALTH_URI@@` | Backend health path beginning with `/` |
| `@@HEALTH_STATUS@@` | Exact expected HTTP status |
| `@@HEALTH_INTERVAL@@` | Active-check interval |
| `@@HEALTH_TIMEOUT@@` | Per-check timeout |
| `@@HEALTH_PASSES@@` | Successes required to mark an upstream healthy |
| `@@HEALTH_FAILS@@` | Failures required to mark an upstream unhealthy |
| `@@FAIL_DURATION@@` | Passive failure retention window |
| `@@MAX_FAILS@@` | Passive failures allowed within that window |
| `@@BACKEND_HOST_HEADER@@` | Exact Host header expected by the backend |
| `@@DIAL_TIMEOUT@@` | Upstream connection timeout |
| `@@RESPONSE_HEADER_TIMEOUT@@` | Upstream response-header timeout |
| `@@BACKEND_TLS@@` | `tls` for HTTPS or an explanatory comment for HTTP |
| `@@BACKEND_TLS_SERVER_NAME@@` | `tls_server_name NAME` or an HTTP comment |
| `@@BACKEND_TLS_TRUST_POOL@@` | Private trust pool or a system-trust/HTTP comment |

The template uses `remote_ip` because clients connect to the Proxy VIPs
directly. Do not base access control on forwarded client headers unless a later
review defines trusted proxies. The known application hostname returns `403`
to clients outside the allowlist. Unknown hostnames continue to reach the
existing `421` default-deny routes.

Caddy supplies the standard `X-Forwarded-For`, `X-Forwarded-Proto`, and
`X-Forwarded-Host` headers. The template sets the approved `Host` for client
requests and active health requests because the backend owns that contract.
Add another `header_up` or `health_headers` value only when the backend owner
requires and approves it.

The template does not implement authentication. Record whether the application
or Caddy owns authentication. A Caddy-owned authentication design requires its
own review and secret boundary.

## Authentication rejection and retry gate

Every proxied web interface with authentication must pass this gate during
initial onboarding and after changes to authentication, proxy health policy,
or upstream transport. For an application without login, record why the
password case is not applicable and test its equivalent access-denial flow.

Record the application's expected rejection status, page, redirects, session
behavior, and any deliberate rate limit or lockout. An incorrect password must
produce the application's normal rejection and permit an immediate retry when
its policy allows. A deliberate lockout may restrict that account; it must not
make the shared backend unavailable to other users or the health monitor.
Do not classify expected authentication rejection as backend failure or enable
automatic replay of login POSTs to hide a transport error.

Validate incorrect password, immediate retry, successful login, authenticated
page access, and logout over IPv4 and IPv6. Exercise fresh connections and
connections idle near the backend's documented keep-alive timeout. Use a
bounded, approved test account and keep credentials, cookies, CSRF tokens, and
request bodies outside logs and retained evidence. For SSO or other login
methods, exercise the equivalent rejected-authentication and retry sequence.

Record a bounded, sanitized result with expected and observed application behavior
for each address family. Verify another client remains usable and expected login
rejection does not cause proxy errors or backend exclusion. Check WebSocket use
when the application requires it. These are onboarding completion checks, separate
from release activation. Keep credentials private and allow the operator to perform
the check after the route is ready; there is no ten-minute receipt window or
rollback caused solely by operator delay. Pending login verification means
onboarding is incomplete, not that replication failed. A failed functional check
requires diagnosis and the reviewed application recovery, not an automatic replay.

Use existing health signals and targeted observation appropriate to the changed
route. Routine onboarding does not require requalification of platform notification
cycles or a custom journal/receipt collector. Changes to authentication, health
policy or transport still require focused regression coverage.

For a single backend, explicitly decide whether passive exclusion offers any
benefit and record its availability cost. The example's `@@FAIL_DURATION@@`
may be `0s` to disable passive checks. Review its `unhealthy_status 5xx` against
the application's actual behavior; expected authentication responses must not
trip that policy. Connection reuse is an application-specific decision: use a
reviewed timeout compatible with the backend, or disable it. Do not apply the
accepted Pi-hole transport policy to all applications without that review.

### Pi-hole login validation

Use `scripts/validate-pihole-authentication.py` for Pi-hole Web v5.21 HTTP
acceptance. It supports node-specific targets and the shared URL, fresh and idle
sessions over IPv4/IPv6, rejection/retry, dashboard access, logout, and denial
after logout. `--connectivity-only` checks verified HTTPS and the login form
without retrieving a password or issuing a POST.

For authenticated validation, provide `--password-fd` or `--password-doppler`.
The operator confirmed that both nodes use the password at this reference:

```text
homelab-dev / prd_caddy / PIHOLE_NODE_B_WEB_PASSWORD
```

Keep that value external. The validator reads it through a bounded pipe, requires
a successful provider exit, and cleans up provider descendants. Passwords and
session cookies stay in memory; values must not enter argv, environment variables,
files, or retained evidence. Do not substitute a stored Pi-hole password hash or
reset the password for a test.

Shared-route validation requires `--shared-owner node-a`. This flag asserts an
ownership check by the caller; the validator does not verify HA ownership. The
reviewed live procedure must check ownership before and after login and observe
VIP continuity, health events, and availability on both nodes throughout. The
completed migration's outer runner is archived and must not be used as a current
collector. Define any required collection in the next reviewed procedure.

For isolated validation of accepted production behavior and the secret boundary:

```bash
/bin/bash Caddy/tests/run-focused-container.sh --profiles authentication-resilience
```

See [the governing authentication contract](caddy_plan-v1.1.md#authentication-availability-contract)
for transport and health policy and [HISTORY.md](../HISTORY.md) for accepted live
results. Repository tests do not authorize new live login tests or deployment.

## DNS record gate

Every DNS addition, update or deletion starts with the
[fleet DNS change procedure](../../../homelab-dns/Unbound/docs/host-record-deployment.md).
Use its current owner transaction and query matrix; this application runbook
does not define an alternative DNS execution path.

Each application FQDN requires exactly these forward records:

| Type | Required value |
| --- | --- |
| `A` | `10.1.0.56` |
| `AAAA` | `fd36:5aa8:6971:1::56` |

The shared addresses have one canonical reverse identity:

| Address | Canonical PTR target |
| --- | --- |
| `10.1.0.56` | `proxy.local.theama.co.` |
| `fd36:5aa8:6971:1::56` | `proxy.local.theama.co.` |

`proxy.local.theama.co` must in turn resolve to `10.1.0.56` and
`fd36:5aa8:6971:1::56`. An application hostname does not receive another PTR
record. Sharing these addresses does not change their canonical reverse
identity. Caddy selects the application using TLS SNI and the HTTP `Host`
header; reverse DNS does not participate in routing.

`homelab-dns/Unbound/configs/pihole-local-zone.conf` owns the authoritative
local-zone data. `Caddy/manifests/dns-records.yaml` records accepted Caddy/DNS
intent; it is not the deployed Unbound source. Check both before defining the
production operation. Reject an existing A, AAAA, or CNAME collision and reject
additional address answers.

Reject additional PTR targets for either shared Proxy address unless a later
architecture decision explicitly changes the canonical reverse identity. Add
an SRV record only when the application contract requires one and the operator
approves its priority, weight, port, and target.

The production operation must keep DNS validation separate from Caddy routing
validation:

1. Validate the edited `pihole.conf` and `pihole-local-zone.conf` pair with the
   accepted Unbound parser before reload.
2. Prove the proposed Caddy route over IPv4 and IPv6 with `curl --resolve`.
   These requests bypass DNS and prove only Caddy, TLS, and backend behavior.
3. Apply and accept the DNS change on Node B before Node A. Do not reload both
   Unbound instances together.
4. Require each node's resolver to return exactly one A and one AAAA value for
   the application.
5. Require the shared IPv4 and IPv6 DNS VIPs to return the same exact answers.
6. Require reverse queries for both Proxy VIPs to return only
   `proxy.local.theama.co.` on each node and through each shared DNS transport
   family. Require that canonical name to resolve forward to both Proxy VIPs.
7. Repeat the exact forward and reverse checks after rollback or recovery.

After the separately authorized DNS change, run node-specific checks from a
trusted operator host:

```bash
application_fqdn=APPROVED_FQDN
dig +short @10.1.0.53 "$application_fqdn" A
dig +short @10.1.0.53 "$application_fqdn" AAAA
dig +short @10.1.0.54 "$application_fqdn" A
dig +short @10.1.0.54 "$application_fqdn" AAAA
dig +short @fd36:5aa8:6971:1::53 "$application_fqdn" A
dig +short @fd36:5aa8:6971:1::53 "$application_fqdn" AAAA
dig +short @fd36:5aa8:6971:1::54 "$application_fqdn" A
dig +short @fd36:5aa8:6971:1::54 "$application_fqdn" AAAA
dig +short @10.1.0.53 -x 10.1.0.56
dig +short @10.1.0.53 -x fd36:5aa8:6971:1::56
dig +short @10.1.0.54 -x 10.1.0.56
dig +short @10.1.0.54 -x fd36:5aa8:6971:1::56
dig +short @10.1.0.53 proxy.local.theama.co A
dig +short @10.1.0.53 proxy.local.theama.co AAAA
dig +short @10.1.0.54 proxy.local.theama.co A
dig +short @10.1.0.54 proxy.local.theama.co AAAA
```

Require `10.1.0.56` for each A query and
`fd36:5aa8:6971:1::56` for each AAAA query. Then validate client-facing DNS
over both shared address families:

```bash
dig +short @10.1.0.55 "$application_fqdn" A
dig +short @10.1.0.55 "$application_fqdn" AAAA
dig +short @fd36:5aa8:6971:1::55 "$application_fqdn" A
dig +short @fd36:5aa8:6971:1::55 "$application_fqdn" AAAA
dig +short @10.1.0.55 -x 10.1.0.56
dig +short @10.1.0.55 -x fd36:5aa8:6971:1::56
dig +short @fd36:5aa8:6971:1::55 -x 10.1.0.56
dig +short @fd36:5aa8:6971:1::55 -x fd36:5aa8:6971:1::56
dig +short @10.1.0.55 proxy.local.theama.co A
dig +short @10.1.0.55 proxy.local.theama.co AAAA
dig +short @fd36:5aa8:6971:1::55 proxy.local.theama.co A
dig +short @fd36:5aa8:6971:1::55 proxy.local.theama.co AAAA
```

Reject NXDOMAIN, SERVFAIL, timeout, family mismatch, missing answers, duplicate
answers, any forward value other than the two Proxy VIPs, or any reverse value
other than `proxy.local.theama.co.`. Also query A and AAAA for
`proxy.local.theama.co` and require the two Proxy VIPs. Finally run trusted
HTTPS without `--resolve`. The HTTPS requests prove that normal resolver
selection reaches the accepted Proxy VIP and that the certificate covers the
application FQDN.

```bash
curl --fail --silent --show-error --ipv4 \
    "https://${application_fqdn}/APPROVED_PATH"
curl --fail --silent --show-error --ipv6 \
    "https://${application_fqdn}/APPROVED_PATH"
```

## HTTP backend

Use upstreams without an `https://` scheme. Replace the three backend TLS
tokens with comments so the rendered fragment contains no TLS directive. Keep
the dial and response-header timeouts.

Example transport replacements:

```caddyfile
# HTTP backend: TLS disabled
# HTTP backend: no TLS server name
# HTTP backend: no TLS trust pool
```

## HTTPS backend

Use `https://` upstreams and keep certificate verification enabled. Set
`tls_server_name` to the certificate identity when the upstream address is an
IP or another name. Replace the trust-pool token with a comment when the system
trust store contains the issuing public CA. For a private CA, place the reviewed
CA certificate inside the prepared immutable release and reference it through
`{$CADDY_CONFIG_ROOT}`:

```caddyfile
tls
tls_server_name backend.example.internal
tls_trust_pool file {$CADDY_CONFIG_ROOT}/trust/application-ca.pem
```

Do not use `tls_insecure_skip_verify`. Upstreams with different certificate
names or trust roots require separate proxy definitions. Do not weaken one TLS
policy to combine them.

The health endpoint must return the approved status without an authentication
redirect. If it needs request headers, record and review them as part of the
health contract. Do not commit health credentials.

## Repository validation

Run provisioning validation only inside the existing network-disabled local
qualification environment. Both `caddy validate` and `caddy adapt --validate`
can send active-health requests during provisioning; a temporary configuration
directory does not isolate networking. Do not run the commands below directly
on a network-connected workstation against fleet backend addresses. This
restriction does not replace the separately authorized production validation path.

The repository publisher, finalizer and reconciler now invoke
`/usr/local/libexec/validate-caddy-isolated.sh` for full configuration validation.
Node A has the accepted persistent helper recorded in the installed artifact inventory.
The installed finalizer and reconciler retain their previously accepted versions.
A separately reviewed owner rollout must install the exact helper as
`root:root:0755` at that path before activating any changed caller, bind its
identity and util-linux `unshare` dependency, and cover restoration of the prior
caller/helper state. Missing helper, isolation failure or failed validation stops
progression; there is no networked fallback. Do not deploy a caller alone.

Root uses network-only isolation and retains its user namespace; caddy-sync uses
current-user mapping plus network isolation with its existing groups. The bounded
primary capability check passed on Caddy 2.11.9 under these identities and the
installed reconciler restrictions. It proves read-only validation compatibility,
not writable owner execution or the cause of a backend timeout. Root user mapping
remains prohibited because it can remove receiver-file access. No additional
capabilities, sudo rights or relaxed service controls are permitted.

`python3 -I -B Caddy/tests/validation-network-isolation.py --caller-contracts`
checks extracted caller boundaries with a private validator stand-in: exact
configuration/environment, success, failure, timeout status, missing helper and
finalizer error-file cleanup. It does not run namespaces, real Caddy or complete
release transactions. The existing protocol regression includes this host check.
Runtime reload and active health configuration are unchanged. Deployment payload,
installation order, recovery and aggregate deadline bindings remain prerequisites
to a separately reviewed target comparison; source integration grants no live
execution authority.

**Persistent application releases.** The outer runner stages the repository
publisher on Node A. Its prepare step needs the fixed-path validator on that
node. Bind the publisher and helper digests separately from installed tool
inventory. Admit an existing helper only after checking its regular-file
identity, root ownership, mode 0755 and protected path. If absent, prepare an
independently approved persistent helper installation. Stop on a conflicting
file or symlink. Verify the staged publisher's root validation context using
the accepted configuration, release environment and existing isolation controls.
Keep the verified helper available across application releases. Withdrawal
requires an ownership/hash check and confirmation that no installed or active
caller depends on it.

Review finalizer and reconciler dependencies from their **installed** digests.
Record which validation steps actually run in isolation. Deploying changed
callers is a separate owner change. A release using previously accepted callers
retains their existing validation and associated backend health traffic.
Node B receives the replicated release and uses its installed callers.

For a diagnostic that temporarily changes validation tools, keep their delivery
in the existing owner payload and their restoration in the existing transaction.
Send application tooling to the primary only; replication carries configuration
releases, not an extra copy of the installation payload. A staged publisher does
not replace its installed copy. Bind every changed installed caller and the
helper separately from the accepted production hashes.

Quiesce affected callers before replacement, preserve verified originals and
metadata, install the helper before callers, and check candidate identities before
execution. Restore callers before removing a trial-only helper. Recovery must also
work before a candidate release ID exists: validation can fail after tool changes
but before preparation returns an ID. Missing evidence is not proof of no mutation.
Keep tool restoration inside the same aggregate recovery deadline and verify the
baseline before resuming services and natural monitor observation. Preserve backups
when recovery is incomplete. A diagnostic does not accept permanent tool rollout.
The transaction implements this temporary boundary for a hash-bound
`validation_tools_trial=primary` recipe with `application_trial_seconds=660`.
The [Webmin diagnostic profile](../../Webmin/docs/CADDY_ONBOARDING.md#primary-only-diagnostic-qualification) binds its primary/IPv4 scope and deadlines. A paired browser trial
omits both diagnostic fields and retains its existing browser/recovery deadlines.
Only Node A receives and installs the tools. Node B receives control metadata,
gets the application through replication and retains its accepted installed
callers; this does not establish isolated validation on Node B.
Bind `validation_helper_sha256`,
`validation_finalizer_sha256` and `validation_reconciler_sha256` in addition to the
original installed-tool hashes. The helper must be absent at admission. Python 3
checks file metadata; unsupported ACLs/xattrs, unsafe files or missing dependencies
stop before installation. No package installation is included.

An explicit empty target receipt supports recovery before publisher preparation
returns an ID. The transaction independently checks baseline release and prepared/
sync inventories before resuming; a missing receipt or an unknown prepared release
is not accepted as no mutation. Partial tool installation is restored first, and
failed recovery retains backups with services contained. Before a release ID
exists, recover primary tools and remove both staged payloads; secondary admission
has made no service or release change. Once an ID exists, preserve paired
B-before-A restoration and natural monitor acceptance. Missing ID evidence still
stops recovery progression rather than being treated as an empty receipt.
These paths have focused local file/dispatch tests; they are not deployed or
accepted writable host execution. Qualify the exact candidate and authorization
bindings separately before sealing.

Create a complete prepared release in a temporary directory. Include the
current `Caddyfile`, all accepted `conf.d` fragments, TLS inputs, the new
fragment, and any private backend CA. Set the three protected node values to
reviewed non-secret test values, then run:

```bash
CADDY_CONFIG_ROOT=/tmp/PREPARED_RELEASE \
NODE_FQDN=pihole0.local.theama.co \
NODE_IPV4=10.1.0.53 \
NODE_IPV6=fd36:5aa8:6971:1::53 \
    caddy adapt --validate --adapter caddyfile \
    --config /tmp/PREPARED_RELEASE/Caddyfile

CADDY_CONFIG_ROOT=/tmp/PREPARED_RELEASE \
NODE_FQDN=pihole0.local.theama.co \
NODE_IPV4=10.1.0.53 \
NODE_IPV6=fd36:5aa8:6971:1::53 \
    caddy validate --adapter caddyfile \
    --config /tmp/PREPARED_RELEASE/Caddyfile

Caddy/tests/run-focused.sh --profile current-repository-policies \
    --phase host --container never
```

These commands validate files in that isolated environment. They do not publish
a release or authorize node contact. Successful provisioning validation is not
backend health acceptance; the normal activated service still requires its checks.

## Production change and acceptance

Use the [routine release sequence](#routine-release-sequence) and retain the following per-node evidence.

## Checks and evidence

Keep one bounded result per deployment stage. Report the node, revision, check,
expected value, observed value and exit status for every rejection. Keep credentials
and private TLS material out of evidence. Retain exact changed-input hashes and
release identities; compare the preserved parent inventory rather than treating
all current repository tool hashes as installed production requirements.

Retain configuration/TLS validation, bounded convergence, existing-route checks,
release-integrity checks and explicit recovery. Rely on the receiver/finalizer/
reconciler for their existing safety checks rather than duplicating their logic in
an outer controller. Qualify their actual success and failure effects when changing
the coordinator. Installed-tool compatibility matters, but an unrelated platform
source change is not automatically a prerequisite for adding a route.

Broad certificate-repair, host-foundation, HA failover and notification qualification
belong to changes of those components. Routine onboarding must not invoke those
workflows or require their historical operation records to match a fixture.

## Recovery and partial outcomes

- **Node A fails before exposure:** restore and verify its previous immutable
  release. Do not propagate the failed candidate. Node B stays on its prior release.
- **Node A passes; Node B rejects or times out:** retain Node A's verified release
  and Node B's last proven release. Stop progression and record partial acceptance,
  the failed secondary check and the exact revision on each node. Do not claim HA
  completion, enable the new DNS record or overwrite secondary drift. Further
  repair or rollback requires the operation's reviewed recovery scope.
- **Application checks fail after both activations:** use the reviewed release
  recovery to remove or correct the new fragment. Preserve unrelated routes, TLS
  material and bounded evidence. Do not edit active immutable files in place.
- **Write state or recovery is uncertain:** stop with manual intervention required.
  Never infer success from a lost controller connection or replay a consumed action.

The temporary mixed-revision interval means failover may lose the new route until
Node B accepts it. Existing routes must remain healthy. This is the primary-first
tradeoff; it must be visible in the result rather than hidden by a success label.

## Implementation boundary

Routine application operations stage a hash-bound publisher on Node A. It prepares an immutable child outside watched outbound state. After primary activation and route checks, it exposes that same revision, parent, and manifest to managed replication. Node B independently finalizes and reconciles the child.

The [December 7 Nautobot operation](../HISTORY.md#december-7-nautobot-route-publication) accepted the route on both nodes and the shared VIP. Staging the publisher for that operation did not replace the default platform publisher or the installed reconciler. Check [tool identities](../manifests/production-artifacts.tsv) for installed behavior and [current live state](../manifests/current-live-state.tsv) for each route’s acceptance, including outstanding Kuma private-login and WebSocket checks.

Each new route requires its own reviewed operation and authorization. Offline qualification covers primary failure before exposure, secondary rejection, timeout, incomplete recovery and exposure tampering. The [protocol lifecycle](PROTOCOL_V2_RELEASE_LIFECYCLE.md) describes the default publication interface and the receiver’s checks.

## Installed baseline identities in qualification

Installed-file preflight uses the accepted deployed identity from
`manifests/accepted-live-artifacts.tsv`. Repository source hashes describe the
candidate source; they do not prove the installed baseline. In particular,
`reconciler_installed_sha256` identifies the unchanged installed reconciler.
Application-only onboarding does not install the repository reconciler.

Release and application fixtures require `CADDY_ACCEPTED_RECONCILER_FIXTURE`
to name an absolute regular file containing independently retained accepted
reconciler bytes. Both container launchers mount that file read-only; the
fixture checks its SHA-256 against both nodes' accepted owner records before
using it. Application qualification also requires
`CADDY_ACCEPTED_FINALIZER_FIXTURE` with independently retained finalizer bytes;
the launcher mounts them read-only and trial cases check the accepted hash before
seeding either node. Paired trials deliver candidate tools only to the primary
and verify that secondary tools remain unchanged. Non-trial route cases model an
already-installed validator; they do not prove trial installation or target
namespace capability.
The primary-first suite runs through
`python3 Caddy/tests/run-application-qualification.py` with both environment
variables set. Run it separately from the `certificate-release` focused profile,
which covers platform repair and retains its standby-first ordering. Keep these retained runtime bytes outside the repository. Do not
substitute repository source or update the expected hash to make a test pass.

A failed file check emits one bounded metadata line on captured stderr: path,
file type, expected SHA-256, observed SHA-256 (or unavailable/unreadable), and
rejection. It never emits contents or follows a symlink. Preserve the outer
preflight stderr/status with the execution evidence. Source-byte drift,
tampering, missing files and symlinks must reject before publication, with
staging disposition verified.

For a primary-only Webmin trial, use the [owner’s diagnostic qualification](../../Webmin/docs/CADDY_ONBOARDING.md#primary-only-diagnostic-qualification). Paired releases use the authorization evidence below.

### Primary-first authorization evidence

Use the application fixture's retained evidence for application-onboarding scope.
`CADDY_APPLICATION_QUALIFICATION_ROOT` names the protected evidence directory for
`Caddy/tests/deployable-successor-policy.sh --authorization-ready`. The policy
checks the exact current operation and source graph, then independently verifies
phase commands/status, primary-before-exposure ordering, native route readbacks,
release selection, recovery and staging disposition. It rejects missing, stale,
changed or symlinked evidence; a printed pass marker is insufficient.

Run `application-onboarding-regression.py --verification-tests EVIDENCE_DIRECTORY`
against the retained candidate evidence before sealing. Keep the fixture's raw
node files and synthetic TLS material in private storage. Certificate repair
continues to use its own scenario set and `CADDY_CERTIFICATE_QUALIFICATION_ROOT`;
routine application authorization does not invoke certificate workers, monitor
cycles or timed private login receipts. Private application acceptance remains
separate completion work. These commands validate local evidence and grant no
live execution authority.

### Temporary application trials

The existing application outer accepts `application_trial_seconds: 660` in the
owner recipe. Omit it for normal onboarding. A trial keeps the exact per-node
payload, fresh boot receipt and outgoing-release inventory until restoration.
After normal primary-first acceptance it writes `application-trial-ready.tsv`
in its private workstation evidence directory. The parent stops its owned load
and writes `application-trial-finish.tsv`: the exact child ID, a tab, `complete`
and a newline, in a regular owner-owned mode-0600 file. This signals the end of
exposure; it does not assert browser or capacity acceptance. A missing, malformed
or late signal fails the trial and invokes restoration within the same operation.

The application owner first cancels further publication on both nodes, stops
lsyncd and reconciliation, and waits for the sync account's receivers to exit.
It validates the exact child before removing its copies, restores secondary then
primary, compares the outgoing inventory and requires empty incoming namespaces.
Only after both restorations does it resume synchronization and verify both prior
selections. A per-payload lock and cancellation marker reject late exposure.
Boot continuity remains operation-scoped. No certificate worker runs.

Incomplete transfers, unavailable nodes or failed restoration remain contained
with retained inputs and an incomplete recovery result (125); do not resume
transport or retry blindly. The controller performs paired Caddy restoration;
controller loss does not provide autonomous Caddy recovery. The parent must retain
these recovery bindings and report that gap independently of the Webmin backend's
native deadline recovery. Backend restoration alone is not paired proxy recovery.

The offline application suite exercises normal onboarding plus temporary trial
completion, deadline, lost exposure reply, secondary non-convergence, restoration
failure, incomplete transfer and late exposure rejection. These are protocol and
recovery tests, not target capacity evidence.

### Post-restoration monitor acceptance

For future temporary trials, distinguish restored configuration/transport from
completed monitor acceptance. The local transaction records a pre-resume health identity and monotonic resume
time in `application_trial_resume`. The outer resumes both nodes, then calls
`application-trial-monitor` for each and retains both readbacks. This source
integration is locally qualified; every live use still requires its exact owner
authorization.

Keep the existing health timer and failure reporting active. Intentional sender
containment can cause a scheduled check to fail; retain that event and correlate
it with the operation rather than suppressing it or treating it as proof of
persistent failure. No reset-failed, forced health invocation, notification
suppression or additional restart is implied.

After both nodes are restored, retain a baseline invocation/exit timestamp before
resuming each node's transport. Within 150 seconds of each node's resume, require a new
health invocation that starts after resume and finishes with Result=success and
ExecMainStatus=0. Verify boot continuity, active timer/sender, stable sender PID
and restart count, and the existing release/inventory/route restoration checks.
Retain bounded systemctl stdout, stderr and status on failure. Queries have
five-second limits; sampling sleeps two seconds. The second node does not get a
new deadline when its observation begins: only completion within its original
150-second window can pass. The parent retains its existing 1200-second child
limit and 900-retry terminal wait; every future candidate must account for
activation, exposure, restoration, observation and readback within those limits.
No timeout increase follows from this change. Qualify success, failed or missing
cycles, old-success reuse, and boot changes through the existing tests.

If restoration passes but monitor acceptance does not, report those outcomes
separately and stop for owner review. Preserve restored service and receipts; do
not automatically repeat restoration, restart transport or recontain solely to
obtain a passing cycle. If restoration itself fails, retain the existing containment
and recovery-incomplete handling. Observation alone never proves new replication
traffic or secondary receipt; those remain the release lifecycle's own checks.

The Lsyncd status file is a report, not a periodic heartbeat. In upstream 2.2.3,
`StatusFile.write` limits write frequency and is called from the event loop; an
idle report can remain unchanged. Do not add an mtime-age gate from
`statusInterval` alone. The installed health worker checks safe report structure
and sender state. Its success does not assert that report data was freshly
produced or that a new release transferred. Consult the versioned upstream
`lsyncd.lua`, `StatusFile` and `runner.cycle` implementations when changing that
contract. Repository package intent does not prove the installed binary version.

### Primary-only application diagnosis

For the single-node Webmin diagnostic, use the [owner procedure](../../Webmin/docs/CADDY_ONBOARDING.md#primary-only-diagnostic-qualification). Paired route acceptance requires independent secondary readback.

## Apprise weekly sender

The [accepted weekly route](../configs/caddy/conf.d/20-apprise.caddy)
is part of every rebuild. The original addition is consumed. Use a reviewed
replacement for changes. Sender cutover remains separate.

On each node provision `/etc/caddy/private/apprise-weekly.users` outside
the replicated release. Require a root-owned directory and regular file
readable only by root and the Caddy service, with no symlink or additional
writers. The file must contain exactly one Caddy account line with username
`nautobot-weekly` and a bcrypt verifier of the approved sender password.
Treat this import as trusted configuration. Validate its content and
bind the reviewed identity privately on both nodes. Never import a
sender-controlled file. Keep adapted configuration and administrative
API output private. Revalidate and reload through the approved HA
procedure on verifier rotation. Preserve the dependency through recovery.

Require `root:caddy` with directory mode `0750` and file mode `0640`.
Check for a single link and exactly one 77-byte account line with a
cost-12 bcrypt verifier. Deny the sync user access. Restore from approved
custody and compare privately before activation. Never recreate a password
on a replacement proxy.

### Stage the inactive weekly verifier

Use the existing [outer runner](../scripts/run-serving-health-deployment-outer.sh)
and [transaction](../scripts/apply-serving-health-deployment.sh) with
scope `weekly-credential-only`. This scope stages the inactive import
only. It has no release, reload, replication, certificate or send step.
The [credential module](../scripts/weekly_credential.py) travels in the
verified payload. It has no standalone deployment command.

Follow the [deployment lifecycle](DEPLOYMENT_LIFECYCLE.md). Bind the
accepted common release identifier as `weekly_revision` and the approved
manifest identity as `weekly_manifest_sha256` in the operation. Obtain
them from the reviewed state record. Pin the helper in the transaction,
then the transaction, operation and runner through the usual chain.
Use the serving-health regression and the four coverage rows below.
The raw and decision paths use each scenario name with the standard
`raw/*.txt` and `decisions/*.tsv` conventions.

| Scenario | Phase | Entrypoint | Expected |
| --- | --- | --- | --- |
| weekly-preflight | pre-mutation | outer | reach |
| weekly-rejection | pre-mutation | transaction | reject |
| weekly-accept | accepted-path | transaction | accept |
| weekly-pair | accepted-path | outer | accept |

Run the current-serving-health host profile offline. For a defined
candidate require the successor policy authorization-ready check and
explicit authority for the exact outer runner. Use the approved Nautobot
`stage-pair` controller with both reviewed identities. Do not invoke the
live runner alone. The controller creates separate anonymous pipes for
the verified readback and original reference (3 and 4), edge readiness
(5) and sender completion (6). Keep tracing and recording off.

The runner signals readiness only after both nonmutating preflights.
It waits up to 60 seconds for the controller to complete the bounded
sender call (45 seconds), close both writers and release the pair.
Failure or EOF on the control pipe stops staging. Both preflights run
again and must match the original identities before the ten-second
verifier read starts. Each data pipe must deliver one matching line
and EOF. Reconcile partial sender state before any continuation.

1. Admit both hosts and check release continuity, HA health, exclusive
   caddy group membership and absence of both destination files before
   writing. Confirm that no loaded route references the proposed import.
   Stop if the group contains another account or a path is unexpected.
2. Use the [sender handoff](https://github.com/Racerx323/homelab-server-configs/blob/main/Nautobot/docs/OPERATIONS.md#stage-the-inactive-weekly-password)
   to retain one bcrypt line privately. Bind it to the approved sender
   stage. Supply the retained reference and received line independently.
   Never use an incoming line as its own expected value.
3. On Node A then Node B, as root, open the verified /etc/caddy directory
   without following symlinks. Pass its descriptor, `private` and the
   verified caddy GID to `private_directory`. It accepts an existing
   root:caddy 0750 directory or creates it on absence. Use `stage_edge`
   to install the matching single account line exclusively at 0640.
   Require a regular single-link file, correct ownership, no additional
   ACLs, effective Caddy read access and an exact private readback on
   each node. Verify unchanged release and service state before advancing.
4. If a destination exists, staging stops. On interruption retain any
   installed file under restricted access and reconcile its identity
   privately. Preserve Node A on a Node B failure. Never replace or
   regenerate the input to resume. Affected hosts need a reviewed
   continuation after reconciliation. Treat exit 125 or loss of contact
   after staging starts as uncertain state. Inspect the last private
   stage receipt and reconcile both destinations before continuing.
   Do not reload or publish here.

### Qualify the weekly route

Restore the [accepted authenticated route](../configs/caddy/conf.d/20-apprise.caddy)
and [worker inputs](APPRISE_DELIVERY.md#installed-routing). Include the
[supervision prerequisites](#supervision-route-replacement) for the current release.
The W-015 route lacks upstream authentication. Do not replay either
operation. Keep weekly sender cutover separate.

Before admission and on selection, verify one protected weekly verifier
and one matching node-local edge header. Use the [credential contract](https://github.com/Racerx323/homelab-notification/blob/main/apprise-api/docs/CONFIGURATION.md#candidate-ha-authentication).
An empty wildcard in restricted validation cannot establish serving access.
Both nodes and the VIP must deny the unauthenticated GET over IPv4 and IPv6
before and after restoration. Confirm upstream authentication separately.
Restore compatible backend policy before returning to the weekly baseline.
Only if restoring the earlier W-030 route, require both its weekly verifier and its node-local
edge header. Confirm the private admin socket before reload. Restoring that weekly-only
parent does not depend on the supervision verifier.

| Field | Value |
| --- | --- |
| `application_fragment_source` | `homelab-server-configs/Caddy/proposals/20-apprise.caddy` |
| `application_fragment_name` | `20-apprise.caddy` |
| `application_fqdn` | `apprise.local.theama.co` |
| `application_probe_path` | `notify/apprise` |
| `application_http_status` | `403` |

Reserve `/etc/caddy/private/apprise-weekly*.users` exclusively for
`apprise-weekly.users`. Keep backups and rotation files outside that
pattern. The restricted `caddy-sync` finalizer cannot list the directory.
Caddy therefore validates the route with an empty account list during
finalization. A missing-match warning is expected only for that reader.
Never grant the sync account access to the verifier.

The transaction checks the single expected file, its ownership, mode,
link count, account format and effective access at baseline and selection.
The publisher, reconciler and serving process must load the actual account.
Stop on an extra match, missing account or service-side import warning.
Repeat the single-file and access checks after rotation or a fresh install.
A successful structural check alone cannot establish sender authentication.

Before invoking the permanent addition runner, the attending operator
must verify both nodes. The runner uploads before checking the second
import. Its later secondary check protects replication only.

1. Verify trusted SSH host keys and hostnames. Record fresh boot IDs,
   the accepted release and manifest, service health, sync queues and
   coupled VIP ownership. Apply the [leaf check](#routine-release-sequence)
   before requesting approval and again at admission.
2. Check each required private import and its permissions on both nodes.
   Review the paired staging receipt. The independent reference travels
   through a pipe during staging. Compare the two installed imports
   privately and check for later rotations or replacements. Stop on
   disagreement or uncertain custody. Peer equality alone cannot prove
   sender authentication. Never log the account line.
3. From each proxy require verified TLS and HTTP 200 from
   `https://apprise-backend.local.theama.co:8443/status` at `10.1.3.83`.
   Use a bounded GET without credentials, redirects or a proxy.
4. Stop before upload on any discrepancy. Follow the
   [primary-first sequence](#routine-release-sequence). Compare boot IDs
   through final readback and reconcile any interruption before proceeding.

Check the selected fragment and successful load. The edge probe sends a credential-free GET on both
address families to each node and the shared VIP. Require verified TLS,
a successful transfer and exactly 403. A denial alone cannot establish
which rule answered, authenticated forwarding or delivery. Never substitute
a successful GET endpoint or disable certificate verification.

Obtain separate send authority for every live POST test, including
negative cases. Keep DNS publication and sender cutover separately scoped.

Check that the allowed source with absent or wrong credentials gets 401,
the wrong source or method gets 403, and only the intended authorized
POST reaches the backend with credentials stripped. Check both address
families. Failed authentication must not mark the upstream unhealthy.

## Supervision credential stage

The supervision-credential-only scope uses the same paired preflight, transaction and protected pipes as weekly staging. Preserve the existing weekly verifier. Use Monitoring's controller under `homelab-monitoring-observability/supervision/` as described in its README under “Inactive supervision pairing” to send two matching 84-byte references for monitoring-supervision. The new file is monitoring-supervision.users with the same root and caddy ownership and 0640 permissions. Verify both copies, preserve any partial state and stop on drift. Never add this account to the weekly wildcard. The credential stage changes no route.

For the separate replacement of 20-apprise.caddy keep each source pair in its own handle. Recheck the raw URI, upstream protection, denial matrix, both identity bindings and continued weekly access before and after replication. Restore the accepted predecessor on the authorized recovery branch. Do not remove a verifier in use. Keep Kuma separate.

### Kuma credential stage

Use the reviewed `kuma-credential-only` operation for inactive staging.
From the monitoring repository run
`python3 -IB supervision/scripts/pair_supervision.py --kuma --stage "$reviewed_pair" "$reviewed_outer"`
only under exact pairing approval. Preserve the accepted weekly and
supervision verifiers. Require a single root-owned 0640 kuma-weekly.users
in the caddy group on each proxy with the matching 73-byte account line.
Stop on any other match for kuma-weekly.users*, a partial result or drift.
Keep the monitor password root-only on the Pi. Inspect retained evidence
before recovery. Do not modify the running route during pairing.

For a fresh host use only the accounts in the accepted release. Before
adding the Kuma import, bind its single verifier on both nodes and verify
access under the restricted finalizer and Caddy identities. Keep the
shared source, exact URI and protected upstream unchanged. Return
authorization, denial and recovery evidence to Notification W-035.

### Supervision route replacement

The accepted fragment serves Nautobot weekly, supervision and Kuma weekly.
Restore the [Kuma verifier](#kuma-credential-stage) on both peers.
Restore [all four protected inputs](INSTALLATION.md#weekly-edge-prerequisite)
before selecting it. For an existing pair use approved custody. Never
repeat the original pairing or put verifiers in a release.

The restricted finalizer cannot open a literal private import. Reserve
`/etc/caddy/private/monitoring-supervision.users*` for exactly one file
named `monitoring-supervision.users`. Keep backup files elsewhere. Apply
the same checks on rotation. Reject extra matches, links, wrong ownership,
mode or account, unexpected access and serving-side import warnings.
Check all three verifiers privately across peers. Require the serving account
to load all three accounts and the correct local header. Preserve sync isolation.

Use the paired replacement sequence. Keep the weekly path unchanged.
Verify both selected manifests and both IP families on each node and
the VIP. A GET must return 403. On failure use only the runner's applicable
recovery branch and verify the authenticated parent and monitor recovery.
Stop on uncertain effects. Keep dispatcher deployment and live POST tests
separate from edge acceptance.

### Dashboard and repository sync credentials

Use one reviewed scope at a time. The alerts-credential-only scope stages
kuma-alerts.users. The reposync-credential-only scope stages
windows-reposync.users. Keep all earlier users and the other new identity
if present. Both scopes require matching protected reference pipes and
admission on each peer. Neither activates the proposed fragment. Stop
on duplicate imports, uncertain writes or failed verification.

Restore the [six current verifiers and node-specific header](INSTALLATION.md#weekly-edge-prerequisite)
on both proxies. For rollback, verify the imports required by the selected
parent and preserve the other credentials. Reconcile the [sender checks](https://github.com/Racerx323/homelab-notification/blob/main/apprise-api/docs/FLEET_SENDERS.md#shared-monitoring-host)
and select only a separately authorized operation. Keep private material
out of the publication.

### NTP checker replacement

Both NTP imports are part of the [installed route](INSTALLATION.md).
Restore both protected files before validation. For initial custody on
a six-user predecessor including Nautobot recurring, use
ntp51-credential-only and then ntp50-credential-only on the pair.
Each scope takes matching protected reference pipes. Verify .51 before
.50. Never derive the account from the length of the line. Require
ntp-release-51.users and ntp-release-50.users respectively with the same
private ownership and permissions as the other users. Each sender gets
only its own password. Keep the six existing users throughout. Stop on
missing, duplicate or unexpected files or an uncertain write. Reconcile
both nodes before resuming. Keep inactive files protected on a partial
stage. Do not replay or remove them automatically.

Use the application replacement path with the staged publisher described
in [implementation boundary](#implementation-boundary). Require the
eight users for the candidate and the original six on recovery. Check
both nodes and the VIP before switching either client. On a new system
provision all accounts for the selected release before validation.
Return per-sender delivery to [NTP W-018](https://github.com/Racerx323/homelab-ntp/blob/main/changes/2026-12-09-source-upgrades/WORK.md).
No removal of the HTTP listener follows from edge acceptance.

### Nautobot recurring protection

For new custody use the separate recurring-credential-only scope
for the verifier pair. Never repeat staging for activation. The accepted release already carries the recurring import.
Before serving, require exactly one matching file with the expected name,
root:caddy ownership, mode 0640 and a verified peer match. The restricted
sync process must remain unable to read it. The additional import belongs
only in the Pi 4 matcher alongside weekly authentication. Verify both
accounts separately and reject missing, swapped and invalid credentials.
Preserve both NTP imports independently of Nautobot.
The account is nautobot-recurring and its file is nautobot-recurring.users.
Keep it outside the weekly wildcard. Preserve every installed peer, including
either NTP account. Both nodes must admit the operation before handoff.
Never supply a weekly password or mobile backend header. Keep the current
sender active until custody, explicit route import, delivery and queue
recovery are verified. A successful isolated check grants no live access.
