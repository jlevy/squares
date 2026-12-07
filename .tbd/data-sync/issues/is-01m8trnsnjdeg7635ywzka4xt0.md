---
type: is
id: is-01m8trnsnjdeg7635ywzka4xt0
title: "Import Kaelan Yim: s(264) exact certificate at vitamoon/vitamoon d8b6574, 5.02e-12 below T-343 and 1.14 times its contraction margin, a directional compaction of Özden's packing (no issue)"
kind: task
status: closed
priority: 1
version: 9
delegate: i264-1207
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
child_order_hints:
  - is-01m8v5f2zw9s22prjrxsvd96v7
hold: null
hold_until: null
review: null
created_at: 2026-12-02T06:57:05.202Z
updated_at: 2026-12-07T01:10:48.256Z
started_at: 2026-12-02T09:22:03.239Z
closed_at: 2026-12-07T01:10:48.256Z
close_reason: "Merged PR #1138 (aa1d36e889): registered T-346 (Kaelan Yim n = 264 compaction at vitamoon/vitamoon@d8b6574, V3/C3, S1) and adopted as n = 264 house; check_bead_tree --before-close passed on main."
resolution: null
duplicate_of: null
---
Watched repository vitamoon/vitamoon gained two commits past every pin (ac14112, the yim-certificates-2026-11-09 packet), read on 2 December 2026 by lane w1202 from a blobless clone; no source code was run.

What is new: d8b657429a91d67d3f73ce006f116a3da8ffa328 (commit time 2026-12-01T17:22:34Z, "Publish exact n264 directional-compaction certificate") adds one file, n264.cert (305,195 bytes, sha256 f235010f0811e10fd948b69db6605cda9b0506ff52b2524d7faef6fbceae67ac, git blob 639ced80): 264 rows of exact rationals "x y tan(theta/2)" in the evand-cert layout, side a rational with a 333-digit denominator, about 16.7721683050355245. Its header line credits "Kaelan Yim - exact directional compaction (AI-assisted), after Tomas Kodaj (original coordinates, CC0, Kaggle squares-strips-and-bands v2), JoeGun (CC BY 4.0, issue 1001) and Doga Ozden (T-343, CC BY 4.0, issue 1099); earlier optimizer by Evan Daniel", with a CC BY 4.0 notice. So it is NOT Özden's certificate that main adopted through PR 1102 on 23 November (T-343): it is a later certificate built from T-343's packing.

Against the record: main's reported and verified upper bound at 264 is T-343's exact side, about 16.7721683050405464. The new side is 5.021871e-12 below it (relative 2.99e-13), which does not change the 12-place print 16.772168305041 but does change the 16-place one. Option D (think-b0w5): `python -m devtools.contraction_margin --n 264 'T-343=packet:ozden-s264-upper-bound-2026-11-23' --against 'evand-cert:<n264.cert>' --no-routes` gives T-343's uniform-contraction margin 4.391756e-12 (lambda* = 1 - 2.784497e-13, binding pair [1, 6]), gain over margin 1.1435, within_margin false: the new side is about 6.3e-13 below T-343 shrunk to first contact, so on this measurement it is a new result and not a restatement. That run held both certificates to the exact wall and pair checks only (6 CPU-seconds); the two maintained exact routes were not run, the receipt is a scratch file and not retained, and the identity of the arrangement with T-343's is the source's claim, not measured.

Not done, for the import lane: retain a packet at d8b6574 (the file is absent from the source's own SHA256SUMS and packing-certificates.json, which still stop at 700; the header's licence notice is the only licence statement for it); date the report (a watched publication with no issue is a report from its first public commit; push time not read; no jlevy/squares issue names it as of issue 1119); replay with both routes and controls; the retained contraction receipt; identity against T-343; then record under option D and the report-order rule, with credit as the header asks or as the rules decide.

Same read, nothing to import: e3d2bd5228d0d889f504dd23147626af286a7a17 (2026-12-01T17:17:33Z, "Remove duplicate packing archive documentation") deletes PACKINGS.md and the three .cert.txt copies (n130, n299, n303), renames the two source licence files to LICENSE-n130 and LICENSE-n303 at unchanged content, and edits SHA256SUMS and packing-certificates.json to match. No certificate blob the 9 November packets retain changes.

Related, not this item: think-h96r (the 9 November certificates, T-280/T-281 held), think-36ui (issue 1037's 264, owned by think-p02d's session).

## Notes

2026-12-02 w1202: the read of d8b6574 is recorded with this bead in packing/campaign/intake-watch.yaml on draft PR https://github.com/jlevy/squares/pull/1120 (head da5af3d8a8). Nothing imported; the bead is unclaimed and open for an import lane.

2 Dec 2026, coordinator: blind review merged (PR 1121, bead think-313u): ACCEPTED; new under option D exactly (6.301144708337e-13 below T-343 shrunk to first contact); T-343 arrangement translated (64 loose squares moved, none turned). CORRECTION to the note above: the 12-place ceiling DOES change, from 16.772168305041 to 16.772168305036. Suggested significance S2 lower edge / S1. Next: import lane.


The parent of this bead is:
---
type: is
id: is-01m8thvyv7bhpcbrajgg1n4wbx
title: "Intake pass 2026-12-02: new reports #1112-#1117 (s(31) dilation, 6,257-square packing, s(26) exact value, n=18 case exclusion, monotone lower bounds 110-126, asymptotic Lean bounds)"
kind: epic
status: in_progress
priority: P1
version: 17
delegate: bold-ritchie-coord1202
labels: []
dependencies: []
child_order_hints:
  - is-01m8tj0pm5gk5c5vej3b0jgrnj
  - is-01m8tj0r5dh1916bx7z9jntfnk
  - is-01m8tj7qhpnxbzg37bby6kzpwp
  - is-01m8tja84pbf6y68pxa18az2w3
  - is-01m8tja8q7xm8aryjp09dbnzey
  - is-01m8tja9a6pf753eb1pvf6drvv
  - is-01m8tja9wvgc3jp4en4fdy6ehr
  - is-01m8tjaafqk4w6mtwdg4w47ke1
  - is-01m8tjab2x6nr5jryv83kpj2e4
  - is-01m8tmjz2016wvced8n8hdx4cn
  - is-01m8trnsnjdeg7635ywzka4xt0
  - is-01m8tt7qh26qpnej7y6f9p1twr
  - is-01m8v02n6yqq46a7mff2e7syre
  - is-01m8v5f2zw9s22prjrxsvd96v7
hold: null
hold_until: null
created_at: 2026-12-02T04:58:07.079Z
updated_at: 2026-12-02T10:41:07.130Z
started_at: 2026-12-02T04:59:30.756Z
---


2026-12-02 i264 (lane i264), paused at 12:00Z on the coordinator's word, waiting for T-345 (PR 1124) to reach main: register ids must be contiguous. Branch claude/intake-2026-12-02-import-yim-264 pushed at 466f637ac6, one commit, no PR yet; worktree scratchpad/wt-i264 kept.
Done in that commit: packet packing/resources/web/yim-s264-upper-bound-2026-12-01/ (n264.cert at d8b6574, acquire_source --check passes; replay 3 jobs on both routes; 11 sharp controls as expected and re-checked; measure/identity.json; measure/contraction-n264.json with routes: margin 4.391756e-12, gain 5.021871e-12, 1.1435, within_margin false; own margin 0). T-346 at V3/C3, S1 draft, regularizations of T-343 (identity measured), review mapped, V-r264-review-check. Credit: Yim after Kodaj, JoeGun, Ozden, Daniel, Levy. Adopted at 264 (LATER_PASSES 2026-12-02 = {264}, prior-state archive of that day, custody passed 79 houses). Drawing: grid-slack 0.5/1/5 no view (relaxed rows overlap), evand not jammed; settled decided-no-better on the axis view; receipts packing/cases/regularized_drawings/think-5wwa-2026-12-02/; follow-up think-5hn7.
Local validation on that tree: --records and --edit pass except the contiguity step and the SYNOPSIS 'Frontier results' tally (both wait on T-345); touched tests pass (house adoption, known-best atlas, result status but its check_results case, contributors, stamp_landed, default drawings).
Remaining on resume: merge main (conflicts expected at the end of results.yaml, last_reviewed, occurrences.yaml); if the merge day is 3 December, move LATER_PASSES and the prior-state archive to 2026-12-03 and rerun adopt_houses --refresh --n 264 so every dated sentence says that day; re-render (render_results, inventory, research tables, headline, verifiers, site_urls --write, document map, SYNOPSIS tally row); compare_paper_renders and the no-public-change record; --records, --edit, tests; push; draft PR labelled intake (body drafted at scratchpad/i264-pr-body.md); stamp_landed --apply then release_pin --update last. Follow-up for #1099 drafted at scratchpad/fu1202/1099.md, not posted.
