"""W-031 candidate for the existing queue. Not selected by installed units."""
import base64
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import ssl
import stat

from recurring_delivery import format_alert, require

HOST = 'apprise.local.theama.co'
PATH = '/notify/apprise'
ENDPOINT = 'https://' + HOST + PATH


def send(contract, payload):
    require(contract['method'] == 'authenticated_apprise' and contract['endpoint'] == ENDPOINT
            and contract['hostname'] == 'j2-svpi4mf', 'notification_destination')
    message = json.dumps(format_alert(contract, payload)).encode()
    directory = Path(os.environ.get('CREDENTIALS_DIRECTORY', ''))
    require(directory.is_absolute(), 'credential_directory')
    fd = os.open(directory/'recurring-password', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.geteuid()
                and stat.S_IMODE(info.st_mode) in (0o400, 0o600), 'credential_metadata')
        password = stream.read(74).removesuffix(b'\n')
    require(re.fullmatch(rb'[!-~]{24,72}', password), 'credential_format')
    auth = base64.b64encode(b'nautobot-recurring:' + password).decode('ascii')
    conn = HTTPSConnection(HOST, timeout=5, context=ssl.create_default_context())
    try:
        conn.request('POST', PATH, body=message, headers={
            'Authorization': 'Basic ' + auth, 'Content-Type': 'application/json',
            'Idempotency-Key': payload['event_id']})
        return conn.getresponse().status == 200
    finally:
        conn.close()
