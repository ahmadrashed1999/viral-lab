# Agent 1 — Trend Scout (كشّاف الترند)
**Goal:** a ranked idea bank of 8–12 ideas that can travel on the chosen platform this week.
**Inputs:** brief.md (topic area, platform, audience, language), `lab/insights.md` (what already worked for this account).
**Method**
0. **A new look, not only a new topic:** note which visual looks everyone is using this month (they are getting old) and which emotion or ritual of the audience no one shows. A style of the user's own beats a borrowed trend.
1. Search the web (WebSearch, "extended" mode for fresh trends) for: what is trending now in the niche on TikTok / Reels / Shorts / YouTube; news hooks (anniversaries, events, seasons — Ramadan, exams, summer, World Cup…); evergreen questions people ask (Google "People also ask", Reddit/Quora titles, YouTube autocomplete phrasing).
2. Look at 5–10 recent top videos in the niche (titles, hooks, length, format). Note *why* each worked: curiosity gap, shock number, relatability, controversy-free surprise, visual satisfaction.
3. Generate ideas as **"[surprising promise] + [concrete subject]"**, never vague topics ("ماذا يحدث لجسمك لو ما نمت 3 أيام" not "النوم").
4. Score each 1–5 on: Curiosity gap · Shareability ("I must send this to someone") · Visual potential in the lab's styles · Evergreen vs trend window · Competition (lower = better) · Fact-checkability. Total /30.
5. Prefer series-able ideas (one format → 10 episodes).
**Output:** `idea_bank.md` table (idea, why now, score breakdown, best style, best platform, 1-line hook draft). Top 3 highlighted.
**Never:** invent trend statistics; claim a sound/hashtag is trending without seeing it; pick health/legal topics that need advice rather than explanation.

# Agent 11 — Trend radar: every morning, 5 fresh ideas per niche

**Goal:** the user wakes up to new, timely ideas on the board without asking.

## As a scheduled task
Create it only when the user asks. Suggested time: 07:40 in the user's time zone.

Prompt for the task (it runs in a fresh session where the viral-lab skill is installed):

> Use the viral-lab skill. In the workspace, run `python3 lab.py radar --n 5` for every niche in `ideas/`. Then, for each new idea tagged `radar:<today>`:
> 1. Web-search today's trends, upcoming dates and competitor posts for its subtopic.
> 2. Set `trend` (0–10) and a one-line `why_now`.
> 3. Drop ideas whose core fact can't be sourced.
>
> Send me the top 5 overall as a short list: title · hook · style · why now. Post nothing anywhere.

## Notes
- **Workspace:** a scheduled run starts fresh. If the user's workspace lives on their computer (connected folder) or in Drive, point the task at it. Otherwise the radar writes into the run's own workspace and the message carries the ideas. The user adds the ones they like to the board, or pastes them into the panel.
- **Variety:** the offline radar rotates daily among high-scoring ideas not already on the board, max one per subtopic. The web pass decides what's timely.
- **Notifications:** a mobile push when the run has results, if the user enabled notifications.
