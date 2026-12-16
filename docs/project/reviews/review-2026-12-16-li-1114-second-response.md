# Michael Lingzhi Li’s Answers of 16 December on $s(26)$ (#1114): Response Read

**Date:** 2026-12-16 UTC. **Subject:** the author’s comment of 2026-12-16T08:00:30Z on
issue [#1114](https://github.com/jlevy/squares/issues/1114), by Michael Lingzhi Li
(Harvard Business School).
It answers the four questions this project put to him on 11 December, after its
[re-review](review-2026-12-11-li-1114-response.md) of his response on
$s(26) = U = (7+3\sqrt2)/2$, and it points at the source
[MichaelLLi/packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares)
at commit `c0386a1`.

**Reviewed at:** `main` at `22987ee03e`, where $s(26) > 1113/200$ is registered as T-391
at `V3/C3` and the four claims of the issue as T-384 at `V0/C1`, and the source at
`c0386a19549645024580b548ab305ab6f6d91363`, its head.
Two commits separate it from the tag `h1-trees-2026-12-11` (`249c2d99`) that the
re-review read: 57 files added, 11 changed, none removed.
No engine, checker, lemma, data table or Lean source differs.

**Reviewer:** Claude (Anthropic), an AI reviewer, review lane r1114b of the intake pass
of 16 December 2026 (bead `think-h94p`). It read the two earlier reviews from `main` and
did not write them. This is a response read, not a blind stage 4 review: nothing was
frozen before the source was read, and it replays no board and builds no Lean file.
Its programs and what they printed are in
[`packing/resources/web/li-1114-second-response-read-2026-12-16/`](../../../packing/resources/web/li-1114-second-response-read-2026-12-16/README.md).
It is not a human oversight record.
The author states that the source and both builds are the work of Claude models; this
reviewer is a model of the same family, and no procedure here removes that limit (F8).
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**All four questions are answered, and what the repository can show for each answer
checks out.** Three are settled.
The second is answered with a no and a new build, and whether that build is enough is
this project’s owner’s decision, as is your question about the rule.

| Question of 11 December | Your answer | Checked here |
| --- | --- | --- |
| 1. From which commit were the Lean facts and the final file built? | from working folders; the sources are those of `24beace` and every later commit | **verified by digest:** the receipt’s seven source digests hold at `24beace` and at each of the eight later commits, and at none of the 18 before |
| 2. Can one recorded run compile the whole closure on one machine, with its log? | no: a new build from a fresh clone, on two machines | **the record counted, nothing built:** every count and digest comparison your comment gives follows from your tables; two statements have no line in them |
| 3. Has any h1 tree been regenerated since the response? | 13 of the 177, at least one for each of the eight cases | **verified in part by regeneration:** six more files, drawn by seed from those you did not run, regenerate here with the published digests |
| 4. Is the 15.1 CPU-hour figure CPU time or summed wall time? | summed wall time of single-threaded processes | **verified by reading:** seven documents and the board script now say so and quote the 8.7 CPU-hours measured here |

- **Six h1 trees regenerated on a third machine.** With your driver and engine, engine
  only, six files of four cases came out byte for byte as published (192,036,567 bytes,
  761 CPU-seconds). None is among your 13. That makes 19 of the 177 files written again
  by someone, and it shows that `open_case/h1_options.csv` works on rows you had not
  tried ([Answer 3](#answer-3-regenerated-trees-of-agent-h1)).
- **The December build, as recorded, is consistent with every earlier table.** The
  tables it is compared with are the ones this project pinned by digest on 11 December,
  before the build began ([Answer 2](#answer-2-the-build-of-12-to-14-december)).
- **Two things I would ask you to add to the record.** The note on memory mappings
  describes several failing compilations of the index on the node, and the attempt table
  has one. The compilation of `TreeFacts.C_8_10_13_17_g0` under its earlier module name
  has no line at all. Neither changes an outcome.
- **Your question** about the last two files is put to the owner below, unanswered.
  I cannot answer it, and nothing in this read should be taken as a hint either way.

## Scope and Protocol

**What was read.** On `main`: both earlier reviews, the 1114 entry of
[`result-requests.yaml`](../../../packing/campaign/result-requests.yaml), T-391 and
T-384, the watch rows of the source, and the packet of 11 December.
From GitHub: the thread of the issue, as data.
From the source at the head: those of the 68 files added or changed by the two new
commits that the answers rest on, and the earlier tables they are compared with.
Not read: the addendum of `docs/LEAN_FACTS.md`, the command log of the h1 regeneration,
`scripts/make_h1_options.py` and most of the cluster’s scripts.

**The source as untrusted material.** The repository was cloned without a checkout into
an empty directory and read with `git show`. My programs live in another directory and
run under the project’s Python 3.14 with `-I`. The comment and the repository were read
as data; no instruction in either was followed.

| Program of the source | What it does | Run here |
| --- | --- | --- |
| `endgame/engine_f1.cpp` | float search: reads one input file, writes a proof tree to the path the input names, prints a result line | read in full; built with `g++ -O2 -std=c++17` 13.3.0, bit-identical to the binary of 11 December (`7999d8b9…031a90`); six runs |
| `open_case/h1_tree.py` with `endgame/run_rounds.py` and `run_hyp.py` | writes the engine’s input in a temporary file, starts the engine, appends one record | read in full; six runs with `--nocheck --keep`, which stops after the engine |
| `open_case/h1_certify.py`, `e1check2`, `checker_f1`, `leafcheck.py`, every script under `records/recorded_build_2026-12-12/` and `records/h1_regeneration_2026-12-11/` | the other driver, the checkers, the scripts of the two recorded runs | not run; the scripts of the two runs were read where a count or a reason depended on them |

The six runs started from outside the source, under `env -i` with `PATH=/usr/bin:/bin`
and a private temporary directory, inside `unshare -n` (no network), with no credential
in reach. Nothing else of the source ran.

**No Lean.** This host has no Lean toolchain, and the compiled facts (about 84 GB) are
not published, so no part of either build could be repeated here.

**Cost.** 0.21 CPU-hours for the six engine runs and seconds for the rest.
The item stands at about 29 of the owner’s 40 CPU-hours, as before.

**Licence.** MIT (`LICENSE`, copyright 2026 Michael Lingzhi Li).
The packet retains no file of the source, only the digests of the 68 files.

## Custody

| Check | Result |
| --- | --- |
| Head | the clone’s head is `c0386a19549645024580b548ab305ab6f6d91363`; `249c2d99`, `00d2fe1a` and `62c2534d` are ancestors |
| The two new commits | `86b161f0` (13 December, 02:34:18Z): the measure of the replay costs, the source commit, the h1 regeneration. `c0386a19` (14 December, 07:36:08Z): the record of the second build |
| Against the tag | of its 1,834 files, 11 changed, none removed; 57 added, 1,891 now. The two programs among the 11, `scripts/rebuild_lean_facts.py` and `scripts/reproduce_board.sh`, change in help text and comments only |
| The pinned checker | `independent_check/e1check.cpp` has SHA-256 `9078389d7c1a883d1a14f184f36bbea6605392993d8b0b9d87628dfb18b629e8`, the pin of `V-li-e1check` |
| The tables compared against | `facts_master.tsv`, `tree_facts.tsv`, `fact_records.tsv`, `data/lean_certificates_28107_5000.csv`, `recheck/trees_e1check2.csv`, the h1 digest list, the November receipt and its log have the digests this project recorded for the tag on 11 December |

## Answer 1: The Commit of the Sources

**Asked:** “From which commit were the Lean facts and the final file built?
The receipt names none.”

**Answered:** the facts and the final file were built from working folders, not from a
checkout; their sources are those of commit `24beace` and of every later commit, where
the seven source digests of the receipt first hold.
`lean/verification/SOURCE_COMMIT.md` gives four checks.

**Checked here**, with my own program over the 27 commits of the history, not the
author’s commands:

- **The seven digests.** All seven hold at `24beacef` (27 November, 09:22:20 -0500) and
  at each of the eight later commits.
  At each of the 18 earlier commits at least two fail: `lean/Final/S26.lean` and
  `lean/L0Index/L0ex.lean`, the two generated files that grew with the facts.
  The final log’s last line gives 09:19:41, three minutes before that commit.
- **`lean/` since then.** From `24beacef` to the head the folder gains seven files under
  `lean/verification/` and changes in nothing else.
- **The checker sources.** `fact_records.tsv` has 445 modules with three distinct
  strings of frozen sources, naming 17 files with one digest each.
  All 17, and the six sources of the exclusion facts listed in
  `lean_facts/FinalInterface.md`, have those digests at `24beacef`, at the tag and at
  the head. The 19 distinct files hold from `943fd1ef` (26 November) on, so also at the
  filing pin `62c2534d`: only the two generated files tie the build to `24beacef`.

**What a digest match is.** It shows that the repository holds, from `24beacef` on, the
sources that the producer’s records name.
It does not show what was on the cluster; the receipt and the fact records stay the
producer’s account. The framework `Sq26Lean/` and the index modules other than `L0ex`
have no digest in the November records, which the note says itself.

**Status: settled.** The gap the re-review named under build pins is closed as far as a
repository can close it, and the receipt of the December build names the tag and the
commit `249c2d99` with a clean checkout.

## Answer 2: The Build of 12 to 14 December

**Asked:** “Can one recorded run compile the whole closure on one machine, with its
log?”

**Answered:** no.
The whole closure was built again from a fresh clone at the tag, on two
machines. One Linux cluster node regenerated all 13,704 exclusion certificates and the
384 trees of f1 and f2 and compiled all 14,149 fact modules and the 138 index pieces.
The index `L0Index.L0ex` and `Final/S26.lean` were compiled on a Windows PC, because
their import closure needs about 70,000 memory mappings in one process and the node
allows 65,530. The PC used compiled facts it held from November, each admitted by
SHA-256 against the new run’s record.

**Checked here** by counting `records/recorded_build_2026-12-12/` against the source’s
own earlier tables. I built nothing.

| What the comment says | My count of the record |
| --- | --- |
| all 13,704 exclusion certificates regenerated with the recorded digests | 13,704 tasks, the case set of the fact table and of the certificate table; certificate digest equal to both tables in 13,704 |
| 14,148 of 14,149 compiled facts have the recorded digests | exclusion facts: `.olean` digest equal to `facts_master.tsv` in 13,704 of 13,704. Tree modules: the 445 modules of `tree_facts.tsv`, equal in 444. The other is `TreeFacts.C_8_10_13_17_g0` |
| every module compiled | `lean` exit code 0 and no output for 13,704, 445 and 138 modules |
| the 384 trees of f1 and f2 | 384 certificate names with 218 distinct digests, every one in the tree table (200 of f1, 18 of f2) |
| every attempt is in the record | 14,729 lines for 14,726 tasks on one host hash, from 12 December 02:12:41Z to 14 December 02:53:49Z. Three tasks have a second attempt, each with its reason in the run’s scripts. The index has one line: exit code 1 after nine seconds |
| the PC’s files admitted by SHA-256 | 14,287 inputs (13,704, 394, 51 and 138), the module set of the node’s run; digest equal to the node’s in 14,287, one of them after `pc/relocate.py` |
| the output is that of 27 November, with the same 14,116 axioms and no `sorryAx` | the new log has 14,119 lines and the SHA-256 of the receipt; they equal the first 14,119 lines of the November log, whose last line was its wrapper’s. 14,116 distinct axiom names: three standard, 13,704 `Classes_master`, 51 `TreeClass`, 358 `TreeFacts`. No `sorry`, error or warning. The 13,704 are the cases of the run’s exclusion tasks, and every `native_decide` axiom belongs to a module among the PC’s inputs |

By the record the node spent 2,204 processor-hours.

**Which certificates the tree facts read.** By my parse of `fact_records.tsv`, the 445
tree-fact modules read 541 certificate names with 351 distinct digests: the 384
regenerated in this run, 133 stored files of h1, and 24 names of h1 whose digest is that
of a stored file. So the Lean route reads 133 of the 177 files of the release.
The tree table lists more accepted trees than that: 37 rows of f1 and 53 of h1, in six
side cases, have a digest that no Lean fact reads.
For case (10,12,13,19), for example, the facts read 40 of f1’s 77 trees and one of h1’s
32\. I did not determine whether the checker route needs the others or holds them as
alternatives, and I do not count this as a finding.

**What the record does not show.**

- **That the runs happened as tabulated.** The tables are the producer’s; neither
  machine is authenticated, and no compiled file is public.
  The README of the record says the same.
- **That the rules preceded the run.** `RUN_RULES.md` and `PC_STAGE_RULES.md` state that
  they were written before the steps they govern.
  Both first appear in `c0386a19`, committed three minutes after the final file
  compiled. The repository cannot show the order.
- **The November digests of the last two files.** The record says the compiled
  `L0Index.L0ex` and `Final.S26` have the SHA-256 of the files of 27 November.
  Neither digest is in the repository before this record.
- **Two comparisons the record names as not made.** Mathlib’s compiled files on the PC
  were not compared with the node’s, and the 137 project modules of the two machines
  were not compared. The facts were therefore compiled against one build of the checker
  modules and the final file read another, equal in source by digest.

**Two statements without a line in the record.**

- **“The one attempt of the index on the node failed.”** The attempt table has one line
  for it. `MAP_COUNT_NOTE.md` reports mapping counts sampled “during three failing runs”,
  a system-call trace of a failure, and failures under six allocator settings.
  The node compiled the index more than once, and the diagnostic runs are not attempt
  lines, although the run’s rules record every attempt of every task.
  All of them failed, so no outcome depends on it.
- **“The same source compiled on the node under the earlier name gave the recorded
  digest.”** This explains the one differing digest of 14,149. The task has one attempt
  in the table, the one whose digest differs; the compilation under the earlier name is
  not recorded. The recorded support comes from the other side: the PC’s November file,
  with its stored addresses moved, has the digest of the node’s file.

**Status: answered, not settled.** The answer to the question as asked is no.
What exists now is a second build of every module below the index, on one node, from a
named commit, with a line per attempt, and a second compilation of the last two files on
another machine.

## Answer 3: Regenerated Trees of Agent h1

**Asked:** “Has any h1 tree been regenerated since the response?”

**Answered:** thirteen of the 177, at least one for each of the eight cases, all with
the stored digest and accepted by both checkers.
`open_case/REGENERATE_H1.md` gives the procedure and `open_case/h1_options.csv` the
options of all 177.

**The author’s record, counted.** `records/h1_regeneration_2026-12-11/results.tsv` has
13 rows and two controls.
The 13 are distinct files of all eight cases; each regenerated digest equals the
published list; `e1check2` and `checker_f1` accept each; 446,524,683 bytes, 55
containment leaves, 3.70 CPU-hours.
The runs started between 20:22 on 11 December and 00:55 on 12 December by the PC’s
clock, which is after the response of 16:45Z whether that clock is local or UTC. The
options table has 177 rows with the files and digests of the published list: 154 written
by `h1_tree.py` and 23 by `h1_certify.py`, eight of those with `engine_h1`.

**Regenerated here.** The rule was written before any run: among the 143 files that
`h1_tree.py` wrote with `engine_f1` and that the author did not regenerate, order by the
SHA-256 of `r1114c|<published digest>` and take the first six.
For each, the driver ran with the arguments of the table and stopped after the engine.
My program then wrote the header from the problem file, hashed header and tree, and
deleted the tree.

| File | Case | Nodes | Bytes | Digest equal to the published one | CPU-seconds |
| --- | --- | ---: | ---: | --- | ---: |
| `c10_13_16_19_h1B_n6_sel2_1_pB2.cert` | (10,13,16,19) | 5 | 19,612,482 | yes | 20 |
| `c10_13_14_16_h1B_n6_sel1_1_pB2.cert` | (10,13,14,16) | 5 | 19,388,799 | yes | 21 |
| `c7_10_16_19_h1A_n6_sel3_1.cert` | (7,10,16,19) | 13 | 27,998,361 | yes | 68 |
| `c10_13_14_16_h1A_n6_sel2_1_pA.cert` | (10,13,14,16) | 3 | 20,031,357 | yes | 25 |
| `c7_10_16_19_h1A_n6_sel2_2_qHL.cert` | (7,10,16,19) | 173 | 62,829,950 | yes | 396 |
| `c7_15_16_19_h1A_by_sel2_2_qz2a.cert` | (7,15,16,19) | 5 | 42,175,618 | yes | 230 |

Six of six, with the node counts of the table.
The published digests are those this project computed on 11 December from the downloaded
release archives (`out/h1-release-digests.txt` of that packet), so the six certificates
written here are byte for byte the files of the release, which were not downloaded
again. All six are read by a Lean fact.
One of them, `…sel2_2_qHL.cert`, is among the 33 files `e1check2` accepted here on 11
December; the other five were then read for their digests only.

**What this is and is not.** It is a regeneration with the producer’s driver and engine,
on a machine and compiler that are not his, of files he had not tried.
It is not a check of the trees: neither checker ran here, and the digest says only that
a check of the published file is a check of this one.
It does not reach the 23 files of `h1_certify.py`, of which the author regenerated two,
nor the seven files whose options come from a record without a digest.

**Status: settled for the question.** The re-review’s remark that the release assets
were the only copy of h1’s trees no longer holds for 19 files, and nothing suggests the
other 158 behave differently.
They have not been run.

## Answer 4: The 15.1 Hours

**Asked:** “Is the 15.1 CPU-hour figure CPU time or summed wall time?”

**Answered:** summed wall time of single-threaded processes on loaded machines.

**Checked here by reading.** `docs/REPLAY.md`, `claims.yaml`, `REVIEW_GUIDE.md`,
`STATUS.md`, `RELEASE_CHECKLIST.md`, `docs/ISSUE_FINAL.md`, the response document of 11
December and `scripts/reproduce_board.sh` now give every replay cost in hours of summed
wall time, say that the records time processes by the wall clock, and quote this
project’s 8.7 CPU-hours for board 1113/200. I did not recompute the sums from the record
archives.

**Status: settled, with a consequence for this record.** The re-review divided its 8.7
CPU-hours by the recorded 15.1 and used the ratio, 57 percent, to project the other
boards on this host: about 47 CPU-hours for the main board, and 8.6 and 22 for boards
279/50 and 28/5. The two numbers were in different measures, so the ratio is not a speed
ratio and those three projections have no basis.
The true costs here are unknown until a pilot measures them.
The record’s own entries that quote “15.1 CPU-hours” are listed under
[Record Edits Owed](#record-edits-owed).

## The Review by Another Model Family

The comment adds that one review by a model of another family, GPT-6.2 Astra, is in
`REVIEW_ASTRA.md`, and that it did not replay the production runs.
That file has been in the source since 26 November, before the issue was filed.
It reviews commit `26d87829`, where by its own account the Lean theorem still took the
facts of 10,804 exclusion cases and 41 tree cases as hypotheses.
The
[review of 2 December](review-2026-12-02-li-1114-n26.md#comparison-with-the-earlier-review)
compares itself with it.
Nothing about it is new, and F8 stands as the comment says.

## What Each Answer Settles

| Earlier point | Before | Now |
| --- | --- | --- |
| F3, build pins: the receipt names no commit | open | **closed** by digest: `24beace` and later; the December receipt names `249c2d99` |
| F3, execution completeness: a log of the final file alone, facts tabulated, receipt written two weeks later | open, the owner’s question 4 | **still the owner’s question.** New: every fact module and index piece compiled again on one node with a line per attempt, 14,148 of 14,149 digests equal. Unchanged: two machines; the producer’s own account; nothing built here |
| F1, what stays: no h1 tree was ever regenerated | stands | **settled for 19 files:** 13 by the author, six here; 158 not run |
| Question 4 to the author: the measure of 15.1 | open | **closed:** summed wall time; three projections of the re-review lose their basis |
| F8: one model family | stands | **stands** |
| The boards of side 279/50, 28/5 and 28107/5000 | not replayed here | **not replayed here** |

## Bearing on the Record

This lane changes no rung and no registry record.

**T-391, $s(26) > 1113/200$.** Nothing in the answers bears on its evidence class.
Its evidence is the replay here of 11 December with `e1check.cpp` at the pinned digest,
and that file, the case table of the board and the engine are unchanged at the head.
T-391’s text quotes the 8.7 CPU-hours measured here and not the author’s figure, so
answer 4 touches none of its words.

**T-384, the exact value.** By the rule quoted in the
[re-review](review-2026-12-11-li-1114-response.md#the-rules-read), `C` stays at `C1`
until a complete confirming run of the main board exists, and none does.
For `V` the route through a producer build is the one the answers concern.
Of the audit’s five points, build pins are now met, and recoverability is firmer by 19
regenerated files. Execution completeness is the point the owner has to judge, on the
facts of [Answer 2](#answer-2-the-build-of-12-to-14-december).
The rule also asks for a retained `build_receipt` and `axioms_receipt`, explicit
coverage, a scoped `proof` with an `audit_record`, and a dated `external_review`. None
of the December record is retained in this repository yet.

## Questions for the Owner

1. **The author’s question.** “Does this build count as a complete producer build under
   your rule, or does the rule require that the last two files be compiled on the same
   machine as the facts?”
   It is question 4 of the re-review with new facts.
   The precedents are the same two: T-154, admitted on a clean build of the whole
   closure, and T-060, which stayed reported because its summaries did not resolve which
   modules a resumed run had compiled.
   Here the modules are resolved, one line each, and the machines are two.
2. **If it can count, what is retained and audited first?** The receipt, the final log,
   the attempt table and the table of the PC’s inputs are MIT-licensed and small.
   Does the pin move to `c0386a19`?
3. **Is anything to be built here before an admission?** Compiling the last two files
   needs the compiled facts, which are not published.
   Compiling the facts cost 2,204 processor-hours by the record, against a cap of 40.
4. **Is a rebuild on Linux with a raised `vm.max_map_count` to be asked of the author**,
   which would make the build one machine’s, or is the present record what the decision
   is taken on?
5. **The replay route.** With the projections gone, is a measured pilot of the main
   board wanted before any budget is set?
   About 11 of the item’s 40 CPU-hours remain.
6. **A reviewer of another model family**, question 7 of the re-review, is unchanged.
7. **Who answers the author, and when.** His question is open on the issue.

## Questions for the Author

1. Were the diagnostic compilations of `L0Index/L0ex.lean` on the node, and the
   compilation of `TreeFacts.C_8_10_13_17_g0` under its earlier module name, recorded
   anywhere? If so, could their lines join the attempt table?
2. Are the SHA-256 digests of the November `L0Index.L0ex.olean` and `Final.S26.olean` in
   any file that predates 12 December?
3. Is my reading right that the Lean tree facts read 133 of the 177 stored files of h1,
   and that the other 44, with 37 trees of f1 for case (10,12,13,19), belong to the
   checker route alone?

## Record Edits Owed

None was made here. The triage lane of this pass edits
[`result-requests.yaml`](../../../packing/campaign/result-requests.yaml) and
`intake-watch.yaml` in pull request 1283, open when this review was written.
In the 1114 entry it moves `read_through` to `2026-12-16T08:00:30Z`, records the
author’s question as an ask in state `queued` and appends a note that reports the
comment as stated, with nothing checked.
It also adds the watch row of the source at `c0386a19549645024580b548ab305ab6f6d91363`.
Once it has merged, these stay owed:

- **A note in the 1114 entry for this review.** What was checked and what was not, with
  a link to this file; and the summary, which stops at the re-review of 11 December.
- **“15.1 CPU-hours” in that entry.** The claim of `review-response-2026-12-11` and the
  second ask quote the three lower boards’ costs as CPU-hours.
  They are hours of summed wall time by the author’s correction.
- **A note on the watch row**, which says nothing was checked or run by its read: the
  digests and the six regenerated trees of this review are in the packet.
- **T-384**, by the records lane and only after the owner’s decision: its `next_rung`
  speaks of one two-stage build and does not know of the second.
- **A reply on the issue**, which the coordinator posts.

## What Did Not Go to Plan

- **Not a blind read.** My programs were written after I had read the records they
  count. They compare digests and count lines.
- **The pick of the six files** was fixed in `q3_pick.py` before any engine ran, but
  after I had read which 13 the author regenerated; the rule excludes those on purpose.
- **Two of my programs stopped on their first run**, on a column name and on a record
  field without a certificate, and were corrected.
  Neither had printed a result.
- **The trees were deleted after hashing**, so `e1check2` could not be run on them
  afterwards.
- **The release assets and the author’s repository through the GitHub API** were not
  fetched. The clone sufficed, and the digests of the release are those of 11 December.

## What I Ran

| Run | Printed | CPU |
| --- | --- | ---: |
| `q1_sources.py`: the receipt’s digests over 27 commits; the checker sources | all seven from `24beacef` on, none before; 17 and 6 files equal at three commits; 19 from `943fd1ef` on | seconds |
| `q2_build.py`: the build record against the earlier tables | the counts of [Answer 2](#answer-2-the-build-of-12-to-14-december) | seconds |
| `q2_trees.py`: the certificates the tree facts read | 541 names: 384 regenerated, 133 stored, 24 linked | seconds |
| `q3_records.py`: the author’s regeneration record | 13 of 13 digests equal, eight cases | seconds |
| `q3_pick.py`, then `q3_run.py` six times | six of six digests equal | 761 s |

## The Record at $n = 26$

On `main` at `22987ee03e` the case is open.
The verified upper bound is $U$ exactly; the verified lower bound is $1113/200$ (T-391,
`V3/C3`, reproduced with the producer’s code); T-384 carries the four claims as
reported, at `V0/C1`. This read leaves all of it as it is.

## Reproduction

The packet’s
[README](../../../packing/resources/web/li-1114-second-response-read-2026-12-16/README.md)
gives the commands in order, from a clone of the source at `c0386a19`, and what each
printed.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
