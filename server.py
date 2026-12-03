#!/usr/bin/env python3
"""Local server for the Long Tail Due-Diligence Agent.

Stdlib only. Serves the static web app AND a small JSON API:

    GET /api/report?mint=<address>

which runs the exact same gather+score pipeline as agent.py server-side
and returns the report as JSON. The web app tries this endpoint first and
falls back to calling CoinGecko / GeckoTerminal / Solana RPC directly
from the browser (they are CORS-enabled) when it is hosted statically.

For a public deployment, port /api/report to any serverless function —
agent.py is dependency-free, so the handler is a thin wrapper around
gather() + score(). Results are cached per mint for 60 seconds to stay
polite with the public APIs' rate limits.

Usage:  python3 server.py [port]     (default 8000)
Then:   http://localhost:8000
"""
import json
import sys
import time
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import agent as dd

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
_cache = {}


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/report":
            qs = urllib.parse.parse_qs(parsed.query)
            mint = (qs.get("mint") or [""])[0].strip()
            mint = dd.PRESETS.get(mint.upper(), mint)
            if not mint:
                return self._json(400, {"error": "missing ?mint="})
            now = time.time()
            hit = _cache.get(mint)
            if hit and now - hit[0] < 60:
                return self._json(200, hit[1])
            try:
                data = dd.gather(mint)
                report = {"data": data, "score": dd.score(data)}
                _cache[mint] = (now, report)
                return self._json(200, report)
            except Exception as e:  # never leak a stack trace to the browser
                return self._json(502, {"error": f"upstream failure: {e}"})
        return super().do_GET()

    def _json(self, code, obj):
        body = json.dumps(obj, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"Long Tail Due-Diligence Agent at http://localhost:{PORT}")
    ThreadingHTTPServer(("", PORT), Handler).serve_forever()
