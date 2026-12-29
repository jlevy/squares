---
type: is
id: is-01mb1pn6wkaat5dvmj8p55bcyb
title: "Sorting results.html takes about 0.6 s: profile table.js's sort and measure with measure_results_page load"
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
created_at: 2026-12-29T20:07:53.491Z
updated_at: 2026-12-29T20:07:53.491Z
---
`devtools.measure_results_page load` times a sort of the 601-row table at 590 to 709 ms from the press to the painted answer (1280 px, shared host), before and after think-onf6 alike, and a kind filter or the superseded toggle at about 240 to 280 ms. That is past the 200 ms a responsive interaction is usually held to. Profile `table.js`'s sort (it re-appends every row) and measure with the same tool. (Proposed by lane BC, lane-bc-1229, 29 December 2026.)
