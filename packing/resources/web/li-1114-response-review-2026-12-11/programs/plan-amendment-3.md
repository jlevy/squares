# Amendment 3 to the Plan (Lane r1114b): A Fault of This Lane’s Driver

Written at 2026-12-11T18:50:16Z, while the board run was at about 7,900 of 13,755 cases
and before the clean-room sample B2 had begun.

**The fault.** `r1114b_replay.py` kept its files in a work folder named after the part
number alone, `RUN/w<I>`, and wrote the engine’s proof tree there under one fixed name.
From 18:22:06Z to 18:37:11Z two processes of this lane used `RUN/w0` at once: worker 0 of
the board run (`--part 0/3`) and the two runs of the interpreter condition
(`--part 0/1`, the first 20 cases under CPython and then under PyPy). Each could
overwrite the other’s proof tree between the engine’s exit and the joining of tree and
header. A certificate joined from another case’s tree is not the certificate of record.

**What it did.** Fourteen result lines carry a certificate whose SHA-256 differs from the
case table’s, and both checkers refused every one of the fourteen: five lines of the
board run (positions 5877, 6270, 6360, 6396 and 6714 of the order, all of worker 0, all
inside the window), six of the CPython run and three of the PyPy run. No line outside
the window, and no line of the two other workers, has a digest that differs.

**Why no other line is affected.** A line counts only if its certificate has the digest
of the case table, and the digest is taken from the same file the checker then reads; the
file’s name holds the unowned set, and no two processes worked on the same case at once.
A line with an equal digest therefore reports a check of the certificate of record,
whatever happened in the folder.

**The repair, and its rules.**

1. The driver now uses a folder private to the process, `RUN/w<I>-<pid>`, and has an
   option `--only` that restricts a run to listed cases. Nothing else in it changes.
2. The five cases of the board run are run once more, alone, when the first pass has
   ended: a second pass, labelled as one. A case of it counts under the plan’s rule
   unchanged: the regenerated certificate has the digest of the case table and `e1check`
   accepts it with the marks used disjoint from the unowned set.
3. The tally is reported twice: on every line as written, where the frozen rule must
   print `BOARD_INCOMPLETE` because five lines say `REJECT`; and on the lines with the
   five spoiled ones set aside in a file of their own and the second pass added. The
   review states both and says which claim rests on which.
4. The interpreter condition is run again from the start, first 20 cases under each
   interpreter, in private folders. The spoiled runs are kept as receipts. The run of
   the 18 test certificates was not in the shared folder and stands: its two result
   files are equal apart from the times.
5. As a control, the fault is reproduced on purpose when cores are free: two processes
   in one folder on a few cases, to show that the symptom is the one observed (another
   digest, refused by both checkers).

**What the fault shows about the checkers.** In fourteen unplanned instances a
certificate made of the right header and a wrong proof tree was offered to `e1check`,
and in nine of them also to the clean-room checker; none was accepted.
