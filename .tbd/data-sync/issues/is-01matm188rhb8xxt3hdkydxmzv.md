---
type: is
id: is-01matm188rhb8xxt3hdkydxmzv
title: "Import Ender Bailey: s(72) <= 8.999562863581 below the 9 x 9 grid, an exact rational packing shrunk from de Winter's 90 (T-338), with a Lean 4 kernel proof at the 12-place side, ender-bailey/square-packing-results 7780952 and 50b18cd (#1467)"
kind: task
status: closed
priority: 1
version: 11
delegate: lane-y-1227
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
child_order_hints:
  - is-01matmqr46bgjccf2k0ep3sghs
  - is-01matmqxtkewcrtmgvffjt7fm8
  - is-01matmqyeyfpqxc2kehz3y4bpv
  - is-01matzj7dghpjdp1cdq57ebw2s
hold: null
hold_until: null
created_at: 2026-12-27T02:07:21.368Z
updated_at: 2026-12-27T17:30:07.825Z
started_at: 2026-12-27T02:07:25.309Z
closed_at: 2026-12-27T17:30:07.825Z
close_reason: "Done: T-532 adopted as the house at 72 and regularized, merged in jlevy/squares#1471 (0405d388ba, 16:57Z 27 December 2026); deploy verified (check_published_site 11,086 of 11,086); the follow-up reply on #1467 posted at 17:29:48Z (issuecomment-8126249820), to be recorded with PR 1475's records. The drawing follow-up is think-6efc; the smaller packing found by the regularization is think-vaoh (T-533, PR 1475)."
resolution: null
duplicate_of: null
---
Triage (stage 1) of jlevy/squares#1467 (ender-bailey, opened 2026-12-26T19:45:15Z; closed by its author at 21:15:56Z and reopened at 22:36:55Z), by lane-t-1227 under think-sy2r (coord-1225), intake pass of 27 December 2026.

Claim, as stated and not yet checked: 72 unit squares fit in a square of side 89995628635800467964949993500516855554773/10^40, printed upward as 8.999562863581, below the 9 x 9 grid that the case record holds in both upper lanes (n-072.md, conjectured_optimum: integer). An upper bound only; no optimality claim. Certificate: ender-bailey/square-packing-results, folder n072 (n072.cert.json: rational centres and t = tan(angle/2); n072_witness.yaml: the same packing as a rational corners Witness/v2), first committed at 7780952924a220e965e23cc7fabf70193699a4f8 (2026-12-26T19:08:33Z), MIT. Comment 8105166119 (22:40:34Z) adds a Lean 4 proof, Packings.N072.packs, that 72 unit squares fit in side 8999562863581/10^12 (the 12-place ceiling), folder lean at 50b18cdae2e1aac9221c0ec362d213eafeb172c5 (22:04:46Z), kernel only, no native_decide, standard axioms, Sq26.Packs after Michael Lingzhi Li (MIT).

Credit as stated: "Ender Bailey using Claude Opus 5.6"; the packing was made by shrinking Joost de Winter's packing of 90 (JoostdeWinter/square-packing n90, MIT; T-338, jazivxt improved and refined by de Winter), which improves jazivxt's T-303, built from a crop of de Winter's 157 (T-293). AI use as stated: Claude Opus 5.6 did the search, the checks and the text, in a project of Ender Bailey; de Winter's search for the 90 used GPT-6.1 Sol Max and Claude Fable 5.2 (the issue's words).

Mapping: a new upper-bound entry at 72 (stage 1 table, first row); the Lean proof a formalization of the same bound at its ceiling, queued as its own import. 72 = 9^2 - 9, so if it stands it shows s(k^2 - k) < k at k = 9 and answers the upper-side target of open question Q-013. No other open report states an upper bound at 72.

This bead is the import bead and the answer bead.

## Notes

2026-12-27 02:36Z (lane-t-1227, under think-sy2r): stages 1, 2, 4 (replay) and 3 done on branch lane-t-1227 (not pushed): bc5de29c7d (triage, retention, replay), 2a556b6a6e (#1440 read, think-52j2), ae21137787 (registration of T-532, separable and holdable).

Stage 1: #1467 entered at triage done (read_through 2026-12-26T22:40:34Z), results n72-upper-bound (register T-532) and n72-lean-statement (queued, think-u0z9); intake label added at 02:17:51Z; no case label exists for 72. Watch: ender-bailey/square-packing-results read through e4e32a3 for think-h7gv.
Stage 2: packet packing/resources/web/bailey-1467-n72-upper-2026-12-26/ (pin 50b18cdae2e1, 10 files and 207,611 bytes retained, 3 pinned), key [Bailey issue 1467 n72 2026-12-26], census --reconcile (4 spans unresolved), tests/test_contributor_occurrences.py and test_bound_citations.py 147 passed.
Stage 4 (replay, not review): replay/r1467_replay.py, about 8 s wall: both maintained exact routes (GMP) accept, 2,556 pairs, wall 0, least gap about 6.76e-41, gross controls refused; 11/11 sharp-control rows as expected; source witness accepted and equal as point sets; r1318_exact.py (frozen digest 41bc8cff...5e03) valid on the pin form. Receipts in receipts/.
Stage 3: T-532 at V3/C3, S3 drafted, pending adoption; n-072.md unchanged; certificate-citation deferral until think-ej2q. The id follows main's T-531; held branches (think-jpdt, think-md5c) also use T-532, so renumber at merge if either lands first.

Tool gap (not fixed, records-only pass): upper_bound_reports has no adapter for square-packing-certificate/1 and refuses the schemaless corners witness (think-l4w2), so certify, sharp-controls --check, register-plan and the HOUSES rebuild cannot run on this packet.

Owner questions touched, not decided: the credit line (Ender Bailey after de Winter and jazivxt, the model's part in the source's words, as T-460's) resembles the open credit questions on #1450 (think-o9hf) and #1455 (think-yvvo), whose answer may bear on it; whether the 72 is a new arrangement or T-338's 90 with 18 squares removed, the kind question #1455 also raises, is the review's identity measurement (think-ej2q). JoostdeWinter641's comment is read in without deciding the account question of #1365 and #1449. No decision blocks registration at V3/C3 by my reading; the coordinator may hold ae21137787 on the credit question.

Adoption estimate at 72 (not run; the coordinator's decision): gated on an accepted review (think-ej2q) and on think-l4w2's adapter, a code slice of about an hour, then upper_bound_houses.ADOPTED, which is code too, so not a records-only pass. Compute: one re-housed count. Strong generators by the runbook's receipts: Evan Daniel's driver 140 to 220 CPU-s, grid-slack 37 to 110 CPU-s at each of three thresholds (n = 110's 0.5-degree run on 23 December took 33.55 CPU-s), selection seconds to about 4 minutes per each of four views: 5 to 25 CPU-minutes in all, likely the low end at 72 squares, well under the 40 CPU-hour item cap; plus the translation-escape rigidity screen for the new witness, seconds, and the records and fast tiers, a few minutes of wall each. Files, by T-460's adoption (260fb8daed, 65 files with two other results): about 40 to 55 here, among them witnesses/known-best/n-072.yaml (the rational corners witness, about 0.14 MB), frontier/n-072.md (both upper lanes and the rigidity block), frontier/landings.yaml, results.yaml, evidence.yaml, verifiers.yaml and their four generated views, open-questions.yaml (Q-013 at k = 9), atlas/known-best/ default-drawings.json, flip-regularization.json, manifest.json, composite-figure.json, credit-attributions.json, bound-citations.json, translation-escape-screen.json, regularized/index.json, regularized/n-072-regularized.yaml.gz, regularized/rendering/n-072.svg and rendering/n-072.svg, the X049 census files, cases/regularized_drawings/<bead>-<date>/ run receipts, the house-adoption prior-state file, devtools/upper_bound_houses.py and upper_bound_reports.py, tests (test_house_adoption.py and the adapter's), site-changelog.yaml, site-urls.yaml and contributors/occurrences.yaml. Git: well under OR-18's ceilings (the n = 110 witness was 661 changed lines; 72's retained witness is 136 KB).

Significance proposal: S3, as T-303 at 90 was: first packing below the grid at k = 9 of k^2 - k, so Q-013's set narrows from {4, 7, 8, 9} to {4, 7, 8} and the conjectured integer optimum at 72 is beaten; the margin, 4.37e-4, carries to no other count (s(71) <= 8.94407 already), and a shrink of a known 90 is no new technique; no value is settled (8.83300629 <= s(72) <= 8.99956...). S4 could be argued for movement on a named open question; the review lane confirms. News is optional at S3 and not owed; the announcement line is owed with the registration if it merges (rendered to view only: "s(72) ≤ 8.99957 (4.3e-4 below the previous best), new best known (verified): Ender Bailey after Joost de Winter and jazivxt https://squaremath.org/results.html#t-532", 179 of 280 characters).

Draft acknowledgement (check_requests --draft 1467, rendered at 02:36Z in a worktree of origin/main with this branch's records copied in; re-render from main after the merge, since T-532 is provisional):
Where this request stands in the record on `main`.

**What is registered.**

- s(72) ≤ 8.999562863581, rounded up at 12 places, by an exact rational packing of side 89995628635800467964949993500516855554773/10^40 (n072/n072.cert.json, with the same packing as Witness/v2 in n072/n072_witness.yaml), below the side 9 of the plain grid, made by shrinking Joost de Winter's packing of 90 squares, which improves jazivxt's (T-303), and stated as an upper bound and not as optimal:
  - T-532, confirmed at V3/C3: re-verified here by an independent implementation (sqpack.verify, run by each case's verify_exact module and the packing-witness command, devtools.check_rational_witness_independent). On the frontier it is pending adoption: better than its case records hold, and not yet taken into them.

**Not registered.**

- A Lean 4 proof, Packings.N072.packs, that 72 unit squares fit in a square of side 8999562863581/10^12, checked in Lean's kernel with only the axioms propext, Classical.choice and Quot.sound, without native_decide or sorry, against Michael Lingzhi Li's definition Sq26.Packs (MIT): Retained and not built here. A formal proof of the same bound at its 12-place ceiling would be evidence for that bound rather than a result of its own; its build check is queued (think-u0z9).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md), [`packing/frontier/n-072.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/n-072.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_

Nothing posted.

2026-12-27 06:05Z (coord-1225, reviews C1 and D4 of pull request 1469): the 02:36Z note is superseded on one point. The packet now carries receipts/exact-certification.json.xz and acquisition/claims.json (a5e80891aa), so certify, check, check-claims and register-plan run on it. For the adoption's pull request: add those two paths to T-532's artifacts, as T-460 names its maintained receipt and register-plan derives both (D4). The receipt's label bailey-1467-exact-certification-v1 is kept; it is the only one of 142 not ending in -exact-replay-v1, and nothing keys on the suffix (D5, declined).

2026-12-27 (lane-y-1227, think-307l): adopted T-532 as the house at 72 and regularized it, on branch lane-y-1227 from f5c2735521. Local commits only: not pushed, no PR.

Commits, oldest first: 02531a7abc adopt (T-532 as the house at 72, and its regularized view); 4deaacc9d7 records (D4: exact-certification receipt and claim record); 07f7decca6 records (adopted at 72; Q-013 records k = 9 as settled); 08c4150304 fix (grid first counts, workbench grid fills, gate profile text); 24c3811b49 contributors (Bailey's finder span joins the occurrence census, identity review pending); 9b2f486779 fix (poster credit counts, atlas source split, CI sparse checkout); c9f8c9a0e6 release record; 3e21f322b0 release: re-pin DATA_REVISION to 07f7decc. 68 files changed, 15 of them added.

Adoption. 72 moved from select_houses.PENDING_ADOPTION to upper_bound_houses.ADOPTED (packet bailey-1467-n72-upper-2026-12-26; LATER_PASSES 2026-12-27). adopt_houses gained RESULTS["T-532"] and CREDITS[72], found_by Ender Bailey. The credit line stays as registered, and the kind question (a new arrangement, or T-338's 90 with 18 removed) stays the owner's. The dry run named 72 alone. The write produced:
- n-072.md's upper lanes at 89995628635800467964949993500516855554773/10^40;
- the coverage override;
- the prior-state archive house-adoption-prior-state-2026-12-27.json.xz;
- removal of T-532's citation deferral. I applied this by hand as a 13-line removal, because the writer reformatted the rest of the file; the result is semantically equal to its output.
72 is in HAND_MARKED. Its staged, Open and packing paragraphs were rewritten by hand. The Open paragraph's lower end on main was stale at 8.76 and is now T-440's 8.83300629. The AI statement quotes the issue's paragraph verbatim.

Regularization. 72 is regularized. Grid-slack ran at 0.5, 1 and 5 degrees (3.7 CPU-s) and regularize_evand run took 9.8 CPU-s, under half a CPU-minute in all. Grid-slack's half-degree view is drawn, admitted at row 10 (1 light, 2 uneven, 0 near-axis; 2 squares moved, at most 0.266). The driver's certified KKT local minimum, 3.684e-14 below the side, is held at row 3 as a register candidate and not admitted; it is left to the coordinator. The run directories have no dot in their names, as at 90 and 110. Receipts are in packing/cases/regularized_drawings/think-307l-2026-12-27/.

D4. receipts/exact-certification.json.xz and acquisition/claims.json are in T-532's artifacts and in the coverage entry. result/t-532.html carries a dated amendment of its identity in site-urls.yaml.

Records. T-532's notes and coverage notes say adopted. Q-013 drops k = 9 from its open set and lists it as proved false by T-532; no significance changed. n-090.md's smallest-k sentence is updated. #1467's request entry has a dated adoption note; a follow-up reply is owed after merge. think-u0z9 stays queued. Bailey was added to poster-credits.yaml, which the audit requires. The retained posters are not redrawn; row 9 trails them.

Release. check_release_impact names the four papers on nine inputs. I ran compare_paper_renders --baseline 738ae7d8c2 at 07f7decca6, at 08c4150304 and at 9b2f486779, swapping in main's copies of every changed non-test file, one paper at a time. All four papers were byte-identical across the three renders each time. The no-public-change record is 2026-12-27-lane-y-1227-adopt-1467-t532.yaml. There is no site-changelog entry, since neither the registration nor the adoption precedent had one. git status was clean after each run. The re-pin is last; release_pin --check passes.

Checks at 3e21f322b0:
- Passed:
  - packing-validate --records: 54 of 112 steps, the whole tier.
  - default_drawings --check, and --check-state against main: 0 owed, 0 pending.
  - flip_regularization --check, adopt_houses --check (82 cases) and poster_credits --check.
  - check_release_impact and release_pin --check.
  - The directly affected tests, and the five non-shard steps that failed under load (basedpyright, n17 kernel verifier, site table layout, workbench browser behavior, basin atlas), each rerun alone.
- check_frontend fails here only because Playwright's pinned build 1234 is not installed. It passes with PLAYWRIGHT_BROWSERS_PATH aliasing 1243.
- The four quick-lane shards, rerun with --jobs 4 under load, have three left:
  - two process-group reaping tests (test_fixed_core_packet and test_fixed_core_packet_calibration). Both fail on this container, whose PID 1 is not an init; their code is unchanged from f5c2735521.
  - a site_atlas_follow timing failure that passes alone (32 passed).
  - the per-test wall ceiling under load.
- Hosted CI is the gate for these.

Left for the coordinator: push and open the PR after PR 1471 merges; the follow-up reply on #1467; the evand row-3 candidate at 72 (option D, think-b0w5); the found_by kind question for the owner.
