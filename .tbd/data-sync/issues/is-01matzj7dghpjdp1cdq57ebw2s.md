---
type: is
id: is-01matzj7dghpjdp1cdq57ebw2s
title: "Reader for #1467's corners witness (n072_witness.yaml): no claim block, ids from 0, softschema naming no schema file"
kind: task
status: open
priority: 3
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01matm188rhb8xxt3hdkydxmzv
created_at: 2026-12-27T05:28:51.884Z
updated_at: 2026-12-27T05:28:51.884Z
---
Split from think-l4w2 item (4) on 27 December 2026 (coord-1225, review C1 of pull request 1469). The source's corners Witness/v2, packing/resources/web/bailey-1467-n72-upper-2026-12-26/source/n072/n072_witness.yaml, is read only by the packet program: this repository's loader refuses it for its missing claim block and its ids from 0, and the witness-corners adapter of devtools.upper_bound_reports refuses it on its schema name before the ids are read (stage 4 review F3). The adoption at 72 does not need it: upper_bound_reports reads the source's own n072.cert.json through bailey-cert-json, and the packet now carries its exact-certification receipt and claim record. Open choices, the owner's where they touch retention: a reader that maps the source's ids and supplies the claim from the declaration, without editing the retained file; or the owner's item 27 question, whether the stage 4 review's admitted copy (ids from 1 and a claim block) is retained; or asking the author for a file that loads. Not started.
