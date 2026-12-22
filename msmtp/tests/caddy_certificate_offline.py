"""Exercise the worker's msmtp invocation on disposable loopback only."""
import os
from pathlib import Path
import socket
import ssl
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

if (not Path('/run/.containerenv').exists() or os.getenv('CERT_TEST') != 'disposable'
        or set(os.listdir('/sys/class/net')) != {'lo'} or os.getuid() != 0):
    raise SystemExit('requires disposable network-none container')

worker = Path('/worker').read_text()
function = worker[worker.index('send_certificate()'):worker.index('valid_record()')]
# The queue regression checks jq rendering. Here supply only the two message fields.
command = '''set -eo pipefail
route_directory=$PWD
mail_binary=/usr/bin/msmtp
jq() { echo fixture; }
''' + function + '\nsend_certificate record'
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    Path('certificate.to').write_text('operator@example.invalid\n')
    subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                    '-days', '1', '-subj', '/CN=localhost', '-addext', 'subjectAltName=DNS:localhost',
                    '-keyout', 'key', '-out', 'cert'], check=True, stderr=subprocess.DEVNULL)
    subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                    '-days', '1', '-subj', '/CN=untrusted', '-keyout', 'other-key',
                    '-out', 'other'], check=True, stderr=subprocess.DEVNULL)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain('cert', 'key')
    for case in ('no-starttls', 'untrusted', 'reject', 'lost-reply', 'timeout', 'accept'):
        events = []
        with socket.create_server(('127.0.0.1', 0)) as listener:
            listener.settimeout(4)
            trust = tmp + '/other' if case == 'untrusted' else tmp + '/cert'
            Path('/etc/msmtprc').write_text(f'''account mailgun
host localhost
port {listener.getsockname()[1]}
from fixture@example.invalid
user fixture
password fixture
tls_trust_file {trust}
''')
            def serve():
                with listener.accept()[0] as conn:
                    conn.settimeout(4)
                    stream = conn.makefile('rwb', buffering=0)
                    stream.write(b'220 local\r\n')
                    for line in stream:
                        op = line.split()[0]
                        events.append(op)
                        if op == b'EHLO':
                            stream.write(b'250-local\r\n250 AUTH PLAIN\r\n' if case == 'no-starttls' or b'STARTTLS' in events
                                         else b'250-local\r\n250 STARTTLS\r\n')
                        elif op == b'STARTTLS':
                            stream.write(b'220 ready\r\n')
                            stream.close()
                            try:
                                conn = context.wrap_socket(conn, server_side=True)
                            except ssl.SSLError:
                                return
                            stream = conn.makefile('rwb', buffering=0)
                            break
                        else:
                            return
                    else:
                        return
                    with conn, stream:
                        for line in stream:
                            op = line.split()[0]
                            events.append(op)
                            if op == b'EHLO':
                                stream.write(b'250-local\r\n250 AUTH PLAIN\r\n')
                            elif op == b'AUTH':
                                stream.write(b'535 rejected\r\n' if case == 'reject' else b'235 ok\r\n')
                            elif op == b'DATA':
                                stream.write(b'354 continue\r\n')
                                while (part := stream.readline()) not in (b'.\r\n', b''):
                                    pass
                                events.append(b'end')
                                if case == 'timeout':
                                    time.sleep(11)
                                    return
                                if case == 'lost-reply':
                                    return
                                stream.write(b'250 accepted\r\n')
                            elif op == b'QUIT':
                                stream.write(b'221 done\r\n')
                                return
                            else:
                                if op == b'RCPT':
                                    events.append(line.strip())
                                stream.write(b'250 ok\r\n')
            with ThreadPoolExecutor(max_workers=1) as pool:
                server = pool.submit(serve)
                result = subprocess.run(['bash', '-c', command], timeout=12, capture_output=True)
                try:
                    server.result(timeout=6)
                except (BrokenPipeError, ConnectionResetError):
                    if case != 'untrusted':
                        raise
            assert b'EHLO' in events, (case, result.stderr[:160])
            assert (result.returncode == 0) == (case == 'accept'), (case, events, result.stderr[:160])
            assert (b'AUTH' in events) == (case in ('reject', 'lost-reply', 'timeout', 'accept')), (case, events)
            if case in ('accept', 'lost-reply', 'timeout'):
                assert events.count(b'end') == events.count(b'RCPT') == 1
                assert b'RCPT TO:<operator@example.invalid>' in events
            else:
                assert b'DATA' not in events
            print(case, 'passed')
