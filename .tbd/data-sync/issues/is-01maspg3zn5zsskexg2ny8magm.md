---
type: is
id: is-01maspg3zn5zsskexg2ny8magm
title: Harden check_math_loading ResizeObserver frame sampling and pre-font-call hold margin
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
created_at: 2026-12-26T17:31:11.219Z
updated_at: 2026-12-26T17:31:11.219Z
---
Follow-up from pre-merge audit of Stack #1339 (PR #1335 / think-gmle): (1) early_events.js stamps resizeObserved immediately after restoring root.style.width, one animation frame before first_paint.js samples the restore ResizeObserver delivery (and before Playwright set_viewport_size + OBSERVATION_MS); (2) hold_fonts.js starts HOLD_LIMIT_MS=2700 at firstFontCall while katex-math-runtime.js starts FACE_WAIT_MS=3000 before synchronous KaTeX rendering and DOM face inspection, leaving 300 ms of slack on slow runners.
