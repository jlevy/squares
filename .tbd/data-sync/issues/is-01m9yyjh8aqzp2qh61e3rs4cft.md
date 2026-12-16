---
type: is
id: is-01m9yyjh8aqzp2qh61e3rs4cft
title: "Import Joost de Winter: upper bounds at n = 735, 912 and 978 (27.598709869299, 30.687995153017, 31.748913583427), JoostdeWinter/square-packing 3304698, n735_n912_n978/ (no issue)"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T08:12:49.290Z
updated_at: 2026-12-16T08:17:37.886Z
---
Found by the triage of issue 1277 (lane t1277, think-1clz) on 16 December 2026: two commits to JoostdeWinter/square-packing after the commit issue 1277 names. 5a3ea6fedc9654e5c555988eacdc36cfb4372d87 (07:58:30Z) adds folder n735_n912_n973_n978 (10 files); 3304698149e9a57634f2a26427b17673f7948b18 (08:08:02Z, "Remove n = 304 and n = 973, which tie earlier public packings") renames it n735_n912_n978 and deletes witnesses/n0973.yaml (it also removes 304 from under325_dec16, which is issue 1277's and think-1ltd's). No issue on jlevy/squares reported these as of 08:12Z on 16 December; if one is filed, this bead is its import bead and takes its number.

What the folder README states (nothing checked, nothing run, nothing retained): exact rational Witness/v2 packings with 12-place ceilings s(735) <= 27.598709869299, s(912) <= 30.687995153017, s(978) <= 31.748913583427, against "SquareMath bounds" of 27.60024228531471, 30.69190109705246 and 31.75066954813810; Kaggle teams report smaller sides at all three without public coordinates. Files at 3304698 (9): README.md, check.py (standard library), notes/n0735.md, witnesses/n0735.yaml (177,039 bytes, SHA-256 09b2ad131e6edd50cd219dfdbf5e9404b0efa94f4587ba31a6e3166248d5bb56), n0912.yaml (136,522 bytes, 57057432c2b323f86a02feff3cf8fc525db09ea050dcbf224ff916c05c5d2dc2), n0978.yaml (149,502 bytes, 075a11058bf69d81fe1e7ccf71b323130e5c6410b4b8759e43123d186a2aee51), and credits/ with Apache-2.0, CC BY-SA 4.0 and Evan Daniel's MIT notice. Root LICENSE is MIT.

Stated lineage: 735 from mizeroluckygall's 534 through prvsiyan's collection, with JoeGun's (jonathan1506) 735 as reference; 912 from the Squares-Feeder 912 credited to goodpjw2008; 978 from the Squares-Feeder 540 and areebbb's 978 in Evan Daniel's atlas. The README asks to keep those credits and says the work was made with GPT-6.3 Astra.

Open, not decided here: whether to import without an issue or wait for one; credit; the 973 packing the author withdrew as a tie with an earlier public packing (present only at 5a3ea6f); whether these join the batched n = 325..1024 partition publish (think-31o1) after a stage 4 review; the standing bounds at 735, 912 and 978 in corpus/n-325-1024 were not looked up.

## Notes

## 2026-12-16 (lane t1277)

- Issue 1278 (JoostdeWinter, 08:13:30Z, "Smaller certified upper bounds for eleven counts between 343 and 1000 (pinwheels and recombinations)") was filed a minute after this bead was written and lists 735, 912 and 978 with these same ceilings among its eleven counts; the source head moved to 52aabe5 ("Add pinwheel packings for eight counts between 343 and 1000"). Neither was read by lane t1277. Whoever triages issue 1278 should take this bead as its import bead (retitle with the issue number) or fold it into theirs; the watch read through 3304698 on the t1277 branch names this bead.
