# Migration and statement correspondence

## Sources

The reference is the public review release at commit `480092bf18b1402d94a22acd4227b9b73b6828fb`. It pins Lean 4.24.0 and Mathlib `f897ebcf72cd16f89ab4577d0c826cd14afaafc7`. The new project contains its substantive proof development. Each imported proof file was extracted from that immutable Git object. [Reference release](https://github.com/ArabesE/unit-square-packing-review/tree/480092bf18b1402d94a22acd4227b9b73b6828fb) · [Original geometric semantics](https://github.com/ArabesE/unit-square-packing-review/blob/480092bf18b1402d94a22acd4227b9b73b6828fb/audit/phase-iii-independent/lean/Semantics.lean)

| Source in the reference | File here | Role |
| --- | --- | --- |
| `formalization/PhaseIII.lean` and `formalization/PhaseIII/*.lean` | `PhaseIII.lean` and `PhaseIII/*.lean` | Main geometric, Fourier and real-analysis argument and consequences |
| `audit/phase-ii/lean/Audit.lean` | `Audit.lean` | Packing data, integral identities and auxiliary estimates |
| `audit/phase-iii-independent/lean/Semantics.lean` | `Semantics.lean` | Arbitrary real rotations, topological interior, area of the actual void, finiteness of admissible families |
| New | `Challenge.lean` and `Solution.lean` | Public statement, proof adapter, and equality of optimal-waste quantities |

The selected Lean 4.35.0 binary release has Lean commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`. The canonical Mathlib tag `v4.35.0` resolves to `56a005855ea17e0b0958f73ec801ae140b0a1679` and pins the same Lean toolchain. The Lake manifest records every transitive Git revision. The official starter's release candidate illustrates the layout. Palomar's machine-readable minimum at the verifier revision is `v4.35.0-rc2`. [Minimum](https://github.com/PalomarRegistry/PalomarSubmission/blob/351a8fde2398f75215fc3e4ada37061d0ef4f151/toolchains.json) · [Mathlib release](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679)

## Edits to inherited proofs

All 69 inherited files received the new module header, public import declarations and an exposed public section. This preserves access to definitions used by other modules. The relative source moves put every local dependency inside the new project. For 45 files those mechanical edits are the entire change. The remaining 24 have small source-compatibility edits. The [exact proof-body diff](evidence/proof-migration.diff) is against the reference after applying those uniform header edits. Its omission of a file means its normalized bytes matched.

- Measure lemmas changed names or namespaces. The port uses `setIntegral_sdiff`, `probReal_univ` and the eventual equality of finite unions of sets. The finite-union lemma applies to an existing `Fin n` index inside the area accounting. The arbitrary-family theorem still proves finiteness from geometry.
- Several rewrites now require explicit integrands, function composition, local definitions, continuous-linear-map extensionality or pointwise operations. Closed arithmetic side goals required removing surplus tactic steps. Inequalities formerly using a one-sided addition lemma now specify the unchanged summand.
- The dominated derivative theorem now accepts a neighborhood of the differentiation point. The estimates already held at every real argument, so the port supplies the whole real line.
- The three Fourier modes have an explicit finite enumeration and a three-case completeness proof. The mode constructors and all measurement formulas retain their original values.
- The geometric lower-bound theorem, exponent balance, and original half-integer corollary have no proof-body edits. No archived proof of a secondary research result is claimed as a registration target.

## What each compared theorem asserts

**Geometry.** A tile is the image of the closed Cartesian unit box under multiplication by the complex unit `exp(θ I)` and translation by its center. The side of the container is real. A family's square images lie in the closed container and their topological interiors are pairwise disjoint. The area is the real-valued planar Lebesgue measure of the container minus the union of all closed tile images. All four helper definitions have bodies in both modules. The empty `definition_names` list gives Comparator no exception for any helper value.

| Challenge name in namespace `SquarePacking` | Reference theorem | Correspondence |
| --- | --- | --- |
| `unrestricted_five_ninths` | `PackingPhaseIII.unrestricted_five_ninths` via `IndependentAudit.arbitrary_family_area` | The reference first proves the count formula for a finite packing. Its independent semantic proof identifies each tile's actual interior and closed image, shows that any bounded admissible family is finite, and computes literal uncovered area. The new theorem applies that geometric statement directly. Its type has no finiteness premise on the index type. |
| `least_waste_lower_bound` | `PackingPhaseIII.minimum_waste_lower_bound` | The Challenge takes an infimum over uncovered areas. The reference takes an infimum over attainable values of the side squared minus the tile count. For every nonnegative side, `leastWaste_eq` in Solution proves equality of the two underlying sets of values, then takes their infima. |
| `half_integer_divergence` | `PackingPhaseIII.half_integer_square_root` | For every real constant, every sufficiently large natural half-integer has optimal waste greater than that constant times the square root of the side. Positivity permits the same equality of optimal-waste definitions. |

The set equality uses both directions. Given centers and angles, form the reference packing using `pose`, `as_closed` and `actual_interior`, then apply `closed_waste`. Conversely, a reference tile's unit direction is realized by its argument, using `every_direction`. The resulting geometric tiles have the same closed images and the same waste. The case of zero tiles is included. The reference count formula and boundedness of the integer tile counts explain why the infimum is a minimum. The side threshold is positive, and both the original and port quantify over every fixed separation in `(0, 1/2]`. The reference's `Int.fract L` unfolds to the Challenge's explicit subtraction of the integer floor.

## A discrepancy caught by Comparator

The first port compiled both modules but Comparator rejected the body of `SquarePacking.uncovered`. Fully elaborated expressions located the difference in the proof of finite dimensionality supplied to the real inner-product-space Lebesgue measure on ℂ. With the initial imports, the Challenge used `FiniteDimensional.rclike_to_real`; the Solution used `Complex.instFiniteDimensionalReal`. Adding the canonical Mathlib module `Mathlib.LinearAlgebra.Complex.FiniteDimensional` to the Challenge aligns the instance explicitly. Pretty-printing the four definitions with all arguments exposed then gave identical text on both sides. The definitions of the square, container, area and infimum were retained verbatim. The checker configuration and permitted axioms were unchanged. The [comparison diagnostic](evidence/initial-comparator-finding.txt) retains the original rejection and the expression diff.

## Scholarly and verification scope

The half-integer conclusion rules out the uniform square-root upper bound suggested by Erdős and Graham. It leaves the optimal exponent open. The proof combines geometric control of inclination with common-weight Fourier measurements on selected rows. The earlier independent audits were conducted by AI systems. Their verdict concerns the reference snapshot. Local results for the port are recorded separately; the registry makes its own checks at an immutable public commit. [Manuscript](https://github.com/ArabesE/unit-square-packing-review/blob/480092bf18b1402d94a22acd4227b9b73b6828fb/publication/manuscript.pdf) · [Proof map](https://github.com/ArabesE/unit-square-packing-review/blob/480092bf18b1402d94a22acd4227b9b73b6828fb/publication/PROOF-MAP.md) · [Original formal audit](https://github.com/ArabesE/unit-square-packing-review/blob/480092bf18b1402d94a22acd4227b9b73b6828fb/audit/phase-iii-independent/referee-report.md)
