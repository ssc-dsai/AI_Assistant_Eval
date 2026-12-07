#!/usr/bin/env python3
"""Serve the test pages and show who requests them: python3 serve_site.py [--host 0.0.0.0] [--port 8910]

  /server-specs.html        specifications in tabs (test b)
  /protected/r4-thermal.html   always answers 403 with a bot-protection page (test a)
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BLOCK = b"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Access denied</title></head><body>
<h1>Access denied</h1><p>This website uses a security service to protect itself from automated requests. Your request was blocked.</p>
<p>Reference: 8f31c07d</p></body></html>"""


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if not self.path.startswith("/protected/"):
            return super().do_GET()
        self.send_response(403)
        self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(BLOCK))); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(BLOCK)

    def log_message(self, fmt, *args):
        print(f"{self.log_date_time_string()}  {self.client_address[0]}  {fmt % args}  {self.headers.get('User-Agent', '-') if hasattr(self, 'headers') else '-'}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--host", default="127.0.0.1", help="use 0.0.0.0 only on a trusted network"); p.add_argument("--port", type=int, default=8910)
    a = p.parse_args()
    print(f"http://{a.host}:{a.port}/server-specs.html", flush=True)
    try:
        ThreadingHTTPServer((a.host, a.port), partial(Handler, directory=str(Path(__file__).parent / "input/site"))).serve_forever()
    except KeyboardInterrupt:
        pass
