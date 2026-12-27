# Ender Bailey’s Packing of 72 Squares Below the Grid (Issue #1467)

Ender Bailey’s exact rational packing of 72 unit squares, 33 of them turned, 32 by more
than a degree and one by under 10^-3 degrees, from
[ender-bailey/square-packing-results](https://github.com/ender-bailey/square-packing-results/tree/50b18cdae2e1aac9221c0ec362d213eafeb172c5)
at commit `50b18cdae2e1aac9221c0ec362d213eafeb172c5` (26 December 2026, MIT licence),
reported in [jlevy/squares#1467](https://github.com/jlevy/squares/issues/1467) (import
bead `think-307l`, bibliography key `[Bailey issue 1467 n72 2026-12-26]`).

The issue claims
$s(72) \le 89995628635800467964949993500516855554773/10^{40} = 8.9995628635800467964949993500516855554773$,
which is 8.999562863581 at its 12-place ceiling and
$4.371364199532 \times 10^{-4}$ below the side 9 of the $9 \times 9$ grid, the case’s
best known packing when the issue was read.
The issue names commit `7780952924a2` (19:08:33Z) for the certificate.
`n072/` has the same Git blobs there, at the pinned commit and at the head when read,
`e4e32a3b5049`. The pinned commit adds `lean/`, the Lean statement of the bound that the
author’s comment 8105166119 reports.
The packet’s custody is in [acquisition/sources.json](acquisition/sources.json) and its
digests in [acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256).
No source program ran here, and the Lean project was not built.

## What Is Retained

| Path under `source/` | What it is | How it is held |
| --- | --- | --- |
| `LICENSE`, `LICENSE.de-Winter` | MIT, Ender Bailey; MIT, Joost de Winter, for the parts adapted from his work | retained |
| `README.md` | The source’s README at the pin, with its Credit section | retained |
| `n072/n072.cert.json` | The certificate: each square’s centre `x`, `y` and `t = tan(angle/2)`, rational strings, format `square-packing-certificate/1` | retained |
| `n072/n072_witness.yaml` | The same packing as a corners `Witness/v2` (ids 0 to 71, no `claim` block) | retained |
| `lean/N072.lean`, `lean/PackingCheck.lean` and the Lake files | The Lean statement `Packings.N072.packs` at side 8999562863581/10^12 and the checker it rests on | retained, not built |
| `n072/n072.svg`, `n072/witness.py`, `lean/packing_to_lean.py` | A picture and the author’s two programs | pinned by digest only |

## The Replay Here

[`replay/r1467_replay.py`](replay/r1467_replay.py) reads the two retained coordinate
files as data, under `python -I`, in about 8 seconds.
When the packet was written, `devtools.upper_bound_reports` had no adapter for the
certificate’s format, and its `witness-corners` adapter refused the source’s witness, so
the program calls the same maintained entry points that `certify` and `sharp-controls`
call (bead `think-307l` records the gap).
Since bead `think-l4w2`, [acquisition/report.json](acquisition/report.json) declares the
certificate to that module, which reads `source/n072/n072.cert.json` with its
`bailey-cert-json` adapter; its `sharp-controls --check` decides the retained sharp
controls again and finds them unchanged.
Its `certify` wrote the maintained three-job
[exact certification receipt](receipts/exact-certification.json.xz) on 27 December 2026,
and `check-claims --write` the frozen [claim record](acquisition/claims.json), so `check`,
`check-claims` and `register-plan` run on the packet as on any other.
The source’s witness is still read only by the packet program.

- **Both maintained exact routes**, `sqpack.witness.exact_verify` and
  `devtools.check_rational_witness_independent`, with GMP rationals, accept the
  certificate. Each decides all 2,556 pairs. They agree exactly on the least wall
  clearance, 0, and on the least pair gap, about $6.76 \times 10^{-41}$. They refuse a
  duplicated square and a square moved outside the container.
- **The maintained six sharp controls** (`devtools.upper_bound_sharp_controls`), at
  exact contact and $10^{-30}$ past it, all came out as expected on both routes:
  [receipts/sharp-controls.json](receipts/sharp-controls.json), in that module’s
  receipt format.
- **The source’s own witness**, as retained, is accepted by the independent route.
  Its side is the certificate’s, and its 72 squares are the certificate’s as sets of
  four corners. Its corner order is the pose order that `upper_bound_reports.pose_corners`
  and the #1318 clean-room verifier use, and differs from
  `evand_exact_certificates.corner_squares`’, which the receipt compares against.
- **The clean-room verifier of the #1318 review**,
  [`r1318_exact.py`](../de-winter-1318-review-2026-12-17/programs/r1318_exact.py) at its
  frozen SHA-256 `41bc8cff…5e03`, accepts the certificate written in its integer `pin`
  form ([receipts/n072.pin](receipts/n072.pin)). It uses only the standard library and
  shares no geometry with the two routes. Its two pair predicates agree on every pair,
  with no overlapping or touching pair, 20 corner contacts with a wall and a 12-place
  ceiling of 8.999562863581.

[receipts/exact-replay.json](receipts/exact-replay.json) holds every verdict, the
inputs’ SHA-256 digests and the measured times.
This is a replay of the certificate, not a review. It decides that these coordinates
are a packing at this side.
It does not decide novelty, optimality or the Lean proof.
The blind stage 4 review of 27 December 2026
([`review-2026-12-27-bailey-1467-n72-upper.md`](../../../../docs/project/reviews/review-2026-12-27-bailey-1467-n72-upper.md),
think-ej2q) accepted the certificate.

## Credit as the Source States It

The issue’s credit line is “Ender Bailey using Claude Opus 5.6”.
The README’s Credit section says that the packing of 72 was “made by shrinking the
packing of 90 squares by Joost de Winter (MIT licence, copyright 2026 Joost de Winter).
That packing improves one by jazivxt (T-303), which was built from a crop of de Winter’s
packing of 157.” It also says: “The programs, the searches and this text were made by
Claude Opus 5.6 (Anthropic) in a project of Ender Bailey.” The issue’s AI assistance
paragraph reads: “Claude Opus 5.6 (Anthropic) did the search, the checks and this text,
in a project of Ender Bailey. De Winter’s search for the 90 used GPT-6.1 Sol Max and
Claude Fable 5.2.” It asks: “Please keep this credit.” It claims an upper bound and “not
a claim that the packing is optimal”, and says a floating-point balance of contact
forces “suggests that this arrangement cannot shrink to first order”.
The Lean statement uses Michael Lingzhi Li’s `Sq26.Packs` definition (MIT), from
`MichaelLLi/packing-26-unit-squares` at `eb9815785e40`, which the Lake files fetch.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
