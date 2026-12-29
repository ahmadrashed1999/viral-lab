"""stage.py — shared engine for the smooth styles (motion graphics, paper cut-out, maps).
Native 1080x1920 (or any format), anti-aliased vector drawing with pycairo, Arabic text via PIL + raqm,
word-by-word captions with keyword highlight, keyframe tracks, transitions, film post, sound design
(reuses engines/3d/scripts/audio.py: 60+ CC0 SFX + music pad), loudness-normalised delivery under a size cap.

Episode contract (a .py file):
    STAGE = Stage(dur=28.0, fps=30)               # format "9x16" default
    CAPS  = Captions([(t0, t1, "نص مع *كلمة* مميزة"), ...])
    SFX   = [[t, "whoosh-fast-soft", {"gain": -6}], ...]   ;  MOOD = "calm" | "hijaz" | "beat" | "maqsum" | "none"
    def draw(ctx, t, S): ...                       # draw one frame into the cairo context (pure function of t)
    if __name__ == "__main__": S.cli(sys.modules[__name__])
CLI: --stills 1,5,9 | render (default; runs on several processes, VIRAL_LAB_JOBS=1 for one) | --silent | --max-mb 90 | --out DIR
"""
import os, sys, math, json, subprocess, functools, argparse, hashlib
import numpy as np, cairo, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
LAB = os.path.dirname(os.path.dirname(HERE))
AUDIO_PY = os.path.join(LAB, "engines", "3d", "scripts", "audio.py")
FORMATS = {"9x16": (1080, 1920), "1x1": (1080, 1080), "4x5": (1080, 1350), "16x9": (1920, 1080)}

# ------------------------------------------------------------------ maths / easing / tracks
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= b)
def ease_in(k): return k * k * k
def ease_out(k): return 1 - (1 - k) ** 3
def ease_io(k): return 4 * k * k * k if k < 0.5 else 1 - (-2 * k + 2) ** 3 / 2
def back(k, s=1.7): k -= 1; return k * k * ((s + 1) * k + s) + 1
def elastic(k): return 1 if k >= 1 else (0 if k <= 0 else 2 ** (-10 * k) * math.sin((k * 10 - 0.75) * 2 * math.pi / 3) + 1)
def spring(t, t0, freq=3.0, damp=5.0):
    """0 -> 1 with a natural overshoot, starting at t0."""
    if t <= t0: return 0.0
    x = t - t0; return 1 - math.exp(-damp * x) * math.cos(2 * math.pi * freq * x)
def window(t, a, b, fi=0.3, fo=0.3): return min(clamp((t - a) / fi) if fi else float(t >= a), clamp((b - t) / fo) if fo else float(t < b))
def rnd(i, salt=0):
    """Deterministic 0..1 hash (no global RNG)."""
    h = hashlib.blake2b(f"{i}:{salt}".encode(), digest_size=8).digest(); return int.from_bytes(h, "little") / 2 ** 64

class Track:
    """Keyframes [(t, value, ease?), ...] -> value(t). Values may be numbers or tuples."""
    def __init__(self, keys): self.k = sorted(keys, key=lambda x: x[0])
    def __call__(self, t):
        k = self.k
        if t <= k[0][0]: return k[0][1]
        for (t0, v0, *_), (t1, v1, *e) in zip(k, k[1:]):
            if t <= t1:
                f = (e[0] if e else ease_io)(prog(t, t0, t1))
                return tuple(lerp(a, b, f) for a, b in zip(v0, v1)) if isinstance(v0, tuple) else lerp(v0, v1, f)
        return k[-1][1]

def hexc(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def mix(c1, c2, k): return tuple(lerp(a, b, k) for a, b in zip(c1, c2))

# ------------------------------------------------------------------ brand kit (lab/brand.json defaults + ./brand.json in the workspace)
@functools.lru_cache(maxsize=1)
def brand():
    b = {}
    here = os.getcwd(); ups = [os.path.join(os.path.dirname(os.path.dirname(here)), "brand.json"), os.path.join(os.path.dirname(here), "brand.json"), os.path.join(here, "brand.json")]
    for p in [os.path.join(LAB, "lab", "brand.json")] + ups + [os.environ.get("VIRAL_LAB_BRAND", "")]:   # workspace/projects/NAME -> workspace/brand.json
        if p and os.path.exists(p):
            try:
                j = json.load(open(p, encoding="utf-8"))
                if j.get("logo") and not os.path.isabs(j["logo"]): j["logo"] = os.path.join(os.path.dirname(os.path.abspath(p)), j["logo"])
                b.update(j)
            except Exception: pass
    return b
def load_rgba(path):
    """Any image file -> premultiplied BGRA (cairo-ready), EXIF rotation applied."""
    from PIL import ImageOps
    a = np.array(ImageOps.exif_transpose(Image.open(path)).convert("RGBA")).astype(np.float32); al = a[..., 3:4] / 255
    return np.dstack([a[..., 2:3] * al, a[..., 1:2] * al, a[..., 0:1] * al, a[..., 3:4]]).astype(np.uint8)
@functools.lru_cache(maxsize=16)
def logo_surface(box_w, box_h):
    """The brand logo trimmed and fitted inside box_w x box_h (None when no logo is set)."""
    p = brand().get("logo")
    if not p or not os.path.exists(p): return None
    try: a = load_rgba(p)
    except Exception: return None
    ys, xs = np.where(a[..., 3] > 8)
    if len(ys): a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = min(box_w / a.shape[1], box_h / a.shape[0]); sz = (max(1, int(a.shape[1] * k)), max(1, int(a.shape[0] * k)))
    im = surface_from(cv2.resize(a, sz, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC))
    if brand().get("logo_plate") != "on": return im
    m = max(8, int(box_h * 0.12)); f = min((box_w - 2 * m) / sz[0], (box_h - 2 * m) / sz[1]); w, h = int(sz[0] * f) + 2 * m, int(sz[1] * f) + 2 * m; out = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(out)   # white plate for dark logos
    rrect(c, 0, 0, w, h, m * 1.4); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.translate(m, m); c.scale(f, f); c.set_source_surface(im, 0, 0); c.paint(); return out
def draw_logo(ctx, x, y, box_w, box_h, alpha=1.0, scale=1.0):
    """Brand logo centred at (x, y); returns False when there is no logo."""
    s = logo_surface(int(box_w), int(box_h))
    if s is None: return False
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale); ctx.set_source_surface(s, -s.get_width() / 2, -s.get_height() / 2); ctx.paint_with_alpha(clamp(alpha)); ctx.restore(); return True
def brand_color(key, default):
    v = brand().get(key); return hexc(v) if isinstance(v, str) and v.startswith("#") else default
def brand_watermark(ctx, S, alpha=0.75):
    """Small handle watermark (skipped when brand watermark is off or the handle is still the placeholder)."""
    b = brand(); h = b.get("handle", "")
    if b.get("watermark", "on") == "off": return
    pos = b.get("watermark_pos", "top-left"); lg = logo_surface(190, 92) if b.get("logo_use", "both") in ("both", "watermark") else None
    if lg is not None:
        w = lg.get_width(); draw_logo(ctx, 60 + w / 2 if "left" in pos else S.W - 150 - w / 2, 128 if "top" in pos else S.H - 330, 190, 92, 0.95); return
    if not h or h == "@your.handle": return
    w, hh = text_size(h, 30, "Cairo-700")
    x = 60 + w / 2 if "left" in pos else S.W - 150 - w / 2; y = 118 if "top" in pos else S.H - 330
    draw_text(ctx, h, x, y, 30, (1, 1, 1, 1), "Cairo-700", alpha=alpha, stroke=3, stroke_color=(0, 0, 0, 0.6))
def brand_outro(ctx, S, t, t0, dur=2.5):
    """Branded end card strip: outro line + handle (call from an episode's ui() at the end)."""
    k = ease_out(clamp((t - t0) / 0.4)) * window(t, t0, t0 + dur, 0.0, 0.3)
    if k <= 0: return
    b = brand(); acc = brand_color("accent", hexc("#ffd23f")); y = S.H * 0.62 + (1 - k) * 160
    rrect(ctx, 140, y - 80, S.W - 280, 160, 80); ctx.set_source_rgba(acc[0], acc[1], acc[2], k); ctx.fill()
    draw_text(ctx, b.get("outro", "تابع للمزيد"), S.W / 2, y - 18, 64, (0.06, 0.06, 0.08, 1), b.get("title_font", "Cairo-900"), alpha=k)
    if b.get("logo_use", "both") in ("both", "outro"): draw_logo(ctx, S.W / 2, y - 250, 380, 240, k)
    if b.get("handle") and b.get("handle") != "@your.handle": draw_text(ctx, b["handle"], S.W / 2, y + 42, 36, (0.06, 0.06, 0.08, 0.85), "Cairo-700", alpha=k)

# ------------------------------------------------------------------ text (Arabic-correct, anti-aliased)
@functools.lru_cache(maxsize=64)
def _font(name, size): return ImageFont.truetype(os.path.join(FONTS, f"{name}.ttf"), size)

def _is_ar(s): return any("\u0600" <= ch <= "\u06ff" for ch in s)

@functools.lru_cache(maxsize=2048)
def text_rgba(s, size, color=(1, 1, 1, 1), font="Cairo-900", stroke=0, stroke_color=(0, 0, 0, 1), shadow=0):
    """Shaped text -> premultiplied BGRA numpy (cairo-ready). Cached."""
    f = _font(font, size); kw = dict(direction="rtl", language="ar") if _is_ar(s) else {}
    pad = stroke + shadow + 8
    l, t_, r, b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), s, font=f, stroke_width=stroke, **kw)
    w, h = r - l + 2 * pad, b - t_ + 2 * pad
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    c255 = tuple(int(v * 255) for v in color); s255 = tuple(int(v * 255) for v in stroke_color)
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((pad - l + shadow, pad - t_ + shadow), s, font=f, fill=(0, 0, 0, 150), stroke_width=stroke, **kw)
        img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img); d.text((pad - l, pad - t_), s, font=f, fill=c255, stroke_width=stroke, stroke_fill=s255, **kw)
    a = np.array(img).astype(np.float32); al = a[..., 3:4] / 255
    bgra = np.dstack([a[..., 2:3] * al, a[..., 1:2] * al, a[..., 0:1] * al, a[..., 3:4]]).astype(np.uint8)
    return np.ascontiguousarray(bgra)

def surface_from(bgra):
    """numpy BGRA (premultiplied) -> cairo surface; pycairo keeps the array alive exactly as long as the surface."""
    bgra = np.ascontiguousarray(bgra); h, w = bgra.shape[:2]; s = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, w, h, w * 4)
    return s

@functools.lru_cache(maxsize=2048)
def text_surface(s, size, color=(1, 1, 1, 1), font="Cairo-900", stroke=0, stroke_color=(0, 0, 0, 1), shadow=0):
    return surface_from(text_rgba(s, size, color, font, stroke, stroke_color, shadow))

def draw_text(ctx, s, x, y, size, color=(1, 1, 1, 1), font="Cairo-900", anchor="c", alpha=1.0, scale=1.0, stroke=0, stroke_color=(0, 0, 0, 1), shadow=0, rot=0.0):
    """Draw text centred (anchor 'c'), right-aligned ('r') or left-aligned ('l') at (x, y=middle)."""
    if alpha <= 0.002 or abs(scale) < 1e-3: return (0, 0)
    srf = text_surface(s, size, tuple(color), font, stroke, tuple(stroke_color), shadow); w, h = srf.get_width(), srf.get_height()
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale)
    ox = {"c": -w / 2, "r": -w, "l": 0}[anchor]; ctx.set_source_surface(srf, ox, -h / 2); ctx.paint_with_alpha(alpha); ctx.restore()
    return (w * scale, h * scale)
def text_size(s, size, font="Cairo-900", stroke=0):
    a = text_rgba(s, size, (1, 1, 1, 1), font, stroke); return a.shape[1], a.shape[0]

@functools.lru_cache(maxsize=8192)
def _mid(s, size, font):
    kw = dict(direction="rtl", language="ar") if _is_ar(s) else {}; b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), s, font=_font(font, size), **kw); return (b[1] + b[3]) / 2
def base_shift(word, line, size, font="Cairo-900"):
    """draw_text centres each word on its own ink; add this to y so all words of a line share one baseline."""
    return _mid(word, size, font) - _mid(line, size, font)

def wrap_words(words, size, max_w, font="Cairo-900", stroke=0):
    lines, cur = [], []
    for w in words:
        cand = cur + [w]
        if cur and text_size(" ".join(x.strip("*") for x in cand), size, font, stroke)[0] + 0.3 * size * len(cand) > max_w: lines.append(cur); cur = [w]
        else: cur = cand
    if cur: lines.append(cur)
    return lines

# ------------------------------------------------------------------ captions (word-by-word pop, keyword highlight)
class Captions:
    """items: [(t0, t1, text)] ; words wrapped in *stars* get the highlight style (spans allowed).
    style: 'pop' (each word pops in with a spring), 'karaoke' (all words shown, active word lights up), 'clean' (fade)."""
    def __init__(self, items, size=74, y=0.70, max_w=860, style="pop", font=None, color=(1, 1, 1, 1),
                 hi=None, hi_text=(0.07, 0.06, 0.1, 1), stroke=7, box=True, stagger=0.075):
        font = font or brand().get("caption_font", "Cairo-900"); hi = hi or brand_color("accent", (1.0, 0.82, 0.18, 1))
        self.items = items; self.size, self.y, self.max_w, self.style, self.font = size, y, max_w, style, font
        self.color, self.hi, self.hi_text, self.stroke, self.box, self.stagger = color, hi, hi_text, stroke, box, stagger
        self.parsed = [(t0, t1, self._mark(tx)) for t0, t1, tx in items]
        for a, b in zip(items, items[1:]): assert a[1] <= b[0] + 1e-6, f"captions overlap at {b[0]}"
    def set_text(self, i, text):
        """Swap the text of caption i (used by hook A/B tests)."""
        t0, t1, _ = self.items[i]; self.items[i] = (t0, t1, text); self.parsed[i] = (t0, t1, self._mark(text))
    @staticmethod
    def _mark(s):
        out, on = [], False
        for w in s.split():
            n = w.count("*"); core = w.replace("*", ""); hl = on or n > 0
            if n % 2: on = not on
            out.append((core, hl))
        return out
    def now(self, t):
        for t0, t1, words in self.parsed:
            if t0 <= t < t1: return t0, t1, words
        return None
    def draw(self, ctx, t, S):
        cur = self.now(t)
        if not cur: return
        t0, t1, words = cur; W, H = S.W, S.H; sz = self.size
        lines = wrap_words([w for w, _ in words], sz, self.max_w, self.font, self.stroke)
        idx = 0; padw = 2 * (self.stroke + 8); gap = sz * 0.24 - padw; lh = sz * 1.34
        y0 = H * self.y - (len(lines) - 1) * lh / 2; out = window(t, t0, t1, 0.0, 0.18)
        for li, line in enumerate(lines):
            ws = [text_size(w, sz, self.font, self.stroke) for w in line]; tot = sum(w for w, h in ws) + gap * (len(line) - 1)
            x = W / 2 + tot / 2                                     # RTL: first word on the right
            for wi, w in enumerate(line):
                ww = ws[wi][0]; _, hl = words[idx]; k = idx * self.stagger
                if self.style == "pop": a = clamp((t - t0 - k) / 0.12); sc = 0.55 + 0.45 * back(clamp((t - t0 - k) / 0.22)) if a > 0 else 0
                elif self.style == "karaoke": a = 1.0; sc = 1.0 + 0.08 * (t0 + k <= t < t0 + k + 0.35)
                else: a = clamp((t - t0) / 0.2); sc = 1.0
                cx = x - ww / 2; cy = y0 + li * lh; a *= out; by = cy + base_shift(w, " ".join(line), sz, self.font)
                if a > 0:
                    if hl and self.box:
                        bw, bh = ww - padw + sz * 0.34, sz * 1.12
                        ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc); ctx.rotate(-0.03)
                        rrect(ctx, -bw / 2, -bh / 2 + sz * 0.04, bw, bh, sz * 0.18); ctx.set_source_rgba(*self.hi[:3], a); ctx.fill(); ctx.restore()
                        draw_text(ctx, w, cx, by, sz, self.hi_text, self.font, alpha=a, scale=sc)
                    else:
                        draw_text(ctx, w, cx, by, sz, self.hi if (hl and not self.box) else self.color, self.font, alpha=a, scale=sc, stroke=self.stroke, stroke_color=(0.03, 0.03, 0.06, 1))
                x -= ww + gap; idx += 1

# ------------------------------------------------------------------ drawing helpers
def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2); ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()
def fill(ctx, col): ctx.set_source_rgba(*col); ctx.fill()
def vgrad(ctx, W, H, stops):
    g = cairo.LinearGradient(0, 0, 0, H)
    for o, c in stops: g.add_color_stop_rgba(o, *c)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
def radial(ctx, x, y, r, col, a0=1.0):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, col[0], col[1], col[2], a0); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
def glow(ctx, x, y, r, col, a=0.6):
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); radial(ctx, x, y, r, col, a); ctx.restore()
def soft_shadow(ctx, path_fn, dx=0, dy=14, a=0.28, layers=6, spread=3.0):
    """Cheap soft shadow: draw the path several times, growing and fading (no blur pass)."""
    for i in range(layers, 0, -1):
        ctx.save(); ctx.translate(dx, dy); path_fn(ctx, i * spread); ctx.set_source_rgba(0, 0, 0, a / layers); ctx.fill(); ctx.restore()
def stroke(ctx, col, w, cap=cairo.LINE_CAP_ROUND, join=cairo.LINE_JOIN_ROUND):
    ctx.set_source_rgba(*col); ctx.set_line_width(w); ctx.set_line_cap(cap); ctx.set_line_join(join); ctx.stroke()
def polyline_partial(ctx, pts, k):
    """Path along pts up to fraction k of its length; returns the head point."""
    if len(pts) < 2: return pts[0]
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; L = sum(seg) * clamp(k); ctx.move_to(*pts[0]); acc = 0
    for (a, b), s in zip(zip(pts, pts[1:]), seg):
        if acc + s >= L:
            f = (L - acc) / s if s else 0; p = (lerp(a[0], b[0], f), lerp(a[1], b[1], f)); ctx.line_to(*p); return p
        ctx.line_to(*b); acc += s
    return pts[-1]

# ------------------------------------------------------------------ transitions (on finished frames, BGRA numpy)
def tr_whip(a, b, k, direction=1):
    """Whip-pan: A slides out with motion blur, B slides in."""
    H, W = a.shape[:2]; e = ease_io(k); off = int(W * e) * direction
    out = np.zeros_like(a); src = a if e < 0.5 else b
    if e < 0.5: out = np.roll(a, off, 1)
    else: out = np.roll(b, off - W * direction, 1)
    blur = int(1 + 90 * math.sin(math.pi * e))
    if blur > 2: out = cv2.blur(out, (blur, 1))
    return out
def tr_zoom(a, b, k):
    """Zoom-through: A scales up and fades into B scaling down from 1.25."""
    H, W = a.shape[:2]; e = ease_io(k)
    def sc(img, s):
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s); return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    A = sc(a, 1 + 0.6 * e); B = sc(b, 1.25 - 0.25 * e); return cv2.addWeighted(A, 1 - e, B, e, 0)
def tr_circle(a, b, k, cx=0.5, cy=0.5):
    H, W = a.shape[:2]; r = math.hypot(W, H) * ease_io(k); m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(W * cx), int(H * cy)), int(r), 255, -1, cv2.LINE_AA)
    m = (m.astype(np.float32) / 255)[..., None]; return (a * (1 - m) + b * m).astype(np.uint8)
def tr_fade(a, b, k): k = ease_io(k); return cv2.addWeighted(a, 1 - k, b, k, 0)
def tr_flash(a, b, k):
    e = math.sin(math.pi * k); base = a if k < 0.5 else b; return cv2.addWeighted(base, 1 - e * 0.9, np.full_like(base, 255), e * 0.9, 0)
TRANSITIONS = {"fade": tr_fade, "whip": tr_whip, "zoom": tr_zoom, "circle": tr_circle, "flash": tr_flash}

# ------------------------------------------------------------------ stage
class Stage:
    def __init__(self, dur, fps=30, fmt="9x16", grain=0.035, vignette=0.35, seed=1):
        self.dur, self.fps, self.fmt = dur, fps, fmt; self.W, self.H = FORMATS[fmt]
        self.grain, self.vig = grain, vignette
        rng = np.random.default_rng(seed)
        self._grain = [rng.normal(0, 255 * grain, (self.H // 2, self.W // 2)).astype(np.float32) for _ in range(6)] if grain else None
        yy, xx = np.mgrid[0:self.H, 0:self.W]; d = np.hypot((xx - self.W / 2) / (self.W / 2), (yy - self.H / 2) / (self.H / 2))
        self._vig = (1 - vignette * np.clip(d - 0.55, 0, 1) ** 1.4).astype(np.float32)[..., None] if vignette else None
        self._vig4 = np.repeat(self._vig, 4, 2) if vignette else None
        self.scenes = []        # optional: [(t0, t1, draw_fn)] with transitions between
        self.transitions = {}   # boundary_time -> (name, duration)
    # safe zones for Reels/TikTok/Shorts UI (right button column, bottom caption/handle area)
    @property
    def safe(self): return dict(left=60, right=self.W - 150, top=150, bottom=self.H - 380)

    def render_frame(self, ep, t):
        if self.scenes:
            i = next((k for k, (a, b, _) in enumerate(self.scenes) if a <= t < b), len(self.scenes) - 1)
            a, b, fn = self.scenes[i]; img = self._draw(ep, fn, t)
            for bt, (name, d) in self.transitions.items():
                if bt - d / 2 <= t < bt + d / 2:
                    j = next(k for k, (a2, b2, _) in enumerate(self.scenes) if abs(a2 - bt) < 1e-6)
                    A = self._draw(ep, self.scenes[j - 1][2], t); B = self._draw(ep, self.scenes[j][2], t)
                    img = TRANSITIONS[name](A, B, prog(t, bt - d / 2, bt + d / 2))
        else:
            img = self._draw(ep, ep.draw, t)
        img = self._overlay(ep, img, t)
        return self._post(img, t)
    def _draw(self, ep, fn, t):
        srf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W, self.H); ctx = cairo.Context(srf)
        ctx.set_antialias(cairo.ANTIALIAS_BEST); fn(ctx, t, self); srf.flush()
        return np.ndarray((self.H, self.W, 4), np.uint8, srf.get_data()).copy()
    def _overlay(self, ep, img, t):
        """Captions / screen UI drawn above transitions (never cut by a whip)."""
        srf = cairo.ImageSurface.create_for_data(memoryview(img), cairo.FORMAT_ARGB32, self.W, self.H, self.W * 4); ctx = cairo.Context(srf)
        if hasattr(ep, "ui"): ep.ui(ctx, t, self)
        if hasattr(ep, "CAPS") and ep.CAPS: ep.CAPS.draw(ctx, t, self)
        if getattr(ep, "BRAND", True): brand_watermark(ctx, self)
        srf.flush(); return img
    def _post(self, img, t):
        f = cv2.multiply(img, self._vig4, dtype=cv2.CV_32F) if self._vig is not None else img.astype(np.float32)
        if self._grain is not None:
            g = cv2.resize(self._grain[int(round(t * self.fps)) % len(self._grain)], (self.W, self.H), interpolation=cv2.INTER_NEAREST); f = cv2.add(f, cv2.merge([g, g, g, g]))
        img = np.clip(f, 0, 255, out=f).astype(np.uint8); img[..., 3] = 255; return img

    # -------------------------------------------------------------- CLI: stills / render / deliver
    def cli(self, ep):
        ap = argparse.ArgumentParser(); ap.add_argument("--stills", default=""); ap.add_argument("--silent", action="store_true")
        ap.add_argument("--max-mb", type=float, default=90.0); ap.add_argument("--out", default="out"); ap.add_argument("--fmt", default=None)
        ap.add_argument("--range", default=""); ap.add_argument("--hook", type=int, default=None, help="use HOOKS[i] as the first caption (A/B tests)")
        ap.add_argument("--dur", type=float, default=None, help="render only the first N seconds"); ap.add_argument("--part", default="", help=argparse.SUPPRESS); a = ap.parse_args()
        name = getattr(ep, "NAME", "video"); os.makedirs(a.out, exist_ok=True)
        if a.hook is not None:
            hooks = getattr(ep, "HOOKS", None)
            if not hooks: sys.exit("this episode has no HOOKS list: add HOOKS = ['hook A', 'hook B', 'hook C'] (first caption variants)")
            if getattr(ep, "CAPS", None): ep.CAPS.set_text(0, hooks[a.hook])
            elif not hasattr(ep, "on_hook"): sys.exit("no captions to swap: define on_hook(i) in the episode (e.g. kinetic: change the first phrase)")
            name += "_hook" + "ABCDEFG"[a.hook]
            if hasattr(ep, "on_hook"): ep.on_hook(a.hook)                      # optional: change the hook visuals too
        if a.dur: self.dur = min(self.dur, a.dur)
        cv = os.path.join(os.getcwd(), "captions_voice.json")          # written by `lab.py voice-sync`: captions follow the real voice
        if os.path.exists(cv) and getattr(ep, "CAPS", None) and a.hook is None:
            V = json.load(open(cv, encoding="utf-8")); caps = V["captions"]
            if len(caps) == len(ep.CAPS.items):
                for i, (t0, t1, txt) in enumerate(caps): ep.CAPS.items[i] = (t0, t1, ep.CAPS.items[i][2]); ep.CAPS.parsed[i] = (t0, t1, ep.CAPS.parsed[i][2])
                if os.path.exists(V.get("voice", "")): ep.VOICE = V["voice"]
                print(f"[voice] captions synced to {os.path.basename(V.get('voice', ''))}")
        if a.stills:
            for s in a.stills.split(","):
                t = float(s); fr = self.render_frame(ep, t)
                Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGRA2RGB)).save(os.path.join(a.out, f"still_{t:05.2f}.png"))
            print("stills in", a.out); return
        if a.part: i, n = map(int, a.part.split("/")); cv2.setNumThreads(2); self._frames(ep, os.path.join(a.out, name) + f"_part{i}", i, n); return
        self.render(ep, os.path.join(a.out, name), silent=a.silent or getattr(ep, "MOOD", "calm") == "silent", max_mb=a.max_mb)

    def _frames(self, ep, out, i=0, n=1):
        """Draw frames of part i of n into out.mp4 (lossless-ish master); saves the contact thumbnails and frame hashes beside it."""
        NF = int(round(self.dur * self.fps)); f0, f1 = NF * i // n, NF * (i + 1) // n
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{self.W}x{self.H}", "-r", str(self.fps),
                              "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", *(["-threads", "2"] if n > 1 else []), out + ".mp4"], stdin=subprocess.PIPE)
        sheet = []; hs = []
        for j in range(f0, f1):
            fr = self.render_frame(ep, j / self.fps); hs.append(hashlib.md5(fr.tobytes()).hexdigest()); p.stdin.write(fr.tobytes())
            if j % self.fps == 0: sheet.append(cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGRA2RGB), (self.W // 6, self.H // 6), interpolation=cv2.INTER_AREA))
            if n == 1 and j % (self.fps * 2) == 0: print(f"\r frame {j}/{NF}", end="", file=sys.stderr, flush=True)
        p.stdin.close()
        if p.wait(): sys.exit("ffmpeg could not write the frames")
        np.savez(out + ".npz", sheet=np.array(sheet, np.uint8).reshape(-1, self.H // 6, self.W // 6, 3), hs=np.array(hs))
    def _parallel(self, ep, base, master, NF):
        """Every frame is a pure function of t, so long renders run as several processes and the parts are joined. VIRAL_LAB_JOBS=1 turns it off."""
        n = int(os.environ.get("VIRAL_LAB_JOBS") or min(6, max(1, (os.cpu_count() or 2) // 2))); n = n if NF >= 150 else 1; outs = [f"{base}_part{i}" for i in range(n)]
        if n == 1: self._frames(ep, outs[0]); os.replace(outs[0] + ".mp4", master)
        else:
            print(f" {NF} frames on {n} processes…", file=sys.stderr, flush=True); ps = [subprocess.Popen([sys.executable, *sys.argv, "--part", f"{i}/{n}"], stdout=subprocess.DEVNULL) for i in range(n)]
            if any([p.wait() for p in ps]): sys.exit("a render process stopped (its error is above); try VIRAL_LAB_JOBS=1 if the computer is short of memory")
            lst = base + "_parts.txt"; open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.basename(o)}.mp4'\n" for o in outs))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", master], check=True); os.remove(lst); [os.remove(o + ".mp4") for o in outs]
        Z = [np.load(o + ".npz") for o in outs]; sheet = [im for z in Z for im in z["sheet"]]; hs = [h for z in Z for h in z["hs"]]; [z.close() for z in Z]; [os.remove(o + ".npz") for o in outs]
        return sheet, sum(a == b for a, b in zip(hs, hs[1:]))
    def render(self, ep, base, silent=False, max_mb=90.0):
        master = base + "_master.mp4"; NF = int(round(self.dur * self.fps)); sheet, dups = self._parallel(ep, base, master, NF)
        cols = 8; rows = math.ceil(len(sheet) / cols); h, w = sheet[0].shape[:2]
        g = np.full((rows * (h + 6) + 6, cols * (w + 6) + 6, 3), 24, np.uint8)
        for k, im in enumerate(sheet): y, x = 6 + (k // cols) * (h + 6), 6 + (k % cols) * (w + 6); g[y:y + h, x:x + w] = im
        Image.fromarray(g).save(base + "_contact.png")
        audio = None
        if not silent:
            ev = base + "_sfx.json"; json.dump(getattr(ep, "SFX", []), open(ev, "w")); audio = base + "_mix.wav"
            cmd = [sys.executable, AUDIO_PY, audio, str(self.dur), ev, "--mood", getattr(ep, "MOOD", "calm")]
            if getattr(ep, "MUSIC", None): cmd += ["--music", ep.MUSIC]
            subprocess.run(cmd, check=True)
            voice = getattr(ep, "VOICE", None)                         # optional voice-over (one file, timed to captions)
            if voice and os.path.exists(voice):
                vm = base + "_mixv.wav"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio, "-i", voice, "-filter_complex",
                                "[1:a]asplit[v1][v2];[0:a][v1]sidechaincompress=threshold=0.05:ratio=6:release=300[bed];[bed][v2]amix=inputs=2:normalize=0", vm], check=True)
                audio = vm
        out = base + ".mp4"; crf = 20
        while True:
            cmd = ["ffmpeg", "-v", "error", "-y", "-i", master]
            if audio: cmd += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest"]
            else: cmd += ["-an"]
            cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
            subprocess.run(cmd, check=True); mb = os.path.getsize(out) / 1e6
            if mb < max_mb or crf >= 36: break
            crf += 2
        light = base + "-light.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-preset", "veryfast", "-crf", "25", "-maxrate", "8M", "-bufsize", "16M",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", light], check=True)
        info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration,size", "-of", "json", out], capture_output=True, text=True).stdout
        j = json.loads(info); v = [s for s in j["streams"] if s["codec_type"] == "video"][0]; has_a = any(s["codec_type"] == "audio" for s in j["streams"])
        line = f"{os.path.abspath(out)} | {v['width']}x{v['height']} | {v['r_frame_rate'].split('/')[0]} fps | {float(j['format']['duration']):.1f} s | {mb:.1f} MB | audio: {'yes' if has_a else 'no'} | dup frames: {dups}"
        open(base + "_report.txt", "w").write(line + "\n"); print(line)
