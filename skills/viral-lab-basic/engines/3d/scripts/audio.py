#!/usr/bin/env python3
"""Sound design for a reel: real sound effects (CC0 SFX Kit, in assets/sfx) placed on exact
moments, over a calm music bed (your own music file, or a soft synthesized pad).

Usage:
  audio.py OUT.wav TOTAL_SECONDS EVENTS.json [--mood calm|hijaz|beat|maqsum|none] [--music FILE]

EVENTS.json: [[moment_seconds, "sound-id", {"gain": dB, "rate": 1.0}], ...]
  - "sound-id" is a file in assets/sfx (see assets/sfx/sfx.json or `python reel.py sounds`).
  - The sound is placed so its sync point lands on the moment: start = moment - sync.at / rate.
  - gain is in dB (0 = the kit's matched level, about -20 LUFS at its peak; use -4..-12 for calm videos).
Old-style names (whoosh, riser, clink, pop, ...) are mapped to kit sounds.
Needs: numpy, ffmpeg on PATH.
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.join(os.path.dirname(HERE), "assets", "sfx")
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")

ALIASES = {  # legacy names -> kit ids
    "whoosh": "whoosh-slow-soft", "swish": "whoosh-medium-soft", "impact": "boom-hit-soft", "riser": "riser-2s-soft",
    "clink": "impact-light-firm", "click": "click-latch-firm", "tick": "impact-light-firm", "ratchet": "mechanical-ratchet-light",
    "shimmer": "shimmer-long-soft", "sparkle": "shimmer-short-soft", "chime": "tone-ding-mid", "pop": "pop-small-in",
    "hum": "digital-process-subtle", "flash": "boom-hit-soft", "reveal": "shimmer-medium-soft",
}


_BANK = None
def load_meta():
    with open(os.path.join(SFX_DIR, "sfx.json"), encoding="utf-8") as f:
        return {s["id"]: s for s in json.load(f)["sounds"]}

def sound(meta_entry):
    """Samples of one kit sound: sliced from the packed bank (assets/sfx/bank.flac) or read from its own file."""
    global _BANK
    if "bank" in meta_entry:
        if _BANK is None: _BANK = decode(os.path.join(SFX_DIR, "bank.flac"))
        a, n = meta_entry["bank"]; return _BANK[a:a + n].copy()
    return decode(os.path.join(SFX_DIR, meta_entry["file"]))


def decode(path):
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def resample(x, rate):
    if abs(rate - 1) < 1e-6:
        return x
    n = int(len(x) / rate)
    src = np.arange(n) * rate
    return np.stack([np.interp(src, np.arange(len(x)), x[:, c]) for c in range(2)], 1)


def onepole_lp(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    # vectorised-enough IIR via lfilter-like recursion in chunks
    y = np.empty_like(x); s = np.zeros(x.shape[1:])
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s; y[i] = s
    return y


def pad(total, mood):
    """A calm, slowly breathing pad. 'hijaz' leans on D–Eb–F#–G colours, 'calm' on a soft minor."""
    n = int(SR * (total + 1)); t = np.arange(n) / SR
    if mood == "hijaz":
        chords = [[73.42, 146.83, 220.0, 293.66], [77.78, 155.56, 233.08, 311.13], [73.42, 146.83, 185.0, 293.66], [98.0, 146.83, 196.0, 293.66]]
    else:
        chords = [[110.0, 164.81, 220.0, 261.63], [87.31, 174.61, 220.0, 261.63], [98.0, 196.0, 246.94, 293.66], [82.41, 164.81, 207.65, 246.94]]
    seg = 8.0
    L = np.zeros(n); R = np.zeros(n)
    for k in range(int(total / seg) + 2):
        a0 = int((k * seg - 1.5) * SR); a, b = max(0, a0), min(n, int(((k + 1) * seg + 2.5) * SR))
        if a >= n:
            break
        tt = (np.arange(a, b) - a0) / SR
        env = np.clip(tt / 3.0, 0, 1) ** 2 * np.clip((seg + 4 - tt) / 3.0, 0, 1) ** 2
        for j, f in enumerate(chords[k % len(chords)]):
            for d, pan in ((-0.6, -0.5), (0.6, 0.5)):  # gently detuned pairs, spread in stereo
                ff = f * 2 ** (d / 1200)
                v = (np.sin(2 * np.pi * ff * tt + j) + .18 * np.sin(4 * np.pi * ff * tt) + .06 * np.sin(6 * np.pi * ff * tt))
                v *= (1 if j == 0 else .55) * env * (0.8 + 0.2 * np.sin(2 * np.pi * (0.05 + .02 * j) * tt))
                L[a:b] += v * (1 - pan) * .5; R[a:b] += v * (1 + pan) * .5
    # soft air
    air = np.random.default_rng(3).standard_normal((n, 2)) * .02
    air = onepole_lp(air[: n // 8 + 1], 900).repeat(8, 0)[:n] if n > 8 else air
    L += air[:, 0] * 2; R += air[:, 1] * 2
    out = np.stack([L, R], 1)
    m = np.abs(out).max() or 1
    out = out / m * .18
    fi, fo = min(int(2.5 * SR), len(out) // 3), min(int(3.0 * SR), len(out) // 3)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return out


def groove(total, mood):
    """Soft synthesised percussion under the pad. 'maqsum': the Arab 4/4 (dum tek . tek dum . tek .) at 96 bpm; 'beat': a modern kick, clap and hat at 104 bpm."""
    n = int(SR * (total + 1)); out = np.zeros(n); rng = np.random.default_rng(5); st = 60 / (96 if mood == "maqsum" else 104) / 2; T = np.arange(int(SR * .45)) / SR
    hp = lambda x: np.diff(x, prepend=0)
    dum = np.sin(2 * np.pi * (62 * T + 38 * .05 * (1 - np.exp(-T / .05)))) * np.exp(-T / .13); tek = (hp(rng.standard_normal(len(T))) * np.exp(-T / .018) * .35 + np.sin(2 * np.pi * 420 * T) * np.exp(-T / .03) * .3)
    ka = tek * .45; hat = hp(hp(rng.standard_normal(len(T)))) * np.exp(-T / .012) * .12; clap = hp(rng.standard_normal(len(T))) * np.exp(-T / .05) * .3
    bar = {0: dum, 1: tek, 3: tek, 4: dum, 6: tek, 2: ka, 7: ka} if mood == "maqsum" else {0: dum, 2: clap + hat, 4: dum, 5: dum * .6, 6: clap + hat, 1: hat, 3: hat, 7: hat}
    for i in range(int(total / st)):
        x = bar.get(i % 8)
        if x is None or i * st > total - 1.2: continue
        a = int(i * st * SR); b = min(n, a + len(x)); out[a:b] += x[:b - a] * (1 if i % 8 in (0, 4) else .75)
    out[:int(.6 * SR)] *= np.linspace(.2, 1, int(.6 * SR)); return np.stack([out, out], 1) * .2


def proc_sound(sid, opt, seed):
    """Procedural sounds (no files): proc:scribble (marker on whiteboard), proc:erase, proc:tap, proc:paper (paper rustle),
    proc:stitch (needle and thread), proc:thread (thread pulled out), proc:wind (desert wind with gusts), proc:brush (wet plaster brushed on).
    opt: {"dur": seconds, "gain": dB}. Deterministic per seed."""
    kind = sid.split(":", 1)[1]; dur = float(opt.get("dur", 0.6 if kind != "tap" else 0.08))
    rng = np.random.default_rng(int(seed * 1000) % (2 ** 31)); n = max(64, int(SR * dur)); t = np.arange(n) / SR
    noise = rng.standard_normal((n, 2))
    def band(x, lo, hi):
        X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x), axis=0)
    if kind == "scribble":
        x = band(noise, 1800, 7000)
        rate = 6.5 + 2.5 * np.sin(2 * np.pi * 0.7 * t + rng.random() * 6)
        env = np.clip(np.sin(2 * np.pi * np.cumsum(rate) / SR), 0, 1) ** 1.5 * (0.6 + 0.4 * rng.random())
        x *= (0.25 + 0.75 * env)[:, None] * 0.22
    elif kind == "erase":
        x = band(noise, 300, 2500); env = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.2 * t)); x *= env[:, None] * 0.25
    elif kind == "paper":
        x = band(noise, 800, 9000) * (rng.random((n, 1)) > 0.97) * 1.2 + band(noise, 400, 3000) * 0.08
    elif kind == "stitch":      # needle and thread: a tick, then the thread pulled through, about 9 times a second
        ph = (t * 9 + 0.12 * np.sin(2 * np.pi * 0.9 * t)) % 1; x = band(noise, 2600, 9000) * (np.exp(-ph / 0.035) * 0.42 + np.clip(ph - 0.25, 0, 1) * (ph < 0.8) * 0.16)[:, None]
    elif kind == "thread":      # a long thread pulled out fast
        x = band(noise, 1500, 8000) * (np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 60 * t * (1 + t))))[:, None] * 0.3
    elif kind == "wind":
        g = 1 + 0.35 * np.sin(2.1 * t + rng.random() * 6) * np.sin(0.83 * t); e = np.clip(t / min(2.0, dur * .4), 0, 1) ** 1.5 * np.clip((dur - t) / min(0.8, dur * .3), 0, 1); x = (band(noise, 140, 700) * 0.9 + band(noise, 700, 1900) * 0.16) * (g * e)[:, None]
    elif kind == "brush":
        x = band(noise, 900, 4800) * (np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.3 * (0.75 + 0.25 * np.sin(2 * np.pi * 9 * t)))[:, None] * 0.35
    else:  # tap
        x = band(noise, 1200, 5000) * np.exp(-t / 0.012)[:, None] * 0.9
    f = min(n // 4, int(0.015 * SR)); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x


def main():
    a = sys.argv
    out, total = a[1], float(a[2])
    events = json.load(open(a[3], encoding="utf-8")) if len(a) > 3 and a[3] != "-" else []
    mood = a[a.index("--mood") + 1] if "--mood" in a else "calm"
    music = a[a.index("--music") + 1] if "--music" in a else None
    meta = load_meta()
    n = int(SR * (total + 1))
    mix = np.zeros((n, 2))
    cache = {}
    for ev in events:
        moment, sid = float(ev[0]), ev[1]
        opt = ev[2] if len(ev) > 2 else {}
        sid = ALIASES.get(sid, sid)
        if sid.startswith("proc:"):
            x = proc_sound(sid, opt, moment) * 10 ** (float(opt.get("gain", 0.0)) / 20)
            i0 = max(0, int(round(moment * SR))); j = min(n, i0 + len(x))
            if j > i0: mix[i0:j] += x[: j - i0]
            continue
        if sid not in meta:
            print(f"[audio] unknown sound '{sid}', skipped"); continue
        if sid not in cache:
            cache[sid] = sound(meta[sid])
        rate = float(opt.get("rate", opt.get("pitch", 1.0)))
        lo, hi = (meta[sid].get("adapt") or {}).get("rate", [1, 1]) or [1, 1]
        rate = min(max(rate, lo), hi) if (lo, hi) != (1, 1) else 1.0
        x = resample(cache[sid], rate)
        x = x * 10 ** (float(opt.get("gain", 0.0)) / 20)
        start = moment - meta[sid]["sync"]["at"] / rate
        i0 = int(round(start * SR)); s0 = 0
        if i0 < 0:
            s0 = -i0; i0 = 0
            x = x[s0:].copy(); f = min(len(x), int(.02 * SR)); x[:f] *= np.linspace(0, 1, f)[:, None]
        j = min(n, i0 + len(x))
        if j > i0:
            mix[i0:j] += x[: j - i0]
    if music and os.path.exists(music):
        m = decode(music)
        reps = int(np.ceil(n / len(m))); m = np.tile(m, (reps, 1))[:n]
        fo = min(int(3 * SR), len(m) // 3); m[-fo:] *= np.linspace(1, 0, fo)[:, None]
        mix += m * 10 ** (-14 / 20)
    elif mood != "none":
        mix += pad(total, "hijaz" if mood == "maqsum" else "calm" if mood == "beat" else mood)
        if mood in ("maqsum", "beat"): mix += groove(total, mood)
    peak = np.abs(mix).max()
    if peak > .95:
        mix = np.tanh(mix / peak * 1.4) * .9
    data = (np.clip(mix[: int(SR * total)], -1, 1) * 32767).astype("<i2")
    import wave
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


if __name__ == "__main__":
    main()
