---
softschema:
  contract: packing.squares:Contributor/v1
  schema: ../schemas/contributor.schema.yaml
  envelope: contributor
  status: enforced
contributor:
  id: viktor-bystrov
  display_name: Viktor Bystrov
  surname: Bystrov
  real_name: Viktor Bystrov
  aliases:
    - Bystrov
    - ViktorBystrov72
  links:
    - kind: github
      url: https://github.com/ViktorBystrov72
      handle: ViktorBystrov72
  sources:
    - id: issue-1293
      archive_path: packing/resources/web/bystrov-1293-review-2026-12-16/programs/issue-1293.json
      url: https://github.com/jlevy/squares/issues/1293
      locator: >-
        author.login is ViktorBystrov72; issue body submits the Lean 4.36.0 formalization
        of s(18) = (7 + √7)/2 at ViktorBystrov72/math commit
        b8287deda6c948f3b35261734ecb865404a672c3 (MIT licence) and discloses OpenAI Codex
        agent assistance under Viktor Bystrov's direction.
    - id: review-packet
      archive_path: packing/resources/web/bystrov-1293-review-2026-12-16/README.md
      locator: >-
        Review packet for jlevy/squares#1293 attributing the Lean 4 formalization of
        s(18) = (7 + √7)/2 to Viktor Bystrov (ViktorBystrov72).
    - id: bibliography
      archive_path: packing/resources/bibliography.yaml
      locator: >-
        [Bystrov s18 Lean 2026-12-16] records credit Bystrov after Mira Cult, Hämäläinen,
        Daniel; credited_names maps Viktor Bystrov to Bystrov.
  provenance:
    - field: /display_name
      sources: [issue-1293, bibliography]
    - field: /real_name
      sources: [issue-1293]
    - field: /surname
      sources: [issue-1293, bibliography]
    - field: /aliases/0
      sources: [bibliography]
    - field: /aliases/1
      sources: [issue-1293]
    - field: /links/0
      sources: [issue-1293]
---
<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
