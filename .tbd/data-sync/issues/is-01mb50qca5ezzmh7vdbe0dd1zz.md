---
type: is
id: is-01mb50qca5ezzmh7vdbe0dd1zz
title: "Import Manish Goregaokar: s(57) >= 2027/256, a 14-ray directional-selector certificate with a Rust verifier and a Lean soundness reduction (#1526)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-31T03:01:33.637Z
updated_at: 2026-12-31T03:01:33.637Z
---
Manish Goregaokar's report (GitHub Manishearth) that s(57) >= 2027/256 = 7.91796875, a lower bound, by a 991-segment 14-ray "chiral directional-selector measure" certificate (676 zero-shift line-measure segments and 315 with non-zero 14-ray shifts), with a Rust verifier (selector-verify) and a Lean 4 abstract soundness reduction.

Issue: https://github.com/jlevy/squares/issues/1526, opened 02:17:19Z on 31 December 2026. Source, as the issue pins it and not cloned or downloaded: https://github.com/Manishearth/agentic-math at commit 28c6d3c7f0f28f16fb181078a300288c382da24d (stated Apache-2.0); witness squares/lower/n57/witness.json, stated SHA-256 6f9862483d0e5cf11093898376039d4f41f186eb01339c0859153b32ea0ae9dd. By git ls-remote at 03:00Z on 31 December the repository's head was f63d0413e87a7ee6a2fdeb72b6c923cfaf3ccc43, not the pin; what lies between is unread. Main holds s(57) > 3957/500 = 7.914 (T-438, Karakus, issue 1333, V3/C3) in both lower lanes, and the upper bound 8.

Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source (the issue's pin or the later head), finish the claim map, price the validation, draft the acknowledgement; then stages 2 and 3. The reporter is new to the record, and Manishearth/agentic-math is not a watched repository. The issue says the repository "has some other goodies that I'll get around to cleaning up and reporting": not yet reported, not read here, and stage 1's list of every claim the release makes is owed. The stage 4 review and replay are think-00o7's (lane-r1526), separate from this bead. Entered in result-requests.yaml at triage pending by lane-rec1231b (think-vgyv), read-only: everything from the issue is stated and not checked. Open for the owner, not decided here: the class and rung, and the credit (the issue credits Joost de Winter's issue 1485, building on issue 1454, for the 14-ray directional-selector framework and claims the witness, the Rust verifier and the Lean formalization for Manish Goregaokar "with AI assistance"; it discloses agents, "mostly Gemini models + some Claude Opus").
