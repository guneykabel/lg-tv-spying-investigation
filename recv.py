#!/usr/bin/env python3
"""Minimal one-shot PUT receiver: stores the TV's evidence tarball."""
import http.server, os, sys

OUTDIR = os.path.expanduser("~/Projects/lgtv-evidence")

class H(http.server.BaseHTTPRequestHandler):
    def do_PUT(self):
        name = os.path.basename(self.path) or "dump.bin"
        dest = os.path.join(OUTDIR, name)
        n = int(self.headers.get("Content-Length") or 0)
        with open(dest, "wb") as f:
            if n:
                left = n
                while left > 0:
                    chunk = self.rfile.read(min(65536, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            else:  # chunked
                while True:
                    line = self.rfile.readline().strip()
                    if not line:
                        break
                    size = int(line, 16)
                    if size == 0:
                        self.rfile.readline()
                        break
                    f.write(self.rfile.read(size))
                    self.rfile.readline()
        self.send_response(201)
        self.end_headers()
        self.wfile.write(b"ok\n")
        print("received %s (%d bytes)" % (dest, os.path.getsize(dest)), flush=True)
    do_POST = do_PUT
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"recv up\n")
    def log_message(self, *a): pass

http.server.HTTPServer(("0.0.0.0", 8080), H).serve_forever()
