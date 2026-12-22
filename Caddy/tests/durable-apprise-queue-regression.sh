#!/usr/bin/env bash
set -Eeuo pipefail
set +x
umask 077
PATH=/usr/bin:/bin
export PATH
readonly PATH

readonly prefix=durable_apprise_queue_regression
test_directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
readonly test_directory
readonly caddy_root=${test_directory%/tests}
readonly repository_root=${caddy_root%/Caddy}
readonly enqueue=$caddy_root/scripts/caddy-apprise-enqueue.sh
readonly worker=$caddy_root/scripts/caddy-apprise-delivery-worker.sh
readonly keepalived_producer=$repository_root/Keepalived/scripts/keepalived-notify.sh
readonly replication_producer=$caddy_root/scripts/lsyncd-sync-failure-notify.sh

fixture_root=$(mktemp -d /tmp/caddy-apprise-regression.XXXXXX)
readonly fixture_root
trap 'rm -rf -- "$fixture_root"' EXIT
readonly queue_root=$fixture_root/queue
readonly runtime_root=$fixture_root/run
readonly log_file=$fixture_root/journal.log
readonly call_file=$fixture_root/calls.log
readonly mock_state=$fixture_root/mock.state
mkdir -p "$queue_root"/{pending,inflight,dead-letter,delivered} "$runtime_root"
chmod 0700 "$queue_root" "$queue_root"/{pending,inflight,dead-letter,delivered} "$runtime_root"
install -m 0600 /dev/null "$log_file"
install -m 0600 /dev/null "$call_file"
printf 'success\n' >"$mock_state"
chmod 0600 "$mock_state"

mock_curl=$fixture_root/mock-curl
cat >"$mock_curl" <<'MOCK'
#!/usr/bin/env bash
set -eu
printf '%s\n' "$*" >>"$CADDY_APPRISE_CALL_FILE"
state=$(sed -n '1p' "$CADDY_APPRISE_MOCK_STATE")
sed '1d' "$CADDY_APPRISE_MOCK_STATE" >"$CADDY_APPRISE_MOCK_STATE.next"
mv "$CADDY_APPRISE_MOCK_STATE.next" "$CADDY_APPRISE_MOCK_STATE"
[[ "$1" == --disable && "$*" == *"--noproxy *"* && "$*" == *"--write-out %{http_code}"* ]] || exit 99
case "$state" in
    success) printf 200 ;;
    fail) printf 000; exit 7 ;;
    timeout) printf 000; exit 28 ;;
    truncated) printf 200; exit 18 ;;
    receipt-failure)
        mv "$CADDY_APPRISE_QUEUE_ROOT/delivered" "$CADDY_APPRISE_QUEUE_ROOT/offline"
        printf 200
        ;;
    *) printf '%s' "$state" ;;
esac
MOCK
chmod 0755 "$mock_curl"

mock_logger=$fixture_root/mock-logger
mock_systemctl=$fixture_root/mock-systemctl
mock_hostname=$fixture_root/mock-hostname
mock_ip=$fixture_root/mock-ip
mock_journalctl=$fixture_root/mock-journalctl
cat >"$mock_logger" <<'LOGGER'
#!/usr/bin/env bash
printf '%s\n' "$*" >>"${CADDY_APPRISE_PRODUCER_LOG:?}"
LOGGER
cat >"$mock_systemctl" <<'SYSTEMCTL'
#!/usr/bin/env bash
case "$1" in
    show) if [[ "$*" == *ExecMainStatus* ]]; then echo "${NOTIFIER_TEST_PAIR:-0}"; exit 0; fi
    printf '%s\n' "${NOTIFIER_TEST_RESULT:-exit-code}"; exit "${NOTIFIER_TEST_RESULT_EXIT:-0}" ;;
    is-active) printf '%s\n' "${NOTIFIER_TEST_STATE-active}"; exit "${NOTIFIER_TEST_EXIT:-0}" ;;
    *) exit 64 ;;
esac
SYSTEMCTL
cat >"$mock_hostname" <<'HOSTNAME'
#!/usr/bin/env bash
[[ "$1" = -s ]]
printf 'j1-svpihole00\n'
HOSTNAME
cat >"$mock_ip" <<'IP'
#!/usr/bin/env bash
printf '2: eth0    inet 10.1.0.54/22 scope global eth0\n'
printf '2: eth0    inet6 fd36:5aa8:6971:1::54/64 scope global\n'
IP
cat >"$mock_journalctl" <<'JOURNALCTL'
#!/usr/bin/env bash
printf '%s\n' "${KEEPALIVED_NOTIFY_TEST_JOURNAL:-}"
JOURNALCTL
chmod 0755 "$mock_logger" "$mock_systemctl" "$mock_hostname" "$mock_ip" \
    "$mock_journalctl"

export CADDY_APPRISE_TEST_MODE=1
export CADDY_APPRISE_QUEUE_ROOT=$queue_root
export CADDY_APPRISE_RUNTIME_ROOT=$runtime_root
export CADDY_APPRISE_LOG_FILE=$log_file
export CADDY_APPRISE_ROUTES=$fixture_root
printf 'Authorization: Basic Zml4dHVyZTpvbmx5\n' >"$fixture_root/backend.header"
export CADDY_APPRISE_MSMTP=$fixture_root/msmtp
cat >"$CADDY_APPRISE_MSMTP" <<'MAIL'
#!/usr/bin/env bash
set -eu
printf '%s\n' "$*" >>"$CADDY_APPRISE_ROUTES/mail.calls"
cat >"$CADDY_APPRISE_ROUTES/message"
exit "${MAIL_RESULT:-0}"
MAIL
chmod 0700 "$CADDY_APPRISE_MSMTP"
export CADDY_APPRISE_CURL=$mock_curl
export CADDY_APPRISE_CALL_FILE=$call_file
export CADDY_APPRISE_MOCK_STATE=$mock_state
export CADDY_APPRISE_PRODUCER_LOG=$fixture_root/producer.log
export KEEPALIVED_NOTIFY_TEST_MODE=1
install -m 0600 /dev/null "$CADDY_APPRISE_PRODUCER_LOG"

fail() {
    printf '%s_failure=%s\n' "$prefix" "$1" >&2
    exit 1
}

enqueue_record() {
    local regression_key=$1
    "$enqueue" --source caddy-sync --severity failure \
        --event-key "$regression_key" \
        --application Replication \
        --component lsyncd \
        --check systemd-unit \
        --event failure \
        --state 'active -> failed' \
        --impact 'release replication stopped; serving traffic unaffected' \
        --failure-class systemd-unit-failed \
        --network-context 'not applicable' \
        --ha-context 'VIP movement: none; VRRP dependency: no' \
        --status 'unit=caddy-lsyncd.service result=exit-code' \
        --timing 'first observed: 2026-08-17T23:30:00Z' \
        --correlation "$regression_key" \
        --evidence 'journalctl -u caddy-lsyncd.service' \
        --first-check 'systemctl status caddy-lsyncd.service'
}

count_records() {
    local regression_directory=$1
    find "$regression_directory" -maxdepth 1 -type f -name '*.json' -printf x | wc -c
}

CADDY_APPRISE_NOW_EPOCH=300 enqueue_record schema-one
first_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' -print -quit)
[[ -n "$first_record" && ! -L "$first_record" ]] || fail atomic_record
[[ "$(stat -c '%a' "$first_record")" = 600 ]] || fail record_mode
jq -e '
  .schema == "caddy-apprise-queue/v1" and
  (.event_id | test("^[0-9a-f]{64}$")) and
  .source == "caddy-sync" and .severity == "failure" and
  .retry.attempt == 0 and .payload.format == "text" and
  (.payload.title | startswith("🚨 [Replication] failure on ")) and
  (.payload.body | contains("Application: Replication") and
    contains("Component: lsyncd") and
    contains("Check: systemd-unit") and
    contains("Failure class: systemd-unit-failed") and
    contains("First check: systemctl status caddy-lsyncd.service"))
' "$first_record" >/dev/null || fail schema
[[ -z "$(find "$queue_root/pending" -maxdepth 1 -type f -name '.enqueue.*' -print -quit)" ]] || fail atomic_cleanup

before_dedupe=$(count_records "$queue_root/pending")
CADDY_APPRISE_NOW_EPOCH=300 enqueue_record schema-one
[[ "$(count_records "$queue_root/pending")" -eq "$before_dedupe" ]] || fail dedupe
grep -Fq 'event=deduplicated' "$log_file" || fail dedupe_journal

dedupe_inflight=$queue_root/inflight/${first_record##*/}
mv "$first_record" "$dedupe_inflight"
CADDY_APPRISE_NOW_EPOCH=300 enqueue_record schema-one
[[ ! -e "$first_record" ]] || fail inflight_dedupe
mv "$dedupe_inflight" "$first_record"

if "$enqueue" --source keepalived --severity warning --event-key bad-control \
    --title 'bad' --body $'bad\vcontrol'; then
    fail control_character_acceptance
fi
if "$enqueue" --source keepalived --severity warning --event-key bad-secret \
    --title 'bad' --body 'token=do-not-store'; then
    fail secret_acceptance
fi
if "$enqueue" --source keepalived --severity warning --event-key bad-pipes \
    --title 'bad' --body 'one | two'; then
    fail pipe_delimited_body_acceptance
fi

CADDY_APPRISE_NOW_EPOCH=300 "$enqueue" --source keepalived --severity info \
    --event-key optional-sections --application DNS --component Keepalived \
    --check ownership-state --event standby --impact 'Node remains available as standby' \
    --failure-class none
optional_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -exec jq -r 'if .source == "keepalived" and (.payload.title | contains("standby")) then input_filename else empty end' {} + | tail -1)
[[ -n "$optional_record" ]] || fail optional_section_record_absent
jq -e '.payload.body |
    contains("Summary") and contains("Impact") and contains("Details") and
    (contains("HA and network") | not) and (contains("Next step") | not) and
    (contains("Failure class: none") | not) and (contains("not applicable") | not)' \
    "$optional_record" >/dev/null || fail optional_section_omission
rm -f -- "$optional_record"

CADDY_APPRISE_NOW_EPOCH=300 "$enqueue" --source pihole-web \
    --severity failure --event-key backend-failed \
    --stable-id episode-1-failed --title 'Pi-hole backend failed' \
    --body 'Bounded backend failure'
stable_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -print0 | while IFS= read -r -d '' queue_candidate; do
    if jq -e '.source == "pihole-web"' "$queue_candidate" >/dev/null; then
        printf '%s\n' "$queue_candidate"
    fi
done)
[[ -n "$stable_record" ]] || fail stable_transition_record_absent
CADDY_APPRISE_NOW_EPOCH=900 "$enqueue" --source pihole-web \
    --severity failure --event-key backend-failed \
    --stable-id episode-1-failed --title 'Pi-hole backend failed' \
    --body 'Bounded backend failure'
[[ "$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -exec jq -r 'if .source == "pihole-web" then input_filename else empty end' {} + | wc -l)" -eq 1 ]] || fail stable_transition_dedupe
[[ -f "$stable_record" ]] || fail stable_transition_identity_changed
if "$enqueue" --source pihole-web --severity failure \
    --event-key backend-failed --stable-id '../unsafe' \
    --title 'bad' --body 'bad'; then
    fail unsafe_stable_id_acceptance
fi

sleep 1
enqueue_record schema-two
printf 'success\nsuccess\nsuccess\n' >"$mock_state"
"$worker"
[[ "$(count_records "$queue_root/pending")" -eq 0 ]] || fail delivery_pending
delivery_receipt_count=$(count_records "$queue_root/delivered")
[[ "$delivery_receipt_count" -eq 3 ]] || fail "delivery_receipts_$delivery_receipt_count"
[[ "$(wc -l <"$call_file")" -eq 3 ]] || fail oldest_first_call_count
first_id=${first_record##*/}
grep -Fq "Idempotency-Key: ${first_id%.json}" "$call_file" || fail idempotency_header

receipt_duplicate=$queue_root/pending/$first_id
cp "$queue_root/delivered/$first_id" "$receipt_duplicate"
chmod 0600 "$receipt_duplicate"
calls_before_receipt=$(wc -l <"$call_file")
"$worker"
[[ ! -e "$receipt_duplicate" ]] || fail receipt_reconciliation
[[ "$(wc -l <"$call_file")" -eq "$calls_before_receipt" ]] || fail receipt_duplicate_delivery

# A receipt for a different event must never discard this inflight event.
enqueue_record wrong-receipt
unconfirmed=$(find "$queue_root/pending" -name '*.json' -print -quit)
unconfirmed_name=${unconfirmed##*/}
mv "$unconfirmed" "$queue_root/inflight/$unconfirmed_name"
cp "$queue_root/delivered/$first_id" "$queue_root/delivered/$unconfirmed_name"
receipt_status=0
"$worker" || receipt_status=$?
[[ "$receipt_status" = 75 && -f "$queue_root/inflight/$unconfirmed_name" ]] || fail wrong_receipt
mv "$queue_root/delivered/$unconfirmed_name" "$fixture_root/mismatched"
"$worker"
[[ -f "$queue_root/dead-letter/$unconfirmed_name" ]] || fail missing_receipt_hold
[[ "$(wc -l <"$call_file")" -eq "$calls_before_receipt" ]] || fail wrong_receipt_replay

enqueue_record retry-case
printf 'fail\n' >"$mock_state"
retry_started=$(date +%s)
"$worker"
retry_finished=$(date +%s)
retry_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' -print -quit)
[[ "$(jq -r '.retry.attempt' "$retry_record")" -eq 1 ]] || fail retry_attempt
now=$(date +%s)
next=$(jq -r '.retry.next_attempt_epoch' "$retry_record")
((next >= retry_started + 15 && next <= retry_finished + 25)) || fail bounded_backoff
retry_tmp=$queue_root/pending/.test-retry
jq --argjson now "$now" '.retry.next_attempt_epoch = $now' "$retry_record" >"$retry_tmp"
chmod 0600 "$retry_tmp"
mv -f "$retry_tmp" "$retry_record"
printf 'success\n' >"$mock_state"
"$worker"
[[ "$(count_records "$queue_root/pending")" -eq 0 ]] || fail retry_delivery

enqueue_record allowlisted-case
allowlisted_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' -print -quit)
enqueue_record preserved-case
allowlist=$fixture_root/controlled-records
printf '%s\n' "${allowlisted_record##*/}" >"$allowlist"
chmod 0600 "$allowlist"
printf 'success\n' >"$mock_state"
CADDY_APPRISE_EVENT_ALLOWLIST=$allowlist "$worker"
[[ ! -e "$allowlisted_record" ]] || fail allowlisted_delivery
[[ "$(count_records "$queue_root/pending")" -eq 1 ]] || fail unrelated_record_preservation
printf '../unsafe.json\n' >"$allowlist"
if CADDY_APPRISE_EVENT_ALLOWLIST=$allowlist "$worker"; then
    fail malformed_allowlist_acceptance
fi
printf 'success\n' >"$mock_state"
"$worker"

enqueue_record reboot-case
reboot_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' -print -quit)
mv "$reboot_record" "$queue_root/inflight/${reboot_record##*/}"
before_restart=$(wc -l <"$call_file")
"$worker"
[[ -f "$queue_root/dead-letter/${reboot_record##*/}" ]] || fail interrupted_hold
[[ "$(wc -l <"$call_file")" -eq "$before_restart" ]] || fail interrupted_replay

for outcome in 302 401 403 424 500 timeout truncated invalid receipt-failure; do
    CADDY_APPRISE_NOW_EPOCH=300 enqueue_record "uncertain-$outcome"
    uncertain=$(find "$queue_root/pending" -name '*.json' -print -quit)
    uncertain_name=${uncertain##*/}
    before_attempt=$(wc -l <"$call_file")
    printf '%s\n' "$outcome" >"$mock_state"
    if [[ "$outcome" = receipt-failure ]]; then
        if "$worker" 2>"$fixture_root/receipt-error"; then
            fail receipt_write_succeeded
        fi
        mv "$queue_root/offline" "$queue_root/delivered"
        [[ -f "$queue_root/inflight/$uncertain_name" ]] || fail lost_inflight
    else
        "$worker"
    fi
    "$worker"
    CADDY_APPRISE_NOW_EPOCH=300 enqueue_record "uncertain-$outcome"
    "$worker"
    [[ -f "$queue_root/dead-letter/$uncertain_name" && ! -e "$uncertain" &&
        ! -e "$queue_root/delivered/$uncertain_name" ]] || fail "hold-$outcome"
    [[ "$(wc -l <"$call_file")" -eq $((before_attempt + 1)) ]] || fail "replay-$outcome"
done
grep -Fq 'http_status=424' "$log_file" || fail partial_evidence
grep -Fq 'curl_status=28' "$log_file" || fail timeout_evidence

# A failed backend handshake must not select the endpoint it monitors.
printf 'operator@example.invalid\n' >"$fixture_root/certificate.to"
before_mail=$(wc -l <"$call_file")
for mail_result in 75 0; do
    NOTIFIER_TEST_PAIR=25 CADDY_APPRISE_NOW_EPOCH=$((50000 + mail_result * 1000)) \
        CADDY_SYNC_FAILURE_ENQUEUE_COMMAND=$enqueue \
        CADDY_SYNC_FAILURE_SYSTEMCTL_COMMAND=$mock_systemctl \
        CADDY_SYNC_FAILURE_LOGGER_COMMAND=$mock_logger \
        /bin/bash "$replication_producer" 'systemd unit failed: caddy-cert-expiry.service'
    cert_record=$(find "$queue_root/pending" -name '*.json' -print -quit)
    jq -e '.source == "caddy-certificate"' "$cert_record" >/dev/null || fail certificate_source
    MAIL_RESULT=$mail_result "$worker"
    "$worker"
    disposition=delivered
    if ((mail_result)); then disposition=dead-letter; fi
    [[ -f "$queue_root/$disposition/${cert_record##*/}" ]] || fail certificate_disposition
done
[[ "$(wc -l <"$call_file")" = "$before_mail" && "$(wc -l <"$fixture_root/mail.calls")" = 2 ]] || fail certificate_replay
grep -Fxq 'To: operator@example.invalid' "$fixture_root/message" || fail certificate_to
grep -Fq 'Apprise backend :8443: TLS failed' "$fixture_root/message" || fail certificate_reason
grep -Fq -- '--account=mailgun --auth=on --tls=on --tls-starttls=on --tls-certcheck=on' "$fixture_root/mail.calls" || fail certificate_tls

malformed=$queue_root/pending/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.json
printf '{}\n' >"$malformed"
chmod 0600 "$malformed"
printf 'success\n' >"$mock_state"
"$worker"
[[ -f "$queue_root/dead-letter/${malformed##*/}" ]] || fail malformed_dead_letter

enqueue_record maximum-attempts
maximum_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' -print -quit)
maximum_tmp=$queue_root/pending/.test-maximum
jq --argjson now "$(date +%s)" '.retry.attempt = 7 | .retry.next_attempt_epoch = $now' \
    "$maximum_record" >"$maximum_tmp"
chmod 0600 "$maximum_tmp"
mv -f "$maximum_tmp" "$maximum_record"
printf 'fail\n' >"$mock_state"
"$worker"
[[ -f "$queue_root/dead-letter/${maximum_record##*/}" ]] || fail maximum_dead_letter
maximum_dead_name=${maximum_record##*/}
maximum_dead_key=maximum-attempts
records_before_dead_dedupe=$(count_records "$queue_root/pending")
enqueue_record "$maximum_dead_key"
[[ "$(count_records "$queue_root/pending")" -eq "$records_before_dead_dedupe" ]] || fail dead_letter_dedupe
[[ -f "$queue_root/dead-letter/$maximum_dead_name" ]] || fail dead_letter_preservation

enqueue_record locked-case
calls_before_lock=$(wc -l <"$call_file")
exec 8>"$runtime_root/worker.lock"
flock -n 8 || fail test_lock
printf 'success\n' >"$mock_state"
"$worker"
[[ "$(wc -l <"$call_file")" -eq "$calls_before_lock" ]] || fail concurrent_delivery
flock -u 8
exec 8>&-
"$worker"

grep -Fq -- '--resolve apprise-backend.local.theama.co:8443:10.1.3.83' "$worker" || fail endpoint_ip
grep -Fq 'flock -n 9' "$worker" || fail worker_lock
grep -Fq 'Idempotency-Key:' "$worker" || fail idempotency_contract
grep -Fq 'CADDY_APPRISE_EVENT_ALLOWLIST' "$worker" || fail controlled_allowlist_contract
grep -Fq 'Persistent=true' "$caddy_root/systemd/caddy-apprise-worker.timer" || fail persistent_timer
grep -Fq 'PathChanged=/var/lib/caddy-apprise-queue/pending' \
    "$caddy_root/systemd/caddy-apprise-worker.path" || fail path_activation
grep -Fq 'ProtectSystem=strict' "$caddy_root/systemd/caddy-apprise-worker.service" || fail hardening
# shellcheck disable=SC2016
grep -Fq 'chown "$pi_uid:$pi_gid" "$temporary"' "$enqueue" || fail production_record_owner
# shellcheck disable=SC2016
grep -Fq 'stat -c '\''%u:%g:%a'\'' "$temporary"' "$enqueue" || fail production_record_metadata
[[ -f "$keepalived_producer" ]] || fail keepalived_producer_missing
if grep -Eq '\bcurl\b|APPRISE_(URL|KEY|ENDPOINT)' "$keepalived_producer"; then
    fail keepalived_direct_transport
fi
grep -Fq '/usr/local/libexec/caddy-apprise-enqueue' "$keepalived_producer" || fail keepalived_enqueue
# shellcheck disable=SC2016
grep -Fq -- '--application "$application"' "$keepalived_producer" || fail keepalived_application
# shellcheck disable=SC2016
grep -Fq -- '--component "$component"' "$keepalived_producer" || fail keepalived_component
# shellcheck disable=SC2016
grep -Fq -- '--failure-class "$failure_class"' "$keepalived_producer" || fail keepalived_failure_class
if grep -Eq '\bcurl\b' "$replication_producer"; then
    fail caddy_direct_transport
fi
# shellcheck disable=SC2016
grep -Fq -- '--application "$application"' \
    "$replication_producer" || fail replication_application

keepalived_state_root=$fixture_root/keepalived-state
install -d -m 0700 "$keepalived_state_root"
CADDY_APPRISE_NOW_EPOCH=1200 \
    KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=$enqueue \
    KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
    KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
    KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
    KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
    KEEPALIVED_NOTIFY_STATE_ROOT=$keepalived_state_root \
    /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK FAULT
keepalived_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -exec jq -r 'if .source == "keepalived" then input_filename else empty end' {} +)
[[ -n "$keepalived_record" ]] || fail keepalived_record_absent
jq -e '
  .severity == "failure" and
  (.payload.title | startswith("🚨 [DNS] failure on ")) and
  (.payload.body | contains("Application: DNS") and
    contains("Component: Keepalived PIHOLE_DUALSTACK") and
    contains("Check: ownership-state") and
    contains("Failure class: eligibility-fault-unclassified") and
    contains("VIPs must move") and
    contains("local_vips=0") and
    contains("local_role=standby-node-b") and
    contains("peer_role=preferred-node-a") and
    contains("failover=pending-peer-convergence") and
    contains("First check: journalctl -u keepalived.service -n 50 --no-pager"))
' "$keepalived_record" >/dev/null || fail keepalived_fault_contract
if grep -Eq 'KEEPALIVED_NOTIFY_(DNS|PROXY)_STATUS_FILE|caddy-serving-health/(dns|proxy)|snapshot_(field|valid)' \
    "$keepalived_producer"; then
    fail keepalived_stale_snapshot_dependency
fi
[[ "$(<"$keepalived_state_root/PIHOLE_DUALSTACK.state")" = FAULT ]] ||
    fail keepalived_transition_state
[[ ! -e "$keepalived_state_root/PIHOLE_DUALSTACK.pending" ]] ||
    fail keepalived_pending_acknowledgement

KEEPALIVED_NOTIFY_TEST_JOURNAL='VRRP_Script(check-caddy) failed (exited with status 20)' \
    CADDY_APPRISE_NOW_EPOCH=1500 \
    KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=$enqueue \
    KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
    KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
    KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
    KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
    KEEPALIVED_NOTIFY_STATE_ROOT=$keepalived_state_root \
    /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK FAULT
keepalived_proxy_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -exec jq -r 'if .source == "keepalived" and (.payload.title | contains("[Proxy]")) then input_filename else empty end' {} + | tail -1)
[[ -n "$keepalived_proxy_record" ]] || fail keepalived_proxy_attribution
jq -e '.payload.body | contains("- Component: Caddy") and contains("- Check: ipv4-trusted-https") and contains("- Failure class: https-probe-failed")' \
    "$keepalived_proxy_record" >/dev/null || fail keepalived_proxy_classification
body_value=$(jq -r '.payload.body' "$keepalived_proxy_record")
[[ "$body_value" = *$'Summary\n'*$'\nImpact\n'*$'\nHA and network\n'*$'\nDetails\n'*$'\nNext step\n'* ]] ||
    fail multiline_section_order
[[ "$body_value" != *' | '* ]] || fail pipe_delimited_body_retained

ambiguous_state_root=$fixture_root/keepalived-ambiguous-state
install -d -m 0700 "$ambiguous_state_root"
printf 'BACKUP\n' >"$ambiguous_state_root/PIHOLE_DUALSTACK.state"
chmod 0600 "$ambiguous_state_root/PIHOLE_DUALSTACK.state"
ambiguous_records_before=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -exec jq -r 'if .source == "keepalived" and (.payload.body | contains("eligibility-fault-unclassified")) then "x" else empty end' {} + | wc -l)
KEEPALIVED_NOTIFY_TEST_JOURNAL=$'VRRP_Script(check-caddy) failed (exited with status 20)\nVRRP_Script(check-dns) failed (exited with status 10)' \
    CADDY_APPRISE_NOW_EPOCH=1600 \
    KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=$enqueue \
    KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
    KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
    KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
    KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
    KEEPALIVED_NOTIFY_STATE_ROOT=$ambiguous_state_root \
    /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK FAULT
ambiguous_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -exec jq -r 'if .source == "keepalived" and (.payload.title | contains("[DNS]")) and (.payload.body | contains("eligibility-fault-unclassified")) then input_filename else empty end' {} + | tail -1)
[[ -n "$ambiguous_record" ]] || fail keepalived_ambiguous_attribution
ambiguous_records_after=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -exec jq -r 'if .source == "keepalived" and (.payload.body | contains("eligibility-fault-unclassified")) then "x" else empty end' {} + | wc -l)
[[ "$ambiguous_records_after" -eq "$((ambiguous_records_before + 1))" ]] ||
    fail keepalived_ambiguous_attribution_count

crash_state_root=$fixture_root/keepalived-crash-state
install -d -m 0700 "$crash_state_root"
printf 'BACKUP\n' >"$crash_state_root/PIHOLE_DUALSTACK.state"
printf 'BACKUP\tFAULT\t%s\t2026-08-18T23:00:00Z\n' \
    aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa \
    >"$crash_state_root/PIHOLE_DUALSTACK.pending"
chmod 0600 "$crash_state_root"/*
records_before_pending_retry=$(count_records "$queue_root/pending")
CADDY_APPRISE_NOW_EPOCH=1700 \
    KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=/usr/bin/false \
    KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
    KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
    KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
    KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
    KEEPALIVED_NOTIFY_STATE_ROOT=$crash_state_root \
    /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK FAULT
[[ "$(<"$crash_state_root/PIHOLE_DUALSTACK.state")" = BACKUP &&
-f "$crash_state_root/PIHOLE_DUALSTACK.pending" ]] || fail keepalived_failed_enqueue_lost
CADDY_APPRISE_NOW_EPOCH=1700 \
    KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=$enqueue \
    KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
    KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
    KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
    KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
    KEEPALIVED_NOTIFY_STATE_ROOT=$crash_state_root \
    /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK FAULT
[[ "$((records_before_pending_retry + 1))" -eq "$(count_records "$queue_root/pending")" ]] ||
    fail keepalived_crash_before_enqueue_retry
[[ "$(<"$crash_state_root/PIHOLE_DUALSTACK.state")" = FAULT &&
! -e "$crash_state_root/PIHOLE_DUALSTACK.pending" ]] ||
    fail keepalived_crash_before_enqueue_ack
printf 'BACKUP\n' >"$crash_state_root/PIHOLE_DUALSTACK.state"
printf 'BACKUP\tFAULT\t%s\t2026-08-18T23:00:00Z\n' \
    aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa \
    >"$crash_state_root/PIHOLE_DUALSTACK.pending"
chmod 0600 "$crash_state_root"/*
records_before_pending_retry=$(count_records "$queue_root/pending")
CADDY_APPRISE_NOW_EPOCH=1800 \
    KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=$enqueue \
    KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
    KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
    KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
    KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
    KEEPALIVED_NOTIFY_STATE_ROOT=$crash_state_root \
    /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK FAULT
[[ "$records_before_pending_retry" -eq "$(count_records "$queue_root/pending")" ]] ||
    fail keepalived_crash_after_enqueue_deduplication
[[ "$(<"$crash_state_root/PIHOLE_DUALSTACK.state")" = FAULT &&
! -e "$crash_state_root/PIHOLE_DUALSTACK.pending" ]] ||
    fail keepalived_crash_after_enqueue_ack

unsafe_state_root=$fixture_root/keepalived-unsafe-state
install -d -m 0700 "$unsafe_state_root"
printf 'not-valid\n' >"$unsafe_state_root/PIHOLE_DUALSTACK.state"
chmod 0600 "$unsafe_state_root/PIHOLE_DUALSTACK.state"
records_before_unsafe_state=$(count_records "$queue_root/pending")
KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=$enqueue \
    KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
    KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
    KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
    KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
    KEEPALIVED_NOTIFY_STATE_ROOT=$unsafe_state_root \
    /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK FAULT
[[ "$records_before_unsafe_state" -eq "$(count_records "$queue_root/pending")" ]] ||
    fail keepalived_unsafe_state_enqueued
grep -Fq 'malformed acknowledged state retained' "$CADDY_APPRISE_PRODUCER_LOG" ||
    fail keepalived_unsafe_state_not_classified

if grep -Fq '[Failover Alert] Pi-hole DNS Cluster' "$keepalived_producer"; then
    fail legacy_keepalived_notification_retained
fi
grep -Fq 'caddy-planned-maintenance/v1' "$keepalived_producer" ||
    fail planned_maintenance_contract_absent
if [[ "$EUID" -eq 0 ]]; then
    maintenance_state_root=$fixture_root/keepalived-maintenance-state
    maintenance_file=$fixture_root/planned-maintenance
    install -d -m 0700 "$maintenance_state_root"
    printf 'BACKUP\n' >"$maintenance_state_root/PIHOLE_DUALSTACK.state"
    printf 'caddy-planned-maintenance/v1\taction35al-test\t9999999999\n' >"$maintenance_file"
    chmod 0600 "$maintenance_state_root/PIHOLE_DUALSTACK.state"
    chmod 0644 "$maintenance_file"
    CADDY_APPRISE_NOW_EPOCH=1900 \
        KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=$enqueue \
        KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
        KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
        KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
        KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
        KEEPALIVED_NOTIFY_STATE_ROOT=$maintenance_state_root \
        KEEPALIVED_NOTIFY_MAINTENANCE_FILE=$maintenance_file \
        /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK STOP
    maintenance_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
        -exec jq -r 'if .source == "keepalived" and (.payload.body | contains("Event: planned-maintenance")) then input_filename else empty end' {} + | tail -1)
    [[ -n "$maintenance_record" ]] || fail planned_maintenance_classification
    rm -f -- "$maintenance_file"
    [[ ! -e "$maintenance_file" ]] || fail planned_maintenance_cleanup
    expired_state_root=$fixture_root/keepalived-expired-maintenance-state
    install -d -m 0700 "$expired_state_root"
    printf 'BACKUP\n' >"$expired_state_root/PIHOLE_DUALSTACK.state"
    printf 'caddy-planned-maintenance/v1\taction35al-expired\t1000000000\n' >"$maintenance_file"
    chmod 0600 "$expired_state_root/PIHOLE_DUALSTACK.state"
    chmod 0644 "$maintenance_file"
    CADDY_APPRISE_NOW_EPOCH=2000 \
        KEEPALIVED_NOTIFY_ENQUEUE_COMMAND=$enqueue \
        KEEPALIVED_NOTIFY_LOGGER_COMMAND=$mock_logger \
        KEEPALIVED_NOTIFY_HOSTNAME_COMMAND=$mock_hostname \
        KEEPALIVED_NOTIFY_IP_COMMAND=$mock_ip \
        KEEPALIVED_NOTIFY_JOURNALCTL_COMMAND=$mock_journalctl \
        KEEPALIVED_NOTIFY_STATE_ROOT=$expired_state_root \
        KEEPALIVED_NOTIFY_MAINTENANCE_FILE=$maintenance_file \
        /bin/bash "$keepalived_producer" INSTANCE PIHOLE_DUALSTACK STOP
    expired_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
        -exec jq -r 'if .source == "keepalived" and (.payload.body | contains("action35al-expired") | not) and (.payload.body | contains("State: BACKUP -> STOP")) then input_filename else empty end' {} + | tail -1)
    [[ -n "$expired_record" ]] || fail expired_maintenance_isolation
    rm -f -- "$maintenance_file"
fi

CADDY_APPRISE_NOW_EPOCH=1500 \
    CADDY_SYNC_FAILURE_ENQUEUE_COMMAND=$enqueue \
    CADDY_SYNC_FAILURE_SYSTEMCTL_COMMAND=$mock_systemctl \
    CADDY_SYNC_FAILURE_LOGGER_COMMAND=$mock_logger \
    /bin/bash "$replication_producer" \
    'systemd unit failed: caddy-sync-reconcile.service'
replication_record=$(find "$queue_root/pending" -maxdepth 1 -type f -name '*.json' \
    -exec jq -r 'if .source == "caddy-sync" and (.payload.title | contains("[Replication]")) then input_filename else empty end' {} + | tail -1)
[[ -n "$replication_record" ]] || fail replication_record_absent
jq -e '
  .severity == "failure" and
  (.payload.body | contains("Component: reconciler") and
    contains("received releases cannot activate") and
    contains("VRRP dependency: no"))
' "$replication_record" >/dev/null || fail replication_contract
# Exercise the real producer without sending or queueing a live notification.
notifier_capture=$fixture_root/notifier-capture
cat >"$notifier_capture" <<'CAPTURE'
#!/usr/bin/env bash
printf '%s\n' "$@" >"${NOTIFIER_TEST_CAPTURE:?}"
CAPTURE
chmod 0755 "$notifier_capture"
# Exercise both expiry checks and the failure producer without a live socket.
(
    # shellcheck source=/dev/null
    source "$caddy_root/scripts/check-certificate-expiry.sh"
    openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
        -subj /CN=offline -days 10 -keyout /dev/null -out "$fixture_root/leaf" 2>/dev/null
    # shellcheck disable=SC2317 # Used by the sourced backend check.
    timeout() {
        [[ "$*" == "-k 2s 8s openssl s_client -connect 10.1.3.83:8443 -servername apprise-backend.local.theama.co -verify_hostname apprise-backend.local.theama.co -verify_return_error -showcerts" ]] || return 64
        command cat "$tls_leaf"
        return "$tls_status"
    }
    tls_status=0
    openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
        -subj /CN=offline -days 60 -keyout /dev/null -out "$fixture_root/healthy" 2>/dev/null
    tls_leaf=$fixture_root/healthy
    check_pair "$fixture_root/healthy" >"$fixture_root/pair" 2>&1 || fail pair_healthy
    tls_leaf=$fixture_root/leaf
    pair_rc=0
    check_pair "$fixture_root/leaf" >"$fixture_root/pair" 2>&1 || pair_rc=$?
    [[ "$pair_rc" = 34 ]] || fail pair_short_lifetime
    tls_status=124
    pair_rc=0
    check_pair "$fixture_root/leaf" >"$fixture_root/pair" 2>&1 || pair_rc=$?
    [[ "$pair_rc" = 37 ]] || fail pair_tls_failure
    NOTIFIER_TEST_PAIR=$pair_rc NOTIFIER_TEST_CAPTURE=$fixture_root/notifier-args \
        CADDY_SYNC_FAILURE_ENQUEUE_COMMAND=$notifier_capture \
        CADDY_SYNC_FAILURE_SYSTEMCTL_COMMAND=$mock_systemctl \
        CADDY_SYNC_FAILURE_LOGGER_COMMAND=$mock_logger \
        /bin/bash "$replication_producer" 'systemd unit failed: caddy-cert-expiry.service'
    grep -Fq 'Proxy leaf: expiry <=14d; Apprise backend :8443: TLS failed' "$fixture_root/notifier-args" || fail pair_alert
)
while IFS='|' read -r notifier_case notifier_output notifier_exit notifier_expected; do
    NOTIFIER_TEST_STATE=$notifier_output NOTIFIER_TEST_EXIT=$notifier_exit \
        NOTIFIER_TEST_CAPTURE=$fixture_root/notifier-args \
        CADDY_SYNC_FAILURE_ENQUEUE_COMMAND=$notifier_capture \
        CADDY_SYNC_FAILURE_SYSTEMCTL_COMMAND=$mock_systemctl \
        CADDY_SYNC_FAILURE_LOGGER_COMMAND=$mock_logger \
        /bin/bash "$replication_producer" 'systemd unit failed: caddy-sync-health.service'
    grep -Fq "lsyncd=$notifier_expected lsyncd_query_exit=$notifier_exit caddy=$notifier_expected caddy_query_exit=$notifier_exit" \
        "$fixture_root/notifier-args" || fail "notifier_state_$notifier_case"
    grep -Fxq 'failure reported; prior state not observed' "$fixture_root/notifier-args" || fail notifier_transition
    grep -Fxq 'VIP movement: not observed; VRRP dependency: no' "$fixture_root/notifier-args" || fail notifier_vip
    grep -Fq 'result=exit-code result_query_exit=0' "$fixture_root/notifier-args" || fail notifier_result_status
done <<'CASES'
active|active|0|active
inactive|inactive|3|inactive
failed|failed|3|failed
empty||4|unknown
malformed|unsafe state|1|unknown
mismatch|active|3|active
CASES
NOTIFIER_TEST_STATE=$'active\nfailed' NOTIFIER_TEST_EXIT=3 \
    NOTIFIER_TEST_RESULT='unsafe result' NOTIFIER_TEST_RESULT_EXIT=1 \
    NOTIFIER_TEST_CAPTURE=$fixture_root/notifier-args \
    CADDY_SYNC_FAILURE_ENQUEUE_COMMAND=$notifier_capture \
    CADDY_SYNC_FAILURE_SYSTEMCTL_COMMAND=$mock_systemctl \
    CADDY_SYNC_FAILURE_LOGGER_COMMAND=$mock_logger \
    /bin/bash "$replication_producer" 'systemd unit failed: caddy-sync-health.service'
grep -Fq 'result=unknown result_query_exit=1 lsyncd=unknown lsyncd_query_exit=3 caddy=unknown caddy_query_exit=3' \
    "$fixture_root/notifier-args" || fail notifier_unsafe_output
printf '%s_check_notifier_observed_state=true\n' "$prefix"
grep -Fq -- "failure) severity_icon='🚨'" "$enqueue" || fail failure_icon
grep -Fq -- "warning) severity_icon='⚠️'" "$enqueue" || fail warning_icon
grep -Fq -- "info) severity_icon='ℹ️'" "$enqueue" || fail info_icon
grep -Fq -- "success) severity_icon='✅'" "$enqueue" || fail success_icon
while IFS=$'\t' read -r production_source production_target production_mode \
    production_baseline_hash production_candidate_hash; do
    [[ -n "$production_source" && "$production_source" != \#* ]] || continue
    production_path=$repository_root/$production_source
    [[ -f "$production_path" && ! -L "$production_path" ]] || fail production_source
    [[ "$production_target" = /* && "$production_mode" =~ ^0[0-7]{3}$ ]] ||
        fail production_contract
    [[ "$production_baseline_hash" = absent ||
        "$production_baseline_hash" =~ ^[0-9a-f]{64}$ ]] || fail production_baseline_hash
    [[ "$(sha256sum "$production_path" | awk '{ print $1 }')" = "$production_candidate_hash" ]] || fail production_candidate_hash
done <"$caddy_root/manifests/durable-apprise-production.tsv"
printf '%s_check_schema=true\n' "$prefix"
printf '%s_check_atomic_enqueue=true\n' "$prefix"
printf '%s_check_ordering=true\n' "$prefix"
printf '%s_check_retry_backoff=true\n' "$prefix"
printf '%s_check_deduplication=true\n' "$prefix"
printf '%s_check_stable_transition_deduplication=true\n' "$prefix"
printf '%s_check_reboot_recovery=true\n' "$prefix"
printf '%s_check_concurrency_lock=true\n' "$prefix"
printf '%s_check_controlled_record_isolation=true\n' "$prefix"
printf '%s_check_malformed_dead_letter=true\n' "$prefix"
printf '%s_check_permissions=true\n' "$prefix"
printf '%s_check_systemd_hardening=true\n' "$prefix"
printf '%s_check_production_manifest=true\n' "$prefix"
printf '%s_complete=true\n' "$prefix"
