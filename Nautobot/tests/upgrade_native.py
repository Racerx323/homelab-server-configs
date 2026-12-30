"""Compare the same seven identities before migration, after it and after restore."""
import csv
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
import time

isolated = os.environ.get('NAUTOBOT_DB_HOST') == '127.0.0.1'
if isolated and sorted(os.listdir('/sys/class/net')) != ['lo']:
    raise RuntimeError('loopback only')
if (os.environ.get('NAUTOBOT_DB_HOST') not in ('postgresql', '127.0.0.1')
        or os.environ.get('NAUTOBOT_DB_NAME') != 'workload_disposable'
        or not Path('/run/.containerenv').is_file()):
    raise RuntimeError('isolated database required')
phase, = sys.argv[1:]
if phase not in ('baseline', 'upgrade', 'recovery'):
    raise ValueError('phase')
expected = json.loads(Path('/work/candidate.json').read_text()) if phase == 'upgrade' else {
    'nautobot': '3.2.3', 'nautobot-dns-models': '2.3.0'}
for package in ('nautobot', 'nautobot-dns-models'):
    if version(package) != expected[package]:
        raise ValueError('version mismatch')
if phase == 'upgrade':
    for command in (['python3', '-m', 'pip', 'check'],
                    ['nautobot-server', 'check_dns_zone_name_collisions'],
                    ['nautobot-server', 'post_upgrade']):
        subprocess.run(command, check=True, stdin=subprocess.DEVNULL, timeout=450)
import nautobot
nautobot.setup()
from django.apps import apps
from django.core.management import call_command
from nautobot.dcim.models import Device
from server_inventory import export_devices

call_command('migrate', check_unapplied=True, interactive=False, verbosity=0)
devices = list(Device.objects.all())
owned = {o.cf['repository_inventory']['inventory_key']: str(o.pk) for o in devices}
with Path('/work/inventory.csv').open() as f:
    rows = sorted(csv.DictReader(f), key=lambda x: x['inventory_key'])
if len(devices) != 7 or len(owned) != 7 or export_devices(owned) != rows:
    raise ValueError('inventory mismatch')
zones = apps.get_model('nautobot_dns_models', 'dnszone').objects.count()
if zones:
    raise ValueError('unexpected zones')
from django.contrib.auth import get_user_model
from django.test import Client
from nautobot.core.celery import app
from job_probe import probe

# The seed contains only the reviewed inventory. Keep authentication and
# dispatch confined to these throwaway databases and their private Redis.
password = os.environ.pop('QUALIFICATION_PASSWORD')
model = get_user_model()
username = 'w042_rehearsal'
if phase == 'baseline':
    model.objects.create_superuser(username=username, email='rehearsal@example.invalid', password=password)
client = Client()
if not client.login(username=username, password=password):
    raise ValueError('login failed')
client.logout()
from django.conf import settings
if Client().get('/health/', HTTP_HOST=settings.ALLOWED_HOSTS[0]).status_code != 200:
    raise RuntimeError('health check failed')
views = list(apps.get_model('nautobot_dns_models', 'dnsview').objects.order_by('id').values_list('id','name'))
worker = subprocess.Popen(['nautobot-server', 'celery', 'worker', '--loglevel', 'WARNING',
                           '--concurrency', '2'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
try:
    deadline = time.monotonic()+90
    while time.monotonic() < deadline:
        if worker.poll() is not None:
            raise RuntimeError('worker failed to start')
        if app.control.inspect(timeout=2).ping():
            break
    else:
        raise RuntimeError('worker not ready')
    if not probe(username)['job_completed']:
        raise RuntimeError('asynchronous job failed')
    inspector = app.control.inspect(timeout=5)
    for tasks in (inspector.active(), inspector.reserved(), inspector.scheduled()):
        if not tasks or len(tasks) != 1 or any(tasks.values()):
            raise RuntimeError('worker not idle')
finally:
    worker.terminate()
    worker.wait(timeout=45)
print(hashlib.sha256(json.dumps([owned, rows, views], default=str, sort_keys=True).encode()).hexdigest())
