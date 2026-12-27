---
type: is
id: is-01mav1dkhcsx4zktkvabvb3qsf
title: "upper_bound_reports: the Witness/v2 adapters let a RecursionError through on deeply nested YAML"
kind: bug
status: open
priority: 3
version: 1
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T06:01:17.609Z
updated_at: 2026-12-27T06:01:17.609Z
---
Found by review D2 of pull request 1469 (27 December 2026), older than that pull request. Three blocks in packing/devtools/upper_bound_reports.py catch only yaml.YAMLError around load_yaml(_text(raw)): _corner_witness, _center_basis_witness and witness_center_basis_bare (near lines 768, 851 and 981 at a3aa54d017). A flow sequence 50,000 deep is about 100 kB, under MAX_SOURCE_BYTES, and all five Witness/v2 formats raise RecursionError on it. It fails closed, but as a traceback rather than a ReportError. Fix: catch RecursionError beside yaml.YAMLError in the three blocks, as _json now does (dd7a2c4424), with a test that patches the module-level load_yaml to raise it, in the form of test_json_too_deep_for_the_parser_is_refused_as_json, since how deep is deep enough depends on the machine's stack (suite-d at 8dea7a39c2). Not started.
