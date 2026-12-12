# Amendment 1 to the Plan (Lane r1114b)

Written at 2026-12-11T17:18:30Z, after the pilot of board 1113/200 and after the release
archives were unpacked and digested, and before any checker had read a tree of agent h1
and before any certificate of the clean-room sample B2 beyond the two of the driver's
smoke test had been checked.

**1. The pilot's result and B1's scope (the plan's rule applied, not changed).** The
first 200 cases of the order cost 441 CPU-seconds with the source's engine and
`e1check` (2.21 per case), which projects the board at 8.4 CPU-hours. That is below 20,
so the whole board runs.

**2. The size of B2, fixed now.** The clean-room checker costs about 26 CPU-seconds per
certificate under CPython 3.14.7 and about 20 under PyPy 3.11.17 on the two smoke
cases. B2 is the prefix of the first 1,000 cases of the order (7.3 percent of the
board), about 5.5 CPU-hours, and is capped at 6. The plan allowed B2 whatever the
budget left; the lane fixes a smaller size so that the whole lane ends well under its
30 CPU-hours. The interpreter rule of the plan stands: PyPy only if its result files
are byte-equal with CPython's on the first 20 certificates of the order and on the 18
test certificates.

**3. The clean-room sample of h1's trees (a change).** The plan took, per case, the
first tree in the order. The stored files are 19 to 233 MB, and the clean-room checker
needed 1,725 CPU-seconds for a tree of 19 MB on 2 December; a file much above 30 MB
would end at the 30-minute limit undecided. The sample is therefore, per case, the
first file in the order among those of at most 30 MB; case (7,14,15,16) has none (its
smallest is 44.5 MB) and is not attempted with the clean-room checker. The cases are
taken in the order of their chosen files, until 2.5 CPU-hours are spent. The `e1check2`
sample is unchanged: the files in the order, until 1.5 CPU-hours are spent.

**4. Dropped from F6.** The comparison of f1's leaf-domain files with the Lean data
files is not made: the Lean files hold the domains after the board symmetry and in the
roles' frames, so equality needs a map this lane has not written. Every leaf of f1 is
now checked from its leaf-domain file directly, which the Lean copy was a stand-in for
on 2 December.
