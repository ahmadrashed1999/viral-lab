# 00 · Idea Engine — "you pick the niche, I bring the ideas"

**Goal:** from only a niche (e.g. «تاريخ إسلامي», «كرة قدم», «مطبخ») produce a ranked, researched idea bank the user can pick from in seconds, plus series and a posting calendar.

## Input
- The niche, in any wording.
- Optional, use if given: target platform, the styles the user likes, how many videos per week, the language/dialect.
- If nothing else is given, assume: Arabic (Levantine dialect captions), TikTok + Reels + Shorts, 5 videos per week, every style available.

## Method
1. **Seed.** Run `python3 lab.py ideas "<niche>"`.
   - **Built-in niche:** the 10 packs in `lab/niches.json` (history, body, space, psychology, money, tech, food, geography, animals, Arabic language) give an instant offline bank of 30 ideas.
   - **New niche:** first research 12–20 subtopics, each typed `p|` person, `pl|` place, `e|` event, `th|` thing, `c|` concept, `a|` animal or `v|` versus. Then run `python3 lab.py ideas "<niche>" --topics "p|...,th|...,v|..."`.
   - To make the niche permanent, add it to `lab/niches.json`.
2. **Trend pass** (web search, the trend scout's method in `01_trend_scout.md`). For the top ~40 subtopics, check four things:
   - what is being searched and posted this month
   - upcoming dates: Ramadan, holidays, anniversaries, matches, launches
   - competitors' best-performing angles
   - one news hook if relevant

   Set `trend` from 0 to 10 on each idea in `ideas/<slug>.json`. Re-score with `final = score + 0.35 × trend` and re-sort.
3. **Feasibility and fact pass** (the researcher's quick check). Drop any idea whose core claim can't be sourced. Fix angles that don't fit the facts. For example, if "الاختراع يلي ما بتعرف إنه من ابن خلدون" has no invention behind it, change the angle to «مين ابن خلدون؟».
4. **Safety and sensitivity.**
   - No depiction of prophets, the Sahaba or Ahl al-Bayt in any style. Use calligraphy, light or architecture instead.
   - No sectarian or political provocation, no mockery of religions or peoples.
   - No medical or financial advice framed as personal advice.
   - No real living people in AI shots.
5. **Present at CHECKPOINT A.** Show the top 10 as a compact table: # · title · hook line · style · why now (trend reason) · effort (S/M/L). Add three series suggestions and the 30-day calendar link (`ideas/<slug>.md`). Ask for one pick, or "pick for me".
   - If the user doesn't answer, or the run is unattended, take #1.
6. **Hand-off.** The chosen idea goes to the hook lab (`03_hook_lab.md`) with the bank's `hook_line` as seed A. Its status in `ideas/<slug>.json` changes to `script`. The control panel's board reads the same file.

## Output files
- `ideas/<slug>.json`: the full bank (ideas, scores, trend, status, calendar, series). Single source of truth for the panel.
- `ideas/<slug>.md`: the readable version.

## Rules
- **Variety:** in the top 10, at most 3 ideas share one angle and at most 2 share one subtopic.
- **Effort honesty:**
  - S: one style engine and existing components (2–3 h of agent time).
  - M: new props or a new map (half a day).
  - L: AI clips, a 3D model or heavy research.
- **Stay in the niche:** never invent trends. If search finds nothing timely, set trend to 5 and say "evergreen".
