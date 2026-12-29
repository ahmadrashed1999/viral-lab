"""link.py — from a link to a video.
  python3 lab.py from-link https://shop.example/product [--name NAME]
Product page  -> reads name, description, price and photo (JSON-LD / OpenGraph) and creates a ready product-ad project; check the price before rendering.
Article       -> saves the source text for the researcher and creates a kinetic project with an empty outline. The scriptwriter writes it in new
                 words (ideas and facts, never the article's sentences), credits the source on screen, and double-checks the main claims elsewhere."""
import os, json, re, sys, html, urllib.request, urllib.parse
from html.parser import HTMLParser

class P(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.meta = {}; s.ld = []; s.text = []; s.title = ""; s.stack = []; s.skip = 0
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == "meta" and a.get("content"): s.meta.setdefault((a.get("property") or a.get("name") or "").lower(), a["content"])
        if t in ("script", "style", "nav", "footer", "aside", "noscript", "form"): s.skip += 1
        s.stack = (s.stack + [(t, a.get("type", ""))])[-60:]
    def handle_endtag(s, t):
        if t in ("script", "style", "nav", "footer", "aside", "noscript", "form"): s.skip = max(0, s.skip - 1)
        for i in range(len(s.stack) - 1, -1, -1):
            if s.stack[i][0] == t: s.stack = s.stack[:i]; break
    def handle_data(s, d):
        tag, ty = s.stack[-1] if s.stack else ("", "")
        if tag == "script" and "ld+json" in ty: s.ld.append(d)
        elif any(t == "title" for t, _ in s.stack) and not s.title: s.title = d.strip()
        elif not s.skip and any(t in ("p", "h1", "h2", "h3", "li") for t, _ in s.stack) and len(d.strip()) > 1: s.text.append(d.strip())
def _http(u):
    if urllib.parse.urlparse(u).scheme not in ("http", "https"): raise SystemExit("the link must start with http(s)://")
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 viral-lab"}), timeout=25)
def _find(o):
    if isinstance(o, list): return next((r for r in map(_find, o) if r), None)
    if isinstance(o, dict):
        t = o.get("@type"); 
        if t == "Product" or (isinstance(t, list) and "Product" in t): return o
        return next((r for r in map(_find, o.values()) if r), None) if any(isinstance(v, (dict, list)) for v in o.values()) else None
def read(url, page=None):
    if page is None: r = _http(url); page = r.read(4_000_000).decode(r.headers.get_content_charset() or "utf-8", "replace")
    p = P(); p.feed(page); pr = None
    for d in p.ld:
        try: pr = pr or _find(json.loads(d))
        except ValueError: pass
    m = p.meta; one = lambda v: v[0] if isinstance(v, list) and v else v; img = one((pr or {}).get("image")) or m.get("og:image"); img = img.get("url") if isinstance(img, dict) else img; of = one((pr or {}).get("offers") or {}) or {}
    price = of.get("price") or of.get("lowPrice") or m.get("product:price:amount") or m.get("og:price:amount"); cur = of.get("priceCurrency") or m.get("product:price:currency") or ""
    return dict(url=url, kind="product" if pr or price else "article", title=html.unescape(str((pr or {}).get("name") or m.get("og:title") or p.title)).strip(), description=html.unescape(str((pr or {}).get("description") or m.get("og:description") or m.get("description") or "")).strip(),
                price=str(price or ""), currency={"JOD": "دينار", "SAR": "ريال", "AED": "درهم", "EGP": "جنيه", "USD": "دولار", "EUR": "يورو", "KWD": "دينار", "QAR": "ريال"}.get(cur, cur), image=urllib.parse.urljoin(url, img) if img else "", site=m.get("og:site_name") or urllib.parse.urlparse(url).netloc.removeprefix("www."), text="\n".join(p.text)[:20000])
def project(url, name=None, page=None):
    """-> (project name, info). The caller creates the project folder with `new` first through make()."""
    I = read(url, page); s = re.sub(r"[^a-z0-9]+", "-", urllib.parse.unquote(urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1]).lower()).strip("-")[:40]; return name or ("link-" + (s or "video")), I
def fill(d, I):
    if I["kind"] == "product":
        f = "[صورة المنتج]"
        if I["image"]:
            try:
                r = _http(I["image"]); ext = {"image/png": "png", "image/webp": "webp"}.get(r.headers.get_content_type(), "jpg"); f = f"product.{ext}"; open(os.path.join(d, f), "wb").write(r.read(25_000_000))
            except Exception as e: print("photo not downloaded:", e); f = "[صورة المنتج]"
        s = dict(name=os.path.basename(d), product=I["title"][:60], tagline="", image=f, hook="[هوك قصير]", features=["[ميزة 1]", "[ميزة 2]", "[ميزة 3]"], price=I["price"] or "[السعر]", old_price="", currency=I["currency"], badge="auto", cta="اطلبه اليوم", contact=I["site"], theme="auto", cutout="auto")
    else: s = dict(name=os.path.basename(d), hook="[هوك]", beats=["[فكرة 1]", "[فكرة 2]", "[فكرة 3]"], end="[جملة الختام]", colour="#ff5a1f")
    json.dump(s, open(os.path.join(d, "spec.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(os.path.join(d, "source.md"), "w", encoding="utf-8").write(f"# {I['title']}\n{I['url']}\n\n{I['description']}\n\n(source text for research only: write the script in new words)\n\n{I['text']}\n"); return s
