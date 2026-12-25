# Two programs outside Lean

They decide the same 269 cases. The Lean proof does not use them: they are here because their answers agree with those of the Lean program, case by case
(`four_answers.tsv`). Both need Linux on an x86-64 processor, g++ with C++20 and Python 3. Licences and origin: `../THIRD_PARTY.md`.

Run all commands from the top of this folder, the one with `MANIFEST.sha256`. Python must run without `-O`, and `PYTHONOPTIMIZE` must not be set (`unset PYTHONOPTIMIZE`): the scripts check many things by `assert`, and `first/receipt.py` and `second/replay2.py` do not notice by themselves that it is switched off.

Both work with whole numbers. Where they use the type `double`, it is for one of three things: to choose a line or a split, which needs no proof; to hold a whole number below 2^53, where it is exact, also in the tests that decide which corners of a polygon go; or to pick by a quotient
with an error bound the few lines that are then compared exactly.

## `first/`: a search that decides each case by itself

`ck_v5.cc` treats one case: it prints `EMPTY a b` if the search has excluded every place. `coverpoly.py` proves that every unit square in the square of side 7 contains one of the 45
marks. `receipt.py` compiles the program, checks the cover, makes the list of the 269 cases, runs them, and keeps one receipt for each.

```sh
(cd outside/first && bash replay.sh 7000000 16 MYRUN)    # side 7 in millionths (the only side with its marks here), 16 cases at a time (at most 28), a new name
```

Our repetition of 2026-12-24 is in `first/runs/COLD332/`: `RESULT.json` says `PASS`, 269 cases accepted, no pair of marks left over, 1,694,815 nodes. It took 76 minutes with 22 workers and
13.3 hours of processor time. In every case the nine counts (nodes, ends, cuts of each kind, depth and others) are those of our first run (`first/runs/R7/`). A CPU without AVX-512 may give other counts.

## `second/`: a search that writes a log, and a separate program that checks the log

The four `logger*.cc` are the search with a log of its steps; nobody has to trust them. `chk43.cc` reads the log and checks each step against the 45 marks. It was
written from the mathematics, without code of the first program, and it measures in another unit. A wrong or incomplete log can only make the check fail.

```sh
(cd outside/second && python3 replay2.py MYRUN 16)       # all 269 cases, 16 processes; about 25 hours of processor time, more on a busy machine
(cd outside/second && python3 replay2.py ONE 2 0_1)      # one case: the last line says PART accepted 1 of 1, exit status 3
```

In the first pass 11.4 hours went to the loggers and 13.1 hours to the checker. The 269 logs together have 5.7 GB and are not in this folder: `replay2.py` makes each one, has it checked, and deletes it. `HOW.tsv` has the digest of every log; on a CPU with AVX-512
the loggers write the same bytes again. A log is a certificate: whoever has the logs can check them without any search, with a program that knows only the 45 marks. The digest need not be ours, only the steps must be right.

To make one log and keep it, here for the case (0, 1), and to check it (about a minute; the last line says PART, exit status 3):

```sh
mkdir -p LOGS && rm -f LOGS/0_1.log                      # the logger does not write over a log
(cd outside/second && g++ -std=c++20 -O3 -march=native -mprefer-vector-width=512 -ffp-contract=off -DSIDE=7000000 -DMG0=1500 logger1.cc -o logger1)
(cd outside/second && LM=2.9 LD=10 LOG=../../LOGS/0_1.log ./logger1 marks.txt 0 1 5 11 10000000 3733 65 6000 0 14000)
python3 outside/check_logs.py LOGS 1 0_1
```

For another case `HOW.tsv` names the logger and the number in the place of 65 (the column `kappa`). When LOGS holds a log for each of the 269 cases, `a_b.log` or `a_b.log.xz`:

```sh
python3 outside/check_logs.py LOGS 16                    # 13 hours of processor time; the last line says PASS only if all 269 are accepted
```

In our first pass (2026-12-22) each of the 269 logs was accepted: `second/first_pass.tsv` has the line that the checker printed for each class, or its lines where a log was checked in parts. The classes were run group by group, with one of the four loggers each (`HOW.tsv`). The script
`replay2.py` was written afterwards; it repeats everything by one command. Its first complete run (2026-12-24, 12:46 – 15:07 UTC) is in `second/runs/COLD333/`: `RESULT.json` says `PASS`, 269 cases accepted, no pair of marks left over. Every log has the digest of the first pass, and `four_answers.tsv` has a column for this run.

## `four_answers.tsv`

One line for each case: the counts of the first program and whether its repetition gave the same nine; the answer of the second program, the SHA-256 of its log, and whether its repetition gave the same answer and the same log; the answer of the Lean
program, its time in seconds, the batch, and the SHA-256 of the compiled Lean module.
