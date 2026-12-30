---
softschema:
  contract: packing.squares:Contributor/v1
  schema: ../schemas/contributor.schema.yaml
  envelope: contributor
  status: enforced
contributor:
  id: hakan-karakus
  display_name: Hakan Karakuş
  surname: Karakuş
  real_name: Hakan Karakuş
  aliases:
  - Karakuş
  - Karakus
  - Hakkush-07
  - '@xhfhtln'
  links:
  - kind: github
    url: https://github.com/Hakkush-07
    handle: Hakkush-07
  - kind: twitter
    url: https://x.com/xhfhtln
    handle: xhfhtln
  sources:
  - id: primary-byline
    archive_path: packing/resources/papers/karakus-2026-counterexample-nagamochi-scoring-lemma.pdf
    url: https://arxiv.org/abs/2609.37410
    locator: 'PDF page 1: the byline names Hakan Karakuş, Boğaziçi University, Istanbul, Türkiye, and the paper
      is dated September 29, 2026.'
  - id: bibliography
    archive_path: packing/resources/bibliography.yaml
    locator: '[Karakuş 2026], authors[0], prints Karakuş; its source is arXiv:2609.37410. The atlas name_aliases
      retains the ASCII spelling Karakus.'
  - id: atlas-credit
    archive_path: packing/atlas/known-best/credit-attributions.json
    locator: name_aliases maps Hakan Karakuş and Karakus to Karakuş; lower_bounds.contributors records the full
      name and this source key.
  - id: github-profile
    archive_path: packing/resources/web/karakus-1505-2026-12-29/README.md
    url: https://github.com/Hakkush-07
    locator: 'Opening paragraph and Credit section identify Hakan Karakuş (GitHub Hakkush-07) as the author of Hakkush-07/square-packing and issues #1491–#1494 and #1505.'
  - id: x-account
    url: https://x.com/xhfhtln
    locator: 'Owner-confirmed X handle @xhfhtln (2026-12-30), announcing the leading constants of jlevy/squares#1491 and jlevy/squares#1505.'
  provenance:
  - field: /display_name
    sources:
    - primary-byline
  - field: /surname
    sources:
    - primary-byline
    - bibliography
  - field: /real_name
    sources:
    - primary-byline
  - field: /aliases/0
    sources:
    - primary-byline
    - atlas-credit
  - field: /aliases/1
    sources:
    - primary-byline
    - atlas-credit
  - field: /aliases/2
    sources:
    - github-profile
  - field: /aliases/3
    sources:
    - x-account
  - field: /links/0
    sources:
    - github-profile
  - field: /links/1
    sources:
    - x-account
---
<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
