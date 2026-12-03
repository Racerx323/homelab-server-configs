"""Exercise real curl over local sockets; substitute DNS only, not target readiness."""
import http.server
import importlib.util
import json
from pathlib import Path
import socket
import subprocess
import threading
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('transport', Path(__file__).resolve().parents[1] / 'scripts/check-direct-transport.py')
transport = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transport)


class Handler(http.server.BaseHTTPRequestHandler):
    redirect = False
    hosts = []

    def do_GET(self):
        self.hosts.append(self.headers['Host'])
        self.send_response(302 if self.redirect else 200)
        if self.redirect:
            self.send_header('Location', 'http://unapproved.invalid/')
        self.end_headers()

    def log_message(self, *args):
        pass


class IPv6Server(http.server.HTTPServer):
    address_family = socket.AF_INET6


class Transport(unittest.TestCase):
    def test_native_curl_and_denied_redirect_and_dns(self):
        v4 = http.server.HTTPServer(('127.0.0.1', 0), Handler)
        port = v4.server_port
        try:
            v6 = IPv6Server(('::1', port), Handler)
        except OSError:
            v4.server_close()
            raise
        servers = [v4, v6]
        for server in servers:
            threading.Thread(target=server.serve_forever, daemon=True).start()
        profile = {'redirect_host': 'localhost', 'port': str(port), 'bind': '127.0.0.1',
                   'sockets': f'::1:{port}', 'ssl': '0', 'redirect_ssl': '0'}
        native = subprocess.run
        wrong_dns = False

        def run(command, **kwargs):
            if command[0] == 'getent':
                address = ('127.0.0.2' if wrong_dns else '127.0.0.1') if command[1] == 'ahostsv4' else '::1'
                return subprocess.CompletedProcess(command, 0, address + ' STREAM localhost\n', '')
            return native(command, **kwargs)

        try:
            with patch.object(transport.subprocess, 'run', side_effect=run):
                self.assertTrue(transport.check(profile)['accepted'])
                self.assertEqual(Handler.hosts, [f'localhost:{port}'] * 2)
                Handler.redirect = True
                rejected = transport.check(profile)
                self.assertFalse(rejected['accepted'])
                self.assertEqual(rejected['checks'][0]['redirect'], 'rejected_destination')
                wrong_dns = True
                self.assertEqual(transport.check(profile)['checks'][0]['failure'], 'dns_address_mismatch')
        finally:
            Handler.redirect = False
            for server in servers:
                server.shutdown()
                server.server_close()


if __name__ == '__main__':
    unittest.main()
