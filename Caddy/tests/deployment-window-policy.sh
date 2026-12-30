#!/usr/bin/env bash

set -Eeuo pipefail
set +x
umask 077
PATH=/usr/bin:/bin
export PATH
readonly PATH

readonly deployment_window_prefix=deployment_window_policy
deployment_window_test_directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
readonly deployment_window_test_directory
readonly deployment_window_default_root=${deployment_window_test_directory%/Caddy/tests}

if [[ -n "${DEPLOYMENT_WINDOW_TEST_ROOT:-}" ]]; then
    [[ "${DEPLOYMENT_WINDOW_TEST_MODE:-}" = 1 ]] || exit 64
    [[ "$DEPLOYMENT_WINDOW_TEST_ROOT" = /tmp/* ]] || exit 64
    deployment_window_repository_root=$DEPLOYMENT_WINDOW_TEST_ROOT
else
    deployment_window_repository_root=$deployment_window_default_root
fi
readonly deployment_window_repository_root
readonly deployment_window_registry=${DEPLOYMENT_WINDOW_REGISTRY:-$deployment_window_repository_root/Caddy/manifests/deployment-streams.tsv}

deployment_window_record_check() {
    local deployment_window_label=$1

    shift
    if "$@"; then
        printf '%s_check_%s=true\n' "$deployment_window_prefix" "$deployment_window_label"
        return 0
    fi
    printf '%s_check_%s=false\n' "$deployment_window_prefix" "$deployment_window_label" >&2
    return 1
}

deployment_window_regular_file() {
    local deployment_window_path=$1

    [[ -f "$deployment_window_path" && ! -L "$deployment_window_path" ]]
}

deployment_window_schema_valid() {
    deployment_window_regular_file "$deployment_window_registry" || return 1
    [[ "$(sed -n '1p' "$deployment_window_registry")" = $'schema_version\tcomponent\tcomponent_root\tplan\thistory\tsuccessor_registry\tcoverage_registry\twindow_state\taction\tterminal_result\tarchive_tag' ]] || return 1
    awk -F '\t' '
        NR == 1 { next }
        NF != 11 || $1 != "1" { invalid = 1; exit }
        $2 !~ /^[a-z][a-z0-9-]*$/ { invalid = 1; exit }
        $3 !~ /^[A-Za-z0-9][A-Za-z0-9._/-]*$/ || $3 ~ /(^|\/)\.\.?($|\/)/ { invalid = 1; exit }
        $4 !~ /^[A-Za-z0-9][A-Za-z0-9._/-]*\.md$/ { invalid = 1; exit }
        $5 !~ /^[A-Za-z0-9][A-Za-z0-9._/-]*\.md$/ { invalid = 1; exit }
        $6 !~ /^[A-Za-z0-9][A-Za-z0-9._/-]*\.tsv$/ { invalid = 1; exit }
        $7 !~ /^[A-Za-z0-9][A-Za-z0-9._/-]*\.tsv$/ { invalid = 1; exit }
        $8 !~ /^(clean|defined|terminal-pending)$/ { invalid = 1; exit }
        $9 !~ /^(-|[0-9]+[a-z0-9-]*)$/ { invalid = 1; exit }
        $10 !~ /^(-|accepted|failed-consumed|manual-intervention)$/ { invalid = 1; exit }
        $11 !~ /^(-|[a-z0-9][a-z0-9._-]*)$/ { invalid = 1; exit }
        seen_component[$2]++ || seen_root[$3]++ { invalid = 1; exit }
        END { exit invalid || NR <= 1 }
    ' "$deployment_window_registry"
}

deployment_window_successor_fields() {
    local deployment_window_successor=$1

    [[ "$(sed -n '1p' "$deployment_window_successor")" = $'schema_version\tstatus\taction\toperation_spec\ttransaction\touter_runner\tstate_contract\tstate_sha256\tcoverage\tregression' ]] || return 1
    [[ "$(wc -l <"$deployment_window_successor")" -eq 2 ]] || return 1
    awk -F '\t' 'NR == 2 && NF == 10 { print $2 "\t" $3 }' \
        "$deployment_window_successor"
}

deployment_window_action_files_valid() {
    local deployment_window_component_root=$1
    local deployment_window_path deployment_window_name

    while IFS= read -r deployment_window_path; do
        deployment_window_name=${deployment_window_path##*/}
        [[ "$deployment_window_name" =~ action[0-9] ]] || continue
        return 1
    done < <(
        find "$deployment_window_component_root" \
            \( -path '*/scripts/*' -o -path '*/manifests/*' -o -path '*/tests/*' \) \
            -type f -print | LC_ALL=C sort
    )

    return 0
}

deployment_window_stream_valid() {
    local deployment_window_component=$1
    local deployment_window_root_relative=$2
    local deployment_window_plan_relative=$3
    local deployment_window_history_relative=$4
    local deployment_window_successor_relative=$5
    local deployment_window_coverage_relative=$6
    local deployment_window_state=$7
    local deployment_window_action=$8
    local deployment_window_result=$9
    local deployment_window_tag=${10}
    local deployment_window_component_root=$deployment_window_repository_root/$deployment_window_root_relative
    local deployment_window_plan=$deployment_window_repository_root/$deployment_window_plan_relative
    local deployment_window_history=$deployment_window_repository_root/$deployment_window_history_relative
    local deployment_window_successor=$deployment_window_repository_root/$deployment_window_successor_relative
    local deployment_window_coverage=$deployment_window_repository_root/$deployment_window_coverage_relative
    local deployment_window_successor_status deployment_window_successor_action

    [[ -d "$deployment_window_component_root" && ! -L "$deployment_window_component_root" ]] || return 1
    deployment_window_regular_file "$deployment_window_plan" || return 1
    deployment_window_regular_file "$deployment_window_history" || return 1
    deployment_window_regular_file "$deployment_window_successor" || return 1
    deployment_window_regular_file "$deployment_window_coverage" || return 1
    [[ "$(sed -n '1p' "$deployment_window_coverage")" = $'scenario\tphase\tentrypoint\texpectation\tdecision-evidence\traw-evidence' ]] || return 1
    IFS=$'\t' read -r deployment_window_successor_status deployment_window_successor_action < <(
        deployment_window_successor_fields "$deployment_window_successor"
    ) || return 1

    case "$deployment_window_state" in
        clean)
            [[ "$deployment_window_action" = - && "$deployment_window_result" = - ]] || return 1
            [[ "$deployment_window_successor_status" = none && "$deployment_window_successor_action" = - ]] || return 1
            [[ "$(wc -l <"$deployment_window_coverage")" -eq 1 ]] || return 1
            if [[ "$deployment_window_tag" != - && "$deployment_window_repository_root" = "$deployment_window_default_root" ]]; then
                [[ "$(git -C "$deployment_window_repository_root" cat-file -t "refs/tags/$deployment_window_tag" 2>/dev/null)" = tag ]] || return 1
            fi
            ;;
        defined)
            [[ "$deployment_window_action" != - && "$deployment_window_result" = - && "$deployment_window_tag" = - ]] || return 1
            [[ "$deployment_window_successor_status" = defined && "$deployment_window_successor_action" = "$deployment_window_action" ]] || return 1
            [[ "$(wc -l <"$deployment_window_coverage")" -gt 1 ]] || return 1
            ;;
        terminal-pending)
            [[ "$deployment_window_action" != - && "$deployment_window_result" != - ]] || return 1
            [[ "$deployment_window_successor_status" = none && "$deployment_window_successor_action" = - ]] || return 1
            [[ "$(wc -l <"$deployment_window_coverage")" -eq 1 ]] || return 1
            awk -v action="$deployment_window_action" -v result="$deployment_window_result" -v tag="$deployment_window_tag" '
                /^##+ / { entry++; next }
                $0 == "Action: `" action "`" { owner[entry]++ }
                $0 == "Status: terminal-pending; result: " result "." { status[entry]++ }
                /^Tag:/ { tags[entry]++ }
                $0 == "Tag: `" tag "` (planned)." { archive[entry]++ }
                END {
                    for (i in owner) {
                        entries += owner[i]
                        valid_tag = tag == "-" ? !tags[i] : (tags[i] == 1 && archive[i] == 1)
                        if (i && status[i] == 1 && valid_tag) matches++
                    }
                    exit !(entries == 1 && matches == 1)
                }
            ' "$deployment_window_history" || return 1
            ;;
        *) return 1 ;;
    esac

    deployment_window_action_files_valid "$deployment_window_component_root" || return 1
    jq -e '
        [.profiles[].host_tests[], .profiles[].debian_tests[],
         .profiles[].shell_files[]] |
        any(test("(^|/)[^/]*action[0-9]")) | not
    ' "$deployment_window_component_root/tests/focused-validation.yaml" >/dev/null || return 1
    printf '%s_stream_%s=true\n' "$deployment_window_prefix" "$deployment_window_component"
}

deployment_window_streams_valid() {
    local deployment_window_schema deployment_window_component deployment_window_root
    local deployment_window_plan deployment_window_history deployment_window_successor
    local deployment_window_coverage deployment_window_state deployment_window_action
    local deployment_window_result deployment_window_tag

    while IFS=$'\t' read -r deployment_window_schema deployment_window_component \
        deployment_window_root deployment_window_plan deployment_window_history \
        deployment_window_successor deployment_window_coverage deployment_window_state \
        deployment_window_action deployment_window_result deployment_window_tag; do
        [[ "$deployment_window_schema" = schema_version ]] ||
            deployment_window_stream_valid "$deployment_window_component" \
                "$deployment_window_root" "$deployment_window_plan" \
                "$deployment_window_history" "$deployment_window_successor" \
                "$deployment_window_coverage" "$deployment_window_state" \
                "$deployment_window_action" "$deployment_window_result" \
                "$deployment_window_tag" || return 1
    done <"$deployment_window_registry"
}

# Registrations never change the runner, its pinned inputs or the live window.
deployment_proposal() {
    local proposal_action=$1 proposal_fragment=$2
    local directory=$deployment_window_repository_root/Caddy/proposals
    local variant=${proposal_action#*-}
    if [[ "$variant" =~ ^[a-z][a-z0-9-]*$ && -f "$directory/$variant/$proposal_fragment" ]]; then
        directory=$directory/$variant
    fi
    printf '%s/%s\n' "$directory" "$proposal_fragment"
}

deployment_window_candidates() {
    local root=$deployment_window_repository_root
    local registry=$root/Caddy/manifests/deployment-candidates.tsv
    local base=$root/Caddy/manifests/caddy-release-source.tsv
    local selected=${1:-}
    local active action owner change fragment proposed parent source state version
    deployment_window_regular_file "$registry" || return 1
    [[ "$(head -1 "$registry")" = $'schema_version\taction\towner\tchange\tfragment\tsource_sha256\tbaseline_sha256' ]] || return 1
    [[ "$(realpath -e "$registry")" = "$registry" ]] || return 1
    active=$(awk -F '\t' '$2=="caddy"{print $9}' "$deployment_window_registry") || return 1
    awk -F '\t' -v active="$active" '
        NR == 1 { next }
        NF != 7 || $1 != "1" || $2 !~ /^[0-9]+[a-z0-9-]*$/ || $2 == active || seen[$2]++ { exit 1 }
        $3 !~ /^changes\/[a-z0-9-]+\/WORK[.]md$/ || $4 !~ /^(add|replace)$/ { exit 1 }
        $5 !~ /^[0-9][0-9]-[a-z0-9-]+\.caddy$/ { exit 1 }
        length($6)!=64 || length($7)!=64 || ($6 $7) ~ /[^a-f0-9]/ { exit 1 }
    ' "$registry" || return 1
    [[ -z "$(tail -c 1 "$registry")" ]] || return 1
    while IFS=$'\t' read -r version action owner change fragment proposed parent; do
        [[ "$version" != schema_version ]] || continue
        [[ -z "$selected" || "$selected" = "$action" ]] || continue
        source=$(deployment_proposal "$action" "$fragment") || return 1
        deployment_window_regular_file "$root/$owner" || return 1
        [[ "$(realpath -e "$root/$owner")" = "$root/$owner" ]] || return 1
        deployment_window_regular_file "$source" || return 1
        [[ "$(realpath -e "$source")" = "$source" ]] || return 1
        [[ "$(sha256sum "$source" | cut -d' ' -f1)" = "$proposed" ]] || return 1
        deployment_window_regular_file "$base" || return 1
        state=registered
        if [[ "$(sha256sum "$base" | cut -d' ' -f1)" != "$parent" ]]; then
            state=stale
        fi
        printf '%s\t%s\t%s\n' "$action" "$state" "$owner"
    done <"$registry"
}

deployment_window_prepare() (
    local id=$1 root=$deployment_window_repository_root
    local recipe=$root/Caddy/manifests/deployment-candidates.tsv
    local base=$root/Caddy/manifests/caddy-release-source.tsv
    local version action owner change fragment proposed parent path relative digest _payload lifecycle
    local output found=0
    [[ "$id" =~ ^[0-9]+[a-z0-9-]*$ ]] || return 1
    IFS=$'\t' read -r version action owner change fragment proposed parent < <(
        awk -F '\t' -v id="$id" '$2==id {print}' "$recipe"
    ) || return 1
    [[ "$version" = 1 && -n "$owner" && "$action" = "$id" && "$(sha256sum "$base" | cut -d' ' -f1)" = "$parent" ]] || return 1
    output=$(mktemp -d /tmp/caddy-candidate.XXXXXXXX) || return 1
    trap 'rm -rf -- "$output"' EXIT
    # A config snapshot for offline testing only. Never include TLS, credentials or a publisher.
    while IFS=$'\t' read -r path relative digest _payload lifecycle; do
        [[ "$path" != '# source-path' ]] || continue
        [[ "$relative" = Caddyfile || "$relative" =~ ^conf[.]d/[a-z0-9-]+\.caddy$ ]] || return 1
        [[ "$path" = "Caddy/configs/caddy/$relative" && "$lifecycle" = production-current ]] || return 1
        [[ "$(realpath -e "$root/$path")" = "$root/$path" && ! -e "$output/$relative" ]] || return 1
        install -Dm0600 "$root/$path" "$output/$relative" || return 1
        [[ "$(sha256sum "$output/$relative" | cut -d' ' -f1)" = "$digest" ]] || return 1
        if [[ "$relative" = "conf.d/$fragment" ]]; then
            [[ "$digest" != "$proposed" ]] || return 1
            found=1
        fi
    done <"$base"
    [[ -f "$output/Caddyfile" && -z "$(tail -c 1 "$base")" ]] || return 1
    [[ "$change:$found" = add:0 || "$change:$found" = replace:1 ]] || return 1
    local proposal
    proposal=$(deployment_proposal "$action" "$fragment") || return 1
    install -Dm0600 "$proposal" "$output/conf.d/$fragment" || return 1
    [[ "$(sha256sum "$output/conf.d/$fragment" | cut -d' ' -f1)" = "$proposed" ]] || return 1
    printf '%s\n' "$output" || return 1
    trap - EXIT
)

case "${1:-}" in
    --check | --prepare)
        if [[ "$1" = --prepare ]]; then
            [[ $# -eq 2 ]] || exit 64
        else
            [[ $# -eq 1 ]] || exit 64
        fi
        if [[ "$1" = --prepare ]]; then
            exec 3>&1 1>&2
        fi
        deployment_window_record_check schema deployment_window_schema_valid || exit 1
        deployment_window_record_check streams deployment_window_streams_valid || exit 1
        deployment_window_record_check candidates deployment_window_candidates "${2:-}" || exit 1
        if [[ "$1" = --prepare ]]; then
            deployment_window_prepare "$2" >&3 || exit 1
            exit 0
        fi
        printf '%s_complete=true\n' "$deployment_window_prefix"
        ;;
    *)
        printf 'Usage: %s --check | --prepare ACTION\n' "${0##*/}" >&2
        exit 64
        ;;
esac
