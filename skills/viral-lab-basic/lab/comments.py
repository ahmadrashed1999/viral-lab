"""comments.py — turn your audience's comments into the next videos.

  python3 lab.py comments comments.txt [--niche islamic-history] [--top 10]
Input: .txt (one comment per line, optional "| likes"), .csv (columns text/comment + likes), .json (list of strings or
objects with text/likes). Get comments from a connected platform tool, an export, or paste them into a file.
It finds questions and requests («ليش…؟», «اعمل فيديو عن…»), groups similar ones, ranks them by how many people asked +
likes, and writes ideas in the «رد على تعليق» format into ideas/<niche or comments>.json (status: idea) for the board."""
import os, re, csv, json, datetime, hashlib

QW = ["كيف", "ليش", "لماذا", "ليه", "شو", "ايش", "إيش", "وش", "مين", "من هو", "من هي", "وين", "أين", "متى", "امتى", "هل", "قديش", "كم", "شلون", "اشرح", "فسر", "فسّر"]
REQ = [r"(?:اعمل|اعملي|سوي|سوّي|احكي|احكيلنا|بدنا|ممكن|نفسي)\s+(?:فيديو|حلقة|بوست)?\s*(?:عن|على)\s+(.+)", r"(?:حلقة|فيديو)\s+(?:عن|على)\s+(.+)", r"(?:احكوا|احكي)\s+عن\s+(.+)"]
STOP = set("في من على عن الى إلى و يا انا أنا انت إنت هو هي هاد هذا هذه هاي كل شي اشي ما لا مش بس كمان لو اذا إذا مع عند كان يكون صار الله والله يعني طيب ممكن بدي بدنا فيديو حلقة اعمل احكي شو ليش كيف هل مين وين متى قديش كم".split())

def _read(path):
    ext = os.path.splitext(path)[1].lower(); out = []
    if ext == ".json":
        for x in json.load(open(path, encoding="utf-8")):
            out.append((x, 0) if isinstance(x, str) else (x.get("text") or x.get("comment") or "", int(x.get("likes", 0) or 0)))
    elif ext == ".csv":
        for r in csv.DictReader(open(path, encoding="utf-8")):
            out.append((r.get("text") or r.get("comment") or "", int((r.get("likes") or "0").replace(",", "") or 0)))
    else:
        for line in open(path, encoding="utf-8"):
            if not line.strip(): continue
            t, _, l = line.partition("|"); out.append((t.strip(), int(re.sub(r"\D", "", l) or 0)))
    return [(re.sub(r"\s+", " ", t).strip(), l) for t, l in out if t.strip()]

def _norm(s): return re.sub(r"[إأآ]", "ا", re.sub(r"[ًٌٍَُِّْـ]", "", s)).replace("ة", "ه").replace("ى", "ي")
def _words(s): return {w for w in re.findall(r"[\w\u0600-\u06FF]+", _norm(s)) if len(w) > 2 and w not in STOP}

def classify(t):
    for pat in REQ:
        m = re.search(pat, t)
        if m: return "request", m.group(1).strip(" ؟?.!،")
    if "؟" in t or "?" in t or any(re.search(rf"(^|\s){q}(\s|$)", t) for q in QW): return "question", t.strip()
    return None, None

def mine(path, top=10):
    items = []
    for t, likes in _read(path):
        kind, core = classify(t)
        if kind: items.append(dict(text=t, core=core, kind=kind, likes=likes, words=_words(core)))
    groups = []
    for it in sorted(items, key=lambda x: -x["likes"]):
        for g in groups:
            inter = len(it["words"] & g["words"]); uni = len(it["words"] | g["words"]) or 1
            if inter and inter / uni >= 0.34: g["members"].append(it); g["words"] |= it["words"]; break
        else:
            groups.append(dict(words=set(it["words"]), members=[it]))
    for g in groups: g["score"] = len(g["members"]) * 3 + sum(m["likes"] for m in g["members"]) ** 0.5
    groups.sort(key=lambda g: -g["score"])
    return groups[:top], len(items)

def to_ideas(groups, niche=None):
    key = niche or "comments"; p = os.path.join(os.getcwd(), "ideas", key + ".json")
    bank = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else dict(niche="من تعليقات الجمهور", key=key, audience="", tone="", styles=["kinetic", "whiteboard", "comics"], series=[], cta=[], ideas=[], calendar=[])
    n0 = len(bank["ideas"])
    for i, g in enumerate(groups, 1):
        best = g["members"][0]; core = best["core"]
        title = f"ردّاً على سؤالكم: {core}" if best["kind"] == "question" else f"طلبتوها: {core}"
        style = "whiteboard" if re.search(r"كيف|ليش|لماذا|ليه|شلون", core) else "kinetic"
        bank["ideas"].append(dict(id=f"cm-{hashlib.blake2b(core.encode(), digest_size=3).hexdigest()}", title=title, subtopic=core, kind="c", angle="reply",
                                  format="reply", format_ar="رد على تعليق", style=style, hook=9, evergreen=7, visual=7, trend=None,
                                  score=round(8 + min(2.0, g["score"] / 10), 2), status="idea", asked_by=len(g["members"]), likes=sum(m["likes"] for m in g["members"]),
                                  comment=best["text"], hook_line=f"«{best['text'][:80]}» — سؤال حلو… خليني أجاوبك"))
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(bank, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return p, len(bank["ideas"]) - n0
