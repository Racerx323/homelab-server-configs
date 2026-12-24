"""W-033. Exercise only the journal boundary in an isolated systemd container."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import uuid

import yaml


def main():
    play = Path(__file__).resolve().parents[1] / 'ansible/playbooks/replacement-backup.yaml'
    tasks = yaml.safe_load(play.read_text())[0]['tasks']
    capture, save = tasks[2:4]
    assert save['delegate_to'] == 'localhost'
    argv = capture['ansible.builtin.command']['argv']
    assert argv[0] == '/usr/bin/journalctl'
    assert tasks[4]['name'] == 'Claim an unused protected directory'
    container = subprocess.check_output([
        'podman', 'run', '-d', '--pull=never', '--network=none', '--systemd=always',
        'localhost/munin-master-validation:bookworm', '/sbin/init'], text=True).strip()
    try:
        prefix = ['podman', 'exec', container]
        def run(*args):
            return subprocess.check_output(prefix + list(args), timeout=35, text=True)
        subprocess.run(prefix + ['systemctl', 'is-system-running', '--wait'], timeout=35,
                       stdout=subprocess.DEVNULL, check=False)
        run('systemctl', 'is-active', 'systemd-journald')
        tag = 'cursor-' + uuid.uuid4().hex
        def mark(value):
            run('logger', '-t', tag, value)
            run('journalctl', '--sync')
        mark('earlier')
        import re
        text = run(*argv).strip()
        print('native shape', re.sub('[0-9a-f]{3,}', 'HEX', text)[:100], flush=True)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for case in ('real', 'missing', 'invalid'):
                evidence = root / case
                evidence.mkdir(mode=0o700)
                command = prefix + argv if case == 'real' else ['/usr/bin/echo', '' if case == 'missing' else '-- cursor: s=bogus']
                selected = dict(capture, **{'ansible.builtin.command': {'argv': command}})
                spec = [dict(hosts='localhost', gather_facts=False, connection='local',
                             vars={'capture_evidence': str(evidence)}, tasks=[selected, save])]
                test = root / 'probe.json'
                test.write_text(json.dumps(spec))
                result = subprocess.run(['ansible-playbook', '-i', 'localhost,', str(test)],
                                        env=dict(os.environ, ANSIBLE_LOCAL_TEMP=temp, ANSIBLE_REMOTE_TEMP=temp),
                                        timeout=60, capture_output=True)
                if result.returncode:
                    print('failed tasks', [t['name'] for t in spec[0]['tasks'] if t['name'].encode() in result.stdout], flush=True)
                    for token in ('Permission denied', 'not found', 'censored', 'invalid', 'Syntax error', 'Error while evaluating'):
                        if token.encode() in result.stdout + result.stderr:
                            print(token, flush=True)
                saved = evidence / 'journal-cursor'
                print(case, 'exit', result.returncode, 'saved', saved.exists(), flush=True)
                if case != 'real':
                    assert result.returncode == 2 and not saved.exists()
                    assert capture['name'].encode() in result.stdout and save['name'].encode() not in result.stdout
                    continue
                assert result.returncode == 0 and saved.stat().st_mode & 0o777 == 0o600
                cursor = saved.read_text().removeprefix('-- cursor: ')
                mark('later')
                lines = run('journalctl', '--after-cursor', cursor, '-t', tag,
                            '--no-pager', '--quiet', '-o', 'cat').splitlines()
                print('query exit 0', lines, flush=True)
                assert lines == ['later']
    finally:
        subprocess.run(['podman', 'rm', '-f', container], check=True, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    main()
