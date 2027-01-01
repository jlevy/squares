# Stage 4 Reviews, First Slice, of jlevy/squares#1543, #1544 and #1545 at `da42491`: Programs and Receipts

Lane `lane-r1543` (bead `think-vciu`, 1 January 2027). This packet holds the programs
and receipts of the first slice of three stage 4 reviews of Hakan Karakuş’s Lean
library,
[Hakkush-07/square-packing@da42491d](https://github.com/Hakkush-07/square-packing/tree/da42491d5415c590f08bab2ddeb1d154b51b87f9),
which the three issues pin alike:

| Issue | Subject | Review |
| --- | --- | --- |
| 1543 | the two-sided rectangle waste bound, Q-009 | [review-2027-01-01-karakus-1543-rectangle-waste-lean.md](../../../../docs/project/reviews/review-2027-01-01-karakus-1543-rectangle-waste-lean.md) |
| 1544 | the fixed-deletion theorem for hypercubes, Q-026 | [review-2027-01-01-karakus-1544-cube-fixed-deletion-lean.md](../../../../docs/project/reviews/review-2027-01-01-karakus-1544-cube-fixed-deletion-lean.md) |
| 1545 | the piercing density of unit squares, Q-027 | [review-2027-01-01-karakus-1545-piercing-density-lean.md](../../../../docs/project/reviews/review-2027-01-01-karakus-1545-piercing-density-lean.md) |

One build, one run of the source’s checks and one kernel replay serve all three.
Each review adds its own reading of definitions and statements.

**No file of the source and no build product is kept here.** The source is Apache-2.0
for the Lean code and CC BY 4.0 for the manuscripts; retaining it belongs to stage 2.
The receipts hold the SHA-256 of each of its 3,652 files, and the programs are this
lane’s own. Neither fetched document is kept: `receipts/fetched.txt` has each URL, size
and digest.

## Source and Pins

| Item | Value |
| --- | --- |
| Source | `https://github.com/Hakkush-07/square-packing`, commit `da42491d5415c590f08bab2ddeb1d154b51b87f9`, tree `bb03302ab44094c6366b092cb546f0e87aed8420`, parent `098ae007992d0569d616e00ca7e20a57f3987fcb` |
| Files | 3,652, listed in `receipts/source-files.sha256.gz`; the unpacked listing has SHA-256 `6fcd5236304c0d5e279333129f087131f6de06a57efb6b77ee09057bc0829bb2`, and every file was checked against it again after the last Lean run and was identical |
| Toolchain | `leanprover/lean4:v4.36.0` (commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`), Lake 5.0.0, elan 4.5.0 |
| Mathlib | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, with its prebuilt cache (9,117 files) |
| Other packages | eight, at the revisions of the source’s `lake-manifest.json` (`receipts/packages.txt`) |
| Hosts used | `github.com`, `releases.lean-lang.org` and Mathlib’s cache for the build; `people.dmi.uns.ac.rs` and `evand.github.io`, once each, for the two documents; `api.github.com` for the three issues of this repository. The source’s CI run was not requested: the session serves the API for this repository only |
| The issues | `receipts/issues.txt`: number, times, length and SHA-256 of each body; the bodies are not kept |

## What Changed Since `098ae00`

The pin is one commit after `098ae00`, which the
[packet of #1535](../karakus-1535-review-2026-12-31/README.md) built.
`receipts/diff-name-status.txt` is `git diff --name-status` between the two and
`receipts/diff-closures.json` sorts it by import closure.

- 104 files differ: 49 added, 55 modified; 8,374 lines in, 417 out.
  92 are Lean files, 89 of them under `SquarePacking/`.
- **Unchanged:** `lean-toolchain`, `lake-manifest.json`, `lakefile.toml`, `.github/`,
  `verification/replay.py`, `verification/replay.sh`. The toolchain, the Mathlib pin and
  the replay program are those of the earlier build.
- **Changed verification files:** `Axioms.lean` (+628 lines), `Signatures.lean` (+578),
  `Imports.lean` (+37). There are 3,250 guards where there were 3,126, and 1,109
  examples where there were 1,029. 126 guards and 85 examples are new; two names guarded
  at `098ae00` are no longer guarded, `Deficiency.WallSequence.Limits.count` and
  `Deficiency.WallSequence.mass_bound`, in files this commit modified.
- **Added:** `Deficiency/Rectangle.lean` and 43 files under `Deficiency/Rectangle/`,
  `Deficiency/StrictRectangle.lean`, `Geometry/Sqpack.lean`,
  `WastedSpace/TwoSided.lean`, and the manuscript
  `papers/sharp-grid-deficiency-in-rectangles` as PDF and LaTeX.

| Import closure | Modules | Changed files in it |
| --- | ---: | --- |
| `WastedSpace.TwoSided` (issue 1543) | 94 | 3: `TwoSided` and `Deficiency.StrictRectangle` added, `WastedSpace.BelowInteger` modified |
| `HypercubePacking` (issue 1544) | 728 | 1: `BelowInteger` modified |
| `HypercubePacking.OneDeletion` | 17 | 0 |
| `Deficiency.Rectangle` (issue 1544) | 159 | 6: five added, `BelowInteger` modified |
| `Deficiency.Rectangle.Daniel` | 31 | 4, all added |
| `Piercing.Planar` (issue 1545) | 109 | 0 |
| the planar `Deficiency` | 89 | 0 |
| `SquareCovering`, read by the review of #1535 | 1,297 | 1: `BelowInteger` modified |
| the whole library | 2,952 | 89 |

`BelowInteger.lean` sharpened a private lemma and added one public theorem; the public
theorems it had keep their statements, and the source’s examples for them are the same
text at both pins and pass.

## What Ran

The network phase ran under `env -i` with the session’s proxy variables and no
credential. Every later step ran under `env -i` inside `unshare -n`, pinned to three
cores with `taskset`. The source’s tactic proofs ran inside the Lean build.
One script of the source ran, `verification/replay.sh`, after its Python file had been
read.

| Program | What it does | Result |
| --- | --- | --- |
| `programs/r1543_setup.sh` | installs elan and the pinned toolchain, lets Lake fetch the nine packages, fetches Mathlib’s cache | exit 0 (`receipts/setup.log`) |
| `programs/r1543_build.sh` | `lake build` of the given target with no network; the source’s workflow builds the default target, `SquarePacking` | one pass, exit 0; 2,952 modules; “Build completed successfully (24155 jobs)” (`receipts/build.log.gz`, `receipts/build-run.log`) |
| `programs/r1543_probe.sh` | runs every Lean step below against the built library | see each row (`receipts/probe.log`) |
| step `source` | the source’s `verification/Imports.lean`, `Axioms.lean` and `Signatures.lean` as written | 0, 1, 1: the last two stop at “failed to read file” (`receipts/source-*.txt`) |
| `programs/r1543_split_imports.py`, `programs/r1543_import_lists.json`, `programs/r1543_named.json`, step `split` | the same two files with line 1 replaced by three narrower import lists, and a report of which checks pass under which | 3,250 of 3,250 guards and 1,109 of 1,109 examples pass under at least one list; all 126 and 85 that are new at this pin pass (`receipts/split-imports.json`, `receipts/split/`) |
| step `replay` | the source’s `verification/replay.sh --jobs 3` | exit 1 after 29 s: it stops at the first failure, the root module `SquarePacking`, with 29 modules passed and 2,922 not run (`receipts/source-replay.txt`) |
| `programs/r1543_replay.py`, step `replay-some` | the source’s replay program, read from its file at run time, on every module without stopping | 2,951 of 2,952 replay; the root module `SquarePacking`, which only imports the others, fails to load under the mapping limit (`receipts/replay-all.jsonl.gz`, `receipts/replay-all-summary.json`) |
| `programs/r1543_apportion.py` | the replay counted by import closure | `receipts/replay-by-closure.json` |
| `programs/r1543_axioms.lean` | `#print axioms` for 83 theorems: 21 for issue 1543, 38 for 1544, 24 for 1545 | exit 0; 83 of 83 on `[propext, Classical.choice, Quot.sound]` (`receipts/axioms.txt`) |
| `programs/r1543_all_axioms.lean` | the union of the axioms of every constant of every project module in the closures of the five roots the issues name | 11,042 constants, 8,081 of them theorems, in 880 of 883 modules; the same three axioms (`receipts/all-axioms.txt`) |
| `programs/r1543_statements.lean` | `#check` for 62 statements, 20 of them again with numeral and coercion types shown; `#print` for 53 definitions | exit 0 (`receipts/statements.txt`) |
| `programs/r1543_instances_1543.lean` | 13 examples and 5 theorems on $\nu$, $\Delta$ and the three rectangle theorems | exit 0; four theorems printed, on the three axioms (`receipts/instances-1543.txt`) |
| `programs/r1543_instances_1544.lean` | 13 examples and 6 theorems on the hypercube and rectangle statements, ending with Evan Daniel’s `CubesGridOptimal` derived from the source’s theorem | exit 0; three theorems printed, on the three axioms (`receipts/instances-1544.txt`) |
| `programs/r1543_instances_1545.lean` | 8 examples and 3 theorems on the piercing numbers, the linear error term and the conjecture as an asymptotic equivalence | exit 0; the three on the three axioms (`receipts/instances-1545.txt`) |
| `programs/r1543_control_sorry.lean` | control 1: a false statement closed by `sorry`, under the source’s guard form | exit 1, `sorryAx` named (`receipts/control-sorry.txt`) |
| `programs/modctl/R1543Ctl/` | control 2: the same in a compiled `module` file, guarded from a plain file through an import | `A` 0, `B` 1, `C` 0 (`receipts/control-module.txt`) |
| controls 3 and 4, inside `r1543_probe.sh` | the source’s guard for `strict_rectangle_sum`, unchanged and with `Quot.sound` struck from the expected message | 0 and 1 (`receipts/control-guard-*.txt`) |
| `programs/r1543_scan.py` | counts 38 escape tokens and every `set_option` in the `.lean` files, comments and strings removed, for the whole tree and six closures | 19 hits in 2,972 files; 10 in the `HypercubePacking` closure, all local notation; 0 in the other five (`receipts/scan.json`) |
| `programs/r1543_closure.py` | the project modules a root imports, read from `import` lines | nine roots (`receipts/closures.jsonl`, `receipts/closure-modules.json.gz`) |
| `programs/r1543_diff.py` | the changed files by closure | the table above (`receipts/diff-closures.json`) |
| `programs/r1543_anchors.py`, `programs/r1543_anchors.json` | checks 108 of the reviews’ file-and-line citations, listed in the JSON file, against the tree | 108 of 108 in 34 files; exit 0 (`receipts/anchors.json`) |
| `programs/r1545_consistency.py` | compares the Lean bounds of issue 1545 with Theorem 3 and Corollary 4 of Bašić and Slivková at integer sides 1 to 100,000, in 80-digit decimals | no contradiction; the published upper bound is the smaller at 99,998 sides (`receipts/consistency-1545.json`) |

## Three Things a Reader Should Know About These Runs

**A plain file cannot import the whole library here.** It maps more files than
`vm.max_map_count`, 65,530, allows a process.
This lane did not change the kernel setting.
The source’s `Axioms.lean` and `Signatures.lean` begin `import SquarePacking`, so they
were run under import lists that fit, with nothing else changed
(`r1543_split_imports.py` explains the lists and the pass rule), and the source’s
replay, which stops at the first failure, was run again by a driver that does not.
At `098ae00` two lists fitted.
At this pin the larger of the two fails to load, and it was split by trial: a file
holding only a list’s imports must load.
With a mapping limit of 262,144 the source’s three commands run as written.

**Nothing was short this time.** The disk had 30 GiB free, so Mathlib’s unpacked build
stayed on disk, reached through a symbolic link as before, and no file was set aside or
deleted during the build.
The build was one pass and no compiler was killed.
The replay killed nothing either: `Finite.FineGrid.Certificate`, which needed the
machine to itself in the earlier review, replayed in 47 s beside two other workers, with
nothing held in a memory file system.

**The first run under two lists is not a receipt.** It is recorded in
`receipts/probe.log` with its four exit codes, and its outputs were discarded: under the
larger list both files stopped at line 1. The summed seconds of the replay are each
module’s wall time with three workers on three cores, so they are a little above the CPU
the run was charged.

## Cost

The three reviews share everything but their own probes, so the cost is stated here
once.

| Step | Wall | CPU (user + sys) |
| --- | ---: | ---: |
| packages and cache; the toolchain download was not timed | 69 s | 136 s |
| the build, one pass, three cores | 3,148 s | 8,788 s |
| the source’s three check files as written, final run | 10 s | 8 s |
| the two check files under two import lists, discarded | 313 s | 319 s |
| the two check files under three import lists | 620 s | 641 s |
| the replay of every module, three workers | 2,104 s | 6,118 s |
| the source’s `replay.sh` | 30 s | 85 s |
| the axiom prints, statements, instances and the first control, final run | 47 s | 44 s |
| the same steps and the source’s three files in earlier runs | 53 s | 52 s |
| not timed: the other controls, trial loads of import groups, instance files compiled while they were being written, scans, digests and the clone |  | about 300 s |
| **total** |  | **about 16,500 s, 4.6 CPU-hours** |

The build started at 2027-01-01T13:59:29Z and ended at 14:51:57Z.

**Apportioned.** No step above belongs to one issue: the build and the replay are of the
whole library, and the check files are the source’s for everything.
Divided equally, each review carries about 5,500 s, 1.5 CPU-hours.
By import closure the replay divides unequally, and the closures overlap, so these do
not sum to the whole:

| Closure | Modules | Replayed | Seconds, summed over modules |
| --- | ---: | ---: | ---: |
| `WastedSpace.TwoSided`, issue 1543 | 94 | 94 | 210 |
| `HypercubePacking` | 728 | 728 | 1,502 |
| `HypercubePacking.OneDeletion` | 17 | 17 | 38 |
| `Deficiency.Rectangle` | 159 | 159 | 346 |
| `Deficiency.Rectangle.Daniel` | 31 | 31 | 118 |
| the four of issue 1544 together | 783 | 783 | 1,668 |
| `Piercing.Planar`, issue 1545 | 109 | 109 | 239 |
| the six of the three issues together | 883 | 883 | 1,887 |
| the planar `Deficiency` | 89 | 89 | 200 |
| `SquareCovering` | 1,297 | 1,297 | 2,738 |
| the whole library | 2,952 | 2,951 | 6,307 |

This repository’s own validation is not counted.
The budget for the lane was 14 CPU-hours for the three issues, and the cap is 40 per
item.

## Reading the Receipts

- **Paths are rewritten.** In the logs the scratch directory of the run is replaced by
  `WORK` (toolchain, home and project), `PROGRAMS` (this packet’s `programs/`), `OUT`
  (the probe’s output directory) and `MATHLIBDIR`; paths inside the project are relative
  to its root. One line of download progress in `setup.log` is replaced by its length in
  brackets. Nothing else is edited.
- **The six `split/*.txt.gz` outputs each end with exit 1 by design.** Each list lacks
  some theorems, and every guard or example that names a missing one is an error in that
  run. `split-imports.json` is the verdict: a check passes if one run has no error on its
  lines. It also counts the checks by library directory, the checks on the names of
  `r1543_named.json`, and the checks that are new since `098ae00`; for the last it read
  the two check files of that commit from the clone, which are not kept.
- **Errors outside any check** are counted per run in `split-imports.json`. They are
  `open` and `variable` lines that name something the list does not hold; no check is on
  those lines.
- **`axioms.txt` has 83 entries**, one per theorem, each wrapped over three lines.
  `statements.txt` has the 62 plain statements, the 20 typed ones, then the 53
  definitions with numeral types shown, where an exponent reads `(3 / 8 : ℝ)`.
- **The three `instances-*.txt` hold only the axioms of the named theorems.** The
  examples print nothing when they compile.
  `control-guard-same.txt` is empty for the same reason: the source’s guard passed.
- **`closures.jsonl` is one line per root**, with module and line counts by directory;
  `closure-modules.json.gz` adds the list of modules of each.
- **`build.log.gz` has no failure** and 17 warnings, all in the vendored
  `vendor/evand/Sqpack/`. `build-run.log` has the times and the exit code.
- **`replay-all.jsonl.gz` is one record per module**, in the order the workers finished,
  with a summary record last.
  An exit of `-9` is the kernel’s memory kill.
- **`probe.log` is the times and exit codes of every step**, in sections, in the order
  they ran.
- **`fetched.txt`** gives, for the two documents fetched, the URL, time, size and
  SHA-256, and for the first the comparison with the copy archived in this repository.
- **`consistency-1545.json`** has the four numbers at each side to 20 and the counts to
  100,000.

## Reproduction

With the source exported at `da42491` into `$W/proj` (`git archive` of a clone), an
empty directory `$M` with 7 GiB free, this packet at `$PKT`, and `$W/logs` and
`$OUT/split` created:

```bash
bash "$PKT/programs/r1543_setup.sh" "$W" "$M"                 # network: toolchain, packages, cache
bash "$PKT/programs/r1543_build.sh" "$W" SquarePacking        # offline: the build
python3 -I "$PKT/programs/r1543_split_imports.py" prepare "$W/proj" "$OUT/split"
: > "$OUT/all.list"                                           # an empty list means every module
REPLAY_LIST="$OUT/all.list" REPLAY_NAME=replay-all \
  bash "$PKT/programs/r1543_probe.sh" "$W" "$PKT/programs" "$OUT" \
  source split axioms statements instances control replay replay-some
python3 -I "$PKT/programs/r1543_split_imports.py" report "$W/proj" "$OUT/split"
```

`report` takes a third argument, a directory holding `Axioms.lean` and `Signatures.lean`
of `098ae00`, and then also counts the checks that are new at this pin.
The Python programs need only the standard library; from `packing/` they run as the
project runs Python:

```bash
uv run --frozen python -I "$PKT/programs/r1543_closure.py" "$W/proj" \
  SquarePacking.WastedSpace.TwoSided > twosided.json
uv run --frozen python -I "$PKT/programs/r1543_scan.py" "$W/proj" \
  da42491d5415c590f08bab2ddeb1d154b51b87f9 twosided=twosided.json
uv run --frozen python -I "$PKT/programs/r1543_anchors.py" "$W/proj"
uv run --frozen python -I "$PKT/programs/r1545_consistency.py" 100000
```

`r1543_scan.py` reads every file under the directory it is given, so point it at a clean
export, before any build.
`r1543_diff.py` needs `git diff --name-status 098ae00 da42491` from a clone, and
`r1543_apportion.py` the replay record; each program’s header gives its arguments.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
