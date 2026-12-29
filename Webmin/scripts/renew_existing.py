"""Attended serial cutover. Each activation requires a separate browser finish."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import socket
import ssl
import subprocess
import sys

import webmin_renew as w
from webmin_renew import ROOT, require

LEGACY = ('j1-svpihole00', 'j1-svpihole0', 'j1-svmf')
FIRST = ('j2-svntp', 'j2-svntp1', 'j2-svpi4mf')


def order(plan):
    groups = {'current-wildcard': LEGACY, 'first-wildcard': FIRST}
    hosts = groups.get(plan.get('scope'))
    require(hosts and tuple(r['host'] for r in plan['targets']) == hosts, 'host order')
    for row in plan['targets']:
        require(row['destination'] == w.DESTINATIONS[row['host']], 'destination')
    return hosts


# No passwords or key bytes in observations. Bind continuity to live admission.
REMOTE = """
from pathlib import Path
import hashlib,json,subprocess,socket,os,shutil,tempfile
os.umask(0o077)
def run(*args):
    return subprocess.check_output(args,text=True,timeout=40).strip()
def show(unit,prop):
    return run('systemctl','show',unit,'-p',prop,'--value')
def check(ok, label):
    if not ok:
        raise ValueError(label)
def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()
host=socket.gethostname()
boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
check(host.lower()==row['host'] and boot and boot==prior.get('boot',boot),'identity')
base=Path('/etc/webmin')
config=base/'miniserv.conf'
files=['config','miniserv.users','package-updates/config','miniserv.conf','miniserv.pem','miniserv.ca','miniserv.cert']
svc='webmin.service'
permits={'j2-svntp':'10-fleet-foundation.conf','j2-svntp1':'10-first-start.conf'}
name=host.lower()
existing=[]
if name.startswith('j2-'):
    files=files[:5]
    check(all(not os.path.lexists(base/n) for n in ['miniserv.ca','miniserv.cert']),'unexpected legacy files')
if name in permits:
    existing=['/etc/systemd/system/webmin.service.d/'+permits[name]]
    files.extend(existing+['.installation-accepted'])
    check((base/'.installation-accepted').is_file(),'start permit')
    check('ConditionPathExists=/etc/webmin/.installation-accepted' in Path(existing[0]).read_text(),'permit drift')
peers=['caddy','keepalived'] if host.lower().startswith('j1-svpihole') else ['apache2']
if name in permits:
    peers=['timeservice']
elif name=='j2-svpi4mf':
    peers=['netdata']
controls={n:show(n,'InvocationID') for n in peers}
check(all(controls.values()) and all(show(n,'ActiveState')=='active' for n in peers),'peer health')
if name in permits:
    check(show('timeservice','NeedDaemonReload')=='no','pending time service change')
    controls['time_overrides']={n:digest(Path(n)) for n in show('timeservice','DropInPaths').split()}
    controls['permits']={n:digest(base/n) for n in files[5:]}
    controls['limits']=[show(svc,p) for p in ('MemoryHigh','MemoryMax','MemorySwapMax','CPUQuotaPerSecUSec','TasksMax')]
check(controls==prior.get('controls',controls),'peer continuity')
protected={f:digest(base/f) for f in files[:3]}
check(protected==prior.get('protected',protected),'protected settings')
unit=show(svc,'InvocationID')
guard='/etc/systemd/system/webmin.service.d/40-fleet-https.conf'
helper='/usr/local/libexec/fleet/webmin_tls.py'
def active():
    check(show(svc,'ActiveState')=='active' and show(svc,'NRestarts')=='0','webmin state')
if phase in ('preview','stage'):
    active()
    check(unit and digest(config)==row['baseline'] and show(svc,'DropInPaths').split()==existing,'baseline')
    check(all(not os.path.lexists(path) for path in [guard,helper,base/'fleet-https.json',
        Path(helper).with_name('configure-miniserv.py'),base/'fleet-tls']),'staging collision')
    check(not run('systemctl','list-jobs','--no-legend','--no-pager'),'active jobs')
    check(not any(show(n,'ActiveState')=='active' for n in ['apt-daily','apt-daily-upgrade']),'package job')
    if phase=='stage':
        backup=Path(tempfile.mkdtemp(prefix='.webmin-before-',dir='/etc'))
        for f in files:
            src=base/f
            check(src.is_file() and not src.is_symlink() and src.stat().st_uid==0,'unsafe backup source')
            dst=backup/f.replace('/','-')
            shutil.copyfile(src,dst)
            check(digest(src)==digest(dst) and dst.stat().st_mode & 0o777 == 0o600,'backup')
        print(json.dumps(dict(backup=str(backup),boot=boot)),flush=True)
        check(digest(config)==row['baseline'] and show(svc,'InvocationID')==unit,'drift')
        run('systemctl','stop',svc)
        check(show(svc,'ActiveState')=='inactive' and not run('ss','-Hlnut','sport = :10000'),'stop')
else:
    check(show(svc,'DropInPaths').split()==existing+[guard] and helper in show(svc,'ExecCondition')
          and helper in show(svc,'ExecStartPost'),'effective guard')
    for name,expected in tools.items():
        path=Path(name)
        check(not path.is_symlink() and path.stat().st_uid==0 and
              path.stat().st_mode & 0o777==0o644 and digest(path)==expected,'tool drift')
    if phase=='inspect':
        check(digest(config)==row['baseline'] and show(svc,'ActiveState')=='inactive','staged baseline')
    else:
        if phase=='start':
            check(show(svc,'ActiveState')=='inactive','unexpected start')
            run('/usr/bin/python3','-IB',helper,'check')
            run('systemctl','start',svc)
            unit=show(svc,'InvocationID')
        active()
        check(unit and (phase=='start' or unit==prior['unit']),'service continuity')
        run('/usr/bin/python3','-IB',helper,'running')
        check(show(svc,'InvocationID')==unit,'restart')
print(json.dumps(dict(host=host,boot=boot,unit=unit,protected=protected,controls=controls)))
"""


def direct(row, identity, denied=False):
    path = ROOT/'configs/profiles'/(row['host']+'-lan-https.json')
    require(hashlib.sha256(path.read_bytes()).hexdigest()==row['profile_sha256'], 'profile drift')
    profile=json.loads(path.read_bytes())
    name=profile['redirect_host']
    result=subprocess.run([sys.executable,'-IB',ROOT/'scripts/check-direct-transport.py','--profile',path],
                          capture_output=True, timeout=40)
    transport=json.loads(result.stdout)
    require(result.returncode==0 and transport['accepted'], 'browser transport')
    ctx=ssl.create_default_context()
    for record in transport['checks']:
        with socket.create_connection((record['expected_address'],10000),5) as raw, ctx.wrap_socket(raw,server_hostname=name) as conn:
            require(hashlib.sha256(conn.getpeercert(True)).hexdigest()==identity,'served generation')
    if denied:
        peer = LEGACY[1] if row['host'] == LEGACY[0] else LEGACY[0]
        source = 'peer,profile,identity=' + repr((peer,profile,identity)) + """
import socket,ssl,hashlib,subprocess,json
assert socket.gethostname().lower()==peer
links=json.loads(subprocess.check_output(['ip','-j','-6','address','show','scope','global'],timeout=5))
src=next(a['local'] for link in links for a in link['addr_info'] if a['local'].startswith('2'))
addr=profile['sockets'].rsplit(':',1)[0]
with socket.create_connection((addr,10000),5,source_address=(src,0)) as raw, ssl.create_default_context().wrap_socket(raw,server_hostname=profile['redirect_host']) as conn:
    assert hashlib.sha256(conn.getpeercert(True)).hexdigest()==identity
    status=conn.makefile('rb').readline(256).split()[1]
    print(int(status),flush=True)
"""
        result = subprocess.run(['ssh','-oBatchMode=yes','-oStrictHostKeyChecking=yes',w.DESTINATIONS[peer],
                                 'cd / && /usr/bin/python3 -IB -'],input=source.encode(),capture_output=True,timeout=25)
        require(result.returncode == 0 and result.stdout.strip() == b'403', 'peer denial unverified')
        transport['denied_ipv6_peer'] = peer
    return transport


def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review',type=Path)
    parser.add_argument('host',choices=LEGACY+FIRST)
    parser.add_argument('phase',choices=['preview','activate','confirmed'])
    args=parser.parse_args()
    os.umask(0o077)
    plan=json.loads(args.review.read_bytes())
    hosts=order(plan)
    index=hosts.index(args.host)
    row=plan['targets'][index]
    require(row['destination']==w.DESTINATIONS[args.host],'destination')
    root=args.review.parent
    directory=root/('webmin-'+args.host)
    if args.phase=='activate':
        directory.mkdir(mode=0o700)
    if args.phase!='preview':
        for earlier in hosts[:index]:
            receipt=json.loads((root/('webmin-'+earlier)/'webmin-browser-acceptance.json').read_bytes())
            require(receipt['host'].lower()==earlier and receipt['accepted'] and receipt['identity']==plan['identity'],
                    'previous acceptance missing')
    folder=directory if args.phase!='preview' else root
    tools={'/usr/local/libexec/fleet/'+n:ROOT/'scripts'/n for n in ['webmin_tls.py','configure-miniserv.py']}
    guard='webmin.service.d/40-fleet-https.conf'
    tools['/etc/systemd/system/'+guard]=ROOT/'systemd'/guard
    tools={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in tools.items()}
    def remote(phase,prior):
        source='row,phase,prior,tools='+repr((row,phase,prior,tools))+'\n'+REMOTE
        cmd=['ssh','-F','/dev/null','-T','-oBatchMode=yes','-oConnectTimeout=7','-oStrictHostKeyChecking=yes',
             '-oUpdateHostKeys=no',row['destination'],'cd / && sudo -n /usr/bin/python3 -IB -']
        p=subprocess.run(cmd,input=source.encode(),capture_output=True,timeout=95)
        prefix=folder/(args.host+'-'+phase)
        for suffix,data in [('out',p.stdout),('err',p.stderr),('rc',str(p.returncode).encode())]:
            with prefix.with_suffix('.'+suffix).open('xb') as stream:
                stream.write(data)
        p.check_returncode()
        print(args.host,phase,'passed',flush=True)
        return json.loads(p.stdout.splitlines()[-1])
    startup=directory/'webmin-startup.json'
    if args.phase=='confirmed':
        state=json.loads(startup.read_bytes())
        current=remote('finish',state)
        require(current==state,'browser continuity')
        transport=direct(row,plan['identity'],True)
        url='https://'+transport['hostname']+':10000/'
        receipt=dict(accepted=True,host=current['host'],boot_id=current['boot'],identity=plan['identity'],
                     baseline_sha256=hashlib.sha256(startup.read_bytes()).hexdigest(),transport=transport,
                     canonical_url=url,operator_confirmation=dict(hostname_dashboard_loaded=True,
                     normal_refresh_without_rejection=True,url=url))
        (directory/'webmin-browser-acceptance.json').write_text(json.dumps(receipt))
        return
    for i,peer in enumerate(plan['targets']):
        if args.phase=='preview' and i!=index:
            continue
        if hosts == FIRST and i >= index:
            profile=ROOT/'configs/profiles'/(peer['host']+'-lan-https.json')
            require(hashlib.sha256(profile.read_bytes()).hexdigest()==peer['profile_sha256'], 'profile drift')
            continue
        direct(peer,plan['identity'] if args.phase=='activate' and i<index else plan['previous'])
    if args.phase=='preview':
        remote('preview',{})
        return
    values=w.staged_material([json.loads((ROOT/'configs/profiles'/(r['host']+'-lan-https.json')).read_bytes())['redirect_host'] for r in plan['targets']],
                             plan['identity'],previous=plan['previous'])
    prior=remote('stage',{})
    variables=dict(ansible_hostname=prior['host'],admitted_boot=prior['boot'],fleet_server_root=str(ROOT.parent),
                   foundation=dict(webmin_access_profile=args.host+'-lan-https'),ansible_python_interpreter='/usr/bin/python3')
    subprocess.run(['/bin/bash',ROOT.parent/'tests/repository/run-with-ansible-local-temp.sh','ansible-playbook',
                    '-i',row['destination'].split('@')[1]+',','-u',row['destination'].split('@')[0],'--ssh-common-args=-o StrictHostKeyChecking=yes',
                    ROOT/'ansible/stage-renewal.yaml','-e',json.dumps(variables)],check=True,timeout=150)
    remote('inspect',prior)
    admitted=dict(row,boot=prior['boot'])
    request=dict(host=args.host,boot=prior['boot'],baseline=row['baseline'],identity=plan['identity'],material=values)
    require(w.install(admitted,request)=='installed','publication unknown')
    print('installed',flush=True)
    state=remote('start',prior)
    startup.write_text(json.dumps(state))
    (directory/'continuity.json').write_text(json.dumps(dict(operation_admitted_boot_id=prior['boot'])))
    direct(row,plan['identity'],True)
    print('ready for operator sign-in',flush=True)


if __name__=='__main__':
    run()
