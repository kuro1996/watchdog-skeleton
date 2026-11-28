"""API read-only (stdlib http.server).

Endpoints (SPEC §4.4):
- GET /health
- GET /faucets, GET /faucets/<id>
- GET /bounties, GET /bounties/<id>
- GET /scores
- GET / (indeks endpoint)

POST/PUT/DELETE/PATCH -> 405. Path lain -> 404.
Tanpa auth, tanpa tulis. Data dibaca dari data/*.json di root repo.

Usage:
    python3 -m skeleton.api.server [--root DIR] [--port 8000]
"""

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))


def load_dataset(root, filename):
    """Muat data/<filename>; kembalikan dict kosong bila file hilang."""
    path = os.path.join(root, "data", filename)
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {"generated_at": None, "items": []}
    if not isinstance(data, dict):
        return {"generated_at": None, "items": []}
    data.setdefault("items", [])
    return data


def _find_item(items, item_id):
    for item in items:
        if item.get("id") == item_id:
            return item
    return None


def _scores_view(faucets, bounties):
    def summarize(items):
        return [
            {
                "id": item.get("id"),
                "name": item.get("name"),
                "score": item.get("score"),
                "verdict": item.get("verdict"),
                "status": item.get("status"),
            }
            for item in items
        ]

    return {
        "faucets": summarize(faucets.get("items", [])),
        "bounties": summarize(bounties.get("items", [])),
    }


def make_handler(root):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):  # senyapkan log default
            pass

        def _json(self, code, payload):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _not_allowed(self):
            self._json(405, {
                "error": "method not allowed",
                "detail": "API ini read-only: hanya GET.",
            })

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            faucets = load_dataset(root, "faucets.json")
            bounties = load_dataset(root, "bounties.json")
            if path == "/":
                self._json(200, {
                    "service": "watchdog-skeleton",
                    "report_only": True,
                    "endpoints": [
                        "/health", "/faucets", "/faucets/<id>",
                        "/bounties", "/bounties/<id>", "/scores",
                    ],
                })
            elif path == "/health":
                self._json(200, {"status": "ok", "report_only": True})
            elif path == "/faucets":
                self._json(200, faucets)
            elif path.startswith("/faucets/"):
                item = _find_item(faucets.get("items", []), path[len("/faucets/"):])
                if item is None:
                    self._json(404, {"error": "faucet tidak ditemukan"})
                else:
                    self._json(200, item)
            elif path == "/bounties":
                self._json(200, bounties)
            elif path.startswith("/bounties/"):
                item = _find_item(bounties.get("items", []), path[len("/bounties/"):])
                if item is None:
                    self._json(404, {"error": "bounty tidak ditemukan"})
                else:
                    self._json(200, item)
            elif path == "/scores":
                self._json(200, _scores_view(faucets, bounties))
            else:
                self._json(404, {"error": "tidak ditemukan"})

        def do_POST(self):
            self._not_allowed()

        def do_PUT(self):
            self._not_allowed()

        def do_DELETE(self):
            self._not_allowed()

        def do_PATCH(self):
            self._not_allowed()

    return Handler


def main(argv=None):
    parser = argparse.ArgumentParser(description="Watchdog Skeleton API (read-only)")
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))))
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args(argv)
    server = ThreadingHTTPServer(
        (args.host, args.port), make_handler(args.root)
    )
    print("watchdog-skeleton API (read-only) di http://%s:%d"
          % (args.host, args.port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
