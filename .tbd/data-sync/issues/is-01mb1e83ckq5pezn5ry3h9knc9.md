---
type: is
id: is-01mb1e83ckq5pezn5ry3h9knc9
title: "check_page_budgets measures news.html 10,188 bytes low: render_page_html skips decorate_github_links, so --push passes a page overview then fails"
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
created_at: 2026-12-29T17:40:55.314Z
updated_at: 2026-12-29T17:40:55.314Z
---
Found by review A of PR 1503 (finding A2, 29 December 2026), pre-existing. `packing/devtools/check_page_budgets.py:104-107` (`render_page_html`) returns `render_overview.PAGES[page]().html` without the `decorate_github_links` pass that `render_overview.write_site` applies, so it measures news.html 10,188 bytes low: 894,024 against the 904,212 bytes hosted CI's `overview` job enforces (measured at PR 1503's head 0e3539d808; `measure_news_page.py:240-246` does decorate). The `--push` tier's page-budget step (`packing/src/sqpack/cli/validate.py:2477-2480`, `_pre_push_page_budgets`) therefore passed a head (274034a26d) whose `overview` job then failed at a 900,000-byte budget, against its own docstring's purpose ("a page budget breach on news.html ... should fail locally in seconds before anything is pushed").

Fix: render through the same decoration `write_site` applies (call `decorate_github_links` in `render_page_html`, or share `measure_news_page.rendered_page`), and add a test pinning `check_page_budgets`' byte count for news.html to the file `write_site` writes. Reviewed under tbd shortcut review-and-merge-prs before merge.
