# Verification record

Palomar registered these statements at version 1 using Lean 4.35.0 and source commit `b92c5a595de7f10a4e57f6e8cafd817c98ddf707`. Its registry verification and the earlier project preflight have distinct run records. [Registry entry](https://palomar-registry.org/entry?id=PALOMAR-2026-11-29-000043&version=1) · [Registry verification run](https://github.com/PalomarRegistry/PalomarSubmission/actions/runs/46227327634) · [Preflight](https://github.com/ArabesE/unit-square-packing-palomar/actions/runs/46225932916)

The local Comparator accepted the complete Solution against all three named statements in the final Challenge. The Lean kernel and NanoDa each accepted the exported proof. The separate con-ron result was **accepted** with status `complete` and exit code 0. It reported 48,131 verified declarations. [Comparator transcript](evidence/comparator.log) · [con-ron outcome](evidence/con-ron.json)

## Exact inputs

| Input | Identifier |
| --- | --- |
| Reference release | `480092bf18b1402d94a22acd4227b9b73b6828fb` |
| Lean | 4.35.0, compiler `eb6cafb7290e8bd5f2937522d8d804f58f02bafc` |
| Linux compiler release archive, SHA-256 | `7289597a44543246c9227b8cae501767e095ce17f6d448b95fc4a8dc97268f6d` |
| Mathlib | `56a005855ea17e0b0958f73ec801ae140b0a1679` |
| Palomar verifier | `351a8fde2398f75215fc3e4ada37061d0ef4f151` |
| Palomar-selected con-ron update | Lean release artifact v4.36.0-rc1, revision `c9afcddf514a6772bd4d649f7cfc04eff0b9f15e`; checker SHA-256 `4e5616d94374cae37324dad2594f6230c2bb2297240249fc78ff508f3bc5acef` |

## Local procedures and results

1. **Clean build.** Shallow-fetched every dependency at the recorded revision in a new workspace, fetched Mathlib's targeted official cache, and built the proof with the pinned compiler. After adjusting the Challenge import, repeated the final build in a fresh project tree with no first-party build artifacts, using the independently obtained dependency cache. All 71 Lean sources and four build/comparison input files were checked byte for byte against the delivered project. Lake completed 2,944 jobs, including dependencies. Its log includes deprecation and style diagnostics and the three intended Challenge holes. [Exact dependency pins](evidence/dependency-pins.txt) · [Final clean build](evidence/clean-build.log)
2. **Statement trust.** Queried Lean's complete imported-module environment for the Challenge, resolved each name to a unique file, checked the canonical Mathlib release and its inherited Git revisions, and called Palomar's `audit_challenge_sources`. It reported 4,251 imported modules, including 1,656 core modules, no untrusted source and trust level `high`. The 64-line Challenge imports no submission-local module. The official source checker accepted all 71 module headers and file sizes; the longest Lean source has 612 lines. [Import audit](evidence/challenge-imports.json) · [Source inventory](evidence/source-inventory.json)
3. **Comparator.** Recompiled the Challenge with only the official dependency paths and the toolchain on its import path. Exported the canonical Challenge and independently built Solution with Lean's own `leanexport`, including the named declarations, the permitted axioms and the primitive targets read by Palomar from this exact toolchain. Ran `lake comparator` on the two exports with NanoDa enabled and bubblewrap active. The host lacked the usual `/run/user` mount point. An outer private, network-isolated mount namespace supplied it, retaining Comparator's inner sandbox.
4. **Axioms and replay.** Each of the three `#print axioms` calls returned only `propext`, `Classical.choice` and `Quot.sound`. The Solution has zero proof placeholders and the comparison configuration grants no definition holes. The checker compared the theorem types, followed the definitions they use, audited proof dependencies and replayed the exported Solution. The con-ron binary was authenticated against the verifier's update manifest, invoked with `--jobs=2 --verified`, and its exit and output classified by Palomar's own outcome parser. [Axiom log](evidence/axioms.log) · [Exact configuration](comparator.json)

| Independent export | Bytes | SHA-256 |
| --- | ---: | --- |
| Challenge | 154,321,098 | `d4c337a5ee3ee7f229962ab09bc0b935a33aff3ba224e309c5d760b1ba2da507` |
| Solution | 346,036,800 | `b582b1ff958d0ed17ce671bb963acfd8e8950a30d63c1f1729e097940643afae` |

The comparison log starts at the completion of its preliminary Lake build. The separate clean-build log includes the full final build output. The scripts recreate the exports temporarily. The source archive omits compiled caches and exports.

## Release checks

The release checks compare all Lean sources, dependency pins, build inputs and verifier scripts with local validation commit `2266947477280135527dae54f0b5dbd0564d6e7d`. The machine-readable record includes the upstream v0.4 schema check, Palomar metadata and source checks, the ORCID record check and the detected root license. The GitHub Actions workflow records the hosted preflight separately for each tested commit. [Release checks](evidence/static-preflight.json) · [Redistribution record](evidence/redistribution.md) · [Hosted runs](https://github.com/ArabesE/unit-square-packing-palomar/actions/workflows/palomar-preflight.yml)

For the local metadata check, load the file with `scripts.submission_contract.load_formalization_metadata` in the pinned PalomarSubmission checkout and validate the same YAML against the pinned upstream JSON schema. With that checkout's locked Ruby gems installed, run `bundle exec ruby scripts/detect_license.rb /absolute/path/to/LICENSE`. The release also checked the ORCID checksum and public record, reviewed the included executable scripts and read-only workflow, and scanned the files and Git history for credentials and private research paths.
