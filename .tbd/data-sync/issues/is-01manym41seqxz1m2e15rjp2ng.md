---
type: is
id: is-01manym41seqxz1m2e15rjp2ng
title: "Answer #1438 (Joost de Winter): contributor profiles omit registered results for 30 people; 1,018 unresolved spans in packing/contributors/occurrences.yaml (1,005 'Identity review pending'); identity reviews, missing people, T-397 rung on a profile, link labels"
kind: bug
status: open
priority: 2
version: 1
delegate: lane-a-1225
labels:
  - documentation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-25T06:36:13.241Z
updated_at: 2026-12-25T06:36:13.241Z
---
jlevy/squares#1438 (JoostdeWinter, 24 December 2026), entered in packing/campaign/result-requests.yaml as kind other with triage pending by lane-a-1225 (think-yf63). The Contributor Profiles page counts 281 results; the register then held 476 (529 on main at 7bbc704904 after #1430's backfill T-477 to T-529). The issue lists 185 registered results missing for at least one author, 22 at S5 and 11 at S4, for 11 people with a profile and 19 without, and names the cause: unresolved spans in packing/contributors/occurrences.yaml, which the profile pages skip. Measured on main at 7bbc704904: occurrences.yaml has 1,018 spans with disposition unresolved, 1,005 of them noted 'Identity review pending.', against 1,534 resolved and 70 non-person; packing/contributors/people/ has 90 records. The author confirms that 'de Winter' and 'Joost de Winter' in those spans are him and that JoostdeWinter and JoostdeWinter641 are both his accounts. Also: his profile text gives T-397 as V0/C1 (register V3/C3) and omits T-425, T-426 and T-429; 21 links in his row are labelled jlevy/squares; nine rows show only a name. Asks: complete the identity reviews and add the missing people.
