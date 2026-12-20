# Stage 4 Review Packet: Joost de Winter’s Fast Alternative Verification of `T-180` (#1350)

First-party review receipts for
[jlevy/squares#1350](https://github.com/jlevy/squares/issues/1350)
(Joost de Winter, pointing to
[wand125/square-packing#23](https://github.com/wand125/square-packing/issues/23)),
pinning attachment `T180-alternative-verification.zip` (1,732,837 bytes, 173 extracted
files under `T180-AI-handoff/`, SHA-256
`d9d0a17071244d6ed8869789f666dce608a12f8b55401020df0eec5de91cdea4`, all three internal
`SHA256SUMS` manifests verified: 172/172 root, 80/80 in `T180-fast-verification-v2`,
87/87 in `T180-review-edition`; MIT licence for Joost de Winter’s files stated in issue
`#1350`, MIT licence for Hiroaki Hosono’s retained `right/` files).
All 34 `right/fam/family_1..34.json` files, `right/intervals.json`, `right/replay.json`,
`right/validate_family.py`, `right/LICENSE`, and `HOSONO_SPEC.md` match our retained
`T-180` packets byte for byte.
Zero third-party bytes are retained in Git under OR-18.

- **Stage 4 review:** [review-2026-12-20-de-winter-1350-t180-fast-verification.md](../../../../docs/project/reviews/review-2026-12-20-de-winter-1350-t180-fast-verification.md)
- **Register entries:** `T-180` (promoted from `V0/C1` to `V3/C3`, `S4`, keeping Hiroaki Hosono’s theorem credit, `shared-components` naming `validate_family.py`, `third_party_replayed`, with full local replay across all four `run.sh` modes on macOS arm64 / Apple clang 21.0.0 + Homebrew GMP 6.3.0: `fast` 138.958 s wall / 0.1085 CPU-h, `review` UBSan 920.015 s wall / 1.5134 CPU-h with 0 UBSan trips, 47/47 exact hash and counter parity vs Linux/GCC 14.2, and byte-identical `vertices.csv` across all 5,218,494 mass-test candidates; 19/19 built-in controls plus 9/9 independent reviewer controls and mutants rejected) and companion `T-456` (`kind: audit`, `V3/C3`, `S3`, crediting Joost de Winter for the fast finite-contact + Bernstein alternative verification package covering all 136 `(family, region)` records / 187,183,108 original leaves).
- **Receipts (`out/`):** `SUMMARY.json`, `custody.json`, `replay_receipts.json`, `mutants_receipt.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
