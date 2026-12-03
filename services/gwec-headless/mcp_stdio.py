"""Bounded MCP 2025-06-18 stdio adapter for an operator-pinned fixture candidate."""
import argparse
import json
import sys

from gwec import FixtureWorker, Refused, exports, validate_bundle
from playwright.sync_api import Error as BrowserError

VERSION = "2025-06-18"
MAX_LINE = 64 * 1024
MAX_BUNDLE = 1024 * 1024
MAX_SESSION_REQUESTS = 1024


def valid_id(value):
    return ((type(value) is int and -(2 ** 63) <= value < 2 ** 63)
            or (isinstance(value, str) and 1 <= len(value) <= 256))


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def reject_constant(_):
    raise ValueError("non-JSON constant")


def decode(data):
    return json.loads(data, object_pairs_hook=unique_object, parse_constant=reject_constant)


def read_bundle(path):
    with open(path, "rb") as f:
        raw = f.read(MAX_BUNDLE + 1)
    if len(raw) > MAX_BUNDLE:
        raise Refused("bundle too large")
    bundle = decode(raw.decode("utf-8"))
    if isinstance(bundle, dict) and "private_descriptor" in bundle:
        bundle = bundle["private_descriptor"]
    return bundle


def error(request_id, code, message):
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


class Server:
    def __init__(self, worker, bundle):
        # The artifact is selected by the operator, not supplied by the client.
        # Never list tools from a caller's unverified catalogue.
        validate_bundle(bundle, origin=worker.origin, paths=worker.paths)
        if worker.compile(bundle["candidate"]["start"]) != bundle:
            raise Refused("stale or invalid candidate")
        # Retain our own artifact. Mutation of an operator's Python object after
        # startup must not silently replace the advertised candidate.
        self.worker, self.bundle = worker, decode(json.dumps(bundle, allow_nan=False))
        self.tools = {}
        for item in exports(self.bundle)["mcp_tools"]:
            self.tools[item["name"]] = item
        self.state = "new"
        self.seen_request_ids = set()

    def handle(self, req):
        if (not isinstance(req, dict) or req.get("jsonrpc") != "2.0"
                or set(req) - {"jsonrpc", "id", "method", "params"}
                or not isinstance(req.get("method"), str) or len(req["method"]) > 128):
            return error(None, -32600, "Invalid request")
        notification = "id" not in req
        rid = req.get("id")
        if not notification and not valid_id(rid):
            return error(None, -32600, "Invalid request ID")
        method = req["method"]
        params = req.get("params", {})
        if not isinstance(params, dict):
            return None if notification else error(rid, -32602, "Invalid params")
        if "_meta" in params and not isinstance(params["_meta"], dict):
            return None if notification else error(rid, -32602, "Invalid metadata")
        params = {k: v for k, v in params.items() if k != "_meta"}
        if notification:
            if method == "notifications/initialized" and self.state == "negotiated" and not params:
                self.state = "ready"
            # Never execute a tool from a notification; no notification response.
            return None

        # Never replay a tool after a reused ID, even if the client lost a reply.
        # This is a bounded session correlation guard, not an authority ledger.
        request_key = (type(rid), rid)
        if request_key in self.seen_request_ids:
            return error(rid, -32600, "Request ID already used in this session")
        if len(self.seen_request_ids) >= MAX_SESSION_REQUESTS:
            self.state = "quarantined"
            return error(rid, -32000, "Session request bound reached")
        self.seen_request_ids.add(request_key)

        def result(value):
            return {"jsonrpc": "2.0", "id": rid, "result": value}

        if method == "ping" and not params:
            return result({})
        if method == "initialize":
            info = params.get("clientInfo")
            if (self.state != "new" or set(params) != {"protocolVersion", "capabilities", "clientInfo"}
                    or params.get("protocolVersion") != VERSION
                    or not isinstance(params.get("capabilities"), dict) or not isinstance(info, dict)
                    or not isinstance(info.get("name"), str) or not isinstance(info.get("version"), str)):
                return error(rid, -32602, "Invalid initialization")
            self.state = "negotiated"
            return result({"protocolVersion": VERSION, "capabilities": {"tools": {"listChanged": False}},
                           "serverInfo": {"name": "gwec-fixture-reader", "version": "0.1.0"}})
        if self.state != "ready":
            return error(rid, -32000, "Session not initialized")
        if method == "tools/list":
            if params:
                return error(rid, -32602, "No cursor or filters supported")
            return result({"tools": list(self.tools.values())})
        if method == "tools/call":
            name = params.get("name")
            if (set(params) - {"name", "arguments"} or not isinstance(name, str) or name not in self.tools
                    or params.get("arguments", {}) != {}):
                return error(rid, -32602, "Unknown tool or unsupported arguments")
            try:
                observation = self.worker.replay(self.bundle, name)["observation"]
                if set(observation) != {"path", "title", "text", "sha256"} or any(not isinstance(v, str) for v in observation.values()):
                    raise Refused("invalid output")
                return result({"content": [{"type": "text", "text": json.dumps(observation, ensure_ascii=True)}],
                               "structuredContent": observation, "isError": False})
            except (Refused, BrowserError, OSError, ValueError):
                self.state = "quarantined"
                return result({"content": [{"type": "text", "text": "Fixture read refused: unavailable, stale or invalid."}],
                               "isError": True})
        return error(rid, -32601, "Method not found")


def run(server, input_stream, output_stream):
    while True:
        raw = input_stream.readline(MAX_LINE + 1)
        if not raw:
            return 0
        if len(raw) > MAX_LINE or not raw.endswith(b"\n"):
            return 2  # fail closed rather than parsing a partial/oversized line
        try:
            response = server.handle(decode(raw.decode("utf-8")))
        except (ValueError, UnicodeError, RecursionError):
            response = error(None, -32700, "Parse error")
        if response is not None:
            output_stream.write(json.dumps(response, ensure_ascii=True).encode("utf-8") + b"\n")
            output_stream.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--path", action="append", required=True, dest="paths")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--chromium")
    args = parser.parse_args()
    try:
        worker = FixtureWorker(args.origin, args.paths, args.chromium)
        server = Server(worker, read_bundle(args.bundle))
        return run(server, sys.stdin.buffer, sys.stdout.buffer)
    except (Refused, ValueError, OSError, BrowserError, RecursionError):
        print("GWEC fixture MCP startup refused", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
