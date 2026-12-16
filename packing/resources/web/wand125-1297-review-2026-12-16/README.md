# Issue #1297, a Lean 4 Proof of s(11) and of the Eight Optimal Layouts (Stage 4 Blind Review, 16 December 2026)

Plan, clean-room checkers, replay driver, frozen digests and receipts of the stage 4
review
[`docs/project/reviews/review-2026-12-16-wand125-1297-n11-lean-eight-layouts.md`](../../../../docs/project/reviews/review-2026-12-16-wand125-1297-n11-lean-eight-layouts.md).

Subject: issue [#1297](https://github.com/jlevy/squares/issues/1297) by `wand125`, which
asks to register the folder `lean/n11-four-sections` of `wand125/square-packing` at
commit `e2c24cabb4c599878e75315a4e96ab9d556e2cb8` (tree
`053a2ce051e101eddbfee5b52eb488b3aeac78aa`, 163 files) as a Lean 4 formalization of
`T-060` and `T-112`. `programs/issue-1297.json` and `programs/issue-1297-comments.json`
are the issue as read.

**This packet holds none of the source's files.** The folder states no licence for its
new material, and the review needs only digests. `out/after-freeze/custody-n11-four-sections.sha256`
has the SHA-256 of each of the 163 files; fetch the commit to reproduce.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before the proof was opened | `b2e043d55f` | `frozen/plan-frozen-digests.txt` |
| Clean-room checkers and self-test receipt frozen before the source's programs were opened | `2510756f86` | `frozen/checker-frozen-digests.txt` |
| Findings frozen, with the post-freeze programs and receipts, before the review prose and before reading earlier reviews of either result | `400bd118b3` | `frozen/findings-frozen-digests.txt` |

Verify from this directory with `shasum -a 256 -c frozen/<file>`.

Deviations from `programs/plan.md`:

- The replay is partial. 72 of the 114 modules were compiled; the chain stopped at
  `Run960`, which the session's memory limit killed, and the remaining 41 were not
  reached. The plan allowed a build only if it fitted the budget, and the full chain
  does not fit this host: about ten minutes and 10 GiB per `Run` module, 33 of them.
- `programs/r1297_selftest.py` was changed after its freeze, and no longer matches
  `frozen/checker-frozen-digests.txt`: its table of Lean samples for K0k and K0l moved,
  unchanged, into `programs/k0k-token-samples.json`, because the repository's check for
  browser code in Python strings reads `=>` in a string as JavaScript. The frozen file
  is at commit `2510756f86`. Rerun after the change, it wrote a byte-identical
  `out/selftest.json`. `frozen/after-freeze-digests.txt` has the new digests.
- The plan did not include a kernel replay. After the findings freeze the toolchain's
  `leanchecker` was run on the compiled objects except `Run0`; all 71 pass.
- The source's own driver `Kit/verify.py` was not used; `programs/r1297_build.py` was
  written here in its place.
- The findings were frozen while the witness chain was still compiling. What the chain
  did afterwards is in `out/after-freeze/replay-chain.json` and in the review, and is
  not a finding.
- Files added after the findings freeze, and so not in its digest list:
  this README, `programs/k0k-token-samples.json`, `programs/r1297_replay.py`,
  `out/after-freeze/replay-chain.json`, `out/after-freeze/replay-leanchecker.json` and
  `out/after-freeze/receipts-check.json`; `frozen/after-freeze-digests.txt` lists all but
  the README, with the changed self-test.

## Programs

Frozen before the source's programs were opened:

- `programs/r1297_endpoint.py` (R1) decides whether a number given as a rational
  function of a root of an integer polynomial in an interval is the record's `T`, by
  exact polynomial arithmetic: resultant, factorisation, Sturm counts and a refined
  enclosure. No digits are compared.
  From `packing/`: `uv run --frozen --all-extras --group dev python <program> SPEC.json`.
- `programs/r1297_layouts.py` (R2) builds the eight images of the project's exact Trump
  packing (`cases/trump11/packing.py`) over `Q(u)`, verifies each with
  `sqpack.verify.verify_packing` under the exact sign, and decides whether a list of
  layouts given as expressions over the same field is that set of eight, as unlabelled
  layouts. It also places `W-known-best-n011` among the images.
  From `packing/`: `PYTHONPATH=. uv run --frozen --all-extras --group dev python <program> LAYOUTS.json`.
- `programs/r1297_lean_scan.py` (R3) counts trust-relevant tokens, `set_option` keys,
  imports, lines and bytes in a directory of `.lean` files, with comments and strings
  removed. `python3 r1297_lean_scan.py DIRECTORY [OUT.json]`.
- `programs/r1297_selftest.py` runs K0a to K0l and writes `out/selftest.json`.
  From `packing/`, with `PYTHONPATH=.`; it printed all twelve as passing.

Written after that freeze, once the source had been read:

- `programs/r1297_transcribe.py` holds, typed by hand with the line each comes from,
  the source's polynomial, interval, `side`, `pose`, `turn` and `sw`, and writes the
  inputs of R1 and R2 and one mutant of each (K1, K2).
- `programs/r1297_build.py` is the replay driver. For each module of `Kit/ORDER.tsv` in
  order it checks the source file's SHA-256 against the table, runs
  `lean -j2 -R SRC -o OUT/M.olean -i OUT/M.ilean SRC/M.lean` under `/usr/bin/env -i`
  with only `PATH`, `HOME` and `LEAN_PATH`, and records exit code, wall time, the
  object's SHA-256 and the tail of the output. `--audits` and `--audit` elaborate audit
  inputs afterwards and keep their output. It resumes from its receipt.
- `programs/r1297_replay.py` hands each compiled object to the toolchain's
  `leanchecker`, one module per process, under the same bare environment with the
  toolchain's `bin` first on `PATH`, after one control (a missing module must fail).
- `programs/r1297_mutants.py` writes the five inputs of control K3 from the source's
  `Kit/audit/CheckTriGeo.lean`. The inputs are derived from the source and not kept;
  their digests are in `out/after-freeze/replay-mutants.json`.
- `programs/r1297_receipts.py` holds the receipts against the source's own tables:
  the import closure against `Kit/ORDER.tsv` (K4), `evidence/axioms.tsv` (K5), each
  object digest against the two builds of `evidence/builds.tsv`, and each
  `#print axioms` answer against the author's row.

The closure receipt comes from the project's own tool, run from `packing/` on the
clone: `python -m devtools.lean_closure CLONE --commit e2c24cab… --root
lean/n11-four-sections/Kit/src TriFinal --json OUT.json`. The source's `lakefile.toml` declares
no library, so the receipt's toolchain and package fields are empty; the closure and the
escape counts do not depend on them.

## Receipts

- `out/selftest.json`: K0a to K0l.
- `out/after-freeze/custody-n11-four-sections.sha256`: the source folder, file by file.
- `out/after-freeze/lean-scan-src.json`, `lean-scan-audit.json`: R3 on `Kit/src` (114
  files, 6,819 lines, 1,725,253 bytes; `decide` 259, of which `decide +kernel` 205;
  `instance` 2; every other token 0) and on `Kit/audit` (7 files, 157 lines).
- `out/after-freeze/lean-closure-trifinal.json`: 114 modules, none missing, 17 external
  imports, all of Mathlib, every escape count 0.
- `out/after-freeze/source-endpoint.json`, `endpoint.json`: R1 on the source's `T`:
  `same_number: true`; the mutant `4 + 7p` is refused.
- `out/after-freeze/source-layouts.json`, `layouts.json`: R2 on the source's eight
  layouts: each valid, the set equal to the eight images.
  `source-layouts-mutant.json`, `layouts-mutant.json`: one tile moved by `1e-9` is
  refused.
- `out/after-freeze/replay-geometric.json`: 62 modules, all exit 0, and the audits
  `AuditNat`, `CheckGuard`, `CheckPatch`, `CheckSolve`, `CheckTriGeo` with their
  output.
- `out/after-freeze/replay-mutants.json`: control K3; the unchanged audit exits 0 and
  the four mutants exit 1 with a type mismatch.
- `out/after-freeze/replay-chain.json`: the whole order: 72 modules exit 0 (the 62 above, `TriSeed`,
  `TriSeed58`, seven `TriGate58` modules and `Run0`), `Run960` exit -9, 41 not reached;
  five audits pass and `CheckResolved` and `CheckFinal` are skipped.
- `out/after-freeze/replay-leanchecker.json`: `leanchecker` on 71 modules, all exit
  0, 1,324 s; `Run0` skipped; the control fails as it should.
- `out/after-freeze/receipts-check-at-freeze.json` and `receipts-check.json`:
  `r1297_receipts.py` at the findings freeze and at the end.

The Lean toolchain reports `Lean (version 4.29.0-rc8, x86_64-unknown-linux-gnu, commit
513160ea59dfd60defec325636bbc5215a8a6e7e, Release)`; Mathlib is at
`698d2b68b870f1712040ab0c233d34372d4b56df`, fetched with `lake exe cache get` in a copy
of the source's `Kit/env`.

## For a Second Pass

A full replay needs the pinned toolchain and the Mathlib cache (about 11 GB of disk
here; the author asks for 20 GiB free), a host with well over 10 GiB of memory to spare,
and on this host more than five hours: `Run0` took 599 s and peaked near 10 GiB of
resident memory. Resume `r1297_build.py` with the same receipt path and it skips what is
done, and `r1297_replay.py` replays what it built.
