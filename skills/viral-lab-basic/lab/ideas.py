"""ideas.py — niche -> scored idea bank, series and a 30-day calendar (offline core of the Idea Engine agent).

The script is deterministic and works offline: it crosses the niche's subtopics with proven viral ANGLES,
scores every candidate and assigns the best style + format. The idea-engine agent (agents/00_idea_engine.md) then
researches live trends with web search, re-scores (trend), checks facts and presents the top ideas.

  python3 lab.py ideas "تاريخ إسلامي"           built-in niche (name, alias or slug)
  python3 lab.py ideas "كرة القدم" --topics "ميسي ضد رونالدو,كأس العالم 1930,…"   any niche, your/researched subtopics
Output: lab/ideas/<slug>.json (read by the control panel) + lab/ideas/<slug>.md (human summary)."""
import os, json, re, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
NICHES = os.path.join(HERE, "niches.json")

# ANGLES[kind] = [(template, hook_power 1-10, format, style bias, evergreen 1-10)]
# kinds: p person, pl place, e event, th thing/phenomenon, c concept, a animal, v versus
ANGLES = {
 "p":  [("مين {x}؟ العالم يلي غيّر الدنيا", 7, "story", ["ornament", "paper", "maps"], 9), ("قصة {x} بدقيقة", 7, "story", ["paper", "ornament", "maps"], 9),
        ("لو قعدت يوم كامل مع {x}", 9, "pov", ["ai", "paper"], 8), ("5 حقائق ما بتعرفها عن {x}", 8, "top-n", ["motion", "kinetic"], 8),
        ("الاختراع يلي ما بتعرف إنه من {x}", 9, "story", ["ornament", "whiteboard", "3d"], 9), ("خرافة ولا حقيقة: {x}", 8, "myth-bust", ["comics", "kinetic"], 8)],
 "pl": [("لو صحيت ب{x}", 9, "pov", ["ai", "ornament", "paper"], 8), ("قصة {x} بدقيقة", 7, "story", ["gilded", "maps", "paper", "ornament"], 9),
        ("{x} بالأرقام", 8, "numbers", ["infographic", "motion"], 8), ("{x}: زمان ضد هلأ", 8, "before-after", ["ai", "infographic"], 7),
        ("أسرار {x} يلي ما حدا بيحكيها", 8, "story", ["ornament", "maps", "ai"], 8), ("وين {x} على الخريطة؟", 7, "explainer", ["maps"], 9)],
 "e":  [("شو صار فعلاً ب{x}؟", 8, "story", ["maps", "paper", "ornament"], 9), ("لو كنت موجود ب{x}", 9, "pov", ["ai", "paper"], 7),
        ("{x} بدقيقة", 7, "story", ["paper", "maps", "whiteboard"], 9), ("خرافة ولا حقيقة: {x}", 8, "myth-bust", ["comics", "kinetic"], 8),
        ("{x} بالأرقام", 8, "numbers", ["infographic", "motion"], 8), ("خبر عاجل من التاريخ: {x}", 9, "news", ["news"], 8)],
 "th": [("{x}: شو بيصير بالضبط؟", 8, "explainer", ["whiteboard", "pixel", "pixel-science", "3d"], 9), ("{x} من جوا… ولا مرة شفتها هيك", 9, "inside", ["3d", "pixel", "pixel-science", "whiteboard"], 9),
        ("الحقيقة يلي ما حدا بيحكيها عن {x}", 8, "myth-bust", ["kinetic", "comics"], 8), ("خرافة ولا حقيقة: {x}", 8, "myth-bust", ["comics", "kinetic"], 8),
        ("{x} بالأرقام", 8, "numbers", ["infographic", "motion"], 8), ("أغرب 5 حقائق عن {x}", 8, "top-n", ["motion", "kinetic", "infographic"], 8),
        ("اختبر نفسك: شو بتعرف عن {x}؟", 8, "quiz", ["motion", "comics"], 8)],
 "c":  [("{x} ببساطة", 7, "explainer", ["whiteboard", "kinetic"], 9), ("{x} وإنت: شو القصة؟", 8, "explainer", ["kinetic", "whiteboard"], 9),
        ("الغلطة يلي كلنا بنعملها: {x}", 9, "mistake", ["kinetic", "comics", "whiteboard"], 8), ("{x} بالأرقام", 8, "numbers", ["infographic", "motion"], 8),
        ("اختبر نفسك: {x}", 8, "quiz", ["motion", "comics"], 8), ("دراسة غريبة عن {x}", 8, "story", ["kinetic", "whiteboard"], 8)],
 "a":  [("يوم بحياة {x}", 8, "pov", ["ai", "comics", "3d"], 8), ("قوة {x} الخارقة", 9, "explainer", ["3d", "comics", "whiteboard"], 9),
        ("أغرب 5 حقائق عن {x}", 8, "top-n", ["motion", "kinetic"], 8), ("{x} من جوا", 8, "inside", ["3d", "whiteboard"], 9), ("خرافة ولا حقيقة: {x}", 8, "myth-bust", ["comics"], 8), ("قصة {x} قبل النوم", 8, "bedtime", ["kids"], 9), ("لو {x} بيبعتلك رسائل", 9, "chat", ["chat"], 7)],
 "v":  [("{x}: مين بيربح؟", 9, "versus", ["comics", "infographic"], 8), ("{x} بالأرقام", 8, "numbers", ["infographic", "motion"], 8),
        ("{x}: خرافة ولا حقيقة؟", 8, "myth-bust", ["comics", "kinetic"], 8)],
}
FORMATS = {"explainer": "شرح سؤال", "what-if": "شو لو…؟", "myth-bust": "خرافة/حقيقة", "numbers": "أرقام", "inside": "من جوا", "story": "قصة",
           "top-n": "توب 5", "pov": "POV", "before-after": "قبل/بعد", "quiz": "اختبار", "mistake": "غلطة شائعة", "trend": "ترند", "versus": "ضد", "news": "خبر عاجل", "chat": "محادثة", "bedtime": "قصة أطفال"}

def slug(s):
    s2 = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s2 or "niche-" + hashlib.blake2b(s.encode(), digest_size=4).hexdigest()

def find_niche(q):
    data = json.load(open(NICHES, encoding="utf-8")); ql = q.strip().lower()
    for k, v in data.items():
        if k.startswith("_"): continue
        if ql in (k, v["name"].lower()) or ql in [a.lower() for a in v.get("aliases", [])] or ql in v["name"].lower(): return k, v
    return None, None

ENG = os.path.join(os.path.dirname(HERE), "engines")
ALL_STYLES = ["motion", "kinetic", "whiteboard", "infographic", "comics", "ornament", "maps", "paper", "3d", "pixel", "pixel-science", "product", "chat", "news", "kids", "race", "gilded", "living", "fresco", "stitch", "ai"]
def installed():
    """Styles whose engine ships in this edition."""
    m = {"pixel-science": "pixel/scripts/simkit/science.py", "3d": "3d/reel.py", "ai": "aiclips", **{k: f"extras/{k}.py" for k in ("chat", "news", "kids", "race", "gilded", "living", "fresco", "stitch", "edit")}}
    return [s for s in ALL_STYLES if os.path.exists(os.path.join(ENG, m.get(s, s)))]

def _h(*a): return int(hashlib.blake2b("|".join(map(str, a)).encode(), digest_size=4).hexdigest(), 16) / 2 ** 32

def generate(niche_q, topics=None, n=30, styles_have=None, start=None, per_sub=2):
    key, pack = find_niche(niche_q)
    if pack is None:
        pack = dict(name=niche_q, audience="", tone="", styles=["kinetic", "whiteboard", "motion", "ai"], subtopics=[], series=[], cta=["اكتب رأيك بالتعليقات"])
        key = slug(niche_q)
    subs = [t.strip() for t in (topics or []) if t.strip()] or pack["subtopics"]
    if not subs: raise SystemExit("no subtopics: pass --topics 'a,b,c' (the idea-engine agent researches them for a new niche)")
    have = set(styles_have or installed()) or {"motion"}
    pref = [x for x in pack["styles"] if x in have] or [x for x in ALL_STYLES if x in have]
    cands = []
    for si, raw in enumerate(subs):
        kind, sub = raw.split("|", 1) if "|" in raw else (("v" if " ضد " in raw else "th"), raw)
        for ai, (tpl, hook, fmt, sb, ever) in enumerate(ANGLES.get(kind, ANGLES["th"])):
            if sb[0] in ("news", "chat", "kids") and (sb[0] not in have or key.startswith("islam")): continue      # playful looks stay away from religious history
            fmts = [fmt]; title = tpl.format(x=sub)
            style = next((s for s in sb if s in pref or sb == [s]), next((s for s in sb if s in have), pref[0]))
            visual = 9 if style in ("3d", "pixel", "pixel-science", "ai", "ornament", "stitch", "maps", "news", "kids") else 8 if style in ("comics", "infographic", "paper") else 7
            fit = 2 if style in sb[:1] else 1 if style in sb else 0
            noise = _h(key, sub, ai)                                                          # stable tie-breaker
            score = round(0.38 * hook + 0.22 * ever + 0.25 * visual + 0.8 * fit + 0.6 * noise, 2)
            cands.append(dict(title=title, subtopic=sub, kind=kind, angle=tpl, format=fmts[0], format_ar=FORMATS[fmts[0]], style=style,
                              hook=hook, evergreen=ever, visual=visual, trend=None, score=score))
    # diversity: round-robin across angles (best first inside each), max 2 ideas per subtopic
    cands.sort(key=lambda c: -c["score"]); by_angle = {}
    for c in cands: by_angle.setdefault(c["angle"], []).append(c)
    order = sorted(by_angle, key=lambda a: -by_angle[a][0]["score"]); out, seen_sub = [], {}
    while len(out) < n and any(by_angle.values()):
        for a in order:
            q = by_angle[a]
            while q and seen_sub.get(q[0]["subtopic"], 0) >= per_sub: q.pop(0)
            if q and len(out) < n:
                c = q.pop(0); out.append(c); seen_sub[c["subtopic"]] = seen_sub.get(c["subtopic"], 0) + 1
    # keep round-robin order (rounds are best-first) so the top of the list mixes angles
    for i, c in enumerate(out, 1): c["id"] = f"{key[:3]}-{i:02d}"; c["status"] = "idea"; c["hook_line"] = hook_line(c)
    series = [dict(name=s, cadence=["الأحد", "الثلاثاء", "الخميس", "السبت", "الإثنين"][i % 5], style=pref[i % len(pref)]) for i, s in enumerate(pack.get("series", []))]
    cal = calendar(out, series, start)
    return dict(niche=pack["name"], key=key, audience=pack.get("audience", ""), tone=pack.get("tone", ""), styles=pref, series=series,
                cta=pack.get("cta", []), ideas=out, calendar=cal, generated=datetime.date.today().isoformat(), note="trend = null until the idea-engine agent researches it")

def hook_line(c):
    """First spoken/on-screen line (the hook lab rewrites these into A/B/C variants)."""
    x = c["subtopic"]; f = c["format"]; k = c.get("kind", "th")
    pov = {"p": f"تخيّل إنك قاعد مع {x}… شو بتسأله؟", "pl": f"تخيّل إنك صحيت ب{x}…", "e": f"تخيّل إنك واقف هناك… ب{x}", "a": f"أنا {x}… وهيك يومي"}.get(k, f"تخيّل إنك جوا {x}…")
    story = {"p": f"{x}… الاسم يلي لازم تعرفه", "pl": f"{x}… المكان يلي غيّر التاريخ", "e": f"{x}… القصة الكاملة بدقيقة"}.get(k, f"قصة {x} يلي ما بتنحكى بالمدارس")
    return {"myth-bust": f"كلنا صدّقنا هالشي عن {x}… وطلع غلط", "numbers": f"رقم واحد عن {x} رح يصدمك", "inside": f"هيك {x} من جوا… ولا مرة شفتها هيك",
            "story": story, "top-n": f"الحقيقة رقم 1 عن {x} ما حدا بيصدقها", "pov": pov, "before-after": f"{x} قبل 100 سنة… ضد هلأ",
            "quiz": f"90% بيغلطوا بهالسؤال عن {x}", "mistake": f"إذا بتعمل هيك… وقّف. ({x})", "versus": f"{x}… الجواب مش يلي بتتوقعه",
            "news": f"عاجل: {x}", "chat": f"وصلتك رسالة من {x}", "bedtime": f"كان يا ما كان… {x}",
            "explainer": f"{x}… الجواب أغرب مما بتتخيل"}.get(f, f"{x}… الجواب أغرب مما بتتخيل")

def calendar(ideas, series, start=None, days=30, per_week=5):
    start = datetime.date.fromisoformat(start) if start else datetime.date.today() + datetime.timedelta(days=1)
    slots, i = [], 0; post_days = [0, 1, 3, 4, 5][:per_week]          # Mon Tue Thu Fri Sat
    for d in range(days):
        day = start + datetime.timedelta(days=d)
        if day.weekday() in post_days and i < len(ideas):
            slots.append(dict(date=day.isoformat(), id=ideas[i]["id"], title=ideas[i]["title"], style=ideas[i]["style"], time="19:00")); i += 1
    return slots

def write(bank, outdir):
    os.makedirs(outdir, exist_ok=True); base = os.path.join(outdir, bank["key"])
    json.dump(bank, open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    L = [f"# بنك أفكار: {bank['niche']}", "", f"الجمهور: {bank['audience']} — النبرة: {bank['tone']}", f"الستايلات الأنسب: {', '.join(bank['styles'])}", "",
         "| # | الفكرة | الهوك | الفورمات | الستايل | السكور |", "|---|---|---|---|---|---|"]
    for c in bank["ideas"]: L.append(f"| {c['id']} | {c['title']} | {c['hook_line']} | {c['format_ar']} | {c['style']} | {c['score']} |")
    L += ["", "## سلاسل مقترحة"] + [f"- **{s['name']}** — كل {s['cadence']} · ستايل {s['style']}" for s in bank["series"]]
    L += ["", "## تقويم 30 يوم"] + [f"- {s['date']} {s['time']} — {s['title']} ({s['style']})" for s in bank["calendar"]]
    L += ["", "> السكور الحالي بدون الترند. وكيل الأفكار بيبحث الترند الحالي ويحدّث العمود `trend` ويرتّب من جديد."]
    open(base + ".md", "w", encoding="utf-8").write("\n".join(L)); return base

def radar(key, n=5, date=None):
    """Morning radar: n fresh ideas for a niche bank that are not on the board yet (rotates daily), tagged radar:<date>.
    A scheduled task runs this, then the trend scout re-scores them with today's web trends (agents/01_trend_scout.md)."""
    date = date or datetime.date.today().isoformat()
    p = os.path.join(os.getcwd(), "ideas", key + ".json")
    bank = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
    full = generate(key if bank is None else (bank.get("key") or key), n=400, per_sub=99)
    if bank is None: bank = {k: full[k] for k in ("niche", "key", "audience", "tone", "styles", "series", "cta")}; bank.update(ideas=[], calendar=[])
    have = {c["title"] for c in bank["ideas"]}
    fresh = [c for c in full["ideas"] if c["title"] not in have]
    fresh.sort(key=lambda c: -(c["score"] + 1.5 * _h(date, c["title"])))                  # daily rotation among good ideas
    pick, subs, angles = [], set(), set()
    for c in fresh:
        if c["subtopic"] in subs or c["angle"] in angles: continue
        subs.add(c["subtopic"]); angles.add(c["angle"]); c = dict(c, id=f"rd-{date[5:].replace('-', '')}-{len(pick) + 1}", status="idea", tag=f"radar:{date}"); pick.append(c)
        if len(pick) >= n: break
    bank["ideas"] = pick + bank["ideas"]
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(bank, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return bank["niche"], pick
