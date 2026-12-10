"""Diagnostic: MCP initialize through the actual HTTPS receiver, 16-path fixture, 45 s client deadline."""
import http.client, json, secrets, ssl, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
worker_dir, chromium = sys.argv[1], sys.argv[2]
sys.path.insert(0, worker_dir)
from gwec import FixtureWorker, MAX_FIXTURE_PATHS
from mcp_stdio import Server, VERSION
from mcp_https import FixtureHTTPS, tls_context
paths = ["/"] + [f"/p{i}" for i in range(1, MAX_FIXTURE_PATHS)]
pages = {"/": "<title>S</title>" + "".join(f'<a href="{p}">L{p}</a>' for p in paths[1:])}
pages.update({p: f"<title>{p}</title>" for p in paths[1:]})
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(pages[self.path].encode())
    def log_message(self, *_): pass
origin = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=origin.serve_forever, daemon=True).start()
worker = FixtureWorker(f"http://127.0.0.1:{origin.server_port}", paths, chromium)
t = time.monotonic(); bundle = worker.compile("/"); operator_ms = round((time.monotonic() - t) * 1000)
with tempfile.TemporaryDirectory() as tmp:
    cert, key = Path(tmp) / "c.pem", Path(tmp) / "k.pem"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=d",
                    "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", str(key), "-out", str(cert)], check=True, capture_output=True)
    token = secrets.token_urlsafe(32)
    server = FixtureHTTPS(0, tls_context(str(cert), str(key)), token, lambda: Server(worker, bundle))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    conn = http.client.HTTPSConnection("127.0.0.1", server.server_port, timeout=45, context=ssl.create_default_context(cafile=str(cert)))
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": VERSION, "capabilities": {}, "clientInfo": {"name": "diag", "version": "0"}}})
    t = time.monotonic()
    try:
        conn.request("POST", "/mcp", body=body, headers={"Authorization": "Bearer " + token, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
        r = conn.getresponse(); r.read(); outcome = f"HTTP {r.status}"
    except TimeoutError as e:
        outcome = "client timeout after 45 s (TimeoutError)"
    init_ms = round((time.monotonic() - t) * 1000)
    print(json.dumps({"operations": len(bundle["candidate"]["operations"]), "operator_compile_ms": operator_ms, "initialize_ms": init_ms, "initialize_outcome": outcome}))
    server.shutdown()
