# Plan for the Review of the Author's Response on Issue 1114, Frozen Before the Response Material Was Fetched

Lane r1114b, bead `think-qc5k`, 2026-12-11. A stage 4 re-review: the author's response
of 11 December 2026 to this project's review of 2 December 2026 of
[jlevy/squares#1114](https://github.com/jlevy/squares/issues/1114) (Michael Lingzhi Li,
$s(26) = (7+3\sqrt2)/2$ with the lower bounds $28/5$, $279/50$ and $1113/200$;
registered as T-384 at `V0/C1`), and an attempt to corroborate the lower bound
$s(26) \ge 1113/200$.

## What Was Read Before This Plan

On `main` at `58d0e57703`, and nothing of the response's material:

- the review of 2 December (`docs/project/reviews/review-2026-12-02-li-1114-n26.md`),
  its packet's README, freeze lists, `out/sample-summary.json`, the first lines of
  `out/sample-1113_200-w1.jsonl`, and of its programs `r1114_sample.py` and
  `r1114_order.py` (this project's own drivers, written by lane r1114);
- the 1114 entry of `packing/campaign/result-requests.yaml`, T-384 in
  `packing/frontier/results.yaml`, the watch read of
  `MichaelLLi/packing-26-unit-squares` at `249c2d99` in
  `packing/campaign/intake-watch.yaml`, the verifier entry `V-li-e1check` in
  `packing/frontier/verifiers.yaml`, beads `think-qc5k` and `think-ie0h`;
- `epistemics.md`, Verification, Reported Formal Proofs and Source Builds, Confirmation,
  Which Code Confirmed It, The Independence Record, The Independence Ladder; and
  `result-import.md` stage 3 on source builds;
- the author's comment of 2026-12-11T16:45:40Z on the issue, through the REST API, as
  data (`issue-1114-comments-2026-12-11.json`, SHA-256 `58e12109db91…`).

Not fetched or opened: the source repository at any commit, its release assets, the
response document `docs/RESPONSE_TRACKER_REVIEW_2026-12-02.md`, any program of the
source. This lane's session has never read `e1check.cpp`, `e1check2.cpp` or an engine
of the source; lane r1114 did on 2 December, after its own checker freeze.

One run before this freeze, on this project's own files only: `r1114_selftest.py` under
CPython 3.14.7 and under PyPy 3.11.17 (44 of 44 each, output files byte-equal), to
learn whether a second interpreter is at hand.

## Limits

- **CPU: 30 CPU-hours for this lane.** The owner's cap is 40 per item; the review of 2
  December records about 9. Accounting: user plus system seconds of every child process
  (`os.times` deltas per case, written with each result line), plus the foreground runs
  by `time`. The lane stops and reports before 30.
- **Per computation:** one engine run 20 minutes, one `e1check` or `e1check2` run 30
  minutes, one run of the clean-room checker on one certificate 30 minutes; a case that
  hits a limit is recorded undecided and not retried.
- **Disk:** free space is checked before any download; the release archives (1.37 GB,
  8.49 GB unpacked by the comment) are unpacked only if at least 25 GB stay free, and
  are deleted at the end. Regenerated certificates are deleted case by case.
- **The source is untrusted.** Clone without checkout into a fresh directory; files
  extracted with `git archive` into another fresh directory. Every program of the
  source is read before it runs, and the review states what it does (files, network,
  subprocesses). It runs under `env -i` with a minimal `PATH`, inside `unshare -n` (no
  network), from outside the clone, with no credential in the environment. A program
  that does more than compute and read or write its own data is not run.
- **No decision that is the owner's.** No rung change, no edit to register, frontier,
  claims, witnesses, results or `result-requests.yaml`.

## Budget, Declared Before Any Cost Is Measured

| Part | CPU-hours |
| --- | ---: |
| B1: board 1113/200 with the source's engines and `e1check` | 16 |
| B2: the clean-room checker on a prefix of the same order | 5 |
| F1: the trees of agent h1 (`e1check2` 1.5, clean-room 2.5) | 4 |
| F2: regeneration sample of f1 and f2 trees | 1.5 |
| F4: sample of the 92 other certificates | 0.5 |
| mark property, cases, leaves, controls, builds | 1 |
| reserve | 2 |

**The pilot decides B1's scope.** The first 200 cases of the order below are run first
with the source's pipeline. If their cost projects the whole board at 20 CPU-hours or
less, the whole board runs, and B2 takes what the budget then leaves above the reserve
(at least 2 CPU-hours). If it projects more, B1 runs as a prefix of the order within 14
CPU-hours and B2 within 5; the result is then a uniform random sample and is called
that.

## The Order (Seed Frozen Here)

The rows of `data/cases_1113_200.csv` are ordered by the SHA-256 of the ASCII string
`r1114b|1113/200|u1,u2,u3,u4`, ascending. Every part that takes a subset of the board
takes a prefix of this order, so that wherever a run stops, what is done is a uniform
random sample without replacement. Four workers take the positions congruent to 0, 1, 2
and 3 modulo 4; a stopped run is reported as the longest complete prefix plus the
further cases done.

For trees and for the 92 certificates of F4 the order is by the SHA-256 of
`r1114b|<recorded certificate digest>`.

## Part A: The Findings, and What Closes Each

Status words: **closed** (decided here by a check of my own), **closed, replayed** (by
running the source's programs), **closed, read** (by reading what the response
supplies), **partly closed**, **open**, **stands** (a limit no supply removes), **not
attempted**.

**Custody and digests (D1 to D5), before anything else.**

- D1: the head is `249c2d997b7611b0a71c18b5749911c8e713a864` and the tag
  `h1-trees-2026-12-11` peels to it; `62c2534d` and `00d2fe1a` are its ancestors.
- D2: every file in the packet list `source-files-tag-00d2fe1.sha256` of 2 December is
  compared with the head; the changed and removed files are listed. No engine, checker
  or data table of board 1113/200 may differ, or the replay is of other programs than
  the reviewed ones and says so.
- D3: `independent_check/e1check.cpp` at the head has the SHA-256
  `9078389d7c1a883d1a14f184f36bbea6605392993d8b0b9d87628dfb18b629e8` that
  `verifiers.yaml` pins for `V-li-e1check`.
- D4: the release's archives have the digests the release and the repository publish.
- D5: the unpacked tree files have the digests of the head's digest list and of
  `recheck/trees_e1check2.csv` as it stood at `00d2fe1a`.

**F1, question 1 (h1's trees).** Closed if D4 and D5 hold for 177 files; the 177 are
every tree of agent h1 that the table assigns to one of the 51 side cases (counted here
from the table at the tag, which also tests the statement about the 11 files left out);
and checkers run on them: `e1check2` on the files in the order above until 1.5
CPU-hours are spent, and `r1114_check.py --ext` with `r1114_leaf.py` on the first tree
in the order of each of the eight cases the review named, until 2.5 CPU-hours are
spent. For a tree the clean-room checker decides, its derived leaf domain is compared
with the published one. If the assets cannot be downloaded, F1 is read only and says
so.

**F2, questions 2 and 3 (problem files, grids).** Closed if the 83 problem files are in
the tree; the problem file this project assembled on 2 December for case (10,12,13,18)
agrees with the published one in every field the generator reads; each refined grid
named in `docs/REPLAY.md` rebuilds from the stated rule with its recorded digest; and a
sample regenerates: the first three trees of f1 and the first three of f2 in the order
above, each regenerated with the source's generator, compared by digest with the table
at the tag, and run through `e1check2`; the two smallest of the six also through
`r1114_check.py --ext`.

**F3, question 4 (Lean build).** Read against the rule for producer builds. Checked by
my own count where countable: that the retained log is the log of a build of
`Final/S26.lean` and ends in success; that the output of `#print axioms s26` holds
`propext`, `Classical.choice`, `Quot.sound` and 14,113 further axioms, none of them
`sorryAx`; whether those names account for every one of the 13,704 excluded cases and
every tree fact of the 51 side cases (explicit full coverage); whether the receipt
names the commit, toolchain, Mathlib revision, machine, command and date, and agrees
with the fact tables' digests; whether the build is one execution or an assembly of
many. `scripts/rebuild_lean_facts.py` is read. No Lean fact is rebuilt here: the
toolchain and Mathlib would cost more than the budget's remainder allows, and two facts
were rebuilt on 2 December. Status at best *closed, read*.

**F4, question 5 (92 facts from other certificates).** Closed if the new table has one
row per excluded case, its digests equal those of `facts_master.tsv`, and exactly 92
differ from the case table. The statement that `e1check` accepted both is tested on the
first six of the 92 in the order above: the other certificate regenerated from the
release, its digest compared, `e1check` and `r1114_check.py` run on it.

**F5, question 6 (404 or 408).** Closed if the case table gives 408 rows with a split
and 893 splits by my own count and the head's documents say 408.

**F6, question 7 (f1's leaf domains).** Closed if the archive has the digest its table
gives, holds 381 files, and `r1114_leaf.py` verifies every leaf of them; the leaves of
the 51 side cases then number 3,102, all verified by that program across the three
agents; and where a leaf is also in the Lean data files the two domains are equal.

**F7 (marks distinct).** The test is read, then run; my own comparison of the four
board files with `data/boards.json` is repeated. The finding was about the checker, so
the status says whether the checker or only the files are now tested.

**F8 (one model family).** Stands; the review says so of itself.

**Question 8 (a third-party replay).** Answered by Part B.

## Part B: The Lower Bound $s(26) \ge 1113/200$

The claim follows from three finite premises and the argument re-derived on 2 December
(Steps 0 to 5 of that review, not repeated): the mark property on the board of side
1113/200, the list of 13,755 cases, and an accepted exclusion certificate for every
case.

- **P1, mark property.** `r1114_marks.py`, the frozen version, on board 1113/200. On 2
  December this board was decided with the version before the freeze only (amendment 2
  of that plan); this run closes that.
- **P2, cases.** `r1114_cases.py` on the head's data.
- **P3, certificates, with the producer's code (B1).** Per case, in the order above:
  regenerate the certificate with the source's engine at the recorded level, one
  attempt; compare its SHA-256 with `certificate_sha256` of the case table, which the
  record pins through the digest of the table at `00d2fe1a`; run `e1check` with the
  board file and the unowned set given by my driver; record verdict, counts, the used
  marks and CPU time; delete the certificate. A case counts when `e1check` prints
  `ACCEPT` for that unowned set with the used marks disjoint from it. A case with an
  accepted certificate of another digest counts and is listed apart. Cases not
  regenerated at the first attempt are listed; a second pass with the source's
  documented fallback is run only inside the budget and is labelled.
- **P3, clean-room (B2).** `r1114_check.py` as frozen on 2 December (SHA-256
  `932d0c03…`), on a prefix of the same order, under CPython 3.14.7. PyPy 3.11.17 may
  be used to lengthen the prefix if it gives byte-equal result files on the first 20
  certificates and on the 18 test certificates of the source; every verdict names its
  interpreter. Compared with `e1check` per case: verdict and the counts by reason.
- **Tally.** `r1114b_tally.py` (frozen with this plan's checker freeze) reads the
  result lines and the orbit list computed by `r1114_cases.py`, and prints
  `BOARD_COMPLETE` only if every one of the 13,755 orbits has exactly one counted case;
  otherwise it prints the counts and what is missing.

**What a complete B1 would be:** a complete replay of every exclusion certificate of
the board, reproduced with the producer's code (`same-implementation`), with an
independent exact preflight of the two other premises and a clean-room sample beside
it. **What it would not be:** an independent re-implementation of the certificate
check in full; the level of P3 stays the producer's code, and the sample is a sample.

## Controls, Stated Before They Run

| Control | Expected |
| --- | --- |
| K1: two certificates of the order, each offered with the unowned set of the next case | refused by `e1check` and by `r1114_check.py` |
| K2: `r1114_mutate.py` (frozen 2 December) on the first two certificates of the order | every forced mutation refused by both checkers |
| K3: a certificate of board 1113/200 offered with the board file of 279/50 | refused by both |
| K4: the tally on a result file with one case removed, one `REJECT` put in, one case counted twice | no `BOARD_COMPLETE`, the defect named |
| K5: one h1 tree offered with another case's unowned set | refused by `e1check2` and by `r1114_check.py --ext` |
| K6: `r1114_leaf.py --selftest` | catalogue verified, four controls fail |

## Programs

Reused unchanged from the packet of 2 December, verified against
`frozen/checker-frozen-digests.txt` of that packet before use: `r1114_check.py`,
`r1114_leaf.py`, `r1114_marks.py`, `r1114_cases.py`, `r1114_mutate.py`,
`r1114_selftest.py`, `r1114_testset.py`. They were written by lane r1114 from the
source's specifications before that lane opened any program of the source; this lane
changes none of them and the review says that they are reused.

New, frozen before any program of the source is opened by this lane: `r1114b_tally.py`
and `r1114b_order.py`. Drivers written after that freeze call the source's generator
side and its checkers and decide nothing; a regenerated certificate counts by its
digest and by the checkers' verdicts.

## What Will Not Be Decided

The rungs of T-384; whether a certificate regenerated by a published deterministic
program and pinned by digest stands for a retained file; whether the producer's Lean
build is admitted as a source build; how four nested claims are recorded. The review
states what the evidence would and would not support under the rules read above and
lists the questions.

## Disclosure

The author states that the source was written by Claude models under his direction.
This reviewer, and lane r1114 whose programs are reused, are models of the same family.
