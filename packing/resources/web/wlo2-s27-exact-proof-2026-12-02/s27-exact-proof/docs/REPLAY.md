# Replay: one command per check, with its cost

All commands run from the repository root. Costs were measured on 2 December 2026 on one Apple M4 (10 cores)
that was usually also running other jobs; they are upper bounds for a free machine.

## What is needed

* Python 3.11 or later (standard library only for every script of this repository except the optional SymPy checks
  of the endpoint scripts), a C++17 compiler, GMP.
* For the Lean parts: Lean 4.36.0 (`leanprover/lean4:v4.36.0`), a checkout of
  [packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares) at commit
  62c2534d67872d16757482f12a92a4a87c42ed75, and for `lean27/` the Mathlib revision
  fc4f59e577feb1a4956671bc04ac18aaaf8cd842 that the checkout pins.

## 1. Quick checks (a minute, no build)

```sh
python3 -B data/recount.py            # 201,376 sets, 50,449 classes, 7,479 supports, 92 classes remain; about 2 s
python3 -B s27_cover_check.py         # the mark property of the 32-mark rack, exact rational polygons; about 30 s
```

`data/recount.py` reads only `data/boards.json`, the supports in `recipes_portable/*.recipes` and
`s27_shared_exclusions.zip`, and `s27_classes.csv`; it imports no project script.

## 2. Build ENGINE_DIR

`ENGINE_DIR` holds `engine.cpp`, `sqlib.py` and the binaries `engine`, `e1check` (stock) and `check` (patched).

```sh
git -C UPSTREAM show 62c2534:independent_check/e1check.cpp > ENGINE_DIR/e1check.cpp
# engine.cpp and sqlib.py are exclusion/engine.cpp and exclusion/sqlib.py at that commit plus one trailing newline
cd ENGINE_DIR
c++ -O2 -std=c++17 -ffp-contract=off -o engine engine.cpp
c++ -O2 -std=c++17 -I/opt/homebrew/include -L/opt/homebrew/lib e1check.cpp -lgmp -o e1check
patch -s -o check.cpp e1check.cpp < ../s27_opposite.patch
c++ -O2 -std=c++17 -I/opt/homebrew/include -L/opt/homebrew/lib check.cpp -lgmp -o check
```

SHA-256 of the sources: `e1check.cpp` 9078389d7c1a883d1a14f184f36bbea6605392993d8b0b9d87628dfb18b629e8, `engine.cpp`
7adc4d911f67c2e75b2ed9dd792625eaf214f9192cd15a5e465e6bd7d0ae0b85, `sqlib.py`
8ab7dcee5d11f49ed5ae1846411f2e1a6f598caff9607c779182aa6b6007aca2, `check.cpp`
e9e55a8dc66947fd7a47c643152a687e0445b4474ce33701a757a48d954d10e0. The engine must be built with
`-ffp-contract=off`: a build that fuses multiplications and additions reproduces only about one certificate in ten
(`portability/README.md`).

## 3. Complete replay with the stock and patched checkers

```sh
python3 -B s27_verify_all.py ENGINE_DIR --jobs 4 --receipt FILE --write-excluded EXCLUDED
```

Regenerates every certificate, compares each SHA-256 with `recipes_portable/`, replays all of them (7,479 exclusion
certificates with the stock `e1check`, 86 projection trees and the six attained certificates with `check` and the
corner test of `s27_opposite.py`), and recounts all 201,376 sets. Receipt: `s27_portable.receipt`. Cost: 5,493 s
wall with 4 workers, at most 6.1 CPU-hours.

## 4. Lean replay of the exclusion certificates

```sh
sh lean_checker/build_sqcheck.sh UPSTREAM/lean BUILD       # builds sqcheck and sqproj; needs Lean 4.36.0, no network
ELAN_TOOLCHAIN=leanprover/lean4:v4.36.0 python3 -B s27_lean_replay.py ENGINE_DIR BUILD/.lake/build/bin/sqcheck --progress FILE --jobs 8
python3 -B s27_lean_replay.py ENGINE_DIR BUILD/.lake/build/bin/sqcheck --progress FILE --summary --excluded EXCLUDED
```

Receipt: `s27_lean_replay.receipt`; progress `s27_lean_replay.jsonl`. Result: 7,479 of 7,479 accepted, 508,033,243
cuts, 115.1 CPU-hours of checker time (36 to 68 s per certificate; the longest 802 s).

The header of each exclusion certificate (`HeaderOK27`, part of `ExternalRun27`) is checked by a second Lean program on the
same files; it needs the progress file of the run above:

```sh
python3 -B s27_lean_headers.py ENGINE_DIR BUILD/.lake/build/bin/sqhead --replay s27_lean_replay.jsonl --progress FILE --jobs 2
python3 -B s27_lean_headers.py ENGINE_DIR BUILD/.lake/build/bin/sqhead --replay s27_lean_replay.jsonl --progress FILE --summary
python3 -B s27_lean_headers.py ENGINE_DIR BUILD/.lake/build/bin/sqhead --replay s27_lean_replay.jsonl --control   # 7 mutations of a header or support, all refused (s27_lean_header_controls.receipt)
```

The summary prints `ALL EXCLUSION HEADERS CHECKED` when all 7,479 are accepted with the same SHA-256 and parsed counts as
the `sqcheck` run and the masks are the list `supports27` of `lean27/Sq27/Data.lean`. Result: 7,479 of 7,479 accepted, none rejected (1.96 worker-hours, 59 minutes on 2 workers). It regenerates every
certificate again (about 2 CPU-hours) and does not run the checker.

## 5. Lean replay of the projection certificates

```sh
ELAN_TOOLCHAIN=leanprover/lean4:v4.36.0 python3 -B s27_lean_projections.py ENGINE_DIR BUILD/.lake/build/bin/sqproj --progress FILE --jobs 8
python3 -B s27_lean_projections.py ENGINE_DIR BUILD/.lake/build/bin/sqproj --progress FILE --summary
```

The summary prints `ALL PROJECTION CASES REPLAYED` when all 92 are accepted and the set of accepted supports is the list
`projA27` of `lean27/Sq27/Data.lean`. Receipt: `s27_lean_projections.receipt`; progress
`s27_lean_projections.jsonl`. Result: 92 of 92 accepted, 47,249,592 cuts, 44.1 hours of checker time (the wall clock of the checker processes), 47.1 worker-hours
with the regeneration of each certificate, 5 h 53 min of running time on 8 workers (one certificate: 0.38 to 1.03 million cuts,
11.5 to 81 minutes, at most 409 MB).
`--python-check` also runs the patched checker and the Python corner test on each case; `--control KEY` runs
mutations that `sqproj` must reject.

## 6. Second implementation

```sh
python3 -B s27_spot_projections.py ENGINE_DIR --all --jobs 8 --progress FILE --receipt FILE --skip-receipt s27_portable_projection_spot.receipt
python3 -B s27_sample_check.py ENGINE_DIR --count 24 --jobs 4   # 24 random exclusion certificates (seed 27) and the six attained ones (s27_portable_sample_check.receipt)
```

77 trees took 3,053 s wall on 8 workers (about 6.6 worker-hours). The nine trees of the earlier spot check are in
`s27_portable_projection_spot.receipt`.

## 7. Controls

```sh
python3 -B s27_negative_control.py E1CHECK SQCHECK CERTIFICATE VACANCY_KEY   # twelve mutants refused by e1check and sqcheck
python3 -B s27_positive_control.py ENGINE_DIR --excluded EXCLUDED             # exact packings at H pass through their certificates
python3 -B s27_lean_projections.py ENGINE_DIR SQPROJ --control 5,6,8,19,20    # 12 mutations of one projection tree, all refused by sqproj (s27_lean_projection_controls.receipt)
```

## 8. Lean proofs

```sh
UPSTREAM=UPSTREAM/lean LEAN_LIBS=...:... python3 lean27/build_offline.py BUILD_DIR
```

Compiles the 56 modules without Lake and prints the axioms of the main theorems; the log of 3 December 2026 is
`lean27/build_offline.log`. Expected: no error, no `sorry`; `Sq27.s27_lower_bound`, `Sq27.cover27`,
`Sq27.projRun27_sound`, `Sq27.leafOk27_sound` and the others depend on `propext`, `Classical.choice`, `Quot.sound` only.
`Data.lean` takes 162 s and about 4 GB of memory more than the other modules: the kernel checks the cover.
