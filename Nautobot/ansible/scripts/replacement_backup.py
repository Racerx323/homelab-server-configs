"""One attended replacement using the installed protection unit and its guard."""
from datetime import datetime, time
import hashlib
import json
import os
from pathlib import Path
import socket
import sys
import subprocess
import tempfile
import time as clock
from zoneinfo import ZoneInfo

from recurring_protection import atomic, in_window, validate
from schedule_install import metadata, require, services, system, unit_links
from cycle_reader import inspect_receipts, runtime_hashes

BASE = Path('/var/lib/nautobot/protection')
RUNTIME = BASE/'runtime'
STATE = BASE/'state/state.json'
PREFIX = 'nautobot-protection'
ZONE = ZoneInfo('America/Chicago')
HERE = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def window(config, day, hour):
    require(type(hour) is int and 7 <= hour <= 21, 'daytime_only')
    result = dict(config, window_date=day, start_hour=hour, start_minute=30,
                  latest_start_minute=hour*60+50, end_hour=hour+1, end_minute=30)
    validate(result)
    return result


def replace(path, expected, data):
    metadata(path)
    require(digest(path.read_bytes()) == expected, 'changed_input')
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(stream.name, path)


def check_runtime(expected):
    runtime_hashes(RUNTIME, expected)
    units = [Path(n).name for n in expected if n.startswith('units/')]
    unit_links(dict(unit_names=units, runtime_directory=str(RUNTIME),
                    unit_directory='/var/lib/nautobot/.config/systemd/user'), True)
    for unit in units:
        info = dict(line.split('=', 1) for line in system(
            'show', unit, '-p', 'ActiveState,NeedDaemonReload,DropInPaths,FragmentPath').splitlines())
        require(info['NeedDaemonReload'] == 'no' and not info['DropInPaths']
                and Path(info['FragmentPath']).resolve() == RUNTIME/'units'/unit, 'unit_drift')
        if unit.endswith('.timer') and not unit.endswith('-guard.timer'):
            require(info['ActiveState'] == 'active', 'timer_inactive')


def idle():
    return all(system('show', PREFIX+s, '-p', 'ActiveState', '--value') in ('inactive', 'failed')
               for s in ('.service', '-guard.timer', '-guard.service', '-recovery.service'))


def check_previous(previous):
    prior = Path(previous['root'])
    metadata(prior, True)
    require(prior.parent == BASE/'staging' and previous['phase'] == 'failed'
            and previous['reason'] == 'preflight_failed' and not any(prior.iterdir()), 'prior_preflight')


def run(op):
    require(os.getuid() == 999 and socket.gethostname() == 'j2-svpi4mf', 'target')
    boot = Path('/proc/sys/kernel/random/boot_id')
    admitted = boot.read_text()
    expected = op['runtime_sha256']
    check_runtime(expected)
    before = services()
    metadata(STATE)
    previous = json.loads(STATE.read_bytes())
    extra = op.get('purpose') == 'additional_backup'
    prior_hash = op['completed_state'] if extra else op['failed_state']
    require(digest(STATE.read_bytes()) == prior_hash and idle(), 'prior_state')
    if extra:
        require(previous['phase'] == 'complete' and previous['exit_status'] == 0
                and previous['configuration_sha256'] == expected['supervisor.json'], 'healthy_cycle_required')
    else:
        check_previous(previous)
        failed = BASE/'staging'/op['failed_root']/'application-capture-result.json'
        metadata(failed)
        require(digest(failed.read_bytes()) == op['failed_capture'], 'incident_drift')
    config = RUNTIME/'supervisor.json'
    node = RUNTIME/'scripts/recurring_node.py'
    original = config.read_bytes()
    old_node = node.read_bytes()
    require(digest(original) == expected['supervisor.json']
            and digest(old_node) == expected['scripts/recurring_node.py'], 'source_drift')
    if not extra:
        candidate = (HERE/'recurring_node.py').read_bytes()
        require(digest(candidate) == op['diagnostic_sha256'], 'diagnostic_drift')
    dated = window(json.loads(original), op['day'], op['hour'])
    raw = (json.dumps(dated, sort_keys=True)+'\n').encode()
    require(in_window(dated, datetime.now(ZONE)), 'outside_window')
    require(dated['unit_prefix'] == PREFIX and dated['state_directory'] == str(STATE.parent),
            'supervisor_identity')
    atomic(HERE/'admission.json', dict(boot=admitted.strip(), services=before, config=digest(raw)))
    # Keep exact originals locally even if the controller disconnects.
    for name, data in [('original.json', original), ('original.py', old_node)]:
        with (HERE/name).open('xb') as stream:
            stream.write(data)
    require(boot.read_text() == admitted and idle() and digest(STATE.read_bytes()) == prior_hash,
            'admission_changed')
    if extra:
        result = capture(config, raw, original, boot, admitted)
    else:
        result = launch(node, config, candidate, raw, old_node, original, boot, admitted, op['probe'])
    updated = dict(expected)
    if not extra and result.returncode == 0:
        updated['scripts/recurring_node.py'] = digest(candidate)
    check_runtime(updated)
    after = services()
    require(all(before['nautobot-'+r+'.service'] == after['nautobot-'+r+'.service']
                for r in ('postgresql','redis')), 'data_restart')
    require(result.returncode == 0 and (extra or digest(failed.read_bytes()) == op['failed_capture']), 'cycle_failed')
    state = json.loads(STATE.read_bytes())
    root = Path(state['root'])
    require(root.parent == BASE/'staging' and root != Path(previous['root']) and (extra or root != failed.parent) and
            state['configuration_sha256'] == digest(raw), 'cycle_identity')
    h = op['hour']
    receipt = inspect_receipts(root, state, op['day'], True, window=(time(h,30), time(h,50), time(h+1,30)))
    system('start', PREFIX+'-freshness.service')
    fresh = json.loads((STATE.parent/'freshness.json').read_bytes())
    require(fresh['fresh'] is True and fresh['checked_at'] >= state['last_success']
            and boot.read_text() == admitted, 'freshness')
    atomic(HERE/'verified.json', receipt)


def quarantine(approved):
    sys.path.insert(0, str(RUNTIME/'scripts'))
    import recurring_node as adapter
    adapter.quarantine_probe(HERE, approved=approved)
    adapter.media_directories()


def launch(node, config, candidate, raw, old_node, original, boot, admitted, approved):
    keep = False
    result = None
    replace(node, digest(old_node), candidate)
    try:
        quarantine(approved)
        require(boot.read_text() == admitted and idle(), 'admission_changed')
        result = capture(config, raw, original, boot, admitted)
        keep = result.returncode == 0 and json.loads(STATE.read_bytes())['phase'] == 'complete'
    finally:
        if not keep and idle() and config.read_bytes() == original and boot.read_text() == admitted:
            replace(node, digest(candidate), old_node)
    return result


def capture(config, raw, original, boot, admitted):
    replace(config, digest(original), raw)
    try:
        result = subprocess.run(['/usr/bin/systemctl', '--user', 'start', PREFIX+'.service'],
                                timeout=2000, capture_output=True)
    finally:
        # Never change the binding while recovery can still be using it.
        deadline = clock.monotonic()+315
        while not idle() and clock.monotonic() < deadline:
            clock.sleep(2)
        require(boot.read_text() == admitted and idle() and
                json.loads(STATE.read_bytes())['phase'] in ('complete','failed','recovered_failure'),
                'manual_reconciliation')
        replace(config, digest(raw), original)
    return result


if __name__ == '__main__':
    os.umask(0o077)
    run(json.loads((HERE/'operation.json').read_bytes()))
