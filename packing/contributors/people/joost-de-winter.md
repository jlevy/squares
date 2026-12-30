---
softschema:
  contract: packing.squares:Contributor/v1
  schema: ../schemas/contributor.schema.yaml
  envelope: contributor
  status: enforced
contributor:
  id: joost-de-winter
  display_name: Joost de Winter
  surname: de Winter
  real_name: Joost de Winter
  aliases: [de Winter, JoostdeWinter, JoostdeWinter641]
  links:
    - kind: github
      url: https://github.com/JoostdeWinter
      handle: JoostdeWinter
    - kind: github
      url: https://github.com/JoostdeWinter641
      handle: JoostdeWinter641
  sources:
    - id: source-intake
      archive_path: packing/resources/web/de-winter-square-packing-211-2026-09-16/README.md
      locator: Retained source and credit evidence for [de Winter n211 2026-09-16], including repository account JoostdeWinter.
    - id: bibliography
      archive_path: packing/resources/bibliography.yaml
      locator: '[de Winter n211 2026-09-16] records the author credit de Winter. credited_names maps Joost de Winter to de Winter.'
    - id: n305-source
      archive_path: packing/resources/web/de-winter-n305-2026-11-20/source/n305/README.md
      locator: The Method and AI assistance section names Joost de Winter as directing the work; Construction identifies Kodaj and JoeGun as antecedents, with Chilton's compilation and Daniel's code as publication and method lineage.
    - id: n210-account-confirmation
      archive_path: packing/resources/web/de-winter-1214-n210-2026-12-12/README.md
      locator: Records that jlevy/squares#1214 was filed by JoostdeWinter641 and confirmed by JoostdeWinter on 13 December 2026 (owner decision A2, think-752p, 27 December 2026).
  provenance:
    - field: /display_name
      sources: [bibliography, source-intake]
    - field: /real_name
      sources: [bibliography, source-intake]
    - field: /surname
      sources: [bibliography]
    - field: /aliases/0
      sources: [bibliography]
    - field: /aliases/1
      sources: [source-intake]
    - field: /aliases/2
      sources: [n210-account-confirmation]
    - field: /links/0
      sources: [source-intake]
    - field: /links/1
      sources: [n210-account-confirmation]
---
<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
