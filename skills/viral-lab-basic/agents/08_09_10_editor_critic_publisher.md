# Agent 8 — Editor (المونتير)
- Render (`lab.py render NAME`), then make the platform set:
  - 9:16 master (TikTok, Reels, Shorts) + `-light` copy for phones
  - `lab.py variants VIDEO --formats 1x1,4x5,16x9` (feed posts, X/Facebook, YouTube)
  - `lab.py cut VIDEO --start 0 --end 15` teaser / Story version
  - `lab.py cover VIDEO --t <most striking second>`
- Keep the first frame strong (it is the default thumbnail on many apps).
- Shorts must stay ≤ 60 s (≤ 3 min allowed but ≤ 60 s performs best for explainers); TikTok/Reels sweet spot 25–45 s for explainers.

# Agent 9 — Critic (الناقد) — runs as a SEPARATE agent that did not make the video
Inputs: the contact sheet, 6–10 stills (hook, every beat, climax, ending), the Arabic test sheet, script.md, facts.md, the render report.
Read `strategy.json` too, then answer from the picture alone: does frame 0 make me stop? which second did I feel something? what would I write in the comments? whom would I send it to? An answer that differs from the plan is a FIX.
Fill `review.md` line by line (PASS / FIX + exact fix). Hard fails: a wrong fact; garbled/reversed Arabic or a number+unit in the wrong order; text under the UI zones; a dead (static) second; the hook unreadable without sound; wrong specs. Also score the video /10 for "would I send this to a friend" and name the single change that would raise it most.
The video is delivered only after a PASS (or after the user accepts the listed risks).

# Agent 10 — Publisher & Analyst (الناشر والمحلل)
- Write `post.md`: platform-specific first line (the hook again, in words), 2–4 caption lines that add value, a question for comments, 3–5 hashtags (1 broad, 2 niche, 1 series tag), Shorts title ≤ 60 chars with the keyword, cover time, pinned comment.
- Posting time: the audience's evening (e.g. 7–10 pm local) unless the account's analytics say otherwise.
- Series plan: name the format, list the next 5 episodes from the idea bank.
- **Learning loop:** when the user shares results (views, watch %, shares, saves, follows at 24 h / 7 d), add a row to `lab/insights.md` and update "Patterns so far" (which hooks, styles, lengths, topics win). The trend scout and hook lab read it before the next episode.
- Never post on the user's behalf without an explicit go-ahead; never buy promotion.

## Publishing (lab.py publish / queue / best-times)
1. **Package.** After the critic PASS, run `python3 lab.py publish NAME --platforms tiktok,reels,shorts`. Times are picked automatically from `best-times`:
   - the account's own data once there are 6+ logged posts per platform
   - Arab-evening defaults before that

   Each platform gets its own caption length, hashtag count and Shorts title.
2. **Choose the route.**
   - `--via connector`: if a publishing connector is in the session (e.g. a TikTok publishing tool), show the user the video, the exact caption and the time for each platform, then post only after a clear yes. Posting is public and hard to undo.
   - `--via api`: the user has their own official API tokens in env vars. Run `lab.py post-due --dry-run` first, then one real post. After that, a cron job or scheduled task on their machine runs `post-due`.
   - `manual`: the user posts from the phone. The package has the caption ready to copy and the best time.
3. **Record it.** After posting, run `lab.py queue --mark ID posted --url URL`. This logs the post into `insights.json` (with `posted_at`), so best-times and the idea engine learn from it. Ask the user for views and watch % at 24 h and 7 d and fill them in, or have them use the panel's analytics tab.
4. **Never** post without the user's go-ahead, never buy promotion, and never post the same video to the same account twice.
