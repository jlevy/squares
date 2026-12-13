---
softschema:
  contract: packing.squares:Contributor/v1
  schema: ../schemas/contributor.schema.yaml
  envelope: contributor
  status: enforced
contributor:
  id: david-park
  display_name: David Park
  surname: Park
  real_name: David Park
  aliases:
  - Park
  - davidpark7500-code
  - '@davidwilliamp'
  links:
  - kind: github
    url: https://github.com/davidpark7500-code
    handle: davidpark7500-code
  - kind: twitter
    url: https://x.com/davidwilliamp
    handle: davidwilliamp
  sources:
  - id: issue-1226
    archive_path: packing/resources/web/park-1226-review-2026-12-13/programs/issue-1226.json
    url: https://github.com/jlevy/squares/issues/1226
    locator: 'author.login is davidpark7500-code; body signs as David Park with https://x.com/davidwilliamp (@davidwilliamp on X) and states he initiated and directed the investigation with ChatGPT assistance.'
  - id: review-packet
    archive_path: packing/resources/web/park-1226-review-2026-12-13/README.md
    locator: 'Heading and Subjects: attributes the #1226 lower-bound archives for s(30) to David Park.'
  - id: bibliography
    archive_path: packing/resources/bibliography.yaml
    locator: '[Park n30 lower 2026-12-13] records the author credit Park after Hosono, de Winter; credited_names maps David Park to Park.'
  provenance:
  - field: /display_name
    sources:
    - issue-1226
    - bibliography
  - field: /real_name
    sources:
    - issue-1226
  - field: /surname
    sources:
    - issue-1226
    - bibliography
  - field: /aliases/0
    sources:
    - bibliography
  - field: /aliases/1
    sources:
    - issue-1226
  - field: /aliases/2
    sources:
    - issue-1226
  - field: /links/0
    sources:
    - issue-1226
  - field: /links/1
    sources:
    - issue-1226
---
<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
