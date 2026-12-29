"""race.py — bar chart race from a plain table.
spec.json: {"name", "hook": "...", "title": "...", "unit": "مليون", "source": "...", "top": 8, "decimals": 0, "seconds": 22, "colours": {"label": "#hex"} (optional),
            "data": {"1960": {"مصر": 26.9, ...}, "1970": {...}}  or  "csv": "file.csv" (label,year,value rows), "end": "closing line",
            "notes": {"1990": "short event text"} (optional, sourced)}
Always name the source on screen; never invent values between years (the bars only interpolate the motion)."""
import os, csv, math
from stage import *
from infographic import BarRace, THEMES

PALETTE = ["#ff6b5e", "#ffb52e", "#35c48d", "#4d9dff", "#a884ff", "#ff7ab8", "#9bd93c", "#27c6d9", "#ff934d", "#7d8cff", "#d9c33c", "#4fd1b5", "#e58ae0"]
def build(spec, base="."):
    data = {str(k): v for k, v in spec.get("data", {}).items()}
    if spec.get("csv"):
        for r in list(csv.reader(open(os.path.join(base, spec["csv"]), encoding="utf-8-sig")))[1:]: data.setdefault(r[1].strip(), {})[r[0].strip()] = float(r[2])
    yrs = sorted(data, key=float); labels = sorted({l for d in data.values() for l in d}, key=lambda l: -data[yrs[-1]].get(l, 0)); th = dict(THEMES["ink"], bg0=hexc("#12131f"), bg1=hexc("#1d2036"))
    cols = {l: hexc(spec.get("colours", {}).get(l, PALETTE[i % len(PALETTE)])) for i, l in enumerate(labels)}; T0 = 2.4; RUN = float(spec.get("seconds", 22)); T1 = T0 + RUN; DUR = round(T1 + 3.4, 2)
    y0, y1 = float(yrs[0]), float(yrs[-1]); at = lambda y: T0 + 0.4 + (RUN - 0.4) * (float(y) - y0) / (y1 - y0); top = int(spec.get("top", 8)); dec = int(spec.get("decimals", 0)); S = Stage(dur=DUR, fps=int(spec.get("fps", 30)), grain=0.01, vignette=0.15)
    R = BarRace([(at(y), data[y]) for y in yrs], cols, top=top, fmt="{:,.%df}" % dec); hook = [spec.get("hook") or spec["title"]]
    # linear time inside each step keeps the motion steady across years
    def vals(t):
        for a, b in zip(yrs, yrs[1:]):
            if t < at(b): u = prog(t, at(a), at(b)); return {l: lerp(data[a].get(l, 0), data[b].get(l, 0), u) for l in labels}
        return {l: data[yrs[-1]].get(l, 0) for l in labels}
    R.values = vals; X, W, Y, H = 70, 860, 450, 890; slot = H / top; bh = slot * 0.68; lw = max(text_size(l, 46, "Tajawal-900")[0] for l in labels); W = 870
    def nice(m):
        p = 10 ** math.floor(math.log10(m / 3)); return next(q * p for q in (1, 2, 5, 10) if m / (q * p) <= 4)
    def draw(ctx, t, S):
        g = cairo.LinearGradient(0, 0, 0, S.H); g.add_color_stop_rgba(0, *th["bg1"]); g.add_color_stop_rgba(1, *th["bg0"]); ctx.set_source(g); ctx.paint()
        tr = max(t, T0); v = vals(tr); vmax = max(v.values()) or 1; intro = ease_out(prog(t, 1.5, T0 + 0.2)); y = lerp(y0, y1, prog(tr, T0 + 0.4, T1)); xr = X + W; full = W - 190
        st = nice(vmax); n = 1                                                                      # live axis
        while n * st < vmax * 1.02:
            gx = xr - full * n * st / vmax; ctx.move_to(gx, Y - 18); ctx.line_to(gx, Y + H); stroke(ctx, (1, 1, 1, 0.1 * intro), 2); draw_text(ctx, f"{n * st:,.0f}" if st >= 1 else f"{n * st:g}", gx, Y - 44, 32, th["mute"], "Tajawal-700", alpha=intro); n += 1
        rs = [R.rank(tr - 0.09 * j)[0] for j in range(6)]
        for l in reversed(labels):
            r = sum(q[l] for q in rs) / 6
            if r > top - 0.02: continue
            a = clamp((top - r) * 1.5) * intro; yy = Y + r * slot + slot / 2; bw = max(8, full * v[l] / vmax * ease_out(prog(t, 1.5 + r * 0.05, T0 + 0.3 + r * 0.05))); c = cols[l]
            rrect(ctx, xr - bw, yy - bh / 2, bw, bh, 14); ctx.set_source_rgba(*c[:3], a); ctx.fill(); inside = bw > lw + 60 or bw > text_size(l, 46, "Tajawal-900")[0] + 50
            val = R.fmt.format(v[l]); nx = xr - bw - 16
            if inside: draw_text(ctx, l, xr - 22, yy, 46, hexc("#14151f"), "Tajawal-900", anchor="r", alpha=a)
            else: nx -= draw_text(ctx, l, nx, yy, 46, th["text"], "Tajawal-900", anchor="r", alpha=a)[0] - 4
            draw_text(ctx, val, nx, yy, 46, th["text"], "Tajawal-700", anchor="r", alpha=a)
        draw_text(ctx, spec["title"], 540, 250, 66 if text_size(spec["title"], 66, "Tajawal-900")[0] < 940 else 54, th["text"], "Tajawal-900", alpha=intro)
        if spec.get("unit"): draw_text(ctx, spec["unit"], 540, 330, 42, th["mute"], "Tajawal-700", alpha=intro)
        gone = 1 - prog(t, T1 + 0.35, T1 + 0.6) if spec.get("end") else 1                          # the closing card takes the year's place
        draw_text(ctx, f"{int(round(y))}", 250, 1450, 180, (1, 1, 1, 1), "Tajawal-900", alpha=0.92 * intro * gone)
        nt = next((tx for yy, tx in spec.get("notes", {}).items() if at(yy) <= t < at(yy) + 2.6), None)
        if nt: t0 = next(at(yy) for yy, tx in spec["notes"].items() if tx == nt); a = window(t, t0, t0 + 2.6, 0.25, 0.3); draw_text(ctx, nt, 700, 1450, 46, hexc("#ffd23f"), "Tajawal-700", alpha=a)
        if spec.get("source"): draw_text(ctx, "المصدر: " + spec["source"], 540, 1570, 34, th["mute"], "Tajawal-700", alpha=intro)
    def ui(ctx, t, S):
        a = window(t, -1, 1.9, 0, 0.35)
        if a > 0:
            ctx.set_source_rgba(*th["bg0"][:3], a); ctx.paint(); ls = wrap_words(hook[0].split(), 128, 900, "Tajawal-900")
            for i, l in enumerate(ls): k = ease_out(prog(t, -0.3 + i * 0.13, 0.15 + i * 0.13)); draw_text(ctx, " ".join(l), 540 + (1 - k) * 120, 780 + i * 152, 128, (1, 1, 1, 1) if i % 2 == 0 else hexc(PALETTE[1]), "Tajawal-900", alpha=a * k)
            for i in range(6): k = ease_out(prog(t, -0.2 + i * 0.06, 0.7 + i * 0.06)); w = (860 - i * 120) * k * (0.9 + 0.1 * math.sin(t * 5 + i)); rrect(ctx, 990 - w, 1290 + i * 52, max(w, 1), 36, 10); ctx.set_source_rgba(*hexc(PALETTE[i])[:3], a); ctx.fill()
        if spec.get("end") and t > T1 + 0.5:
            k = ease_out(prog(t, T1 + 0.5, T1 + 0.9)); ls = wrap_words(spec["end"].split(), 66, 840, "Tajawal-900"); h = len(ls) * 84 + 30; ytop = 1540 - h; rrect(ctx, 50, ytop + (1 - k) * 80, 980, h, 36); ctx.set_source_rgba(*hexc("#ffd23f")[:3], k); ctx.fill()
            for i, l in enumerate(ls): draw_text(ctx, " ".join(l), 540, ytop + 57 + i * 84 + (1 - k) * 80, 66, hexc("#14151f"), "Tajawal-900", alpha=k)
    fx = [[0.02, "whoosh-medium-medium", {"gain": -7}], [1.7, "transform-grow", {"gain": -8}], [T1, "data-number-land", {"gain": -4}], [T1 + 0.6, "sting-bright-short", {"gain": -9}]]; prev = None
    for i in range(int(RUN * 10)):                                                                 # a click at every overtake
        q = R.rank(T0 + i / 10)[0]
        if prev and any(q[l] != prev[l] and min(q[l], prev[l]) < top for l in labels) and T0 + i / 10 - fx[-1][0] > 0.35: fx.append([T0 + i / 10, "pop-small-in", {"gain": -9}])
        prev = q
    def on_hook(i): hook[0] = spec["hooks"][i]
    out = dict(NAME=spec.get("name", "race"), S=S, draw=draw, ui=ui, SFX=fx, MOOD=spec.get("mood", "calm"), CAPS=None, on_hook=on_hook)
    if spec.get("hooks"): out["HOOKS"] = spec["hooks"]
    print(f"[race] {len(labels)} bars · {yrs[0]}–{yrs[-1]} · {DUR} s"); return out
