"""Coordinate approved inactive sender and edge credential stages only."""

import argparse
from contextlib import ExitStack
import fcntl
import hashlib
import json
import select
import importlib.util
import os
from pathlib import Path
import resource
import subprocess
import sys

import yaml

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
OWNER = HERE.with_name("run-restic-repository-preflight.py")
SENDER = HERE.with_name("weekly_sender.py")
HELPER = ROOT / "Caddy/scripts/weekly_credential.py"
EDGE = ROOT / "Caddy/manifests/serving-health-operation.yaml"
OUTER = ROOT / "Caddy/scripts/run-serving-health-deployment-outer.sh"
TRANSACTION = ROOT / "Caddy/scripts/apply-serving-health-deployment.sh"
OPERATION = ROOT / "Nautobot/manifests/operation.yaml"
SSH = ("/usr/bin/ssh", "-T", "-F", "/dev/null", "-oBatchMode=yes",
       "-oStrictHostKeyChecking=yes", "-oUpdateHostKeys=no", "-oIdentityFile=none",
       "-oForwardAgent=no", "-oClearAllForwardings=yes", "-oConnectionAttempts=1",
       "-oConnectTimeout=8", "ama@10.1.2.170", "/usr/bin/sudo", "-n",
       "/usr/bin/python3", "-I", "-B", "-")


def load_owner():
    spec = importlib.util.spec_from_file_location("bounded", OWNER)
    owner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(owner)
    owner.BUNDLE_DOMAIN = "nautobot-weekly-pair-v2"
    return owner


def candidate(owner):
    paths = (HERE, OWNER, SENDER, HELPER, OPERATION, EDGE,
             ROOT / "Nautobot/manifests/desired-state.yaml",
             OUTER, TRANSACTION)
    inputs = {path: path.read_bytes() for path in paths}
    rows = [(str(path.relative_to(ROOT)), hashlib.sha256(data).hexdigest())
            for path, data in inputs.items()]
    return owner.bundle_hash(rows), inputs


def transfer(inputs, received, retained):
    # Use the same reviewed bytes at both ends. No remote temporary script.
    source = inputs[HELPER] + b"\n" + inputs[SENDER]
    namespace = {}
    exec(compile(source, "<weekly>", "exec"), namespace)
    namespace["require_pipes"](received, retained)
    program = source + b"\nimport sys\nremote_stage(sys.modules['__main__'])\n"
    result = subprocess.run(SSH, input=program, capture_output=True, timeout=45)
    if result.returncode or result.stderr or len(result.stdout) != 154:
        raise RuntimeError("sender result uncertain")
    observed, original = result.stdout[:77], result.stdout[77:]
    namespace["_validate_line"](observed, original)
    for fd, line in ((received, observed), (retained, original)):
        if os.write(fd, line) != len(line):
            raise OSError("private pipe interrupted")


def validate(approved, digest, inputs):
    edge = yaml.safe_load(inputs[EDGE])
    state = yaml.safe_load(inputs[OPERATION])["operation"]
    binding = b"readonly operation_sha256=" + hashlib.sha256(inputs[EDGE]).hexdigest().encode()
    if (approved != digest or state.get("state") != "clean"
            or state.get("authorization_ready") is not False
            or binding not in inputs[OUTER].splitlines()
            or edge.get("transaction_sha256") != hashlib.sha256(inputs[TRANSACTION]).hexdigest()
            or edge.get("scope") != "weekly-credential-only"
            or edge.get("status") != "defined-unexecuted"):
        raise PermissionError("sender candidate unavailable")


def execute(approved, digest, inputs, received=3, retained=4):
    validate(approved, digest, inputs)
    transfer(inputs, received, retained)


def coordinate(send, mode="live", env=None):
    """Keep the two admissions and both installations in one edge process."""
    with ExitStack() as stack:
        def pipe():
            read, write = os.pipe()
            return (stack.enter_context(os.fdopen(read, "rb", buffering=0)),
                    stack.enter_context(os.fdopen(write, "wb", buffering=0)))

        observed, observed_out = pipe()
        original, original_out = pipe()
        ready, notify = pipe()
        released, release = pipe()
        # Duplicate above 6 so Bash redirections cannot clobber a later source.
        ends = (observed, original, notify, released)
        with ExitStack() as copies:
            fds = []
            for end in ends:
                fd = fcntl.fcntl(end, fcntl.F_DUPFD_CLOEXEC, 10)
                copies.callback(os.close, fd)
                fds.append(fd)
            command = ["/bin/bash", "-c",
                       'exec "$1" "$2" 3<&"$3" 4<&"$4" 5>&"$5" 6<&"$6"',
                       "weekly", str(OUTER), mode, *map(str, fds)]
            edge = subprocess.Popen(command, env=env, pass_fds=fds, stdin=subprocess.DEVNULL)
        for end in ends:
            end.close()
        try:
            if not select.select([ready], [], [], 300)[0] or ready.read(32) != b"admitted\n":
                raise RuntimeError("edge admission unavailable")
            send(observed_out.fileno(), original_out.fileno())
            observed_out.close()
            original_out.close()
            if edge.poll() is not None or release.write(b"release\n") != 8:
                raise RuntimeError("release uncertain")
        finally:
            release.close()
            observed_out.close()
            original_out.close()
            status = edge.wait()
        if status:
            raise RuntimeError("edge result uncertain")


def main():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.umask(0o077)
    owner = load_owner()
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("show-request", "show-hash", "stage-pair"))
    parser.add_argument("identities", nargs="*")
    args = parser.parse_args()
    digest, inputs = candidate(owner)
    edge_hash = hashlib.sha256(inputs[OUTER]).hexdigest()
    if args.mode != "stage-pair":
        if args.identities:
            parser.error("unexpected approval inputs")
        if args.mode == "show-hash":
            print(digest)
        else:
            print(json.dumps({"approval": "pending", "bundle_domain": owner.BUNDLE_DOMAIN,
                              "execution_argv": ["python3", str(HERE.relative_to(ROOT)),
                                                 "stage-pair", digest, edge_hash]}))
        return 0
    try:
        if args.identities != [digest, edge_hash]:
            raise PermissionError("unapproved pair")
        validate(args.identities[0], digest, inputs)

        def send(received, retained):
            current, checked = candidate(owner)
            execute(digest, current, checked, received, retained)

        env = {"PATH": "/usr/bin:/bin", "HOME": str(Path.home()),
               "SSH_AUTH_SOCK": os.environ["SSH_AUTH_SOCK"]}
        coordinate(send, env=env)
    except Exception:
        print("Hold. Reconcile sender and both edges before continuation.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main())
