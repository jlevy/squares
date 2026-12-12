# Amendment 2 to the Plan (Lane r1114b)

Written at 2026-12-11T17:25:00Z, before any checker had read a tree of agent h1.

**1. The time limit of the clean-room checker on h1's trees (a change).** Amendment 1
chose, per case, the first file in the order of at most 30 MB. The source's table
records 53 to 131 seconds of `e1check2` for the seven chosen files, and on 2 December
the clean-room checker needed 30 times the time of `e1check2` on a tree of the same
kind (1,725 against 57 CPU-seconds). At the plan's limit of 30 minutes per run, four of
the seven would end undecided by the clock alone, which is CPU spent for nothing. For
these runs only, the limit per run is 60 CPU-minutes. The cap of 2.5 CPU-hours on the
whole clean-room sample of h1's trees stands, and so does the rule that a run which
hits its limit is recorded undecided and not retried. Every other limit of the plan is
unchanged.

**2. The interpreter for the trees.** CPython 3.14.7, as planned. PyPy 3.11.17 is used
for the trees only if the condition of the plan holds for the certificates without
splits (the first 20 of the order and the 18 test certificates) and, in addition, the
regenerated f1 tree of case (5,14,16,17) gives the same result under both interpreters
with byte-equal leaf-domain files. That one tree, checked twice, is also the first of
the two clean-room checks of finding F2.

**3. Control K5.** The h1 tree of the control is the first file of the clean-room
sample, case (10,13,16,19), offered with the unowned set of case (10,13,14,16). Its CPU
time counts within the 4 CPU-hours of F1.
