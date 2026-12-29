"""reference.py — measures a reference video or picture (the user's file) so a new video can follow its style: palette, shot rhythm, motion, light, beat.
Only the look is taken. Footage, characters, logos, faces, music and words of the reference are never copied into the project."""
import json, math, os, subprocess
import cv2, numpy as np

IMG = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
hexs = lambda c: "#%02x%02x%02x" % tuple(int(round(v)) for v in c)
def _lum(c): f = lambda v: v / 12.92 if v <= 0.04 else ((v + 0.055) / 1.055) ** 2.4; r, g, b = (f(v / 255) for v in c); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b): a, b = sorted((_lum(a), _lum(b))); return (b + 0.05) / (a + 0.05)
def palette(px, k=7):
    """RGB pixels -> [(rgb, share)] and the three working colours: ground, ink, accent."""
    lab = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32); cv2.setRNGSeed(1); _, l, c = cv2.kmeans(lab, k, None, (3, 40, 0.3), 4, cv2.KMEANS_PP_CENTERS); n = np.bincount(l[:, 0], minlength=k) / len(l)
    rgb = cv2.cvtColor(c.reshape(-1, 1, 3).round().clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).reshape(-1, 3).astype(float); chroma = np.hypot(c[:, 1] - 128, c[:, 2] - 128); o = np.argsort(-n); P = [(rgb[i], float(n[i])) for i in o]
    g = P[0][0]; ink = max((p for p, s in P[1:] if s > 0.01), key=lambda p: contrast(p, g), default=np.array([255.0] * 3)); rest = [i for i in o if not np.allclose(rgb[i], g) and not np.allclose(rgb[i], ink) and n[i] > 0.004] or [o[-1]]; ac = rgb[max(rest, key=lambda i: chroma[i] * n[i] ** 0.25 * min(contrast(rgb[i], g), 3))]
    if contrast(ink, g) < 4: ink = np.array([255.0] * 3 if _lum(g) < 0.3 else [18.0, 16.0, 20.0])
    return P, dict(paper=hexs(g), ink=hexs(ink), accent=hexs(ac))
def _frames(path, w=180, fps=10):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path], capture_output=True, text=True, check=True).stdout); v = next(s for s in j["streams"] if s["codec_type"] == "video"); W, H = v["width"], v["height"]
    if any(abs(int(float(x.get("rotation", 0)))) % 180 == 90 for x in v.get("side_data_list", [])): W, H = H, W
    h = max(2, round(w * H / W / 2) * 2); raw = subprocess.run(["ffmpeg", "-v", "error", "-t", "180", "-i", path, "-an", "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3), W, H, any(s["codec_type"] == "audio" for s in j["streams"])
def cuts(F, fps=10):
    """Frame numbers where the picture really changes: hard cuts (whole-frame difference well above its neighbours) and dissolves."""
    g = F.astype(np.int16); d = np.abs(g[1:] - g[:-1]).mean((1, 2, 3)); C = []
    for i, x in enumerate(d):
        near = np.delete(d[max(0, i - 6):i + 7], min(i, 6)); m = np.median(near) if len(near) else 0
        if x > 14 and x > 2.4 * m + 5 and (not C or i + 1 - C[-1] >= 4): C.append(i + 1)
    b = np.stack([cv2.resize(f, (9, 16), interpolation=cv2.INTER_AREA) for f in F]).astype(np.int16); D = np.abs(b[8:] - b[:-8]).mean((1, 2, 3)) if len(b) > 20 else []          # soft dissolves: the blurred picture of 0.8 s later is a different picture
    for i, x in enumerate(D):
        if x > 22 and x > 2.2 * np.median(D) and x == max(D[max(0, i - 8):i + 9]) and all(abs(i + 4 - c) > 9 for c in C): C.append(i + 4)
    return sorted(c for c in C if 3 <= c <= len(F) - 3), d
def beat(path):
    """Beats per minute of the sound, or None when there is no steady beat."""
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-t", "90", "-i", path, "-ac", "1", "-ar", "11025", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32); n = len(a) // 110
    if n < 500: return None
    e = np.log1p(np.sqrt((a[:n * 110].reshape(n, -1) ** 2).mean(1))); o = np.maximum(0, np.diff(e)); o -= o.mean(); f = 11025 / 110; ac = np.correlate(o, o, "full")[len(o) - 1:]; lo, hi = int(f * 60 / 170), int(f * 60 / 70); i = lo + int(np.argmax(ac[lo:hi])); return round(60 * f / i) if ac[i] > 0.16 * ac[0] else None
def measure(path):
    if path.lower().endswith(IMG): im = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR); assert im is not None, "الصورة ما انفتحت"; H, W = im.shape[:2]; F = cv2.cvtColor(cv2.resize(im, (180, max(2, round(180 * H / W))), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)[None]; C, d, fps, snd = [], np.zeros(1), 10, False
    else: F, W, H, snd = _frames(path); fps = 10; C, d = cuts(F)
    px = F[:: max(1, len(F) // 60)].reshape(-1, 3); px = px[np.random.default_rng(0).permutation(len(px))[:40000]]; P, roles = palette(px); hsv = cv2.cvtColor(px.reshape(-1, 1, 3), cv2.COLOR_RGB2HSV).reshape(-1, 3); dur = len(F) / fps if len(F) > 1 else 0; E = [0, *C, len(F)]; shots = [round((b - a) / fps, 1) for a, b in zip(E, E[1:])] if dur else []
    return dict(kind="video" if dur else "image", size=[W, H], seconds=round(dur, 1), palette=[[hexs(c), round(s, 3)] for c, s in P], colors=roles, shots=shots, cuts_per_minute=round(60 * len(C) / dur, 1) if dur else None, longest_shot=max(shots, default=None), motion=round(float(np.mean(d)), 1), brightness=round(float(hsv[:, 2].mean() / 255), 2), saturation=round(float(hsv[:, 1].mean() / 255), 2), bpm=beat(path) if snd else None, sound=snd), F, E
def sheet(F, E, M, out):
    """One picture per shot (up to 24, spread over the video) and the palette: the page to look at before choosing the engine."""
    I = [(a + b) // 2 for a, b in zip(E, E[1:])] if len(F) > 1 else [0]
    if len(I) < 6 < len(F): I = list(np.linspace(0, len(F) - 1, 12).astype(int))
    I = [I[j] for j in np.linspace(0, len(I) - 1, min(24, len(I))).astype(int)]; h, w = F.shape[1:3]; n = min(8, len(I)); R = math.ceil(len(I) / n); S = np.full((R * (h + 8) + 70, max(n * (w + 8), 560), 3), 255, np.uint8)
    for j, i in enumerate(I): y, x = j // n * (h + 8), j % n * (w + 8); S[y:y + h, x:x + w] = F[i]
    x = 0
    for c, s in M["palette"]: q = max(24, int(S.shape[1] * s)); S[-60:, x:x + q] = [int(c[k:k + 2], 16) for k in (1, 3, 5)]; x += q
    cv2.imencode(".jpg", cv2.cvtColor(S, cv2.COLOR_RGB2BGR))[1].tofile(out)
CARD = """# بطاقة الستايل (اقرأها من sheet.jpg، وعبّيها قبل ما تختار المحرك)
- التكوين (وين النص، وين الموضوع، كم فراغ):
- الخط (سماكة، حجم، حركة دخول الكلمات):
- الأشكال والملمس (ورق، ثري دي، صور، خطوط، ظلال، حبيبات):
- الكاميرا والحركة:
- الانتقالات:
- شو أكتر شي بيميّزه (3 أشياء لازم تظهر بالفيديو الجديد):
- أقرب محرك بالمهارة، وليش:
- شو لازم ينكتب جديد فوق المحرك:
- شو ممنوع ننقله: اللقطات، الوجوه، الشخصيات، الشعارات، الموسيقى، النص
"""
def learn(path, d):
    r = os.path.join(d, "reference"); os.makedirs(r, exist_ok=True); M, F, E = measure(path); sheet(F, E, M, os.path.join(r, "sheet.jpg")); json.dump(M, open(os.path.join(r, "reference.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); c = os.path.join(r, "style_card.md")
    if not os.path.exists(c): open(c, "w", encoding="utf-8").write(CARD)
    return M
def apply(d, style):
    """Reference look -> the new project: colours into spec.json or the project's brand.json, shot rhythm into shotlist.md."""
    p = os.path.join(d, "reference", "reference.json")
    if not os.path.exists(p): return None
    M = json.load(open(p, encoding="utf-8")); C = M["colors"]; sp = os.path.join(d, "spec.json")
    if style in ("stitch", "edit") and os.path.exists(sp): s = json.load(open(sp, encoding="utf-8")); s["colors"] = dict(cloth=C["paper"], main=C["accent"], second=C["ink"]) if style == "stitch" else C; json.dump(s, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    b = os.path.join(d, "brand.json"); B = json.load(open(b, encoding="utf-8")) if os.path.exists(b) else {}; B.update(accent=C["accent"], accent2=C["ink"]); json.dump(B, open(b, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if M["shots"]:
        t, L = 0.0, ["", "## إيقاع المرجع (طول كل لقطة بالثواني؛ امشِ عليه، مش على محتواه)", "| t0 | t1 | shot |", "|---|---|---|"]
        for i, x in enumerate(M["shots"][:40], 1): L.append(f"| {t:.1f} | {t + x:.1f} | {i} |"); t += x
        f = os.path.join(d, "shotlist.md"); old = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
        if "إيقاع المرجع" not in old: open(f, "a", encoding="utf-8").write("\n".join(L) + "\n")
    return M
def compare(d, video):
    """How close the finished video is to the reference, on what can be measured. Composition and type are judged by eye on the two sheets."""
    A = json.load(open(os.path.join(d, "reference", "reference.json"), encoding="utf-8")); B, F, E = measure(video); sheet(F, E, B, os.path.join(d, "reference", "result.jpg")); lab = lambda M: [(cv2.cvtColor(np.uint8([[[int(c[k:k + 2], 16) for k in (1, 3, 5)]]]), cv2.COLOR_RGB2LAB)[0, 0].astype(float), s) for c, s in M["palette"]]
    a, b = lab(A), lab(B); far = sum(s * min(np.linalg.norm(x - y) for y, _ in b) for x, s in a); R = [("الألوان", max(0, 100 - far * 2.2)), ("الإضاءة", 100 - 100 * abs(A["brightness"] - B["brightness"])), ("التشبّع", 100 - 100 * abs(A["saturation"] - B["saturation"]))]
    if A["cuts_per_minute"] is not None and B["cuts_per_minute"] is not None: x, y = A["cuts_per_minute"] + 4, B["cuts_per_minute"] + 4; R.append(("سرعة القطع", 100 * min(x, y) / max(x, y)))
    return [(k, round(v)) for k, v in R], B

if __name__ == "__main__":
    import tempfile
    d = tempfile.mkdtemp(); v = os.path.join(d, "r.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-f", "lavfi", "-i", f"color={c}:s=360x640:r=30:d={t}"] for c, t in (("0x101830", 2), ("0xf0e0c0", 1.5), ("0xd02030", 1))), []), "-filter_complex", "concat=n=3", v], check=True)
    M = learn(v, d); assert M["shots"] == [2.0, 1.5, 1.0], M["shots"]; assert M["colors"]["paper"][1] in "01", M["colors"]; assert all(x > 95 for _, x in compare(d, v)[0]); print("reference self-check OK")
