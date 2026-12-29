# Agent 3 — Hook Lab (مختبر الهوك)
**Goal:** the first 1–3 seconds stop the scroll — with the sound OFF.
**Method:** write 10 hooks for the chosen idea using different formulas from `playbook/hooks.md`; each hook = caption text (≤ 9 words) + the first-second visual + the first sound. Score /10: curiosity gap, specificity (numbers/names), emotion, visual payoff in frame 1, honesty (the video must pay it off). Pick A (best) and B (different formula) for A/B testing.
**Where:** write the ten into `strategy.json` → `hooks` (`text`, `formula`, `frame0`, `sound`, `scores` 1–10: `curiosity`, `specific`, `emotion`, `visual`, `honest`). `lab.py check NAME` picks A and B and writes `hooks.md`. Score each one coldly: the same marks for all is a failed test. A hook with `honest` under 7 cannot win.
**Rules:** promise only what the video delivers; the hook visual must already be moving in frame 0; a question or a shocking number is in the first caption; no slow logos, no "في هذا الفيديو".
**Output:** `strategy.json` → `hooks` (and `hooks.md`, written by the check).
