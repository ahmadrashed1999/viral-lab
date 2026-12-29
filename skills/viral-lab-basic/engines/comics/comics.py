"""comics.py — comic-book / pop-art style: halftone, inked panels, speech bubbles, SFX words, speed lines, mascots.

  halftone(ctx, x, y, w, h, bg, dot, spacing=22)       pop-art dot background (cached)
  Page / panel(ctx, x, y, w, h, k, fn, t, border=12)   inked panel that slides/pops in; fn(ctx, x, y, w, h) draws inside (clipped)
  bubble(ctx, text, x, y, size, k, tail=(tx, ty), kind="speech"|"shout"|"thought", max_w=560)
  sfx_word(ctx, text, x, y, size, k, fill, outline, rot)  big comic sound word with starburst behind
  starburst(ctx, x, y, r0, r1, n, col, rot)
  speed_lines(ctx, cx, cy, S, t, col, n=60, r0=300)
  caption_box(ctx, text, x, y, size, k)                  yellow narrator box
  vs_badge(ctx, x, y, s, k, t)
  face(ctx, x, y, s, expr, t)                            expr: happy | angry | shocked | smug | sad | wink | determined
  mug(ctx, x, y, s, t, expr)  tea_glass(ctx, x, y, s, t, expr)  blob(ctx, x, y, s, col, t, expr)   mascots (x, y = base centre)
Fonts: Lalezar-400 (comic lettering), Marhey-700 (friendly)."""
import math, functools
import numpy as np, cairo, cv2
from stage import *

INK = hexc("#111014"); WHITE = hexc("#ffffff"); YEL = hexc("#ffe14d"); RED = hexc("#ff3b3b"); BLUE = hexc("#2f7bff"); CYAN = hexc("#36d6ff")
PINK = hexc("#ff5fa2"); GREEN = hexc("#38d27a"); ORANGE = hexc("#ff8a1f"); BROWN = hexc("#6b3a1f"); TEA = hexc("#c2561a")
FONT = "Lalezar-400"

@functools.lru_cache(maxsize=32)
def _halftone(w, h, bg, dot, spacing, grad):
    srf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(srf); c.set_antialias(cairo.ANTIALIAS_GOOD)
    c.set_source_rgba(*bg); c.paint(); c.set_source_rgba(*dot)
    for j in range(int(h / spacing) + 2):
        for i in range(int(w / spacing) + 2):
            x = i * spacing + (j % 2) * spacing / 2; y = j * spacing
            r = spacing * 0.36 * ((1 - y / h) * grad + (1 - grad))
            if r > 0.6: c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    srf.flush(); return srf

def halftone(ctx, x, y, w, h, bg, dot, spacing=22, grad=0.8):
    srf = _halftone(int(w), int(h), tuple(bg), tuple(dot), spacing, grad); ctx.set_source_surface(srf, x, y); ctx.paint()

def starburst(ctx, x, y, r0, r1, n, col, rot=0.0, outline=INK, width=8):
    ctx.new_path()
    for i in range(2 * n):
        a = rot + i * math.pi / n; r = r1 if i % 2 == 0 else r0
        r *= 1 + 0.12 * (rnd(i, 3) - 0.5)
        (ctx.move_to if i == 0 else ctx.line_to)(x + r * math.cos(a), y + r * math.sin(a))
    ctx.close_path(); ctx.set_source_rgba(*col); ctx.fill_preserve(); ctx.set_source_rgba(*outline); ctx.set_line_width(width); ctx.set_line_join(cairo.LINE_JOIN_MITER); ctx.stroke()

def speed_lines(ctx, cx, cy, S, t, col=INK, n=70, r0=330, alpha=0.9):
    for i in range(n):
        a = i * 2 * math.pi / n + rnd(i, int(t * 12)) * 0.05; w = 0.012 + 0.02 * rnd(i, int(t * 12) + 1)
        r = r0 * (0.85 + 0.4 * rnd(i, int(t * 12) + 2))
        ctx.move_to(cx + r * math.cos(a), cy + r * math.sin(a)); ctx.line_to(cx + 2600 * math.cos(a - w), cy + 2600 * math.sin(a - w)); ctx.line_to(cx + 2600 * math.cos(a + w), cy + 2600 * math.sin(a + w)); ctx.close_path()
    ctx.set_source_rgba(col[0], col[1], col[2], alpha); ctx.fill()

def panel(ctx, x, y, w, h, k, fn, t=0.0, border=12, style="slide", direction=1, tilt=0.0, bg=WHITE, shadow=True):
    """Inked panel; content clipped. style: slide (from the side) | pop (scale) | drop (from top)."""
    if k <= 0: return
    e = ease_out(clamp(k)); ctx.save()
    if style == "slide": ctx.translate((1 - e) * 1200 * direction, 0)
    elif style == "drop": ctx.translate(0, -(1 - e) * 1400)
    else:
        s = back(clamp(k)); ctx.translate(x + w / 2, y + h / 2); ctx.scale(s, s); ctx.translate(-x - w / 2, -y - h / 2)
    if tilt: ctx.translate(x + w / 2, y + h / 2); ctx.rotate(tilt); ctx.translate(-x - w / 2, -y - h / 2)
    if shadow: ctx.rectangle(x + 14, y + 16, w, h); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip(); ctx.set_source_rgba(*bg); ctx.paint(); fn(ctx, x, y, w, h); ctx.restore()
    ctx.rectangle(x, y, w, h); ctx.set_source_rgba(*INK); ctx.set_line_width(border); ctx.set_line_join(cairo.LINE_JOIN_MITER); ctx.stroke()
    ctx.restore()

def _bubble_path(ctx, x, y, w, h, kind, tail):
    if kind == "shout":
        n = 18; ctx.new_path()
        for i in range(2 * n):
            a = i * math.pi / n; r = 1.0 if i % 2 == 0 else 0.84
            (ctx.move_to if i == 0 else ctx.line_to)(x + w / 2 * 1.12 * r * math.cos(a), y + h / 2 * 1.25 * r * math.sin(a))
        ctx.close_path()
    elif kind == "thought":
        ctx.new_path(); n = 12
        for i in range(n):
            a = i * 2 * math.pi / n; ctx.new_sub_path(); ctx.arc(x + w / 2 * 0.92 * math.cos(a), y + h / 2 * 0.92 * math.sin(a), min(w, h) * 0.22, 0, 2 * math.pi)
        ctx.new_sub_path(); ctx.save(); ctx.translate(x, y); ctx.scale(w / 2, h / 2); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    else:
        ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.scale(w / 2, h / 2); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    if tail and kind != "thought":
        tx, ty = tail; dx, dy = tx - x, ty - y; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L; bw = min(w, h) * 0.16
        ctx.new_sub_path(); ctx.move_to(x + nx * bw, y + ny * bw); ctx.line_to(tx, ty); ctx.line_to(x - nx * bw, y - ny * bw); ctx.close_path()

def bubble(ctx, text, x, y, size, k, tail=None, kind="speech", max_w=560, fill=WHITE, ink=INK, font=FONT, pad=1.0):
    """Speech bubble that pops in at (x, y) (centre). text may contain '|' for line breaks."""
    if k <= 0: return
    lines = []
    for part in text.split("|"): lines += [" ".join(l) for l in wrap_words(part.split(), size, max_w, font)]
    ws = [text_size(l, size, font)[0] for l in lines]; lh = size * 1.15
    w = (max(ws) + size * 1.2) * pad * (1.3 if kind == "shout" else 1.0); h = (len(lines) * lh + size * 0.9) * pad * (1.15 if kind == "shout" else 1.0)
    s = back(clamp(k / 0.8)); ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.translate(-x, -y)
    _bubble_path(ctx, x + 8, y + 10, w, h, kind, (tail[0] + 8, tail[1] + 10) if tail else None); ctx.set_fill_rule(cairo.FILL_RULE_WINDING); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    _bubble_path(ctx, x, y, w, h, kind, tail); ctx.set_source_rgba(*fill); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.set_line_width(7); ctx.stroke()
    if tail and kind == "thought":
        for j, f in enumerate((0.55, 0.78)):
            ctx.arc(lerp(x, tail[0], f), lerp(y + h / 2, tail[1], f), size * (0.28 - 0.1 * j), 0, 2 * math.pi); ctx.set_source_rgba(*fill); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.set_line_width(5); ctx.stroke()
    _bubble_path(ctx, x, y, w - 4, h - 4, kind, None); ctx.set_source_rgba(*fill); ctx.fill()          # hide tail seam
    y0 = y - (len(lines) - 1) * lh / 2
    for i, l in enumerate(lines): draw_text(ctx, l, x, y0 + i * lh, size, ink, font)
    ctx.restore()

def sfx_word(ctx, text, x, y, size, k, fill=YEL, outline=INK, rot=-0.12, burst=RED, font=FONT, t=0.0):
    if k <= 0: return
    s = back(clamp(k / 0.5)) * (1 + 0.03 * math.sin(t * 20)); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    if burst: w, h = text_size(text, size, font); starburst(ctx, 0, 0, max(w, h) * 0.45, max(w, h) * 0.72, 14, burst, rot=t * 0.5)
    draw_text(ctx, text, 10, 12, size, outline, font, stroke=int(size * 0.09), stroke_color=outline)
    draw_text(ctx, text, 0, 0, size, fill, font, stroke=int(size * 0.07), stroke_color=outline)
    ctx.restore()

def caption_box(ctx, text, x, y, size, k, bg=YEL, ink=INK, font=FONT, max_w=900):
    if k <= 0: return
    lines = [" ".join(l) for l in wrap_words(text.split(), size, max_w, font)]; lh = size * 1.15
    w = max(text_size(l, size, font)[0] for l in lines) + size; h = len(lines) * lh + size * 0.5
    e = ease_out(clamp(k)); ctx.save(); ctx.translate(x, y); ctx.scale(1, e); ctx.rotate(-0.02)
    ctx.rectangle(-w / 2 + 10, -h / 2 + 10, w, h); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
    ctx.rectangle(-w / 2, -h / 2, w, h); ctx.set_source_rgba(*bg); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.set_line_width(6); ctx.stroke()
    for i, l in enumerate(lines): draw_text(ctx, l, 0, -(len(lines) - 1) * lh / 2 + i * lh, size, ink, font)
    ctx.restore()

def vs_badge(ctx, x, y, s, k, t):
    if k <= 0: return
    sc = back(clamp(k / 0.5)) * s * (1 + 0.04 * math.sin(t * 8)); ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.rotate(-0.15)
    starburst(ctx, 0, 0, 120, 175, 12, YEL, rot=t * 0.6, width=10)
    draw_text(ctx, "VS", 0, 8, 150, RED, "Lalezar-400", stroke=12, stroke_color=INK)
    ctx.restore()

# ------------------------------------------------------------------ faces & mascots
def face(ctx, x, y, s, expr="happy", t=0.0, look=(0.0, 0.0)):
    """Cartoon face centred at (x, y); s = face width."""
    blink = ((t + 1.3) % 3.7) < 0.12
    ex = s * 0.2; ey = -s * 0.05; er = s * 0.11
    for side in (-1, 1):
        cx, cy = x + side * ex, y + ey
        if blink or (expr == "wink" and side == 1) or expr == "smug":
            ctx.move_to(cx - er, cy); ctx.curve_to(cx - er * 0.4, cy + er * (0.6 if expr != "smug" else -0.2), cx + er * 0.4, cy + er * (0.6 if expr != "smug" else -0.2), cx + er, cy); stroke(ctx, INK, s * 0.035)
        else:
            sc = 1.35 if expr == "shocked" else 1.0
            ctx.save(); ctx.translate(cx, cy); ctx.scale(1, 1.18); ctx.arc(0, 0, er * sc, 0, 2 * math.pi); ctx.restore(); fill(ctx, WHITE)
            ctx.save(); ctx.translate(cx, cy); ctx.scale(1, 1.18); ctx.arc(0, 0, er * sc, 0, 2 * math.pi); ctx.restore(); stroke(ctx, INK, s * 0.02)
            px, py = cx + look[0] * er * 0.4, cy + look[1] * er * 0.4
            ctx.arc(px, py + er * 0.12, er * (0.52 if expr != "shocked" else 0.34), 0, 2 * math.pi); fill(ctx, INK)
            ctx.arc(px + er * 0.18, py - er * 0.08, er * 0.16, 0, 2 * math.pi); fill(ctx, WHITE)
        # brows
        by = cy - er * 1.6
        if expr in ("angry", "determined"):
            ctx.move_to(cx - side * er * 1.1, by - er * 0.4); ctx.line_to(cx + side * er * 0.9, by + er * 0.35); stroke(ctx, INK, s * 0.04)
        elif expr in ("sad",):
            ctx.move_to(cx - side * er * 1.0, by + er * 0.3); ctx.line_to(cx + side * er * 0.9, by - er * 0.3); stroke(ctx, INK, s * 0.035)
        elif expr == "shocked":
            ctx.arc(cx, by - er * 0.3, er * 0.9, math.pi * 1.15, math.pi * 1.85); stroke(ctx, INK, s * 0.03)
    my = y + s * 0.2; mw = s * 0.22
    if expr in ("happy", "wink"):
        ctx.move_to(x - mw, my); ctx.curve_to(x - mw * 0.5, my + mw * 0.9, x + mw * 0.5, my + mw * 0.9, x + mw, my); ctx.close_path(); fill(ctx, INK)
        ctx.arc(x, my + mw * 0.45, mw * 0.32, 0, math.pi); fill(ctx, hexc("#ff6b7d"))
    elif expr == "angry":
        ctx.move_to(x - mw, my + mw * 0.3); ctx.curve_to(x - mw * 0.4, my - mw * 0.2, x + mw * 0.4, my - mw * 0.2, x + mw, my + mw * 0.3); stroke(ctx, INK, s * 0.04)
    elif expr == "shocked":
        ctx.save(); ctx.translate(x, my + mw * 0.2); ctx.scale(0.75, 1); ctx.arc(0, 0, mw * 0.55, 0, 2 * math.pi); ctx.restore(); fill(ctx, INK)
    elif expr == "smug":
        ctx.move_to(x - mw * 0.8, my + mw * 0.1); ctx.curve_to(x - mw * 0.1, my + mw * 0.4, x + mw * 0.5, my + mw * 0.3, x + mw, my - mw * 0.25); stroke(ctx, INK, s * 0.04)
    elif expr == "sad":
        ctx.move_to(x - mw * 0.8, my + mw * 0.4); ctx.curve_to(x - mw * 0.3, my - mw * 0.1, x + mw * 0.3, my - mw * 0.1, x + mw * 0.8, my + mw * 0.4); stroke(ctx, INK, s * 0.04)
    else:  # determined
        ctx.move_to(x - mw * 0.8, my + mw * 0.15); ctx.line_to(x + mw * 0.8, my + mw * 0.15); stroke(ctx, INK, s * 0.045)
    if expr in ("happy", "wink", "smug"):
        for side in (-1, 1): ctx.arc(x + side * s * 0.33, y + s * 0.12, s * 0.06, 0, 2 * math.pi); ctx.set_source_rgba(1, 0.4, 0.5, 0.45); ctx.fill()

def _bob(t, amp=8, f=1.6): return amp * math.sin(t * f * 2 * math.pi), 1 + 0.02 * math.sin(t * f * 4 * math.pi)

def mug(ctx, x, y, s, t, expr="happy", look=(0, 0), steam=True):
    """Coffee mug mascot; (x, y) = bottom centre; s = height."""
    dy, sq = _bob(t); ctx.save(); ctx.translate(x, y + dy); ctx.scale(1 / sq, sq)
    w, h = s * 0.8, s
    ctx.save(); ctx.scale(1, 0.18); ctx.arc(0, 0, w * 0.6, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    ctx.arc(w * 0.5, -h * 0.55, h * 0.22, -math.pi / 2, math.pi / 2); stroke(ctx, INK, s * 0.11); ctx.arc(w * 0.5, -h * 0.55, h * 0.22, -math.pi / 2, math.pi / 2); stroke(ctx, WHITE, s * 0.06)
    rrect(ctx, -w / 2, -h, w, h, s * 0.12); ctx.set_source_rgba(*WHITE); ctx.fill_preserve(); stroke(ctx, INK, s * 0.03)
    ctx.rectangle(-w / 2 + s * 0.05, -h * 0.35, w * 0.2, h * 0.3); ctx.set_source_rgba(0, 0, 0, 0.05); ctx.fill()
    ctx.save(); ctx.translate(0, -h); ctx.scale(1, 0.25); ctx.arc(0, 0, w / 2, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(*INK); ctx.fill()
    ctx.save(); ctx.translate(0, -h + s * 0.01); ctx.scale(1, 0.22); ctx.arc(0, 0, w / 2 - s * 0.04, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(*BROWN); ctx.fill()
    face(ctx, 0, -h * 0.5, w * 0.95, expr, t, look)
    if steam:
        for i in range(3):
            ph = t * 1.2 + i * 0.33; u = ph % 1.0; xx = (i - 1) * w * 0.22 + math.sin(ph * 6) * s * 0.04
            ctx.move_to(xx, -h - s * 0.1 - u * s * 0.5)
            ctx.curve_to(xx + s * 0.06, -h - s * 0.2 - u * s * 0.5, xx - s * 0.06, -h - s * 0.3 - u * s * 0.5, xx, -h - s * 0.4 - u * s * 0.5)
            stroke(ctx, (1, 1, 1, 0.7 * (1 - u)), s * 0.035)
    ctx.restore()

def tea_glass(ctx, x, y, s, t, expr="happy", look=(0, 0)):
    """Arabic tea glass (istikana) on a saucer; (x, y) = bottom centre; s = height."""
    dy, sq = _bob(t, f=1.4); ctx.save(); ctx.translate(x, y + dy); ctx.scale(1 / sq, sq)
    w = s * 0.62
    ctx.save(); ctx.scale(1, 0.2); ctx.arc(0, -s * 0.05, w * 0.95, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(*hexc("#d9e4ef")); ctx.fill_preserve(); stroke(ctx, INK, s * 0.025)
    def glass_path(inset=0.0):
        ctx.move_to(-w * 0.32 + inset, -s * 0.06); ctx.curve_to(-w * 0.62 + inset, -s * 0.35, -w * 0.2 + inset, -s * 0.62, -w * 0.5 + inset, -s * 0.98)
        ctx.line_to(w * 0.5 - inset, -s * 0.98); ctx.curve_to(w * 0.2 - inset, -s * 0.62, w * 0.62 - inset, -s * 0.35, w * 0.32 - inset, -s * 0.06); ctx.close_path()
    glass_path(); ctx.set_source_rgba(1, 1, 1, 0.55); ctx.fill()
    ctx.save(); glass_path(s * 0.025); ctx.clip()
    ctx.rectangle(-w, -s * 0.86, 2 * w, s); g = cairo.LinearGradient(0, -s * 0.86, 0, 0); g.add_color_stop_rgba(0, *mix(TEA, (1, 0.8, 0.4, 1), 0.25)); g.add_color_stop_rgba(1, *mix(TEA, (0.3, 0.05, 0, 1), 0.35))
    ctx.set_source(g); ctx.fill(); ctx.restore()
    glass_path(); stroke(ctx, INK, s * 0.03)
    ctx.move_to(-w * 0.28, -s * 0.85); ctx.curve_to(-w * 0.12, -s * 0.6, -w * 0.38, -s * 0.35, -w * 0.18, -s * 0.15); stroke(ctx, (1, 1, 1, 0.55), s * 0.03)
    face(ctx, 0, -s * 0.5, w * 0.95, expr, t, look)
    ctx.restore()

def blob(ctx, x, y, s, col, t, expr="happy", look=(0, 0)):
    """Generic jelly mascot (any topic): rounded blob body."""
    dy, sq = _bob(t, f=1.8); ctx.save(); ctx.translate(x, y + dy); ctx.scale(1 / sq, sq)
    ctx.save(); ctx.scale(1, 0.18); ctx.arc(0, 0, s * 0.55, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    ctx.move_to(-s * 0.5, 0); ctx.curve_to(-s * 0.62, -s * 0.7, -s * 0.3, -s * 1.02, 0, -s); ctx.curve_to(s * 0.3, -s * 1.02, s * 0.62, -s * 0.7, s * 0.5, 0); ctx.close_path()
    g = cairo.RadialGradient(-s * 0.15, -s * 0.7, s * 0.1, 0, -s * 0.5, s * 0.7); g.add_color_stop_rgba(0, *mix(col, (1, 1, 1, 1), 0.4)); g.add_color_stop_rgba(1, *col)
    ctx.set_source(g); ctx.fill_preserve(); stroke(ctx, INK, s * 0.03)
    face(ctx, 0, -s * 0.48, s * 0.8, expr, t, look); ctx.restore()

def scoreboard(ctx, x, y, left, right, sl, sr, k, t, lc=BROWN, rc=TEA, size=64):
    """'right name  sr : sl  left name' (RTL) banner at (x, y)."""
    if k <= 0: return
    e = back(clamp(k)); ctx.save(); ctx.translate(x, y); ctx.scale(e, e)
    rrect(ctx, -440, -64, 880, 128, 26); ctx.set_source_rgba(*INK); ctx.fill()
    rrect(ctx, -432, -56, 420, 112, 20); ctx.set_source_rgba(*lc); ctx.fill(); rrect(ctx, 12, -56, 420, 112, 20); ctx.set_source_rgba(*rc); ctx.fill()
    draw_text(ctx, right, 250, 0, size, WHITE, FONT); draw_text(ctx, left, -250, 0, size, WHITE, FONT)
    draw_text(ctx, f"{sr}", 90, 0, size * 1.4, YEL, FONT, stroke=6, stroke_color=INK); draw_text(ctx, f"{sl}", -90, 0, size * 1.4, YEL, FONT, stroke=6, stroke_color=INK)
    draw_text(ctx, ":", 0, -6, size * 1.2, WHITE, FONT)
    ctx.restore()
