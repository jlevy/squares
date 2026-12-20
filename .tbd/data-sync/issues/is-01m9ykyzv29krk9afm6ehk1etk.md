---
type: is
id: is-01m9ykyzv29krk9afm6ehk1etk
title: "Evidence update for T-383 (#1050): Mira-Cult/math 34804d25 changes proof.md (case 92 also uses the reflection) and replay/check_stabs.py of the s(18) proof pinned at 78bec6a; file facts only"
kind: task
status: closed
priority: 2
version: 3
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-16T05:07:23.106Z
updated_at: 2026-12-20T21:18:12.393Z
closed_at: 2026-12-20T21:18:12.393Z
close_reason: "Superseded and completed in Wave 2E (PR #1349, 4f4819354e): T-383 promoted to V3/C3 via #1348 (T-455), n = 18 closed, issues #1050 and #1348 closed."
resolution: null
duplicate_of: null
---
Found by lane w1216a on the watch read of 2026-12-16 (sweep of 04:55Z, think-lg43). NOT imported, NOT reviewed, nothing checked, nothing run. File facts only; whether any registered evidence moves is for this bead's owner. think-8x11 (delegate codex-intake-1119-01a1fb) owns T-383's import and retention and was not touched.

Source: Mira-Cult/math commit 34804d25 ("Document case 92 reflection in unit-square-packing-18 and guard check_stabs under -O", authored and committed 2026-12-14T20:08:30Z by shahid arifuddin), merged as pull request 65 from ahrazzle/fix/u18-proof-case92-and-check-stabs-opt-guard (065fb079); in the head 0235cd96da3f0eca0248550a4a4299af1f819189.

It changes three files of the proof of s(18) = (7 + sqrt 7)/2 that the record cites at 78bec6aacebf304d942a9225e16c2f18165778ff (issue 1050, T-383) and that the review packet mira-cult-n18-1050-review-2026-11-20 pins by digest in programs/source-files.sha256:
- notes/geometry/unit-square-packing-18/proof.md: one sentence of "Completing the cover". It said case 82 uses a true reflection of the entire pose inside the same orbit, keeping the base roots outside three specified regions; it now says cases 82 and 92 do, with three regions for case 82 and two for case 92. SHA-256 at the pin fbcfb5b879ee1563..., at the head 99a6dae0ed5e1ddb....
- notes/geometry/unit-square-packing-18/replay/check_stabs.py: three assert statements become explicit raises of AssertionError (empty slab intersection; invalid rack parameters; incomplete angular cover), so the three checks still run under python -O. Git blob 917281b7 at the pin, ff02631b at the head; SHA-256 c3484c3e08b918cc... at the pin, 0b1aa68a29f76c9d... at the head.
- notes/geometry/unit-square-packing-18/replay/SHA256SUMS: the line for check_stabs.py.
No other file of the folder changes in the 56 commits; README.md of the folder differs from the pin by one line from an earlier commit already read. The retained packet mira-cult-n18-construction-2026-11-20 pins only replay/six-tilt18.json, which is unchanged. de-winter-n20-1055-preparation-2026-11-21 lists check_stabs.py at blob 917281b7 among the upstream blobs of the pose-exclusion software (#1055, think-6ul3).

What it may bear on: the stage 4 review of #1050 (docs/project/reviews/review-2026-11-20-mira-1050-n18.md) read proof.md and ran check_stabs.py at the pin; the pin is by commit and digest and stands. The proof text's account of which cases use the reflection changed, and a checker's failure mode under -O changed; whether the review's case map already treats case 92 as reflected, and whether any replay here ran with -O, was not looked at.

Owner question: does T-383's evidence note the upstream correction (a re-read of the case 92 terminal regions against the review's case map), under think-8x11 or here.

blocked_on: none
