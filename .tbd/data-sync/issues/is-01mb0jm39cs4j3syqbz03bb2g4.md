---
type: is
id: is-01mb0jm39cs4j3syqbz03bb2g4
title: "render_changelog._text breaks HTML entities in CHANGELOG.md: a straight apostrophe renders as a literal &\\#x27; (8 lines on main)"
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T09:38:08.300Z
updated_at: 2026-12-29T09:38:08.300Z
---
Found by review A of PR 1497 (finding A4, 29 December 2026). packing/devtools/render_changelog.py, _text (about lines 1327-1329), escapes with html.escape(quote=True), which turns ' into &#x27;, and then backslash-escapes the #, so CHANGELOG.md carries &\#x27; and GitHub shows a literal '&#x27;'. Eight lines on main at dcbc2b22db show it, all from entries whose rationale or reference label has a straight apostrophe. PR 1497 writes its new entry with typographic apostrophes instead, as the neighbouring entries do, so it adds none. Fix: escape for Markdown without producing entities (quote=False, or escape the apostrophe some other way), re-render, and pin it with a test on an entry with a straight apostrophe.
