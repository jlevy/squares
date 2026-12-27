# Three square packing results

`s(n)` is the side of the smallest square that holds `n` unit squares without overlap, rotation allowed.

| Result | Before (26 December 2026) | What it is |
| --- | --- | --- |
| `s(42) >= 6.95` | 6.90, [Yubin Kim](https://github.com/jlevy/squares/issues/1373) | Computer search over 3,611 cases, by two programs |
| `s(41) >= 6.90` | 6.85, [Yubin Kim](https://github.com/jlevy/squares/issues/1373) | Computer search over 37,526 cases, by two programs |
| `s(72) <= 8.999562863581` | 9, the plain grid | A packing with exact rational coordinates |

**No case is solved.** Below the best known packings, a gap remains for 42 (6.95 to 7) and 41 (6.90 to about 6.92670).
Joost de Winter reported an exact check of the packing of 72 with a separate program
([issue 1467](https://github.com/jlevy/squares/issues/1467)). Nobody outside the project has reviewed the bounds for 41 and 42.

Credit: Ender Bailey using Claude Opus 5.6. The work they build on is listed at the end.

## 72 squares

[`n072/n072.cert.json`](n072/n072.cert.json) gives each square by its centre `x`, `y` and `t = tan(angle/2)`, all rational.
[`n072/n072_witness.yaml`](n072/n072_witness.yaml) is the same packing in the Witness/v2 format of the Squares Project, and
[`n072.svg`](n072/n072.svg) is a picture. The checker is exact and needs only Python 3.11:

```sh
PYTHONPATH=src python3 -m verify n072/n072.cert.json
```

The independent checker of the Squares Project,
[`check_rational_witness_independent.py`](https://github.com/jlevy/squares/blob/main/packing/devtools/check_rational_witness_independent.py),
also accepts it.

**In Lean.** [`lean/N072.lean`](lean/N072.lean) proves that 72 unit squares fit in side 8.999562863581. The check runs in Lean's kernel and uses only its three standard
axioms (no `native_decide`). The statement `Sq26.Packs` is [Michael Li's definition](https://github.com/MichaelLLi/packing-26-unit-squares) (MIT), and
[`PackingCheck.lean`](lean/PackingCheck.lean) proves that a list of squares that passes the check is a packing. With [elan](https://github.com/leanprover/elan) installed:

```sh
cd lean && lake exe cache get && lake build
```

This downloads Mathlib. The last lines should list `propext`, `Classical.choice` and `Quot.sound`. The Lean file is written from the certificate by
[`packing_to_lean.py`](lean/packing_to_lean.py), which needs no trust. A Lean checker for rational packings already existed in chelokot's
[Square Packing Archive](https://github.com/chelokot/square-packing-archive) (Apache-2.0). No code was taken from it.

## 41 and 42 squares

The argument is in [`PROOF.md`](src/marks/PROOF.md). In short: 45 marks are placed so that every unit square in the container
contains one. Each packed square owns the mark nearest its centre, so with 42 squares exactly three marks are unused, and with
41 exactly four. That gives 3,611 and 37,526 cases up to reflection. In each case a search shows that the squares cannot all
be placed.

At side 6.95, for 42 squares:

| Program | Arithmetic | Cases closed | Work |
| --- | --- | --- | --- |
| First, [`look42.cc`](check43/look42.cc) (C++) | Integers, rounded outwards | 3,611 of 3,611 | 334,505 steps, 10.6 CPU-hours |
| Second, [`finer_marks.py`](scripts/finer_marks.py) (Python with Numba) | Floating point with a safety margin | 3,611 of 3,611 | 202,476 steps, 20.9 CPU-hours |

`look42.cc` is `check43.cc` with another choice of splits: it tries up to 20 and takes the one whose two halves shrink most. The rules that remove
placements are the same. The file also holds a rule for side 7, which is switched off here.

The bound for 41, and the earlier bound of 6.94 for 42:

| Program | Arithmetic | 42 at 6.94 | 41 at 6.90 |
| --- | --- | --- | --- |
| First, [`check43`](check43) (C++, adapted from Joost de Winter's code) | Integers, rounded outwards | 3,611 of 3,611, 26 CPU-hours | 37,526 of 37,526, 58 CPU-hours |
| Second, [`src/marks`](src/marks) (Python with Numba) | Floating point with a safety margin | 3,611 of 3,611, 35 CPU-hours | 37,526 of 37,526, 90 CPU-hours |

The tables in [`results`](results) have a row for each case. They record outcomes and are not proofs that can be checked by themselves:
to check a case, run it again.

**What the two programs share.** No code, but the same marks, the same way of forming cases and the same two rules (two squares must
not overlap, and seven separate squares cannot each cut a length of 1 from one line shorter than 7). An error in that argument would
affect both. The author of the second program had read the first.

### Check it

```sh
python3 -I results/check_tables.py       # every case is in the tables once, for both programs
python3 -I check43/cover43.py            # every unit square in side 7 contains a mark (exact)
```

For 42 at side 6.95, on Linux with g++, after `pip install -r requirements.txt` for the second program:

```sh
g++ -O3 -march=native -std=c++20 -DBINS=128 -DSIDE=6950000 check43/look42.cc -o look42
LOOK=20 python3 -I check43/run.py 42 ./look42 log42-6.95.txt 0 3611 8
python3 scripts/finer_marks.py 6.95 --squares 42 --cases 0-3610 --bins 96 --tries 40 --jobs 8 --out second42-6.95.csv
```

For the other results, first program. Most cases close with 64 angle bins. The second build does those that do not:

```sh
cd check43
for b in 64 128; do g++ -O3 -march=native -std=c++17 -DSIDE=6940000 -DBINS=$b check43.cc -o c42-$b; done
python3 -I run.py 42 ./c42-64 log42.txt 0 3611 8
python3 -I run.py 42 ./c42-128 log42.txt 0 3611 8
```

For 41, use `-DSIDE=6900000`, `run.py 41` and the range `0 37526`.

Second program, after `pip install -r requirements.txt`:

```sh
PYTHONPATH=src python3 -m marks 6.94 --squares 42 --nodes 200000 --jobs 8 --out second42.csv
python3 scripts/finer_marks.py 6.9 --squares 41 --cases 0-37525 --bins 96 --jobs 8 --out second41.csv
```

A shorter range of cases gives a quick sample. All of these can be stopped and started again.

Control: real packings must survive the search. With a checkout of jlevy/squares,
`python3 -I check43/controls43.py PATH --side 6940000` places the known packings of 37 to 41 squares at random and checks that none is refuted.

### Not done

- No review from outside, and no formal proof of these two bounds.
- The second program rests on a rounding argument, not on exact arithmetic.
- The compilers and the computers are trusted.

## Credit

- **72:** made by shrinking the packing of 90 squares by [Joost de Winter](https://github.com/JoostdeWinter/square-packing/tree/main/n90)
  (MIT licence, copyright 2026 Joost de Winter). That packing improves one by jazivxt (T-303), which was built from a crop of
  de Winter's packing of 157.
- **41 and 42:** the line search and the code that `check43` is adapted from are Joost de Winter's
  ([issue 1330](https://github.com/jlevy/squares/issues/1330)). The marks follow Wolfram Bentz, the unused marks and lines are wlo2's,
  and the overlap rule is Mira Cult's. Yubin Kim used 45 marks with three and four unused for 42 and 41 before us.

The programs, the searches and this text were made by Claude Opus 5.6 (Anthropic) in a project of Ender Bailey.

Licence: [MIT](LICENSE). Parts adapted from Joost de Winter's work: [MIT](LICENSE.de-Winter).
