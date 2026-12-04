"""Bounded local HTTPS Streamable HTTP profile for GWEC owned fixtures.

This listener exposes only the existing pinned fixture Server. No general browser
navigation, delegated authority, company identity, or production admission.
"""
import argparse
import hmac
import json
import math
import re
import secrets
import ssl
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from gwec import FixtureWorker, Refused
from mcp_stdio import MAX_LINE, VERSION, Server, decode, read_bundle, valid_id
from playwright.sync_api import Error as BrowserError

MAX_RESPONSE = 1024 * 1024
LIFETIME = 300
ENDPOINT = "/mcp"
TOKEN_RE = re.compile(r"[A-Za-z0-9_-]{43,128}")


class FixtureHTTPS(HTTPServer):
    """One authenticated operator session at a time; no arbitrary endpoints."""

    def __init__(self, port, tls, token, factory, *, clock=time.monotonic):
        if not isinstance(token, str) or not TOKEN_RE.fullmatch(token):
            raise ValueError("a high-entropy operator token is required")
        self.tls, self.token, self.factory, self.clock = tls, token, factory, clock
        self.session = None
        self._last_time = None
        self._clock_fault = False
        super().__init__(("127.0.0.1", port), Handler)

    def get_request(self):
        sock, addr = super().get_request()
        sock.settimeout(4)
        try:
            return self.tls.wrap_socket(sock, server_side=True), addr
        except (OSError, ssl.SSLError):
            sock.close()
            raise

    def handle_error(self, request, client_address):
        # Do not log request content, credentials, or page data.
        pass

    def checked_time(self):
        # HTTPServer handles requests serially. A clock fault invalidates all
        # session state for the lifetime of this receiver, not just one call.
        if self._clock_fault:
            return None
        try:
            now = self.clock()
            if type(now) not in (int, float) or not math.isfinite(now):
                raise ValueError("invalid clock")
            if self._last_time is not None and now < self._last_time:
                raise ValueError("backward clock")
        except Exception:
            self._clock_fault = True
            self.session = None
            return None
        self._last_time = now
        if self.session is not None and now >= self.session[2]:
            self.session = None
        return now

    def current(self):
        self.checked_time()
        return self.session


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "GWEC-fixture/0.1"
    sys_version = ""

    def log_message(self, *_):
        pass

    def _single(self, name):
        values = self.headers.get_all(name, [])
        return values[0] if len(values) == 1 else None

    def _reply(self, status, value=None, *, session=None):
        raw = b"" if value is None else json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode()
        if len(raw) > MAX_RESPONSE:
            status, raw = 500, b""
        self.send_response(status)
        self.send_header("Connection", "close")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if raw:
            self.send_header("Content-Type", "application/json")
        if session is not None and status == 200:
            self.send_header("Mcp-Session-Id", session)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.close_connection = True
        if raw:
            self.wfile.write(raw)

    def _boundary(self):
        # This is deliberately not a cross-origin browser endpoint. Deny even a
        # same-origin Origin header; only an explicitly configured local host client.
        if (self.path != ENDPOINT or self._single("Host") != f"127.0.0.1:{self.server.server_port}"
                or self.headers.get_all("Origin") or self.headers.get_all("Transfer-Encoding")
                or self.headers.get_all("Expect")):
            self._reply(403)
            return False
        auth = self._single("Authorization")
        if (auth is None or not auth.isascii() or not hmac.compare_digest(auth, "Bearer " + self.server.token)):
            self._reply(401)
            return False
        return True

    def _session(self):
        session = self.server.current()
        sid = self._single("Mcp-Session-Id")
        if session is None or sid is None or not sid.isascii() or not hmac.compare_digest(sid, session[0]):
            self._reply(404)
            return None
        if self._single("MCP-Protocol-Version") != VERSION:
            self._reply(400)
            return None
        return session

    def handle_expect_100(self):
        self._reply(417)
        return False

    def do_GET(self):
        if self._boundary():
            self._reply(405)  # no SSE stream in this bounded response profile

    def do_DELETE(self):
        if not self._boundary():
            return
        lengths = self.headers.get_all("Content-Length", [])
        if lengths not in ([], ["0"]):
            self._reply(400)
            return
        if self._session() is not None:
            self.server.session = None
            self._reply(204)

    def do_POST(self):
        if not self._boundary():
            return
        content_type = self._single("Content-Type")
        accept = self._single("Accept")
        length = self._single("Content-Length")
        if (content_type != "application/json" or accept is None
                or {item.strip() for item in accept.split(",")} != {"application/json", "text/event-stream"}):
            self._reply(415)
            return
        if length is None or not re.fullmatch(r"[1-9][0-9]{0,5}", length) or int(length) > MAX_LINE:
            self._reply(413)
            return
        try:
            raw = self.rfile.read(int(length))
            if len(raw) != int(length):
                raise ValueError("incomplete request")
            request = decode(raw.decode("utf-8"))
        except (ValueError, RecursionError, OSError):
            self._reply(400)
            return
        if (not isinstance(request, dict) or request.get("jsonrpc") != "2.0"
                or set(request) - {"jsonrpc", "id", "method", "params"}
                or not isinstance(request.get("method"), str) or len(request["method"]) > 128):
            self._reply(400)
            return
        if request["method"] == "initialize":
            params = request.get("params")
            if (self.server.current() is not None or self.headers.get_all("Mcp-Session-Id")
                    or self.headers.get_all("MCP-Protocol-Version") or "id" not in request
                    or not isinstance(params, dict) or params.get("protocolVersion") != VERSION
                    or set(params) != {"protocolVersion", "capabilities", "clientInfo"}
                    or not valid_id(request.get("id"))
                    or not isinstance(params.get("capabilities"), dict)
                    or not isinstance(params.get("clientInfo"), dict)
                    or not isinstance(params["clientInfo"].get("name"), str)
                    or not isinstance(params["clientInfo"].get("version"), str)):
                self._reply(400)
                return
            start = self.server.checked_time()
            if start is None:
                self._reply(503)
                return
            deadline = start + LIFETIME
            if not math.isfinite(deadline) or deadline <= start:
                self._reply(503)
                return
            try:
                service = self.server.factory()
                response = service.handle(request)
            except (Refused, BrowserError, OSError, ValueError, RecursionError):
                self._reply(503)
                return
            if not isinstance(response, dict) or "error" in response or service.state != "negotiated":
                self._reply(400)
                return
            sid = secrets.token_urlsafe(32)
            now = self.server.checked_time()
            if now is None or now >= deadline:
                self._reply(503)
                return
            self.server.session = (sid, service, deadline)
            self._reply(200, response, session=sid)
            return
        session = self._session()
        if session is None:
            return
        try:
            response = session[1].handle(request)
        except (Refused, BrowserError, OSError, ValueError, RecursionError):
            self._reply(503)
            return
        if self.server.current() is not session:
            self._reply(404)
            return
        self._reply(202 if response is None else 200, response)


def tls_context(cert, key):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(certfile=cert, keyfile=key)
    return context


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--path", action="append", required=True, dest="paths")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--chromium")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--cert", required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--token-file", required=True)
    args = parser.parse_args()
    try:
        if not 1 <= args.port <= 65535:
            raise ValueError("port")
        token_path = Path(args.token_file)
        if token_path.stat().st_mode & 0o077:
            raise ValueError("token file must be owner-only")
        with token_path.open(encoding="ascii") as f:
            token = f.read(130).strip()
        bundle = read_bundle(args.bundle)
        worker = FixtureWorker(args.origin, args.paths, args.chromium)
        with FixtureHTTPS(args.port, tls_context(args.cert, args.key), token, lambda: Server(worker, bundle)) as server:
            server.serve_forever()
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, Refused, BrowserError, RecursionError):
        print("GWEC fixture HTTPS startup refused", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
