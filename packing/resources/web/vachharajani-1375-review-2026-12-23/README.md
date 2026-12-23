# Issue #1375, Lean 4 Proofs of s(38) = 6 + √2/2, s(317) = 18, s(477) = 22 and Two Families (Stage 4 Blind Review, 23 December 2026)

Plan, clean-room programs, this lane's Lean files, frozen digests and receipts of the
stage 4 review
[`docs/project/reviews/review-2026-12-23-vachharajani-1375-s38-and-families-lean.md`](../../../../docs/project/reviews/review-2026-12-23-vachharajani-1375-s38-and-families-lean.md).

Subject: issue [#1375](https://github.com/jlevy/squares/issues/1375) by
`pj-mathematician` (Poojan Vachharajani), which asks to register four Lean 4 theorems:
`isOptimal_38`, `isOptimal_317` with `isOptimal_477`, `isOptimal_sq_sub_five_from_nine`
and `isOptimal_sq_sub_seven_from_twentytwo`.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `pj-mathematician/square-packing-proofs` at `49a0236ef76e743530e7176fc373e141ca311e1f` (tag `v1.5.0`), tree `2b24f91a7f1e5cb13efce5e3cc4c44ac80ccc6d5`, Apache-2.0 |
| Tag `v1.4.0` | commit `aec8b4a3f8841665944851c0e36f079c0c1041b9`, tree `b1f75dba626120a032860744ff56b98853d2b1f5` |
| `s38/` | tree `4c333631d8fbbd683e4998d27eddef608e61d215`, 281 files; `MANIFEST.sha256` has SHA-256 `d166227813023c9ed053627b23753b810812537c65aac7d69367336c9f886942` |
| `k2minus7-cells-317-477/` | tree `0c8f18e09fe1bb76f043cc3dd55ff695e8c7e011`, 260,618 files |
| `k2minus5/` | tree `018f953dd27cf84641fc0b872192cebd2334d6e9`, 22 files; `SHA256SUMS` has SHA-256 `229e387dfb4c203a2b4cbe26ec4d5e1efe866a20bcbd694410ce2783c30c8bba` |
| `k2minus7-family-lean/` | tree `c5afd02daa33aba682fda46c5513d2a17811f0b6`, 1,145 files; `MANIFEST.sha256` has SHA-256 `0a46afb3c153c8ae951e17b779699f456c4f8305e747189c6261c08d620e73bf` |
| Toolchain | Lean 4.36.0; Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` |

**This packet keeps none of the source's files** (`OR-18`), apart from two short diffs
against one module, `programs/r50price-split.diff` and `programs/r50price-assumed.diff`.
It holds this lane's programs and Lean files, which quote the source's declaration
names and repeat eight definition lines of `CellBase.lean`, and receipts.
`programs/issue-1375.json` and `programs/issue-1375-comments.json` are the issue as
read. The source is Apache-2.0.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan and controls, before the source was cloned | `83cfea27c7` | `frozen/plan-frozen-digests.txt` |
| Three clean-room checkers and their self-tests, before any Lean file or program of the source was opened | `f3477fe9f3` | `frozen/checker-frozen-digests.txt` |
| Findings, while the Lean builds were running | `3b557b682b` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |
| What the builds reached, and the deviations from the plan | with the review | `frozen/replay-addendum.txt` |

The header of `frozen/checker-frozen-digests.txt` says what had been read before that
freeze, and that one trial run of `r1375_marks.py` was made before it.

## Deviations From the Plan

They are D1 to D5 of `frozen/replay-addendum.txt`. In short: the declared sample of
twelve evaluations was drawn and none was replayed, because the format has no
certificates and the stock costs 37 core-hours first; the control K1 sees the
evaluation's own axiom name where the plan expected `Lean.ofReduceBool`; the control
K0h plants a stock set, there being no certificate to corrupt; no second kernel was
used; and about five CPU-minutes were lost to a stopped `git archive`.

## Programs

Frozen before the source's programs were opened:

- `r1375_gobel.py`: exact checker for a packing of unit squares over ℚ(√2), with its
  own construction of Göbel's packing; `check`, `build`, `compare`, `selftest`.
- `r1375_marks.py`: exact branch-and-bound for the 45-mark cover; `run`, `selftest`.
- `r1375_orbits.py`: case counts, the declared sample, the stock read as data;
  `count`, `sample`, `stock`, `selftest`.

Written after that freeze:

- `r1375_extract.py`: writes files out of Git objects that are present, without a
  checkout and without fetching.
- `r1375_lean_packing.py`, `r1375_slide.py`: the hand transcription of the Lean
  packing, and its slide onto the repository's construction.
- `r1375_rack.py`: the Lean table of marks and the two mirrors against the
  transcription the cover program used.
- `r1375_custody.py`, `r1375_words.py`: manifest comparison with its planted defect
  (K5), and the frozen word list over a folder (K4).
- `r1375_times.py`: sums the author's `receipts/parts.tsv`.
- `r1375_closure.py`, `r1375_lean.py`, `r1375_replay_summary.py`: import closure of a
  module, the driver that elaborates one module at a time under a memory guard, and
  the summary of its logs.
- `r1375_copy.py`: the eight definitions and four hypotheses of
  `R1375Conditional.lean` against `CellBase.lean` and `parts/Part.txt`.

Lean files of this lane:

- `R1375Conditional.lean`: `IsOptimal 38 (6 + √2/2)` from the two tables, the stock
  evaluation and the evaluation of every part, as hypotheses.
- `R1375SubFive.lean`: claim 3 from the family for k² − 6.
- `R1375Family.lean`: claim 4 from the side-23 cover and the table of nine prices.
- `R1375Controls.lean`, `R1375Reject.lean`: controls K1 and K3.

## Receipts

- `out/selftest-*.json`: K0a to K0h.
- `out/marks-cover.json`, `out/rack-vs-transcription.json`: Lemma 1.
- `out/case-counts.json`, `out/sample.json`, `out/author-times.json`: the cases, the
  declared sample and what it cost in the author's record.
- `out/lean-packing-38.json`, `out/lean-packing-38-check.json`,
  `out/repository-gobel-38.json`, `out/lean-vs-repository.json`,
  `out/lean-slide-vs-repository.json`: the upper side.
- `out/stock-lean-packing.json`: the stock against the packing.
- `out/custody-*.json`, `out/words-*.json`: manifests and word search.
- `out/cellbase-copy.json`: the copied lines.
- `out/lean/log-*.jsonl`: one line a Lean run, with the SHA-256 of the source file,
  exit code, CPU time and largest anonymous memory. `s38` is claim 1, `k5` claim 3 and
  the controls, `fam` claim 4. In `log-fam.jsonl` the row of `SqPack.Draft.R50Price`
  that built has the digest of this lane's assumed copy, not of the source's file.
- `out/lean/summary-*.json`: modules built, runs stopped, every axiom report grouped
  by its list.
- `out/lean/R1375*.out`: what Lean printed for this lane's five files.

## To Repeat

All commands run with no network. `SRC` is a directory holding the source's folder
written out of Git at the pin, `TOOLCHAIN` a Lean 4.36.0 toolchain and `PACKAGES` the
`.lake/packages` of a Mathlib built at `fc4f59e5`.

```bash
# The clean-room checks: seconds to a few minutes, any CPython 3.12 or later with NumPy.
python3 -I programs/r1375_gobel.py selftest
python3 -I programs/r1375_marks.py selftest && python3 -I programs/r1375_marks.py run
python3 -I programs/r1375_orbits.py selftest && python3 -I programs/r1375_orbits.py count

# Custody and word search.
python3 -I programs/r1375_custody.py SRC/s38/MANIFEST.sha256 SRC/s38
python3 -I programs/r1375_words.py programs/controls-plan.json SRC/s38 .lean,Part.txt,Late.txt,Rest.txt

# The library of claim 1 and the conditional theorem: 22 CPU-minutes, under 1 GB.
python3 -I programs/r1375_closure.py SRC/s38/lean/SqPack --json closure.json \
  SqPack.T3.Opus.Engine.Ranges SqPack.T3.Opus.Engine.Images SqPack.T3.FamilyTable
python3 -I programs/r1375_lean.py TOOLCHAIN PACKAGES SRC/s38/lean/SqPack LIB LOG.jsonl \
  5242880 1700 MODULES... R1375Conditional=programs/R1375Conditional.lean
```

`MODULES...` is the list of `closure.json` in its order.
The driver's options are the `leanOptions` of the source's lakefiles; for the family
folder set `R1375_EXTRA=-DmaxHeartbeats=0`, its `weakLeanArgs`.

**What stopped here.** `SqPack/Draft/R50Price.lean` of the family folder passed 5 GiB
of anonymous memory, and `SqPack/Draft/R27TileMirrors.lean` passed 4 GiB after 188
CPU-seconds. A machine with 16 GB free should build both.

**What a full replay costs, by the author's figures.** Claim 1: `./verify.sh all`,
about 2,950 core-hours, of which 37 for the library and the stock, which `part` and
`sample` also need first. Claim 4: `tools/run_all.sh`, 546 CPU-hours for the row
modules, up to 28.5 GB for one process, 100 GB of disk. Claims 2 and 3: the builds of
`k2minus7-cells-317-477/` and `k2minus6-k9/`, 260,557 and 231,887 files.
