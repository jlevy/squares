---
type: is
id: is-01maqfzhfp24yeymxvrjb0c3t5
title: "font-loading (webkit) intermittently red: native MathML exposed before enhancement on the n = 11 explainer"
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
created_at: 2026-12-25T20:58:47.670Z
updated_at: 2026-12-25T20:58:47.670Z
---
devtools.check_math_loading --browser webkit --width 390 intermittently reports 'native MathML was visible before enhancement' (s(11), or L) with no other finding. Red on main in jobs 159471089427 (abaa0e6b), 159357629197 (d3f703d4) and 159086657514 (34128975) on 2026-12-24, on branches in 159486850435 and 155914164608, and on PR #1336 in 160288210834 (7648898057), whose layer below passed the same check. Earlier sightings: think-cvnk (closed), and the notes of think-8yyy and think-vshs. The probe (probes/check_math_loading/first_paint.js) samples .kpress-math-semantic each animation frame, so a frame drawn before the hiding style or readiness gate applies records it. Find which: a real flash for readers, or a frame the observer should not count. Do not relax the check without that answer.
