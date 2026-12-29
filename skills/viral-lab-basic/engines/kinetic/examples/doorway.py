"""Demo (kinetic style): ليش بتنسى ليش دخلت الغرفة؟ — the 'doorway effect' (Radvansky et al., Univ. of Notre Dame, 2011).
No separate captions: the words are the video. 28.5 s, 9:16, 30 fps."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "common"), os.path.join(HERE, "..")]
from stage import *
from kinetic import *

NAME = "doorway-effect"; S = Stage(dur=28.5, fps=30, grain=0.03); MOOD = "calm"
K = Kinetic("bold")
K.phrase(-0.35, 2.6, [("دخلت الغرفة…", 110, "rise"), ("ونسيت", 220, "slam", "hi"), ("ليش دخلت؟", 120, "slide")], bg="#0e0e12")
K.phrase(2.9, 5.6, [("مش إنت", 150, "rise"), ("يلي", 120, "pop", "mute"), ("نسيت", 230, "slam", "hi2")], rot=0.35, bg="#0e0e12")
K.phrase(5.9, 8.8, [("الباب", 300, "slam", "fg"), ("هو السبب", 140, "rise", "box")], rot=-0.3, bg="#ff3d6e")
K.phrase(9.1, 12.4, [("دراسة من", 100, "rise", "mute"), ("جامعة نوتردام", 120, "stretch", "box"), ("2011", 260, "slam", "hi")], rot=0.0, bg="#0e0e12")
K.phrase(12.7, 16.4, [("عقلك بيقسم يومك", 104, "type"), ("لـ مشاهد", 210, "slam", "hi"), ("زي الفيلم", 120, "rise")], rot=0.4, bg="#141826")
K.phrase(16.7, 19.8, [("وكل باب", 140, "rise"), ("= مشهد", 210, "slam", "box"), ("جديد", 170, "pop", "fg")], rot=-0.25, bg="#ffd23f")
K.phrase(20.1, 23.5, [("فبيأرشف", 150, "rise"), ("المشهد القديم", 110, "slide", "mute"), ("ومعه فكرتك", 150, "glitch", "hi2")], rot=0.3, bg="#0e0e12")
K.phrase(23.8, 28.5, [("فالمرة الجاية", 110, "rise"), ("لا تلوم ذاكرتك", 110, "slide", "mute"), ("لوم الباب", 230, "slam", "hi")], rot=0.0, bg="#0e0e12")

def draw(ctx, t, S): K.draw(ctx, t, S)
def ui(ctx, t, S):
    rrect(ctx, 60, 70, S.W - 210, 8, 4); ctx.set_source_rgba(1, 1, 1, 0.15); ctx.fill()
    rrect(ctx, 60, 70, (S.W - 210) * t / S.dur, 8, 4); ctx.set_source_rgba(*hexc("#ffd23f")); ctx.fill()
SFX = K.sfx() + [[0.0, "boom-drop-soft", {"gain": -8}], [27.0, "sting-bright-short", {"gain": -8}]]

if __name__ == "__main__":
    S.cli(sys.modules[__name__])
