---
type: is
id: is-01matmqyeyfpqxc2kehz3y4bpv
title: "upper_bound_reports: adapter for square-packing-certificate/1 JSON and schemaless corners Witness/v2 (#1467's packet)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-w-1227
labels:
  - intake
dependencies: []
parent_id: is-01matm188rhb8xxt3hdkydxmzv
hold: null
hold_until: null
created_at: 2026-12-27T02:19:44.990Z
updated_at: 2026-12-27T03:48:26.739Z
started_at: 2026-12-27T03:48:26.739Z
---
Tool gap found by lane-t-1227 on 27 December 2026 under think-307l (#1467): devtools.upper_bound_reports has no adapter for the certificate format "square-packing-certificate/1" (a JSON object with format, n, side, squares of {x, y, t} rational strings with t = tan(theta/2), centres in [0, S]^2, and an optional meta object of strings), and its witness-corners adapter refuses ender-bailey/square-packing-results' corners Witness/v2 n072/n072_witness.yaml, whose softschema header names no schema file (CORNER_SCHEMAS) and whose witness has no claim block (so `sqpack witness verify` refuses it at schema validation as published). So `upper_bound_reports PACKET certify`, `sharp-controls`, `check-claims` and `register-plan` cannot run on the packet bailey-1467-n72-upper-2026-12-26, and an adoption at 72 cannot rebuild the house's exact side through upper_bound_reports.HOUSES.

The lane worked around it with a packet program, packing/resources/web/bailey-1467-n72-upper-2026-12-26/replay/r1467_replay.py, which calls the maintained entry points (evand_arrangement_reports.run_case, upper_bound_sharp_controls.control_rows) and writes receipts/sharp-controls.json in that module's format. It did not change code: the pass is records only.

Done when: an adapter (say `bailey-cert-json`) reads the format with the bounded `_literal` reader and exact field checks, the packet gets acquisition/report.json naming it, and `upper_bound_reports bailey-1467-n72-upper-2026-12-26 sharp-controls --check` holds the retained receipt; tests cover the adapter. A small code slice, about an hour, ahead of any adoption at 72.

## Notes

2026-12-27 03:12Z (coord-1225): carried from think-ej2q's notes (lane-v-1227, the stage 4 review of #1467). Besides the format, the witness schema refuses the source's integer square id 0, since ids must run from 1, and the adapter's first_id option does not cover that case. The review decided the witness on an admitted copy that changes only the ids, the claim block and the softschema fields; every corner string is the source's. Whether the record retains that admitted form is an owner question on think-307l. Nothing else changed.
