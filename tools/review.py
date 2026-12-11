"""Media Studio Review — watch a project live (before any render), scrub frame by frame and leave
timestamped notes that Claude reads and answers. Local only (127.0.0.1).

    py tools/review.py [project-slug] [--port 8411] [--no-open]

Notes live in projects/<slug>/review-notes.json:
  [{"id", "o", "t", "t2", "text", "author": "user"|"claude", "status": "open"|"done", "reply", "created"}]
The player reloads by itself when the project's files change (rebuild by Claude), keeping the time.
"""
import argparse, datetime, http.server, json, os, re, socketserver, threading, urllib.parse, uuid, webbrowser

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECTS = os.path.join(STUDIO, "projects")
UI = os.path.join(STUDIO, "tools", "review")
SLUG = re.compile(r"^[A-Za-z0-9._-]+$")
LOCK = threading.Lock()
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".json": "application/json; charset=utf-8", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp",
         ".svg": "image/svg+xml", ".woff2": "font/woff2", ".wav": "audio/wav", ".mp3": "audio/mpeg", ".mp4": "video/mp4", ".webm": "video/webm"}


def orientations(slug):
    root = os.path.join(PROJECTS, slug)
    out = []
    for o in ("16x9", "9x16"):
        if os.path.exists(os.path.join(root, o, "index.html")):
            out.append(o)
    return out


def list_projects():
    res = []
    for slug in sorted(os.listdir(PROJECTS)):
        if not SLUG.match(slug):
            continue
        os_ = orientations(slug)
        if os_:
            res.append({"slug": slug, "orientations": os_, "mtime": os.path.getmtime(os.path.join(PROJECTS, slug, os_[0], "index.html"))})
    res.sort(key=lambda p: -p["mtime"])
    return res


def meta(slug, o):
    d = os.path.join(PROJECTS, slug, o)
    m = {}
    sj = os.path.join(d, "studio.json")
    if os.path.exists(sj):
        m = json.load(open(sj, encoding="utf-8"))
    html = open(os.path.join(d, "index.html"), encoding="utf-8").read()
    g = lambda k: (re.search(rf'id="root"[^>]*{k}="([\d.]+)"', html) or [None, None])[1]
    m.setdefault("duration", float(g("data-duration") or 0))
    m["width"], m["height"] = int(g("data-width") or 1920), int(g("data-height") or 1080)
    aud = re.search(r'<audio[^>]*src="([^"]+)"', html)
    m["audio"] = aud.group(1) if aud else None
    return m


def version(slug, o):
    d = os.path.join(PROJECTS, slug, o)
    newest = 0.0
    for sub in ("", "assets/vendor", "assets/audio", "assets/ui", "assets/img"):
        p = os.path.join(d, sub)
        if not os.path.isdir(p):
            continue
        for f in os.listdir(p):
            fp = os.path.join(p, f)
            if os.path.isfile(fp):
                newest = max(newest, os.path.getmtime(fp))
    return newest


def notes_path(slug):
    return os.path.join(PROJECTS, slug, "review-notes.json")


def load_notes(slug):
    p = notes_path(slug)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


def save_notes(slug, notes):
    tmp = notes_path(slug) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=2)
    os.replace(tmp, notes_path(slug))


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def file(self, path):
        real = os.path.realpath(path)
        if not (real.startswith(os.path.realpath(PROJECTS)) or real.startswith(os.path.realpath(UI))) or not os.path.isfile(real):
            return self.send(404, {"error": "not found"})
        ext = os.path.splitext(real)[1].lower()
        size = os.path.getsize(real)
        rng = self.headers.get("Range")
        with open(real, "rb") as f:
            if rng and ext in (".wav", ".mp3", ".mp4", ".webm"):
                m = re.match(r"bytes=(\d*)-(\d*)", rng)
                a = int(m.group(1) or 0)
                b = int(m.group(2)) if m.group(2) else size - 1
                f.seek(a)
                data = f.read(b - a + 1)
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
            else:
                data = f.read()
                self.send_response(200)
            self.send_header("Content-Type", TYPES.get(ext, "application/octet-stream"))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

    def args(self):
        q = urllib.parse.urlparse(self.path)
        a = {k: v[0] for k, v in urllib.parse.parse_qs(q.query).items()}
        slug, o = a.get("p", ""), a.get("o", "")
        if slug and not SLUG.match(slug):
            raise ValueError("bad project")
        if o and o not in ("16x9", "9x16"):
            raise ValueError("bad orientation")
        return q.path, slug, o, a

    def do_GET(self):
        try:
            path, slug, o, a = self.args()
        except ValueError as e:
            return self.send(400, {"error": str(e)})
        if path in ("/", "/review", "/review/"):
            return self.file(os.path.join(UI, "index.html"))
        if path.startswith("/review/"):
            return self.file(os.path.join(UI, path[len("/review/"):]))
        if path.startswith("/projects/"):
            return self.file(os.path.join(PROJECTS, urllib.parse.unquote(path[len("/projects/"):])))
        if path == "/api/projects":
            return self.send(200, list_projects())
        if path == "/api/meta":
            return self.send(200, meta(slug, o))
        if path == "/api/version":
            return self.send(200, {"v": version(slug, o)})
        if path == "/api/notes":
            return self.send(200, load_notes(slug))
        self.send(404, {"error": "not found"})

    def do_POST(self):
        try:
            path, slug, o, a = self.args()
        except ValueError as e:
            return self.send(400, {"error": str(e)})
        n = int(self.headers.get("Content-Length") or 0)
        if n > 200_000:
            return self.send(413, {"error": "too large"})
        body = json.loads(self.rfile.read(n) or b"{}")
        with LOCK:
            notes = load_notes(slug)
            if path == "/api/notes":
                text = str(body.get("text", "")).strip()[:4000]
                if not text:
                    return self.send(400, {"error": "empty"})
                note = {"id": uuid.uuid4().hex[:8], "o": o, "t": round(float(body.get("t", 0)), 3),
                        "t2": round(float(body["t2"]), 3) if body.get("t2") is not None else None,
                        "text": text, "author": "user", "status": "open", "reply": "",
                        "created": datetime.datetime.now().isoformat(timespec="seconds")}
                notes.append(note)
                save_notes(slug, notes)
                return self.send(200, note)
            if path == "/api/notes/update":
                for nt in notes:
                    if nt["id"] == body.get("id"):
                        if "status" in body and body["status"] in ("open", "done"):
                            nt["status"] = body["status"]
                        if body.get("delete"):
                            notes.remove(nt)
                        save_notes(slug, notes)
                        return self.send(200, {"ok": True})
                return self.send(404, {"error": "no such note"})
        self.send(404, {"error": "not found"})


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?", default="")
    ap.add_argument("--port", type=int, default=8411)
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    srv = Server(("127.0.0.1", a.port), H)
    url = f"http://127.0.0.1:{a.port}/review/" + (f"#{a.project}" if a.project else "")
    print("Media Studio Review:", url, flush=True)
    if not a.no_open:
        webbrowser.open(url)
    srv.serve_forever()


if __name__ == "__main__":
    main()
