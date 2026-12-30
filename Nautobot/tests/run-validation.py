#!/usr/bin/env python3
"""Local validation entry point; no remote operations or containers."""
from pathlib import Path
import shlex
import subprocess
import sys
import os
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
import yaml
ROOT = Path(__file__).resolve().parents[2]

def run(argv):
    subprocess.run(argv, cwd=ROOT, check=True)

if __name__ == '__main__':
    config = yaml.safe_load((ROOT / '.pre-commit-config.yaml').read_text())
    # Local system hooks already declare complete argv. Run each unique
    # contract once without re-scanning the Git index for every invocation.
    commands = {}
    for repo in config['repos']:
        for h in repo['hooks']:
            if not (h['id'].startswith('nautobot-') or h['id'] in {
                    'restic-initialization-contracts', 'restic-canary-contracts', 'restic-restore-contracts'}):
                continue
            if (repo['repo'] != 'local' or h['language'] != 'system'
                    or h.get('pass_filenames', True) or h.get('args')):
                raise ValueError('review changed hook contract: ' + h['id'])
            commands[tuple(shlex.split(h['entry']))] = h['id']
    for argv, name in commands.items():
        print(name, flush=True)
        run(argv)
    for script in ('validate-contracts.py', 'validate-memory-controller.py', 'validate-package-cleanup.py'):
        run(['/bin/bash', 'tests/repository/run-with-ansible-local-temp.sh', sys.executable,
             'Nautobot/ansible/scripts/' + script])
