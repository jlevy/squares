# Ender Bailey’s Packing of 72 Squares Below the 9 × 9 Grid (#1467): Stage 4 Verification

**Date:** 2026-12-27 UTC. **Subject:** issue
[#1467](https://github.com/jlevy/squares/issues/1467) (“s(72) ≤ 8.999562863581, below
the grid: registration request”), filed by Ender Bailey (`@ender-bailey`) at
2026-12-26T19:45:15Z, closed by its author at 21:15:56Z and reopened at 22:36:55Z, with
four comments when read at 02:41:05Z on 27 December.
The issue reports a packing of 72 unit squares in a square of side
$S = 89995628635800467964949993500516855554773/10^{40}$, stated upward at 12 places as
`8.999562863581`, below the side 9 that this repository holds at 72 in both upper lanes.
It claims an upper bound and says it is “not a claim that the packing is optimal”.

**Source:**
[ender-bailey/square-packing-results](https://github.com/ender-bailey/square-packing-results/tree/50b18cdae2e1aac9221c0ec362d213eafeb172c5)
at commit `50b18cdae2e1aac9221c0ec362d213eafeb172c5` (2026-12-26T22:04:46Z), as the
import lane retained it in
[`packing/resources/web/bailey-1467-n72-upper-2026-12-26/source/`](../../../packing/resources/web/bailey-1467-n72-upper-2026-12-26/README.md).
The issue names commit `7780952924a2` for the certificate; the import lane records that
`n072/` has the same Git blobs there and at the pin.
All ten retained files match the packet’s subtree manifest
([`out/custody.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/custody.json)).

**Reviewed at:** the pass branch at `dcb8e0a30e`, made from `main` at `8df48af792`; the
comparison with the record is with `main` at `8df48af792`.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 verification lane `lane-v-1227` (bead `think-ej2q`, epic
`think-sy2r`). The issue says Claude Opus 5.6 did the search, the checks and the text,
so this reviewer shares a system family with the producer (finding F12). The lane froze
its plan, controls and the issue text (`00320377eb`) before any route ran, then its
driver and measurement script (`88a8e789b6`), and then its receipts and findings
(`ee6f50b5ab`) before this document was written and before it read the import lane’s
replay or the register entry `T-532`. Blindness was imperfect in two ways, both before
the first freeze and both recorded in the frozen plan (F15). Programs, digests and
receipts are in
[`packing/resources/web/bailey-1467-review-2026-12-27/`](../../../packing/resources/web/bailey-1467-review-2026-12-27/README.md).
The method and the shape of this report are those of the
[review of #1359 to #1372](review-2026-12-23-upper-bounds-1359-to-1372.md) and the
[review of #1418](review-2026-12-24-de-winter-1418-upper-bounds-17-counts.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: the packing is valid, and it establishes the upper bound the issue states.**
Two exact routes that share no code decided it: this repository’s
`sqpack.witness.exact_verify` over all pairs in GMP rationals on the `Witness/v2` file,
and the clean-room `Fraction` verifier of the #1318 packet on the certificate written in
its integer `pin` form and again on the `Witness/v2` file.
They agree exactly on the side, the least wall clearance and the least pair gap, the
certificate and the witness hold the same 72 squares, and the issue’s 12-place figure is
the exact ceiling of the certified side.

| $n$ | Exact certified side $S$ | Issue’s side is its 12-place ceiling | Route 1 | Route 2 | Standing side on `main` | Exact gain | Option D: `within_margin` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 72 | `8.9995628635800467964949993500516855554773` | yes | pass | pass | `9` (the grid) | `0.0004371364199532035050006499483144445227` | `false` |

The side and the gain are exact terminating decimals; as fractions,
$9 - S = 4371364199532035050006499483144445227/10^{40}$. “Option D” is the owner’s rule
`think-b0w5`: `false` means the new side is below the standing packing shrunk to first
contact, so the result is not a restatement of the standing certificate.

Things for the author to know:

- **Your certificate and your witness hold the same packing (F2),** square for square
  and with each square’s four corners in the same order.
- **Your witness file does not load here as submitted (F3).** This repository’s loader
  refuses it at the schema for two reasons: it has no `claim` block, which the schema
  requires, and its square ids run from 0, where the schema asks for integers from 1.
  Its `softschema` names no schema.
  A copy with those three things changed and every corner string kept byte for byte
  passes both routes. `check_rational_witness_independent.py`, which does not apply the
  schema, accepts the file as submitted, as you say.
- **Your figures check out (F4):** the exact side is the one you state, `8.999562863581`
  is its 12-place ceiling, and both routes test 2,556 pairs.
- **Your certificate carries almost no padding (F5).** No two squares touch, the closest
  pair is $6.76 \times 10^{-41}$ apart, corners lie on the walls, and shrinking the
  packing to first contact would take $6.3 \times 10^{-40}$ off its side.
- **The measurement finds the packing of 90 you name (F9).** 64 of your 72 squares, and
  27 of your 32 tilted ones, lie within 0.1 of a square of `T-338`’s packing of 90 under
  one reflection of the box; the integer grid in the same box finds 44 and no tilted
  square. Whether that makes the 72 a new arrangement is not decided here.
- **Your programs were neither read nor run,** `witness.py` and `packing_to_lean.py`
  included, and the Lean proof of comment 8105166119 was not built or reviewed (F13).

Seventeen findings, all notes; none blocking.

## Claims by Status

*Verified here* means decided in exact rational arithmetic by both routes, which share
no code. *Measured* means computed by a maintained repository tool or a retained review
program, which decide padding or resemblance and nothing about validity.
*Stated, not checked* means read in the issue or the source and not checked.

| Claim | Status | Result |
| --- | --- | --- |
| 72 unit squares fit in a square of side $S$ | verified here | true on both routes, on the pin form and on the witness; 0 disagreements between Route 2’s two pair predicates |
| The side “rounded up” is `8.999562863581` | verified here | true: the exact 12-place ceiling of $S$ |
| “The record holds 9, the plain grid” | verified here | true on `main` in both upper lanes; $S$ is below it by the gain in the summary |
| `n072_witness.yaml` “is the same packing as Witness/v2” | verified here | true: the same 72 squares, corners in the same order, the same side (F2) |
| “Both checkers are exact and tested all 2,556 pairs” | verified here in part | 2,556 pairs on every route here; the author’s checker was not run |
| “Yours: `check_rational_witness_independent.py` accepts the witness file and rejects a damaged copy” | verified here | it accepts the file as submitted and refuses a copy with one pair closed $10^{-60}$ past contact (F3, F10) |
| Not the standing packing with padding removed | measured | `within_margin: false` against the grid (F7) |
| “Made by shrinking Joost de Winter’s packing of 90 squares” | measured | 64 of 72 squares within 0.1 of `T-338`’s 90 under a reflection; kind not decided (F9) |
| De Winter’s check: “a separately written exact program: all 72 squares are inside, and none of the 2,556 pairs overlap” | stated, not checked | consistent with this review’s result; his program was not seen |
| “A balance of contact forces, in floating point only, suggests that this arrangement cannot shrink to first order” | stated, not checked | the review measured padding, not local optimality |
| The Lean proof `Packings.N072.packs` at side $8999562863581/10^{12}$ | stated, not checked | not built and not reviewed; its own import (`think-u0z9`) |
| The credit, the lineage and the AI statement | stated, not checked | quoted under [Stated Credit](#stated-credit-ai-statement-and-licences) |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the issue with its comments and events,
  the import packet’s `source/` and `acquisition/` as text, `n-072.md` and the register
  at `main`, the entries `T-338` and `T-460`, the two precedent reviews and their
  packets, and the docstrings of the tools it would run.
  [`programs/plan.md`](../../../packing/resources/web/bailey-1467-review-2026-12-27/programs/plan.md)
  lists them.
- **Then** the lane wrote its driver, `v1467_run.py`, and its measurement script,
  `v1467_measure.sh`, and froze them with the digests of every program they call.
  The driver imports `r1318_exact.py` and the 23 December driver `rub_run.py` unchanged
  from their places; `rub_run.py` supplies Route 1, the agreement test and the five
  controls of that review.
- **Then** each ran once, unchanged: 6.5 s and 9.8 s of wall time.
  Receipts and findings were frozen
  ([`frozen/findings.txt`](../../../packing/resources/web/bailey-1467-review-2026-12-27/frozen/findings.txt)).
  Every Python process that read a source file ran with `-I`.
- **Then** this document was written, and only then did the lane read the import lane’s
  replay, its receipts and the register entry
  ([Comparison With the Import Lane](#comparison-with-the-import-lane)).
- **No program of the source was opened or run**, and the Lean project was not built.
- **Not done before the verdict:** no register, case, evidence or intake file was
  edited.

## Pins of the Certificate and the Witness

Paths are relative to the source’s root at the pinned commit.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `n072/n072.cert.json` | 27,612 | `367c670abce9ebd5fdfb0e30f281af2dfddd6a9e4b44d336ff9615b2233bf71a` |
| `n072/n072_witness.yaml` | 136,029 | `cb2a6d9ebf120d9bed7a60d3bd71537aed7a78e46e780cc51b3d40cdac570192` |
| `LICENSE` | 1,069 | `61c7e2f45b8c4147c245ed37e08e2110fb8c7567d8e1d97327fede09c1ec292f` |
| `LICENSE.de-Winter` | 1,072 | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |

The three files the import lane pinned by digest only (`n072/n072.svg`,
`n072/witness.py`, `lean/packing_to_lean.py`) were not opened.

## Exact Verification

### The Number System of the Certificate

The certificate is rational throughout (F1).

- **`n072.cert.json`** (`square-packing-certificate/1`) gives `n`, the side and, per
  square, a centre `x`, `y` and $t = \tan(\theta/2)$, each a rational string.
  The edge direction $((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$ has length exactly 1 for
  every rational $t$, so every square is exactly a unit square and nothing is scaled.
- **The numbers.** 39 squares have $t = 0$; there are 18 distinct values of $t$, from
  $-4.224 \times 10^{-6}$ to $0.2642$. The least common denominator of the side, the
  centres and the tangents is $2.5 \times 10^{79}$, and the side’s is $10^{40}$.
- **The pin form.** The driver read the certificate with `json` and `Fraction` alone and
  wrote it as `n H D` and one row `x y t` per square over that denominator, the format
  of the #1318 certificates, so Route 2 reads it with its own parser
  ([`out/certificate-read.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/certificate-read.json)).
- **The `Witness/v2` file** is block YAML in the `corners` representation with rational
  strings.

### Route 1: This Repository’s Verifier

The `Witness/v2` file was parsed with `sqpack.witness.load_yaml` and validated by
`validate_witness_document` against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
as if it sat beside that schema, so no file of the source could supply one.

- **As submitted, the loader refuses it** with `witness: 'claim' is a required
  property`. The schema also finds `squares.0.id: 0 is not valid under any of the given
  schemas` (F3).
- **The admitted copy** changes exactly three things: the square ids, renumbered 1 to 72
  in file order; a `claim` block (`coordinate_provenance: reported`,
  `method: exact-algebraic`, a limitations line); and the `softschema` block’s `schema`,
  `envelope` and `status`. Every corner string is the source’s, byte for byte, which the
  driver checks.
- `exact_verify(..., rational_backend="gmp")` decided the admitted copy over every
  unordered pair, with no tolerance and no spatial filter, and again a centre-basis copy
  built from the certificate, which the measurement tools read.

### Route 2: Clean-Room Verifier

[`r1318_exact.py`](../../../packing/resources/web/de-winter-1318-review-2026-12-17/programs/r1318_exact.py)
(SHA-256 `41bc8cff6ec1eda4b107881ce3ea68dec14ecd058e2b1b0e6208ee8ac5f55e03`, its frozen
digest) imports the Python standard library only and decides in `int` and
`fractions.Fraction`. It ran four times:

- **On the pin form of the certificate**, which it parses itself.
  Here Route 2 shares neither an input file nor a parser with Route 1.
- **On the witness as submitted**, parsed with PyYAML: it reports one problem only, “ids
  do not run 1..n in file order”.
- **On the admitted copy**, read with `json`, and **on the centre-basis copy**.

It checks the count and the ids, that every square is exactly a unit square, and that
every corner lies in $[0, S]^2$. Every pair is decided: by the centre distance alone
when its square is at least 8, and otherwise by the separating-axis test (Method A),
with exact polygon clipping (Method B) deciding again every pair whose bounding boxes
meet. Its 13 synthetic self-tests pass
([`out/selftest.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/selftest.json)).

### Results of Both Routes

| $n$ | Pairs tested | Touching pairs | Corner coordinates on a wall | Least wall clearance | Least pair gap | Method A/B disagreements | Issue’s side is the exact 12-place ceiling | Controls as expected |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 72 | 2,556 | 0 | 20 | 0 | $6.762 \times 10^{-41}$ | 0 | yes | 9 of 9 |

- **Exact agreement.** Route 1 on the admitted copy and on the centre-basis copy and
  Route 2 on the pin, the admitted copy and the centre-basis copy give the same side,
  the same least wall clearance and the same least pair gap as exact rationals, the gap
  between squares 2 and 14 (the source’s own ids, which count from 0)
  ([`out/agreement-n0072.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/agreement-n0072.json)).
- **The two encodings.** The pin form and the witness give the same four corners for
  every square in file order and the same side; the centre-basis copy gives them again.
- **Route 2 on the pin**, in detail: 2,013 pairs decided by the filter at a squared
  distance of at least 8, 386 between 2 and 8 measured by Method A, 157 below 2; Method
  B clipped 85 and found 458 apart; no disagreement between the filter and Method A or
  between Methods A and B
  ([`out/route2-cleanroom-n0072.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/route2-cleanroom-n0072.json)).
- **A third exact reading.** `devtools.check_rational_witness_independent`, which shares
  no geometry with `sqpack.witness`, reports `VERIFIED: 72 squares, 2556 pairs` on the
  file as submitted, with the same exact side and least gap.
  It is the checker the issue names.
  `devtools.contraction_margin` held the centre-basis copy to both maintained routes as
  well (F5).

## Controls

Nine whole documents, each written as a `corners` `Witness/v2` file in JSON and decided
by both routes
([`out/controls-n0072.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/controls-n0072.json)).
The first five are the precedent’s, built by its own code.
The four `KS` rows were added in the frozen plan, since the precedent’s step of
$10^{-30}$ is coarse beside a gap of $10^{-41}$.

| Control | Perturbation | Expected | Result |
| --- | --- | --- | --- |
| `K0_unchanged_corners` | the subject rewritten as corners, unchanged | both accept | both accept |
| `K1_tightest_pair_overlap` | square 14 moved toward square 2 along the pair’s best axis by the gap plus $10^{-30}$ | both refuse | both refuse: squares 2 and 14 overlap, gap $-10^{-30}$ |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | both refuse | both refuse: corners outside |
| `K4_duplicate_square` | the last square given the first square’s corners | both refuse | both refuse: squares 0 and 71 overlap |
| `K5_scale_1e-9` | every centre and the side multiplied by $1 - 10^{-9}$, each square kept an exact unit square | both refuse | both refuse: corners outside |
| `KS1_pair_contact` | the `K1` move by exactly the gap | both accept, least gap exactly 0 | both accept, least gap 0 |
| `KS1_pair_past_1e-60` | the `K1` move by the gap plus $10^{-60}$ | both refuse | both refuse: gap exactly $-10^{-60}$ |
| `KS2_box_at_extent` | side set to the greatest corner coordinate | both accept, least wall clearance exactly 0 | both accept, clearance 0 |
| `KS2_box_past_1e-60` | side set to the greatest corner coordinate less $10^{-60}$ | both refuse | both refuse: corners outside |

- `K0` shows that a refusal of the others comes from the perturbation and not from the
  rewriting.
- The packing already touches its walls, so `KS2_box_at_extent` is the subject itself.
- `K5` is refused exactly when the packing’s own uniform contraction margin is below
  $10^{-9}$ of its side; it is $6.3 \times 10^{-40}$ (F5).
- The third route refuses `KS1_pair_past_1e-60` with worst gap exactly $-10^{-60}$, the
  “damaged copy” check of the issue.

## Comparison With the Record on `main`

**The case record.** On `main` at `8df48af792`, `packing/frontier/n-072.md` holds 9 in
both upper lanes: the reported lane from `[Kingbird]` as a trivial grid, with witness
`W-known-best-n072`, and the verified lane from `E-basic-grid-upper`. Its
`conjectured_optimum` is `integer`, and its lower lanes stand at `8.83300629` (`T-440`).
**The register** holds no upper-bound entry scoped to 72, and **the intake record** no
earlier upper-bound report at 72. So 9 was the standing best at 72 before this pull
request, and $S$ is below it.

**The house witness** `packing/witnesses/known-best/n-072.yaml` (72 upright unit squares
at side 9, SHA-256 `dc6632d5fdb5d92283d658e0afd3fb68806012b66a3ff863d6ca71d6a07df83a`)
passes both routes, with 239 touching pairs
([`out/standing-comparison-n0072.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/standing-comparison-n0072.json)).
The exact gain is $9 - S = 4.371364199532035050006499483144445227 \times 10^{-4}$.

### Option D and Identity

`devtools.contraction_margin --n 72`, with both maintained exact routes on, shrank the
house witness until its squares first touch: $\lambda^* = 1$ and its margin is 0, since
its squares touch already.
The gain is $4.371 \times 10^{-4}$ and `within_margin` is `false`
([`out/contraction-n0072.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/contraction-n0072.json)).
So the new packing is not the standing one with padding removed.

`devtools.measure_identity --n 72` against the house witness
([`out/identity-n0072-grid.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/identity-n0072-grid.json)):

- No symmetry of the box pairs the two square for square.
- Under the best assignment 45 of the 72 squares move beyond 0.1, the largest by 1.2362.
- 33 squares of the new packing are turned: 32 by more than a degree, from 23.50 to
  29.59 degrees and all of one sign, and one by about $4.8 \times 10^{-4}$ degrees (its
  $t = -4.224 \times 10^{-6}$). 39 are exactly upright.

### Neighbouring Counts

On `main` the upper bound at 71 is `8.94407155757032` and at 73 is `9`. Neither is in
conflict with $S$ at 72, so adopting $S$ forces no change at a neighbouring count.

### The Open Question It Touches

[Q-013](../../../packing/frontier/open-questions.yaml) asks which $k \in \{4, 7, 8, 9\}$
have $s(k^2 - k) = k$, and on `main` names $s(72) < 9$ ($k = 9$) as “the leading packing
target on the upper side”.
Since $S < 9$, the packing settles $k = 9$ in the negative.
How the record words that is the import’s to write.

## Lineage Across Counts

The source says the 72 was “made by shrinking the packing of 90 squares by Joost de
Winter”, which is `T-338`, the house witness `W-known-best-n090` (side `9.994038766583`
at 12 places, SHA-256
`9e43dd12354e473719ed26f3053dab4eac48f4719a8a8800230767312d2d1937`).
`devtools.measure_identity` compares two packings of one count, and it refused the pair
(exit 2:
[`out/identity-n0072-T338.txt`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/identity-n0072-T338.txt)).
The cross-count programs of the 24 December review were run unchanged:
[`r1395_parent.py`](../../../packing/resources/web/de-winter-1395-review-2026-12-23/programs/r1395_parent.py)
(SHA-256 `821318f4…c3b9`) and
[`r1418_parent_tilted.py`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/programs/r1418_parent_tilted.py)
(`a7e8a282…beda`). They let each square of the 72 move by 0 or $0.9944759$ along each
axis, the difference of the two sides, under each of the box’s eight symmetries, and
match squares one to one at least total cost capped at 0.5. A tilted square counts as
found when its partner lies within 0.1 and within 5 degrees.
Everything in them is binary64, and they decide nothing.

| Packing measured inside `T-338`’s 90 | Best symmetry | Within 0.01 | Within 0.1 | Within 0.25 | Tilted found (of 32) | Of those, within 1 degree |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| The issue’s 72, a shift per square | `flip-x` | 38 | 64 | 72 | 27 | 4 |
| The issue’s 72, one shift for all squares | `flip-x` | 34 | 52 | 70 | 19 | 1 |
| Calibration: the integer grid of 72 in the same box | `identity` | 42 | 44 | 57 | — | — |

- **Under `flip-x`** the 72 lies mostly where the reflected 90 does: 64 of 72 squares
  within 0.1 of a distinct square of it, against 44 for the grid, and 27 of its 32
  tilted squares near a tilted square of the 90. No other symmetry finds more than 48
  squares within 0.1 or more than 13 tilted ones
  ([`out/lineage-n0072-in-T338.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/lineage-n0072-in-T338.json),
  [`out/lineage-tilted-n0072-in-T338.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/lineage-tilted-n0072-in-T338.json)).
- **The tilted squares turned.** 23 of the 27 found differ from their partners by
  between 1 and 5 degrees.
- **The measurement agrees with the source’s account** of a packing derived from the 90.
  Whether that makes the 72 a new arrangement, a refinement or something between is the
  owner’s question (Q2 below), and so is the credit it carries.

## Stated Credit, AI Statement and Licences

As written, and not checked against anything but the files named.

- **The issue’s credit line:** “**Credit name.** Ender Bailey using Claude Opus 5.6”.
- **The issue’s lineage:** “The packing was made by shrinking Joost de Winter’s packing
  of 90 squares (JoostdeWinter/square-packing, `n90`, MIT licence, copyright 2026 Joost
  de Winter). That one improves T-303 by jazivxt, which was built from a crop of de
  Winter’s packing of 157. Please keep this credit.”
- **The issue’s AI statement:** “Claude Opus 5.6 (Anthropic) did the search, the checks
  and this text, in a project of Ender Bailey.
  De Winter’s search for the 90 used GPT-6.1 Sol Max and Claude Fable 5.2.”
- **The README** says “Credit: Ender Bailey using Claude Opus 5.6”, gives the same
  lineage under its Credit section, and ends: “The programs, the searches and this text
  were made by Claude Opus 5.6 (Anthropic) in a project of Ender Bailey.”
- **The Lean comment** credits the definition of a packing to Michael Lingzhi Li (MIT)
  and says the proof “was written by Claude Opus 5.6 in a project of Ender Bailey”.
- **Licences:** the root `LICENSE` is the MIT licence, “Copyright (c) 2026 Ender
  Bailey”, 1,069 bytes.
  `LICENSE.de-Winter` is the MIT licence, “Copyright (c) 2026 Joost de Winter”, 1,072
  bytes, the same file (SHA-256 `324f918c…9c7a`) that the 23 December review pinned as
  `JoostdeWinter/square-packing`’s root licence.
  The README says it covers the parts adapted from de Winter’s work.
- **On the issue,** `JoostdeWinter` commented at 20:12:40Z that the packing of 90 “was
  useful for it” and that Claude Opus 5.6 “checked your coordinates for me with a
  separately written exact program”; `JoostdeWinter641` asked at 22:09:01Z that the
  issue be reopened.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2`, PyYAML’s parser, the JSON schema
  validator, `sqpack.verify`’s separating-axis test over all pairs, and
  `sqpack.witness`’s reading of corners and of centre and basis.
- **Route 2** trusts CPython’s `int` and `Fraction` and its own 670 lines, held by 13
  self-tests and here by 9 control documents.
  It shares no code with Route 1 or with the source, and on the pin form no input file.
- **What the two share:** the Python interpreter, this reviewer and, on the witness, the
  bytes of the source’s corner strings.
  The admitted copy was made with PyYAML, which Route 1 also uses; the pin form was made
  with `json` and `Fraction` only.
- **The lane’s own code:** the driver’s parser of the certificate (about 50 lines) and
  its two copies. None of it decides anything.
  Each copy is held to both routes and to the pin’s corners.
- **Confirmation wording:** the bound is independently re-implemented on Route 2 and
  reproduced with this repository’s verifier on Route 1. It is not reproduced with the
  producer’s programs, which were not run.

## Findings

Seventeen notes. F1 to F14 were frozen before this document was written; F15 to F17 come
from writing it and from the comparison with the import lane.
None is blocking.

- **F1 (note, number system):** rational throughout; centres and $t = \tan(\theta/2)$,
  so every square is exactly unit.
  Least common denominator $2.5 \times 10^{79}$, the side’s $10^{40}$.
- **F2 (note, encodings and custody):** the certificate and the witness hold the same 72
  squares with the same corners in file order and the same side.
  All ten retained files match the packet’s manifest.
- **F3 (note, the witness as submitted):** this repository’s loader refuses it for a
  missing `claim` block and for square id 0; its `softschema` names no schema.
  Route 2 reports the ids only.
  An admitted copy with those three things changed and every corner string unchanged
  passes both routes. The independent checker the issue names accepts the file as
  submitted. How an imported copy is admitted is the import’s to record (Q3).
- **F4 (note, the issue’s figures):** the exact side is the issue’s, `8.999562863581` is
  its exact 12-place ceiling, and the pair count is 2,556.
- **F5 (note, slack):** no touching pair; least gap $6.762 \times 10^{-41}$, between
  squares 2 and 14; 20 corner coordinates on a wall; own contraction margin
  $6.281 \times 10^{-40}$, with both maintained routes accepting the certificate and its
  contraction.
- **F6 (note, the standing record):** 9 in both upper lanes on `main`; the house witness
  passes both routes, with 239 touching pairs; no register entry or intake report at 72
  states an upper bound.
- **F7 (note, option D):** the grid’s margin is 0; `within_margin: false`.
- **F8 (note, identity against the grid):** no symmetry pairs the two; 45 squares move
  beyond 0.1; 32 squares tilted beyond a degree, one turned by under $10^{-3}$ degrees.
- **F9 (note, lineage):** against `T-338`’s 90 the maintained identity tool does not
  apply; the retained cross-count programs find 64 of 72 squares and 27 of 32 tilted
  ones under `flip-x`, against 44 and none for the grid.
  Kind not decided (Q2).
- **F10 (note, controls):** nine of nine documents behaved as planned on both routes,
  among them exact contact accepted and $10^{-60}$ past it refused, for a pair and for
  the box.
- **F11 (note, neighbours):** adopting $S$ moves neither 71 nor 73.
- **F12 (note, AI statements):** as quoted above.
  This review ran on Claude, as the producer and de Winter’s checker did by their
  statements.
- **F13 (note, not checked):** de Winter’s program, the author’s checker, the
  floating-point balance of contact forces and the Lean proof.
- **F14 (note, accounts):** `JoostdeWinter` and `JoostdeWinter641` both commented; the
  second only asked that the issue be reopened.
  Recorded, not decided (think-zp5u, think-9g32).
- **F15 (note, blindness):** two breaches before the first freeze.
  `tbd show think-ej2q` printed the import bead’s notes, which summarize the replay
  (both routes accept, 2,556 pairs, wall clearance 0, least gap about
  $6.76 \times 10^{-41}$); and a search for the `source` lines of the #1467 intake entry
  printed eight fragments of its other text.
  Every number in this review was computed by the frozen programs; what the breach could
  affect is the expectation the lane brought, not a receipt.
- **F16 (note, the Q-013 target):** $S < 9$ settles $k = 9$ of Q-013 in the negative.
- **F17 (note, the import lane’s wording):** the comparison below finds no disagreement
  on any number and three points of wording.

## Comparison With the Import Lane

Read after the findings were frozen: the packet’s
[README](../../../packing/resources/web/bailey-1467-n72-upper-2026-12-26/README.md),
`replay/r1467_replay.py`, `receipts/exact-replay.json`, the evidence entries
`E-bailey-1467-n72-report` and `E-bailey-1467-n72-exact-feasibility`, and the register
entry `T-532`.

**Where they agree, which is every number:** the side and the gain over 9, as the same
rationals; the 12-place ceiling; 2,556 pairs; least wall clearance 0 with 20 corner
coordinates on a wall; the least pair gap, as the same rational, between squares 2 and
14; Route 2’s counts on the pin (2,013, 386, 157, 85 and 458, with no disagreement); and
the source’s witness as retained accepted by the independent checker.
The import lane’s `receipts/n072.pin` and this lane’s pin, written by separate programs,
are byte-identical (SHA-256
`393f70e385d35796fe074e58c090cb4ee85badd7373e567e4e7ea34338469306`).

**Three points of wording, none a disagreement about the packing:**

1. **“33 of them tilted”** (the packet README and `T-532`’s claim).
   33 squares are turned; one of them by about $4.8 \times 10^{-4}$ degrees, so in
   `devtools.measure_identity`’s sense, beyond a degree, 32 are tilted.
2. **“The corner order differs”** (`same_corner_order: false` in the replay).
   The replay compares the witness with the corner lists of
   `evand_exact_certificates.corner_squares`. The witness lists each square’s corners in
   the order `r1318_exact.py` and `upper_bound_reports.pose_corners` write them, which
   is the order the `witness-corners` adapter requires.
   So that adapter’s refusal (`think-l4w2`) comes from the witness’s schema name, its
   missing `claim` block and its integer id 0, not from its corner order.
   `think-l4w2` names the first two; the third is new here, and the adapter’s `first_id`
   option does not cover it, since the schema refuses an integer id 0 before the adapter
   reads it.
3. **“the six maintained sharp controls … accept the certificate”** (`T-532`’s claim).
   Controls are refused or accepted by the routes; the evidence entry’s wording, eleven
   rows decided as expected, is the exact one.

The import lane’s sharp controls run at $10^{-30}$ past contact; this review’s `KS` rows
add $10^{-60}$, below the least gap.
Both lanes’ controls came out as planned.

## Significance

`T-532`’s draft rationale scores S3 and says the review lane may weigh S4 for a named
open question. On the anchors of
[epistemics.md](../../../epistemics.md#significance-and-novelty), S4 is “a reusable
technique, bound family, or resolved disputed value”.
This result is one count, its construction continues a known one, and it leaves $s(72)$
open between `8.83300629` and $S$. It does answer $k = 9$ of Q-013 and beats the case’s
conjectured integer optimum, but `T-303` did both at $k = 10$ and is scored S3, by a
rationale that says so.
The reviewer’s view is that S3 is consistent with `T-303`, the nearest entry.
`T-460`’s rationale names a refuted conjecture as a route to S4, which sits uneasily
with `T-303`; that tension is the owner’s to settle (Q5). The score is left as drafted.

## Open Questions for the Owner

This review decides none of these.

1. **Credit.** Whether the record credits “Ender Bailey using Claude Opus 5.6” as the
   issue asks, and how it carries the lineage the issue asks be kept: de Winter’s 90
   (`T-338`), jazivxt’s `T-303` and de Winter’s 157. The owner’s open questions on
   think-o9hf and think-yvvo raise the same kind of credit line for other issues.
2. **Kind.** Whether the 72 is a new arrangement or one derived from `T-338`’s 90. The
   measurement is under [Lineage Across Counts](#lineage-across-counts).
3. **The witness the import keeps.** Whether the record admits the source’s witness with
   a `claim` block added and its ids renumbered, as this review’s copy did, or asks the
   author for a file that loads (F3).
4. **The account.** Whether `JoostdeWinter641` is recorded as Joost de Winter
   (think-zp5u, think-9g32); here it only asked that the issue be reopened.
5. **Significance.** Whether answering one member of a named open question, here $k = 9$
   of Q-013, earns S4, given `T-303` at $k = 10$ and `T-460`’s rationale.

## What Was Not Checked

- No program of the source was opened or run: the author’s checker, `witness.py` and
  `packing_to_lean.py` are as the author states them.
- The Lean proof `Packings.N072.packs` was not built or reviewed (`think-u0z9`).
- De Winter’s separately written exact program was not seen; its result is as his
  comment states it.
- `T-338`’s 90 was read as the house witness; the 90 at `JoostdeWinter/square-packing`
  `n90` was not fetched, nor de Winter’s 157 or jazivxt’s `T-303`.
- No statement about optimality or local rigidity was reviewed; the issue makes none
  beyond the floating-point remark.
- The comparison is with `main` at `8df48af792`; a commit to the source after
  `50b18cdae2e1` or a comment on the issue after 02:41:05Z on 27 December is not
  covered.
- The lower lanes of 72 were not compared with $S$ beyond noting that $S$ lies above
  `8.83300629`.

## What I Ran

Everything ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`), with maintained
modules through
[`r1278_runmod.py`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/programs/r1278_runmod.py).
The lane used under a CPU-minute in all.

| Program or step | Output | Time |
| --- | --- | ---: |
| `v1467_run.py` (custody, the certificate read and written as a pin, Route 1 and Route 2 on every form, the two copies, the house witness, nine controls) | valid on both routes with exact agreement; nine of nine controls as expected; `ALL_OK True` | 6.5 s wall |
| `v1467_measure.sh`: `r1318_exact.py --selftest` | 13 of 13 | under 1 s |
| the same: `devtools.check_rational_witness_independent`, twice | `VERIFIED` on the file as submitted; `VERIFICATION FAILED` on the $10^{-60}$ pair control | 1 s |
| the same: `devtools.contraction_margin`, twice | `within_margin: false` against the grid; own margin $6.281 \times 10^{-40}$ | 5 s |
| the same: `devtools.measure_identity`, twice | against the grid; refused for `T-338`’s 90 (exit 2) | 2 s |
| the same: `r1395_parent.py` twice and `r1418_parent_tilted.py` | the lineage table above | 2 s |

## Relation to the Import

The review packet keeps this lane’s programs, receipts and frozen digests and none of
the source’s files, which the import packet already retains.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the copies the driver wrote (the pin, the admitted witness and the centre-basis witness)
are not kept; each is pinned by SHA-256 in
[`out/copies.json`](../../../packing/resources/web/bailey-1467-review-2026-12-27/out/copies.json)
and rebuilt by the driver.
On acceptance this review is cited by `T-532`’s `reviews`, and the register’s wording
that the review is pending is updated; nothing else in the register changes, and the
case record keeps the grid in its upper lanes until the adoption, the next slice of the
pass.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
