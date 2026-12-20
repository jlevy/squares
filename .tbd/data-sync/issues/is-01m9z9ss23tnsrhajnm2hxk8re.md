---
type: is
id: is-01m9z9ss23tnsrhajnm2hxk8re
title: "Import Joost de Winter: s(k^2 - 6) = k for 10 <= k <= 31 (21 new exact values) and 796 raised lower bounds for the other open counts up to 1000, folder lower_bounds_dec16; recording at scale, credit, evidence class and licence for the owner (#1290)"
kind: task
status: closed
priority: 2
version: 4
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-16T11:29:00.995Z
updated_at: 2026-12-20T21:18:13.419Z
closed_at: 2026-12-20T21:18:13.419Z
close_reason: "Completed in PR #1340: registered as T-425 (V3/C3), deployed live, issue #1290 closed."
resolution: null
duplicate_of: null
---
Issue 1290 (account JoostdeWinter, opened 2026-12-16T11:11:41Z, no comments at triage): "s(k² − 6) = k for 10 ≤ k ≤ 31, and raised lower bounds for 796 more counts". Entered in result-requests.yaml with triage pending by lane t1290 (think-l9by). Nothing was imported, retained, checked or run; no program of the source was executed. The source repository was read with `git show` from a no-checkout clone.

Claims, as the issue states them (none measured here):
- Exact values s(k^2 - 6) = k for every integer 10 <= k <= 31, the upper bound by removing six tiles from the k by k grid. 21 are called new: n = 94, 115, 138, 163, 219, 250, 283, 318, 355, 394, 435, 478, 523, 570, 619, 670, 723, 778, 835, 894, 955. The 22nd, s(190) = 14, is credited to Poojan Vachharajani and excluded from the count.
- Raised lower bounds at the other 796 counts up to 1000 "whose value was open on 15 December 2026, 22:30 UTC": 795 strict and one non-strict, s(75) >= 8.987. Mean gain 0.045, largest 0.132 at n = 326.
- 817 counts in all. best.csv lists every count with the new bound, the comparison value and the gain; comparison.csv is the baseline.
- How to check, per the issue: Verify-Windows.cmd choice 5 ("PASS 310 shared certificates", about 14 minutes on an 8-core PC); on Linux `python3 -B verify.py --replay best --fast --jobs 8`; choice 4 checks only the 21 exact values in under a minute. The full check is said to have passed on Windows 11 on 16 December 2026 with Python 3.12 and WinLibs g++ 16.2.
- "A short, self-contained version of the case n = 94, with a five-page note and a 415-line Python checker, is in #NUMBER." The issue number is a literal unfilled placeholder; no issue for the n = 94 package existed on jlevy/squares when this was read (11:40Z; the newest issue was 1290).
- "GPT-6.3 Astra did the work."

Source and scale (read, not retained): JoostdeWinter/square-packing at 9547af042c557afe7f5e7bd24967bef62097a892 (11:11:07Z on 16 December, the head), "Add lower bounds for 817 counts and exact values s(k² − 6) = k": 2,683 files, 450,237 inserted lines; folder lower_bounds_dec16/ holds 2,682 files and 28,355,762 bytes, the other change being two lines of the root README. The commit before it, 7407b9d95b125c3dcc24bc1bf248e3fad05d53fd (11:07:49Z), "Add a candidate proof that s(94) = 10", adds s94_proof/ (15 files: NOTE.pdf and NOTE.tex, check.py of 415 lines, FORMAT.md, CROSSCHECK.md, five certificate files, cover.txt of 10,125 lines among them, and tests for 12 rejections) and a README paragraph.
- best.csv has 817 rows: 795 ">", one ">=" (n = 75), 21 "="; 219 rows are below 325 (8 of them exact, 211 bounds) and 598 at 325 to 1000 (13 exact, 585 bounds). Its smallest stated gain is 0.00003537788 at 38; first row s(19) > 4.829189704185, last s(1000) > 31.701798861.
- The folder's README says the comparison excludes 183 counts before scoring (140 closed and 43 reported-closed), that the strongest table used 310 shared certificates (561 shared checks in proof-index.csv), and gives a recorded full replay of 9 min 52 s elapsed on eight workers, 58.4 CPU-minutes (Linux). Under the 40 CPU-hour item cap as stated; not measured here.
- Three proofs carry the exact values, per PROOFS.md: exact10 (n = 94; lines, points and 12-value selectors), exact11 (n = 115; a line-only measure of mass 114.999519768) and exact12-31 (138 to 955, 190 included; a side-12 seam adjustment, a side-13 transfer and a periodic construction on local side-15 domains). The other bounds come from a dozen proof families (area grids, tiny/strip, mesh, periodic fields, half-integer methods on Karakuş's mesh, projection and chord, shifted and core charge proofs), with border and deletion transfers: 794 rows use their own count, 17 a positive border, six deletion alone.
- Stated limits (README, LIMITS.md): "locally checked computer-assisted proofs", no external review, no proof assistant, no world-priority claim; the reductions from local certificates to a full board and the geometric inequalities "require human mathematical review"; secondary implementations share data and arguments; the fast route assumes prior coverage (T-403, T-422, T-395 named) on some rows; a 2k - 1 denominator in the linear family was not established.
- Stated tools: the issue and the root README say GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter; the folder's README says "OpenAI ChatGPT and Codex". s94_proof/README.md: "Author — Joost de Winter ... Credit — GPT-6.3 Astra did the work."
- Stated inputs and notices (SOURCES.md): the Squares Project Frontier Survey (CC BY 4.0 text retained); de Winter's issue 1246 archive (MIT; 218 thresholds, density grids, the reference area checker; a Park notice); Hiroaki Hosono, T-180 (MIT; 542 thresholds); Hakan Karakuş, issue 1228 (56 thresholds; mesh and geometry); Gold14526, issue 1260 (5.74608 at 28); Poojan Vachharajani, issue 1261 and Zenodo 10.5281/zenodo.25241146 (the proof at 190, line weights; Apache 2.0). The repository's LICENSE is MIT (Joost de Winter); the folder carries LICENSE-de-Winter.txt (MIT). The issue itself states no licence.

Open, for the project owner, not decided here:
1. How 817 bounds would be recorded: one register entry covering many counts as T-403 covered 220 (issue 1246), an entry per exact value, or a split by proof family or by range (219 counts below 325 are register and case-page matter; 598 at 325 to 1000 fall in the batched partition corpus); and what an exact value does to each of the 21 case pages and their upper-bound houses.
2. Kind and significance of the 21 exact values (each would close a case, as S4 or S5 results owing News), and whether the n = 94 package in s94_proof/ is a separate report (the issue points to an issue number it does not give).
3. Credit: the finder and the tool statements differ between the issue and the folder; six upstream authors are named as inputs; Vachharajani's s(190) = 14 sits inside the family.
4. Evidence class: one author's programs, secondary implementations sharing data and arguments, a fast route that assumes earlier coverage on some rows, and reductions the source itself says need human review. The stage 4 blind review is think-xu99's (lane r1290, branch claude/intake-2026-12-16-review-1290).
5. Licence and retention: MIT for the folder, with CC BY 4.0, MIT and Apache-2.0 notices on inputs; 28 MB and 2,682 files are bulk under OR-18 (the 1246 archive was kept external).
6. The comparison baseline is the author's snapshot of 15 December 22:30 UTC; which of the 796 bounds still beat the record on main (T-403 and later entries, and open reports such as issues 1286 and 1287 at 38, 18 and 19) was not looked up. The non-strict bound at 75 and its strictness are as stated.
7. Report order against other open lower-bound reports was not examined.

Not checked: every number above is the source's; no digest in SHA256SUMS was measured; the register and case pages were not looked up. The issue carries `intake`; no case label applies to a many-count report.

## Notes

2026-12-16 (lane-t1297, think-w8vj): the sweep read this bead's description as a wait on think-l9by, the triage lane that entered issue 1290, which has closed. The bead waits on no bead: its open items are the owner questions listed in the description. The bead had no notes before this line.

blocked_on: none
