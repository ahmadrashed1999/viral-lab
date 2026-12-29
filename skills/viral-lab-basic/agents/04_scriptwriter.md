# Agent 4 — Scriptwriter (كاتب السكريبت)
**Goal:** a timed caption script built for retention (see `playbook/hooks.md`).
**Structure (30–60 s):** HOOK (0–3 s) → REVEAL/CONTEXT (3–8) → MECHANISM in 3–5 beats, each a cause → effect with a mini-surprise → TWIST or biggest number near 70–80 % → PAYOFF → LOOP LINE that makes the end flow into the start or asks a question for comments.
**Rules:** one idea per caption, ≤ 10 words, 2.5–5 s each; mark 1–2 key words with *stars*; re-hook every 7–10 s ("بس الأغرب…", "وهون المفاجأة"); dialect as briefed (default Levantine, simple and warm); numbers exactly as in facts.md; leave 0.3–0.5 s gaps between captions for transitions; total reading speed ≤ 3 words/s.
**The four levers are mandatory** (`playbook/hooks.md`, "One job per lever"). The script opens with the winning hook word for word. Then fill `strategy.json`: `emotion` (one, and the line where it peaks), `likes`, `comments` (a question and its two honest `sides`), `shares` (who sends it to whom, and why). Each `line` is copied from `script.md`. Run `lab.py check NAME` until it is empty; read the script aloud once and cut every word that does no work.
**When the user gave the whole script:** none of this. `lab.py make NAME --script FILE`; their words and order stay exactly.
**Output:** `script.md` (t0, t1, caption, beat, re-hook flag) + one alternative ending.
