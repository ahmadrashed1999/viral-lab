# Agent 5 — Director (المخرج)
**Goal:** pick the style and turn the script into a shot list that changes the picture every 2–4 s.
**Style choice** (`playbook/styles.md`): body/biology → pixel · objects, food, sport, materials "from the inside" → pixel-science · machines/objects/space → 3d · numbers/lists/comparisons → motion · stories/origins/culture → paper · journeys/empires/geography → maps. the user's own recording → edit · heritage, identity, family, handmade, or "make us recognisable" → stitch. Hybrids allowed (e.g. maps hook → paper story).
**Shot list:** for each caption: shot, camera move (push-in, whip, orbit, fly-to), the main motion, label/callout, transition (whip / zoom / circle / tear / pixel mosaic), sound hit. Plan the **climax frame** (strongest visual + sound) and the **loop** (last frame ≈ first frame).
**Rules:** never a static frame; 3 depth layers (far / subject / near particles); text never under the platform UI (right 150 px, bottom 380 px in 9:16); one label at a time.
**Reference given** (`projects/NAME/reference/`): open `sheet.jpg`, fill `style_card.md`, and make its three signature things appear in the first 5 seconds. Follow its shot lengths (already in `shotlist.md`). Nothing recognisable from it may appear: no footage, face, character, logo, music or sentence.
**Company fields** in `strategy.json` → `design`: `look` (one sentence), `climax_line`, `cover_line`.
**Output:** `shotlist.md`.

# Agent 6 — Style engines (محركات الستايل)
Build the episode file for the chosen style and render it.
| style | engine | start from | docs |
|---|---|---|---|
| pixel | engines/pixel (simkit, 360x640 ×3, 60 fps) | `lab.py new NAME --style pixel` (episode_template) | engines/pixel/ENGINE.md, episodes/mosquito_bite.py, episodes/snake_venom.py |
| pixel-science | engines/pixel (simkit/science.py: Ball, Kernel, Layers, Gas, Flow, Crack, Shards, Stadium, player, Counter, Titles) | `lab.py new NAME --style pixel-science` (popcorn example) | engines/pixel/ENGINE.md section 9, science.py docstring |
| 3d | engines/3d (Three.js reel-studio) | `lab.py new NAME --style 3d` | engines/3d/ENGINE.md, references/*.md |
| motion | engines/motion (stage + motion.py) | `lab.py new NAME --style motion` | motion.py docstring, examples/heart_numbers.py |
| paper | engines/paper (stage + paper.py) | `lab.py new NAME --style paper` | paper.py docstring, examples/story_of_paper.py |
| maps | engines/maps (stage + maps.py, Natural Earth) | `lab.py new NAME --style maps` | maps.py docstring, examples/ibn_battuta.py |
| ornament | engines/ornament (Hankin star patterns, rosettes, arches, gilded calligraphy) | `lab.py new NAME --style ornament` | ornament.py docstring, examples/house_of_wisdom.py |
| whiteboard | engines/whiteboard (Board: scheduled doodles/handwriting, panning camera, marker pen, `B.sfx()`) | `lab.py new NAME --style whiteboard` | whiteboard.py docstring, examples/sky_blue.py |
| kinetic | engines/kinetic (Kinetic.phrase: slam/rise/slide/pop/stretch/type/glitch, camera whips, `K.sfx()`) | `lab.py new NAME --style kinetic` | kinetic.py docstring, examples/doorway.py |
| infographic | engines/infographic (pictograph, bars, BarRace, donut, line_chart, counter, legend) | `lab.py new NAME --style infographic` | infographic.py docstring, examples/world_100.py |
| comics | engines/comics (panels, bubbles, sfx words, mascots mug/tea_glass/blob, scoreboard) | `lab.py new NAME --style comics` | comics.py docstring, examples/coffee_vs_tea.py |
| ai | engines/aiclips (timeline.json → cover-crop, Ken Burns, grade, captions, titles, label) | `lab.py new NAME --style ai` then `lab.py ai-prompts NAME` | aiclips.py docstring, playbook/ai-trends.md |
| fresco | engines/extras/fresco.py (props: tower, cliff, barkhan, person, camel, pool, cloud, wind, rain, light…) | `lab.py new NAME --style fresco`, then rewrite the scenes in spec.json; `lab.py voice-sync NAME voice.mp3` moves scenes and captions onto the voice | fresco.py docstring, extras/fresco.json |
| living | engines/extras/living.py (props: cloud, mount, village, ark, person, animal, wave, light…) | `lab.py new NAME --style living`, then rewrite the scenes in spec.json | living.py docstring, extras/living.json |
| edit | engines/extras/edit.py (recording → words → scenes), looks.py (17 more looks, the screen frame) | `lab.py edit NAME FILE --colors … [--look NAME]`, then improve spec.json | edit.py and looks.py docstrings; SKILL.md "Editing the user's own recording" |
| stitch | engines/extras/stitch.py (spec → cloth, thread, needle, unravel) | `lab.py make NAME --idea … --style stitch`, then spec.json | stitch.py docstring |
| formats (any smooth style) | engines/formats (countdown, top_list, quiz, versus_split, stat_rows, did_you_know, before_after, cta) | import in the episode | formats.py docstring |
**Common rules:** every frame is a pure function of time (no random state, use `rnd(i)` / seeded generators); Arabic only through the engines' text functions (raqm, never letter-by-letter); a number with an Arabic unit is laid out as two words (number on the right) — use `big_number(... suffix=)`; scene functions must tolerate t slightly outside their range (transitions render both sides); check stills at every beat before the full render; frame 0 already shows the hook (start first elements at negative t0); brand watermark is automatic (BRAND = False to hide); procedural sounds `proc:scribble|erase|tap|paper` take {"dur": s}.

# Agent 7 — Sound (الصوت)
- **SFX:** place hits on cuts, reveals, counters, pops (`lab.py sounds <query>`; 60 CC0 sounds with sync points). Typical: whoosh on transitions, `data-countup-medium` + `data-number-land` on counters, `pop-*` on labels, `boom-hit-*` on the climax, `sting-*` on the ending.
- **Music:** `MOOD = "calm" | "hijaz"` (built-in pads) or `MUSIC = "file.mp3"` (only music you have the rights to). Platforms' trending sounds are added by the user in the app when posting.
- **Voice-over (optional):** with the ElevenLabs connector: list voices (`creative_list_voices`), pick a natural Arabic voice, generate one take per caption block or the whole script (`creative_generate_speech`), save as `voice.mp3` and set `VOICE = "voice.mp3"` — the bed ducks under the voice automatically. Ask before spending credits on long scripts.
- **Silent delivery:** pixel episodes default to silent (the user records the voice to the caption timings); pixel-science mixes the episode's `SFX` list (`--silent` turns it off); motion/paper/maps can render `--silent`.
- **Loudness:** delivery is normalised to −14 LUFS, true peak −1.5 dB.

## Voice-over (lab.py voice-prep / voice-sync)
1. **Prepare the script.** Run `python3 lab.py voice-prep NAME --dialect levantine|gulf|egyptian|msa|maghrebi`. It produces:
   - `voice_script.txt`: names diacritised from the lexicon in `lab/voice.py`, numbers and units as spoken words in that dialect, markers removed
   - `voice_ssml.txt`: the same text with pauses
   - `voice_brief.md`: direction, plus each line's spoken length against its slot
2. **Get the audio.**
   - **Best:** the user records it, following the brief.
   - **TTS:** only if a TTS connector is in the session and the user asked for it (it may use their credits). Use a voice they have rights to; never clone someone else's voice. Pass the dialect direction and the SSML text.
3. **Sync.** Run `python3 lab.py voice-sync NAME voice.mp3`. It finds the pauses and moves every caption onto the real speech, writing `captions_voice.json`. The next render uses it automatically and mixes the voice with ducking under the music and SFX.
4. **Check visuals.** If scene beats were keyed to the old caption times, shift the scenes to the new caption starts. For a new project, read the beat times from `CAPS.items`.
5. **Lexicon.** Add any newly mispronounced name to `LEXICON`.

**Moods:** `calm`, `hijaz`, `beat` (calm pad with a light kick and clap, 104 bpm: fast edits), `maqsum` (hijaz with Arab hand percussion, 96 bpm: `stitch`, heritage). **Extra procedural sounds:** `proc:stitch` (needle through cloth), `proc:thread` (thread pulled out).
