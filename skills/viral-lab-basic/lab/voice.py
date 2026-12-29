"""voice.py — voice-over: dialect presets, Arabic pronunciation fixes, numbers in words, and automatic caption timing.

  python3 lab.py voice-prep NAME [--dialect levantine|gulf|egyptian|msa|maghrebi]
      -> projects/NAME/voice_script.txt   clean text for a TTS engine or for the user to read (names diacritised, numbers
                                          as words, *markers* removed, pauses between lines)
         projects/NAME/voice_ssml.txt     same with <break> tags (ElevenLabs and most TTS accept them)
         projects/NAME/voice_brief.md     voice direction for the dialect (tone, pace, what to avoid) + target duration per line
  python3 lab.py voice-sync NAME voice.mp3
      -> projects/NAME/captions_voice.json  caption timings moved onto the real speech (silence detection + text length);
                                            the engine picks this file up automatically and mixes the voice with ducking.
Recording yourself works best for trust; TTS only with a voice you have the rights to (never clone someone else's voice)."""
import os, re, json, subprocess, sys

DIALECTS = {
    "levantine": dict(name="شامي", direction="Levantine (Jordanian/Palestinian/Syrian) Arabic, warm curious storyteller, medium-fast, smile in the voice, emphasise the highlighted words", wpm=150),
    "gulf": dict(name="خليجي", direction="Gulf Arabic (Saudi/Emirati), confident and friendly, medium pace, clear consonants", wpm=140),
    "egyptian": dict(name="مصري", direction="Egyptian Arabic, lively and humorous, fast, expressive intonation", wpm=160),
    "msa": dict(name="فصحى", direction="Modern Standard Arabic, documentary narrator, calm, deep, measured pace, full diacritic pronunciation", wpm=125),
    "maghrebi": dict(name="مغاربي", direction="Maghrebi Arabic (Moroccan/Algerian/Tunisian) mixed with simple MSA for clarity, energetic", wpm=150),
}
# pronunciation lexicon: written form -> form that TTS engines read correctly (diacritics where names are often misread)
LEXICON = {
    "الخوارزمي": "الخُوارِزمي", "خوارزمية": "خُوارِزمية", "خوارزميات": "خُوارِزميّات", "ابن الهيثم": "ابنُ الهَيْثَم", "ابن سينا": "ابنُ سِينا",
    "الزهراوي": "الزَّهْراوي", "ابن بطوطة": "ابنُ بَطّوطة", "الإدريسي": "الإدْريسي", "الجزري": "الجَزَري", "ابن خلدون": "ابنُ خَلْدون",
    "عباس بن فرناس": "عبّاسُ بنُ فِرْناس", "فاطمة الفهرية": "فاطِمةُ الفِهْرِيّة", "مريم الأسطرلابية": "مَرْيَمُ الأَسْطُرْلابيّة", "الأسطرلاب": "الأَسْطُرْلاب",
    "بيت الحكمة": "بيتُ الحِكْمة", "قرطبة": "قُرْطُبة", "غرناطة": "غَرْناطة", "سمرقند": "سَمَرْقَنْد", "الأندلس": "الأَنْدَلُس", "دجلة": "دِجْلة",
    "القيروان": "القَيْرَوان", "القرويين": "القَرَوِيّين", "الثيانين": "الثّيانين", "الكافيين": "الكافِيين", "نوتردام": "نوتْردام",
    "أوقيانوسيا": "أوقْيانوسْيا", "رايلي": "رايْلي",
}
UNITS = {"%": {"msa": "بالمئة", "*": "بالمية"}, "كم": {"msa": "كيلومتر", "*": "كيلو متر"}, "ملغ": {"*": "مِلِّيغرام"}, "مل": {"*": "مِلِّيلتر"}}

ONES = {"msa": ["صفر", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة", "عشرة", "أحد عشر", "اثنا عشر", "ثلاثة عشر", "أربعة عشر", "خمسة عشر", "ستة عشر", "سبعة عشر", "ثمانية عشر", "تسعة عشر"],
        "*": ["صفر", "واحد", "تنين", "تلاتة", "أربعة", "خمسة", "ستة", "سبعة", "تمانية", "تسعة", "عشرة", "حداعش", "اطناعش", "تلطاعش", "اربعطاعش", "خمسطاعش", "سطاعش", "سبعطاعش", "تمنطاعش", "تسعطاعش"]}
TENS = {"msa": ["", "", "عشرون", "ثلاثون", "أربعون", "خمسون", "ستون", "سبعون", "ثمانون", "تسعون"], "*": ["", "", "عشرين", "تلاتين", "أربعين", "خمسين", "ستين", "سبعين", "تمانين", "تسعين"]}
HUND = {"msa": ["", "مئة", "مئتان", "ثلاثمئة", "أربعمئة", "خمسمئة", "ستمئة", "سبعمئة", "ثمانمئة", "تسعمئة"], "*": ["", "مية", "ميتين", "تلتمية", "ربعمية", "خمسمية", "ستمية", "سبعمية", "تمنمية", "تسعمية"]}
BIG = {"msa": [("مليار", "مليارات"), ("مليون", "ملايين"), ("ألف", "آلاف")], "*": [("مليار", "مليار"), ("مليون", "مليون"), ("ألف", "آلاف")]}

def _k(d): return "msa" if d == "msa" else "*"
def _lt1000(n, d):
    k = _k(d); h, r = divmod(n, 100); parts = []
    if h: parts.append(HUND[k][h])
    if r:
        if r < 20: parts.append(ONES[k][r])
        else:
            t, o = divmod(r, 10); parts.append((ONES[k][o] + " و" + TENS[k][t]) if o else TENS[k][t])
    return " و".join(parts)

def num_words(n, d="levantine"):
    """Integer -> Arabic words (dialect-aware, no case endings). 1258 -> ألف وميتين وتمانية وخمسين."""
    if n == 0: return ONES[_k(d)][0]
    k = _k(d); parts = []
    for (one, many), size in zip(BIG[k], (10 ** 9, 10 ** 6, 1000)):
        q, n = divmod(n, size)
        if q == 1: parts.append(one)
        elif q == 2: parts.append({"ألف": "ألفين" if k == "*" else "ألفان", "مليون": "مليونين" if k == "*" else "مليونان", "مليار": "مليارين" if k == "*" else "ملياران"}[one])
        elif 3 <= q <= 10: parts.append(_lt1000(q, d) + " " + many)
        elif q > 10: parts.append(_lt1000(q, d) + " " + one)
    if n: parts.append(_lt1000(n, d))
    return " و".join(parts)

def speakable(text, d="levantine"):
    t = re.sub(r"(^|\s)([بلكف])ـ\s*", r"\1\2", text.replace("*", ""))        # «بـ كلمة» -> «بكلمة»
    for a in sorted(LEXICON, key=len, reverse=True): t = t.replace(a, LEXICON[a])
    def num(m):
        raw = m.group(0).replace(",", ""); unit = m.group(2) or ""
        if "." in raw.replace(unit, ""):
            a, b = raw.replace(unit, "").split(".")
            w = num_words(int(a), d) + (" فاصلة " if d == "msa" else " ونص" if b == "5" else " فاصلة ") + ("" if (b == "5" and d != "msa") else num_words(int(b), d))
        else:
            w = num_words(int(raw.replace(unit, "")), d)
        u = UNITS.get(unit.strip(), {}); return w + (" " + (u.get(_k(d)) or u.get("*")) if u else (" " + unit if unit else ""))
    t = re.sub(r"(\d[\d,]*(?:\.\d+)?)\s?(%|كم|ملغ|مل)?(?![\w])", num, t)
    t = t.replace("…", "، ").replace("x²", "إكس تربيع")
    return re.sub(r"\s+", " ", t).strip()

def caption_items(proj):
    """Captions from the project's episode (CAPS) or script.md lines 'mm:ss–mm:ss | text'."""
    ep = os.path.join(proj, "episode.py")
    if os.path.exists(ep):
        sys.argv = [ep]; g = {"__file__": ep, "__name__": "voice_probe"}
        cwd = os.getcwd(); os.chdir(proj)
        try: exec(compile(open(ep, encoding="utf-8").read(), ep, "exec"), g)
        finally: os.chdir(cwd)
        if g.get("CAPS"): return [tuple(x) for x in g["CAPS"].items]
    tl = os.path.join(proj, "timeline.json")
    if os.path.exists(tl): return [tuple(x) for x in json.load(open(tl, encoding="utf-8")).get("captions", [])]
    return []

def prep(proj, dialect="levantine"):
    items = caption_items(proj); assert items, "no captions found (episode CAPS, timeline.json captions)"
    D = DIALECTS[dialect]; lines = [speakable(t, dialect) for _, _, t in items]
    sp = os.path.join(proj, "spec.json"); vo = [c.get("vo") for c in json.load(open(sp, encoding="utf-8")).get("scenes", []) if isinstance(c, dict)] if os.path.exists(sp) else []
    if len(vo) == len(lines) and all(vo): lines = vo                                                    # the scene's own diacritised voice text (fresco)
    open(os.path.join(proj, "voice_script.txt"), "w", encoding="utf-8").write("\n\n".join(lines) + "\n")
    open(os.path.join(proj, "voice_ssml.txt"), "w", encoding="utf-8").write(' <break time="0.35s"/> '.join(lines) + "\n")
    rows = [f"| {i + 1} | {t0:.1f}–{t1:.1f} s ({t1 - t0:.1f} s) | {len(l.split())} words ≈ {len(l.split()) / D['wpm'] * 60:.1f} s | {l} |" for i, ((t0, t1, _), l) in enumerate(zip(items, lines))]
    brief = [f"# Voice brief — {D['name']}", "", f"**Direction:** {D['direction']}.", "**Avoid:** reading flat, swallowing the last word, English intonation on Arabic names.",
             "**Recording:** quiet room, phone 20 cm from the mouth, one take per line, 0.4 s silence between lines (helps voice-sync).", "",
             "| # | slot | spoken length | text |", "|---|---|---|---|"] + rows + ["", "Lines whose spoken length is longer than the slot: shorten the wording, or run `lab.py voice-sync` after recording so captions follow the voice."]
    open(os.path.join(proj, "voice_brief.md"), "w", encoding="utf-8").write("\n".join(brief) + "\n")
    return lines

def speech_segments(audio, noise="-35dB", min_sil=0.25):
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", audio, "-af", f"silencedetect=noise={noise}:d={min_sil}", "-f", "null", "-"], capture_output=True, text=True).stderr
    dur = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).groups()[2]) + 60 * int(re.search(r"Duration: (\d+):(\d+)", out).group(2)) + 3600 * int(re.search(r"Duration: (\d+)", out).group(1))
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]; ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    segs, t = [], 0.0
    for s, e in zip(starts, ends + [dur]):
        if s - t > 0.08: segs.append([t, s])
        t = e
    if dur - t > 0.08: segs.append([t, dur])
    return segs, dur

def sync(proj, audio):
    items = caption_items(proj); assert items, "no captions"
    segs, dur = speech_segments(audio); texts = [t for _, _, t in items]; w = [max(1, len(t.replace("*", ""))) for t in texts]
    timed = []
    if len(segs) >= len(texts):                                       # cut at the pause nearest each line's target point
        L, n = len(texts), len(segs); cum, acc = [], 0.0
        for x0, x1 in segs: acc += x1 - x0; cum.append(acc)
        total = cum[-1]; cuts, prev = [], -1
        for k in range(1, L):
            tk = sum(w[:k]) / sum(w) * total; lo, hi = prev + 1, n - 1 - (L - k)
            j = min(range(lo, hi + 1), key=lambda j: abs(cum[j] - tk)); cuts.append(j); prev = j
        bounds = [-1] + cuts + [n - 1]
        for k in range(L): timed.append([round(segs[bounds[k] + 1][0], 2), round(segs[bounds[k + 1]][1], 2)])
    else:                                                             # few pauses: split speech span by text length
        a0, b0 = (segs[0][0], segs[-1][1]) if segs else (0, dur); span = b0 - a0; acc = a0
        for x in w: timed.append([round(acc, 2), round(acc + span * x / sum(w), 2)]); acc += span * x / sum(w)
    caps = [[a, max(a + 0.6, b + 0.15), t] for (a, b), t in zip(timed, texts)]
    for j in range(len(caps) - 1): caps[j][1] = min(caps[j][1], caps[j + 1][0])
    out = dict(voice=os.path.abspath(audio), duration=round(dur, 2), captions=caps)
    json.dump(out, open(os.path.join(proj, "captions_voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out
