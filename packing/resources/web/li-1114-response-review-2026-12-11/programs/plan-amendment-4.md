# Amendment 4 to the Plan (Lane r1114b): The Host’s Memory Limit

Written at 2026-12-11T21:00Z. No verdict of the clean-room checker on a tree of agent h1
is known at this time: no run has ended by itself.

**What happened.** The session’s processes share a memory limit of 13,674 MB. At
20:45Z four clean-room checks of h1’s files were started together under PyPy, beside the
four workers of the sample B2. At 20:50:50Z the host’s kernel killed the check of the
third file (case (7,15,16,19), 29.7 MB) at 2.96 GB of memory and 164 CPU-seconds. The
kernel log has that one kill and no other; every line of B2 so far says `ACCEPT`.
At 20:57:46Z I paused the checks of files 2 and 4, and at 20:59:13Z I stopped the check
of file 4 (case (13,14,15,16), 432 CPU-seconds) to free 3.4 GB before the kernel killed
another process. The check of file 1 was never touched and runs on.

**The driver’s label is wrong for these two.** `r1114b_check_files.py` wrote
`UNDECIDED_TIME_LIMIT` for both, because it read any kill signal as its CPU limit.
Neither run reached a limit of time and neither is a verdict on a certificate. The two
lines are kept as `out/h1-own-3.killed-by-host.jsonl` and
`out/h1-own-4.stopped-by-lane.jsonl`. The driver now writes `KILLED_BELOW_TIME_LIMIT`
for a run ended by a signal below 95 percent of its CPU limit; nothing else in it
changes.

**The rules from here.**

1. The clean-room checker runs on one tree at a time while B2 runs.
2. File 1 (case (10,13,16,19)) runs on. File 2 (case (5,13,14,22)) is resumed when
   file 1 has ended; its CPU limit of 60 minutes counts from its start, as before.
3. Files 4 and 3 are then run once more from the start, each alone, the smaller first,
   under the unchanged limit of 60 CPU-minutes. A run that the host kills again is
   recorded as undecided for memory and is not run a third time.
4. The CPU seconds of the two ended runs (164 and 432) count within the cap of 2.5
   CPU-hours of this sample.
5. The sample ends with these four files, of cases (10,13,16,19), (5,13,14,22),
   (7,15,16,19) and (13,14,15,16). The files of cases (7,10,16,19), (10,13,14,16) and
   (10,12,13,19) are not attempted clean-room: one at a time they would add more than an
   hour to a session that has run for four. This narrows the sample of amendment 1; it
   is decided before any verdict of the sample is known.
6. B2 is unchanged.
