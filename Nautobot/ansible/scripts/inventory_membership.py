"""Compare an owned Nautobot projection with production targets without connection data."""
import json
import sys
from pathlib import Path
from uuid import UUID

def snapshot():
    from django.db import connection, transaction
    from nautobot.dcim.models import Device
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute('SET TRANSACTION READ ONLY')
            cursor.execute("SET LOCAL statement_timeout = '5s'")
        if Device.objects.count() > 10000:
            raise ValueError("inventory limit")
        return [dict(id=str(device.pk), name=device.name,
                     inventory_key=device.cf['repository_inventory']['inventory_key'],
                     groups=device.cf['repository_inventory']['groups'])
                for device in Device.objects.all()[:10000]]


def membership(snapshot, baseline, children):
    owned = baseline['owned']
    names = {row['inventory_key']: row['name'] for row in baseline['export']}
    if (len(set(map(UUID, owned.values()))) != len(owned) or not owned
            or len(names) != len(baseline['export']) or set(names) != set(owned)):
        raise ValueError('ambiguous baseline')
    seen, groups = set(), {}
    for row in snapshot:
        key = row['inventory_key']
        if (key in seen or key not in owned or owned[key] != row['id']
                or names[key] != row['name']):
            raise ValueError('unexpected server identity')
        seen.add(key)
        for group in row['groups'].split(';'):
            members = groups.setdefault(group, [])
            if not group or key in members:
                raise ValueError('invalid membership')
            members.append(key)
    result = {k: sorted(v) for k, v in groups.items()}
    if seen != set(owned) or result != {k: sorted(v['hosts']) for k, v in children.items()}:
        raise ValueError('target mismatch')
    return result


if __name__ == '__main__':
    import yaml
    inventory = Path(__file__).resolve().parents[3] / 'inventory/prod/hosts.yaml'
    children = yaml.safe_load(inventory.read_text())['all']['children']
    print(json.dumps(membership(json.load(sys.stdin), json.loads(Path(sys.argv[1]).read_text()),
                                children), sort_keys=True))
