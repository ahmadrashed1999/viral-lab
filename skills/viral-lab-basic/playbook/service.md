# Monthly done-for-you service (12–20 videos per brand)

The skill is your production team. You sell the result: a steady flow of on-brand short videos plus a monthly report.

## Monthly cycle
| when | what | command |
|---|---|---|
| day 1 (new client) | send `onboarding.md`; collect logo, colours and examples; fill `clients/NAME/brand.json` | `lab.py client new NAME --niche … --videos 12 --price-per-video P --currency C` |
| ~day 22 | next month's plan; client ticks `approvals.md` (48 h) | `lab.py client plan NAME --month YYYY-MM --create` |
| weekly | produce in batches of 3–5; one revision round each; critic PASS | `lab.py render NAME-01` … |
| as approved | package + schedule (connector or manual) | `lab.py publish NAME-01 --via connector` |
| month end | numbers in; report; propose next month's tests | `lab.py client report NAME` |

## Running it well
- **Brand:** copy `clients/NAME/brand.json` into the workspace before rendering that client's videos (or set `VIRAL_LAB_BRAND=clients/NAME/brand.json`). Their colours and handle then go on every video.
- **Delivery:** batch it. Three or four videos per delivery beat one per day.
- **Approvals:** keep everything in writing. Nothing is produced without an approved idea, and nothing is posted without an approved final.
- **The report sells the renewal.** Show what worked and the next month's test: the A/B hook winner, one new style, ideas from their comments.

## Proposal and contract checklist (not legal advice; adapt with a local professional)
- **Scope:** number of videos, length, platforms, revisions included, turnaround.
- **Ownership:** final videos belong to the client after payment. Your engine and templates stay yours.
- **Content rules:** facts are sourced; realistic AI is labelled; no fake reviews or claims; the client approves brand claims.
- **Payment:** monthly in advance. Extras (rush, extra revisions, voice talent) are priced separately.
- **No view guarantees.** Commit to quality, consistency and improvement from data.

## Pricing (yours to set)
`proposal.md` multiplies your per-video price into packages of 12, 16 and 20, with small volume discounts. Research local rates for short-form video work and position on speed plus consistency.
