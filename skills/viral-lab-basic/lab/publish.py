"""publish.py — publishing queue, best posting times from your own numbers, per-platform packages, and uploaders.

  python3 lab.py best-times [--platform tiktok]          best weekday/hour slots from insights.json (falls back to sane defaults)
  python3 lab.py publish NAME --platforms tiktok,reels,shorts [--at auto|2027-01-05T19:00] [--via connector|api|manual]
        -> builds publish/<NAME>/<platform>.json (video, caption, hashtags, title, cover, slot) and adds them to publish/queue.json
  python3 lab.py queue [--due]                           list the queue (or only what is due now)
  python3 lab.py queue --mark ID posted --url URL        record a posted item (also logged into insights.json for the learning loop)

How posts actually go out
  via connector  The agent uses a connected publishing tool in the session (e.g. a TikTok publishing connector, a YouTube /
                 Instagram connector). It ALWAYS shows the user the exact caption + video + time and waits for a yes before
                 posting (posting is public and hard to undo).
  via api        Direct official APIs with the user's own tokens in env vars (never stored in files):
                   YOUTUBE_ACCESS_TOKEN  -> YouTube Data API v3 resumable upload (Shorts = vertical video ≤ 3 min)
                   TIKTOK_ACCESS_TOKEN   -> TikTok Content Posting API (direct post; app must be approved for direct post)
                   IG_ACCESS_TOKEN + IG_USER_ID + a public VIDEO_URL -> Instagram Graph API Reels container + publish
                 These adapters follow the official docs but cannot be tested without the user's tokens: run one
                 `--dry-run` first, then one real post, before trusting a schedule.
  manual         Package only: the user posts from the phone at the suggested time (files + caption ready to copy)."""
import os, json, time, datetime, glob, re, uuid, mimetypes
from collections import defaultdict

PLATFORMS = {
    "tiktok": dict(name="TikTok", max_caption=2200, max_tags=5, max_len=600, title=False),
    "reels":  dict(name="Instagram Reels", max_caption=2200, max_tags=5, max_len=180, title=False),
    "shorts": dict(name="YouTube Shorts", max_caption=5000, max_tags=3, max_len=180, title=True, title_max=100),
    "facebook": dict(name="Facebook Reels", max_caption=2200, max_tags=3, max_len=90, title=False),
    "x": dict(name="X", max_caption=280, max_tags=2, max_len=140, title=False),
}
# evening defaults for an Arab audience (local time of the audience); replaced by data once insights exist
DEFAULT_SLOTS = {"tiktok": [(4, 20), (6, 21), (0, 19)], "reels": [(4, 19), (5, 20), (1, 20)], "shorts": [(5, 18), (4, 20), (6, 19)],
                 "facebook": [(4, 20)], "x": [(0, 13)]}          # (weekday 0=Mon .. 6=Sun, hour)
WD = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]

def W(*p): return os.path.join(os.getcwd(), *p)
def jload(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def jsave(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ------------------------------------------------------------------ best times from the account's own numbers
def best_times(platform=None, top=3):
    """Rank (weekday, hour) slots by median views per post among logged posts with a 'posted_at' time.
    Needs ≥ 6 logged posts for a platform; otherwise returns the defaults (and says so)."""
    rows = jload(W("insights.json"), []); out = {}
    try:
        import pages; rows = rows + pages.all_posts()                               # numbers of connected pages count too
    except Exception: pass
    for pf in ([platform] if platform else PLATFORMS):
        pts = defaultdict(list)
        for r in rows:
            if (r.get("platform") or "").lower() != pf or not r.get("posted_at"): continue
            try: dt = datetime.datetime.fromisoformat(r["posted_at"].replace("Z", "+00:00")); dt = dt.astimezone() if dt.tzinfo else dt
            except Exception: continue
            try: v = float(str(r.get("views", 0)).replace(",", ""))
            except Exception: continue
            pts[(dt.weekday(), dt.hour)].append(v)
        n = sum(len(v) for v in pts.values())
        if n >= 6:
            med = {k: sorted(v)[len(v) // 2] for k, v in pts.items()}
            out[pf] = dict(source=f"data ({n} posts)", slots=sorted(med, key=lambda k: -med[k])[:top], scores={f"{k[0]}-{k[1]}": med[k] for k in med})
        else:
            out[pf] = dict(source=f"default ({n} posts logged; need 6+)", slots=DEFAULT_SLOTS.get(pf, [(4, 20)])[:top])
    return out

def next_slot(platform, after=None, taken=()):
    after = after or datetime.datetime.now() + datetime.timedelta(minutes=30)
    slots = best_times(platform)[platform]["slots"]
    for d in range(0, 21):
        day = (after + datetime.timedelta(days=d)).date()
        for wd, hr in sorted(slots, key=lambda s: s[1]):
            if day.weekday() != wd: continue
            dt = datetime.datetime.combine(day, datetime.time(hr, 0))
            if dt > after and dt.isoformat(timespec="minutes") not in taken: return dt
    return after.replace(minute=0, second=0, microsecond=0) + datetime.timedelta(hours=1)

# ------------------------------------------------------------------ post packages
def _post_md(proj):
    p = os.path.join(proj, "post.md"); return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

def _first(s, pat):
    m = re.search(pat, s, re.M); return m.group(1).strip() if m else ""

def package(name, platforms, at="auto", via="manual"):
    proj = W("projects", name); assert os.path.isdir(proj), f"no project {name}"
    meta = jload(os.path.join(proj, "project.json"), {})
    vids = [v for v in sorted(glob.glob(os.path.join(proj, "deliver", "*.mp4")) + glob.glob(os.path.join(proj, "out", "*.mp4")))
            if "_master" not in v and "-light" not in v and "_cut" not in v and not re.search(r"_\d+x\d+\.mp4$", v)]
    assert vids, "render the video first (lab.py render NAME)"
    video = vids[0]; md = _post_md(proj)
    hook = _first(md, r"^(?:hook|الهوك|first line)[:：]\s*(.+)$") or _first(md, r"^#\s*(.+)$") or name.replace("-", " ")
    body = _first(md, r"^(?:caption|الكابشن)[:：]\s*(.+)$")
    question = _first(md, r"^(?:question|سؤال)[:：]\s*(.+)$") or "شو رأيك؟ اكتب بالتعليقات"
    tags = re.findall(r"#[\w\u0600-\u06FF_]+", md) or ["#هل_تعلم", "#معلومات", "#ثقافة"]
    title = _first(md, r"^(?:title|العنوان)[:：]\s*(.+)$") or hook
    q = jload(W("publish", "queue.json"), []); taken = {x["at"] for x in q}; made = []
    for pf in platforms:
        spec = PLATFORMS[pf]; when = next_slot(pf, taken=taken) if at == "auto" else datetime.datetime.fromisoformat(at)
        taken.add(when.isoformat(timespec="minutes"))
        cap = "\n\n".join(x for x in (hook, body, question, " ".join(tags[:spec["max_tags"]])) if x)[: spec["max_caption"]]
        item = dict(id=uuid.uuid4().hex[:8], project=name, platform=pf, platform_name=spec["name"], video=os.path.relpath(video, W()),
                    caption=cap, title=title[: spec.get("title_max", 100)] if spec["title"] else "", hashtags=tags[:spec["max_tags"]],
                    cover=os.path.relpath(os.path.join(proj, "deliver", "cover.jpg"), W()) if os.path.exists(os.path.join(proj, "deliver", "cover.jpg")) else "",
                    at=when.isoformat(timespec="minutes"), via=via, status="queued", style=meta.get("style"), hook=hook)
        jsave(W("publish", name, f"{pf}.json"), item); q.append(item); made.append(item)
    jsave(W("publish", "queue.json"), q); return made

def queue(due=False):
    q = jload(W("publish", "queue.json"), []); now = datetime.datetime.now().isoformat(timespec="minutes")
    return [x for x in q if not due or (x["status"] == "queued" and x["at"] <= now)]

def mark(item_id, status, url=""):
    q = jload(W("publish", "queue.json"), [])
    for x in q:
        if x["id"] == item_id:
            x["status"] = status; x["url"] = url; x["posted_at"] = datetime.datetime.now().isoformat(timespec="minutes")
            if status == "posted":                                   # feed the learning loop
                ins = jload(W("insights.json"), [])
                ins.append(dict(title=x["project"], platform=x["platform"], style=x.get("style"), hook=x.get("hook"), posted_at=x["posted_at"], url=url, views="", completion="", likes="", shares="", note=""))
                jsave(W("insights.json"), ins)
    jsave(W("publish", "queue.json"), q)

# ------------------------------------------------------------------ direct API uploaders (user's own tokens, env vars only)
def _req():
    import urllib.request; return urllib.request

def upload_youtube(item, dry_run=False):
    tok = os.environ.get("YOUTUBE_ACCESS_TOKEN"); assert tok, "set YOUTUBE_ACCESS_TOKEN (OAuth token with youtube.upload scope)"
    path = W(item["video"]); size = os.path.getsize(path)
    meta = {"snippet": {"title": (item["title"] or item["hook"])[:100], "description": item["caption"], "tags": [t.lstrip("#") for t in item["hashtags"]], "categoryId": "27"},
            "status": {"privacyStatus": os.environ.get("YOUTUBE_PRIVACY", "private"), "selfDeclaredMadeForKids": False}}
    if dry_run: return {"dry_run": True, "bytes": size, "meta": meta}
    U = _req(); r = U.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", data=json.dumps(meta).encode(), method="POST",
                              headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    loc = U.urlopen(r).headers["Location"]
    r2 = U.Request(loc, data=open(path, "rb").read(), method="PUT", headers={"Content-Type": "video/mp4", "Content-Length": str(size)})
    res = json.loads(U.urlopen(r2).read()); return {"id": res.get("id"), "url": f"https://youtube.com/shorts/{res.get('id')}"}

def upload_tiktok(item, dry_run=False):
    tok = os.environ.get("TIKTOK_ACCESS_TOKEN"); assert tok, "set TIKTOK_ACCESS_TOKEN (Content Posting API, video.publish scope)"
    path = W(item["video"]); size = os.path.getsize(path)
    body = {"post_info": {"title": item["caption"][:2200], "privacy_level": os.environ.get("TIKTOK_PRIVACY", "SELF_ONLY"), "disable_comment": False},
            "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}}
    if dry_run: return {"dry_run": True, "bytes": size, "body": body}
    U = _req(); r = U.Request("https://open.tiktokapis.com/v2/post/publish/video/init/", data=json.dumps(body).encode(), method="POST",
                              headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"})
    d = json.loads(U.urlopen(r).read())["data"]
    r2 = U.Request(d["upload_url"], data=open(path, "rb").read(), method="PUT", headers={"Content-Type": "video/mp4", "Content-Range": f"bytes 0-{size - 1}/{size}", "Content-Length": str(size)})
    U.urlopen(r2); return {"publish_id": d.get("publish_id")}

def upload_instagram(item, dry_run=False):
    tok, uid, url = os.environ.get("IG_ACCESS_TOKEN"), os.environ.get("IG_USER_ID"), os.environ.get("VIDEO_URL")
    assert tok and uid and url, "set IG_ACCESS_TOKEN, IG_USER_ID and VIDEO_URL (a public https link to the mp4)"
    if dry_run: return {"dry_run": True, "video_url": url}
    from urllib.parse import urlencode; U = _req(); base = f"https://graph.facebook.com/v21.0/{uid}"
    c = json.loads(U.urlopen(U.Request(base + "/media", data=urlencode({"media_type": "REELS", "video_url": url, "caption": item["caption"], "access_token": tok}).encode())).read())["id"]
    for _ in range(60):                                                # wait until the container is processed
        st = json.loads(U.urlopen(f"https://graph.facebook.com/v21.0/{c}?fields=status_code&access_token={tok}").read()).get("status_code")
        if st == "FINISHED": break
        if st == "ERROR": raise RuntimeError("instagram processing failed")
        time.sleep(5)
    res = json.loads(U.urlopen(U.Request(base + "/media_publish", data=urlencode({"creation_id": c, "access_token": tok}).encode())).read())
    return {"id": res.get("id")}

UPLOADERS = {"shorts": upload_youtube, "tiktok": upload_tiktok, "reels": upload_instagram}

def post_due(dry_run=False):
    """Post every due item whose `via` is api (used by a scheduled task or cron on the user's machine)."""
    done = []
    for x in queue(due=True):
        if x["via"] != "api" or x["platform"] not in UPLOADERS: continue
        try:
            res = UPLOADERS[x["platform"]](x, dry_run=dry_run); done.append((x["id"], x["platform"], res))
            if not dry_run: mark(x["id"], "posted", res.get("url", ""))
        except Exception as e:
            done.append((x["id"], x["platform"], {"error": str(e)}))
    return done
