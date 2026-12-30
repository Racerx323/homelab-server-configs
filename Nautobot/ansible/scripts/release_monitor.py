"""Observe the two persistent data services through planned writer transitions."""
import json
import os
from pathlib import Path
import time

from restore_host_monitor import TrialReader, assess_admission, sampler

ROOT = Path(__file__).resolve().parent
ROLES = ('postgresql', 'redis')


def main():
    admission = json.loads((ROOT/'admission.json').read_text())
    admission['services'] = {r: admission['services'][r] for r in ROLES}
    cursor = sampler.run(['/usr/bin/journalctl', '-n', '0', '--show-cursor', '--no-pager']).strip().split('-- cursor: ')[-1]
    reader = TrialReader(cursor, roles=ROLES)
    contract = {'sampling': {'maximum_gap_seconds': 15},
                'stop_criteria': {'mem_available_below_bytes': 1536*1024**2, 'temperature_above_celsius': 80}}
    first = previous = None
    count = 0
    stage = Path('/var/lib/nautobot/protection/staging')/('nautobot-recurring.'+ROOT.name)
    started = time.monotonic()
    try:
        while time.monotonic()-started < 14400:
            sample = reader.sample()
            assess_admission(sample, admission)
            first = first or sample
            sampler.validate(sample, first, previous, contract, roles=ROLES)
            previous = sample
            count += 1
            temp = ROOT/'sample.new'
            with temp.open('x') as stream:
                json.dump(dict(boot=sample['boot_id'], count=count, start=sample['start'],
                               memory=sample['mem_available_bytes'], temperature=sample['cpu_temperature_celsius']), stream)
            temp.chmod(0o644)
            os.replace(temp, ROOT/'sample.json')
            if any((stage/name).is_file() for name in ('serving.json', 'admission_failed.json')):
                return
            time.sleep(5)
        raise ValueError('monitor deadline')
    except Exception as error:
        (ROOT/'monitor-failure.json').write_text(json.dumps(sampler.failure_receipt(error)))
        raise
    finally:
        reader.close()


if __name__ == '__main__':
    main()
