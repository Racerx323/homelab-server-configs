# Apache component

J1-SVMF serves [ntpviz](configs/002-ntpviz.local.theama.co-ssl.conf)
and Munin directly over HTTPS. The [permanent dashboard](../../homelab-ntp/ntpsec/docs/PRODUCTION-READINESS.md)
superseded the temporary trial. NTP owns plotting and collection.
Apache owns publication. DNS and ingress remain with their owners.

## Manual wildcard renewal

Use the [fleet inventory](../../homelab-docs/docs/ssls-wildcard-renewal-review.md#fleet-renewal-inventory).
On December 25 both enabled vhosts served the same trusted leaf over
IPv4 and IPv6. Keep direct Apache for this renewal. Before a separately
authorized change, compare enabled certificate, key and chain directives
with source and preserve the prior files and permissions. Stage the
reviewed matching set, verify native syntax and vhost selection before
graceful reload. Check each SNI, both IP families, Munin HTML, CSS,
FastCGI graphs and ntpviz plots. Verify allowed and denied sources.
Never restore an exposed key. Follow the recovery rules below.

Moving the front door to Caddy could centralize client TLS and HA routing.
Both sites would still depend on SVMF. Keeping trusted backend HTTPS
would retain an Apache renewal obligation. Terminating TLS only at Caddy
would require a separately protected backend and an explicit trust decision.
Both sites restrict clients by source with different allowed networks.
A proxy would change the observed peer. Before migration, prove equivalent
per-site access, direct-bypass denial, trusted proxy handling, graph paths,
redirects, health checks and reversible DNS changes on both families.
Revisit if central access policy or backend redundancy justifies the work.

## Munin ownership

This component owns the [Munin vhost](configs/001-munin.theama.co-ssl.conf),
its [minimal IPv6 access proposal](docs/munin-ipv6-access-review.md) and the
[sealed deployment workflow](docs/acl-deployment.md). The four LAN ULA /64
additions were deployed and sampled dual-stack HTML/CSS/PNG access accepted
under `svmf-apache-acl-20261020-v1`. The consumed approval is not reusable.

[deploy_acl.py](scripts/deploy_acl.py) is the controller and detached target
transaction. [Offline contracts](tests/test_deploy_acl.py) test proof validation
and recovery boundaries. The [native fixture](tests/native_acl.py) uses real
Apache, FastCGI, SSH and systemd in a Podman container with external networking
disabled. Its synthetic certificate/content and loopback LAN addresses do not
establish production or every-client acceptance.

Before a live execution, qualify the current executable bytes, pin all inputs
into a new bundle and obtain approval for its exact SHA-256. Production Apache
changes, static host networking, DNS and Munin registration remain separate
stages. Do not replay consumed captures or installers.

## SVMF renewal prerequisites

On a fresh J1-SVMF build or upgrade, provision the
[host inventory](../inventory/prod/hosts/svmf.yaml) renewal packages
before running [the transaction](scripts/wildcard.py) or its recovery.
The host uses Debian system Python for X.509 parsing and public key
comparison. Bookworm installs `python3-cffi-backend` with
`python3-cryptography`. Apache serves requests independently of Python.
Keep the controller's Webmin material checks separate.

Review the simulated changes before installing. Use current supported
Debian packages. Check dependency resolution again on an OS upgrade.

```bash
apt-get -s --no-install-recommends install python3-cryptography
sudo apt-get --no-install-recommends install python3-cryptography
dpkg-query -W python3-cryptography python3-cffi-backend
/usr/bin/python3 -IB -c 'from cryptography import x509; from cryptography.hazmat.primitives import serialization'
```

If the import fails, repair the host packages before changing any TLS file.
Keep both packages available through recovery. The module installation
requires no Apache reload.

## Automated wildcard replacement

[W-017](../changes/2026-12-20-pihole-foundation/WORK.md) covers J1-SVMF
as a separate installation after manual issuance. Keep Apache direct.
Reuse the reviewed material validation in [Webmin](../Webmin/scripts/webmin_renew.py)
without its target installer. Bind both enabled SNI names to one matching
leaf, key and intermediate set under `/etc/ssl/local.theama.co`.
Reject unexpected aliases, links, owner or mode drift and mixed generations.

Stage the complete set beside the originals. Preserve metadata and a
protected recovery copy. Serialize replacement under one lock. Validate
syntax and vhost selection before one graceful reload. Run the manual
checks above against the new fingerprint.

For an exposed prior key use [the attended SVMF controller](scripts/activate_svmf.py)
with the reviewed input and a fresh private receipt directory. It checks
admission by default. Only the approved switch uses `--activate`.
This branch permits one completion of a recognized partial file switch
using the reviewed new files. It retains a protected evidence copy.
On failed reload, unknown state or failed verification, hold the fleet
and reconcile service and files. Never replay or restore the exposed pair.

### Key permissions and replacement

Install the private key as root:root 0600 on every build and replacement.
Check link count, effective unprivileged denial and both active vhosts.
Require a fresh key after the December 25 exposure. Reissuing the leaf
with the same key leaves that risk unresolved. Coordinate overlap and
revocation across all consumers.

The [file transaction](scripts/wildcard.py) takes a reviewed baseline and
the Webmin material verifier. For the staged replacement pass
`functools.partial(webmin_renew.staged_material, previous=review["previous"])`
as `material`. This checks the current leaf and reads the replacement from
NEXT before comparing the candidate files.
Use the [SVMF adapter](scripts/svmf_renew.py) for syntax, graceful reload
and trusted application probes. Compare its current observation with
the independently reviewed site files and host identity. Bind the current
boot and service invocation at admission. Keep the independent review
record private. It binds host, both enabled site hashes, exact installed
and candidate file hashes, previous leaf and candidate DER identity.
Compare installed bytes exactly, including key serialization. Verify denied
clients externally and keep protected backups until retirement approval.

### Interrupted renewal

Preserve the lock and backup on interruption. A `.forward-` backup is
evidence only. Never pass it to the rollback procedure. The following
procedure applies only to independently eligible unexposed generations.
Reconcile the admitted host, boot, service, operation phase and current
serving state first. An approved recovery caller can invoke
`recover_interrupted` with the exact backup referenced by the lock and
the independently reviewed old and candidate file digests. Never derive
expected digests from the files being recovered. Stop on a busy or
empty lock, unrecognized files, incomplete backup or unusable old leaf.
Do not retry the switch. Verify syntax, reload and check both vhosts
and their applications before releasing recovery. Escalate any failure
with the originals retained. The helper needs an external caller.

### Isolated renewal check

From the server repository run `python3 -B Apache2/tests/native_wildcard.py`
with the reviewed local svmf-apache-acl Bookworm image and rootless Podman.
The workstation uses disposable key pairs. The networkless container
uses both site files, dual-stack TLS, graceful reload, rejected activation
and recovery after worker death. At production admission repeat the external ACL and content checks.
Verify backup eligibility and independent access before the switch.
