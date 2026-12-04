"""Real certificate-verified TLS receiver tests; no browser or authority claim."""
import http.client
import json
import secrets
import ssl
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from mcp_https import FixtureHTTPS, LIFETIME, tls_context
from mcp_stdio import VERSION


class SessionClockTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cert, key = Path(tmp.name) / "cert.pem", Path(tmp.name) / "key.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", "/CN=GWEC clock test", "-addext", "subjectAltName=IP:127.0.0.1",
                        "-keyout", str(key), "-out", str(cert)], check=True, capture_output=True)
        self.client_tls = ssl.create_default_context(cafile=str(cert))
        self.token = secrets.token_urlsafe(32)
        self.now = 10.0
        self.factory_advance = 0
        self.call_advance = 0
        self.requests = []
        requests = self.requests

        class Target(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(self.path)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"owned synthetic result")

            def log_message(self, *_):
                pass

        self.target = HTTPServer(("127.0.0.1", 0), Target)
        self.start_server(self.target)
        self.receiver = FixtureHTTPS(0, tls_context(cert, key), self.token, self.factory, clock=self.clock)
        self.start_server(self.receiver)

    def start_server(self, server):
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join, 3)
        self.addCleanup(server.shutdown)

    def clock(self):
        if isinstance(self.now, Exception):
            raise self.now
        return self.now

    def probe(self, path):
        conn = http.client.HTTPConnection("127.0.0.1", self.target.server_port, timeout=3)
        try:
            conn.request("GET", path)
            return conn.getresponse().read().decode()
        finally:
            conn.close()

    def factory(self):
        self.probe("/compile")
        self.now += self.factory_advance
        owner = self

        class Service:
            state = "negotiated"

            def handle(self, request):
                if request["method"] == "notifications/initialized":
                    self.state = "ready"
                    return None
                if request["method"] == "tools/call":
                    value = owner.probe("/read")
                    owner.now += owner.call_advance
                    return {"result": {"text": value}}
                return {"result": {}}

        return Service()

    def send(self, method, sid=None):
        message = {"jsonrpc": "2.0", "method": method, "id": 1}
        if method == "initialize":
            message["params"] = {"protocolVersion": VERSION, "capabilities": {},
                                 "clientInfo": {"name": "clock-test", "version": "1"}}
        elif method == "notifications/initialized":
            del message["id"]
        headers = {"Authorization": "Bearer " + self.token, "Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream"}
        if sid is not None:
            headers.update({"Mcp-Session-Id": sid, "MCP-Protocol-Version": VERSION})
        conn = http.client.HTTPSConnection("127.0.0.1", self.receiver.server_port,
                                           context=self.client_tls, timeout=3)
        try:
            conn.request("POST", "/mcp", body=json.dumps(message), headers=headers)
            reply = conn.getresponse()
            return reply.status, reply.getheader("Mcp-Session-Id"), reply.read()
        finally:
            conn.close()

    def ready(self):
        status, sid, _ = self.send("initialize")
        self.assertEqual(status, 200)
        self.assertEqual(self.send("notifications/initialized", sid)[0], 202)
        return sid

    def test_positive_and_normal_expiry(self):
        sid = self.ready()
        self.assertIn(b"owned synthetic result", self.send("tools/call", sid)[2])
        self.now += LIFETIME
        self.assertEqual(self.send("tools/call", sid), (404, None, b""))
        self.assertEqual(self.requests, ["/compile", "/read"])
        self.assertEqual(self.send("initialize")[0], 200)

    def test_nan_revokes_before_target_and_cannot_recover(self):
        sid = self.ready()
        self.now = float("nan")
        self.assertEqual(self.send("tools/call", sid), (404, None, b""))
        self.now = 20.0
        self.assertEqual(self.send("tools/call", sid), (404, None, b""))
        self.assertEqual(self.send("initialize"), (503, None, b""))
        self.assertEqual(self.requests, ["/compile"])

    def test_backward_clock_revokes_before_target(self):
        sid = self.ready()
        self.now = 9.0
        self.assertEqual(self.send("tools/call", sid), (404, None, b""))
        self.assertEqual(self.requests, ["/compile"])

    def test_invalid_initial_clock_never_calls_factory(self):
        self.now = True
        self.assertEqual(self.send("initialize"), (503, None, b""))
        self.assertEqual(self.requests, [])

    def test_throwing_clock_never_calls_factory(self):
        self.now = RuntimeError("synthetic private detail")
        self.assertEqual(self.send("initialize"), (503, None, b""))
        self.assertEqual(self.requests, [])

    def test_infinite_initial_clock_never_calls_factory(self):
        self.now = float("inf")
        self.assertEqual(self.send("initialize"), (503, None, b""))
        self.assertEqual(self.requests, [])

    def test_initialization_uses_start_deadline(self):
        self.factory_advance = LIFETIME
        self.assertEqual(self.send("initialize"), (503, None, b""))
        self.assertEqual(self.requests, ["/compile"])

    def test_expiry_during_read_discards_response_and_session(self):
        sid = self.ready()
        self.call_advance = LIFETIME
        self.assertEqual(self.send("tools/call", sid), (404, None, b""))
        self.assertEqual(self.send("tools/call", sid), (404, None, b""))
        self.assertEqual(self.requests, ["/compile", "/read"])


if __name__ == "__main__":
    unittest.main()
