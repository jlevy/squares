---
type: is
id: is-01mascheh8qwxfe5q16jg395jm
title: The n = 11 papers can show their mathematics, hide it, and show it again on a slow start
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
created_at: 2026-12-26T14:37:09.032Z
updated_at: 2026-12-26T14:37:09.032Z
---
Found by the independent review of PR #1335 (think-23sr); older than that stack. KPress's root watchdog (theme-bootstrap.js:18-20) starts when the head stylesheets load and clears the page's pending state after 3 s. When the scripts at the end of the body run later than that, prepared formulas show before the KaTeX faces are ready, vanish when typesetting starts, and come back. Measured in Chromium at 390 px, gzipped: on slow 3G all 242 formulas show at 9.5 s, 215 vanish at 16.8 s and are back by 18.4 s; on fast 3G there is no flicker. At 3x CPU throttling check_math_loading sometimes reports 'math appeared before font readiness', before and after the font-hold change; hosted WebKit run 159486850435 came within about 50 ms of it, so a red font-loading (webkit) with that finding is the page and not the check. The fix belongs in vendor/kpress.
