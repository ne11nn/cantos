#!/usr/bin/env python3
"""localdisplay server with an edit mode. Stdlib only.

Serves page.html at / and ONE file as /text.md. With --edit, the page can save
back into that file (PUT /text.md), so the user edits the real file, not a copy.

  python3 .claude/skills/localdisplay/server.py --file <path> [--edit] [--markdown] [--port 4321] [--page <html>]

--page serves a custom page at / instead of page.html (e.g. a presenter-notes page
that reads and saves the same /text.md contract).

Saves are atomic (temp file + os.replace) and guarded by a content hash: a PUT
whose If-Match does not equal the file's current hash gets 409, so a save never
overwrites a change someone else (the agent, another tab) made since the page loaded.
"""
import argparse, hashlib, json, os, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html")
MAX_BYTES = 2_000_000


def etag(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()


def make_handler(path, edit, markdown, page=PAGE):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body=b"", ctype="text/plain; charset=utf-8", extra=None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if body and self.command != "HEAD":
                self.wfile.write(body)

        def read_file(self):
            try:
                with open(path, "rb") as f:
                    return f.read()
            except FileNotFoundError:
                return b""

        def do_GET(self):
            route = self.path.split("?", 1)[0]
            if route in ("/", "/index.html"):
                with open(page, "rb") as f:
                    return self.send(200, f.read(), "text/html; charset=utf-8")
            if route == "/text.md":
                b = self.read_file()
                return self.send(200, b, extra={"ETag": etag(b)})
            if route == "/_config":
                cfg = {"edit": edit, "markdown": markdown, "name": os.path.basename(path)}
                return self.send(200, json.dumps(cfg).encode(), "application/json")
            self.send(404, b"not found")

        do_HEAD = do_GET

        def do_PUT(self):
            if self.path.split("?", 1)[0] != "/text.md" or not edit:
                return self.send(405, b"read-only")
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BYTES:
                return self.send(413, b"too large")
            body = self.rfile.read(n)
            try:
                body.decode("utf-8")
            except UnicodeDecodeError:
                return self.send(400, b"not utf-8")
            cur = self.read_file()
            if self.headers.get("If-Match") != etag(cur):
                return self.send(409, cur, extra={"ETag": etag(cur)})
            d = os.path.dirname(os.path.abspath(path))
            fd, tmp = tempfile.mkstemp(dir=d, prefix=".ld-", suffix=".tmp")
            with os.fdopen(fd, "wb") as f:
                f.write(body)
            if os.path.exists(path):
                os.chmod(tmp, os.stat(path).st_mode & 0o777)
            os.replace(tmp, path)
            self.send(200, b"saved", extra={"ETag": etag(body)})

    return H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="the file shown as text.md")
    ap.add_argument("--edit", action="store_true", help="allow the page to save into --file")
    ap.add_argument("--markdown", action="store_true", help="render # headings, **bold**, *italic*")
    ap.add_argument("--port", type=int, default=4321)
    ap.add_argument("--page", default=PAGE, help="custom page served at / (default: page.html)")
    a = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(os.path.abspath(a.file), a.edit, a.markdown, os.path.abspath(a.page)))
    srv.serve_forever()


if __name__ == "__main__":
    main()
