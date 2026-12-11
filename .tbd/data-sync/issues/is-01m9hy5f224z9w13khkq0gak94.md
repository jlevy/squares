---
type: is
id: is-01m9hy5f224z9w13khkq0gak94
title: "Intake triage 2026-12-11: enter #1198 (upper bounds at 298 and 264, de Winter) pending, watch reads"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-t1211d
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-11T06:55:33.442Z
updated_at: 2026-12-11T07:19:40.839Z
started_at: 2026-12-11T06:55:40.363Z
closed_at: 2026-12-11T07:19:40.838Z
close_reason: null
resolution: null
duplicate_of: null
---

## Notes

2026-12-11 lane t1211d: draft PR 1199 (claude/intake-2026-12-11-triage-1198), head 89e4a3a650. Issue 1198 entered triage pending under think-79k7, two result keys n298-rational-certificate and n264-rational-certificate; label intake added to the issue and the PR. Pin: JoostdeWinter/square-packing 62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7 (head of main, MIT): n298_exact.json 188,388 bytes f8702cee...d39f; n298_witness.yaml 737,399 bytes 7b17528e...53d1; n264_exact.json 190,248 bytes aa5e53fd...9db8; n264_witness.yaml 746,249 bytes cdd0f1b3...aa78; verify_exact.py 76119299...d189 and check_area.py fc123d58...1d81f identical in both folders; all 18 SHA256SUMS lines match. Register: 298 reported 17.77817459305202 (Kingbird), verified 4444543648263005692146767432271/(2.5e29), stated side 0.00129420374680 below the verified bound; 264 holds T-355, stated side 0.00187977454501 below its exact side. Both values the issue quotes match main (unchanged at 298 and 264 since 3fb65d1). No other open request at either count. Watch reads: JoostdeWinter/square-packing 62fed1f2 (bead think-79k7; two commits past 90dbab5), jlevy/squares c5a746ac0d. No-public-change record 2026-12-11-triage-1198.yaml. Nothing executed or reviewed. Owner questions, undecided: (1) the issue was filed by account JoostdeWinter641, earlier de Winter issues by JoostdeWinter; the folders were pushed to JoostdeWinter/square-packing at 06:19:13Z and 06:20:26Z, before the issue at 06:22:44Z, with the same noreply author address and SSH key block as the 52 earlier commits (read, not verified); credit not decided. (2) The Kaggle side-only values, bbarclay6's 16.768613161386 at 264 among them (0.001675 below the stated side). Acknowledgement draft: scratchpad ack1211/1198.md, not posted.

Hosted CI on 89e4a3a650: 69 check runs, 16 success, 53 skipped, none failed. Local: packing-validate --records (55 steps) and --edit (71 steps) pass.
