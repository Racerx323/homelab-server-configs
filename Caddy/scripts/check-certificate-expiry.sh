#!/usr/bin/env bash
set -euo pipefail
set +x
export LC_ALL=C

readonly certificate='/etc/caddy/current/tls/leaf.pem'
readonly backend_name=apprise-backend.local.theama.co

# Per endpoint: 0 healthy, 1..3 expiry bands, 4 unavailable/invalid, 5 TLS failure.
check_leaf() {
    local label=$1 pem=$2 end epoch now band code=0
    if ! end=$(openssl x509 -noout -enddate <<<"$pem" 2>/dev/null) ||
        ! epoch=$(date -u -d "${end#notAfter=}" +%s) || ! now=$(date +%s); then
        printf '%s certificate invalid\n' "$label" >&2
        return 4
    fi
    for band in 7 14 30; do
        code=$((code + 1))
        if ((epoch - now <= band * 86400)); then
            printf '%s %s expires within %s days\n' "$label" "$end" "$band" >&2
            return "$code"
        fi
    done
    printf '%s %s healthy\n' "$label" "$end"
}

check_proxy() {
    local leaf
    if ! leaf=$(cat "$1" 2>/dev/null); then
        printf 'Caddy certificate is unavailable: %s\n' "$certificate" >&2
        return 4
    fi
    check_leaf proxy "$leaf"
}

check_backend() {
    local response
    if ! response=$(timeout -k 2s 8s openssl s_client -connect 10.1.3.83:8443 \
        -servername "$backend_name" -verify_hostname "$backend_name" \
        -verify_return_error -showcerts </dev/null 2>/dev/null |
        sed -n '/^-----BEGIN CERTIFICATE-----$/,/^-----END CERTIFICATE-----$/p'); then
        printf '%s:8443 TLS connection or verification failed\n' "$backend_name" >&2
        return 5
    fi
    check_leaf "$backend_name:8443" "$response"
}

check_pair() {
    local proxy_rc=0 backend_rc=0
    check_proxy "$1" || proxy_rc=$?
    check_backend || backend_rc=$?
    if ((proxy_rc || backend_rc)); then
        # OnFailure reads this bounded pair from systemd without a state file.
        return $((20 + 6 * proxy_rc + backend_rc))
    fi
}

if [[ "${BASH_SOURCE[0]}" = "$0" ]]; then
    case "${1:-}" in
        '') check_proxy "$certificate" || exit 1 ;;
        --with-backend) check_pair "$certificate" ;;
        *) exit 64 ;;
    esac
fi
