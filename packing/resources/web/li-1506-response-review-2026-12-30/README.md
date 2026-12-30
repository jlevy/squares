# Response Review of jlevy/squares#1506 at `a6a3603`: Programs and Receipts

Lane `lane-r1506b` (bead `think-d36k`, 30 December 2026). This packet holds the programs
and receipts of the
[response review](../../../../docs/project/reviews/review-2026-12-30-li-1506-response.md)
of Xingchen Li’s commit
[lixc21/square-packing@a6a3603e](https://github.com/lixc21/square-packing/tree/a6a3603ede7bb017d347fc2098c80bb73d2e2c48),
which answers this project’s
[stage 4 review](../../../../docs/project/reviews/review-2026-12-30-li-1506-three-phase-waste.md)
of the first commit, `4070f3cc`.

**No file of the source and no build product is kept here.** The source is MIT for the
Lean code and CC BY 4.0 for the manuscript; retaining it belongs to stage 2. The
receipts hold the digests of its 40 files, and the programs are this lane’s own.

## Source and Pins

| Item | Value |
| --- | --- |
| Source | `https://github.com/lixc21/square-packing`, commit `a6a3603ede7bb017d347fc2098c80bb73d2e2c48` |
| Compared with | `4070f3cc76f126a5db341c4f28f7589e13ab83e0`, the pin of the first review |
| Toolchain | `leanprover/lean4:v4.36.0` (commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`), Lake 5.0.0, elan 4.5.0 |
| Mathlib | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, with its prebuilt cache (9,117 files) |
| Other packages | eight, at the revisions of the source’s `lake-manifest.json` (`receipts/packages.txt`) |
| Hosts used | `github.com`, `releases.lean-lang.org` and Mathlib’s cache, each tried once |
| The author’s comment | `receipts/issue-comment.txt`: id, times, length and SHA-256; the body is not kept |

## What Ran

The network phase ran under `env -i` with the session’s proxy variables and no
credential. Every later step ran under `env -i` inside `unshare -n`, pinned to two cores
with `taskset`. The source’s tactic proofs ran inside the Lean build and nowhere else;
no script of the source was run.

| Program | What it does | Result |
| --- | --- | --- |
| `programs/r1506b_setup.sh` | installs elan and the pinned toolchain, lets Lake fetch the nine packages, fetches Mathlib’s cache | exit 0 (`receipts/setup.log`) |
| `programs/r1506b_build.sh` | `lake build --wfail SquarePacking SquarePacking.Axioms`, the command of the source’s workflow, with no network | exit 0, 5,812 jobs (`receipts/build.log`, `receipts/build-run.log`) |
| `programs/r1506b_probe.sh` | runs the probe and the three controls below against the built library | probe 0; controls 1, 1, 1 |
| `programs/r1506b_axioms.lean` | a plain file: `#print axioms` and `#check` for 43 theorems, `#print` for 21 definitions, and nine examples that must elaborate | exit 0; 43 of 43 on `[propext, Classical.choice, Quot.sound]` (`receipts/axioms.txt`) |
| `programs/r1506b_control_sorry.lean` | control 1: a false bound closed by `sorry`, under the source’s guard form | exit 1, `sorryAx` named (`receipts/control-sorry.txt`) |
| `programs/modctl/R1506bCtl/` | control 2: the same across a `public import` between two `module` files; `C.lean` prints what `B.lean` guards | `A` 0, `B` 1, `C` 0 (`receipts/control-module.txt`) |
| control 3, inside `r1506b_probe.sh` | the source’s `Axioms.lean` copied to a temporary directory, unchanged and with `Quot.sound` struck from the expected message on line 13 | unchanged 0, mutant 1 (`receipts/control-axioms-file.txt`) |
| `programs/r1506b_lean_constants.py` | exact `Fraction` values of every named real constant, after checking that each of 44 transcribed fragments is in the source verbatim | 20 of 20 checks (`receipts/lean-constants.json`) |
| `programs/r1506b_manuscript_audit.py` | the displayed formulas of `paper/main.tex` in double precision: Lemma 2.3, Table 2, Section 6, Corollary A.1; Corollary 3.5 and Section 3 on grids | 143 of 143 checks, 36 of them sampled (`receipts/manuscript-audit.json`) |
| `programs/r1506b_scan.py` | counts 35 escape tokens and every `set_option` in the `.lean` files, comments and strings removed; lists every file with bytes and SHA-256 | 0 hits at both pins (`receipts/scan-a6a3603.json`, `receipts/scan-4070f3c.json`) |

## Timing

| Step | Wall | CPU (user + sys) |
| --- | ---: | ---: |
| toolchain, packages and cache | 79 s | 134 s |
| the build, two cores | 2,186 s | 3,739 s |
| probe and controls, one run | 16 s | 16 s |
| the three Python programs | seconds | seconds |

The build started at 2026-12-30T17:59:10Z and ended at 18:35:35Z.

## Reading the Receipts

- **Paths are rewritten.** In the logs the scratch directory of the run is replaced by
  `WORK` (toolchain, home and project), `PROGRAMS` (this packet’s `programs/`) and
  `SCRATCH`; paths inside the project are relative to its root.
  Nothing else in them is edited, with one exception: one line of download progress in
  `setup.log`, 8,343 characters long, is replaced by a note in brackets.
- **`axioms.txt` is the probe’s whole output**: 43 axiom lines, 43 statements, 21
  definitions, then five statements and the envelope again with numeral types shown, where an
  exponent reads as `(3 / 5 : ℝ)`.
- **`build.log` has no warning and no error.** Its 29 `info:` lines are 26 suggestions
  `Try this: ring_nf` and three notes from `linarith`’s preprocessing.
- **`setup.log` has one refusal**: elan’s check for its own update got HTTP 403. The
  install does not need it, and nothing was done about it.
- **The JSON receipts are one record per line.**
  `receipts/source-diff.txt` is `git log`, `git diff --stat`, `--numstat` and
  `--name-status` between the two pins.
- **A sampled check is not a proof.** In `manuscript-audit.json` the 36 results with
  `"note": "sampled"` are suprema over grids.

## Reproduction

With the source exported at `a6a3603` into `$W/proj` (`git archive` of a clone), and
this packet at `$PKT`:

```bash
bash "$PKT/programs/r1506b_setup.sh" "$W"            # network: elan, toolchain, cache
bash "$PKT/programs/r1506b_build.sh" "$W"            # offline: the build
bash "$PKT/programs/r1506b_probe.sh" "$W" "$PKT/programs" "$OUT"   # offline: probe, controls
```

`r1506b_build.sh` writes its logs under `$W/logs`, which must exist.
The Python programs need only the standard library, and run from `packing/` as the
project runs Python:

```bash
uv run --frozen python -I "$PKT/programs/r1506b_lean_constants.py" "$W/proj"
uv run --frozen python -I "$PKT/programs/r1506b_manuscript_audit.py"
uv run --frozen python -I "$PKT/programs/r1506b_scan.py" "$W/proj" a6a3603ede7bb017d347fc2098c80bb73d2e2c48
```

Each prints its receipt on standard output.
`r1506b_scan.py` reads every file under the directory it is given, so point it at a
clean export, before any build.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
