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
Restore the prior trusted set and repeat checks if validation fails.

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
checks above against the new fingerprint. On partial replacement restore
all three files before reload. After failed serving checks restore the
previous set, validate, reload and verify both sites. Stop the fleet on
unproven recovery. Qualify these branches offline before live use.

### Key permissions and replacement

Install the private key as root:root 0600 on every build and replacement.
Check link count, effective unprivileged denial and both active vhosts.
Require a fresh key after the December 25 exposure. Reissuing the leaf
with the same key leaves that risk unresolved. Coordinate overlap and
revocation across all consumers.

The [file transaction](scripts/wildcard.py) takes a reviewed baseline and
the Webmin material verifier. The owner must supply syntax, graceful
reload and application probes. It remains an offline component until
the host adapter verifies site identity, ACLs, both network families
and recovery after interruption. Keep the protected backup until release.
