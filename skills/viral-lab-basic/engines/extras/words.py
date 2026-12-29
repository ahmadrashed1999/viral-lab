"""words.py — ready-made kinetic typography: hook -> 3-5 beats -> closing line, laid out and coloured automatically (used by the business packs).
spec.json: {"name", "hook": "...", "beats": ["...", "..."], "end": "...", "theme": "bold"|"clean"|"neon"|"luxe", "colour": "#hex" (optional)}"""
from stage import *
from kinetic import Kinetic, THEMES

def _split(s, big, small):
    w = s.replace("؛", "").split(); n = len(w); cut = max(1, round(n / 3)) if n > 2 else 1; ls = [w[i:i + max(1, -(-n // 3))] for i in range(0, n, max(1, -(-n // 3)))]; j = max(range(len(ls)), key=lambda i: (len(max(ls[i], key=len)), i)); out = []
    for i, l in enumerate(ls): t = " ".join(l); out.append((t, big if i == j else small, "slam" if i == j else ("rise", "slide", "pop")[i % 3], "hi" if i == j else "fg"))
    return out
def build(spec, base="."):
    th = dict(THEMES[spec.get("theme", "clean")]); col = spec.get("colour") or "#ff5a1f"; th["hi"] = col; dk, lt = "#121218", "#f6f4ef"; hook = [spec["hook"]]; B = spec["beats"][:5]
    def make():
        K = Kinetic(dict(th, fg="#ffffff", font="Tajawal-900")); t = 2.7; K.phrase(-0.4, t, _split(hook[0], 190, 130), bg=dk, zoom=1.4); rot = (0.28, -0.24, 0.32, -0.3, 0.2)
        for i, b in enumerate(B):
            d = clamp(1.6 + len(b) * 0.055, 2.6, 4.6); tot = _split(b, 170, 120); K.phrase(t + 0.3, t + 0.3 + d, [(str(i + 1), 210, "slam", "mute")] + tot if len(B) > 1 else tot, rot=rot[i], bg=[lt, dk][i % 2] if False else [dk, "#1d1d27"][i % 2], zoom=1.35); t += 0.3 + d
        K.phrase(t + 0.3, t + 3.4, _split(spec["end"], 190, 130), bg=dk, zoom=1.4); return K, round(t + 3.4, 2)
    st = dict(zip("KD", make())); S = Stage(dur=st["D"], fps=int(spec.get("fps", 30)), grain=0.02, vignette=0.15)
    def draw(ctx, t, S): st["K"].draw(ctx, t, S)
    def ui(ctx, t, S):
        rrect(ctx, 60, 70, S.W - 210, 8, 4); fill(ctx, (1, 1, 1, 0.16)); rrect(ctx, 60, 70, max(8, (S.W - 210) * t / S.dur), 8, 4); fill(ctx, hexc(col)); draw_logo(ctx, 540, 1470, 300, 150, prog(t, S.dur - 2.6, S.dur - 2.2))
    def on_hook(i): hook[0] = spec["hooks"][i]; st["K"], _ = make()
    out = dict(NAME=spec.get("name", "words"), S=S, draw=draw, ui=ui, SFX=st["K"].sfx() + [[0.0, "boom-drop-soft", {"gain": -8}]], MOOD=spec.get("mood", "calm"), CAPS=None, on_hook=on_hook)
    if spec.get("hooks"): out["HOOKS"] = spec["hooks"]
    print(f"[words] {len(B)} beats · {S.dur} s"); return out
