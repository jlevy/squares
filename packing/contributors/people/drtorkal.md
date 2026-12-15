---
softschema:
  contract: packing.squares:Contributor/v1
  schema: ../schemas/contributor.schema.yaml
  envelope: contributor
  status: enforced
contributor:
  id: drtorkal
  display_name: DrTorkal
  surname: DrTorkal
  aliases:
    - DrTorkal
  links:
    - kind: github
      url: https://github.com/DrTorkal
      handle: DrTorkal
  sources:
    - id: issue-1253
      archive_path: packing/resources/web/drtorkal-1253-review-2026-12-15/programs/issue-1253.json
      url: https://github.com/jlevy/squares/issues/1253
      locator: >-
        author.login is DrTorkal; issue body requests credit as DrTorkal (pseudonym) and
        discloses that OpenAI Codex (GPT-6.3 Astra) produced the proof, code, text, and
        computational checks without a human audit.
    - id: review-packet
      archive_path: packing/resources/web/drtorkal-1253-review-2026-12-15/README.md
      locator: >-
        Heading and subject record attribute the #1253 s(17) optimality, six-ball,
        stability, and Galois-group submission to DrTorkal.
    - id: bibliography
      archive_path: packing/resources/bibliography.yaml
      locator: >-
        [DrTorkal s17 six-ball 2026-12-15] records the author credit DrTorkal after
        Bidwell, Levy, Overbeck; credited_names maps DrTorkal to DrTorkal.
  provenance:
    - field: /display_name
      sources: [issue-1253, bibliography]
    - field: /surname
      sources: [bibliography]
    - field: /aliases/0
      sources: [issue-1253, bibliography]
    - field: /links/0
      sources: [issue-1253]
---
<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
