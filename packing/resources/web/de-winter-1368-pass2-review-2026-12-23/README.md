# Stage 4 Pass-2 Review Packet: Joost de Winter’s Candidate Proof of $s(30) = 6$ (#1368)

First-party Pass-2 distinct-family (Gemini) audit and full local replay receipts for
[jlevy/squares#1368](https://github.com/jlevy/squares/issues/1368)
(Joost de Winter after `wlo2`, Mira Cult, and Bentz), pinning `s30_proof/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/1f416463539f3f92fbbd0c2ed602846517ac54ee/s30_proof)
at commit `1f416463539f3f92fbbd0c2ed602846517ac54ee` (folder tree
`f4324268aa2bef0a29e88869c65596ef1f174465`, 117 files, 2,865,296 bytes, MIT licence),
complementing Pass-1 receipts in
[web/de-winter-1368-review-2026-12-23/](../de-winter-1368-review-2026-12-23/README.md).
Zero third-party source or witness bytes are retained in Git under OR-18.

- **Stage 4 Pass-2 review:** [review-2026-12-23-de-winter-1368-s30-pass2-audit.md](../../../../docs/project/reviews/review-2026-12-23-de-winter-1368-s30-pass2-audit.md)
- **Register entry:** `T-464` (`kind: optimality`, `V3/C2`, `S5`, crediting Joost de Winter after `wlo2`, Mira Cult, and Bentz, MIT licence): full 2,751/2,751-class local replay (`5,412.1 s` wall, `5.2029` search CPU-h, `1,360,510` nodes, `5,470,722` terminals, `0` wall margin, exact canonical deterministic SHA-256 `b392db01f90582a61799a3556fabb9be1d7068a13606ec48d47d035385f3122e`), distinct-family line-by-line audit of the Group-Width Lemma (`Rays.md`, `SharpRays.md` §1, `Moving.md`, `ProofNinth.md`, `RankSpan.md`) and all 13 C++ search rules (`0` defects), strict fatal UBSan across `moving.cpp` (1,666/1,666 cases) and 13 solver classes covering all 11 active modes (`0` UBSan trips), and `8/8` negative mutant controls passed. Registered at `V3/C2` (`proof-audited` for the prose Group-Width Lemma; keeps `n = 30` open on the verified `C3` lane).
- **Receipts (`out/`):** `SUMMARY.json`, `replay_2751_receipt.json`, `ubsan_receipt.json`, `mutants_receipt.json`, `lemma_audit.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
