#!/usr/bin/env bash
set -Eeuo pipefail

command_name=${0##*/}
case "$command_name" in
    systemctl | journalctl) ;;
    *) exit 64 ;;
esac
if [[ -n "${CADDY_WEB_HEALTH_TEST_ROOT:-}" ]]; then
    root=$CADDY_WEB_HEALTH_TEST_ROOT
    cursor=test-cursor
    printf '%s\n' "$*" >>"$root/$command_name.calls"
else
    root=${CADDY_SERVING_HEALTH_TARGET_ROOT:?}
    cursor=${CADDY_SERVING_HEALTH_TEST_NODE:?}
    base=${CADDY_SERVING_HEALTH_TEST_REMOTE_BASE:?}
    printf '%s\t%s\n' "$cursor" "$*" >>"$base/$command_name.calls"
fi

if [[ "$command_name" = journalctl ]]; then
    if [[ " $* " = *' --show-cursor '* ]]; then
        cursor_count=0
        if [[ -f "$root/cursor-count" ]]; then
            cursor_count=$(<"$root/cursor-count")
        fi
        ((cursor_count += 1))
        printf '%s\n' "$cursor_count" >"$root/cursor-count"
        printf '%s\n' \
            "-- cursor: s=web-health-$cursor-$cursor_count"
        exit
    fi
    if [[ ! -e "$root/timer-observed" ]]; then
        printf '%s\n' \
            'pihole_web_health event=healthy' \
            'Finished caddy-pihole-web-health.service - timer invocation' \
            >"$root/timer.journal"
        : >"$root/timer-observed"
    fi
    cat "$root/timer.journal"
    exit
fi

case "$1" in
    is-enabled)
        if [[ "${2:-}" = --quiet ]]; then
            [[ "${3:-}" = caddy-pihole-web-health.timer ]]
            exit
        fi
        [[ "${2:-}" = caddy-pihole-web-health.service ]]
        printf 'static\n'
        ;;
    is-active) exit 0 ;;
    daemon-reload) exit 0 ;;
    start)
        [[ "${2:-}" = caddy-pihole-web-health.service ]]
        if [[ "$cursor" = node-a &&
            -e "$base/fail-node-a" ]]; then
            exit 1
        fi
        printf '%s\n' \
            'pihole_web_health event=healthy' \
            'Finished caddy-pihole-web-health.service - direct invocation' \
            >>"$root/service.journal"
        ;;
    show)
        printf '%s\n' 'LoadState=loaded' 'ActiveState=inactive' 'SubState=dead' \
            'Result=success' 'ExecMainStatus=0' \
            'FragmentPath=/etc/systemd/system/caddy-pihole-web-health.service' \
            'ReadWritePaths=/var/lib/caddy-apprise-queue' \
            'SupplementaryGroups=caddy-tls'
        ;;
    *) exit 64 ;;
esac
