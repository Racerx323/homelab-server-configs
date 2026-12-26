#!/usr/bin/env bash

set -Eeuo pipefail
set +x
umask 077
PATH=/usr/bin:/bin
export PATH
readonly PATH

readonly prefix=focused_container_wrapper
readonly validation_image=localhost/caddy-ha-validation:latest

test_directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
readonly test_directory
readonly caddy_root=${test_directory%/tests}
readonly repository_root=${caddy_root%/Caddy}
readonly workspace_root=${repository_root%/homelab-server-configs}
readonly containerfile="$test_directory/Containerfile"

if [[ -n "${CADDY_FOCUSED_HOST_EVIDENCE_DIR:-}" ]]; then
    host_evidence_root=$CADDY_FOCUSED_HOST_EVIDENCE_DIR
    case "$host_evidence_root" in
        /tmp/caddy-focused-validation.*/debian-evidence) ;;
        *)
            printf '%s_invalid_evidence_path=true\n' "$prefix" >&2
            exit 64
            ;;
    esac
    [[ ! -L "$host_evidence_root" ]] || exit 64
    install -d -m 0700 -- "$host_evidence_root"
else
    host_evidence_root=$(mktemp -d /tmp/caddy-focused-container-evidence.XXXXXX)
    chmod 0700 "$host_evidence_root"
fi
readonly host_evidence_root

focused_container_image=$validation_image

select_authentication_container() {
    case ",$1," in
        *,current-serving-health,* | *,Caddy/tests/serving-health-regression.sh,* | *,Caddy/tests/serving-health-installation-production-path-regression.sh,* | *,certificate-release,* | *,Caddy/tests/certificate-release-regression.sh,* | *,authentication-resilience,* | *,Caddy/tests/authentication-resilience-integration.sh,* | *,Caddy/tests/authentication-secret-regression.sh,*)
            focused_container_image=localhost/caddy-auth-validation:latest
            ;;
    esac
}

run_container() {
    local focused_container_status=0 focused_fixture_path=${CADDY_ACCEPTED_RECONCILER_FIXTURE:-}
    local -a focused_fixture_args=()
    if [[ -n "$focused_fixture_path" ]]; then
        [[ "$focused_fixture_path" =~ ^/[A-Za-z0-9_./-]+$ && -f "$focused_fixture_path" && ! -L "$focused_fixture_path" ]] || return 64
        focused_fixture_args=(--volume "$focused_fixture_path:/accepted-reconciler.sh:ro"
            --env CADDY_ACCEPTED_RECONCILER_FIXTURE=/accepted-reconciler.sh)
    fi
    if [[ -n "${CADDY_ACCEPTED_PUBLISHER_FIXTURE:-}" ]]; then
        [[ "$CADDY_ACCEPTED_PUBLISHER_FIXTURE" =~ ^/[A-Za-z0-9_./-]+$ && -f "$CADDY_ACCEPTED_PUBLISHER_FIXTURE" && ! -L "$CADDY_ACCEPTED_PUBLISHER_FIXTURE" ]] || return 64
        focused_fixture_args+=(--volume "$CADDY_ACCEPTED_PUBLISHER_FIXTURE:/accepted-publisher.sh:ro")
    fi
    podman run --rm --network none \
        --env CADDY_VALIDATION_CONTAINER=1 \
        --env CADDY_FOCUSED_EVIDENCE_ROOT=/evidence \
        --volume "$workspace_root:/workspace:ro" \
        --volume "$host_evidence_root:/evidence" \
        "${focused_fixture_args[@]}" "$@" || focused_container_status=$?
    printf '%s_evidence_path=%s\n' "$prefix" "$host_evidence_root"
    return "$focused_container_status"
}

record_gate() {
    local gate_label=$1

    shift
    if "$@"; then
        printf '%s_gate_%s=true\n' "$prefix" "$gate_label"
        return 0
    fi
    printf '%s_gate_%s=false\n' "$prefix" "$gate_label" >&2
    return 1
}
source_contract() {
    grep -Fqx 'ENTRYPOINT ["/bin/bash"]' "$containerfile" || return 1
    grep -Fq -- '--network none' "$0" || return 1
    grep -Fq -- '--env CADDY_VALIDATION_CONTAINER=1' "$0" || return 1
    # These patterns intentionally match literal wrapper source.
    # shellcheck disable=SC2016
    grep -Fq -- '"$workspace_root:/workspace:ro"' "$0" || return 1
    grep -Fq -- "'$1'" "$0" || return 1
    # shellcheck disable=SC2016
    grep -Fq 'exec /bin/bash "$1"' "$0" || return 1
    # shellcheck disable=SC2016
    ! grep -Eq '"\$validation_image"[[:space:]]+/bin/bash' "$0" || return 1
    grep -Fq -- '--network none' "$0" || return 1
    grep -Fq -- '--phase container --container never' "$0" || return 1
}

case "${1:-}" in
    --self-test)
        [[ $# -eq 1 ]] || exit 64
        record_gate container_entrypoint_exact grep -Fqx \
            'ENTRYPOINT ["/bin/bash"]' "$containerfile"
        # The child Bash expands its positional parameter.
        # shellcheck disable=SC2016
        record_gate wrapper_source_contract source_contract \
            'cd /workspace/homelab-server-configs && exec /bin/bash "$1"'
        printf '%s_self_test_complete=true\n' "$prefix"
        exit 0
        ;;
    --profiles)
        [[ $# -eq 2 && "$2" =~ ^[a-z0-9-]+(,[a-z0-9-]+)*$ ]] || exit 64
        select_authentication_container "$2"
        # The child Bash expands its positional parameter.
        # shellcheck disable=SC2016
        run_container \
            "$focused_container_image" -lc \
            'cd /workspace/homelab-server-configs && exec /bin/bash Caddy/tests/run-focused.sh --profiles "$1" --phase container --container never' \
            _ "$2"
        exit $?
        ;;
    "")
        printf 'Usage: %s TEST_SCRIPT | --profiles CSV\n' "${0##*/}" >&2
        exit 64
        ;;
esac

[[ $# -eq 1 ]] || {
    printf 'Usage: %s TEST_SCRIPT | --profiles CSV\n' "${0##*/}" >&2
    exit 64
}
requested_script=$1
readonly requested_script
[[ "$requested_script" != /* ]] || {
    printf 'TEST_SCRIPT must be repository-relative.\n' >&2
    exit 64
}
resolved_script=$(realpath -e -- "$repository_root/$requested_script")
readonly resolved_script
case "$resolved_script" in
    "$test_directory"/*.sh) ;;
    *)
        printf 'TEST_SCRIPT must be a regular Caddy/tests shell entry point.\n' >&2
        exit 64
        ;;
esac
[[ -f "$resolved_script" && ! -L "$repository_root/$requested_script" ]] || exit 64
relative_script=${resolved_script#"$repository_root"/}
readonly relative_script
readonly container_script=/workspace/homelab-server-configs/$relative_script

select_authentication_container "$relative_script"
# The child Bash expands its positional parameter.
# shellcheck disable=SC2016
run_container \
    "$focused_container_image" -lc \
    'cd /workspace/homelab-server-configs && exec /bin/bash "$1"' \
    _ "$container_script"
