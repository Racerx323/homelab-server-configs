# Future reverse-proxy fragment generator project prompt

First establish what the [routine onboarding procedure](APPLICATION_ONBOARDING.md)
cannot do with the [supported template](../templates/reverse-proxy.caddy.example).
Describe a deterministic noninteractive proposal tool only if it removes
repeated work. Stop at design review. Do not implement, select an application,
edit DNS, contact nodes, register a successor, define an operation or publish.

## Input contract

Use the [approval inventory](APPLICATION_ONBOARDING.md#approval-inventory)
and [template contract](APPLICATION_ONBOARDING.md#template-contract) for one
versioned specification with exact keys. Resolve owner, slug, ordering,
FQDN, DNS intent, upstream addresses and protocol, balancing, Host,
authentication, dual-stack client networks, active and passive health rules,
timeouts, TLS identity, SNI and trust. Document unknowns instead of guessing.

Reject missing, unknown, duplicate, unsafe, binary, unbounded or secret
values, invalid addresses and CIDRs, control characters, linked files,
unapproved paths and disabled TLS verification. Separate upstreams with
different identities or trust roots. Decide whether to retain the specification
before proposing a repository path.

## Renderer contract

Validate identity and revision against [accepted sources](../manifests/caddy-release-source.tsv).
Reject slug and site collisions. Render only approved tokens without evaluating
input. Write exactly one deterministic `20-<application>.caddy` in a protected
caller-provided directory under `/tmp`. Reject unresolved tokens. Preserve
dual-stack binds, access and default-deny order, Host, health and timeout
policy. Omit TLS for HTTP and verify HTTPS with approved trust and SNI.
Return bounded paths, hashes and validation results without secrets or certificates.

## External inventory and orchestration boundary

Compare Git, Nautobot, NetBox and other approved inventory sources. Assign
one owner per field. Require stable identity, revision, provenance and approval
at the adapter boundary. Keep secrets external. Compare Ansible Core, AWX,
Semaphore UI, Rundeck and a dedicated runner only against demonstrated needs.
No webhook or inventory event may contact nodes or publish changes.

## Temporary-release validation

Assemble the complete layout and imports from reviewed inputs, including
approved TLS material and any local CA. Reject extra, missing, malformed or
linked files. Adapt and validate both environments with a compatible Caddy.
Verify shared VIP routing, denied clients (403), unknown hosts (421) and
[DNS intent](APPLICATION_ONBOARDING.md#dns-record-gate), including A and AAAA,
the single canonical PTR per address and matching forward resolution.

## Lifecycle and inventory transitions

Keep operator decisions distinct for intent, proposal, reviewed repository
change, deployment definition and live authorization. Map actors and collision
handling through the [immutable candidate, activation and recovery](PROTOCOL_V2_RELEASE_LIFECYCLE.md).
Recheck parent and concurrent edits before promotion. Only accepted results
can update live inventories. Temporary validation creates no revision.

## Test design

Exercise the real entrypoint with HTTP, verified HTTPS, one and multiple
same-identity upstreams and each rejection boundary. Check repeatable hashes,
validation failures, interrupted writes, SIGTERM, cleanup and zero changes
outside the output root, including inventories, releases, DNS and nodes.
Substitute only unavailable dependencies and observe effects directly.

## Required deliverables

Return a proposed schema with synthetic examples, CLI and exit statuses,
rendering and temporary validation design, ownership and transition map,
security, concurrency and cleanup rules, test plan and approval boundaries.

## Authentication resilience follow-up

Preserve the [authentication policy](caddy_plan-v1.1.md#authentication-availability-contract)
and [login rejection and retry checks](APPLICATION_ONBOARDING.md#authentication-rejection-and-retry-gate).
Syntax validation cannot establish login acceptance.
