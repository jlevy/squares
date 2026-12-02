# Lane r1112: Plan and Controls, Written Before the Source's Programs Were Read

Blind stage 4 review of jlevy/squares issue 1112 (wlo2): `s(31) >= 2989/500 = 5.978`,
Hosono's `mixed_n31_L59775` (T-232) dilated by `11956/11955` onto a declared net of step
`1/14300` (5,925 directions) at core `B = 99993/100000`, which is larger than
`B_old * lambda = 14942011/14943750`.

Subject: `wlo2/s31-lower-bound-5978` at `e637aa6afdc1a645b2c850655fce5752f63303c4`,
`candidate.json.gz`, SHA-256 `d5b8d54a…52d7` (decompressed `5aa1a25f…154b`).

## What Was Read Before This Plan

- The lane's brief and `lane-env.md`; `AGENTS.md`; `result-import.md` (stage 4, and
  "Several Reports at One Count").
- On `main` at `c5775bae40`: the register entries T-232, T-262 and T-327 (claims and
  review blocks); the first 330 lines of the 1018 review (summary, scope, claim, the
  argument, hypotheses, the measure, the archived runs, what that review decided, which
  describes its decider's bounding idea in prose); the layout of the 1018 and 1052 review
  packets, the head of the 1018 `controls-plan.json` and of its
  `checker-frozen-digests.txt`; `packing/sqverify_fast/SOUNDNESS.md` lines 16 to 215 (the
  claim, declared nets, reduction of centres, direction 0) and 343 to 418 (formats M and
  L); the usage section of the crate README; the module docstring of
  `devtools/sqverify_fast_census.py` and its command-line construction; `n-031.md`'s bound
  lanes.
- Issue 1112's body (REST, no comments exist); the bodies and comments of issues 890,
  1039, 1041, 1042 and 1060 searched for n = 31; the retained `claims-final.csv.gz` row at
  31 and the 20 November walk's README.
- From the source at the pin, as data: `README.md` in full; `SHA256SUMS`; the file list;
  the first 1,500 bytes of the decompressed `candidate.json.gz` and the first 700 of
  `source/mixed_n31_L59775_candidate.json.gz`; SHA-256 digests.

Not read: `tools/dilate2.py`, `tools/audit_dilation.py`, `tools/wallscan.py`,
`verify/run_full.sh`, `verify/*`, `controls/*`, `wallscan/*`, `audit/*`; any source file
of `sqverify_fast` (this repository's crate is built and run, not read); the code of the
1018 review's programs; the reviews of T-232, T-262, T-266.

## Order

1. This plan and `controls-plan.json` are frozen (digests in
   `frozen/plan-frozen-digests.txt`) and pushed.
2. The clean-room programs are written, tried on synthetic measures and on the retained
   T-232 candidate only, then frozen (`frozen/checker-frozen-digests.txt`) and pushed.
   Only then are the source's programs, logs and receipts opened.
3. The standing verifier and the clean-room programs decide the certificate and the
   controls. The source's logs are read through frozen programs.
4. Findings are frozen (`frozen/findings-frozen-digests.txt`), then the review document,
   the packet README, and the document-map and SYNOPSIS rows.

No registry record is written.

## What Decides the Certificate

**Premises (exact rationals, `r1112_premises.py`).** Format M: rows `[x0, y0, x1, y1]`
inside `[0, L]^2` with positive extents and masses; `total_mass` the exact sum and below
31; lemma N0 (a) to (e) on the declared net; `L = (2391/400)(11956/11955)`; every row of
the candidate equal to the T-232 row times `11956/11955` with its mass unchanged
(`r1112_measure.py`, against the copy `main` retains).

**The standing verifier.** `sqverify-fast` built from `packing/sqverify_fast` at
`c5775bae40` with the pinned rustc 1.98.0, `cargo build --release --locked`, run as
`--candidate … --n 31 --directions a-b --threads 2 --confirm --receipts DIR` over the
whole net 0 to 5924 in ranges of at most one hour each. Accept rule: every one of the
5,925 indices has verdict `verified` at threshold 1, each range exits 0, and the
premises each summary states equal the ones recomputed here. A range stopped by the
budget leaves its directions UNDECIDED, reported and priced.

**The clean-room decider.** Written from the certificate's definition (the density of
SOUNDNESS.md's Claim, lemma D's per-bin domain, lemma C1's quadrant), sharing no code
with the crate or the source:

- `r1112_exact.py`: the capture of the closed core at a rational centre and net
  direction, in exact rationals (polygon clipping of each expanded rectangle against the
  core with rational cosine and sine).
- `r1112_axis.py`: direction 0 by the vertex argument (the capture is bilinear between
  events, so its minimum over the quadrant is at a grid vertex), float64 with a rigorous
  rounding allowance, the least vertices evaluated exactly.
- `r1112_bnb.c` driven by `r1112_decide.py`: directions 1 to 5924 by a branch and bound
  on boxes of centres covering `[L/2, U_r]^2`. For a box, every core centred in it
  contains the core at the box midpoint eroded by the box, and strips beside it whose
  thickness depends on the centre; areas are bounded below by trapezoid sums of a concave
  chord function, every float operation rounded outward. A box is accepted when its
  lower bound is at least the threshold. A box whose centre estimate is below the
  threshold is handed to `r1112_exact.py`: an exact capture below the threshold at a
  centre in the domain is a refusal with a witness. Verdicts per direction: `DECIDED`,
  `REFUSED_EXACT`, or `UNDECIDED` (depth or budget limit).

The bound for all 5,925 directions is rigorous under: IEEE-754 binary64 with correctly
rounded `+ - * /` (each result moved one unit outward), the stated bound on the error of
the float cosine and sine, and exact rational evaluation wherever a verdict is a refusal.
It is not an exact-arithmetic search; the exact arithmetic is in the premises, the
witnesses and the pose values.

## Margins

Per direction: the standing verifier's certified lower bound (where its search stopped),
the clean-room accepted bound, and the least exact capture found at a centre in the
domain (an upper bound on the direction's minimum). For a rigorous bracket on the least
capture over the whole net, the clean-room decider is run again at thresholds from the
ladder `1 + 1e-4, 1 + 2e-4, 1 + 5e-4, 1 + 1e-3`, ascending, until a direction is refused
exactly or 6 CPU-hours are spent; the largest threshold every direction passes is the
lower end and the least exact capture found the upper end. If the ladder does not
complete, the bracket is reported as far as it went.

## Budget

40 CPU-hours for the lane, at most two worker processes, no single computation over one
hour. Planned: standing verifier on the whole net up to 16; clean-room on the whole net
up to 8; the step-1/8600 control up to 6; margins up to 6; the rest 4. Each run's CPU
seconds are recorded in its receipt. What does not fit is reported undecided, not
sampled into a verdict.

## Controls

`controls-plan.json` lists each control with its expected verdict, written before any
run. A must-refuse control fails on an always-accepting checker and a must-accept one on
an always-refusing checker. Three are probes with no expected verdict, because nothing
known before the run decides them; their outcomes are reported as facts.

Report-order and credit facts are stated in the review; this lane decides neither what
is recorded nor the credit.
