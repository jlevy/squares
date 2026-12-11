# Clean-Room Review Packet: Joost de Winter’s Degree-480 Exact Side for $n = 227$ (#1127 Follow-Up)

This packet retains the frozen clean-room verification programs (Python 3.14 scripts
stored as `.py.txt` to preserve exact Stage 4 SHA-256 digests unchanged) and JSON
receipts supporting the 8 December 2026 blind Stage 4 mathematical review
([`review-2026-12-08-de-winter-1127-n227-exact-poly.md`](../../../../docs/project/reviews/review-2026-12-08-de-winter-1127-n227-exact-poly.md))
of Joost de Winter’s follow-up comment
[#7530091215](https://github.com/jlevy/squares/issues/1127#issuecomment-7530091215) on
closed GitHub issue [#1127](https://github.com/jlevy/squares/issues/1127) ($n = 227$,
`T-225`), registered as `T-378` (`exact-side`, `V3/C3`, `S3`).

## Pinned Upstream Input (Not Committed Under OR-18)

The upstream ZIP archive (193,286 bytes compressed / 541,183 bytes unpacked across 21
files) is pinned by commit and SHA-256 in
[de-winter-n227-exact-poly-2026-12-08](../de-winter-n227-exact-poly-2026-12-08/README.md)
rather than committed into Git under `OR-18`:

| Archive | Upstream commit (`JoostdeWinter/square-packing`) | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `attachments/exact-227-polynomial.zip` | `ea30ecbcba55d850a79e73ada272201b958922dc` | 193,286 | `cb1b45685b2be1baaa7646089b7857b5d639ee928acacb8cc532577135145100` |

## Programs and Receipts

`verify_1127_n227_cleanroom.py.txt` was designed, written, and executed to exit code 0
solely from the archive `README.md`, raw JSON schemas, and mathematical definitions
before reading any producer Python script, `replay.log`, or registered case file, with
zero `python-flint`, zero imports from `sqpack` or `devtools`, and zero Monte Carlo
steps. All **6/6 self-tests** passed and all **12/12 sharp negative controls** were
rejected.

| Leg | Frozen clean-room program (SHA-256) | Receipt (SHA-256) | Scope decided | Wall time |
| --- | --- | --- | --- | ---: |
| Clean-room | [`programs/verify_1127_n227_cleanroom.py.txt`](programs/verify_1127_n227_cleanroom.py.txt) (`8ffa9a9f…`) | [`out/cleanroom-1127-n227-receipt.json`](out/cleanroom-1127-n227-receipt.json) (`40301b7c…`) | 6/6 self-tests; $P_W, P_y$ primitive deg 480 (616 and 197 digits); exact global isolation of all 50 real roots of $P_W$ (33rd in $(249/16, 997/64)$); $S_{480}$ proved on author (`1009, 1013, 1019, 1031, 1303`) and 4 fresh primes (`2027, 2069, 2081, 2089`, 293-cycle at `2089`); 260-dps Krawczyk uniqueness (radius $4.02 \times 10^{-186}$); zero-tolerance geometry over 908 walls (57 exact contacts, 0 fail) and 25,651 pairs (671 zero + 2 ideal, 0 fail); exact $z$-elimination; deterministic 43-prime NTT/CRT $\operatorname{Res}_x(T, H)$ (deg 1,596, 1,686-bit height) and exact cofactor $Q_y$ nonvanishing ($\ge 2.21 \times 10^{102}$); exact side bridge $P_y \mid G$; Sylvester rank-40 / nullity-1 field equality $\mathbb{Q}(x^*, y^*, z^*) = \mathbb{Q}(W^*)$ at `(1013, 762)` and fresh `(2003, 1808)`; 12/12 sharp negative controls rejected | 796.1 s |
| Post-freeze | [`programs/compare_1127_n227_t225.py.txt`](programs/compare_1127_n227_t225.py.txt) (`b7e56742…`) | [`out/comparison-1127-n227-t225-receipt.json`](out/comparison-1127-n227-t225-receipt.json) (`e77e4866…`) | Byte-for-byte `T-225` witness SHA-256 match (`d4d26167…`); 1:1 identity $D_4$ pose match across all 227 squares (non-free max move $3.08 \times 10^{-18}$, turn $3.87 \times 10^{-34\,\circ}$; two rational rattlers at 0-based indices 57, 71); raw gap $1.5564 \times 10^{-19}$; exact rational contraction to first contact at witness IDs `(170, 181)` (tight gap $1.4335 \times 10^{-34}$) | 0.64 s |

## Replay

Extract `attachments/exact-227-polynomial.zip` from
`JoostdeWinter/square-packing@ea30ecbc`, copy each `programs/*.py.txt` to `.py`, and run
under Python 3.14.7 (`packing/.venv/bin/python3`) with `gmpy2`, `mpmath`, `numpy`,
`sympy`, and `pyyaml` installed (adjusting the archive/output paths if replaying outside
the review scratch directory).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
