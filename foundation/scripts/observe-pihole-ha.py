"""Read-only Pi-hole DNS and HTTPS sampling. Run independently of SSH."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import time


def checks(target):
    shared = target == "shared"
    node = {"shared": "55", "preferred": "53", "standby": "54"}[target]
    name = {"shared": "pihole-admin", "preferred": "pihole0", "standby": "pihole00"}[target]
    host = name + ".local.theama.co"
    for family, prefix in (("4", "10.1.0."), ("6", "fd36:5aa8:6971:1::")):
        for transport in ("udp", "tcp"):
            for record, expected in (("A", "10.1.0.56"), ("AAAA", "fd36:5aa8:6971:1::56")):
                yield family + transport + record, [
                    "dig", "-r", "@" + prefix + node, "pihole-admin.local.theama.co.",
                    record, "+short", "+tries=1", "+time=1",
                    "+tcp" if transport == "tcp" else "+notcp", "+ignore", "+noedns",
                ], expected
        address = prefix + ("56" if shared else node)
        if family == "6":
            address = "[" + address + "]"
        paths = [("443", "/admin/login.php", "200")] if shared else [
            ("443", "/healthz", "204"), ("10000", "/", "200")
        ]
        for port, path, code in paths:
            yield family + "https" + port, [
                "curl", "-q", "--noproxy", "*", "--resolve", f"{host}:{port}:{address}",
                "--max-time", "0.7", "-sS", "-o", "/dev/null", "-w", "%{http_code}",
                f"https://{host}:{port}{path}",
            ], code


def probe(check, due):
    label, command, expected = check
    start = time.monotonic()
    try:
        result = subprocess.run(command, capture_output=True, timeout=0.75)
        status = "ok" if result.returncode == 0 and result.stdout.strip() == expected.encode() else "failed"
    except subprocess.TimeoutExpired:
        status = "timeout"
    except OSError:
        status = "client-error"
    end = time.monotonic()
    if status == "ok" and end - start > 0.75:
        status = "late"
    return label, start - due, end - due, status


def observe(target, seconds):
    requests = list(checks(target))
    failed = False
    with ThreadPoolExecutor(max_workers=len(requests)) as pool:
        origin = time.monotonic()
        tick = 0
        while tick <= seconds:
            due = origin + tick
            time.sleep(max(0, due - time.monotonic()))
            started = time.time()
            futures = [pool.submit(probe, item, due) for item in requests]
            results = [f.result() for f in futures]
            elapsed = time.monotonic() - origin
            ok = elapsed < tick + 1 and all(row[3] == "ok" for row in results)
            failed |= not ok
            print(json.dumps(dict(target=target, tick=tick, utc_epoch=started, due=due,
                                  results=results, ok=ok, hold=failed)), flush=True)
            # Preserve observation after a fault. Never replay missed ticks.
            tick = max(tick + 1, int(elapsed) + 1)
    return int(failed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("shared", "preferred", "standby"))
    parser.add_argument("--seconds", type=int, required=True)
    args = parser.parse_args()
    if not 0 <= args.seconds <= 7200:
        parser.error("seconds must be between 0 and 7200 inclusive")
    raise SystemExit(observe(args.target, args.seconds))
