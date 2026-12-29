"""Demo (motion style): قلبك بالأرقام — 28.5 s, 9:16, 30 fps, sound design + music pad.
Facts (see engines/FACTS.md): ~100,000 beats/day, ~2,000 gallons (~7,500 L) pumped/day, ~60,000 miles (~96,000 km) of vessels
(~twice around the Earth), >2.5 billion beats in a lifetime. Sources: Cleveland Clinic, American Heart Association."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from stage import *
from motion import *

NAME = "heart-numbers"; S = Stage(dur=28.5, fps=30); TH = THEMES["night"]; MOOD = "calm"
RED = hexc("#ff3d6e"); GOLD = hexc("#ffd23f"); CYAN = hexc("#5ee7ff")
CAPS = Captions([(0.25, 3.4, "قلبك عمره ما أخذ *إجازة*… ولا ثانية"), (3.85, 8.7, "كل يوم بيدق حوالي *100,000 مرة*"),
                 (9.2, 14.6, "وبيضخ حوالي *7,500 لتر* دم كل يوم"), (15.2, 20.6, "وأوعيتك الدموية طولها *96,000 كم*… بتلف الأرض مرتين"),
                 (21.2, 25.7, "وبعمرك كله بيدق أكثر من *2.5 مليار* مرة"), (26.1, 28.4, "فـ *اهتم فيه*… هو مهتم فيك 24 ساعة")], y=0.745, max_w=900)

def beat(t, period=0.83):
    p = t % period; return math.exp(-(p / 0.06) ** 2) + 0.55 * math.exp(-((p - 0.2) / 0.06) ** 2)

def s_hook(ctx, t, S):
    background(ctx, S, t, TH); b = beat(t)
    glow(ctx, 540, 700, 520 + 80 * b, RED, 0.35 + 0.25 * b)
    for k in range(3):                                              # pulse rings
        u = ((t - k * 0.28) % 0.83) / 0.83; ctx.arc(540, 690, 220 + 380 * u, 0, 2 * math.pi); stroke(ctx, (RED[0], RED[1], RED[2], 0.5 * (1 - u)), 6)
    heart(ctx, 540, 720, 300 * back(prog(t, 0.0, 0.5)), RED, b)
    ecg(ctx, t, 1120, S.W, CYAN, amp=110, alpha=prog(t, 0.3, 0.8))
    pop_word(ctx, "0", 800, 360, 220, t, 1.0, GOLD); pop_word(ctx, "ثانية راحة", 470, 370, 96, t, 1.25, TH["text"])
def s_beats(ctx, t, S):
    background(ctx, S, t, TH); b = beat(t)
    heart(ctx, 540, 420, 150, RED, b); glow(ctx, 540, 420, 300, RED, 0.25 + 0.2 * b)
    big_number(ctx, t, 4.0, 100000, 540, 760, 190, TH["text"], dur=2.6, sub="دقة كل يوم", sub_col=GOLD)
    dot_grid(ctx, 540, 1110, 12, 4, 62, 16, prog(t, 4.2, 8.4), RED, t=t)
    ecg(ctx, t, 300, S.W, CYAN, amp=50, width=4, alpha=0.5)
def s_blood(ctx, t, S):
    background(ctx, S, t, THEMES["night"]); drop(ctx, 540, 560, 230, RED, level=ease_io(prog(t, 9.3, 13.8)) * 0.95, t=t)
    big_number(ctx, t, 9.6, 7500, 540, 980, 170, TH["text"], dur=3.0, suffix=" لتر", sub="كل يوم", sub_col=GOLD)
    for i in range(5):                                              # cups flying into the drop
        u = ((t - 9.4) * 0.9 + i * 0.2) % 1.0
        if t > 9.4: ctx.arc(lerp(150 + i * 190, 540, u), lerp(1300, 600, u) - 200 * math.sin(math.pi * u), 14 * (1 - u) + 4, 0, 2 * math.pi); ctx.set_source_rgba(*mix(RED, (1, 1, 1, 1), 0.3)); ctx.fill()
def s_vessels(ctx, t, S):
    background(ctx, S, t, THEMES["night"]); globe(ctx, 540, 600, 250, t, hexc("#1d5bff"), hexc("#3dffb0"))
    head = orbit_lines(ctx, 540, 600, 250, t, ease_io(prog(t, 15.4, 19.6)), RED, turns=2)
    if head: glow(ctx, head[0], head[1], 50, RED, 0.8)
    big_number(ctx, t, 15.6, 96000, 540, 1010, 170, TH["text"], dur=2.6, suffix=" كم", sub="أوعية دموية بجسمك", sub_col=GOLD)
    pop_word(ctx, "× 2", 870, 330, 120, t, 18.6, GOLD, rot=-0.12)
def s_life(ctx, t, S):
    background(ctx, S, t, THEMES["night"]); b = beat(t, 0.6)
    ring(ctx, 540, 580, 280, ease_io(prog(t, 21.3, 25.0)), RED, w=30); heart(ctx, 540, 600, 120, RED, b)
    for i in range(18):                                             # little hearts orbiting faster and faster
        a = i / 18 * 2 * math.pi + max(0.0, t - 21) ** 1.6 * 0.6; heart(ctx, 540 + 360 * math.cos(a), 580 + 360 * math.sin(a), 22, mix(RED, GOLD, (i % 3) / 3), 0, shine=False)
    big_number(ctx, t, 21.5, 2.5, 540, 1060, 170, TH["text"], dur=2.4, decimals=1, prefix="+", suffix=" مليار", sub="دقة بعمرك", sub_col=GOLD)
def s_close(ctx, t, S):
    background(ctx, S, t, THEMES["night"]); b = beat(t)
    glow(ctx, 540, 720, 560, RED, 0.4 + 0.2 * b); heart(ctx, 540, 740, 280 * back(prog(t, 25.9, 26.5)), RED, b)
    ecg(ctx, t, 1120, S.W, CYAN, amp=110)
    pop_word(ctx, "اهتم فيه", 540, 330, 130, t, 26.3, GOLD)
S.scenes = [(0.0, 3.6, s_hook), (3.6, 9.0, s_beats), (9.0, 15.0, s_blood), (15.0, 21.0, s_vessels), (21.0, 25.9, s_life), (25.9, 28.6, s_close)]
S.transitions = {3.6: ("whip", 0.4), 9.0: ("zoom", 0.5), 15.0: ("circle", 0.5), 21.0: ("whip", 0.4), 25.9: ("flash", 0.4)}

def ui(ctx, t, S):                                                 # retention progress bar (top)
    rrect(ctx, 60, 70, S.W - 210, 10, 5); ctx.set_source_rgba(1, 1, 1, 0.15); ctx.fill()
    rrect(ctx, 60, 70, (S.W - 210) * t / S.dur, 10, 5); ctx.set_source_rgba(*GOLD); ctx.fill()

SFX = [[0.3, "boom-hit-medium", {"gain": -4}], [1.0, "pop-medium-in", {"gain": -8}], [1.25, "pop-small-in", {"gain": -8}]]
SFX += [[0.83 * k + 0.02, "impact-deep-firm", {"gain": -14, "rate": 0.8}] for k in range(0, 11)]
for bt in (3.6, 9.0, 15.0, 21.0): SFX.append([bt, "whoosh-fast-soft", {"gain": -6}])
SFX += [[4.0, "data-countup-medium", {"gain": -10}], [6.6, "data-number-land", {"gain": -6}], [9.6, "data-countup-medium", {"gain": -10}], [12.6, "data-number-land", {"gain": -6}],
        [15.6, "data-countup-medium", {"gain": -10}], [18.2, "data-number-land", {"gain": -6}], [18.6, "pop-medium-in", {"gain": -6}], [21.5, "riser-2s-soft", {"gain": -9}],
        [23.9, "boom-hit-medium", {"gain": -5}], [25.9, "boom-hit-soft", {"gain": -6}], [26.3, "shimmer-long-sparkle", {"gain": -7}]]

if __name__ == "__main__":
    S.cli(sys.modules[__name__])
