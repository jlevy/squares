# De Winter’s Exact Sides for the Listed Packings at 30 Counts Below 325 (#1385): Stage 4 Review

**Date:** 2026-12-23 UTC. **Subject:** GitHub issue
[#1385](https://github.com/jlevy/squares/issues/1385), *Exact sides for the current
packings at 30 counts below 325*, filed by `JoostdeWinter` at 2026-12-23T12:08:44Z, with
the archive `attachments/exact-sides-30.zip` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/f6ec49eba0703723670319d6638c524e2d33e554/attachments).
The issue claims no new bound.
It gives, for 31 rows (30 counts, with 110 twice), the exact side of the packing this
record lists, and says each is a strict local minimum within its contact pattern.

| Pin | Value |
| --- | --- |
| Source commit | `f6ec49eba0703723670319d6638c524e2d33e554` (the head of `main` when cloned; the issue links `blob/main` and names no commit) |
| Archive | `attachments/exact-sides-30.zip`, git blob `2b4aa960ae1a0f9305ca24ed292aa4fb03856d43`, 3,201,036 bytes |
| Archive SHA-256 | `adeb0fed762b70f1116187611df4e6ce9267aa89791064979a03ade65c8cb643`, as the upstream `attachments/SHA256SUMS` gives it |
| Archive contents | 103 files; the 102 lines of its own `SHA256SUMS` all check |

**Reviewed at:** `main` at `43b63f0872`, where this lane branched; the witnesses, the
results register and the exact-side register read there are unchanged at the `main` this
branch last merged.

**Reviewer:** Claude (AI review), the stage 4 review lane r1385, separately prompted.
It froze its plan, controls and rebuild programs before the source was cloned, and its
adapters for the source’s data before any program of the source was opened.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1385-review-2026-12-23/`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/README.md).
It is not a human oversight record, and it registers nothing.

## Summary for the Author

Every row passes every check this lane could decide, and no check found an error.

- **The arrangements are the record’s.** At all 31 rows the stored configuration matches
  the house witness square for square without any rotation or reflection.
  The largest centre deviation is $1.6 \times 10^{-6}$ at 306, $8.4 \times 10^{-10}$ at
  110 (#1372), $2.5 \times 10^{-11}$ at 127 and $2.8 \times 10^{-13}$ or less elsewhere.
  The archive’s README states $1.7 \times 10^{-6}$ at 306 and $3 \times 10^{-11}$
  elsewhere, and at 110 it speaks of the listed packing.
- **Each system has one solution in its box.** A Krawczyk test in outward-rounded
  integer arithmetic, written before the source was read, proves that your equations
  have exactly one zero in the stated box at all 31 rows, with a nonsingular Jacobian on
  it.
- **A second route gives the same sides.** This lane rebuilt a contact system of its own
  from your configuration alone, at every row.
  Each has one zero within $10^{-6}$, and its side agrees with the interval in
  `sides.csv` to the $10^{-100}$ the comparison resolves.
- **The packings fit at 29 rows by this lane’s proof.** At 211 and 308 the rebuild
  leaves 7 and 14 contacts not proved exact, so feasibility there rests on your
  `check.py` (finding F-4).
- **The formulas agree** with the enclosures at the 29 rows where FORMULAS.md prints a
  quotient. The determinant forms at 127 and 299 were not evaluated.
- **The listed side is above your L at every row**, by at most $4.1 \times 10^{-15}$ (at
  306), as the issue says.
- **Coverage has one open count.** By the record on `main`, 259 is not among your 30 and
  its listed packing has no exact description there (finding F-1). Do you hold one, or
  is 259 a count the statement should except?

The local-minimum claim is decided here only in part: the multiplier signs at 21 rows
and the stationarity system at 306. The remaining steps were read, not recomputed
(finding F-5).

## Claims and What Was Asked

The issue’s claims, lettered for this review:

- **(a)** At each row the contact equations of the listed packing have exactly one
  solution in a stated small box.
- **(b)** That solution gives the side L exactly, and all squares fit a square of side
  L.
- **(c)** L is a closed formula in at most three angles.
- **(d)** Each L is a strict local minimum within its contact pattern.
- **(e)** With these, every count below 325 has an exact description of its listed
  packing on record, resting at 29, 106, 152 and 177 on unconfirmed reports.

Each cell of the tables below carries one of three marks:

- **here**: decided by this lane’s programs, in rigorous arithmetic, with a receipt;
- **read**: this lane read the source’s argument or program for the step and replayed
  the source’s checker, and did not recompute it;
- **not checked**.

## Houses and Holders

The house at each count, as `main` lists it.
At 110 the issue covers two packings: the one it calls listed, T-174, which was the
house when the archive was built, and the one of issue #1372, T-460, which `main`
adopted on 23 December.

| Count | House | Found by | Improved by | Listed side | Source key |
| --- | --- | --- | --- | --- | --- |
| 68 | T-174 | Francisco Couzo | Seth Rehwaldt; PingYou Ltd | 8.79879523721828390257… | PingYou PR 574 certificates 2026-10-13 |
| 90 | T-338 | jazivxt | Joost de Winter | 9.9940387665828706 | de Winter issue 997 follow-up 2026-11-21 |
| 103 | T-174 | Ryan Xu | Mishapolk; Evan Daniel; PingYou Ltd | 10.67923204736130645 | PingYou PR 574 certificates 2026-10-13 |
| 105 | T-369 | Ryan Xu | Francisco Couzo; PingYou Ltd; Mishapolk | 10.789303783742975393 | de Winter rational enclosures 1063 2026-11-21 |
| 108 | T-174 | Ryan Xu | Francisco Couzo; PingYou Ltd | 10.90482101232035643 | PingYou PR 574 certificates 2026-10-13 |
| 110 (#1372) | T-460 | Joost de Winter | – | 10.9945661275023221 | de Winter issue 1372 n110 2026-12-22 |
| 110 (listed) | T-174 | Francisco Couzo | Evan Daniel; PingYou Ltd | 10.996783396631591640… | PingYou PR 574 certificates 2026-10-13 (the house until T-460) |
| 127 | T-430 | Joost de Winter | – | 11.7982042643785429 | de Winter issue 1277 five upper bounds 2026-12-16 |
| 131 | T-174 | Nate Chaoweeraprasit (itsnaka) | PingYou Ltd | 11.949659588035860397 | PingYou PR 574 certificates 2026-10-13 |
| 132 | T-292 | Joost de Winter | – | 11.9760483836034076 | de Winter s132 upper bound 2026-11-11 |
| 155 | T-404 | Evan Daniel | – | 12.9514406098318538 | Daniel issue 1243 2026-12-13 |
| 156 | T-369 | Doğa Özden | Mishapolk | 12.97705308749461621 | de Winter rational enclosures 1063 2026-11-21 |
| 176 | T-186 | Daniil Ostashev | PingYou Ltd; Mishapolk | 13.7958723184364073 | Mishapolk KKT refinements 2026-10-14 |
| 180 | T-369 | Doğa Özden | Mishapolk | 13.91561850278731612 | de Winter rational enclosures 1063 2026-11-21 |
| 181 | T-174 | Nate Chaoweeraprasit (itsnaka) | PingYou Ltd | 13.95081953102292407 | PingYou PR 574 certificates 2026-10-13 |
| 182 | T-369 | Evan Daniel | – | 13.97091643621467874 | de Winter rational enclosures 1063 2026-11-21 |
| 204 | T-370 | Sergio Fernández Rubio | Joost de Winter | 14.8024360414613543 | GeiserX issue 1037 2026-11-18 |
| 208 | T-174 | Nate Chaoweeraprasit (itsnaka) | Siddharth Gupta; PingYou Ltd | 14.92451877202935589 | PingYou PR 574 certificates 2026-10-13 |
| 211 | T-435 | Joost de Winter | – | 14.9932696843936748 | de Winter issue 1326 n211 2026-12-18 |
| 229 | T-348 | Evan Daniel | – | 15.6498180822099871 | Daniel issue 1135 2026-12-05 |
| 232 | T-431 | Joost de Winter | – | 15.7588527752629878 | de Winter issue 1277 five upper bounds 2026-12-16 |
| 234 | T-349 | Evan Daniel | – | 15.8045549774817811 | Daniel issue 1135 2026-12-05 |
| 238 | T-174 | Nate Chaoweeraprasit (itsnaka) | PingYou Ltd | 15.92410678532149466 | PingYou PR 574 certificates 2026-10-13 |
| 239 | T-174 | Nate Chaoweeraprasit (itsnaka) | PingYou Ltd | 15.94844332730049991 | PingYou PR 574 certificates 2026-10-13 |
| 264 | T-390 | Joost de Winter | – | 16.7702885277151732 | de Winter n298 n264 upper bounds 1198 2026-12-11 |
| 271 | T-432 | Joost de Winter | – | 16.9455027804452821 | de Winter issue 1277 five upper bounds 2026-12-16 |
| 272 | T-369 | Mishapolk | – | 16.96550117583021502 | de Winter rational enclosures 1063 2026-11-21 |
| 299 | T-369 | Joost de Winter | – | 17.79363699174304059 | de Winter rational enclosures 1063 2026-11-21 |
| 305 | T-342 | Tomáš Kodaj | JoeGun; Joost de Winter | 17.94575583874158868 | squares project regularized n305 2026-11-23 |
| 306 | T-433 | Evan Daniel | Joost de Winter | 17.9628978935420981 | de Winter issue 1277 after Daniel 2026-12-16 |
| 308 | T-434 | Evan Daniel | Joost de Winter | 17.9932489568239990 | de Winter issue 1277 after Daniel 2026-12-16 |

## Results per Row

Items 1 to 3. Deviations are the largest over the squares, centre then direction.
“Rebuilt” is the contact system this lane derives from the source’s configuration: its
enclosure width for the whole solution, and whether its side meets the interval in
`sides.csv`.

| Row | House | 1. Same arrangement (centre / direction deviation) | 2. One zero in the source’s box | 2. Rebuilt enclosure width; against `sides.csv` | 3. Feasible at the zero (smallest non-contact gap) |
| --- | --- | --- | --- | --- | --- |
| 68 | T-174 | here: 2.2e-51 / 9.4e-96 | here: 47 eq., box 1.0e-190, q 5.1e-13 | 8.9e-152; agrees | here: gap 1.0e-8 |
| 90 | T-338 | here: 3.5e-34 / 8.7e-52 | here: 82 eq., box 1.0e-190, q 6.9e-12 | 8.0e-151; agrees | here: gap 1.8e-5 |
| 103 | T-174 | here: 2.8e-52 / 5.8e-52 | here: 48 eq., box 1.0e-190, q 4.6e-12 | 1.2e-150; agrees | here: gap 1.6e-3 |
| 105 | T-369 | here: 2.0e-50 / 4.8e-51 | here: 97 eq., box 1.0e-190, q 2.2e-12 | 3.1e-151; agrees | here: gap 2.0e-17 |
| 108 | T-174 | here: 3.6e-26 / 5.3e-26 | here: 59 eq., box 1.0e-190, q 1.0e-12 | 1.3e-151; agrees | here: gap 1.6e-3 |
| 110 (listed) | T-174 | here: 1.1e-94 / 9.1e-96 | here: 84 eq., box 1.0e-190, q 1.6e-11 | 3.3e-151; agrees | here: gap 3.4e-4 |
| 110 (#1372) | T-460 | here: 8.4e-10 / 1.7e-9 | here: 82 eq., box 1.0e-230, q 3.1e-12 | 2.1e-151; agrees | here: gap 1.6e-6 |
| 127 | T-430 | here: 2.5e-11 / 3.4e-11 | here: 52 eq., box 1.0e-242, q 8.7e-13 | 1.3e-151; agrees | here: gap 4.3e-7 |
| 131 | T-174 | here: 1.5e-51 / 9.0e-96 | here: 84 eq., box 1.0e-190, q 6.5e-12 | 2.0e-151; agrees | here: gap 4.5e-4 |
| 132 | T-292 | here: 2.1e-50 / 3.5e-51 | here: 98 eq., box 1.0e-330, q 1.3e-11 | 1.1e-151; agrees | here: gap 1.8e-4 |
| 155 | T-404 | here: 1.2e-19 / 8.7e-36 | here: 67 eq., box 1.0e-160, q 4.9e-13 | 1.3e-151; agrees | here: gap 1.5e-6 |
| 156 | T-369 | here: 4.6e-33 / 1.2e-51 | here: 121 eq., box 1.0e-190, q 5.8e-11 | 7.8e-151; agrees | here: gap 1.3e-4 |
| 176 | T-186 | here: 4.9e-30 / 5.2e-51 | here: 194 eq., box 1.0e-190, q 4.8e-11 | 2.6e-151; agrees | here: gap 9.9e-7 |
| 180 | T-369 | here: 1.5e-25 / 5.9e-51 | here: 165 eq., box 1.0e-190, q 3.8e-13 | 4.8e-152; agrees | here: gap 1.0e-9 |
| 181 | T-174 | here: 2.3e-51 / 9.1e-96 | here: 105 eq., box 1.0e-190, q 4.0e-11 | 1.5e-151; agrees | here: gap 8.9e-7 |
| 182 | T-369 | here: 1.8e-50 / 4.3e-51 | here: 229 eq., box 1.0e-190, q 4.7e-10 | 1.0e-151; agrees | here: gap 4.2e-7 |
| 204 | T-370 | here: 3.2e-50 / 4.7e-51 | here: 218 eq., box 1.0e-190, q 9.5e-12 | 1.3e-149; agrees | here: gap 7.6e-7 |
| 208 | T-174 | here: 1.4e-52 / 5.4e-52 | here: 209 eq., box 1.0e-190, q 2.3e-10 | 3.7e-151; agrees | here: gap 1.8e-3 |
| 211 | T-435 | here: 2.8e-13 / 2.0e-17 | here: 30 eq., box 1.0e-160, q 8.3e-13 | 1.1e-151; agrees | read: 7 contacts not proved exact here, none violated |
| 229 | T-348 | here: 1.5e-19 / 5.5e-36 | here: 277 eq., box 1.0e-190, q 1.0e-12 | 7.8e-152; agrees | here: gap 2.2e-5 |
| 232 | T-431 | here: 3.6e-50 / 5.2e-51 | here: 191 eq., box 1.0e-230, q 3.3e-11 | 2.2e-151; agrees | here: gap 4.5e-9 |
| 234 | T-349 | here: 1.5e-19 / 8.9e-36 | here: 345 eq., box 1.0e-190, q 2.4e-10 | 9.7e-152; agrees | here: gap 3.1e-6 |
| 238 | T-174 | here: 9.2e-26 / 1.9e-51 | here: 94 eq., box 1.0e-190, q 5.5e-12 | 8.7e-152; agrees | here: gap 2.0e-6 |
| 239 | T-174 | here: 3.2e-34 / 5.2e-51 | here: 133 eq., box 1.0e-190, q 1.3e-11 | 1.3e-151; agrees | here: gap 9.9e-7 |
| 264 | T-390 | here: 8.8e-51 / 1.4e-51 | here: 186 eq., box 1.0e-190, q 3.2e-11 | 1.7e-151; agrees | here: gap 1.0e-5 |
| 271 | T-432 | here: 2.3e-73 / 3.2e-73 | here: 84 eq., box 1.0e-160, q 3.1e-12 | 4.4e-151; agrees | here: gap 1.6e-6 |
| 272 | T-369 | here: 8.7e-14 / 4.9e-51 | here: 193 eq., box 1.0e-190, q 8.9e-11 | 2.1e-151; agrees | here: gap 5.6e-15 |
| 299 | T-369 | here: 4.7e-14 / 4.1e-14 | here: 109 eq., box 1.0e-242, q 9.7e-12 | 5.2e-151; agrees | here: gap 3.3e-16 |
| 305 | T-342 | here: 1.0e-49 / 1.1e-49 | here: 131 eq., box 1.0e-190, q 1.6e-10 | 1.8e-151; agrees | here: gap 1.0e-8 |
| 306 | T-433 | here: 1.6e-6 / 8.2e-7 | here: 233 eq., box 1.0e-160, q 1.7e-9 | 3.2e-151; agrees | here: gap 1.9e-6 |
| 308 | T-434 | here: 3.4e-74 / 8.9e-76 | here: 61 eq., box 1.0e-160, q 1.9e-12 | 7.5e-151; agrees | read: 14 contacts not proved exact here, none violated |

Items 4 and 5. The fourth column is the house side minus the side its own witness’s
contact pattern fixes, which differs from the third only where the source’s solution is
not that pattern (127) or the pattern leaves a motion (306). The multiplier columns
count strictly positive, strictly negative and undecided enclosures about zero.

| Row | 4. Formula against the enclosure | 4. House side against the source’s L | House side minus the house pattern’s L | 5. Multipliers of the source’s side system | Rebuilt from the source (+ / − / about 0) | Rebuilt from the house (+ / − / about 0) |
| --- | --- | --- | --- | --- | --- | --- |
| 68 | here: within 3.8e-199 | above by 1.0e-94 | 1.0e-94 | here: all 33 positive | 109 / 0 / 32 | 109 / 0 / 32 |
| 90 | here: within 2.7e-199 | above by 1.1e-81 | 1.1e-81 | here: all 51 positive | 147 / 0 / 27 | 147 / 0 / 27 |
| 103 | here: within 6.9e-199 | above by 8.9e-95 | 8.9e-95 | here: all 32 positive | 129 / 0 / 85 | 133 / 0 / 81 |
| 105 | here: within 4.5e-199 | above by 7.8e-82 | 7.8e-82 | here: all 41 positive | 154 / 0 / 34 | 154 / 0 / 34 |
| 108 | here: within 2.2e-199 | above by 6.9e-95 | 6.9e-95 | here: all 42 positive | 166 / 0 / 59 | 166 / 0 / 59 |
| 110 (listed) | here: within 1.3e-198 | above by 1.1e-94 | 1.1e-94 | here: all 66 positive | 187 / 0 / 49 | 187 / 0 / 49 |
| 110 (#1372) | here: within 8.7e-239 | above by 3.0e-16 | 3.0e-16 | here: all 53 positive | 177 / 0 / 43 | 175 / 0 / 45 |
| 127 | not checked (determinant form) | above by 1.7e-19 | 2.2e-74 | here: all 52 positive | 179 / 0 / 30 | 169 / 10 / 29 |
| 131 | here: within 2.4e-199 | above by 1.0e-94 | 1.0e-94 | here: all 60 positive | 203 / 0 / 72 | 203 / 0 / 72 |
| 132 | here: within 4.8e-340 | above by 1.2e-59 | 1.2e-59 | here: all 63 positive | 210 / 0 / 48 | 210 / 0 / 48 |
| 155 | here: within 4.8e-169 | above by 1.3e-19 | 1.3e-19 | here: all 67 positive | 231 / 0 / 64 | 231 / 0 / 64 |
| 156 | here: within 5.0e-199 | above by 1.2e-81 | 1.2e-81 | here: all 85 positive | 270 / 0 / 43 | 270 / 0 / 43 |
| 176 | here: within 1.1e-198 | above by 1.0e-96 | 1.0e-96 | read (stationary point, curvature) | 179 / 0 / 128 | 185 / 0 / 122 |
| 180 | here: within 3.1e-199 | above by 1.2e-81 | 1.2e-81 | read: here 29 positive, 1 negative, 0 about zero | 201 / 0 / 77 | 201 / 0 / 77 |
| 181 | here: within 4.0e-199 | above by 1.5e-94 | 1.5e-94 | read: here 78 positive, 1 negative, 0 about zero | 263 / 0 / 113 | 263 / 0 / 113 |
| 182 | here: within 2.7e-198 | above by 2.0e-78 | 2.0e-78 | read (stationary point, curvature) | 267 / 0 / 54 | 266 / 0 / 55 |
| 204 | here: within 1.0e-196 | above by 1.5e-67 | 1.5e-67 | here: all 33 positive | 208 / 0 / 76 | 208 / 0 / 76 |
| 208 | here: within 1.7e-198 | above by 1.3e-84 | 1.3e-84 | read (stationary point, curvature) | 298 / 0 / 136 | 298 / 0 / 136 |
| 211 | here: within 1.0e-168 | above by 2.2e-68 | 2.2e-68 (feasibility not decided) | read: here 28 positive, 0 negative, 2 about zero | not computed | not computed |
| 229 | here: within 6.6e-199 | above by 1.6e-19 | 1.6e-19 | here: all 45 positive | 244 / 0 / 59 | 244 / 0 / 59 |
| 232 | here: within 7.5e-239 | above by 1.6e-74 | 1.6e-74 | here: all 62 positive | 264 / 0 / 132 | 264 / 0 / 132 |
| 234 | here: within 3.9e-198 | above by 1.6e-19 | 1.6e-19 | read (stationary point, curvature) | 164 / 0 / 132 | 164 / 0 / 132 |
| 238 | here: within 3.4e-199 | above by 1.8e-94 | 1.8e-94 | read: here 58 positive, 2 negative, 0 about zero | 292 / 0 / 186 | 292 / 0 / 186 |
| 239 | here: within 3.5e-199 | above by 1.8e-94 | 1.8e-94 | here: all 77 positive | 314 / 0 / 158 | 314 / 0 / 158 |
| 264 | here: within 5.0e-199 | above by 1.6e-59 | 1.6e-59 | here: all 98 positive | 351 / 0 / 151 | 351 / 0 / 151 |
| 271 | here: within 1.6e-168 | above by 3.2e-74 | 3.2e-74 | here: all 84 positive | 421 / 0 / 91 | 426 / 0 / 86 |
| 272 | here: within 9.0e-199 | above by 1.9e-81 | 1.9e-81 | here: all 114 positive | 389 / 0 / 131 | 383 / 0 / 146 |
| 299 | not checked (determinant form) | above by 2.1e-81 | 2.1e-81 | read: here 106 positive, 2 negative, 1 about zero | 391 / 0 / 145 | 394 / 0 / 169 |
| 305 | here: within 2.9e-198 | above by 1.8e-83 | 1.8e-83 | here: all 41 positive | 173 / 0 / 430 | 169 / 0 / 434 |
| 306 | here: within 2.4e-167 | above by 4.1e-15 | 3.4e-74 | read (stationary point, curvature); here: 116 of 116 stored multipliers positive | 379 / 0 / 168 | 397 / 0 / 150 |
| 308 | here: within 7.9e-170 | above by 3.4e-74 | 3.4e-74 (feasibility not decided) | here: all 61 positive | not computed | not computed |

### How Each Item Was Decided

1. **Arrangement.** The adapter computes every square from the stored solution by the
   formulas of PROOF.md, for the three file kinds, and matches it to the house witness
   under each of the eight symmetries of the container.
   The identity matches one to one at every row.
   At 110 (listed) the witness is T-174’s, read from the history of `main`.
2. **Existence and uniqueness.** Two independent systems are tested.
   The source’s equations and box are taken as data and given to the frozen Krawczyk
   test at 1,100 bits or more; it passes on a box that contains the stated one, and the
   image lies in the stated one.
   The rebuilt system comes from the configuration alone: angle classes, a contact
   threshold from the gap in the separation spectrum, polynomial rows for walls, pairs
   and unit directions, and pins for the coordinates the contacts leave free.
   It passes at radius $10^{-6}$ at every row.
3. **Feasibility.** On the rebuilt enclosure every wall and pair is either a contact
   proved to vanish identically, by an exact combination of chosen rows, or is separated
   by an interval bound.
   The smallest non-contact gap is $2 \times 10^{-17}$ (at 105), against enclosure
   widths of $1.3 \times 10^{-149}$ or less.
4. **Formula and listed side.** The quotient printed in FORMULAS.md is evaluated in
   intervals on the Krawczyk image of the source’s system and meets the side’s
   enclosure. The five pinwheel formulas were transcribed by hand from its LaTeX. The
   house side minus the centre of the source’s box is positive at every row.
5. **Local minimum.** For the source’s side system, the multipliers $\lambda^T = e_L^T
   J^{-1}$ are enclosed with a Neumann bound.
   At 21 rows every contact multiplier is positive beyond the error bound, which is the
   condition PROOF.md states.
   The other ten rows are in finding F-5.

## Controls

All five controls of the frozen plan pass; the first four run on the house at 132.

| Control | What it shows | Result |
| --- | --- | --- |
| K1 | The interval arithmetic is outward, and the test passes on a box with one root, fails on a box with two, and fails on a box with none | pass |
| K2 | With a second solution planted at distance $10^{-9}$ in one coordinate, the test passes at radius $10^{-10}$ and fails at $10^{-8}$, where it passes without the plant | pass |
| K3 | With one load-bearing contact removed, the rebuild refuses the system: the side is left free, or the system has 292 rows for 293 variables when the pins are held | pass |
| K4 | With one false contact added, between squares $4.5 \times 10^{-4}$ apart, the result is not feasible: three pairs overlap | pass |
| K5 | At 88, 126 and 267 the rebuilt side lies in the interval the exact-side register on `main` decides, of degree 7, 2 and 41; at 126 the rebuild’s own feasibility was not decided | pass |

In K3 the first eleven contacts tried were redundant, so their removal left the zero
enclosed and the removed contact undecided; the twelfth was load-bearing.
The source’s own `check.py --reject` refuses all eight of its deliberate errors.

## Coverage Below 325

Claim (e) was checked against `main` alone.
Of the 324 counts, 227 list a closed form or a catalogue value with no algebraic degree,
25 list a degree above 1 or a minimal polynomial, and 72 list a rational certificate,
which says nothing of the arrangement’s own side.
A rational count is taken as described when the exact-side register gives the house’s
side, or a later result states an algebraic description of the house.

- **The 30 counts are all undescribed on `main`**, as the issue says.
  One mechanical flag, at 204, is a false alarm: T-370’s algebraic configuration is at
  297\.
- **The four unconfirmed reports are as stated.** T-246 at 29, and T-121, T-122 and
  T-123 at 106, 152 and 177, are all at `V0/C0`.
- **259 is undescribed and is not among the 30.** Its house is T-337 (GeiserX, issue
  #1040, 19 November 2026). The exact-side register’s one entry at 259 is T-193’s
  degree-6 side, labelled “The packing T-193’s exact certificate describes, at its side;
  a smaller packing is the house”, $1.362 \times 10^{-3}$ above it.

The audit compares dates, which cannot tell a new arrangement from a new certificate of
the same one, so every count it flagged was read by hand; 259 is the one that stands.

## Findings

No finding blocks. By severity:

- **F-1 (medium, coverage).** Count 259 lacks an exact description on `main` and is not
  among the 30, so claim (e) is not confirmed there.
- **F-2 (minor, 127).** The source’s packing is not the house witness’s literal contact
  pattern. That pattern fixes a side $2.2 \times 10^{-74}$ below the house, with ten
  negative multipliers.
  The source’s solution closes further near-contacts, moves centres by up to
  $2.5 \times 10^{-11}$, and has the side $11.7982042643785428048404\ldots$,
  $1.7 \times 10^{-19}$ below the house.
  Both are feasible.
- **F-3 (minor, 306).** The source’s solution is the stationary member of a
  one-parameter family.
  The house witness sits $1.6 \times 10^{-6}$ along it and $4.1 \times 10^{-15}$ above.
  At the house, the derivative of the side with respect to one held coordinate is
  $1.08 \times 10^{-8}$, decided nonzero; at the source’s point every such derivative is
  bounded by $2.7 \times 10^{-14}$.
- **F-4 (minor, 211 and 308).** The rebuild encloses the zero but leaves 7 and 14
  contact rows not proved to vanish.
  Their enclosures are about zero at width $10^{-151}$ and no pair is violated.
  Feasibility at these rows is the source’s `check.py`, replayed and read in part.
- **F-5 (minor, local minimum).** Claim (d) concerns the source’s reduced model, which
  keeps shared angles and positions.
  Decided here: the multiplier signs at 21 rows; at 306, one zero of the 233-equation
  stationarity system and all 116 stored multipliers positive.
  Read only: the added dependent contact at 180, 181 and 238, where 1, 1 and 2
  multipliers of the side system are negative; the two weightless contacts at 211; the
  three dependent contacts at 299; and the curvature step at 176, 182, 208, 234 and 306.
  In the full contact system rebuilt from the source’s configuration, no multiplier is
  negative at the 29 rows where they were computed.
- **F-6 (note).** The issue names no commit.
  The pin is the head when cloned.
- **F-7 (note).** The formulas at 127 and 299 are in determinant form and were not
  evaluated here.
- **F-8 (note).** The archive’s credit table at 110 names the holders of the T-174
  packing. The house there is now T-460; the archive covers both.

## Questions for the Owner

This review decides none of these.

1. **How are these exact sides recorded?** As one result or one per count, and as facts
   about the house or about a named configuration.
   The second matters at 127 and 306, where the exact packing is not the house witness’s
   literal pattern, and at 110 (listed), which is no longer the house.
2. **Credit.** The packings belong to the holders in the table above; the exact
   descriptions are Joost de Winter’s, and the source’s commit credits Claude Opus 5.6.
3. **Do the listed digits change?** At 306 and 110 (#1372) the exact side rounds up, at
   the 16 places listed, to a smaller value than the one listed: 17.9628978935420940
   against 17.9628978935420981, and 10.9945661275023218 against 10.9945661275023221. The
   issue claims no bound, though each L is the side of a feasible packing.
4. **What rung do these checks earn**, given what was decided here and what was read?
5. **Is a further pass wanted** at 211 and 308 for feasibility, and for the read steps
   of the local-minimum claim, before the claim is recorded?
6. **Count 259.** Whether to ask the author, and whether the record should say that its
   house has no exact description.

## What Was Not Checked

- Minimal polynomials: the issue gives none.
- The formulas at 127 and 299, and whether each formula uses at most three angles as a
  statement about the contact system rather than about the printed expression.
- Strictness of the local minimum at any row, and the curvature step at the five rows
  with a kernel.
- Global optimality, which the issue does not claim.
- The archive’s `quick/trial*.json` suggested inverses, which this lane did not use.

## What I Ran

About 56 CPU-minutes of the 180 allowed, one core throughout; no single program ran
longer than 45 CPU-seconds.
The receipts were made after the checker freeze.

| Run | CPU | Receipt |
| --- | --- | --- |
| Rebuild of 31 house witnesses | 7.5 min | [`receipts/rebuild/`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/receipts/tally.txt) |
| Controls K1 to K5 | 1.3 min | [`receipts/controls.json`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/receipts/controls.json) |
| Source data through the adapters, 31 rows, and the held-coordinate derivatives at five houses | 9.8 min | [`receipts/source/`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/receipts/source/sweep.log) |
| Coverage audit | seconds | [`receipts/coverage.json`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/receipts/coverage.json) |
| Source’s `check.py`, `check.py --reject`, `second_check.py` | 11 s | [`receipts/source-replay/`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/receipts/source-replay/check.out) |
| Development before the two freezes | about 37 min | none kept |

The source’s programs ran under `env -i` with an empty home, `python -I -B`, from an
empty directory, after they were read; they use the standard library and, for
`second_check.py`, mpmath, and write nothing.

## Independence and Disclosure

- **Blindness.** The plan, the controls and the rebuild programs were frozen and pushed
  before the source was cloned
  ([`frozen/plan-frozen-digests.txt`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/frozen/plan-frozen-digests.txt)).
  The adapters were frozen and pushed after the archive’s notes and data had been read
  and before any of its programs was opened
  ([`frozen/checker-frozen-digests.txt`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/frozen/checker-frozen-digests.txt)).
  The adapters were developed against the source’s data, which fixed three reading
  errors;
  [`programs/checker-freeze-notes.md`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/programs/checker-freeze-notes.md)
  lists them. The findings were frozen before this document was written
  ([`frozen/findings.txt`](../../../packing/resources/web/de-winter-1385-review-2026-12-23/frozen/findings.txt)).
- **Authorship overlap.** The source’s commit credits Claude Opus 5.6, the same model
  family as this reviewer.
  The clean-room programs share no code with the source.
- **Trust boundary.** CPython 3.14.7 integer and `Fraction` arithmetic decide every
  result marked “here”.
  NumPy, SciPy’s HiGHS and binary64 only propose: preconditioners, row choices and
  multiplier supports, each then tested exactly or in outward-rounded integers.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
