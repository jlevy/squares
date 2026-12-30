# What was run, where, and with which result

Eight jobs on rented cloud machines stand behind the theorem: seven computed the 269 evaluations, and one built the mathematics from its sources and joined the
269 results to the theorem. A selection of their records is in `receipts/`; `receipts/README.md` says what is left out. All times are UTC, 2026-12-24.
Where this text reports something that no file of this folder shows, it says "by our notes".

## 1. The 269 evaluations

Every machine had an Intel Xeon Platinum 8488C with 192 processors and 743 GB of memory, and Lean 4.36.0 (commit `611c117b…`), freshly installed.

| batch | classes | start – end | on the clock | processor time | largest process (private memory) | busy processors |
|---|---:|---|---:|---:|---:|---:|
| 1 | 45 | 11:12:09 – 11:33:57 | 1308 s | 59.8 h | 4.1 GB | 170 |
| 2 | 45 | 11:18:59 – 11:43:09 | 1450 s | 63.4 h | 3.5 GB | 163 |
| 3 | 1 | 11:43:03 – 11:49:41 | 398 s | 16.6 h | 8.8 GB | 169 |
| 4 | 44 | 12:10:41 – 12:31:46 | 1265 s | 59.6 h | 7.0 GB | 176 |
| 5 | 43 | 12:15:39 – 12:31:07 | 928 s | 42.4 h | 1.2 GB | 174 |
| 6 | 45 | 12:18:16 – 12:40:18 | 1322 s | 61.0 h | 3.5 GB | 171 |
| 7 | 46 | 12:22:19 – 12:45:41 | 1402 s | 58.8 h | 3.2 GB | 155 |
| sum | 269 | | 8073 s | 361.5 h | | |

Processor time and memory were sampled while the runs went on; they are close, not exact. The cheapest class, (0, 1), took 12 minutes of processor time and
the dearest, (6, 25), 16.6 hours. Half of the classes took less than 50 minutes. `receipts/CLASSES_RUN.tsv` has every class.

Each job did the same steps: it compared its input with the list `SOURCES.sha256`; built the modules of the program; compiled them once more to one native library and kept it, with its C files;
let Lake build the class modules, each of them with this library loaded; looked at every running process and noted which library file it had in memory; and at the
end read each result again. A class counts as proved only if Lake ended without an error for it, the compiled module is there, the process ran the kept library, and the
printed axioms of its theorem are exactly `propext`, `Classical.choice`, `Quot.sound` and its own `….native_decide.ax_1_1`. The rule "exit 0, all classes proved, and a complete
list of the output that agrees with the files" was fixed before the start (by our notes). All seven jobs met it.

## 2. Four earlier runs that do not count

The classes of batches 4 to 7, and the class (6, 25), were first computed by four other jobs. None of these was accepted.

- Three jobs proved all their classes and then failed to make the list of their output, because temporary files of the upload service
  disappeared while the list was being made. Their own logs say `exit 0`; the script then ended with exit 4 (by our notes).
- The fourth ended with exit 3: for the class (6, 25) the program answered `false`. It had given up its search. This is no contradiction, only no
  proof. The search was then given finer cuts and splits from depth 40 on, and 70 more levels of depth (`Deep43.lean`), and with it the class is batch 3.

The other 178 classes of these four jobs were computed a second time, as batches 4 to 7. All 178 compiled modules came out the same, byte for byte (`receipts/checks/same_twice.txt`; `receipts/not_counted/` has the records of the four jobs). The proof uses the second runs only.
The four jobs cost 242.6 hours of processor time on top of the 361.5.

## 3. The recorded runs and `tools/run_all.sh`

The class modules, the program and all other Lean files but one are the same bytes in the jobs and in `lean/SqPack/`: `receipts/ORIGIN.tsv` gives for each file its digest, a job that had it among its inputs, and its name in the input list of that job. The one is `SqPack/T2/Opus/N43/Conditional43.lean`, the proof without its evaluations: it was written after the jobs, the theorem in `N43Join/Final.lean` does not use it, it was built at home, and `REVIEW.md` does not speak of it. The build around the files differs in three points.

- **The library.** The jobs compiled the C files of the program with `leanc -O3 -DNDEBUG` and linked them by their own script (`receipts/batch_*/link/COMMANDS.txt`). Here
  Lake does it (`precompileModules = true`), with the same two options for the C compiler.
- **The project file.** The jobs had separate ones for the evaluations (package `opus43n`) and for the join. Here there is one project, `SqPack`. The options for Lean, the version of Lean and the number of threads of every evaluation are the same in all of them (`receipts/checks/options.txt`).
- **One machine or several.** The jobs carried the compiled class modules from seven machines to an eighth. `tools/run_all.sh` builds everything in one place.

**`tools/run_all.sh` has not been run as a whole.** It was tested at home on a changed copy of this folder: two of the 269 classes, (0, 39) and (21, 23), with more threads; a theorem about these two in the place of the last one; the number 269 replaced by 2 in the scripts; and the compiled Mathlib of our own installation in the place of the one that `tools/setup.sh` fetches.
The fetching itself was done on the machine of the join (Section 5), with the same entry for Mathlib in the project file and the same `lake-manifest.json`. The two halves, fetching and building, were not tested together on an empty machine.
In the copy at home the geometry, the soundness proof, the two evaluations, the small theorem and its audit were built, and `tools/check.py` ended with `CHECK PASS` (`receipts/checks/home_test.txt`). On that machine every call of Lake had to go through a wrapper of ours (by our notes).
One part was built at home from an unmodified copy of this folder, with its own project file and by the command of `BUILD.md`, to which only the flag `--no-cache` was added: the proof without its evaluations, `isOptimal_43_of_evaluations` (`receipts/checks/conditional.txt`). Only the packages were taken from our own installation.
The class (6, 25) was not evaluated at home. Its search function, `runDeep`, was tried by a short evaluation that is no part of the proof: it stopped at depth 4 and answered `false`, as expected, and the process had loaded the library that Lake had linked (by our notes).

32 faults were then planted in the copy
or in what Lean and Lake had printed, among them a changed class module, a missing file, an `axiom` behind a comment, a second theorem in a class module, other depths in a class module and in the table of the classes, a report with `sorryAx`, and an axiom with another type. `check.py` refused
each of them for its own reason (`receipts/checks/faults.txt`). One more, a changed class module with the list of digests made anew, was refused by Lake itself (by our notes).

The complete `tools/check.py`, for all 269 classes, was run on this folder in one more way: what the join of Section 5 had printed, and for `Conditional43.lean` what Lean had printed at home, was put in the place of Lean and Lake. It ended with `CHECK PASS` (`receipts/checks/check_with_join_output.txt`). This tests the script; it is not a run of
the evaluations.

## 4. Comparisons between the files

- Every compiled class module was followed back by Lake's own records to its source, its options, the modules it imports and the library that was loaded (`receipts/checks/class_records.txt`). These records are in the archives of the compiled modules, which are not in this folder. The three modules
  `Prog43`, `Search43` and `Wide43` are the same in all seven batches. The six batches that use `runWide` had the same library, with SHA-256 `0f79fc40…2b27`. Batch 3 has its own, `7ab5ecb3…45e9`, because `Deep43` is linked with them.
- Three class modules were built again by Lake in copies of the project of this folder: (0, 1), (0, 39) and (21, 23). Each compiled file has the same bytes as the recorded one after the name of the Lake package in it, `opus43n`, is
  exchanged for `SqPack` and the addresses inside the file are moved with it. So the two ways to link the program led to the same modules here (`receipts/checks/plain_lake.txt`).

## 5. The join

The eighth job, `t2_n43join`, ran on a machine of the same kind, 13:31:13 – 13:33:56 (163 s), and ended with exit 0. In this order:

- It unpacked the 269 compiled class modules and the four compiled program modules from the archives of the seven jobs and compared each file with the records of its job. In this job Lake does not know
  these modules. They stand on the search path of `lean` as finished files, and their digests were compared again at the end.
- It fetched the compiled Mathlib of the pinned revision with `lake exe cache get`.
- It built 20 modules from their sources: the 13 of the geometry and the calculus, the 5 that prove the program sound, `N43Join/Final.lean` and `N43Join/Audit.lean`. Both calls of Lake ended with 0, without an error
  and without a `sorry`.
- The theorem has the type `SqPack.IsOptimal 43 7` and 272 axioms: the three standard ones and one for each class, each with the type `decide (the evaluation of this class) = true`
  (`receipts/join/AXIOMS.txt`, `AXTYPES.txt`, `AUDIT.txt`).
- It listed the 11,834 modules in the environment of the audit (all that the audit module imports, so without itself), each with the compiled file to which its name leads and the SHA-256 of that file (`receipts/join/IMPORTS.sha256.gz`): the 273 unpacked ones, 19 built there, and
  11,542 of Lean, Mathlib and its packages.

A separate program read the returned files afterwards. It takes no verdict of the job on trust: it made its own list of the 269 classes and of the axioms they need, followed Lake's records from each compiled module to its source, and compared the
11,542 foreign modules with our own installation of the same versions: they are the same files, byte for byte. (This is about the `.olean` file of each module; the files `.olean.server` and `.olean.private`, which Lean writes beside it for many modules of Mathlib, were not compared.) No check failed (`receipts/checks/join_read.txt`). The line "1 of 13" in that file is no failure: Lean writes the path of a source into compiled files, so our
own 13 modules of the geometry, compiled in another folder, are other files than those at home, and Lake's records of what is built on them differ, too. Their sources are the same.

The reviewer accepted this return on 24 December 2026 (`REVIEW.md`). Three separately written programs had read the same return: the reviewer's own, the one of the author of the join, and the one just described. The reviewer also did what no job had done:
it took the compiled files of the 292 project modules below the audit, started from a Lean that knew Mathlib and nothing of this project, and gave their declarations to Lean's kernel once more. The kernel accepted them and ended with the theorem, on the three standard axioms and the 269 evaluations.
Lean's replay tool leaves out `unsafe` and `partial` constants, here 36 of 1,978; the theorem uses none of them. Outside comments no source of these modules has the two words (`tools/check.py` looks for them); Lean makes such constants itself.

## 6. Is the theorem the one that is written here?

`N43Join/Audit.lean` reads the finished environment of Lean and compares the type of the theorem with `SqPack.IsOptimal 43 7`, and the types of the 269 axioms with the 269 statements written in that file. Names alone are not
enough: the module fails if an axiom has the right name and another type. This was tried with two false copies of the class (6, 25). One had an axiom written by hand under the right name, the other an evaluation with other
depths than its source. In both the list of the 272 names was as expected, and the audit refused both (by our notes).

What the audit cannot see is where an axiom comes from: one written by hand with the right name and exactly the right type would pass it. The sources exclude this. Each class module is one theorem proved by `native_decide`,
no module below the theorem declares an axiom (`tools/check.py` looks for the word outside comments and strings), and in the seven jobs
Lake's records bind each compiled class module to its source (Section 4).

The reviewer of this work is an AI model as well, OpenAI GPT-6.2 Astra. It is not independent of the proof in every part: the reduction to two free marks (`SqPack/T2/Review43Marks.lean`) is its work. It wrote a second derivation of the theorem from the same 269 results, with the cases in the same order and grouped in another way,
and without `N43Join/Final.lean`. By our notes that derivation gives the same statement and the same 272 axioms; `REVIEW.md` does not mention it, and it is not in this folder. In the reviewer's check the 269 axioms are compared as whole expressions, including the instance that decides the equation.

Some words of `REVIEW.md`: the *producers* are the seven jobs of Section 1; the *carrier modules* are the 13 of the geometry and the calculus; the *leaves* are the 269 evaluations; a *pin* and a *seal* are the SHA-256 of a list of files: of the input list and of the output list of the join; the *daemon* is our program that starts the jobs; the *side-eight cell* is another case, which this folder does not treat. Its credit line gives the set-up with free marks and the rule of chords ("vacancy/chord setup") to wlo2; both are older than that, see `README.md`, Credits.

## 7. The same cases outside Lean

Two programs in C++ decided the same 269 cases (`outside/README.md`). `outside/four_answers.tsv` shows, for each case, the two programs, each with a complete repetition of 24 December 2026, and Lean: all exclude all 269.
The second program is the one whose result does not have to be computed again to be checked: its search leaves a log of the steps for each case, and a separate program, `outside/second/chk43.cc`, follows the log against the 45 marks and searches nothing. The logs (5.7 GB) are not in this folder: `replay2.py` makes each of them again, has it checked and deletes it.
All three programs follow the same method, so an error of the method would be in all of them. The method itself is what the Lean proof of soundness covers.

## 8. What was not done

- The kernel did not carry out the evaluations. That is why they are axioms, and we have no kernel proof of the 269 cases.
- No person or group outside this project has repeated the runs.
- The join takes the compiled modules of the seven jobs as they are. Lean's kernel went over the declarations of this project once more afterwards (Section 5), but not over Mathlib: that is the compiled library that its project offers for download.
- `tools/run_all.sh` has not been run as a whole (Section 3), so nobody has yet built all of this folder, with the 269 evaluations, by one command.
