---
type: is
id: is-01matmqyeyfpqxc2kehz3y4bpv
title: "upper_bound_reports: adapter for square-packing-certificate/1 JSON and schemaless corners Witness/v2 (#1467's packet)"
kind: task
status: closed
priority: 2
version: 8
delegate: coord-1225
labels:
  - intake
dependencies: []
parent_id: is-01matm188rhb8xxt3hdkydxmzv
hold: null
hold_until: null
created_at: 2026-12-27T02:19:44.990Z
updated_at: 2026-12-27T07:04:42.239Z
started_at: 2026-12-27T03:48:26.739Z
closed_at: 2026-12-27T07:04:42.238Z
close_reason: "Lane W's reader merged in pull request 1469 (738ae7d8c2, 27 December 2026): the bailey-cert-json adapter in devtools/upper_bound_reports.py reads #1467's own certificate, select_houses reads T-532's exact side at 72 and stages its adoption under think-307l, and the packet carries its exact-certification receipt and claim record, so check, check-claims, register-plan and sharp-controls --check pass. Reviewed in rounds A to E of that pull request. The bead's second part, a reader for the source's corners witness, moved to think-fqr1; think-b9nb tracks the Witness/v2 adapters' RecursionError found in review D2."
resolution: null
duplicate_of: null
---
Tool gap found by lane-t-1227 on 27 December 2026 under think-307l (#1467): devtools.upper_bound_reports has no adapter for the certificate format "square-packing-certificate/1" (a JSON object with format, n, side, squares of {x, y, t} rational strings with t = tan(theta/2), centres in [0, S]^2, and an optional meta object of strings), and its witness-corners adapter refuses ender-bailey/square-packing-results' corners Witness/v2 n072/n072_witness.yaml, whose softschema header names no schema file (CORNER_SCHEMAS) and whose witness has no claim block (so `sqpack witness verify` refuses it at schema validation as published). So `upper_bound_reports PACKET certify`, `sharp-controls`, `check-claims` and `register-plan` cannot run on the packet bailey-1467-n72-upper-2026-12-26, and an adoption at 72 cannot rebuild the house's exact side through upper_bound_reports.HOUSES.

The lane worked around it with a packet program, packing/resources/web/bailey-1467-n72-upper-2026-12-26/replay/r1467_replay.py, which calls the maintained entry points (evand_arrangement_reports.run_case, upper_bound_sharp_controls.control_rows) and writes receipts/sharp-controls.json in that module's format. It did not change code: the pass is records only.

Done when: an adapter (say `bailey-cert-json`) reads the format with the bounded `_literal` reader and exact field checks, the packet gets acquisition/report.json naming it, and `upper_bound_reports bailey-1467-n72-upper-2026-12-26 sharp-controls --check` holds the retained receipt; tests cover the adapter. A small code slice, about an hour, ahead of any adoption at 72.

## Notes

2026-12-27 03:12Z (coord-1225): carried from think-ej2q's notes (lane-v-1227, the stage 4 review of #1467). Besides the format, the witness schema refuses the source's integer square id 0, since ids must run from 1, and the adapter's first_id option does not cover that case. The review decided the witness on an admitted copy that changes only the ids, the claim block and the softschema fields; every corner string is the source's. Whether the record retains that admitted form is an owner question on think-307l. Nothing else changed.

2026-12-27 04:21Z (lane-w-1227, under coord-1225): reader landed on local branch lane-w-1227 (not pushed), two commits on 39caa49625:
- 02b86ab1eb upper_bound_reports: read square-packing-certificate/1 for #1467's packet. Adapter `bailey-cert-json` (bailey_cert_json): bounded _literal reader through _json/_text (MAX_SOURCE_BYTES, duplicate keys refused); exactly format == "square-packing-certificate/1", n, side, squares, optional meta of strings; each square exactly x, y, t rational strings; side positive, n squares. acquisition/report.json names it on the source's own source/n072/n072.cert.json (no same_packing; the review's admitted witness copy is not read), offered 8.999562863581, house grid at 9, receipt_format bailey-1467-exact-certification-v1 (distinct from the packet program's bailey-1467-exact-replay-v1). Packet README updated. tests/test_upper_bound_reports_1467.py, 57 tests (one slow).
- 3f4d7c6eba select_houses: HOUSES key `[Bailey issue 1467 n72 2026-12-26]` -> _import(packet); PENDING_ADOPTION 72 = T-532 / think-307l / next pull request, with a dated sentence; test_house_adoption's staged-set tests updated for 72.
Results: HOUSES and select_houses.candidates read T-532 at 72 as 89995628635800467964949993500516855554773/10^40 exactly. `upper_bound_reports bailey-1467-n72-upper-2026-12-26 sharp-controls --check` passes: the maintained command in Fraction arithmetic reproduces the retained receipt exactly apart from cpu_seconds. acquire_source --check PACKET_MATCHES_ITS_CONTRACT. select_houses --check passes (T-532 no longer unread; 72 staged). deferrals and check_bead_tree hold think-307l open. ruff, ruff format and basedpyright clean on the changed files.
Left: (1) tests/test_house_adoption.py::test_every_staged_count_names_its_house_and_bead_in_its_record fails at 72, since frontier/n-072.md has no "staged under think-307l, ... moves it to T-532's side" sentence and no adopt_houses writer writes one for a count with no adopted house; the brief kept n-072.md unchanged, so this is the coordinator's call (hand sentence, writer change, or adopt in the same pull request). (2) packing-validate --edit fails only "documentation and release impact agree": select_houses.py and upper_bound_reports.py are new candidate inputs of paper:n11-lower-bounds-explainer, n11-optimality-review, n11-threshold-bound-review and square-packing-methods-survey; no release record written. (3) tests/test_release.py::test_the_pinned_data_revision_is_the_last_data_commit fails at the base already (data changed at 39caa49, pin names 09272c7). (4) The bead's second part, a reader for the source's schemaless corners Witness/v2 (ids from 0, no claim block), is not done; the witness remains read only by the packet program. (5) T-532's notes and the source-coverage row still say upper_bound_reports cannot read the format. (6) certify, check-claims and register-plan still need an exact-certification receipt and claims.json, which were not written.

2026-12-27 05:40Z (coord-1225, review C of pull request 1469): item (6) is done. certify wrote the packet's receipts/exact-certification.json.xz (three jobs, about 4 s) and check-claims --write its acquisition/claims.json, so check, check-claims and register-plan pass (a5e80891aa); check_claims now refuses a missing record by name (dd7a2c4424). Items (1) to (3) and (5) were settled in 08e35c21b9, ac54ca3294, 7216296758, ec17dd2cd6 and 39d2a16503. Item (4), the corners-witness reader, moves to think-fqr1, so this bead can close once pull request 1469 merges.
