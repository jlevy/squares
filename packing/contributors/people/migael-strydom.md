---
softschema:
  contract: packing.squares:Contributor/v1
  schema: ../schemas/contributor.schema.yaml
  envelope: contributor
  status: enforced
contributor:
  id: migael-strydom
  display_name: Migael Strydom
  surname: Strydom
  real_name: Migael Strydom
  aliases:
    - Strydom
    - migaelstrydom
  links:
    - kind: github
      url: https://github.com/migaelstrydom
      handle: migaelstrydom
  sources:
    - id: review-report
      archive_path: packing/resources/web/strydom-1329-review-2026-12-19/out/custody.json
      url: https://github.com/jlevy/squares/issues/1329
      locator: >-
        Issue #1329 filed by Migael Strydom (@migaelstrydom) on 2026-12-19 pinning
        migaelstrydom/s19-square-packing tag v1.1 (Apache-2.0, CREDITS.md Copyright 2026
        Migael Strydom).
    - id: review-packet
      archive_path: packing/resources/web/strydom-1329-review-2026-12-19/README.md
      locator: >-
        Review packet for jlevy/squares#1329 attributing the s(19) = 3 + 4√2/3 proof to
        Migael Strydom (migaelstrydom).
    - id: bibliography
      archive_path: packing/resources/bibliography.yaml
      locator: >-
        [Strydom s19 2026-12-19] records credit Strydom after Wainwright, Fitzharding;
        credited_names maps Migael Strydom to Strydom.
  provenance:
    - field: /display_name
      sources: [review-report, bibliography]
    - field: /real_name
      sources: [review-report]
    - field: /surname
      sources: [review-report, bibliography]
    - field: /aliases/0
      sources: [bibliography]
    - field: /aliases/1
      sources: [review-report]
    - field: /links/0
      sources: [review-report]
---
<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
