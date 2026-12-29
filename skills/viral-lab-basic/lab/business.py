"""business.py — trade packs: 30 ready-to-fill videos per trade (restaurants, clinics, realestate, stores).

  python3 lab.py pack list                              the packs and how many ideas each has
  python3 lab.py pack use restaurants                   puts the 30 ideas on the board (ideas/biz-restaurants.json) with a 30-day calendar
  python3 lab.py pack make restaurants 3 [--name lunch-offer] [--set product="وجبة الغدا" price=4 image=photo.jpg ...]
        -> a project whose spec.json is already written; only the [bracketed] parts are left to fill
  python3 lab.py pack check NAME                        lists what is still missing in a project
Render refuses to run while a [bracket] is left, so an ad never goes out with a blank. Numbers, prices, offers and medical or
property claims come from the business owner, never invented. Clinics: general education only, a clinician approves every script."""
import os, json, re, datetime, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(HERE)
KIND = {"P": ("product", "إعلان منتج"), "C": ("chat", "محادثة"), "K": ("words", "كلمات متحركة"), "N": ("news", "نشرة إعلان")}

def packs():
    out = {}; cur = None
    for line in open(os.path.join(HERE, "business.txt"), encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        if line[0] == "@":
            k, name, aud, al = line[1:].split("|"); cur = out[k] = dict(key=k, name=name, audience=aud, aliases=al.split(","), ideas=[]); continue
        f = line.split("|"); cur["ideas"].append(dict(kind=f[0], title=f[1], hook=f[2], rest=f[3:]))
    return out
def find(q):
    P = packs(); q = q.strip().lower()
    for k, p in P.items():
        if q in (k, p["name"]) or q in [a.lower() for a in p["aliases"]]: return p
    raise SystemExit(f"no pack «{q}»: " + ", ".join(P))

def spec(p, i):
    """Idea -> spec.json content."""
    r = i["rest"]; k = i["kind"]
    if k == "P": return dict(product="[اسم المنتج]" if p["key"] != "realestate" else i["title"], tagline="", image="[صورة المنتج]", hook=i["hook"], features=[x.strip() for x in r[0].split(";")], price="[السعر]", old_price="", currency="دينار", badge="auto", cta=r[1], contact="[واتساب أو العنوان]", theme="auto", cutout="auto" if p["key"] == "stores" else "photo")
    if k == "C": return dict(contact=r[0], status="متصل الآن", colour={"restaurants": "#b4431f", "clinics": "#1b7f9c", "realestate": "#3b5b3a", "stores": "#6b3fa0"}[p["key"]], intro=i["hook"], messages=[{"from": "me" if m.strip()[0] == "m" else "them", "text": m.strip()[2:]} for m in r[2].split(";")], end=r[1])
    if k == "K": return dict(hook=i["hook"], beats=[x.strip() for x in r[0].split(";")], end=r[1], colour={"restaurants": "#ff7a3d", "clinics": "#2ec4c9", "realestate": "#8fd14f", "stores": "#ff4f8b"}[p["key"]])
    return dict(label="إعلان", tag="جديد", headline=i["hook"], place=r[0], date="", visual="globe", facts=[dict(zip(("big", "unit", "text"), x.split("~"))) for x in r[1].split(";")], ticker=[i["hook"], "[معلومة ثانية: العنوان أو الرقم]"], source="", end=r[2])

def missing(s):
    out = []
    def walk(v):
        if isinstance(v, str): out.extend(re.findall(r"\[[^\]\[]+\]", v))
        elif isinstance(v, dict): [walk(x) for x in v.values()]
        elif isinstance(v, list): [walk(x) for x in v]
    walk(s); return list(dict.fromkeys(out))

def use(q, start=None):
    import ideas as I
    p = find(q); key = "biz-" + p["key"]; path = os.path.join(os.getcwd(), "ideas", key + ".json"); old = {c["id"]: c for c in (json.load(open(path, encoding="utf-8"))["ideas"] if os.path.exists(path) else [])}; L = []
    for n, i in enumerate(p["ideas"], 1):
        st, lab = KIND[i["kind"]]; c = dict(id=f"{p['key'][:3]}-{n:02d}", title=i["title"], subtopic=i["title"], kind="b", angle=lab, format="biz", format_ar=lab, style="kinetic" if st == "words" else st, hook=8, evergreen=8, visual=8, trend=None, score=8.0,
                                        status="idea", hook_line=i["hook"], pack=p["key"], n=n); c.update({k: v for k, v in old.get(c["id"], {}).items() if k in ("status", "project", "trend", "note")}); L.append(c)
    by = {}; [by.setdefault(c["style"], []).append(c) for c in L]; mix = []                          # calendar alternates the kinds
    while any(by.values()):
        for k in list(by):
            if by[k]: mix.append(by[k].pop(0))
    bank = dict(niche=p["name"], key=key, audience=p["audience"], tone="", styles=["product", "chat", "kinetic", "news"], series=[dict(name=n, cadence=d, style=s) for n, d, s in (("إعلان الأسبوع", "الخميس", "product"), ("محادثة من المحل", "الإثنين", "chat"), ("نصيحة بدقيقة", "السبت", "kinetic"))],
                cta=[], ideas=mix, calendar=I.calendar(mix, [], start, per_week=5), generated=datetime.date.today().isoformat(), pack=p["key"])
    I.write(bank, os.path.dirname(path)); return bank

def make(q, n, name=None, sets=()):
    p = find(q); i = p["ideas"][int(n) - 1]; st, _ = KIND[i["kind"]]; name = name or f"{p['key']}-{int(n):02d}"; d = os.path.join(os.getcwd(), "projects", name); os.makedirs(d, exist_ok=True); s = dict(name=name, **spec(p, i))
    fill(d, s, sets); return d, st, i, s
def fill(d, s, sets):
    for kv in sets or []:
        k, v = kv.split("=", 1)
        if k in ("features", "beats", "ticker"): v = [x.strip() for x in v.split(";") if x.strip()]
        if k == "image" and os.path.exists(v): shutil.copy(v, d); v = os.path.basename(v)
        s[k] = v
    json.dump(s, open(os.path.join(d, "spec.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
