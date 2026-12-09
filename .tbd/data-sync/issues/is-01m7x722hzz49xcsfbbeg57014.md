---
type: is
id: is-01m7x722hzz49xcsfbbeg57014
title: "Blind stage-4 review R2: #1042 derived lower-bound arguments (strips, translated regions, corner reweighting)"
kind: task
status: closed
priority: 1
version: 8
delegate: codex-rr2-01a1fb
labels: []
dependencies: []
parent_id: is-01m7khxdfnc5tynb8cjr4z7862
child_order_hints:
  - is-01m7zadebh3xgwzr35prv0kvyx
hold: null
hold_until: null
review: null
created_at: 2026-11-20T19:31:14.623Z
updated_at: 2026-12-09T00:47:36.813Z
started_at: 2026-11-20T19:31:48.413Z
closed_at: 2026-12-09T00:47:36.813Z
close_reason: "Settled on main via PRs #1159/#1160/#1165 with live squaremath.org deploy and Stage 7 replies verified."
resolution: null
duplicate_of: null
---

## Notes

2026-11-20T21:10Z rR2b (session_01E8g3iMDhVT21veLdEABoxV): took over lane rR2-lower, cut off by the usage limit at about 20:40Z. Branch claude/intake-2026-11-20-review-1042-r2, worktree scratchpad/wt-rr2. Plan freeze 3a02ec8d2 (19:51:16Z) pushed 21:05Z. Checker freeze 1 = 1e86fd925 (21:09:01Z, pushed 21:10Z): rr2_measure/strips/envelope(.py,.cpp)/selftest/plumbing with digests in frozen/checker-frozen-digests.txt; run on synthetic inputs only. Two pre-freeze edits by rR2b: plumbing's synthetic folder name, and a --bits option on rr2_envelope.py. No source program opened before this freeze. Next: run C2/C3 on the source data (scratch rr2b-scratch), then C6 (read source programs, receipts check), C7 (replay, mutations), findings freeze, review doc.

21 November guarded continuation, fresh reviewer codex-rr2-01a1fb. The prior R2 freeze and 17 allowed C2 input bytes verified. The frozen C2 checker decided the five declared exact masses at 137, 188, 189, 217 and 218 and all six refusals. A second run placed the 1,800 s GNU deadline outside the guarded tree and reproduced the first receipt byte for byte in 13.44 s. Authoritative C2 SHA-256 dcf90c4b9b5d1fa53d05ccd469c9350de33f443a211f81701ec29f2f761c371d. Evidence in the task's r2-resume/checkpoint/c2-confirmed/c2.json and review-checkpoint.json. C3 still requires the frozen GNU g++ 13.3.0 runtime, and C6/C7 remain unopened. Keep these outcomes isolated from R1 until the authorized comparison. No broad derived theorem conclusion.
