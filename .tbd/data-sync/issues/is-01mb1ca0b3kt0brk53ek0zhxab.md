---
type: is
id: is-01mb1ca0b3kt0brk53ek0zhxab
title: "Intake de Winter's follow-ups of 29 December: answers on #1485 and #1486, #1498's PDF sources, #1489's second check of 21 exceptional cases"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-ax-1229
labels:
  - result-import
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-29T17:07:00.578Z
updated_at: 2026-12-30T02:28:19.158Z
started_at: 2026-12-29T17:07:06.113Z
closed_at: 2026-12-30T02:28:19.155Z
close_reason: "PR 1504 merged as 6bccd857cf on 30 December; stage 7 posted at 02:26-02:28Z after the site check (11,589 of 11,589): the replies on #1485 (8207363283), #1486 (8207364185), #1498 (8207366058) and #1489 (8207380592, the second check of 21 exceptional classes) are posted."
resolution: null
duplicate_of: null
---
Intake the author's follow-ups of 29 December 2026 to issues whose final replies were posted that day:

- #1485 (T-576, s(58) = 8): comment 8191061227 at 15:47:36Z answers what the Step 5 correction of commit 3b869ec fixed (found by reading; the program already subtracted cδ²/8, so verify.cpp, the table and the boxes did not change).
- #1486 (T-577, s(93) = 10): comment 8191419596 at 16:00:08Z reconciles the table with T-549 (points versus shifted selectors; 177 unshifted rows with largest total 0.9953, 3,743 of 5,050 shifted rows above 1 by asa.jp's packing_k10.txt, in floating point) and says 42 and 74 were not tried and 57's search reached about 57.8.
- #1498 (T-588, T-589): comment 8193301717 at 17:05:21Z answers the TeX question: no TeX; the PDFs were made with Python and ReportLab, in JoostdeWinter/square-packing pdf_sources/ at 8323c89 (note.py and refs.py original; make_proof.py for #1496's Proof.pdf rewritten afterwards).
- #1489 (T-580, s(41)): source commit 79b8aca adds s41_proof/second_check/, a second check of 21 of the 37 exceptional cases with the ordinary-case checker on a board of side 6.9266931; 16 cases and the exact side still rest on gpt/ alone.

Read each into the record, retain what the record cites, update the register's notes where the answers bear on them, move the watch through 8323c89, and draft the replies --report owes.

## Notes

2026-12-29 (coord-1225, from lane AX, lane-ax-1229): Lane AX (lane-ax-1229) on branch lane-ax-1229 from 274034a26d (PR 1503's head), local commits only: read #1485's comment 8191061227 (15:47:36Z, edited 15:59:32Z), #1486's 8191419596 (16:00:08Z) and #1498's 8193301717 (17:05:21Z) into result-requests.yaml (read_through moves to each), and source commit 79b8aca into #1489's notes (read_through unchanged), with a pointer note on #1496. New packets: de-winter-pdf-sources-2026-12-29 (8323c89; fonts pinned by digest) and de-winter-1489-s41-second-check-2026-12-29 (79b8aca). checks/rows93.py added to the selectors packet. T-577 and T-580 notes, T-580's artifacts and next_rung, and E-de-winter-1489-s41-report changed; no id, rung or status moves. intake-watch reads JoostdeWinter/square-packing through 8323c89 and names no bead. Reply drafts: ax-reply-1485.md, -1486.md, -1489.md, -1498.md, and an optional -1496.md. The check_requests tool marks no reply due, since a comment read on the day of the last reply counts as answered by it. A follow-up is drafted for each issue all the same, because each comment answers the question the final reply asked.
