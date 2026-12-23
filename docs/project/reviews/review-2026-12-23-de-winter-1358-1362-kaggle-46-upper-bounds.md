# Public Kaggle Upper Bounds at 46 Counts in Issues #1358 and #1362: Stage 4 Verification

**Date:** 2026-12-23 UTC. **Subject:** two open pointer issues filed by Joost de Winter
(`@JoostdeWinter`) carrying attached exact rational certificate archives for 46 counts
of unit squares in $[327, 993]$:

| Issue | Filed (UTC) | Counts | Archive | Archive bytes | Archive SHA-256 | Source dataset (stated) |
| ---: | --- | ---: | --- | ---: | --- | --- |
| [#1358](https://github.com/jlevy/squares/issues/1358) | 2026-12-21T08:39:18Z (archive comment 10:40:57Z) | 3 (934, 982, 993) | `Squares-1358.zip` | 255,299 | `63dad161bfaf4b9c09c38951c1af7056aa863c1bd3446346f1560cd187370218` | goodpjw2008 Union Register v234 (2026-12-20, CC BY 4.0) |
| [#1362](https://github.com/jlevy/squares/issues/1362) | 2026-12-21T12:50:07Z | 43 (327..987) | `Squares-43.1.zip` | 3,072,812 | `b015227c6d9c19e180219beadac7bd3466141762b951e0018bdda63e514be92d` | goodpjw2008 Union Register v245 (2026-12-21, CC BY 4.0) |

**Reviewed at:** `main` at `50611d022d`, against the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in `packing/storage/published-partitions.yaml`
(`manifest.json` SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`), and cross-checked
against already-verified `think-31o1` issues (`#1269` to `#1332` and `#1359` to
`#1372`).

**Workflow:** Stage 4 exact verification (`packing/campaign/result-import.md`). No
program shipped inside either zip archive was opened or run, and no Kaggle data was
fetched. All third-party witness and source files were removed after capturing compact
OR-18 receipts (`SUMMARY.json`, `custody.json`, `replay_receipts.json`). This is not a
human oversight record.

## Summary for the Author

**Verdict: all 46 packings are valid, and every one proves an exact rational upper bound
strictly below the standing witness on `main`.** Two independent exact routes decided
all 46 counts (13,100,020 unordered pairs total): this repository’s
`sqpack.witness.exact_verify` in GMP rationals over all pairs with no spatial filter
(Route 1), and the clean-room standard-library `Fraction` verifier `r1318_exact.py`
(Route 2), run both on each `Witness/v2` file and on each companion integer JSON
certificate.
The two routes and the two encodings agree identically as exact rationals on
every side, least wall clearance, least pair gap, and square corner list, with zero
Method A/B disagreements.

Key outcomes across the 46 counts:

- **Exact validity:** 46 of 46 pass Route 1 (`sqpack.witness.exact_verify`, GMP) and 46
  of 46 pass Route 2 (`r1318_exact.py`) on both the `Witness/v2` file and the integer
  JSON certificate (`encodings_equal: true` and `routes_agree_exactly: true` at all 46
  counts).
- **Gains against `main`:** 46 of 46 strictly beat the standing witness in
  `corpus/n-325-1024/witnesses/v1`. Gains range from $3.825 \times 10^{-7}$ at $n = 970$
  to $1.196 \times 10^{-2}$ at $n = 456$. Counts 605, 762, and 877 beat the standing
  integer grids ($25, 28, 30$); smaller claim-only Kaggle scores without public
  coordinates are noted in the manifest at those three counts.
  Count 738 certifies $s(738) \le 27.671404250907$, below the $27.67304120382133$
  threshold discussed in #1327.
- **12-place ceilings:** Every certified side is at most the 12-place figure stated in
  its issue or `bounds.csv`. At 45 counts the stated figure is the exact 12-place
  ceiling; at $n = 982$ (#1358), the issue body stated `31.793106496170` while the
  archive comment noted the tighter exact 12-place ceiling `31.793106496169` of the
  reconstructed certificate (`31.7931064961687077882`).
- **Overlaps with already-verified `think-31o1` issues:** 5 counts overlap
  (`762, 801, 861, 912, 978`). At `978`, #1362 strictly improves #1278 by
  `0.000022286449572395788296`. At `912`, #1362 strictly improves #1278 by
  `0.000385563563988743216107`, and #1369 is strictly tighter still than #1362 by
  `0.000099073133697194076244`. At `762`, `801`, and `861`, the later verified
  certificates in #1369 (`762, 801`) and #1367 (`861`) are strictly tighter than #1362.
  Thus **42 of the 46 counts** (all 3 of #1358 plus 39 of #1362, including `978`) are
  strictly the tightest Stage 4 verified upper bounds so far, while 4 counts
  (`762, 801, 861, 912`) are valid improvements over `main` (and #1278 at `912`) already
  superseded in side length by #1367 and #1369.
- **Controls:** `r1318_exact.py --selftest` passed 13/13. On 6 representative counts
  (327, 456, 605, 738, 912, 934), all 30/30 control documents behaved as expected on
  both routes (6 unchanged corners rewrites accepted; 24 invalid packings refused,
  including side shrunk by $10^{-9}$, uniform $1 - 10^{-9}$ scaling, tightest-pair
  planted overlap, and duplicate-square planted overlap).

| Issue | $n$ | Exact certified side $S_n$ | 12dp ceiling | R1 | R2 | Standing side on `main` | Exact gain vs `main` | Overlap / status |
| ---: | ---: | --- | ---: | --- | --- | --- | --- | --- |
| #1358 | 934 | `30.9577392790305989702` | `30.957739279031` | pass | pass | `30.960923803495452` | `0.0031845244648530298` | net-new best |
| #1358 | 982 | `31.7931064961687077882` | `31.793106496169` | pass | pass | `31.7948481073288306` | `0.0017416111601228118` | comment tightens 12dp ceiling by 1e-12 |
| #1358 | 993 | `31.9191674798635440079` | `31.919167479864` | pass | pass | `31.9191716573607881` | `0.0000041774972440921` | net-new best |
| #1362 | 327 | `18.583291474397913276583182` | `18.583291474398` | pass | pass | `18.583782194360381106376647529194...` | `0.000490719962467829793465529194...` | net-new best |
| #1362 | 330 | `18.683795337473380455566785` | `18.683795337474` | pass | pass | `18.6876528891670193` | `0.003857551693638844433215` | net-new best |
| #1362 | 334 | `18.784456694425248461423861` | `18.784456694426` | pass | pass | `18.786944251906076944251887289623` | `0.002487557480828482828026289623` | net-new best |
| #1362 | 375 | `19.855620713436548792113506` | `19.855620713437` | pass | pass | `19.8592980355267801` | `0.003677322090231307886494` | net-new best |
| #1362 | 413 | `20.816847316330239219231401` | `20.816847316331` | pass | pass | `20.8169829856171745` | `0.000135669286935280768599` | net-new best |
| #1362 | 420 | `20.956277868078906447613082` | `20.956277868079` | pass | pass | `20.9562805829513824` | `0.000002714872475952386918` | net-new best |
| #1362 | 448 | `21.683795337473430882214183` | `21.683795337474` | pass | pass | `21.6859773027746432` | `0.002181965301212317785817` | net-new best |
| #1362 | 454 | `21.793808079423262849840751` | `21.793808079424` | pass | pass | `21.7939758770515129` | `0.000167797628250050159249` | net-new best |
| #1362 | 455 | `21.816826531986362022467122` | `21.816826531987` | pass | pass | `21.8181778585143353` | `0.001351326527973277532878` | net-new best |
| #1362 | 456 | `21.834708528700672735664365` | `21.834708528701` | pass | pass | `21.8466671938861345` | `0.011958665185461764335635` | net-new best |
| #1362 | 465 | `21.990520618451361580768762` | `21.990520618452` | pass | pass | `21.9905215083358057` | `0.000000889884444119231238` | net-new best |
| #1362 | 537 | `23.68414360635920724904321` | `23.684143606360` | pass | pass | `23.6870415659319087` | `0.00289795957270145095679` | net-new best |
| #1362 | 555 | `23.983800781354280210364469` | `23.983800781355` | pass | pass | `23.9852598882725372` | `0.001459106918256989635531` | net-new best |
| #1362 | 589 | `24.764756832969578170000096` | `24.764756832970` | pass | pass | `24.7647584141686483` | `0.000001581199070129999904` | net-new best |
| #1362 | 602 | `24.970896014228651441467024` | `24.970896014229` | pass | pass | `24.9708968681667491` | `0.000000853938097658532976` | net-new best |
| #1362 | 605 | `24.999837519729405784601646` | `24.999837519730` | pass | pass | `25` | `0.000162480270594215398354` | beats grid; claim-only Kaggle score in manifest |
| #1362 | 634 | `25.68379533747357093589929` | `25.683795337474` | pass | pass | `25.685975726717117` | `0.00218038924354606410071` | net-new best |
| #1362 | 650 | `25.926736401965094668140063` | `25.926736401966` | pass | pass | `25.929804133508048` | `0.003067731542953331859937` | net-new best |
| #1362 | 685 | `26.683795337473669700287275` | `26.683795337474` | pass | pass | `26.6841436076434621` | `0.000348270169792399712725` | net-new best |
| #1362 | 738 | `27.671404250906953821606815` | `27.671404250907` | pass | pass | `27.6730412038213288` | `0.001636952914374978393185` | below #1327 threshold |
| #1362 | 740 | `27.699616083946102514666919` | `27.699616083947` | pass | pass | `27.6997481882248163` | `0.000132104278713785333081` | net-new best |
| #1362 | 747 | `27.793899263268729426292522` | `27.793899263269` | pass | pass | `27.7960058026237406` | `0.002106539355011173707478` | net-new best |
| #1362 | 762 | `27.999312454408847329889356` | `27.999312454409` | pass | pass | `28` | `0.000687545591152670110644` | beats grid; claim-only Kaggle score in manifest; #1369 tighter |
| #1362 | 795 | `28.687497497290178040861372` | `28.687497497291` | pass | pass | `28.691971585547091` | `0.004474088256912959138628` | net-new best |
| #1362 | 801 | `28.780132790270748707938096` | `28.780132790271` | pass | pass | `28.7811365227581061` | `0.001003732487357392061904` | #1369 tighter |
| #1362 | 802 | `28.787913287066659251271947` | `28.787913287067` | pass | pass | `28.7910152995078023` | `0.003102012441143048728053` | net-new best |
| #1362 | 814 | `28.943234136947118807425112` | `28.943234136948` | pass | pass | `28.944132908921757` | `0.000898771974638192574888` | net-new best |
| #1362 | 853 | `29.696918907648958532042303` | `29.696918907649` | pass | pass | `29.6991280257385554` | `0.002209118089596867957697` | net-new best |
| #1362 | 861 | `29.795880922705047199357642` | `29.795880922706` | pass | pass | `29.7961308770260458` | `0.000249954320998600642358` | #1367 tighter |
| #1362 | 863 | `29.830333112865534269231437` | `29.830333112866` | pass | pass | `29.8359470317675511` | `0.005613918902016830768563` | net-new best |
| #1362 | 873 | `29.951748165635364330757416` | `29.951748165636` | pass | pass | `29.9539062074197538` | `0.002158041784389469242584` | net-new best |
| #1362 | 877 | `29.998865135043721098119848` | `29.998865135044` | pass | pass | `30` | `0.001134864956278901880152` | beats grid; claim-only Kaggle score in manifest |
| #1362 | 912 | `30.687609589452831256783893` | `30.687609589453` | pass | pass | `30.6919010970524541` | `0.004291507599622843216107` | beats #1278; #1369 tighter |
| #1362 | 916 | `30.747386633911436974627984` | `30.747386633912` | pass | pass | `30.7488813993190022` | `0.001494765407565225372016` | net-new best |
| #1362 | 920 | `30.792516284498100143988226` | `30.792516284499` | pass | pass | `30.794848107329317` | `0.002331822831216856011774` | net-new best |
| #1362 | 929 | `30.900112027112364000000119` | `30.900112027113` | pass | pass | `30.9001254579165495` | `0.000013430804185499999881` | net-new best |
| #1362 | 967 | `31.590219409296259269228673` | `31.590219409297` | pass | pass | `31.591378150839712729960911417517...` | `0.001158741543453460732238417517...` | net-new best |
| #1362 | 968 | `31.598801627958367600000123` | `31.598801627959` | pass | pass | `31.6024799072047238` | `0.003678279246356199999877` | net-new best |
| #1362 | 970 | `31.634827397835749000043515` | `31.634827397836` | pass | pass | `31.6348277803764863` | `0.000000382540737299956485` | net-new best |
| #1362 | 975 | `31.701977889028127861946534` | `31.701977889029` | pass | pass | `31.7048631874110382` | `0.002885298382910338053466` | net-new best |
| #1362 | 978 | `31.748891296976607604211704` | `31.748891296977` | pass | pass | `31.7506695481380951` | `0.001778251161487495788296` | beats #1278 |
| #1362 | 981 | `31.781027351106120991465106` | `31.781027351107` | pass | pass | `31.7899960026182556` | `0.008968651512134608534894` | net-new best |
| #1362 | 987 | `31.854732232983331511270194` | `31.854732232984` | pass | pass | `31.8594610432148569` | `0.004728810231525388729806` | net-new best |

Every certified side $S_n$ is an exact terminating decimal (20 decimal places in #1358
with $D = 10^{19}$; 24 decimal places in #1362 with $D = 10^{24}$). At counts 327 and
967 the standing witness side is a non-terminating rational fraction, shown truncated at
30 decimal places with ellipsis; exact numerators and denominators are in
`SUMMARY.json`.

## Claims by Status

| Claim | Status | Result |
| --- | --- | --- |
| Each of the 46 files is an exact packing of $n$ unit squares in $[0, S_n]^2$ | verified here | true on Route 1 and Route 2 (both encodings), 13,100,020 unordered pairs, 0 Method A/B disagreements |
| Companion integer JSON certificates match `Witness/v2` files | verified here | true at 46 of 46 counts: identical side and four exact corners per square in file order |
| Archive `SHA256SUMS` match extracted files and bundled `witness.schema.yaml` matches `main` | verified here | true: 23/23 (#1358) and 155/155 (#1362); both schema copies match `754ddd6eea0558344c174302318ed1e7235d9665f37ef4f6fdea1f1e627664dc` |
| Each side is at most the 12-place bound stated in the issue / `bounds.csv` | verified here | true at 46 of 46 counts; exact 12dp ceiling at 45 counts and 1e-12 looser in #1358 body at 982 (tightened in the archive comment) |
| Each side strictly beats the standing witness on `main` (`corpus/n-325-1024/witnesses/v1`) | verified here | true at 46 of 46 counts; exact gains tabulated above |
| Adopting all 46 bounds introduces no neighbour monotonicity inversion across $n = 325..1024$ | verified here | true: 0 violations (including exact rational enclosure checks against algebraic neighbours $n = 331$ and $n = 449$) |
| Relationship to already-verified `think-31o1` issues (`#1269` to `#1332`, `#1359` to `#1372`) | verified here | 5 overlapping counts: #1362 beats #1278 at 912 and 978; #1367 (861) and #1369 (762, 801, 912) are strictly tighter than #1362 |
| Upstream Kaggle CSV row hashes, contributor histories, and leaderboard snapshots | not checked | no Kaggle archive or leaderboard was fetched; recorded as stated in `credits.csv` and dataset metadata |
| Author-supplied scripts (`check.py`, `corners.py`, `controls.py`, `project_replay.py`, etc.) | not checked | no third-party script was opened or executed |
| Option D contraction margin and symmetry identity vs standing witnesses | not checked | fast Stage 4 verification scope; standing witness files were not downloaded beyond `manifest.json` |

## Custody and Witness Pins

All 24 files extracted from `Squares-1358.zip` and all 156 files extracted from
`Squares-43.1.zip` are pinned by byte length and SHA-256 in `custody.json`. Every entry
in both `SHA256SUMS` manifests matched (23/23 in #1358; 155/155 in #1362). Both bundled
copies of `witness.schema.yaml` are byte-identical to
`packing/witnesses/witness.schema.yaml` (SHA-256
`754ddd6eea0558344c174302318ed1e7235d9665f37ef4f6fdea1f1e627664dc`).

| Issue | $n$ | `Witness/v2` path | Bytes | SHA-256 | Integer certificate | Bytes | SHA-256 |
| ---: | ---: | --- | ---: | --- | --- | ---: | --- |
| #1358 | 934 | `SquareMath-1358/witnesses/n-0934.yaml` | 246,172 | `ac8640afc83dcd6568551903db5b69e2e109cb31710920838aaa465f11bb5ef7` | `SquareMath-1358/integer/n-0934.json` | 52,957 | `43a38ad1e442b4d373172e89ad6ff8d0769fc2a0b2c6996f0a50a3de1dd77d26` |
| #1358 | 982 | `SquareMath-1358/witnesses/n-0982.yaml` | 251,203 | `6f36b8fbb4aef8a41b17169ecf664555e4acd25c0f1bdfec03f6b0b6bb78a1da` | `SquareMath-1358/integer/n-0982.json` | 58,432 | `6f7da93250ee3c61440eccf410886c363c6ca8793d9ebcbbfd6d309865807915` |
| #1358 | 993 | `SquareMath-1358/witnesses/n-0993.yaml` | 249,664 | `df16b0fe4c9adc023599438304cc3f76584f40e9de3cb27bc792a65000cf55c0` | `SquareMath-1358/integer/n-0993.json` | 63,473 | `b441b2768c3b1c423f31b5be0e7811e46640cd61f056ad24ec9656806d42ea64` |
| #1362 | 327 | `Squares-43/witnesses/n-0327.yaml` | 108,106 | `a4c49317879dc47bdcdb48d3fcc02822f43f932766d67cdd0c5e4e7811abe380` | `Squares-43/certificates/n-0327.json` | 22,303 | `d3b3496b773f73b91479bb0aa694fa855b22588489eecf119482043a459d7c39` |
| #1362 | 330 | `Squares-43/witnesses/n-0330.yaml` | 108,832 | `8838dcbf57bd20327d8d7a9b7e876abf30539775b49ef7153fb2805a71e73130` | `Squares-43/certificates/n-0330.json` | 23,028 | `65803750332ade9354b84936110f29787b9061f5f4a807e1e1f3f1aa2c3cdafa` |
| #1362 | 334 | `Squares-43/witnesses/n-0334.yaml` | 111,044 | `88dac609f2aff592d2d26e86be33f8f7e04325c4972ddfbb59dde226c803cedd` | `Squares-43/certificates/n-0334.json` | 25,211 | `29ec18c49535b99234bab675e420638cc727f9791004a2edf6067b19fbcbfa57` |
| #1362 | 375 | `Squares-43/witnesses/n-0375.yaml` | 122,815 | `a8e0620a65712556921555a270559b8eab43e8731350c7c006e6fdfe2504ba87` | `Squares-43/certificates/n-0375.json` | 26,813 | `e520be3b4d75cbaeef4b0ef1cf83106e442e87df6dd11fd3cc49fb0f9985098d` |
| #1362 | 413 | `Squares-43/witnesses/n-0413.yaml` | 138,038 | `ff67677693a630cb6f5a7fd0a1df84f392d3eab9349009bc5335b1faa5d4661e` | `Squares-43/certificates/n-0413.json` | 32,483 | `470ec53bd438a586cfdd61f02754cde10856298e0075517028d06f6dda2101b6` |
| #1362 | 420 | `Squares-43/witnesses/n-0420.yaml` | 139,540 | `b4f410b22dbc270b862fb7ca545f5bda7160e160df48d66e3fa13b6ac2bf7721` | `Squares-43/certificates/n-0420.json` | 32,227 | `0601307660a2af50809acd6a20caa3f9aae0d419151b588ce06a67b7ddbcd9a9` |
| #1362 | 448 | `Squares-43/witnesses/n-0448.yaml` | 148,554 | `d87cbab1ee47f82185c0a923e009830f0d709b73af1838a52719209934a98f00` | `Squares-43/certificates/n-0448.json` | 31,772 | `bf09be0eaab58a440c188800d2891b54e17feac413d49459414cd1476925f3e1` |
| #1362 | 454 | `Squares-43/witnesses/n-0454.yaml` | 149,677 | `b87d8b633cd8c8a0323d8cd3897a5b6b4cc1305df72723612fffbd502e03080c` | `Squares-43/certificates/n-0454.json` | 31,606 | `1e2c63213a99764a65b06d717ba4a68252cbe2739ed9559352ffb6945caea10c` |
| #1362 | 455 | `Squares-43/witnesses/n-0455.yaml` | 151,115 | `cedaf7d41026528a6445e9c2802d47a937a1bf6bb34961a4bcff8c3f6f00a8f7` | `Squares-43/certificates/n-0455.json` | 32,326 | `03d3e297465beeaf01023535225c1e74019ff4522ba7a9faa258c7691c1a38c9` |
| #1362 | 456 | `Squares-43/witnesses/n-0456.yaml` | 150,963 | `69ea67cd9f5c028c80b5d65bfd863041f6d12acb330686f279dbfbe8d33e3938` | `Squares-43/certificates/n-0456.json` | 32,653 | `b7d5923bf4f9e9d909c2555ba1a8dbba469e55491b78dd36967e021a2a1c5602` |
| #1362 | 465 | `Squares-43/witnesses/n-0465.yaml` | 154,257 | `29ae208a4e9a27a10f29905c18c9e1e7957e6b2448cd13d78a18db9ac4489356` | `Squares-43/certificates/n-0465.json` | 35,504 | `aab6dd3d0661be234a77cc2b8cbb9d6685e1d770baba9ac042a191c90c681724` |
| #1362 | 537 | `Squares-43/witnesses/n-0537.yaml` | 143,537 | `93d9cc53edf0eda3638eb5b96f376d6df15124c4027d16818e3be91ffa1fff02` | `Squares-43/certificates/n-0537.json` | 36,884 | `c16ebd7a02bea6124f33446a1c343e722840fa1eed6538684343ef2c2a124bf4` |
| #1362 | 555 | `Squares-43/witnesses/n-0555.yaml` | 182,744 | `d12410b84a58dd4b45a2c92cd4c5f55e202d26a4ba5105338e028288ac838719` | `Squares-43/certificates/n-0555.json` | 38,859 | `a4f9ac7ef96c45448a3bc870ecd7a653e84fffbf27921913e5800a454ea824a4` |
| #1362 | 589 | `Squares-43/witnesses/n-0589.yaml` | 195,591 | `05db27524e4c5a91044d8cf3906bb92091f99bbba024ccdb47872ef9a4d4646b` | `Squares-43/certificates/n-0589.json` | 45,185 | `42ea50b4a7a0f1a1dcd44e09c765bc6b151c7ee1a0a158929a8a68c7679cab96` |
| #1362 | 602 | `Squares-43/witnesses/n-0602.yaml` | 198,030 | `344f007e4003997b0d4d51753e796ca799236f229dac5e1c88a94c141aea73b2` | `Squares-43/certificates/n-0602.json` | 43,794 | `25386bd000c55ae4caaad650e9c084a9d9429893f04a6b552353f911be231c37` |
| #1362 | 605 | `Squares-43/witnesses/n-0605.yaml` | 200,305 | `df064c49862e2538ad1098cde5d3f3f487f932e9221be277e145e51f270630ae` | `Squares-43/certificates/n-0605.json` | 42,921 | `db4dc6a0177c65d93a9bbc7b7bc47ab14ed47a63c396b29f6856fffaba092ecb` |
| #1362 | 634 | `Squares-43/witnesses/n-0634.yaml` | 210,018 | `287a487703b99a7495dda5b9bc1c9fe118ae7b8354c033ea170cc55a15f7bc79` | `Squares-43/certificates/n-0634.json` | 45,486 | `419837f4440ad02664a9cd1e1d93852bad07882f80af7771c8e2cc45061f9b33` |
| #1362 | 650 | `Squares-43/witnesses/n-0650.yaml` | 214,261 | `5b3eb4d7daccc1bf1be12372f93e630bb539591f3323f8b11a59cf2cba029abb` | `Squares-43/certificates/n-0650.json` | 47,959 | `8b026a416c0d15e2f1a0000dabcfe16daf5e0254b77a2fd3fde74ae5abda18e7` |
| #1362 | 685 | `Squares-43/witnesses/n-0685.yaml` | 217,515 | `694efd181a5050b82b3e7cc18dd2c95df1f24716bf480fbf189e2fce07693cab` | `Squares-43/certificates/n-0685.json` | 48,422 | `58c99b4ae0b420ccc34669228d01322fc5db097faecc4f01a76f2ed92cfd7f89` |
| #1362 | 738 | `Squares-43/witnesses/n-0738.yaml` | 242,835 | `1b9806065091c635eaa901d6293954b409f936a1ddc05bfc5427966fdc1e7082` | `Squares-43/certificates/n-0738.json` | 55,355 | `5840ee33a35f659d20c30c5037be8100541e9fbf2ba25208474819527bde2afc` |
| #1362 | 740 | `Squares-43/witnesses/n-0740.yaml` | 244,892 | `25ea7cd226805670ec5884adf8a9a43c18f7d777b190cd3123258507bc3588a2` | `Squares-43/certificates/n-0740.json` | 55,076 | `cf5532dde3f836f933df2dc8455c28fa9826bb35c8c83ca91195f4ac497e9f70` |
| #1362 | 747 | `Squares-43/witnesses/n-0747.yaml` | 245,700 | `48ebd8758db075170c1fcac364eeafdca24804e0746f57f8c0ee990cfcc81909` | `Squares-43/certificates/n-0747.json` | 51,909 | `a2ecac3d960e2771bf7fe405ee0bd29257fb34671de3b36b11fa88e9e695866a` |
| #1362 | 762 | `Squares-43/witnesses/n-0762.yaml` | 251,958 | `d529324836e317908bf3bf3a85e7d672c9e11a3e24af075fbbcb284c41208320` | `Squares-43/certificates/n-0762.json` | 54,099 | `3c8f40df998381a8c593a206e5fe002a5ea2f676b837d889befc7c3fd6a7fdf7` |
| #1362 | 795 | `Squares-43/witnesses/n-0795.yaml` | 263,571 | `b532c0b17c66f1b513859283be3c42ae5d9e71d662b374662ddd0c57fb9dbc3f` | `Squares-43/certificates/n-0795.json` | 57,043 | `4818f5dfa61f4c9fea1485508226f9ce4feec1dccb714ed051edbba1923d78f2` |
| #1362 | 801 | `Squares-43/witnesses/n-0801.yaml` | 238,453 | `bdf2cb68f3112e07251044c65a5717172f7e79669ce797094db75f378ecbcb9a` | `Squares-43/certificates/n-0801.json` | 58,249 | `f66b7961b1ccbdb001616c42f6492c75133d32e1ec7584c42a92a6209316b87e` |
| #1362 | 802 | `Squares-43/witnesses/n-0802.yaml` | 264,349 | `8e497d2bab9b318f8467ab76dc3cfe928bb861128d2c04fac268c6a0ad687edd` | `Squares-43/certificates/n-0802.json` | 55,272 | `e3ddc7bff75d7508624dd2e32e567e4ca9b9f80add98cce25009485fe630ac31` |
| #1362 | 814 | `Squares-43/witnesses/n-0814.yaml` | 270,500 | `fab4ec7dfb3904dc12901d164b892b779d03633fd702ee2bd9c25a1fa481db0a` | `Squares-43/certificates/n-0814.json` | 62,317 | `f7ae8ec23925950d2e292fd3c0f9e88f35e92232949dc155e22ad2177da0e625` |
| #1362 | 853 | `Squares-43/witnesses/n-0853.yaml` | 281,461 | `189c5803ac6ec4fe826f1c2f326e8cedc6ec289c5902b1f8e1ee7e28bdb4d635` | `Squares-43/certificates/n-0853.json` | 60,286 | `61eb201e52c1d02427acc129695009e9539c6f474efa64770d37e351a2bd8010` |
| #1362 | 861 | `Squares-43/witnesses/n-0861.yaml` | 283,111 | `981bcb7a3a6294ba235623ae2c537be5306572d3467c0ece8bd612123ce796ad` | `Squares-43/certificates/n-0861.json` | 60,076 | `146426851b4e307f5213f91d35dbc37fd42e56910eb8ea27be532e3c7d4a22ca` |
| #1362 | 863 | `Squares-43/witnesses/n-0863.yaml` | 271,422 | `9f27ee93f7e951cd7f1aea1619c4bb9affbd46667be56670cc02ad2c89237e49` | `Squares-43/certificates/n-0863.json` | 62,630 | `7c4bf44f67873ebda48f287aef3580c2295c2f9e1bc71ec497e3842d82bcfec3` |
| #1362 | 873 | `Squares-43/witnesses/n-0873.yaml` | 288,044 | `5ae7606a9c8c50478487f07ce40815da291be837e68ca2a11a96362aac18e3ee` | `Squares-43/certificates/n-0873.json` | 62,683 | `6ea355c7a7fd6ebd57234b929c54f40e9cd86dd36c0beab8b36c8a3d1b1c8bb0` |
| #1362 | 877 | `Squares-43/witnesses/n-0877.yaml` | 288,519 | `4741d408c6051f47d7022d53e767040613ecf5eecd17925d9bde2a8133ed4af2` | `Squares-43/certificates/n-0877.json` | 61,473 | `dadc755a305facec74437d2a9e7bde057474eeabf65f223a04e2a9cffd0bdf7e` |
| #1362 | 912 | `Squares-43/witnesses/n-0912.yaml` | 300,879 | `fa5a5326ba28c10cae0d407f2990ac4b18de24e7ba1806a5f46a8dbba4183021` | `Squares-43/certificates/n-0912.json` | 64,607 | `65394ce2f08694f4f2f8bb7160f08a9904518c43b0eb125a8fb02da13f37df63` |
| #1362 | 916 | `Squares-43/witnesses/n-0916.yaml` | 303,508 | `87300772e21e384867b2f23442e64219879e683797a753bf610d6da0562ad44d` | `Squares-43/certificates/n-0916.json` | 70,411 | `93a149e3f9336b882b6f20ba9b2b6ddc98cf101050fb66c756d9ce073d8fb771` |
| #1362 | 920 | `Squares-43/witnesses/n-0920.yaml` | 301,053 | `761ca5acfe9d801e403869318c2a8f2ff29aabb52f6fbfc3b3e13fece79822bd` | `Squares-43/certificates/n-0920.json` | 63,753 | `0832eafe585f92c29c01b3e54b88285fa6ab38c11a503738d23e31242af6517d` |
| #1362 | 929 | `Squares-43/witnesses/n-0929.yaml` | 204,493 | `b4fbb507ed3a45d1090e341dbc86d1cf171671e80253b25dcc1eeb067a09bf73` | `Squares-43/certificates/n-0929.json` | 61,373 | `4f39bcf7e7d0351bcda446102e69e6d819527f561bb8396ac68434f9aee09d79` |
| #1362 | 967 | `Squares-43/witnesses/n-0967.yaml` | 286,852 | `ab73b635e4a8245ddb398d7f3f6ac27ed7d662a1c1e8ebbfccff6f4cd5e95102` | `Squares-43/certificates/n-0967.json` | 67,109 | `e526c46baee01f7f5a2ac901e0bc28affdbf1a7c762c825637502b45ce6f3235` |
| #1362 | 968 | `Squares-43/witnesses/n-0968.yaml` | 168,377 | `d3c3798d994c55cb5c6c7cecde94aee373a1f8fc88c23cc87d0cbe498699cee9` | `Squares-43/certificates/n-0968.json` | 58,698 | `fa001bae24b200cb3e68277b9ce9c73625d455644908523e70c14c2b2865158a` |
| #1362 | 970 | `Squares-43/witnesses/n-0970.yaml` | 253,299 | `d07c5f185919f93b24f3d67044ad0a60468a57a7b5d1ff397ee38da536a05132` | `Squares-43/certificates/n-0970.json` | 64,185 | `9c6db141ce6cc359cbd1674246f024c28a4598f0d6bad9ed85d19a4b7b381d12` |
| #1362 | 975 | `Squares-43/witnesses/n-0975.yaml` | 319,944 | `29e28dbe47d851d9d5a23743d40575fab6450b43c104160c0fa4dd38faa8d4d3` | `Squares-43/certificates/n-0975.json` | 68,944 | `ff0adda8779687ce8b25df0c7113b8a95920f82635ff811cfea050ca2fff421f` |
| #1362 | 978 | `Squares-43/witnesses/n-0978.yaml` | 324,456 | `7fd6c0ecd5159a53d1203adcd63b41b55236657b7a5af8f4d48f5c43b3ae23c6` | `Squares-43/certificates/n-0978.json` | 69,386 | `6a874554b1755c10697bc4eddc5d37abb31dd82fda19adc70fa5ced0851faf27` |
| #1362 | 981 | `Squares-43/witnesses/n-0981.yaml` | 323,363 | `8e889e6856c4ceac833df0302423c63477b3c5476170bb291531ca71a5a9fa74` | `Squares-43/certificates/n-0981.json` | 73,456 | `676d0a884bd45bc6f6931775d5ad3e3fe0381fd1e1c3e110f812b7f98698e22b` |
| #1362 | 987 | `Squares-43/witnesses/n-0987.yaml` | 305,160 | `e804e66b1ef175703898e9d933762d88698b1974b7c46d81d02271ba4e90f0e2` | `Squares-43/certificates/n-0987.json` | 67,954 | `43004b7572daff0d00e3dccc33282dc7ed7e7bd0ae6d9722cd0631ddf00cb067` |

## Exact Verification

### Number System and Encodings

All 46 certificates are strictly rational.
Each integer JSON certificate stores `n`, side numerator `S`, common denominator `D`
($10^{19}$ for the 3 counts of #1358; $10^{24}$ for the 43 counts of #1362), and `tiles`
rows `[x, y, t]` defining centre $(x/D, y/D)$ and exact unit basis vector
$((D^2 - t^2)/(D^2 + t^2),\ 2Dt/(D^2 + t^2))$. Each `Witness/v2` file is JSON-compatible
YAML in `center-basis` form with `softschema.schema` set to `../witness.schema.yaml`.

### Route 1 and Route 2

- **Route 1 (`sqpack.witness.exact_verify`, GMP):** Each `Witness/v2` file was parsed
  with `sqpack.witness.load_yaml`, schema-validated against this repository’s own
  `packing/witnesses/witness.schema.yaml` (never the archive copy), and verified with
  `exact_verify(witness, rational_backend="gmp")` across all $n(n-1)/2$ unordered pairs
  with no spatial filter and no tolerance.
- **Route 2 (`r1318_exact.py`, stdlib `Fraction`):** Reused unchanged from
  `packing/resources/web/de-winter-1318-review-2026-12-17/programs/r1318_exact.py`
  (SHA-256 `41bc8cff6ec1eda4b107881ce3ea68dec14ecd058e2b1b0e6208ee8ac5f55e03`). Run
  twice per count: once on the `Witness/v2` file via stdlib `json.loads` and
  `from_center_basis`, and once on the integer JSON certificate converted to `n S D` /
  `x y t` rows for `parse_pin` (sharing neither input file nor parser with Route 1).
  Every close pair is cross-checked by both Method A (separating axes) and Method B
  (exact Sutherland-Hodgman polygon clipping).

| Issue | $n$ | $D$ | Pairs tested | Touching pairs | Wall contacts | Least wall clearance | Least pair gap | A/B disagreements | Encodings equal | R1 (s) | R2w/R2c (s) |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |
| #1358 | 934 | $10^{19}$ | 435,711 | 0 | 0 | $2.636 \times 10^{-30}$ | $3.578 \times 10^{-19}$ | 0 | yes | 81.49 | 8.81 / 7.43 |
| #1358 | 982 | $10^{19}$ | 481,671 | 0 | 0 | $5.243 \times 10^{-31}$ | $4.994 \times 10^{-19}$ | 0 | yes | 78.29 | 8.19 / 7.68 |
| #1358 | 993 | $10^{19}$ | 492,528 | 0 | 0 | $2.147 \times 10^{-48}$ | $4.943 \times 10^{-19}$ | 0 | yes | 81.13 | 8.03 / 7.39 |
| #1362 | 327 | $10^{24}$ | 53,301 | 0 | 0 | $2.089 \times 10^{-33}$ | $1.127 \times 10^{-14}$ | 0 | yes | 13.91 | 2.78 / 2.45 |
| #1362 | 330 | $10^{24}$ | 54,285 | 0 | 0 | $1.778 \times 10^{-51}$ | $1.049 \times 10^{-14}$ | 0 | yes | 12.08 | 2.29 / 2.40 |
| #1362 | 334 | $10^{24}$ | 55,611 | 0 | 0 | $8.133 \times 10^{-48}$ | $1.036 \times 10^{-14}$ | 0 | yes | 12.99 | 2.73 / 2.41 |
| #1362 | 375 | $10^{24}$ | 70,125 | 0 | 0 | $3.356 \times 10^{-31}$ | $1.076 \times 10^{-14}$ | 0 | yes | 14.69 | 3.22 / 4.13 |
| #1362 | 413 | $10^{24}$ | 85,078 | 0 | 0 | $8.133 \times 10^{-48}$ | $2.008 \times 10^{-13}$ | 0 | yes | 19.15 | 3.98 / 4.45 |
| #1362 | 420 | $10^{24}$ | 87,990 | 0 | 0 | $8.133 \times 10^{-48}$ | $9.667 \times 10^{-15}$ | 0 | yes | 19.43 | 3.55 / 4.53 |
| #1362 | 448 | $10^{24}$ | 100,128 | 0 | 0 | $7.702 \times 10^{-34}$ | $1.084 \times 10^{-14}$ | 0 | yes | 22.75 | 3.73 / 4.81 |
| #1362 | 454 | $10^{24}$ | 102,831 | 0 | 0 | $1.050 \times 10^{-33}$ | $1.106 \times 10^{-14}$ | 0 | yes | 23.00 | 3.91 / 4.01 |
| #1362 | 455 | $10^{24}$ | 103,285 | 0 | 0 | $1.374 \times 10^{-33}$ | $1.126 \times 10^{-14}$ | 0 | yes | 23.61 | 3.48 / 3.92 |
| #1362 | 456 | $10^{24}$ | 103,740 | 0 | 0 | $6.214 \times 10^{-31}$ | $1.047 \times 10^{-14}$ | 0 | yes | 25.10 | 4.06 / 4.13 |
| #1362 | 465 | $10^{24}$ | 107,880 | 0 | 0 | $8.133 \times 10^{-48}$ | $7.550 \times 10^{-15}$ | 0 | yes | 22.88 | 5.08 / 4.46 |
| #1362 | 537 | $10^{24}$ | 143,916 | 0 | 14 | 0 | $9.878 \times 10^{-15}$ | 0 | yes | 21.85 | 4.07 / 3.85 |
| #1362 | 555 | $10^{24}$ | 153,735 | 0 | 0 | $6.149 \times 10^{-35}$ | $1.005 \times 10^{-14}$ | 0 | yes | 33.56 | 4.75 / 4.51 |
| #1362 | 589 | $10^{24}$ | 173,166 | 0 | 0 | $1.505 \times 10^{-45}$ | $1.052 \times 10^{-14}$ | 0 | yes | 38.50 | 4.76 / 6.61 |
| #1362 | 602 | $10^{24}$ | 180,901 | 0 | 0 | $1.904 \times 10^{-33}$ | $4.741 \times 10^{-14}$ | 0 | yes | 38.62 | 4.96 / 6.51 |
| #1362 | 605 | $10^{24}$ | 182,710 | 0 | 0 | $3.036 \times 10^{-33}$ | $9.863 \times 10^{-15}$ | 0 | yes | 45.89 | 6.55 / 8.64 |
| #1362 | 634 | $10^{24}$ | 200,661 | 0 | 0 | $1.936 \times 10^{-33}$ | $9.476 \times 10^{-15}$ | 0 | yes | 47.01 | 5.79 / 5.87 |
| #1362 | 650 | $10^{24}$ | 210,925 | 0 | 0 | $7.704 \times 10^{-34}$ | $1.026 \times 10^{-14}$ | 0 | yes | 52.41 | 5.91 / 9.46 |
| #1362 | 685 | $10^{24}$ | 234,270 | 0 | 52 | 0 | $9.476 \times 10^{-15}$ | 0 | yes | 54.09 | 6.06 / 6.05 |
| #1362 | 738 | $10^{24}$ | 271,953 | 0 | 2 | 0 | $1.008 \times 10^{-14}$ | 0 | yes | 77.49 | 8.97 / 7.43 |
| #1362 | 740 | $10^{24}$ | 273,430 | 0 | 0 | $3.997 \times 10^{-45}$ | $1.054 \times 10^{-14}$ | 0 | yes | 76.15 | 7.10 / 7.01 |
| #1362 | 747 | $10^{24}$ | 278,631 | 0 | 0 | $4.296 \times 10^{-31}$ | $1.256 \times 10^{-14}$ | 0 | yes | 75.72 | 7.10 / 6.67 |
| #1362 | 762 | $10^{24}$ | 289,941 | 0 | 0 | $1.381 \times 10^{-33}$ | $9.286 \times 10^{-15}$ | 0 | yes | 81.72 | 7.23 / 6.87 |
| #1362 | 795 | $10^{24}$ | 315,615 | 0 | 0 | $1.549 \times 10^{-33}$ | $9.120 \times 10^{-15}$ | 0 | yes | 98.13 | 8.17 / 10.41 |
| #1362 | 801 | $10^{24}$ | 320,400 | 0 | 2 | 0 | $1.014 \times 10^{-14}$ | 0 | yes | 92.02 | 9.34 / 8.99 |
| #1362 | 802 | $10^{24}$ | 321,201 | 0 | 0 | $1.043 \times 10^{-33}$ | $8.095 \times 10^{-15}$ | 0 | yes | 103.71 | 8.24 / 9.73 |
| #1362 | 814 | $10^{24}$ | 330,891 | 0 | 0 | $3.339 \times 10^{-25}$ | $1.085 \times 10^{-14}$ | 0 | yes | 104.98 | 14.90 / 13.95 |
| #1362 | 853 | $10^{24}$ | 363,378 | 0 | 0 | $3.048 \times 10^{-30}$ | $9.279 \times 10^{-15}$ | 0 | yes | 112.47 | 15.09 / 14.26 |
| #1362 | 861 | $10^{24}$ | 370,230 | 0 | 0 | $6.220 \times 10^{-34}$ | $1.013 \times 10^{-14}$ | 0 | yes | 114.71 | 12.54 / 14.69 |
| #1362 | 863 | $10^{24}$ | 371,953 | 0 | 0 | $8.133 \times 10^{-48}$ | $2.043 \times 10^{-13}$ | 0 | yes | 92.86 | 12.16 / 13.15 |
| #1362 | 873 | $10^{24}$ | 380,628 | 0 | 0 | $4.573 \times 10^{-30}$ | $9.670 \times 10^{-15}$ | 0 | yes | 104.61 | 12.66 / 15.06 |
| #1362 | 877 | $10^{24}$ | 384,126 | 0 | 0 | $3.775 \times 10^{-32}$ | $1.229 \times 10^{-14}$ | 0 | yes | 94.18 | 11.32 / 13.38 |
| #1362 | 912 | $10^{24}$ | 415,416 | 0 | 0 | $1.261 \times 10^{-32}$ | $9.091 \times 10^{-15}$ | 0 | yes | 111.61 | 8.99 / 9.12 |
| #1362 | 916 | $10^{24}$ | 419,070 | 0 | 0 | $1.061 \times 10^{-45}$ | $1.970 \times 10^{-14}$ | 0 | yes | 105.84 | 9.06 / 13.61 |
| #1362 | 920 | $10^{24}$ | 422,740 | 0 | 0 | $3.652 \times 10^{-30}$ | $1.042 \times 10^{-14}$ | 0 | yes | 105.13 | 9.57 / 12.06 |
| #1362 | 929 | $10^{24}$ | 431,056 | 0 | 136 | 0 | $1.023 \times 10^{-13}$ | 0 | yes | 59.82 | 6.01 / 5.47 |
| #1362 | 967 | $10^{24}$ | 467,061 | 0 | 0 | $3.500 \times 10^{-47}$ | $2.048 \times 10^{-13}$ | 0 | yes | 105.58 | 7.17 / 7.63 |
| #1362 | 968 | $10^{24}$ | 468,028 | 0 | 176 | 0 | $6.000 \times 10^{-15}$ | 0 | yes | 46.27 | 4.43 / 3.85 |
| #1362 | 970 | $10^{24}$ | 469,965 | 0 | 0 | $3.365 \times 10^{-40}$ | $1.289 \times 10^{-14}$ | 0 | yes | 92.32 | 8.56 / 7.88 |
| #1362 | 975 | $10^{24}$ | 474,825 | 0 | 0 | $1.967 \times 10^{-33}$ | $9.837 \times 10^{-15}$ | 0 | yes | 117.27 | 11.89 / 11.75 |
| #1362 | 978 | $10^{24}$ | 477,753 | 0 | 0 | $1.114 \times 10^{-33}$ | $8.780 \times 10^{-15}$ | 0 | yes | 119.03 | 13.03 / 11.68 |
| #1362 | 981 | $10^{24}$ | 480,690 | 0 | 0 | $3.500 \times 10^{-47}$ | $1.232 \times 10^{-14}$ | 0 | yes | 119.77 | 10.95 / 10.66 |
| #1362 | 987 | $10^{24}$ | 486,591 | 0 | 48 | 0 | $1.882 \times 10^{-14}$ | 0 | yes | 104.72 | 12.64 / 10.51 |

## Negative and Positive Controls

Before checking the subjects, `r1318_exact.py --selftest` passed 13/13 synthetic tests.
In addition, five whole `corners` `Witness/v2` control documents were generated and
verified on both Route 1 and Route 2 across 6 representative counts spanning both issues
and the full size range (327, 456, 605, 738, 912, 934): **30 of 30 behaved as
expected**.

| Control | Perturbation | Expected | Outcome across 6 counts (30 runs per route) |
| --- | --- | --- | --- |
| `K0_unchanged_corners` | Unchanged subject rewritten as `corners` `Witness/v2` | both accept | both accept, 6 of 6 |
| `K1_tightest_pair_overlap` | Planted overlap: one square of the tightest pair shifted toward the other by gap + $10^{-24}$ | both refuse | both refuse, 6 of 6 |
| `K2_side_shrink_1e-9` | Container side shrunk by $10^{-9}$ ($S_n - 10^{-9}$) | both refuse | both refuse, 6 of 6 |
| `K4_duplicate_square` | Planted overlap: last square replaced by first square’s corners | both refuse | both refuse, 6 of 6 |
| `K5_scale_1e-9` | All centres and container side multiplied by $1 - 10^{-9}$ while keeping exact unit squares | both refuse | both refuse, 6 of 6 |

Every invalid packing (`K1`, `K2`, `K4`, `K5`) was rejected by both Route 1 and Route 2
with zero Method A/B disagreements, confirming that neither route accepts a $10^{-9}$
side shrink, a $10^{-9}$ uniform scaling, or a planted pair overlap (and `K5` also
demonstrates that no sampled certificate carries $10^{-9}$ of uniform contraction
padding).

## Overlaps With Already-Verified `think-31o1` Issues

Cross-checking all 46 counts against every Stage 4 upper-bound review in `#1269` to
`#1332` and `#1359` to `#1372` identifies exactly 5 overlapping counts (all in #1362;
none of #1358’s three counts `934, 982, 993` overlaps):

| $n$ | #1362 exact side | Prior verified issue | Prior exact side | Comparison (#1362 vs prior) | Exact absolute difference |
| ---: | --- | --- | --- | --- | --- |
| 762 | `27.999312454408847329889356` | #1369 (`cubres`) | `27.996091747008558488561942` | **#1369 tighter** | `0.003220707400288841327414` ($3.221 \times 10^{-3}$) |
| 801 | `28.780132790270748707938096` | #1369 (`cubres`) | `28.778968181869450779805921` | **#1369 tighter** | `0.001164608401297928132175` ($1.165 \times 10^{-3}$) |
| 861 | `29.795880922705047199357642` | #1367 (`JoostdeWinter`) | `29.795414630710345830384583608889328433193681504` | **#1367 tighter** | `0.000466291994701368973058391110671566806318496` ($4.663 \times 10^{-4}$) |
| 912 | `30.687609589452831256783893` | #1278 (`JoostdeWinter`) | `30.68799515301682` | **#1362 tighter** | `0.000385563563988743216107` ($3.856 \times 10^{-4}$) |
| 912 | `30.687609589452831256783893` | #1369 (`cubres`) | `30.687510516319134062707649` | **#1369 tighter** | `0.000099073133697194076244` ($9.907 \times 10^{-5}$) |
| 978 | `31.748891296976607604211704` | #1278 (`JoostdeWinter`) | `31.74891358342618` | **#1362 tighter** | `0.000022286449572395788296` ($2.229 \times 10^{-5}$) |

- **Net-new Stage 4 best counts (42 of 46):** all 3 counts of #1358 (`934, 982, 993`)
  plus 39 counts of #1362 (38 counts with no overlap plus `978`, where #1362 beats #1278
  by $2.229 \times 10^{-5}$).
- **Superseded by later verified submissions (4 of 46):** `762` (#1369 tighter by
  $3.221 \times 10^{-3}$), `801` (#1369 tighter by $1.165 \times 10^{-3}$), `861` (#1367
  tighter by $4.663 \times 10^{-4}$), and `912` (#1369 tighter by
  $9.907 \times 10^{-5}$, while #1362 itself improves #1278 by $3.856 \times 10^{-4}$).
  Note that #1362 was filed on 2026-12-21, a day before #1367 and #1369 (2026-12-22);
  report-order disposition remains with the owner.

## Comparison With `main` and Neighbour Monotonicity

All 46 standing witnesses in `corpus/n-325-1024/witnesses/v1` are rational.
Every certified side in #1358 and #1362 is strictly below the standing side in
`manifest.json`:

- **Largest gain:** $n = 456$ (`0.011958665185461764335635`, $1.196 \times 10^{-2}$).
- **Smallest gain:** $n = 970$ (`0.000000382540737299956485`, $3.825 \times 10^{-7}$),
  still well above the archive’s stated $10^{-8}$ threshold.
- **Grid-beating counts (`605, 762, 877`):** Each strictly beats the canonical integer
  grid ($25, 28, 30$). The manifest carries Kaggle claim-only notes without public
  coordinates at all three counts (`24.99912593654495` at 605, `27.995547022329074` at
  762, and `29.997327002307184` at 877), all smaller than the certified sides here, so
  these certificates improve the verified lane only (and at 762, #1369 is tighter
  still).
- **Neighbour monotonicity:** Checked across all 700 counts ($n = 325..1024$) of
  `manifest.json`, including exact rational enclosures for the two adjacent algebraic
  standing witnesses ($n = 331$ at $18 + \tfrac{1}{2}\sqrt{2} > 18.707$ vs new $n = 330$
  at $18.6838$, and $n = 449$ at $21 + \tfrac{1}{2}\sqrt{2} > 21.707$ vs new $n = 448$
  at $21.6838$) and adjacent pairs inside the 46 (`454, 455, 456`; `801, 802`;
  `967, 968`). Result: **0 monotonicity violations**.

## Attribution and Licence Notes

Recorded as stated in the issues, READMEs, `credits.csv`, dataset metadata, and bundled
licence notices; upstream Kaggle files were not fetched.

- **Source dataset licence:** Both archives reconstruct coordinates from `goodpjw2008`,
  *Squares in Squares Union and Register Packings* (Kaggle dataset version 234 of 20
  December 2026 for #1358; version 245 of 21 December 2026 for #1362), published under
  **CC BY 4.0** (Attribution 4.0 International).
- **Bundled notices:** Both archives include `LICENSE-Squares.txt` (this repository’s
  licence) and `LICENSE_boxed_in_Apache-2.0.txt` (Apache License 2.0 notice for
  `jazivxt`’s *Boxed In* and upstream contributor listing).
  Issue #1362 additionally includes `sources/LICENSE_dewinter_MIT.txt` (MIT License,
  Copyright (c) 2026 Joost de Winter).
  Neither archive bundles the full CC BY 4.0 legal text; both link to it.
- **Filer credit and AI disclosure:** Joost de Winter (`@JoostdeWinter`) explicitly
  requests no packing credit on both issues and states that all packing credit belongs
  to the upstream contributors listed in `credits.csv`. Both issues disclose AI
  assistance (`GPT-6.3 Astra`).

| Issue | $n$ | Register origin (as stated) | Upstream credit summary (as stated in `credits.csv`) |
| ---: | ---: | --- | --- |
| #1358 | 934 | prvsiyan | prvsiyan, A Square Deal, followed by polishing by goodpjw2008 |
| #1358 | 982 | jazivxt | jazivxt, Boxed In Sub, followed by polishing by goodpjw2008 |
| #1358 | 993 | alessandro | seddik turki, followed by polishing by goodpjw2008 |
| #1362 | 327 | this notebook (Ross Wade’s hopper, from others’ layouts) | sigmaborov - Certified Contact Polish (merge + polish); jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (2.3e-05 tighter, v247); wider-move hopp … |
| #1362 | 330 | jazivxt | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 21 Dec 01:50 UTC (... |
| #1362 | 334 | this notebook (Ross Wade’s hopper, from others’ layouts) | sigmaborov - Certified Contact Polish (merge + polish); jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (1.4e-04 tighter, v247); contact polish … |
| #1362 | 375 | JoeGun (jonathan1506) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (1.9e-04 tighter, v247); contact polish here 1.7e … |
| #1362 | 413 | JoeGun (jonathan1506) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (3.5e-06 tighter, v247); JoeGun (jonathan1506) -... |
| #1362 | 420 | alessandro | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; alessandro daldossi - A few hints from 1000 square packings, 18 Dec 22:09 UTC (1.3e-07 tig … |
| #1362 | 448 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 21 Dec 01:50 UTC (... |
| #1362 | 454 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (7.6e-06 tighter, v247); jazivxt - Boxed In Sub,... |
| #1362 | 455 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; jazivxt - Boxed In Sub, 21 Dec 07:15 UTC (4.2e-05 tighter, v259); contact polish here 2.1e … |
| #1362 | 456 | jazivxt | sigmaborov - Certified Contact Polish (merge + polish); jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (4.9e-04 tighter, v247); contact polish … |
| #1362 | 465 | jazivxt | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; alessandro daldossi - A few hints from 1000 square packings, 17 Dec 04:18 UTC (4.1e-08 tig … |
| #1362 | 537 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 21 Dec 01:50 UTC (... |
| #1362 | 555 | this notebook (Ross Wade’s hopper, from others’ layouts) | sigmaborov - Certified Contact Polish (merge + polish); seddik turki (seddiktrk) - Squares in Squares: Best Packings, 18 Dec 17:11 UTC (3 … |
| #1362 | 589 | saamhm | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; alessandro daldossi - A few hints from 1000 square packings, 18 Dec 03:35 UTC (6.5e-08 tig … |
| #1362 | 602 | saamhm | sigmaborov - Certified Contact Polish (merge + polish); alessandro daldossi - A few hints from 1000 square packings, 17 Dec 03:05 UTC (3 …. |
| #1362 | 605 | this notebook (Ross Wade’s hopper, from others’ layouts) | jonathan1506 (JoeGun) - #28 Fault DP, FQ, Stretch; seddik turki (seddiktrk) - Squares in Squares: Best Packings, 18 Dec 17:11 UTC (380/38 … |
| #1362 | 634 | this notebook (Ross Wade’s hopper, from others’ layouts) | sigmaborov - Certified Contact Polish (merge + polish); cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 21 Dec 01 … |
| #1362 | 650 | prvsiyan | this notebook - small rows from five public notebooks (credited) with contact polish; qiuqiuh - Contact Audit Joint SLP, 12 Dec 15:31 UTC … |
| #1362 | 685 | this notebook (Ross Wade’s hopper, from others’ layouts) | sigmaborov - Certified Contact Polish (merge + polish); exact L-border cascade here from this notebook’s n = 634 (v252 hopper) to n = 685 … |
| #1362 | 738 | alessandro | sigmaborov - Certified Contact Polish (merge + polish); cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 20 Dec 14 … |
| #1362 | 740 | this notebook (Ross Wade’s hopper, from others’ layouts) | this notebook - hopper packing of v37, tightened by JoeGun (jonathan1506), 24 Nov 18:00 |
| #1362 | 747 | jazivxt | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (7.7e-05 tighter, v247); contact polish here 2.1e … |
| #1362 | 762 | this notebook (Ross Wade’s hopper, from others’ layouts) | jonathan1506 (JoeGun) - #28 Fault DP, FQ, Stretch; seddik turki (seddiktrk) - Squares in Squares: Best Packings, 18 Dec 17:11 UTC (380/38 … |
| #1362 | 795 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 21 Dec 01:50 UTC (... |
| #1362 | 801 | alessandro | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 20 Dec 14:11 UTC (... |
| #1362 | 802 | akibshaikh07 | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (1.1e-04 tighter, v247); wider-move hopper and co … |
| #1362 | 814 | samanyu1808 | samanyu1808 - sis-submit v2, 1 Dec; contact polish here; jazivxt - Boxed In Sub, 19 Dec 04:01 UTC (3.2e-05 tighter, v229); jazivxt - Boxe … |
| #1362 | 853 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 21 Dec 01:50 UTC (... |
| #1362 | 861 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 20 Dec 14:11 UTC (... |
| #1362 | 863 | jazivxt | Sargis Khachatryan (avazaku) - contact LP and residual search (margins); prvsiyan - A Square Deal: Research to Verified Packings, 18 Dec … |
| #1362 | 873 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - #134, 29 Nov; prvsiyan - A Square Deal: Research to Verified Packings, 18 Dec 19:57 UTC (5.5e-05 tighter, v224);... |
| #1362 | 877 | this notebook (Ross Wade’s hopper, from others’ layouts) | jazivxt - Boxed In Sub, 6 Dec 07:54 UTC (tightened this notebook’s n = 877 by 1.2e-05); wider-move hopper (4.4e-07) and contact polish (1 … |
| #1362 | 912 | this notebook (Ross Wade’s hopper, from others’ layouts) | samanyu1808 - sis-submit v2 (certified + search), 8 Dec 20:27 UTC (a new n = 912); contact polish here 6.6e-09 (v128), wider-move hopper … |
| #1362 | 916 | akibshaikh07 | Areeb Ali - Where the Last Gaps Hide, 8 Dec 14:16 UTC (7.4e-12 below v125); Evgen Dvorkin - Deep EDA & Analogies, 8 Dec 21:46 UTC (7e-13 … |
| #1362 | 920 | this notebook (Ross Wade’s hopper, from others’ layouts) | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (dataset), 20 Dec 14:11 UTC (... |
| #1362 | 929 | jazivxt | samanyu1808 - sis-submit v2, 1 Dec 23:10 KST (tightened the earlier packing of n = 929 by 5.7e-8 in score); jazivxt - Boxed In Sub, 16 De … |
| #1362 | 967 | this notebook (Ross Wade’s hopper, from others’ layouts) | sigmaborov - Certified Contact Polish (merge + polish); prvsiyan - A Square Deal: Research to Verified Packings, 18 Dec 21:04 UTC (3.7e-0 … |
| #1362 | 968 | katsudonchan | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; cosmorin - Squares in Squares Database: Best Packings 1-1000 (public dataset, version of 1 … |
| #1362 | 970 | JoeGun (jonathan1506) | this notebook - the search loop’s n = 603 and a contact-polish sweep, with the morning’s public polish steps (credited); prvsiyan - A Squ … |
| #1362 | 975 | this notebook (Ross Wade’s hopper, from others’ layouts) | this notebook - LP hopper + prvsiyan’s trust-region contact polish; jazivxt - Boxed In Sub, 20 Dec 16:08 UTC (3.4e-06 tighter, v247); cos … |
| #1362 | 978 | this notebook (Ross Wade’s hopper, from others’ layouts) | this notebook - small rows from five public notebooks (credited) with contact polish; fhjzwh - Breaking Down 22.0682 in Squares, 16 Dec 1 … |
| #1362 | 981 | jazivxt | JoeGun (jonathan1506) - Fault DP, FQ, Stretch; seddiktrk - Squares in Squares Best Packings, 15 Dec 04:39 UTC (9.8e-13 tighter, v180); Ka … |
| #1362 | 987 | akibshaikh07 | samanyu1808 - sis-submit v2, 1 Dec 23:10 KST (tightened the earlier packing of n = 987 by 5.7e-8 in score); search-loop hopper from a sto … |

## Trust Boundaries and Findings

- **Route 1** trusts CPython 3.14.7, `gmpy2`, PyYAML, and `sqpack.witness.exact_verify`.
- **Route 2** trusts CPython 3.14.7 `int` and `fractions.Fraction`, stdlib `json`, and
  `r1318_exact.py` (13/13 self-tests, 30/30 live control documents).
  On the integer JSON certificates, Route 2 shares neither input file nor parser with
  Route 1.
- **F1 (note, schema path):** All 46 `Witness/v2` files declare
  `softschema.schema: "../witness.schema.yaml"` and validate cleanly against this
  repository’s own `packing/witnesses/witness.schema.yaml` without modification.
- **F2 (note, `claim` block in submitted witnesses):** 46 of 46 submitted `Witness/v2`
  files carry a `claim` mapping (recorded in `replay_receipts.json`; an import lane sets
  `claim` metadata per policy).
- **F3 (note, slack and contacts):** Total touching pairs across all 46 packings: 0. In
  #1358 ($D = 10^{19}$), least pair gaps span $3.578 \times 10^{-19}$ to
  $4.994 \times 10^{-19}$, with 0 of 3 counts touching a wall (least wall clearance
  $2.147 \times 10^{-48}$ to $2.636 \times 10^{-30}$). In #1362 ($D = 10^{24}$), least
  pair gaps span $6.000 \times 10^{-15}$ to $2.048 \times 10^{-13}$, with 7 of 43 counts
  touching a wall (least wall clearance 0 to $3.339 \times 10^{-25}$).
- **F4 (note, #1358 `n = 982` 12dp ceiling):** The issue body reported
  `31.793106496170`; the attached certificate proves the slightly tighter ceiling
  `31.793106496169`, as noted in the author’s comment.
- **F5 (note, CC BY 4.0 and mixed upstream notices):** Import policy for CC BY 4.0
  Kaggle compilations with upstream Apache 2.0 and MIT notices (and per-count
  multi-author credit chains) is an owner decision, matching open questions 1 and 3 of
  the #1359 to #1372 review.

## What I Ran

Everything ran under CPython `3.14.7` (`packing/.venv/bin/python3 -I`) across 6 parallel
workers in 989.8 s wall time:

- `r1318_exact.py --selftest`: 13/13 passed.
- Custody and `SHA256SUMS` audit: 23/23 (#1358) and 155/155 (#1362) file digests
  verified, plus byte-identical `witness.schema.yaml` check (`custody.json`).
- Exact dual-route verification across all 46 counts (13,100,020 unordered pairs): 46/46
  passed Route 1 (`sqpack.witness.exact_verify`, GMP all-pairs), 46/46 passed Route 2 on
  `Witness/v2`, 46/46 passed Route 2 on integer JSON certificates, 46/46 exact agreement
  and identical corners (`SUMMARY.json`, `replay_receipts.json`).
- Negative and positive controls on 6 counts (327, 456, 605, 738, 912, 934): 30/30 as
  expected on both routes.

## Relation to the Import

This Stage 4 review modifies no tracked repository file, no registry, and no published
partition. Per OR-18, only compact receipts and this report are staged; extracted
third-party archives and witness bytes were removed after verification.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
