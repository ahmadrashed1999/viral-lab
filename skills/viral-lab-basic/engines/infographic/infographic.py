"""infographic.py — animated data: pictographs, bars, bar races, donuts, line charts, counters, legends.
Clean data-journalism look (dark or light), every chart builds itself with k (0..1) and labels count up.

  THEMES["ink"|"paper"|"mono"]                 palette + series colours
  background(ctx, S, t, th, grid=True)
  person(ctx, x, y, h, col)                    pictograph person icon
  pictograph(ctx, x, y, groups, k, t, th, cols=10, cell=84)    groups=[(count, colour, label)] (e.g. 100 people)
  bars(ctx, x, y, w, h, data, k, th, horizontal=True, fmt="{:.0f}", unit="")    data=[(label, value, colour)]
  bar_race(ctx, x, y, w, h, frames, t, th, top=8)   frames=[(time, {label: value}), ...] + colours dict
  donut(ctx, x, y, r, parts, k, th, width=90, centre="")     parts=[(value, colour, label)]
  line_chart(ctx, x, y, w, h, series, k, th, xlabels)        series=[(points[(x, y)], colour, label)]
  counter(ctx, x, y, value, t, t0, dur, size, col, fmt, prefix, suffix)   (Arabic unit kept on the correct side)
  legend(ctx, x, y, items, th, k)                            items=[(colour, label)]
  stat_card(ctx, x, y, w, h, big, small, k, th, accent)"""
import math, bisect
import cairo
from stage import *

THEMES = {
    "ink":   dict(bg0=hexc("#0b0f1a"), bg1=hexc("#141b2d"), grid=hexc("#ffffff", 0.06), text=hexc("#f4f6fb"), mute=hexc("#8b93a7"), accent=hexc("#ffd23f"),
                  series=[hexc(c) for c in ("#ff5d73", "#ffb547", "#4dd4ac", "#4c9bff", "#a78bfa", "#f472b6", "#94e044", "#22d3ee")], font="Cairo-900", font2="Cairo-700"),
    "paper": dict(bg0=hexc("#f5f1e8"), bg1=hexc("#fbf8f1"), grid=hexc("#000000", 0.06), text=hexc("#1b1b1f"), mute=hexc("#7c7a74"), accent=hexc("#e4572e"),
                  series=[hexc(c) for c in ("#e4572e", "#f3a712", "#29335c", "#669bbc", "#2a9d8f", "#8338ec", "#6a994e", "#bc4749")], font="Tajawal-900", font2="Tajawal-700"),
    "mono":  dict(bg0=hexc("#050505"), bg1=hexc("#111111"), grid=hexc("#ffffff", 0.05), text=hexc("#ffffff"), mute=hexc("#7a7a7a"), accent=hexc("#00e0a4"),
                  series=[hexc(c) for c in ("#00e0a4", "#ffffff", "#7a7a7a", "#3a3a3a", "#00a37a", "#bdbdbd", "#5a5a5a", "#e0e0e0")], font="Cairo-900", font2="Cairo-700"),
}

def background(ctx, S, t, th, grid=True, step=90):
    g = cairo.LinearGradient(0, 0, 0, S.H); g.add_color_stop_rgba(0, *th["bg1"]); g.add_color_stop_rgba(1, *th["bg0"])
    ctx.rectangle(0, 0, S.W, S.H); ctx.set_source(g); ctx.fill()
    if grid:
        off = (t * 12) % step
        for x in range(0, S.W + step, step): ctx.move_to(x, 0); ctx.line_to(x, S.H)
        for y in range(0, S.H + step, step): ctx.move_to(0, y + off); ctx.line_to(S.W, y + off)
        ctx.set_source_rgba(*th["grid"]); ctx.set_line_width(1.5); ctx.stroke()

def fmt_num(v, fmt="{:,.0f}"): return fmt.format(v)

def counter(ctx, x, y, value, t, t0, dur=1.6, size=150, col=(1, 1, 1, 1), fmt="{:,.0f}", prefix="", suffix="", font="Cairo-900", anchor="c", alpha=1.0):
    """Count-up number. Arabic suffix (unit) is drawn as a separate word to the LEFT of the number (RTL reading)."""
    k = ease_out(clamp((t - t0) / dur)) if dur > 0 else 1.0
    if t < t0 or alpha <= 0: return
    num = prefix + fmt_num(value * k, fmt)
    wn, hn = text_size(num, size, font); ws = text_size(suffix.strip(), int(size * 0.55), font)[0] if suffix.strip() else 0
    gap = size * 0.18 if ws else 0; tot = wn + gap + ws
    x0 = {"c": x - tot / 2, "r": x - tot, "l": x}[anchor]
    pop = 1 + 0.08 * math.exp(-max(0.0, t - t0 - dur) * 8) * (t > t0 + dur)
    draw_text(ctx, num, x0 + ws + gap + wn / 2, y, size, col, font, alpha=alpha, scale=pop)
    if ws: draw_text(ctx, suffix.strip(), x0 + ws / 2, y + size * 0.12, int(size * 0.55), col, font, alpha=alpha)

def person(ctx, x, y, h, col, alpha=1.0):
    """Simple pictograph person: (x, y) = feet centre."""
    r = h * 0.13; ctx.arc(x, y - h + r, r, 0, 2 * math.pi)
    bw = h * 0.36; top = y - h + 2.25 * r
    rrect(ctx, x - bw / 2, top, bw, h * 0.42, bw * 0.35)
    ctx.rectangle(x - bw * 0.42, top + h * 0.3, bw * 0.36, y - top - h * 0.3); ctx.rectangle(x + bw * 0.06, top + h * 0.3, bw * 0.36, y - top - h * 0.3)
    ctx.set_source_rgba(col[0], col[1], col[2], col[3] * alpha); ctx.fill()

def pictograph(ctx, x, y, groups, k, t, th, cols=10, cell=84, icon_h=None, order="rows", dim=None):
    """Grid of people icons coloured by groups. (x, y) top-left. k reveals icons one by one (wave), groups fill in order.
    dim: optional set of group indices to fade (focus the others)."""
    icon_h = icon_h or cell * 0.86; total = sum(g[0] for g in groups); idx = 0
    colours = []
    for gi, (n, c, _) in enumerate(groups): colours += [(gi, c)] * int(n)
    for i in range(int(total)):
        r, cc = divmod(i, cols); cx = x + cc * cell + cell / 2; cy = y + r * cell + cell * 0.95
        ki = clamp((k * (total + 12) - i) / 12)
        if ki <= 0: continue
        gi, c = colours[i]; a = 0.18 if (dim and gi in dim) else 1.0
        s = back(ki); ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); person(ctx, 0, 0, icon_h, c, a * clamp(ki * 2)); ctx.restore()

def bars(ctx, x, y, w, h, data, k, th, horizontal=True, fmt="{:,.0f}", unit="", vmax=None, label_size=46, stagger=0.12, show_values=True):
    """Static comparison bars that grow in. Horizontal bars grow RIGHT->LEFT (Arabic reading), labels on the right."""
    vmax = vmax or max(v for _, v, _ in data) or 1; n = len(data)
    if horizontal:
        bh = h / n * 0.62; gap = h / n
        lab_w = max(text_size(l, label_size, th["font2"])[0] for l, _, _ in data) + 30
        for i, (lab, v, col) in enumerate(data):
            ki = ease_out(clamp((k * (1 + stagger * n) - i * stagger))); yy = y + i * gap + gap / 2
            draw_text(ctx, lab, x + w, yy, label_size, th["text"], th["font2"], anchor="r", alpha=clamp(ki * 3))
            bw = (w - lab_w - 220) * v / vmax * ki; xr = x + w - lab_w
            rrect(ctx, xr - bw, yy - bh / 2, max(bw, 1), bh, bh * 0.22); ctx.set_source_rgba(*col); ctx.fill()
            if show_values and ki > 0: counter(ctx, xr - bw - 20, yy, v * ki, 1, 0, 0, int(bh * 0.8), th["text"], fmt, suffix=unit, anchor="r", font=th["font"])
    else:
        bw = w / n * 0.6; gap = w / n
        for i, (lab, v, col) in enumerate(data):
            j = n - 1 - i                                              # RTL: first item on the right
            ki = ease_out(clamp((k * (1 + stagger * n) - i * stagger))); xx = x + j * gap + gap / 2
            bh = (h - 120) * v / vmax * ki
            rrect(ctx, xx - bw / 2, y + h - 70 - bh, bw, max(bh, 1), bw * 0.16); ctx.set_source_rgba(*col); ctx.fill()
            draw_text(ctx, lab, xx, y + h - 30, label_size, th["text"], th["font2"], alpha=clamp(ki * 3))
            if show_values and ki > 0: counter(ctx, xx, y + h - 110 - bh, v * ki, 1, 0, 0, int(bw * 0.36), th["text"], fmt, suffix=unit, font=th["font"])

class BarRace:
    """frames: [(time, {label: value})]; colours: {label: colour}. Values interpolate, ranks slide smoothly."""
    def __init__(self, frames, colours, top=8, fmt="{:,.0f}", unit=""):
        self.frames = sorted(frames, key=lambda f: f[0]); self.colours = colours; self.top = top; self.fmt, self.unit = fmt, unit
        self.labels = sorted({l for _, d in frames for l in d})
    def values(self, t):
        ts = [f[0] for f in self.frames]; i = bisect.bisect_right(ts, t) - 1
        if i < 0: return dict(self.frames[0][1])
        if i >= len(ts) - 1: return dict(self.frames[-1][1])
        (t0, a), (t1, b) = self.frames[i], self.frames[i + 1]; u = ease_io(prog(t, t0, t1))
        return {l: lerp(a.get(l, 0), b.get(l, 0), u) for l in self.labels}
    def rank(self, t):
        v = self.values(t); return {l: r for r, l in enumerate(sorted(v, key=lambda l: -v[l]))}, v
    def draw(self, ctx, x, y, w, h, t, th, label_size=44, smooth=0.25):
        # smooth rank positions by averaging ranks over a short window
        rs = [self.rank(t - smooth * j / 4)[0] for j in range(5)]; v = self.values(t)
        vmax = max(v.values()) or 1; slot = h / self.top; bh = slot * 0.72
        lab_w = max(text_size(l, label_size, th["font2"])[0] for l in self.labels) + 30
        for l in self.labels:
            r = sum(R[l] for R in rs) / len(rs)
            if r > self.top: continue
            a = clamp(self.top - r)
            yy = y + r * slot + slot / 2; col = self.colours.get(l, th["accent"])
            bw = (w - lab_w - 230) * v[l] / vmax; xr = x + w - lab_w
            rrect(ctx, xr - bw, yy - bh / 2, max(bw, 2), bh, bh * 0.2); ctx.set_source_rgba(col[0], col[1], col[2], a); ctx.fill()
            draw_text(ctx, l, x + w, yy, label_size, th["text"], th["font2"], anchor="r", alpha=a)
            counter(ctx, xr - bw - 18, yy, v[l], 1, 0, 0, int(bh * 0.62), th["text"], self.fmt, suffix=self.unit, anchor="r", font=th["font"], alpha=a)

def donut(ctx, x, y, r, parts, k, th, width=90, centre="", centre_size=110, gap=0.012, start=-math.pi / 2):
    tot = sum(p[0] for p in parts) or 1; a = start; K = ease_io(clamp(k))
    for v, col, _ in parts:
        sweep = 2 * math.pi * v / tot
        a0, a1 = a, a + sweep
        end = min(a1, start + 2 * math.pi * K)
        if end > a0 + gap:
            ctx.arc(x, y, r, a0 + gap, end - gap); ctx.set_source_rgba(*col); ctx.set_line_width(width); ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.stroke()
        a = a1
    if centre: draw_text(ctx, centre, x, y, centre_size, th["text"], th["font"], alpha=clamp(k * 2))

def line_chart(ctx, x, y, w, h, series, k, th, xlabels=None, ymax=None, width=8, dots=True, label_size=36):
    ymax = ymax or max(p[1] for s in series for p in s[0]) * 1.1; xs = [p[0] for s in series for p in s[0]]; x0, x1 = min(xs), max(xs)
    for j in range(5):
        yy = y + h - h * j / 4; ctx.move_to(x, yy); ctx.line_to(x + w, yy)
    ctx.set_source_rgba(*th["grid"]); ctx.set_line_width(2); ctx.stroke()
    if xlabels:
        for lx, lab in xlabels: draw_text(ctx, lab, x + w * (lx - x0) / (x1 - x0), y + h + 40, label_size, th["mute"], th["font2"])
    for pts, col, lab in series:
        P = [(x + w * (px - x0) / (x1 - x0), y + h - h * py / ymax) for px, py in pts]
        ctx.new_path(); head = polyline_partial(ctx, P, ease_io(k)); stroke(ctx, col, width)
        if dots and head:
            glow(ctx, head[0], head[1], 60, col, 0.5); ctx.arc(head[0], head[1], width * 1.4, 0, 2 * math.pi); fill(ctx, col)
            if lab and k > 0.98: draw_text(ctx, lab, head[0] - 20, head[1] - 50, label_size, col, th["font"], anchor="r")

def legend(ctx, x, y, items, th, k=1.0, size=42, gap=68, dot=26):
    """Vertical legend, right-aligned at x (RTL)."""
    for i, (col, lab) in enumerate(items):
        a = clamp(k * (len(items) + 2) - i)
        if a <= 0: continue
        yy = y + i * gap; rrect(ctx, x - dot, yy - dot / 2, dot, dot, 6); ctx.set_source_rgba(col[0], col[1], col[2], a); ctx.fill()
        draw_text(ctx, lab, x - dot - 18, yy, size, th["text"], th["font2"], anchor="r", alpha=a)

def stat_card(ctx, x, y, w, h, big, small, k, th, accent=None):
    if k <= 0: return
    accent = accent or th["accent"]; s = back(clamp(k)); ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.scale(s, s); ctx.translate(-x - w / 2, -y - h / 2)
    rrect(ctx, x, y + 10, w, h, 34); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    rrect(ctx, x, y, w, h, 34); ctx.set_source_rgba(*mix(th["bg1"], (1, 1, 1, 1), 0.06)); ctx.fill()
    rrect(ctx, x + w - 14, y + 24, 8, h - 48, 4); ctx.set_source_rgba(*accent); ctx.fill()
    draw_text(ctx, big, x + w - 50, y + h * 0.4, int(h * 0.36), accent, th["font"], anchor="r")
    draw_text(ctx, small, x + w - 50, y + h * 0.74, int(h * 0.15), th["mute"], th["font2"], anchor="r")
    ctx.restore()
