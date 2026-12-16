# Issue #1287, Lower Bounds at 18 and 19 Squares by 21-Mark Exclusion (Stage 4 Blind Review, First Pass, 16 December 2026)

Plan, clean-room checkers, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-16-gold14526-1287-n18-n19-lower.md`](../../../../docs/project/reviews/review-2026-12-16-gold14526-1287-n18-n19-lower.md).

Subject: issue [#1287](https://github.com/jlevy/squares/issues/1287) by `Gold14526`,
which claims `s(18) > 963/200` and `s(19) > 4883/1000` and names one attachment,
`squares18-19-verification.zip`, stated SHA-256
`8360aef7cfd49c69493d613766d05ba8231d85812b2c0da52388101761829908`, 186,181 bytes.

**The attachment was not retrieved.** One unauthenticated request for the link in the
issue body, at 2026-12-16T11:00:12Z, returned HTTP 403 from the session's egress proxy,
and the route was stopped. This packet therefore holds no file, digest or receipt of the
submission, and nothing in it decides either bound. `programs/issue-1287.json` and
`programs/issue-1287-comments.json` are the issue as read.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before the fetch was tried | `31e12035c9` | `frozen/plan-frozen-digests.txt` |
| Clean-room checkers and self-test receipt frozen, no file of the attachment obtained | `7d9ccd3d4d` | `frozen/checker-frozen-digests.txt` |
| Findings frozen before the review prose and before reading the reviews of two related results | `4d94e2ced8` | `frozen/findings-frozen-digests.txt` |

Verify from this directory with `shasum -a 256 -c frozen/<file>`.

`frozen/findings.txt` says what was decided without the attachment and what was not done.
Deviations from `programs/plan.md`: the fetch failed, so hypotheses H1, H2, H4 on the
plan's class list and H6, recomputations R1 and R2 on the subject, R4, the replay and
subject controls K1 to K8 did not run; the pruner R5 was not written.

## Programs

All are standard library only and read nothing of the submission.

- `programs/r1287_hitting.py` decides, in exact `Fraction` arithmetic and with no
  symmetry assumed, whether a rational mark set hits every unit tile of a square board
  after a concentric contraction. `accepted` is a proof; `refused` carries an exact pose
  with no mark in its closed contracted tile; `undecided` proves nothing. Its docstring
  gives the method.
  `python3 r1287_hitting.py MARKS.json --side L --w W [--scale K] [--shift D]`.
- `programs/r1287_orbits.py` finds which symmetries of the board preserve a mark set,
  counts the classes of k-subsets by enumeration and by Burnside's lemma, and checks a
  list of class masks as a transversal. `structures` needs no mark set: it tabulates the
  class counts of every symmetric structure of 21 marks.
  `python3 r1287_orbits.py structures`;
  `python3 r1287_orbits.py marks MARKS.json --side L --k 3 [--classes MASKS.json]`.
- `programs/r1287_selftest.py` runs the synthetic self-tests K0a to K0f, the scaling
  sanity check R3 on 199 random exact packings, and the structure table, and writes
  `out/selftest.json`. It decides nothing about the submission.
  `python3 r1287_selftest.py ../out/selftest.json` printed `"all_pass": true` in 2 s.

## Receipts

- `out/selftest.json`: the self-tests and the structure table. The stated counts 187 and
  35 occur together for exactly two structures (the centre, one generic orbit of eight,
  and three orbits of four of mixed kind).
- `out/after-freeze/`: the frozen checkers run, after the findings were frozen, on Mira
  Cult's 21-mark layout as the review of issue 1050 prints it
  (`mira-marks-2000.json`, on `[0, 2000]^2`). These say nothing about issue 1287's
  marks. `mira-hit-1e-5.json` accepts at side 4.822876 with contraction `1e-5`;
  `mira-hit-1e-2.json`, `mira-hit-no-centre.json` and `mira-hit-side6.json` refuse with
  exact poses; `mira-hit-side-4830.json`, `-4840.json` and `-4860.json` accept;
  `mira-hit-side-4885.json` and `-4885-w1.json` refuse; `mira-orbits-k3.json` and
  `-k2.json` give 187 and 35.

## For a Second Pass

With the archive in hand: check its digest and size; read `PROOF.md` and the data files;
run `r1287_hitting.py` on each mark set at its stated cap and contraction and
`r1287_orbits.py` with the plan's class list; then, and only then, read every program
before any replay. `programs/controls-plan.json` lists the controls that remain.
