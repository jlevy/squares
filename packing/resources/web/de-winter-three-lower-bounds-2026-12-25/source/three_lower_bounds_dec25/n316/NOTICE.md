# Sources, licenses and modifications

This is a new certificate for a rational board with 316 tiles. The search, modifications, replay and note were produced with OpenAI ChatGPT and Codex. No endorsement by the cited authors is implied.

## Direct source

Hakan Karakuş, [Square Packing](https://github.com/Hakkush-07/square-packing/tree/182e923753df4b49286f67a5726b23400e8812ce/verification/external/eight-deletions), revision 182e923753df4b49286f67a5726b23400e8812ce, directory verification/external/eight-deletions. See [issue 1424](https://github.com/jlevy/squares/issues/1424).

- The numerical starting point was cover_k19.txt, SHA-256 f2fd1c1bed682773db83b279fa4e107ca5d8b8949c2ce12384c2b5df85cabf58. This package includes a reoptimized certificate with a different board, spacing, multiplicities and weights.
- The files src/cover.h, src/verify.c, src/probe.c and parts of audit.py are modified from the corresponding code at that revision. See licenses/LICENSE for Apache License 2.0. The direct changes include rational spacing and mass, new cell widths, prefix and chord evaluation, the upright test, full-board arithmetic, diagnostics and failure handling. The prior paired rule is absent. The guided reader and Python launcher were written for this package.
- The geometric discussion draws on Karakuş’s [verification note](https://github.com/Hakkush-07/square-packing/blob/182e923753df4b49286f67a5726b23400e8812ce/verification/external/eight-deletions/PROOF.md). Adapted exposition includes new board parameters, the strict open-interior argument, a direct chord bound, new rounding estimates, new results and the search history. The exposition is provided under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with the text in licenses/LICENSE-CC-BY-4.0.

## Predecessors

- Poojan Vachharajani, [square-packing-proofs v1.0.0](https://doi.org/10.5281/zenodo.25241146) for the area and line approach.
- asa.jp, [squares-k2-minus-8](https://github.com/asa20261224/squares-k2-minus-8/tree/c393827610a703c1f017c534c4a9905e49971070), commit c393827610a703c1f017c534c4a9905e49971070. Original finite covering checker, analytic estimates and integer enclosures. See licenses/asa-MIT.txt.
- Joost de Winter, [side-22 implementation](https://github.com/JoostdeWinter/square-packing/tree/97b89e9a519832ac046898290b77a35e8565c92a/s476_proof), commit 97b89e9a519832ac046898290b77a35e8565c92a. Integrated crossing bound, faster traversal and verifier design. See licenses/Joost-MIT.txt.
- An earlier comparison value is [SquareMath case 316](https://squaremath.org/cases/316.html), T-457, Joost de Winter after Karakuş and Hosono, [issue 1351](https://github.com/jlevy/squares/issues/1351). The cited table used 17.975 as its lower endpoint. This package compares the new bound with our prior local certificate, 17.993408203125.

This archive contains a replayable certificate. Its verification does not require the upstream repositories, a network connection or floating-point optimization.
