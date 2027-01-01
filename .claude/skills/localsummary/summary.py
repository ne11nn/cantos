#!/usr/bin/env python3
"""Make, serve, check and hand over one localhost summary page (skill: localsummary).

  summary.py new <slug> [--theme plain]     page folder in the main checkout's .tmp/localsummary/<slug>
  summary.py shot <slug> <url> <name>       picture of a live page into img/<name>.jpg (--desk, --el "#part")
  summary.py start <slug> [--link]          serve it here. --link also opens a public Cloudflare link
  summary.py check <slug>                   words, pictures, buttons, overflow; writes check-*.png
  summary.py files <slug>                   the file list for a tool that publishes a private page
  summary.py dress <slug> --theme <name>    copy the kit and the theme again after you change them
  summary.py stop <slug> | list"""
import argparse
import functools
import http.client
import json
import os
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SKILL = Path(__file__).resolve().parent
REPO = SKILL.parents[2]
_common = subprocess.run(["git", "-C", str(SKILL), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
MAIN = Path(_common).parent if _common else REPO  # a worktree can vanish under a running server, so pages live here
ROOT = MAIN / ".tmp" / "localsummary"
KINDS = {".html", ".css", ".js", ".json", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".webm", ".woff2", ".mp3", ".wav", ".pdf"}


class Page(SimpleHTTPRequestHandler):
    """Serves page files only: never a folder list, a dotfile or the check pictures."""

    protocol_version = "HTTP/1.1"
    slug = ""
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".woff2": "font/woff2", ".webp": "image/webp"}

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Page", self.slug)
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

    def send_head(self):
        root = Path(self.directory).resolve()
        r = Path(self.translate_path(self.path)).resolve()
        if r == root:
            self.path, r = "/index.html", root / "index.html"
        if (root not in r.parents or not r.is_file() or r.suffix.lower() not in KINDS
                or any(x.startswith(".") for x in r.relative_to(root).parts) or r.name.startswith("check-")):
            self.send_error(404)
            return None
        n = r.stat().st_size
        m = re.match(r"bytes=(\d+)-(\d*)$", self.headers.get("Range", ""))
        if m and int(m[1]) < n and int(m[2] or n) >= int(m[1]):  # an iPhone plays a video only when ranges work
            a, b = int(m[1]), min(int(m[2] or n - 1), n - 1)
            self.send_response(206)
            self.send_header("Content-Type", self.guess_type(str(r)))
            self.send_header("Content-Length", str(b - a + 1))
            self.send_header("Content-Range", f"bytes {a}-{b}/{n}")
            self.end_headers()
            if self.command == "GET":
                with open(r, "rb") as f:
                    f.seek(a)
                    self.wfile.write(f.read(b - a + 1))
            return None
        return super().send_head()


def folder(slug):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", slug):
        sys.exit("slug: small letters, numbers and dashes")
    return ROOT / slug


def state(d):
    try:
        return json.loads((d / ".serve.json").read_text())
    except Exception:
        return {}


def ours(pid, *words):
    """The process is alive and is exactly the one we started: a pid can be used again, and other
    sessions have their own servers and tunnels on this machine."""
    out = subprocess.run(["ps", "-ww", "-p", str(pid), "-o", "args="], capture_output=True, text=True).stdout.split() if pid else []
    return bool(out) and all(w in out for w in words)


def server_up(slug, s):
    return ours(s.get("server"), "_serve", slug, "--port", str(s.get("port")))


def tunnel_up(s):
    return ours(s.get("tunnel"), "tunnel", f"http://127.0.0.1:{s.get('port')}")


def same_page(port, slug):
    """The listener serves THIS page, not another session's."""
    try:
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
        c.request("HEAD", "/")
        return c.getresponse().getheader("X-Page") == slug
    except Exception:
        return False


def detach(cmd, out=subprocess.DEVNULL):
    return subprocess.Popen(cmd, cwd=MAIN, start_new_session=True, stdin=subprocess.DEVNULL, stdout=out, stderr=out).pid


def dress(d, theme):
    """Copy the kit, the theme and the project's own files into the page folder."""
    t = SKILL / "themes" / theme
    if not t.is_dir():
        have = ", ".join(sorted(p.name for p in (SKILL / "themes").iterdir()))
        sys.exit(f"no theme '{theme}'. Have: {have}. Make it first from the project's own style (SKILL.md, step 3).")
    listing = t / "assets.txt"
    rows = [shlex.split(x) for x in (listing.read_text().splitlines() if listing.exists() else []) if x.strip() and not x.startswith("#")]
    if any(len(r) != 2 for r in rows):
        sys.exit(f"{listing}: each line is <repo path> <name in the page>. Put quotes round a path with a space.")
    (d / "img").mkdir(parents=True, exist_ok=True)
    (d / "theme").mkdir(exist_ok=True)
    for a, b in ((SKILL / "kit.css", "kit.css"), (SKILL / "kit.js", "kit.js"), (t / "theme.css", "theme.css")):
        shutil.copyfile(a, d / b)
    for f in t.iterdir():  # a font or drawing kept in the theme itself
        if f.is_file() and f.name not in ("theme.css", "assets.txt"):
            shutil.copyfile(f, d / "theme" / f.name)
    for src, dst in rows:
        f = next((r / src for r in (REPO, MAIN) if (r / src).exists()), None)
        if f:
            (d / dst).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, d / dst)
        else:
            print("not found, so not copied:", src)


def new(slug, theme):
    d = folder(slug)
    if (d / "index.html").exists():
        sys.exit(f"already there: {d}. Edit it, or use another slug.")
    dress(d, theme)
    (d / "index.html").write_text((SKILL / "start.html").read_text().replace("data-page=\"\"", f'data-page="{slug}"'))
    print(d)


def free_port(first):
    port = first
    while True:
        with socket.socket() as k:
            if k.connect_ex(("127.0.0.1", port)):
                return port
        port += 1


def save(d, s):
    (d / ".serve.json").write_text(json.dumps(s))


def start(slug, link):
    d = folder(slug)
    if not (d / "index.html").exists():
        sys.exit("no page yet: summary.py new " + slug)
    s = state(d)
    if not (server_up(slug, s) and same_page(s["port"], slug)):
        port = free_port(s.get("port", 4360))
        if port != s.get("port") and tunnel_up(s):
            os.kill(s["tunnel"], signal.SIGTERM)
        if port != s.get("port"):
            s = {}
        s.update(port=port, server=detach([sys.executable, str(SKILL / "summary.py"), "_serve", slug, "--port", str(port)]))
        save(d, s)  # at once: a start that is cut off must not leave a server nobody can find
        for _ in range(50):
            if same_page(port, slug):
                break
            time.sleep(0.1)
        else:
            stop(slug)
            sys.exit("the page did not come up")
    print("local", f"http://localhost:{s['port']}", "" if sys.platform == "darwin" else "(this machine only: if it is a server, see SKILL.md step 6)")
    if link:
        open_link(d, s)
        if not s.get("link"):
            sys.exit("no working link: Cloudflare gave names it did not publish. Deliver the page another way (SKILL.md, step 6)")
        print("link ", s["link"], "(opened from outside: works. Anyone who has it can open the page)")


def link_works(link):
    """Asks 1.1.1.1 for the name, so this machine's own resolver cannot remember an early miss."""
    cmd = ["curl", "-s", "-o", os.devnull, "-w", "%{http_code}", "--max-time", "8", "--doh-url", "https://1.1.1.1/dns-query", link]
    return subprocess.run(cmd, capture_output=True, text=True).stdout == "200"


def open_link(d, s):
    """Cloudflare sometimes hands out names it never publishes, so a link counts
    only when it opens from outside. Two tries, under 90 seconds."""
    if tunnel_up(s) and s.get("link") and link_works(s["link"]):
        return
    exe = shutil.which("cloudflared") or str(Path.home() / ".local/bin/cloudflared")
    if not os.path.exists(exe):
        sys.exit("cloudflared is not installed")
    log = d / ".tunnel.log"
    s.pop("link", None)
    for _ in range(2):
        if tunnel_up(s):
            os.kill(s["tunnel"], signal.SIGTERM)
        with open(log, "w") as f:
            s["tunnel"] = detach([exe, "tunnel", "--url", f"http://127.0.0.1:{s['port']}", "--protocol", "http2", "--no-autoupdate"], f)
        save(d, s)
        for _ in range(10):
            time.sleep(3)
            m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", log.read_text())
            if m and link_works(m[0]):
                s["link"] = m[0]
                save(d, s)
                return
    if tunnel_up(s):
        os.kill(s["tunnel"], signal.SIGTERM)
    s.pop("tunnel", None)
    save(d, s)


def stop(slug):
    d = folder(slug)
    s = state(d)
    done = [k for k, up in (("tunnel", tunnel_up(s)), ("server", server_up(slug, s))) if up]
    for k in done:
        os.kill(s[k], signal.SIGTERM)
    (d / ".serve.json").unlink(missing_ok=True)
    print("stopped", *done) if done else sys.exit(f"{slug} was not running")


def page_files(slug):
    """The list for a publishing tool: only what the page uses."""
    d = folder(slug)
    text = "".join((d / f).read_text() for f in ("index.html", "theme.css", "kit.css"))
    keep = [p for p in sorted(d.rglob("*")) if p.is_file() and p.suffix.lower() in KINDS and not p.name.startswith((".", "check-"))]
    keep = [p for p in keep if p.name in ("index.html", "kit.css", "kit.js", "theme.css") or str(p.relative_to(d)) in text]
    print(json.dumps([{"as": str(p.relative_to(d)), "path": str(p)} for p in keep]))


def playwright():
    """A copy of its own, so the check does not depend on another project's worktree."""
    home = Path.home() / ".local/share/localsummary/node_modules/playwright"
    places = ("projects/*/node_modules/playwright", "projects/*/site/node_modules/playwright", ".claude/worktrees/*/projects/*/site/node_modules/playwright")
    found = [home] if home.exists() else [p for r in (REPO, MAIN) for g in places for p in r.glob(g)]
    if not found:
        sys.exit("no playwright. Run: npm i --prefix ~/.local/share/localsummary playwright && ~/.local/share/localsummary/node_modules/.bin/playwright install chromium")
    return str(found[0])


def node(*args):
    sys.exit(subprocess.run(["node", str(SKILL / "check.cjs"), playwright(), *args]).returncode)


def check(slug):
    d = folder(slug)
    s = state(d)
    if not (s.get("port") and same_page(s["port"], slug)):
        sys.exit("start the page first")
    node("check", f"http://127.0.0.1:{s['port']}/", str(d))


def show_all():
    for d in sorted(ROOT.glob("*/")) if ROOT.exists() else []:
        s = state(d)
        print(d.name, "up " + s.get("link", f"http://localhost:{s.get('port')}") if server_up(d.name, s) else "stopped")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["new", "dress", "shot", "start", "check", "files", "stop", "list", "_serve"])
    ap.add_argument("slug", nargs="?")
    ap.add_argument("url", nargs="?")
    ap.add_argument("name", nargs="?")
    ap.add_argument("--theme", default="plain")
    ap.add_argument("--port", type=int)
    ap.add_argument("--link", action="store_true", help="also open a public Cloudflare link")
    ap.add_argument("--desk", action="store_true", help="shot: computer size (the default is a phone)")
    ap.add_argument("--el", default="", help="shot: only this part of the page (a CSS selector)")
    o = ap.parse_args()
    if o.cmd == "list":
        show_all()
    elif not o.slug:
        ap.error("needs a slug")
    elif o.cmd == "new":
        new(o.slug, o.theme)
    elif o.cmd == "dress":
        dress(folder(o.slug), o.theme)
    elif o.cmd == "shot":
        if not (o.url and re.fullmatch(r"[a-z0-9-]+", o.name or "")):
            ap.error("shot <slug> <url> <name>")
        node("shot", o.url, str(folder(o.slug) / "img" / (o.name + ".jpg")), "desk" if o.desk else "phone", o.el)
    elif o.cmd == "start":
        start(o.slug, o.link)
    elif o.cmd == "_serve":
        Page.slug = o.slug
        ThreadingHTTPServer(("127.0.0.1", o.port), functools.partial(Page, directory=str(folder(o.slug)))).serve_forever()
    else:
        {"stop": stop, "check": check, "files": page_files}[o.cmd](o.slug)
