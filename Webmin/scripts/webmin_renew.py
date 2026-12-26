"""Controller for an admitted, serial Webmin renewal. Never print or persist private material."""
import base64
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from cryptography import x509
from cryptography.hazmat.primitives import serialization as ser

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent.parent / 'homelab-notification/apprise-api/scripts'))
from serving_chain import serving_chain

DESTINATIONS = {
    "j1-svpihole00": "pi@pihole00.local.theama.co",
    "j1-svpihole0": "pi@pihole0.local.theama.co",
    "j2-svntp": "ama@ntp.local.theama.co",
    "j2-svntp1": "ama@ntp1.local.theama.co",
    "j1-svmf": "pi@svmf.local.theama.co",
    "j2-svpi4mf": "ama@10.1.2.170"
}
CERT = re.compile(rb'-----BEGIN CERTIFICATE-----[A-Za-z0-9+/=\r\n]+-----END CERTIFICATE-----')
SECRETS = ('CADDY_TLS_CERT_PEM', 'CADDY_TLS_CA_BUNDLE_PEM', 'CADDY_TLS_PRIVATE_KEY_PEM')


NEXT = {key: key.replace('CADDY_TLS_', 'CADDY_TLS_NEXT_') for key in SECRETS}
RENEWAL = ('j1-svpihole00', 'j1-svpihole0', 'j1-svmf')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def doppler(name):
    require(name in SECRETS or name in NEXT.values(), 'unknown secret')
    cmd = ['doppler', 'secrets', 'get', name, '--project', 'homelab-dev', '--config', 'prd_caddy',
           '--plain', '--raw', '--no-read-env', '--no-check-version', '--attempts', '1', '--silent']
    return subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=30)


def certs(data):
    require(not CERT.sub(b'', data).strip(), 'expected certificate-only input')
    return [b + b'\n' for b in CERT.findall(data)]


def material(names, identity, get=doppler):
    leaf, = certs(get(SECRETS[0]))
    cert = x509.load_pem_x509_certificate(leaf)
    require(hashlib.sha256(cert.public_bytes(ser.Encoding.DER)).hexdigest() == identity,
            'unexpected issuance')
    sans = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    require('*.local.theama.co' in sans.get_values_for_type(x509.DNSName), 'shared wildcard required')
    chain = serving_chain(leaf, certs(get(SECRETS[1])))
    issuers = b''.join(certs(chain)[1:])
    # Only public material goes to OpenSSL. Trust comes from the workstation.
    for name in names:
        with os.fdopen(os.memfd_create('issuers'), 'wb') as out:
            out.write(issuers)
            out.flush()
            out.seek(0)
            fd = out.fileno()
            extra = ['-untrusted', f'/proc/self/fd/{fd}'] if issuers else []
            subprocess.run(['openssl', 'verify', '-purpose', 'sslserver', '-verify_hostname', name, *extra],
                           input=leaf, check=True, pass_fds=(fd,), capture_output=True, timeout=10)
    key = get(SECRETS[2])
    require(re.fullmatch(rb'-----BEGIN ((?:RSA |EC )?PRIVATE KEY)-----[A-Za-z0-9+/=\r\n]+-----END \1-----',
                         key.strip()), 'expected single unencrypted key')
    private = ser.load_pem_private_key(key, password=None)
    fmt = (ser.Encoding.DER, ser.PublicFormat.SubjectPublicKeyInfo)
    require(private.public_key().public_bytes(*fmt) == cert.public_key().public_bytes(*fmt), 'key mismatch')
    return {k: base64.b64encode(v).decode() for k, v in dict(key=key, leaf=leaf, issuers=issuers).items()}


def staged_material(names, identity, *, previous, get=doppler):
    """Verify the reviewed transition for Webmin or the direct Apache sites."""
    from fleet_tls import inventory, replacement
    covered = {name for group in inventory().values() for _, _, name in group}
    require(names and set(names) <= covered, 'unknown renewal endpoint')
    pem = get(SECRETS[0])
    old = x509.load_pem_x509_certificate(pem)
    require(hashlib.sha256(old.public_bytes(ser.Encoding.DER)).hexdigest() == previous,
            'rollback identity drift')
    return replacement(identity, pem, lambda name: get(NEXT[name]))


def install(target, request):
    """Pinned transport only to a previously stopped, guarded and admitted host."""
    destination = target['destination']
    require(destination == DESTINATIONS[target['host']], 'unexpected SSH destination')
    cmd = ['ssh', '-F', '/dev/null', '-T', '-S', 'none', '-oBatchMode=yes', '-oStrictHostKeyChecking=yes',
           '-oUpdateHostKeys=no', '-oClearAllForwardings=yes', '-oForwardAgent=no',
           '-oGlobalKnownHostsFile=/dev/null', '-oUserKnownHostsFile=' + str(Path.home() / '.ssh/known_hosts'),
           '-oConnectTimeout=7', destination]
    remote = 'sudo -n /usr/bin/python3 -IB /usr/local/libexec/fleet/webmin_tls.py '
    inspection = subprocess.check_output(cmd + [remote + 'inspect'], stdin=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, timeout=30)
    expected = {k: target[k] for k in ('host', 'boot', 'baseline')}
    raw = (ROOT / 'configs/profiles' / (target['host'] + '-lan-https.json')).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == target['profile_sha256'] and
            json.loads(inspection) == dict(expected, policy=json.loads(raw)), 'admission drift')
    p = subprocess.run(cmd + [remote + 'install'], input=json.dumps(request).encode(), capture_output=True, timeout=65)
    require(p.returncode == 0 and p.stdout.strip() in (b'installed', b'unchanged'),
            'unknown remote outcome, reconcile before continuing')
    return p.stdout.strip().decode()


def wave(plan, approve, admit, accept, *, get=doppler, send=install):
    """The operation owner supplies live admission and authenticated acceptance callbacks."""
    plan = json.loads(json.dumps(plan))
    targets = plan['targets']
    hosts = [t['host'] for t in targets]
    require(hosts and len(hosts) == len(set(hosts)), 'empty or duplicate wave')
    if 'j1-svpihole0' in hosts and 'j1-svpihole00' in hosts:
        require(hosts.index('j1-svpihole00') < hosts.index('j1-svpihole0'), 'standby first')
    names = []
    for row in targets:
        host = row['host']
        require(host in DESTINATIONS and row['destination'] == DESTINATIONS[host]
                and row['key_distribution_approved'] is True,
                'unapproved key recipient')
        raw = (ROOT / 'configs/profiles' / (host + '-lan-https.json')).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == row['profile_sha256'], 'profile changed')
        policy = json.loads(raw)
        networks = [ipaddress.ip_network(n) for n in policy['allow'].split()]
        require(networks == [ipaddress.ip_network('10.1.0.0/22'), ipaddress.ip_network('fd36:5aa8:6971:1::/64')]
                and policy['listen'] == policy['deny'] == '' and policy['ssl'] == policy['redirect_ssl'] == '1'
                and ipaddress.ip_address(policy['bind']) in networks[0]
                and ipaddress.ip_address(policy['sockets'].rsplit(':', 1)[0]) in networks[1], 'unsafe LAN policy')
        names.append(policy['redirect_host'])
    identity = plan['identity']
    require(approve(json.loads(json.dumps(plan))) is True, 'cancelled')
    if plan.get('scope') == 'current-wildcard':
        require(tuple(hosts) == RENEWAL, 'require existing wildcard hosts only')
        values = staged_material(names, identity, previous=plan['previous'], get=get)
    else:
        require('scope' not in plan, 'unknown scope')
        values = material(names, identity, get)
    for row in targets:
        require(admit(row) is True, 'admission failed')
        req = {k: row[k] for k in ('host', 'boot', 'baseline')}
        outcome = send(row, dict(req, identity=identity, material=values))
        require(accept(row, identity, outcome) is True, 'hold remaining hosts')


def deploy(plan, owner, *, get=doppler, send=install):
    """Attended wave. The owner supplies scoped host controls and independent observations."""
    plan = json.loads(json.dumps(plan))
    hosts = [r['host'] for r in plan['targets']]
    if plan.get('scope') == 'current-wildcard':
        require(tuple(hosts) == RENEWAL, 'require existing wildcard hosts only')
    else:
        require('scope' not in plan and hosts == list(DESTINATIONS), 'require reviewed six-host order')
    accepted = []

    def admit(row):
        admission = owner.ready(row['host'])
        require(admission['host'] == row['host'] and admission['boot'] and admission['baseline']
                and all(admission[k] is True for k in ('peer', 'recovery', 'backup_verified', 'controls')),
                'peer, controls or recovery unavailable')
        if plan.get('scope') == 'current-wildcard':
            require(admission.get('served') == [plan['previous']] * 2, 'previous service drift')
            require(row.get('baseline') == admission['baseline'], 'reviewed MiniServ baseline drift')
        state = owner.stage(row['host'])
        require(all(state[k] == admission[k] for k in ('host', 'boot', 'baseline'))
                and state['guard_verified'] is True and state['controls'] is True
                and state['inactive'] is True, 'unsafe staging')
        row.update(boot=state['boot'], baseline=state['baseline'])
        return True

    def accept(row, identity, outcome):
        require(outcome in ('installed', 'unchanged'), 'unknown publication state')
        host = row['host']
        try:
            evidence = owner.activate(dict(row), identity)
            require(evidence['host'] == host and evidence['boot'] == row['boot']
                    and evidence['served'] == [identity, identity]
                    and all(evidence[k] is True for k in ('listeners', 'access', 'updates', 'authentication',
                                                         'peer', 'service', 'controls')), 'acceptance failed')
        except Exception:
            # Only a known publication with separately covered recovery may be reversed.
            if outcome == 'installed' and owner.recovery_authorized(row, identity) is True:
                status = owner.recover(row, identity)
                require(status['host'] == host and status['boot'] == row['boot']
                        and status['baseline'] == row['baseline']
                        and status['controls'] is True and status['peer'] is True
                        and ((plan.get('scope') != 'current-wildcard'
                              and status['result'] == 'restored-held' and status['inactive'] is True
                              and status['listeners'] == [])
                             or (status['result'] == 'restored-verified' and status['accepted'] is True
                                 and (plan.get('scope') != 'current-wildcard'
                                      or status.get('served') == [plan['previous']] * 2))),
                        'unverified recovery')
            raise
        accepted.append(host)
        return True

    wave(plan, owner.approve, admit, accept, get=get, send=send)
    return accepted
