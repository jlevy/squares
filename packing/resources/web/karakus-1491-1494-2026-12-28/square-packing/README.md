# Square Packing

*Hakan Karakuş*

What is the smallest square that can hold a given number of unit squares? Each tile can move and rotate independently. Tiles may touch at their boundaries, but their interiors must be disjoint.

This repository collects my research on [square packing](docs/square-packing.md), from exact answers for individual tile counts to the behavior of large grids. I also study packings in higher dimensions and use sets of points to prove bounds on how many tiles can fit.

[Notation and terminology](docs/notation.md) · [Mathematical references by subject](docs/references.md) · [Related projects and contributors](docs/projects.md)

## Results

| Square packing | Main question |
| --- | --- |
| [Wasted space](docs/wasted-space.md) | How much area must remain uncovered in a square of a given side length? |
| [Grid deficiency](docs/grid-deficiency.md) | How many tiles must we remove from a full grid for the rest to fit in a smaller square? |
| [Adding squares to a grid](docs/adding-squares.md) | How much must the side length increase to fit one or more extra tiles? |
| [Orientations and tilt](docs/orientations.md) | How many angles does a tight packing need? How many tiles must tilt, and by how much? |
| [Covering measures](docs/covering-measures.md) | How many orientations must one list allow to keep fractional packing waste bounded across a range of boards? |
| [Finite square packings](docs/finite-square-packing.md) | What exact side lengths and bounds are known for specific tile counts? |
| [Göbel packings](docs/goebel-packings.md) | When can we improve on Göbel’s staircases and strips of tilted squares? |
| [Rectangle packing](docs/square-packing.md#narrow-rectangles) | How does the width of a narrow rectangle affect the height needed for a given number of tiles? |

| Other research areas | Main question |
| --- | --- |
| [Cube packing](docs/finite-cube-packing.md) | How many unit cubes fit in a larger cube? How does [wasted volume](docs/cubic-asymptotics.md) grow with its side length? |
| [Hypercube packing](docs/hypercube-packing.md) | Which packing bounds hold in every dimension, and how do they change as the dimension grows? |
| [Unavoidable sets](docs/unavoidable-sets.md) and [piercing](docs/piercing-density.md) | How few points can meet every possible tile in a box? How sparse can they be in the plane? |
| [Related problems](docs/related-problems.md) | How do sloping walls affect packing, and when can a packing be extended to a larger box? |

## Verify the proofs

The subject pages state the results and explain the main ideas. The [papers](papers/README.md) give detailed arguments, and the [Lean library](docs/lean.md) links to formal statements. The [verification guide](docs/verification.md) identifies which steps are proved in Lean, which use external computations or cited results, and which arguments are under review.

[Build and audit proofs](docs/verification.md#lean-proofs) · [Run external checks](docs/verification.md#external-computation) · [Regenerate certificates](verification/generators/README.md)

## Papers and citations

[Manuscripts and LaTeX sources](papers/README.md) · [BibTeX](papers/citations.bib) · [Software citation](CITATION.cff)

ChatGPT assisted in developing the mathematical arguments. Codex assisted with the Lean formalization.

## Licenses

The original Lean source, verification scripts and build configuration use the [Apache License 2.0](LICENSE).

Hakan Karakuş licenses the manuscripts in `papers/` and their included sources, this README, the original Markdown documents in `docs/`, `papers/` and `verification/`, and the original figures and animations under [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0).

<details>
<summary>Third-party sources, credits and licenses</summary>

- MIT notices accompany [Evan Daniel’s Lean proofs](vendor/evand/README.md) and [H. Hosono’s work on two hypercubes](verification/external/dimension-seven/Hosono-MIT-LICENSE).
- The [square certificate sources and notices](verification/external/square-packing/PROVENANCE.md) cover Hosono’s measures, Joost de Winter’s checker and constructions, and the Squares Project data.
- The [grid deficiency certificates](verification/external/grid-deficiency/README.md#sources-and-reconstruction) credit the original packings and the Squares Project atlas data under CC BY 4.0.
- The [Göbel packing credits](verification/external/goebel/README.md#sources-and-licenses) document the 688-square certificate, the adapted 972-square layout and 38 other comparison layouts under CC BY 4.0.
- The [six-deletion verifier](verification/external/six-deletions/README.md#sources-and-licenses) includes Poojan Vachharajani’s line data and de Winter’s finite certificates.
- The [seven-deletion checks](verification/external/seven-deletions/README.md#sources-and-licenses) adapt de Winter’s MIT-licensed verifier.
- The eight-deletion checks include [MIT notices for asa.jp and Joost de Winter](verification/external/eight-deletions/README.md#sources) and [credits for the selector fields derived from Vachharajani’s table](verification/external/eight-deletions/selectors/NOTICE).

</details>
