---
type: is
id: is-01mb3xtbc557xsw3ngx3whhqqy
title: Case records adopt the Lean replay of T-386 (E-karakus-1144-lean-replay) at the 17 counts k^2 - 1, or the citation rule excuses a formalization's replay
kind: task
status: open
priority: 3
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-30T16:51:30.821Z
updated_at: 2026-12-30T16:51:30.821Z
---
The stage 4 exit for T-386 (think-ga8d, PR 1519) cites E-karakus-1144-lean-replay on the register entry: verified, replayed here, naming a certificate, with scope the 17 counts k^2 - 1 for k = 2..18. devtools.check_certificate_citations asks that a case record cite such an entry, and no case record does.

Adding the entry to the 17 case records' evidence rosters, as n-017 and n-072 list the Lean replays of T-537 and T-536, was tried on that branch and failed three hosted tests: tests/test_generate_frontier_case.py (golden case 99, field by field and byte identity: the generator does not write the entry) and tests/test_known_best_atlas.py::test_curated_print_credits_match_current_case_and_citation_associations (all_attached_evidence_ids of the proved cases). So the adoption needs a generator rule and a refresh of the curated print credits, which a records lane did not make.

The exit therefore records a deferral in packing/devtools/certificate-citation-deferrals.yaml naming this bead.

To decide and do:
1. Whether the case records of a formalization's scope cite its replay at all (roster only, or also the verified lanes), or whether the citation rule should excuse evidence a result of kind formalization cites, as it excuses a method limit's. The checker already refuses that evidence on T-083 and T-084.
2. If they cite it: the rule in devtools.generate_frontier_case, the 17 records, the golden cases, and the curated print credits.
3. Remove the deferral in the same change.

The deferral expires 30 days after its recorded date, read against evidence.yaml's last_reviewed.
