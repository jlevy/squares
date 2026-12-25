# s(521) = 23: a proof in Lean 4 with 1,537 compiled evaluations

By **Poojan Vachharajani**, with AI assistance from Anthropic **Claude Opus 5.6**, Anthropic **Claude Fable 5.2** and OpenAI
**GPT-6.2 Astra**.

**Theorem.** Let s(n) be the least side of a square that contains n unit squares with pairwise disjoint interiors,
rotations allowed. Then s(521) = 23. Here 521 = 23² − 8.

```lean
theorem Astra521.isOptimal_521 : SqPack.IsOptimal 521 23
```

The theorem is at the end of `lean/SqPack/Astra521/Head.lean`. `IsOptimal n L` says that n unit squares can be packed in the
square [0, L]², and in no smaller one; the definitions are in `lean/SqPack/SqPack/Basic.lean`, the same file as in the other
folders of this repository. The 23 × 23 grid with eight squares left out gives the packing.

## What this proof rests on

```text
'Astra521.isOptimal_521' depends on axioms: [propext, Classical.choice, Quot.sound,
  Astra521.leaf0000._native.decide.ax_1_1, ..., Astra521.leaf1535._native.decide.ax_1_1, Astra521.ready._native.decide.ax_1_1]
```

These are the three standard axioms and 1,537 axioms of `decide +native`, the form of `native_decide` in Lean 4.36
(the full list: `EXPECTED.txt`, 1,540 names; the report of the recorded build: `receipts/AXIOMS.txt`). There is no `sorry`.

- **Checked by Lean's kernel:** the geometry; the reduction of the lower bound to a finite table of weights on the open
  square of side 23 (total mass 2604939959/5000000 = 520.98799180 < 521) such that every unit square inside it gets
  weight at least 1; the program that checks the table, `SqPack.O1.Tangent.Board.part` and `Board.ready`
  (`lean/SqPack/SqPack/O1/TanCore.lean`); and its soundness, `SqPack.O1.Tangent.Board.cover`
  (`SqPack/O1/TanCover.lean`): if `ready` and all 12,288 parts answer `true`, the table is such a cover.
  `SqPack.O1.bothShorter_square_iff` (`SqPack/O1/BothShorter.lean`) turns the cover into `IsOptimal 521 23`.
- **Evaluated by compiled code:** the 1,537 answers `true`. Each of the 1,536 leaf modules `Astra521/L0000.lean` …
  `L1535.lean` proves `receipt i = true` (eight parts) by `decide +native`, and `Head.lean` proves `ready` the same way.
  The kernel does not repeat these runs. To accept the theorem one has to trust, for these answers, Lean's compiler and
  runtime, the C compiler and linker that come with Lean, and the machine. The program is compiled once from the C file
  that Lean writes for `SqPack.O1.TanCore` (pinned by `CFILES.sha256`) into a shared library that `lakefile.toml` loads
  into every leaf (`--load-dynlib=/tmp/t1o_nat/libTan.so`).

## Contents

| path | content |
|---|---|
| `lean/SqPack/` | the Lake project: `lakefile.toml`, `lake-manifest.json`, `lean-toolchain` (Lean v4.36.0, Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`); `SqPack/` (definitions, checker, soundness), `SquarePackingArchive/` (vendored, see below), `Astra521/` (the generated modules: `Data.lean` reads the table `Table.dat`, one quarter of a symmetric table; 1,536 leaves; 48 joins `B00` … `B47`; `Glue.lean`; `Head.lean`) |
| `KIT.txt`, `BASE.txt`, `LINK.txt`, `RUNS.txt`, `HEAD.txt`, `NAMES.txt` | the library and theorem; the 263 modules without evaluations; the module of the native library; the 1,536 leaves; the head; all 1,850 modules that the build compiles |
| `CFILES.sha256`, `EXPECTED.txt` | the SHA-256 of the C file; the 1,540 axioms that the theorem must report, name by name |
| `tools/rebuild.sh` | the rebuild and the check, see below |
| `receipts/` | the record of the recorded build: `SUMMARY.txt` (its log of stages), `AXIOMS.txt`, `build_C.out.gz` (the Lake log of the joins and the head, with the `#print axioms` output), `times_*.txt` (seconds per module), `link/` (the C file, the compile and link commands, versions, digests of the library), `run.sh` (the script of the recorded build) and `SOURCES.sha256` (its input list) |
| `third_party/SquarePackingArchive/` | licence, notice and credits of the vendored library |
| `MANIFEST.sha256`, `LICENSE` | SHA-256 of every file of this folder but itself; Apache-2.0 |

## How to rebuild

```sh
sha256sum -c --quiet MANIFEST.sha256
bash tools/rebuild.sh        # last line: VERDICT Astra521.isOptimal_521: PROVED, ...
```

`tools/rebuild.sh` needs 64-bit Linux, bash, git, curl, network for the first stage (elan, the toolchain, the compiled
Mathlib, about 7.3 GB), and a writable `/tmp`. It checks that `lean/` and the lists are the inputs of the recorded build
(`receipts/SOURCES.sha256`), builds the 263 base modules, checks the C file against `CFILES.sha256`, compiles and links
`/tmp/t1o_nat/libTan.so`, builds `Astra521.Head` (Lake builds the leaves and joins as its dependencies), and compares the
axioms that `Head.lean` prints with `EXPECTED.txt`. Lake builds only what is missing, so it can be stopped and run again.

**Cost.** The recorded build ran on one machine with 192 virtual processors: 3 hours of wall time, 461 CPU-hours in all
(`receipts/times_*.txt`), of them 460 for the 1,536 leaves, which took 481 to 8,703 seconds each. The largest private memory seen in a
native run was 311 MB. On a smaller machine the time grows in proportion; the longest leaf alone takes about 2.4 hours.

**What was run.** The recorded build used `receipts/run.sh` (on 23–24 December 2026, exit 0, `receipts/SUMMARY.txt`). That
script has the same Lean stages, and in addition time limits for a machine with at least 180 processors, a pilot, a sampler
and the packaging of the job; it reads files that are not in this folder (an internal planning note, the lists of the pilot,
the packaging of the job), so it does not run here unchanged. `tools/rebuild.sh` has not been run end to end. The paths in
`receipts/link/COMMANDS.txt` and in the log are those of the build machine.

## Prior work and credits

Issue numbers refer to the registry github.com/jlevy/squares.

- Tessera (Tessera868) reported s(521) = 23 on 23 December 2026 (issue #1405), with a finite covering certificate checked
  by the exact C checker of asa.jp (issue #1399). That proof is computer-assisted and not in Lean; the registry's review
  is issue #1411.
- The same deficit, eight: asa.jp, s(k² − 8) = k for every k ≥ 24, in Lean with `native_decide` (issue #1399);
  J. de Winter, s(476) = 22 (issue #1416); H. Karakuş, s(353) = 19, s(392) = 20, s(433) = 21 (issue #1424).
- The method, a table of weights with total mass below n that gives every unit square weight at least 1, is the one of
  the folders `k2minus6/` and `k2minus7-family-lean/` of this repository, after H. Karakuş and chelokot.
- `lean/SqPack/SquarePackingArchive/` is vendored without change from github.com/chelokot/square-packing-archive
  (Apache-2.0); its licence, notice and the credits of its authors are in `third_party/SquarePackingArchive/`. The same
  files are in `k2minus6/` and `s190/`.
- Comments in the Lean files mention files and review rounds of our working project that are not in this folder.

Poojan Vachharajani directed the work.

## Licence

Apache-2.0 (`LICENSE`), except for what `third_party/` names. To cite, see `../CITATION.cff`. This folder belongs to release v1.5.1.
