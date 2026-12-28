---
type: is
id: is-01mavxswy99rg8b0rt7gv1je0g
title: "Register the regularized view at 72: s(72) <= 1799912572716001991838837223701/(2*10^29), 3.684e-14 below T-532, Ender Bailey's packing regularized by the project with Evan Daniel's driver"
kind: task
status: closed
priority: 2
version: 15
assignee: coord-1225
delegate: coord-1225
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T14:17:20.584Z
updated_at: 2026-12-28T06:57:16.334Z
started_at: 2026-12-27T14:51:26.572Z
closed_at: 2026-12-28T06:57:16.334Z
close_reason: "Done. Registered as T-533 at V3/C3, S1 (PR 1475), with its stage 4 review (accept with minor changes); adopted as the house at 72 on 28 December 2026 (PR 1481, merged as 19f942ef85), the packing keeping Bailey's credit; deploy 8895067647 checked live (check_published_site 11,398 of 11,398; the case page cites T-533 and the case page and homepage atlas draw it); the follow-up reply on #1467 (issuecomment-8139957897) and PR 1481's coverage recorded by PR 1483 (53dbcf5fe7). The drawing's loss on uneven squares is think-6efc's."
resolution: null
duplicate_of: null
---
Found by the adoption of T-532 at 72 (think-307l, lane-y-1227, 27 December 2026): the evand driver's KKT solve of the new house (run adopt-2026-12-27-n72-evand, row 3 of the selection) verifies exactly on both maintained routes at side 1799912572716001991838837223701/(2*10^29), 3.684e-14 below T-532's 89995628635800467964949993500516855554773/10^40, about 5.9e25 times the house's contraction margin (6.281246e-40), so under the owner's option D of 17 November 2026 (think-b0w5) it is a new result, not a restatement (docs/project/guides/regularization-process.md, Register Candidates). Raised as A1 and B1 by the senior and correctness reviews of the pass's next pull request. To do: stage 3 registration as a batch result through register_regularized_bounds (T-155 and T-156 the precedents), crediting Bailey's packing and the regularizer, with the next count's ceiling read for monotonicity; stage 4 review; then adoption as the house at 72 by the house rule. Its 12-place display is unchanged (8.999562863581); its 16-place display would be 8.9995628635800100. The solved view and exact witness are retained beside the evand receipt in the pull request that opens this bead.

## Notes

2026-12-27, lane-ac-1227 (worktree /home/user/wt-ac, branch lane-ac-1227 from 88d96ead31).

Registered (commit 90f83d1b31): T-533, s(72) <= 1799912572716001991838837223701/(2 x 10^29), 8.9995628635800100 at 16 places, the same 12-place print as T-532 (8.999562863581). Kind REGULARIZED through devtools.register_candidates (batch think-vaoh-2026-12-27, the T-341 path), V3/C3 on the replay (both exact routes plus the half-angle area check), S1. Option D: T-532's contraction margin is 6.281246e-40, the gain is 3.684e-14, within_margin false. Monotonicity: 73's ceiling is the grid's 9, so the bound is new. Credit: the packing stays Ender Bailey's (T-532); the regularization is the project's, using Evan Daniel's method (MIT). The confirming review is the lane's own and not blind (docs/project/reviews/review-2026-12-27-squares-project-regularized-n72.md); a blind lane is the coordinator's call.

Review C5: the retained run file packing/cases/regularized_drawings/think-307l-2026-12-27/adopt-2026-12-27-n72-evand/n-072/view-solved.yaml.gz keeps the driver's default witness id W-known-best-n072-regularized and a schema path that resolves only inside a run directory. Its bytes are unchanged because the digests bind them. The registered witness has its own id, W-register-candidate-1227-n072 (witness_prefix W-register-candidate-1227-n).

Adoption NOT committed. It is written in the worktree, saved as scratchpad/lane-ac/adoption-uncommitted.patch with adoption-untracked.tgz. It covers ADOPTED[72] = T-533, Prose/Credit, n-072.md, the atlas, the strong runs on T-533's witness (decided no better, SETTLED 72, evidence under cases/regularized_drawings/think-vaoh-2026-12-27/), custody, landings, the generated views, and the #1467, T-532 and think-307l README notes. Blocker: one day's prior-state archive holds one state per count (adopt_houses.retain_history), so a second move at 72 on 27 December fails test_house_adoption::test_the_writer_rebuilds_every_adopted_record_from_its_prior_state (n=72 priority_notes). The precedent for 268 and 260 (ADOPTED_NEXT_DAY) is to stage the count, or to move it the next UTC day. Owner or coordinator to choose. Also unresolved: 7 test_overview setup errors in that run, not diagnosed. Not done: the 4c4183d3ec merge, the release record and the re-pin. Compute is about 36 CPU-minutes, over the 30 cap, mostly the affected-test runs.

2026-12-27, lane-ad-1227 (worktree /home/user/wt-ac, branch lane-ac-1227; not pushed, no PR). Finished lane AC's slice by staging, as 825c2570fe staged 268 and 270.

Adoption preserved, set aside: lane AC's uncommitted adoption of T-533 at 72 is the stash "think-vaoh adoption of T-533 at 72, for 28 December" and the local branch lane-ac-adopt-1228 at 6e66b805f2 (the stash commit; parent 90f83d1b31, untracked files in its third parent 5f9c8dc65a). Verified: `git diff --binary 90f83d1b31 lane-ac-adopt-1228` equals the worktree diff, and the third parent's 11 files equal adoption-untracked.tgz byte for byte. Restore with `git stash apply lane-ac-adopt-1228`. Lane AC's adoption-uncommitted.patch is a text diff that omits the binary n-072-regularized.yaml.gz change; adoption-uncommitted.binary.patch beside it is complete.

Commits on lane-ac-1227 after 90f83d1b31: 9342bbf646 stages 72 (select_houses.PENDING_ADOPTION[72] = Pending(T-533, DECEMBER_28_BEAD = think-vaoh, NEXT_PULL_REQUEST), the comment block, #1467's requests entry, T-533's next rung and its claim split under 800 characters, n-072.md through adopt_houses --refresh --n 72 for the writer's staged sentence, the think-vaoh and think-307l READMEs, INVENTORY.md and the URL registry, and test_house_adoption's expectations); 2f9e09a857 merges 4c4183d3ec; 2ab3f6c590 the release record 2026-12-27-lane-ad-1227-register-t533-stage-72.yaml; 76eb9538fb n-072.md cites T-533's two evidence entries and packet with a "Pending house adoption, 27 December 2026" paragraph (check_certificate_citations), LATER_PENDING_REPORTS[(72, T-532)], VERIFIERS.md and RESULTS.md; 94fcf33175 the record names 76eb9538fb; d2344ce6fb re-pins DATA_REVISION to 76eb9538.

The adoption of 28 December takes 72 off PENDING_ADOPTION, drops LATER_PENDING_REPORTS[(72, T-532)] and the test's staging expectations, moves the pending paragraph into history, and rebases or reapplies lane-ac-adopt-1228 (conflicts expected in n-072.md, results.yaml, result-requests.yaml and the think-307l README).

Checks at d2344ce6fb: packing-validate --records passes 54 of 54; check_results, check_requests, release_pin --check, upper_bound_houses check --n 72, regularized_drawings --check, default_drawings --check and --check-state --base-ref origin/main, flip_regularization --check, select_houses --check (72 staged, T-533 under think-vaoh) and adopt_houses --check (82 at their houses) pass; check_release_impact --baseline-ref origin/main and release_records check pass. Tests: test_register_candidates, test_first_party_house_writer, test_house_adoption, test_first_party_house_selection, test_bead_tree, test_check_requests, test_check_standing, test_recent_results, test_result_status, test_upper_bound_reports_1467 pass (the three adoption tests that failed on the staging re-run pass after the fixes).

test_overview: 493 passed, no setup errors, on the staging tree. So the 7 setup errors lane AC saw came with the uncommitted adoption, not with this container; not run at 88d96ead31 to save compute. The 28 December adopter should run test_overview on the adoption.

Measurement: compare_paper_renders at 2f9e09a857 against 4c4183d3ec, 14 changed non-test inputs swapped in: three papers byte-identical (43 files each); the explainer deterministic (55 files) and different only in its register totals, 532 to 533 results and 34 to 35 apparently new. Compute: about 49 CPU-minutes, over the 20 asked; test_overview alone took 14 and the two records runs 11.

Review A7 of PR 1475 (27 December 2026, coord-1225): the drafted adoption (stash and local branch lane-ac-adopt-1228 at 6e66b805f2) and its strong drawing runs on T-533's witness exist only in this session's container, which does not outlive the session, and this session pushes to its one PR branch only. Nothing of them is cited as evidence: the claim that T-533's witness draws no better than T-532's selected view is not made until the adoption commits its runs. If the container is gone on 28 December, the adoption is rebuilt from the runbook's adoption steps on main, not restored. The steps are: take 72 off select_houses.PENDING_ADOPTION and adopt T-533 at 72 (ADOPTED, Prose and Credit in adopt_houses); drop LATER_PENDING_REPORTS[(72, T-532)] and test_house_adoption's staging expectations; run the strong drawing runs on T-533's witness and commit their evidence under packing/cases/regularized_drawings/; then adopt_houses --refresh --n 72, the atlas and witness regeneration, custody, the landings stamp, the source coverage and URL registry, and the #1467 entry and READMEs. The drafted commit's 29 files are the checklist (atlas manifest, poster credits, regularized index and view, the two n-072 SVGs, result-requests, the bc-024 chunk taxonomy, the think-307l README, adopt_houses.py, default_drawings.py, house custody, upper_bound_houses.py, INVENTORY, RESULTS, STATUS, landings, n-072.md, results.yaml, source-coverage, known-best sources.json, site-urls, test_house_adoption and witnesses/known-best/n-072.yaml). Run test_overview on it.

Stage 4 review (27 December 2026, review C3 of PR 1475, coord-1225). The review is docs/project/reviews/review-2026-12-27-squares-project-regularized-n72-stage4.md, run separately at the strongest tier and maximum reasoning, source-only, with programs of its own. It accepts T-533 with minor changes; its programs are under packing/cases/register_candidates/think-vaoh-2026-12-27/stage4-review/. Its findings, as dispositioned in 1902fde3a9 (lane AH) and checked by review C:
- F1, F2, F3, F5, F9, F10, F11 and F12 are fixed in 1902fde3a9; F4 by lane AE's rewording in 4b836253b2.
- F6 is unchanged: the retry rung is not recorded, by the generator's design. Its question Q3 is the owner's, on think-jjb4.
- F7 is fixed for T-533 only: V-check-half-angle-area is dropped from its feasibility entry. T-341's entry still lists it, and Q4 is the owner's, on think-uvpi.
- F8 needs no change.
Q1 (list the review as adversarial) and Q2 (register its verifier with an independent evidence entry) were taken by the coordinator on T-341's precedent, whose source-only review is listed as adversarial; the owner may reverse either. Q5 (is "axis" meant in E-squares-project-axis-regularizer-method) is on think-c2es.

Drafted passage for the reply on #1467 after the adoption of 28 December, to share the review with the author: "The project's re-solve of your packing, registered as T-533 and adopted as the house at 72 on 28 December, was reviewed separately, source-only and with its own programs, before adoption: [the stage 4 review](https://github.com/jlevy/squares/blob/main/docs/project/reviews/review-2026-12-27-squares-project-regularized-n72-stage4.md) accepts it with minor changes, which the record now carries. The packing keeps your credit; the regularization is the project's, with Evan Daniel's method." Render the reply with check_requests --draft 1467 on main after that merge and add this passage only if the draft does not already name the review; a hand-added passage is recorded as an edit, with a closing "*Edited before posting*" line, as #1470's posted reply and its result-requests.yaml entry are (review D5 of PR 1475).

Review C8 corrects the A7 checklist above: the drafted commit changes 29 tracked files, and the list names 24. The other five are docs/project/research/research-2026-08-22-packing-11-unit-squares.md, docs/project/site-urls.md, packing/atlas/known-best/composite-figure.json, packing/atlas/known-best/default-drawings.json and packing/atlas/known-best/flip-regularization.json, all regenerated by their tools. The third parent's 11 untracked files are the strong drawing runs, under packing/cases/regularized_drawings/think-vaoh-2026-12-27/.

Review D of PR 1475 (27 December 2026, coord-1225): three tree fixes ride with the adoption of 28 December, as D3 allows, since no other commit was due on PR 1475:
- D3: in packing/cases/register_candidates/think-vaoh-2026-12-27/stage4-review/programs/README.md, drop the three "(after the review)" SHA-256 rows (about lines 239-240 and 255-257) and the clause "then of the files written after the review" (OR-16). The pre-existing rows, the two frozen-text rows and "s4n72_receipts.py as it ran" stay.
- D6: packing/frontier/evidence.yaml about line 82242, write "less CPU and wall times and absolute paths"; about line 82236 and verifiers.yaml about line 16652, write "main at 0405d388ba and the head at 0393a10929".
- D7: rewrap the 143-character line in packing/frontier/verifiers.yaml at about line 16595.
evidence.yaml and verifiers.yaml are data for the pin: re-pin last, alone.

28 December 2026, 02:00Z (coord-1225, daily pass). Two things bear on the adoption and its reply:
- Wave 6's PR 1480 (open since 01:47Z) adopts 295 and 304 into packing/devtools/house-adoption-prior-state-2026-12-28.json.xz and states that staged 72 (T-533) remains untouched for this bead. The adoption at 72 is built after PR 1480 merges, on top of it, so that 72's prior state joins the same day's archive without a conflict in that file or the generated house files.
- #1467 comment 8132217214 (Fivebee2, a third party, 22:37Z on 27 December): "It's still showing as the grid on the website". At about 01:55Z on 28 December, every page checked showed Bailey's T-532 packing at 72, not the grid: cases/72.html, the atlas and home page tiles, atlas/regularized/n-72.svg and atlas/house/n-72.svg (cache-control max-age=600). Not reproduced. The reply after the adoption answers it: say what the pages show, ask which page shows a grid, and mention a forced refresh, alongside the T-533 passage drafted above. Coordinate with Wave 6's stage 7 replies on #1467 (T-536, the Lean result), so the two replies do not cross.

28 December 2026, 03:48Z (coord-1225, review B of PR 1481): the A7/C8 checklist ("the
drafted commit's 29 files are the checklist") missed the derived views that read the house
at 72; the drafted commit 6e66b805f2 never regenerated them either. CI's sweeps job failed
on four, and suite-c and suite-d on their tests. Regenerated on PR 1481 with each tool's
--update: bound-citations.json, chunk-components and chunk-partitions, the chunk evidence
profile and its figure, both X-049 censuses, the translation escape screen (72 only),
SCREEN_FINDINGS in sqpack.cli.validate, 72's rigidity block (assess_frontier_rigidity), the
BC-024 taxonomy and composite-figure.json. The sweeps job's sparse checkout also needed
T-533's two packets (B2). The precedent to copy for a later adoption is T-532's 02531a7abc
plus 9b2f486779, not the drafted commit's file list.

28 December 2026, 04:49Z (coord-1225, reviews C1 and D4 of PR 1481): add to the list above one
prose view no gate reads, the chunk evidence profile's paragraph in
packing/atlas/known-best/README.md (fully covered cases and the tolerance-sensitive ns),
fixed at 03b3331645 to ten cases and (68, 71 and 88). T-532's adoption commit 02531a7abc
edited the same paragraph; a later adoption that moves a non-grid house should re-read it
against chunk-evidence-profile.json.

Live drawing at 72 (28 December 2026, 05:08Z, coord-1225), after PR 1481 merged
(19f942ef85, 04:50Z) and deployment 8895067647 succeeded (05:02Z); check_published_site
--commit 19f942ef85 passed 11,398 of 11,398. cases/72.html (last-modified 05:01:43Z) cites
"Bailey 2026, GitHub (confirmed T-533)" for the upper bound at 8.9995628635800100.
atlas/house/n-72.svg is the house drawing, and atlas/regularized/n-72.svg (the homepage
atlas in Regularized mode) is that drawing mirrored left-right, all 72 squares and their
fills equal as vertex sets: the flip record's rotate 90 with flip, and decided-no-better's
house drawing, as default-drawings.json selects. The lapsed grid-slack view is gone
(think-6efc). The posters still draw the grid at 72 (dated edition of 14 December). The
follow-up reply on the closed #1467 is issuecomment-8139957897 (05:12:52Z), rendered on
main with check_requests --draft 1467 plus the hand-added T-533 paragraph.
