# s(248) = 16: a proof in Lean 4 with 6,145 compiled evaluations

By **Poojan Vachharajani**, with AI assistance from Anthropic **Claude Opus 5.6**, Anthropic **Claude Fable 5.2** and OpenAI
**GPT-6.2 Astra**.

**Theorem.** Let s(n) be the least side of a square that contains n unit squares with pairwise disjoint interiors,
rotations allowed. Then s(248) = 16. Here 248 = 16² − 8.

```lean
theorem H248c0.isOptimal_248 : SqPack.IsOptimal 248 16
```

The theorem is at the end of `lean/SqPack/H248c0/Head.lean`. `IsOptimal n L` says that n unit squares can be packed in the
square [0, L]², and in no smaller one; the definitions are in `lean/SqPack/SqPack/Basic.lean`, the same file as in the other
folders of this repository. The 16 × 16 grid with eight squares left out gives the packing.

## What this proof rests on

```text
'H248c0.isOptimal_248' depends on axioms: [propext, Classical.choice, Quot.sound,
  H248c0.leaf0000._native.decide.ax_1_1, ..., H248c0.leaf6143._native.decide.ax_1_1, H248c0.ready._native.decide.ax_1_1]
```

These are the three standard axioms and 6,145 axioms of `decide +native`, the form of `native_decide` in Lean 4.36
(the full list: `EXPECTED.txt`, 6,148 names; the report of the recorded build: `receipts/AXIOMS.txt`). There is no `sorry`.

- **Checked by Lean's kernel:** the geometry; the reduction of the lower bound to a finite table of weights on lines and
  shifted rows in the open square of side 16 (pitch 1/20, rows also at the half heights; total mass
  247484159600/997920000 = 247.999999599 < 248) such that every unit square inside it gets weight at least 1; the program
  that checks the table in 64-bit machine words, `SqPack.O1.Tangent.Shelf3.partW` and `Shelf3.ready`
  (`lean/SqPack/SqPack/O1/SelectorWordCore.lean` and the modules it imports); and its soundness,
  `SqPack.O1.Tangent.Shelf3.optimalW` (`SqPack/O1/SelectorWordCover.lean`): if `ready` and all 12,288 parts answer `true`,
  then `IsOptimal 248 16`.
- **Evaluated by compiled code:** the 6,145 answers `true`. Each of the 6,144 leaf modules `H248c0/L0000.lean` …
  `L6143.lean` proves `receipt i = true` (two parts) by `decide +native`, and `Head.lean` proves `ready` the same way.
  The kernel does not repeat these runs. To accept the theorem one has to trust, for these answers, Lean's compiler and
  runtime, the C compiler and linker that come with Lean, and the machine. The program is compiled once from the eight C
  files that Lean writes for the modules of `LINK.txt` (pinned by `CFILES.sha256`) into a shared library that
  `lakefile.toml` loads into every leaf (`--load-dynlib=/tmp/t1o_nat/libTan.so`).

## Contents

| path | content |
|---|---|
| `lean/SqPack/` | the Lake project: `lakefile.toml`, `lake-manifest.json`, `lean-toolchain` (Lean v4.36.0, Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`); `SqPack/` (definitions, checker, soundness), `SquarePackingArchive/` (vendored, see below), `H248c0/` (the generated modules: `Data.lean` reads the table `Table.dat`; 6,144 leaves; 96 joins `B00` … `B95`; `Glue.lean`; `Head.lean`) |
| `KIT.txt`, `BASE.txt`, `LINK.txt`, `RUNS.txt`, `HEAD.txt`, `NAMES.txt` | the library and theorem; the 299 modules without evaluations; the eight modules of the native library; the 6,144 leaves; the head; all 6,542 modules that the build compiles |
| `CFILES.sha256`, `EXPECTED.txt` | the SHA-256 of the eight C files; the 6,148 axioms that the theorem must report, name by name |
| `tools/rebuild.sh` | the rebuild and the check, see below |
| `receipts/` | the record of the recorded build: `SUMMARY.txt` (its log of stages), `AXIOMS.txt`, `build_C.out.gz` (the Lake log of the joins and the head, with the `#print axioms` output), `times_*.txt` (seconds per module), `link/` (the C files, the compile and link commands, versions, digests of the library), `run.sh` (the script of the recorded build) and `SOURCES.sha256` (its input list) |
| `third_party/SquarePackingArchive/` | licence, notice and credits of the vendored library |
| `MANIFEST.sha256`, `LICENSE` | SHA-256 of every file of this folder but itself; Apache-2.0 |

## How to rebuild

```sh
sha256sum -c --quiet MANIFEST.sha256
bash tools/rebuild.sh        # last line: VERDICT H248c0.isOptimal_248: PROVED, ...
```

`tools/rebuild.sh` needs 64-bit Linux, bash, git, curl, network for the first stage (elan, the toolchain, the compiled
Mathlib, about 7.3 GB), and a writable `/tmp`. It checks that `lean/` and the lists are the inputs of the recorded build
(`receipts/SOURCES.sha256`), builds the 299 base modules, checks the C files against `CFILES.sha256`, compiles and links
`/tmp/t1o_nat/libTan.so`, builds `H248c0.Head` (Lake builds the leaves and joins as its dependencies), and compares the
axioms that `Head.lean` prints with `EXPECTED.txt`. Lake builds only what is missing, so it can be stopped and run again.

**Cost.** The recorded build ran on one machine with 192 virtual processors: 24 minutes of wall time, 39 CPU-hours in all
(`receipts/times_*.txt`), of them 37.6 for the 6,144 leaves, which took 8 to 99 seconds each. The largest private memory
seen in a native run was 257 MB. On a machine with 16 processors the whole build should take about three hours (an estimate, not a measurement).

**What was run.** The recorded build used `receipts/run.sh` (on 24 December 2026, exit 0, `receipts/SUMMARY.txt`). That
script has the same Lean stages, and in addition time limits for a machine with at least 180 processors, a pilot, a sampler
and the packaging of the job; it reads files that are not in this folder (an internal planning note, the lists of the pilot,
the packaging of the job), so it does not run here unchanged. `tools/rebuild.sh` has not been run end to end. The paths in
`receipts/link/COMMANDS.txt` and in the log are those of the build machine.

## Prior work and credits

Issue numbers refer to the registry github.com/jlevy/squares.

- s(248) was open in the registry (read on 24 December 2026). The best packing was the grid; the best lower bound was
  s(248) ≥ 31929/2000 = 15.9645, by J. de Winter, 19 December 2026 (issue #1330).
- The weights sit on *directional selectors*, lines and shifted rows: the device of H. Karakuş, *Seven deletions from a
  square grid*, Section 2.1 (github.com/Hakkush-07/square-packing, `papers/seven-deletions-from-a-square-grid.pdf`;
  issue #1333), whose starting points include the finite calculations of J. de Winter. The credit for the device is
  theirs. New here: rows also stand at the half heights, and a row may have two shift functions, one for each quadrant of
  directions.
- The same deficit, eight: asa.jp, s(k² − 8) = k for every k ≥ 24, in Lean with `native_decide` (issue #1399);
  J. de Winter, s(476) = 22 (issue #1416); H. Karakuş, s(353) = 19, s(392) = 20, s(433) = 21 (issue #1424); Tessera,
  s(521) = 23 (issue #1405; in Lean in `../s521/`). No file of #1399 or #1416 was used.
- `lean/SqPack/SquarePackingArchive/` is vendored without change from github.com/chelokot/square-packing-archive
  (Apache-2.0); its licence, notice and the credits of its authors are in `third_party/SquarePackingArchive/`. The same
  files are in `k2minus6/` and `s190/`.
- Comments in the Lean files mention files and review rounds of our working project that are not in this folder.

Poojan Vachharajani directed the work.

## Licence

Apache-2.0 (`LICENSE`), except for what `third_party/` names. To cite, see `../CITATION.cff`. This folder belongs to release v1.5.1.
