"""company.py — idea + style in, a complete plan out. Every video passes this gate before it renders (unless the user brought the whole script).
strategy.json: platform (ranked, with reasons) · 10 scored hooks · one emotion with its peak line · a line in the script for likes, comments and shares · design.
`problems(d)` returns what is still missing, in Arabic; lab.py render refuses while the list is not empty.
The scores order the options; they are judgement, not a forecast. No number here is a promise of views."""
import json, os, re

PLAT = {"tiktok": ("TikTok", (18, 40), "الاكتشاف من ناس ما بيعرفوك: الهوك والإيقاع بيقرروا"), "reels": ("Instagram Reels", (15, 40), "الشكل الحلو والإرسال بالخاص: مناسب للجمال والمنتجات والهوية"), "shorts": ("YouTube Shorts", (25, 58), "البحث والمواضيع يلي بتعيش: شرح وأسئلة ناس بتدوّر عليها")}
FIT = {"tiktok": "kinetic comics chat ai motion pixel edit race news", "reels": "stitch gilded ornament paper product living fresco edit kids 3d", "shorts": "pixel pixel-science 3d whiteboard maps infographic race motion"}
GOALS = {"views": {}, "sales": {"reels": 2.0}, "community": {"tiktok": 1.0, "reels": 1.0}, "search": {"shorts": 2.0}}
FORMULAS = "shock-number question what-if you-are-wrong hidden-inside countdown versus secret-history challenge myth-bust story-cold-open object-speaks".split()
SCORES = ("curiosity", "specific", "emotion", "visual", "honest")
BAIT = r"اكتب\s+(امين|تم|سبحان)|لايك\s+(اذا|لو)|انشرها?\s+(تؤجر|ولك)|(لايك|شير|تعليق)\s+ل\s*\d+|اذا\s+ما\s+(شيرت|نشرت)"
_n = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", re.sub(r"[\u064b-\u0652\u0640]", "", str(s))).translate(str.maketrans("أإآىة", "ااايه"))).strip()

def own_numbers(root):
    """Median views per platform from the user's own logged posts (5 or more on a platform)."""
    p = os.path.join(root, "insights.json"); R = {}
    for r in json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []:
        k = next((k for k in PLAT if k in str(r.get("platform", "")).lower()), None); v = re.sub(r"\D", "", str(r.get("views", "")))
        if k and v: R.setdefault(k, []).append(int(v))
    return {k: sorted(v)[len(v) // 2] for k, v in R.items() if len(v) >= 5}
def platforms(style, goal="views", secs=None, root="."):
    own = own_numbers(root); top = max(own.values(), default=0); out = []
    for k, (name, (a, b), why) in PLAT.items():
        s, R = 5.0, [why]; f = FIT[k].split()
        if style in f: s += 2.5 - 0.15 * f.index(style); R.append(f"ستايل {style} طبيعته قريبة من هالمنصة")
        s += GOALS[goal].get(k, 0)
        if secs and not a <= secs <= b: s -= 1.5; R.append(f"المدة {secs:.0f} ث برّا المدى المريح ({a}-{b} ث)")
        if k in own: s += 3 * own[k] / top; R.append(f"من أرقامك: وسيط مشاهداتك هون {own[k]:,}")
        out.append(dict(platform=k, name=name, score=round(s, 1), why=R, length=[a, b]))
    return sorted(out, key=lambda x: -x["score"])

def start(d, idea, style, goal="views", script=None, root="."):
    """Writes strategy.json; script = path of the user's own complete script -> locked, words are never changed."""
    p = os.path.join(d, "strategy.json"); old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}; rk = platforms(style, goal, None, root)
    s = dict(idea=idea, style=style, goal=goal, script="lab", platform=dict(pick=rk[0]["platform"], why=" · ".join(rk[0]["why"]), length=rk[0]["length"], ranking=[(r["name"], r["score"]) for r in rk], source="أرقامك" if own_numbers(root) else "تقدير مبدئي، بيتعدّل من أرقامك بعد 5 منشورات"),
             hooks=[dict(text="", formula="", frame0="", sound="", scores={k: 0 for k in SCORES}) for _ in range(10)], hook=None, backup=None, emotion=dict(name="", line="", why=""), likes=dict(why="", line=""), comments=dict(question="", sides=["", ""], line=""), shares=dict(who="", why="", line=""), design=dict(look="", climax_line="", cover_line="")); s.update({k: v for k, v in old.items() if k in s and k not in ("idea", "style", "goal", "platform")})
    if script: s["script"] = "user"; open(os.path.join(d, "script_user.txt"), "w", encoding="utf-8").write(open(script, encoding="utf-8-sig").read())
    json.dump(s, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return s

def rows(d):
    """script.md table -> [(t0, t1, text, beat, rehook?)]"""
    R = []
    for l in open(os.path.join(d, "script.md"), encoding="utf-8") if os.path.exists(os.path.join(d, "script.md")) else []:
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        try: R.append((float(c[0]), float(c[1]), c[2], c[3].lower(), len(c) > 4 and c[4].lower() in ("yes", "y", "نعم", "✓", "x", "1")))
        except (ValueError, IndexError): pass
    return R
def problems(d):
    p = os.path.join(d, "strategy.json")
    if not os.path.exists(p): return ["ما في خطة: شغّل  lab.py make " + os.path.basename(d) + ' --idea "…" --style …']
    s = json.load(open(p, encoding="utf-8")); P = []
    if s.get("script") == "user": return [] if os.path.exists(os.path.join(d, "script_user.txt")) else ["السكربت تاع المستخدم مش موجود (script_user.txt)"]
    if s["platform"]["pick"] not in PLAT or not s["platform"].get("why"): P.append("المنصة: اختار tiktok أو reels أو shorts مع السبب")
    H = [h for h in s["hooks"] if h["text"].strip()]
    if len(H) < 10: P.append(f"الهوك: مكتوب {len(H)} من 10")
    if len({h["formula"] for h in H}) < 5: P.append("الهوك: بدنا 5 أنواع مختلفة على الأقل (" + ", ".join(FORMULAS) + ")")
    for i, h in enumerate(H, 1):
        if h["formula"] not in FORMULAS: P.append(f"هوك {i}: النوع «{h['formula']}» مش معروف")
        if len(_n(h["text"]).split()) > 9: P.append(f"هوك {i}: أطول من 9 كلمات")
        if not h.get("frame0"): P.append(f"هوك {i}: شو بيشوف المشاهد بأول فريم؟")
        if not all(1 <= h["scores"].get(k, 0) <= 10 for k in SCORES): P.append(f"هوك {i}: العلامات من 1 إلى 10 على {', '.join(SCORES)}")
    ok = [h for h in H if h["scores"].get("honest", 0) >= 7]
    if len({tuple(h["scores"].values()) for h in H}) < min(5, len(H)): P.append("الهوك: العلامات متشابهة، قيّم كل واحد عن جد")
    if H and not ok: P.append("الهوك: ولا واحد صادق كفاية (honest 7 أو أكتر): الفيديو لازم يوفّي بوعده")
    if ok:
        T = lambda h: 1.4 * h["scores"].get("curiosity", 0) + 1.2 * h["scores"].get("visual", 0) + h["scores"].get("specific", 0) + h["scores"].get("emotion", 0) + h["scores"].get("honest", 0); b = max(ok, key=T); o = [h for h in ok if h["formula"] != b["formula"]]
        s["hook"], s["backup"] = b["text"], max(o, key=T)["text"] if o else None; json.dump(s, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        tot = lambda h: sum(h["scores"].get(k, 0) for k in SCORES); L = ["# الهوكات (من strategy.json)", "| # | الهوك | أول فريم | النوع | من 50 |", "|---|---|---|---|---|"] + [f"| {i} | {h['text']} | {h['frame0']} | {h['formula']} | {tot(h)} |" for i, h in enumerate(sorted(H, key=T, reverse=True), 1)]; open(os.path.join(d, "hooks.md"), "w", encoding="utf-8").write("\n".join(L) + f"\n\nA: {s['hook']}\nB: {s['backup'] or ''}\n")
    R = rows(d)
    if len(R) < 4: return P + ["السكربت: script.md لازم فيه جدول من 4 أسطر أو أكتر (t0 | t1 | caption | beat | re-hook?)"]
    text = [_n(r[2]) for r in R]; dur = R[-1][1]; at = lambda line: next((r for r, t in zip(R, text) if _n(line) and _n(line) in t), None)
    if s.get("hook") and _n(s["hook"]) not in " ".join(text[:2]): P.append(f"السكربت لازم يبدأ بالهوك الفايز: «{s['hook']}»")
    if R[0][0] > 0.01 or R[0][1] > 4: P.append("الهوك لازم يبدأ من الثانية 0 ويخلص قبل الثانية 4")
    for t0, t1, x, *_ in R:
        if len(_n(x).split()) / max(t1 - t0, 0.1) > 3.4: P.append(f"«{x[:30]}»: كلام كتير على {t1 - t0:.1f} ث")
    marks = [r[0] for r in R if r[4] or any(k in r[3] for k in ("twist", "payoff", "reveal", "loop"))]; gap = max((b - a for a, b in zip([0] + marks, marks + [dur])), default=dur)
    if gap > 10.5: P.append(f"فضول: في {gap:.0f} ث بدون شي جديد يشدّ (بدنا re-hook كل 10 ث)")
    names = {"emotion": "المشاعر", "likes": "اللايكات", "comments": "التعليقات", "shares": "المشاركة"}
    for k, ar in names.items():
        v = s[k]
        if not all(v.get(f) for f in v if f not in ("sides", "line")): P.append(f"{ar}: كمّل الحقول ({', '.join(f for f in v if f != 'line')})")
        if not at(v.get("line", "")): P.append(f"{ar}: السطر يلي بيعملها لازم يكون موجود حرفياً بالسكربت")
    e = at(s["emotion"].get("line", ""))
    if e and not 0.4 <= e[0] / dur <= 0.92: P.append("المشاعر: الذروة لازم تيجي بعد 40% من الفيديو وقبل النهاية")
    if not all(s["comments"].get("sides", [""])): P.append("التعليقات: السؤال لازم يحتمل جوابين مختلفين (sides)")
    if "؟" not in R[-1][2] and "loop" not in R[-1][3]: P.append("النهاية: يا سؤال حقيقي، يا سطر بيرجّع لأول الفيديو (loop)")
    if re.search(BAIT, " ".join(text) + " " + _n(s["comments"].get("question", ""))): P.append("في استجداء تفاعل («اكتب تم»، «لايك إذا»…): بدّله بسؤال حقيقي")
    if not all(s["design"].values()): P.append("التصميم: كمّل look و climax_line و cover_line")
    elif not at(s["design"]["climax_line"]) or not at(s["design"]["cover_line"]): P.append("التصميم: climax_line و cover_line لازم يكونوا أسطر من السكربت")
    P += on_screen(d, s); return P
def on_screen(d, s):
    """The winning hook must really be in the finished episode, not only in the plan."""
    f = next((os.path.join(d, x) for x in ("spec.json", "timeline.json", "episode.py") if os.path.exists(os.path.join(d, x))), None)
    if not f or not s.get("hook") or s["style"] in ("pixel", "pixel-science", "3d", "living"): return []
    have = set(_n(open(f, encoding="utf-8").read().replace("\\n", " ")).split()); miss = [w for w in _n(s["hook"]).split() if w not in have]
    return [f"الهوك الفايز مش موجود بالفيديو نفسه ({os.path.basename(f)}): ناقص {' '.join(miss)}"] if len(miss) > len(_n(s["hook"]).split()) * 0.3 else []

if __name__ == "__main__":
    import tempfile
    d = tempfile.mkdtemp(); s = start(d, "x", "stitch"); assert s["platform"]["pick"] == "reels" and len(problems(d)) >= 3
    L = [(0, 3, "ليش قلبك بيوقف لما تعطس", "hook"), (3, 11, "سؤال بيخوّف", "reveal"), (11, 16, "وهون المفاجأة قلبك ما وقف أبداً", "twist"), (16, 22, "ابعتها لحدا بيخاف من العطسة", "payoff"), (22, 27, "وإنت كنت مصدّق ولا لأ؟", "loop")]
    open(os.path.join(d, "script.md"), "w", encoding="utf-8").write("\n".join(f"| {a} | {b} | {t} | {k} | |" for a, b, t, k in L))
    s["hooks"] = [dict(text=L[0][2] if i == 0 else f"هوك رقم {i}", formula=FORMULAS[i], frame0="x", sound="x", scores=dict(zip(SCORES, (10 - i, 8, 7, 9, 9)))) for i in range(10)]; s["emotion"] = dict(name="دهشة", why="x", line="قلبك ما وقف"); s["likes"] = dict(why="x", line="وهون المفاجأة"); s["comments"] = dict(question="x؟", sides=["a", "b"], line="كنت مصدّق"); s["shares"] = dict(who="x", why="x", line="ابعتها لحدا"); s["design"] = dict(look="x", climax_line="قلبك ما وقف", cover_line="قلبك بيوقف")
    save = lambda: json.dump(s, open(os.path.join(d, "strategy.json"), "w", encoding="utf-8")); save(); assert problems(d) == [], problems(d); assert json.load(open(os.path.join(d, "strategy.json"), encoding="utf-8"))["hook"] == L[0][2]
    s["shares"]["line"] = "سطر مش موجود"; save(); assert len(problems(d)) == 1; s["shares"]["line"] = "ابعتها لحدا"; s["comments"]["question"] = "اكتب تم"; save(); assert len(problems(d)) == 1
    json.dump(dict(scenes=[dict(say="شي تاني تماماً")]), open(os.path.join(d, "spec.json"), "w")); s["comments"]["question"] = "x؟"; save(); assert len(problems(d)) == 1; print("company self-check OK")
