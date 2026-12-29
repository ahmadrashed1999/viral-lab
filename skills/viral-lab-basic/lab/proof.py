"""proof.py — the 30-video proof run: one video a day on the owner's own page, every style tested, real numbers at the end.
  python3 lab.py proof plan [--days 30] [--start 2027-01-01]     ideas/proof.json (board + calendar) + proof/plan.md
  python3 lab.py proof report                                     proof/report.md + proof/proof.json from the connected pages since day 1
proof.json is what the website's "real numbers" block reads. It only ever holds counted numbers."""
import os, json, datetime
import ideas as I, pages as G
def W(*p): return os.path.join(os.getcwd(), *p)
# style | title | hook | example that ships with the lab ("-" = still to make). Two rounds of every style, so the comparison is fair.
PLAN = """comics|القهوة ضد الشاي|القهوة ضد الشاي… مين بيربح؟|comics
chat|أنا ودماغي|لو دماغك إله محادثة|chat
kinetic|ليش بتنسى ليش دخلت الغرفة؟|دخلت الغرفة… ونسيت ليش؟|kinetic
race|أكبر الدول العربية سكاناً|مين أكبر دولة عربية؟ الترتيب تغيّر|race
ornament|بيت الحكمة والخوارزمي|كلمة «خوارزمية»… اسم إنسان|ornament
news|خبر عاجل من 1969|إنسان بيمشي على سطح القمر لأول مرة|news
whiteboard|ليش السما زرقا؟|السما مش زرقا عشان البحر|whiteboard
pixel|سم الأفعى جوا جسمك|لدغة وحدة… شو بيصير جوا؟|pixel
motion|قلبك بالأرقام|قلبك ما وقف ولا ثانية|motion
kids|النجمة يلي خافت من العتمة|قصة لليلة|kids
infographic|لو العالم 100 شخص|لو العالم كان 100 شخص بس|infographic
maps|رحلة ابن بطوطة|طلع من البيت… ورجع بعد سنين|maps
product|إعلان لمحل بتعرفه|صوّرت منتج واحد… وطلع هالإعلان|-
paper|قصة الورق|قبل الورق… على شو كانوا يكتبوا؟|paper
3d|الأسطرلاب|تلفون عمره ألف سنة|3d
comics|الدرج ضد الأصنصير|الدرج ضد الأصنصير… مين أسرع؟|-
chat|محادثة بين ظهرك والكرسي|لو ظهرك بيحكي مع الكرسي|-
kinetic|ليش بتأجّل كل إشي؟|مش كسل… في سبب ثاني|-
race|أطول أبراج بالعالم عبر السنين|البرج يلي ضل الأول سنين|-
ornament|كلمات بالإنجليزي أصلها عربي|بتحكيها كل يوم… وأصلها عربي|-
news|خبر عاجل من 1928|اكتشاف بالصدفة غيّر الطب|-
whiteboard|شو بيصير لما تحزوق؟|الحازوقة إلها سبب|-
pixel|قرصة البعوضة من جوا|هيك بتقرصك البعوضة|pixel2
motion|كم مرة بترمش باليوم؟|عيونك بتسكّر أكثر مما بتتخيل|-
kids|الأرنب يلي ما بيعرف يستنى|قصة عن الصبر|-
infographic|وين بتروح 24 ساعة من يومك؟|احسبها معي|-
maps|رحلة القهوة من اليمن للعالم|فنجانك سافر قبل ما يوصلك|-
product|إعلان للمختبر نفسه|هاد الإعلان انعمل من صورة وحدة|-
paper|قصة أول مكتبة عامة|كتاب… والكل بيقدر يقرأه|-
3d|كيف بيشتغل القفل؟|شوف شو بيصير لما تلف المفتاح|-"""
def plan(days=30, start=None):
    start = start or (datetime.date.today() + datetime.timedelta(days=1)).isoformat(); have = set(I.installed()); rows = [l.split("|") for l in PLAN.splitlines()]; rows = [r for r in rows if r[0] in have]; out = []
    for s, t, h, ex in rows[:days]: out.append(dict(id=f"pf-{len(out) + 1:02d}", title=t, subtopic=t, kind="proof", angle="proof", format="proof", format_ar="تحدي", style=s, hook=8, evergreen=8, visual=8, trend=None, score=8.0, status="idea" if ex == "-" else "ready", hook_line=h, day=len(out) + 1))
    old = {c["id"]: c for c in G.jl(W("ideas", "proof.json"), {}).get("ideas", [])}; [c.update(status=old[c["id"]]["status"]) for c in out if c["id"] in old and old[c["id"]].get("title") == c["title"]]
    d0 = datetime.date.fromisoformat(start); cal = [dict(date=(d0 + datetime.timedelta(days=i)).isoformat(), id=c["id"], title=c["title"], style=c["style"], time="19:00") for i, c in enumerate(out)]
    bank = dict(niche=f"تحدي {len(out)} فيديو", key="proof", audience="دليل حقيقي على صفحتك: فيديو كل يوم وكل الستايلات بتتجرّب", tone="", styles=sorted({c["style"] for c in out}), series=[], cta=[], ideas=out, calendar=cal, start=start, generated=datetime.date.today().isoformat()); I.write(bank, W("ideas")); os.makedirs(W("proof"), exist_ok=True)
    L = [f"# تحدي {len(out)} فيديو — من {start}", "", "فيديو كل يوم، كل الستايلات بتتجرّب بعدد متقارب، ونفس وقت النشر عشان المقارنة تكون عادلة.", "", "| اليوم | التاريخ | الفكرة | الستايل |", "|---|---|---|---|"] + [f"| {i + 1} | {x['date']} | {x['title']} | {x['style']} |" for i, x in enumerate(cal)]
    L += ["", "## القياس", "- انتظر 7 أيام على كل فيديو قبل ما تقارن أرقامه.", "- حدّث أرقام الصفحة كل أسبوع (page sync أو page import).", "- بالنهاية: `lab.py proof report`، وانشر الأرقام كلها، الضعيف قبل القوي."]; open(W("proof", "plan.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); return bank
def report():
    b = G.jl(W("ideas", "proof.json"), None)
    if not b: raise SystemExit("run `lab.py proof plan` first")
    P = [p for p in G.all_posts() if (p.get("posted_at") or "")[:10] >= b["start"]]
    if not P: raise SystemExit(f"no page numbers since {b['start']}: connect a page and sync/import first")
    A = G.analyse(P); out = dict(since=b["start"], until=datetime.date.today().isoformat(), posts=A["n"], views=round(A.get("total", 0)), median=round(A.get("median", 0)), best=round(float(A["top"][0]["views"])) if A["n"] else 0); G.js(W("proof", "proof.json"), out)
    open(W("proof", "report.md"), "w", encoding="utf-8").write(f"# النتيجة من {out['since']} لـ {out['until']}\n\n- فيديوهات: {out['posts']}\n- مشاهدات: {out['views']:,}\n- الوسيط: {out['median']:,}\n- الأعلى: {out['best']:,}\n\n" + "\n".join("- " + t for t in A["tips"]) + "\n"); return out
