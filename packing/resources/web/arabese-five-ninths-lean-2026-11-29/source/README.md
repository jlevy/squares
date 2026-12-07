# A five-ninths lower bound for waste in packing a square with unit squares

[Hexagon preprint v1](https://hexagonmath.org/2611.01326v1) · [Palomar registration v1](https://palomar-registry.org/entry?id=PALOMAR-2026-11-29-000043&version=1) · [Original Lean 4.24 proof and review](https://github.com/ArabesE/unit-square-packing-review)

This standalone Lean project ports the public square-packing proof to Lean 4.35.0 for Palomar. The paper's main theorem concerns every packing of closed unit squares, each with its own center and angle. For each fixed `0 < δ ≤ 1/2` there are positive constants `c` and `T` such that when `L ≥ T` and `δ ≤ L − floor(L) ≤ 1 − δ`, the actual uncovered area in the square of side `L` is at least `c L^(5/9)`. In particular optimal waste grows faster than any constant times the square root along half-integer sides. The theorem does not cover fractional parts approaching an integer with no fixed separation. [Paper](https://hexagonmath.org/2611.01326v1)

All three statements passed local Comparator verification, Lean kernel replay, NanoDa and the Palomar-pinned con-ron checker. The latter verified 48,131 declarations. Palomar registered the Lean 4.35.0 port at commit [`b92c5a5`](https://github.com/ArabesE/unit-square-packing-palomar/tree/b92c5a595de7f10a4e57f6e8cafd817c98ddf707). [Verification record](VERIFICATION.md)

## What to inspect

- [Challenge](Challenge.lean) defines the square images, container, uncovered area and optimal waste and states the three results. Its imports come from Mathlib. Its three deliberate theorem holes are the comparison interface.
- [Solution](Solution.lean) supplies the same statement types, a proof of equivalence for the optimal-waste definition and the three proofs. [Comparator configuration](comparator.json) names all three. [MIGRATION.md](MIGRATION.md) maps the theorem statements to their original Lean proofs, including the argument for arbitrary indexing types.
- [Verification record](VERIFICATION.md) reports the clean build, axioms, statement-source audit and kernel results. [Metadata](formalization.yaml) contains the scholarly provenance. [Registration guide](REGISTER.md) records the registered revision and preflight instructions.

## Reproduce on Linux x86-64

Use Git, Python 3.11 or newer with PyYAML, curl, tar with zstd, bubblewrap with user namespaces, and elan (or the exact official Lean binary release). The verification scripts take a separate checkout of Palomar's official pipeline. By default the script downloads the con-ron update selected by that pipeline and checks its archive and binary hashes. Allow space for the pinned Lean distribution, Mathlib caches, and intermediate exports.

~~~sh
elan toolchain install leanprover/lean4:v4.35.0
lean --version
python3 scripts/fetch-pins.py
python3 scripts/cache-inputs.py | xargs lake exe cache get
lake build Challenge Solution
bash scripts/axioms.sh
~~~

Fetch the pinned verification code outside the project. The following commands assume the parent directory has no existing `PalomarSubmission-verifier` checkout.

~~~sh
git init -q ../PalomarSubmission-verifier
git -C ../PalomarSubmission-verifier remote add origin https://github.com/PalomarRegistry/PalomarSubmission
git -C ../PalomarSubmission-verifier fetch --depth=1 origin 351a8fde2398f75215fc3e4ada37061d0ef4f151
git -C ../PalomarSubmission-verifier checkout --detach FETCH_HEAD
python3 scripts/check-challenge.py ../PalomarSubmission-verifier
python3 scripts/verify-local.py ../PalomarSubmission-verifier
~~~

The second script rebuilds the Challenge in isolation from the project's proof modules, exports the compared declaration closures, invokes the toolchain's Comparator with NanoDa, and runs Palomar's selected con-ron independently. It aborts on a failed mandatory check. Palomar handles specific recognized con-ron declines separately; the script prints the actual outcome. The authoritative registry run also provides its own infrastructure isolation, frozen library staging, license/identity metadata checks and resource supervision.

## Provenance

Huilong Bian, the project author and responsible maintainer, selected the packing problem, proposed control theory including PID as an initial direction, and directed the investigation, formalization and auditing. AI systems generated the mathematical discoveries, proofs, computational implementations, formalization, Palomar migration and manuscript. Separate AI sessions performed the earlier mathematical and formal audits. The pinned expert-review release preserves the original proof, audit and review manuscript. Hexagon published version 1 on 29 November 2026. Its disclosure lists Bian as contributor and claims no human author for the paper. Human academic peer review and definitive priority confirmation remain outstanding. [Public contribution record](https://github.com/ArabesE/unit-square-packing-review/blob/480092bf18b1402d94a22acd4227b9b73b6828fb/publication/PROVENANCE.md) · [Independent formal audit](https://github.com/ArabesE/unit-square-packing-review/blob/480092bf18b1402d94a22acd4227b9b73b6828fb/audit/phase-iii-independent/referee-report.md)

Bian approved distribution of the standalone port under Apache-2.0. The attribution record identifies the sources and the dependencies fetched for verification. [ORCID](https://orcid.org/0009-0004-9227-8954) · [License](LICENSE) · [Redistribution record](evidence/redistribution.md) · [Public review repository](https://github.com/ArabesE/unit-square-packing-review)
