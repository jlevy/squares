# Sources, licences and changes

**316.** The folder [n316](n316/) is a separate package. Its [NOTICE.md](n316/NOTICE.md) names every source.

**281 and 315.** The programs in [verifier](verifier/) and `verify_all.py` are changed copies of the programs in `n316`. The changes allow odd boards, other counts and other spacings. The tables of weights are new. They share these sources with `n316`:

- Hakan Karakuş, [square-packing](https://github.com/Hakkush-07/square-packing/tree/182e923753df4b49286f67a5726b23400e8812ce/verification/external/eight-deletions), directory `verification/external/eight-deletions` (issue 1424). Code: Apache License 2.0. Text: CC BY 4.0.
- asa.jp, [squares-k2-minus-8](https://github.com/asa20261224/squares-k2-minus-8/tree/c393827610a703c1f017c534c4a9905e49971070) (issue 1399): the original checker and its estimates. Copyright (c) 2026 asa.jp, MIT licence.
- Joost de Winter, [s476_proof](https://github.com/JoostdeWinter/square-packing/tree/97b89e9a519832ac046898290b77a35e8565c92a/s476_proof) (issue 1416): the crossing bound and the faster traversal. MIT licence.
- Poojan Vachharajani, [square-packing-proofs](https://doi.org/10.5281/zenodo.25241146): the method of area and line weights.

The licence texts are in [n316/licenses](n316/licenses/) and apply to the programs in both places.
