---
type: is
id: is-01mb16xvwezqk35x8dmt1x99nx
title: Move the cell-and-segment packet checks (mass, transcripts, checker diffs) into devtools as one tested tool (OR-1)
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
created_at: 2026-12-29T15:32:59.918Z
updated_at: 2026-12-29T15:32:59.918Z
---
The intake packets of de Winter's cell-and-segment proofs each carry their own copies of three programs under `checks/`: the exact mass of a FINITE K 24 d table (`mass.py`), the log-against-prose transcript check (`transcripts.py`) and the checker-diff and shared-range identity receipt (`checker_diffs.py`). They exist now in the #1496 packet (de-winter-s891-s1671-exact-2026-12-29), the #1498 packet (de-winter-s775-s832-exact-2026-12-29) and lane AT's #1500 packet (de-winter-s1590-exact-2026-12-29), each adapted, with per-packet constants such as STATED and ATTRIBUTED. OR-1 says build the tool rather than leave a measurement in one-off code.

Raised by review A of PR 1502 (A7, suggestion). Move the three programs into `packing/devtools/` as one tool with tests: the FINITE table reader (d up to 2^32, odd and even sides, the central line counted once), the exact mass and its closed form, the transcript reader for verify.c's column logs, and the shared-range comparison with the prefix check (no directive, code or continued line before the range) and a control that can fail. Each packet then keeps its receipt and names the tool's command. The table reader is a start on think-6y7b (4), the independent cell-and-segment checker, which serves T-579 and T-586 to T-590.

Done when: the tool and its tests are on main, the fast tier runs the tests, and the packets' receipts are reproduced by the tool or the packets name it as their check.
