# Jiahao He’s Eight Derived Lower Bounds (#1116, 2026-11-28)

This provenance packet pins the source custody of
[jlevy/squares#1116](https://github.com/jlevy/squares/issues/1116)
(“Raised lower bound for 8 counts: n=110-112,122-126”), opened by Jiahao He (`Grotex`) on
`2026-11-28T23:42:24Z` (bead `think-2tyt`).

## What the Source Claims

Issue #1116 derives eight rational lower bounds for freely rotatable unit squares packed
in a square from two already-registered `V3/C3` lower bounds (`T-327` and `T-179`),
supplying no new geometric certificate:

1. **Monotonicity from `T-327` (`n = 110, 111, 112`):**
   $s(n) \ge 1700799526134255846599/159999384348528500000 = 10.6300379408297324\ldots$
   (truncated to 12 places: `10.630037940829`).
2. **One-layer L-extension contrapositive from `T-179` (`n = 122`):**
   $s(122) \ge 281/25 = 11.24$, from $s(122 + 2\cdot 11 + 1) = s(145) \le s(122) + 1$
   (valid unconditionally because $s(122) \ge \sqrt{122} > 11$) and `T-179`’s
   $s(145) \ge 306/25$.
3. **Monotonicity from `n = 122` / direct L-extension contrapositive (`n = 123, 124, 125, 126`):**
   $s(n) \ge 281/25 = 11.24$ (equivalently directly from `T-179` on
   $n + 23 \in \{146, 147, 148, 149\}$).

The register records these eight derived bounds together as [T-365](../../../frontier/RESULTS.md).

## Source Custody and Licence

Because neither issue #1116 nor its attachment `sm_lower_improvements.csv` declares a
licence, raw attachment bytes are **not** redistributed in Git.
[`acquisition/sources.json`](acquisition/sources.json) pins the exact digests verified on
2026-12-07:

- **Issue #1116 body** (`2026-11-28T23:42:24Z`, LF-delimited UTF-8):
  - Raw body (`1,482` bytes, no trailing newline): SHA-256
    `7bbf6773d457a1c505478f4df49fec3df37c77fadd43c4264ec2af5fc8fe1ee8`
  - Body plus single trailing LF (`1,483` bytes, as emitted by `jq -r .body` and recorded
    in `packing/campaign/result-requests.yaml`): SHA-256
    `5e3b8b2883644b78098df9998c88f90c5296053fa8c98ef845f2ffe114595d10`
- **Attachment `sm_lower_improvements.csv`**
  (`https://github.com/user-attachments/files/35559717/sm_lower_improvements.csv`,
  `last-modified: 2026-11-28T23:42:06Z`, `915` bytes, CRLF endings):
  - SHA-256: `178fd6166782be77c6ec2210d7debc60b50cdcdd38b92555f64207c2d2e78486`
  - Base64 MD5: `b5ehAFEjt6utPIHq/jE5wg==` (matched server `x-ms-blob-content-md5`)

## Credit and AI Assistance

The issue is authored by `Grotex` (Jiahao He), who states no AI assistance in the issue
body. Lineage is `builds-on-project`, deriving directly from `T-327` (Joost de Winter
after Hosono, Tokoharu, and Levy) and `T-179` (Hiroaki Hosono after Tokoharu and Levy).

## Review and Verification

The blind Stage 4 mathematical review of 2026-12-07,
[`review-2026-12-07-grotex-1116-derived-lower.md`](../../../../docs/project/reviews/review-2026-12-07-grotex-1116-derived-lower.md),
re-derived both theorems from first principles, verified the exact rational and algebraic
arithmetic, audited the full `n = 1..324` corpus closure, and refused `6/6` negative
controls with zero blocking or major findings (two minor findings F1–F2, five notes
F3–F7). The standalone standard-library verifier and complete receipt live in
[`../grotex-1116-review-2026-12-07/`](../grotex-1116-review-2026-12-07/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
