"""kinetic.py — kinetic typography: the words ARE the video.

Phrases sit in a big virtual world at different positions / angles. The camera flies from one phrase to the next
(pan + rotate + zoom with a whip), words enter with punchy animations, backgrounds flip colour on the beat.

    K = Kinetic(theme="bold")
    K.phrase(t0, t1, [("ليش", 120, "slam"), ("بتنسى", 190, "rise", "hi"), ("ليش دخلت؟", 110, "slide")], rot=0, bg="#111")
    def draw(ctx, t, S): K.draw(ctx, t, S)
Word tuple: (text, size, style, color_key?)  styles: slam | rise | slide | pop | stretch | type (word by word) | glitch
color_key: "fg" (default) | "hi" | "hi2" | "mute" | "box" (text on a highlight box)
Extras: burst(ctx,x,y,t,t0,col), shock_ring(...), stripes background, kinetic_bg(ctx,S,t,colors,beats)."""
import math
import cairo
from stage import *

THEMES = {
    "bold":   dict(bgs=["#0e0e12", "#ffd23f", "#ff3d6e", "#0e0e12"], fg="#ffffff", fg_on_light="#0e0e12", hi="#ffd23f", hi2="#ff3d6e", mute="#8a8f98", font="Cairo-900"),
    "clean":  dict(bgs=["#f6f4ef", "#f6f4ef", "#111111", "#f6f4ef"], fg="#111111", fg_on_light="#111111", hi="#ff5a1f", hi2="#1f5fd1", mute="#9a9a9a", font="Tajawal-900"),
    "neon":   dict(bgs=["#06010f", "#140431", "#06010f", "#0a1a2e"], fg="#f2f2ff", fg_on_light="#06010f", hi="#00f0ff", hi2="#ff2bd6", mute="#6c6c9a", font="Lalezar-400"),
    "luxe":   dict(bgs=["#0b0b0b", "#151210", "#0b0b0b", "#1a1612"], fg="#f4ead5", fg_on_light="#0b0b0b", hi="#d4af37", hi2="#c0392b", mute="#7d7468", font="Amiri-700"),
}
def _lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

class Kinetic:
    def __init__(self, theme="bold", gap=0.24, whip=0.42, line_gap=1.08):
        self.th = THEMES[theme] if isinstance(theme, str) else theme; self.phrases = []; self.whip = whip; self.line_gap = line_gap; self.gap = gap
    def phrase(self, t0, t1, words, rot=0.0, bg=None, pos=None, zoom=1.3, stagger=0.22, align="c", font=None, shake=True):
        """words: list of word tuples; each tuple is one LINE (use '|' inside text to stack several lines from one tuple)."""
        i = len(self.phrases)
        if pos is None:                                                     # zig-zag through the world
            pos = ((i % 2) * 760 - 380 * (i % 3 == 2), i * 820)
        bgc = hexc(bg) if isinstance(bg, str) else (bg or hexc(self.th["bgs"][i % len(self.th["bgs"])]))
        lines = []
        for w in words:
            text, size, style = w[0], w[1], w[2] if len(w) > 2 else "pop"; ck = w[3] if len(w) > 3 else "fg"
            for part in text.split("|"): lines.append((part, size, style, ck))
        maxw = max(text_size(l[0], l[1], font or self.th["font"])[0] for l in lines)
        zoom = min(zoom, 930.0 / max(maxw, 1))                               # auto-fit: widest line <= 930 px on screen
        self.phrases.append(dict(t0=t0, t1=t1, lines=lines, rot=rot, bg=bgc, pos=pos, zoom=zoom, stagger=stagger, align=align, font=font or self.th["font"], shake=shake))
        return self
    # ---------------------------------------------------------- camera
    def _cam(self, t):
        P = self.phrases
        if not P: return (0, 0, 0, 1)
        for a, b in zip(P, P[1:]):
            if a["t1"] - self.whip / 2 <= t < b["t0"] + self.whip / 2 and b["t0"] - a["t1"] < 2.0:
                u = ease_io(prog(t, a["t1"] - self.whip / 2, b["t0"] + self.whip / 2))
                z = lerp(a["zoom"], b["zoom"], u) * (1 - 0.18 * math.sin(math.pi * u))      # pull back mid-flight
                return (lerp(a["pos"][0], b["pos"][0], u), lerp(a["pos"][1], b["pos"][1], u), lerp(a["rot"], b["rot"], u), z)
        cur = next((p for p in P if p["t0"] - 1e-6 <= t < p["t1"] + 1e-6), None)
        if cur is None: cur = min(P, key=lambda p: min(abs(t - p["t0"]), abs(t - p["t1"])))
        drift = 1 + 0.035 * prog(t, cur["t0"], cur["t1"])                                    # slow push-in while reading
        return (cur["pos"][0], cur["pos"][1], cur["rot"], cur["zoom"] * drift)
    def _bg(self, t):
        P = self.phrases
        for a, b in zip(P, P[1:]):
            if a["t1"] - self.whip / 2 <= t < b["t0"] + self.whip / 2:
                u = prog(t, a["t1"] - self.whip * 0.1, a["t1"] + self.whip * 0.25); return mix(a["bg"], b["bg"], u)
        cur = next((p for p in P if p["t0"] <= t < p["t1"]), P[-1] if t >= P[-1]["t1"] else P[0]); return cur["bg"]
    # ---------------------------------------------------------- words
    def _word(self, ctx, s, x, y, size, style, col, t, t0, font, box_col, on_light):
        k = clamp((t - t0) / 0.32)
        if k <= 0: return
        sc, dx, dy, a, rot, sx = 1.0, 0.0, 0.0, 1.0, 0.0, 1.0
        if style == "slam": sc = lerp(2.6, 1.0, ease_out(clamp((t - t0) / 0.16))) + 0.06 * math.exp(-(t - t0 - 0.16) * 14) * math.sin((t - t0) * 60) * (t > t0 + 0.16); a = clamp((t - t0) / 0.06)
        elif style == "rise": dy = size * 0.9 * (1 - ease_out(k)); a = clamp(k * 3)
        elif style == "slide": dx = -900 * (1 - ease_out(k)); a = clamp(k * 3); sx = 1 + 0.6 * (1 - ease_out(k))
        elif style == "stretch": sx = lerp(0.05, 1.0, back(k)); a = clamp(k * 4)
        elif style == "glitch":
            a = 1.0 if (t - t0) > 0.2 or int((t - t0) * 40) % 2 == 0 else 0.0; dx = (rnd(int(t * 30), 7) - 0.5) * 30 * (1 - k)
        else: sc = 0.5 + 0.5 * back(clamp((t - t0) / 0.22)); a = clamp((t - t0) / 0.1)        # pop
        if box_col:
            w, h = text_size(s, size, font)
            ctx.save(); ctx.translate(x + dx, y + dy); ctx.scale(sc * sx * ease_out(clamp((t - t0) / 0.2)), sc); rrect(ctx, -w / 2 - size * 0.12, -size * 0.62, w + size * 0.24, size * 1.24, size * 0.16)
            ctx.set_source_rgba(box_col[0], box_col[1], box_col[2], a); ctx.fill(); ctx.restore()
        ctx.save(); ctx.translate(x + dx, y + dy); ctx.rotate(rot); ctx.scale(sx, 1)
        if style == "glitch" and (t - t0) < 0.5:
            draw_text(ctx, s, 6, 0, size, (1, 0.1, 0.4, 0.7 * a), font, scale=sc); draw_text(ctx, s, -6, 0, size, (0.1, 0.9, 1, 0.7 * a), font, scale=sc)
        draw_text(ctx, s, 0, 0, size, col, font, alpha=a, scale=sc)
        ctx.restore()
    def draw(self, ctx, t, S, extra=None):
        bg = self._bg(t); ctx.rectangle(0, 0, S.W, S.H); ctx.set_source_rgba(*bg); ctx.fill()
        on_light = _lum(bg) > 0.55
        shake = 0.0
        for p in self.phrases:                                               # impact shake after slams
            for li, (s, size, style, ck) in enumerate(p["lines"]):
                if style == "slam" and p["shake"]:
                    tt = t - (p["t0"] + li * p["stagger"] + 0.16)
                    if 0 < tt < 0.4: shake += 14 * math.exp(-tt * 10) * math.sin(tt * 70)
        flying = any(a["t1"] - self.whip / 2 <= t < b["t0"] + self.whip / 2 for a, b in zip(self.phrases, self.phrases[1:]))
        taps = [0.0, 0.011, 0.022, 0.033] if flying else [0.0]             # motion blur during camera flights
        for tap in taps:
            if len(taps) > 1: ctx.push_group()
            self._world(ctx, t, S, t - tap, shake, extra)
            if len(taps) > 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(1.0 / len(taps) * (1.6 if tap == 0 else 0.8))
    def _world(self, ctx, t, S, tc, shake, extra):
        cx, cy, rot, z = self._cam(tc)
        ctx.save(); ctx.translate(S.W / 2 + shake, S.H * 0.45 + shake * 0.6); ctx.scale(z, z); ctx.rotate(-rot); ctx.translate(-cx, -cy)
        for p in self.phrases:
            fade = 1 - prog(t, p["t1"] + 0.25, p["t1"] + 0.9)
            if t < p["t0"] - 0.05 or fade <= 0: continue
            ctx.push_group(); ctx.save(); ctx.translate(*p["pos"]); ctx.rotate(p["rot"])
            hs = [size * self.line_gap for _, size, _, _ in p["lines"]]; y = -sum(hs) / 2
            for li, (s, size, style, ck) in enumerate(p["lines"]):
                y += hs[li] / 2
                bg_is_light = _lum(p["bg"]) > 0.55
                fg = hexc(self.th["fg_on_light"] if bg_is_light else self.th["fg"])
                box = None
                if ck == "box": box = hexc(self.th["hi"]); col = hexc(self.th["fg_on_light"])
                elif ck in ("hi", "hi2", "mute"):
                    col = hexc(self.th[ck])
                    if bg_is_light and _lum(col) > 0.6: col = hexc(self.th["hi2"])
                else: col = fg
                t0 = p["t0"] + li * p["stagger"]
                if style == "type":                                         # word by word inside the line
                    ws = s.split(" "); sizes = [text_size(w, size, p["font"])[0] for w in ws]; gap = size * 0.28; tot = sum(sizes) + gap * (len(ws) - 1); xx = tot / 2
                    for wi, w in enumerate(ws):
                        self._word(ctx, w, xx - sizes[wi] / 2, y, size, "pop", col, t, t0 + wi * 0.12, p["font"], box, bg_is_light); xx -= sizes[wi] + gap
                else:
                    self._word(ctx, s, 0, y, size, style, col, t, t0, p["font"], box, bg_is_light)
                    if style == "slam":
                        ring = hexc(self.th["hi"]) if not bg_is_light else hexc(self.th["hi2"])
                        shock_ring(ctx, 0, y, t, t0 + 0.14, ring, r1=size * 3.2, dur=0.45, width=size * 0.08)
                y += hs[li] / 2
            ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(fade)
        if extra: extra(ctx, t)
        ctx.restore()

    def sfx(self, gain=-6):
        """Sound events matched to the animation: whoosh on every camera flight, hit on slams, pops on the rest."""
        ev = []; P = self.phrases
        for a, b in zip(P, P[1:]): ev.append([a["t1"], "whoosh-fast-soft", {"gain": gain - 2}])
        for p in P:
            for li, (s, size, style, ck) in enumerate(p["lines"]):
                t0 = p["t0"] + li * p["stagger"]
                if style == "slam": ev.append([t0 + 0.15, "boom-hit-soft" if size < 170 else "boom-hit-medium", {"gain": gain}])
                elif style == "type": ev += [[t0 + i * 0.12, "click-tap-medium", {"gain": gain - 8}] for i in range(len(s.split(" ")))]
                elif style in ("pop", "stretch"): ev.append([t0, "pop-small-in", {"gain": gain - 4}])
                elif style in ("rise", "slide"): ev.append([t0, "whoosh-medium-soft", {"gain": gain - 8}])
                elif style == "glitch": ev.append([t0, "digital-scan-clear", {"gain": gain - 6}])
        return ev

# ------------------------------------------------------------------ accents
def burst(ctx, x, y, t, t0, col, n=14, r0=60, r1=320, dur=0.45, width=10):
    """Radial line burst (impact)."""
    k = (t - t0) / dur
    if not 0 <= k <= 1: return
    for i in range(n):
        a = i * 2 * math.pi / n + 0.2; ra = r0 + (r1 - r0) * ease_out(k); rb = ra + (r1 - r0) * 0.25 * (1 - k)
        ctx.move_to(x + ra * math.cos(a), y + ra * math.sin(a)); ctx.line_to(x + rb * math.cos(a), y + rb * math.sin(a))
    stroke(ctx, (col[0], col[1], col[2], 1 - k), width * (1 - k * 0.6))

def shock_ring(ctx, x, y, t, t0, col, r1=600, dur=0.5, width=14):
    k = (t - t0) / dur
    if not 0 <= k <= 1: return
    ctx.arc(x, y, r1 * ease_out(k), 0, 2 * math.pi); stroke(ctx, (col[0], col[1], col[2], (1 - k) * 0.9), width * (1 - k) + 1)

def stripes(ctx, S, t, col, alpha=0.08, w=80, speed=60, angle=-0.5):
    ctx.save(); ctx.translate(S.W / 2, S.H / 2); ctx.rotate(angle); off = (t * speed) % (2 * w)
    for i in range(-30, 30): ctx.rectangle(i * 2 * w + off - S.H, -S.H * 1.5, w, S.H * 3)
    ctx.set_source_rgba(col[0], col[1], col[2], alpha); ctx.fill(); ctx.restore()

def underline_swipe(ctx, x, y, w, t, t0, col, h=18, dur=0.3):
    """RTL swipe underline under a word (world coords)."""
    k = ease_out(clamp((t - t0) / dur))
    if k <= 0: return
    rrect(ctx, x + w / 2 - w * k, y, w * k, h, h / 2); ctx.set_source_rgba(*col); ctx.fill()
