"""motion.py — bold motion-graphics / infographic style on top of stage.py.
Flat vibrant shapes, big numbers that count up, icons drawn as vector paths, rings, bars, dot grids, ECG lines,
kinetic typography. Everything springs in (back/elastic easing) and keeps breathing (no static frames).

Themes: THEMES['night'|'candy'|'mint'|'sunset'] -> dict(bg1, bg2, accent, accent2, text, soft)
Helpers (ctx, t, ...):
  background(ctx, S, t, theme)                    gradient + slow floating blobs + sparkles
  big_number(ctx, t, t0, value, x, y, size, ...)  count-up with spring scale and digit grouping
  heart(ctx, x, y, s, col, beat)  drop(ctx, x, y, s, col, level)  globe(ctx, x, y, r, t, col1, col2)
  clock(), person(), bolt()      icon set
  ring(ctx, x, y, r, k, col, w)  bars(ctx, ...)  dot_grid(ctx, ...)  ecg(ctx, t, y, col, speed, amp)
  pop_word(ctx, word, x, y, size, t, t0, col)    kinetic word that springs in and settles
  card(ctx, x, y, w, h, t, t0, col)              rounded stat card sliding up
"""
import math, cairo
from stage import *

THEMES = {
    "night":  dict(bg1=hexc("#0d0b24"), bg2=hexc("#2a0b3a"), accent=hexc("#ff3d6e"), accent2=hexc("#ffd23f"), text=hexc("#ffffff"), soft=hexc("#8f7cff")),
    "candy":  dict(bg1=hexc("#ff7eb3"), bg2=hexc("#7b5cff"), accent=hexc("#ffe14d"), accent2=hexc("#18e0c8"), text=hexc("#ffffff"), soft=hexc("#ffd6ec")),
    "mint":   dict(bg1=hexc("#062a2a"), bg2=hexc("#0b4a3a"), accent=hexc("#3dffb0"), accent2=hexc("#ffd23f"), text=hexc("#ffffff"), soft=hexc("#7de8ff")),
    "sunset": dict(bg1=hexc("#2a0f3a"), bg2=hexc("#ff6a3d"), accent=hexc("#ffe14d"), accent2=hexc("#ff3d6e"), text=hexc("#ffffff"), soft=hexc("#ffc7a8")),
}

def background(ctx, S, t, th):
    vgrad(ctx, S.W, S.H, [(0, th["bg1"]), (1, th["bg2"])])
    for i in range(7):                                         # slow floating blobs (depth)
        x = S.W * rnd(i, 1) + 60 * math.sin(t * 0.25 + i); y = S.H * rnd(i, 2) + 80 * math.cos(t * 0.2 + i * 2)
        radial(ctx, x, y, 260 + 180 * rnd(i, 3), mix(th["soft"], th["accent"], rnd(i, 4)), 0.16)
    for i in range(46):                                        # drifting sparkles
        x = (S.W * rnd(i, 5) + t * 14 * (0.5 + rnd(i, 6))) % S.W; y = (S.H * rnd(i, 7) - t * 22 * (0.3 + rnd(i, 8))) % S.H
        a = 0.25 + 0.35 * (0.5 + 0.5 * math.sin(t * 2 + i)); ctx.arc(x, y, 1.6 + 2.6 * rnd(i, 9), 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, a); ctx.fill()

def fmt_num(v, sep=","):
    s = f"{int(round(v)):,}"; return s.replace(",", sep)

def big_number(ctx, t, t0, value, x, y, size, col=(1, 1, 1, 1), dur=1.6, prefix="", suffix="", decimals=0, sub=None, sub_col=None, unit_col=None):
    """Count-up number. An Arabic unit (suffix) is laid out right-to-left as its own word: number on the RIGHT, unit on the LEFT."""
    if t < t0: return
    k = ease_out(prog(t, t0, t0 + dur)); v = value * k
    num = prefix + (f"{v:,.{decimals}f}" if decimals else fmt_num(v))
    sc = 0.6 + 0.4 * back(prog(t, t0, t0 + 0.45)) + 0.03 * math.sin((t - t0) * 3)
    unit = suffix.strip()
    if unit:
        final = prefix + (f"{value:,.{decimals}f}" if decimals else fmt_num(value))          # layout from the final width (no jitter)
        wn, _ = text_size(final, size); wu, _ = text_size(unit, int(size * 0.62)); gap = size * 0.12 - 16
        tot = (wn + wu + gap) * sc; xn = x + tot / 2 - wn * sc / 2; xu = x - tot / 2 + wu * sc / 2
        draw_text(ctx, num, xn, y, size, col, scale=sc, shadow=8)
        draw_text(ctx, unit, xu, y + size * 0.08, int(size * 0.62), unit_col or col, scale=sc, shadow=6)
    else:
        draw_text(ctx, num, x, y, size, col, scale=sc, shadow=8)
    if sub: draw_text(ctx, sub, x, y + size * 0.82, int(size * 0.34), sub_col or col, font="Cairo-700", alpha=prog(t, t0 + 0.3, t0 + 0.7))

def heart_path(ctx, x, y, s):
    ctx.move_to(x, y + s * 0.35)
    ctx.curve_to(x - s * 1.05, y - s * 0.35, x - s * 0.55, y - s * 1.05, x, y - s * 0.5)
    ctx.curve_to(x + s * 0.55, y - s * 1.05, x + s * 1.05, y - s * 0.35, x, y + s * 0.35); ctx.close_path()
def heart(ctx, x, y, s, col, beat=0.0, shine=True):
    s *= 1 + 0.12 * beat
    soft_shadow(ctx, lambda c, g: heart_path(c, x, y + 4, s + g), dy=18, a=0.35)
    heart_path(ctx, x, y, s); g = cairo.LinearGradient(x - s, y - s, x + s, y + s)
    g.add_color_stop_rgba(0, *mix(col, (1, 1, 1, 1), 0.25)); g.add_color_stop_rgba(1, *mix(col, (0, 0, 0, 1), 0.35)); ctx.set_source(g); ctx.fill()
    if shine:
        ctx.save(); heart_path(ctx, x, y, s); ctx.clip(); ctx.arc(x - s * 0.45, y - s * 0.55, s * 0.28, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.fill(); ctx.restore()

def drop_path(ctx, x, y, s):
    ctx.move_to(x, y - s * 1.2); ctx.curve_to(x + s * 0.2, y - s * 0.6, x + s * 0.9, y - s * 0.1, x + s * 0.9, y + s * 0.35)
    ctx.arc(x, y + s * 0.35, s * 0.9, 0, math.pi); ctx.curve_to(x - s * 0.9, y - s * 0.1, x - s * 0.2, y - s * 0.6, x, y - s * 1.2); ctx.close_path()
def drop(ctx, x, y, s, col, level=1.0, t=0.0):
    soft_shadow(ctx, lambda c, g: drop_path(c, x, y + 4, s + g), dy=18, a=0.3)
    drop_path(ctx, x, y, s); ctx.set_source_rgba(1, 1, 1, 0.12); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); drop_path(ctx, x, y, s - 5); ctx.clip()
    top = y + s * 1.25 - level * s * 2.5
    ctx.move_to(x - s * 1.2, y + s * 1.4)
    for i in range(41):
        xx = x - s * 1.2 + i * s * 2.4 / 40; ctx.line_to(xx, top + 10 * math.sin(xx * 0.03 + t * 4))
    ctx.line_to(x + s * 1.2, y + s * 1.4); ctx.close_path()
    g = cairo.LinearGradient(0, top, 0, y + s * 1.3); g.add_color_stop_rgba(0, *mix(col, (1, 1, 1, 1), 0.2)); g.add_color_stop_rgba(1, *mix(col, (0, 0, 0, 1), 0.3)); ctx.set_source(g); ctx.fill()
    for i in range(6):
        bx = x + (rnd(i, 30) - 0.5) * s; by = y + s * 1.2 - ((t * 60 * (0.6 + rnd(i, 31)) + rnd(i, 32) * 200) % (level * s * 2.4 + 1))
        ctx.arc(bx, by, 4 + 5 * rnd(i, 33), 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.fill()
    ctx.restore()
    ctx.arc(x - s * 0.4, y - s * 0.1, s * 0.15, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.fill()

def globe(ctx, x, y, r, t, ocean, land, lines=(1, 1, 1, 0.18)):
    soft_shadow(ctx, lambda c, g: c.arc(x, y + 6, r + g, 0, 2 * math.pi), dy=20, a=0.35)
    ctx.arc(x, y, r, 0, 2 * math.pi); g = cairo.RadialGradient(x - r * 0.4, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgba(0, *mix(ocean, (1, 1, 1, 1), 0.25)); g.add_color_stop_rgba(1, *mix(ocean, (0, 0, 0, 1), 0.4)); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    for i in range(9):                                          # stylised continents drifting with the rotation
        cx = x + ((rnd(i, 40) * 2.6 + t * 0.12) % 2.6 - 1.3) * r; cy = y + (rnd(i, 41) - 0.5) * r * 1.4; rr = r * (0.12 + 0.22 * rnd(i, 42))
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1.4, 0.8); ctx.arc(0, 0, rr, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(*land); ctx.fill()
    for k in range(-2, 3):
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.33); ctx.arc(0, k * r * 0.9, r, 0, 2 * math.pi); ctx.restore(); stroke(ctx, lines, 2)
    for k in range(-3, 4):
        ctx.save(); ctx.translate(x + math.sin(t * 0.12 + k) * 0, y); ctx.scale(abs(math.cos(k * 0.42 + t * 0.12)) + 0.01, 1); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); stroke(ctx, lines, 2)
    ctx.restore()
    ctx.arc(x, y, r, 0, 2 * math.pi); stroke(ctx, (1, 1, 1, 0.35), 3)

def ring(ctx, x, y, r, k, col, w=22, track=(1, 1, 1, 0.12)):
    ctx.arc(x, y, r, 0, 2 * math.pi); stroke(ctx, track, w)
    if k > 0: ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(k)); stroke(ctx, col, w)

def ecg(ctx, t, y, W, col, speed=420, amp=90, period=0.83, width=6, alpha=1.0):
    """Scrolling heartbeat line with a bright leading head."""
    pts = []
    for i in range(0, W + 1, 4):
        ph = ((i + t * speed) / speed) % period / period
        v = 0
        if 0.40 < ph < 0.44: v = -0.15 * math.sin((ph - 0.40) / 0.04 * math.pi)
        elif 0.46 < ph < 0.49: v = 1.0 * math.sin((ph - 0.46) / 0.03 * math.pi)
        elif 0.49 < ph < 0.52: v = -0.35 * math.sin((ph - 0.49) / 0.03 * math.pi)
        elif 0.60 < ph < 0.70: v = 0.18 * math.sin((ph - 0.60) / 0.10 * math.pi)
        pts.append((W - i, y - v * amp))
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_source_rgba(col[0], col[1], col[2], alpha); ctx.set_line_width(width); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    glow(ctx, pts[0][0], pts[0][1], 40, col, 0.6 * alpha)

def dot_grid(ctx, x, y, cols, rows, gap, r, k, col, off=(1, 1, 1, 0.12), t=0.0):
    n = cols * rows; lit = int(n * clamp(k))
    for i in range(n):
        cx = x + (i % cols - (cols - 1) / 2) * gap; cy = y + (i // cols - (rows - 1) / 2) * gap
        on = i < lit; rr = r * (1 + 0.25 * on * math.sin(t * 6 + i * 0.3) ** 2)
        ctx.arc(cx, cy, rr, 0, 2 * math.pi); ctx.set_source_rgba(*(col if on else off)); ctx.fill()

def pop_word(ctx, word, x, y, size, t, t0, col=(1, 1, 1, 1), font="Cairo-900", rot=0.0, stroke_w=0):
    if t < t0: return
    sc = back(prog(t, t0, t0 + 0.35)); a = prog(t, t0, t0 + 0.12)
    draw_text(ctx, word, x, y + 4 * math.sin((t - t0) * 2.2), size, col, font, alpha=a, scale=sc * (1 + 0.015 * math.sin((t - t0) * 3)), rot=rot, shadow=6, stroke=stroke_w)

def card(ctx, x, y, w, h, t, t0, col=(1, 1, 1, 0.1), r=36, border=(1, 1, 1, 0.25)):
    if t < t0: return 0
    k = back(prog(t, t0, t0 + 0.45)); yy = y + (1 - k) * 160; a = prog(t, t0, t0 + 0.2)
    soft_shadow(ctx, lambda c, g: rrect(c, x - g, yy - g, w + 2 * g, h + 2 * g, r + g), dy=24, a=0.3 * a)
    rrect(ctx, x, yy, w, h, r); ctx.set_source_rgba(col[0], col[1], col[2], col[3] * a); ctx.fill_preserve(); ctx.set_source_rgba(border[0], border[1], border[2], border[3] * a); ctx.set_line_width(3); ctx.stroke()
    return yy

def orbit_lines(ctx, x, y, r, t, k, col, turns=2):
    """A line wrapping around a globe `turns` times (progress k)."""
    pts = []
    for i in range(int(360 * turns * clamp(k)) + 1):
        a = math.radians(i); tilt = 0.32; px = x + r * 1.18 * math.cos(a + t * 0.4); py = y + r * 1.18 * tilt * math.sin(a + t * 0.4) + (i / 360 - turns / 2) * 40
        pts.append((px, py))
    if len(pts) < 2: return None
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    stroke(ctx, col, 9); return pts[-1]
