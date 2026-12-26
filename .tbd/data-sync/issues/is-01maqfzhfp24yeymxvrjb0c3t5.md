---
type: is
id: is-01maqfzhfp24yeymxvrjb0c3t5
title: "font-loading (webkit) intermittently red: native MathML exposed before enhancement on the n = 11 explainer"
kind: bug
status: closed
priority: 2
version: 5
delegate: claude-final-review-1339
labels: []
dependencies: []
hold: null
hold_until: null
review: null
created_at: 2026-12-25T20:58:47.670Z
updated_at: 2026-12-26T18:18:07.279Z
started_at: 2026-12-26T04:16:19.268Z
closed_at: 2026-12-26T18:18:07.279Z
close_reason: "Fix 6f16ea4145 merged in PR #1335 (commit 319d969ec4, Stack #1339) with green hosted WebKit font-loading across #1335-#1338; minor hardening follow-up tracked in think-7avd"
resolution: null
duplicate_of: null
---
devtools.check_math_loading --browser webkit --width 390 intermittently reports 'native MathML was visible before enhancement' (s(11), or L) with no other finding. Red on main in jobs 159471089427 (abaa0e6b), 159357629197 (d3f703d4) and 159086657514 (34128975) on 2026-12-24, on branches in 159486850435 and 155914164608, and on PR #1336 in 160288210834 (7648898057), whose layer below passed the same check. Earlier sightings: think-cvnk (closed), and the notes of think-8yyy and think-vshs. The probe (probes/check_math_loading/first_paint.js) samples .kpress-math-semantic each animation frame, so a frame drawn before the hiding style or readiness gate applies records it. Find which: a real flash for readers, or a frame the observer should not count. Do not relax the check without that answer.

## Notes

2026-12-26: cause found, and it is the check, not the page. katex-math-runtime.js stops waiting for faces after FACE_WAIT_MS (3000 ms) and shows native MathML on purpose. hold_fonts.js held the loads until Playwright called release(), so a busy runner's round trips could pass 3 s. The six failing runs held fonts for 3.02-3.39 s after the first request; the four passing runs compared held them under 2.8 s. Reproduced in Chromium by raising OBSERVATION_MS to 3200; not reproduced in WebKit locally (not installed).
Fix: 6f16ea4145 on PR #1335. The hold ends 2400 ms after the first font request, early input runs inside the page at DOMContentLoaded, and early input that misses the hold is a finding. All four negative fixtures are still caught. A test ties HOLD_LIMIT_MS to FACE_WAIT_MS. Close when hosted WebKit is green on the new stack heads and #1335 has merged.

Hosted font-loading (webkit) is green on the four new heads that contain the fix (#1335, #1336, #1337, #1338). Close once #1335 merges.
