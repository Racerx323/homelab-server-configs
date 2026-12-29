#!/usr/bin/env bash

set -Eeuo pipefail
set +x
umask 077
PATH=/usr/bin:/bin
export PATH
readonly PATH

readonly deployment_window_regression_prefix=deployment_window_policy_regression
deployment_window_regression_test_directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
readonly deployment_window_regression_test_directory
readonly deployment_window_regression_policy=$deployment_window_regression_test_directory/deployment-window-policy.sh
deployment_window_regression_root=$(mktemp -d /tmp/deployment-window-regression.XXXXXX)
readonly deployment_window_regression_root
trap 'rm -rf -- "$deployment_window_regression_root"' EXIT INT TERM

deployment_window_regression_policy_accepts() {
    DEPLOYMENT_WINDOW_TEST_MODE=1 DEPLOYMENT_WINDOW_TEST_ROOT=$deployment_window_regression_root \
        /bin/bash "$deployment_window_regression_policy" --check >/dev/null 2>&1
}

deployment_window_regression_policy_rejects() {
    ! deployment_window_regression_policy_accepts
}

deployment_window_regression_record() {
    local deployment_window_regression_label=$1

    shift
    if "$@"; then
        printf '%s_check_%s=true\n' "$deployment_window_regression_prefix" \
            "$deployment_window_regression_label"
        return 0
    fi
    printf '%s_check_%s=false\n' "$deployment_window_regression_prefix" \
        "$deployment_window_regression_label" >&2
    return 1
}

deployment_window_regression_write_registry() {
    local deployment_window_regression_state=$1
    local deployment_window_regression_action=$2
    local deployment_window_regression_result=$3
    local deployment_window_regression_tag=$4

    printf '%s\n' \
        $'schema_version\tcomponent\tcomponent_root\tplan\thistory\tsuccessor_registry\tcoverage_registry\twindow_state\taction\tterminal_result\tarchive_tag' \
        "1"$'\t'"caddy"$'\t'"Caddy"$'\t'"Caddy/docs/plan.md"$'\t'"Caddy/HISTORY.md"$'\t'"Caddy/manifests/deployable-successor.tsv"$'\t'"Caddy/manifests/deployable-successor-coverage.tsv"$'\t'"$deployment_window_regression_state"$'\t'"$deployment_window_regression_action"$'\t'"$deployment_window_regression_result"$'\t'"$deployment_window_regression_tag" \
        >"$deployment_window_regression_root/Caddy/manifests/deployment-streams.tsv"
}

deployment_window_regression_write_successor() {
    local deployment_window_regression_status=$1
    local deployment_window_regression_action=$2

    printf '%s\n' \
        $'schema_version\tstatus\taction\toperation_spec\ttransaction\touter_runner\tstate_contract\tstate_sha256\tcoverage\tregression' \
        "2"$'\t'"$deployment_window_regression_status"$'\t'"$deployment_window_regression_action"$'\t'"-"$'\t'"-"$'\t'"-"$'\t'"-"$'\t'"-"$'\t'"Caddy/manifests/deployable-successor-coverage.tsv"$'\t'"-" \
        >"$deployment_window_regression_root/Caddy/manifests/deployable-successor.tsv"
}

install -d -m 0700 \
    "$deployment_window_regression_root/Caddy/docs" \
    "$deployment_window_regression_root/Caddy/manifests" \
    "$deployment_window_regression_root/Caddy/scripts" \
    "$deployment_window_regression_root/Caddy/tests"
printf '# Plan\n' >"$deployment_window_regression_root/Caddy/docs/plan.md"
# History fixtures contain literal Markdown backticks.
# shellcheck disable=SC2016
printf '%s\n' '# History' '## Current' 'Action: `35`' \
    'Status: terminal-pending; result: failed-consumed.' 'Tag: `caddy-action35-terminal` (planned).' \
    >"$deployment_window_regression_root/Caddy/HISTORY.md"
printf '{"profiles":{}}\n' >"$deployment_window_regression_root/Caddy/tests/focused-validation.yaml"
printf '%s\n' $'scenario\tphase\tentrypoint\texpectation\tdecision-evidence\traw-evidence' \
    >"$deployment_window_regression_root/Caddy/manifests/deployable-successor-coverage.tsv"
candidate_registry=$deployment_window_regression_root/Caddy/manifests/deployment-candidates.tsv
readonly candidate_registry
printf '%s\n' $'schema_version\taction\towner\tchange\tfragment\tsource_sha256\tbaseline_sha256' >"$candidate_registry"
deployment_window_regression_write_successor none -
deployment_window_regression_write_registry terminal-pending 35 failed-consumed \
    caddy-action35-terminal
deployment_window_regression_record terminal_pending_accepts \
    deployment_window_regression_policy_accepts || exit 1

profile_file=$deployment_window_regression_root/Caddy/tests/focused-validation.yaml
mv "$profile_file" "$profile_file.saved"
deployment_window_regression_record missing_profile_rejected \
    deployment_window_regression_policy_rejects || exit 1
printf 'invalid\n' >"$profile_file"
deployment_window_regression_record malformed_profile_rejected \
    deployment_window_regression_policy_rejects || exit 1
mv "$profile_file.saved" "$profile_file"

# Pending outcomes must match history even without a planned archive.
deployment_window_regression_write_registry terminal-pending 35 failed-consumed -
deployment_window_regression_record conflicting_tag_rejected \
    deployment_window_regression_policy_rejects || exit 1
sed -i '/^Tag:/d' "$deployment_window_regression_root/Caddy/HISTORY.md"
deployment_window_regression_record untagged_failure_accepts \
    deployment_window_regression_policy_accepts || exit 1
for outcome in accepted manual-intervention; do
    deployment_window_regression_write_registry terminal-pending 35 "$outcome" -
    deployment_window_regression_record "mismatched_${outcome}_rejected" \
        deployment_window_regression_policy_rejects || exit 1
    sed -i "s/result: .*\./result: $outcome./" "$deployment_window_regression_root/Caddy/HISTORY.md"
    deployment_window_regression_record "untagged_${outcome}_accepts" \
        deployment_window_regression_policy_accepts || exit 1
done
sed -i 's/result: manual-intervention\./result: failed-consumed./' "$deployment_window_regression_root/Caddy/HISTORY.md"
deployment_window_regression_write_registry terminal-pending 35 failed-consumed -

printf '# prohibited numbered implementation\n' \
    >"$deployment_window_regression_root/Caddy/scripts/apply-action35.sh"
deployment_window_regression_record terminal_with_action_file_rejected \
    deployment_window_regression_policy_rejects || exit 1
rm -f -- "$deployment_window_regression_root/Caddy/scripts/apply-action35.sh"

sed -i 's/^Status: terminal-pending/Status: closed/' "$deployment_window_regression_root/Caddy/HISTORY.md"
printf '%s\n' '## Previous' 'Status: terminal-pending; result: failed-consumed.' >>"$deployment_window_regression_root/Caddy/HISTORY.md"
deployment_window_regression_record mismatched_history_entry_rejected \
    deployment_window_regression_policy_rejects || exit 1
deployment_window_regression_write_successor defined 35
printf '%s\n' $'defined\taccepted-path\ttransaction\treach\tdecisions/defined.tsv\traw/defined.txt' \
    >>"$deployment_window_regression_root/Caddy/manifests/deployable-successor-coverage.tsv"
deployment_window_regression_write_registry defined 35 - -
deployment_window_regression_record defined_accepts \
    deployment_window_regression_policy_accepts || exit 1

# Two independent replacements can coexist with the selected operation.
(
    cd "$deployment_window_regression_root"
    mkdir -p changes/example Caddy/proposals Caddy/configs/caddy/conf.d
    touch changes/example/WORK.md
    printf 'base\n' >Caddy/configs/caddy/Caddyfile
    for name in 10-first.caddy 20-second.caddy; do
        printf 'original\n' >"Caddy/configs/caddy/conf.d/$name"
        printf 'proposal\n' >"Caddy/proposals/$name"
    done
    for name in Caddyfile conf.d/10-first.caddy conf.d/20-second.caddy; do
        path=Caddy/configs/caddy/$name
        printf '%s\t%s\t%s\t-\tproduction-current\n' "$path" "$name" "$(sha256sum "$path" | cut -d' ' -f1)"
    done >Caddy/manifests/caddy-release-source.tsv
    parent=$(sha256sum Caddy/manifests/caddy-release-source.tsv | cut -d' ' -f1)
    proposed=$(sha256sum Caddy/proposals/10-first.caddy | cut -d' ' -f1)
    for name in 10-first 20-second; do
        printf '1\t%s\tchanges/example/WORK.md\treplace\t%s.caddy\t%s\t%s\n' "$name" "$name" "$proposed" "$parent"
    done >>"$candidate_registry"
    deployment_window_regression_record parallel_registrations deployment_window_regression_policy_accepts
    prepare_candidate() {
        DEPLOYMENT_WINDOW_TEST_MODE=1 DEPLOYMENT_WINDOW_TEST_ROOT=$deployment_window_regression_root \
            /bin/bash "$deployment_window_regression_policy" --prepare "$1"
    }
    prepared=$(prepare_candidate 20-second 2>/dev/null)
    [[ "$prepared" = /tmp/caddy-candidate.* ]]
    trap 'rm -rf -- "$prepared"' EXIT
    cmp Caddy/proposals/20-second.caddy "$prepared/conf.d/20-second.caddy"
    cmp Caddy/configs/caddy/conf.d/10-first.caddy "$prepared/conf.d/10-first.caddy"
    if prepare_candidate 35 >/dev/null 2>&1; then exit 1; fi
    if prepare_candidate 999 >/dev/null 2>&1; then exit 1; fi
    sed -i 's/20-second\t/10-first\t/' "$candidate_registry"
    deployment_window_regression_record duplicate_candidate deployment_window_regression_policy_rejects
    sed -i '3s/10-first\t/35\t/' "$candidate_registry"
    deployment_window_regression_record selected_collision deployment_window_regression_policy_rejects
    sed -i '3s/35\t/20-second\t/' "$candidate_registry"
    echo drift >>Caddy/proposals/10-first.caddy
    if prepare_candidate 10-first >/dev/null 2>&1; then exit 1; fi
    independent=$(prepare_candidate 20-second 2>/dev/null)
    cmp "$prepared/conf.d/10-first.caddy" "$independent/conf.d/10-first.caddy"
    rm -rf -- "$independent"
    sed -i '$d' Caddy/proposals/10-first.caddy
    echo drift >>Caddy/configs/caddy/Caddyfile
    if prepare_candidate 20-second >/dev/null 2>&1; then exit 1; fi
    echo drift >>Caddy/manifests/caddy-release-source.tsv
    if prepare_candidate 20-second >/dev/null 2>&1; then exit 1; fi
    echo drift >>Caddy/proposals/20-second.caddy
    deployment_window_regression_record proposal_drift deployment_window_regression_policy_rejects
    sed -i '2,$d' "$candidate_registry"
)

deployment_window_regression_write_successor defined 35a
deployment_window_regression_record mismatched_successor_rejected \
    deployment_window_regression_policy_rejects || exit 1

printf '%s\n' $'scenario\tphase\tentrypoint\texpectation\tdecision-evidence\traw-evidence' \
    >"$deployment_window_regression_root/Caddy/manifests/deployable-successor-coverage.tsv"
deployment_window_regression_write_successor none -
deployment_window_regression_write_registry clean - - caddy-action35-terminal
deployment_window_regression_record clean_accepts \
    deployment_window_regression_policy_accepts || exit 1

printf '# historical action\n' \
    >"$deployment_window_regression_root/Caddy/scripts/apply-action35.sh"
deployment_window_regression_record clean_with_action_rejected \
    deployment_window_regression_policy_rejects || exit 1
rm -f -- "$deployment_window_regression_root/Caddy/scripts/apply-action35.sh"

printf '%s\n' \
    $'1\tduplicate\tCaddy2\tCaddy/docs/plan.md\tCaddy/HISTORY.md\tCaddy/manifests/deployable-successor.tsv\tCaddy/manifests/deployable-successor-coverage.tsv\tclean\t-\t-\t-' \
    >>"$deployment_window_regression_root/Caddy/manifests/deployment-streams.tsv"
deployment_window_regression_record duplicate_stream_rejected \
    deployment_window_regression_policy_rejects || exit 1

printf '%s_complete=true\n' "$deployment_window_regression_prefix"
