"""Demo (comics style + VERSUS format): القهوة ضد الشاي — 3 rounds, scoreboard, verdict, comment CTA. 28.5 s, 9:16, 30 fps.
Facts: Mayo Clinic (96 mg vs 48 mg per 237 ml), L-theanine in tea, tea = most consumed drink after water (see engines/FACTS.md)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "common"), os.path.join(HERE, "..")]
from stage import *
from comics import *

NAME = "coffee-vs-tea"; S = Stage(dur=28.5, fps=30, grain=0.02, vignette=0.2); MOOD = "calm"
PAGE = hexc("#fff4d6")
CAPS = Captions([(0.2, 3.4, "*القهوة* ضد *الشاي*… مين بيصحّيك أكثر؟"),
                 (3.8, 8.9, "الجولة الأولى: كوب القهوة فيه تقريباً *ضعف* كافيين الشاي"),
                 (9.4, 14.6, "بس الشاي معه سلاح سري: *الثيانين*… مادة مرتبطة بالهدوء والتركيز"),
                 (15.0, 20.1, "وفوق هيك… الشاي *ثاني* أكثر مشروب بالعالم بعد المي"),
                 (20.6, 24.9, "النتيجة: *الشاي فاز*… بس القهوة لسا ملكة الكافيين"),
                 (25.4, 28.4, "وإنت؟ *فريق مين*؟ اكتب بالتعليقات")], y=0.83, max_w=920, size=64, font="Cairo-900")

def page(ctx, S): halftone(ctx, 0, 0, S.W, S.H, PAGE, hexc("#ffd88a"), 26, 0.9)

def s_hook(ctx, t, S):
    page(ctx, S)
    def inside(c, x, y, w, h):
        halftone(c, x, y, w, h, YEL, hexc("#ffb400"), 24, 0.6); speed_lines(c, x + w / 2, y + h * 0.55, S, t, WHITE, 64, 260, 0.75)
        mug(c, x + w * 0.74, y + h * 0.86, 330, t, "determined" if t < 1.6 else "smug", look=(-1, 0))
        tea_glass(c, x + w * 0.26, y + h * 0.86, 340, t + 0.4, "determined" if t < 2.4 else "angry", look=(1, 0))
        vs_badge(c, x + w / 2, y + h * 0.48, 0.9, prog(t, -0.3, 0.2), t)
    panel(ctx, 50, 330, 980, 1010, prog(t, -0.4, 0.15), inside, t, style="pop")
    caption_box(ctx, "القهوة ضد الشاي", 540, 220, 92, prog(t, -0.2, 0.25))
    bubble(ctx, "أنا الأقوى!", 760, 560, 62, prog(t, 1.6, 1.9), tail=(790, 760), kind="shout", max_w=380)
    bubble(ctx, "شوف مين بيحكي…", 300, 620, 54, prog(t, 2.4, 2.7), tail=(300, 820), max_w=380)

def s_round1(ctx, t, S):
    page(ctx, S); caption_box(ctx, "الجولة 1: الكافيين", 540, 200, 80, prog(t, 3.7, 4.0))
    def top(c, x, y, w, h):
        halftone(c, x, y, w, h, hexc("#ffe2c2"), hexc("#ffc28a"), 22, 0.5)
        mug(c, x + w * 0.72, y + h * 0.92, 300, t, "happy", look=(-1, -0.3))
        sfx_word(c, "96 ملغ", x + w * 0.3, y + h * 0.45, 120, prog(t, 4.6, 5.0), YEL, INK, -0.1, RED, t=t)
    def bot(c, x, y, w, h):
        halftone(c, x, y, w, h, hexc("#e2f0ff"), hexc("#b9d8ff"), 22, 0.5)
        tea_glass(c, x + w * 0.28, y + h * 0.95, 310, t, "shocked" if t > 6.4 else "happy", look=(1, -0.3))
        sfx_word(c, "48 ملغ", x + w * 0.7, y + h * 0.45, 104, prog(t, 6.0, 6.4), WHITE, INK, 0.08, BLUE, t=t)
    panel(ctx, 60, 290, 960, 500, prog(t, 3.8, 4.3), top, t, style="slide", direction=1, tilt=-0.012)
    panel(ctx, 60, 830, 960, 500, prog(t, 5.4, 5.9), bot, t, style="slide", direction=-1, tilt=0.012)
    scoreboard(ctx, 540, 1395, "الشاي", "القهوة", 0, 1, prog(t, 7.8, 8.2), t) if t > 7.8 else None

def s_round2(ctx, t, S):
    page(ctx, S); caption_box(ctx, "الجولة 2: السلاح السري", 540, 200, 80, prog(t, 9.3, 9.6))
    def big(c, x, y, w, h):
        halftone(c, x, y, w, h, hexc("#f3e6ff"), hexc("#dcc0ff"), 24, 0.6)
        k = prog(t, 10.2, 11.0)
        for i in range(3):                                                     # calm aura rings
            u = ((t - 10.2) * 0.6 + i / 3) % 1.0
            if k > 0: c.arc(x + w * 0.5, y + h * 0.62, 150 + 260 * u, 0, 2 * math.pi); stroke(c, (0.55, 0.35, 1, 0.5 * (1 - u) * k), 10)
        tea_glass(c, x + w * 0.5, y + h * 0.9, 420, t, "smug" if t > 11 else "happy")
        mug(c, x + w * 0.86, y + h * 0.96, 200, t, "shocked" if t > 11.2 else "happy", look=(-1, 0), steam=False)
        sfx_word(c, "ثيانين!", x + w * 0.62, y + h * 0.17, 130, prog(t, 10.6, 11.0), hexc("#d6c2ff"), INK, -0.08, hexc("#8a5cff"), t=t)
    panel(ctx, 60, 290, 960, 1040, prog(t, 9.4, 9.9), big, t, style="pop", tilt=0.01)
    bubble(ctx, "هدوء + تركيز", 250, 760, 56, prog(t, 12.0, 12.3), tail=(390, 930), kind="thought", max_w=360)
    scoreboard(ctx, 540, 1395, "الشاي", "القهوة", 1, 1, prog(t, 13.6, 14.0), t) if t > 13.6 else None

def s_round3(ctx, t, S):
    page(ctx, S); caption_box(ctx, "الجولة 3: الشعبية", 540, 200, 80, prog(t, 14.9, 15.2))
    def crowd(c, x, y, w, h):
        halftone(c, x, y, w, h, hexc("#d8ffe8"), hexc("#a6f0c6"), 24, 0.6)
        for i in range(12):
            r, cc = divmod(i, 4); k = prog(t, 15.6 + i * 0.12, 15.9 + i * 0.12)
            if k > 0:
                c.save(); xx = x + w * (0.85 - cc * 0.233); yy = y + h * (0.5 + r * 0.23); c.translate(xx, yy); s = back(k); c.scale(s, s)
                tea_glass(c, 0, 0, 150, t + i * 0.3, ["happy", "wink", "smug"][i % 3]); c.restore()
        sfx_word(c, "رقم 2 بالعالم!", x + w * 0.5, y + h * 0.14, 92, prog(t, 17.4, 17.8), YEL, INK, -0.05, GREEN, t=t)
    panel(ctx, 60, 290, 960, 1040, prog(t, 15.0, 15.5), crowd, t, style="drop")
    scoreboard(ctx, 540, 1395, "الشاي", "القهوة", 2, 1, prog(t, 19.2, 19.6), t) if t > 19.2 else None

def s_verdict(ctx, t, S):
    page(ctx, S)
    def win(c, x, y, w, h):
        halftone(c, x, y, w, h, hexc("#ffe14d"), hexc("#ffbf00"), 24, 0.5); speed_lines(c, x + w * 0.4, y + h * 0.55, S, t, WHITE, 70, 220, 0.8)
        tea_glass(c, x + w * 0.42, y + h * 0.9, 470, t, "happy")
        mug(c, x + w * 0.86, y + h * 0.98, 210, t, "sad", look=(-1, -0.4), steam=False)
        sfx_word(c, "الشاي فاز!", x + w * 0.45, y + h * 0.18, 140, prog(t, 20.9, 21.3), WHITE, INK, -0.1, RED, t=t)
    panel(ctx, 60, 250, 960, 1080, prog(t, 20.5, 20.9), win, t, style="pop")
    bubble(ctx, "بس أنا لسا|الأقوى بالكافيين!", 790, 640, 50, prog(t, 22.6, 22.9), tail=(900, 1100), max_w=380)

def s_cta(ctx, t, S):
    page(ctx, S)
    def both(c, x, y, w, h):
        halftone(c, x, y, w, h, hexc("#ffffff"), hexc("#e6e6e6"), 24, 0.6)
        mug(c, x + w * 0.73, y + h * 0.9, 320, t, "wink", look=(-0.5, -0.5))
        tea_glass(c, x + w * 0.27, y + h * 0.9, 330, t, "happy", look=(0.5, -0.5))
    panel(ctx, 60, 330, 960, 1000, prog(t, 25.2, 25.6), both, t, style="pop")
    caption_box(ctx, "وإنت؟ فريق مين؟", 540, 220, 92, prog(t, 25.5, 25.8))
    bubble(ctx, "فريق القهوة", 760, 560, 52, prog(t, 26.2, 26.5), tail=(780, 760), max_w=320)
    bubble(ctx, "فريق الشاي", 300, 560, 52, prog(t, 26.6, 26.9), tail=(290, 760), max_w=320)

S.scenes = [(0.0, 3.6, s_hook), (3.6, 9.2, s_round1), (9.2, 14.8, s_round2), (14.8, 20.4, s_round3), (20.4, 25.2, s_verdict), (25.2, 28.6, s_cta)]
S.transitions = {3.6: ("whip", 0.4), 9.2: ("zoom", 0.45), 14.8: ("whip", 0.4), 20.4: ("flash", 0.35), 25.2: ("circle", 0.45)}

def ui(ctx, t, S):
    rrect(ctx, 0, S.H * 0.74, S.W, S.H * 0.26, 0); ctx.set_source_rgba(0.07, 0.06, 0.08, 0.92); ctx.fill()
    rrect(ctx, 60, 70, S.W - 210, 10, 5); ctx.set_source_rgba(0, 0, 0, 0.2); ctx.fill()
    rrect(ctx, 60, 70, (S.W - 210) * t / S.dur, 10, 5); ctx.set_source_rgba(*RED); ctx.fill()

SFX = [[0.0, "boom-hit-medium", {"gain": -6}], [0.6, "impact-light-firm", {"gain": -6}], [1.6, "pop-medium-in", {"gain": -6}], [2.4, "pop-small-in", {"gain": -6}],
       [3.6, "whoosh-fast-soft", {"gain": -6}], [3.8, "whoosh-medium-soft", {"gain": -8}], [4.6, "boom-hit-soft", {"gain": -5}], [5.4, "whoosh-medium-soft", {"gain": -8}],
       [6.0, "impact-medium-soft", {"gain": -6}], [6.4, "reverse-whoosh-short-soft", {"gain": -9}], [7.8, "notification-success-soft", {"gain": -7}],
       [9.2, "move-zoom-in", {"gain": -7}], [10.2, "shimmer-long-soft", {"gain": -7}], [10.6, "boom-hit-soft", {"gain": -6}], [12.0, "pop-small-in", {"gain": -7}], [13.6, "notification-success-soft", {"gain": -7}],
       [14.8, "whoosh-fast-soft", {"gain": -6}]] + [[15.6 + i * 0.12, "pop-small-in", {"gain": -12}] for i in range(12)] + [
       [17.4, "boom-hit-soft", {"gain": -5}], [19.2, "notification-success-soft", {"gain": -7}], [20.4, "boom-hit-medium", {"gain": -4}], [20.9, "sting-bright-short", {"gain": -6}],
       [22.6, "pop-medium-in", {"gain": -7}], [25.2, "whoosh-slow-soft", {"gain": -8}], [26.2, "pop-small-in", {"gain": -7}], [26.6, "pop-small-in", {"gain": -7}]]

if __name__ == "__main__":
    S.cli(sys.modules[__name__])
