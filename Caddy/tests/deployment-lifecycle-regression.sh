#!/usr/bin/env bash

set -Eeuo pipefail
set +x
umask 077
PATH=/usr/bin:/bin
export PATH
readonly PATH

test_directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
readonly test_directory
readonly repository_root=${test_directory%/Caddy/tests}
readonly caddy_root=$repository_root/Caddy
work_directory=$(mktemp -d /tmp/caddy-deployment-lifecycle.XXXXXX)
readonly work_directory
trap 'rm -rf -- "$work_directory"' EXIT

/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check >/dev/null

config_negative_root=$work_directory/config-negative-repository
readonly config_negative_root
install -d -m 0700 "$config_negative_root"
cp -a -- "$caddy_root" "$config_negative_root/Caddy"
# A release may grow; every current source still needs an exact registry row.
sed -i '/^Caddy\/configs\/caddy\/conf.d\/00-health.caddy\t/d' \
    "$config_negative_root/Caddy/manifests/caddy-release-source.tsv"
config_negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$config_negative_root" >"$work_directory/source-missing.log" 2>&1 || config_negative_status=$?
[[ "$config_negative_status" -eq 1 ]]
grep -Fxq 'deployment_lifecycle_policy_failure=caddy_release_source_inventory_incomplete' \
    "$work_directory/source-missing.log"
cp -- "$caddy_root/manifests/caddy-release-source.tsv" \
    "$config_negative_root/Caddy/manifests/caddy-release-source.tsv"
printf '# extra source\n' >"$config_negative_root/Caddy/configs/caddy/conf.d/99-unregistered.caddy"
printf 'Caddy/configs/caddy/conf.d/99-unregistered.caddy\tproduction-current\tyes\tCaddy/manifests/caddy-release-source.tsv\n' \
    >>"$config_negative_root/Caddy/manifests/config-lifecycle.tsv"
config_negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$config_negative_root" >"$work_directory/source-extra.log" 2>&1 || config_negative_status=$?
[[ "$config_negative_status" -eq 1 ]]
grep -Fxq 'deployment_lifecycle_policy_failure=caddy_release_source_inventory_incomplete' \
    "$work_directory/source-extra.log"
rm -- "$config_negative_root/Caddy/configs/caddy/conf.d/99-unregistered.caddy"
cp -- "$caddy_root/manifests/config-lifecycle.tsv" \
    "$config_negative_root/Caddy/manifests/config-lifecycle.tsv"
sed -i '/^Caddy\/configs\/sysctl\/70-caddy-ha.conf\t/d' \
    "$config_negative_root/Caddy/manifests/config-lifecycle.tsv"
config_negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$config_negative_root" >/dev/null 2>&1 || config_negative_status=$?
[[ "$config_negative_status" -eq 1 ]]

dependency_negative_root=$work_directory/dependency-negative-repository
readonly dependency_negative_root
install -d -m 0700 "$dependency_negative_root"
cp -a -- "$caddy_root" "$dependency_negative_root/Caddy"
sed -i '/^      - Unbound\/configs\/pihole.conf$/d' \
    "$dependency_negative_root/Caddy/manifests/dependencies.yaml"
dependency_negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$dependency_negative_root" >/dev/null 2>&1 ||
    dependency_negative_status=$?
[[ "$dependency_negative_status" -eq 1 ]]

cp -- "$caddy_root/manifests/dependencies.yaml" \
    "$dependency_negative_root/Caddy/manifests/dependencies.yaml"
sed -i '/^      - Unbound\/configs\/pihole-local-zone.conf$/d' \
    "$dependency_negative_root/Caddy/manifests/dependencies.yaml"
dependency_negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$dependency_negative_root" >/dev/null 2>&1 ||
    dependency_negative_status=$?
[[ "$dependency_negative_status" -eq 1 ]]

cp -- "$caddy_root/manifests/dependencies.yaml" \
    "$dependency_negative_root/Caddy/manifests/dependencies.yaml"
sed -i '/^      - dnsutils$/a\      - pihole-FTL' \
    "$dependency_negative_root/Caddy/manifests/dependencies.yaml"
dependency_negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$dependency_negative_root" >/dev/null 2>&1 ||
    dependency_negative_status=$?
[[ "$dependency_negative_status" -eq 1 ]]

reproducibility_negative_root=$work_directory/reproducibility-negative-repository
readonly reproducibility_negative_root
install -d -m 0700 "$reproducibility_negative_root"
cp -a -- "$caddy_root" "$reproducibility_negative_root/Caddy"
sed -i '/^unbound_local_zone:$/d' \
    "$reproducibility_negative_root/Caddy/manifests/reproducibility-production.yaml"
reproducibility_negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$reproducibility_negative_root" >/dev/null 2>&1 ||
    reproducibility_negative_status=$?
[[ "$reproducibility_negative_status" -eq 1 ]]

/bin/bash "$caddy_root/scripts/reconcile-release-v2.sh" \
    --candidate-selection-self-test >/dev/null

for direct_notifier_consumer in \
    "$caddy_root/scripts/check-certificate-expiry.sh" \
    "$caddy_root/scripts/reconcile-release-v2.sh" \
    "$caddy_root/scripts/validate-sync-health.sh"; do
    if grep -Fq '/usr/local/libexec/lsyncd-sync-failure-notify.sh' \
        "$direct_notifier_consumer"; then
        exit 1
    fi
done
grep -Fxq 'OnFailure=caddy-sync-failure@%n.service' \
    "$caddy_root/systemd/caddy-cert-expiry.service"
grep -Fxq 'OnFailure=caddy-sync-failure@%n.service' \
    "$caddy_root/systemd/caddy-sync-health.service"
grep -Fxq 'OnFailure=caddy-sync-failure@%n.service' \
    "$caddy_root/systemd/caddy-sync-reconcile.service"
grep -Fxq \
    'ExecStart=/usr/local/libexec/lsyncd-sync-failure-notify.sh "systemd unit failed: %i"' \
    "$caddy_root/systemd/caddy-sync-failure@.service"

grep -Fxq 'EnvironmentFile=/etc/default/caddy-ha' \
    "$caddy_root/systemd/caddy.service.d/override.conf"
if grep -Fq 'EnvironmentFile=-/etc/default/caddy-ha' \
    "$caddy_root/systemd/caddy.service.d/override.conf"; then
    exit 1
fi
grep -Fxq 'ReadOnlyPaths=/etc/lsyncd /var/lib/caddy-sync' \
    "$caddy_root/systemd/caddy-lsyncd.service"
grep -Fxq 'ReadWritePaths=/run/caddy-lsyncd' \
    "$caddy_root/systemd/caddy-lsyncd.service"
if grep -Eq '^ReadWritePaths=.*var/lib/caddy-sync' \
    "$caddy_root/systemd/caddy-lsyncd.service"; then
    exit 1
fi
grep -Fxq 'ProtectSystem=strict' "$caddy_root/systemd/caddy-lsyncd.service"
grep -Fxq 'UMask=0077' "$caddy_root/systemd/caddy-lsyncd.service"
if grep -Fxq 'Persistent=true' "$caddy_root/systemd/caddy-sync-health.timer"; then
    exit 1
fi

rejected_component=keepalived
rejected_status=0
/bin/bash "$caddy_root/scripts/install-caddy-ha.sh" \
    --node node-a --component "$rejected_component" --dry-run \
    >"$work_directory/$rejected_component.stdout" \
    2>"$work_directory/$rejected_component.stderr" || rejected_status=$?
[[ "$rejected_status" -eq 2 ]]
[[ ! -s "$work_directory/$rejected_component.stdout" ]]
grep -Fxq \
    'Keepalived is managed separately under homelab-server-configs/Keepalived/configs; installation from Caddy is prohibited.' \
    "$work_directory/keepalived.stderr"

negative_root=$work_directory/negative-repository
readonly negative_root
install -d -m 0700 "$negative_root/Caddy/manifests"
cp -a -- \
    "$caddy_root/scripts" \
    "$caddy_root/systemd" \
    "$negative_root/Caddy/"
cp -- \
    "$caddy_root/manifests/script-lifecycle.tsv" \
    "$caddy_root/manifests/systemd-lifecycle.tsv" \
    "$caddy_root/manifests/config-lifecycle.tsv" \
    "$caddy_root/manifests/caddy-release-source.tsv" \
    "$caddy_root/manifests/production-artifacts.tsv" \
    "$caddy_root/manifests/synchronization-protocol-v2.yaml" \
    "$negative_root/Caddy/manifests/"
sed -i \
    's|Caddy/scripts/render-node-config.sh\tproduction-current\tno\t-\t-|Caddy/scripts/render-node-config.sh\tproduction-current\tyes\t/usr/local/libexec/unsafe-renderer\t0755|' \
    "$negative_root/Caddy/manifests/script-lifecycle.tsv"
negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$negative_root" >/dev/null 2>&1 || negative_status=$?
[[ "$negative_status" -eq 1 ]]
cp -- "$caddy_root/manifests/systemd-lifecycle.tsv" \
    "$negative_root/Caddy/manifests/systemd-lifecycle.tsv"
sed -i '/^node_b_cert_expiry_service\t/d' \
    "$negative_root/Caddy/manifests/production-artifacts.tsv"
negative_status=0
/bin/bash "$test_directory/deployment-lifecycle-policy.sh" --check \
    --repository-root "$negative_root" >/dev/null 2>&1 || negative_status=$?
[[ "$negative_status" -eq 1 ]]

root=$work_directory/root
certificate_directory=$work_directory/certificates
readonly root certificate_directory
install -d -m 0700 \
    "$certificate_directory" \
    "$root/etc/keepalived/conf.d"
for certificate_file in \
    leaf.pem intermediates.pem fullchain.pem privkey.pem certificate-manifest.json; do
    printf 'fixture-%s\n' "$certificate_file" >"$certificate_directory/$certificate_file"
done
printf 'unsupported topology\n' >"$work_directory/alternate.yaml"
if "$caddy_root/scripts/install-caddy-ha.sh" --node node-a --component scripts \
    --root "$work_directory/rejected" --manifest "$work_directory/alternate.yaml"; then
    exit 1
fi
[[ ! -e "$work_directory/rejected" ]]
for recovery_role in node-a node-b; do
    recovery_root="$work_directory/$recovery_role"
    "$caddy_root/scripts/install-caddy-ha.sh" --node "$recovery_role" \
        --root "$recovery_root" --certificate-dir "$certificate_directory" \
        --manifest "$caddy_root/manifests/deployment.yaml" --accepted-scripts >/dev/null
    "$caddy_root/scripts/validate-caddy-ha.sh" --node "$recovery_role" \
        --root "$recovery_root" --accepted-scripts >/dev/null
    admin_unit=etc/systemd/system/caddy.service.d/private-admin.conf
    cmp "$caddy_root/systemd/caddy.service.d/private-admin.conf" "$recovery_root/$admin_unit"
    grep -Fxq $'\tadmin unix//run/caddy-admin/admin.sock' "$recovery_root/etc/caddy/releases/bootstrap/Caddyfile"
    while IFS=$'\t' read -r source_member release_member release_digest _; do
        [[ "$source_member" != \#* ]] || continue
        printf '%s  %s\n' "$release_digest" "$recovery_root/etc/caddy/releases/bootstrap/$release_member"
    done <"$caddy_root/manifests/caddy-release-source.tsv" | sha256sum --check --status
    "$caddy_root/scripts/install-caddy-ha.sh" --node "$recovery_role" --root "$recovery_root" --component systemd >/dev/null
    sed -i 's|unix//run/caddy-admin/admin.sock|127.0.0.1:2019|' "$recovery_root/etc/caddy/releases/bootstrap/Caddyfile"
    if "$caddy_root/scripts/install-caddy-ha.sh" --node "$recovery_role" --root "$recovery_root" --component systemd >"$work_directory/mismatch" 2>&1; then
        exit 1
    fi
    grep -q 'coordinated private admin transition' "$work_directory/mismatch"
done
printf 'externally-owned\n' >"$root/etc/keepalived/conf.d/caddy-ha.conf"

/bin/bash "$caddy_root/scripts/install-caddy-ha.sh" \
    --node node-a \
    --root "$root" \
    --certificate-dir "$certificate_directory" \
    --component all >"$work_directory/install.json"
jq -e '.node == "node-a" and .component == "all" and .service_mutations == false' \
    "$work_directory/install.json" >/dev/null

bootstrap_selection=$(readlink "$root/etc/caddy/current")
readonly bootstrap_selection
bootstrap_retry_status=0
/bin/bash "$caddy_root/scripts/install-caddy-ha.sh" \
    --node node-a --root "$root" --certificate-dir "$certificate_directory" \
    --component caddy >"$work_directory/bootstrap-retry.stdout" \
    2>"$work_directory/bootstrap-retry.stderr" || bootstrap_retry_status=$?
[[ "$bootstrap_retry_status" -eq 2 ]]
[[ "$(readlink "$root/etc/caddy/current")" = "$bootstrap_selection" ]]
grep -Fq 'bootstrap-only' "$work_directory/bootstrap-retry.stderr"

awk -F '\t' '$2 == "production-current" && $3 == "yes" {
    sub("^/usr/local/libexec/", "", $4); print $4
}' "$caddy_root/manifests/script-lifecycle.tsv" | LC_ALL=C sort \
    >"$work_directory/expected-scripts"
find "$root/usr/local/libexec" -maxdepth 1 -type f -printf '%f\n' |
    LC_ALL=C sort >"$work_directory/observed-scripts"
cmp --silent "$work_directory/expected-scripts" \
    "$work_directory/observed-scripts"

awk -F '\t' '$2 == "production-current" && $3 == "yes" {
    sub("^/etc/systemd/system/", "", $4); print $4
}' "$caddy_root/manifests/systemd-lifecycle.tsv" | LC_ALL=C sort \
    >"$work_directory/expected-systemd"
find "$root/etc/systemd/system" -type f -printf '%P\n' | LC_ALL=C sort \
    >"$work_directory/observed-systemd"
cmp --silent "$work_directory/expected-systemd" \
    "$work_directory/observed-systemd"

grep -Fxq externally-owned "$root/etc/keepalived/conf.d/caddy-ha.conf"

/bin/bash "$caddy_root/scripts/validate-caddy-ha.sh" \
    --node node-a --root "$root" >/dev/null

for certificate_file in leaf.pem intermediates.pem fullchain.pem privkey.pem certificate-manifest.json; do
    mv "$root$bootstrap_selection/tls/$certificate_file" "$work_directory/held-tls"
    if /bin/bash "$caddy_root/scripts/validate-caddy-ha.sh" \
        --node node-a --root "$root" >"$work_directory/tls-out" 2>"$work_directory/tls-err"; then
        printf 'Validator accepted missing TLS file: %s\n' "$certificate_file" >&2
        exit 1
    fi
    grep -Fxq "Missing or invalid installed TLS file: $certificate_file" "$work_directory/tls-err"
    mv "$work_directory/held-tls" "$root$bootstrap_selection/tls/$certificate_file"
done

printf 'drift\n' >>"$root/usr/local/libexec/caddy-sync-release-receiver-v2"
if /bin/bash "$caddy_root/scripts/validate-caddy-ha.sh" \
    --node node-a --root "$root" >/dev/null 2>&1; then
    printf 'Validator accepted current-artifact drift.\n' >&2
    exit 1
fi
install -m 0755 "$caddy_root/scripts/caddy-sync-release-receiver-v2" \
    "$root/usr/local/libexec/caddy-sync-release-receiver-v2"

/bin/bash "$caddy_root/scripts/uninstall-caddy-ha.sh" \
    --node node-a --root "$root" >"$work_directory/uninstall.json"
jq -e '.node == "node-a" and .service_mutations == false' \
    "$work_directory/uninstall.json" >/dev/null
grep -Fxq externally-owned "$root/etc/keepalived/conf.d/caddy-ha.conf"

while IFS=$'\t' read -r lifecycle_source lifecycle_state \
    lifecycle_deployable lifecycle_target lifecycle_mode lifecycle_authority; do
    [[ -n "$lifecycle_source" && "$lifecycle_source" != \#* ]] || continue
    : "$lifecycle_mode" "$lifecycle_authority"
    [[ "$lifecycle_state" == production-current &&
        "$lifecycle_deployable" == yes ]] || continue
    [[ ! -e "$root$lifecycle_target" && ! -L "$root$lifecycle_target" ]]
done < <(sed -e '/^[[:space:]]*#/d' -e '/^[[:space:]]*$/d' \
    "$caddy_root/manifests/script-lifecycle.tsv" \
    "$caddy_root/manifests/systemd-lifecycle.tsv")

printf 'deployment_lifecycle_regression_complete=true\n'
