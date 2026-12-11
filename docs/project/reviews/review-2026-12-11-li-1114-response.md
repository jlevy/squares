# Michael Lingzhi Li’s Response on $s(26)$ (#1114) and a Replay of Board 1113/200: Stage 4 Re-Review

**Date:** 2026-12-11 UTC. **Subject:** the author’s response of 11 December 2026 to this
project’s [review of 2 December](review-2026-12-02-li-1114-n26.md) of the four claims of
issue [#1114](https://github.com/jlevy/squares/issues/1114), by Michael Lingzhi Li
(Harvard Business School): $s(26) = U = (7+3\sqrt2)/2$ and the strict lower bounds
$s(26) > 28/5$, $> 279/50$ and $> 1113/200$. The response is the comment of
2026-12-11T16:45:40Z on the issue and the source
[MichaelLLi/packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares)
at `249c2d99` (tag `h1-trees-2026-12-11`) with the release of that tag.
The review also attempts to corroborate the last claim, $s(26) > 1113/200$, by a replay
of its board.

**Reviewed at:** `main` at `58d0e57703`, where the claims are registered as T-384 at
`V0/C1`, and the source at `249c2d997b7611b0a71c18b5749911c8e713a864`. Between the tag
the first review read (`00d2fe1a`) and this head no engine, checker, lemma or data table
changes: ten documents change and 562 files are added.

**Reviewer:** Claude (Anthropic), an AI reviewer, the stage 4 re-review lane r1114b of
the intake pass of 11 December 2026 (bead `think-qc5k`), prompted separately from the
lane that records the comment.
It froze its plan before fetching the response’s material and its checkers before
opening any program of the source, and keeps both with the receipts in
[`packing/resources/web/li-1114-response-review-2026-12-11/`](../../../packing/resources/web/li-1114-response-review-2026-12-11/README.md).
It reuses, unchanged and verified by digest, seven clean-room programs that lane r1114
wrote for the first review before it opened the source’s code.
It is not a human oversight record.
The author states that the source and this response were written by Claude models under
his direction; this reviewer and lane r1114 are models of the same family.
No procedure here removes that limit (F8). Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**The response supplies what the review asked for, and board 1113/200 replays in full.**
Six findings are closed, one is answered by records that this review read and counted
but did not rebuild, and one is a limit that stays.

- **Board 1113/200, every case.** All 13,755 exclusion certificates were regenerated
  here with your engine at the recorded level.
  Every one has the SHA-256 of your case table, and your `e1check`, built here from the
  source whose digest this record pins, accepts every one for the unowned set my driver
  names, with the marks used disjoint from it: 8.7 CPU-hours.
  A tally program frozen before I opened your code finds one counted case for each of
  the 13,755 orbits. Five of those cases are counted from a second run: a fault of my own
  driver, not of your programs, spoiled their first one, and the tally of the first pass
  as written is incomplete by those five
  ([B1](#b1-every-certificate-with-the-producers-code)). The two other finite premises
  of that board were decided by programs of this project: the mark property (exact
  branch and bound, 1,161,848 cells) and the case list.
- **The same board, a clean-room sample.** The checker lane r1114 wrote from your
  specification decided 756 cases from the start of a seeded order (5.5 percent of the
  board, the first 742 without a gap): all 756 accepted, with your counts of cuts by
  reason in every one.
  It is a sample and is called one.
- **F1, the trees of agent h1: closed.** The two archives have the published digests;
  the 177 files unpack with the 177 digests of your tree table, and they are every file
  of h1 that the 51 side cases use.
  `e1check2` accepted the 33 files it was given here, and the clean-room checker decided
  four of them, one each of four cases (all accepted, with the leaf domains of the
  published files).
- **F2, problem files and grids: closed.** The 83 files are there; six trees drawn by
  seed regenerate with the recorded digests; every recorded grid rule gives its file’s
  grid exactly.
- **F3, the Lean build: answered by records, not rebuilt here.** The log is what the
  receipt says it is, and the 14,116 axiom names account for every one of the 13,704
  excluded cases and all 51 side cases.
  The build is the producer’s, in two stages on two machines, and the receipt says so.
  Whether this project admits it as a complete producer build is its owner’s decision.
- **F4, F5, F6: closed** by my own counts of your tables and, for F6, by verifying all
  3,666 leaves from the leaf-domain files, 3,102 of them on the 51 side cases.
- **F7: closed for the files.** The checker is unchanged; the specification now says
  what it does, and the new test passes here.
- **F8 stands**, for you and for this review.

What this review did not do: it did not replay the boards of side 28/5, 279/50 or
28107/5000, it rebuilt no Lean fact, and its clean-room checks are samples.
Apart from the fourteen lines that my own driver spoiled, nothing it ran disagrees with
your records. Questions are at the end.

## Scope and Protocol

**What was read before the plan.** On `main`: the review of 2 December, its packet’s
README and freeze lists, the 1114 entry of
[`result-requests.yaml`](../../../packing/campaign/result-requests.yaml), T-384, the
watch read of the source at `249c2d99`, the verifier entry `V-li-e1check`, and the rules
quoted under
[What the Evidence Supports](#what-the-evidence-supports-under-the-records-rules).
From GitHub: the author’s comment, as data.
Not the source, its release, or the response document.

**Freezes.** The plan was frozen at 16:59:56Z and the checkers at 17:00:49Z, both
committed and pushed before the source was cloned.
Four amendments followed: two before the runs they concern, the third during the board
run, on a fault of this lane’s driver, and the fourth during the clean-room sample of
h1’s trees, on the host’s memory limit
([What Did Not Go to Plan](#what-did-not-go-to-plan)). The findings were frozen before
the sections on rungs and the questions for the owner were written.

**Limits.** Thirty CPU-hours for this lane; the first review used about 9 of the owner’s
40 for the item. One engine run 20 minutes, one checker run 30 minutes, with one
exception stated in amendment 2. The session host has four cores.

**The source as untrusted material.** The repository was cloned without a checkout and
extracted with `git archive` into an empty directory; the release archives were
downloaded into another, listed before unpacking (177 regular files under `h1_certs/`,
no absolute path, no `..`), and unpacked into a third.
Every program of the source that ran here was read first, and ran under `env -i` with
`PATH=/usr/bin:/bin`, inside `unshare -n` (no network), started from outside the source
with paths as arguments.
None of them opens a socket, reads the environment for credentials, or writes outside
the work folder it is given.

| Program of the source | What it does | Run here |
| --- | --- | --- |
| `exclusion/engine_v1.cpp`, `exclusion_L0/c5/engine_c5v1.cpp`, `engine_c5v3.cpp`, `endgame/engine_f1.cpp` | float search; read one input file, write a proof tree to a path given, print a result line | built with `g++ -O2 -std=c++17` 13.3.0; binaries bit-identical to those of 2 December |
| `independent_check/e1check.cpp`, `e1check2.cpp` | exact checkers on GMP integers; read a board file and a certificate, print the verdict; `e1check2` also writes a leaf-domain file | built the same way; `e1check.cpp` has the SHA-256 `9078389d…b629e8` that `verifiers.yaml` pins |
| `exclusion/sqlib.py` | builds the angle grid, writes the engine’s input in a work folder, runs the engine as a subprocess, joins tree and header into a certificate | imported by my driver from a copy outside the source |
| `independent_check/gen_f1.py` with `endgame/run_rounds.py`, `run_hyp.py`, `certify.py` | regenerates one tree: runs `engine_f1` and `e1check2` as subprocesses in a work folder, writes one record line | six trees |
| `scripts/rebuild_lean_facts.py --certificates-only`, which imports `scripts/reproduce_exact_value.py` and `exclusion_L0/c5/c5lib.py` | regenerates the certificate a Lean fact was compiled from and compares its digest; writes under `--work` only; with this option `lean` is not started | six cases |
| `tests/board_marks_distinct.py` | reads four board files and `data/boards.json`, prints | once |
| `scripts/reproduce_board.sh`, `reproduce_board.py`, `independent_check/mklist.py`, `e1_run.py` | the author’s replay of a lower board | read, not run: my own driver calls the engine as `e1_run.py` does, so that the unowned set, the order and the tally are mine |

**Licence.** The source is under the MIT licence (`LICENSE`, copyright 2026 Michael
Lingzhi Li).
The packet retains no file of the source, only digests of all 1,834 files of
the head and of the release assets.

## Custody and Digests

| Check | Result |
| --- | --- |
| D1 head and tag | the clone’s head is `249c2d997b7611b0a71c18b5749911c8e713a864`; the annotated tag `h1-trees-2026-12-11` peels to it; `62c2534d` and `00d2fe1a` are ancestors |
| D2 against the tag of the first review | of its 1,272 files, 10 changed, all documents; none removed; 562 added. No engine, checker or data table differs, so the programs replayed here are the reviewed ones |
| D3 the pinned checker | `independent_check/e1check.cpp` has SHA-256 `9078389d7c1a883d1a14f184f36bbea6605392993d8b0b9d87628dfb18b629e8`, the pin of `V-li-e1check` |
| D4 release archives | part 1: 692,791,500 bytes, `a593f769…e7f329`; part 2: 676,213,392 bytes, `f376b9f5…bc78ab`; the digest list `a955129a…ae488e`. All three equal `docs/REPLAY.md`, and the list is byte-equal to `records/h1_tree_certificates_SHA256SUMS.txt` |
| D5 unpacked files | 177 files, 8,494,243,939 bytes; `sha256sum -c` passes 177 of 177; the 177 digests are those of h1’s side-case trees in `recheck/trees_e1check2.csv`, a table unchanged since the tag, and in `recheck/exact_value_tree_tasks.csv` |

The GitHub REST API is closed to the author’s repository in this session, so the
release’s own metadata was not read; the archives came by HTTPS from the release’s
download address and are identified by the digests above.

## The Findings, One by One

Status words, fixed in the plan: **closed** (decided here by a check of my own),
**closed, replayed** (by running the source’s programs), **closed, read**, **partly
closed**, **open**, **stands** (a limit no supply removes), **not attempted**.

| Finding | What the response supplies | How it was checked here | Status |
| --- | --- | --- | --- |
| F1, question 1: h1’s trees unpublished | 177 files as release assets, with digests | D4, D5; my count of the tree table; `e1check2` on 33 files; clean-room checker on 4 | **closed** as to publication; the files checked are a sample |
| F2, question 2: problem files missing | 83 problem files, the drivers, corrected documents | files counted and compared with the one assembled here on 2 December; six trees regenerated; two through the clean-room checker | **closed** |
| Question 3: grids defined nowhere | the generator call and a rule per refined grid | each rule applied to the base grid: 7 of 7 give the file’s grid exactly | **closed** |
| F3, question 4: no build log, facts not rebuildable | log with `#print axioms s26`, receipt, 445 tree-fact sources, a rebuild script | log and receipt read and counted; the script read and run for certificates only; no Lean build | **partly closed, read** |
| F4, question 5: 92 facts from other certificates | a table of the certificate of every fact | my count of the table; the named records looked up; six of the 92 regenerated and checked twice | **closed** |
| F5, question 6: 404 or 408 | 408, with 893 splits, and why 404 | my count of both tables | **closed** |
| F6, question 7: 3,666 leaves; f1’s leaf domains | the 381 leaf-domain files of f1; 3,102 for the side cases | archive digests; every leaf verified by `r1114_leaf.py` | **closed** |
| F7: `e1check` does not test that marks are distinct | a test of the board files; a corrected specification | test read and run; my own comparison repeated | **closed** for the files; the checker is unchanged |
| F8: one model family | nothing, and the response says so | — | **stands** |
| Question 8: a third-party replay | cost figures and a sample of 20 cases | [The Lower Bound](#the-lower-bound-s26--1113200) | answered here for board 1113/200 |

### F1: The Trees of Agent h1

The tree table has 807 trees, all `ACCEPT` in the table: 381 of agent f1, 200 of f2, 226
of h1. The 51 side cases use 631 of them: all 381 of f1, 40 of f2 and 210 of h1. The 210
are in 177 files, and those are the 177 of the release.
Seven side cases rest on h1’s trees alone, (5,13,14,22), (7,10,16,19), (7,14,15,16),
(7,15,16,19), (10,13,14,16), (10,13,16,19) and (13,14,15,16), and (10,12,13,19) uses
them beside f1’s. The eleven files left out hold the sixteen trees of cases (7,14,16,21)
and (8,13,15,16), which the status table lists as excluded cases.
So the statement that every tree the claims use is now public is correct by my count.

**Replayed with the producer’s code.** `e1check2`, built here, on the files in a seeded
order until 1.5 CPU-hours were spent: 33 files of seven of the eight cases, 1.78 GB,
each with the recorded digest, all 33 accepted with the marks used disjoint from the
unowned set, 5,459 CPU-seconds.
The order did not reach a file of case (10,13,14,16).

**Independently re-implemented, a sample.** `r1114_check.py --ext`, under PyPy, on one
file each of four of the eight cases: the first file of at most 30 MB in the same order,
for cases (10,13,16,19), (5,13,14,22), (7,15,16,19) and (13,14,15,16) (amendments 1, 2
and 4).

| File | Size | Clean-room verdict | Counts equal to `e1check2` | Containment leaves | CPU-seconds |
| --- | ---: | --- | --- | ---: | ---: |
| `c10_13_16_19_h1A_n6_sel0_1_pA.cert` | 19.4 MB | `ACCEPT` | yes | 3 | 952 |
| `c5_13_14_22_h1A_n6_sel1_2_qHHH.cert` | 19.6 MB | `ACCEPT` | yes | 1 | 1,120 |
| `c7_15_16_19_h1A_n6_sel3_1.cert` | 29.7 MB | `ACCEPT`, second run | yes | 4 | 2,054 |
| `c13_14_15_16_h1B_n6_sel0_1_pB2.cert` | 19.5 MB | `ACCEPT`, second run | yes | 3 | 1,032 |

Each is accepted for the unowned set of its case with the marks used disjoint from it,
and the counts of cuts by reason, of splits, leaves and grid restrictions are those of
`e1check2`. The leaf domains the clean-room checker derives for the eleven containment
leaves equal, as parsed, those `e1check2` wrote here and those of the published files,
which are among the 3,666 that `r1114_leaf.py` verified
([F6](#f6-and-question-7-leaves-and-f1s-leaf-domains)). For these four trees the chain
from the stored certificate to the verified leaves was therefore checked without the
source’s code.

The first runs of two of the four ended without a verdict, one killed by the host for
memory and one stopped by me; each was run once more, alone
([What Did Not Go to Plan](#what-did-not-go-to-plan)). The sample cost 5,755 CPU-seconds
with those two runs.
The files of the four other cases were not attempted clean-room.

The leaf-domain files `e1check2` wrote here for all 33 files equal the published ones in
every line but the last, which holds the local path of the certificate (283 leaves).

**What stays.** The response says that no record shows an h1 tree was ever regenerated;
every check of them, here too, reads the stored files.
That does not weaken a tree as a proof, since a certificate proves what a sound checker
accepts whoever wrote it, but it means the release assets are the only copy.
The other 144 of the 177 files were read here only for their digests.

### F2 and Question 3: Problem Files and Grids

The head holds 39 problem files of f1 in `endgame/specs/`, 25 of f2 in `trees_f2/specs/`
and 19 of h1 in `open_case/specs/`. `endgame/run_rounds.py` and `run_hyp.py` are
byte-equal to those in `trees_f2/`.

The problem file this project assembled on 2 December for case (10,12,13,18) agrees with
the published one in every field the generator reads for the tree: board, marks, $\rho$,
grid, tiles, roles and the unassigned set.
They differ in seven fields the assembled file left empty (constraints, controls and
loose marks), with which it nevertheless regenerated the recorded digest.

**Grids.** Seventy-seven of the 83 files carry the base grid of 270 bins, digest
`f84b50e5…`, the grid rebuilt here on 2 December from `make_spec.build_grid`. Seven
files record a rule in their field `refined`; one of them cuts no bin.
Applying each rule to the base grid (every bin of a band cut in equal parts) gives the
file’s grid exactly, as fractions and as text, for all seven: the grids of 286, 346,
482, 522, 526 and 542 bins and the uncut one.
The bands of the 346-bin grid are the ones this project found by search on 2 December.

**Regeneration.** The first three trees of f1 and of f2 in the order by SHA-256 of
`r1114b|<recorded digest>` were regenerated with `gen_f1.py`: six of six have the
recorded digest and are accepted by `e1check2` (17.7 to 75.4 MB, 1,249 CPU-seconds).
The two smallest, both of f1, went through the clean-room checker as well, and it
accepts both with `e1check2`’s counts of cuts by reason.

- **Case (5,14,16,17), 19.4 MB,** under CPython and under PyPy (1,343 and 998
  CPU-seconds): the same counts, and leaf-domain files that are byte-equal between the
  two interpreters. Their three leaf domains are those of the file `e1check2` wrote here
  and of the published file.
- **Case (10,12,13,19), a tree on a restricted grid, 17.7 MB,** under CPython (938
  CPU-seconds). It has no containment leaf.

The leaf-domain files `e1check2` wrote here for all six trees equal the published ones
in every line but the last, which holds the local path of the certificate.

### F3 and Question 4: The Lean Build

Read and counted; no Lean fact was built here, as planned.

- **The log.** `lean/verification/final_s26.log.gz` unpacks to 14,120 lines with the
  SHA-256 the receipt gives.
  Lines 1 and 2 print the two statements, `packs_26_iff` and `s26`; the last line
  records exit code 0 after 67 seconds on 27 November.
- **The axioms.** The output of `#print axioms s26` names 14,116 axioms: `propext`,
  `Classical.choice`, `Quot.sound` and 14,113 produced by `native_decide`. There is no
  `sorryAx` and no other name.
- **Coverage, by my count.** Of the 14,113, 13,704 are named `Classes_master.C_*`, and
  their cases are exactly the 13,704 excluded cases of the status table; 51 are named
  `TreeClass.C_*`, exactly the 51 side cases; 358 are group facts `TreeFacts.*`, and
  every side case has at least one.
  The separate index print (`l0axioms.out.gz`) covers the same 13,704.
- **Pins.** The receipt gives Lean 4.36.0 and Mathlib `fc4f59e5…`, and the digests of
  seven sources and two record tables, all equal to the head.
  It names no commit of the repository.
- **Sources.** The 445 tree-fact modules in `lean_facts/sources/trees_L5/` are exactly
  the 445 modules of `tree_facts.tsv`. The exclusion facts have no stored source; the
  script writes each from its certificate.
- **The script.** `scripts/rebuild_lean_facts.py` was read, and run here with
  `--certificates-only` on the six cases of F4: six of six certificates have the digest
  of the fact table. The author’s own test output reports two facts rebuilt on his PC
  with the recorded `.olean` digests; with the two rebuilt here on 2 December that is
  four facts on two machines other than the cluster.

**What the records are not.** The retained log is of one compilation, of the final file
alone, which imports 14,149 fact modules compiled earlier on another machine and
operating system.
Their builds are recorded as a table per module (digest of the compiled
file, time, host), not as logs.
The receipt was written on 11 December for a build of 27 November, and says of itself
that it is the producer’s account and “not a clean single-machine build”.
The response also notes that the compiled checker module `SqClass` differs between the
two systems. None of this is hidden; all of it bears on whether the build counts as
complete under this record’s rule, which is the owner’s question 4 below.

### F4 and Question 5: The Certificate of Every Lean Fact

`data/lean_certificates_28107_5000.csv` has 13,704 rows, one per excluded case.
Its case-table digests equal `data/cases_28107_5000.csv` in every row; its Lean
certificate and `.olean` digests equal the last line per case of `facts_master.tsv` in
every row.
The two certificates are the same in 13,612 rows and differ in 92: 86 from the
c5 manifest and 6 from the c1 sweep, as the response says.
Each of the 92 rows names two records of `records/independent_checker_L0.zip`; all 184
exist for the case, say `ACCEPT`, and the 92 that carry a digest carry the table’s.

For the first six of the 92 in the seeded order the certificate the fact was compiled
from was regenerated here: six of six have the recorded digest, and `e1check` accepts
all six. The clean-room checker accepts the same six, with the same counts of cuts by
reason as `e1check` in each (8.3 to 13.3 MB, 2,540 CPU-seconds under CPython).

### F5 and Question 6: 408

The case table has 408 rows with a positive `splits` entry, 893 splits in all, and 570
rows where the entry is empty; the status table’s column gives 404. `README.md`,
`REVIEW_GUIDE.md`, `STATUS.md` and `claims.yaml` now say 408 and 893.

### F6 and Question 7: Leaves and f1’s Leaf Domains

`records/f1_leaf_domains.zip` (SHA-256 `94727e98…`) holds 381 leaf-domain files, each
with the digest of `f1_leaf_domains_digests.csv`, named as f1’s 381 trees.
Eight files of case (7,10,13,17) differ from the originals in one line, a local path, as
the response says.

`r1114_leaf.py`, the leaf verifier of the first review, run on all 807 leaf-domain files
now published: 3,666 of 3,666 containment leaves verified (f1 1,902, f2 668, h1 1,096),
least margin $4.4\times10^{-5}$. On the 631 trees of the 51 side cases that is 3,102 of
3,102; on 2 December 220 of them could not be reached.
The plan also asked for a comparison with the Lean data files where a leaf is in both;
that was dropped (amendment 1).

### F7: Distinct Marks

`e1check.cpp` and `e1check2.cpp` are byte-equal to the tag’s. `docs/SPEC.md`, Section 9,
item 2, now says that the checkers take the marks from the board file and rely on a test
for their distinctness.
`tests/board_marks_distinct.py` passes here: four board files, 30 pairwise distinct
marks each, equal to `data/boards.json`, and its control with a repeated mark is
reported for each. My own comparison, repeated at the head, agrees.
The driver of the board replay makes the same comparison before its first case.

## The Lower Bound $s(26) > 1113/200$

The claim follows from three finite premises by the argument re-derived on 2 December
([Steps 0 to 5](review-2026-12-02-li-1114-n26.md#the-argument-re-derived)), which is not
repeated here: on the board $[0, 1113/200]^2$ with its 30 marks and
$\rho = 99999/200000$, every unit square in the board has a mark within $\rho$ of its
centre in its own norm; 26 squares therefore own 26 distinct marks and leave four
unowned; and for every set of four unowned marks, up to the half turn, no packing
exists.
A lower board has no side cases: every one of its 13,755 cases needs an exclusion
certificate.

| Premise | Program | Level | Result |
| --- | --- | --- | --- |
| P1 mark property | `r1114_marks.py`, frozen version | independently re-implemented, clean-room | `COVERED`: 1,161,848 capture cells, 2,664 infeasible, depth 39, 388 CPU-s. The count equals the run of 2 December, which used the version before its freeze |
| P2 cases | `r1114_cases.py` | independently re-implemented, clean-room | `TABLES_COMPLETE` at the head: 27,405 sets, 13,755 orbits, one accepted row per orbit |
| P3 certificates, all | the source’s `engine_v1` and `e1check`, driven by `r1114b_replay.py`, counted by `r1114b_tally.py` | reproduced with the producer’s code | `BOARD_COMPLETE`: 13,755 of 13,755 orbits counted, every digest equal, no `REJECT`, 8.7 CPU-hours; this is with five spoiled lines of the first pass set aside and their cases run again (amendment 3). On every line of the first pass as written: `BOARD_INCOMPLETE`, 13,750 counted, 5 `REJECT` |
| P3 certificates, sample | `r1114_check.py` on 756 cases from the start of the order | independently re-implemented, clean-room | 756 of 756 `ACCEPT`, marks used disjoint from the unowned set, counts of cuts equal to `e1check`’s in 756; no case undecided; 4.9 CPU-hours of the checker |

### B1: Every Certificate, With the Producer’s Code

The rows of `data/cases_1113_200.csv` were put in the order of the SHA-256 of
`r1114b|1113/200|u1,u2,u3,u4`, fixed in the plan.
For each case my driver regenerated the certificate with the source’s engine at the
level of the record whose digest the case table carries, in one attempt; compared the
SHA-256; ran `e1check` with the board file and the unowned set the driver names;
recorded the verdict line; and deleted the certificate.

A pilot of the first 200 cases cost 441 CPU-seconds, which projected the board at 8.4
CPU-hours, under the plan’s threshold of 20, so the whole board ran, from 17:06Z to
20:16Z, on three cores after the pilot.

| Count | Value |
| --- | ---: |
| cases in the table, orbits | 13,755 |
| first pass: certificate with the case table’s SHA-256, `e1check` `ACCEPT`, marks used disjoint from the unowned set | 13,750 |
| first pass: certificate with another SHA-256, `e1check` `REJECT` | 5 |
| second pass, the five cases alone: SHA-256 equal, `ACCEPT` | 5 |
| cases counted | 13,755 |
| undecided, counted twice, missing | 0 |
| engine level of the record: 0, 1, 2 | 13,709, 40, 6 |
| bytes of certificates regenerated and checked | 50,043,756,363 |
| cuts checked | 1,229,685,242 |
| CPU-hours: engine, `e1check`, both | 1.94, 6.74, 8.67 |

**A fault of my driver, and the second pass.** `r1114b_replay.py` kept the engine’s
proof tree under one fixed name in a work folder named after the part number alone.
From 18:22Z to 18:37Z worker 0 of this run and another run of this lane, the interpreter
condition of [B2](#b2-a-clean-room-sample-of-the-same-board), used the same folder, and
each could overwrite the other’s tree before it was joined to its header.
Five lines of the board run, at positions 5877, 6270, 6360, 6396 and 6714 of the order,
carry a certificate whose SHA-256 is not the case table’s, and `e1check` refused all
five. The fault is this lane’s; the source’s programs did what they were asked.

Amendment 3 was committed at 18:50Z, with the run at about 7,900 cases, and fixed the
rule before the outcome was known: a folder private to each process; the five cases run
once more, alone; the tally reported both ways.

- **Every line of the first pass as written:**
  `BOARD_INCOMPLETE orbits=13755 counted=13750 digest_equal=13750 rejects=5 twice=0 missing=5`.
- **The second pass:** five of five certificates have the case table’s SHA-256, and
  `e1check` accepts each (10 CPU-seconds).
- **The first pass with the five lines set aside, and the second pass:**
  `BOARD_COMPLETE orbits=13755 counted=13755 digest_equal=13755 digest_differs=0 rejects=0 twice=0 missing=0`.
  The five lines are in `out/b1-set-aside.jsonl`. `r1114b_set_aside.py` moves a line
  there only if it is at one of the five positions, its digest differs from the case
  table’s and `e1check` refused it, and it writes nothing if a line it would keep has
  another digest or a verdict other than `ACCEPT`.

The statement that every case of the board replays rests on the third line.
The frozen tally was not changed, and it prints `BOARD_COMPLETE` only if every orbit of
the 13,755, computed by its own enumeration of the 27,405 sets under the board’s
symmetries, has exactly one counted line, no line says `REJECT`, and none is counted
twice.

**Why the other 13,750 lines stand.** A line counts only if its certificate has the
SHA-256 of the case table, and the driver takes the digest from the file the checker
then reads; that file’s name holds the unowned set, and no two processes worked on one
case. So a line with an equal digest reports a check of the certificate of record,
whatever else happened in the folder.
The fault was then reproduced on purpose ([Controls](#controls)).

**One stop.** The session ends a background command after two hours, and it ended the
board run at 19:08:42Z with 8,766 cases written.
The remaining cases were started as a new command at 19:09:10Z; no case was run twice.

The author’s records give 15.1 CPU-hours for this pipeline on this board; here it took
8.7 on the session host.

### B2: A Clean-Room Sample of the Same Board

`r1114_check.py` is the checker lane r1114 wrote from `docs/SPEC.md` before opening the
source’s code; it shares no code with `e1check`. It ran on cases from the start of the
same order, a uniform sample without replacement, under PyPy 3.11.17.

**The interpreter.** The plan allowed a second interpreter only if it gave the results
of CPython 3.14.7 on the source’s 18 test certificates and on the first 20 cases of the
order. It does: the 18 give the expected verdicts under both (`TESTSET_AS_EXPECTED`,
results equal apart from the times), and the 20 cases are accepted under both with
result files that have the same SHA-256 in 20 of 20. CPython took 687 CPU-seconds for
the 20 and PyPy 483. This condition was run twice: its first run shared a folder with
the board run and is kept as spoiled
([What Did Not Go to Plan](#what-did-not-go-to-plan)).

**The sample.** Four workers took the positions below 1,000 of the order in turn, each
with a cap of 5,300 CPU-seconds.
The session ended their command at its two-hour limit, a few minutes before the caps,
with 736 cases written; with the 20 of the interpreter condition that is 756 cases:
every one of the first 742 positions and 14 beyond, up to position 768.

| Count | Value |
| --- | ---: |
| cases | 756 |
| certificate regenerated with the case table’s SHA-256 | 756 |
| `e1check` `ACCEPT` | 756 |
| clean-room checker `ACCEPT`, marks used disjoint from the unowned set | 756 |
| counts of cuts by reason equal between the two checkers | 756 |
| `REJECT`, undecided | 0 |
| engine level 0, 1 | 755, 1 |
| cuts checked by the clean-room checker | 67,010,259 |
| CPU-hours of the clean-room checker; longest case | 4.93; 112 CPU-seconds |

The sample is 5.5 percent of the board.
It would probably miss a fault confined to a few cases, since it contains a given case
with probability 0.055; what it shows is that the two checkers, which share no code,
agree on every certificate both read, down to the count of cuts of each kind.

### What the Replay Is and Is Not

It is a complete replay of every exclusion certificate of board 1113/200 on a third
machine, reproduced with the producer’s code, on certificates that are bit for bit the
ones the producer’s tables record, with the two other finite premises decided by
independent exact programs and a clean-room sample of 5.5 percent beside it.

It is not an independent re-implementation of the certificate check in full: the level
of the complete part is the producer’s code, and an error in `e1check` that the sample
did not meet would be reproduced, not found.
The first review read `e1check.cpp` line by line and found no defect.
It is also not a check of any other board.

## Controls

Stated in the plan before they ran.

| Control | Expected | Result |
| --- | --- | --- |
| K0 baseline: the first two certificates of the order with their own unowned sets | both checkers accept | `ACCEPT` four times |
| K1: each offered with the unowned set of the next case | refused by both | refused four times: `TILES` is not the complement of the unowned set |
| K2: `r1114_mutate.py` on both: 8 forced mutations, 26 probes | every forced mutation refused by both; the two agree on every probe | 8 of 8 refused by both; 26 of 26 agree (8 accepted by both, a bound lowered by one unit that still holds; 18 refused by both at the same step) |
| K3: the first certificate with the board of side 279/50 | refused by both | refused twice: the header’s side differs |
| K4: the tally on the real result lines with one case removed, one `REJECT` put in, one case counted twice | no `BOARD_COMPLETE`, the defect named | as expected, on the 13,755 counted lines: as they are `BOARD_COMPLETE`; one removed, `BOARD_INCOMPLETE` with one missing; one `REJECT`, `BOARD_INCOMPLETE` with one reject; one twice, `BOARD_INCOMPLETE` with one counted twice |
| K5: an h1 tree of case (10,13,16,19) with the unowned set of (10,13,14,16) | refused by `e1check2` and the clean-room checker | refused by both, at the header: `TILES` is not the complement of the unowned set |
| K6: `r1114_leaf.py --selftest` | the catalogue verifies; four controls fail | `SELFTEST_PASS` |
| K7, added by amendment 3: two processes of the first-pass driver in one work folder, on 80 different cases | the symptom of the fault and nothing else: a line either has the case table’s digest and is accepted, or another digest and is refused | 48 with the table’s digest, all accepted; 31 with another digest, all refused; 1 with no certificate; none accepted with another digest, none refused with the table’s |

`r1114_selftest.py` (44 synthetic certificates) gives 44 of 44 under CPython 3.14.7 and
under PyPy 3.11.17, with byte-equal output.

## What Did Not Go to Plan

- **A fault of this lane’s driver spoiled fourteen result lines** (amendment 3, 18:50Z):
  five of the board run, described under
  [B1](#b1-every-certificate-with-the-producers-code), and nine of the first run of the
  interpreter condition, which shared the folder.
  All fourteen carry a certificate with another digest than the case table’s, and both
  checkers refused every one they were given.
  The five cases were run again and the interpreter condition was repeated from the
  start; the spoiled lines are kept in `out/b1-set-aside.jsonl` and `out/spoiled/`. The
  complete tally of the board exists only with the five lines set aside.
- **The host’s memory limit ended one clean-room check of an h1 tree, and I ended
  another** (amendment 4, 21:00Z, before any verdict of that sample was known).
  Four checks had been started together under PyPy beside the four workers of the
  sample; the session’s processes share 13.7 GB. The kernel killed the check of the file
  of case (7,15,16,19) at 164 CPU-seconds; I paused two others and stopped the one of
  case (13,14,15,16) at 432 CPU-seconds to free memory.
  My driver labelled both `UNDECIDED_TIME_LIMIT`, which is wrong: neither reached a
  limit of time, and neither is a verdict.
  Both files were run once more, alone.
  The amendment also ended the sample at four files, so the files of cases (7,10,16,19),
  (10,13,14,16) and (10,12,13,19) were not attempted clean-room.
- **The session stopped the board run once**, at its limit of two hours for a background
  command (19:08:42Z, 8,766 cases written).
  I started the remaining 4,989 cases as a new command 28 seconds later.
  That is a resumption of the cases not yet run, not a second run of any case, and it is
  stated here because the session’s rule is not to restart a stopped command silently.
- **Two queues of smaller runs were started detached from the session’s task control**
  (`chain5.sh`, `interp2.sh`: the h1 sample with `e1check2`, one tree under both
  interpreters, the repeated interpreter condition), before the two-hour rule was known
  to me. `interp2.sh` ran to its end.
  I stopped the script `chain5.sh` at 20:27Z, after its first step and during its
  second: the check it had started ran on to its end, and its remaining steps were
  started under the session’s control, as every later run was.
- **Amendment 1** (17:18Z, before any tree of h1 was checked and before the clean-room
  sample began). It fixed the clean-room sample of the board at the first 1,000 cases,
  below what the plan allowed, to keep the lane well under its budget.
  It changed the clean-room sample of h1’s trees from the first file of each case to the
  first of at most 30 MB, since larger files could not finish within the limit; case
  (7,14,15,16), whose smallest file is 44.5 MB, was therefore not attempted clean-room.
  It dropped the comparison of f1’s leaf domains with the Lean data files, which needs a
  map between frames that this lane did not write.
- **Amendment 2** (17:25Z, before any tree of h1 was checked).
  The source’s recorded times showed that four of the seven chosen files would end at
  the 30-minute limit undecided; for those runs alone the limit was raised to 60
  CPU-minutes.
- **The GitHub API refused the author’s repository** in this session (HTTP 403). The
  clone and the release downloads worked through the session proxy and were not routed
  around anything; the release’s metadata was not read.
- **The wrapper of the tree sample recorded empty fields**, because `gen_f1.py` prints a
  shortened line. The full records are the ones `gen_f1.py` wrote to its own output file;
  `out/f2-sample.json` joins them with the measured CPU time.
- **The clean-room check of the six certificates of F4 cost 0.71 CPU-hours** against the
  half hour the plan allowed for it.
  All six ended; none was cut.
- **A second interpreter gave little.** PyPy runs the clean-room checker about 1.4 times
  as fast as CPython, not the several times hoped for, so a clean-room pass over the
  whole board (about 90 CPU-hours at the sample’s 23.5 seconds a case) stayed out of
  reach. The sample itself ended at 756 cases, not the 1,000 of amendment 1: its CPU cap
  allowed about 790, and the session’s two-hour limit ended the command a few minutes
  before the cap. It was not restarted.
- **Programs written after the checker freeze.** Eleven drivers and readers
  (`r1114b_replay.py` and its first-pass version, `r1114b_check_files.py`,
  `r1114b_controls.py`, `r1114b_tally_controls.py`, `r1114b_set_aside.py`,
  `r1114b_tables.py`, `r1114b_lean_log.py`, `r1114b_grids.py`, `r1114b_summary.py`,
  `r1114b_leafcmp.py`) were written after the source’s programs had been read.
  They start the source’s programs and the frozen checkers and count lines; no verdict
  is theirs. One of them had the fault of amendment 3, and another the wrong label of
  amendment 4.

## Verdict

**The response closes the findings it could close, and the bound $s(26) > 1113/200$ is
confirmed, reproduced with the producer’s code, on every case of its board.**

- **Decided here with independent programs:** the digests of everything the response
  publishes; that the 177 files are the trees the side cases need; the grids; the table
  of F4; the counts of F5; all 3,666 leaves; the mark property and the case list of
  board 1113/200; 756 certificates of that board, all accepted; four stored files of
  h1’s trees, two regenerated trees of f1 and six of the 92 other certificates of F4,
  all accepted.
- **Replayed with the producer’s code:** all 13,755 certificates of board 1113/200; six
  trees of f1 and f2; 33 files of h1’s trees; six of the 92 other certificates of F4.
- **Read, not run:** the Lean build log, the axiom print and the receipt.
- **Not attempted:** the boards of side 28/5, 279/50 and 28107/5000; any Lean build; a
  clean-room check of the other 173 files of h1, of which 29 went through `e1check2` and
  144 were read for their digests only.
- **No defect was found** in what the response supplies, and no run here disagrees with
  a record of the source, the fourteen lines spoiled by this lane’s driver apart.

## What the Evidence Supports Under the Record’s Rules

Written after the findings freeze.
Two sentences above the freeze line were corrected after it, and so differ from the
frozen copy in the packet: on which cores the board ran, and that I stopped one of the
two detached queues myself.
This lane changes no rung and no registry record; what follows is its reading of the
rules, for the owner and the import lane to accept or not.

### The Rules Read

From [epistemics.md](../../../epistemics.md), quoted:

- [Verification](../../../epistemics.md#verification), `V3`: “exact-algebraic,
  interval-certified or proof-assistant-checked evidence of any origin with a
  certificate, replay command and passing replay status”.
- [Confirmation](../../../epistemics.md#confirmation), `C3`: “Confirming-origin
  exact-algebraic, interval-certified or proof-assistant-checked evidence with a
  certificate, replay command and passing replay”, and “A `C3` or higher result must
  also name at least one existing control path.”
- [The Independence Ladder](../../../epistemics.md#the-independence-ladder): “`C3` needs
  one complete replay of every load-bearing part, at any level; a sample, at any level,
  sets no rung”, “A sample at a higher level is stated beside the part, never as its
  level”, and “A sample is never called confirmed.”
- [Which Code Confirmed It](../../../epistemics.md#which-code-confirmed-it): “A premise
  check rides with an entry and never sets its relation: an independent exact preflight
  run before the source’s own checker leaves the replay `same-implementation`”.
- [Reported Formal Proofs and Source Builds](../../../epistemics.md#reported-formal-proofs-and-source-builds):
  “An inspected, retained record of a complete producer build can earn V3 without a
  replay here. … It requires a retained `build_receipt`, `axioms_receipt`, explicit full
  coverage, a scoped `proof` with an `audit_record`, and a qualifying dated
  `external_review` explaining what was inspected.
  The audit must assess the public proof’s recoverability, build pins, execution
  completeness, statement fidelity and trust boundary.
  Conflicting or incomplete source execution records stay reported.”
  And: “samples of finite certificate checks do not establish the complete theorem”; “C
  remains C0 or C1 until a complete confirming run exists”; “a producer’s exact or
  interval run has no such admission and discharges nothing”.
- [result-import.md, stage 3](../../../packing/campaign/result-import.md): “An
  announcement, source scan, private run summary with unresolved build coverage, or
  partial build does not qualify as complete execution.”

### Claim 4, $s(26) > 1113/200$

**What the evidence would support.** Every load-bearing finite part of this claim has
now been executed in full on the confirming side: the mark property and the case list by
independent exact programs, and all 13,755 certificates by a replay here with the
producer’s checker at its pinned digest.
That is the literal predicate of `C3`, at the level *reproduced with the producer’s
code*, coverage full, with a clean-room sample of 756 of 13,755 cases to be stated
beside it and never as its level.
The control paths are the tally’s controls, the mutations and the wrong-set controls of
this packet. Being exact machine evidence with a replay command and a passing replay, it
is also what `V3` names.

One qualification belongs beside it wherever it is recorded.
Five of the 13,755 cases are counted from a second run, made after a fault of this
lane’s driver spoiled their first; the rule that counts a case was not changed, the
second run was fixed by an amendment before it was made, and the tally of the first pass
as written is incomplete by exactly those five (question 2).

The record has a precedent of the same shape.
`E-n027-wlo2-1130-replay` backs T-367 at `V3/C3`: a complete replay here, with the same
`e1check.cpp` at the same digest, of certificates regenerated from recipes and compared
by SHA-256, recorded as `same-implementation`, `replayed-here`, coverage full, with the
replay summary as its certificate.

**What it would not support.**

- The level *independently re-implemented*. Only the sample is at that level.
- Anything for claims 1 to 3. The boards of side 279/50, 28/5 and 28107/5000 were not
  replayed here, and a bound on a smaller board says nothing about a larger one.
- `V4` or `C4`, which need two accepting adversarial reviews by distinct reviewers and a
  human oversight record.
  Both reviews of this item are by one model family.

**What the owner has to decide first** is in questions 1 to 3 below: whether the nested
claim is recorded on its own, whether a replay with five cases from a second pass is the
complete replay the rule asks for, and whether certificates that are regenerated and
pinned by digest, none of them retained, are a certificate in the sense of the two
rungs.

### Claim 1, $s(26) = (7+3\sqrt2)/2$

Nothing here confirms claim 1 beyond the first review: no complete run of its board
exists on the confirming side, so by the rule `C` stays at `C1`.

For `V`, the first review read claim 1 as `V2` while h1’s trees were unpublished, since
part of the proof was not publicly recoverable.
That obstacle is gone: every certificate the claim uses now either regenerates from the
repository or downloads from the release with a pinned digest, and the problem files,
grid rules and tree-fact sources are public.

Two routes to `V3` then exist, and neither is settled by this review.

- **The producer’s Lean build, admitted as a source build.** Measured against the rule’s
  five points:
  - *Recoverability:* met since this response, as above.
  - *Build pins:* Lean 4.36.0, the Mathlib revision and the digests of seven sources and
    two record tables are given and equal the head; no commit of the repository is
    named.
  - *Statement fidelity:* the first review read the definitions and the two final
    statements and found that they say what the problem says.
  - *Coverage:* explicit and full by my count of the axiom print: 13,704 excluded cases
    and 51 side cases, each by name.
  - *Trust boundary:* stated by the receipt: 14,113 axioms of `native_decide`, so the
    Lean compiler and native execution are trusted beside the kernel.
  - *Execution completeness:* the open point.
    The retained log records the compilation of the final file alone, in 67 seconds,
    against 14,149 fact modules compiled earlier on a cluster and copied; their builds
    are tabulated per module with the digest of each compiled file, not logged, and the
    receipt was written two weeks after the build.
    The receipt calls this “not a clean single-machine build”.

  The record’s two precedents, both in the
  [admission audit of 15 October](review-2026-10-15-fitzharding-n17-source-build-admission.md),
  bracket this case. T-154 was admitted on a receipt of a clean build of the whole
  closure. T-060 stayed reported because the retained summaries did not resolve which
  modules a private, resumed run had compiled.
  Here the run was resumed and spread over two machines, as with T-060, but the records
  do resolve the modules: every fact is named in the axiom print and has a digest in a
  published table, and four exclusion facts have been rebuilt elsewhere with equal
  digests, two of them by this project.
  Whether that is a “complete producer build” or a “partial build” in the rule’s words
  is question 4.

- **A complete replay of the main board here.** The source’s records give about 82
  CPU-hours (52.8 for the excluded cases, 29.4 for the trees).
  Board 1113/200 took 57 percent of its recorded time on this host, which would put the
  main board near 47 CPU-hours: above what is left of this item’s cap of 40, of which
  the two reviews have used about 29.

### One Model Family

The source’s programs, its specifications, its response, the first review’s clean-room
programs and this review are all the work of Claude models.
The ladder’s wording applies: two programs written by sessions of one family can share a
misreading that neither the level nor the coverage reveals.
Whatever is recorded from this review should carry that after its level.

## Questions for the Owner

1. **Is claim 4 recorded on its own?** T-384 is one optimality claim with three nested
   bounds in its text. A complete replay now exists for the bound $1113/200 = 5.565$
   alone, which is above the record’s verified lower bound $5.55540001$ (T-375). Whether
   that becomes a lower-bound result of its own, evidence on T-384, or nothing until a
   larger board is replayed is a question of the report-order rule and of how nested
   claims of one issue are recorded.
2. **Is the board replay complete as it stands?** Of its 13,755 cases, 13,750 are
   counted from the first pass and five from a second, after this lane’s driver let two
   of its own processes share a work folder.
   The first pass as written tallies `BOARD_INCOMPLETE`; with the five spoiled lines set
   aside and the second pass it tallies `BOARD_COMPLETE`. If a single clean pass is
   wanted, it costs about 8.7 CPU-hours with the corrected driver.
3. **Does a regenerated certificate, pinned by digest, count as the certificate?** None
   of the 13,755 certificates is retained (50.0 GB in all).
   What is retained is one line per case with the digest and the checker’s verdict line,
   the tally, and the commands.
   `E-n027-wlo2-1130-replay` was recorded on that footing for T-367.
4. **Is the producer’s Lean build a complete producer build under the rule?** The facts
   are in [F3](#f3-and-question-4-the-lean-build) and above.
   If it is admitted, claim 1 could reach `V3` with `C1`; if not, it stays reported
   until a clean build or a replay here exists.
5. **Should the pin move to `249c2d99`, and are the release assets retained?** The
   source is MIT-licensed.
   The two archives are 1.37 GB; this packet keeps their digests and the digests of the
   177 files, not the files (OR-18).
6. **Are the other boards wanted, and in what order?** By the source’s records the
   independent pipeline costs 14.9 CPU-hours for 279/50 and 39.1 for 28/5; at this
   host’s ratio that is about 8.6 and 22 CPU-hours.
   Each larger board implies the smaller bounds, so a replay of 28/5 would make the two
   below it redundant, and only the main board with its 51 side cases bears on claim 1.
7. **Is a reviewer of another model family wanted** before any rung above `C3`, as the
   review of T-367 had?
   F8 cannot be closed from inside this family.

## Questions for the Author

1. From which commit of the repository were the fact modules and the final file built?
   The receipt names the toolchain, the Mathlib revision and seven source digests, but
   no commit.
2. Are the build outputs of the fact modules on the cluster kept, beyond the tables of
   digests and times? Could one recorded run compile the whole closure of
   `Final/S26.lean` on one machine, with its log and the digests of the compiled files?
   That is the difference between the build as recorded and the clean build this
   project’s rule has admitted before.
3. Has any tree of agent h1 been regenerated since the response, now that `open_case/`
   holds the problem files and grid scripts?
   A regenerated tree with the stored digest would show that the release assets are not
   the only route to them.
4. Your records give 15.1 CPU-hours for the independent pipeline of board 1113/200; it
   took 8.7 here. Is the recorded figure CPU time or wall time summed over processes on a
   loaded machine?

## What I Ran

CPU times are user plus system seconds of the child processes on the session host (four
cores), measured per case by the drivers.

| Run | Printed | CPU |
| --- | --- | ---: |
| Mark property of board 1113/200, `r1114_marks.py` | `COVERED captured=1161848 infeasible=2664 depth=39` | 388 s |
| Case tables, `r1114_cases.py` | `TABLES_COMPLETE` | seconds |
| Board, first pass: pilot, main run, resumption | as written `BOARD_INCOMPLETE orbits=13755 counted=13750 rejects=5 missing=5` | 8.74 h with the driver |
| Board, second pass of the five cases | 5 of 5 with the table’s digest, `ACCEPT` | 10 s |
| Board, tally with the five lines set aside | `BOARD_COMPLETE orbits=13755 counted=13755 digest_equal=13755 rejects=0 twice=0 missing=0` | seconds |
| Clean-room sample of the board, four workers | 736 of 736 `ACCEPT`; 756 with the 20 of the row below | 5.24 h |
| Interpreter condition: 18 test certificates and the first 20 cases under two interpreters, its spoiled first run, two smoke runs | `TESTSET_AS_EXPECTED` twice; 20 of 20 `ACCEPT` twice, results equal | 0.81 h |
| Controls K1 to K3 | `CONTROLS_AS_EXPECTED rows=39 forced=8 probes=26` | 379 s |
| Control K4 | `TALLY_CONTROLS_AS_EXPECTED` | seconds |
| Control K5 | refused by both checkers | 3 s |
| Control K7, the fault reproduced | 48 accepted with the table’s digest, 31 refused with another, 1 without a certificate | 125 s |
| F2: six trees regenerated with `gen_f1.py` | 6 digests equal, 6 `ACCEPT` by `e1check2` | 1,249 s |
| F2: two of them through the clean-room checker, one under two interpreters | `ACCEPT` three times | 3,279 s |
| F4: six certificates regenerated, `e1check` and the clean-room checker | 6 digests equal, 6 and 6 `ACCEPT` | 2,607 s for the checkers; the regeneration was not timed |
| F1: `e1check2` on 33 of h1’s files | 33 `ACCEPT` | 5,459 s |
| F1: the clean-room checker on four of h1’s files, with the two runs that ended early | 4 `ACCEPT` | 5,755 s |
| F6: `r1114_leaf.py` on 807 leaf-domain files | `ALL_CHECKED_LEAVES_VERIFIED`, 3,666 of 3,666 | not timed; minutes |
| Tables, Lean log, grids, the source’s test of the marks | the counts in `out/` | seconds |

The timed runs sum to 20.1 CPU-hours; with the few that were not timed, about 20.3
CPU-hours for this lane, against its limit of 30. With the first review’s 9 that is
about 29 of the owner’s 40 for the item.

## The Record at $n = 26$

On `main` at `58d0e57703`: the case is open.
The verified upper bound is $U$ exactly (`E-gobel-offcentre-upper`); the verified lower
bound is $555540001/100000000$ (T-375, `V3/C3`); T-384 carries the four claims as
reported, at `V0/C1`, with the first review as its external review.
Its `next_rung` asks for the publication of h1’s trees and the problem files and for a
complete board replay.
The first is now done for every tree the claims use (177 files of 188; the other eleven
belong to two excluded cases), and the second is done for the smallest of the four
boards. Updating T-384 is the records lane’s and the owner’s work.

Since this review began, `main` (at `65a84eff61`) records the author’s comment and its
two asks under the entry of issue 1114 in
[`result-requests.yaml`](../../../packing/campaign/result-requests.yaml), with the
import queued under bead `think-qc5k`. That record says that nothing of the response was
fetched, run or checked in making it; this review is where it was.

## Reproduction

The packet’s
[README](../../../packing/resources/web/li-1114-response-review-2026-12-11/README.md)
gives the commands in order, from a clone of the source at `249c2d99` and the two
release archives, and what each printed.
The freezes verify with `sha256sum -c` from the packet’s directory:
`frozen/plan-frozen-digest.txt`, `frozen/checker-frozen-digests.txt` and
`frozen/findings-frozen-digests.txt`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
