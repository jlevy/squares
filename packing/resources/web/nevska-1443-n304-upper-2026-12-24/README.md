# Nevska’s (Jeoffrey Dewever’s) 304-Square Exact Rational Packing (Issue #1443)

Exact rational `Witness/v2` center-basis certificate for $n = 304$ from
`Nevska-Seven-Refined.zip` (GitHub attachment
[36821104](https://github.com/user-attachments/files/36821104/Nevska-Seven-Refined.zip),
upstream Kaggle dataset `nevska/squares-in-squares-explorer-files` v22, CC BY 4.0 /
Apache-2.0), submitted in
[jlevy/squares#1443](https://github.com/jlevy/squares/issues/1443) by Joost de Winter
and independently verified in the blind Stage 4
[review](../../../../docs/project/reviews/review-2026-12-27-upper-bounds-1443-to-1474.md)
([review packet](../upper-bounds-1443-1474-review-2026-12-27/README.md), including
Option D receipt `option-d-n304.json`).

Under [OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob),
no third-party source file is copied into Git: the
[acquisition record](acquisition/sources.json) pins the upstream archive and both
`n304` members (`witnesses/n304.yaml` and `certificates/n304.pin`) by byte length and
SHA-256, and this packet retains only the first-party derived `Witness/v2` fact
(`facts/n-304.yaml.gz`), the maintained three-job GMP
[exact certification receipt](receipts/native-exact-gmp.json.xz), and its
[backend execution record](receipts/native-exact-gmp-execution.json).

The certificate proves
$s(304) \le 17918005472825851901037404909740017218454391992834236051331483/10^{60}$
(16-place ceiling `17.9180054728258520`, 12-place ceiling `17.918005472826`),
$2.938621 \times 10^{-3}$ below standing house `T-369`. Because the coordinates have
60-digit rational denominators, exact native verification selects `rational_backend="gmp"`
(`gmpy2 2.3.1`), while Route 2 independently confirmed exact feasibility in
`r1318_exact.py`. No source program ran here.

## Compressed Files

| Stored file | Origin | Git blob of decompressed source | SHA-256 of decompressed source |
| --- | --- | --- | --- |
| `facts/n-304.yaml.gz` | receipt | `1bf220f6d54ce49a81b9fed2fc6dc311df6352bb` | `26ce9b3c555607d8435b941416dcf54ae0ed4134ce5fe1af8afb36f47a3cbb1e` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
