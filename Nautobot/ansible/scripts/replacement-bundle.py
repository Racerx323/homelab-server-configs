"""Reuse the one-use capture transport for an attended replacement."""
from datetime import date
import importlib.util
import json
from pathlib import Path
import re
import sys

import yaml

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('transport', Path(__file__).with_name('capture-resume-bundle.py'))
transport = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transport)
transport.STAGE = 'recurring_replacement'
transport.FILES = {
    'launcher.py': 'Nautobot/ansible/scripts/replacement-bundle.py',
    'capture-resume-bundle.py': 'Nautobot/ansible/scripts/capture-resume-bundle.py',
    'playbook.yaml': 'Nautobot/ansible/playbooks/replacement-backup.yaml',
    'operation.yaml': 'Nautobot/manifests/operation.yaml',
    'accepted.yaml': 'Nautobot/manifests/accepted-live-state.yaml',
    'desired.yaml': 'Nautobot/manifests/desired-state.yaml',
    'PLAN.md': 'Nautobot/docs/NAUTOBOT_DEPLOYMENT_PLAN.md',
    'ansible-temp.sh': 'tests/repository/run-with-ansible-local-temp.sh',
    'runtime/cycle_reader.py': 'Nautobot/ansible/scripts/inspect-recurring-cycle.py',
}
for script in ('replacement_backup', 'recurring_protection', 'schedule_install', 'recurring_node'):
    transport.FILES['runtime/'+script+'.py'] = 'Nautobot/ansible/scripts/'+script+'.py'


def validate(root):
    op = yaml.safe_load((root/'operation.yaml').read_text())
    accepted = yaml.safe_load((root/'accepted.yaml').read_text())['recurring_logical_promotion']
    check = transport.require
    check(op == json.loads((root/'runtime/operation.json').read_bytes()), 'identity')
    common = {'operation', 'day', 'hour', 'runtime_sha256', 'controller_timeout_seconds'}
    extra = op.get('purpose') == 'additional_backup'
    fields = {'purpose','completed_state'} if extra else {
        'diagnostic_sha256','failed_capture','failed_state','failed_root','probe'}
    check(set(op) == common | fields, 'scope')
    check(op['operation'] == dict(state='pending', stage=transport.STAGE, execution_enabled=True,
                                  authorization_ready=True, source_commit=op['operation']['source_commit'],
                                  target='j2-svpi4mf') and re.fullmatch('[0-9a-f]{40}', op['operation']['source_commit']),
          'operation')
    check(op['runtime_sha256'] == accepted['runtime_sha256'] and
          accepted['status'] == 'first_scheduled_cycle_accepted', 'baseline')
    check(date.fromisoformat(op['day']).isoformat() == op['day'] and type(op['hour']) is int
          and 7 <= op['hour'] <= 21 and op['controller_timeout_seconds'] == 3000, 'window')
    if extra:
        check(re.fullmatch('[0-9a-f]{64}', op['completed_state']), 'completed_state')
        return op
    check(op['diagnostic_sha256'] == transport.sha(root/'runtime/recurring_node.py'), 'diagnostics')
    check(all(re.fullmatch('[0-9a-f]{64}', op[k]) for k in ('failed_capture', 'failed_state')), 'incident')
    check(re.fullmatch(r'nautobot-recurring\.[a-z0-9_]+', op['failed_root']), 'failed_root')
    probe = op['probe']
    check(set(probe) == {'name','device','inode','size','mtime_ns'} and probe['size'] == 0
          and re.fullmatch(r'test-[a-f0-9-]{36}\.txt', probe['name'])
          and all(type(probe[k]) is int and probe[k] > 0 for k in ('device','inode','mtime_ns')),
          'probe_identity')
    return op


transport.validate = validate
if __name__ == '__main__':
    sys.exit(transport.main())
