"""Import a reviewed inventory into preconfigured Nautobot reference objects."""
from django.db import connection, transaction
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from nautobot.dcim.models import Device, DeviceType, Location, LocationType, Manufacturer
from nautobot.extras.models import CustomField, Role, Status
from nautobot.virtualization.models import VirtualMachine

NATIVE = ('name', 'location', 'role', 'status', 'manufacturer', 'device_type')
METADATA = ('inventory_key', 'management_fqdn', 'board_revision', 'groups', 'functions',
            'components', 'os_distribution', 'os_release', 'memory_mib')
FIELD = 'repository_inventory'


def export_devices(receipt):
    rows = []
    for key, pk in receipt.items():
        device = Device.objects.select_related('location', 'role', 'status', 'device_type__manufacturer').get(pk=pk)
        metadata = device.cf[FIELD]
        if metadata['inventory_key'] != key or set(metadata) != set(METADATA):
            raise ValueError('Inventory metadata drift')
        metadata = metadata.copy()
        metadata['memory_mib'] = str(metadata['memory_mib'])
        rows.append(dict(metadata, name=device.name, location=device.location.name,
                         role=device.role.name, status=device.status.name, device_type=device.device_type.model,
                         manufacturer=device.device_type.manufacturer.name))
    return sorted(rows, key=lambda row: row['inventory_key'])


@transaction.atomic
def import_devices(rows, receipt=None):
    """First import is atomic and create-only. Repeats verify the original UUIDs."""
    if receipt is not None:
        with connection.cursor() as cursor:
            cursor.execute('SET TRANSACTION READ ONLY')
        if export_devices(receipt) != sorted(rows, key=lambda row: row['inventory_key']):
            raise ValueError('Repeat import differs from owned inventory')
        return receipt
    owned = {}
    for row in rows:
        if set(row) != set(NATIVE + METADATA) or row['inventory_key'] in owned:
            raise ValueError('Invalid inventory projection')
        names = (row['name'], row['inventory_key'], row['management_fqdn'], row['management_fqdn'].split('.')[0])
        matches = Q()
        for name in names:
            matches |= Q(name__iexact=name)
        if Device.objects.filter(matches).exists() or VirtualMachine.objects.filter(matches).exists():
            raise ValueError(f"Existing inventory name for {row['inventory_key']}")
        device = Device(name=row['name'], location=Location.objects.get(name=row['location']),
                        role=Role.objects.get(name=row['role']), status=Status.objects.get(name=row['status']),
                        device_type=DeviceType.objects.get(manufacturer__name=row['manufacturer'], model=row['device_type']))
        device.cf[FIELD] = {key: row[key] for key in METADATA}
        memory_mib = int(row['memory_mib'])
        if memory_mib <= 0 or str(memory_mib) != row['memory_mib']:
            raise ValueError('Installed memory must be a positive integer in MiB')
        device.cf[FIELD]['memory_mib'] = memory_mib
        device.validated_save()
        owned[row['inventory_key']] = str(device.pk)
    return owned

@transaction.atomic
def create_inventory(rows):
    """Create the reviewed references and devices together or roll back both."""
    if len(rows) != 7:
        raise ValueError('Expected seven inventory devices')
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL lock_timeout = '3s'")
        cursor.execute("SET LOCAL statement_timeout = '20s'")
        cursor.execute("LOCK TABLE dcim_device, virtualization_virtualmachine, dcim_locationtype, "
                       "dcim_location, extras_role, dcim_manufacturer, dcim_devicetype, extras_customfield "
                       "IN SHARE ROW EXCLUSIVE MODE")
    for model, lookup in (
        (LocationType, {'name__iexact': 'Site'}), (Location, {'name__iexact': 'Homelab'}),
        (Role, {'name__iexact': 'Server'}), (Manufacturer, {'name__iexact': 'Raspberry Pi'}),
        (CustomField, {'key__iexact': FIELD}), (CustomField, {'label__iexact': 'Repository inventory'}),
    ):
        if model.objects.filter(**lookup).exists():
            raise ValueError(f'Reference already exists: {model.__name__}')
    for model_name in {row['device_type'] for row in rows}:
        if DeviceType.objects.filter(model__iexact=model_name).exists():
            raise ValueError('Device type already exists')
    device_ct = ContentType.objects.get_for_model(Device)
    location_type = LocationType(name='Site')
    location_type.validated_save()
    location_type.content_types.add(device_ct)
    status = Status.objects.get(name='Active')
    if not all(status.content_types.filter(pk=ct.pk).exists() for ct in (device_ct, ContentType.objects.get_for_model(Location))):
        raise ValueError('Active status scope changed')
    Location(name='Homelab', location_type=location_type, status=status).validated_save()
    role = Role(name='Server')
    role.validated_save()
    role.content_types.add(device_ct)
    manufacturer = Manufacturer(name='Raspberry Pi')
    manufacturer.validated_save()
    for model in sorted({row['device_type'] for row in rows}):
        DeviceType(manufacturer=manufacturer, model=model, u_height=0, is_full_depth=False).validated_save()
    field = CustomField(key=FIELD, label='Repository inventory', type='json')
    field.validated_save()
    field.content_types.add(device_ct)
    owned = import_devices(rows)
    if export_devices(owned) != sorted(rows, key=lambda row: row['inventory_key']):
        raise ValueError('Precommit inventory comparison failed')
    return owned


def run_inventory(rows):
    owned = create_inventory(rows)
    import_devices(rows, receipt=owned)
    return {'owned': owned, 'export': export_devices(owned)}
