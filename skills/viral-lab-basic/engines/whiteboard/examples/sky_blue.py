"""Demo (whiteboard style): ليش السما زرقا؟ — 28.5 s, 9:16, 30 fps. Board of 3 x 2 screens, camera pans panel to panel,
ends on a zoom-out reveal of the whole board. Facts: Rayleigh scattering (see engines/FACTS.md)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "common"), os.path.join(HERE, "..")]
from stage import *
from whiteboard import *

NAME = "sky-blue"; S = Stage(dur=28.5, fps=30, grain=0.012, vignette=0.18); MOOD = "calm"
B = Board(3240, 3840)
P = {1: (540, 960), 2: (1620, 960), 3: (2700, 960), 4: (2700, 2880), 5: (1620, 2880)}
def at(p, dx, dy): return (P[p][0] - 540 + dx, P[p][1] - 960 + dy)            # panel-local coords (0..1080, 0..1920)

CAPS = Captions([(0.2, 3.4, "ليش السما *زرقا*… وبالمغرب بتصير *حمرا*؟"),
                 (3.8, 8.9, "ضو الشمس أبيض… بس فيه *كل الألوان* مخلوطة"),
                 (9.4, 14.7, "لما يضرب بجزيئات الهوا… *الأزرق* بيتشتت أكثر بكثير من *الأحمر*"),
                 (15.2, 20.7, "فبيجيك الأزرق من كل زاوية بالسما… فتشوفها *زرقا*"),
                 (21.2, 25.3, "بس بالمغرب، الضو بيقطع مسافة *أطول* بالهوا… فبيضل *الأحمر والبرتقالي*"),
                 (25.8, 28.4, "يعني السما مش ملونة… هي *ضو مبعثر*")],
                y=0.8, max_w=920, size=68, color=INK, stroke=0, hi=YELLOW, hi_text=INK)

# ---- panel 1: hook
x, y = at(1, 540, 300); B.write(-0.45, 1.2, "ليش السما", x, y, 130)
x, y = at(1, 540, 470); B.write(0.85, 0.5, "زرقا؟", x, y, 170, BLUE)
x, y = at(1, 300, 800); B.doodle(1.35, 0.6, "cloud", x, y, 170)
x, y = at(1, 800, 760); B.doodle(1.6, 0.65, "sun", x, y, 150, fill=YELLOW, fill_dur=0.4)
B.path(2.3, 0.5, [at(1, 980, 1150), at(1, 700, 1110), at(1, 400, 1170), at(1, 100, 1130)])
x, y = at(1, 540, 1020); B.write(2.6, 0.45, "حمرا؟", x, y, 120, RED)
x, y = at(1, 540, 1095); B.underline(3.05, 0.35, x - 150, x + 150, y, RED, squiggle=True)
# ---- panel 2: white light = all colours
x, y = at(2, 230, 520); B.doodle(4.2, 0.7, "sun", x, y, 160, fill=YELLOW, fill_dur=0.4)
x, y = at(2, 620, 560); B.doodle(5.0, 0.5, "prism", x, y, 150, fill=hexc("#cfe8ff"), fill_dur=0.3)
B.arrow(5.6, 0.4, at(2, 420, 540), at(2, 520, 555), bend=0.0, width=8)
cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
for i, c in enumerate(cols):
    B.path(6.1 + i * 0.12, 0.35, [at(2, 700, 560 + i * 6), at(2, 1000, 330 + i * 95)], c, width=14, wobble=False)
x, y = at(2, 540, 960); B.write(7.3, 0.8, "كل الألوان", x, y, 120)
x, y = at(2, 540, 1080); B.underline(8.15, 0.4, x - 280, x + 280, y, RED, squiggle=True)
# ---- panel 3: scattering
mol = [(260, 480), (620, 400), (880, 640), (450, 760), (760, 900), (300, 1000)]
for i, (mx, my) in enumerate(mol):
    x, y = at(3, mx, my); B.doodle(9.8 + i * 0.22, 0.3, "molecule", x, y, 62, color=GREY, width=7)
B.arrow(11.2, 0.45, at(3, 30, 470), at(3, 190, 480), bend=0.0, color=BLUE)
for i, ang in enumerate([-2.4, -1.4, -0.4, 0.6, 1.6, 2.6]):
    sx, sy = at(3, 260, 480); B.arrow(11.75 + i * 0.12, 0.3, (sx + 70 * math.cos(ang), sy + 70 * math.sin(ang)), (sx + 230 * math.cos(ang), sy + 230 * math.sin(ang)), bend=0.1, color=BLUE, width=7, head=24)
B.arrow(12.7, 0.7, at(3, 30, 1180), at(3, 1040, 1180), bend=0.0, color=RED)
x, y = at(3, 540, 1110); B.write(13.3, 0.5, "الأحمر بيكمل", x, y, 64, RED)
x, y = at(3, 540, 220); B.write(13.8, 0.7, "الأزرق بيتشتت!", x, y, 92, BLUE)
# ---- panel 4: you see blue from everywhere
x, y = at(4, 540, 1050); B.doodle(15.6, 0.6, "person", x, y, 210)
B.hatch(16.3, 1.0, [at(4, 60, 160), at(4, 1020, 160), at(4, 1020, 620), at(4, 60, 620)], SKY, spacing=18, width=6)
for i, sx in enumerate([140, 340, 540, 740, 940]):
    B.arrow(17.4 + i * 0.18, 0.35, at(4, sx, 640), at(4, 540 + (sx - 540) * 0.08, 830), bend=0.05 * (i - 2), color=BLUE, width=7, head=24)
x, y = at(4, 870, 920); B.write(19.0, 0.6, "زرقا!", x, y, 130, BLUE)
x, y = at(4, 870, 920); B.circle(19.7, 0.5, x, y, 170, 95, RED)
# ---- panel 5: sunset, longer path
cxe, cye = at(5, 540, 1980); arcp = [(cxe + 1000 * math.cos(a), cye + 1000 * math.sin(a)) for a in [math.pi * (1.22 + 0.56 * i / 40) for i in range(41)]][::-1]
B.path(21.6, 0.6, arcp, INK, width=10)
x, y = at(5, 540, 960); B.doodle(22.1, 0.3, "person", x, y, 55, width=7)
x, y = at(5, 110, 930); B.doodle(22.35, 0.4, "sun", x, y, 85, fill=ORANGE, fill_dur=0.3)
B.arrow(22.9, 0.7, at(5, 200, 910), at(5, 510, 900), bend=-0.04, color=ORANGE)
x, y = at(5, 360, 820); B.write(23.6, 0.5, "مسافة أطول", x, y, 66, ORANGE)
B.hatch(24.0, 0.9, [at(5, 40, 180), at(5, 1040, 180), at(5, 1040, 470), at(5, 40, 470)], ORANGE, spacing=18, width=6)
x, y = at(5, 540, 610); B.write(24.6, 0.7, "أحمر وبرتقالي", x, y, 104, RED)

B.cam = Track([(0, (540.0, 960.0, 1.0)), (3.6, (540.0, 960.0, 1.0)), (4.2, (1620.0, 960.0, 1.0)), (9.2, (1620.0, 960.0, 1.0)), (9.8, (2700.0, 960.0, 1.0)),
               (15.0, (2700.0, 960.0, 1.0)), (15.6, (2700.0, 2880.0, 1.0)), (21.0, (2700.0, 2880.0, 1.0)), (21.6, (1620.0, 2880.0, 1.0)),
               (25.5, (1620.0, 2880.0, 1.0)), (26.6, (1620.0, 1900.0, 0.3)), (28.5, (1620.0, 1900.0, 0.31))])

def draw(ctx, t, S): B.draw(ctx, t, S)

SFX = B.sfx(gain=-13) + [[0.05, "pop-medium-in", {"gain": -10}], [4.2, "whoosh-slow-soft", {"gain": -10}], [9.8, "whoosh-slow-soft", {"gain": -10}],
                          [11.75, "shimmer-short-soft", {"gain": -9}], [15.6, "whoosh-slow-soft", {"gain": -10}], [19.0, "pop-small-in", {"gain": -8}],
                          [21.6, "whoosh-slow-soft", {"gain": -10}], [25.6, "move-zoom-out", {"gain": -7}], [26.6, "sting-airy-short", {"gain": -8}]]

if __name__ == "__main__":
    S.cli(sys.modules[__name__])
