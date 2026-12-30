---
softschema:
  contract: packing.squares:Contributor/v1
  schema: ../schemas/contributor.schema.yaml
  envelope: contributor
  status: enforced
contributor:
  id: xingchen-li
  display_name: Xingchen Li
  surname: Li
  real_name: Xingchen Li
  aliases:
  - lixc21
  links:
  - kind: github
    url: https://github.com/lixc21
    handle: lixc21
  - kind: publication
    url: https://orcid.org/0000-0002-2472-5466
  sources:
  - id: citation-cff
    archive_path: packing/resources/web/li-1506-2026-12-30/square-packing/CITATION.cff
    url: https://orcid.org/0000-0002-2472-5466
    locator: 'authors[0] names family-names Li, given-names Xingchen, Department of Automation, Tsinghua University, Beijing, China, with ORCID 0000-0002-2472-5466.'
  - id: packet-readme
    archive_path: packing/resources/web/li-1506-2026-12-30/README.md
    url: https://github.com/lixc21
    locator: 'Opening paragraph and Credit section identify Xingchen Li (GitHub lixc21) as the author of lixc21/square-packing and jlevy/squares#1506.'
  - id: bibliography
    archive_path: packing/resources/bibliography.yaml
    locator: '[Li three-phase wasted area Lean 2026-12-30], authors[0] and credit, prints Xingchen Li.'
  provenance:
  - field: /display_name
    sources:
    - citation-cff
    - packet-readme
  - field: /surname
    sources:
    - citation-cff
    - bibliography
  - field: /real_name
    sources:
    - citation-cff
  - field: /aliases/0
    sources:
    - packet-readme
  - field: /links/0
    sources:
    - packet-readme
  - field: /links/1
    sources:
    - citation-cff
---
<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
