"""Exercise the reviewed CSV through the importer on a disposable native database."""
import csv
import json
import os
from pathlib import Path

if os.environ.get('NAUTOBOT_DB_NAME') != 'workload_disposable':
    raise RuntimeError('Disposable database required')

import nautobot
nautobot.setup()
from django.core.management import call_command
from nautobot.dcim.models import Device
from nautobot.extras.models import CustomField
from server_inventory import FIELD, create_inventory, run_inventory

call_command('migrate', interactive=False, verbosity=0)
with Path('/work/inventory.csv').open(newline='') as source:
    rows = list(csv.DictReader(source))
assert len(rows) == len({row['inventory_key'] for row in rows}) == 7
before = Device.objects.count()
# Collide on the final row after six inserts and prove all writes roll back.
bad_rows = rows[:-1] + [dict(rows[-1], name=rows[0]['name'])]
try:
    create_inventory(bad_rows)
except ValueError as error:
    assert str(error).startswith('Existing inventory name'), str(error)
else:
    raise AssertionError('Accepted colliding name')
assert Device.objects.count() == before
assert not CustomField.objects.filter(key=FIELD).exists()
result = run_inventory(rows)
owned = result["owned"]
assert Device.objects.count() == before + 7
export = result["export"]
assert export == sorted(rows, key=lambda row: row['inventory_key'])
print(json.dumps({'devices_created': len(owned), 'repeat_transaction': 'read only',
                  'late_collision_rolled_back': True, 'export': export}, sort_keys=True))
