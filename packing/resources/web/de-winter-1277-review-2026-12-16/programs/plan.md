# Plan of Blind Stage 4 Review Lane `r1277` (Frozen Before the Source Was Cloned)

Written 2026-12-16 UTC from the text of issue 1277 (`programs/issue-1277.json`), this
repository at `main` `22987ee03e`, and the `Witness/v2` schema.
Nothing of `JoostdeWinter/square-packing` had been cloned or read when this was frozen.

## The Claim

Six upper bounds, each the side of a `Witness/v2` packing of `n` unit squares, rounded
up at 12 places: 127 at `11.798204264379`, 232 at `15.758852775263`, 271 at
`16.945502780446`, 304 at `17.920671785176`, 306 at `17.962897893543`, and 308 at
`17.993248956824`. The issue adds that each side beats the previous packing contracted
uniformly to first contact, and states a derivation and credits for each count.

## What Decides Each Bound

A bound `s(n) <= S` holds if the file states exactly `n` squares, each an exact unit
square, each inside the closed box `[0, S]^2`, with pairwise disjoint interiors.
Two routes decide that in exact rational arithmetic, and both must accept:

1. this repository's maintained verifier, `sqpack.witness.exact_verify` on the GMP
   backend, after `load_witness` validates the schema;
2. `programs/r1277_exact.py`, written for this review from the schema alone, which
   shares no code with `sqpack`, with the earlier review programs, or with the source.

## What Is Measured Beside the Bound

- The exact side against the register: the `verified_upper_bound` of each frontier case
  and the side of each standing house witness, compared as exact rationals.
- `devtools.contraction_margin` of each standing house against the new file, which is
  the owner's option D test (think-b0w5). It bears on the issue's first-contact sentence
  only as far as whether the gain is real.
- `devtools.measure_identity` of each new file against the standing house, for the facts
  about novelty. At 306, where the claimed gain is about `6.7e-8`, the exact margin, the
  house's contraction margin and the identity measurement are all reported.

## Order

1. Freeze this plan, the controls plan and the issue text; push.
2. Write and self-test `r1277_exact.py` on synthetic input; freeze; push.
3. Clone the source with `--no-checkout` into an empty directory, pin the full commit
   id, extract the six witness files with `git show` into a second empty directory.
4. Run both routes and the controls of `controls-plan.json`; run the two measurements.
5. Read the source's `verify.py`, `methods/` and licence as data. Nothing of the source
   is run.
6. Freeze the findings, then write the review.

## Not Decided Here

Credit, whether a licence is acceptable, significance scores as registered, and
registration are the owner's and the import lane's. This lane records the facts.
