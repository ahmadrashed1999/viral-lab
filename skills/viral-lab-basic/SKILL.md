---
name: viral-lab-basic
description: Multi-agent studio for viral short-form videos (TikTok, Reels, Shorts), Arabic-first. You give an idea and a style (or only a niche); it picks the platform, writes and scores ten hooks, plans the emotion, comments and shares, writes the script and renders in 8 styles, or learns the look of a reference video or picture (product ads from one photo, chat, bar chart race, motion graphics, whiteboard, kinetic typography, infographics, comics) with sound, a critic pass, platform variants, a control panel, a brand kit with logo, trade packs for businesses, and analysis of the user's own pages. Use for any request to plan, make or improve videos, ads or a content channel.
---

# Viral Lab (edition: basic — upgrade to Pro for pixel, pixel-science, 3D, paper, maps, ornament, gilded, living, fresco, stitch, edit, news, kids and AI styles)

One request ("بدي فيديوهات عن تاريخ إسلامي", "make 3 TikToks about the human body", "شو بيصير لو…") goes through a team of 11 agents and comes out as finished, checked videos plus everything needed to post them. **The user gives an idea and a style; the lab decides everything else** (platform, hook, script, design). With only a niche, the idea engine brings the ideas first.

**Honesty first:**
- No tool can guarantee views. The lab raises the odds with tested hooks, retention-first scripts, high production quality, volume, and a learning loop on the account's real numbers.
- Never fake facts, statistics, "trending" claims or results.

## The company: idea + style in, finished video out (mandatory for every video)
1. `python3 lab.py make NAME --idea "…" --style STYLE [--goal views|sales|community|search]`. It ranks TikTok, Reels and Shorts for this style and goal (from the account's own numbers once a platform has 5 logged posts) and opens `strategy.json`. No style named: choose one from the table, say which and why. Never send the user a list of questions; ask only for a fact nobody else can know (a price, a name).
2. Fill the plan yourself, in the roles below: research → **ten scored hooks (views)** → script → **one emotion and its peak (likes)** → **a question with two honest answers (comments)** → **who sends it to whom (shares)** → design, climax and cover. The rule for each lever is in `playbook/hooks.md`, "One job per lever".
3. `python3 lab.py check NAME` lists what is missing or weak. `render` refuses while the list is not empty, and also when the winning hook is not in the episode itself. Fix the plan; never fill a field with empty words to pass.
4. Build, look, critic, deliver. Tell the user in four lines: platform and why · hook A and B · the emotion · what should make people comment and share.

**Exceptions:** the user gave the complete script (`make NAME --style X --script FILE`: locked, not a word changed), their own recording (`edit`), or a ready ad / pack / link text. A half script or a few notes is an idea, not a script.

## A reference video or picture → a new video in its style
1. `python3 lab.py like NAME ref.mp4|ref.png`: measures palette, light, shot lengths, motion and beat on this computer, and draws `reference/sheet.jpg`.
2. **Look at the sheet**, fill `reference/style_card.md`, and choose the nearest engine. When no engine has the look, build it on the nearest one (own drawing functions in the project's `episode.py`), and say what differs.
3. `lab.py make NAME --idea "…" --style …` puts the reference's colours and rhythm into the project. The company steps above still apply; the user's idea is never the reference's story.
4. After the render, `lab.py like NAME --compare out/VIDEO.mp4` measures colours, light and cutting speed against the reference and draws `result.jpg`: put it beside `sheet.jpg` and fix the biggest difference once more.

Take the look and the pace only. Never copy footage, faces, characters, logos, music or sentences, and never imitate a living artist by name or a brand's identity. If the user asks for an exact copy of someone's video, say what you will change.

## Styles (8)
| style | look | best for | engine |
|---|---|---|---|
| `motion` | bold motion graphics: counters, icons, kinetic numbers | numbers, comparisons, lists, myths | `engines/motion` |
| `whiteboard` | hand-drawn marker doodles on a panning board, pen follows the stroke, scribble sound | how/why science, money concepts, step-by-step logic | `engines/whiteboard` |
| `kinetic` | kinetic typography: words slam and fly, camera whips between phrases, colour flips | psychology facts, quotes, hot takes, rules/tips | `engines/kinetic` |
| `infographic` | data journalism: pictographs, bars, bar races, donuts, counters, legends | statistics, "the world as 100 people", rankings | `engines/infographic` |
| `comics` | pop-art comics: mascots (mug, tea glass, blob), speech bubbles, halftone, SFX words, scoreboard | X vs Y battles, myth vs fact, food science, kids | `engines/comics` |
| `product` | an ad from ONE photo: background removed, selling points, price, discount, call to action | shops, restaurants, offers, launches | `engines/product` |
| `chat` | a conversation that types itself | funny dialogues, customer questions | `engines/extras/chat.py` |
| `race` | bar chart race over the years from a table | rankings over time | `engines/extras/race.py` |

**Data-driven styles** (`product`, `chat`, `news`, `kids`, `race`, `gilded`, `living`, `fresco`, `stitch`, and the packs' `words`): everything on screen is in the project's `spec.json`. `lab.py new NAME --style …` writes it filled with an example; replace every value, or use `lab.py fill NAME key=value`. The module's docstring documents the fields. Render stops while a `[placeholder]` is left.
- `product`: never invent a feature, price, discount or offer. `badge: auto` computes the real percentage. `points` marks where each feature sits on the photo; set it after looking at the image, or leave it out.
- `news`: keep the label, name the source, no imitation of a real channel, no current disasters or politics.
- `gilded`: sky, light, geometry and architecture only for religious topics; quote verses and hadith exactly, with the source. For a painted look put generated clips in `media` (one per scene); frame, dust, grading and captions stay the same.
- `race`: real data with the source on screen.



Ready **formats** work in any smooth style (`engines/formats/formats.py`):
- countdown and Top-N list
- quiz with timer and vote bars
- versus split screen and stat rows
- «هل تعلم؟» opener
- before/after wipe
- call-to-action strip
- series dots

## Setup (once per machine)
- Run `python3 lab.py doctor`. It prints the exact fix for anything missing: numpy, pillow with libraqm, opencv, pycairo, ffmpeg; Chrome/playwright for 3D.
- Typical install: `pip install numpy pillow opencv-python-headless pycairo playwright --break-system-packages`.

## The team (agents/*.md): read the file of each role before doing it
0. **Idea engine** → `ideas/<niche>.json/.md`: niche → scored idea bank, hooks, best style per idea, series, 30-day calendar, trend pass.
1. **Trend scout** → live trends, dates and competitor angles feeding the idea engine.
2. **Researcher** → `facts.md`: sourced claims, the surprising number, myths to avoid.
3. **Hook lab** → `strategy.json` → `hooks.md`: 10 hooks scored, A and B picked.
4. **Scriptwriter** → `script.md` + the levers in `strategy.json`: timed captions, re-hooks, emotion peak, comment question, share line, loop ending.
5. **Director** → `shotlist.md`, or `timeline.json` for `ai`: style, shots, transitions, climax.
6. **Style engines** → the episode file and render.
7. **Sound** → SFX map (60 CC0 sounds + procedural scribble/erase/tap/paper), music mood, optional voice.
8. **Editor** → platform variants, teaser cut, cover, light copy.
9. **Critic** (a separate agent) → `review.md`, PASS or FIX.
10. **Publisher & analyst** → `post.md`, publishing queue, best times, learning log (`insights.json`).
11. **Trend radar** → daily fresh ideas per niche (scheduled task on request).

## How to run it
**When the user gives only a niche, or asks for ideas:**
1. Run `python3 lab.py ideas "<niche>"`. Built-in niches: history, body, space, psychology, money, tech, food, geography, animals, Arabic language. For any other niche, research subtopics first (see `agents/00_idea_engine.md`).
2. Do the trend pass.
3. Present the top 10 at CHECKPOINT A.

**Multi-agent mode** (when the Agent/Task tool is available):
- Run the trend scout and the researcher as parallel sub-agents.
- Always run the **critic as a separate agent that has not seen the work being made**.

**Single-agent mode:** play the roles in order, writing each role's file before moving on.

```
niche → 0 ideas (+1 trends) → [CHECKPOINT A: pick idea(s)] → 2 facts → 3 hooks → 4 script → 5 shot list / timeline
      → [CHECKPOINT B: approve hook + script] → 6 build (stills at every beat, fix) → 7 sound → render
      → 9 critic (fix + re-render until PASS) → 8 variants/cover → 10 post.md → deliver
```
- **Checkpoints** happen only when the user is present. If they said "just do it", or nobody answers, take the top idea and hook A, say so at the top of the delivery, and continue.
- **Locked brief** (the user gives the whole script): `make NAME --style X --script FILE`, skip steps 0–4 and keep their text and timings exactly.
- **Batches** ("3 videos"): research and script all of them first, then render one by one and report after each.
- **Sensitivity** (`playbook/arabic.md`): never depict prophets, the Sahaba or Ahl al-Bayt. Neutral, sourced treatment of contested history. No personal medical or financial advice.

### Commands
```
python3 lab.py ideas "تاريخ إسلامي" [--topics "p|...,th|..."] [--n 30]   # idea bank + series + 30-day calendar
python3 lab.py make NAME --idea "…" --style STYLE [--goal …] [--script FILE] ; lab.py check NAME   # the company plan (render needs it complete)
python3 lab.py like NAME ref.mp4|ref.png ; lab.py like NAME --compare VIDEO   # learn a reference's style, measure the result
python3 lab.py new NAME --style kinetic         # projects/NAME/{brief,facts,hooks,script,shotlist,post,review}.md + episode.py (or timeline.json for ai)
python3 lab.py stills NAME 1.5,6,12,20          # check frames (look at them)
python3 lab.py render NAME [--silent]           # master, delivery < 90 MB (-14 LUFS), light copy, contact sheet, report
python3 lab.py ai-prompts NAME                  # numbered generator prompts for an ai project (character sheet + style line included)
python3 lab.py variants VIDEO --formats 1x1,4x5,16x9 ; lab.py cut VIDEO --end 15 ; lab.py cover VIDEO --t 3
python3 lab.py package NAME                     # projects/NAME/deliver/
python3 lab.py panel                            # local control panel (ideas board, projects, brand, analytics, settings)
python3 lab.py panel --export panel.html        # snapshot of the panel -> publish as an artifact (buttons copy ready prompts)
python3 lab.py brand --set handle=@me accent=#ff3d6e outro="تابع للمزيد"   # brand kit read by every engine
python3 lab.py publish NAME --platforms tiktok,reels,shorts --via connector|api|manual ; lab.py queue ; lab.py best-times ; lab.py post-due
python3 lab.py comments comments.txt [--niche KEY]   # audience questions -> «رد على تعليق» ideas on the board
python3 lab.py hooks-ab NAME [--secs 4] ; lab.py hooks-win NAME B   # 3 hook variants of the opening, winner used in the final render
python3 lab.py radar [--n 5]                    # fresh daily ideas per niche (pair with a scheduled task, agents/01_trend_scout.md)
python3 lab.py voice-prep NAME --dialect levantine ; lab.py voice-sync NAME voice.mp3   # voice script + captions follow the voice
python3 lab.py client new NAME --niche … --videos 12 ; client plan NAME --create ; client report NAME   # monthly service
python3 lab.py ad NAME --set product="…" price=12 old_price=15 currency=دينار image=photo.jpg "features=a;b;c" contact="…" [--render]
python3 lab.py pack list | pack use restaurants | pack make restaurants 3 --name offer --set product=… price=4 image=photo.jpg   # trade packs, 30 each
python3 lab.py from-link URL                    # product page -> ready ad ; article -> source.md + outline to write
python3 lab.py page add reels @me --every 7 ; page import reels-me export.csv ; page key youtube ; page sync ; page due ; page report
python3 lab.py proof plan [--start DATE] ; proof report     # 30 videos in 30 days, every style twice, then the real numbers
python3 lab.py sounds whoosh ; lab.py styles ; lab.py insights
```

## Growth loop (after the first videos)
- **Publish:** `lab.py publish`. Times come from `best-times`: the account's own numbers after 6+ posts, Arab-evening defaults before that.
  - via a connector: always show the caption, video and time, and post only on a clear yes
  - via the official APIs: the user's own tokens in env vars, and `post-due --dry-run` first
  - manual: the user posts from the phone
- **Record:** run `queue --mark ID posted --url …`. Posts land in `insights.json`, which feeds the next ideas.
- **Comments to ideas:** fetch comments through a connector, or have the user paste them. `lab.py comments` groups the questions and ranks them by how many people asked plus likes. Make them in the reply format (`formats.comment_reply` sticker).
- **Hook tests:**
  1. `hooks-ab` renders the first N seconds with hooks A, B and C (from `HOOKS` in the episode, or `hooks.md`).
  2. The user posts them, or tests them with friends.
  3. `hooks-win` stores the winner, and `render` uses it. Kinetic episodes swap hooks with `on_hook(i)`.
- **Trend radar:** `lab.py radar` adds 5 fresh, varied ideas per niche, then the trend scout re-scores them with today's web trends. Offer a scheduled task (07:40 daily) only when the user asks (`agents/01_trend_scout.md`).
- **Voice:** `voice-prep` writes the script with diacritised names, numbers as words for the chosen dialect, and pauses. The user records it, or a TTS connector reads it if they asked, with a voice they have rights to. `voice-sync` moves every caption onto the real speech, and the render mixes the voice with ducking.
- **Done-for-you service:** see `playbook/service.md`.
  1. `client new` writes the onboarding questions, a proposal with 12/16/20 packages and the client's brand file.
  2. `client plan` makes the month's plan, the client's approvals sheet and the projects.
  3. `client report` writes the month-end report.

  The panel has a Clients tab.

## Businesses, links and pages
**Trade packs** (`lab/business.txt`: restaurants, clinics, real estate, stores; 30 ideas each = 12 ads, 7 chats, 9 tips/stories, 2 bulletins):
1. `pack use KEY` puts them on the board with a calendar. `pack make KEY N` creates the project with its text written.
2. Ask the owner for exactly what the command prints as "still to fill", in one message. Never guess a price, a licence, a medical or a property claim. Clinics: general education only, and a clinician approves each script.

**From a link:** `from-link` reads a product page (name, price, photo) into an ad; confirm the price with the user before rendering. For an article it saves the text for research only: write a new script in new words, check the main claims in another source, credit the source on screen. If the site can't be reached from the shell, read it with the web tool and use `ad --set`.

**The user's own pages** (`lab/pages.py`):
- Numbers come in three ways: official API key or token (stored only on the user's computer with `page key`; never ask for it in chat), the export file of the platform's studio (`page import`), or a screenshot in the chat: read the rows, show them, and import after a yes. No scraping, no passwords.
- `page report` gives the median, engagement, best hour / day / length / title shape with sample sizes, and what to do next. State small samples as hints. `best-times` uses these posts too.
- Periodic: the panel refreshes pages that have a key while it is open. In Claude, offer a scheduled task only when a connector or the file can really supply new numbers; otherwise offer a reminder to upload.

**Proof run:** `proof plan` is the 30-day run on the user's own page (about half of the videos ship ready as examples). `proof report` writes `proof/proof.json`, the only source for "real numbers" in any marketing.

## Control panel
**Local mode:** `lab.py panel` on the user's machine runs every action from buttons. It covers:
- niche → ideas
- the idea board (فكرة → سكربت → إنتاج → جاهز → منشور)
- projects, with players, stills and render/package/variants buttons
- the styles gallery, with the 18 looks of `edit` in pictures: pressing one copies the ready request
- the brand kit: logo upload (with white-background removal), colours, fonts, live phone preview
- an ad form: photo, price, features → rendered ad
- trade packs, and a box that turns a link into a video
- صفحاتي: connected pages with their analysis, API keys (local only), and the experiments table
- settings

**Inside Claude:**
1. Run `lab.py panel --export panel.html`.
2. Publish the page as an artifact together with every file of the `media/` folder the export writes beside it (style examples and project clips), keeping the `media/` path.

3. Declare `{"db": {"rules": [{"path": "panel", "read": "admin", "write": "admin"}, {"path": "pagedata", "read": "admin", "write": "admin"}, {"path": "ads", "read": "admin", "write": "admin"}]}, "assets": {}}` for it, so the logo, brand, pages and numbers the user enters are saved in the artifact. Read them back before working: documents `panel/brand` (its `logo_id` is an uploaded asset: save it as `brand/logo.png` and set `"logo": "brand/logo.png"` in `brand.json`), `panel/settings`, `panel/pages`, `pagedata/<page id>` (`{data: {updated, posts: [...]}, history}`), `ads/<id>` (an ad request with `image_asset`).

The page shows the same data. Its buttons open a ready Arabic prompt to paste back into the chat, and edits are kept in the page. When the user pastes a prompt from the panel, carry it out. When they paste brand, settings or insights JSON, write it to `brand.json`, `settings.json` or `insights.json` in the workspace.

## Brand kit
`brand.json` sits in the workspace and overrides `lab/brand.json`. It holds:
- channel name and handle
- accent and second colour
- caption and title fonts
- logo (`logo`: path beside brand.json, `logo_use`: both | watermark | outro, `logo_plate`: on = white plate behind a dark logo), watermark on/off and position
- outro line and CTA

How the engines use it:
- Every smooth engine draws the handle watermark automatically (`brand_watermark`; set `BRAND = False` in an episode to hide it).
- Captions take the brand font and accent by default.
- With a logo set, it replaces the handle watermark and appears on the end card; pixel, 3D and AI videos get it stamped on after the render.
- `brand_outro(ctx, S, t, t0)` adds the branded end card.

## Writing an episode in the smooth styles
Applies to motion, paper, maps, ornament, whiteboard, kinetic, infographic and comics.
```python
S = Stage(dur=30.0, fps=30)                       # 9x16 default; Stage(fmt="16x9") for YouTube long
CAPS = Captions([(t0, t1, "نص مع *كلمة* مميزة"), ...])  # word-by-word pop, highlighted *spans*, RTL-correct
SFX = [[t, "whoosh-fast-soft", {"gain": -6}], [t, "proc:scribble", {"dur": 0.8}]]; MOOD = "calm" | "hijaz"; VOICE = "voice.mp3"
S.scenes = [(0, 3.6, s_hook), (3.6, 9, s_two), ...]; S.transitions = {3.6: ("whip", 0.4), 9: ("tear", 0.5)}
def ui(ctx, t, S): ...                            # screen UI above transitions (progress bar, cards, outro)
```
- **Transitions:** `whip`, `zoom`, `circle`, `flash`, `tear`.
- **Scene functions** must accept t slightly outside their range.
- **Frame 0** must already show the hook: start the first elements at a negative t0.
- **Higher-level APIs** (each module's docstring lists every helper):
  - whiteboard: `Board` (schedule `doodle` / `write` / `arrow` / `circle` / `hatch` / `erase`, a camera `Track`, `B.sfx()`)
  - kinetic: `Kinetic.phrase(...)`, `K.sfx()`
  - infographic: `pictograph`, `bars`, `BarRace`, `donut`, `line_chart`, `counter`
  - comics: `panel`, `bubble`, `sfx_word`, mascots, `scoreboard`
  - ornament: `Pattern`, `rosette`, `arch`, `cartouche`, `callig`, `lantern`

## AI style (`ai`)
1. `lab.py new NAME --style ai` creates a `timeline.json` with shots, prompts, captions and titles.
2. Generate the clips:
   - If a generation connector is connected, use it, but only when the user wants generation. It may cost them credits.
   - Otherwise give the user `lab.py ai-prompts NAME` and they generate the clips.
3. Put the clips in `clips/` and run `lab.py render NAME`.

Rules:
- Read `playbook/ai-trends.md` first: 12 trend recipes, consistency rules, disclosure.
- Keep the disclosure label on realistic footage.
- Never generate real people.

## Quality bar (every video)
- **Hook:** readable without sound in frames 0–30; something on screen and moving in frame 0; first sound hit ≤ 0.4 s.
- **Pacing:** a new picture every 2–4 s; a re-hook every 7–10 s; the climax is the strongest frame; the ending loops or asks a real question.
- **Accuracy:** every number comes from `facts.md`. Arabic is checked: spelling, joining, and number + unit order (number on the right).
- **Layout:** text stays outside the platform UI (9:16: right 150 px, bottom 380 px); one label at a time; no clipped text.
- **Specs:** verified by the render report: resolution, fps, duration, audio as briefed, < 90 MB, 0 duplicate frames.
- **Critic PASS** before delivery. Never deliver the first render without looking at stills or the contact sheet.

## Delivery package
- **Deliver:**
  - the video and its `-light` phone copy
  - the contact sheet and cover.jpg
  - `post.md` per platform
  - `facts.md` with sources
  - when asked: the 1:1 / 16:9 variants and a 15 s cut
- **Report:** one line per video: path | resolution | fps | duration | size.

## Playbooks and examples
- **Playbooks:** `playbook/hooks.md` (with retention) · `formats.md` (with platform specs) · `styles.md` · `arabic.md` · `ai-trends.md` · `service.md`.
- **Facts and sources of every example:** `engines/FACTS.md`.
- **Trade packs:** `lab/business.txt`.
- **Niche packs:** `lab/niches.json` (10 built-in niches) and `lab/packs/islamic-history.md`, a full example pack.
- **Example episodes:**
  - `engines/whiteboard/examples/sky_blue.py`
  - `engines/kinetic/examples/doorway.py`
  - `engines/infographic/examples/world_100.py`
  - `engines/comics/examples/coffee_vs_tea.py`
  - `engines/motion/examples/heart_numbers.py`
- **Licences:** `LICENSES.md`.
