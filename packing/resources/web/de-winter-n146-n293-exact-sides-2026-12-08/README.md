# Joost de Winter’s Exact Minimal Side Polynomials for $n = 146$ and $n = 293$ at ea30ecbc

This packet pins
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/ea30ecbcba55d850a79e73ada272201b958922dc)
at `ea30ecbcba55d850a79e73ada272201b958922dc` (committed 2026-12-08T20:20:11Z, “Add
exact side certificates for 146, 227 and 293”), which issue
[#1163](https://github.com/jlevy/squares/issues/1163) names.
It was retrieved on 9 December 2026 at 01:03 UTC.

## What the Source Claims

- Exact irreducible minimal side polynomials over $\mathbb{Q}$, full symmetric Galois
  groups $S_d$, coordinate-field reconstructions, and global contact-family obstructions
  for two standing open-case record packings contributed by Evan Daniel:
  - $n = 146$ (`T-187`, `W-known-best-n146`): primitive irreducible degree-2,128 minimal
    side polynomial $P_{146}(W)$ (height 2,489 digits, root #35 of 56 real roots,
    $12.583782190151860342166670775175\ldots$, $1.25837821901707 \times 10^{-19}$ below
    `T-187`’s rational house side), Galois group $S_{2128}$, exact coordinate field
    $\mathbb{Q}(W)$ for all 146 squares, and global 35-tile / 24-contact obstruction.
  - $n = 293$ (`T-271`, `W-known-best-n293`): primitive irreducible degree-2,717 minimal
    side polynomial $P_{293}(S)$ (height 3,901 digits,
    $17.623065212060701770457333594948\ldots$, $1.76230652121027 \times 10^{-19}$ below
    `T-271`’s rational house side), Galois group $S_{2717}$, exact coordinate field
    $\mathbb{Q}(S)$ for all 293 squares, infeasibility of all 3 non-physical real
    conjugates in $(3/16, 3/8)$, and global fold obstruction on two disjoint 20-tile /
    18-contact sets.
- Neither certificate claims a new packing layout or unrestricted global optimality.
- **Scope exclusions (review F-3):** `exact-293.zip` also bundles an unrequested
  `n293-local/` unrestricted local-minimality directory, which is not verified or
  registered under #1163; the `V3/C3` registration covers the exact sides, minimal
  polynomials, Galois groups, coordinate fields, exact packing attainment, $n = 293$
  real conjugates, and global contact-equality obstructions (with competing-axis
  blocking and positive dual stresses checked pointwise at the stationary endpoints
  rather than uniformly across declared open-contact neighborhood boxes).

The record registers them as the exact-side entries
[T-376 and T-377](../../../frontier/RESULTS.md) (`V3`/`C3`, `S3`).

## Credit and AI Assistance

Layout and numerical endpoint credits stay as registered: Evan Daniel for both `T-187`
($n = 146$) and `T-271` ($n = 293$, noting Chris Deotte’s multi-gadget method).
Joost de Winter is credited for the exact minimal polynomials, $S_{2128}$ and $S_{2717}$
Galois proofs, coordinate-field characterizations, real-conjugate exclusions, and global
contact-family obstructions.
Issue #1163 credits OpenAI GPT 6.2 (inner READMEs name OpenAI Codex, and commit
`ea30ecbc` carries `Co-Authored-By: Claude Opus 5.5`; review F-5).

## Licence

MIT, copyright (c) 2026 Joost de Winter (root `LICENSE` retained).
Both pinned archives preserve `Evan-Daniel-licence.txt` (MIT) beside the source geometry
files; neither ZIP bundles an inner copy of de Winter’s own MIT `LICENSE` (review F-4).

## Retained Here

Three small root metadata files (`LICENSE`, `attachments/README.md`,
`attachments/SHA256SUMS`, 3,766 bytes total) are retained under [source/](source/), and
both bulk ZIP archives are pinned by commit and SHA-256 only under `OR-18` (total
11,331,760 bytes / 10.81 MiB compressed, ~13.1 MB unpacked):

- `attachments/exact-146.zip`: 6,049,573 bytes, SHA-256
  `99ceb1fd81f842cd3e59fe9c3c8f4bc2c3ec13350c40a354c98da32b10051878`
- `attachments/exact-293.zip`: 5,282,187 bytes, SHA-256
  `dab6c8098e630c8d0d0387a6ac6d34b0ef419028a62ec92d19f80e5d35122d07`

Provenance note (review F-2): commit `ea30ecbc` did not append the new ZIPs to
repository-level `attachments/SHA256SUMS` or `attachments/README.md`, and inside
`exact-293.zip`, `n293/degree-293/SHA256SUMS` mismatches `quick.py` and `side.py` while
all mathematical data files and `verify.py` match (8/10 OK; `n146/SHA256SUMS` is 50/50
OK).

## Review and Replay

The blind Stage 4 review of 8 December 2026,
[review-2026-12-08-de-winter-1163-n146-n293.md](../../../../docs/project/reviews/review-2026-12-08-de-winter-1163-n146-n293.md),
independently and deterministically verified every load-bearing step clean-room with
zero `python-flint`, zero producer code, and zero Monte Carlo steps (1,619.26 s wall,
22/22 sharp negative controls rejected).
Frozen clean-room programs and the unified receipt are kept in
[de-winter-1163-review-2026-12-08](../de-winter-1163-review-2026-12-08/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
