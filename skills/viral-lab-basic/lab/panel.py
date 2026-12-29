"""panel.py — local control panel server for viral-lab (no dependencies beyond the standard library).

  python3 lab.py panel [--port 8765] [--no-open]        serve the panel for the current workspace (projects/, ideas/, brand.json)
  python3 lab.py panel --export panel.html               self-contained snapshot (state embedded) — publish as a Claude artifact;
                                                         in that mode buttons copy a ready prompt instead of running commands
API (JSON):
  GET  /api/state                  brand, settings, styles, idea banks, projects (+ outputs), jobs, insights
  POST /api/brand      {...}       save brand.json          POST /api/settings {...}   save settings.json
  POST /api/idea       {key, id, status}                    move an idea on the board
  POST /api/upload, /api/page, /api/secret                  logo / product photo / numbers file, connected pages, API keys (kept outside the workspace)
  POST /api/run        {action, args}                       run a lab.py command in the background -> job id
       actions: ideas | new | stills | render | package | variants | cut | cover | ai-prompts
  GET  /api/jobs/<id>              status + log tail
  GET  /files/<path>               any file under the workspace (videos, stills, contact sheets)"""
import base64, os, sys, json, shutil, threading, subprocess, time, uuid, mimetypes, webbrowser, glob, re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote, urlparse

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANEL_HTML = os.path.join(LAB, "lab", "panel.html")
JOBS = {}
ALLOWED = {"ideas", "new", "make", "check", "stills", "render", "package", "variants", "cut", "cover", "ai-prompts", "radar", "publish", "client", "hooks-ab", "hooks-win", "voice-prep", "comments", "queue", "pack", "fill", "ad", "from-link", "page", "proof"}

def work(): return os.getcwd()
def load_json(p, default):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return default

def brand():
    b = load_json(os.path.join(LAB, "lab", "brand.json"), {}); b.update(load_json(os.path.join(work(), "brand.json"), {})); return b
def settings():
    s = {"platforms": ["tiktok", "reels", "shorts"], "per_week": 5, "default_style": "motion", "dialect": "levantine", "caption_style": "pop",
         "voice": "none", "max_mb": 90, "fps": 30, "watermark": True, "outro": True}
    s.update(load_json(os.path.join(work(), "settings.json"), {})); return s

def styles():
    try:
        import importlib.util; spec = importlib.util.spec_from_file_location("lab_cli", os.path.join(LAB, "lab.py")); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
        return [dict(key=k, what=v[0], when=v[1]) for k, v in L.STYLES.items()]
    except Exception:
        return []

def projects():
    out = []
    for pj in sorted(glob.glob(os.path.join(work(), "projects", "*", "project.json"))):
        d = os.path.dirname(pj); m = load_json(pj, {}); name = os.path.basename(d)
        vids = [os.path.relpath(v, work()) for v in sorted(glob.glob(os.path.join(d, "out", "*.mp4")) + glob.glob(os.path.join(d, "deliver", "*.mp4"))) if "_master" not in v]
        stills = [os.path.relpath(v, work()) for v in sorted(glob.glob(os.path.join(d, "out", "still_*.png")))][-8:]
        sheets = [os.path.relpath(v, work()) for v in glob.glob(os.path.join(d, "out", "*_contact.png"))]
        reps = [open(r, encoding="utf-8").read().strip() for r in glob.glob(os.path.join(d, "out", "*_report.txt"))]
        status = "delivered" if os.path.isdir(os.path.join(d, "deliver")) else "rendered" if vids else "stills" if stills else "draft"
        out.append(dict(name=name, style=m.get("style"), idea=m.get("idea"), status=status, videos=vids, stills=stills, sheets=sheets, reports=reps,
                        updated=time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(d)))))
    return out

def banks(): return [load_json(p, {}) for p in sorted(glob.glob(os.path.join(work(), "ideas", "*.json")))]

def insights():
    p = os.path.join(work(), "insights.json")
    return load_json(p, [])

def clients():
    out = []
    for p in sorted(glob.glob(os.path.join(work(), "clients", "*", "client.json"))):
        c = load_json(p, {}); d = os.path.dirname(p)
        c["plans"] = sorted(os.path.basename(os.path.dirname(x)) for x in glob.glob(os.path.join(d, "*", "plan.md"))); out.append(c)
    return out

def _mod(n):
    p = os.path.join(LAB, "lab")
    if p not in sys.path: sys.path.insert(0, p)
    import importlib; return importlib.import_module(n)
def packs():
    B = _mod("business"); out = []
    for k, p in B.packs().items(): out.append(dict(key=k, name=p["name"], audience=p["audience"], ideas=[dict(n=n, title=i["title"], hook=i["hook"], kind=i["kind"], blanks=len(B.missing(B.spec(p, i)))) for n, i in enumerate(p["ideas"], 1)]))
    return out
def pqueue(): return load_json(os.path.join(work(), "publish", "queue.json"), [])

def state():
    return dict(mode="live", packs=packs(), pages=_mod("pages").state(), proof=load_json(os.path.join(work(), "proof", "proof.json"), None), clients=clients(), queue=pqueue(), brand=brand(), settings=settings(), styles=styles(), banks=banks(), projects=projects(), insights=insights(),
                jobs=[dict(id=k, **{x: v[x] for x in ("action", "status", "started")}) for k, v in list(JOBS.items())[-12:]], workspace=work())

def run_job(action, args):
    if action not in ALLOWED: raise ValueError("action not allowed")
    if not all(isinstance(a, str) and len(a) < 400 for a in args): raise ValueError("bad args")
    jid = uuid.uuid4().hex[:8]; JOBS[jid] = dict(action=action, args=args, status="running", started=time.strftime("%H:%M:%S"), log="")
    def go():
        p = subprocess.Popen([sys.executable, os.path.join(LAB, "lab.py"), action] + args, cwd=work(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            JOBS[jid]["log"] = (JOBS[jid]["log"] + line)[-20000:]
        p.wait(); JOBS[jid]["status"] = "done" if p.returncode == 0 else f"error {p.returncode}"
    threading.Thread(target=go, daemon=True).start(); return jid

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def _body(self):
        n = int(self.headers.get("Content-Length", 0) or 0); return json.loads(self.rfile.read(n) or b"{}")
    def _local(self):
        """Only this machine's own page may talk to the panel (blocks other websites and DNS rebinding)."""
        ok = lambda h: h.rsplit(":", 1)[0] in ("127.0.0.1", "localhost")
        o = self.headers.get("Origin"); return ok(self.headers.get("Host", "")) and (not o or ok(urlparse(o).netloc))
    def _file(self, base, rel):
        base = os.path.realpath(base); fp = os.path.realpath(os.path.join(base, rel))
        if not fp.startswith(base + os.sep) or not os.path.isfile(fp): return self._send(404, {"error": "not found"})
        ctype = mimetypes.guess_type(fp)[0] or "application/octet-stream"; size = os.path.getsize(fp)
        m = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range") or "")          # video seeking
        with open(fp, "rb") as f:
            if m:
                a = int(m.group(1)); b = min(int(m.group(2) or size - 1), size - 1); f.seek(a); data = f.read(b - a + 1)
                self.send_response(206); self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
            else:
                data = f.read(); self.send_response(200)
        self.send_header("Content-Type", ctype); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(len(data))); self.end_headers()
        try: self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError): pass
    def do_GET(self):
        if not self._local(): return self._send(403, {"error": "local only"})
        u = urlparse(self.path); p = unquote(u.path)
        if p in ("/", "/index.html"):
            return self._send(200, open(PANEL_HTML, "rb").read(), "text/html; charset=utf-8")
        if p == "/api/state": return self._send(200, state())
        if p.startswith("/fonts/"):
            fp = os.path.join(LAB, "engines", "common", "fonts", os.path.basename(p))
            return self._send(200, open(fp, "rb").read(), "font/ttf") if os.path.isfile(fp) else self._send(404, {"error": "no font"})
        if p.startswith("/api/jobs/"):
            j = JOBS.get(p.rsplit("/", 1)[1]); return self._send(200 if j else 404, j or {"error": "no job"})
        for prefix, base in (("/files/", work()), ("/media/", os.path.join(LAB, "lab", "media"))):
            if p.startswith(prefix): return self._file(base, p[len(prefix):])
        self._send(404, {"error": "not found"})
    def do_POST(self):
        if not self._local(): return self._send(403, {"error": "local only"})
        p = urlparse(self.path).path
        try: body = self._body()
        except Exception: return self._send(400, {"error": "bad json"})
        if p == "/api/brand":
            json.dump(body, open(os.path.join(work(), "brand.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return self._send(200, {"ok": True})
        if p == "/api/settings":
            json.dump(body, open(os.path.join(work(), "settings.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return self._send(200, {"ok": True})
        if p == "/api/idea":
            fp = os.path.join(work(), "ideas", re.sub(r"[^a-z0-9-]", "", body.get("key", "")) + ".json"); bank = load_json(fp, None)
            if not bank: return self._send(404, {"error": "no bank"})
            for c in bank["ideas"]:
                if c["id"] == body.get("id"): c["status"] = body.get("status", c["status"]); c.update({k: v for k, v in body.items() if k in ("trend", "note", "project")})
            json.dump(bank, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return self._send(200, {"ok": True})
        if p == "/api/insights":
            json.dump(body, open(os.path.join(work(), "insights.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return self._send(200, {"ok": True})
        if p == "/api/page":                                                         # {op: add|remove, ...}
            G = _mod("pages")
            try: r = G.add(body["platform"], body["handle"], body.get("every", 7)) if body.get("op") == "add" else G.remove(body.get("id", ""))
            except (SystemExit, KeyError) as e: return self._send(400, {"error": str(e)})
            return self._send(200, {"ok": True, "page": r})
        if p == "/api/secret":                                                       # official API key; kept in ~/.viral-lab, never sent back
            try: _mod("pages").set_secret(str(body.get("k")), str(body.get("v", "")))
            except SystemExit as e: return self._send(400, {"error": str(e)})
            return self._send(200, {"ok": True})
        if p == "/api/upload":                                                       # {kind: logo|photo|numbers, name, data: base64, id}
            try: raw = base64.b64decode(body["data"], validate=True)
            except Exception: return self._send(400, {"error": "bad file"})
            if len(raw) > 30_000_000: return self._send(400, {"error": "file is larger than 30 MB"})
            kind = body.get("kind"); ext = os.path.splitext(str(body.get("name", "")))[1].lower()
            if kind == "numbers":
                G = _mod("pages")
                try: G.page(body["id"]); n = G.save(body["id"], G.read_rows(raw.decode("utf-8-sig", "replace"))); G.report(body["id"])
                except SystemExit as e: return self._send(400, {"error": str(e)})
                except Exception: return self._send(400, {"error": "could not read this file as a table"})
                return self._send(200, {"ok": True, "rows": n})
            if ext not in (".png", ".jpg", ".jpeg", ".webp"): return self._send(400, {"error": "png / jpg / webp only"})
            rel = "brand/logo.png" if kind == "logo" else "uploads/" + time.strftime("%Y%m%d-%H%M%S") + ext; fp = os.path.join(work(), rel); os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, "wb").write(raw); return self._send(200, {"ok": True, "path": rel})
        if p == "/api/run":
            try: return self._send(200, {"job": run_job(body.get("action"), body.get("args", []))})
            except ValueError as e: return self._send(400, {"error": str(e)})
        self._send(404, {"error": "not found"})

def export(path):
    """Snapshot page + a media/ folder beside it (style examples and a short clip per rendered project). Publish both together."""
    st = state(); st["mode"] = "snapshot"; st["jobs"] = []; st["workspace"] = ""; B = _mod("business"); st["pack_banks"] = {}; cwd = os.getcwd()
    import tempfile; os.chdir(tempfile.mkdtemp())
    try:
        for p in st["packs"]: st["pack_banks"][p["key"]] = B.use(p["key"])            # the page can add a pack to its board by itself
    finally: os.chdir(cwd)
    st["generated"] = time.strftime("%Y-%m-%d %H:%M")
    if st["brand"].get("logo"): st["brand"]["logo"] = ""                               # the logo is uploaded in the page itself
    out = os.path.join(os.path.dirname(os.path.abspath(path)), "media"); src = os.path.join(LAB, "lab", "media"); os.makedirs(out, exist_ok=True)
    for f in (os.listdir(src) if os.path.isdir(src) else []): shutil.copy(os.path.join(src, f), out)
    for pr in st["projects"]:
        pr["reports"] = ["file |" + r.split("|", 1)[-1] for r in pr["reports"]]                       # no local paths in the shared page
        v = next((x for x in pr["videos"] if "-light" in x), next(iter(pr["videos"]), None))
        if not v: continue
        base = "project-" + re.sub(r"[^A-Za-z0-9_-]", "-", pr["name"]); clip = os.path.join(out, base + ".mp4")
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", "1", "-t", "8", "-i", os.path.join(work(), v), "-vf", "scale=360:-2,fps=24", "-an", "-c:v", "libx264", "-crf", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", clip])
        if r.returncode == 0 and os.path.exists(clip):
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", "1.5", "-i", clip, "-frames:v", "1", "-q:v", "4", clip[:-4] + ".jpg"]); pr["clip"] = f"media/{base}.mp4"; pr["poster"] = f"media/{base}.jpg"
    html = open(PANEL_HTML, encoding="utf-8").read().replace("/*__STATE__*/null", json.dumps(st, ensure_ascii=False).replace("</", "<\\/"))
    open(path, "w", encoding="utf-8").write(html); print("snapshot panel ->", path, "+", out)

def serve(port=8765, open_browser=True):
    def ticker():                                                                    # connected pages refresh by themselves while the panel is open
        while True:
            try:
                G = _mod("pages"); due = [p for p in G.due_list() if G.NEED.get(p["platform"]) and G.secret(G.NEED[p["platform"]])]
                for p in due: JOBS[uuid.uuid4().hex[:8]] = dict(action="page sync " + p["id"], args=[], status="done", started=time.strftime("%H:%M:%S"), log=str(G.sync(p["id"]))); G.report(p["id"])
            except (Exception, SystemExit) as e: JOBS["pages"] = dict(action="page sync", args=[], status="error", started=time.strftime("%H:%M:%S"), log=str(e))
            time.sleep(3600)
    threading.Thread(target=ticker, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", port), H); url = f"http://127.0.0.1:{port}/"
    print(f"viral-lab panel: {url}   (workspace {work()})  — Ctrl+C to stop")
    if open_browser:
        try: webbrowser.open(url)
        except Exception: pass
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
