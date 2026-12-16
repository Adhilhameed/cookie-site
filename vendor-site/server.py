"""Vendor test site: static pages plus a request receiver.

  POST /dsr            receives a privacy request (JSON), saves it, replies 200
  GET  /dsr/requests   lists what was received
  GET  /health         returns ok

Set VENDOR_TOKEN to require "Authorization: Bearer <token>" on POST /dsr.
The exact payload TruePrivacy sends is saved as-is, so you can inspect it.
"""
import json, os, time, uuid, html
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ROOT, "requests.jsonl")
TOKEN = os.environ.get("VENDOR_TOKEN", "")
PORT = int(os.environ.get("PORT", "8081"))


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_POST(self):
        if self.path.split("?")[0].rstrip("/") != "/dsr":
            return self._json(404, {"error": "not found"})
        if TOKEN and self.headers.get("Authorization") != f"Bearer {TOKEN}":
            return self._json(401, {"error": "invalid token"})
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0)).decode("utf-8", "replace")
        try:
            payload = json.loads(raw) if raw else {}
        except ValueError:
            payload = {"raw": raw}
        rid = str(uuid.uuid4())
        entry = {"id": rid, "received_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                 "headers": {k: v for k, v in self.headers.items() if k.lower() != "authorization"},
                 "payload": payload}
        with open(LOG, "a") as f:
            f.write(json.dumps(entry) + "\n")
        print("Received request", rid, flush=True)
        self._json(200, {"status": "received", "id": rid})

    def do_GET(self):
        path = self.path.split("?")[0].rstrip("/")
        if path == "/health":
            return self._json(200, {"status": "ok"})
        if path == "/dsr/requests":
            rows = []
            if os.path.exists(LOG):
                rows = [json.loads(l) for l in open(LOG) if l.strip()]
            items = "".join(
                f"<div class='item'><b>{html.escape(r['received_at'])}</b> <code>{r['id']}</code>"
                f"<pre>{html.escape(json.dumps(r['payload'], indent=2))}</pre></div>" for r in reversed(rows)
            ) or "<p>No requests received yet.</p>"
            page = ("<!doctype html><meta charset=utf-8><link rel=stylesheet href=/style.css>"
                    "<main><h1>Received requests</h1>" + items + "</main>").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            return self.wfile.write(page)
        return super().do_GET()


if __name__ == "__main__":
    print(f"Vendor site on http://localhost:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
