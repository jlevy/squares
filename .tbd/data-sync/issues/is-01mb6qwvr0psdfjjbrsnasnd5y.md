---
type: is
id: is-01mb6qwvr0psdfjjbrsnasnd5y
title: "Import Manish Goregaokar: s(55) >= 997/128, a 14-ray directional-selector certificate with a Rust verifier and a Lean soundness reduction (#1537)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-31T19:05:44.959Z
updated_at: 2026-12-31T19:05:44.959Z
---
Manish Goregaokar's report (GitHub Manishearth) that s(55) >= 997/128 = 7.7890625, a lower bound, by an 828-segment 14-ray "chiral directional-selector measure" certificate (443 zero-shift line-measure segments and 385 with non-zero 14-ray shifts), with a Rust verifier (selector-verify) and a Lean 4 abstract soundness reduction. It is his second report by this method, after s(57) >= 2027/256 of issue 1526 (think-5d6y).

Issue: https://github.com/jlevy/squares/issues/1537, opened 18:21:44Z on 31 December 2026. Source, as the issue pins it and not cloned or downloaded: https://github.com/Manishearth/agentic-math at commit 67ac3f55697211c403ba742934e9b0cd943397a3 (stated Apache-2.0); witness squares/lower/n55/witness.json, stated SHA-256 54d2149e6f228fc4c19ad3e6766e5508f6c29499049e31e7d0f2ea97957fe0b8. By git ls-remote at 19:04Z on 31 December the repository's head was ff019061527d0e906280e2ba0c9fc890790806a0, not the pin; what lies between is unread. Main at 07d252f638 holds s(55) > 48649389/6250000 = 7.78390224 (T-440, de Winter, issue 1325, V3/C3) in both lower lanes, which the claim would raise by 258013/50000000 = 0.00516026; the upper bound at 55, 7.94577100750392 verified, is unchanged by it.

Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source (the issue's pin or the later head), finish the claim map, price the validation, draft the acknowledgement; then stages 2 and 3. Manishearth/agentic-math is not a watched repository, and whether it joins them is the owner's question, asked under issue 1526 and not answered. The stage 4 review is think-w2m8's (lane-r1537), separate from this bead. Entered in result-requests.yaml at triage pending by lane-rec1231g (think-9ub9), read-only: everything from the issue is stated and not checked. Open for the owner, not decided here: the class and rung, and the credit (the issue credits Joost de Winter's issue 1485, building on issue 1454, for the 14-ray directional-selector framework and claims the witness, the Rust verifier and the Lean formalization for Manish Goregaokar "with AI assistance"; it discloses agents, "mostly Gemini models + some Claude Opus").
