"""chat.py — a conversation that types itself (original messenger look, no real app's branding).
spec.json: {"name", "contact": "دماغي", "status": "متصل الآن", "colour": "#0f8f7a", "intro": "hook line over the first seconds",
            "messages": [{"from": "me"|"them", "text": "...", "wait": 0.6 (optional extra pause), "react": "ههههه" (optional)}], "end": "closing line", "mood": "calm"}
Timing comes from the length of each message (reading speed), so just write the dialogue. Never present an invented chat as a real one."""
import math
from stage import *
from stage import _is_ar

F, FB, FX = "Tajawal-700", "Tajawal-900", "Tajawal-400"
def build(spec, base="."):
    col = hexc(spec.get("colour", "#0f8f7a")); bg = mix(col, (1, 1, 1, 1), 0.86); M = spec["messages"]; INTRO = spec.get("intro", ""); t = 0.35 if not INTRO else 1.5; ev = []
    for i, m in enumerate(M):
        typ = 0.0 if i == 0 else clamp(0.35 + len(m["text"]) * 0.018, 0.5, 1.2); t += float(m.get("wait", 0.15)); ts = t; t += typ
        ls = [" ".join(l) for l in wrap_words(m["text"].split(), 58, 720, F)]; w = max(text_size(l, 58, F)[0] for l in ls) + 62; h = len(ls) * 76 + 74
        ev.append(dict(m, ts=ts, t=t, lines=ls, w=max(w, 190), h=h)); t += clamp(0.55 + len(m["text"]) * 0.042, 1.0, 2.9)
    TE = t; DUR = round(TE + (2.4 if spec.get("end") else 0.6), 2); S = Stage(dur=DUR, fps=int(spec.get("fps", 30)), grain=0.0, vignette=0.0); y = 0
    for e in ev: e["y"] = y; y += e["h"] + (64 if e.get("react") else 22)
    BOT = 1500
    def scroll(t):
        """Height of conversation shown so far, eased as each bubble / typing row arrives."""
        tot = 0.0
        for e in ev: full = e["h"] + (64 if e.get("react") else 22); row = 118 if e["from"] == "them" and e["t"] > e["ts"] else 0; tot += lerp(row * ease_out(prog(t, e["ts"], e["ts"] + 0.22)), full, ease_out(prog(t, e["t"], e["t"] + 0.26))) if t >= e["t"] else row * ease_out(prog(t, e["ts"], e["ts"] + 0.22))
        return tot
    def bubble(ctx, x, y, w, h, c, me):
        soft_shadow(ctx, lambda q, e: rrect(q, x - e, y - e, w + 2 * e, h + 2 * e, 34 + e), dy=5, a=0.09, layers=3, spread=2)
        rrect(ctx, x, y, w, h, 34); fill(ctx, c); tx = x + (w - 34 if me else 34); ctx.move_to(tx + (26 if me else -26), y + h - 34); ctx.line_to(tx + (52 if me else -52), y + h + 4); ctx.line_to(tx + (0 if me else 0), y + h); ctx.close_path(); fill(ctx, c)
    def ticks(ctx, x, y, c):
        for d in (0, 13): ctx.move_to(x + d, y); ctx.line_to(x + 8 + d, y + 9); ctx.line_to(x + 24 + d, y - 11); stroke(ctx, c, 4)
    def draw(ctx, t, S):
        ctx.set_source_rgba(*bg); ctx.paint()
        for i in range(90):                                                                        # quiet pattern
            px, py = (i % 9) * 130 + (i // 9 % 2) * 65 - 30 + 16 * math.sin(t * 0.5 + i), ((i // 9) * 205 + 30 + t * 26) % 2050 - 60; a = rnd(i, 2) * 6; ctx.save(); ctx.translate(px, py); ctx.rotate(a); q = i % 3
            if q == 0: ctx.arc(0, 0, 15, 0, 7)
            elif q == 1: rrect(ctx, -15, -11, 30, 22, 7)
            else: ctx.move_to(-13, 0); ctx.curve_to(-6, -16, 6, 16, 13, 0)
            stroke(ctx, (*col[:3], 0.12), 4); ctx.restore()
        z = scroll(t); top = min(300, BOT - z)
        for e in ev:
            me = e["from"] == "me"; yy = top + e["y"]
            if t >= e["t"]:
                if yy + e["h"] < 180: continue
                k = clamp((t - e["t"]) / 0.24); s = 0.8 + 0.2 * back(k); w, h = e["w"], e["h"]; x = 1000 - w if me else 80; ctx.save(); ax, ay = (1000 if me else 80), yy + h; ctx.translate(ax, ay); ctx.scale(s, s); ctx.translate(-ax, -ay)
                bubble(ctx, x, yy, w, h, mix(col, (1, 1, 1, 1), 0.0) if me else (1, 1, 1, 1), me); tc = (1, 1, 1, 1) if me else hexc("#17201e")
                for j, l in enumerate(e["lines"]): draw_text(ctx, l, x + w - 30, yy + 50 + j * 76, 58, tc, F, anchor="r", alpha=clamp(k * 2)) if _is_ar(l) else draw_text(ctx, l, x + 30, yy + 50 + j * 76, 58, tc, F, anchor="l")
                if me: ticks(ctx, x + 28, yy + h - 24, (1, 1, 1, 0.95 if t > e["t"] + 0.7 else 0.45))
                if e.get("react"):
                    r = prog(t, e["t"] + 0.6, e["t"] + 0.85)
                    if r > 0: rw = text_size(e["react"], 38, FB)[0] + 34; ctx.save(); ctx.translate(x + 60 + rw / 2 if not me else x + w - 60 - rw / 2, yy + h + 14); ctx.scale(back(r), back(r)); rrect(ctx, -rw / 2, -31, rw, 62, 31); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill_preserve(); stroke(ctx, (*bg[:3], 1), 5); draw_text(ctx, e["react"], 0, 0, 38, hexc("#17201e"), FB); ctx.restore()
                ctx.restore()
            elif t >= e["ts"] and not me:
                a = 0.6 + 0.4 * ease_out(prog(t, e["ts"], e["ts"] + 0.2)); bubble(ctx, 80, yy, 176 * a, 96, (1, 1, 1, 1), False)
                for j in range(3): ctx.arc(124 + j * 44, yy + 48 - 11 * max(0, math.sin(t * 9 - j * 0.9)), 11, 0, 7); ctx.set_source_rgba(*col[:3], 0.75 * a); ctx.fill()
        ctx.rectangle(0, 0, 1080, 232); fill(ctx, mix(col, (0, 0, 0, 1), 0.16)); ctx.arc(960, 150, 52, 0, 7); fill(ctx, (1, 1, 1, 0.94)); draw_text(ctx, spec["contact"][:1], 960, 150, 58, col, FB)   # header
        draw_text(ctx, spec["contact"], 884, 130, 56, (1, 1, 1, 1), FB, anchor="r"); typing = any(e["ts"] <= t < e["t"] and e["from"] == "them" for e in ev)
        draw_text(ctx, "عم يكتب…" if typing else spec.get("status", "متصل الآن"), 884, 186, 36, (1, 1, 1, 0.8), F, anchor="r")
        # message field: my next message types itself here
        rrect(ctx, 60, 1560, 850, 108, 54); fill(ctx, (1, 1, 1, 1)); ctx.arc(980, 1614, 54, 0, 7); fill(ctx, col); ctx.move_to(1002, 1590); ctx.line_to(958, 1614); ctx.line_to(1002, 1638); ctx.line_to(992, 1614); ctx.close_path(); fill(ctx, (1, 1, 1, 1))
        cur = next((e for e in ev if e["from"] == "me" and e["ts"] <= t < e["t"]), None); tail = cur["text"] if cur else ""
        if cur: ws = tail.split(); tail = " ".join(ws[: max(1, math.ceil(len(ws) * prog(t, cur["ts"], cur["t"] - 0.12)))]); ctx.save(); rrect(ctx, 90, 1560, 790, 108, 40); ctx.clip(); w = text_size(tail, 50, F)[0]; draw_text(ctx, tail, 866 if w < 760 else 104 + w, 1614, 50, hexc("#17201e"), F, anchor="r"); ctx.restore()
        else: draw_text(ctx, "اكتب رسالة", 866, 1614, 46, (0, 0, 0, 0.35), F, anchor="r")
    def ui(ctx, t, S):
        if INTRO and t < 2.0:
            a = window(t, -1, 1.75, 0, 0.3); ctx.set_source_rgba(*mix(col, (0, 0, 0, 1), 0.62)[:3], 0.93 * a); ctx.paint(); ls = wrap_words(INTRO.split(), 132, 880, FB)
            for i, l in enumerate(ls): k = ease_out(prog(t, -0.3 + i * 0.12, 0.15 + i * 0.12)); draw_text(ctx, " ".join(l), 540, 800 + i * 156 + (1 - k) * 60, 132, (1, 1, 1, 1), FB, alpha=a * k)
        if spec.get("end") and t > TE - 0.1:
            k = ease_out(prog(t, TE - 0.1, TE + 0.35)); ls = wrap_words(spec["end"].split(), 84, 800, FB); h = len(ls) * 104 + 90; y0 = 1000 - h / 2 + (1 - k) * 200; ctx.set_source_rgba(0, 0, 0, 0.45 * k); ctx.paint(); rrect(ctx, 90, y0, 900, h, 44); ctx.set_source_rgba(*hexc("#ffe066")[:3], k); ctx.fill()
            for i, l in enumerate(ls): draw_text(ctx, " ".join(l), 540, y0 + 92 + i * 104, 84, hexc("#1a1a1a"), FB, alpha=k)
            draw_logo(ctx, 540, y0 - 170, 320, 190, k)
    fx = [[0.02, "whoosh-medium-soft", {"gain": -8}]] if INTRO else []
    for e in ev:
        fx.append([e["t"], "pop-medium-in" if e["from"] == "me" else "tone-ding-mid", {"gain": -7 if e["from"] == "me" else -11}])
        if e["from"] == "me": fx += [[e["ts"] + j * 0.14, "click-tap-medium", {"gain": -17}] for j in range(int((e["t"] - e["ts"]) / 0.14))]
    if spec.get("end"): fx.append([TE, "sting-bright-short", {"gain": -9}])
    def on_hook(i): nonlocal INTRO; INTRO = spec["hooks"][i]
    out = dict(NAME=spec.get("name", "chat"), S=S, draw=draw, ui=ui, SFX=fx, MOOD=spec.get("mood", "calm"), CAPS=None, BRAND=False, on_hook=on_hook)
    if spec.get("hooks"): out["HOOKS"] = spec["hooks"]
    print(f"[chat] {len(M)} messages · {DUR} s"); return out
