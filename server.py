#!/usr/bin/env python3
"""Serve a touch button deck to an old tablet on your network and run the command behind each button.

Standard library only (Python 3.8+). Works on Windows, macOS and Linux.

    python server.py            # uses deck.json next to this file, port 8765
    python server.py --port 9000 --config my-deck.json

Open the printed URL (it contains a random token) in the tablet's browser and add it to the home screen.
Only the commands listed in the config can run; requests without the token are refused.
"""
import argparse
import json
import os
import secrets
import socket
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))  # TEST-NET address: no packet is sent, this only picks the outgoing interface
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def make_handler(cfg, token, page):
    buttons = {b["id"]: b for b in cfg["buttons"]}
    public = {
        "title": cfg.get("title", "Deck"),
        "columns": cfg.get("columns", 5),
        "buttons": [{k: b.get(k, "") for k in ("id", "label", "sub")} for b in cfg["buttons"]],
    }

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _authorised(self, q):
            return secrets.compare_digest(q.get("t", [""])[0], token)

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path == "/":
                return self._send(200, page, "text/html; charset=utf-8")
            if not self._authorised(q):
                return self._send(403, '{"error":"bad token"}')
            if u.path == "/deck":
                return self._send(200, json.dumps(public))
            return self._send(404, '{"error":"not found"}')

        def do_POST(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path != "/press" or not self._authorised(q):
                return self._send(403, '{"error":"bad token"}')
            b = buttons.get(q.get("id", [""])[0])
            if not b:
                return self._send(404, '{"error":"unknown button"}')
            try:
                subprocess.Popen(b["cmd"], cwd=HERE)  # list form, no shell: only the configured command runs
                print("pressed", b["id"])
                return self._send(200, '{"ok":true}')
            except OSError as e:
                print("failed", b["id"], e, file=sys.stderr)
                return self._send(500, json.dumps({"error": str(e)}))

        def log_message(self, fmt, *args):
            pass

    return Handler


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default=os.path.join(HERE, "deck.json"))
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--token", default=None, help="fixed token (default: a new random one each start)")
    a = ap.parse_args()

    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
        page = f.read()
    token = a.token or secrets.token_urlsafe(9)

    srv = ThreadingHTTPServer(("0.0.0.0", a.port), make_handler(cfg, token, page))
    print("Deck ready. Open this on the tablet (same Wi-Fi):")
    print("  http://%s:%d/?t=%s" % (lan_ip(), a.port, token))
    print("Ctrl+C to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
