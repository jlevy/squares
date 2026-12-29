---
type: is
id: is-01mb1cvzh1xm7rek5hpa4jgdxn
title: "News page near its byte budget: 904,212 bytes at PR 1503's head, budget moved to 1,000,000 (about six days of room)"
kind: task
status: open
priority: 2
version: 4
labels:
  - decision
dependencies: []
created_at: 2026-12-29T17:16:49.569Z
updated_at: 2026-12-29T19:59:39.060Z
---
Found by hosted CI on PR 1503 (29 December 2026): the overview job failed `check_page_budgets` on news.html, 904,212 bytes against its 900,000-byte budget (895,437 on main at 695291a0c0), once PR 1502's T-588/T-589 card joined the page. `devtools.measure_news_page bytes` gives the same figure locally: 88 stories, 9,389 bytes each on average (90th percentile 18,287), 97,373 bytes gzipped, about 15,674 bytes a day at the 28-day pace.

PR 1503 (commit 0e3539d808) moves the budget one measured 100,000-byte step to 1,000,000 under the owner's "Keep all, raise the limit" (23 October 2026, think-3oxz), with the reason in PAGE_BUDGET_EXCEPTIONS extended. That leaves 95,788 bytes, about six days. The page's load checks fail at every size measured since October (think-lsam); the layout fix they need is the site agent's by the owner's decision of 17 November (think-k8vt).

For the owner: keep moving news.html's budget in measured 100,000-byte steps up to the two-megabyte hard limit, as intake does for results.html under think-k8vt (about 70 days at this pace), or lighten the cards (most of a card's bytes are server-rendered KaTeX in its title and summary; think-pfls is the same pressure on the Changelog log), or page the history. Measure with `devtools.measure_news_page bytes` from packing/.

## Notes

2026-12-29 (coord-1225, review A of PR 1503, A1): at the new 1,000,000-byte budget the page is already past measure_news_page's trip point (850,000 bytes; days_to_trip 0.0), and the plan's room rule (docs/project/specs/active/plan-2026-10-23-news-pr-feed.md, The page's room) sends that case to the owner: this bead is that question. check_page_budgets measures the page 10,188 bytes low (review A's A2), so the --push tier would not have caught the breach; that defect has its own bead.

2026-12-29 (coord-1225, lane BD, slice 2): with T-590's News item (S4, PR 1503), news.html measures 914,146 raw bytes, 89 stories (gzip 97,854), by measure_news_page bytes: past the 850,000 trip point, 85,854 under the 1,000,000 budget, about 5.4 days at 16,029 bytes a day.
