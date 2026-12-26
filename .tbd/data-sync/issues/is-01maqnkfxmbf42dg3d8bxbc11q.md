---
type: is
id: is-01maqnkfxmbf42dg3d8bxbc11q
title: "Import #1455 (JoostdeWinter): smaller exact upper bounds at 704, 759 and 966 from public Kaggle packings with a layer inserted or removed, JoostdeWinter/square-packing n704_n759_n966"
kind: task
status: in_progress
priority: 2
version: 5
delegate: coord-1225
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-25T22:37:04.308Z
updated_at: 2026-12-26T01:13:30.754Z
started_at: 2026-12-25T22:37:05.048Z
---
Issue #1455 (JoostdeWinter, 22:20:26Z on 25 December 2026) reports exact packings at 704, 759 and 966 below the SquareMath values and the public packings found, each above a Kaggle team score with no public coordinates (VitalyR at 704; Cats and boxes at 759 and 966). The 759 replaces the author's longer one in #1418; the 704 is shorter than the public one #1432 points to (#1432 is carried by draft PR jlevy/squares#1437 and is not touched here). Source: JoostdeWinter/square-packing, folder n704_n759_n966. Stage 1 (triage) delegated to lane-p-1225b under think-sy2r (coord-1225).

## Notes

2026-12-25 22:59Z (lane-p-1225b, under think-sy2r): stage 1 of jlevy/squares#1455 is entered in packing/campaign/result-requests.yaml with triage pending, on branch lane-p-1225b at 35ecb91e2f (not pushed), with the no-public-change record packing/release-records/no-public-change/2026-12-25-lane-p-1225b-triage-1455.yaml. Pin: JoostdeWinter/square-packing at 5ccd72bb7602c8c6f165a20cb2f28867c75a58fb (22:16:04Z on 25 December 2026, the one commit that adds n704_n759_n966/: 20 files, 1,478,171 bytes; all 18 SHA256SUMS lines match the blobs), the head by git ls-remote at 22:39:23Z and again at 22:55:46Z. Three results, n704-upper-bound, n759-upper-bound and n966-upper-bound, queued on this bead. Each is below the standing witness of the n = 325 to 1024 partition (manifest.json SHA-256 f99bcc1a...e5) by 0.002693192412, 0.005444598256 and 0.003193059935, and above a Kaggle score without public coordinates (VitalyR at 704, Cats and boxes at 759 and 966). At 759, #1418's 27.965809428794 (think-d0nk) came first, and this claim is 0.001293102803 below it; no other open entry holds a report below the standing side at 704 or 966. Nothing retained, checked or run; no ledger run; devtools.measure_identity not run.
Owner questions, as the entry's notes give them: how the Kaggle scores count in the report order (the question think-oz4f and think-d0nk hold); at 759, whether #1418's 759 is recorded as an earlier step with this one after it, or this one in its place as the issue says; credit for packings built on prvsiyan's public 704 (after JoeGun and emanuelemiranda) and samanyu1808's public 904 (and the others of credits.csv), with Claude Opus 5.6 disclosed by the source; the kind, a new packing or a refinement, the 704 through the 759; the licences (CC BY 4.0 for goodpjw2008's dataset by the folder's notices, MIT for the repository) and retention; and the path into the partition (think-31o1).
Pricing: 1,001,212 pairs on main's two exact routes and the #1318 packet's clean-room verifier on the three .pin files, of the order of ten CPU-minutes by #1418's review (38 CPU-minutes for 3,992,205 pairs with controls); contraction_margin and measure_identity minutes more; retention about 1.5 MB. No tool is missing.
The author's statements about #1418 ("replaces my longer one") and #1432 ("shorter than the public one I pointed to") are recorded as facts in #1455's notes only; #1418's and #1432's entries are untouched, and #1432 is not added to the record.

Draft acknowledgement for jlevy/squares#1455, rendered on 2026-12-25 by check_requests.draft(issue, load_register(positions=True), repository) from the lane-p-1225b tree at efc0999346 (the same text as at 35ecb91e2f). NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(704) ≤ 26.955486382570, rounded up at 12 places, by an exact rational packing of side 269554863825697452091/10^19 = 26.9554863825697452091 (certificates/n704.pin), stated as 0.00269319 below the SquareMath value of 25 December 2026, 0.00164471 below the best public coordinates found, and 0.00077451 above the Kaggle per-puzzle leaderboard's 26.954711874422 (VitalyR), whose coordinates are not public; made from the 759 of the same folder by removing one layer of 55 squares, then searched and optimized again: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates; credit for a packing that descends, through the 759, from prvsiyan's public 704; whether it is a new packing or a refinement of that 704, which the record does not hold; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-yvvo).
- s(759) ≤ 27.964516325992, rounded up at 12 places, by an exact rational packing of side 13982258162995716229/(5·10^17) = 27.964516325991432458 (certificates/n759.pin), stated as 0.00544460 below the SquareMath value of 25 December 2026, 0.00124263 below the best public coordinates found, and 0.00217356 above the Kaggle per-puzzle leaderboard's 27.962342769070 (Cats and boxes), whose coordinates are not public; made from prvsiyan's public packing of 704 (after JoeGun and emanuelemiranda) by inserting one layer of 55 squares, then searched and optimized again: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against the same author's earlier 759 of #1418 (think-d0nk) and against a Kaggle score without public coordinates; credit for a packing built on prvsiyan's public 704; the kind of the result; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-yvvo).
- s(966) ≤ 31.563159365002, rounded up at 12 places, by an exact rational packing of side 63126318730003861173/(2·10^18) = 31.5631593650019305865 (certificates/n966.pin), stated as 0.00319306 below the SquareMath value of 25 December 2026 and below the best public coordinates found, and 0.00127722 above the Kaggle per-puzzle leaderboard's 31.561882146214 (Cats and boxes), whose coordinates are not public; made from samanyu1808's public packing of 904, which several others improved, by inserting one layer of 62 squares, then searched and optimized again, with 330 of its 358 tilted squares within 0.12 of a position of that 904 after alignment: Triage is pending. The source is pinned and not retained, and nothing has been checked here. The order against a Kaggle score without public coordinates; credit for a packing built on samanyu1808's public 904 and the improvements of others; the kind of the result; the licences and retention; and the path into the n = 325 to 1024 partition are the owner's (think-yvvo).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

2026-12-26 01:13Z (coord-1225): the acknowledgement on #1455 is posted (issuecomment-8080976025, 01:11Z) after the deploy of 9c71cc828f (PR 1456's merge) was verified; the next records PR records it.
