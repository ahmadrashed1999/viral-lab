"""formats.py — proven viral FORMATS as ready layouts (style-agnostic: pass a theme dict).
Use inside any smooth-engine episode (motion / kinetic / infographic / comics / ornament / paper / maps / whiteboard).

  T = theme(bg0, bg1, text, accent, accent2, font)        or use PRESETS["dark" | "light" | "candy"]
  countdown_badge(ctx, n, x, y, k, T, size=260)           big rank number for "Top N" countdowns (#5 -> #1)
  top_list(ctx, items, t, t0, step, T, x, y, w)           animated ranking list that fills in from the bottom (Top N recap)
  quiz(ctx, q, options, correct, t, t0, think, T, ...)    question card + 4 options + timer ring + reveal (green/red) + % bars
  versus_split(ctx, S, left, right, t, k, T)              split screen with diagonal divider + names (RTL: first = right)
  stat_rows(ctx, rows, t, t0, T, x, y, w)                 comparison rows with winner highlight: rows=[(label, right_val, left_val, winner)]
  did_you_know(ctx, S, t, t0, T, text)                    "هل تعلم؟" stamp opener
  before_after(ctx, S, t, k, draw_before, draw_after, T)  wipe slider between two drawings
  cta(ctx, S, t, t0, T, text, icon)                       follow / comment / save call-to-action strip
  progress_dots(ctx, S, i, n, T)                          series / part indicator (حلقة i من n)
  comment_reply(ctx, S, t, t0, T, user, text)             «reply to comment» sticker that opens a رد على تعليق video"""
import math
import cairo
from stage import *

def theme(bg0, bg1, text, accent, accent2, font="Cairo-900", font2="Cairo-700", good="#2ecc71", bad="#ff4d4d"):
    return dict(bg0=hexc(bg0), bg1=hexc(bg1), text=hexc(text), accent=hexc(accent), accent2=hexc(accent2), font=font, font2=font2, good=hexc(good), bad=hexc(bad))
PRESETS = {
    "dark":  theme("#0c0d14", "#1a1d2e", "#ffffff", "#ffd23f", "#ff3d6e"),
    "light": theme("#f4f1ea", "#ffffff", "#141414", "#ff5a1f", "#1f5fd1", "Tajawal-900", "Tajawal-700"),
    "candy": theme("#2b0f54", "#6a1b9a", "#ffffff", "#ffe14d", "#36d6ff", "Lalezar-400", "Cairo-700"),
}

def countdown_badge(ctx, n, x, y, k, T, size=260, t=0.0):
    if k <= 0: return
    s = back(clamp(k / 0.6)); ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(-0.06 + 0.02 * math.sin(t * 3))
    r = size * 0.62
    ctx.arc(8, 12, r, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
    g = cairo.LinearGradient(0, -r, 0, r); g.add_color_stop_rgba(0, *mix(T["accent"], (1, 1, 1, 1), 0.25)); g.add_color_stop_rgba(1, *T["accent"])
    ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.arc(0, 0, r * 0.88, 0, 2 * math.pi); ctx.set_source_rgba(*T["bg0"][:3], 0.25); ctx.set_line_width(6); ctx.stroke()
    draw_text(ctx, f"#{n}", 0, size * 0.04, size, T["bg0"], T["font"])
    ctx.restore()

def top_list(ctx, items, t, t0, step, T, x=90, y=420, w=900, row=118, size=58):
    """items in final order (1st first). Revealed bottom-up (#N first) every `step` seconds."""
    n = len(items)
    for i, it in enumerate(items):
        reveal = t0 + (n - 1 - i) * step; k = ease_out(clamp((t - reveal) / 0.35)); yy = y + i * row
        rrect(ctx, x, yy, w, row - 18, 22); ctx.set_source_rgba(*T["bg1"][:3], 0.85); ctx.fill()
        rrect(ctx, x + w - 110, yy, 110, row - 18, 22); ctx.set_source_rgba(*(T["accent"] if i == 0 else mix(T["bg1"], T["text"], 0.15))); ctx.fill()
        draw_text(ctx, str(i + 1), x + w - 55, yy + (row - 18) / 2, size, T["bg0"] if i == 0 else T["text"], T["font"])
        if k > 0:
            ctx.save(); ctx.rectangle(x, yy, w - 120, row - 18); ctx.clip()
            draw_text(ctx, it, x + w - 140 + (1 - k) * 200, yy + (row - 18) / 2, size, T["text"], T["font2"], anchor="r", alpha=k); ctx.restore()
        else:
            draw_text(ctx, "؟", x + w - 160, yy + (row - 18) / 2, size, mix(T["text"], T["bg1"], 0.6), T["font"], anchor="r")

def quiz(ctx, q, options, correct, t, t0, think, T, x=70, y=330, w=940, votes=None, size=60):
    """Question pops at t0, options at t0+0.6.., timer ring runs `think` seconds, then reveal. votes: optional % per option."""
    kq = clamp((t - t0) / 0.4)
    if kq <= 0: return
    s = back(kq); ctx.save(); ctx.translate(x + w / 2, y + 150); ctx.scale(s, s); ctx.translate(-x - w / 2, -y - 150)
    rrect(ctx, x, y + 12, w, 300, 40); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    rrect(ctx, x, y, w, 300, 40); ctx.set_source_rgba(*T["bg1"]); ctx.fill()
    lines = [" ".join(l) for l in wrap_words(q.split(), size + 6, w - 120, T["font"])]
    for i, l in enumerate(lines): draw_text(ctx, l, x + w / 2, y + 150 - (len(lines) - 1) * (size * 0.65) + i * size * 1.3, size + 6, T["text"], T["font"])
    ctx.restore()
    t_rev = t0 + 0.6 + 0.25 * len(options) + think
    # timer ring
    ka = prog(t, t0 + 0.6 + 0.25 * len(options), t_rev)
    if t0 + 0.6 < t < t_rev + 0.4:
        cx, cy = x + w / 2, y + 380
        ctx.arc(cx, cy, 52, 0, 2 * math.pi); ctx.set_source_rgba(*T["bg1"]); ctx.fill()
        ctx.arc(cx, cy, 52, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - ka)); stroke(ctx, T["accent"] if ka < 0.7 else T["bad"], 12)
        draw_text(ctx, str(max(0, math.ceil(think * (1 - ka)))), cx, cy, 54, T["text"], T["font"])
    letters = ["أ", "ب", "ج", "د"]
    for i, opt in enumerate(options):
        k = ease_out(clamp((t - t0 - 0.6 - 0.25 * i) / 0.3))
        if k <= 0: continue
        yy = y + 470 + i * 150; rev = clamp((t - t_rev) / 0.3)
        base = mix(T["bg1"], (1, 1, 1, 1), 0.05)
        col = mix(base, T["good"], rev) if i == correct else mix(base, mix(T["bg1"], T["bad"], 0.55), rev * 0.8)
        ctx.save(); ctx.translate((1 - k) * 700, 0)
        rrect(ctx, x, yy, w, 120, 30); ctx.set_source_rgba(*col); ctx.fill()
        if votes and rev > 0:
            rrect(ctx, x + w - w * votes[i] / 100 * ease_out(rev), yy, w * votes[i] / 100 * ease_out(rev), 120, 30); ctx.set_source_rgba(1, 1, 1, 0.12); ctx.fill()
            draw_text(ctx, f"{votes[i]}%", x + 70, yy + 60, 46, T["text"], T["font"], alpha=rev)
        ctx.arc(x + w - 70, yy + 60, 38, 0, 2 * math.pi); ctx.set_source_rgba(*mix(T["accent"], col, 0.5 * rev)); ctx.fill()
        draw_text(ctx, letters[i], x + w - 70, yy + 58, 48, T["bg0"], T["font"])
        draw_text(ctx, opt, x + w - 135, yy + 60, size - 6, T["text"], T["font2"], anchor="r")
        if i == correct and rev > 0:
            sc = back(rev); ctx.save(); ctx.translate(x + 150, yy + 60); ctx.scale(sc, sc)
            ctx.move_to(-26, 0); ctx.line_to(-6, 22); ctx.line_to(30, -22); stroke(ctx, (1, 1, 1, 1), 12); ctx.restore()
        ctx.restore()

def versus_split(ctx, S, right, left, t, k, T, rc=None, lc=None, size=96):
    """Split screen, diagonal divider sweeping in. right = first name (RTL)."""
    rc = rc or T["accent2"]; lc = lc or hexc("#1f5fd1"); W, H = S.W, S.H; e = ease_io(clamp(k))
    ctx.move_to(0, 0); ctx.line_to(W * 0.58, 0); ctx.line_to(W * 0.42, H); ctx.line_to(0, H); ctx.close_path(); ctx.set_source_rgba(*lc); ctx.fill()
    ctx.move_to(W * 0.58, 0); ctx.line_to(W, 0); ctx.line_to(W, H); ctx.line_to(W * 0.42, H); ctx.close_path(); ctx.set_source_rgba(*rc); ctx.fill()
    ctx.move_to(W * 0.58, -10); ctx.line_to(W * 0.42, H + 10); stroke(ctx, (1, 1, 1, 1), 14 * e + 0.1)
    draw_text(ctx, right, W * 0.76, H * 0.2, size, (1, 1, 1, 1), T["font"], alpha=e, scale=0.8 + 0.2 * back(e))
    draw_text(ctx, left, W * 0.24, H * 0.2, size, (1, 1, 1, 1), T["font"], alpha=e, scale=0.8 + 0.2 * back(e))

def stat_rows(ctx, rows, t, t0, T, x=70, y=900, w=940, row=120, step=0.7, size=52):
    """rows=[(label, right_value_str, left_value_str, winner 'r'|'l'|'=')]; each row lands every `step` s."""
    for i, (lab, rv, lv, win) in enumerate(rows):
        k = ease_out(clamp((t - t0 - i * step) / 0.35))
        if k <= 0: continue
        yy = y + i * row; ctx.save(); ctx.translate(x + w / 2, yy + row / 2); ctx.scale(1, k); ctx.translate(-x - w / 2, -yy - row / 2)
        rrect(ctx, x, yy, w, row - 16, 24); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
        draw_text(ctx, lab, x + w / 2, yy + (row - 16) / 2, size - 8, (1, 1, 1, 0.85), T["font2"])
        for side, val in (("r", rv), ("l", lv)):
            cx = x + w - 120 if side == "r" else x + 120; best = win == side
            if best:
                rrect(ctx, cx - 100, yy + 10, 200, row - 36, 18); ctx.set_source_rgba(*T["good"]); ctx.fill()
            draw_text(ctx, val, cx, yy + (row - 16) / 2, size, (1, 1, 1, 1), T["font"])
        ctx.restore()

def did_you_know(ctx, S, t, t0, T, text="هل تعلم؟", y=None):
    k = clamp((t - t0) / 0.35)
    if k <= 0: return
    y = y or S.H * 0.18; s = lerp(2.2, 1.0, ease_out(k)); ctx.save(); ctx.translate(S.W / 2, y); ctx.rotate(-0.08); ctx.scale(s, s)
    w, h = text_size(text, 110, T["font"]); rrect(ctx, -w / 2 - 40, -h / 2 - 10, w + 80, h + 20, 26); stroke(ctx, (*T["accent"][:3], k), 12)
    draw_text(ctx, text, 0, 0, 110, T["accent"], T["font"], alpha=k); ctx.restore()

def before_after(ctx, S, t, k, draw_before, draw_after, T, labels=("قبل", "بعد")):
    """Wipe from 'before' (right) to 'after' revealed from the left as k goes 0 -> 1."""
    W, H = S.W, S.H; xcut = W * (1 - ease_io(clamp(k)))
    ctx.save(); ctx.rectangle(xcut, 0, W - xcut, H); ctx.clip(); draw_before(ctx, t); ctx.restore()
    ctx.save(); ctx.rectangle(0, 0, xcut, H); ctx.clip(); draw_after(ctx, t); ctx.restore()
    ctx.move_to(xcut, 0); ctx.line_to(xcut, H); stroke(ctx, (1, 1, 1, 1), 8)
    ctx.arc(xcut, H * 0.45, 46, 0, 2 * math.pi); fill(ctx, (1, 1, 1, 1)); draw_text(ctx, "⇆", xcut, H * 0.45, 50, T["bg0"], "Cairo-900")
    draw_text(ctx, labels[0], W - 120, 200, 64, (1, 1, 1, 1), T["font"], stroke=6, stroke_color=(0, 0, 0, 1))
    draw_text(ctx, labels[1], 120, 200, 64, (1, 1, 1, 1), T["font"], stroke=6, stroke_color=(0, 0, 0, 1), alpha=clamp(k * 3))

def cta(ctx, S, t, t0, T, text="تابع للمزيد", sub="حلقة جديدة كل يوم", y=None):
    k = ease_out(clamp((t - t0) / 0.4))
    if k <= 0: return
    y = y or S.H * 0.6; w = 820; ctx.save(); ctx.translate(S.W / 2, y + (1 - k) * 200)
    rrect(ctx, -w / 2, -95, w, 190, 95); ctx.set_source_rgba(*T["accent"]); ctx.fill()
    ctx.arc(w / 2 - 95, 0, 70, 0, 2 * math.pi); ctx.set_source_rgba(*T["bg0"]); ctx.fill()
    ctx.move_to(w / 2 - 95 - 30, 0); ctx.line_to(w / 2 - 95 + 30, 0); ctx.move_to(w / 2 - 95, -30); ctx.line_to(w / 2 - 95, 30); stroke(ctx, T["accent"], 12)
    draw_text(ctx, text, -60, -20, 72, T["bg0"], T["font"]); draw_text(ctx, sub, -60, 50, 40, (*T["bg0"][:3], 0.8), T["font2"])
    ctx.restore()

def progress_dots(ctx, S, i, n, T, y=130):
    gap = 46; x0 = S.W / 2 + (n - 1) * gap / 2
    for j in range(n):
        ctx.arc(x0 - j * gap, y, 12 if j == i else 8, 0, 2 * math.pi); ctx.set_source_rgba(*(T["accent"] if j <= i else (1, 1, 1, 0.3))); ctx.fill()

def comment_reply(ctx, S, t, t0, T, user="@متابع", text="ليش السما زرقا؟", y=None, w=760):
    """Comment sticker (like the platforms' reply-to-comment card) popping in at t0."""
    k = clamp((t - t0) / 0.35)
    if k <= 0: return
    y = y or S.H * 0.2; s = back(k); lines = [" ".join(l) for l in wrap_words(text.split(), 50, w - 80, T["font2"])]; h = 90 + 62 * len(lines)
    ctx.save(); ctx.translate(S.W / 2, y); ctx.scale(s, s); ctx.rotate(-0.025)
    rrect(ctx, -w / 2 + 8, -h / 2 + 12, w, h, 28); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 28); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    draw_text(ctx, f"ردّاً على {user}", w / 2 - 40, -h / 2 + 42, 34, (0.45, 0.45, 0.5, 1), T["font2"], anchor="r")
    for i, l in enumerate(lines): draw_text(ctx, l, w / 2 - 40, -h / 2 + 100 + i * 62, 50, (0.08, 0.08, 0.1, 1), T["font"], anchor="r")
    ctx.move_to(-w / 2 + 70, h / 2); ctx.line_to(-w / 2 + 110, h / 2 + 34); ctx.line_to(-w / 2 + 130, h / 2); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.restore()
