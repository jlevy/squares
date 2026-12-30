# Intake Checks for #1494 and #1446 (29 December 2026)

Lane `lane-aq-1229` of the 29 December 2026 intake pass (`think-sy2r`) wrote the
programs here and ran them from `packing/` of its worktree at `origin/main`
`ac303ae4af`, on the source packet
[karakus-1491-1494-2026-12-28](../karakus-1491-1494-2026-12-28/README.md)
(Hakkush-07/square-packing `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8`). No program of
the source ran. Every run took under one CPU-minute except Route 1 at 688, which took 54
s.

## The 688-Square Certificate of #1446

`programs/pin_to_witness.py` reads `verification/external/goebel/data/n688.pin` (39,161
bytes, SHA-256 `97bf915876181234048358cdc660c98465aa789c394c247ae6f8080949216539`, the
digest #1446’s opening post gives) as the README of `verification/external/goebel/`
describes the format, and writes exact rational corners as a Witness/v2. The witness is
not retained: it is 543,419 bytes and the program re-derives it from the pin.

| Run | Receipt | Result |
| --- | --- | --- |
| Route 1, `packing-witness verify` (`sqpack.witness.exact_verify`) | [out/n688-route1-sqpack-verify.log](out/n688-route1-sqpack-verify.log) | verified: 688 squares, 236,328 pairs, field Q |
| Route 2, `devtools.check_rational_witness_independent` | [out/n688-route2-independent.log](out/n688-route2-independent.log) | verified: 236,328 pairs |
| Controls from `programs/make_controls.py`: side lowered by $10^{-15}$, and square 2 replaced by square 1 | [out/n688-negative-controls.log](out/n688-negative-controls.log) | both refused by both routes |

So $s(688) \le 2672688784323165700301/10^{20} = 26.72688784323165700301$, decided
exactly. It is below Göbel’s $14 + 9\sqrt2 = 26.7279220614$ by $1.0342 \times 10^{-3}$:
$(2672688784323165700301 - 14 \cdot 10^{20})^2 < 162 \cdot 10^{40}$ in integers.
The bound belongs to #1432’s report (`think-5f97`), whose import is not this lane’s; it
is not registered here.

## #1494 Against the Record

`programs/parse_1494_table.py` reads the 229-row table from
[inputs/issue-1494-body.md](inputs/issue-1494-body.md) (the issue body as read on 29
December 2026) into [inputs/issue-1494-rows.json](inputs/issue-1494-rows.json).
`programs/compare_1494.py` compares each row, and $B(n)$ at every count, with the
largest lower bound the record holds; its docstring lists what that is read from.
Two inputs are not in the record’s text and are copied here unchanged from
JoostdeWinter/square-packing (MIT): `lower_bounds_dec26_walls/bounds.csv` at
`d195a28736859a7d4ecf3ee71029f51f2d2808e1` (T-550’s values, SHA-256
`9c6c17a8ab049cb4d9a0a0cc734147cf8bd4def39810407680e32a7c8a119752`), and
`lower_bounds_dec19_area/Public-comparison.csv` at
`370c42de4507152cd9ab2bd7be0e33b1059e0042` (T-454’s, SHA-256
`931fc2964f5c0ea5f6ed6c933ed1e8374186760bff58d760e0d72a793a022226`).

[out/compare-1494.json](out/compare-1494.json) holds every row; the summary is
[out/compare-1494.log](out/compare-1494.log):

- All 229 proposed values exceed the record’s lower bound at their counts.
  At 217 the issue’s “previous bound” is the record’s, at 579 by G-007’s border step from
  T-454’s $s(628) > 25.174$. At the other 12 the record holds less, because the issue
  compares with #1290’s unregistered values (445, 531, 844, 903) and #1461’s whole-period
  extension (the rest): there the record is T-550 carried up from 444 at 445 and from
  1000 at 1003, T-454 at 731 less 4 by the border step at 531, T-180 at 844, 903, 1004 to
  1006 and 1009 to 1011, and T-543 at 1014.
- $B(n)$ is at least the T-180 floor at all 950 nonsquares from 49 to 1024: 875 strict
  (the least margin $3.6 \times 10^{-4}$, at 962) and 75 ties, 25 each at
  $(k+1)^2 - n = 1, 2, 3$, as the issue states.
- $B(n)$, decided exactly, exceeds the record’s lower bound at 30 nonsquares from 442 to
  1013, all beyond the case corpus, of which 9 are rows of the table; it ties at 130
  and is below at 802. The issue’s “gives no improvement” is against the earlier bounds
  it found, including #1290’s.

The first run of 29 December reported 40 counts, to 1016, and 792 below: the program
took the exact families from `devtools.assemble_n1024_lower_bounds`, which stops at
$s(k^2 - 7) = k$, so it missed asa.jp’s $s(k^2 - 8) = k$ for $k \ge 24$ (T-540) at 721,
776 and 1016, where $B(n)$ is below $k$. Review B of PR 1495 found it (finding B1). The
program now adds the register’s families past $k^2 - 7$ (T-540, and the reported T-548
and T-555) and leaves out T-584 and T-585 themselves, so the record it reads is the
record as it stood before them; the rows’ verdicts did not change.

The second run reported 37 counts and 795 below: it compared each count only with the
bounds stated there, though $s$ is nondecreasing, so a lower bound held at a smaller
count holds at every larger one. T-550’s $s(444) \ge 21.2148$ and $s(1000) \ge 31.7224$
already exceed $B(445)$ and $B(1001)$. Review C of PR 1495 found it (finding C1). The
program now carries the record up the counts, as `devtools.lower_bound_claims`’s monotone
floor does; the 229 rows still all improve, 216 of them over the value the issue names.

The third run reported 35 counts and 797 below: it carried the record up the counts but
not down by G-007’s verified border step $s(n) \ge s(n + 2\lfloor s(n)\rfloor + 1) - 1$
(T-365, T-396), through which T-454’s $s(628) > 25.174$ and $s(731) > 27.145$ already
exceed $B(n)$ at 531, 578, 579, 627 and 678. It also did not read Karakuş’s own mid-row
family $s(k^2 + k - 5) > k + \tfrac12$ (T-395), which turns out to hold no more anywhere.
Review D of PR 1495 found the first (finding D1). The record is now closed under both
transfers to a fixpoint. All 229 rows still improve, 217 of them over the value the issue
names.

Reviews E and F of PR 1495 checked what is still not read:

- G-008’s $s(n) \ge s(q^2 n)/q$ for $q = 2$ to 5, with the best bound the record holds at
  $q^2 n$, raises no count here.
- The general forms of the verified contraction rows of T-458, T-462 and T-543 reach at
  most 10 below 1024, down to 1014, so none of 1002 to 1013. Carried down the border step
  from beyond 1024, they stay below $B(n)$ there, so they change no count either.
- Green’s $s(k^2 + 1)$ family (T-485) would move the count. It would exceed the record at
  the eleven counts $k^2 + 1$ from 442 to 962 and leave 12. It is not read as a family
  here. That is not because of its status, since reported results such as T-548, T-555
  and T-550 are read. It is because its registered scope ends at 324, and the record’s
  audit of 2 October 2026 found its printed pattern fails for every $k \ge 4$.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
