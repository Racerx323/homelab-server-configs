"""Prepare, compare and consume one helper-only maintenance operation."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAY = HERE.parent/'playbooks/maintain-capture-helper.yaml'
ADAPTER = HERE/'recurring_node.py'
NODE = HERE/'maintain_capture_helper.py'
READER = HERE/'inspect-recurring-cycle.py'
ACCEPTED = ROOT/'manifests/accepted-live-state.yaml'
SOURCES = [Path(__file__).resolve(), NODE, ADAPTER, READER, PLAY, ACCEPTED,
           ROOT/'manifests/desired-state.yaml', ROOT/'manifests/operation.yaml',
           ROOT/'docs/NAUTOBOT_DEPLOYMENT_PLAN.md', HERE.parent/'ansible.cfg',
           ROOT.parent/'tests/repository/run-with-ansible-local-temp.sh']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, code):
    if not condition:
        raise ValueError(code)


def receipt(root, mode):
    r = json.loads((root/(mode+'.json')).read_bytes())
    require(r['rc']==0, 'command failed')
    rows = [json.loads(s) for s in r['stdout'].splitlines()]
    require([x['stage'] for x in rows]==['baseline',mode+'_passed'], 'incomplete receipt')
    require(rows[0]['boot']==rows[1]['boot'] and rows[0]['invocations']==rows[1]['invocations'], 'continuity')
    return rows


def assemble(root, expires):
    require(yaml.safe_load((ROOT/'manifests/operation.yaml').read_bytes())['operation']
            ==dict(state='clean', authorization_ready=False), 'pending operation')
    expected = yaml.safe_load(ACCEPTED.read_bytes())['recurring_logical_promotion']['runtime_sha256']
    plan = dict(runtime=expected, candidate=ADAPTER.read_text(), candidate_sha256=sha(ADAPTER.read_bytes()),
                reader=READER.read_text(), expires=expires)
    if expires:
        before = receipt(root,'check')[0]
        require(before['candidate']==plan['candidate_sha256'] and
                before['current']==expected['scripts/recurring_node.py'], 'preflight drift')
        plan['baseline']=before['invocations']
    raw = ('PLAN = '+repr(plan)+'\n'+NODE.read_text()).encode()
    record = dict(target='j2-svpi4mf',stage='capture_helper_only', expires=expires,
                  revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                  sources={p.name:sha(p.read_bytes()) for p in SOURCES}, payload=sha(raw))
    return raw,json.dumps(record,sort_keys=True).encode()


def main(root, action, argument=None):
    os.umask(0o077)
    require(root.resolve()==root and root.stat().st_uid==os.getuid() and root.stat().st_mode&0o777==0o700,
            'private operation directory')
    if action in ('check','seal'):
        expires = int(argument) if action=='seal' else 0
        raw, manifest = assemble(root,expires)
        directory = root/('operation' if expires else 'preview')
        directory.mkdir()
        for name, data in [('payload',raw),('manifest',manifest),(PLAY.name,PLAY.read_bytes())]:
            (directory/name).write_bytes(data)
        if action=='seal':
            print(sha(manifest))
            return
    else:
        require(action in ('install','readback'), 'unknown mode')
        directory = root/'operation'
        manifest = (directory/'manifest').read_bytes()
        require(sha(manifest)==argument, 'unreviewed operation')
        expires = json.loads(manifest)['expires']
        raw, current = assemble(root,expires)
        require(current==manifest and raw==(directory/'payload').read_bytes()
                and PLAY.read_bytes()==(directory/PLAY.name).read_bytes(), 'bundle changed')
        if action=='install':
            require(time.time()<expires, 'expired')
            require(not (root/'install.log').exists(), 'attempt exists')
            with (root/'consumed').open('x') as stream:
                stream.write(argument)
                stream.flush()
                os.fsync(stream.fileno())
    env = dict(os.environ, ANSIBLE_CONFIG=str(HERE.parent/'ansible.cfg'))
    command = ['/bin/bash',str(SOURCES[-1]),'ansible-playbook','-i','localhost,',str(directory/PLAY.name),
               '-e','helper_mode='+action,'-e','payload_digest='+sha(raw)]
    with (root/(action+'.log')).open('xb') as log:
        result = subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300)
    if (directory/(action+'.json')).exists():
        (directory/(action+'.json')).rename(root/(action+'.json'))
    require(result.returncode==0,'inspect private '+action+' log')
    rows = receipt(root,action)
    if action=='readback':
        require(receipt(root,'install')[1]==dict(rows[1],stage='install_passed',
                time=receipt(root,'install')[1]['time']), 'independent readback mismatch')
    print(action+' verified')


if __name__=='__main__':
    main(Path(sys.argv[1]),*sys.argv[2:])
