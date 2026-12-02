# Plan Amendment 2 (2026-12-02T08:00Z): The Remaining Windows

Written during the first sample window, after 23 certificates of stratum N and one of
stratum S of the board 28107/5000 had been through the frozen checker, and before any
certificate of a lower board had been regenerated.

**What was measured.** On this host, shared with other lanes (load average 5 to 7 on four
cores), the frozen checker `r1114_check.py` takes about two minutes on a certificate of
the adaptive grid (4 MB), 12 to 20 minutes on one of the uniform grid of 128 bins (9 MB),
and did not finish in 60 minutes on the first certificate of stratum S (24.2 MB, uniform
grid of 270 bins, 585,563 cuts, two splits), which the source's `e1check` accepted in 89
seconds. A window of the plan therefore yields about ten certificates per worker-hour in
stratum N and almost none in stratum S.

**What was found meanwhile.** A statement tree of the side argument can be regenerated
from the release with the recorded digest (case (10,12,13,18), 19.8 MB), although the
source's documents say the producers' folders are not published. The plan (B7) applies
the checker to every tree certificate that can be obtained, and one side case checked
from end to end by this lane's own programs is worth more to the review than more
certificates of the lower boards, whose claims follow from claim 1 and whose
certificates have the format and the checkers of the board 28107/5000.

**What changes.**

1. At the end of the first window (08:32:40Z) both workers are stopped; a certificate in
   progress at that moment is recorded as not finished and is not counted.
2. The frozen checker then runs with `--ext` on the regenerated tree certificate of case
   (10,12,13,18), with a limit of two hours, the brief's limit for one computation.
3. The windows of the lower boards are run by one worker instead of two, on stratum N
   only: 25 minutes for 28/5 and 12 minutes each for 279/50 and 1113/200, instead of 60,
   20 and 20 minutes with two workers. Stratum S of the lower boards is not sampled by
   this lane's checker; the review says so.
4. The mark property was decided on all four boards before the checker freeze with the
   version of `r1114_marks.py` that lacked the coarse first pass; the frozen version
   repeated the board 28/5 with identical counts. The repeat on the other three boards
   is dropped. The first pass can only find a witness of failure and closes nothing.
5. Controls K6 and K7 on a certificate of stratum S: the frozen checker cannot finish
   such a certificate here, so the mutations of a split certificate are made from the
   source's published test certificate `ctl_valid_split_kind2` (6.2 MB, one split)
   instead of the first accepted certificate of stratum S.

**What does not change.** The frozen programs, the sampling order, the limits per
certificate, the controls' expected outcomes, and the two-process limit.
