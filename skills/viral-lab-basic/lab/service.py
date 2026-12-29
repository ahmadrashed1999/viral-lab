"""service.py — run viral-lab as a monthly done-for-you service (12–20 videos per brand per month).

  python3 lab.py client new NAME --niche "مطاعم" --videos 12 [--platforms tiktok,reels] [--price-per-video 40 --currency JOD]
      -> clients/NAME/{client.json, onboarding.md, proposal.md, brand.json}
  python3 lab.py client plan NAME [--month 2027-01] [--create]
      -> clients/NAME/<month>/plan.md + approvals.md (the client ticks ideas) ; --create makes the projects NAME-01..NN
  python3 lab.py client report NAME [--month 2027-01]
      -> clients/NAME/<month>/report.md (delivered, scheduled, posted, numbers, next month's suggestions)
  python3 lab.py client list
Prices are yours to set; the proposal only multiplies what you give it."""
import os, json, datetime, glob, re, shutil, calendar as cal

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def W(*p): return os.path.join(os.getcwd(), *p)
def jl(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def js(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ONBOARD = """# استبيان البداية — {name}

1. شو اسم البراند، وشو بتقدّموا بجملة وحدة؟
2. مين جمهوركم (العمر، البلد، اللهجة)؟
3. شو الهدف من الفيديوهات: متابعين؟ مبيعات؟ زيارات للمحل؟ وعي بالبراند؟
4. على أي منصات بدكم ننشر؟ وفي حسابات حالية (روابط)؟
5. ألوان البراند والخط واللوغو (ابعتوا الملفات)؟
6. أمثلة لفيديوهات بتحبوها (3 روابط)، وأمثلة ما بتحبوها؟
7. مواضيع ممنوعة أو حساسة لازم نبعد عنها؟
8. مين بيوافق على الأفكار والسكربتات، وخلال قديش وقت؟
9. في عروض أو مناسبات هالشهر (إطلاق، خصم، رمضان، عيد…)؟
10. بدكم صوت (تعليق صوتي) أو كتابة على الشاشة بس؟ وأي لهجة؟
"""

PROPOSAL = """# عرض: فيديوهات قصيرة شهرية لـ {name}

**الفكرة:** فريق إنتاج كامل بيطلّعلكم فيديوهات قصيرة جاهزة للنشر كل شهر — من الفكرة للبحث للسكربت للتصميم والصوت — مخصصة لـ {niche}.

## شو بيشمل كل شهر
- خطة أفكار شهرية بتوافقوا عليها قبل الإنتاج (أفكار مبنية على الترند ونيشكم).
- سكربت وهوك لكل فيديو، ومراجعة الحقائق مع مصادر.
- إنتاج بستايلات متنوعة (موشن، سبورة، تايبوغرافي، إنفوجرافيك، كوميكس{pro_styles}).
- صوت ومؤثرات وموسيقى، وكابشن عربي مضبوط.
- نسخ لكل منصة ({platforms}) + غلاف + نص البوست والهاشتاغات وأفضل وقت نشر.
- تقرير آخر الشهر: شو نشرنا، شو نجح، وشو رح نعمل الشهر الجاي.

## الباقات
| الباقة | فيديوهات بالشهر | السعر الشهري |
|---|---|---|
{packages}

## طريقة الشغل
1. استبيان البداية + ملفات البراند (أسبوع البداية).
2. خطة الشهر ← موافقتكم ← إنتاج على دفعات أسبوعية.
3. جولة تعديل وحدة لكل فيديو مشمولة.
4. التسليم: ملفات جاهزة (أو نشر مباشر إذا اتفقنا).

## ملاحظات
- المحتوى المولّد بالذكاء الاصطناعي بيكون موسوم حسب سياسات المنصات.
- الأرقام والمعلومات بالفيديوهات موثّقة بمصادر.
- ما في وعود بعدد مشاهدات — في التزام بجودة عالية، انتظام، وتحسين مستمر من الأرقام.
"""

def new(name, niche, videos=12, platforms="tiktok,reels,shorts", ppv=0.0, currency="", topics=None):
    d = W("clients", name); os.makedirs(d, exist_ok=True)
    c = dict(name=name, niche=niche, videos=videos, platforms=platforms.split(","), price_per_video=ppv, currency=currency,
             start=datetime.date.today().isoformat(), status="onboarding", months=[], topics=topics or [])
    js(os.path.join(d, "client.json"), c)
    open(os.path.join(d, "onboarding.md"), "w", encoding="utf-8").write(ONBOARD.format(name=name))
    pro = os.path.exists(os.path.join(LAB, "engines", "ornament"))
    pk = []
    for n in (12, 16, 20):
        price = f"{n * ppv * (1 - {12: 0, 16: 0.05, 20: 0.1}[n]):,.0f} {currency}".strip() if ppv else "حسب الاتفاق"
        pk.append(f"| {'أساسية' if n == 12 else 'نمو' if n == 16 else 'قوية'} | {n} | {price} |")
    open(os.path.join(d, "proposal.md"), "w", encoding="utf-8").write(PROPOSAL.format(name=name, niche=niche, platforms="، ".join(c["platforms"]), packages="\n".join(pk),
                                                                                  pro_styles="، زخرفة وخط عربي، خرائط، ورق مقصوص، 3D، فيديوهات ذكاء اصطناعي" if pro else ""))
    b = jl(os.path.join(LAB, "lab", "brand.json"), {}); b.update(channel=name, handle="@your.handle"); js(os.path.join(d, "brand.json"), b)
    return d

def _month(month):
    if month: y, m = map(int, month.split("-"))
    else:
        t = datetime.date.today(); y, m = (t.year + (t.month == 12), t.month % 12 + 1) if t.day > 20 else (t.year, t.month)
    return y, m

def plan(name, month=None, create=False):
    import sys; sys.path.insert(0, os.path.join(LAB, "lab")); import ideas as I
    d = W("clients", name); c = jl(os.path.join(d, "client.json"), None); assert c, f"no client {name}"
    y, m = _month(month); tag = f"{y}-{m:02d}"; md = os.path.join(d, tag); os.makedirs(md, exist_ok=True)
    used = {x for mm in c.get("months", []) for x in mm.get("titles", [])}
    bank = I.generate(c["niche"], c.get("topics") or None, n=c["videos"] * 3, per_sub=1 if len(c.get("topics") or []) >= c["videos"] else 3)
    picks = [x for x in bank["ideas"] if x["title"] not in used][: c["videos"]]
    days = [datetime.date(y, m, k) for k in range(1, cal.monthrange(y, m)[1] + 1) if datetime.date(y, m, k).weekday() in (0, 1, 3, 4, 5)]
    step = max(1, len(days) // max(1, len(picks)))
    for i, p in enumerate(picks): p["date"] = days[min(len(days) - 1, i * step)].isoformat(); p["code"] = f"{name}-{i + 1:02d}"
    L = [f"# خطة {tag} — {name}", "", f"النيش: {c['niche']} · {len(picks)} فيديو · المنصات: {'، '.join(c['platforms'])}", "",
         "| # | التاريخ | الفكرة | الهوك | الستايل |", "|---|---|---|---|---|"]
    L += [f"| {p['code']} | {p['date']} | {p['title']} | {p['hook_line']} | {p['style']} |" for p in picks]
    open(os.path.join(md, "plan.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    A = [f"# موافقات {tag} — {name}", "", "حطّ ✅ جنب الفكرة يلي بتوافق عليها، أو اكتب تعديلك. بنبلش الإنتاج بعد الموافقة.", "",
         "| # | الفكرة | موافق؟ | ملاحظات |", "|---|---|---|---|"] + [f"| {p['code']} | {p['title']} | ⬜ | |" for p in picks]
    open(os.path.join(md, "approvals.md"), "w", encoding="utf-8").write("\n".join(A) + "\n")
    js(os.path.join(md, "plan.json"), picks)
    c["months"] = [x for x in c.get("months", []) if x["month"] != tag] + [dict(month=tag, titles=[p["title"] for p in picks], codes=[p["code"] for p in picks])]
    c["status"] = "active"; js(os.path.join(d, "client.json"), c)
    if create:
        import subprocess
        for p in picks:
            if not os.path.isdir(W("projects", p["code"])):
                subprocess.run([sys.executable, os.path.join(LAB, "lab.py"), "new", p["code"], "--style", p["style"]], check=True, stdout=subprocess.DEVNULL)
                pj = W("projects", p["code"], "project.json"); meta = jl(pj, {}); meta.update(client=name, idea=p["title"], hook=p["hook_line"], date=p["date"]); js(pj, meta)
    return md, picks

def report(name, month=None):
    d = W("clients", name); c = jl(os.path.join(d, "client.json"), None); assert c, f"no client {name}"
    y, m = _month(month); tag = f"{y}-{m:02d}"; mm = next((x for x in c.get("months", []) if x["month"] == tag), None)
    codes = mm["codes"] if mm else []
    rendered = [k for k in codes if glob.glob(W("projects", k, "out", "*.mp4"))]
    q = jl(W("publish", "queue.json"), []); posted = [x for x in q if x["project"] in codes and x["status"] == "posted"]; sched = [x for x in q if x["project"] in codes and x["status"] == "queued"]
    ins = [r for r in jl(W("insights.json"), []) if r.get("title") in codes]
    def n(v):
        try: return float(str(v).replace(",", ""))
        except Exception: return 0.0
    views = sum(n(r.get("views")) for r in ins); best = max(ins, key=lambda r: n(r.get("views")), default=None)
    L = [f"# تقرير {tag} — {name}", "", f"- المخطط: {len(codes)} فيديو", f"- جاهز: {len(rendered)}", f"- منشور: {len(posted)} · مجدول: {len(sched)}",
         f"- مجموع المشاهدات المسجّلة: {views:,.0f}" if ins else "- الأرقام: لسا ما انسجّلت (لوحة التحكم ← التحليلات)", ""]
    if best: L += [f"**الأفضل:** {best.get('title')} ({best.get('platform')}) — {best.get('views')} مشاهدة · ستايل {best.get('style')} · هوك: {best.get('hook')}", ""]
    L += ["## الشهر الجاي", "- نكرر الستايل والهوك يلي نجحوا، ونجرّب ستايل واحد جديد.", "- اختبار هوكات (A/B) على فيديوهين.", "- أفكار من تعليقات الجمهور (lab.py comments)."]
    os.makedirs(os.path.join(d, tag), exist_ok=True); p = os.path.join(d, tag, "report.md"); open(p, "w", encoding="utf-8").write("\n".join(L) + "\n"); return p

def listing(): return [jl(p, {}) for p in sorted(glob.glob(W("clients", "*", "client.json")))]
