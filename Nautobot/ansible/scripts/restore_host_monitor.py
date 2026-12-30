#!/usr/bin/env python3
"""Root read-only host sampler; communicates bounded health to the rootless guard.

Ansible starts this in a transient system service. It never stops production.
"""
import argparse
import json
import os
from pathlib import Path
import re
import select
import time

import workload_sampler as sampler


def assess_admission(sample, admission):
    sampler.require(sample['boot_id'] == admission['boot_id'], 'boot_changed')
    for role, expected in admission['services'].items():
        observed = sample['services'][role]['unit']
        sampler.require(all(observed.get(k) == expected[k] for k in ('InvocationID', 'NRestarts')),
                        'admission_service_changed')


class TrialReader(sampler.Reader):
    """Resolve twice before export, then follow the same kernel processes."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.handles = []
        self.poll = select.poll()

    def container_pids(self):
        if not self.handles:
            self.pids = super().container_pids()
            sampler.require(set(self.pids) == {'nautobot-'+r for r in self.roles}, 'service_coverage')
            for value in self.pids.values():
                sampler.require(int(value) > 1, 'container_pid')
                fd = os.pidfd_open(int(value))
                self.handles.append(fd)
                self.poll.register(fd, select.POLLIN)
            sampler.require(super().container_pids() == self.pids, 'service_changed')
        sampler.require(not self.poll.poll(0), 'service_changed')
        return self.pids

    def close(self):
        while self.handles:
            os.close(self.handles.pop())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--token', required=True)
    parser.add_argument('--trial', action='store_true')
    parser.add_argument('--admission', type=Path, required=True)
    args = parser.parse_args()
    if os.getuid() != 0 or not re.fullmatch('nautobot-restore-[a-f0-9]{24}', args.token):
        raise ValueError('monitor_scope')
    admission = json.loads(args.admission.read_text())
    root = Path('/run')/(args.token+'-monitor')
    root.mkdir(mode=0o755)  # Refuse retained state; parent /run is root-owned.
    cursor = sampler.run(['/usr/bin/journalctl', '-n', '0', '--show-cursor', '--no-pager']).strip().split('-- cursor: ')[-1]
    reader = TrialReader(cursor) if args.trial else sampler.Reader(cursor)
    contract = {'sampling':{'maximum_gap_seconds':15},
                'stop_criteria':{'mem_available_below_bytes':1536*1024**2,'temperature_above_celsius':80}}
    first = previous = None
    started = time.monotonic()
    try:
        while time.monotonic()-started < 4200:
            sample = reader.sample()
            assess_admission(sample, admission)
            if first is None: first = sample
            sampler.validate(sample, first, previous, contract)
            previous = sample
            value = {'passed':True,'monotonic':time.monotonic(),'boot_id':sample['boot_id']}
            temporary = root/'sample.new'
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
            with os.fdopen(fd,'w') as stream: json.dump(value,stream)
            os.replace(temporary,root/'sample.json')
            time.sleep(5)
        raise ValueError('monitor_deadline')
    except Exception as error:
        # Readers treat missing/stale or failed evidence as stop, never health.
        value = sampler.failure_receipt(error)
        with (root/'failure.json').open('x') as stream: json.dump(value,stream)
        raise
    finally:
        if isinstance(reader, TrialReader):
            reader.close()


if __name__ == '__main__': main()
