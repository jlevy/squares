# Stage 4 Review, First Slice, of jlevy/squares#1535 at `098ae00`: Programs and Receipts

Lane `lane-r1535` (bead `think-w0kt`, 31 December 2026). This packet holds the programs
and receipts of the
[first slice of the stage 4 review](../../../../docs/project/reviews/review-2026-12-31-karakus-1535-square-covering-lean.md)
of Hakan Karakuş’s square-covering library,
[Hakkush-07/square-packing@098ae007](https://github.com/Hakkush-07/square-packing/tree/098ae007992d0569d616e00ca7e20a57f3987fcb):
the Lean build, the axiom audit, and the definitions and statements read against issue
1535, G-021, Q-008 and the Karabash–Soifer conjecture as published.

**No file of the source and no build product is kept here.** The source is Apache-2.0
for the Lean code and CC BY 4.0 for the manuscripts; retaining it belongs to stage 2.
The receipts hold the SHA-256 of each of its 3,603 files, and the programs are this
lane’s own.
The PDF that states the conjecture carries no open licence and is not kept either:
`receipts/conjecture-source.txt` has its URL, size and digest.

## Source and Pins

| Item | Value |
| --- | --- |
| Source | `https://github.com/Hakkush-07/square-packing`, commit `098ae007992d0569d616e00ca7e20a57f3987fcb`, tree `60248bff8d3f8aa395fcf993c2c2b5e453e3078e` |
| Files | 3,603, listed in `receipts/source-files.sha256.gz`; the unpacked listing has SHA-256 `55ff28ee9aae4500a8c8d10147ab5e669f79cb4a407aff95fa6b36ffd3eb49b6`, and the files were identical after the last run |
| Toolchain | `leanprover/lean4:v4.36.0` (commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`), Lake 5.0.0, elan 4.5.0 |
| Mathlib | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, with its prebuilt cache (9,117 files) |
| Other packages | eight, at the revisions of the source’s `lake-manifest.json` (`receipts/packages.txt`) |
| Hosts used | `github.com`, `releases.lean-lang.org`, Mathlib’s cache and `www.wfnmc.org`, each as needed; `api.github.com` refused the source’s CI run once and was not asked again |
| The issue | `receipts/issue.txt`: number, times, length and SHA-256 of the body; the body is not kept |

## What Ran

The network phase ran under `env -i` with the session’s proxy variables and no
credential. Every later step ran under `env -i` inside `unshare -n`, pinned to three
cores with `taskset`. The source’s tactic proofs ran inside the Lean build.
One script of the source ran, `verification/replay.sh`, after its Python file had been
read.

| Program | What it does | Result |
| --- | --- | --- |
| `programs/r1535_setup.sh` | installs elan and the pinned toolchain, lets Lake fetch the nine packages, links Mathlib’s build directory into a memory file system, fetches Mathlib’s cache | exit 0 (`receipts/setup.log`) |
| `programs/r1535_build.sh` | `lake build` of the given target with no network; the source’s workflow builds the default target, `SquarePacking` | four passes: exits 1, 137, 0, 0; 2,905 modules; the last ends “Build completed successfully (24061 jobs)” (`receipts/build-pass*.log*`, `receipts/build-run.log`) |
| `programs/r1535_janitor.sh` | disk guard during the build: deletes Lake’s per-module `setup.json` three minutes after it is written | ran for 65 minutes (`receipts/janitor.log`) |
| `programs/r1535_low_memory.sh`, `programs/r1535_set_aside.py` | the record of pass 3: Mathlib build files outside one module’s import closure archived, the module built alone, the files restored | 95,550 files set aside and restored (`receipts/low-memory.txt`) |
| `programs/r1535_probe.sh` | runs every Lean step below against the built library | see each row (`receipts/probe.log`) |
| step `source` | the source’s `verification/Imports.lean`, `Axioms.lean` and `Signatures.lean` as written | 0, 1, 1: the last two stop at “failed to read file” (`receipts/source-*.txt`) |
| `programs/r1535_two_imports.py`, step `two` | the same two files with line 1 replaced by two narrower import lists, and a report of which checks pass under which | 3,126 of 3,126 guards and 1,029 of 1,029 examples pass under one list or the other (`receipts/two-imports.json`, `receipts/two/`) |
| step `replay` | the source’s `verification/replay.sh --jobs 3` | exit 1: stops at the root module after 29 (`receipts/source-replay.txt`) |
| `programs/r1535_replay.py`, steps `replay-all` and `replay-again` | the source’s replay program, read from its file at run time, on every module without stopping; then the modules killed for memory, alone | 2,902 of 2,905 in the full run; `Finite.Goebel.FixedFraction` passes alone; `Finite.FineGrid.Certificate` passes alone after the Mathlib files outside its closure were deleted; the root `SquarePacking` cannot be loaded and declares nothing (`receipts/replay.jsonl.gz`, `receipts/replay-again.jsonl`, `receipts/replay-certificate.jsonl`) |
| `programs/r1535_axioms.lean` | `#print axioms` for 82 theorems | exit 0; 82 of 82 on `[propext, Classical.choice, Quot.sound]` (`receipts/axioms.txt`) |
| `programs/r1535_all_axioms.lean` | the union of the axioms of every constant of every project module in the covering closure | 13,744 constants in 1,294 modules; the same three axioms (`receipts/all-axioms.txt`) |
| `programs/r1535_statements.lean` | `#check` for 67 statements, 21 of them again with numeral and coercion types shown; `#print` for 34 definitions | exit 0 (`receipts/statements.txt`) |
| `programs/r1535_instances.lean` | 32 examples and one theorem that restate a definition or a claim in elementary terms, or instantiate it, and must compile | exit 0; the theorem is on the three axioms (`receipts/instances.txt`) |
| `programs/r1535_control_sorry.lean` | control 1: a false statement closed by `sorry`, under the source’s guard form | exit 1, `sorryAx` named (`receipts/control-sorry.txt`) |
| `programs/modctl/R1535Ctl/` | control 2: the same in a compiled `module` file, guarded from a plain file through an import | `A` 0, `B` 1, `C` 0 (`receipts/control-module.txt`) |
| controls 3 and 4, inside `r1535_probe.sh` | the source’s guard for `extra_not_sqrt`, unchanged and with `Quot.sound` struck from the expected message | 0 and 1 (`receipts/control-guard-*.txt`) |
| `programs/r1535_scan.py` | counts 38 escape tokens and every `set_option` in the `.lean` files, comments and strings removed, for the whole tree, the covering closure and the covering directory | 0 hits in the closure; 19 outside it (`receipts/scan.json`) |
| `programs/r1535_closure.py` | the project modules a root imports, read from `import` lines | 1,297 for `SquarePacking.SquareCovering`; 119 for `Order` (`receipts/closures.jsonl`) |
| `programs/r1535_constants.py`, `programs/r1535_anchors.json` | checks 60 of the review’s file-and-line citations, listed in the JSON file, against the tree; encloses the constants in exact arithmetic; finds where the explicit bounds first say something | 60 of 60; exit 0 (`receipts/constants.json`) |
| `programs/r1535_mathlib_closure.py` | measures which Mathlib build files the project never imports | none: one vendored file imports all of Mathlib |

## Three Things a Reader Should Know About These Runs

**The disk was short.** About 3 GiB was free.
Mathlib’s unpacked build, 6.8 GiB, lived on a memory file system, reached through a
symbolic link from `proj/.lake/packages/mathlib/.lake/build`. `r1535_janitor.sh` deleted
Lake’s `setup.json` files, which `lean` reads once at start-up, and four static
libraries of the toolchain that only linking uses were removed by hand
(`libLean.a`, `libInit.a`, `libStd.a`, `libLake.a`). None of this touches an `.olean`.

**The memory was short.** The memory file system counts against the session’s limit of
13.4 GiB. `SquarePacking.Finite.FineGrid.Certificate` was killed while compiling, at
5.6 GiB beside two other compilers and at 6.0 GiB alone, and built on the third attempt
after `r1535_low_memory.sh` had set aside the Mathlib files it does not import.
The same module was killed twice more in the kernel replay, once beside two others,
taking `Finite.Goebel.FixedFraction` with it, and once alone.
`FixedFraction` replayed alone. `Certificate` replayed alone, near 8.5 GiB, after the
same 95,550 files had been deleted for good: that was the last Lean run, so nothing was
archived.

**A plain file cannot import the whole library here.** It maps about 66,000 files, and
`vm.max_map_count` is 65,530. This lane did not change the kernel setting.
The source’s `Axioms.lean` and `Signatures.lean` begin `import SquarePacking`, so they
were run under two import lists that fit, with nothing else changed
(`r1535_two_imports.py` explains the lists and the pass rule), and the source’s replay,
which stops at the first failure, was run again by a driver that does not.
The first two-list run stopped at Lean’s default cap of 100 errors and its report was
wrong; the run kept here has the cap lifted, and the report refuses a truncated output.
With a mapping limit of 262,144 and 16 GiB of disk, the build is one pass and the
source’s three commands run as written.

## Timing

| Step | Wall | CPU (user + sys) |
| --- | ---: | ---: |
| packages and cache; the toolchain download was not timed | 68 s | 142 s |
| build pass 1, three cores | 3,472 s | 9,490 s |
| build passes 2, 3 and 4 | 176 s | 123 s |
| archive, verify and restore the files set aside; only the archive step was timed (120 s, 358 s) | about 200 s | about 450 s |
| the two check files under two import lists | 366 s | 380 s |
| the replay of every module, three workers | 1,920 s | 5,549 s |
| the replay of the two killed modules, one at a time, in two runs | 74 s | 72 s |
| every other Lean step, one run; five of the six control commands were not timed | 58 s | 103 s |

The build started at 2026-12-31T17:04:23Z and its last pass ended at 18:12:21Z.

## Reading the Receipts

- **Paths are rewritten.** In the logs the scratch directory of the run is replaced by
  `WORK` (toolchain, home and project), `PROGRAMS` (this packet’s `programs/`), `OUT`
  (the probe’s output directory) and `RAMDIR` (the memory file system); paths inside the
  project are relative to its root.
  One line of download progress in `setup.log` is replaced by its length in brackets.
  Nothing else is edited.
- **The four `two/*.txt` outputs each end with exit 1 by design.** Each list lacks some
  theorems, and every guard or example that names a missing one is an error in that
  run. `two-imports.json` is the verdict: a check passes if one run has no error on its
  lines. `Axioms.B.txt.gz` and `Signatures.B.txt.gz` are long because list B is one
  import.
- **`axioms.txt` has 82 lines**, one per theorem. `statements.txt` has the 67 plain
  statements, the 21 typed ones, then the 34 definitions with numeral types shown, where
  an exponent reads `(3 / 5 : ℝ)`.
- **`instances.txt` has one line**: the axioms of `r1535_uniform_comparison`. The
  examples print nothing when they compile.
  `control-guard-same.txt` is empty for the same reason: the source’s guard passed.
- **`closures.jsonl` is one line per root**, six modules that hold the theorems the
  review quotes, the covering root and the whole library, with module and line counts by directory;
  `closure-squarecovering.json.gz` adds the list of the 1,297 modules.
- **`build-pass1.log.gz` has one failure**, the module killed for memory, and 17
  warnings, all in the vendored `vendor/evand/Sqpack/`.
  `build-run.log` has the four passes’ times and exit codes in order.
- **`low-memory.txt` is transcribed**, not printed by one run: the commands of
  `r1535_low_memory.sh` were typed in that order and their output is copied there.
- **`replay.jsonl.gz` is one record per module**, in the order the workers finished,
  with a summary record last. An exit of `-9` is the kernel’s memory kill.
  `replay-again.jsonl` is the two killed modules one at a time, and
  `replay-certificate.jsonl` the one that needed the memory.
- **`probe.log` is the times and exit codes of every step**, in sections.
  The section for `replay-all` ends with two lines of a shell syntax error: this lane
  edited `r1535_probe.sh` while that run was reading it, after the step had ended, and
  no later step was on that command line. The file here parses.
- **`constants.json`** holds the anchors result, the enclosures of $K = 20/3^{3/5}$ and
  of $10(2/3)^{3/5}$ by fifth powers of rationals, and the sides beyond which
  $614400\,L^{3/5}$ and $10^{13} L^{11/20}$ fall below $3L$ and below
  $(16\sqrt2 + 38)\,x^{5/8}$.
- **`source-diff.txt`** is `git diff --shortstat` and the status counts between
  `6628225` and `098ae00`, and the check that nine definition and statement files of the
  packing library are unchanged since `67b915f`, `fb09846` and `6628225`.

## Reproduction

With the source exported at `098ae00` into `$W/proj` (`git archive` of a clone), an
empty directory `$R` on a file system with 7 GiB free, this packet at `$PKT`, and
`$W/logs` created:

```bash
bash "$PKT/programs/r1535_setup.sh" "$W" "$R"                 # network: toolchain, packages, cache
bash "$PKT/programs/r1535_build.sh" "$W" SquarePacking        # offline: the build
python3 -I "$PKT/programs/r1535_two_imports.py" prepare "$W/proj" "$OUT/two"
bash "$PKT/programs/r1535_probe.sh" "$W" "$PKT/programs" "$OUT" \
  source two axioms statements instances control replay replay-all
python3 -I "$PKT/programs/r1535_two_imports.py" report "$W/proj" "$OUT/two"
```

`$OUT/two` must exist before `prepare`. The Python programs need only the standard
library; from `packing/` they run as the project runs Python:

```bash
uv run --frozen python -I "$PKT/programs/r1535_scan.py" "$W/proj" \
  098ae007992d0569d616e00ca7e20a57f3987fcb closure.json
uv run --frozen python -I "$PKT/programs/r1535_closure.py" "$W/proj" SquarePacking.SquareCovering
uv run --frozen python -I "$PKT/programs/r1535_constants.py" "$W/proj"
```

`r1535_scan.py` reads every file under the directory it is given, so point it at a clean
export, before any build; its third argument is the output of `r1535_closure.py` for
`SquarePacking.SquareCovering`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
