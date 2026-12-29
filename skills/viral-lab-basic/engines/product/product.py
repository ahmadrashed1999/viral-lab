"""product.py — product ad from ONE photo: name, price, three selling points -> a ~15 s vertical ad.

The episode is data only (spec.json next to episode.py), so a shop owner or the panel can fill it in:
  {"name": "chair-ad", "product": "كرسي مخمل", "tagline": "...", "image": "product.png",
   "hook": "زاوية فاضية بالبيت؟", "features": ["...", "...", "..."],            1-3 short selling points (true ones only)
   "price": "149", "old_price": "199", "currency": "دينار", "badge": "auto",    old_price/badge optional ("auto" = the real % off)
   "cta": "اطلبه اليوم", "contact": "واتساب 07…", "theme": "auto" | "#hex", "cutout": "auto" | "photo" | "ai", "mood": "calm",
   "points": [[x, y], ...]}                                                     optional 0..1 spots on the product for the feature lines
image: a PNG with transparency is used as is; a plain background is removed automatically; anything else is shown as a
photo card (still looks good). "ai" uses the optional `rembg` package when installed.
build(spec, base) -> dict of episode globals (S, draw scenes, SFX, HOOKS...)."""
import os, math
import numpy as np, cairo, cv2
from stage import *

FN, FB = "Tajawal-900", "Tajawal-700"
def _lum(c): return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
def _hsv(c): return cv2.cvtColor(np.float32([[c[:3]]]), cv2.COLOR_RGB2HSV)[0, 0]
def _rgb(h, s, v): return tuple(float(x) for x in cv2.cvtColor(np.float32([[[h % 360, clamp(s), clamp(v)]]]), cv2.COLOR_HSV2RGB)[0, 0]) + (1.0,)

def cutout(path, mode="auto"):
    """-> (BGRA premultiplied, is_cutout)."""
    a = load_rgba(path); h, w = a.shape[:2]; k = 1500 / max(h, w)
    if k < 1: a = cv2.resize(a, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA); h, w = a.shape[:2]
    if (a[..., 3] < 250).mean() > 0.04 and mode != "photo":
        ys, xs = np.where(a[..., 3] > 10); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], True
    if mode == "photo": return a, False
    if mode == "ai":
        try:
            from rembg import remove
            m = np.array(remove(Image.fromarray(a[..., 2::-1].copy())))[..., 3]; return _apply(a, m), True
        except Exception as e: print("[product] rembg not available, using the photo card:", e); return a, False
    b = max(4, min(h, w) // 40); lab = cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2LAB).astype(np.float32)
    ring = np.concatenate([lab[:b].reshape(-1, 3), lab[-b:].reshape(-1, 3), lab[:, :b].reshape(-1, 3), lab[:, -b:].reshape(-1, 3)])
    med = np.median(ring, 0)
    if np.percentile(np.linalg.norm(ring - med, axis=1), 92) > 16: return a, False                 # busy background -> photo card
    d = np.linalg.norm(lab - med, axis=2); gc = np.where(d > 26, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
    gc[:b] = gc[-b:] = cv2.GC_BGD; gc[:, :b] = gc[:, -b:] = cv2.GC_BGD
    try: cv2.grabCut(a[..., :3].copy(), gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    except cv2.error: return a, False
    m = np.where((gc == 1) | (gc == 3), 255, 0).astype(np.uint8)
    if not 0.04 < (m > 0).mean() < 0.9: return a, False
    n, L, st, _ = cv2.connectedComponentsWithStats(m)
    for i in range(1, n):
        if st[i, 4] < 0.01 * m.size: m[L == i] = 0
    return _apply(a, cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2)), True
def _apply(a, m):
    out = (a.astype(np.float32) * (m[..., None] / 255.0)).astype(np.uint8); out[..., 3] = m; ys, xs = np.where(m > 10)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def palette(img, theme="auto"):
    px = img.reshape(-1, 4); px = px[px[:, 3] > 200][:, 2::-1].astype(np.float32) / 255; px = px[:: max(1, len(px) // 20000)]
    _, lab, cen = cv2.kmeans(px, 5, None, (3, 20, 0.5), 2, cv2.KMEANS_PP_CENTERS); cnt = np.bincount(lab.ravel(), minlength=5)
    best = max(range(5), key=lambda i: (cnt[i] / len(px)) ** 0.5 * (_hsv(cen[i])[1] * _hsv(cen[i])[2] + 0.05)); h, s, v = _hsv(cen[best])
    if theme and theme.startswith("#"): f = hexc(theme); h, s, v = _hsv(f)
    elif s < 0.18: f = _rgb(222, 0.62, 0.42); h = 222.0                                            # neutral product -> deep blue field
    else: f = _rgb(h + 186, 0.55, 0.36)                                                            # field opposite the product colour, so it pops
    fh = float(_hsv(f)[0]); ink = _rgb(fh, 0.75, 0.13)
    return dict(field=f, ink=ink, paper=_rgb(fh + 180, 0.07, 0.97), pop=_rgb(48, 0.72, 1.0) if not 30 < h < 65 or s < .3 else _rgb(48, 0.3, 1.0), deep=mix(f, ink, 0.55),
                text=(1, 1, 1, 1) if _lum(f) < 0.6 else ink)

def _fit(txt, size, max_w, font=FN):
    while size > 30 and text_size(txt, size, font)[0] > max_w: size -= 4
    return size
def _lines(ctx, txt, x, y, size, max_w, col, t, t0, font=FN, lh=1.16, stag=0.07, anchor="c"):
    """Wrapped headline; words rise from a mask line by line."""
    ls = [txt.split()] if text_size(txt, size, font)[0] <= max_w else wrap_words(txt.split(), size, max_w, font); y0 = y - (len(ls) - 1) * size * lh / 2
    for i, l in enumerate(ls):
        k = ease_out(prog(t, t0 + i * stag, t0 + i * stag + 0.4)); yy = y0 + i * size * lh
        ctx.save(); ctx.rectangle(0, yy - size * 0.72, 1080, size * 1.44); ctx.clip()
        draw_text(ctx, " ".join(l), x, yy + (1 - k) * size * 1.3, size, col, font, anchor=anchor); ctx.restore()
    return len(ls) * size * lh

def build(spec, base="."):
    img, cut = cutout(os.path.join(base, spec["image"]), spec.get("cutout", "auto")); P = palette(img, spec.get("theme", "auto"))
    src = surface_from(img); IW, IH = src.get_width(), src.get_height()
    feats = [f for f in spec.get("features", []) if f][:3]; price, old = str(spec.get("price", "") or ""), str(spec.get("old_price", "") or "")
    num = lambda s: float("".join(c for c in s if c.isdigit() or c == ".") or 0)
    badge = spec.get("badge", "auto")
    if badge == "auto": badge = f"خصم {round((1 - num(price) / num(old)) * 100)}%" if old and num(old) > num(price) > 0 else ""
    T1 = 2.7; T2 = T1 + 3.1; T3 = T2 + (0.5 + 1.55 * len(feats) if feats else 0); T4 = T3 + (3.0 if price else 0); DUR = T4 + 3.4
    S = Stage(dur=round(DUR, 2), fps=int(spec.get("fps", 30)), grain=0.012, vignette=0.12); hook = [spec.get("hook") or spec["product"]]
    pts = spec.get("points") or [[0.68, 0.2], [0.35, 0.55], [0.7, 0.8]]
    m = np.array(Image.fromarray(img[..., 3]).resize((IW // 8 or 1, IH // 8 or 1))); sh = cv2.GaussianBlur(cv2.copyMakeBorder(m, 14, 14, 14, 14, cv2.BORDER_CONSTANT), (0, 0), 5)
    shadow = surface_from(np.dstack([np.zeros_like(sh)] * 3 + [(sh * 0.5).astype(np.uint8)]))

    def field(ctx, t, col=None, col2=None):
        g = cairo.RadialGradient(540, 760, 60, 540, 900, 1250); c = col or P["field"]
        g.add_color_stop_rgba(0, *mix(c, (1, 1, 1, 1), 0.13)); g.add_color_stop_rgba(1, *(col2 or mix(c, P["ink"], 0.28))); ctx.set_source(g); ctx.paint()
    def product(ctx, cx, base_y, w, rot=0.0, a=1.0, squash=0.0, floor=True, mh=1000):
        """Product standing on base_y, fitted to width w (or height mh)."""
        k = min(w / IW, mh / IH); ww, hh = IW * k, IH * k
        ctx.save()
        if cut:
            if floor:
                ctx.save(); ctx.translate(cx, base_y - 6); ctx.scale(1 + squash * 0.3, 1); g = cairo.RadialGradient(0, 0, 0, 0, 0, ww * 0.56); g.add_color_stop_rgba(0, *P["ink"][:3], 0.55 * a); g.add_color_stop_rgba(1, *P["ink"][:3], 0)
                ctx.scale(1, 0.13); ctx.arc(0, 0, ww * 0.56, 0, 7); ctx.set_source(g); ctx.fill(); ctx.restore()
            ctx.translate(cx, base_y); ctx.rotate(rot); ctx.scale(k * (1 + squash), k * (1 - squash)); ctx.set_source_surface(src, -IW / 2, -IH); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(a)
        else:
            ctx.translate(cx, base_y - hh / 2); ctx.rotate(rot); ctx.scale(1 + squash, 1 - squash); soft_shadow(ctx, lambda c, e: rrect(c, -ww / 2 - e, -hh / 2 - e, ww + 2 * e, hh + 2 * e, 40 + e), dy=34, a=0.4 * a, layers=8, spread=7)
            rrect(ctx, -ww / 2, -hh / 2, ww, hh, 40); ctx.clip(); ctx.scale(k, k); ctx.set_source_surface(src, -IW / 2, -IH / 2); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(a)
        ctx.restore(); return cx - ww / 2, base_y - hh, ww, hh
    def macro(ctx, t, k0, k1, u, fx, fy, cx=540, cy=960):
        """Extreme close-up moving slowly over the product."""
        k = lerp(k0, k1, u) * 1080 / IW; ctx.save(); ctx.translate(cx, cy); ctx.rotate(lerp(-0.05, 0.03, u)); ctx.scale(k, k)
        ctx.set_source_surface(src, -IW * fx, -IH * fy); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()

    def s_hook(ctx, t, S):
        field(ctx, t); u = ease_io(prog(t, -0.6, T1 + 0.4))
        if cut: macro(ctx, t, 2.15, 1.55, u, lerp(0.34, 0.5, u), lerp(0.24, 0.3, u), cy=1180)
        else: macro(ctx, t, max(1.25, 1920 * IW / IH / 1080 * 1.25), max(1.02, 1920 * IW / IH / 1080 * 1.04), u, lerp(0.42, 0.52, u), 0.5)
        g = cairo.LinearGradient(0, 0, 0, 1250); g.add_color_stop_rgba(0, *P["ink"][:3], 0.92 if not cut else 0.62); g.add_color_stop_rgba(0.55, *P["ink"][:3], 0.5 if not cut else 0.3); g.add_color_stop_rgba(1, *P["ink"][:3], 0); ctx.set_source(g); ctx.paint()
        _lines(ctx, hook[0], 540, 400, 142, 900, (1, 1, 1, 1), t, -0.25, lh=1.12, stag=0.12)

    def s_reveal(ctx, t, S):
        field(ctx, t); u = t - T1
        nm = spec["product"]; sz = _fit(nm, 150, 900); k = prog(t, T1 + 0.55, T1 + 0.95)
        for i in range(3):                                                                         # soft rings of light behind the product
            r = 330 + i * 170 + 26 * math.sin(t * 1.3 + i); ctx.arc(540, 960, r * ease_out(prog(t, T1 + i * 0.08, T1 + 0.7 + i * 0.08)), 0, 7); ctx.set_source_rgba(1, 1, 1, 0.055); ctx.fill()
        kd = clamp(u / 0.42); y = lerp(-250, 1330, ease_in(kd)) if kd < 1 else 1330; w_ = u - 0.42
        sq = 0.11 * math.exp(-6 * w_) * math.cos(17 * w_) if w_ > 0 else -0.05
        product(ctx, 540, y, 800 + 26 * ease_io(clamp(u / 3.1)), rot=0.012 * math.sin(t * 1.5) if w_ > 0.6 else 0, squash=sq if w_ < 1 else 0, mh=880)
        _lines(ctx, nm, 540, 330, sz, 920, P["text"], t, T1 + 0.5)
        if spec.get("tagline"): draw_text(ctx, spec["tagline"], 540, 1455, _fit(spec["tagline"], 58, 860, FB), P["text"], FB, alpha=0.92 * prog(t, T1 + 0.95, T1 + 1.3))

    def s_feat(ctx, t, S):
        i = min(len(feats) - 1, max(0, int((t - T2 - 0.1) / 1.55))); field(ctx, t, P["paper"], mix(P["paper"], P["field"], 0.14)); ink = P["ink"]
        e = ease_io(prog(t, T2 - 0.3, T2 + 0.5)); x0, y0, w, h = product(ctx, 540, 1500 if cut else 1450, 860, rot=0.0, mh=760)
        for j, f in enumerate(feats):
            t0 = T2 + 0.15 + j * 1.55; k = prog(t, t0, t0 + 0.35); yy = 330 + j * 148
            if k <= 0: continue
            on = 1.0 if j == i else 0.42; px, py = x0 + w * pts[j][0], y0 + h * pts[j][1]; sz = _fit(f, 70, 700); tw = text_size(f, sz, FN)[0]
            draw_text(ctx, f, 930 + (1 - ease_out(k)) * 200, yy, sz, ink, FN, anchor="r", alpha=k * (0.45 + 0.55 * on))
            ctx.save(); ctx.translate(975, yy); s = back(k); ctx.scale(s, s); ctx.arc(0, 0, 24, 0, 7); ctx.set_source_rgba(*P["field"][:3], 1); ctx.fill()
            ctx.move_to(-9, 1); ctx.line_to(-2, 9); ctx.line_to(11, -8); stroke(ctx, (1, 1, 1, 1), 6); ctx.restore()
            if j == i:                                                                             # leader from the line of text to the spot
                q = ease_io(prog(t, t0 + 0.2, t0 + 0.6)); sx = 930 - tw - 26; path = [(sx, yy), (sx - 34 if sx > 200 else 90, yy), (sx - 34 if sx > 200 else 90, max(yy + 40, py - 140)), (px, py)]
                polyline_partial(ctx, path, q); stroke(ctx, (*P["field"][:3], 1), 5)
                if q >= 1:
                    r = 15 + 3 * math.sin(t * 8); ctx.arc(px, py, r + 12, 0, 7); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill(); ctx.arc(px, py, r, 0, 7); ctx.set_source_rgba(*P["field"]); ctx.fill()

    def s_price(ctx, t, S):
        field(ctx, t, P["pop"], mix(P["pop"], (1, 1, 1, 1), 0.05)); ink = P["ink"]; u = t - T3
        ctx.save(); ctx.translate(540, 1180)
        for a in range(18): ctx.rotate(math.pi / 9); ctx.move_to(0, 0); ctx.line_to(1700, -110 + 8 * math.sin(t)); ctx.line_to(1700, 110); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.2); ctx.fill(); ctx.restore()
        product(ctx, 540, 1540, 760, squash=0.05 * math.exp(-5 * max(0, u)) * math.cos(14 * u), mh=720)
        yb = 500; k = prog(t, T3 + 0.35, T3 + 0.6); s = lerp(2.2, 1, ease_out(k)) if k < 1 else 1 + 0.05 * math.exp(-7 * (u - 0.6)) * math.cos(20 * (u - 0.6))
        n = price; cur = spec.get("currency", ""); sz = 300; wn = text_size(n, sz, FN)[0]; cs = 92; wc = text_size(cur, cs, FN)[0] if cur else 0
        while wn + wc > 900 and sz > 120: sz -= 10; wn = text_size(n, sz, FN)[0]
        if k > 0:
            ctx.save(); ctx.translate(540, yb); ctx.scale(s, s); tot = wn + wc - 10; draw_text(ctx, n, tot / 2, 0, sz, ink, FN, anchor="r", alpha=k)
            if cur: draw_text(ctx, cur, -tot / 2, sz * 0.14, cs, ink, FN, anchor="l", alpha=k)
            ctx.restore()
        if old:
            ko = prog(t, T3 - 0.1, T3 + 0.2); txt = f"بدل {old} {cur}".strip(); wo = draw_text(ctx, txt, 540, 290, 78, ink, FB, alpha=ko * 0.8)[0]; q = prog(t, T3 + 0.25, T3 + 0.45)
            if q > 0: x1 = 540 + wo / 2 - 160; ctx.move_to(x1 - 10, 292); ctx.line_to(lerp(x1 - 10, 540 - wo / 2 + 10, ease_out(q)), 284); stroke(ctx, hexc("#d8232f"), 11)
        if badge:
            kb = prog(t, T3 + 0.95, T3 + 1.25)
            if kb > 0:
                ctx.save(); ctx.translate(250, 830); ctx.rotate(-0.16); b = back(kb) * (1 + 0.02 * math.sin(t * 7)); ctx.scale(b, b); bw = text_size(badge, 76, FN)[0]; rrect(ctx, -bw / 2 - 24, -66, bw + 48, 132, 26); ctx.set_source_rgba(*hexc("#d8232f")); ctx.fill()
                draw_text(ctx, badge, 0, 0, 76, (1, 1, 1, 1), FN); ctx.restore()

    def s_cta(ctx, t, S):
        field(ctx, t); T = T4; has = logo_surface(420, 200) is not None
        if has: draw_logo(ctx, 540, 290, 420, 200, prog(t, T + 0.1, T + 0.4))
        elif spec.get("shop"): draw_text(ctx, spec["shop"], 540, 290, _fit(spec["shop"], 110, 860), P["text"], FN, alpha=prog(t, T + 0.1, T + 0.4))
        product(ctx, 540, 1060 + 8 * math.sin(t * 2), 640, mh=600)
        k = prog(t, T + 0.35, T + 0.7); s = back(k) * (1 + 0.025 * max(0, math.sin((t - T) * 6.5))) if k > 0 else 0; c = spec.get("cta", "اطلبه اليوم"); sz = _fit(c, 96, 720); w = text_size(c, sz, FN)[0] + 130
        if s:
            ctx.save(); ctx.translate(540, 1235); ctx.scale(s, s); rrect(ctx, -w / 2, -88, w, 176, 40); ctx.set_source_rgba(*P["pop"]); ctx.fill(); draw_text(ctx, c, 0, 0, sz, P["ink"], FN); ctx.restore()
        ct = spec.get("contact", "")
        if ct: draw_text(ctx, ct, 540, 1405, _fit(ct, 66, 880, FB), P["text"], FB, alpha=prog(t, T + 0.7, T + 1.0))
        if price: draw_text(ctx, f"{price} {spec.get('currency', '')}".strip() if has or spec.get("shop") else spec["product"], 540, 1500, 54, P["text"], FB, alpha=0.85 * prog(t, T + 0.9, T + 1.2))

    sc = [(0.0, T1, s_hook), (T1, T2, s_reveal)]; tr = {round(T1, 3): ("flash", 0.24)}
    if feats: sc.append((T2, T3, s_feat)); tr[T2] = ("whip", 0.4)
    if price: sc.append((T3, T4, s_price)); tr[T3] = ("circle", 0.45)
    sc.append((T4, DUR + 0.1, s_cta)); tr[T4] = ("whip", 0.4); S.scenes = sc; S.transitions = {next(a for a, _, _ in sc if abs(a - k) < 0.01): v for k, v in tr.items()}
    fx = [[0.05, "whoosh-medium-medium", {"gain": -7}], [T1 - 0.55, "reverse-whoosh-short-soft", {"gain": -8}], [T1 + 0.4, "impact-medium-soft", {"gain": -3}], [T1 + 0.6, "shimmer-short-soft", {"gain": -10}]]
    if feats: fx += [[T2 - 0.1, "whoosh-fast-soft", {"gain": -6}]] + [[T2 + 0.2 + j * 1.55, "pop-medium-in", {"gain": -7}] for j in range(len(feats))] + [[T2 + 0.7 + j * 1.55, "click-tap-medium", {"gain": -10}] for j in range(len(feats))]
    if price: fx += [[T3 - 0.1, "whoosh-medium-medium", {"gain": -8}], [T3 + 0.45, "boom-hit-soft", {"gain": -4}]] + ([[T3 + 1.0, "pop-medium-in", {"gain": -5}]] if badge else [])
    fx += [[T4 - 0.1, "whoosh-fast-soft", {"gain": -7}], [T4 + 0.45, "pop-medium-in", {"gain": -5}], [T4 + 0.8, "sting-bright-short", {"gain": -10}]]
    def on_hook(i): hook[0] = (spec.get("hooks") or hook)[i]
    out = dict(NAME=spec.get("name", "product-ad"), S=S, SFX=fx, MOOD=spec.get("mood", "calm"), CAPS=None, BRAND=False, on_hook=on_hook)
    if spec.get("hooks"): out["HOOKS"] = spec["hooks"]
    print(f"[product] {'background removed / transparent' if cut else 'photo card'} · {S.dur} s"); return out
