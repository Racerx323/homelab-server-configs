#!/usr/bin/env python3
"""Controller-side, read-only pilot observation. Stream readers over one SSH session."""
import argparse
import json
import shlex
import subprocess
from pathlib import Path

import yaml

SCRIPTS = Path(__file__).resolve().parent
SSH = ["ssh", "-T", "-i", str(Path.home() / ".ssh/ed25519"), "-o", "IdentitiesOnly=yes",
       "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=8",
       "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=2", "ama@10.1.2.170"]

SAMPLE = r"""
import socket
import sys
require(socket.gethostname() == 'j2-svpi4mf' and os.getuid() == 0, 'target_identity')
boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
cursor = json.loads(run(['/usr/bin/journalctl','-n','1','-o','json',
                         '--output-fields=__CURSOR','--quiet']))['__CURSOR']
reader = Reader(cursor, roles=('postgresql','redis'))
deadline = time.monotonic() + int(sys.argv[1])
tick = time.monotonic()
while tick < deadline:
    # Writer containers may disappear during capture. Read their unit states independently.
    sample = reader.sample()
    require(sample['boot_id'] == boot, 'boot_changed')
    units = run(USER + ['/usr/bin/systemctl','--user','show',
                *['nautobot-'+role+'.service' for role in ('web','worker','scheduler','protection')],
                '--property=Id,ActiveState,SubState,Result,InvocationID,NRestarts'])
    sample['writer_and_protection_units'] = [
        dict(line.split('=',1) for line in block.splitlines()) for block in units.strip().split('\n\n')]
    sample['host_oom_kills'] = pairs(Path('/proc/vmstat').read_text())['oom_kill']
    print(json.dumps(sample), flush=True)
    tick += 5
    if tick < deadline:
        time.sleep(max(0, tick-time.monotonic()))
"""

def stream(name, body, arguments, user):
    source = (SCRIPTS / name).read_text()
    # Import the exact reader without installing it or invoking its original CLI.
    program = "ns={'__name__':'pilot_reader'}\nexec(" + repr(source) + ", ns)\nexec(" + repr(body) + ", ns)"
    command = ["sudo", "-n", "-u", user, "env", "XDG_RUNTIME_DIR=/run/user/999",
               "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/999/bus", "/usr/bin/python3",
               "-I", "-B", "-u", "-", *arguments]
    subprocess.run([*SSH, "cd / && " + shlex.join(command)], input=program.encode(), check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_subparsers(dest="action", required=True)
    sample = action.add_parser("sample")
    sample.add_argument("seconds", type=int, choices=range(1, 3601), metavar="SECONDS")
    baseline = action.add_parser("baseline")
    baseline.add_argument("path", type=Path)
    daily = action.add_parser("daily")
    daily.add_argument("path", type=Path)
    daily.add_argument("day")
    args = parser.parse_args()
    if args.action == "sample":
        stream("workload_sampler.py", SAMPLE, [str(args.seconds)], "root")
    elif args.action == "baseline":
        cmd = ["sudo","-n","-u","nautobot","env","XDG_RUNTIME_DIR=/run/user/999",
               "systemctl","--user","show","nautobot-postgresql.service","nautobot-redis.service",
               "--property=Id,InvocationID"]
        raw = subprocess.check_output([*SSH, "test \"$(hostname)\" = j2-svpi4mf && cat /proc/sys/kernel/random/boot_id && " + shlex.join(cmd)], text=True)
        boot, units = raw.strip().split("\n", 1)
        ids = [dict(line.split("=",1) for line in block.splitlines()) for block in units.split("\n\n")]
        accepted = yaml.safe_load((SCRIPTS.parents[1] / "manifests/accepted-live-state.yaml").read_text())
        with args.path.open("x") as out:
            json.dump(dict(runtime_sha256=accepted["recurring_logical_promotion"]["runtime_sha256"],
                           boot_id=boot, data_service_invocations={u["Id"]:u["InvocationID"] for u in ids}), out)
    else:
        stream("inspect-recurring-cycle.py", """
import sys
result = collect(json.loads(sys.argv[1]), sys.argv[2])
print(json.dumps(result), flush=True)
raise SystemExit(0 if result['local_checks_passed'] else 2)
""", [args.path.read_text(), args.day], "nautobot")

if __name__ == "__main__":
    main()
