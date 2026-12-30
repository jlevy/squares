# Square Packing

*Hakan Karakuş*

What is the smallest square that can hold a given number of unit squares? Each tile can move and rotate independently. Tiles may touch at their boundaries, but their interiors must be disjoint.

My research on square packing includes sharp asymptotic formulas for wasted space, the minimum side length and the number of tiles we must remove to shrink a grid. I also study how these quantities change when we limit the number of tile orientations. For finite packings, I give exact answers for specific tile counts, general bounds and improvements to classical constructions. Many proofs are formalized in [Lean](docs/lean.md).

[Notation and terminology](docs/notation.md) · [Mathematical references by subject](docs/references.md) · [Related projects and contributors](docs/projects.md)

## Results

**[Overview of the main square packing theorems](docs/square-packing.md#theorems)**

Write $s(n)$ for the least side holding $n$ tiles, $P(x)$ for the most tiles that fit at side $x$, and $P(k^-)$ for the most that fit strictly below side $k$.

| Square packing | Figure | Main question |
| --- | :---: | --- |
| [Wasted space](docs/wasted-space.md) | <a href="docs/wasted-space.md"><img src="docs/assets/subjects/wasted-space.svg" alt="Hatching marks the gaps between five squares."></a> | How much area must remain empty in a square of side $x$?<br>$W(x)$ = $x^2-P(x)$ |
| [Grid deficiency](docs/grid-deficiency.md) | <a href="docs/grid-deficiency.md"><img src="docs/assets/subjects/grid-deficiency.svg" alt="Remove four tiles and turn the center tile to shrink the grid."></a> | How many tiles must we remove from a $k\times k$ grid to fit the rest in a smaller square?<br>$D(k)$ = $k^2-P(k^-)$ |
| [Adding squares to a grid](docs/adding-squares.md) | <a href="docs/adding-squares.md"><img src="docs/assets/subjects/adding-squares.svg" alt="Enlarge a two-by-two grid to fit a fifth square."></a> | How much must the side grow beyond $k$ to fit one more tile?<br>$\delta_k$ = $s(k^2+1)-k$ |
| [Orientations and tilt](docs/orientations.md) | <a href="docs/orientations.md"><img src="docs/assets/subjects/orientations.svg" alt="Three orientations on the left and four on the right, colored by angle."></a> | How many angles does an optimal packing need? How many tiles must tilt, and by how much? |
| [Covering measures](docs/covering-measures.md) | <a href="docs/covering-measures.md"><img src="docs/assets/subjects/covering-measures.svg" alt="Weighted vertical lines give an upright and a tilted square the same mass."></a> | How long must one list of angles be to keep fractional packing waste bounded for all sides up to $N$? |
| [Finite square packings](docs/finite-square-packing.md) | <a href="docs/finite-square-packing.md"><img src="docs/assets/subjects/finite-square-packings.svg" alt="Walter Trump’s eleven-square packing with the side length marked."></a> | For which tile counts $n$ do we know $s(n)$ exactly? What bounds hold for the rest? |
| [Göbel packings](docs/goebel-packings.md) | <a href="docs/goebel-packings.md"><img src="docs/assets/subjects/goebel-packings.svg" alt="Four staircases surround a block of sixteen diamonds."></a> | Which of Göbel’s staircases and strips can we repack in a smaller square? |
| [Rectangle packing](docs/square-packing.md#narrow-rectangles) | <a href="docs/square-packing.md#narrow-rectangles"><img src="docs/assets/subjects/rectangle-packing.svg" alt="Five diamonds alternate between the walls of a narrow strip with upright ends."></a> | For $n$ tiles, how does a rectangle’s width $1\le W<2$ determine its minimum height $H_n(W)$? |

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
