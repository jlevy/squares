# Issue #1399, a Lean 4 Proof That s(k² − 8) = k for Every k ≥ 24 (Stage 4 Blind Review, 23 December 2026)

Plan, clean-room programs, this lane's Lean files, frozen digests and receipts of the
stage 4 review
[`docs/project/reviews/review-2026-12-23-asa-1399-k2-minus-8-exact-lean.md`](../../../../docs/project/reviews/review-2026-12-23-asa-1399-k2-minus-8-exact-lean.md).

Subject: issue [#1399](https://github.com/jlevy/squares/issues/1399) by `asa20261224`
(credit name “asa.jp”), which asks to register the Lean 4 theorems `SqCover.main` and
`SqCover.main_range`: s(k² − 8) = k for every integer k ≥ 24.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `asa20261224/squares-k2-minus-8` at `c393827610a703c1f017c534c4a9905e49971070`, tree `fa5e8ca1f9527329113a8fd8a3e0f0a742734e7b`, MIT, 156 files |
| `SHA256SUMS` | SHA-256 `53cf06772bf86f7dc42009f2151aeab5774654b52790dbe5bf64b5dd024608f5` |
| `PROOF.md` | SHA-256 `c0e3e8a9b899156304c89a30f67b346a5ebc033f0ba761d0763f32ab08ffc6c1` |
| `k24_k25/cover_k24.txt` | SHA-256 `8c2e7c319c57a6a060763c1ffe484814070b20c487d353c2b1818572209935ce` |
| `k24_k25/cover_k25.txt` | SHA-256 `8db0e1f96b58c1ad2a014ea8ae59068c1edf5d536d14114b9ff49b2fe702dec5` |
| `k26_and_up/cover_c8.txt` | SHA-256 `53ee92fa5f79652052f2798d2f90ecc67f8d60701cf9f74be3d6655220ee8ff7` |
| `lean/SqCover/Packing.lean` | SHA-256 `53fe71696b6ecd8b970adc31c2a7fd7ed0c6fcce9bb08f886bad72988730af0a` |
| `lean/SqCover/Main.lean` | SHA-256 `4a30eeceb5e9f17f862134772632bdc0e6ede29599ec3c7f8adaf5ca303a0987` |
| Toolchain | Lean 4.37.1 (`6be762c4573d467cf3159beda61a8e74cc269a36`); Mathlib `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf` |
| Standing witnesses | `corpus/n-325-1024/witnesses/v1/manifest.json`, SHA-256 `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5` |

**This packet keeps none of the source's files** (`OR-18`), apart from two short diffs:
`programs/lakefile-addition.diff`, the library entry added to the build copy of the
source's `lakefile.toml`, and `programs/reference-import.diff`, the one import line
changed in the lane's own reference file for the partial Mathlib cache.
The lane's Lean files quote the source's declaration names, and the modules under
`programs/R1399T/` restate 14 of its test statements.
`programs/issue-1399.json` and `programs/issue-1399-comments.json` are the issue as
read. The source is MIT.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls, the reference statement and the register comparison, before the source was cloned | `d7b0f11136` | `frozen/plan-frozen-digests.txt` |
| The clean-room certificate checker, before any Lean file or program of the source was opened | `9f9c3ff55e` | `frozen/checker-frozen-digests.txt` |
| Findings, while the replay was running | `c04f95972b` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |
| One finding added after the freeze, on the checkers at the pin | with the review | `frozen/findings-addendum.txt` |
| What the replay reached after the review | in the addendum pull request | [`replay-1399-2026-12-24/`](replay-1399-2026-12-24/README.md): all 54 evaluations `true`, and the theorem built from them |

The header of `frozen/checker-frozen-digests.txt` says what had been read before that
freeze, which trial runs were made before it, and which two faults of the checker were
repaired before it.

## Programs

Frozen before the source was cloned:

- `programs/plan.md`, `programs/controls-plan.json`: hypotheses H1 to H8, controls K1 to
  K10, the limits.
- `programs/R1399Reference.lean`: the claim in the lane's own words.
- `programs/r1399_register.py`: the claim against the standing witnesses and
  `results.yaml` (K1).

Frozen before the source's programs and Lean files were opened:

- `programs/r1399_measure.py`: reads a certificate; exact mass; exact measure of a
  polygon; the scan of every upright square; a sampler with exact rechecks; the planted
  controls K8, K9, K10. Modes `mass`, `upright`, `sample`, `controls`.

Written after that freeze:

- `programs/r1399_wall.py`: the sample repeated outside the centre of the pattern.
- `programs/r1399_edge.py`: the probe of the region of the source's Lemma 2.
- `programs/r1399_words.py`: the whole-token word search with its planted control (K5).
- `programs/r1399_custody.py`: `SHA256SUMS` against the files, with a changed digit
  (K6).
- `programs/R1399Bridge.lean`: `Packs ↔ Fits`, the interior of a tile, and the
  equivalence of the source's statements with the lane's (K2).
- `programs/R1399Conditional.lean`: the 54 evaluations as hypotheses about three
  arbitrary tables give the claim.
- `programs/R1399Controls.lean`, `programs/R1399Reject.lean`: K3 and K4.
- `programs/R1399T/`: the 14 tests that are not searches, one module each, and two
  planted false ones (`FalseMass24`, `FalseK24`).
- `programs/R1399Final.lean`: the bridge applied to the source's `main`, for a complete
  replay.
- `programs/r1399_replay.py`, `programs/r1399_schedule.py`: one evaluation per process,
  cheapest first, under the lane's load rule; `programs/author-seconds.json` is the
  order, from the times in the source's `lean/build.log`.
- `programs/r1399_table.py`: the review's replay tables, from the log.

## Receipts

| File under `out/` | What it is |
| --- | --- |
| `register.json` | K1: 81 counts, no contradiction |
| `custody.json` | K6 |
| `words.json` | K5 and the counts of the trust base |
| `mass-*.json` | exact masses and symmetries |
| `upright-*.json` | the upright scans |
| `sample-*.json`, `wall-*.json`, `edge-*.json` | the samples, with their exact rechecks |
| `controls-*.json` | K8, K9, K10 |
| `lean/build-kernel-only.log` | the build of `SqCover.Theorem` and `SqCover.LargeTheorem` |
| `lean/build-lane-modules.log` | the bridge, the conditional theorem and the controls, with their axiom reports |
| `lean/build-reject.log` | the four refused statements |
| `nanoda/` | the configuration and output of the second checker on the two conditional theorems, the SHA-256 of the export file, and the refused control |
| `c-checker-k24.log` | the source's exact C checker, compiled here, on the certificate for k = 24, with its timing |
| `replay/replay.jsonl` | one line per evaluation: target, exit code, CPU seconds, wall seconds, the end of Lake's output |

## To Repeat

All Python is 3.14, standard library only; the programs that read the source run under
`python3 -I`. `SRC` is the source written out of Git at the pin, in a directory of its
own.

```bash
python3 r1399_register.py MANIFEST.json packing/frontier/results.yaml out/register.json
python3 -I r1399_custody.py SRC/SHA256SUMS SRC
python3 -I r1399_measure.py mass SRC/k24_k25/cover_k24.txt 24
python3 -I r1399_measure.py mass SRC/k26_and_up/cover_c8.txt 26 27 28 29 30 40 100
python3 -I r1399_measure.py upright SRC/k24_k25/cover_k24.txt 24
python3 -I r1399_measure.py sample SRC/k24_k25/cover_k24.txt 24 400000 1399 OUT.json
python3 -I r1399_measure.py controls SRC/k24_k25/cover_k24.txt 24 OUT.json
python3 -I r1399_wall.py SRC/k26_and_up/cover_c8.txt 27 400000 1399 OUT.json
python3 -I r1399_edge.py SRC/k26_and_up/cover_c8.txt 27 1500000 1399 OUT.json
```

Lean, in a copy of `SRC/lean` with the lane's files under `r1399/` and the library
entry of `programs/lakefile-addition.diff`, after `lake exe cache get` for the 14
Mathlib modules the source imports; every command with an empty environment and no
network:

```bash
lake build SqCover.Theorem SqCover.LargeTheorem        # kernel only
lake build R1399Bridge R1399Conditional R1399Controls  # axiom reports in the output
lake build R1399Reject                                 # must fail: four type mismatches
lake env leanexport SqCover.LargeTheorem SqCover.Theorem -- \
  SqCover.isLeast_large SqCover.isLeast_of_tests > conditional.export
nanoda_bin conditional.json
python3 -I r1399_schedule.py BUILD TOOLCHAIN_BIN HOME replay.jsonl QUEUE CAP STOP
lake build R1399Final                                  # after all 40 searches
```

Timings seen here are in the review, under “What I Ran”.
