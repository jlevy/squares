# Poojan Vachharajani’s Lean 4 Proofs of $s(38) = 6 + \sqrt{2}/2$, $s(317) = 18$, $s(477) = 22$ and Two Families (#1375): Stage 4 Mathematical Review

**Date:** 2026-12-23 UTC. **Subject:** issue
[#1375](https://github.com/jlevy/squares/issues/1375), a registration request filed
2026-12-23T06:07:50Z by Poojan Vachharajani (`pj-mathematician`), with no comments and
no labels when read.
It asks to register four results, each a Lean 4 theorem:

1. `SqPack.isOptimal_38 : IsOptimal 38 (6 + Real.sqrt 2 / 2)`, which would settle the
   open case $n = 38$;
2. `SqPack.isOptimal_317 : IsOptimal 317 18` and
   `SqPack.isOptimal_477 : IsOptimal 477 22`;
3. `SqPack.T2.isOptimal_sq_sub_five_from_nine : 9 ≤ k → IsOptimal (k^2 - 5) k`;
4. `SqPack.isOptimal_sq_sub_seven_from_twentytwo : 22 ≤ k → IsOptimal (k^2 - 7) k`, with
   the side-23 reference board proved in Lean.

| Pinned object | Identity |
| --- | --- |
| Repository | [pj-mathematician/square-packing-proofs@49a0236e](https://github.com/pj-mathematician/square-packing-proofs/tree/49a0236ef76e743530e7176fc373e141ca311e1f), commit `49a0236ef76e743530e7176fc373e141ca311e1f`, tree `2b24f91a7f1e5cb13efce5e3cc4c44ac80ccc6d5`, 2026-12-23T05:33:07Z, Apache-2.0 |
| Release tag `v1.5.0` | annotated tag object `ba4a1152fee8d12f9a7e14636ff5c6085b9863c5`, which resolves to the commit above |
| Release tag `v1.4.0` | annotated tag object `4afe45e45aa85f4d0f113acf86cc83325fd628ba`, commit `aec8b4a3f8841665944851c0e36f079c0c1041b9`, tree `b1f75dba626120a032860744ff56b98853d2b1f5`, 2026-12-23T03:48:12Z |
| Folder `s38/` (claim 1) | tree `4c333631d8fbbd683e4998d27eddef608e61d215` at both tags; 281 files, 255 of them `.lean` |
| Folder `k2minus7-cells-317-477/` (claim 2) | tree `0c8f18e09fe1bb76f043cc3dd55ff695e8c7e011` at both tags; 260,618 files, 260,557 of them `.lean` |
| Folder `k2minus5/` (claim 3) | tree `018f953dd27cf84641fc0b872192cebd2334d6e9` at both tags; 22 files, 3 of them `.lean` |
| Folder `k2minus7-family-lean/` (claim 4) | tree `c5afd02daa33aba682fda46c5513d2a17811f0b6`, new in `v1.5.0`; 1,145 files, 994 of them `.lean` |
| Manifests | `s38/MANIFEST.sha256` (SHA-256 `d1662278…6942`): 280 of 280 lines equal the Git blobs at the pin. `k2minus7-family-lean/MANIFEST.sha256` (`0a46afb3…73bf`): 1,144 of 1,144. `k2minus5/SHA256SUMS` (`229e387d…8bba`): 21 of 21. `k2minus7-cells-317-477/MANIFEST.sha256`: not checked |
| Toolchain | Lean 4.36.0, Mathlib at `fc4f59e577fe`, in all four folders |
| Zenodo record `10.5281/zenodo.25553525` | metadata read: version 1.5.0, created 2026-12-23T06:07:21Z, Apache-2.0, one file of 8,337,183,561 bytes with MD5 `048a09cb7159e800493ac6f50203bfe2`. The archive was not downloaded |

**Reviewed at:** `main` at `08087d5372`. The branch was merged with `main` at
`5b04d6786f` and again at `0fcbce8013`; the merges brought the intake record of this
issue and the reviews of #1363 and #1373, of #1368 and of #1357, none of which this
review used.

**Reviewer:** Claude Fable 5.2, run as the blind Stage 4 review lane `lane-r1375` (bead
`think-h50i`). The issue says the Lean development was written with Anthropic Claude
Fable 5.2 as prover and lead, Anthropic Claude Opus 5.6 as prover and OpenAI GPT-6.2
Astra as reviewer and second prover, so **the reviewer and the lead producer are the
same model** (F9). The lane froze its plan and controls (`83cfea27c7`) before the source
was cloned, its three clean-room checkers (`f3477fe9f3`) before the source’s programs
and Lean files were opened, and its findings (`3b557b682b`) before writing this
document. Programs, digests and receipts are in
[`packing/resources/web/vachharajani-1375-review-2026-12-23/`](../../../packing/resources/web/vachharajani-1375-review-2026-12-23/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class and decides no question of credit.

## Summary for the Author

**Verdict: no defect found in anything read or checked here.
For $s(38)$ the statement, the packing, the 45-mark cover, the count of cases and the
passage from the 12,031 compiled evaluations to the theorem are verified here.
The evaluations themselves are the whole of the lower bound, and none was replayed.**
Thank you for a release that says in plain words what it rests on: that $s(38)$ is not a
kernel-only proof, that the recorded run was put together from several machines, and
which statements of the README the folder cannot show.

- **The statements are the claimed ones.** `SqPack/Basic.lean` is one Git blob,
  `07c24328…`, in the folders of all four claims and at the pins of #1306 and #1331. The
  1306 review proved in two kernels that the `IsOptimal` of that file is equivalent to a
  reference written blind, so that result carries over without change.
- **Göbel’s packing is verified exactly, twice.** This lane transcribed the coordinates
  of your `TwoCorners.packable_band 4 5` by hand and checked the 38 squares and their
  703 pairs over $\mathbb{Q}(\sqrt 2)$ with its own program.
  It is Göbel’s packing with the six tilted squares slid by $(t, t)$,
  $t = 2 - \tfrac54\sqrt2$, to one end of their slack: after that slide it is identical
  to this repository’s witness construction (F7). `FamilyTable.packable_38` also
  type-checks here on the three standard axioms.
- **Lemma 1 holds, by a program that shares nothing with yours.** Every unit square in
  the board of side $83839/12500$ has one of the 45 marks within $9999/20000$ in its own
  frame: proved here in exact integers over 64,643 boxes of position and angle.
  The Lean table of marks equals the table of `PROOF.md`, index by index, and
  `Rack38.rack_property` type-checks here.
- **The case count is right.** $\binom{45}{7} = 45{,}379{,}620$ sets and 11,349,632
  orbits under the two reflections, by Burnside’s lemma and by running through every
  set.
- **The reduction is replayed here in the kernel.** This lane’s `R1375Conditional.lean`
  takes your three evaluations of `CellBase.lean` and the evaluation of every part as
  hypotheses, for an arbitrary stock, and derives `IsOptimal 38 (6 + √2/2)` with your
  theorems. It type-checks here on the three standard axioms, against the 141 modules of
  your library that need no evaluation, all of which built here.
  So the passage from evaluations to theorem needs nothing but the kernel.
- **No evaluation was replayed, and the format leaves nothing smaller to check.** An
  evaluation reads no certificate: it is the search itself, run on every case of its
  part. The cheapest check of one part needs the stock first, 37 core-hours by your
  README; this lane had two CPU-hours.
  The twelve parts fixed by the seed this lane declared before it cloned the source took
  3.67 core-hours in your record.
  So for the lower bound the claim rests on your recorded run (F1).
- **Claim 3 is replayed in full, as far as it is new.** `sub_five_of_sub_six` builds
  here from the pin on the three standard axioms.
  Its hypothesis is your $k^2 - 6$ family of `v1.1.1`, which was not built here; this
  repository already holds $s(k^2 - 6) = k$ for every $k \ge 9$ from other authors.
- **Claim 4 is replayed from the side-23 cover upward, less one table.**
  `Board49.deficit_of_cover_and_prices` builds here from the pin on the three standard
  axioms: the family from the side-23 cover and the table of nine prices.
  The module that proves the table, `R50Price.lean`, passed this lane’s memory limit,
  and so did `R27TileMirrors.lean` on the way to `Atlas51.cover`. The small turns and
  the hundred bands were not attempted: 546 CPU-hours by your `BUILD.md`.
- **Claim 2 was read and not replayed.** It is 260,557 Lean files; the folder’s own
  notes say it is not a cold build.
- **Three statements of the issue need a word.** The lower bound it names for 38 is not
  the standing one (F3). “`./verify.sh sample 20` checks 20 random parts in minutes”
  holds on a machine with 192 cores and not on a small one (F4). And the request to
  close #1306 and #1331 is for the owner.

## Claims by Status

*Verified here* means decided by this lane’s own program, or type-checked in Lean on
this lane’s machine from the pinned source.
*Verified by reading* means read in the source at the pin and checked by no program
here. *Not checked* means stated by the author and not examined beyond that.

| Claim of issue #1375 | Status | Result |
| --- | --- | --- |
| Pins: `v1.4.0` is `aec8b4a3`, `v1.5.0` is `49a0236e` | verified here | both tags resolve as stated; three folders are the same trees at both |
| Licence Apache-2.0; MIT text for de Winter’s `exclude.cpp`; notice of `square-packing-archive` | verified by reading | `LICENSE`, `CITATION.cff`, `.zenodo.json`, `s38/licenses/` |
| Checksums the author publishes | verified here for three folders; not checked for the fourth | 280, 1,144 and 21 manifest lines equal the Git blobs; the 260,618-file manifest of claim 2 was not checked |
| AI-assistance statement | verified by reading | the issue, three READMEs and `.zenodo.json` are consistent |
| All results use the same `IsOptimal` and the same `Basic.lean` as the earlier releases | verified here | one Git blob in every folder and at the pins of #1306 and #1331 |
| **1.** Statement `isOptimal_38 : IsOptimal 38 (6 + Real.sqrt 2 / 2)` | verified by reading | `IsOptimal38.lean`; no hypothesis |
| **1.** Upper side: 38 squares fit at side $6 + \sqrt2/2$ | verified here | exact check of the Lean coordinates over $\mathbb{Q}(\sqrt2)$; equal to the register’s witness after one slide; `FamilyTable.packable_38` type-checks, three standard axioms |
| **1.** A board with 45 marks such that every unit square in it has one near its centre | verified here | clean-room exact proof, 64,643 boxes; `Rack38.rack_property` type-checks, three standard axioms |
| **1.** 45,379,620 sets, 11,349,632 orbits | verified here | Burnside and direct enumeration agree |
| **1.** The theorem follows from the evaluations of 12,007 parts | verified here for the 11,962 plain parts; verified by reading for the other 45 | this lane’s `conditional` type-checks on the three standard axioms; the 24 `Late` and 21 `Rest` parts go another way in the source |
| **1.** 12,031 evaluations by `native_decide`: 12,007 of `blocks`, 21 of `Array.all`, 2 of `CfgOk`, 1 of `settles` | verified by reading | counted in the templates, the number lists and `receipts/axioms.txt`; 12,034 names |
| **1.** Each evaluation returns `true` | not checked | none was run here (F1) |
| **1.** The search is proved correct in Lean | verified here for the library’s type-check; the proofs were not read line by line | all 141 library modules built; 260 axiom reports of the source, none outside the three standard axioms |
| **1.** No `sorry`, no declared axiom | verified here | word search of the 255 Lean files and three templates, hit lines read |
| **1.** “about 2,950 core-hours”, “restartable” | verified here as arithmetic on the author’s receipt; the run itself not checked | `receipts/parts.tsv` sums to 2,911.3 core-hours over 12,007 parts, mean 872.9 s, longest 24,760.6 s |
| **1.** “`./verify.sh sample 20` checks 20 random parts in minutes” | verified by reading; true only with many cores | `part` and `sample` need the library and the stock first: 37 core-hours (F4) |
| **1.** “best lower bound 6.580002039, #1286” | verified here; not the standing value | `main` holds 6.580066127955 from #1330 (F3) |
| **2.** Statements `isOptimal_317`, `isOptimal_477` | verified by reading | `R51Release317477.lean` |
| **2.** Kernel only, three standard axioms, `CHECK PASS` | not checked | `receipts/RELEASE.json` read; no module built; the folder’s notes: not a cold build |
| **3.** Statement, for every $k \ge 9$ | verified by reading | `SubFive.lean`; 23 literal cells in `SubFiveRows.lean` |
| **3.** $s(k^2 - 6) = k$ implies $s(k^2 - 5) = k$ | verified here | `sub_five_of_sub_six` type-checks from the pin; three standard axioms |
| **3.** $s(k^2 - 6) = k$ for every $k \ge 9$ in Lean (`v1.1.1`) | not checked | 231,887 files; the 1306 review replayed the reduction of `v1.1.0` in part |
| **4.** Statement, for every $k \ge 22$ | verified by reading | `BandVRelease.lean`, `QHead.lean` |
| **4.** The transfer `Board49.deficit_of_cover` of `v1.3.0` is unchanged | verified here by diff | 13 modules: 2 the same blobs, 3 the same text after the rename `Family7` to `Draft`, 8 differ in comment lines only |
| **4.** The family follows from the side-23 cover | verified here, given the table of nine prices | `deficit_of_cover_and_prices` type-checks from the pin; `R50Price.lean`, which proves the table by one kernel decision, was stopped on memory (F10) |
| **4.** The side-23 cover follows from the small turns and 100 bands | verified by reading; not type-checked | 33 of 46 new modules built; `R27TileMirrors.lean` stopped on memory before `Atlas51.cover` |
| **4.** The small turns (`near_natural`) and the 100 bands | not checked | 903 hand-written and 20,439 generated modules; 546 CPU-hours for the rows by the author’s `BUILD.md` |
| **4.** Kernel only: no `native_decide`, no `sorry`, no declared axiom | verified here for the 994 Lean files in the repository; not checked for the 20,439 generated ones | word search with hit lines read; the generator’s templates emit `decide +kernel` only |
| **4.** “release check on a fresh box: 21,432 modules” | verified by reading; it is a join | 171,168 built files restored from 10 archives, 37 modules built (F5) |

## Scope and Order of Work

The order is what makes the clean-room checks blind.

1. **Before the source was cloned** the lane read the issue and the two earlier reviews
   of this author’s releases, wrote nine hypotheses and its controls, and pushed them
   (`83cfea27c7`).
2. **Before any Lean file or program of the source was opened** it wrote three checkers
   from the prose of `s38/PROOF.md` alone: an exact checker for a packing over
   $\mathbb{Q}(\sqrt2)$ with its own construction of Göbel’s packing, an exact
   branch-and-bound for the 45-mark cover, and a counter for the cases.
   All three and their self-tests were pushed (`f3477fe9f3`). The sample of evaluations,
   whose seed and method were in the frozen plan, was drawn after that from the
   published list of axiom names.
   The digest file of that freeze says what had been read by then, and that one trial
   run of the cover program was made before the freeze to learn its cost; the program
   was not changed and the run was repeated after.
3. **Then** the source’s Lean files and scripts were read, the trust base counted, the
   packing transcribed and compared, the stock read as data, and parts of each Lean
   project built.
4. **Findings were frozen** (`3b557b682b`) while the Lean builds were still running.
   What the builds reached is in `frozen/replay-addendum.txt`; no frozen finding
   depended on it.

The source was handled as untrusted: a blobless clone without checkout, files written
out of Git objects by this lane’s `r1375_extract.py`, Python with `-I`, Lean run with an
empty environment and no network, the source’s own scripts read and not run.

## The Statements

`IsOptimal n L` is `Packable n L ∧ ∀ L', Packable n L' → L ≤ L'`, over unit squares with
a centre and an angle, pairwise disjoint open interiors, closed squares inside
$[0, L]^2$. Every definition under it is in `SqPack/Basic.lean`.

That file is the Git blob `07c243288be5ba8b797507ea5de0eb4f3f2877a0` (SHA-256
`57f3d149…8a0a`) in `s38/`, `k2minus7-cells-317-477/`, `k2minus7-family-lean/` and
`k2minus6-k9/` at this pin, in `k2minus6/` at the pin of #1306 (`55900d3b`), and in
`s190/`, `k2minus7-family/` and `k2minus7-cells/` at the pin of #1331 (`e544dcb0`).
`Squares.lean`, `Interior.lean` and `Small.lean` are likewise one blob each across
`s38/`, `k2minus6-k9/`, `k2minus7-family-lean/` and the 1306 pin.
`MeasureCover.lean` and `Cover.lean` are one blob each in the two $k^2 - 7$ folders and
in `k2minus7-cells/` of `v1.3.0`.

So the question the 1306 review settled, whether this `IsOptimal` is the project’s
$s(n)$, is settled for this release by the same proof: `isOptimal_iff_refOptimal` was
proved there against this very file, in Lean’s kernel and in `nanoda`. Nothing about it
was redone here.

The four theorems as they stand at the pin:

```lean
theorem isOptimal_38 : IsOptimal 38 (6 + Real.sqrt 2 / 2) := T3.Opus.RCell38.optimal_38
theorem isOptimal_317 : IsOptimal 317 18 := T5.Close317.Endpoint.optimal
theorem isOptimal_477 : IsOptimal 477 22 := T5.Cell22.Review39.Endpoint.optimal
theorem isOptimal_sq_sub_five_from_nine {size : ℕ} (lower : 9 ≤ size) :
    IsOptimal (size ^ 2 - 5) (size : ℝ) :=
  sub_five_of_sub_six (SqPack.isOptimal_sq_sub_six_from_nine lower)
theorem isOptimal_sq_sub_seven_from_twentytwo {k : ℕ} (wide : 22 ≤ k) :
    IsOptimal (k ^ 2 - 7) k := T5.Opus.BandF.family wide
```

None has a hypothesis beyond the bound on $k$. The subtractions are on natural numbers
and are true subtractions at the lower limits: $9^2 - 5 = 76$, $22^2 - 7 = 477$. The
side of claim 1 parses as $6 + (\sqrt2)/2$. This lane’s `R1375Controls.lean` checks
those readings in Lean, and `R1375Reject.lean` shows that four neighbouring statements
are refused (K3).

## The Trust Base

Counted from the source at the pin.
The counts are of Lean files, with every hit line read.

| Folder | `native_decide` | `sorry`, declared `axiom`, `extern`, `csimp` | Custom commands | `decide +kernel` |
| --- | --- | --- | --- | --- |
| `s38/`, 255 Lean files and 3 templates | 3 in `CellBase.lean`; 5 in the templates, which expand to 12,028 evaluations; a ninth occurrence is a message string | none | `sift` (with the one `implemented_by`), `attempt`, `when_open`, `receipt`; one `run_cmd` | 105, on 99 lines |
| `k2minus5/`, 3 Lean files | none | none | none | none |
| `k2minus7-family-lean/`, 994 Lean files | none | none | `literal` (one `unsafe evalExpr`), `#exact_type`, `#other_type` | 6,948 |
| `k2minus7-cells-317-477/`, 5 core files of 260,557 | none in the five | none in the five | none in the five | not counted |

**Claim 1 is not a kernel-only proof, and the author says so.** The count of its
compiled evaluations was redone here from the source and agrees with the issue:

- `CellBase.lean` closes three theorems by `native_decide`: `tables` and `fineTables`
  (the two tables of directions, `CfgOk`) and `stockWon` (`settles`, the stock).
- `parts/Part.txt` has two (`won_@P@`, and `rest_@P@` for a part with exceptions),
  `parts/Late.txt` two, `parts/Rest.txt` one (`closing`).
- `verify.sh files` writes 12,028 files from the three templates and two lists of
  numbers: 24 parts are `Late`, 21 have a `Rest` file.
- The author’s `receipts/axioms.txt` has 12,034 names: the three standard axioms, 11,962
  `Part….won_`, 24 `Late….won_`, 21 `Part….rest_`, 21 `Rest….closing` and the three of
  `CellBase`. That is 12,007 evaluations of `blocks`, 21 of `Array.all`, 2 of `CfgOk`
  and 1 of `settles`.

`IsOptimal38.lean` ends with a command that reads the axioms of `isOptimal_38` and is an
error unless they are the three standard ones and exactly those numbers of evaluations,
by the name of the evaluated function.

Three things about that trust base are worth stating beside the count.

- **The custom commands add no logic, by reading.** `sift` evaluates a list with
  compiled code and declares it as a definition; what the list is good for is a separate
  theorem. `attempt` runs a command and takes it back when it fails.
  `literal`, in the family folder, declares a number computed by compiled code, and a
  kernel proof in `KernLit` says it is the right number.
- **`attempt` means the exit code of a part file says nothing** (the author’s
  `PROOF.md`, Section 9). The head file and `verify.sh part` use plain commands.
- **One step of the full check runs beside Lean.** `IsOptimal38` imports 12,007 parts,
  more files than a Linux process may map by default.
  `verify.sh all` then compiles `tools/nomap.c` and loads it into Lean with
  `LD_PRELOAD`: it refuses `mmap` for files named `Part<five digits>.olean`, so that
  Lean reads them into memory instead.
  By reading, it changes no data (F6).

**Claims 2, 3 and 4 are stated as kernel-only.** For claim 3 that is verified here: the
one new proof builds on the three standard axioms.
For claim 4 it is verified here for the 994 Lean files of the repository; the 20,439
generated modules are written by `gen/gen10f.c` and `gen/emit11.py`, whose templates
close their claims by `decide +kernel` and nothing else.
For claim 2 nothing beyond the release record was read.

## The Proof for 38 Squares

### The Reduction, Re-derived

This is the lane’s own account of the top of the proof, written from `PROOF.md` and then
compared with the Lean statements.
Write $H = 6 + \sqrt2/2$ and $B = 83839/12500 = 6.70712$, so $H < B$.

1. **Centre the packing on the board.** Take 38 unit squares in $[0, L]^2$ with $L < H$.
   Shift them by $((B - L)/2, (B - L)/2)$; they lie in $[0, B]^2$.
2. **Every square has a mark near its centre.** There are 45 marks in seven rows.
   For a unit square $S$ with centre $c$ and axes $u, v$, write
   $\lVert p \rVert_S = \max(\lvert (p - c)\cdot u \rvert, \lvert (p - c)\cdot v \rvert)$.
   Lemma 1: every unit square inside the board has a mark with
   $\lVert p \rVert_S \le \rho = 9999/20000$. Since $\rho < 1/2$, that mark is in the
   open interior of $S$.
3. **Owners.** Let each square own a mark nearest to it in its own norm.
   Interiors are disjoint, so two squares own different marks: 38 marks are owned and
   exactly 7 are vacant.
   The owned marks satisfy the five properties of the Lean structure `Owned`: the square
   is in the board, its mark is within $\rho$, no other mark is nearer, no mark owned by
   another square is inside it, and the map is injective.
4. **Cases.** A case is the set of 7 vacant marks: $\binom{45}{7} = 45{,}379{,}620$. The
   two reflections of the board fix the centred container and permute the marks, so one
   set of each orbit is enough.
   Burnside’s lemma with 45, 7, 3 and 1 fixed marks gives
   $(45{,}379{,}620 + 13{,}168 + 4{,}200 + 1{,}540)/4 = 11{,}349{,}632$.
5. **Each case is impossible below $H$.** For a set $V$, `Finish V` says: no packing of
   side below $H$, centred on the board, has an owner map with vacant set $V$. If
   `Finish V` holds for the least set of every orbit, no packing of side below $H$
   exists, and with the packing at $H$ that is `IsOptimal 38 H`.
6. **Parts.** The cases are dealt out by the number of the set modulo 12,007. For each
   part $p$ one evaluation of `blocks` runs through all $\binom{45}{7}$ sets, keeps
   those that are least in their orbit and fall in part $p$, and for each asks three
   things in turn: is an image of the set inside a set of the stock, does the first
   search exclude it, does the second search finish it.

Step 5 needs a word, because the board is larger than $H$ and Göbel’s packing fits in
it. Its cases cannot be excluded by a search for an empty feasible region.
The second search has another way to end a branch: it proves that the configuration
forces a tilted square between two staircases whose lengths sum to 6 each way, and then
Lemma 5 gives $6(a + b) + 1 \le L(a + b)$ for the cosine $a$ and sine $b$ of the tilt,
so $L \ge 6 + 1/(a + b) \ge H$, against $L < H$. This lane re-derived that inequality by
hand from the two instances of Lemma 4 as `PROOF.md` states them; it did not re-derive
Lemma 4.

The Lean statements match this account:

| Step | Lean | Read as |
| --- | --- | --- |
| 1 to 3 | `Rack38.rack_property`, `Rack38.centered_owners` | for `side ≤ 6 + √2/2` and a packing, an owner map with 7 vacant marks and `Owned` for the translated squares |
| 4, 5 | `DeWinterCensus63.optimal_of_canonical` | if every 7-set that is least among its images is `BoardEmpty` or `Finish`, then `IsOptimal 38 (6 + √2/2)` |
| 6 | `Engine.PartsPaid count lo hi`, `paid_of_blocks`, `PartsPaid.join`, `optimal_of_paid` | `PartsPaid 12007 p (p+1)` from one evaluation; joined over all $p$; then the theorem |
| Lemma 5 | `AngleWindow.bound_angle` | `IsPacking side tiles → side ∈ [67/10, rackSide] → Certificate … → 6 + √2/2 ≤ side` |

### What an Evaluation Decides

`blocks cfg48 61 302 stock last 12007 p (p+1) = true` is a closed Boolean computation.
It takes no input but its own definition: **no list of cases and no certificate is
read**. So the completeness of the case split is inside Lean and inside each evaluation.
Nothing joins the parts outside Lean; the only step outside is that the 12,028 part
files are written from three templates, and `verify.sh files` checks their digest.

Two kinds of object look like certificates and are not.

- **The stock**, 15,588 sets of 8 to 29 marks.
  A stock set $W$ stands for the statement that no squares in the board can own all the
  marks outside $W$ at once.
  A case whose vacant set has an image inside $W$ is then impossible, because its 38
  squares would include such a family.
  That all 15,588 statements hold is the single evaluation `stockWon`, the largest one,
  about 37 core-hours.
  The stock is not in the source as a literal.
  `sift` computes it when `CellBase.lean` is elaborated, out of 16,107 candidates, and
  `receipts/stock.txt` lists what the recorded run kept (F2).
- **The lists of exceptions** of 21 parts, likewise computed at build time.

For both, soundness does not depend on what the list is: the theorem about the list is
an evaluation of its own.
But the statements of the 12,007 part theorems mention `stock`, so they are statements
about the list that build produced.

Floating point enters only as a proposer.
A multiplier, a corner, a split are proposed in doubles and then tested in integers or
fractions; the soundness theorems hold for every proposal.
This is by reading of `PROOF.md` Section 10 and of the statement of `strictBy_any`,
which is quantified over the move function.

## What This Review Decided With Its Own Programs

**The cover lemma.** `r1375_marks.py` proves Lemma 1 by exact branch-and-bound over
$(x, y, \tan(\theta/2))$ with integer arithmetic, using the two reflections of the mark
set, which it first verifies.
It visited 129,285 boxes, proved 64,643 of them by one mark each, reached depth 28 and
left none open, in 1.3 CPU-seconds
([`out/marks-cover.json`](../../../packing/resources/web/vachharajani-1375-review-2026-12-23/out/marks-cover.json)).
It was written from the table of marks in `PROOF.md`. After the freeze `r1375_rack.py`
compared that table with the Lean definition `rack` and the two mirror arrays of
`Engine/Blocks.lean`: 45 marks equal index by index, the board and $\rho$ equal, both
mirrors equal.

**The case counts.** `r1375_orbits.py` gets 45,379,620 sets and 11,349,632 least sets by
Burnside’s lemma and again by running through every set.
Each part holds between 845 and 1,041 least sets, and the parts sum to 11,349,632.

**The packing.** `r1375_gobel.py` accepts this lane’s own construction of Göbel’s
packing, the hand transcription of the Lean packing, and the output of this repository’s
`cases/gobel_strip/packing.py` for $a = 5$: 38 squares, 703 pairs, none outside the box,
none overlapping, all in exact arithmetic over $\mathbb{Q}(\sqrt2)$. The lane’s
construction and the repository’s are the same packing up to a symmetry of the box.
The Lean packing shares 32 squares with them under a reflection, the upright ones, and
has its six tilted squares at centres $1 + \sqrt2/4 + i\sqrt2/2$ on the diagonal.
Moving those six by $(t, t)$ with $t = 2 - \tfrac54\sqrt2 \approx 0.2322$ gives the
repository’s packing exactly.
So the upper bound in Lean is Göbel’s, at the value the register’s witness
`W-known-best-n038` already verifies.

**The stock, read as data.** A false stock entry is one way the lower bound could be
wrong, and one that a known packing can expose.
`r1375_orbits.py stock` centres the Lean packing and its seven images on the board,
computes each square’s nearest mark exactly, confirms the owner properties, and finds
one vacant 7-set for each image.
No image of any of them lies inside any of the 15,588 stock sets.
Had one, `stockWon` would be a false evaluation.
This is a control on the data against one packing, not a check of the stock.

**The sample.** The seed and the method were frozen before the source was cloned; the
draw is twelve of the 12,031 published axiom names.
All twelve are `won_p` evaluations: parts 1633, 2133, 2753, 3916, 4667, 4993, 8149,
8971, 11082, 11366, 11814 and 11922. The plan was an independent exact check of each if
the format permitted.
It does not: there is no certificate, only the search.
Replaying them with the source’s code costs the stock first.
They took 3.67 core-hours in the author’s record
([`out/author-times.json`](../../../packing/resources/web/vachharajani-1375-review-2026-12-23/out/author-times.json)).
What the lane could say about them without a search: they hold 879 to 978 least sets
each, of which 714 to 790 are settled by the stock alone and 165 to 216 go to a search.

## Controls

| Control | What it shows | Result |
| --- | --- | --- |
| K0a to K0d | the packing checker rejects a translated square, a lowered side, a duplicated square and an extra square | all rejected, exactly |
| K0e | the cover program finds an uncovered pose when the centre mark or a corner orbit is removed | an exact uncovered pose printed for each |
| K0f | the cover program fails at $\rho = 9/20$ | an exact uncovered pose printed |
| K0g, K0h | Burnside equals enumeration for 3- and 4-subsets; a map that does not preserve the marks is refused; a planted stock set containing the packing’s vacant set is flagged | pass |
| K1 | `#print axioms` shows a `native_decide` and shows none for `decide +kernel` | `k1_native` reports `k1_native._native.native_decide.ax_1_1`; `k1_kernel` reports `propext` alone. The plan expected the name `Lean.ofReduceBool`; this toolchain prints the evaluation’s own axiom |
| K2 | the axioms of every theorem built here | 382 reports printed by source modules built from the pin and 15 by this lane’s theorems: all within `propext`, `Classical.choice`, `Quot.sound`. Three more, below the assumed copy of `R50Price.lean`, name the assumption, as they must |
| K3 | neighbouring statements are refused | four type mismatches in `R1375Reject.lean`: side $6 + \sqrt2$, 39 squares, $k \ge 8$, $k \ge 21$; `IsOptimal 38` holds for at most one side |
| K4 | the word search is live | it finds the eight uses of `native_decide` in `s38/`, where the author says they are, and the `unsafe` of `literal` in the family folder, before it reports none elsewhere |
| K5 | the manifest check is live | one changed digit in a manifest line is reported, for each of the three manifests |

## The Replay

Every Lean run used Lean 4.36.0 on one module at a time with `lean -o`, no network, an
empty environment and one thread.
The compiled Mathlib is the one the 1306 lane built at `fc4f59e5`; it was read through
`LEAN_PATH` and not written to.
A guard stopped any module whose anonymous memory passed 5 GiB. Receipts are under
[`out/lean/`](../../../packing/resources/web/vachharajani-1375-review-2026-12-23/out/lean/).

### Claim 1: The Library Below the Evaluations

All 141 library modules of `s38/` that can be built without running an evaluation built
here from the pin: the 138 imports of `Engine.Ranges`, `Engine.Images` and `FamilyTable`
in one run, then `Engine.Attempt`, `Engine.Sift` and `Engine.Rest`. It took 1,321
CPU-seconds and at most 0.56 GB a module.
There was no error and no `sorry` warning.
The source’s own `#print axioms` commands printed 260 reports: 257 name exactly
`propext`, `Classical.choice` and `Quot.sound`, and three name `propext` and
`Quot.sound`.

So these are type-checked here: the packing (`FamilyTable.packable_38`), Lemma 1
(`Rack38.rack_property`), owners and the passage to canonical cases
(`DeWinterCensus63.optimal_of_canonical`), Lemmas 4 and 5 (`AngleWindow`), the soundness
of both searches (`Engine.Sound`, `Bridge`, `Strict`, `Whole`, `Images`, with
`strictBy_any` and `paid_of_blocks`), and the 20 vendored files.

What was not built cannot be built without running a search: `CellBase.lean` runs `sift`
on 16,107 candidates and the stock evaluation; `RestBase.lean` imports it; the 12,028
part files, the 110 joins, `RCell38.lean` and `IsOptimal38.lean` follow.

**The conditional theorem.** `R1375Conditional.lean` stands in for those files with
hypotheses in the place of evaluations:

```lean
theorem conditional {stock : Array UInt64} (tables : CfgOk cfg48 mid48)
    (fineTables : CfgOk fine (midOf (finer (finer gridS))))
    (stockWon : settles cfg48 61 302 stock = true)
    (won : ∀ p, p < 12007 → blocks cfg48 61 302 stock last 12007 p (p + 1) = true) :
    IsOptimal 38 (6 + Real.sqrt 2 / 2)
```

It type-checks, and `#print axioms` reports the three standard axioms.
It repeats eight definitions of `CellBase.lean` (`fine`, `tune`, the two rules, `chart`,
`board`, `tries`, `last`); `r1375_copy.py` confirms each stands in both files character
for character, and that the four hypotheses are the statements of `tables`,
`fineTables`, `stockWon` and `won_<p>`. So the kernel alone, here, takes the claim from
its evaluations to the theorem.
Nothing but the truth of the evaluations is left to the recorded run.

One limit. The source derives 11,962 parts exactly this way.
Twenty-four parts use the stronger test `RestBase.strong` in the place of `last`, and 21
use a list of exceptions with a second evaluation.
`conditional` asks for the plain evaluation of those 45 parts as well, which the source
does not claim.
For them the passage is by reading: `but_of_blocks`, `PartsBut.close` and
`PartsBut.close_by` built here, and `RestBase.strongOk` and `againOk` did not.

### Claim 3

`SubFiveReduction.lean` built from the pin against the four shared modules, in 11
CPU-seconds. `sub_five_of_sub_six` and this lane’s
`r1375_sub_five : (∀ k, 9 ≤ k → IsOptimal (k^2 - 6) k) → ∀ k, 9 ≤ k → IsOptimal (k^2 - 5) k`
are on the three standard axioms.

### Claim 4

**The transfer.** Eighteen of the 19 modules under `Board49.deficit_of_cover` built from
the pin, `R50Board.lean` at 3.1 GB. The nineteenth, `R50Price.lean`, was stopped twice:
by this lane’s guard at 5.36 GB, and at 5.2 GB by the machine’s memory group, which
killed the process. The machine is shared with four other lanes; nothing of theirs was
touched, and the module was not tried a third time as written.
Its weight is one kernel decision, `tableNumerator_eq`, that the nine painted numerators
are the nine prices of the board module.
A copy that makes nine decisions of it, one for each pair of slots, was stopped at 3.89
GB under a tighter guard before the first decision ended
(`programs/r50price-split.diff`).

What type-checks from the pin is the theorem one step above it:

```lean
theorem r1375_family
    (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (integrals : Painted42.massTable Board49.seed Board49.paint 10 = Board49.tapeTable) :
    ∀ k : ℕ, 22 ≤ k → IsOptimal (k ^ 2 - 7) (k : ℝ)
```

from the source’s `Board49.deficit_of_cover_and_prices`, on the three standard axioms.
The 1331 review checked the budget and the transfer with its own code and read this
module without building it; this is the first time the Lean transfer was built in this
project.

**The cover from sections.** To go further the lane used a copy of `R50Price.lean` in
which `tableNumerator_eq` is declared as an axiom (`programs/r50price-assumed.diff`), so
that every report below it names the assumption; three reports do.
On that copy 33 of the 46 modules that are new since `v1.3.0` built.
`R27TileMirrors.lean` was then stopped at 4.02 GB after 188 CPU-seconds, and the twelve
modules after it were not attempted.
`Atlas51.cover` is among them, so **the reduction of the side-23 cover to `Near` and the
hundred bands is not type-checked here**. The 1306 lane met the same wall in the same
family of modules (`R26CornerAtoms`).

**The side-23 board itself**, `near_natural` and the bands, was not attempted: 546
CPU-hours by the author’s record, and 5 GB or more for a row module.

### What a Full Replay Would Cost

By the author’s figures, none of them measured here:

| Claim | Cost of a build from source |
| --- | --- |
| 1 | about 2,950 core-hours: 37 for the library and the stock, 2,911 for the parts; 0.4 GB a process, 8 GB for the last join; `receipts/parts.tsv` sums to 2,911.3 |
| 2 | not stated as one figure; 260,557 Lean files in two trees, built in layers by about 100 jobs |
| 3 | the build of `k2minus6-k9/`, 231,887 files, then three small modules |
| 4 | 546 CPU-hours for the row modules and 15.5 for the small turns; 5 h 29 min on 192 cores in the recorded run; up to 28.5 GB for one process; 100 GB of disk |

## Claims 2, 3 and 4

**Claim 2, $s(317) = 18$ and $s(477) = 22$.** Read, not replayed.
The two statements are as quoted.
The folder’s `NOTES.md` says: “This is not a cold build of this source tree, and we have
not run one.” The cell 317 has 115,384 modules and the cell 477 has 145,267, with 97
shared; they were compiled in layers by about 100 jobs, and the joint release check
mounted the parents’ compiled objects.
`receipts/RELEASE.json` lists four axiom lines, each the three standard axioms.
Sixty-seven sources under `SqPack/Draft/` are outside the release’s word scan.
Both values are already proved on `main` by other certificates: 317 by T-439, 477 by
T-442 and by the author’s own T-443.

**Claim 3, $s(k^2 - 5) = k$ for $k \ge 9$.** The new mathematics is one line: $k^2 - 5$
squares fit in the $k \times k$ grid, and a packing of $k^2 - 5$ squares in a smaller
square would contain a packing of $k^2 - 6$. `SubFiveReduction.lean` is 14 lines and
says exactly that with `packable_grid` and `Packable.of_le`. It builds here.
All the weight is on `isOptimal_sq_sub_six_from_nine`, the head of `v1.1.1` in
`k2minus6-k9/`, 231,887 files.
The release job built the three new modules on the restored compiled objects of that
tree; the cost of a build from source is that of `k2minus6-k9/`.

**Claim 4, $s(k^2 - 7) = k$ for $k \ge 22$ in Lean.** T-443 holds this family at
`V3/C3`: the 1331 review replayed the author’s exact computation of the side-23 cover in
full and recomputed the budget, the board and the transfer with its own code.
It audited the Lean transfer `Board49.deficit_of_cover` by reading and did not build it.
What is new here is the cover itself in Lean, as

```lean
theorem Atlas51.cover (near : Near) (roots : PositiveRoots) : IsMeasureCover 23 board
theorem family_of_bands (bands : ∀ idx, idx < 100 → Fold54.Band idx) {side : ℕ}
    (wide : 22 ≤ side) : IsOptimal (side ^ 2 - 7) side :=
  Atlas51.deficit_of_sections NearQ.near_natural (Fold54.positive_of_bands bands) wide
```

`Near` is the cover for turns up to $1/32$; the hundred `Band`s are the cover for the
turns from $1/32$ to $\sqrt2 - 1$ in 100 intervals.
Forty-six modules between `PositiveRoots` and `IsMeasureCover` are new since `v1.3.0`.
The transfer modules are the old ones: of the 13 that `v1.3.0` had under `Family7/`, two
are the same blobs, three are the same text after the rename to `Draft/`, and eight
differ in comment lines only (seven by a one-line header, one by a four-line doc
comment).

The author’s record for the rest: 21,432 modules, of which 20,439 are generated; 546
CPU-hours for the 19,059 row modules; single Lean processes of 5 GB as a rule, 6.5 GB
for the largest row module and 28.5 GB for one module.
The family run ended with exit code 3 because its log reader did not know one form of
object file, and a second reading of the same files by a corrected reader accepted all
103 closing theorems.
The release check then restored 171,168 built files from ten archives, asked Lake
whether they were up to date, and built 37 modules.

## Comparison With the Record on `main`

Stated as fact; what follows from it for credit and priority is the owner’s.

| Result | On `main` at `08087d5372` |
| --- | --- |
| $n = 38$ | **open.** Verified upper bound $6 + \tfrac12\sqrt2$ (Göbel 1979; witness `W-known-best-n038`). Verified lower bound $1316013225591/200000000000 = 6.580066127955$ from T-441 (de Winter, #1330). T-449 is the 6.580002039 of #1286 (Gold14526). Earlier: T-392 (de Winter, #1225) |
| $s(317) = 18$ | proved: T-439 (de Winter, #1325), `V3/C3` |
| $s(477) = 22$ | T-442 (de Winter, #1330, $19 \le k \le 33$), `V3/C3`; T-443 (Vachharajani, #1331, $k \ge 22$), `V3/C3`. No case file: the register stops at $n = 324$ |
| $s(k^2 - 5) = k$ | T-298 (Khalili and Gharabaghi, #973, every $k \ge 7$), `V0/C1`, held for $k = 7 \ldots 18$. $s(76) = 9$ is T-184; $s(95) = 10$ is T-191 (Greff). The ten case files for $k = 9 \ldots 18$ are all proved |
| The hypothesis of claim 3, $s(k^2 - 6) = k$ | `V3/C3` for $k = 9$ (T-424, Karakuş), $k = 10$ (T-425, de Winter), $11 \le k \le 31$ (T-426, de Winter), $k \ge 14$ (T-427, Karakuş). The author’s Lean proof for $k \ge 11$ is T-428, a formalization at `V0/C1` |
| $s(k^2 - 7) = k$ for $k \ge 22$ | T-443 (Vachharajani, #1331), `V3/C3`, with the side-23 cover certified by exact computation outside Lean. T-444 is the author’s Lean cells 354, 393, 434, a formalization at `V0/C1` |

Three consequences are plain arithmetic on that table.
Claim 1 is the only one that would change a case status: 38 would go from open to
proved, the gap of about 0.127 between the two verified bounds closed at the upper one.
Claims 2 and 4 state values that `main` already holds as proved at `V3/C3`. Claim 3
states a family whose cases within $n \le 324$ are all proved on `main`, and whose
one-line reduction applies equally to the $k^2 - 6$ records `main` holds from de Winter
and Karakuş.

## Stated Provenance

The issue credits the packing to F. Göbel (1979), the division into cases by vacant
marks to M. L. Li (`MichaelLLi/packing-26-unit-squares`), and the exclusion method to J.
de Winter’s `exclude.cpp`, which it cites from #1363. `s38/THIRD_PARTY.md` says no file
of `exclude.cpp` is in the folder and that the Lean search “follows its method”; the MIT
licence text is included for that reason.
#1363 is an issue on this repository by de Winter, on a lower bound for $s(29)$; its
[Stage 4 review](review-2026-12-23-de-winter-1363-kim-1373-lower-bounds-n29-n41-n42.md)
reached `main` while this one was being written.
Twenty Lean files of the Square Packing Archive are vendored in `s38/`, 18 unchanged and
two adapted to Lean 4.36.0, with a diff.

The issue names de Winter’s #1325 and #1330 for 317 and 477, Karakuş’s #1333 and de
Winter’s #1330 for cells of $k^2 - 7$, and Khalili and Gharabaghi’s #973 for $k^2 - 5$,
and says “no priority claim” for claims 2 and 3. None of this was checked beyond the
record on `main` above.

AI assistance is stated in the issue, in `s38/README.md`, `k2minus5/README.md`,
`k2minus7-family-lean/README.md` and `.zenodo.json`, consistently; the README of
`k2minus5/` names two of the three systems, the two that worked on it.
The author’s cross-checks for $s(38)$ are asserted and not in the folder: 2,489 part
files evaluated on a second machine with byte-identical compiled output, and a C++ port
of `exclude.cpp` that excluded 11,345,934 of the 11,349,632 cases and reached its limits
on 3,698. `receipts/parts.tsv` marks 2,489 parts as evaluated on two machines.

## What the Checkers Share

The three clean-room programs were written from the prose of `PROOF.md` before any Lean
file was opened. They share with the source the table of 45 marks, the board side and
$\rho$, which are the claim’s own data, and nothing of its code.
The cover program is an independent proof of Lemma 1. The counter is independent
arithmetic. The packing checker is independent of both the source and this repository’s
checker.

Everything type-checked here is checked by the same Lean 4.36.0 kernel and the same
compiled Mathlib that the author used, on another machine.
The Mathlib objects are those the 1306 lane built.
The conditional theorem is proved from the source’s own lemmas.
Its value is that the passage from evaluations to theorem needs nothing but the kernel,
here.

Nothing here is independent of the source for the lower bound of claim 1 at the level of
a single case. This lane wrote no exclusion search.
The review of #1363 and #1373, merged to `main` on the same day, has one written from
the prose of the method (`rlb_exclude.cpp` in its packet); it was not used here.

Reviewer and lead producer are the same model.
Where this review agrees with the source by reading, that is weaker evidence than the
same reading by another system; where it agrees by an exact program or a kernel, the
model does not matter.

## Findings

Severity is blocking, major, minor or note.
None is blocking, and none is a defect of a proof.

- **F1, major, open: the lower bound for 38 rests on 12,031 compiled evaluations, and
  none was replayed here.** They are searches, not checks of stored certificates, so
  there is no cheaper object to verify than the run itself.
  The smallest replay the folder offers, `./verify.sh part p`, needs the library and the
  stock first: 37 core-hours by the README. A full replay is about 2,950 core-hours by
  the same record. The recorded run “was spread over several machines, and their compiled
  files were put together in one folder”, and “Nobody has yet run `./verify.sh all` from
  the sources alone on one machine.”
  Beside Lean’s kernel the result trusts Lean’s compiler and interpreter, the C
  compiler, the runtime and the machines, as the author states.
- **F2, minor: the stock and the 21 lists of exceptions are made at build time, not
  pinned as source.** `receipts/stock.txt` records the recorded run’s 15,588 sets.
  A rebuild on a machine whose floating-point proposals differ could keep a different
  stock; the theorem would still be sound if its evaluations return `true`, but the part
  statements would be about another list and the receipts would not match.
- **F3, minor, of the issue text: the lower bound named for 38 is not the standing
  one.** “best lower bound 6.580002039, #1286” is T-449. `main` has held
  $6.580066127955$ since #1330 (T-441, de Winter).
- **F4, minor, of the issue text: “`./verify.sh sample 20` checks 20 random parts in
  minutes”.** `part` and `sample` need the library and the stock first, which the README
  gives as 16 minutes on 192 cores and 37 core-hours; a part then takes 873 seconds on
  average and up to 24,761.
- **F5, note: claims 2 and 4 and the base of claim 3 are joins of compiled parts, as
  #1306 and #1331 were.** The author says so in each folder.
  For claim 4 the family run ended with exit code 3, explained in `AUDIT.md` as a fault
  of the log reader and settled by a second reading; no build failed.
- **F6, note: the full check of claim 1 loads a small C library into Lean** when the
  machine’s map limit is below 100,000 (`tools/nomap.c`, 38 lines).
  Read here; it refuses `mmap` for part objects and does nothing else.
- **F7, note: the Lean packing is Göbel’s with the tilted row slid** by $(t, t)$,
  $t = 2 - \tfrac54\sqrt2$, against this repository’s witness.
  Both are valid; the value is the same.
- **F8, note: two custody checks were not made.** The manifest of the 260,618-file
  folder of claim 2, and the Zenodo archive against the commit.
- **F9, note: the reviewer is the lead producer’s model.**
- **F10, note: one module of claim 4’s transfer passed this lane’s memory limit.**
  `R50Price.lean` closes the nine painted prices by one kernel decision that needs more
  than 5 GiB here; a second module, `R27TileMirrors.lean`, needs more than 4 GiB.
  Neither is a defect.
  They bound what a reader with 8 GB can replay of claim 4 without the author’s compiled
  files, as three modules did for #1306.

## Questions for the Author

Recorded for the coordinator; this lane posts nothing on the issue.

1. Is there a run of `./verify.sh all` from sources on one machine, or is one planned?
2. Could the stock and the 21 lists be pinned as literals, with the `sift` command kept
   as the way they were found?
   The part statements would then be the same on every machine.
3. Are the logs of the second-machine comparison and of the C++ cross-check available?
   Which 3,698 cases did the C++ program leave?
4. For claim 4, are the ten archives of the family run available, so that a reader can
   repeat the release check?

## Open Questions for the Owner

This review decides none of these.

1. **The evidence class of $s(38)$.** The theorem is formal modulo 12,031 compiled
   evaluations that nobody but the author has run, and the author’s run was assembled
   from several machines.
   What class and rung does that earn, and may $n = 38$ be closed on it?
2. **Whether unreplayed `native_decide` evaluations are acceptable for an exact value,
   and what replay would be asked for.** The choices seen here: the full run (about
   2,950 core-hours); the stock plus a declared sample (37 core-hours and about a
   quarter core-hour a part, 3.67 for this lane’s twelve); an independent exclusion
   program run on a sample of cases, for which the engine of the #1363 review is a
   starting point that this lane did not try, and which cannot settle the cases the
   board allows without Lemma 5; or the author’s compiled files and logs, if offered.
   The author’s own C++ port left 3,698 cases at its limits.
3. **Credit and priority for claims 2, 3 and 4**, against T-439 and T-442 (de Winter),
   T-298 (Khalili and Gharabaghi) and the author’s own T-443. The issue says “no
   priority claim” for 2 and 3.
4. **Credit for the method of claim 1.** The issue names Göbel, Li and de Winter; de
   Winter’s `exclude.cpp` belongs to #1363.
5. **What claims 2, 3 and 4 become on the register.** T-428 and T-444 are formalization
   entries at `V0/C1` beside the optimality entries they formalize.
   Whether these three follow that pattern, and whether claim 4 changes anything about
   T-443, is open.
6. **The author’s request to close #1306 and #1331**, with their replays tracked on this
   side.
7. **Whether a reviewer of another system is wanted** before $n = 38$ is registered
   (F9).
8. **The nine literal cells of claim 4 and the four rectangle theorems**, which the
   issue mentions and this review did not examine.

## What Was Not Checked

- **Any of the 12,031 evaluations of claim 1**, and so the lower bound of $s(38)$ at any
  single case.
- **The soundness proofs of the search**, line by line.
  They type-check here; what they say was read at the level of the statements named in
  this review.
- `CellBase.lean`, the 12,028 part files, the joins and `IsOptimal38.lean` as compiled
  modules. `isOptimal_38` is therefore not a type-checked constant here.
- Lemma 4 (`end_bound_angle`) by hand.
- The author’s C++ cross-check and the second-machine comparison.
- **Claim 2 entirely**, beyond its statements, notes and release record; its manifest.
- **The $k^2 - 6$ family of `v1.1.1`** under claim 3.
- **The small turns and the 100 bands of claim 4**, and its generator, which was read
  for what it emits and not run.
- Of claim 4, also the nine literal cells $n = 522 \ldots 954$ and the four rectangle
  theorems.
- `leanchecker` or a second kernel on anything.
  The 1306 review used `nanoda`; this one did not.
- The Zenodo archive.
- The vendored Square Packing Archive files as works of their own.
- Priority: whether any of the four was published earlier elsewhere was not searched.
- Mathlib and the kernel themselves.

## What I Ran

| Run | Result | CPU |
| --- | --- | ---: |
| Self-tests of the three checkers | K0a to K0h as expected | under 1 min |
| `r1375_marks.py run` | cover proved, 64,643 boxes, none open | 1.3 s, and one trial before the freeze |
| `r1375_orbits.py count`, `sample`, `stock` | 45,379,620 and 11,349,632; twelve names drawn; no image of the packing in the stock | a few min |
| `r1375_gobel.py` on three packings, `r1375_slide.py` | all accepted; identical after the slide | under 1 min |
| Blobless clone, tag and tree reads, `r1375_extract.py` | four folders written out of Git objects, the 260,557-file one for 16 files only | about 2 min, and about 5 min lost to a stopped `git archive` |
| `r1375_custody.py` on three manifests | 280, 1,144 and 21 lines equal; a changed digit reported | under 1 min |
| `r1375_words.py` on four folders | counts as in [The Trust Base](#the-trust-base) | under 1 min |
| `r1375_rack.py`, `r1375_copy.py`, `r1375_times.py` | marks and mirrors equal; copied lines equal; the author’s times summed | under 1 min |
| Lean: 141 library modules of `s38/` | all built | 22.0 min |
| Lean: `R1375Conditional` | type-checks; three standard axioms | 4 s |
| Lean: `SubFiveReduction`, `R1375SubFive`, `R1375Controls` | type-check; reports as stated | 24 s |
| Lean: `R1375Reject` | refused, four type mismatches | 7 s |
| Lean: 51 modules of `k2minus7-family-lean/` from the pin, and one assumed copy | built | 8.6 min |
| Lean: `R50Price` three times, `R27TileMirrors` once | stopped on memory | 5.8 min |
| Lean: `R1375Family` | type-checks; three standard axioms | 4 s |

Python 3.14.7 for the checkers, the standard library and NumPy; the readers of source
files run under `python3 -I`. Lean took 37 CPU-minutes and the whole lane about 50,
against a budget of two CPU-hours.
No single computation reached the 30-minute limit.
`packing-validate --edit` passed on the branch, 71 of 71 steps, in 12 minutes of wall on
a loaded machine.

## Comparison With Earlier Reviews

**Against the review of #1306** (same author, $k^2 - 6$). The definitions are
byte-identical, so its bridge to a blind reference statement is reused and not repeated.
Its F1 recurs in kind: the formal claim rests on the author’s build record, and that
record is a join. Two things differ.
There the certificates were Lean source closed by `decide +kernel`, so a sample module
could be built as written; here the evaluations of claim 1 are compiled searches behind
a 37 core-hour stock.
And there the trust base was the kernel alone; here it is not.

**Against the review of #1331** ($k^2 - 7$). That review replayed the whole family
outside Lean, and the family is registered at `V3/C3`; the Lean transfer was audited by
reading.
This review adds a diff showing the transfer is unchanged and builds what it can
of it.

**Against the reviews of #1225 and #1286** (lower bounds for 38 by de Winter and
Gold14526). Those were strict lower bounds below the known packing.
This claim is of another kind, an exact value, and the standing verified bound is 0.127
below it.

**Beside the review of #1357** (FFMeat, $s(28)$ in Lean), which reached `main` on the
same day and was not used here.
By its own account that proof rests on 27 compiled evaluations, of which that lane
recomputed 9, and it leaves the owner the same question as F1. Here there are 12,031 and
none was run.

## Relation to the Import

Nothing is registered and no record is edited.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the source’s files, apart
from two short diffs against one module.
[The packet’s README](../../../packing/resources/web/vachharajani-1375-review-2026-12-23/README.md)
gives the steps to repeat each check and the timings seen here.
The owner questions are with bead `think-h50i`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
