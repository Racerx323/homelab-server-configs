"""Inside a portless release container. No scheduler dispatch or account creation."""
import csv
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.parse import urlsplit


def check(ok):
    if not ok:
        raise ValueError('release probe failed')


def main(mode):
    import nautobot
    nautobot.setup()
    from django.apps import apps
    from django.conf import settings
    from django.test import Client
    from nautobot.core.celery import app
    from nautobot.dcim.models import Device
    from server_inventory import export_devices
    from recovery_probe import broker_empty
    from redis import Redis
    import runpy

    check(os.getuid() == 999 and os.environ['NAUTOBOT_DB_NAME'] == 'nautobot')
    for url in (settings.CELERY_BROKER_URL, settings.CACHES['default']['LOCATION']):
        check(urlsplit(url).hostname == '127.0.0.1')
    broker = Redis.from_url(settings.CELERY_BROKER_URL, socket_timeout=5)
    check(broker_empty(broker))

    def run(step, *args):
        print("release-step="+step, file=sys.stderr, flush=True)
        subprocess.run(args, stdin=subprocess.DEVNULL, check=True, timeout=450)

    if mode == 'migrate':
        run('pip_check', 'python3', '-m', 'pip', 'check')
        run('dns_check', 'nautobot-server', 'check_dns_zone_name_collisions')
        run('post_upgrade', 'nautobot-server', 'post_upgrade')
        return
    check(mode in ('baseline', 'candidate', 'predecessor'))
    run('migration_check', 'nautobot-server', 'migrate', '--check')
    devices = list(Device.objects.all())
    owned = {d.cf['repository_inventory']['inventory_key']: str(d.pk) for d in devices}
    with Path('/release/inventory.csv').open() as stream:
        rows = sorted(csv.DictReader(stream), key=lambda row: row['inventory_key'])
    check(len(devices) == len(owned) == 7 and export_devices(owned) == rows)
    dns = 'nautobot_dns_models'
    check(not apps.get_model(dns, 'dnszone').objects.exists())
    views = list(apps.get_model(dns, 'dnsview').objects.order_by('id').values_list('id', 'name'))
    fingerprint = hashlib.sha256(json.dumps([owned, rows, views], default=str, sort_keys=True).encode()).hexdigest()
    if mode != 'baseline':
        client = Client()
        check(client.login(username='admin', password=sys.stdin.readline().strip()))
        client.logout()
        check(Client().get('/health/', HTTP_HOST=settings.ALLOWED_HOSTS[0]).status_code == 200)
        # Resolve the scheduler implementation without starting its dispatch loop.
        from celery.utils.imports import symbol_by_name
        check(callable(symbol_by_name(app.conf.beat_scheduler)))
        worker = subprocess.Popen(['nautobot-server', 'celery', 'worker', '--loglevel', 'WARNING',
                                   '--concurrency', '2'], stdin=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 100
            while time.monotonic() < deadline and worker.poll() is None:
                if app.control.inspect(timeout=2).ping():
                    break
            else:
                raise RuntimeError('worker readiness')
            check(runpy.run_path('/release/startup-job-probe.py')['probe']()['job_completed'])
            from recovery_probe import worker_empty
            check(worker_empty(app.control.inspect(timeout=5)) and broker_empty(broker))
        finally:
            worker.terminate()
            check(worker.wait(timeout=45) == 0)
        check(broker_empty(broker))
    print('RELEASE=' + json.dumps({'inventory': fingerprint, 'versions': {
        k: version(k) for k in ('nautobot', 'nautobot-dns-models')}}))


if __name__ == '__main__':
    main(sys.argv[1])
