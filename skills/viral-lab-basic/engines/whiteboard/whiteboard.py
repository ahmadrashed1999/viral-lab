"""whiteboard.py — hand-drawn whiteboard / doodle explainer style on top of stage.py.

A Board is a big drawing surface (several screens) with a camera that pans between areas. Items are scheduled
declaratively and draw themselves stroke by stroke while a marker pen follows the drawing tip:

    B = Board(W=3240, H=3840)                       # 3 x 2 screens of 1080x1920
    B.cam = Track([(0, (540, 960, 1.0)), (4, (540, 960, 1.0)), (4.6, (1620, 960, 1.0))])   # (cx, cy, zoom)
    B.doodle(t0, dur, "sun", x, y, size, color=INK, fill=YELLOW)
    B.write(t0, dur, "ضو الشمس", x, y, size, color=BLUE)         # handwriting, right -> left
    B.arrow(t0, dur, (x0, y0), (x1, y1), bend=0.2, color=RED)
    B.circle(t0, dur, x, y, rx, ry) ; B.underline(t0, dur, x0, x1, y) ; B.highlight(t0, dur, x, y, w, h)
    B.path(t0, dur, [(x, y), ...]) ; B.hatch(t0, dur, polygon_pts, color)
    def draw(ctx, t, S): B.draw(ctx, t, S)

Icons (unit space): sun cloud bulb heart star person eye globe clock house magnifier chart gear book check cross
qmark exclaim phone coin rocket molecule prism drop leaf brain_simple money arrow_up arrow_down tooth bone fire."""
import math, functools
import cairo
from stage import *

INK = hexc("#1d1f24"); BLUE = hexc("#1f5fd1"); RED = hexc("#d8343a"); GREEN = hexc("#1e9e5a"); ORANGE = hexc("#f08a24")
YELLOW = hexc("#ffd23f"); PURPLE = hexc("#7a3fd1"); GREY = hexc("#8a8f98"); SKY = hexc("#5fb4ff")
PAPER = hexc("#fbfbf7")

# ------------------------------------------------------------------ icon library (unit coords, y down, ~[-1, 1])
def _circ(cx, cy, r, a0=0.0, a1=2 * math.pi, n=48, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def _poly(*pts, close=False): return list(pts) + ([pts[0]] if close else [])

def _icons():
    I = {}
    I["sun"] = ([_circ(0, 0, 0.45)] + [[(0.6 * math.cos(a), 0.6 * math.sin(a)), (0.95 * math.cos(a), 0.95 * math.sin(a))] for a in [i * math.pi / 6 for i in range(12)]], [_circ(0, 0, 0.45)])
    cl = _circ(-0.45, 0.1, 0.35, math.pi * 0.5, math.pi * 1.5, 20) + _circ(-0.05, -0.2, 0.45, math.pi, math.pi * 2, 24) + _circ(0.5, 0.05, 0.38, math.pi * 1.4, math.pi * 2.5, 20)
    cl += [(-0.45, 0.45)]
    I["cloud"] = ([cl], [cl])
    bulb = _circ(0, -0.25, 0.55, math.pi * 0.75, math.pi * 2.25, 40)
    I["bulb"] = ([bulb + [(0.2, 0.55), (-0.2, 0.55), bulb[0]], [(-0.2, 0.68), (0.2, 0.68)], [(-0.15, 0.8), (0.15, 0.8)], [(-0.12, 0.42), (-0.1, -0.1), (0, 0.0), (0.1, -0.1), (0.12, 0.42)]], [bulb + [(0.2, 0.55), (-0.2, 0.55)]])
    hp = [(0.8 * (16 * math.sin(a) ** 3) / 16, -0.8 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in [i * 2 * math.pi / 60 for i in range(61)]]
    I["heart"] = ([hp], [hp])
    st = [(0.9 * math.cos(-math.pi / 2 + i * 4 * math.pi / 5), 0.9 * math.sin(-math.pi / 2 + i * 4 * math.pi / 5)) for i in range(6)]
    I["star"] = ([st], [st])
    I["person"] = ([_circ(0, -0.68, 0.24), [(0, -0.44), (0, 0.3)], [(-0.45, -0.1), (0, -0.25), (0.45, -0.1)], [(-0.35, 0.95), (0, 0.3), (0.35, 0.95)]], [])
    eye = _circ(0, 0, 0.9, math.pi, 2 * math.pi, 24, 0.45) + _circ(0, 0, 0.9, 0, math.pi, 24, 0.45)
    I["eye"] = ([eye, _circ(0, 0, 0.3)], [_circ(0, 0, 0.3)])
    I["globe"] = ([_circ(0, 0, 0.85), _circ(0, 0, 0.35, n=40, ry=0.85), [(-0.85, 0), (0.85, 0)], _circ(0, -0.45, 0.72, math.pi * 0.0, math.pi * 1.0, 20, 0.0)[:1] + [(-0.72, -0.45), (0.72, -0.45)], [(-0.72, 0.45), (0.72, 0.45)]], [_circ(0, 0, 0.85)])
    I["clock"] = ([_circ(0, 0, 0.85), [(0, 0), (0, -0.55)], [(0, 0), (0.4, 0.2)]] + [[(0.72 * math.cos(a), 0.72 * math.sin(a)), (0.8 * math.cos(a), 0.8 * math.sin(a))] for a in [i * math.pi / 6 for i in range(12)]], [_circ(0, 0, 0.85)])
    hs = _poly((-0.7, -0.05), (-0.7, 0.85), (0.7, 0.85), (0.7, -0.05))
    I["house"] = ([hs, _poly((-0.9, 0.05), (0, -0.85), (0.9, 0.05)), _poly((-0.2, 0.85), (-0.2, 0.35), (0.2, 0.35), (0.2, 0.85))], [_poly((-0.7, -0.05), (0, -0.75), (0.7, -0.05), (0.7, 0.85), (-0.7, 0.85))])
    I["magnifier"] = ([_circ(-0.15, -0.15, 0.55), [(0.25, 0.25), (0.85, 0.85)]], [_circ(-0.15, -0.15, 0.55)])
    I["chart"] = ([_poly((-0.85, -0.9), (-0.85, 0.85), (0.9, 0.85)), _poly((-0.6, 0.85), (-0.6, 0.3), (-0.3, 0.3), (-0.3, 0.85)), _poly((-0.1, 0.85), (-0.1, -0.1), (0.2, -0.1), (0.2, 0.85)), _poly((0.4, 0.85), (0.4, -0.6), (0.7, -0.6), (0.7, 0.85))],
                  [_poly((-0.6, 0.85), (-0.6, 0.3), (-0.3, 0.3), (-0.3, 0.85)), _poly((-0.1, 0.85), (-0.1, -0.1), (0.2, -0.1), (0.2, 0.85)), _poly((0.4, 0.85), (0.4, -0.6), (0.7, -0.6), (0.7, 0.85))])
    g = []
    for i in range(48):
        a = i * 2 * math.pi / 48; r = 0.85 if (i // 3) % 2 == 0 else 0.65; g.append((r * math.cos(a), r * math.sin(a)))
    g.append(g[0]); I["gear"] = ([g, _circ(0, 0, 0.25)], [g])
    I["book"] = ([_poly((0, -0.6), (-0.9, -0.75), (-0.9, 0.65), (0, 0.8), (0.9, 0.65), (0.9, -0.75), (0, -0.6)), [(0, -0.6), (0, 0.8)], [(-0.7, -0.35), (-0.2, -0.28)], [(-0.7, -0.05), (-0.2, 0.02)], [(0.2, -0.28), (0.7, -0.35)], [(0.2, 0.02), (0.7, -0.05)]],
                 [_poly((0, -0.6), (-0.9, -0.75), (-0.9, 0.65), (0, 0.8), (0.9, 0.65), (0.9, -0.75))])
    I["check"] = ([[(-0.8, 0.0), (-0.25, 0.6), (0.85, -0.7)]], [])
    I["cross"] = ([[(-0.7, -0.7), (0.7, 0.7)], [(0.7, -0.7), (-0.7, 0.7)]], [])
    qm = _circ(0, -0.35, 0.45, math.pi * 1.05, math.pi * 2.35, 28) + [(0.0, 0.25), (0.0, 0.45)]
    I["qmark"] = ([qm, _circ(0, 0.78, 0.07, n=12)], [])
    I["exclaim"] = ([[(0, -0.9), (0, 0.4)], _circ(0, 0.78, 0.07, n=12)], [])
    ph = _poly((-0.45, -0.9), (0.45, -0.9), (0.45, 0.9), (-0.45, 0.9), (-0.45, -0.9))
    I["phone"] = ([ph, _poly((-0.35, -0.72), (0.35, -0.72), (0.35, 0.6), (-0.35, 0.6), (-0.35, -0.72)), _circ(0, 0.75, 0.07, n=12)], [_poly((-0.35, -0.72), (0.35, -0.72), (0.35, 0.6), (-0.35, 0.6))])
    I["coin"] = ([_circ(0, 0, 0.8), _circ(0, 0, 0.6), [(0.2, -0.3), (-0.15, -0.3), (-0.2, -0.05), (0.2, 0.05), (0.15, 0.3), (-0.2, 0.3)], [(0, -0.45), (0, 0.45)]], [_circ(0, 0, 0.8)])
    rk = _poly((0, -0.95), (0.3, -0.5), (0.3, 0.45), (-0.3, 0.45), (-0.3, -0.5), (0, -0.95))
    I["rocket"] = ([rk, _circ(0, -0.2, 0.13), _poly((-0.3, 0.1), (-0.6, 0.6), (-0.3, 0.45)), _poly((0.3, 0.1), (0.6, 0.6), (0.3, 0.45)), _poly((-0.15, 0.55), (0, 0.95), (0.15, 0.55))], [rk])
    I["molecule"] = ([_circ(-0.35, 0, 0.35), _circ(0.45, -0.15, 0.25), _circ(0.25, 0.55, 0.2), [(-0.02, -0.07), (0.2, -0.12)], [(-0.1, 0.27), (0.12, 0.42)]], [_circ(-0.35, 0, 0.35), _circ(0.45, -0.15, 0.25), _circ(0.25, 0.55, 0.2)])
    pr = _poly((0, -0.85), (0.85, 0.7), (-0.85, 0.7), (0, -0.85))
    I["prism"] = ([pr], [pr])
    dr = [(0, -0.95)] + _circ(0, 0.25, 0.55, -0.1 * math.pi, 1.1 * math.pi, 30) + [(0, -0.95)]
    I["drop"] = ([dr], [dr])
    lf = _circ(0, 0, 0.85, -math.pi * 0.75, math.pi * 0.25, 24, 0.45)
    I["leaf"] = ([[(-0.7, 0.7), (0.7, -0.7)], [(-0.6, 0.6)] + [(0.1 * math.cos(a) - 0.0, 0.0) for a in []] + [(-0.1, -0.5), (0.6, -0.6), (0.5, 0.1), (-0.6, 0.6)]], [[(-0.6, 0.6), (-0.1, -0.5), (0.6, -0.6), (0.5, 0.1), (-0.6, 0.6)]])
    br = _circ(-0.25, -0.1, 0.5, math.pi * 0.5, math.pi * 1.6, 20) + _circ(0.25, -0.1, 0.5, math.pi * 1.4, math.pi * 2.5, 20)
    I["brain_simple"] = ([br + [br[0]], [(0, -0.6), (0, 0.4)], [(-0.45, -0.25), (-0.2, -0.1), (-0.45, 0.1)], [(0.45, -0.25), (0.2, -0.1), (0.45, 0.1)]], [br])
    bag = _circ(0, 0.25, 0.65, -0.2 * math.pi, 1.2 * math.pi, 30)
    I["money"] = ([bag + [(-0.2, -0.45), (0.2, -0.45), bag[0]], [(-0.25, -0.6), (0.25, -0.6)], [(0.15, 0.0), (-0.12, 0.0), (-0.15, 0.2), (0.15, 0.3), (0.12, 0.5), (-0.15, 0.5)], [(0, -0.1), (0, 0.6)]], [bag])
    I["arrow_up"] = ([[(0, 0.9), (0, -0.9)], [(-0.5, -0.4), (0, -0.9), (0.5, -0.4)]], [])
    I["arrow_down"] = ([[(0, -0.9), (0, 0.9)], [(-0.5, 0.4), (0, 0.9), (0.5, 0.4)]], [])
    th = [(-0.6, -0.6), (-0.3, -0.8), (0, -0.65), (0.3, -0.8), (0.6, -0.6), (0.55, 0.1), (0.35, 0.85), (0.15, 0.2), (-0.15, 0.2), (-0.35, 0.85), (-0.55, 0.1), (-0.6, -0.6)]
    I["tooth"] = ([th], [th])
    bn = _circ(-0.6, -0.15, 0.18, math.pi * 0.2, math.pi * 1.8, 12)[:] + [(0.5, -0.12)] + _circ(0.62, 0.0, 0.18, -math.pi * 0.8, math.pi * 0.8, 12) + [(-0.5, 0.12)]
    I["bone"] = ([bn + [bn[0]]], [bn])
    fi = [(0, 0.9), (-0.55, 0.45), (-0.45, -0.1), (-0.2, 0.15), (-0.15, -0.55), (0.1, -0.9), (0.15, -0.35), (0.35, -0.5), (0.55, 0.05), (0.5, 0.45), (0, 0.9)]
    I["fire"] = ([fi], [fi])
    return I
ICONS = _icons()

# ------------------------------------------------------------------ drawing helpers
def _wobble(pts, amp, seed):
    """Hand-drawn jitter: low-frequency perpendicular offset (deterministic)."""
    if len(pts) < 2 or amp <= 0: return pts
    out = []; n = len(pts)
    ph1, ph2 = rnd(seed, 1) * 6.28, rnd(seed, 2) * 6.28
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        f = i / max(1, n - 1); o = amp * (math.sin(f * 7.0 + ph1) * 0.6 + math.sin(f * 17.0 + ph2) * 0.4)
        out.append((x - dy / L * o, y + dx / L * o))
    return out

def _resample(pts, step=6.0):
    """Even spacing so wobble and partial drawing behave the same on any shape."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b); n = max(1, int(d / step))
        for k in range(1, n + 1): out.append((lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)))
    return out

def _length(pts): return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))

def marker_stroke(ctx, pts, k, col, width):
    """Partial marker stroke with slightly rough edge; returns tip point."""
    if k <= 0 or len(pts) < 2: return None
    ctx.new_path(); tip = polyline_partial(ctx, pts, k)
    ctx.set_source_rgba(col[0], col[1], col[2], 0.18); ctx.set_line_width(width * 1.35); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*col); ctx.set_line_width(width); ctx.stroke()
    return tip

def pen(ctx, x, y, col, t, scale=1.0, alpha=1.0):
    """Whiteboard marker with its tip at (x, y) (screen space)."""
    if alpha <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.95 + 0.04 * math.sin(t * 9)); ctx.scale(scale, scale)
    ctx.push_group()
    # shadow
    ctx.save(); ctx.translate(26, 34); rrect(ctx, 20, -27, 330, 54, 27); ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill(); ctx.restore()
    ctx.move_to(0, 0); ctx.line_to(34, -14); ctx.line_to(34, 14); ctx.close_path(); fill(ctx, mix(col, (0, 0, 0, 1), 0.35))       # felt tip
    ctx.move_to(30, -20); ctx.line_to(70, -27); ctx.line_to(70, 27); ctx.line_to(30, 20); ctx.close_path(); fill(ctx, hexc("#d9dce1"))  # cone
    rrect(ctx, 66, -27, 220, 54, 10)
    g = cairo.LinearGradient(0, -27, 0, 27); g.add_color_stop_rgba(0, 0.99, 0.99, 1, 1); g.add_color_stop_rgba(0.5, 0.88, 0.9, 0.93, 1); g.add_color_stop_rgba(1, 0.72, 0.75, 0.8, 1)
    ctx.set_source(g); ctx.fill()
    rrect(ctx, 150, -24, 60, 48, 6); ctx.set_source_rgba(*col); ctx.fill()                                                         # label band
    rrect(ctx, 280, -30, 92, 60, 18)
    g = cairo.LinearGradient(0, -30, 0, 30); g.add_color_stop_rgba(0, *mix(col, (1, 1, 1, 1), 0.35)); g.add_color_stop_rgba(1, *mix(col, (0, 0, 0, 1), 0.25))
    ctx.set_source(g); ctx.fill()                                                                                                    # cap end
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def hatch_poly(ctx, poly, col, k=1.0, spacing=16, width=5, angle=-0.6, seed=0):
    """Fill a closed polygon with marker hatching, revealed line by line (k)."""
    if k <= 0 or len(poly) < 3: return
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    R = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + spacing
    ctx.save(); ctx.move_to(*poly[0]); [ctx.line_to(*p) for p in poly[1:]]; ctx.close_path(); ctx.clip()
    n = int(2 * R / spacing); ca, sa = math.cos(angle), math.sin(angle)
    ctx.set_source_rgba(col[0], col[1], col[2], col[3] * 0.55); ctx.set_line_width(width); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(int(n * clamp(k)) + 1):
        o = -R + i * spacing + (rnd(i, seed) - 0.5) * spacing * 0.3
        x0, y0 = cx + ca * (-R) - sa * o, cy + sa * (-R) + ca * o; x1, y1 = cx + ca * R - sa * o, cy + sa * R + ca * o
        ctx.move_to(x0, y0); ctx.line_to(x1, y1)
    ctx.stroke(); ctx.restore()

@functools.lru_cache(maxsize=256)
def _ink_text(s, size, font, col):
    m = text_rgba(s, size, col, font); return surface_from(m), m.shape[1], m.shape[0]

# ------------------------------------------------------------------ the board
class Board:
    def __init__(self, W=3240, H=3840, paper=PAPER, ghosts=True, seed=4):
        self.W, self.H, self.paper, self.seed = W, H, paper, seed
        self.items = []; self.cam = Track([(0, (540.0, 960.0, 1.0))]); self.ghosts = ghosts
        self.pen_color = INK; self.font = "Marhey-700"; self.width = 9; self.wob = 3.0
    # ---------- scheduling API
    def _add(self, **kw): self.items.append(kw); return kw
    def doodle(self, t0, dur, name, x, y, size, color=None, fill=None, width=None, rot=0.0, fill_dur=0.6):
        strokes, fills = ICONS[name]
        ca, sa = math.cos(rot), math.sin(rot)
        tf = lambda p: (x + size * (p[0] * ca - p[1] * sa), y + size * (p[0] * sa + p[1] * ca))
        sts = [_wobble(_resample([tf(p) for p in s]), self.wob, (len(self.items), i)) for i, s in enumerate(strokes)]
        fls = [[tf(p) for p in f] for f in fills] if fill else []
        return self._add(kind="strokes", t0=t0, dur=dur, strokes=sts, color=color or INK, width=width or self.width, fills=fls, fill=fill, fill_dur=fill_dur)
    def path(self, t0, dur, pts, color=None, width=None, wobble=True):
        p = _resample(pts); p = _wobble(p, self.wob, len(self.items)) if wobble else p
        return self._add(kind="strokes", t0=t0, dur=dur, strokes=[p], color=color or INK, width=width or self.width, fills=[], fill=None, fill_dur=0)
    def arrow(self, t0, dur, a, b, bend=0.15, color=None, width=None, head=34):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; dx, dy = b[0] - a[0], b[1] - a[1]
        c = (mx - dy * bend, my + dx * bend)
        pts = [((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1]) for u in [i / 30 for i in range(31)]]
        ex, ey = pts[-1][0] - pts[-3][0], pts[-1][1] - pts[-3][1]; L = math.hypot(ex, ey) or 1; ex, ey = ex / L, ey / L
        h1 = [(b[0] - head * (ex * 0.9 - ey * 0.55), b[1] - head * (ey * 0.9 + ex * 0.55)), b, (b[0] - head * (ex * 0.9 + ey * 0.55), b[1] - head * (ey * 0.9 - ex * 0.55))]
        main = _wobble(_resample(pts), self.wob * 0.6, len(self.items))
        return self._add(kind="strokes", t0=t0, dur=dur, strokes=[main, _resample(h1, 4)], color=color or INK, width=width or self.width, fills=[], fill=None, fill_dur=0, split=0.8)
    def circle(self, t0, dur, x, y, rx, ry=None, color=None, width=None, turns=1.12):
        ry = rx if ry is None else ry
        pts = [(x + rx * (1 + 0.04 * math.sin(a * 3)) * math.cos(a - 2.2), y + ry * (1 + 0.05 * math.cos(a * 2)) * math.sin(a - 2.2)) for a in [i * 2 * math.pi * turns / 80 for i in range(81)]]
        return self._add(kind="strokes", t0=t0, dur=dur, strokes=[pts], color=color or RED, width=width or self.width, fills=[], fill=None, fill_dur=0)
    def underline(self, t0, dur, x0, x1, y, color=None, width=None, squiggle=False):
        n = 40; pts = [(lerp(x1, x0, i / n), y + (8 * math.sin(i / n * 18) if squiggle else 4 * math.sin(i / n * 3))) for i in range(n + 1)]   # RTL: draw right -> left
        return self._add(kind="strokes", t0=t0, dur=dur, strokes=[pts], color=color or RED, width=width or self.width, fills=[], fill=None, fill_dur=0)
    def highlight(self, t0, dur, x, y, w, h, color=None):
        return self._add(kind="highlight", t0=t0, dur=dur, x=x, y=y, w=w, h=h, color=color or YELLOW)
    def hatch(self, t0, dur, poly, color=None, spacing=16, width=5):
        return self._add(kind="hatch", t0=t0, dur=dur, poly=poly, color=color or SKY, spacing=spacing, hw=width)
    def write(self, t0, dur, s, x, y, size, color=None, font=None, anchor="c"):
        return self._add(kind="text", t0=t0, dur=dur, s=s, x=x, y=y, size=size, color=color or INK, font=font or self.font, anchor=anchor)
    def erase(self, t0, dur, x, y, w, h):
        """Wipe an area clean (an eraser pass)."""
        return self._add(kind="erase", t0=t0, dur=dur, x=x, y=y, w=w, h=h)
    # ---------- rendering
    def _paper(self, ctx):
        ctx.rectangle(-4000, -4000, self.W + 8000, self.H + 8000); ctx.set_source_rgba(*self.paper); ctx.fill()
        if self.ghosts:                                             # faint ghost marks of old erased drawings
            for i in range(40):
                x, y = rnd(i, self.seed) * self.W, rnd(i, self.seed + 1) * self.H; w = 120 + 260 * rnd(i, self.seed + 2)
                ctx.move_to(x, y); ctx.curve_to(x + w * 0.3, y - 30, x + w * 0.6, y + 30, x + w, y - 10)
                ctx.set_source_rgba(0.5, 0.52, 0.56, 0.05); ctx.set_line_width(10); ctx.stroke()
    def _erased(self, it, t):
        """Is this item wiped by a later erase pass at time t? (returns 0..1 visibility)"""
        v = 1.0
        for e in self.items:
            if e["kind"] != "erase" or e["t0"] < it["t0"] or t < e["t0"]: continue
            bx = self._bbox(it)
            if bx and bx[0] >= e["x"] and bx[2] <= e["x"] + e["w"] and bx[1] >= e["y"] and bx[3] <= e["y"] + e["h"]:
                v = min(v, 1 - clamp((t - e["t0"]) / e["dur"]))
        return v
    def _bbox(self, it):
        if it["kind"] == "strokes":
            ps = [p for s in it["strokes"] for p in s]; return (min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps))
        if it["kind"] == "text":
            _, w, h = _ink_text(it["s"], it["size"], it["font"], tuple(it["color"])); return (it["x"] - w / 2, it["y"] - h / 2, it["x"] + w / 2, it["y"] + h / 2)
        if it["kind"] in ("highlight", "erase"): return (it["x"], it["y"], it["x"] + it["w"], it["y"] + it["h"])
        if it["kind"] == "hatch":
            xs = [p[0] for p in it["poly"]]; ys = [p[1] for p in it["poly"]]; return (min(xs), min(ys), max(xs), max(ys))
    def view(self, t, S):
        cx, cy, z = self.cam(t); return cx, cy, z
    def to_screen(self, p, t, S):
        cx, cy, z = self.view(t, S); return (S.W / 2 + (p[0] - cx) * z, S.H / 2 + (p[1] - cy) * z)
    def draw(self, ctx, t, S, pen_on=True):
        cx, cy, z = self.view(t, S)
        ctx.save(); ctx.translate(S.W / 2, S.H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)
        self._paper(ctx)
        tip, tip_col, active = None, INK, False
        for it in sorted(self.items, key=lambda i: (i["kind"] not in ("highlight", "hatch"), i["t0"])):
            if t < it["t0"] or it["kind"] == "erase": continue
            vis = self._erased(it, t)
            if vis <= 0.001: continue
            k = clamp((t - it["t0"]) / it["dur"]); ctx.push_group()
            if it["kind"] == "strokes":
                sk = k * (1.0 if not it["fill"] else 1.0); total = sum(_length(s) for s in it["strokes"]) or 1; acc = 0
                if it["fill"]:
                    kf = clamp((t - it["t0"] - it["dur"]) / max(it["fill_dur"], 1e-3))
                    for i, f in enumerate(it["fills"]): hatch_poly(ctx, f, it["fill"], kf, seed=i)
                for s in it["strokes"]:
                    L = _length(s); ks = clamp((sk * total - acc) / L) if L else 1; acc += L
                    p = marker_stroke(ctx, s, ks, it["color"], it["width"])
                    if p and 0 < ks < 0.999 and k < 1: tip, tip_col, active = p, it["color"], True
            elif it["kind"] == "hatch":
                hatch_poly(ctx, it["poly"], it["color"], k, it["spacing"], it["hw"])
                if 0 < k < 1:
                    xs = [p[0] for p in it["poly"]]; ys = [p[1] for p in it["poly"]]
                    tip, tip_col, active = (lerp(min(xs), max(xs), k), lerp(max(ys), min(ys), k)), it["color"], True
            elif it["kind"] == "highlight":
                ctx.rectangle(it["x"] + it["w"] * (1 - ease_out(k)), it["y"], it["w"] * ease_out(k), it["h"])   # RTL swipe
                ctx.set_source_rgba(it["color"][0], it["color"][1], it["color"][2], 0.55); ctx.fill()
            elif it["kind"] == "text":
                srf, w, h = _ink_text(it["s"], it["size"], it["font"], tuple(it["color"]))
                ox = {"c": -w / 2, "r": -w, "l": 0}[it["anchor"]]; x0, y0 = it["x"] + ox, it["y"] - h / 2
                kk = ease_io(k) if k < 1 else 1
                ctx.save(); ctx.rectangle(x0 + w * (1 - kk) - 1, y0 - 10, w * kk + 2, h + 20); ctx.clip(); ctx.set_source_surface(srf, x0, y0); ctx.paint(); ctx.restore()
                if 0 < k < 1: tip, tip_col, active = (x0 + w * (1 - kk), it["y"] + it["size"] * 0.12 * math.sin(t * 38)), it["color"], True
            ctx.pop_group_to_source(); ctx.paint_with_alpha(vis)
        for e in self.items:                                      # eraser pad while erasing
            if e["kind"] == "erase" and e["t0"] <= t < e["t0"] + e["dur"]:
                k = (t - e["t0"]) / e["dur"]; ex = e["x"] + e["w"] * (0.5 + 0.45 * math.sin(k * 14)); ey = e["y"] + e["h"] * k
                rrect(ctx, ex - 110, ey - 50, 220, 100, 18); fill(ctx, hexc("#3a3f4a")); rrect(ctx, ex - 110, ey + 26, 220, 24, 8); fill(ctx, hexc("#e9e2d0"))
        ctx.restore()
        p, col, a = (tip, tip_col, 1.0) if active else self._idle_pen(t)
        if pen_on and p is not None and a > 0.01:
            sx, sy = S.W / 2 + (p[0] - cx) * z, S.H / 2 + (p[1] - cy) * z
            pen(ctx, sx, sy, col, t, 0.95, a)
    # ---------- pen between strokes + automatic sound
    def _anchors(self):
        out = []
        for it in self.items:
            k = it["kind"]
            if k == "strokes": st, en = it["strokes"][0][0], it["strokes"][-1][-1]
            elif k == "text":
                _, w, h = _ink_text(it["s"], it["size"], it["font"], tuple(it["color"])); ox = {"c": -w / 2, "r": -w, "l": 0}[it["anchor"]]
                st, en = (it["x"] + ox + w, it["y"]), (it["x"] + ox, it["y"])
            elif k == "hatch":
                xs = [q[0] for q in it["poly"]]; ys = [q[1] for q in it["poly"]]; st, en = (min(xs), max(ys)), (max(xs), min(ys))
            else: continue
            out.append((it["t0"], it["t0"] + it["dur"], st, en, it["color"]))
        return sorted(out, key=lambda a: a[0])
    def _idle_pen(self, t, travel=0.9, fade=0.3):
        A = self._anchors(); prev = max((a for a in A if a[1] <= t), key=lambda a: a[1], default=None); nxt = min((a for a in A if a[0] > t), key=lambda a: a[0], default=None)
        if prev and nxt and nxt[0] - prev[1] <= travel:
            u = ease_io(prog(t, prev[1], nxt[0])); p = (lerp(prev[3][0], nxt[2][0], u), lerp(prev[3][1], nxt[2][1], u) - 60 * math.sin(math.pi * u))
            return p, mix(prev[4], nxt[4], u), 1.0
        if prev and t - prev[1] < fade: return (prev[3][0] + 80 * (t - prev[1]) / fade, prev[3][1] - 80 * (t - prev[1]) / fade), prev[4], 1 - (t - prev[1]) / fade
        if nxt and nxt[0] - t < fade: return (nxt[2][0] + 80 * (nxt[0] - t) / fade, nxt[2][1] - 80 * (nxt[0] - t) / fade), nxt[4], 1 - (nxt[0] - t) / fade
        return None, INK, 0.0
    def sfx(self, gain=-14):
        """Marker scribble for every stroke/text item and eraser rub for erase passes -> SFX events."""
        ev = []
        for it in self.items:
            if it["kind"] in ("strokes", "text", "hatch"): ev.append([it["t0"], "proc:scribble", {"dur": it["dur"], "gain": gain}])
            elif it["kind"] == "erase": ev.append([it["t0"], "proc:erase", {"dur": it["dur"], "gain": gain + 2}])
        return ev
