# Plan Amendment 1 (2026-12-02T06:53Z): The Time Limit of the Frozen Checker on Stratum S

Written during the first sample window (board 28107/5000, started 06:32:40Z), before any
verdict on a stratum S certificate existed.

**What was measured.** The frozen checker `r1114_check.py` is about twenty to forty times
slower than the source's `e1check` on this host, which other lanes share (load average 5
to 7 on four cores). In stratum N it took 86 to 119 seconds on three certificates of the
adaptive grid (3.7 to 4.2 MB) and 734 seconds on one certificate of the uniform grid of
128 bins (9.4 MB). The first certificate of stratum S, case (6,9,17,20), is on the uniform
grid of 270 bins and has 24.2 MB; the frozen checker had run on it for 15 minutes without
a result when this was written. The stratum S certificates of this board are of that kind
(streams c4 and c5: 10 to 25 MB), so the plan's limit of 20 minutes would have left
worker 2 with one undecided certificate after another and no independent verdict on any
certificate with a split.

**What changes.** For stratum S only, on every board, the limit of `r1114_check.py` per
certificate is 60 minutes instead of 20. Worker 2 was stopped at 06:53Z and restarted from
the head of stratum S with that limit; its window still ends at 08:32:40Z, so nothing is
added to the wall time of the plan. The run that was stopped is kept as
`out/sample-28107_5000-w2-stopped.jsonl` (its header line only: no case had finished).
The limit for stratum N, the limit of 20 minutes for regeneration, the sampling order, the
windows and every control are unchanged. A certificate that reaches the new limit is
still recorded as undecided and counted.

**What does not change.** The frozen checker's text. The driver `r1114_sample.py`, which
is plumbing written after the freeze, gains the option `--own-limit`.
