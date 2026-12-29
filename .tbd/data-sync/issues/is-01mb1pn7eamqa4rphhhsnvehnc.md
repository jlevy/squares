---
type: is
id: is-01mb1pn7eamqa4rphhhsnvehnc
title: "Lighten results.html next: prepared math (KaTeX 396,730 bytes, MathML 109,490, wrapper 71,775 at 601 results)"
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
created_at: 2026-12-29T20:07:54.058Z
updated_at: 2026-12-29T20:07:54.058Z
---
After think-onf6 the largest repeated parts of a row are prepared KaTeX (396,730 bytes), semantic MathML (109,490) and the math wrapper (71,775): 578 KB of 1,784 KB of rows. The native-MathML attempt of 21fd0418cb was reverted in c53584241f, so the next step needs a form that keeps the prepared KaTeX's look. A smaller candidate measured but not taken: `data-value` attributes equal to their cell's own text (id, credit, plain status, single `n`), 51,833 bytes, which `table.js` would read the same from the text; not taken here because a script that adds text to a cell later would change the sort key. (Proposed by lane BC, lane-bc-1229, 29 December 2026.)
