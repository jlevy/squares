# Records of the runs

This is a selection. The complete returns of the eight jobs hold compiled files, native libraries and job numbers of the cloud service. We keep them in one archive of 841 files with the SHA-256
`c766f9b9d2ee2ebba3fd905e1184c5e0b8074211d6f0e1a169d7ec947e748c5e`.

`AUDIT.md` tells what was done. The files in `batch_*` and `join` were written by the jobs themselves and are unchanged. Two tables were made afterwards: `CLASSES_RUN.tsv` collects the numbers of the 269
evaluations from the seven folders, and `ORIGIN.tsv` gives for each file below `lean/SqPack/` except `lakefile.toml` its digest, a job that had it among its inputs, and its name in the input list of that job (`Conditional43.lean` is newer than the jobs).

| folder | job | classes |
|---|---|---:|
| `batch_1` | `t2o_n43c` | 45 |
| `batch_2` | `t2o_n43e` | 45 |
| `batch_3` | `t2o_n43g` | 1, the class (6, 25) |
| `batch_4` | `t2o_n43h` | 44 |
| `batch_5` | `t2o_n43i` | 43 |
| `batch_6` | `t2o_n43j` | 45 |
| `batch_7` | `t2o_n43k` | 46 |
| `join` | `t2_n43join` | the theorem over all 269 |

In each folder `batch_*`:

| file | content |
|---|---|
| `SOURCES.sha256` | the input list of the job. It also names the job's own scripts and notes; of these only `run.sh` is here |
| `run.sh` | the script that ran on the machine |
| `SUMMARY.txt` | its log, up to the exit number |
| `RUNS.txt` | the class modules of this batch |
| `VERDICT.tsv` | the result for each class, and the SHA-256 of its compiled module |
| `AXIOMS.txt` | the axioms of each theorem as Lean printed them |
| `build_B.out` | the complete output of Lake for the evaluations. The warnings in it are remarks on style in the program's sources |
| `times_B.txt` | seconds on the clock for each class |
| `PEAKS.txt` | for each class: processor seconds, and the largest resident and private memory in KB, sampled while it ran |
| `cpu.txt` | how many processors were busy, every 20 seconds |
| `box.txt` | the machine |
| `RETURN.sha256` | the list that the job made of its own output. It also names files that are not here: the archive of the compiled modules (`objects.tgz`), the native library with its C and object files, the samples of all processes (`processes.txt`), small logs of the start (`build_A.out`, `setup.log`, `errors_*.txt`), copies of the input and notes (`PRERUN.md`), and in batches 1 and 2 also 39 empty marks `*.sagemaker-uploaded` of the upload service |
| `link/COMMANDS.txt`, `link/VERSIONS.txt`, `link/SHA256.txt` | how the program was compiled and linked, with which compiler, and the digests |
| `link/LIBRARY.txt`, `link/MAPPED_AS.txt`, `link/BOUND.txt`, `link/LOADED.txt` | which library file each evaluation had loaded, and that this file did not change during the run |

In the folder `join`:

| file | content |
|---|---|
| `SOURCES.sha256`, `run.sh`, `SUMMARY.txt`, `box.txt`, `RETURN.sha256` | as above |
| `STATEMENT.txt`, `AXIOMS.txt` | the theorem and its axioms as Lean printed them |
| `AXTYPES.txt`, `AUDIT.txt` | the types of the axioms, and the result of `N43Join/Audit.lean` |
| `OBJS.sha256` | the digests of the 1,365 files that were unpacked from the archives of the seven jobs |
| `build_J.out.gz` | the complete output of Lake for the soundness proof, the theorem and the audit (packed) |
| `CARRIER_OBJECTS.sha256`, `build_C.out` | the 13 modules of the geometry: the built files, and what Lake printed |
| `IMPORTS.sha256.gz` | every module in the environment of the audit, with the compiled file and its SHA-256 (packed; the digest in `RETURN.sha256` is that of the unpacked file) |

`RETURN.sha256` of the join also names files that are not here: the archives of the compiled modules, working lists of the script, and `PRODUCERS.tsv`, a table of the seven jobs. We leave that table out because it holds job numbers of the cloud service; the digests in it can be taken from the folders `batch_*`.

In the folder `not_counted`: the log, the list of classes, the results and the measured times of the four earlier jobs (`AUDIT.md`, Section 2). The first three have no return list, and that of `b` is not here, so nothing but our word binds these files to the jobs.

| folder | job | end |
|---|---|---|
| `a`, `d`, `f` | `t2o_n43a`, `t2o_n43d`, `t2o_n43f` | all classes proved, then no complete list of the output: exit 4. (Their logs end with `exit 0`: that line is written before the list is made, see the last lines of `batch_1/run.sh`) |
| `b` | `t2o_n43b` | the class (6, 25) `false`: exit 3 |

The log of `b` says `a log names sorry`: where an evaluation gives `false`, the module does not compile, and Lean puts `sorryAx` in the place of its theorem.

In the folder `checks`: what our own programs printed when they read the returned files.

| file | content |
|---|---|
| `same_twice.txt` | the second runs against the first runs, 178 classes: compiled modules, C files, library, Lake's records |
| `class_records.txt` | the 269 compiled class modules followed back by Lake's records |
| `join_read.txt` | the return of the join, read by a separate program |
| `plain_lake.txt` | three class modules built by Lake in this project, against the recorded ones |
| `home_test.txt` | the output of `tools/run_all.sh` on the copy with two classes. The modules had been built before, so Lake only repeats their messages. The times say nothing: each call of Lake waited for other work on that machine |
| `conditional.txt` | the build of `Conditional43.lean`, the proof without its evaluations, from an unmodified copy of this folder at home |
| `stored_logs.txt` | `outside/check_logs.py` on kept logs of the second program and on damaged ones |
| `options.txt` | the options for Lean, its version and the threads of the evaluations in the project files of all jobs, against `lean/SqPack/lakefile.toml` |
| `faults.txt` | the faults planted against `tools/check.py` in the copy with two classes |
| `check_with_join_output.txt` | `tools/check.py` for all 269 classes, with the output of the join in the place of Lean and Lake. Nothing was run again in this test: where a line says `the audit, run again`, the script read the output of the join's audit |
