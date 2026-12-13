---
type: is
id: is-01m9qfvjwseev0a8pc38wqdkwg
title: "Read #1227's review supplement (c55e2ef) against the review's A1-A4, and decide what it changes for F7"
kind: task
status: open
priority: 2
version: 3
labels:
  - result-import
dependencies:
  - type: blocks
    target: is-01m9pr6xgtjdvmgwjmhx8qe4nr
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
created_at: 2026-12-13T10:40:56.216Z
updated_at: 2026-12-13T10:57:32.733Z
---
The author posted attachments/SquareMath-s20-1227-supplement.zip (JoostdeWinter/square-packing c55e2ef, SHA-256 1aba315cf6c88d02387dd089d8f67d965021ff36ed419a7fee00aeb429f7e97b, 25 entries, 105,981 bytes extracted) in answer to A1-A4 of docs/project/reviews/review-2026-12-13-de-winter-1227-s20-optimality.md: a safe-domain regression test, Obstacles.md with a checker, a 0.433 bound for Y_9, Grid-rows.md with grid_rows.py regenerating the 76,814 rows, a second all-angle cover proof and a replay with obstacle checks. The author says these share the original propagation and branching logic and leaves W1 open. Done when a reviewer has read the supplement, run its standard-library checks, and recorded in the review's packet which questions are answered and whether F7 moves.

## Notes

2026-12-13 10:52Z (edited 10:53Z), NOT YET IN THE RECORD: author comment on #1227 (issuecomment-7670875689) reports author-side work on W1-W4 (OpenAI Codex): JoostdeWinter/square-packing a01a436 (10:51:20Z) adds s20_w1_review/ (127 files, 50,417 lines): alternative elimination certificates for all 8,400 assignments (8,363 + 26 + 11 sets) with pilot.py for mask pair 2097119_3145725 (13 assignments), not reproducing the 62 branches / 65 enclosures; quick.py regenerates 76,606 inequalities for the four new grid systems with 289 integer combinations (290 -> 289 because row 1608's lower half now closes geometrically); covers.py checks the base cover and 28 displaced variants; corner.py checks assignment 26 (row 6431) in both orientations. Author leaves W1 open and ASKS: would an independent check of the assignment enumeration and these alternative eliminations meet W1's objective, or is a direct comparison with the original 62 branches and 65 enclosures preferred? That answer is the reviewer's/owner's. The next intake pass records the comment (read_through) and the a01a436 watch read.
