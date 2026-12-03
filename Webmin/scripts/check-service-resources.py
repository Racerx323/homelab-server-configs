#!/usr/bin/python3
"""Observe the selected Webmin memory contract before starting its workload."""
import argparse
import json
from pathlib import Path


def check(root=Path('/sys/fs/cgroup'), membership=Path('/proc/self/cgroup'), expected=None):
    report = {'accepted': False, 'observed': {}, 'error': None}
    expected = expected if expected is not None else {'memory.high': '134217728', 'memory.max': '201326592', 'memory.swap.max': '0'}
    try:
        rows = [line[3:] for line in membership.read_text().splitlines() if line.startswith('0::')]
        if len(rows) != 1 or not rows[0].startswith('/') or '..' in Path(rows[0]).parts:
            raise ValueError('invalid cgroup membership')
        root = root.resolve(strict=True)
        group = (root / rows[0].lstrip('/')).resolve(strict=True)
        group.relative_to(root)
        if group == root:
            raise ValueError('service cgroup required')
        for name in (*expected, 'memory.current', 'memory.peak', 'memory.events'):
            report['observed'][name] = (group / name).read_text().strip()
        if any(report['observed'][name] != value for name, value in expected.items()):
            raise ValueError('effective Webmin memory limits differ')
        if any(int(report['observed'][name]) < 0 for name in ('memory.current', 'memory.peak')):
            raise ValueError('invalid memory accounting')
        events = dict(line.split() for line in report['observed']['memory.events'].splitlines())
        if int(events['oom_kill']) != 0:
            raise ValueError('OOM kill observed')
        report['accepted'] = True
    except (OSError, ValueError, KeyError) as error:
        report['error'] = str(error)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name, default in [('high', '134217728'), ('max', '201326592'), ('swap-max', '0')]:
        parser.add_argument('--memory-' + name, default=default)
    args = parser.parse_args()
    expected = {'memory.high': args.memory_high, 'memory.max': args.memory_max,
                'memory.swap.max': args.memory_swap_max}
    if any(value != 'max' and not value.isdecimal() for value in expected.values()):
        parser.error('memory values must be unsigned bytes or max')
    result = check(expected=expected)
    print(json.dumps(result), flush=True)
    raise SystemExit(0 if result['accepted'] else 1)
