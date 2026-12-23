# Blind Stage 4 Review Plan: Issue 1379, Six Lower Bounds and a Wider Contraction Range

**Lane:** `lane-r1379` (bead `think-82os`). **Frozen:** 2026-12-23 UTC, before any file
of the source repository was opened.

## 1. What Was Read Before This Freeze

- The title and body of issue 1379 (no comments when read at 08:17Z; body last edited
  08:10:05Z), kept as `programs/issue-as-read.json`.
- Of the source, `cyanseek/square-contraction-bounds`, only what a clone made with
  `--no-checkout` shows through `git log` and `git ls-tree -r -l`: two commits, their
  trees, and the names, sizes and blob ids of their files (section 3). No blob was
  printed, checked out or opened.
- This repository on `main` at `ac282685c7`: `AGENTS.md`; the review of issue 1352 and
  the record `T-458`; the receipts of the 1352 packet; the README and the board loader
  (`load_board_independent`, `compute_9_integrals`) of `cleanroom_1331.py` in the 1331
  packet; the rungs of `T-443`, `T-180`, `T-083`, `T-441` and `T-454`.
- The triage entry for issue 1379 on the branch `claude/intake-1379-triage-t1379`, which
  opened no file of the source either.
- Two inputs that `main` already holds as reviewed: the TeX of Joost de Winter’s note
  `SquareMath-Eight-Deletions.tex` at `JoostdeWinter/square-packing@f3e1105391d6`
  (SHA-256 `ee5673298a370d37a50c21318c471f1757e743cf6e8b7319972a4c8829d0fc41`, the
  digest in the 1352 custody), Sections 2 to 8; and Poojan Vachharajani’s board
  `k2minus7-family/board/incumbent.board.json` at
  `pj-mathematician/square-packing-proofs@e544dcb0c196` (SHA-256
  `923dac7316257cad3248797fb6646a9b252202c57d8a1011e7e0d46c343fc3e8`, the digest in the
  1331 and 1352 custody), keys and shapes only.
- `manifest.json` of the published partition `corpus/n-325-1024/witnesses/v1` (SHA-256
  `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`, the digest the
  1352 packet pins). This is this repository’s record.

Not read: `README.md`, `proof.md`, `bounds.csv`, `check.py`, `board_check.py`, `LICENSE`
and `NOTICE.md` of the source; de Winter’s programs (`contraction.py`,
`from_literal.py`, `controls.py`); any other review of this issue (none is on `main`, on
a pushed branch or in an open pull request when checked at 08:17Z).

## 2. Claims Under Review

**Claim 1, six strict lower bounds** (issue table; “previous” is the issue’s column):

| n | k | d | Previous (issue) | Claimed strict lower bound |
| ---: | ---: | ---: | ---: | ---: |
| 832 | 29 | 9 | 28.931751402 | 28.9340142 |
| 833 | 29 | 8 | 28.96767 | 28.9676771 |
| 891 | 30 | 9 | 29.93855 | 29.9385699 |
| 892 | 30 | 8 | 29.96988 | 29.9698862 |
| 952 | 31 | 9 | 30.94244 | 30.9424512 |
| 953 | 31 | 8 | 30.97177 | 30.9717737 |

**Claim 2, the general statement.** With σ = 2197817169088645079/312500000000000000,
for integers k ≥ 32 and 0 < x ≤ 0.015(1.0103k − 25.44): d ≤ σ + 2(k − 13.864)x − x²
implies s(k² − d) > k − x.

**Claim 2a and 2b, the two corollary rows.** s(k² − d) > k − (d − σ)/(2(k − a)) for 8 ≤
d ≤ 7 + ⌊(k − a)/r⌋, with (k ≥ 32, a = 13.92, r = 5) and with (k ≥ 42, a = 13.99, r =
2).

## 3. The Pins, From the Trees Only

| Commit | Tree | Date (author) | Files |
| --- | --- | --- | --- |
| `89fe5c63d4ce3cc1a78efbaeb4272b9ee59dd4de` | `d44fd3fd2e551fbb97ee72ed7ded9db96a16396b` | 2026-12-23T15:27:53+08:00 | `README.md` 3189, `board_check.py` 4583, `bounds.csv` 322, `check.py` 3351, `proof.md` 4608 bytes |
| `5ee4e41406d1ab39dd6e3eb5ea10294ce7fcd809` | `6e268d1faef918385dd7bb39a744130c06aae016` | 2026-12-23T16:09:36+08:00 | the same five blobs, plus `LICENSE` 1065 and `NOTICE.md` 1628 bytes |

The review pins the first commit, which the issue names for the proof and the
witnesses, and reads the second for the licence and the notice. It will state the five
shared blob ids and check that they are equal in both trees.

## 4. What the Inputs Give (Read From de Winter’s Note)

For integer k ≥ 29, a₀ = 10.72, w > 0 with 2a₀ + 2w ≤ k, 0 < e ≤ 0.015, 0 < β ≤ 0.014
and the guard β > 0.0325/w + e(0.13 + 0.208β), put W = k − 21.44 − w, M = W + βk, and

- C = β(A + J₀) + WS − 0.354βV − 0.13·1.015·(W + 1 + 0.51/w) + G₀[W − ½(W + ½ +
  1/(2w))],
- D = β²A + 2βWS + W² + 2(0.708β)²V,

with A = 1819128491899484409/6250000000000000 + 34.287901684r + r², V =
428685403287138747/6250000000000000 + 3.999999948r (r = k − 31), S = k − 13.856049158,
G₀ = 1.175961869, and J₀ any lower bound of the line integral, which the note takes as
31 + (k − 29)G₀ and says exceeds 31.06575 + (k − 29)G₀. The note’s conclusion: **2eC −
e²D > d − σ implies s(k² − d) > k − eM.**

This review takes that implication, with those hypotheses, as `T-458`’s audited
Sections 2 to 8, and the measure with mass k² − σ as `T-443`. It does not re-audit
either, and it does not rerun the side-23 enumeration.

## 5. The Reviewer’s Derivation, Before the Source’s Proof Is Opened

With w = 4 and β = 0.0103: W = k − 25.44 and M = 1.0103k − 25.44, so x = eM runs over 0
< x ≤ 0.015(1.0103k − 25.44) exactly when 0 < e ≤ 0.015, which is the claim’s range.
The claim then follows from the note’s implication if, for every integer k ≥ 32,

- **T1:** C − (k − 13.864)M > 0, and
- **T2:** M² − D ≥ 0,

because then 2eC − e²D > 2(k − 13.864)x − x² ≥ d − σ. Both left sides should be affine
in k: in T1 the (1 + β)k² terms of βA + WS and of (k − 13.864)M cancel; in T2, M² − D =
2βW(k − S) + β²(k² − A) − 2(0.708β)²V, where k − S is constant and k² − A and V are
affine. So each is decided by its value at k = 32 and the sign of its slope. This is the
reviewer’s reading of “two affine inequalities”; the source’s proof may differ.

Hand estimates with the note’s J₀ (intercept 31), to be replaced by exact arithmetic:
T1 has slope about 0.3189 and value about 0.0022 at k = 32, so it should fail at k = 31
and fail at k = 32 with 13.863 in place of 13.864. The guard at e = 0.015 needs β >
0.010107136, so β = 0.0103 has slack 0.000193 and β = 0.0101 should fail.

Corollary rows. With x = (d − σ)/(2(k − a)) the hypothesis d ≤ σ + 2(k − 13.864)x − x²
is equivalent to d − σ ≤ 4(a − 13.864)(k − a). Since σ > 7, d ≤ 7 + ⌊(k − a)/r⌋ gives d
− σ < (k − a)/r, so 1/r ≤ 4(a − 13.864) suffices: 0.2 ≤ 0.224 for row a, 0.5 ≤ 0.504
for row b. The range condition x ≤ 0.015M follows from x < 1/(2r) once 0.015M(k₀) ≥
1/(2r) at the first k₀, M being increasing: 0.103344 ≥ 0.1 at k₀ = 32 and 0.254889 ≥
0.25 at k₀ = 42. Row b should fail at k = 41 and d = 20.

## 6. Checks

| # | Check | Passes when |
| --- | --- | --- |
| K1 | Pin and custody | both commits resolve; the five blobs are identical in both trees; byte lengths and SHA-256 recorded |
| K2 | Licence and AI statement | read from `LICENSE`, `NOTICE.md`, `README.md` and the issue; stated as found |
| K3 | Inputs and rungs | each import of the proof is matched to a T-id on `main`, or named as not held |
| K4 | Standing values | lower bound, upper bound, T-id and holder at the six counts, from `results.yaml`, `devtools.assemble_n1024_lower_bounds` and the manifest; exact gains; each claim strictly below the upper bound; the issue’s “previous” column compared |
| K5 | Board aggregates | the reviewer’s reconstruction of the side-k board for k = 29 to 34 gives A, V, S, G₀, the line integral and total mass k² − σ in exact arithmetic, equal to the note’s formulas |
| K6 | General statement | T1 and T2 as exact rational identities in k, with their values at 32 and slopes; the guard; the range identity; then a direct evaluation of 2eC − e²D against d − σ at every (k, d) the two rows cover for k ≤ 400, and at x = 0.015M with the largest d the claim allows |
| K7 | Corollary rows | the two sufficient inequalities; both ends of each d range at k = 32, 33, 42, 43 and the first k where the range is wider than `T-458`’s |
| K8 | Six bounds, reviewer’s parameters | a search over (w, β) of the note’s domain for each count, with intercepts 31 and 31.06575, recorded before `bounds.csv` is opened |
| K9 | Six bounds, source’s witnesses | each row of `bounds.csv` satisfies every hypothesis of section 4 and has positive exact margin; each decimal claim of the issue is at most the certified rational side |
| K10 | The source’s proof | read against section 5, each step marked as matched, different but sound, or not established |
| K11 | The source’s programs | read, then run with `env -i`, `python -I -B`, no network and no credentials, from a directory holding only the source; results compared with K5 to K9 |

## 7. Controls

Listed with expected outcomes in `controls-plan.json`. In short: the checker must
reproduce `T-458`’s reviewed quadratic (three exact fractions in the 1352 receipt) and
the five margins of the note’s table when given `T-458`’s parameters; and it must reject
13.863 for 13.864, k₀ = 31 for the general statement, β = 0.0101, row b from k = 41, row
a with r = 4, row b with a = 13.98, a side raised by 10⁻⁵ at each of the six counts, a
width w with 2a₀ + 2w > k, and a σ other than the board’s.

## 8. Budget and Limits

2 CPU-hours in all; any single computation stops at 30 CPU-minutes and is recorded
undecided. Everything planned is exact rational arithmetic on a few thousand cases and
should take seconds. The source is untrusted: scripts live outside its directory, Python
runs with `-I`, author programs run under `env -i` after being read.

Not decided here, listed for the owner: credit, evidence class, and whether the general
statement is recorded as a family.
