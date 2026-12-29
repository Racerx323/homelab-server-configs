#!/usr/bin/env bash
# Sourced only by the two offline test entrypoints.
[[ "${BASH_SOURCE[0]}" != "$0" ]] || exit 64

web_health_unit_production_path_test() {
    : "${prefix:?}" "${web_health_unit:?}" "${web_health_unit_deployed_sha256:?}" "${web_health_unit_candidate_sha256:?}"
    local serving_health_test_root=${CADDY_PRODUCTION_PATH_EVIDENCE_ROOT:?missing evidence root}
    local serving_health_repo_root=$1
    local serving_health_payload=$serving_health_test_root/payload
    local serving_health_evidence=$serving_health_test_root/evidence
    local serving_health_target=$serving_health_test_root/target
    local serving_health_bin=$serving_health_test_root/bin
    local serving_health_systemctl=$serving_health_bin/systemctl
    local serving_health_journalctl=$serving_health_bin/journalctl
    local serving_health_sleep=$serving_health_bin/sleep
    local serving_health_candidate
    local serving_health_installed
    local serving_health_raw
    local serving_health_decision
    local serving_health_status
    local serving_health_scenario
    local serving_health_identity_root
    local serving_health_identity_status=0

    [[ "$serving_health_test_root" = /tmp/* && -d "$serving_health_test_root" &&
        ! -L "$serving_health_test_root" ]]
    chmod 0700 "$serving_health_test_root"
    install -d -m 0700 "$serving_health_test_root/raw" \
        "$serving_health_test_root/decisions" "$serving_health_payload/manifests" \
        "$serving_health_payload/repositories/homelab-server-configs/Caddy/systemd" \
        "$serving_health_evidence" "$serving_health_bin"
    install -d -m 0755 "$serving_health_target/etc/systemd/system"
    install -d -m 0700 "$serving_health_target/var/lib/caddy-apprise-queue"
    for serving_health_queue_directory in pending inflight dead-letter delivered; do
        install -d -m 0700 \
            "$serving_health_target/var/lib/caddy-apprise-queue/$serving_health_queue_directory"
    done

    serving_health_candidate=$serving_health_payload/repositories/homelab-server-configs/Caddy/systemd/caddy-pihole-web-health.service
    install -m 0600 \
        "$serving_health_repo_root/Caddy/systemd/caddy-pihole-web-health.service" \
        "$serving_health_candidate"
    {
        sed -n '1p' "$serving_health_repo_root/Caddy/manifests/serving-health-production.tsv"
        awk -F '\t' '$2 == "Caddy/systemd/caddy-pihole-web-health.service" { print }' \
            "$serving_health_repo_root/Caddy/manifests/serving-health-production.tsv"
    } >"$serving_health_payload/manifests/serving-health-production.tsv"
    install -m 0600 \
        "$serving_health_repo_root/Caddy/manifests/serving-health-quarantine-baseline.tsv" \
        "$serving_health_payload/manifests/serving-health-quarantine-baseline.tsv"

    serving_health_installed=$serving_health_target$web_health_unit
    sed -e '/^SupplementaryGroups=caddy-tls$/d' \
        -e 's|^ReadWritePaths=/var/lib/caddy-apprise-queue$|ReadWritePaths=/var/lib/caddy-apprise-queue /run/caddy-apprise|' \
        "$serving_health_candidate" >"$serving_health_installed"
    chmod 0644 "$serving_health_installed"
    [[ "$(sha256sum "$serving_health_installed" | awk '{ print $1 }')" = "$web_health_unit_deployed_sha256" ]]

    install -m 0700 "$serving_health_repo_root/Caddy/tests/web-health-command.sh" "$serving_health_systemctl"
    install -m 0700 "$serving_health_repo_root/Caddy/tests/web-health-command.sh" "$serving_health_journalctl"
    cat >"$serving_health_sleep" <<'SLEEP'
#!/usr/bin/env bash
set -Eeuo pipefail
[[ $# -eq 1 && "$1" =~ ^[0-9]+([.][0-9]+)?$ ]]
SLEEP
    chmod 0700 "$serving_health_systemctl" "$serving_health_journalctl" \
        "$serving_health_sleep"
    : >"$serving_health_test_root/systemctl.calls"
    : >"$serving_health_test_root/journalctl.calls"
    : >"$serving_health_test_root/service.journal"
    export CADDY_WEB_HEALTH_TEST_ROOT=$serving_health_test_root

    serving_health_raw=$serving_health_test_root/raw/web-unit-service-identity.txt
    serving_health_decision=$serving_health_test_root/decisions/web-unit-service-identity.tsv
    if [[ "$EUID" -eq 0 ]]; then
        serving_health_identity_root=$(mktemp -d /tmp/caddy-web-health-identity.XXXXXX)
        chown 62000:62000 "$serving_health_identity_root"
        install -m 0640 /dev/null "$serving_health_identity_root/caddy-ha"
        install -d -m 0700 "$serving_health_identity_root/queue"
        chown 0:62001 "$serving_health_identity_root/caddy-ha"
        chown 62000:62000 "$serving_health_identity_root/queue"
        if /usr/bin/setpriv --reuid 62000 --regid 62000 --clear-groups -- \
            test -r "$serving_health_identity_root/caddy-ha"; then
            serving_health_identity_status=1
        fi
        # The child Bash expands its positional parameters.
        # shellcheck disable=SC2016
        if ! /usr/bin/setpriv --reuid 62000 --regid 62000 --groups 62001 -- \
            /bin/bash -c 'test -r "$1" && : >"$2/write-test"' _ \
            "$serving_health_identity_root/caddy-ha" \
            "$serving_health_identity_root/queue"; then
            serving_health_identity_status=1
        fi
        if [[ "$serving_health_identity_status" -eq 0 ]]; then
            printf '%s\n' \
                'without_caddy_tls_readable=false' \
                'with_caddy_tls_readable=true' \
                'pi_primary_queue_writable=true' \
                'kernel_dac_execution=true' >"$serving_health_raw"
        fi
        chmod -R u+rwX -- "$serving_health_identity_root"
        rm -rf -- "$serving_health_identity_root"
        [[ "$serving_health_identity_status" -eq 0 ]]
    else
        grep -Fxq 'User=pi' "$serving_health_candidate"
        grep -Fxq 'Group=pi' "$serving_health_candidate"
        grep -Fxq 'SupplementaryGroups=caddy-tls' "$serving_health_candidate"
        printf '%s\n' \
            'kernel_dac_execution=requires-root-debian-batch' \
            'unit_identity_contract=true' >"$serving_health_raw"
    fi
    write_decision web-unit-service-identity accept 0 identity-access identity-access \
        "$serving_health_raw" "$serving_health_decision"

    for serving_health_scenario in preflight install accept rollback; do
        serving_health_raw=$serving_health_test_root/raw/web-unit-$serving_health_scenario.txt
        serving_health_decision=$serving_health_test_root/decisions/web-unit-$serving_health_scenario.tsv
        if CADDY_SERVING_HEALTH_PRODUCTION_PATH_TEST=1 \
            CADDY_SERVING_HEALTH_TARGET_ROOT=$serving_health_target \
            CADDY_SERVING_HEALTH_SYSTEMCTL_COMMAND=$serving_health_systemctl \
            CADDY_SERVING_HEALTH_JOURNALCTL_COMMAND=$serving_health_journalctl \
            CADDY_SERVING_HEALTH_SLEEP_COMMAND=$serving_health_sleep \
            CADDY_SERVING_HEALTH_WEB_OBSERVATION_ATTEMPTS=2 \
            CADDY_SERVING_HEALTH_WEB_OBSERVATION_DELAY=0 \
            /bin/bash "$serving_health_repo_root/Caddy/scripts/apply-serving-health-deployment.sh" \
            "web-unit-$serving_health_scenario" node-b "$serving_health_payload" \
            "$serving_health_evidence" >"$serving_health_raw" 2>&1; then
            serving_health_status=0
        else
            serving_health_status=$?
        fi
        write_decision "web-unit-$serving_health_scenario" accept \
            "$serving_health_status" success \
            "$([[ "$serving_health_status" -eq 0 ]] && printf success || printf failure)" \
            "$serving_health_raw" "$serving_health_decision"
        [[ "$serving_health_status" -eq 0 ]]
    done
    [[ "$(sha256sum "$serving_health_installed" | awk '{ print $1 }')" = "$web_health_unit_deployed_sha256" ]]
    grep -Fxq 'start caddy-pihole-web-health.service' \
        "$serving_health_test_root/systemctl.calls"
    grep -Fq 'timer invocation' "$serving_health_test_root/timer.journal"

    printf '# changed\n' >>"$serving_health_candidate"
    serving_health_raw=$serving_health_test_root/raw/web-unit-candidate-tamper.txt
    serving_health_decision=$serving_health_test_root/decisions/web-unit-candidate-tamper.tsv
    if CADDY_SERVING_HEALTH_PRODUCTION_PATH_TEST=1 \
        CADDY_SERVING_HEALTH_TARGET_ROOT=$serving_health_target \
        CADDY_SERVING_HEALTH_SYSTEMCTL_COMMAND=$serving_health_systemctl \
        /bin/bash "$serving_health_repo_root/Caddy/scripts/apply-serving-health-deployment.sh" \
        web-unit-install node-b "$serving_health_payload" "$serving_health_evidence" \
        >"$serving_health_raw" 2>&1; then
        serving_health_status=0
    else
        serving_health_status=$?
    fi
    write_decision web-unit-candidate-tamper reject "$serving_health_status" \
        "$web_health_unit_candidate_sha256" changed "$serving_health_raw" \
        "$serving_health_decision"
    [[ "$serving_health_status" -ne 0 ]]

    printf '%s_web_unit_production_path_test_complete=true\n' "$prefix"
    printf '%s_production_path_test_complete=true\n' "$prefix"
}

web_health_unit_outer_production_path_test() {
    : "${repository_root:?}" "${workstation_evidence:?}" "${node_a_payload:?}" "${node_b_payload:?}"
    local serving_health_test_root=${CADDY_PRODUCTION_PATH_EVIDENCE_ROOT:?missing evidence root}
    local serving_health_remote_base
    local serving_health_node_root
    local serving_health_queue_directory
    local serving_health_installed
    local serving_health_failure_status=0
    local serving_health_raw
    local serving_health_decision
    local serving_health_observed

    serving_health_remote_base=$(mktemp -d /tmp/caddy-serving-health-web-outer.XXXXXX)
    test_remote_base=$serving_health_remote_base
    export CADDY_SERVING_HEALTH_TEST_REMOTE_BASE=$test_remote_base
    install -d -m 0700 "$test_remote_base/bin"
    for serving_health_node_root in node-a-root node-b-root; do
        install -d -m 0755 "$test_remote_base/$serving_health_node_root/etc/systemd/system"
        install -d -m 0700 "$test_remote_base/$serving_health_node_root/var/lib/caddy-apprise-queue"
        for serving_health_queue_directory in pending inflight dead-letter delivered; do
            install -d -m 0700 \
                "$test_remote_base/$serving_health_node_root/var/lib/caddy-apprise-queue/$serving_health_queue_directory"
        done
        serving_health_installed=$test_remote_base/$serving_health_node_root/etc/systemd/system/caddy-pihole-web-health.service
        sed -e '/^SupplementaryGroups=caddy-tls$/d' \
            -e 's|^ReadWritePaths=/var/lib/caddy-apprise-queue$|ReadWritePaths=/var/lib/caddy-apprise-queue /run/caddy-apprise|' \
            "$repository_root/Caddy/systemd/caddy-pihole-web-health.service" >"$serving_health_installed"
        chmod 0644 "$serving_health_installed"
        [[ "$(sha256sum "$serving_health_installed" | awk '{ print $1 }')" = a1afee302fa521c9d4ba2eb6d7085e98f261ec5fdd464c156dd11aa1f1cfa3f0 ]]
    done

    cat >"$test_remote_base/bin/sudo" <<'SUDO'
#!/usr/bin/env bash
set -Eeuo pipefail
[[ "$1" = -n ]]
shift
export CADDY_SERVING_HEALTH_PRODUCTION_PATH_TEST=1
exec "$@"
SUDO
    unset CADDY_WEB_HEALTH_TEST_ROOT
    install -m 0700 "$repository_root/Caddy/tests/web-health-command.sh" "$test_remote_base/bin/systemctl"
    install -m 0700 "$repository_root/Caddy/tests/web-health-command.sh" "$test_remote_base/bin/journalctl"
    cat >"$test_remote_base/bin/sleep" <<'SLEEP'
#!/usr/bin/env bash
set -Eeuo pipefail
[[ $# -eq 1 && "$1" =~ ^[0-9]+([.][0-9]+)?$ ]]
SLEEP
    cat >"$test_remote_base/fake-ssh" <<'SSH'
#!/usr/bin/env bash
set -Eeuo pipefail
host=$1
shift
command="$*"
case "$host" in
    test-node-a) node=node-a ;;
    test-node-b) node=node-b ;;
    *) exit 64 ;;
esac
target_root=$CADDY_SERVING_HEALTH_TEST_REMOTE_BASE/$node-root
printf '%s\t%s\n' "$node" "$command" >>"$CADDY_SERVING_HEALTH_TEST_REMOTE_BASE/ssh.calls"
PATH="$CADDY_SERVING_HEALTH_TEST_REMOTE_BASE/bin:/usr/bin:/bin" \
    CADDY_SERVING_HEALTH_TEST_NODE=$node \
    CADDY_SERVING_HEALTH_TARGET_ROOT=$target_root \
    CADDY_SERVING_HEALTH_SYSTEMCTL_COMMAND="$CADDY_SERVING_HEALTH_TEST_REMOTE_BASE/bin/systemctl" \
    CADDY_SERVING_HEALTH_JOURNALCTL_COMMAND="$CADDY_SERVING_HEALTH_TEST_REMOTE_BASE/bin/journalctl" \
    CADDY_SERVING_HEALTH_SLEEP_COMMAND="$CADDY_SERVING_HEALTH_TEST_REMOTE_BASE/bin/sleep" \
    CADDY_SERVING_HEALTH_WEB_OBSERVATION_ATTEMPTS=2 \
    CADDY_SERVING_HEALTH_WEB_OBSERVATION_DELAY=0 \
    /bin/bash -c "$command"
SSH
    cat >"$test_remote_base/fake-scp" <<'SCP'
#!/usr/bin/env bash
set -Eeuo pipefail
[[ "$1" = -p && "$2" = -- ]]
source=$3
target=${4#*:}
printf '%s\t%s\n' "${4%%:*}" "$target" >>"$CADDY_SERVING_HEALTH_TEST_REMOTE_BASE/scp.calls"
install -m 0600 "$source" "$target"
SCP
    chmod 0700 "$test_remote_base/bin/"* "$test_remote_base/fake-ssh" \
        "$test_remote_base/fake-scp"
    : >"$test_remote_base/systemctl.calls"
    : >"$test_remote_base/journalctl.calls"
    : >"$test_remote_base/ssh.calls"
    : >"$test_remote_base/scp.calls"
    : >"$test_remote_base/node-a-root/service.journal"
    : >"$test_remote_base/node-b-root/service.journal"
    ssh_command=$test_remote_base/fake-ssh
    scp_command=$test_remote_base/fake-scp
    node_a_host=test-node-a
    node_b_host=test-node-b
    # The runner reads these dynamically. Refuse any other transport.
    [[ "$ssh_command" = "$test_remote_base/fake-ssh" && "$scp_command" = "$test_remote_base/fake-scp" ]]
    [[ "$node_a_host" = test-node-a && "$node_b_host" = test-node-b ]]

    : >"$test_remote_base/fail-node-a"
    if run_web_health_unit_live; then
        serving_health_failure_status=0
    else
        serving_health_failure_status=$?
    fi
    [[ "$serving_health_failure_status" -ne 0 && "$serving_health_failure_status" -ne 125 ]]
    for serving_health_node_root in node-a-root node-b-root; do
        serving_health_installed=$test_remote_base/$serving_health_node_root/etc/systemd/system/caddy-pihole-web-health.service
        [[ "$(sha256sum "$serving_health_installed" | awk '{ print $1 }')" = a1afee302fa521c9d4ba2eb6d7085e98f261ec5fdd464c156dd11aa1f1cfa3f0 ]]
    done
    serving_health_raw=$serving_health_test_root/raw/outer-reverse-rollback.txt
    serving_health_decision=$serving_health_test_root/decisions/outer-reverse-rollback.tsv
    {
        grep -E 'web-unit-(install|rollback)' "$test_remote_base/ssh.calls"
        cat "$workstation_evidence/node-a-rollback-readback.stdout"
    } >"$serving_health_raw"
    grep -Fq $'node-a\tcd / && sudo -n /bin/bash -s -- web-unit-rollback' "$serving_health_raw"
    grep -Fq $'node-b\tcd / && sudo -n /bin/bash -s -- web-unit-rollback' "$serving_health_raw"
    grep -Fq 'file=web_unit_failure_journal.stdout' "$serving_health_raw"
    write_decision outer-reverse-rollback reject "$serving_health_failure_status" \
        node-a-accept-success node-a-accept-failed-and-both-restored \
        "$serving_health_raw" "$serving_health_decision"

    rm -f -- "$test_remote_base/fail-node-a"
    : >"$test_remote_base/ssh.calls"
    : >"$test_remote_base/scp.calls"
    : >"$test_remote_base/systemctl.calls"
    : >"$test_remote_base/journalctl.calls"
    rm -f -- "$test_remote_base/node-a-root/timer-observed" \
        "$test_remote_base/node-b-root/timer-observed" \
        "$test_remote_base/node-a-root/timer.journal" \
        "$test_remote_base/node-b-root/timer.journal" \
        "$test_remote_base/node-a-root/cursor-count" \
        "$test_remote_base/node-b-root/cursor-count"
    : >"$test_remote_base/node-a-root/service.journal"
    : >"$test_remote_base/node-b-root/service.journal"
    run_web_health_unit_live

    serving_health_raw=$serving_health_test_root/raw/outer-preflight.txt
    serving_health_decision=$serving_health_test_root/decisions/outer-preflight.tsv
    cat "$test_remote_base/scp.calls" "$test_remote_base/ssh.calls" >"$serving_health_raw"
    serving_health_observed=$(wc -l <"$serving_health_raw")
    write_decision outer-preflight reach 0 "$serving_health_observed" \
        "$serving_health_observed" "$serving_health_raw" "$serving_health_decision"

    serving_health_raw=$serving_health_test_root/raw/outer-standby-first.txt
    serving_health_decision=$serving_health_test_root/decisions/outer-standby-first.tsv
    grep -E 'web-unit-(install|accept)' "$test_remote_base/ssh.calls" >"$serving_health_raw"
    [[ "$(sed -n '1p' "$serving_health_raw")" = *$'node-b\t'*web-unit-install* ]]
    [[ "$(sed -n '2p' "$serving_health_raw")" = *$'node-b\t'*web-unit-accept* ]]
    [[ "$(sed -n '3p' "$serving_health_raw")" = *$'node-a\t'*web-unit-install* ]]
    [[ "$(sed -n '4p' "$serving_health_raw")" = *$'node-a\t'*web-unit-accept* ]]
    write_decision outer-standby-first accept 0 node-b-then-node-a node-b-then-node-a \
        "$serving_health_raw" "$serving_health_decision"

    serving_health_raw=$serving_health_test_root/raw/outer-evidence-readback.txt
    serving_health_decision=$serving_health_test_root/decisions/outer-evidence-readback.tsv
    cat "$workstation_evidence/node-b-readback.stdout" \
        "$workstation_evidence/node-a-readback.stdout" >"$serving_health_raw"
    grep -Fq 'file=web_unit_timer_journal.stdout' "$serving_health_raw"
    write_decision outer-evidence-readback accept 0 both-nodes both-nodes \
        "$serving_health_raw" "$serving_health_decision"

    serving_health_raw=$serving_health_test_root/raw/outer-zero-residue.txt
    serving_health_decision=$serving_health_test_root/decisions/outer-zero-residue.tsv
    {
        printf 'node_a_payload_absent=%s\n' "$([[ ! -e "$node_a_payload" ]] && printf true || printf false)"
        printf 'node_b_payload_absent=%s\n' "$([[ ! -e "$node_b_payload" ]] && printf true || printf false)"
    } >"$serving_health_raw"
    grep -Fxq 'node_a_payload_absent=true' "$serving_health_raw"
    grep -Fxq 'node_b_payload_absent=true' "$serving_health_raw"
    write_decision outer-zero-residue accept 0 absent absent \
        "$serving_health_raw" "$serving_health_decision"

    if grep -Eq $'\t(restart|reload) (caddy|lighttpd|pihole-FTL|unbound|keepalived)\\.service$' \
        "$test_remote_base/systemctl.calls"; then
        return 1
    fi
    chmod -R u+rwX -- "$serving_health_remote_base"
    rm -rf -- "$serving_health_remote_base"
    printf '%s_production_path_test_complete=true\n' "$prefix"
}
