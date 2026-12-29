#!/usr/bin/env python3
"""viral-lab command line — one entry point for every style and every production step.

  python3 lab.py doctor                         check python packages, ffmpeg, fonts, chromium (3D)
  python3 lab.py styles                         list the styles and when to use each
  python3 lab.py new NAME --style STYLE         create projects/NAME with brief/facts/hooks/script files + a starter episode
  python3 lab.py stills NAME 1.5,6,12           frames to inspect (any style)
  python3 lab.py render NAME [--silent]         full render + QC (contact sheet, report, light copy)
  python3 lab.py variants VIDEO --formats 1x1,16x9,4x5     re-frame a 9:16 video for other platforms (blurred fill)
  python3 lab.py cut VIDEO --start 0 --end 15   short cut-down (e.g. a 15 s teaser)
  python3 lab.py cover VIDEO --t 2.5            cover.jpg from the most striking moment
  python3 lab.py package NAME                   collect deliverables into projects/NAME/deliver/ (video, light, cover, post.md)
  python3 lab.py sounds [query]                 search the bundled CC0 sound effects
  python3 lab.py insights                       print the learning log (what worked / what didn't)
  python3 lab.py ai-prompts NAME               numbered generator prompts from an AI project's timeline.json (style ai)
  python3 lab.py ideas "NICHE" [--n 30]         idea bank for a niche: scored ideas, series, 30-day calendar, best style per idea
  python3 lab.py panel [--port 8765]            open the local control panel (brand, ideas board, projects, renders, analytics)
  python3 lab.py best-times | publish NAME --platforms tiktok,reels,shorts [--via connector|api|manual] | queue | post-due
  python3 lab.py comments FILE [--niche KEY]     mine questions from comments -> new ideas («رد على تعليق»)
  python3 lab.py hooks-ab NAME [--secs 4] | hooks-win NAME B   render the first seconds with 3 hooks, record the winner
  python3 lab.py radar [--niches a,b] [--n 5]   morning trend radar: 5 fresh ideas per niche into the board (for a scheduled task)
  python3 lab.py voice-prep NAME [--dialect levantine] | voice-sync NAME voice.mp3   voice-over script + auto caption timing
  python3 lab.py client new NAME --videos 12 | client plan NAME | client report NAME   monthly done-for-you service
  python3 lab.py brand [--set key=value ...]    show / edit the brand kit used by every engine (handle, colours, fonts, outro)
  python3 lab.py pack list | pack use restaurants | pack make restaurants 3 --name offer --set product=… price=4 image=photo.jpg   trade packs, 30 ideas each
  python3 lab.py fill NAME key=value …          edit a data-driven project (product, chat, news, kids, race, pack words) without touching code
  python3 lab.py ad NAME --set product="…" price=12 image=photo.jpg features="a;b;c" [--render]     product ad from one photo
  python3 lab.py edit NAME recording.mp4|voice.m4a --colors classic|ocean|forest|sun|violet|gold|brand|"#paper,#ink,#accent"   edits your own recording
  python3 lab.py edit NAME --look all | --look neon       compare the 18 looks on your own recording, then switch
  python3 lab.py edit NAME --screen laptop|monitor|off     the montage plays in an editing window on a real screen
  python3 lab.py make NAME --idea "…" --style STYLE [--goal views|sales|community|search] [--script my_script.txt]   the company: idea + style -> platform, hooks, script, design
  python3 lab.py check NAME                     what the plan still needs (render refuses until this is empty)
  python3 lab.py like NAME reference.mp4|.png   learn the style of a reference; like NAME --compare result.mp4 measures how close the result is
  python3 lab.py from-link URL [--name NAME]    product page -> ready ad; article -> researched outline
  python3 lab.py page add|key|import|sync|report|due|list   connect your own pages and analyse them on a schedule
  python3 lab.py proof plan | proof report      the 30-video proof run and its real numbers
STYLE: pixel | pixel-science | 3d | motion | paper | maps | ornament | whiteboard | kinetic | infographic | comics | product | chat | news | kids | race | gilded | living | fresco | stitch | edit | ai
"""
import os, sys, shutil, subprocess, json, argparse, glob, re

LAB = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(LAB, "engines")
PROJ = os.path.join(os.getcwd(), "projects")
STYLES = {
    "pixel": ("Pixel-art body simulation (60 fps, microscopic worlds, thousands of particles)", "what happens inside your body / cells / microbes / venom / medicine",
              os.path.join(ENG, "pixel", "episodes", "episode_template.py")),
    "pixel-science": ("Pixel-art science of things (cut-aways, molecules, air flow, slow motion, live counters, sound)", "how a thing works, bursts, breaks or flies: food, sport, tools, materials, physics",
                      os.path.join(ENG, "pixel", "episodes", "popcorn.py")),
    "3d": ("Cinematic 3D explainer (Three.js, PBR materials, real SFX)", "how machines/objects work, inventions, astronomy, engineering",
           None),
    "motion": ("Bold motion graphics / infographic (numbers, icons, kinetic type)", "facts & numbers, comparisons, lists, 'did you know', health/finance stats",
               os.path.join(ENG, "motion", "examples", "heart_numbers.py")),
    "paper": ("Paper cut-out / collage storytelling (textured layers, stop-motion boil)", "history stories, origins of things, culture, kids-friendly explainers",
              os.path.join(ENG, "paper", "examples", "story_of_paper.py")),
    "maps": ("Animated maps & history (real world map, routes, pins, years)", "journeys, empires, trade routes, battles, migrations, geography facts",
             os.path.join(ENG, "maps", "examples", "ibn_battuta.py")),
    "ornament": ("Islamic geometry + gilded calligraphy (star patterns, arches, lanterns, rosettes)", "Islamic history, Arab scientists, Ramadan/Eid, Arabic language, heritage",
                 os.path.join(ENG, "ornament", "examples", "house_of_wisdom.py")),
    "whiteboard": ("Hand-drawn whiteboard explainer (marker pen, doodles, panning board)", "how/why science, money & business concepts, study tips, step-by-step logic",
                   os.path.join(ENG, "whiteboard", "examples", "sky_blue.py")),
    "kinetic": ("Kinetic typography (the words are the video: slams, flying camera, colour flips)", "psychology facts, quotes, punchy claims, motivation, hot takes, rules/tips",
                os.path.join(ENG, "kinetic", "examples", "doorway.py")),
    "infographic": ("Data journalism (pictographs, bars, races, donuts, counters)", "statistics, 'the world as 100 people', rankings, money, population, comparisons",
                    os.path.join(ENG, "infographic", "examples", "world_100.py")),
    "comics": ("Comic book / pop-art (mascots, speech bubbles, halftone, SFX words)", "X vs Y battles, myths vs facts, food & everyday science, kids, funny debates",
               os.path.join(ENG, "comics", "examples", "coffee_vs_tea.py")),
    "product": ("Product ad from one photo (cut-out, selling points, price, call to action)", "shops, restaurants, launches, offers: anything with a photo and a price",
                os.path.join(ENG, "product", "example.json")),
    "chat": ("Messenger conversation (typing dots, bubbles, reactions)", "funny stories, customer questions, 'you vs your brain', dialogues",
             os.path.join(ENG, "extras", "chat.json")),
    "news": ("Breaking-news bulletin (headline slam, ticker, fact cards), clearly labelled", "history as breaking news, launches, announcements, weekly round-ups",
             os.path.join(ENG, "extras", "news.json")),
    "kids": ("Illustrated bedtime storybook (parallax worlds, cute characters)", "children's stories, values, first words, animals",
             os.path.join(ENG, "extras", "kids.json")),
    "gilded": ("Gilded manuscript (paper-cut lapis skies, gold rims, light rays, filigree frame)", "epic narration, history, astronomy, heritage, reflective stories",
               os.path.join(ENG, "extras", "gilded.json")),
    "living": ("Living manuscript (golden paper-cut worlds, illuminated border, silent, no text; prophets only as light)", "prophets' stories, Quran stories, creation, sacred history",
               os.path.join(ENG, "extras", "living.json")),
    "fresco": ("Living fresco (mineral pigments soaking into white plaster, daylight, captions, voice; prophets only as light)", "prophets' stories, season 2 of «من البداية», ancient peoples, sacred history",
               os.path.join(ENG, "extras", "fresco.json")),
    "stitch": ("«غُرزة», the lab's own signature style: the whole video is cross-stitched on cloth by one thread, pictures live, come undone, the cloth turns over", "stories, heritage, secrets, numbers, gifts, brands that want a look nobody else has",
               os.path.join(ENG, "extras", "stitch.json")),
    "edit": ("Edits YOUR recording: talking video or voice only -> words on the beat of the voice, solid 3D objects, your three colours", "a person talking, a voice note, a podcast bit, an ad read: anything already recorded",
             None),
    "race": ("Bar chart race (values over the years, ranks overtaking)", "rankings over time, countries, sports, companies, prices",
             os.path.join(ENG, "extras", "race.json")),
    "ai": ("AI-generated clips assembled with Arabic captions, sound, transitions (any generator)", "historical POV vlogs, talking objects, fruit dramas, what-if, ASMR, cinematic mysteries",
           os.path.join(ENG, "aiclips", "examples", "pov_baghdad.timeline.json")),
}
SPEC_STYLES = {"product": "product", "chat": "extras", "news": "extras", "kids": "extras", "race": "extras", "gilded": "extras", "living": "extras", "fresco": "extras", "stitch": "extras", "edit": "extras"}      # data-driven: spec.json is the whole episode
PIXEL = ("pixel", "pixel-science")      # both run on engines/pixel
_ENGINE_DIR = {"pixel": "pixel", "pixel-science": "pixel/scripts/simkit/science.py", "3d": "3d/reel.py", "ai": "aiclips", **{k: f"extras/{k}.py" for k in ("chat", "news", "kids", "race", "gilded", "living", "fresco", "stitch", "edit")}}
STYLES = {k: v for k, v in STYLES.items() if os.path.exists(os.path.join(ENG, _ENGINE_DIR.get(k, k)))}   # editions ship a subset
SMOOTH = ("motion", "paper", "maps", "ornament", "whiteboard", "kinetic", "infographic", "comics", *SPEC_STYLES)
def docs(d):
    """The project's working papers, blank (lab/templates.txt); papers already there stay."""
    for part in open(os.path.join(LAB, "lab", "templates.txt"), encoding="utf-8").read().split("=== ")[1:]:
        f, body = part.split("\n", 1); p = os.path.join(d, f)
        if not os.path.exists(p): open(p, "w", encoding="utf-8").write(body)

def sh(cmd, **kw): print("$", " ".join(cmd)); return subprocess.run(cmd, check=True, **kw)

def doctor(_):
    ok = True
    for mod in ("numpy", "PIL", "cv2", "cairo"):
        try: __import__(mod); print(f"  ok   {mod}")
        except ImportError: ok = False; print(f"  MISS {mod}  ->  pip install {'opencv-python-headless' if mod == 'cv2' else 'pycairo' if mod == 'cairo' else 'pillow' if mod == 'PIL' else mod} --break-system-packages")
    from PIL import features
    print(f"  {'ok  ' if features.check('raqm') else 'MISS'} libraqm (Arabic shaping)"); ok &= features.check("raqm")
    for b in ("ffmpeg", "ffprobe"):
        print(f"  {'ok  ' if shutil.which(b) else 'MISS'} {b}"); ok &= bool(shutil.which(b))
    print("  3D engine:"); subprocess.run([sys.executable, os.path.join(ENG, "3d", "reel.py"), "doctor"])
    print("doctor:", "OK" if ok else "fix the lines marked MISS")

def styles(_):
    for k, (what, when, _) in STYLES.items(): print(f"\n  {k:7s} {what}\n          best for: {when}")

def new(a):
    _new(a); p = os.path.join(PROJ, a.name, "project.json"); m = json.load(open(p)); m["gate"] = True; json.dump(m, open(p, "w"), indent=1)          # every new video goes through the company
def make(a):
    """Idea + style -> a project with its strategy started; or lock the user's own script."""
    d = os.path.join(PROJ, a.name); has = os.path.exists(os.path.join(d, "project.json")); C = _L("company"); st = a.style or (_proj(a.name)[1]["style"] if has else None); old = json.load(open(os.path.join(d, "strategy.json"), encoding="utf-8")) if os.path.exists(os.path.join(d, "strategy.json")) else {}
    if not st: sys.exit("which style? --style " + " | ".join(STYLES))
    if not (a.idea or a.script or old): sys.exit('what is the idea? --idea "…"')
    if not has: new(argparse.Namespace(name=a.name, style=st))
    elif _proj(a.name)[1]["style"] != st: sys.exit(f"{a.name} is a {_proj(a.name)[1]['style']} project: use another name for {st}")
    s = C.start(d, a.idea or old.get("idea", ""), st, a.goal or old.get("goal", "views"), a.script, os.getcwd()); M = _L("reference").apply(d, st); print(f"platform: {s['platform']['pick']}  ({s['platform']['why']})  [{s['platform']['source']}]"); [print(f"   {n:18s} {v}") for n, v in s["platform"]["ranking"]]
    if M: print("reference applied: colours", M["colors"], "· shot rhythm in shotlist.md")
    print("script: the user's own, locked" if s["script"] == "user" else f"next: fill {d}/strategy.json and script.md (10 hooks, emotion, likes, comments, shares, design), then  lab.py check {a.name}")
def check(a):
    d, m = _proj(a.name); P = _L("company").problems(d); print("\n".join("  - " + x for x in P) if P else "الخطة كاملة ✓  " + (f"الهوك: {json.load(open(os.path.join(d, 'strategy.json'), encoding='utf-8')).get('hook') or 'سكربت المستخدم'}")); sys.exit(1 if P else 0)
def like(a):
    R = _L("reference"); d = os.path.join(PROJ, a.name)
    if a.compare: S, B = R.compare(d, a.compare); [print(f"  {k:12s} {v}%") for k, v in S]; print(f"look at {d}/reference/sheet.jpg next to result.jpg for composition, type and texture"); return
    if not a.file or not os.path.exists(a.file): sys.exit("give the reference file: lab.py like NAME reference.mp4 (or a picture)")
    M = R.learn(a.file, d); print(json.dumps({k: v for k, v in M.items() if k != "shots"}, ensure_ascii=False)); print(f"shots: {M['shots'][:30]}\nnow LOOK at {d}/reference/sheet.jpg, fill style_card.md, pick the closest engine, then  lab.py make {a.name} --idea … --style …")
def _new(a):
    if a.style == "edit": sys.exit("this style starts from a recording:  python3 lab.py edit NAME recording.mp4 --colors …   (no --colors prints the choices)")
    if a.style in SPEC_STYLES:
        d = _spec_project(a.name, a.style, a.style); sp = json.load(open(STYLES[a.style][2], encoding="utf-8")); sp["name"] = a.name
        if not os.path.exists(os.path.join(d, "spec.json")):
            if sp.get("image"): shutil.copy(os.path.join(ENG, SPEC_STYLES[a.style], sp["image"]), d)
            json.dump(sp, open(os.path.join(d, "spec.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"created {d}  (style {a.style}; everything on screen is in spec.json, now holding the example: replace it, then stills / render)"); return
    d = os.path.join(PROJ, a.name); os.makedirs(d, exist_ok=True)
    docs(d)
    meta = {"name": a.name, "style": a.style}
    if a.style == "3d":
        sh([sys.executable, os.path.join(ENG, "3d", "reel.py"), "new", os.path.join(d, "reel"), "--example", "astrolabe"])
        meta["entry"] = "reel"
    elif a.style == "ai":
        os.makedirs(os.path.join(d, "clips"), exist_ok=True); os.makedirs(os.path.join(d, "img"), exist_ok=True)
        shutil.copy(STYLES["ai"][2], os.path.join(d, "timeline.json")); meta["entry"] = "timeline.json"
    elif a.style in SMOOTH:
        rel = os.path.relpath(os.path.join(ENG), d).replace("\\", "/")
        hdr = ("import os as _o, sys as _s\n_H = _o.path.dirname(_o.path.abspath(__file__))\n"
               f"_s.path[:0] = [_o.path.join(_H, '{rel}', x) for x in ('common', '{a.style}', 'formats', 'motion', 'paper', 'maps')]\n")
        src = open(STYLES[a.style][2], encoding="utf-8").read()
        open(os.path.join(d, "episode.py"), "w", encoding="utf-8").write(hdr + src); meta["entry"] = "episode.py"
    else:
        dst = os.path.join(d, "episode.py"); src = open(STYLES[a.style][2], encoding="utf-8").read()
        rel = os.path.relpath(os.path.join(ENG), d).replace("\\", "/")
        if a.style in PIXEL:
            src = src.replace('os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")', f'os.path.join(os.path.dirname(os.path.abspath(__file__)), "{rel}/pixel/scripts")')
        else:
            src = re.sub(r'(H_ = os.path.dirname\(os.path.abspath\(__file__\)\))', r'\1', src)
            src = src.replace('os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common")', f'os.path.join(os.path.dirname(os.path.abspath(__file__)), "{rel}/common")')
            src = src.replace('os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")', f'os.path.join(os.path.dirname(os.path.abspath(__file__)), "{rel}/{a.style}")')
            src = src.replace('for p in ("../../common", "..", "../../motion", "../../paper"): sys.path.insert(0, os.path.join(H_, p))',
                              f'for p in ("{rel}/common", "{rel}/maps", "{rel}/motion", "{rel}/paper"): sys.path.insert(0, os.path.join(H_, p))')
            src = src.replace('sys.path.insert(0, os.path.join(H_, "..", "..", "common")); sys.path.insert(0, os.path.join(H_, ".."))',
                              f'sys.path.insert(0, os.path.join(H_, "{rel}/common")); sys.path.insert(0, os.path.join(H_, "{rel}/{a.style}"))')
        open(dst, "w", encoding="utf-8").write(src); meta["entry"] = "episode.py"
    json.dump(meta, open(os.path.join(d, "project.json"), "w"), indent=1)
    print(f"created {d}  (style {a.style}; edit brief.md -> facts.md -> hooks.md -> script.md -> shotlist.md, then the episode)")

def _proj(name):
    d = os.path.join(PROJ, name); m = json.load(open(os.path.join(d, "project.json"))); return d, m

AICLIPS = os.path.join(ENG, "aiclips", "aiclips.py")
def stills(a):
    d, m = _proj(a.name)
    if m["style"] == "ai": sh([sys.executable, AICLIPS, "timeline.json", "--stills", a.times, "--out", "out"], cwd=d); return
    if m["style"] == "3d": sh([sys.executable, os.path.join(ENG, "3d", "reel.py"), "stills", os.path.join(d, "reel"), a.times])
    else: sh([sys.executable, "episode.py", "--stills", a.times, "--out", "out"], cwd=d)

def render(a):
    d, m = _proj(a.name); todo = _L("company").problems(d) if m.get("gate") else []
    if todo: sys.exit(f"{a.name}: the plan is not finished, {len(todo)} left (agents/03_hook_lab.md, 04_scriptwriter.md; a complete script from the user: lab.py make {a.name} --script FILE):\n  - " + "\n  - ".join(todo))
    if m["style"] == "ai":
        missing = [x["src"] for x in json.load(open(os.path.join(d, "timeline.json"), encoding="utf-8"))["shots"] if not os.path.exists(os.path.join(d, x["src"]))]
        if missing: sys.exit("missing clips (generate them first — see `lab.py ai-prompts`): " + ", ".join(missing))
        sh([sys.executable, AICLIPS, "timeline.json", "--out", "out"] + (["--silent"] if a.silent else []), cwd=d); _stamp_logo(d); return
    left = _missing(d)
    if left: sys.exit("fill these in spec.json first: " + " ".join(left))
    if m["style"] == "3d":
        sh([sys.executable, os.path.join(ENG, "3d", "reel.py"), "lint", os.path.join(d, "reel")])
        sh([sys.executable, os.path.join(ENG, "3d", "reel.py"), "render", os.path.join(d, "reel"), "--out", os.path.join(d, "out", f"{a.name}.mp4")])
    else:
        sh([sys.executable, "episode.py", "--arabic-test"] if m["style"] in PIXEL else [sys.executable, "episode.py", "--stills", "1", "--out", "out"], cwd=d)
        cmd = [sys.executable, "episode.py"] + (["--silent"] if a.silent and m["style"] != "pixel" else []) + ([] if m["style"] in PIXEL else ["--out", "out"])
        if m.get("hook_winner") and m["style"] not in PIXEL: cmd += ["--hook", str("ABC".index(m["hook_winner"]))]
        sh(cmd, cwd=d)
    if m["style"] in ("3d", *PIXEL): _stamp_logo(d)

def _stamp_logo(d):
    """pixel / 3d / ai draw no brand kit themselves: put the logo on their finished files (the master stays clean)."""
    sys.path[:0] = [os.path.join(ENG, "common")]; import stage as T, tempfile
    b = T.brand()
    if not b.get("logo") or b.get("watermark") == "off" or b.get("logo_use") == "outro": return
    s = T.logo_surface(190, 92)
    if s is None: return
    png = os.path.join(tempfile.mkdtemp(), "logo.png"); s.write_to_png(png)
    for v in glob.glob(os.path.join(d, "out", "*.mp4")):
        if "_master" in v: continue
        t = v[:-4] + ".tmp.mp4"; sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", v, "-i", png, "-filter_complex", "overlay=60:82", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", t]); os.replace(t, v)

def variants(a):
    src = a.video; base = os.path.splitext(src)[0]
    sizes = {"1x1": (1080, 1080), "4x5": (1080, 1350), "16x9": (1920, 1080), "9x16": (1080, 1920)}
    for f in a.formats.split(","):
        W, H = sizes[f]; out = f"{base}_{f}.mp4"
        flt = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.12[bg];"
               f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
        sh(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", flt, "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-movflags", "+faststart", out])
        print("wrote", out)

def cut(a):
    out = a.out or os.path.splitext(a.video)[0] + f"_cut{int(a.start)}-{int(a.end)}.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(a.start), "-to", str(a.end), "-i", a.video, "-c:v", "libx264", "-crf", "20", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-af", f"afade=t=out:st={max(0, a.end - a.start - 0.4)}:d=0.4", "-movflags", "+faststart", out]); print("wrote", out)

def cover(a):
    out = a.out or os.path.splitext(a.video)[0] + "_cover.jpg"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(a.t), "-i", a.video, "-frames:v", "1", "-q:v", "2", out]); print("wrote", out)

def package(a):
    d, m = _proj(a.name); dl = os.path.join(d, "deliver"); os.makedirs(dl, exist_ok=True)
    vids = sorted(glob.glob(os.path.join(d, "out", "*.mp4")) + glob.glob(os.path.join(d, "episodes", "out", "*.mp4")))
    for v in vids:
        if "_master" in v: continue
        shutil.copy(v, dl)
    for f in ("post.md", "facts.md"):
        if os.path.exists(os.path.join(d, f)): shutil.copy(os.path.join(d, f), dl)
    main = [v for v in vids if "_master" not in v and "-light" not in v and "_cut" not in v and "_1x1" not in v]
    if main: cover(argparse.Namespace(video=main[0], t=a.t, out=os.path.join(dl, "cover.jpg")))
    print("deliverables in", dl); [print("  ", x) for x in sorted(os.listdir(dl))]

def ai_prompts(a):
    d, m = _proj(a.name); J = json.load(open(os.path.join(d, "timeline.json"), encoding="utf-8"))
    style = J.get("style_line", ""); ch = J.get("character", "")
    print(f"# {J.get('name')} — {len(J['shots'])} shots  (paste each prompt into your video generator; save as the src path)\n")
    for i, s_ in enumerate(J["shots"], 1):
        p = s_.get("prompt", "(no prompt)"); full = ", ".join(x for x in (p, ("character: " + ch) if ch else "", style) if x)
        print(f"{i:02d}. [{s_['src']}  ~{s_['dur']}s]\n    {full}\n")

def ideas(a):
    sys.path.insert(0, os.path.join(LAB, "lab")); import ideas as I
    bank = I.generate(a.niche, a.topics.split(",") if a.topics else None, a.n, start=a.start)
    base = I.write(bank, os.path.join(os.getcwd(), "ideas"))
    print(f"{len(bank['ideas'])} ideas for «{bank['niche']}» -> {base}.md / .json\n")
    for c in bank["ideas"][:a.show]: print(f"  {c['id']}  {c['score']:5.2f}  [{c['style']:11s}] {c['title']}\n                       هوك: {c['hook_line']}")
    print("\nnext: the idea-engine agent researches trends for these, re-scores and presents the top ideas (agents/00_idea_engine.md)")

def panel(a):
    sys.path.insert(0, os.path.join(LAB, "lab")); import panel as P
    if a.export: P.export(a.export)
    else: P.serve(a.port, not a.no_open)

def brand(a):
    """Show or edit the brand kit (workspace brand.json overrides the skill defaults)."""
    sys.path.insert(0, os.path.join(LAB, "lab")); import panel as P
    b = P.brand()
    for kv in a.set or []:
        k, v = kv.split("=", 1); b[k] = v
    if a.set: json.dump(b, open(os.path.join(os.getcwd(), "brand.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(b, ensure_ascii=False, indent=1))

def _L(name):
    p = os.path.join(LAB, "lab")
    if p not in sys.path: sys.path.insert(0, p)
    import importlib; return importlib.import_module(name)
def _missing(d):
    sp = os.path.join(d, "spec.json"); return _L("business").missing(json.load(open(sp, encoding="utf-8"))) if os.path.exists(sp) else []
def _spec_project(name, style, engine):
    """project folder + a small episode.py that reads spec.json (engine: product | chat | news | kids | race | words)."""
    d = os.path.join(PROJ, name); os.makedirs(d, exist_ok=True)
    docs(d)
    rel = os.path.relpath(ENG, d).replace("\\", "/"); dirs = ("common", SPEC_STYLES.get(engine, "extras"), "infographic", "kinetic", "formats")
    open(os.path.join(d, "episode.py"), "w", encoding="utf-8").write("import os as _o, sys as _s\n_H = _o.path.dirname(_o.path.abspath(__file__))\n" f"_s.path[:0] = [_o.path.join(_H, '{rel}', x) for x in {dirs!r}]\n" + open(os.path.join(ENG, "common", "spec_episode.py"), encoding="utf-8").read().replace("ENGINE", engine))
    json.dump({"name": name, "style": style, "entry": "episode.py", "engine": engine}, open(os.path.join(d, "project.json"), "w"), indent=1); return d
def pack(a):
    B = _L("business")
    if a.action == "list":
        for k, p in B.packs().items(): print(f"  {k:12s} {p['name']:24s} {len(p['ideas'])} ideas")
    elif a.action == "use": b = B.use(a.pack, a.start); print(f"{len(b['ideas'])} ideas «{b['niche']}» -> ideas/{b['key']}.json (board + 30-day calendar)")
    elif a.action == "make":
        d, st, i, s = B.make(a.pack, a.n, a.name, a.set); _spec_project(os.path.basename(d), "kinetic" if st == "words" else st, st); left = B.missing(s)
        print(f"{d}  «{i['title']}»\n" + ("still to fill: " + " ".join(left) if left else "ready: python3 lab.py render " + os.path.basename(d)))
    elif a.action == "check": print(" ".join(_missing(os.path.join(PROJ, a.pack))) or "nothing missing")
def fill(a):
    d, m = _proj(a.name); s = json.load(open(os.path.join(d, "spec.json"), encoding="utf-8")); B = _L("business"); B.fill(d, s, a.set); print("still to fill: " + " ".join(B.missing(s)) if B.missing(s) else "spec.json complete")
def ad(a):
    """Product ad straight from the values given (nothing is invented: empty fields are simply not shown)."""
    d = _spec_project(a.name, "product", "product"); sp = os.path.join(d, "spec.json"); B = _L("business")
    s = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else dict(name=a.name, product="[اسم المنتج]", tagline="", image="[صورة المنتج]", hook="", features=[], price="", old_price="", currency="دينار", badge="auto", cta="اطلبه اليوم", contact="", theme="auto", cutout="auto")
    B.fill(d, s, a.set); left = B.missing(s); print(f"{d}\n" + ("still to fill: " + " ".join(left) if left else "spec ready"))
    if a.render and not left: render(argparse.Namespace(name=a.name, silent=False))
def edit(a):
    """The user's recording -> transcript with word times -> first draft of the edit (spec.json)."""
    if "edit" not in STYLES: sys.exit("editing your own recording is part of the Pro edition")
    sys.path[:0] = [os.path.join(ENG, "common"), os.path.join(ENG, "extras")]; import edit as E, looks as K
    sp = os.path.join(PROJ, a.name, "spec.json")
    new = a.file or a.text or a.colors
    if a.look == "all" or (a.look or a.screen) and not new:          # a drafted project: compare the looks, or switch, without touching the scenes
        if not os.path.exists(sp): sys.exit("draft the edit first (edit NAME FILE --colors …), then --look and --screen work on it")
        s = json.load(open(sp, encoding="utf-8")); d = os.path.dirname(sp)
        if a.look == "all": print("one frame of every look that fits this recording; show it and let the user pick:", K.sheet(s, d, os.path.join(d, "looks.jpg"))); return
        look = a.look or s.get("look", "classic"); why = None if look == "classic" else K.fits(look, s.get("video"))
        if why: sys.exit(why)
        if s.get("mood") in ("beat", "none"): s["mood"] = "beat" if look == "classic" else "none"
        s["look"] = look; s["screen"] = s.get("screen", "") if not a.screen else a.screen.replace("off", ""); json.dump(s, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"look: {look}, screen: {s['screen'] or 'off'}. Now stills, then render"); return
    if not a.colors:
        os.makedirs(PROJ, exist_ok=True); print("colours are the user's choice, ask first. Show them:", E.palette_sheet(os.path.join(PROJ, "colours.png"))); [print(f"  {k:8s} {v[0]}  {' '.join(v[1:])}") for k, v in E.PALETTES.items()]
        print("looks (--look NAME, classic when absent):\n  talking video:", " · ".join(f"{k} {v[0]}" for k, v in K.LOOKS.items() if v[1] == "video"), "\n  voice is enough:", " · ".join(f"{k} {v[0]}" for k, v in K.LOOKS.items() if v[1] == "voice"))
        sys.exit('then: --colors NAME, --colors "#accent", --colors "#paper,#ink,#accent", or --colors brand')
    try: E.colours(a.colors)
    except ValueError as e: sys.exit(str(e))
    old = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}; look = a.look or old.get("look", "classic")
    if look != "classic" and look not in K.LOOKS: sys.exit(K.fits(look, True))
    d = _spec_project(a.name, "edit", "edit"); s, raw = E.prepare(d, a.file, a.colors, a.title, a.text, a.gap, a.model, a.lang, a.crop, a.cutout, look); s.update(screen=(a.screen or old.get("screen", "")).replace("off", ""), headline=old.get("headline", "")); json.dump(s, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{d}\n{raw:.1f} s -> {s['dur']:.1f} s after cutting silences, {len(s['scenes'])} scenes\nheard:"); [print(f"  {i + 1:2d} [{c['bg']:6s} {c['show']:8s}] {c['text']}") for i, c in enumerate(s["scenes"])]
    print("next: correct the words in transcript.txt, then  lab.py edit " + a.name + f" --colors {a.colors!r} --text {d}/transcript.txt ; then improve spec.json, stills, render")
def from_link(a):
    K = _L("link"); n, I = K.project(a.url, a.name); d = _spec_project(n, "product" if I["kind"] == "product" else "kinetic", "product" if I["kind"] == "product" else "words"); s = K.fill(d, I)
    print(f"{I['kind']}: «{I['title']}» {I['price']} {I['currency']} -> {d}\nsource saved in source.md; still to fill: {' '.join(_missing(d)) or 'nothing'}")
def page(a):
    G = _L("pages")
    if a.action == "add": print("added", G.add(a.args[0], a.args[1], a.every)["id"])
    elif a.action == "key": G.set_secret(a.args[0]); print("stored on this computer only")
    elif a.action == "remove": G.remove(a.args[0]); print("removed", a.args[0])
    elif a.action == "import": G.page(a.args[0]); n = G.save(a.args[0], G.read_rows(open(a.args[1], encoding="utf-8-sig").read()), a.followers); print(n, "posts ->", G.report(a.args[0])[0])
    elif a.action == "due": [print(f"  {k}: {v}") for k, v in G.run_due()] or print("nothing due")
    elif a.action == "list": [print(f"  {p['id']:28s} every {p['every']} days") for p in G.load()]
    else:
        for k in a.args or [p["id"] for p in G.load()]:
            if a.action == "sync": print(k, G.sync(k), "posts")
            pth, A = G.report(k); print(open(pth, encoding="utf-8").read())
def proof(a):
    R = _L("proof")
    if a.action == "plan": b = R.plan(a.days, a.start); print(f"{len(b['ideas'])} videos from {b['start']} -> proof/plan.md + board"); [print(f"  {c['day']:2d}. [{c['style']:11s}] {c['title']}") for c in b["ideas"]]
    else: print(json.dumps(R.report(), ensure_ascii=False))

def _P():
    sys.path.insert(0, os.path.join(LAB, "lab")); import publish as P; return P

def best_times(a):
    for pf, r in _P().best_times(a.platform).items():
        print(f"  {pf:9s} [{r['source']}]  " + "  ·  ".join(f"{_P().WD[w]} {h}:00" for w, h in r["slots"]))

def publish(a):
    items = _P().package(a.name, a.platforms.split(","), a.at, a.via)
    for x in items: print(f"  {x['id']}  {x['platform_name']:16s} {x['at']}  via {x['via']}  ->  publish/{a.name}/{x['platform']}.json")
    print("\ncaption preview:\n" + items[0]["caption"])
    if a.via == "connector": print("\nagent: show the user video + caption + time per platform and wait for a clear yes before posting with the connector.")

def queue(a):
    P = _P()
    if a.mark: P.mark(a.mark[0], a.mark[1], a.url or ""); print("updated", a.mark[0]); return
    for x in P.queue(a.due): print(f"  {x['id']}  {x['status']:8s} {x['at']}  {x['platform_name']:16s} {x['project']}  via {x['via']}")

def post_due(a):
    for r in _P().post_due(a.dry_run): print("  ", r)

def comments(a):
    sys.path.insert(0, os.path.join(LAB, "lab")); import comments as C
    groups, n = C.mine(a.file, a.top); print(f"{n} questions/requests found, {len(groups)} topics:")
    for g in groups: print(f"  ×{len(g['members'])}  ♥{sum(m['likes'] for m in g['members'])}  {g['members'][0]['core']}")
    if groups:
        p, k = C.to_ideas(groups, a.niche); print(f"\n{k} ideas («رد على تعليق») added to {p} — they show on the panel board")

def _hooks_from_md(d):
    p = os.path.join(d, "hooks.md"); hs = {}
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            m = re.match(r"\s*[-*]?\s*\**([ABC])\**\s*[:：.)-]\s*(.+)", line)
            if m and m.group(1) not in hs: hs[m.group(1)] = m.group(2).strip().strip("«»\"")
    return [hs[k] for k in "ABC" if k in hs]

def hooks_ab(a):
    d, m = _proj(a.name)
    if m["style"] in ("3d", *PIXEL, "ai"): sys.exit("hook tests run on the smooth styles; for ai change the first shot's caption in timeline.json and render 3 copies")
    ep = os.path.join(d, "episode.py"); src = open(ep, encoding="utf-8").read()
    if "HOOKS =" not in src:
        hs = _hooks_from_md(d)
        if len(hs) < 2: sys.exit("write hooks A/B/C in hooks.md (lines 'A: …') or add HOOKS = [...] to episode.py")
        src = src.replace('if __name__ == "__main__":', f"HOOKS = {json.dumps(hs, ensure_ascii=False)}   # hook A/B test variants (first caption)\n\nif __name__ == \"__main__\":")
        open(ep, "w", encoding="utf-8").write(src)
    n = 3 if src.count("HOOKS =") else 3
    for i in range(n):
        try: sh([sys.executable, "episode.py", "--hook", str(i), "--dur", str(a.secs), "--out", "out/hooks"], cwd=d)
        except subprocess.CalledProcessError: break
    json.dump({"secs": a.secs, "variants": sorted(glob.glob(os.path.join(d, "out", "hooks", "*_hook?.mp4"))), "winner": None}, open(os.path.join(d, "hooks_test.json"), "w"), indent=1)
    print("\npost the variants as separate shorts (or test with friends), then: python3 lab.py hooks-win", a.name, "A|B|C")

def hooks_win(a):
    d, m = _proj(a.name); m["hook_winner"] = a.letter.upper(); json.dump(m, open(os.path.join(d, "project.json"), "w"), indent=1)
    ins = os.path.join(os.getcwd(), "insights.json"); rows = json.load(open(ins, encoding="utf-8")) if os.path.exists(ins) else []
    rows.append({"title": a.name, "platform": "hook-test", "style": m.get("style"), "hook": f"winner {a.letter.upper()}", "note": a.note or "", "views": a.views or ""})
    json.dump(rows, open(ins, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"winner {a.letter.upper()} saved — `lab.py render {a.name}` now renders with it; the hook lab reads insights.json")

def radar(a):
    sys.path.insert(0, os.path.join(LAB, "lab")); import ideas as I
    keys = a.niches.split(",") if a.niches else [os.path.splitext(os.path.basename(p))[0] for p in sorted(glob.glob(os.path.join(os.getcwd(), "ideas", "*.json"))) if not p.endswith("comments.json")]
    if not keys: sys.exit("no niches yet: run lab.py ideas \"<niche>\" first, or pass --niches islamic-history,human-body")
    for k in keys:
        niche, pick = I.radar(k, a.n, a.date)
        print(f"\n{niche}:"); [print(f"  {c['id']}  [{c['style']:11s}] {c['title']}\n               هوك: {c['hook_line']}") for c in pick]
    print("\nnext: trend pass on these (agents/01_trend_scout.md) — they are on the board with status 'idea'")

def voice_prep(a):
    sys.path.insert(0, os.path.join(LAB, "lab")); import voice as V
    d, m = _proj(a.name); lines = V.prep(d, a.dialect)
    print(f"{len(lines)} lines -> {d}/voice_script.txt, voice_ssml.txt, voice_brief.md ({V.DIALECTS[a.dialect]['name']})")
    for l in lines[:4]: print("  ", l)

def voice_sync(a):
    sys.path.insert(0, os.path.join(LAB, "lab")); import voice as V
    d, m = _proj(a.name); r = V.sync(d, os.path.abspath(a.audio))
    print(f"voice {r['duration']} s -> captions_voice.json (render picks it up and mixes the voice with ducking)")
    for c in r["captions"]: print(f"  {c[0]:6.2f}–{c[1]:6.2f}  {c[2]}")

def client(a):
    sys.path.insert(0, os.path.join(LAB, "lab")); import service as SV
    if a.action == "new":
        d = SV.new(a.name, a.niche or a.name, a.videos, a.platforms, a.price_per_video, a.currency, [t for t in (a.topics or "").split(",") if t.strip()])
        print(f"client ready: {d}\n  onboarding.md (send to the client) · proposal.md (packages 12/16/20) · brand.json\nnext: python3 lab.py client plan {a.name}")
    elif a.action == "plan":
        md, picks = SV.plan(a.name, a.month, a.create); print(f"{len(picks)} videos planned -> {md}/plan.md + approvals.md" + (" (projects created)" if a.create else ""))
        for p_ in picks[:6]: print(f"  {p_['code']}  {p_['date']}  [{p_['style']:11s}] {p_['title']}")
    elif a.action == "report": print("report ->", SV.report(a.name, a.month))
    else:
        for c in SV.listing(): print(f"  {c['name']:20s} {c['niche']:22s} {c['videos']}/month  {c['status']}  months: {len(c.get('months', []))}")

def sounds(a): subprocess.run([sys.executable, os.path.join(ENG, "3d", "reel.py"), "sounds"] + ([a.query] if a.query else []))
def insights(_):
    p = os.path.join(os.getcwd(), "insights.json")
    if os.path.exists(p):
        rows = json.load(open(p, encoding="utf-8")); print(f"{len(rows)} published videos logged (panel → التحليلات):")
        for r in rows: print("  ", " | ".join(str(r.get(k, "")) for k in ("title", "platform", "style", "hook", "views", "completion", "likes", "shares", "note")))
    print(open(os.path.join(LAB, "lab", "insights.md"), encoding="utf-8").read())

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd")
    sp.add_parser("doctor"); sp.add_parser("styles"); sp.add_parser("insights")
    p = sp.add_parser("new"); p.add_argument("name"); p.add_argument("--style", required=True, choices=list(STYLES))
    p = sp.add_parser("stills"); p.add_argument("name"); p.add_argument("times")
    p = sp.add_parser("render"); p.add_argument("name"); p.add_argument("--silent", action="store_true")
    p = sp.add_parser("variants"); p.add_argument("video"); p.add_argument("--formats", default="1x1,16x9")
    p = sp.add_parser("cut"); p.add_argument("video"); p.add_argument("--start", type=float, default=0); p.add_argument("--end", type=float, default=15); p.add_argument("--out")
    p = sp.add_parser("cover"); p.add_argument("video"); p.add_argument("--t", type=float, default=2.5); p.add_argument("--out")
    p = sp.add_parser("package"); p.add_argument("name"); p.add_argument("--t", type=float, default=2.5)
    p = sp.add_parser("sounds"); p.add_argument("query", nargs="?")
    p = sp.add_parser("ai-prompts"); p.add_argument("name")
    p = sp.add_parser("best-times"); p.add_argument("--platform")
    p = sp.add_parser("publish"); p.add_argument("name"); p.add_argument("--platforms", default="tiktok,reels,shorts"); p.add_argument("--at", default="auto"); p.add_argument("--via", default="manual", choices=["manual", "connector", "api"])
    p = sp.add_parser("queue"); p.add_argument("--due", action="store_true"); p.add_argument("--mark", nargs=2, metavar=("ID", "STATUS")); p.add_argument("--url")
    p = sp.add_parser("post-due"); p.add_argument("--dry-run", action="store_true")
    p = sp.add_parser("comments"); p.add_argument("file"); p.add_argument("--niche"); p.add_argument("--top", type=int, default=10)
    p = sp.add_parser("hooks-ab"); p.add_argument("name"); p.add_argument("--secs", type=float, default=4.0)
    p = sp.add_parser("hooks-win"); p.add_argument("name"); p.add_argument("letter"); p.add_argument("--views"); p.add_argument("--note")
    p = sp.add_parser("radar"); p.add_argument("--niches"); p.add_argument("--n", type=int, default=5); p.add_argument("--date")
    p = sp.add_parser("voice-prep"); p.add_argument("name"); p.add_argument("--dialect", default="levantine", choices=["levantine", "gulf", "egyptian", "msa", "maghrebi"])
    p = sp.add_parser("voice-sync"); p.add_argument("name"); p.add_argument("audio")
    p = sp.add_parser("client"); p.add_argument("action", choices=["new", "plan", "report", "list"]); p.add_argument("name", nargs="?")
    p.add_argument("--niche"); p.add_argument("--videos", type=int, default=12); p.add_argument("--platforms", default="tiktok,reels,shorts"); p.add_argument("--topics")
    p.add_argument("--price-per-video", type=float, default=0.0); p.add_argument("--currency", default=""); p.add_argument("--month"); p.add_argument("--create", action="store_true")
    p = sp.add_parser("pack"); p.add_argument("action", choices=["list", "use", "make", "check"]); p.add_argument("pack", nargs="?"); p.add_argument("n", nargs="?", type=int); p.add_argument("--name"); p.add_argument("--set", nargs="*", default=[]); p.add_argument("--start")
    p = sp.add_parser("fill"); p.add_argument("name"); p.add_argument("set", nargs="+")
    p = sp.add_parser("ad"); p.add_argument("name"); p.add_argument("--set", nargs="+", default=[]); p.add_argument("--render", action="store_true")
    p = sp.add_parser("edit"); p.add_argument("name"); p.add_argument("file", nargs="?"); p.add_argument("--colors"); p.add_argument("--title", default=""); p.add_argument("--text"); p.add_argument("--gap", type=float, default=0.35); p.add_argument("--model", default="small"); p.add_argument("--lang", default="ar"); p.add_argument("--screen", choices=("laptop", "monitor", "off"), default=""); p.add_argument("--crop", default="", help="w:h:x:y of the clean part of the picture"); p.add_argument("--cutout", action="store_true", help="remove the background behind the speaker"); p.add_argument("--look", default="", help="classic or one of the 16 looks; all = a picture that compares them")
    p = sp.add_parser("make"); p.add_argument("name"); p.add_argument("--idea"); p.add_argument("--style", choices=[k for k in STYLES if k != "edit"]); p.add_argument("--goal", choices=["views", "sales", "community", "search"]); p.add_argument("--script")
    p = sp.add_parser("check"); p.add_argument("name")
    p = sp.add_parser("like"); p.add_argument("name"); p.add_argument("file", nargs="?"); p.add_argument("--compare")
    p = sp.add_parser("from-link"); p.add_argument("url"); p.add_argument("--name")
    p = sp.add_parser("page"); p.add_argument("action", choices=["add", "key", "remove", "import", "sync", "report", "due", "list"]); p.add_argument("args", nargs="*"); p.add_argument("--every", type=int, default=7); p.add_argument("--followers", type=int, default=0)
    p = sp.add_parser("proof"); p.add_argument("action", choices=["plan", "report"]); p.add_argument("--days", type=int, default=30); p.add_argument("--start")
    p = sp.add_parser("panel"); p.add_argument("--port", type=int, default=8765); p.add_argument("--no-open", action="store_true"); p.add_argument("--export")
    p = sp.add_parser("brand"); p.add_argument("--set", nargs="*")
    p = sp.add_parser("ideas"); p.add_argument("niche"); p.add_argument("--topics"); p.add_argument("--n", type=int, default=30); p.add_argument("--show", type=int, default=12); p.add_argument("--start")
    a = ap.parse_args()
    if not a.cmd: ap.print_help(); sys.exit(0)
    globals()[a.cmd.replace("-", "_")](a)
