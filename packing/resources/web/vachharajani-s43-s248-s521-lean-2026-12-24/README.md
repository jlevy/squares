# Vachharajani’s Lean Proofs of s(43) = 7, s(248) = 16 and s(521) = 23, Pinned 2026-12-24

This packet retains release `v1.5.1` of
[pj-mathematician/square-packing-proofs](https://github.com/pj-mathematician/square-packing-proofs),
three Lean 4 theorems by Poojan Vachharajani, each resting on the three standard axioms
and on `native_decide` evaluations that trust Lean’s compiler:

- `SqPack.T2.N43Join.isOptimal_43 : SqPack.IsOptimal 43 7` in `s43/`, 269 evaluations;
- `H248c0.isOptimal_248 : SqPack.IsOptimal 248 16` in `s248/`, 6,145 evaluations;
- `Astra521.isOptimal_521 : SqPack.IsOptimal 521 23` in `s521/`, 1,537 evaluations.

Its Frontier key is **[Vachharajani s43 s248 s521 Lean 2026-12-24]**. The author asked
for registration in [jlevy/squares#1444](https://github.com/jlevy/squares/issues/1444);
bead `think-6r7x` owns the import.
The record registers $s(43) = 7$ as `T-530` and $s(248) = 16$ as `T-531`, both at
`V0`/`C0`, as reported. $s(521) = 23$ is retained here and not registered: Tessera
reported that value first in [#1405](https://github.com/jlevy/squares/issues/1405),
which is itself unregistered, and its order and kind wait on the owner (`think-6r7x`).
The claims below are stated as the source states them; nothing here has built the
proofs, and no review has read them.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/pj-mathematician/square-packing-proofs> |
| Revision | [`f086496c8a744ba3d31d08ccfaab34cf351f7640`](https://github.com/pj-mathematician/square-packing-proofs/tree/f086496c8a744ba3d31d08ccfaab34cf351f7640), tree `9a8b3954de67c659f1b53bf389f569018aba764e`, “v1.5.1: s(43) = 7, s(248) = 16 and s(521) = 23 in Lean”, the commit the tag `v1.5.1` (tag object `02c2768f9f3a356f59ab99e5ca0a662ca39f993e`) names and the one the issue pins |
| Committed | 2026-12-24T21:30:00Z, by Poojan Vachharajani, one commit past `3f9048c` |
| Head when retrieved | `980c674917ade2f718cd2294c0753ab3517909c8` (2026-12-24T22:56:58Z, “update zenodo doi”), which changes one line of `README.md`, the DOI badge, to `10.5281/zenodo.25615335`, the DOI the issue gives; nothing in the three folders |
| Retrieved | 2026-12-25T07:46Z: a clone without blobs and a sparse checkout of the tag, the root files and `s43/`, `s248/` and `s521/`; `git ls-remote` at 07:50Z gave the same tag and head |
| Licence | Apache-2.0, `LICENSE` at the root and in each folder, and `CITATION.cff`. The parts that are others’ keep their own terms: `s43/THIRD_PARTY.md` and `s43/third_party/`, and the vendored library’s licence and notice in `s248/third_party/` and `s521/third_party/` |
| Pinned subtree | 993 files, 17,091,595 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 989 files, 16,246,722 bytes as published, byte-identical under [`square-packing-proofs/`](square-packing-proofs/), eight of them stored as deterministic gzip ([Compressed Files](#compressed-files)) |
| Request | [jlevy/squares#1444](https://github.com/jlevy/squares/issues/1444), opened by the author on 2026-12-24, label `intake`; bead `think-6r7x` |
| Zenodo | `10.5281/zenodo.25615335`, as the issue and the head’s README give it; not fetched |

## Credit and AI Assistance, as the Source States Them

`CITATION.cff` names one author, Poojan Vachharajani, and each folder’s README opens “By
**Poojan Vachharajani**, with AI assistance from Anthropic **Claude Opus 5.6**,
Anthropic **Claude Fable 5.2** and OpenAI **GPT-6.2 Astra**” and ends “Poojan
Vachharajani directed the work.” `s43/README.md` says what each did: Claude Opus 5.6 the
calculus, the program and its proof of soundness and the runs; Claude Fable 5.2 the
module that joins the 269 answers, and its audit; GPT-6.2 Astra the review in
`s43/REVIEW.md` and the reduction to two free marks.
It calls that review one that “calls itself independent, but it comes from inside this
project”.

The folders credit others for what they build on, in their own words:

- **`s43/`**: W. Bentz for the 45 marks (Bentz, 2010, $s(46) = 7$), at other heights
  here; E. Friedman and W. Stromquist for the rule for a triangle of marks; H. Nagamochi
  for the observation behind the rule of chords; the set-up with left-over marks as Mira
  Cult’s, which came to the author through J. de Winter’s and wlo2’s proofs; M. L. Li
  and FFMeat for the same set-up in Lean; J. de Winter’s MIT-licensed `check.cc`, from
  which the search is derived; and chelokot’s earlier Lean proof of a 45-mark cover,
  whose files are not used.
- **`s248/`**: H. Karakuş’s directional selectors, “The credit for the device is
  theirs”, with rows at the half heights and two shift functions new here; and the
  other reports of deficit eight, asa.jp (#1399), J. de Winter (#1416), H. Karakuş
  (#1424) and Tessera (#1405).
- **`s521/`**: “Tessera (Tessera868) reported s(521) = 23 on 23 December 2026 (issue
  #1405)”, a computer-assisted proof not in Lean; the method of `k2minus6/` and
  `k2minus7-family-lean/`, after H. Karakuş and chelokot.
- **`s248/` and `s521/`** vendor chelokot’s Apache-2.0 library
  `square-packing-archive` without change.

## What the Source Claims

**$s(43) = 7$.** The theorem is the last line of `s43/lean/SqPack/N43Join/Final.lean`.
Bentz’s 45 marks at other heights, two of them left over, give 269 cases up to symmetry.
A search program written in Lean and proved correct there excludes each case, run as
269 compiled evaluations: 268 of `runWide` and one of `Deep.runDeep` for the case
$(6, 25)$, where the plain search gave up. The part without evaluations is stated alone
as `isOptimal_43_of_evaluations` in `SqPack/T2/Opus/N43/Conditional43.lean`, on the
three standard axioms. `#print axioms` is stated to show those three and 269 more, one
for each evaluation. `s43/AUDIT.md` records seven batches on machines of 192 processors,
361.5 hours of processor time in all, with 242.6 more in four earlier jobs that do not
count. It also says that `tools/run_all.sh`, which ends `done: CHECK PASS`, “has not
been run as a whole”: it was tested on a changed copy with two of the 269 cases.
`s43/outside/` holds two C++ programs, the author’s, that decide the same 269 cases
without Lean, in 13 and 25 hours.

**$s(248) = 16$**, the case $k = 16$ of $s(k^2 - 8) = k$. The theorem ends
`s248/lean/SqPack/H248c0/Head.lean`. Lean’s kernel checks the geometry and the
reduction to a table of weights on lines and shifted rows in the open square of side 16,
pitch 1/20, of total mass $247484159600/997920000 = 248 - 400/997920000$, below 248,
such that every unit square inside gets weight at least 1. It also checks the program
that checks the table, `SqPack.O1.Tangent.Shelf3.partW` and `Shelf3.ready`, and its
soundness, `Shelf3.optimalW`. Compiled code evaluates the 6,145 answers: 6,144 leaves of
two parts each and `ready`. The recorded build took 24 minutes on 192 virtual
processors, 39 CPU-hours in all (`receipts/times_*.txt`), and ended “VERDICT
H248c0.isOptimal_248: PROVED”. `tools/rebuild.sh` “has not been run end to end”.

**$s(521) = 23$**, the case $k = 23$. The theorem ends
`s521/lean/SqPack/Astra521/Head.lean`: a table of weights in the open square of side 23
of total mass $2604939959/5000000 = 520.98799180$, checked by `SqPack.O1.Tangent.Board`
with soundness `Board.cover` and `SqPack.O1.bothShorter_square_iff`, in 1,537
evaluations, 1,536 leaves of eight parts and `ready`. The recorded build took 3 hours on
192 virtual processors, 461 CPU-hours.

All three folders use Lean v4.36.0 and Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`,
and the statement file `lean/SqPack/SqPack/Basic.lean` is the blob
`07c243288be5ba8b797507ea5de0eb4f3f2877a0` in each, the same blob as in `s38/` and the
release’s other folders, whose statement the stage 4 review of #1375 read
([review](../../../../docs/project/reviews/review-2026-12-23-vachharajani-1375-s38-and-families-lean.md)).

## What Is Retained

The scope is what a reader needs to judge the statements and the recorded runs, and what
a review reads first: the five root files; all of `s43/` but its two gzip files; and of
`s248/` and `s521/` every file outside `lean/` (the module lists, the expected axiom
lists, the digests of the C files, the receipts of the recorded build, the rebuild
script and the third-party notices), the Lake project files, the definitions, checker
and soundness modules under `lean/SqPack/SqPack/`, and the four modules of the generated
folder that are not leaves or joins: `Data.lean`, `Glue.lean`, `Head.lean` and the table
`Table.dat`, which is the certificate.
Of the 993 files in the manifest, 989 are retained byte-identical at their upstream
paths. Four upstream gzip files are **pinned by digest only**, as `acquire_source` does
by default:

| Upstream path | Bytes | SHA-256 |
| --- | ---: | --- |
| `s43/receipts/join/IMPORTS.sha256.gz` | 565,128 | `791f183784cbaaa72f0fb82460ceb159823ccff684eefb4faca13babd9949b8d` |
| `s43/receipts/join/build_J.out.gz` | 152,784 | `e7f3d253ad2dbb4c73a07eb394eca27269d7c19e3774c00df13e71e08f6f193d` |
| `s248/receipts/build_C.out.gz` | 71,352 | `c6fece6f0733504da1e6affa777dda4937e89f89a10cff94af1de03fb5c4dce1` |
| `s521/receipts/build_C.out.gz` | 55,609 | `0f9dc6e5026361e87212e65060c9d8196c21abd510a709ff95e4a6ec2db60253` |

**Pinned by the commit and not retained:** the repository’s other folders; the 6,144
leaf and 96 join modules of `s248/lean/SqPack/H248c0/` and the 1,536 leaf and 48 join
modules of `s521/lean/SqPack/Astra521/`, generated files whose leaves are each one
theorem, `leafNNNN : receipt NNNN = true := by decide +native`; and the 89 files of the
vendored library `lean/SqPack/SquarePackingArchive/` in each of `s248/` and `s521/`.
Each of them has its SHA-256 in its folder’s `MANIFEST.sha256`, which is retained:
6,583 lines for `s248/` (SHA-256 of the file
`d3b3fab454ca5db28ea120c987d78e114ecda43964cd7e770cdc708bba28d419`), 1,884 for `s521/`
(`f1e680df3941e41e8ca30cf576431a327daa79d13b6280a5f8acdfc1502ffcc1`) and 520 for `s43/`
(`da07e8830770a9188af5b55d8ea60166c2534d596f5e80949c42962994a4e8de`).
Retaining all 9,000 files would add some 7,800 one-line generated modules to the
repository for about a megabyte of stored bytes, and a review fetches them at the pin.

[`acquisition/sources.json`](acquisition/sources.json) records the pin and every file,
and from `packing/`,
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source vachharajani-s43-s248-s521-lean-2026-12-24 --checkout CHECKOUT`
rebuilds the packet from a checkout at the pin; `--check` re-derives it without one.

## Checked Here at Retention

Two checks of custody and words, each in seconds, on the checkout at the pin; they are
not a review and move no rung:

- `sha256sum -c MANIFEST.sha256` in each folder of the full checkout: every line holds,
  520 in `s43/`, 6,583 in `s248/` and 1,884 in `s521/`, and each manifest lists every
  file of its folder but itself.
- A word search of every `.lean` file of the three folders, 294, 6,542 and 1,850 files:
  no `sorry`, no `admit` and no line that declares an `axiom`; `native_decide` or
  `decide +native` appears in 271, 6,145 and 1,537 files.

## The Build Plan, Priced

By the source’s figures, a complete rebuild is 361.5 CPU-hours for `s43/`
(`bash tools/run_all.sh`), 39 for `s248/` and 461 for `s521/`
(`bash tools/rebuild.sh`), each after fetching Lean v4.36.0 and the compiled Mathlib.
This pass has no compute cap, so none runs here; the replays are held on beads under
`think-6r7x` (stage 4 of the runbook). Two routes would decide parts without Lean’s
compiler: a clean-room checker of the tables `Table.dat` for 248 and 521, and for 43 the
author’s two programs in `s43/outside/`. A static audit of the statements and of the
kernel part, `isOptimal_43_of_evaluations` “in less than six minutes on the clock”, is
cheap.

## Limitations

- **No build here.** Nothing in the tree was built or run; the evaluations, the
  recorded runs and their receipts are the source’s.
- **No review has read it.** The statement audit and the mathematical review of stage 4
  start from this packet.
- **The source’s own review is internal.** `s43/REVIEW.md` is by one of the models that
  did the work, as `s43/README.md` says.

## Compressed Files

| Stored File | Origin | Git Blob of Original | SHA-256 of Original |
| --- | --- | --- | --- |
| `square-packing-proofs/s248/EXPECTED.txt.gz` | upstream | `f851718e3e2324ec8f4d749440210753a0703446` | `ef76540b7b6f66037f8ccc2df306246b2b48196d687ef60eae2ae0a7dec54834` |
| `square-packing-proofs/s248/NAMES.txt.gz` | upstream | `4cc1a5348c37a2805e31d0b94ae218760af60166` | `fb760760d7b51af20ef8a47e7c3d2a187d847164070c71e8872b81f630664669` |
| `square-packing-proofs/s248/RUNS.txt.gz` | upstream | `786192348258a5ca39e3fc91d23345d156effbd9` | `0cdc0f8134b719e22769e181ff21804be61aefc727b52533cc8820ebabfe2396` |
| `square-packing-proofs/s248/receipts/times_B.txt.gz` | upstream | `6694789a2389f426de15bb5edd35a79d259f91a7` | `89acaca7f0ca6683baacb7c5d0c7d4d45dd7455af3e7d1355d0899efade318ab` |
| `square-packing-proofs/s521/EXPECTED.txt.gz` | upstream | `d67b5a712498ba301d84de6dcff9a619a51d9d19` | `571f2cff3df9cf97ff04aa5ba49bf338e234f0f561fb045a914c3bc085a0b333` |
| `square-packing-proofs/s521/NAMES.txt.gz` | upstream | `e8a82db2731a138a3d816e768079f3bc38669e60` | `d79b0d47a6b4d9149b477f93f37587f518a5f5f094eae514a98c54e32835e151` |
| `square-packing-proofs/s521/RUNS.txt.gz` | upstream | `67eaefc91f3e533281248547302c262e5451ca48` | `49fd71236a1b2bb1b3e9ba7033dc4abf19576c36bb04dc04b0a7ea3a6b6a4619` |
| `square-packing-proofs/s521/receipts/times_B.txt.gz` | upstream | `584b57932a382796ad942c5bf147eb3742468442` | `afb8241634094d06f386ad2573310a6d5245273e765562ba298b96f926e008a8` |
