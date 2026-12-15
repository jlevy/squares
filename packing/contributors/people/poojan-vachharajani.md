---
softschema:
  contract: packing.squares:Contributor/v1
  schema: ../schemas/contributor.schema.yaml
  envelope: contributor
  status: enforced
contributor:
  id: poojan-vachharajani
  display_name: Poojan Vachharajani
  surname: Vachharajani
  real_name: Poojan Vachharajani
  aliases:
    - Vachharajani
    - pj-mathematician
  links:
    - kind: github
      url: https://github.com/pj-mathematician
      handle: pj-mathematician
  sources:
    - id: issue-1261
      archive_path: packing/resources/web/vachharajani-1261-review-2026-12-15/programs/issue-1261.json
      url: https://github.com/jlevy/squares/issues/1261
      locator: >-
        author.login is pj-mathematician; issue body requests credit as Poojan Vachharajani
        and links pj-mathematician/square-packing-proofs@3a9d0641 (v1.0.0, Zenodo DOI
        10.5281/zenodo.25241145).
    - id: review-packet
      archive_path: packing/resources/web/vachharajani-1261-review-2026-12-15/README.md
      locator: >-
        Heading and subject record attribute the #1261 s(190) = 14 Lean 4 proof to Poojan
        Vachharajani (pj-mathematician).
    - id: bibliography
      archive_path: packing/resources/bibliography.yaml
      locator: >-
        [Vachharajani s190 Lean 2026-12-15] records the author credit Vachharajani after
        Karakuş, chelokot; credited_names maps Poojan Vachharajani to Vachharajani.
  provenance:
    - field: /display_name
      sources: [issue-1261, bibliography]
    - field: /real_name
      sources: [issue-1261]
    - field: /surname
      sources: [issue-1261, bibliography]
    - field: /aliases/0
      sources: [bibliography]
    - field: /aliases/1
      sources: [issue-1261]
    - field: /links/0
      sources: [issue-1261]
---
<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
