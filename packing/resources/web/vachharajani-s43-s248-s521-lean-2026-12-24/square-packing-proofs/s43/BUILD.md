# How to check the proof yourself

Run all commands from the top of this folder.

```sh
sha256sum -c --quiet MANIFEST.sha256      # the files are complete
bash tools/run_all.sh                     # the whole check; its last line ends with: done: CHECK PASS
```

We have not run `run_all.sh` as a whole yet: it was tested on a changed copy with two of the 269 evaluations (`AUDIT.md`, Section 3).

`run_all.sh` can be stopped and started again: Lake builds only what is missing.

## What the machine must have

| what | how much | why |
|---|---|---|
| system | 64-bit Linux with bash, awk, tar, gzip, git, curl, sha256sum, Python 3.9 or newer | the scripts. The C compiler comes with Lean |
| network | for the first start only | the Lean toolchain and the packages of `lean/SqPack/lake-manifest.json` |
| disk | 15 GB free for the first start | about 8 GB for the packages. A later start asks for 5 GB |
| memory | 40 GB free | in the recorded runs up to 46 evaluations ran at the same time, and the peaks of their private memory added up to at most 27 GB. The largest ones, (6, 25) and (19, 25), took 8.8 GB and 7.0 GB |
| time | 362 hours of processor time for the evaluations | the clock times of the seven recorded runs add up to 2 h 15 min, each on a machine with 192 virtual processors; some of them ran at the same time. They used the job's own script (`AUDIT.md`, Section 3), which builds the same modules; `tools/run_all.sh` has not been timed |

On a machine with fewer processors the run should take longer in proportion: about half a day with 32, about two days with 8. This is an estimate, not a measurement.
Lake starts about as many evaluations at once as there are processors, and each of them has its own number of threads (the `-j` of its
entry in `lakefile.toml`). To start fewer at once, set `LEAN_NUM_THREADS`, for example `LEAN_NUM_THREADS=8 bash tools/run_all.sh`.

The work can be spread over several days. `BATCHES="1 4" bash tools/run_all.sh` does the evaluations of batches 1 and 4 and stops. The last run, without `BATCHES`, finds them done.

## The stages by hand

**1. The toolchain and the library.**

```sh
bash tools/setup.sh
export PATH=${ELAN_HOME:-$HOME/.elan}/bin:$PATH
```

It installs elan if it is missing and fetches the compiled Mathlib. The versions are fixed by the project:
`leanprover/lean4:v4.36.0`, and Mathlib v4.36.0, revision `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`.

**2. The mathematics and the program.** 19 modules of geometry, calculus and soundness, and the four modules of the program:

```sh
(cd lean/SqPack && lake build Geometry N43Program)
```

Most of the main theorems print their axioms. In this part they are always among `propext`, `Classical.choice` and `Quot.sound`. For `ref_of_wide` and `ref_of_deep` the files have no such line; their axioms are in the list of the final theorem, which
names every axiom below it. Lake also compiles the
program to a native library here (`precompileModules` in `lakefile.toml`); the evaluations run this library.

**3. The evaluations.** The files `tools/lists/batch_1.txt` to `batch_7.txt` name the 269 modules, in the batches of the recorded runs:

```sh
for b in 1 2 3 4 5 6 7; do (cd lean/SqPack && lake build $(cat ../../tools/lists/batch_$b.txt)) || break; done
```

Do it before stage 4, batch by batch: stage 4 starts whatever is missing in one call, as many evaluations at once as there are processors, and that can take more memory than the table says.
Each module prints the axioms of its theorem: the three above and its own `…_native.native_decide.ax_1_1`.

**4. The theorem and its audit.**

```sh
(cd lean/SqPack && lake build N43Join.Final N43Join.Audit)
```

The audit prints `AUDIT43 PASS SqPack.T2.N43Join.isOptimal_43 : SqPack.IsOptimal 43 7`. If something is wrong, it is an error and the build fails.

**5. The closing check.**

```sh
python3 -I tools/check.py
```

It compares every source with `SOURCES.sha256`, looks for words in the sources with which one could go round the kernel (an aid for the reader, not a proof that there is no way), compares the 269 statements with
`tools/lists/CLASSES.tsv`, asks Lake whether every built module belongs to its source, and has new Lean processes check the
type of the theorem, print its 272 axioms, and run the audit once more. It takes the compiled files and Lake's records in `lean/SqPack/.lake` as they are, so use it on a tree that you built yourself. The last line is `CHECK PASS`.

## Smaller checks

- **One evaluation.** `bash tools/one_class.sh 0 1`. This is the cheapest of the 269: about a quarter of an hour of processor time, on two threads. It
  works without stage 1: the script installs elan if there is no `lake`, and Lake compiles the program and this one module, and no part of Mathlib. (It does download Mathlib's source
  once, because the project names it.) The dearest one, `bash tools/one_class.sh 6 25`, takes 17 hours of processor time.
- **The proof without the evaluations.** After stage 1: `(cd lean/SqPack && lake build)`. This builds the library `Geometry`, no evaluation. It took less than six minutes on the clock (`receipts/checks/conditional.txt`), on a machine with 192 processors that had other work, too. The last module prints its theorem
  `isOptimal_43_of_evaluations` (if the program answers `true` in the 269 cases, then s(43) = 7) and its axioms: `propext`, `Classical.choice`, `Quot.sound`.
- **The 269 cases without Lean.** `outside/README.md`: two programs, 13 and 25 hours of processor time; one case takes from a minute on.
- **Comparing compiled files.** `tools/lists/CLASSES.tsv` gives the SHA-256 of each compiled class module of the recorded runs. Your file will have another digest,
  because Lean stores the name of the Lake package in it: `opus43n` in the recorded runs, `SqPack` here, and the addresses inside the file move with it. Everything else should be equal (`AUDIT.md`, Section 4, says
  what we compared). A compiled module holds the statement and its axiom and no trace of the computation, so equal files are no evidence about the evaluation itself.
