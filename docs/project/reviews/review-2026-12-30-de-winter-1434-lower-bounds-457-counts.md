# De Winter’s Lower Bounds of Issue 1290 at 457 Counts From 442 to 1000 (#1434): Stage 4 Replay and Review

**Date:** 2026-12-30 UTC. **Subject:** issue
[#1434](https://github.com/jlevy/squares/issues/1434) (“Lower bounds of #1290 at 457
counts from 442 to 1000 are still unregistered”), filed 2026-12-24T12:51:09Z by
`JoostdeWinter`, with three comments and the label `intake` when last read on 30
December. The second comment, by the author on 29 December, narrows the request to 19
counts; the third, from the owner’s account on 30 December, says all 19 are now passed
on `main`.

**No bound of the issue was found false.
All 457 passed a full replay of the author’s verifier, and the 32 that rest on finite
density grids, the author’s 19 among them, were also decided by this project’s own exact
checker. The record has since moved past every one of them: at each of the 457 counts
`main` now holds a bound at least as large.
At 8 counts an entry at a verified rung (`T-454`, `V3/C3`) passes it.
At the other 449 only entries registered as reported (`V0/C0`) do, so there issue 1290’s
bound is larger than every bound `main` holds at a verified rung.**

Here $s(n)$ is the least side of a square that holds $n$ unit squares with disjoint
interiors. Each bound is a strict inequality $s(n) > L$ from an **area certificate**: a
nonnegative density on the board $[0, L]^2$ whose total mass is below $n$ and from which
every unit square inside the board captures at least 1. Then $n$ squares do not fit in
side $L$, and since a least side is attained, $s(n) > L$.

| Pinned object | Identity |
| --- | --- |
| Repository | [JoostdeWinter/square-packing@9547af04](https://github.com/JoostdeWinter/square-packing/tree/9547af042c557afe7f5e7bd24967bef62097a892/lower_bounds_dec16), commit `9547af042c557afe7f5e7bd24967bef62097a892`, 2026-12-16T11:11:07Z, MIT; folder `lower_bounds_dec16`, tree `69b7e09279423017b520e46ce0672273397064c8`, 2,682 files |
| The folder at the head | the same tree at `8323c89818e0e86e75db62065306ac96e7745492` (2026-12-29T17:01:11Z); one commit touches the folder |
| `SHA256SUMS` | SHA-256 `8112dfc7…2ec3e`; 2,681 of 2,681 lines equal the files written out of Git at the pin |
| The table, `best.csv` | SHA-256 `e5c2e092…9d91`; 817 rows, of which the issue names 457 |
| The issue as read | body SHA-256 `9bd67a1f…727c`, the same body as on 24 December; comments `8137365255` (owner’s account, 28 December), `8183216470` (author, 29 December) and `8213714781` (owner’s account, 30 December, 07:32 UTC) |
| The record | `main` at `6f197db66b`, and unchanged in what is compared here since `8341927b10`; `packing/frontier/results.yaml` SHA-256 `def57e3c…3f6d` |

**Reviewer:** the blind stage 4 review lane `lane-r1434` (bead `think-nbqv`), an AI
agent; see [AI Statement](#ai-statement).
The lane froze its plan and controls (`f31dc3190d`) before the source was cloned and its
clean-room arithmetic (`5e7775d2f5`) before any program of the source was opened, both
on 24 December. The replay, the decisions and this document are of 30 December.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1434-review-2026-12-24/`](../../../packing/resources/web/de-winter-1434-review-2026-12-24/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict

| Part | Verdict | How |
| --- | --- | --- |
| Custody: pin, head, the folder’s digest list | **verified** | exact, from Git objects |
| The 19 counts the author says remain (ten grids) | **computationally verified here**, and replayed | this project’s exact checker decided each of the eleven boards; nine of the 19 follow from another count’s grid by `G-006` and `G-007` |
| The 13 other bounds on finite grids (five more grids) | **computationally verified here**, and replayed | the same checker, five more boards |
| 8 bounds on periodic fields with no join | **verified here given one hand lemma**, and replayed | the five finite boards decided here; the extended mass recomputed exactly; the periodic extension read and not formalized |
| 383 bounds on periodic fields with a wall cut or a join | **replayed from the author’s program** | 58 fields; the cut and join lemmas are hand arguments this review did not audit |
| 26 bounds of the family `strict`, 7 of `chord`, 1 of `core` | **replayed from the author’s program** | their notes were not audited |
| The author’s table of 29 December (19 remain, 438 superseded) | **differs at 2 counts** | 627 and 678 were already passed by `T-454` with `G-007`; the other 455 agree |
| The reply from the owner’s account of 30 December (all 19 passed: 17 by `T-592`, 627 and 678 by `T-454`) | **agrees with this review’s table at all 19** | recomputed; the rungs it states, `V0/C0` and `V3/C3`, are those of `results.yaml` |
| The issue’s statement of 24 December (“larger than every registered lower bound”) | **true of entries at the count; 8 counts were already passed** through `G-007` | recomputed against `main`, with and without the border step |
| Each claim against the upper bounds of `main` | **verified** | every claim is below the standing side, by at least 0.0757 |
| Negative controls, 12 | **all refused or flagged** | six damaged inputs to the author’s verifier, four to the clean room, two to the lane’s own tables |

What the owner and the author should know before the detail:

- **The request has been overtaken.** On 24 December 449 of the 457 bounds stood above
  the register. On 29 December the author counted 19 that still did, and the same day
  `T-592`, from the author’s issue 1501, was registered with a larger bound at 17 of
  them. The other two were already passed when the issue was filed
  ([The Record, Count by Count](#the-record-count-by-count)).
- **What passes these bounds is mostly unverified.** `T-550`, `T-585` and `T-592` are
  registered at `V0/C0`, as reported, and none has been replayed.
  Against the entries of `main` at a verified rung, issue 1290’s bound is still the
  larger one at 449 of the 457 counts, by 0.0038 to 0.1043 with median 0.0466.
- **At those 449 counts the largest lower bound this project has checked is issue
  1290’s.** This review decided 26 of them with the project’s own checker, verified 7
  given one hand lemma, and replayed the other 416 with the author’s program.
  A larger bound is registered at each, unverified.
  The author’s 17 remaining counts are all among the 26
  ([What Supersedes Each Count](#what-supersedes-each-count-and-at-which-rung)).
- **The evidence is not uniform across the 457.** For 32 bounds nothing of the author’s
  programs is needed. For 8 more, one short hand lemma is.
  For the other 417 the evidence is the author’s verifier, which this review read and
  ran, together with hand arguments it did not audit.
- **One replay, 47 CPU-minutes, covers the whole table.** The stated command ended
  `PASS 310 shared certificates` here, as the issue says it should.

Registration, rung, the treatment of the superseded rows and credit are the owner’s and
are listed under [Questions for the Owner](#questions-for-the-owner).

## The Request and How It Changed

Issue 1290 (closed on 20 December) delivered `lower_bounds_dec16`: lower bounds at 817
open counts up to 1000. Its entry in the intake record registered `T-425`, `T-426` and
`T-429` and closed the bounds beyond 324 without a replay.
[Its review](review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md) decided
two area certificates with its own programs, at 106 and 326, and ran none of the
folder’s replay.

- **24 December, the issue.** At 457 counts from 442 to 1000, “the bound in #1290 is
  larger than every registered lower bound”, by 0.0055 to 0.1101 with median 0.048. The
  issue asks that they be reviewed and registered.
  The folder has not changed.
- **28 December, the owner’s note.** The claims are queued for a blind stage 4 replay
  and for reconciliation with issue 1290 and with issue 1461 (`T-550`).
- **29 December, the author’s comment.** “At all but 19 of these counts, a later result
  is at least as good: an exact value, or a lower bound from T-454, #1461 (T-550) or
  #1494 (T-585). T-550 and T-585 are still unchecked.”
  It names the 19 (442, 485, 530, 577, 578, 626, 627, 677, 678, 730, 785, 786, 842, 843,
  901, 902, 962, 963 and 964) and asks that they be registered as reported and the
  others recorded as superseded.
- **29 December, later.** `T-591` and `T-592` were registered from the author’s issue
  1501, both at `V0/C0`.
- **30 December, the reply from the owner’s account** (07:32 UTC, while this replay was
  running). All 19 are “strictly beaten” on `main`: 17 by `T-592` (`V0/C0`), and 627 and
  678 by `T-454` (`V3/C3`) through `G-007`, “and also by” `T-592`. “No new `T-NNN`
  registrations are needed from `#1434`”, and the bead of this review “tracks final
  reconciliation of the 457-count supersession record before closing this issue”.
  The entry of issue 1434 in `result-requests.yaml` on `main` says the same.
  This review’s table agrees with it at all 19 counts.

## The Record, Count by Count

**Recomputed from `main`** by `programs/r1434_record.py`; the table is
`out/record-442-1000.csv`, one row per count, and `out/record.json` is its summary.
For each count the program takes every lower bound a register entry gives there: the
stated bounds of `results.yaml`, the tables of `T-454`, `T-550` and `T-585`, the
formulas of `T-584` and `T-591`, `T-395`, `T-540`, and the two lanes of the assembler
(`T-083`, `T-180`). It then closes them under monotonicity (`G-006`) and the border step
of `G-007`, $s(n) \ge s(n + 2\lfloor\sqrt n\rfloor + 1) - 1$, which `main` holds at a
verified rung through `T-365` and `T-396`. It does this three times: for the whole
record, for the record without `T-591` and `T-592` (its state when the author
commented), and for the entries at a verified rung alone.
It stops if an entry names a claimed count and yields no bound there.

| Group | Counts | Whole record on `main` | Record when the author commented | Verified entries only |
| --- | ---: | --- | --- | --- |
| The author’s 19 | 17 | passed at the count by `T-592` (`V0/C0`), by 0.0045 to 0.0292 | claim stands above | claim stands above, by 0.0064 to 0.1043 |
| The author’s 19 | 2 (627, 678) | passed by `T-454` (`V3/C3`) at 731, carried down by `G-007` | passed, the same way | passed, the same way |
| The author’s 438 | 432 | passed at the count by `T-550` or `T-585` (`V0/C0`); at five of these `T-592` is now the largest | passed | claim stands above, by 0.0038 to 0.0855 |
| The author’s 438 | 6 (487, 532, 579, 580, 679, 680) | passed at the count by `T-550` or `T-585` | passed | passed by `T-454` with `G-007` |

- **Every one of the 457 claims is matched or passed today.** The largest bound of the
  record comes from `T-550` at 237 counts, from `T-585` at 196, from `T-592` at 22 and
  from `T-454` with border steps at 2. It exceeds the claim by 0.0045 (at 531 and 578)
  to 0.0561.
- **Where the table differs from the author’s: 627 and 678.** The author lists both as
  remaining. `T-454` gives $s(731) > 27.145$, so one border step gives $s(678) > 26.145$
  and a second gives $s(627) > 25.145$, against issue 1290’s 26.122168 and 25.122168.
  `T-454` and both results behind `G-007` were registered before the issue was filed.
  The family table of the author’s issue 1501 gives 25.145 and 26.145 at these two
  counts, from the same source.
- **The author’s other 17 agree with `main` as it stood at the comment**, and the
  author’s 438 are the counts that `T-550` or `T-585` names: one of the two passes the
  claim at the count itself at all 438.
- **No exact value supersedes any of the 457.** The comment lists “an exact value” among
  the reasons. No count of the 457 has a registered exact value, and none registered at a
  smaller count reaches a claim.
- **The level of what supersedes.** `T-550`, `T-584`, `T-585`, `T-591` and `T-592` are
  all at `V0/C0`. The author’s comment says as much of `T-550` and `T-585`. Only at the
  eight counts 487, 532, 579, 580, 627, 678, 679 and 680 does a verified entry pass the
  claim.
- **Since the comment.** `T-592` passes the 17 at the count.
  `T-591`’s $s(n)^2 > n + 5$ alone passes 268 of the 457 claims, the 17 among them.
- **Upper bounds.** Each claim is below the standing side of the count, by at least
  0.0757 (at 720).

### What Supersedes Each Count, and at Which Rung

`out/evidence-457.csv` names, for each of the 457 counts, the entry that gives the
largest bound of `main` there, its rung, the largest bound from entries at a verified
rung, and which of the two groups below the count belongs to.

| Group | Counts | Largest bound on `main` from | Its rung | Largest bound from a verified entry | Issue 1290’s bound, as checked here |
| --- | ---: | --- | --- | --- | --- |
| Passed by a verified entry | 2 | `T-454`, two and one border steps down from 731 | `V3/C3` | the same; it exceeds the claim by 0.0228 | decided by the clean room |
| Passed by a verified entry | 6 | `T-550` (2) or `T-585` (4) at the count | `V0/C0` | `T-454` with `G-007`, `V3/C3`; it exceeds the claim by 0.0077 to 0.0228 | 4 decided by the clean room, 1 given the periodic lemma, 1 replayed |
| Passed only by entries at `V0/C0` | 22 | `T-592` at the count | `V0/C0` | below the claim by 0.0064 to 0.1043 | 21 decided by the clean room, 1 replayed |
| Passed only by entries at `V0/C0` | 235 | `T-550` at the count | `V0/C0` | below the claim by 0.0038 to 0.0792 | 3 decided by the clean room, 6 given the periodic lemma, 226 replayed |
| Passed only by entries at `V0/C0` | 192 | `T-585` at the count | `V0/C0` | below the claim by 0.0055 to 0.0855 | 2 decided by the clean room, 1 given the periodic lemma, 189 replayed |

The counts of each row, in the same order:

- **`T-454` (`V3/C3`):** 627 and 678.
- **`T-550` or `T-585` (`V0/C0`), and `T-454` (`V3/C3`) with `G-007`:** 487 and 532
  (`T-550`); 579, 580, 679 and 680 (`T-585`).
- **`T-592` (`V0/C0`):** 442, 485, 530, 531, 577, 578, 626, 677, 730, 785 to 787, 842 to
  844, 901 to 903, 962 to 965.
- **`T-550` (`V0/C0`):** 444, 446, 449, 451, 454, 458 to 460, 462, 465, 466, 469 to 472,
  474, 475, 486, 488, 490 to 492, 494, 497 to 500, 502, 504, 505, 507, 510, 511, 513,
  514, 518, 519, 533 to 535, 539 to 543, 545, 546, 550 to 552, 554, 556, 557, 559, 562,
  565, 566, 584 to 586, 589 to 591, 593 to 595, 597, 600 to 603, 605 to 611, 613, 614,
  616, 630 to 633, 635, 637 to 641, 643 to 645, 652, 654, 656, 659, 660, 663 to 665,
  667, 681, 689, 695 to 697, 700 to 702, 705, 708, 710, 715, 716, 720, 734 to 743, 749
  to 752, 754 to 757, 761, 763, 767 to 769, 774, 788, 789, 796, 800, 805 to 809, 814 to
  816, 818, 819, 821, 823, 825 to 827, 830, 831, 848 to 850, 852, 853, 856, 857, 859,
  863 to 867, 874, 875, 878, 881, 886, 887, 889, 890, 904, 906, 907, 913 to 919, 922,
  923, 925 to 928, 931, 932, 936 to 938, 941 to 950, 966, 967, 970, 972, 976, 978, 980
  to 985, 988, 990, 992 to 998.
- **`T-585` (`V0/C0`):** 443, 445, 447, 448, 450, 452, 453, 457, 461, 463, 464, 467,
  468, 473, 489, 493, 495, 496, 501, 503, 506, 508, 509, 512, 515 to 517, 520, 536 to
  538, 544, 547 to 549, 553, 555, 558, 560, 561, 563, 564, 567, 581 to 583, 587, 588,
  592, 596, 598, 599, 604, 612, 615, 634, 636, 642, 646 to 651, 653, 655, 657, 658, 661,
  662, 666, 682 to 688, 690 to 694, 698, 699, 703, 704, 706, 707, 709, 711 to 714, 717
  to 719, 744 to 748, 753, 758 to 760, 762, 764 to 766, 770 to 773, 790 to 795, 797 to
  799, 801 to 804, 810 to 813, 817, 820, 822, 824, 828, 829, 845 to 847, 851, 854, 855,
  858, 860 to 862, 868 to 873, 876, 877, 879, 880, 882 to 885, 888, 905, 908 to 912,
  920, 921, 924, 929, 930, 933 to 935, 939, 940, 968, 969, 971, 973 to 975, 977, 979,
  986, 987, 989, 991, 999, 1000.

Three things follow, stated for the owner and decided by no one here:

- **Eight counts are superseded by a verified result**: 487, 532, 579, 580, 627, 678,
  679 and 680, all by `T-454` (`V3/C3`) carried down by `G-007`, which `main` holds
  through `T-365` and `T-396` (both `V3/C3`).
- **449 counts are superseded only by unverified results.** No entry of `main` above
  `V0` reaches issue 1290’s bound there.
  The author’s 17 are among them, with `T-592` the only entry that passes each.
  At 432 of the author’s 438 the entry that passes is `T-550` or `T-585`, and at 5 of
  those (531, 787, 844, 903 and 965) `T-592` is now larger than both.
- **At those 449 counts issue 1290’s bound is the largest lower bound that anything in
  this record has checked**: decided by the project’s own checker at 26, verified given
  the periodic lemma at 7, and replayed with the author’s program at 416. It becomes a
  verified bound of the register only if the owner gives it a rung, and it stops being
  the largest when `T-550`, `T-585` or `T-592` is replayed (`think-rgn5`, `think-cq12`).

Where several entries pass a claim at the count, the table names the largest; the column
`at_count_matching_or_passing` of `out/record-442-1000.csv` lists them all.

The issue’s own figures are reproduced against the table this lane froze on 24 December,
which compared each claim with the entries at the count and with monotonicity: all 457
above, by 0.0055 (at 987) to 0.1101 (at 486), median 0.048 (`out/claim.json`). That
table did not apply the border step, and with it eight of the 457 were already passed on
24 December (finding L1).

## What Each Bound Rests On

`out/evidence-457.csv` has one row per count: the certificate, its family, the source
count, whether the folder’s replay passed it, whether the clean room decided it, and the
class of evidence. The 457 rows name 87 certificates in five families.

| Family | Rows | Certificates | What the certificate is | Depends on |
| --- | ---: | ---: | --- | --- |
| `micro` | 32 | 15 | a piecewise-constant density on a product grid over the whole board, of side 21.13 to 31.11 | nothing beyond the area principle; `G-006` and `G-007` at the 17 rows that take another count’s grid |
| `period`, no join | 8 | 5 | a density on a board of side 17.16 to 17.26 whose middle repeats with period 1, extended by whole periods | the extension lemma of `large/PERIODIC.md` |
| `period`, wall cut or join | 383 | 58 | the same kind of field, with the central density trimmed nearer the walls (263 rows, 260 of them on a board also displaced by strip joins), or displaced by a join that compares a tile with one of two translates (120 rows) | `large/PERIODIC.md`, then `large_end/PADCUT.md` with `frontier/wedge/MULTI.md` (263 rows), `frontier/strict/README.md` with `frontier/polish/NET.md` (92) and `frontier/strict/ASYMMETRIC.md` (28) |
| `strict` | 26 | 1 | a charge on strips near half-integer sides, on a corner mesh after Hakan Karakuş (issue 1228) | `frontier/strict/README.md` |
| `chord` | 7 | 7 | two step profiles charging a tile by its vertical chords | the chord inequality of `diced/SLICES.md` |
| `core` | 1 (720) | 1 | Poojan Vachharajani’s line weights on a shortened board with a reduced central density | `audits/kminus.md` and two notes under `analytical/eighteen/` |

- **A finite grid proves its bound outright.** The file gives the side, increasing
  integer knots and nonnegative integer densities, symmetric under the eight symmetries
  of the square. Two statements have to hold: the mass is below the count, which is exact
  rational arithmetic, and every unit square inside the board captures at least 1, which
  ranges over all centres and angles and needs a certified subdivision.
- **A transfer is `G-007`.** A bound for $m$ squares at side $L + t$ gives one for $n$
  squares at side $L$ when $m \le n + (j + t)^2 - j^2$ with $j = \lfloor\sqrt n\rfloor$.
  This is the layer statement of `G-007` with monotonicity.
  It holds, recomputed, at each of the 17 rows that use it; no other row of the 457
  takes another count’s certificate.
- **Four grids are used on a slightly wider board** (442 to 445, wider by
  $7.1 \times 10^{-5}$ to $9.9 \times 10^{-5}$). The density keeps its frame, is zero
  outside it, and sits concentric in the wider board.
  The mass is unchanged; the covering statement is a new one, for the wider board.
- **A periodic field proves a statement about a board it does not store.** The folder’s
  verifier checks the covering statement on the stored board of side about 17 and
  computes the mass of the board actually claimed, of side 21 to 32. The step between
  them is a written argument: a unit square’s projections are no longer than $\sqrt 2$,
  so each can be moved by an integer into the stored board, where the densities agree.
  This review read `large/PERIODIC.md` and `large_end/JOIN.md` and found no gap in
  either, which is a reading and not a proof check.
  It read `large_end/PADCUT.md` only to learn what the wall cut assumes.
- **Nothing among the 457 rests on a result filed after 16 December.** The folder is one
  commit of that date.
  Its `SOURCES.md` names the earlier work each family builds on.

## The Clean-Room Decisions

**Computationally verified here.** `programs/r1434_decide_boards.py` gives a grid file
to the clean room of the review of issue 1246
(`../de-winter-1246-review-2026-12-14/programs/`, unchanged): `r1246_exact.py` checks
the premises in exact rationals, and `r1246_decide_core_v2` decides the covering
statement by branch and bound in exact 128-bit integers.
That clean room was written from the mathematics, blind to the author’s programs, and
the review of issue 1246 ran it with its own controls.

For one board the decision is: for every angle and every centre at which a unit square
lies inside the board, a certified lower bound of the captured mass is at least 1.
Angles are covered by 128 intervals of $t = \tan(\theta/2)$ on $[0, 83/200]$, which
reaches past 45°; centres by one quadrant, using the grid’s symmetry; each angle
interval is bisected up to ten times where a box of centres stays undecided.
A board is `DECIDED` only if all 128 intervals are.

| Grid | Board side | Count | Count less mass | Clean room | Nodes | CPU-s here | Author’s CPU-s | Rows of the 457 it serves |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |
| `G442_21.132431` | 21.13243100 | 442 | 1.169e-07 | decided, 128 of 128 | 51,714,866 | 1,361 | 5.7 | none at this side |
| `G442_21.132431` | 21.13252985 | 442 | 1.169e-07 | decided, 128 of 128 | 51,743,378 | 1,394 | 5.7 | 442 |
| `G443_21.164439` | 21.16453470 | 443 | 1.171e-07 | decided, 128 of 128 | 51,238,368 | 1,419 | 5.8 | 443 |
| `G444_21.19103` | 21.19110067 | 444 | 1.172e-07 | decided, 128 of 128 | 53,995,346 | 1,559 | 6.7 | 444 |
| `G445_21.217282` | 21.21735262 | 445 | 1.176e-07 | decided, 128 of 128 | 55,727,814 | 1,707 | 6.9 | 445 |
| `G446_21.241223` | 21.24122300 | 446 | 1.167e-07 | decided, 128 of 128 | 56,433,102 | 1,755 | 7.0 | 446 |
| `G485_22.120632` | 22.12063200 | 485 | 1.176e-07 | decided, 128 of 128 | 58,309,586 | 1,395 | 9.7 | 485 |
| `G486_22.163022` | 22.16302200 | 486 | 1.190e-07 | decided, 128 of 128 | 68,243,530 | 1,862 | 14.1 | 486, 487 |
| `G577_24.116486` | 24.11648600 | 577 | 1.208e-07 | decided, 128 of 128 | 88,527,852 | 2,206 | 16.2 | 530, 577 |
| `G578_24.151424` | 24.15142400 | 578 | 1.230e-07 | decided, 128 of 128 | 104,011,280 | 3,038 | 19.4 | 531, 532, 578, 579 |
| `G626_25.1084` | 25.10840000 | 626 | 1.232e-07 | decided, 128 of 128 | 103,883,378 | 2,702 | 15.0 | 626 |
| `G677_26.104231` | 26.10423100 | 677 | 1.259e-07 | decided, 128 of 128 | 124,157,312 | 3,120 | 16.5 | 677 |
| `G730_27.096431` | 27.09643100 | 730 | 1.281e-07 | decided, 128 of 128 | 135,658,620 | 3,685 | 17.9 | 730 |
| `G843_29.122168` | 29.12216800 | 843 | 1.351e-07 | decided, 128 of 128 | 151,038,214 | 4,701 | 27.3 | 627, 678, 679, 786, 787, 843, 844 |
| `G962_31.086826` | 31.08682600 | 962 | 1.401e-07 | decided, 128 of 128 | 187,576,344 | 5,344 | 30.9 | 785, 842, 901, 962 |
| `G963_31.109661` | 31.10966100 | 963 | 1.414e-07 | decided, 128 of 128 | 180,464,152 | 5,540 | 30.7 | 902, 903, 963, 964 |

| Field | Stored board’s side | Clean room | Nodes | CPU-s here | Author’s CPU-s | Rows of the 457 it serves, with the count less the extended mass |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `RP529_291_17159000000_10015700` | 17.159 | decided, 128 of 128 | 27,642,192 | 772 | 4.9 | 580 (0.3151) |
| `RP441_292_17205000000_10015700` | 17.205 | decided, 128 of 128 | 26,423,292 | 739 | 5.7 | 534 (0.2921), 631 (0.2290) |
| `RP400_293_17232000000_10015700` | 17.232 | decided, 128 of 128 | 29,580,908 | 871 | 6.8 | 535 (0.3036), 632 (0.1280) |
| `RP441_294_17249000000_10015700` | 17.249 | decided, 128 of 128 | 30,290,350 | 890 | 7.0 | 490 (0.1735), 738 (0.0422) |
| `RP529_295_17256000000_10015700` | 17.256 | decided, 128 of 128 | 29,498,100 | 837 | 8.2 | 447 (0.1482) |
| `CQP370000000…00-158-26` | 17.370 | decided, 128 of 128 | 54,588,330 | 1,518 | 17.3 | 15 rows from 452 to 980, 800 among them; each has a join, and the mass was not recomputed here |

All 22 boards are decided, in 48,413.5 CPU-seconds (13.45 CPU-hours) on three cores.
The author’s CPU-seconds are those of the same certificate’s `PASS` line in the full
replay; its checker is compiled C++ on integer boxes and, from 485 squares up, works on
four windows.

- **The 19.** Ten grids and eleven boards, the grid for 442 at its own side and at the
  wider one the row uses.
  All eleven are decided.
  Ten of the 19 counts are a grid’s own count.
  The other nine follow by `G-007`: 530 from the grid for 577; 627, 678 and 786 from
  843; 785, 842 and 901 from 962; 902 from 963; and 964 from 963 by monotonicity alone.
- **The other 13 rows on grids** (443 to 446, 486, 487, 531, 532, 579, 679, 787, 844 and
  903): five more boards, with 443 to 445 at their wider sides.
- **The periodic boards.** The five stored boards behind the eight rows with no join
  (447, 490, 534, 535, 580, 631, 632 and 738) and the stored board of the field that
  serves 800, the count the frozen plan sampled.
  A decision here is the covering statement of the stored board and no more; for the
  eight rows the extended mass was recomputed exactly on 24 December
  (`out/cleanroom-rows.csv`), and for 800 the mass depends on a join this review did not
  recompute.
- **The driver was written after the author’s programs were read.** The frozen adapter
  of 24 December, `r1434_decide.py`, called the same clean-room modules but could not
  resume. `r1434_decide_boards.py` replaces its loop with one task per angle interval and
  a log, and changes nothing of the mathematics: the decision is made in the modules of
  the 1246 packet.
- **The least accepted bound is not the margin.** The summaries record the smallest
  lower bound at which a box was accepted, about $1 + 10^{-10}$. A box is accepted as
  soon as its bound reaches 1, so this number says where the subdivision stopped and
  nothing about how much the true minimum exceeds 1.

## The Author’s Replay

**Replayed from the author’s program.** `verify.py` and what `--replay best --fast`
reaches were read before anything was run: the driver, the loaders, `micro/blocks.py`,
`micro/fullgrid.py`, `smallhigh/extra_grid.py`, `full_batch.py`, `large/cert.py` and the
integer checker `accelerated/check.cpp`. The remaining Python and C++ files were
searched for anything that reaches outside the folder; they start a compiler and the
folder’s own binaries and scripts and write temporary files.
The replay ran from files written out of Git objects, in a network namespace with no
interface, with an empty environment, on one core.

| Run | Result | CPU |
| --- | --- | ---: |
| `verify.py --replay best --fast --jobs 1` | `PASS 310 shared certificates`, exit 0, tree unchanged | 2,839.89 s |
| the same with `--case` and the 19 counts | `PASS 10 shared certificates`, exit 0, tree unchanged | 188.85 s |

- **The 310 include the 87.** Every certificate the 457 rows name has its own `PASS`
  line; those 87 took 1,158.8 CPU-seconds together with the three checks the driver
  queues behind `core`. The other certificates serve the 360 rows of `best.csv` outside
  the issue.
- **The fast route assumes no earlier coverage.** `--fast` sets `--whole`, so the
  geometry of every certificate is recomputed.
  The driver’s notice about prior coverage from `T-403`, `T-422` and `T-395` belongs to
  the route without `--fast`.
- **For a grid of 485 squares or more the folder checks four overlapping windows**
  instead of the whole board (`micro/FULLGRID.md`). The clean room decides the whole
  board in one piece, so the two routes share no decomposition, and they agree on all
  ten such grids.
- **What a `PASS` means for a periodic row**: the stored board’s covering statement was
  recomputed, the mass of the claimed board was computed by the join program the row’s
  marker selects and found below the count, and the side decodes as the row says.
  The lemma that connects the two is not something the program can check.

## Controls

The plan and its controls were frozen on 24 December (`programs/controls-plan.json`).
Controls that depend on the certificate format were specialized after the folder was
read, as that plan allows, and two were moved from the certificate for 800 to a grid of
the 19, because this sitting put the 19 first.
`out/controls.json` lists each with its outcome.

| Control | Input | Author’s verifier | Clean room |
| --- | --- | --- | --- |
| K2, K3 | grid for 485, every density scaled by 999/1000, receipt digest updated | refused at the geometry, window `b00` | not decided: interval 45 |
| K2, K3 | grid for 485 in a board wider by $10^{-3}$ (a zero margin of 0.0005 on each side) | refused at the geometry, a tile on the wall | not decided: interval 0 |
| R1, K3 | grid for 962, its largest density halved | refused at the geometry, a tile in the corner | not decided: interval 0 |
| R1, K3 | the field that serves 800, one density halved, the stored digest and the three mass coefficients recomputed | refused at the geometry | not decided: interval 0 |
| R2 | `best.csv`, the side at 962 raised by $10^{-3}$ | refused: the claim is not what the certificate gives | not applicable |
| R2 | `best.csv`, the side at 800 raised by $10^{-3}$ | refused: the side does not decode | not applicable |

- **Each damaged certificate keeps a mass below its count**, so what refuses is the
  covering statement, and each stored digest was brought into agreement first, so it is
  not a digest check that refuses.
- **The unmodified inputs pass both** (K1, K3): every board of the table above, and the
  author’s `PASS` lines for the same certificates.
- **R0** is the full replay above; the frozen plan allowed two jobs and one was used.
  **R3**: 2,681 of 2,681 lines of the folder’s `SHA256SUMS` hold.
- **K4**: the transfer inequality holds at all 17 rows that use one.
- **T1**: the three synthetic rows of `r1434_claim.py --selftest` are flagged.
  **T2**, on the program that replaced the one it was written for: with count 800 added
  to the scope of `T-458` in a copy of `results.yaml`, `r1434_record.py` stops, naming
  `T-458`.
- **The scaled grid is not refused in every angle interval.** With densities at 999/1000
  the clean room still decides interval 90, where the true minimum has more than a
  thousandth to spare.
  A control of this kind has to be run where the certificate is tight.

## Findings

No finding is a defect of a bound.

**Medium**

- **M1. The record has passed every claim.** At all 457 counts `main` holds a bound at
  least as large, by 0.0045 to 0.0561. At 449 of them only `V0/C0` entries do.
- **M2. The author’s table of 29 December differs at 627 and 678**, which `T-454` and
  `G-007` already pass.
- **M3. For 417 of the 457 the evidence is the author’s program and hand arguments.**
  383 periodic rows rest on the wall cut or a join, 26 on the strip argument, 7 on the
  chord inequality and 1 on the shortened-board notes.
  This review ran the programs and did not audit the arguments.
- **M4. One model family reviews a comparison made by the same family.** See
  [AI Statement](#ai-statement).

**Low**

- **L1. Eight counts were already passed when the issue was filed.** At 487, 532, 579,
  580, 627, 678, 679 and 680, `T-454` carried down by `G-007` exceeded issue 1290’s
  bound when the issue was filed.
  The lane’s own table of 24 December missed this too; it is kept frozen and
  `r1434_record.py` replaces it.
- **L2. The stated gains are against entries at the count.** 0.0055 to 0.1101 with
  median 0.048 is reproduced that way.
  Against the verified record with the border step the figures are 0.0038 to 0.1043 with
  median 0.0466, over 449 counts.
- **L3. “An exact value” supersedes none of the 457.**
- **L4. The folder’s README names two commands and two tables as the ones to use**
  (“choose 5”, “the one to report”). This review used the command the issue states and
  the table it names.
- **L5. The check of the periodic rows cannot be narrowed to the lemma-free part.** The
  verifier accepts a row when the mass of the claimed board is below the count; the mass
  is computed by the join program, so a wrong join lemma would pass unnoticed.
- **L6. The frozen sample was not run as written.** The plan of 24 December sampled up
  to 16 counts across the range; this sitting decided the boards of all 32 grid rows,
  the five boards of the eight rows with no join, and the stored board for 800, and
  decided no other periodic board.

## What Was Not Checked

- **The wall-cut and join lemmas** behind 383 periodic rows, and the mass of any board
  with a join other than by the author’s program.
- **The arguments of `strict`, `chord` and `core`**, 34 rows.
- **The periodic extension as a formal statement.** It was read.
- **The stored boards of 57 of the 63 periodic fields** by the clean room.
  The author’s verifier recomputed all 63.
- **The 360 rows of `best.csv` outside the issue**, beyond the `PASS` lines of the full
  replay.
- **`T-550`, `T-585`, `T-591` and `T-592`.** They are read here as the record states
  them. Whether they hold is the subject of their own replays (`think-rgn5`,
  `think-cq12`).
- **Optimality or tightness** of any bound.
- **The search that produced the certificates.** The folder says it omits optimizer
  state and abandoned grids.

## AI Statement

- **The source’s producers, as the source names them.** The issue: “GPT-6.3 Astra made
  the proofs. Claude Opus 5.6 made this comparison.”
  The comment of 29 December: “Claude Opus 5.6 made this comparison.”
  The folder’s README and `SOURCES.md`: the searches, proofs and replay scripts “were
  prepared with OpenAI ChatGPT and Codex”.
  The pinned commit carries the trailer `Co-Authored-By: Claude Opus 5.5`.
- **This reviewer** is an AI agent of the same model family as the model the issue names
  for the comparison; the frozen plan (`programs/plan.md`, Disclosure) names it.
  By the source’s statements it shares no family with the author of the proofs.
- **The clean room** was written by a review lane of this project for issue 1246, and
  the review of issue 1290, on which the frozen plan leans for its description of the
  folder, is by the same family.
- **What this means for the evidence.** The comparison with the record and the 22
  decisions are exact computations with retained programs and receipts.
  The reading of the periodic extension is a judgement, and so is the statement that the
  driver’s fast route recomputes every geometry.

## Questions for the Owner

Listed, not decided.

1. **Is anything of issue 1290 registered at these counts?** The author asks for the 19
   “as reported”. At 17 of them `T-592`, from the same author, now states a larger bound,
   and at the other two `T-454` with `G-007` does.
   At the other 438 `T-550` or `T-585` does.
   The reply of 30 December from the owner’s account says no new registration is needed.
   It was written before this replay finished, and it compares the claims with the whole
   record, in which the entries that pass 449 of them are at `V0/C0`.
2. **Does a verified smaller bound stand beside a reported larger one?** Every entry
   that passes these bounds at 449 counts is at `V0/C0`. Issue 1290’s bounds are
   replayed at all 457 and decided independently at 32. If the record keeps a verified
   floor under a reported entry beyond the case corpus, these are the candidates; if it
   does not, nothing here changes the frontier.
3. **Which rung, for which rows?** Three kinds of evidence are on the table: 32 bounds
   decided by a first-party checker and replayed by the author’s; 8 that add one hand
   lemma, read once; 417 replayed by the author’s program with hand arguments unread.
   `T-429` is the nearest precedent for the first kind, a clean-room decision of one
   grid of the same folder at `V3/C3`.
4. **How are the superseded rows recorded?** The author asks that 438 be “recorded as
   superseded”. By what: `T-550` and `T-585`, which are unreplayed?
   The entry of issue 1434 on `main` names what passes the 19 and says the 457 are
   superseded; it does not say, for the other 438, by which entry and at which rung.
   `out/evidence-457.csv` has that row for every count.
   Does the record separate the 8 counts superseded by a verified result from the 449
   superseded only by reported ones?
5. **Does registration wait for the queued replays?** A replay of `T-592` (`think-cq12`)
   would settle the 17, and one of `T-550` (`think-rgn5`) most of the 438. Until then
   the largest verified bound at 449 counts is unregistered.
6. **Is an audit of the wall-cut and join lemmas wanted?** 383 rows depend on them, and
   `T-550`’s wall-periodicity proof is a related open audit.
7. **Credit.** The issue credits GPT-6.3 Astra with the proofs and Claude Opus 5.6 with
   the comparison; the folder credits OpenAI ChatGPT and Codex, and in `SOURCES.md` the
   upstream work of Joshua Levy and the Squares Project, Hiroaki Hosono (`T-180`), Hakan
   Karakuş (issue 1228), Gold14526 (issue 1260) and Poojan Vachharajani (issue 1261).
   `T-425`, `T-426` and `T-429` already carry the source key of this folder.
   How is that recorded here?
8. **A second review.** Is one from another model family, or a human one, wanted before
   anything is registered, given finding M4?
9. **The issue.** The author writes that it can be closed once the 19 are registered and
   the others recorded.
   Whether and when is the owner’s, as is any change to the entry of issue 1290, which
   says its bounds beyond 324 were closed without a replay.

## Custody and Packet

The packet is
[`packing/resources/web/de-winter-1434-review-2026-12-24/`](../../../packing/resources/web/de-winter-1434-review-2026-12-24/README.md):
the issue as read on both days, the frozen plan and controls, the programs, their
receipts and the digests of each freeze.
It keeps no file of the source.

- **The source:** cloned with `--no-checkout`; the folder was written out of Git objects
  at the pin into a directory of its own and read or run from there.
  `out/custody.txt` has the pin, the head, the trees, the digest list’s result and the
  digests of the files this review names.
- **The directory keeps its date of 24 December**, when the plan was frozen; two digest
  manifests of that day name its paths.
- **Reused from `main`, in place:** the clean room of the 1246 packet, and the three
  input tables of `karakus-1494-1446-intake-2026-12-29/inputs/` for `T-454`, `T-550` and
  `T-585`.
- **Cost:** about 15 CPU-hours of the 20 allowed for this sitting, on at most three
  cores. The 22 clean-room decisions took 13.45 CPU-hours, the author’s two replays 0.84,
  a timing probe about 0.25, the twelve controls about 0.1 with one aborted run, and two
  local runs of the edit tier about 0.4. The sitting of 24 December ran table arithmetic
  only.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
