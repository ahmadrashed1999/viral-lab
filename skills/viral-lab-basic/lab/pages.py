"""pages.py — connect your own pages and analyse them on a schedule.

  python3 lab.py page add tiktok @me [--every 7]          register a page (platform: tiktok | reels | shorts | facebook)
  python3 lab.py page key youtube|instagram|tiktok        store an official API key/token on THIS computer (typed hidden, ~/.viral-lab, never exported)
  python3 lab.py page import ID export.csv                numbers from a file: TikTok Studio, Instagram / Meta Business Suite or YouTube Studio export, or any table
  python3 lab.py page sync [ID] | page report [ID]        fetch now / write the analysis (pages/ID/report.md + .json)
  python3 lab.py page due                                 sync + report every page whose turn has come (the panel runs this hourly while it is open)

Three ways to get the numbers in
  api     official APIs only: YouTube Data API key (public numbers of a channel); Instagram API with Instagram Login token (professional accounts);
          TikTok Display API token (scopes user.info.basic, video.list; needs an approved developer app). No scraping, no passwords.
  file    the export file of the platform's own studio: works for everyone, no developer account
  claude  a screenshot of the insights screen in the chat: the agent reads it and runs `page import` with the rows it read, showing them first
The analysis only states what the numbers support: every line carries its sample size and small samples are labelled."""
import os, json, csv, re, io, datetime, time, urllib.request, urllib.parse, getpass, statistics as st

PF = {"tiktok": "تيك توك", "reels": "إنستغرام", "shorts": "يوتيوب", "facebook": "فيسبوك"}
SECRET = os.path.join(os.path.expanduser("~"), ".viral-lab", "secrets.json"); KEYS = {"youtube": "YOUTUBE_API_KEY", "instagram": "IG_ACCESS_TOKEN", "tiktok": "TIKTOK_ACCESS_TOKEN"}; NEED = {"shorts": "youtube", "reels": "instagram", "tiktok": "tiktok"}
def W(*p): return os.path.join(os.getcwd(), *p)
def jl(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def js(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def secret(k): return os.environ.get(KEYS[k]) or jl(SECRET, {}).get(k, "")
def set_secret(k, v=None):
    if k not in KEYS: raise SystemExit("key for: " + ", ".join(KEYS))
    v = v if v is not None else getpass.getpass(f"{k} key/token (hidden): "); s = jl(SECRET, {}); s[k] = v.strip()
    if not v.strip(): s.pop(k)
    os.makedirs(os.path.dirname(SECRET), mode=0o700, exist_ok=True); fd = os.open(SECRET, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600); os.write(fd, json.dumps(s).encode()); os.close(fd); os.chmod(SECRET, 0o600)

def load(): return jl(W("pages", "pages.json"), [])
def add(platform, handle, every=7):
    if platform not in PF: raise SystemExit("platform: " + ", ".join(PF))
    h = handle.strip().split("?")[0].rstrip("/").split("/")[-1].lstrip("@"); pid = platform + "-" + (re.sub(r"[^A-Za-z0-9_-]", "-", h).strip("-") or "page"); L = [p for p in load() if p["id"] != pid]
    p = dict(id=pid, platform=platform, handle="@" + h, every=int(every), added=datetime.date.today().isoformat()); L.append(p); js(W("pages", "pages.json"), L); return p
def remove(pid): js(W("pages", "pages.json"), [p for p in load() if p["id"] != pid])
def page(pid):
    p = next((p for p in load() if p["id"] == pid), None)
    if not p: raise SystemExit(f"no page {pid}: " + ", ".join(x["id"] for x in load()))
    return p

# ------------------------------------------------------------------ official APIs
def _get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers={"Content-Type": "application/json", **(headers or {})})
    try: return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e: raise SystemExit(f"{urllib.parse.urlparse(url).netloc} answered {e.code}: {e.read()[:300].decode(errors='ignore')}")
def _youtube(p):
    k = secret("youtube"); q = lambda path, **a: _get(f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode({**a, "key": k})); c = q("channels", part="statistics,contentDetails", forHandle=p["handle"]).get("items")
    if not c: raise SystemExit("channel not found: " + p["handle"])
    up = c[0]["contentDetails"]["relatedPlaylists"]["uploads"]; ids, tok = [], None
    while len(ids) < 100:
        r = q("playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": tok} if tok else {})); ids += [x["contentDetails"]["videoId"] for x in r["items"]]; tok = r.get("nextPageToken")
        if not tok: break
    out = []
    for i in range(0, len(ids), 50):
        for v in q("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))["items"]:
            m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"].get("duration", "")); d, h, mi, s = [int(x or 0) for x in m.groups()] if m else (0, 0, 0, 0); z = v.get("statistics", {})
            out.append(dict(id=v["id"], title=v["snippet"]["title"], posted_at=v["snippet"]["publishedAt"], views=int(z.get("viewCount", 0)), likes=int(z.get("likeCount", 0)), comments=int(z.get("commentCount", 0)), duration=d * 86400 + h * 3600 + mi * 60 + s, url="https://youtu.be/" + v["id"]))
    return int(c[0]["statistics"].get("subscriberCount", 0)), out
def _instagram(p):
    t = secret("instagram"); B = "https://graph.instagram.com/" + (os.environ["IG_API_VERSION"] + "/" if os.environ.get("IG_API_VERSION") else ""); q = lambda path, **a: _get(B + path + "?" + urllib.parse.urlencode({**a, "access_token": t}))
    me = q("me", fields="user_id,username,followers_count"); out = []
    for m in q("me/media", fields="id,caption,media_product_type,timestamp,permalink,like_count,comments_count", limit=50).get("data", []):
        r = dict(id=m["id"], title=(m.get("caption") or "").split("\n")[0][:120], posted_at=m["timestamp"], likes=m.get("like_count", 0), comments=m.get("comments_count", 0), url=m.get("permalink", ""))
        try:
            for x in q(m["id"] + "/insights", metric="views,reach,saved,shares").get("data", []): r[{"saved": "saves"}.get(x["name"], x["name"])] = x["values"][0]["value"]
        except SystemExit: pass                                                      # some media types have no insights
        out.append(r)
    return int(me.get("followers_count", 0)), out
def _tiktok(p):
    H = {"Authorization": "Bearer " + secret("tiktok")}; F = "id,title,video_description,create_time,duration,share_url,view_count,like_count,comment_count,share_count"; out, cur = [], None
    try: fol = _get("https://open.tiktokapis.com/v2/user/info/?fields=follower_count", headers=H)["data"]["user"].get("follower_count", 0)   # needs the user.info.stats scope
    except SystemExit: fol = 0
    while len(out) < 100:
        d = _get("https://open.tiktokapis.com/v2/video/list/?fields=" + F, data={"max_count": 20, **({"cursor": cur} if cur else {})}, headers=H)["data"]
        out += [dict(id=v["id"], title=v.get("title") or v.get("video_description", ""), posted_at=datetime.datetime.fromtimestamp(v["create_time"], datetime.timezone.utc).isoformat(), views=v.get("view_count", 0), likes=v.get("like_count", 0), comments=v.get("comment_count", 0), shares=v.get("share_count", 0), duration=v.get("duration", 0), url=v.get("share_url", "")) for v in d.get("videos", [])]
        cur = d.get("cursor")
        if not d.get("has_more"): break
    return fol, out
def sync(pid):
    p = page(pid); k = NEED.get(p["platform"])
    if not k or not secret(k): raise SystemExit(f"{pid}: no API key stored for {k or p['platform']}. Import the studio export instead: lab.py page import {pid} file.csv")
    fol, posts = {"youtube": _youtube, "instagram": _instagram, "tiktok": _tiktok}[k](p); return save(pid, posts, fol, "api")

# ------------------------------------------------------------------ files
COLS = {"title": ["title", "video title", "description", "caption", "post", "content", "العنوان", "الوصف", "الفيديو"], "posted_at": ["posted_at", "publish time", "video publish time", "date", "post time", "published", "create time", "posted", "وقت النشر", "التاريخ"],
        "views": ["views", "video views", "view count", "plays", "المشاهدات", "مشاهدات"], "likes": ["likes", "like count", "reactions", "لايك", "الإعجابات", "إعجابات"], "comments": ["comments", "comments added", "التعليقات", "تعليقات"],
        "shares": ["shares", "sharing", "المشاركات", "شير"], "saves": ["saves", "saved", "favorites", "الحفظ"], "duration": ["duration", "duration (sec)", "length", "المدة"], "completion": ["average percentage viewed (%)", "completion", "watched full video", "completion rate", "نسبة الإكمال"], "url": ["url", "link", "permalink", "post link", "video link", "الرابط"]}
def num(v):
    s = str(v or "").strip().replace(",", "").replace("%", "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")); m = re.match(r"^([\d.]+)\s*([kKmM]?)", s)
    if ":" in s: return float(sum(int(x or 0) * 60 ** i for i, x in enumerate(reversed(s.split(":")))) if all(x.isdigit() for x in s.split(":")) else 0)
    try: return float(m.group(1)) * {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1) if m else 0.0
    except ValueError: return 0.0
def when(s):
    s = str(s or "").strip()
    for f in (None, "%m/%d/%Y %H:%M", "%m/%d/%Y", "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%Y/%m/%d %H:%M", "%Y/%m/%d"):
        try: return (datetime.datetime.fromisoformat(s.replace("Z", "+00:00")) if f is None else datetime.datetime.strptime(s, f)).isoformat(timespec="minutes")
        except ValueError: pass
    return ""
def read_rows(text):
    text = text.lstrip("\ufeff")
    if text.lstrip()[:1] in "[{": j = json.loads(text); return j["posts"] if isinstance(j, dict) else j
    try: di = csv.Sniffer().sniff(text[:3000], ",;\t")
    except csv.Error: di = csv.excel
    R = list(csv.reader(io.StringIO(text), di)); h = [c.strip().lower() for c in R[0]]; ix = {k: next((h.index(a) for a in al if a in h), None) for k, al in COLS.items()}
    if ix["views"] is None: raise SystemExit("no views column found; headers: " + ", ".join(R[0]))
    out = []
    for r in R[1:]:
        g = lambda k: r[ix[k]] if ix[k] is not None and ix[k] < len(r) else ""
        if (g("title").strip().lower() in ("total", "المجموع")) or not any(r): continue
        o = dict(title=g("title")[:160], posted_at=when(g("posted_at")), url=g("url")); o.update({k: num(g(k)) for k in ("views", "likes", "comments", "shares", "saves", "duration", "completion") if ix[k] is not None}); out.append(o)
    return out
def save(pid, posts, followers=0, src="file"):
    d = W("pages", pid); now = datetime.datetime.now().isoformat(timespec="minutes"); old = jl(os.path.join(d, "posts.json"), {}); fol = followers or old.get("followers", 0); js(os.path.join(d, "posts.json"), dict(updated=now, source=src, followers=fol, posts=posts))
    H = [x for x in jl(os.path.join(d, "history.json"), []) if x["date"] != now[:10]]; H.append(dict(date=now[:10], followers=fol, posts=len(posts), views=sum(float(x.get("views") or 0) for x in posts))); js(os.path.join(d, "history.json"), H[-200:]); return len(posts)

# ------------------------------------------------------------------ analysis (the panel's JS mirrors this function)
WD = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
def groups_of(p):
    g = {}; t = p.get("posted_at") or ""; ti = p.get("title") or ""; d = float(p.get("duration") or 0)
    if len(t) >= 16 and t[11:16] != "00:00": h = local(t).hour; g["hour"] = "الصبح (5–11)" if 5 <= h < 12 else "الظهر (12–4)" if 12 <= h < 17 else "المسا (5–9)" if 17 <= h < 22 else "الليل (10–4)"
    if len(t) >= 10: g["day"] = WD[local(t).weekday()]
    if d: g["length"] = "أقل من 15 ث" if d < 15 else "15–30 ث" if d < 30 else "30–60 ث" if d <= 60 else "أكثر من دقيقة"
    g["title"] = "سؤال" if re.search(r"[؟?]|^(ليش|كيف|شو|مين|وين|لماذا|هل)\b", ti) else "فيه رقم" if re.search(r"[\d٠-٩]", ti) else "جملة عادية"; return g
def local(t):
    d = datetime.datetime.fromisoformat(t.replace("Z", "+00:00")); return d.astimezone() if d.tzinfo else d
NAMES = {"hour": "وقت النشر", "day": "يوم النشر", "length": "طول الفيديو", "title": "شكل العنوان"}
def analyse(posts):
    P = sorted([p for p in posts if float(p.get("views") or 0) > 0], key=lambda p: p.get("posted_at") or ""); n = len(P); v = lambda p: float(p["views"])
    if not n: return dict(n=0)
    med = st.median(map(v, P)); f = lambda p, k: float(p.get(k) or 0); eng = st.median([(f(p, "likes") + f(p, "comments") + f(p, "shares")) / v(p) * 100 for p in P]); G = {}
    for p in P:
        for k, x in groups_of(p).items(): G.setdefault(k, {}).setdefault(x, []).append(v(p))
    cut = {k: sorted([dict(name=x, n=len(l), median=st.median(l), lift=st.median(l) / med) for x, l in g.items()], key=lambda r: -r["median"]) for k, g in G.items()}
    dated = [p for p in P if p.get("posted_at")]; a, b = dated[-10:], dated[-20:-10]; tr = st.median(map(v, a)) / st.median(map(v, b)) if len(a) == 10 and len(b) >= 5 else None; top = sorted(P, key=lambda p: -v(p)); tips = []
    for k in ("hour", "day", "length", "title"):
        r = [x for x in cut.get(k, []) if x["n"] >= 3]
        if len(r) >= 2 and r[0]["lift"] >= 1.25: tips.append(f"{NAMES[k]}: «{r[0]['name']}» وسيطه {r[0]['lift']:.1f}× وسيط الصفحة ({r[0]['n']} فيديو). جرّبه بـ 3 فيديوهات جاية.")
    hits = [p for p in top if v(p) >= 2 * med][:3]
    if hits: tips.append("اعمل جزء ثاني من: " + "، ".join(f"«{(p.get('title') or 'بدون عنوان')[:50]}»" for p in hits) + ".")
    if tr is not None and tr < 0.75: tips.append("آخر 10 فيديوهات أضعف من يلي قبلهم. غيّر الهوك وجرّب اختبار A/B/C.")
    if n < 10: tips.append(f"العينة صغيرة ({n} فيديو)، فخذ النتائج كإشارة مش كقاعدة.")
    elif len(tips) == 0: tips.append("ما في فرق واضح بين المجموعات لسا. جرّب تغيّر شي واحد كل مرة: الوقت أو الطول أو الهوك.")
    return dict(n=n, median=med, total=sum(map(v, P)), engagement=eng, trend=tr, top=[{k: p.get(k) for k in ("title", "views", "posted_at", "url")} for p in top[:5]], cuts=cut, tips=tips)
def report(pid):
    p = page(pid); d = W("pages", pid); D = jl(os.path.join(d, "posts.json"), None)
    if not D: raise SystemExit(f"{pid}: no numbers yet (page sync / page import)")
    A = analyse(D["posts"]); H = jl(os.path.join(d, "history.json"), []); A.update(updated=D["updated"], followers=D.get("followers", 0)); prev = H[-2] if len(H) > 1 else None
    L = [f"# تقرير {PF[p['platform']]} {p['handle']} — {D['updated'][:10]}", "", f"- فيديوهات محسوبة: {A['n']}"]
    if A["n"]:
        L += [f"- وسيط المشاهدات: {A['median']:,.0f}", f"- مجموع المشاهدات: {A['total']:,.0f}", f"- وسيط التفاعل: {A['engagement']:.1f}%"] + ([f"- المتابعين: {D['followers']:,}" + (f" ({D['followers'] - prev['followers']:+,} من {prev['date']})" if prev and prev.get("followers") else "")] if D.get("followers") else []) + ([f"- آخر 10 مقابل 10 قبلهم: {(A['trend'] - 1) * 100:+.0f}%"] if A["trend"] else [])
        L += ["", "## شو نعمل", *[f"- {x}" for x in A["tips"]], "", "## الأقوى", *[f"{i}. {t['title']} — {float(t['views']):,.0f}" for i, t in enumerate(A["top"], 1)]]
        for k, r in A["cuts"].items(): L += ["", f"## {NAMES[k]}", "| | فيديوهات | وسيط المشاهدات | مقابل الصفحة |", "|---|---|---|---|"] + [f"| {x['name']} | {x['n']} | {x['median']:,.0f} | {x['lift']:.1f}× |" for x in r]
    open(os.path.join(d, "report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); js(os.path.join(d, "report.json"), A); return os.path.join(d, "report.md"), A
def due_list():
    out = []
    for p in load():
        u = jl(W("pages", p["id"], "posts.json"), {}).get("updated")
        if not u or (datetime.datetime.now() - datetime.datetime.fromisoformat(u)).total_seconds() >= p.get("every", 7) * 86400 - 3600: out.append(p)
    return out
def run_due():
    done = []
    for p in due_list():
        try: sync(p["id"]); report(p["id"]); done.append((p["id"], "ok"))
        except SystemExit as e: done.append((p["id"], str(e)))
        except Exception as e: done.append((p["id"], f"{type(e).__name__}: {e}"))
    return done
def state(): return [dict(p, api=bool(NEED.get(p["platform"]) and secret(NEED[p["platform"]])), data=jl(W("pages", p["id"], "posts.json"), None), history=jl(W("pages", p["id"], "history.json"), [])) for p in load()]
def all_posts(): return [dict(x, platform=p["platform"]) for p in load() for x in jl(W("pages", p["id"], "posts.json"), {}).get("posts", [])]
