import http.client
import json
import os
import secrets
import shutil
import ssl
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from gwec import FixtureWorker
from mcp_stdio import VERSION, Server
from mcp_https import FixtureHTTPS, LIFETIME, tls_context


def rpc(method, ident=None, **params):
    value = {"jsonrpc": "2.0", "method": method, "params": params}
    if ident is not None:
        value["id"] = ident
    return value


class HTTPSFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.cert, cls.key = Path(tmp.name) / "cert.pem", Path(tmp.name) / "key.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", "/CN=GWEC fixture", "-addext", "subjectAltName=IP:127.0.0.1",
                        "-keyout", str(cls.key), "-out", str(cls.cert)], check=True, capture_output=True)
        cls.tls = tls_context(str(cls.cert), str(cls.key))
        cls.client_tls = ssl.create_default_context(cafile=str(cls.cert))

    def setUp(self):
        self.requests = []
        self.pages = {"/": '<title>Lab</title><a href="/panel">Panel</a><script>fetch("/write",{method:"POST"})</script><img src="/write">',
                      "/panel": '<title>Panel</title><p>Vitamin D £29</p>'}
        owner = self

        class Fixture(BaseHTTPRequestHandler):
            def parse_request(self):
                parsed = super().parse_request()
                if parsed:
                    owner.requests.append((self.command, self.path))
                return parsed

            def do_GET(self):
                if self.path not in owner.pages:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(owner.pages[self.path].encode())

            def do_POST(self):
                self.send_error(403)

            def log_message(self, *_):
                pass

        fixture = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        threading.Thread(target=fixture.serve_forever, daemon=True).start()
        self.addCleanup(fixture.server_close)
        self.addCleanup(fixture.shutdown)
        origin = f"http://127.0.0.1:{fixture.server_port}"
        self.worker = FixtureWorker(origin, ["/", "/panel"], os.environ.get("CHROMIUM_PATH") or shutil.which("chromium"))
        self.bundle = self.worker.compile("/")
        self.name = self.bundle["candidate"]["operations"][0]["name"]
        self.token = secrets.token_urlsafe(32)
        self.now = 10.0
        self.server = FixtureHTTPS(0, self.tls, self.token, lambda: Server(self.worker, self.bundle), clock=lambda: self.now)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def send(self, value=None, *, method="POST", sid=None, override=None, path="/mcp", tls=None):
        headers = {"Authorization": "Bearer " + self.token, "Accept": "application/json, text/event-stream",
                   "Content-Type": "application/json"}
        if sid is not None:
            headers.update({"Mcp-Session-Id": sid, "MCP-Protocol-Version": VERSION})
        headers.update(override or {})
        data = None if value is None else (value if isinstance(value, bytes) else json.dumps(value).encode())
        conn = http.client.HTTPSConnection("127.0.0.1", self.server.server_port,
                                           context=tls or self.client_tls, timeout=60)
        try:
            conn.request(method, path, body=data, headers=headers)
            response = conn.getresponse()
            raw = response.read()
            return response.status, response.getheader("Mcp-Session-Id"), json.loads(raw) if raw else None
        finally:
            conn.close()

    def start(self):
        status, sid, response = self.send(rpc("initialize", 1, protocolVersion=VERSION, capabilities={}, clientInfo={"name": "independent-client", "version": "1"}))
        self.assertEqual(status, 200)
        self.assertEqual(response["result"]["protocolVersion"], VERSION)
        self.assertTrue(sid)
        self.assertEqual(self.send(rpc("notifications/initialized"), sid=sid), (202, None, None))
        return sid

    def test_real_tls_lifecycle_and_deterministic_read(self):
        sid = self.start()
        code, _, listed = self.send(rpc("tools/list", 2), sid=sid)
        self.assertEqual(code, 200)
        self.assertEqual([x["name"] for x in listed["result"]["tools"]], [self.name])
        code, _, response = self.send(rpc("tools/call", 3, name=self.name, arguments={}), sid=sid)
        self.assertEqual(code, 200)
        self.assertEqual(response["id"], 3)
        self.assertFalse(response["result"]["isError"])
        self.assertEqual(response["result"]["structuredContent"]["title"], "Panel")
        self.assertIn("Vitamin D £29", response["result"]["structuredContent"]["text"])
        self.assertEqual(self.requests, [("GET", x) for x in ["/", "/panel", "/", "/panel", "/", "/panel", "/panel"]])
        self.assertEqual(self.send(method="GET", sid=sid)[0], 405)
        self.assertEqual(self.send(method="DELETE", sid=sid)[0], 204)
        self.assertEqual(self.send(rpc("tools/call", 4, name=self.name), sid=sid)[0], 404)

    def test_boundary_and_expiry_do_not_touch_fixture(self):
        before = list(self.requests)
        call = rpc("tools/call", 5, name=self.name, arguments={})
        cases = [(401, {"Authorization": "Bearer invalid"}, "/mcp"),
                 (403, {"Origin": "https://evil.example"}, "/mcp"),
                 (403, {"Host": "evil.example"}, "/mcp"),
                 (403, {}, "/mcp?x=1"),
                 (415, {"Accept": "application/json"}, "/mcp"),
                 (415, {"Content-Type": "text/plain"}, "/mcp")]
        for expected, headers, path in cases:
            self.assertEqual(self.send(call, override=headers, path=path)[0], expected)
        self.assertEqual(self.send(call)[0], 404)
        self.assertEqual(self.send(rpc("initialize", 8, protocolVersion="2025-03-26", capabilities={}, clientInfo={"name": "client", "version": "1"}))[0], 400)
        self.assertEqual(self.send(b'{"jsonrpc":"2.0","method":"ping","method":"tools/call"}')[0], 400)
        self.assertEqual(self.send(b"", override={"Content-Length": "65537"})[0], 413)
        with self.assertRaises(ssl.SSLCertVerificationError):
            self.send(call, tls=ssl.create_default_context())
        self.assertEqual(self.requests, before)
        sid = self.start()
        before = list(self.requests)
        self.assertEqual(self.send(call, sid="wrong")[0], 404)
        self.assertEqual(self.send(call, sid=sid, override={"MCP-Protocol-Version": "2025-03-26"})[0], 400)
        self.assertEqual(self.send(rpc("tools/call", 6, name="mutate", arguments={}), sid=sid)[2]["error"]["code"], -32602)
        self.assertEqual(self.send(rpc("tools/call", name=self.name), sid=sid)[0], 202)
        self.now += LIFETIME
        self.assertEqual(self.send(call, sid=sid)[0], 404)
        self.assertEqual(self.requests, before)

    def test_drift_never_returns_structured_success(self):
        sid = self.start()
        self.pages["/panel"] = '<title>Panel</title><p>Vitamin D £39</p>'
        code, _, response = self.send(rpc("tools/call", 7, name=self.name), sid=sid)
        self.assertEqual(code, 200)
        self.assertTrue(response["result"]["isError"])
        self.assertNotIn("structuredContent", response["result"])
        self.assertTrue(all(method == "GET" and path in self.pages for method, path in self.requests))


if __name__ == "__main__":
    unittest.main()
