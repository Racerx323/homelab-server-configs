#!/usr/bin/env bash

set -Eeuo pipefail
set +x
umask 077
PATH=/usr/sbin:/usr/bin:/sbin:/bin
export PATH
readonly PATH

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
readonly script_dir
caddy_root=$(cd -- "$script_dir/.." && pwd)
readonly caddy_root
readonly manifest="$caddy_root/manifests/synchronization-protocol-v2.yaml"
readonly publisher="$caddy_root/scripts/publish-release-v2.sh"
readonly receiver="$caddy_root/scripts/caddy-sync-release-receiver-v2"
readonly finalizer="$caddy_root/scripts/finalize-incoming-release-v2.sh"
readonly reconciler="$caddy_root/scripts/reconcile-release-v2.sh"
readonly authorization_template="$caddy_root/templates/authorized-key-receiver-finalized-v2.in"
readonly collision_checker="$script_dir/check-shell-readonly-local-collisions-v2.sh"
readonly -a lsyncd_configs=(
    "$caddy_root/configs/lsyncd/caddy-node-a.lua"
    "$caddy_root/configs/lsyncd/caddy-node-b.lua"
)

for artifact in \
    "$publisher" \
    "$receiver" \
    "$finalizer" \
    "$reconciler"; do
    [[ -f "$artifact" ]]
    [[ ! -L "$artifact" ]]
    bash -n "$artifact"
    shellcheck "$artifact"
done

for data_artifact in \
    "$manifest" \
    "$authorization_template" \
    "${lsyncd_configs[@]}"; do
    [[ -f "$data_artifact" ]]
    [[ ! -L "$data_artifact" ]]
done

python3 -I -B "$script_dir/validation-network-isolation.py" --caller-contracts >/dev/null

"$receiver" --self-test >/dev/null
"$finalizer" --self-test >/dev/null
trigger_output=$("$finalizer" --reconciliation-trigger-self-test)
for trigger_label in created reused symlink_rejected self_test_complete; do
    grep -Fxq \
        "caddy_sync_finalize_v2_reconciliation_trigger_${trigger_label}=true" \
        <<<"$trigger_output"
done
"$collision_checker" \
    "$publisher" \
    "$receiver" \
    "$finalizer" \
    "$reconciler" \
    "$0" >/dev/null

grep -Fq 'transmitted_completion_marker: false' "$manifest"
grep -Fq 'locally_created_marker: .complete' "$manifest"
grep -Fq 'conflict_action: quarantine' "$manifest"
grep -Fq 'forced_command_source_role: peer-role' "$manifest"
grep -Fxq \
    'from="@PEER_IPV4@,@PEER_IPV6@",restrict,command="/usr/local/libexec/caddy-sync-release-receiver-v2 --source-role @PEER_ROLE@"' \
    "$authorization_template"
for lsyncd_config in "${lsyncd_configs[@]}"; do
    grep -Fq 'default.rsync,' "$lsyncd_config"
    grep -Eq 'target = "caddy-sync@pihole0{1,2}[.]local[.]theama[.]co:/"' \
        "$lsyncd_config"
    grep -Fq 'protect_args = false' "$lsyncd_config"
    grep -Fq 'rsh = "/usr/bin/ssh -6 ' "$lsyncd_config"
    if grep -Fq 'default.rsyncssh,' "$lsyncd_config"; then
        printf 'Protocol v2 uses standalone SSH filesystem operations.\n' >&2
        exit 1
    fi
    grep -Fq '"--exclude=.complete"' "$lsyncd_config"
    grep -Fq '"--exclude=.complete.pending"' "$lsyncd_config"
    grep -Fq '"--no-perms"' "$lsyncd_config"
    grep -Fq 'delete = false' "$lsyncd_config"
done
# These are intentional literal shell-source assertions.
# shellcheck disable=SC2016
grep -Fq '/usr/bin/rrsync -wo -no-del "$receiver_root"' "$receiver"
# shellcheck disable=SC2016
grep -Fq '"$finalizer" --source-role "$source_role"' "$receiver"
# shellcheck disable=SC2016
grep -Fq ': >"$staging_dir/.finalize-request"' "$publisher"
# shellcheck disable=SC2016
grep -Fq 'mv -- "$staging_dir" "$release_dir"' "$publisher"
grep -Fq '! -path ./.complete' "$publisher"
# shellcheck disable=SC2016
grep -Fq 'mv -T -- "$release_path/$pending_name"' "$finalizer"
# shellcheck disable=SC2016
grep -Fq '"$release_path/$complete_name"' "$finalizer"
# shellcheck disable=SC2016
grep -Fq 'manifest_paths_safe "$release_path/manifest.sha256"' "$finalizer"
# shellcheck disable=SC2016
grep -Fq 'manifest_file_set_matches "$release_path"' "$finalizer"
# These are exact source literals, not expressions to expand.
# shellcheck disable=SC2016
grep -Fq 'touch -- "$finalizer_trigger_path"' "$finalizer"
# shellcheck disable=SC2016
grep -Fq 'signal_reconciliation "$reconcile_trigger" caddy-sync:caddy-sync:640' \
    "$finalizer"
grep -Fxq 'PathChanged=/var/lib/caddy-sync/incoming/.reconcile-trigger' \
    "$caddy_root/systemd/caddy-sync-reconcile.path"
grep -Fq '! -path '\''*/.*'\''' "$reconciler"
# shellcheck disable=SC2016
grep -Fq 'manifest_file_set_matches "$candidate"' "$reconciler"
# shellcheck disable=SC2016
grep -Fq 'mv -- "$candidate" "$quarantine_path"' "$reconciler"
# shellcheck disable=SC2016
grep -Fq 'release_payload_matches "$candidate" "$destination"' "$reconciler"
# shellcheck disable=SC2016
grep -Fq 'restore_previous_selection "$previous_destination"' "$reconciler"

if grep -Eq \
    'rsync.*[.]complete|cp.*[.]complete|scp.*[.]complete' \
    "$publisher" "$receiver" "$finalizer" "$reconciler" "${lsyncd_configs[@]}"; then
    printf 'Protocol v2 contains completion-marker transport behavior.\n' >&2
    exit 1
fi

if grep -Eq -- '--delete([=[:space:]]|$)' \
    "$publisher" "$receiver" "$finalizer" "$reconciler" "${lsyncd_configs[@]}"; then
    printf 'Protocol v2 contains a remote-delete request.\n' >&2
    exit 1
fi

negative_dir=$(mktemp -d /tmp/caddy-receiver-v2-negative.XXXXXX)
trap 'rm -rf -- "$negative_dir"' EXIT
# A serving certificate/key pair alone cannot satisfy the scheduled checker.
# Exercise the publisher itself; rejection must precede publication or Caddy.
mkdir -p "$negative_dir/source/conf.d" "$negative_dir/source/tls"
printf 'fixture\n' >"$negative_dir/source/Caddyfile"
for tls_name in leaf.pem intermediates.pem fullchain.pem privkey.pem certificate-manifest.json; do
    printf 'fixture\n' >"$negative_dir/source/tls/$tls_name"
done
for tls_name in leaf.pem intermediates.pem fullchain.pem privkey.pem certificate-manifest.json; do
    mv "$negative_dir/source/tls/$tls_name" "$negative_dir/held"
    if /bin/bash "$publisher" --source "$negative_dir/source" --node-role node-a \
        >"$negative_dir/tls-out" 2>"$negative_dir/tls-err"; then
        printf 'Publisher accepted missing tls/%s\n' "$tls_name" >&2
        exit 1
    fi
    grep -Fxq "Incomplete release: missing tls/$tls_name" "$negative_dir/tls-err"
    [[ ! -s "$negative_dir/tls-out" ]]
    mv "$negative_dir/held" "$negative_dir/source/tls/$tls_name"
done
# A newly issued one-day leaf falls below the release minimum as time advances.
issue_leaf() {
    openssl req -x509 -newkey rsa:2048 -nodes -days "$1" \
        -subj '/CN=fixture.local' -keyout "$negative_dir/source/tls/privkey.pem" \
        -out "$negative_dir/source/tls/fullchain.pem" >/dev/null 2>&1
    cp "$negative_dir/source/tls/fullchain.pem" "$negative_dir/source/tls/leaf.pem"
    cp "$negative_dir/source/tls/fullchain.pem" "$negative_dir/source/tls/intermediates.pem"
}
issue_leaf 1
mkdir -p "$negative_dir/short/tls"
cp "$negative_dir/source/tls/leaf.pem" "$negative_dir/short/tls/"
sleep 1
if /bin/bash "$publisher" --source "$negative_dir/source" --node-role node-a \
    >"$negative_dir/short-out" 2>"$negative_dir/short-err"; then
    exit 1
fi
grep -Fq 'source_monitored_certificate_lifetime=false' "$negative_dir/short-err"
grep -Fq -- '-checkend 86400' "$negative_dir/short-err"
# Exercise the exact release checks with real leaves without publishing on the host.
issue_leaf 31
mkdir -p "$negative_dir/renewal/tls"
cp "$negative_dir/source/tls/leaf.pem" "$negative_dir/renewal/tls/"
issue_leaf 2
python3 -IB - "$publisher" "$caddy_root/scripts/apply-serving-health-deployment.sh" "$negative_dir/source" <<'PYTHON'
from pathlib import Path
import subprocess
import sys

publisher, transaction, root = map(Path, sys.argv[1:])
checks = [line.strip() for path in (publisher, transaction) for line in path.read_text().splitlines()
          if 'openssl x509 ' in line and '-checkend ' in line]
renewal, = [line for line in checks if '"$cert_dir/leaf.pem"' in line]
assert '-checkend 2592000 -noout' in renewal
checks.remove(renewal)
assert len(checks) == 3
for check in checks:
    assert '-checkend 86400 -noout' in check
    command = 'source_dir=$1; cert_old=$1; releases_root=$1; certificate_setting() { echo .; }; ' + check
    for tree, expected in [(root, 0), (root.parent / 'short', 1)]:
        result = subprocess.run(['bash', '-euc', command, 'lifetime', str(tree)],
                                capture_output=True, timeout=5)
        assert result.returncode == expected, (check, result.stderr)
# Run the renewal predicate inside a function so its failure return is valid.
command = 'verify() { cert_dir=$1/tls; ' + renewal + '; }; verify "$1"'
for tree, expected in [(root, 1), (root.parent / 'renewal', 0)]:
    result = subprocess.run(['bash', '-euc', command, 'renewal', str(tree)],
                            capture_output=True, timeout=5)
    assert result.returncode == expected, (renewal, result.stderr)
PYTHON
printf 'certificate_lifetime_checks_passed=true\n'
if [[ "${CADDY_VALIDATION_CONTAINER:-}" = 1 ]]; then
    [[ "$(id -u)" = 0 && ! -e /etc/caddy/current && ! -L /etc/caddy/current ]]
    getent group caddy-sync >/dev/null || groupadd --system caddy-sync
    id caddy-sync >/dev/null 2>&1 || useradd --system --gid caddy-sync caddy-sync
    printf ':18080 {\n respond "fixture"\n}\n' >"$negative_dir/source/Caddyfile"
    printf '{}\n' >"$negative_dir/source/tls/certificate-manifest.json"
    [[ -f /run/.containerenv ]]
    validator=/usr/local/libexec/validate-caddy-isolated.sh
    if [[ ! -e "$validator" && ! -L "$validator" ]]; then
        install -D -m 0755 "$caddy_root/scripts/validate-caddy-isolated.sh" "$validator"
        trap 'rm -f -- "$validator"; rm -rf -- "$negative_dir"' EXIT
    fi
    cmp "$caddy_root/scripts/validate-caddy-isolated.sh" "$validator"
    /bin/bash "$publisher" --source "$negative_dir/source" --node-role node-a \
        >"$negative_dir/published" 2>"$negative_dir/published-err" || {
        tail -c 2048 "$negative_dir/published-err" >&2
        exit 1
    }
    published_revision=$(sed -n 's/^Published protocol-v2 release \([^ ]*\) for receiver validation\.$/\1/p' "$negative_dir/published")
    [[ "$published_revision" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]
    mkdir -p /etc/caddy
    ln -s "/var/lib/caddy-sync/outbound/$published_revision" /etc/caddy/current
    # Publication is allowed while the separate expiry monitor still warns.
    if /bin/bash "$caddy_root/scripts/check-certificate-expiry.sh" >"$negative_dir/checker-out" 2>&1; then
        exit 1
    fi
    grep -Fq 'expires within 7 days' "$negative_dir/checker-out"
    mv "/var/lib/caddy-sync/outbound/$published_revision/tls/leaf.pem" "$negative_dir/held-leaf"
    if /bin/bash "$caddy_root/scripts/check-certificate-expiry.sh" \
        >"$negative_dir/missing-out" 2>"$negative_dir/missing-err"; then
        printf 'Expiry checker accepted an absent leaf.\n' >&2
        exit 1
    fi
    grep -Fxq 'Caddy certificate is unavailable: /etc/caddy/current/tls/leaf.pem' "$negative_dir/missing-err"
    mv "$negative_dir/held-leaf" "/var/lib/caddy-sync/outbound/$published_revision/tls/leaf.pem"
    if /bin/bash "$caddy_root/scripts/check-certificate-expiry.sh" >"$negative_dir/restored-out" 2>&1; then
        exit 1
    fi
    cmp "$negative_dir/checker-out" "$negative_dir/restored-out"
    rm /etc/caddy/current
    rm -rf -- "/var/lib/caddy-sync/outbound/$published_revision"
fi
negative_status=0
SSH_ORIGINAL_COMMAND=caddy-sync-finalize \
    "$receiver" --source-role node-a \
    >"$negative_dir/out" 2>"$negative_dir/err" ||
    negative_status=$?
[[ "$negative_status" -eq 126 ]]
[[ ! -s "$negative_dir/out" ]]
grep -Fxq 'Only the rsync server protocol is permitted.' "$negative_dir/err"

delete_status=0
SSH_ORIGINAL_COMMAND='rsync --server --delete -logDtpre.iLsfxCIvu . /' \
    "$receiver" --source-role node-a \
    >"$negative_dir/delete-out" 2>"$negative_dir/delete-err" ||
    delete_status=$?
[[ "$delete_status" -eq 126 ]]
[[ ! -s "$negative_dir/delete-out" ]]
grep -Fxq 'Remote deletion is not permitted.' "$negative_dir/delete-err"

printf 'receiver_finalization_protocol_v2_regression_complete=true\n'
