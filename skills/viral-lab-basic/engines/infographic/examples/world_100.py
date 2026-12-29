"""Demo (infographic style): لو العالم 100 شخص — UN World Population Prospects 2024. 28.5 s, 9:16, 30 fps."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "common"), os.path.join(HERE, "..")]
from stage import *
from infographic import *

NAME = "world-100"; S = Stage(dur=28.5, fps=30, grain=0.02); MOOD = "calm"; TH = THEMES["ink"]
C = dict(asia=hexc("#ff5d73"), africa=hexc("#ffb547"), europe=hexc("#4c9bff"), latam=hexc("#4dd4ac"), na=hexc("#a78bfa"), oce=hexc("#22d3ee"), grey=hexc("#3a4259"))
GROUPS = [(59, C["asia"], "آسيا"), (18, C["africa"], "أفريقيا"), (9, C["europe"], "أوروبا"), (8, C["latam"], "أمريكا اللاتينية"), (5, C["na"], "أمريكا الشمالية"), (1, C["oce"], "أوقيانوسيا")]
REVEAL = [4.2, 10.0, 11.6, 13.0, 15.2, 16.4]          # when each group gets its colour

CAPS = Captions([(0.2, 3.9, "لو العالم كان *100 شخص* بس…"),
                 (4.2, 9.7, "*59* منهم عايشين بآسيا"),
                 (10.0, 14.9, "*18* بأفريقيا… *9* بأوروبا… و *8* بأمريكا اللاتينية"),
                 (15.2, 17.6, "و *5* بس بأمريكا الشمالية… و *1* بأوقيانوسيا"),
                 (17.9, 22.9, "سنة 1950: أوروبا *22*… وأفريقيا *9* بس"),
                 (23.2, 28.4, "وبـ 2050 تقريباً *ربع* البشر رح يكونوا بأفريقيا")], y=0.8, max_w=900, size=70)

def coloured_groups(t):
    out = []
    for (n, c, lab), tr in zip(GROUPS, REVEAL):
        u = prog(t, tr, tr + 0.8); out.append((n, mix(C["grey"], c, u), lab))
    return out

def current_group(t):
    i = max((j for j, tr in enumerate(REVEAL) if t >= tr), default=-1); return i

def s_grid(ctx, t, S):
    background(ctx, S, t, TH)
    i = current_group(t)
    dim = {j for j in range(len(GROUPS)) if i >= 0 and j != i and t < 17.0} if 4.2 <= t else None
    pictograph(ctx, 120, 360, coloured_groups(t), prog(t, 0.1, 2.6), t, TH, cols=10, cell=84, dim=dim)
    if t < 4.2:
        counter(ctx, 540, 230, 100, t, 0.1, 2.5, 150, TH["text"], suffix=" شخص")
    elif i >= 0:
        n, c, lab = GROUPS[i]; tr = REVEAL[i]; a = prog(t, tr, tr + 0.25)
        counter(ctx, 640, 225, n, t, tr, 0.6, 150, c, alpha=a, anchor="l")
        draw_text(ctx, lab, 600, 235, 80, TH["text"], TH["font"], anchor="r", alpha=a, scale=0.9 + 0.1 * back(a))
    if t >= 16.9:
        legend(ctx, 960, 1245, [(c, f"{lab} {n}") for n, c, lab in GROUPS[:3]], TH, prog(t, 16.9, 17.3), size=34, gap=52, dot=22)
        legend(ctx, 470, 1245, [(c, f"{lab} {n}") for n, c, lab in GROUPS[3:]], TH, prog(t, 17.0, 17.4), size=34, gap=52, dot=22)

def s_1950(ctx, t, S):
    background(ctx, S, t, TH)
    draw_text(ctx, "حصّة من سكان العالم (%)", 540, 230, 56, TH["mute"], TH["font2"], alpha=prog(t, 17.9, 18.3))
    k1 = prog(t, 18.1, 19.4); k2 = prog(t, 20.2, 21.5)
    draw_text(ctx, "1950", 760, 340, 90, TH["text"], TH["font"], alpha=prog(t, 18.0, 18.3))
    draw_text(ctx, "2024", 320, 340, 90, TH["text"], TH["font"], alpha=prog(t, 20.0, 20.3))
    bars(ctx, 560, 420, 400, 900, [("أوروبا", 22, C["europe"]), ("أفريقيا", 9, C["africa"])], k1, TH, horizontal=False, vmax=24, label_size=44)
    bars(ctx, 120, 420, 400, 900, [("أوروبا", 9.2, C["europe"]), ("أفريقيا", 18.4, C["africa"])], k2, TH, horizontal=False, vmax=24, label_size=44, fmt="{:.1f}")
    ctx.move_to(540, 400); ctx.line_to(540, 1330); ctx.set_source_rgba(*TH["grid"]); ctx.set_line_width(3); ctx.stroke()
    if t > 21.6:                                                      # swap arrows
        a = prog(t, 21.6, 22.0); draw_text(ctx, "انقلبت!", 540, 1370, 64, TH["accent"], TH["font"], alpha=a, scale=0.6 + 0.4 * back(a))

def s_2050(ctx, t, S):
    background(ctx, S, t, TH)
    draw_text(ctx, "2050", 540, 250, 120, TH["text"], TH["font"], alpha=prog(t, 23.1, 23.4))
    draw_text(ctx, "توقّعات الأمم المتحدة", 540, 360, 48, TH["mute"], TH["font2"], alpha=prog(t, 23.2, 23.6))
    k = prog(t, 23.5, 25.2)
    donut(ctx, 540, 800, 300, [(25.5, C["africa"], "أفريقيا"), (74.5, C["grey"], "")], k, TH, width=110)
    counter(ctx, 540, 790, 25.5, t, 23.5, 1.7, 140, C["africa"], fmt="{:.1f}%")
    draw_text(ctx, "أفريقيا", 540, 910, 60, TH["text"], TH["font2"], alpha=prog(t, 24.6, 25.0))
    for j in range(4):                                                # 4 people, 1 highlighted = "a quarter"
        a = prog(t, 25.6 + j * 0.15, 25.9 + j * 0.15); col = C["africa"] if j == 0 else C["grey"]
        ctx.save(); ctx.translate(840 - j * 200, 1330); s = back(a); ctx.scale(s, s); person(ctx, 0, 0, 170, col, a); ctx.restore()

S.scenes = [(0.0, 17.6, s_grid), (17.6, 23.0, s_1950), (23.0, 28.6, s_2050)]
S.transitions = {17.6: ("whip", 0.45), 23.0: ("zoom", 0.5)}

def ui(ctx, t, S):
    rrect(ctx, 60, 70, S.W - 210, 8, 4); ctx.set_source_rgba(1, 1, 1, 0.12); ctx.fill()
    rrect(ctx, 60, 70, (S.W - 210) * t / S.dur, 8, 4); ctx.set_source_rgba(*TH["accent"]); ctx.fill()
    draw_text(ctx, "المصدر: الأمم المتحدة 2024", 540, 1880, 30, TH["mute"], TH["font2"], alpha=0.8)

SFX = [[0.1, "data-countup-medium", {"gain": -10}], [2.6, "data-number-land", {"gain": -7}]]
SFX += [[tr, "pop-medium-in", {"gain": -7}] for tr in REVEAL] + [[tr + 0.6, "data-number-land", {"gain": -9}] for tr in REVEAL]
SFX += [[17.6, "whoosh-fast-soft", {"gain": -6}], [18.1, "transform-grow", {"gain": -9}], [20.2, "transform-grow", {"gain": -9}], [21.6, "boom-hit-soft", {"gain": -6}],
        [23.0, "move-zoom-in", {"gain": -7}], [23.5, "data-countup-medium", {"gain": -10}], [25.2, "data-number-land", {"gain": -6}], [25.6, "tone-step-1", {"gain": -10}],
        [25.75, "tone-step-2", {"gain": -10}], [25.9, "tone-step-3", {"gain": -10}], [26.05, "tone-step-5", {"gain": -8}]]

if __name__ == "__main__":
    S.cli(sys.modules[__name__])
