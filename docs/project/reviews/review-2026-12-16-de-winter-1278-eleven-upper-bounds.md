# Joost de Winter’s Eleven Upper Bounds Between 343 and 1000 (#1278): Stage 4 Mathematical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1278](https://github.com/jlevy/squares/issues/1278) (“Smaller certified upper bounds
for eleven counts between 343 and 1000 (pinwheels and recombinations)”, filed
2026-12-16T08:13:30Z by Joost de Winter, `@JoostdeWinter`, no comments when first read).
It asks for upper bounds at
$n = 343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000$, backed by two folders of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/52aabe548c21d02b9b0641a447d71b437c7c0aca)
at commit `52aabe548c21d02b9b0641a447d71b437c7c0aca`:

- `pinwheels_dec16/` for the eight counts 343, 421, 556, 707, 876, 937, 999 and 1000: a
  `.pin` certificate and a `Witness/v2` file each, with three programs;
- `n735_n912_n978/` for 735, 912 and 978: a `Witness/v2` file each, with one program.

| Witness file | Bytes | SHA-256 |
| --- | ---: | --- |
| `pinwheels_dec16/witnesses/n0343.yaml` | 193,275 | `c704dad4216a820ef07396db4b01f0bceaddfd7d2e3fb31ac2158d9f00484e14` |
| `pinwheels_dec16/witnesses/n0421.yaml` | 340,711 | `b73f71e75a33feeab308c54c3683fe8880254917f60549726800f357ca4eef8b` |
| `pinwheels_dec16/witnesses/n0556.yaml` | 315,435 | `c25c4236eb31a24dce9979b92702ae44b7a9becb9bcccf97d62bccd284140297` |
| `pinwheels_dec16/witnesses/n0707.yaml` | 134,962 | `dccb157a17d3dc9103fecac5bf7dec2c7b8d970386c5e935764e53291a2341b4` |
| `n735_n912_n978/witnesses/n0735.yaml` | 177,039 | `09b2ad131e6edd50cd219dfdbf5e9404b0efa94f4587ba31a6e3166248d5bb56` |
| `pinwheels_dec16/witnesses/n0876.yaml` | 147,808 | `72ae42cbca733732788c408fd02fb862a15ff42697e80e33ba5af527f0189a4d` |
| `n735_n912_n978/witnesses/n0912.yaml` | 136,522 | `57057432c2b323f86a02feff3cf8fc525db09ea050dcbf224ff916c05c5d2dc2` |
| `pinwheels_dec16/witnesses/n0937.yaml` | 487,498 | `a5356148b97f0452243a2531dc22b04c77991dcc99c75cbfd77e904accbce465` |
| `n735_n912_n978/witnesses/n0978.yaml` | 149,502 | `075a11058bf69d81fe1e7ccf71b323130e5c6410b4b8759e43123d186a2aee51` |
| `pinwheels_dec16/witnesses/n0999.yaml` | 171,408 | `33e9b20023de573ef67e11145fb68bd1b85e90786144843cb316fa74a83be5c1` |
| `pinwheels_dec16/witnesses/n1000.yaml` | 551,339 | `f6ad5a73aad2badaf92642985aa30e17c29a662a41f88d8607a0270416654e88` |

All 30 files of the two folders and the root `LICENSE` are pinned by byte length, Git
blob and SHA-256 in
[`out/custody.json`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/out/custody.json).
The issue states no digests, so custody pins what was read and compares it with nothing.

**Two versions of six counts.** At 2026-12-16T09:02:47Z, a minute after the first pass
froze its findings (`c70994e5da`), the author commented that improved packings at 421,
707, 876, 937, 999 and 1000 replace the certificates and witness files in
`pinwheels_dec16/`. Everything from here to the end of
[Comparison With the Record on `main`](#comparison-with-the-record-on-main) is the first
pass, at the commit above, and is kept as written apart from the subsection of the
summary that names the replacements.
[Second Pass](#second-pass-the-six-replaced-pinwheels) verifies the six replacements at
commit `84c36205cc245aacaa4a47dc537f0715bb26b8ed` the same way.
The files at 343, 556, 735, 912 and 978 are byte-identical at both commits.

**Three versions of three counts.** At 2026-12-16T10:15:56Z the author commented again:
the packings at 421, 876 and 999 are replaced once more.
[Third Pass](#third-pass-the-three-pinwheels-replaced-again) verifies those three at
commit `8a6dbbf6889ffd0d731dee3c0ee4f3cc78ba67f8` the same way, and changes nothing in
the first two passes apart from the places that name it.
The files at 343, 556, 707, 735, 912, 937, 978 and 1000 are byte-identical at the second
and third commits.

**Four versions of 876, three of 937.** At 2026-12-16T17:44:49Z the author commented a
third time: the packings at 876 and 937 are replaced again.
[Fourth Pass](#fourth-pass-the-two-pinwheels-replaced-again) verifies those two at
commit `4d837b7774be62fbf86707f1e17df99a9ce4fee7` the same way, and changes nothing in
the first three passes apart from the places that name it.
The files at 343, 421, 556, 707, 735, 912, 978, 999 and 1000 are byte-identical at the
third and fourth commits.

**Reviewed at:** `main` at `22987ee03e`, and the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`tree_sha256` `c1f5c787a1d4ab64ade33b9a717a76724fee88db80179658c8dec0a33d9e596a`),
which is where this repository holds its known-best packings above 324. The second pass
ran with `main` at `a6bf72dca8`, the third with `main` at `2dd2058b57` and the fourth
with `main` at `7ee3f3cc5a`; that pin is unchanged at all three.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1278` (bead `think-uq5s`). The issue says GPT-6.3
Astra did the work, and the source commits carry `Co-Authored-By: Claude Opus 5.5`
trailers, so this reviewer shares a system family with the trailer (finding F6). The
lane froze its plan and controls (`e53d1a61a9`), then its clean-room checker and driver
(`6edc0ab06f`), then its receipts and findings (`c70994e5da`), before writing this
document. Programs, digests and receipts are in
[`packing/resources/web/de-winter-1278-review-2026-12-16/`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/README.md).
The third pass was run by the follow-up lane `lane-r1278c` on the same bead, with the
same checkers, after reading the first two; it froze its receipts and findings
(`2256316afb`) before writing its section.
The fourth pass was run by the lane `lane-r1302` (bead `think-kjs8`), again with the
same checkers and after reading the first three; it froze its receipts and findings
(`fed4eaf4bf`) before writing its section.
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: all eleven packings are valid, and each proves the upper bound the issue
states.** Two exact routes decided every file: this repository’s
`sqpack.witness.exact_verify` over all pairs in GMP rationals, and a verifier this lane
wrote from the witness schema alone before fetching your repository.
They agree exactly on the side, the least wall clearance and the least pair gap of every
file. Your own programs were read and were not run.

Every side below is an exact terminating decimal.
“Standing side” is the exact side of the witness this repository holds at that count;
the margin is their exact difference.

| $n$ | Exact certified side $S$ | Issue’s bound (12 places, rounded up) | $S \le$ issue’s bound | Standing side on `main` | Exact margin | Verdict |
| ---: | --- | ---: | --- | --- | ---: | --- |
| 343 | `18.973352742315896122621838514609…` (74 places) | `18.973352742316` | yes, exact ceiling | `18.9755916434885999` | `0.002238901172703777…` | pass |
| 421 | `20.969502679608780559361279807054…` (74 places) | `20.969502679609` | yes, exact ceiling | `20.9723433958065642` | `0.002840716197783640…` | pass |
| 556 | `23.991916564341620761177690895315…` (74 places) | `23.991916564342` | yes, exact ceiling | `23.9954643340328167` | `0.003547769691195938…` | pass |
| 707 | `26.99333557963480576` | `26.993335579635` | yes, exact ceiling | `26.9951251454323376` | `0.00178956579753184` | pass |
| 735 | `27.598709869298921444685905056558557593` | `27.598709869299` | yes, exact ceiling | `27.6002422853147094` | `0.001532416015787955…` | pass |
| 876 | `29.9892756717218624` | `29.989275671722` | yes, exact ceiling | `29.9933577094396452` | `0.0040820377177828` | pass |
| 912 | `30.68799515301682` | `30.687995153017` | yes, exact ceiling | `30.6919010970524541` | `0.0039059440356341` | pass |
| 937 | `30.993109385809058769928125446951…` (73 places) | `30.993109385810` | yes, exact ceiling | `30.9997513292432128` | `0.006641943434154030…` | pass |
| 978 | `31.74891358342618` | `31.748913583427` | yes, exact ceiling | `31.7506695481380951` | `0.0017559647119151` | pass |
| 999 | `31.994506042775296` | `31.994506042776` | yes, exact ceiling | `31.9950431627126191` | `0.0005371199373231` | pass |
| 1000 | `31.996913641176424891027348986401…` (74 places) | `31.996913641177` | yes, exact ceiling | `32` (integer grid) | `0.003086358823575108…` | pass |

The five sides shortened with an ellipsis, in full:

- 343: `18.97335274231589612262183851460924023426282025494933890016307722646203609296`
- 421: `20.96950267960878055936127980705406725250927665712969489368478221684094800666`
- 556: `23.99191656434162076117769089531554616834371396140986696810600094913110435923`
- 937: `30.9931093858090587699281254469519461934621884453121744128012595167069454439`
- 1000: `31.99691364117642489102734898640136116931359268558625853460404922185317827447`

Three things for you to know:

- **Eight of your eleven witness files do not load here as submitted (F1).** The files
  under `pinwheels_dec16/witnesses/` have no `claim` block, which this repository’s
  `Witness/v2` schema requires, so `sqpack.witness.load_witness` refuses them before any
  geometry is read. `to_witness.py` writes none.
  The geometry is sound: with a claim block added in memory, and no coordinate touched,
  the same loader and verifier accept all eight.
  The three files under `n735_n912_n978/witnesses/` load as they are.
- **At 1000 your comparison figure is not a bound this repository holds (F2).** The
  witness on record at 1000 is the integer grid of side 32. Your `31.996998725105` is
  the side-only Kaggle figure that the partition’s manifest carries as a note, with no
  coordinates. Against the record your margin is `0.003086358824`; against that figure it
  is the `0.000085083929` you state.
  At the other ten counts your “current bound” is the standing side to within $10^{-12}$
  (F3).
- **Your `.pin` certificates and your witness files hold the same packings**, square by
  square in exact rationals, at all eight pinwheel counts.

Nine findings on the first pass: one minor (F1) and eight notes; none blocking.

### Your Six Replacements of 09:02 UTC

**Verdict: all six replaced packings are valid too, each proves the bound your comment
states, and each is smaller than the packing it replaces.** They were decided at commit
`84c36205cc245aacaa4a47dc537f0715bb26b8ed` by the same two routes, unchanged.
The verdicts above on the six first versions stand: both versions of each count are
valid packings.

| $n$ | Exact certified side, second version | Comment’s bound (12 places, rounded up) | $S \le$ comment’s bound | Below the first version by | Exact margin against the standing side | Verdict |
| ---: | --- | ---: | --- | ---: | ---: | --- |
| 421 | `20.967154020953013596529253462793…` (74 places) | `20.967154020954` | yes, exact ceiling | `0.002348658655766962…` | `0.005189374853550603…` | pass |
| 707 | `26.993277762040176051674815647505…` (74 places) | `26.993277762041` | yes, exact ceiling | `0.000057817594629708…` | `0.001847383392161548…` | pass |
| 876 | `29.9892544970738688` | `29.989254497074` | yes, exact ceiling | `0.0000211746479936` | `0.0041032123657764` | pass |
| 937 | `30.993108152816798893974228516681…` (74 places) | `30.993108152817` | yes, exact ceiling | `0.000001232992259875…` | `0.006643176426413906…` | pass |
| 999 | `31.99450463662046208` | `31.994504636621` | yes, exact ceiling | `0.00000140615483392` | `0.00053852609215702` | pass |
| 1000 | `31.996790888866861825003408883042…` (74 places) | `31.996790888867` | yes, exact ceiling | `0.000122752309563066…` | `0.003209111133138174…` | pass |

The four sides shortened with an ellipsis, in full:

- 421: `20.96715402095301359652925346279310753176453934913872753794977917671799494003`
- 707: `26.99327776204017605167481564750514792692610559497657966511991635991537592768`
- 937: `30.99310815281679889397422851668128354780289156701227885158148755278899221808`
- 1000: `31.99679088886686182500340888304297207281177802401540822374240058597504844013`

The three points above carry over: the six replaced witness files still have no `claim`
block (F10), the decrease your comment states at 1000 is again against the Kaggle figure
and is `0.003209111133` against the record (F11), and the six replaced `.pin`
certificates hold the same packings as the six replaced witness files.
Seven findings on the second pass: one minor (F10) and six notes; none blocking.

### Your Three Replacements of 10:15 UTC

**Verdict: all three packings you replaced again are valid, each proves the bound your
second comment states, and each is smaller than both earlier versions.** They were
decided at commit `8a6dbbf6889ffd0d731dee3c0ee4f3cc78ba67f8`, the head of your
repository when read, by the same two routes, unchanged.
The verdicts on the earlier versions stand: all three versions of each count are valid
packings.

| $n$ | Exact certified side, third version | Comment’s bound (12 places, rounded up) | $S \le$ comment’s bound | Below the second version by | Below the first version by | Exact margin against the standing side | Verdict |
| ---: | --- | ---: | --- | ---: | ---: | ---: | --- |
| 421 | `20.967154020947015025041890612887…` (73 places) | `20.967154020948` | yes, exact ceiling | `0.000000000005998571…` | `0.002348658661765534…` | `0.005189374859549174…` | pass |
| 876 | `29.989254462626044805624321426329…` (73 places) | `29.989254462627` | yes, exact ceiling | `0.000000034447823994…` | `0.000021209095817594…` | `0.004103246813600394…` | pass |
| 999 | `31.993784086524129770752438314057…` (74 places) | `31.993784086525` | yes, exact ceiling | `0.000720550096332309…` | `0.000721956251166229…` | `0.001259076188489329…` | pass |

The three sides in full:

- 421: `20.9671540209470150250418906128872298094412527946052709290565747326310304611`
- 876: `29.9892544626260448056243214263294835868631460755792468441834516795095310475`
- 999: `31.99378408652412977075243831405760762192442824464593119252576617081408068147`

Three things carry over or are new.
The three replaced witness files still have no `claim` block (F17). The decreases your
comment states agree with the exact margins against the record at all three counts
(F18). The three replaced `.pin` certificates hold the same packings as the three
replaced witness files.
At 421 the third version is the second with four squares moved, and at 876 the second
with every square moved by less than 0.016; at 999 it is a different arrangement (F19).
Six findings on the third pass: one minor (F17) and five notes; none blocking.

### Your Two Replacements of 17:44 UTC

**Verdict: both packings you replaced again are valid, each proves the bound your third
comment states, and each is smaller than every earlier version.** They were decided at
commit `4d837b7774be62fbf86707f1e17df99a9ce4fee7`, the head of your repository when
read, by the same two routes, unchanged.
The verdicts on the earlier versions stand: all four versions of 876 and all three of
937 are valid packings.

| $n$ | Exact certified side, newest version | Comment’s bound (12 places, rounded up) | $S \le$ comment’s bound | Below the previous version by | Below the first version by | Exact margin against the standing side | Verdict |
| ---: | --- | ---: | --- | ---: | ---: | ---: | --- |
| 876 | `29.989254462591215976125860595707…` (51 places) | `29.989254462592` | yes, exact ceiling | `0.000000000034828829…` | `0.000021209130646423…` | `0.004103246848429223…` | pass |
| 937 | `30.993108152722321063660286626599…` (52 places) | `30.993108152723` | yes, exact ceiling | `0.000000000094477830…` | `0.000001233086737706…` | `0.006643176520891736…` | pass |

The two sides in full:

- 876: `29.989254462591215976125860595707538426151118230717326`
- 937: `30.9931081527223210636602866265999577329863891750450142`

Four things carry over or are new.
The two replaced witness files still have no `claim` block (F23). The two replaced
`.pin` certificates hold the same packings as the two replaced witness files.
Your decrease at 876 is the exact margin against the record; at 937 the exact margin
rounds to `0.006643176521`, one unit in the twelfth place above the `0.006643176520` you
state (F24). Each replacement is the previous packing with squares moved a little, and
its side is shorter by less than $10^{-10}$ (F25). Six findings on the fourth pass: one
minor (F23) and five notes; none blocking.

## Claims by Status

*Decided* means decided in exact rational arithmetic by both routes, which share no
code. *Measured* means computed by a maintained repository tool that decides identity or
padding and nothing about validity.
*Read only* means read in the issue or the source and not checked.

| Claim of issue #1278 | Status | Result |
| --- | --- | --- |
| Each of the eleven files is a packing of $n$ unit squares in a square of side $S$ | decided | true, 11 of 11, on both routes, with 0 disagreements between the two pair predicates of Route 2 |
| Each stated “new bound” is at least $S$ | decided | true, 11 of 11; each is the exact 12-place ceiling of $S$ |
| Each $S$ is below the bound on record at its count | decided | true, 11 of 11, against the exact side of the standing witness |
| The stated “current bound” is the bound on record | decided | true to within $10^{-12}$ at ten counts; false at 1000 (F2, F3) |
| The stated decreases | decided | agree with the exact margin to 12 places at ten counts; at 1000 the stated decrease is against the note’s figure, not the record (F2) |
| “The files in witnesses/ use the Witness/v2 format” | decided | true of 3; the other 8 lack the required `claim` block (F1) |
| The `.pin` certificates and the witness files hold the same packings | decided | true, 8 of 8 |
| The new packings are not the standing ones with padding removed | measured | `within_margin: false` at all eleven; the gain is at least $2.4 \times 10^{6}$ times the standing witness’s contraction margin |
| Relation of each packing to the standing arrangement | measured | reported under [Identity](#identity-against-the-standing-packings); kind is not decided here |
| Each checker “uses exact arithmetic and the standard library only” | read only | true as read; the programs were not run (F5) |
| Derivations from the packings of Evan Daniel, mizeroluckygall, JoeGun, goodpjw2008 and areebbb | read only | recorded under [Stated Provenance](#stated-provenance-and-licences-found); no source packing was fetched |
| “Beats every public coordinate collection I checked that day” | read only | none of the three collections was fetched (F8) |
| Kaggle per-puzzle leaderboard comparisons of 15 December 2026 | read only | side-only scores, no coordinates (F8) |
| “GPT-6.3 Astra did the work” | read only | the commit trailers name a different system (F6) |
| No claim of global optimality | read only | none is made, and none is reviewed |

| Claim of the comment of 09:02:47Z | Status | Result |
| --- | --- | --- |
| Each of the six replaced files is a packing of $n$ unit squares in a square of side $S$ | decided | true, 6 of 6, on both routes, with 0 disagreements between the two pair predicates of Route 2 |
| Each stated “new bound” is at least $S$ | decided | true, 6 of 6; each is the exact 12-place ceiling of $S$ |
| The six are “improved”: each side is below the first version’s | decided | true, 6 of 6, by $1.2 \times 10^{-6}$ (937) to $2.3 \times 10^{-3}$ (421) |
| Each $S$ is below the bound on record at its count | decided | true, 6 of 6, against the exact side of the standing witness |
| The stated decreases “from the current SquareMath value” | decided | agree with the exact margin, rounded to nearest at 12 places, at five counts; at 1000 the decrease is against the note’s figure, not the record (F11, F12) |
| “Certificates and Witness/v2 files replaced” | decided | true of the six `.pin` files and six witness files, which hold the same packings; the witness files still lack the required `claim` block (F10) |
| “Both exact checkers pass” | read only | the programs are unchanged since the first pin and were not run |
| The six are not the standing packings with padding removed | measured | `within_margin: false` at all six |
| Relation of each replacement to the first version | measured | four are the first version moved by less than 0.1 a square; 421 and 1000 are rearranged (F13) |
| Kaggle leaderboard comparisons in the comment | read only | side-only scores, no coordinates (F16) |

| Claim of the comment of 10:15:56Z | Status | Result |
| --- | --- | --- |
| Each of the three replaced files is a packing of $n$ unit squares in a square of side $S$ | decided | true, 3 of 3, on both routes, with 0 disagreements between the two pair predicates of Route 2 |
| Each stated “new bound” is at least $S$ | decided | true, 3 of 3; each is the exact 12-place ceiling of $S$ |
| 999 is “improved further”, 421 and 876 “slightly refined”: each side is below the second version’s | decided | true, 3 of 3, by $7.2 \times 10^{-4}$ (999), $3.4 \times 10^{-8}$ (876) and $6.0 \times 10^{-12}$ (421) |
| Each $S$ is below the bound on record at its count | decided | true, 3 of 3, against the exact side of the standing witness |
| The stated decreases “from the current SquareMath value” | decided | agree with the exact margin, rounded to nearest at 12 places, at all three counts (F18) |
| “The files in folder pinwheels_dec16 … are replaced” | decided | true of three `.pin` files and three witness files, which hold the same packings; the witness files still lack the required `claim` block (F17) |
| “Both exact checkers pass” | read only | the programs are unchanged since the first pin and were not run |
| The three are not the standing packings with padding removed | measured | `within_margin: false` at all three |
| Relation of each replacement to the second version | measured | 421 and 876 pair with it square for square; 999 is rearranged (F19) |

| Claim of the comment of 17:44:49Z | Status | Result |
| --- | --- | --- |
| Each of the two replaced files is a packing of $n$ unit squares in a square of side $S$ | decided | true, 2 of 2, on both routes, with 0 disagreements between the two pair predicates of Route 2 |
| Each stated “new bound” is at least $S$ | decided | true, 2 of 2; each is the exact 12-place ceiling of $S$ |
| 876 and 937 are “refined slightly”: each side is below the previous version’s | decided | true, 2 of 2, by $3.5 \times 10^{-11}$ (876) and $9.4 \times 10^{-11}$ (937) |
| Each $S$ is below the bound on record at its count | decided | true, 2 of 2, against the exact side of the standing witness |
| The stated decreases “from the current SquareMath value” | decided | 876 agrees with the exact margin rounded to nearest at 12 places; 937 is one unit in the twelfth place below it (F24) |
| “The files in folder pinwheels_dec16 … are replaced” | decided | true of two `.pin` files and two witness files, which hold the same packings; the witness files still lack the required `claim` block (F23) |
| “Both exact checkers pass” | read only | the programs are unchanged since the first pin and were not run |
| The two are not the standing packings with padding removed | measured | `within_margin: false` at both |
| Relation of each replacement to the previous version | measured | both pair with it square for square (F25) |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the issue, `git ls-remote` of the source
  (refs only), and this repository: the stage 4 runbook, the witness schema,
  `sqpack.witness`, the docstring of `devtools.contraction_margin`, the two reviews of
  15 December 2026 (#1269 with #1270, and #1271), and the frozen plan of the #1243
  packet with the first 60 lines of its checker.
  No object of the source had been fetched.
- **Before the checker was frozen** it was dry-run on one file only, the standing
  witness at 343 from this repository’s own published partition.
- **Then** the source was cloned with `--no-checkout`, the eleven witness files were
  extracted with `git show` into an empty directory, and the frozen programs decided
  them. Every Python process that read a source file ran with `-I`. Nothing in the clone
  was executed.
- **Four deviations from the frozen plan**, each recorded in
  [`frozen/findings.txt`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/frozen/findings.txt):
  - The driver was revised (`r1278_route1_controls_v2.py`) after the witness headers
    were read and before any source program was opened, so that a file refused only for
    its missing `claim` block is decided with one added by the review, the as-submitted
    verdict kept beside it.
  - Self-test `K0a` expects six touching pairs in a $2 \times 2$ grid, since the two
    diagonal pairs touch at a corner; the frozen control plan says four.
  - The author’s four programs were read while the frozen run was in progress, before
    its output was seen.
    No checker changed afterwards.
  - `r1278_pin_equivalence.py` and `r1278_runmod.py` were added after the freeze.
    Neither decides validity.
- **The second pass** has two more, recorded in
  [`frozen/pass2-findings.txt`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/frozen/pass2-findings.txt):
  - `r1278_pass2_compare.py` was written while the second run was in progress and
    corrected after its first execution, which stopped on a manifest entry whose side is
    algebraic. It decides nothing about validity.
  - The second pass was not blind to the first.
    The lane had by then read the author’s programs and its own first-pass results.
    What carries over from the blind protocol is that the two deciding programs were
    frozen before either and did not change.
- **Not done.** The author’s programs were not run: this lane’s brief forbids running
  anything from the clone.
  No registry, `result-requests.yaml` or `intake-watch.yaml` was edited, and nothing was
  registered.

## Exact Verification

### Route 1: This Repository’s Verifier

Each document was parsed with `sqpack.witness.load_yaml`, validated by
`validate_witness_document` against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and decided by `exact_verify(..., rational_backend="gmp")`, which tests every unordered
pair with no tolerance and no spatial filter.
The loader resolves the schema a file names relative to the file’s own directory; the
driver validates each document as if it sat beside this repository’s schema, so no file
of the source could supply one (`out/route1-sqpack.json`).

| $n$ | Loader, as submitted | Pairs tested | Touching pairs | Wall contacts | Least wall clearance | Least pair gap | Seconds |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 343 | refused: `claim` missing | 58,653 | 0 | 0 | $5.000 \times 10^{-58}$ | $1.000 \times 10^{-57}$ | 16.5 |
| 421 | refused: `claim` missing | 88,410 | 0 | 0 | $5.000 \times 10^{-58}$ | $1.000 \times 10^{-57}$ | 40.4 |
| 556 | refused: `claim` missing | 154,290 | 0 | 0 | $5.000 \times 10^{-70}$ | $1.000 \times 10^{-69}$ | 32.1 |
| 707 | refused: `claim` missing | 249,571 | 0 | 0 | $5.592 \times 10^{-14}$ | $1.050 \times 10^{-13}$ | 21.6 |
| 735 | accepted | 269,745 | 0 | 0 | $4.000 \times 10^{-36}$ | $5.613 \times 10^{-36}$ | 17.6 |
| 876 | refused: `claim` missing | 383,250 | 0 | 0 | $1.920 \times 10^{-14}$ | $3.840 \times 10^{-14}$ | 27.9 |
| 912 | accepted | 415,416 | 0 | 0 | $4.300 \times 10^{-14}$ | $4.759 \times 10^{-14}$ | 22.2 |
| 937 | refused: `claim` missing | 438,516 | 0 | 0 | $5.000 \times 10^{-23}$ | $1.000 \times 10^{-22}$ | 121.4 |
| 978 | accepted | 477,753 | 0 | 0 | $1.100 \times 10^{-14}$ | $1.454 \times 10^{-14}$ | 28.2 |
| 999 | refused: `claim` missing | 498,501 | 0 | 0 | $1.450 \times 10^{-11}$ | $1.450 \times 10^{-11}$ | 37.3 |
| 1000 | refused: `claim` missing | 499,500 | 0 | 0 | $5.000 \times 10^{-58}$ | $1.000 \times 10^{-57}$ | 128.9 |

The eight refused rows were then validated and verified with the review’s claim block
(`coordinate_provenance: reported`, `method: exact-algebraic`) added to the parsed
mapping; all eight passed.
Every packing is strictly separated: no two squares touch and no square touches a wall.
The seconds were measured on a machine shared with other lanes.

### Route 2: Clean-Room Verifier

[`r1278_exact.py`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/programs/r1278_exact.py)
imports nothing of `sqpack`, `devtools` or the source: Python 3.14’s
`fractions.Fraction`, with PyYAML for parsing.
It checks that the count is $n$ and the ids are unique, that every basis is an exact
unit vector and every square an exact unit square, and that every corner lies in
$[0, S]^2$. It then decides each pair twice:

- **Method A:** the greatest signed distance between the two squares’ shadows on their
  four edge normals; interiors are disjoint iff it is at least 0.
- **Method B:** exact Sutherland–Hodgman clipping and twice the exact area of the
  intersection; interiors are disjoint iff it is 0.

A pair is skipped only when its centres are at squared distance 8 or more, where the gap
provably exceeds $3/4$; the program’s docstring gives the three-line argument.
Method B skips the clip when the pair’s bounding boxes are apart along $x$ or $y$, which
is itself a separating axis (`out/route2-cleanroom.json`).

| $n$ | Pairs decided by Method A | Clipped by Method B | Boxes apart | Too far to touch | A/B disagreements | Tightest pair (0-based) | Seconds |
| ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 343 | 3,166 | 378 | 2,788 | 55,487 | 0 | `(141, 191)` | 4.2 |
| 421 | 3,924 | 416 | 3,508 | 84,486 | 0 | `(3, 50)` | 7.0 |
| 556 | 5,238 | 572 | 4,666 | 149,052 | 0 | `(3, 16)` | 5.6 |
| 707 | 6,799 | 956 | 5,843 | 242,772 | 0 | `(0, 1)` | 3.1 |
| 735 | 6,967 | 294 | 6,673 | 262,778 | 0 | `(43, 45)` | 2.4 |
| 876 | 8,477 | 1,115 | 7,362 | 374,773 | 0 | `(429, 448)` | 3.7 |
| 912 | 9,003 | 824 | 8,179 | 406,413 | 0 | `(312, 320)` | 3.1 |
| 937 | 9,066 | 1,046 | 8,020 | 429,450 | 0 | `(134, 135)` | 11.0 |
| 978 | 9,637 | 957 | 8,680 | 468,116 | 0 | `(308, 309)` | 5.0 |
| 999 | 9,698 | 1,185 | 8,513 | 488,803 | 0 | `(385, 460)` | 5.0 |
| 1000 | 9,713 | 1,099 | 8,614 | 489,787 | 0 | `(463, 464)` | 11.1 |

All eleven are valid.
Route 2’s side, least wall clearance and least pair gap equal Route 1’s as exact
rationals, numerator and denominator, on all eleven.

### The `.pin` Certificates

The issue’s stated check for the pinwheels runs on `certificates/*.pin`, not on the
witness files. `r1278_pin_equivalence.py` reads each `.pin` by the format paragraph of
`pinwheels_dec16/README.md` (first line $n$, numerator of the side, common denominator
$D$; then rows $x\ y\ t$ with centre $(x/D, y/D)$ and basis
$((D^2 - t^2)/(D^2 + t^2),\ 2tD/(D^2 + t^2))$) and compares it with the witness in file
order. Side, centres and bases are identical at all eight counts
(`out/pin-equivalence.json`), so the verdicts above hold for the `.pin` files too.

### The Author’s Programs, Read and Not Run

- `pinwheels_dec16/verify.py` (24 lines): integer arithmetic on the `.pin` rows.
  Walls by the axis half-width $(\lvert c \rvert + \lvert s \rvert)/2$; a pair is
  skipped at squared centre distance 2 or more, where two unit squares cannot overlap;
  otherwise the four-axis separating test with contact allowed.
  Sound as read.
- `pinwheels_dec16/verify_vertices.py` (30 lines): integer corners, bounding boxes, then
  projections on the four edge directions.
  Sound as read.
- `pinwheels_dec16/to_witness.py` (22 lines): writes the witness files from the `.pin`
  files, with no `claim` block (F1).
- `n735_n912_n978/check.py` (30 lines): `Fraction` arithmetic on the witness files: unit
  basis, corners in the closed box, a centre filter at $3/2$ on each axis, then the
  four-axis test with contact allowed.
  Sound as read.

None was relied on for the verdict.
F5 lists what reading them turned up.

## Controls

- **Synthetic self-tests, before the freeze (`out/selftest.json`):** 8 of 8 passed.
  They cover a touching grid in both representations, a 3-4-5 rotated contact, overlaps
  and a box shrink of $10^{-30}$, five malformed shapes and counts, 300 seeded random
  pairs with no Method A/B disagreement (178 overlapping, 122 disjoint, 3 of them
  touching), and the 12-place ceiling.
- **Subject controls, on all eleven witnesses and both routes (`out/controls.json`):**
  44 of 44 refused by Route 1 and by Route 2, with no Method A/B disagreement.

| Control | Perturbation | Refused by Route 1 | Refused by Route 2 |
| --- | --- | ---: | ---: |
| `K1_tightest_pair_overlap` | one square of the tightest pair moved along the separating normal by the gap plus $10^{-30}$ | 11 of 11 | 11 of 11 |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | 11 of 11 | 11 of 11 |
| `K3_corner_deform` | basis cosine of the first square raised by $10^{-30}$ | 11 of 11 | 11 of 11 |
| `K4_duplicate_square` | last square given the first square’s centre and basis | 11 of 11 | 11 of 11 |

Each mutant’s reason is on file: Route 1 names the overlapping pair, the violated wall
or the non-unit edge, and Route 2 reports the same pair with a least gap of exactly
$-10^{-30}$ in `K1` and a least wall clearance of exactly $-10^{-30}$ in `K2`.

## Comparison With the Record on `main`

Above 324 this repository holds one exact witness per count in the published partition
`corpus/n-325-1024/witnesses/v1`. The eleven standing files were fetched over HTTPS,
each matched the SHA-256 its `_receipt.json` lists, and each was verified here on both
routes before its side was used (`out/standing-comparison.json`).

| $n$ | Standing exact side | Holder in the manifest | Issue’s “current bound” | 12-place ceiling of the standing side | Same reference? |
| ---: | --- | --- | ---: | ---: | --- |
| 343 | `189755916434885999/10000000000000000` | Sergio Fernández Rubio (GeiserX) | `18.975591643489` | `18.975591643489` | yes |
| 421 | `104861716979032821/5000000000000000` | areebbb | `20.972343395807` | `20.972343395807` | yes |
| 556 | `239954643340328167/10000000000000000` | malyshevdanil | `23.995464334033` | `23.995464334033` | yes |
| 707 | `16871953215895211/625000000000000` | malyshevdanil | `26.995125145432` | `26.995125145433` | yes, rounded to nearest |
| 735 | `138001211426573547/5000000000000000` | Sergio Fernández Rubio (GeiserX) | `27.600242285315` | `27.600242285315` | yes |
| 876 | `74983394273599113/2500000000000000` | avazaku | `29.993357709440` | `29.993357709440` | yes |
| 912 | `306919010970524541/10000000000000000` | malyshevdanil | `30.691901097052` | `30.691901097053` | yes, rounded to nearest |
| 937 | `1210927786298563/39062500000000` | Sergio Fernández Rubio (GeiserX) | `30.999751329243` | `30.999751329244` | yes, rounded to nearest |
| 978 | `317506695481380951/10000000000000000` | areebbb | `31.750669548138` | `31.750669548139` | yes, rounded to nearest |
| 999 | `319950431627126191/10000000000000000` | malyshevdanil | `31.995043162713` | `31.995043162713` | yes |
| 1000 | `32` | integer grid | `31.996998725105` | `32.000000000000` | **no** |

At 1000 the manifest’s entry carries a `claim_only_note`: the Kaggle team “Cats and
boxes” reported `31.996998725105293` on 2026-11-14 as a claim-only bound without public
coordinates, and the exact verified witness is the canonical integer grid of side 32.
The issue’s figure is that note’s. It is the only count where the issue’s reference and
this repository’s record differ by more than rounding.

`packing/frontier/source-coverage.yaml` also carries older beyond-horizon rows at four
of the counts, all weaker than the partition: `18.976291436857` at 343,
`20.976273997913` at 421, `27.617572177905` at 735 and `31.779516944583` at 978. The new
sides are below these too.
`packing/frontier/results.yaml` holds no entry above 324.

### Padding (Option D)

`devtools.contraction_margin --no-routes` shrank each standing witness until its squares
first touch and compared the new side with that floor, on exact sides
(`out/contraction-n*.json`). The owner’s rule of 17 November 2026 (`think-b0w5`, option
D) counts a later certificate as a restatement when it does not beat that floor.

| $n$ | Standing contraction margin | Gain of the new side | Gain over margin | `within_margin` |
| ---: | ---: | ---: | ---: | --- |
| 343 | $9.009 \times 10^{-10}$ | $2.239 \times 10^{-3}$ | $2.49 \times 10^{6}$ | `false` |
| 421 | $4.080 \times 10^{-12}$ | $2.841 \times 10^{-3}$ | $6.96 \times 10^{8}$ | `false` |
| 556 | $4.822 \times 10^{-12}$ | $3.548 \times 10^{-3}$ | $7.36 \times 10^{8}$ | `false` |
| 707 | $1.223 \times 10^{-11}$ | $1.790 \times 10^{-3}$ | $1.46 \times 10^{8}$ | `false` |
| 735 | $5.851 \times 10^{-10}$ | $1.532 \times 10^{-3}$ | $2.62 \times 10^{6}$ | `false` |
| 876 | $5.878 \times 10^{-12}$ | $4.082 \times 10^{-3}$ | $6.94 \times 10^{8}$ | `false` |
| 912 | $6.087 \times 10^{-12}$ | $3.906 \times 10^{-3}$ | $6.42 \times 10^{8}$ | `false` |
| 937 | $6.600 \times 10^{-10}$ | $6.642 \times 10^{-3}$ | $1.01 \times 10^{7}$ | `false` |
| 978 | $3.452 \times 10^{-11}$ | $1.756 \times 10^{-3}$ | $5.09 \times 10^{7}$ | `false` |
| 999 | $6.453 \times 10^{-12}$ | $5.371 \times 10^{-4}$ | $8.32 \times 10^{7}$ | `false` |
| 1000 | $0$ (grid) | $3.086 \times 10^{-3}$ | not defined | `false` |

### Identity Against the Standing Packings

`devtools.measure_identity` compared each new packing with the standing one under the
box’s eight symmetries (`out/identity-n*.json`). This is a measurement.
Whether a count is a new arrangement or a refinement is the owner’s to record.

| $n$ | Tilted beyond $1^\circ$, new (positive / negative) | Tilted beyond $1^\circ$, standing | Nearest centres pair one to one | Largest move | Moved beyond 0.1 | Tilt angles shared within $10^{-4\circ}$ |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 343 | 133 (133 / 0) | 116 (51 / 65) | no | 1.088 | 204 | 0 |
| 421 | 145 (145 / 0) | 138 (60 / 78) | no | 1.091 | 262 | 0 |
| 556 | 212 (212 / 0) | 156 (81 / 75) | no | 1.233 | 334 | 0 |
| 707 | 277 (277 / 0) | 222 (115 / 107) | no | 1.153 | 430 | 0 |
| 735 | 108 (57 / 51) | 108 (73 / 35) | no | 0.919 | 126 | 0 |
| 876 | 344 (344 / 0) | 304 (134 / 170) | no | 1.119 | 575 | 0 |
| 912 | 288 (144 / 144) | 280 (140 / 140) | yes | 0.785 | 35 | 0 |
| 937 | 361 (361 / 0) | 322 (199 / 123) | no | 1.152 | 581 | 0 |
| 978 | 335 (207 / 128) | 341 (207 / 134) | no | 1.048 | 349 | 9 |
| 999 | 372 (372 / 0) | 303 (139 / 164) | no | 1.173 | 620 | 0 |
| 1000 | 376 (376 / 0) | 0 | no | 1.412 | 548 | 0 |

The eight pinwheels tilt every tilted square the same way, as a pinwheel would, where
each standing packing tilts both ways.
At 912 the nearest-centre map pairs the two packings one to one with 35 squares moved
beyond 0.1, and at 978 nine tilt angles are shared with the standing packing, which the
manifest credits to areebbb, the author the issue names for its 978 source.

### Neighbouring Counts

Against the manifest’s standing sides, no count below any of the eleven has a standing
side above the new side, and no count above has one below it.
Adopting these eleven would by itself move no neighbouring count.

## Second Pass: The Six Replaced Pinwheels

The author’s comment of 2026-12-16T09:02:47Z, kept as read in
[`programs/issue-1278-comments.json`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/programs/issue-1278-comments.json),
says improved pinwheel packings for 421, 707, 876, 937, 999 and 1000 replace the
certificates and witness files in `pinwheels_dec16/`. The issue body is unchanged and
still states the first-version figures.

**Subject.**
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/84c36205cc245aacaa4a47dc537f0715bb26b8ed)
at commit `84c36205cc245aacaa4a47dc537f0715bb26b8ed` (2026-12-16T10:01:22+01:00,
“Improve the pinwheel packings for n = 421, 707, 876, 937, 999 and 1000”), the source’s
head when read and one commit after the first pin.
That commit changes 13 files, all in `pinwheels_dec16/`: `README.md`, six `.pin`
certificates and six witness files.
The folder’s three programs, its files at 343 and 556, and all of `n735_n912_n978/` are
byte-identical at both commits, so the first pass is also the review of those five
counts at the new head.
[`out/pass2/custody.json`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/out/pass2/custody.json)
pins all 31 files at the new commit and lists the 13 that changed.

| Replaced witness file | Bytes | SHA-256 |
| --- | ---: | --- |
| `pinwheels_dec16/witnesses/n0421.yaml` | 240,268 | `ac3539d37757bc11ee4eb2670a3b5a55e38cd629ea7b7fcaf27392f601580d3c` |
| `pinwheels_dec16/witnesses/n0707.yaml` | 399,316 | `26e6f682825e3c25c325a0ee11fdd59b597e8d712c72cd11342bb768e7708f4c` |
| `pinwheels_dec16/witnesses/n0876.yaml` | 158,732 | `c6c40077c040d0348d54cef0a10f5b7ff48a6b956c8ac5eeead60b9a1c29a59d` |
| `pinwheels_dec16/witnesses/n0937.yaml` | 552,241 | `87e4472a508206959b046948dc14810ebe4d5dbcff14b9ee311571505d8789be` |
| `pinwheels_dec16/witnesses/n0999.yaml` | 176,645 | `e6af9a45bb28fc167e33c6a58223fb9f11ba060623763e1864ff7c84bc76cf34` |
| `pinwheels_dec16/witnesses/n1000.yaml` | 546,226 | `f8fb1bb07c4d59252c549be4c3e0e4e2ad198c287c56876bbbe2d894758c8170` |

**Method.** The six files were extracted with `git show` into a new empty directory and
decided by `r1278_exact.py` and `r1278_route1_controls_v2.py`, neither changed since its
freeze. Every process that read them ran with `-I`, and nothing of the source was run.
Receipts are under
[`out/pass2/`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/README.md#second-pass-receipts),
and the first-pass receipts in `out/` are untouched.

### Exact Verification of the Six

Both routes accept all six, and they agree exactly on the side, the least wall clearance
and the least pair gap of each (`out/pass2/route1-sqpack.json`,
`out/pass2/route2-cleanroom.json`). No pair touches and no square touches a wall.
As submitted, the loader refuses all six for the missing `claim` block, as it did the
first versions (F10).

| $n$ | Pairs decided by Route 1 | Pairs within reach, decided twice by Route 2 | Method A/B disagreements | Least pair gap | Least wall clearance | Both routes |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 421 | 88,410 | 3,982 | 0 | $1.0 \times 10^{-57}$ | $5.0 \times 10^{-58}$ | valid |
| 707 | 249,571 | 6,769 | 0 | $1.0 \times 10^{-57}$ | $5.0 \times 10^{-58}$ | valid |
| 876 | 383,250 | 8,520 | 0 | $1.13 \times 10^{-13}$ | $6.09 \times 10^{-14}$ | valid |
| 937 | 438,516 | 9,065 | 0 | $1.0 \times 10^{-57}$ | $5.0 \times 10^{-58}$ | valid |
| 999 | 498,501 | 9,738 | 0 | $9.73 \times 10^{-14}$ | $5.04 \times 10^{-14}$ | valid |
| 1000 | 499,500 | 9,692 | 0 | $1.0 \times 10^{-57}$ | $5.0 \times 10^{-58}$ | valid |

`r1278_pin_equivalence.py`, with its count list set to the six, finds each replaced
`.pin` certificate identical to its replaced witness file in side, centres and bases
(`out/pass2/pin-equivalence.json`).

Controls `K1` to `K4` on the six: 24 of 24 mutants refused by Route 1 and by Route 2,
with no Method A/B disagreement (`out/pass2/controls.json`).

### The Six Against the Record and Against the First Versions

The six standing witnesses were verified again in the same run
(`out/pass2/standing-comparison.json`). Sides are exact; differences are exact and shown
to 12 places (`out/pass2/pin-comparison.json`).

| $n$ | First version, side | Second version, side | First less second | Standing side | Second version’s margin | Comment’s decrease |
| ---: | --- | --- | ---: | --- | ---: | ---: |
| 421 | `20.969502679608780559…` | `20.967154020953013596…` | `0.002348658656` | `20.9723433958065642` | `0.005189374854` | `0.005189374854` |
| 707 | `26.99333557963480576` | `26.993277762040176051…` | `0.000057817595` | `26.9951251454323376` | `0.001847383392` | `0.001847383392` |
| 876 | `29.9892756717218624` | `29.9892544970738688` | `0.000021174648` | `29.9933577094396452` | `0.004103212366` | `0.004103212366` |
| 937 | `30.993109385809058769…` | `30.993108152816798893…` | `0.000001232992` | `30.9997513292432128` | `0.006643176426` | `0.006643176426` |
| 999 | `31.994506042775296` | `31.99450463662046208` | `0.000001406155` | `31.9950431627126191` | `0.000538526092` | `0.000538526092` |
| 1000 | `31.996913641176424891…` | `31.996790888866861825…` | `0.000122752310` | `32` (integer grid) | `0.003209111133` | `0.000207836238` |

At five counts the comment’s decrease is the exact margin rounded to nearest (F12). At
1000 it is the margin against the claim-only figure `31.996998725105293` and not against
the record (F11).

`devtools.contraction_margin --no-routes` reports `within_margin: false` at all six
(`out/pass2/contraction-n*.json`). The standing margins are those of the
[first-pass table](#padding-option-d).

| $n$ | Gain of the second version | Gain over the standing margin | `within_margin` |
| ---: | ---: | ---: | --- |
| 421 | $5.189 \times 10^{-3}$ | $1.27 \times 10^{9}$ | `false` |
| 707 | $1.847 \times 10^{-3}$ | $1.51 \times 10^{8}$ | `false` |
| 876 | $4.103 \times 10^{-3}$ | $6.98 \times 10^{8}$ | `false` |
| 937 | $6.643 \times 10^{-3}$ | $1.01 \times 10^{7}$ | `false` |
| 999 | $5.385 \times 10^{-4}$ | $8.35 \times 10^{7}$ | `false` |
| 1000 | $3.209 \times 10^{-3}$ | not defined | `false` |

Against the manifest’s standing sides, the six second-version sides move no neighbouring
count either.

### Identity of the Six

`devtools.measure_identity` compared each second version with the standing packing
(`out/pass2/identity-n*.json`) and with the first version
(`out/pass2/identity-pins-n*.json`). These are measurements; kind is the owner’s to
record.

| $n$ | Tilted beyond $1^\circ$, second version (positive / negative) | Against standing: largest move | Against standing: moved beyond 0.1 | Against first version: pairs one to one | Against first version: largest move | Against first version: moved beyond 0.1 | Tilt angles shared with the first version |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: |
| 421 | 171 (171 / 0) | 1.135 | 254 | no | 1.139 | 205 | 0 |
| 707 | 275 (275 / 0) | 1.153 | 430 | yes | 0.026 | 0 | 12 |
| 876 | 344 (344 / 0) | 1.119 | 574 | yes | 0.024 | 0 | 0 |
| 937 | 361 (361 / 0) | 1.152 | 581 | yes | 0.094 | 0 | 28 |
| 999 | 373 (373 / 0) | 1.173 | 617 | yes | 0.086 | 0 | 0 |
| 1000 | 380 (380 / 0) | 1.412 | 554 | no | 1.202 | 419 | 1 |

None pairs one to one with its standing packing, and none shares a tilt angle with it.
At 707, 876, 937 and 999 the second version is the first with every square moved by less
than 0.1. At 421 and 1000 it is a rearrangement: 205 of 421 and 419 of 1000 squares sit
more than 0.1 from where the first version has them, and the count of tilted squares
rises from 145 to 171 and from 376 to 380.

## Third Pass: The Three Pinwheels Replaced Again

The author’s second comment, of 2026-12-16T10:15:56Z, kept as read in
[`programs/issue-1278-comments-pass3.json`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/programs/issue-1278-comments-pass3.json),
says the packing for 999 is improved further and those for 421 and 876 are slightly
refined, and that the files in `pinwheels_dec16/` are replaced.
The issue had two comments when read, both the author’s. The first is unchanged since
the second pass, and the issue body still states the first-version figures.

**Subject.**
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/8a6dbbf6889ffd0d731dee3c0ee4f3cc78ba67f8)
at commit `8a6dbbf6889ffd0d731dee3c0ee4f3cc78ba67f8` (2026-12-16T11:15:14+01:00,
“Improve the pinwheel packings for n = 421, 876 and 999”), the head of the source’s
`main` when read at 10:43 and again at 10:49 UTC, and one commit after the second pin.
That commit changes 7 files, all in `pinwheels_dec16/`: `README.md`, three `.pin`
certificates and three witness files.
The folder’s three programs, its files at 343, 556, 707, 937 and 1000, and all of
`n735_n912_n978/` are byte-identical at the second and third commits, so the earlier
passes are also the review of those eight counts at this head.
[`out/pass3/custody.json`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/out/pass3/custody.json)
pins all 31 files at the new commit and lists the 7 that changed.

| Replaced witness file | Bytes | SHA-256 |
| --- | ---: | --- |
| `pinwheels_dec16/witnesses/n0421.yaml` | 241,306 | `fe3cb1114883cea2f9936190a3678d0eb98906bf98d0535ebeafacaeec7e63f3` |
| `pinwheels_dec16/witnesses/n0876.yaml` | 482,837 | `79b3cc345102abb39b82633bdd55369cb9dff68317373f6850a2221286cf1fe6` |
| `pinwheels_dec16/witnesses/n0999.yaml` | 543,492 | `c6416298c7da044ea3ef8f417a9f81de58427ba2e4d7e5b0fee339251c750e80` |

**Method.** The three files were extracted with `git show` from a clone made with
`--no-checkout` into a new empty directory, and decided by `r1278_exact.py` and
`r1278_route1_controls_v2.py`, neither changed since its freeze.
Every process that read them ran with `-I`, and nothing of the source was run.
Receipts are under
[`out/pass3/`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/README.md#third-pass-receipts),
and the receipts of the first two passes are untouched.
This pass was run by a different lane from the first two, which had read their results
(deviation D8 in `frozen/pass3-findings.txt`).

### Exact Verification of the Three

Both routes accept all three, and they agree exactly on the side, the least wall
clearance and the least pair gap of each (`out/pass3/route1-sqpack.json`,
`out/pass3/route2-cleanroom.json`). No pair touches and no square touches a wall.
As submitted, the loader refuses all three for the missing `claim` block, as it did the
earlier versions (F17).

| $n$ | Pairs decided by Route 1 | Pairs within reach, decided twice by Route 2 | Method A/B disagreements | Least pair gap | Least wall clearance | Both routes |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 421 | 88,410 | 3,982 | 0 | $1.0 \times 10^{-57}$ | $5.0 \times 10^{-58}$ | valid |
| 876 | 383,250 | 8,477 | 0 | $1.0 \times 10^{-57}$ | $5.0 \times 10^{-58}$ | valid |
| 999 | 498,501 | 9,689 | 0 | $1.0 \times 10^{-57}$ | $5.0 \times 10^{-58}$ | valid |

Each least pair gap is just under $10^{-57}$, not equal to it (F21).

`r1278_pin_equivalence.py`, with its count list set to the three, finds each replaced
`.pin` certificate identical to its replaced witness file in side, centres and bases
(`out/pass3/pin-equivalence.json`).

Controls `K1` to `K4` on the three: 12 of 12 mutants refused by Route 1 and by Route 2,
with no Method A/B disagreement (`out/pass3/controls.json`).

### The Three Against the Record and Against the Earlier Versions

The three standing witnesses were verified again in the same run
(`out/pass3/standing-comparison.json`); they are the files the second pass read.
Sides are exact; differences are exact and shown to 12 places, or to 18 where 12 would
show nothing (`out/pass3/pin-comparison.json`).

| $n$ | First version, side | Second version, side | Third version, side | Second less third | First less third | Standing side | Third version’s margin | Comment’s decrease |
| ---: | --- | --- | --- | ---: | ---: | --- | ---: | ---: |
| 421 | `20.969502679608780559…` | `20.967154020953013596…` | `20.967154020947015025…` | `0.000000000005998571` | `0.002348658662` | `20.9723433958065642` | `0.005189374860` | `0.005189374860` |
| 876 | `29.9892756717218624` | `29.9892544970738688` | `29.989254462626044805…` | `0.000000034447823994` | `0.000021209096` | `29.9933577094396452` | `0.004103246814` | `0.004103246814` |
| 999 | `31.994506042775296` | `31.99450463662046208` | `31.993784086524129770…` | `0.000720550096332309` | `0.000721956251` | `31.9950431627126191` | `0.001259076188` | `0.001259076188` |

At all three counts the comment’s decrease is the exact margin against the standing
witness, rounded to nearest (F18).

`devtools.contraction_margin --no-routes` reports `within_margin: false` at all three
against the standing witness (`out/pass3/contraction-n*.json`), and at all three with
the second version as the certificate and the third as the comparison
(`out/pass3/contraction-pins-n*.json`). The second measurement has no counterpart in the
second pass; it was added because the side at 421 moved by $6.0 \times 10^{-12}$.

| $n$ | Gain over the standing witness | Gain over the standing margin | Gain over the second version | Second version’s own margin | Gain over that margin | `within_margin`, both |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 421 | $5.189 \times 10^{-3}$ | $1.27 \times 10^{9}$ | $5.999 \times 10^{-12}$ | $2.10 \times 10^{-56}$ | $2.9 \times 10^{44}$ | `false` |
| 876 | $4.103 \times 10^{-3}$ | $6.98 \times 10^{8}$ | $3.445 \times 10^{-8}$ | $3.47 \times 10^{-12}$ | $9.9 \times 10^{3}$ | `false` |
| 999 | $1.259 \times 10^{-3}$ | $1.95 \times 10^{8}$ | $7.206 \times 10^{-4}$ | $3.20 \times 10^{-12}$ | $2.3 \times 10^{8}$ | `false` |

Neither earlier version is on record, so the measurement against the second version
bears on no recorded decision; it says only that no third version is its predecessor
with padding removed.
Against the manifest’s standing sides, the three third-version sides move no
neighbouring count.

### Identity of the Three

`devtools.measure_identity` compared each third version with the standing packing
(`out/pass3/identity-n*.json`) and with the second version
(`out/pass3/identity-pins-n*.json`). These are measurements; kind is the owner’s to
record.

| $n$ | Tilted beyond $1^\circ$, third version (positive / negative) | Against standing: largest move | Against standing: moved beyond 0.1 | Against second version: pairs one to one | Against second version: largest move | Against second version: moved beyond $10^{-9}$ | Against second version: moved beyond 0.1 | Tilt angles shared with the second version |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 421 | 171 (171 / 0) | 1.135 | 254 | yes | 0.0021 | 4 | 0 | 171 |
| 876 | 344 (344 / 0) | 1.119 | 574 | yes | 0.015 | 696 | 0 | 280 |
| 999 | 378 (378 / 0) | 1.121 | 599 | no | 1.159 | 809 | 444 | 1 |

None pairs one to one with its standing packing, and none shares a tilt angle with it.
At 421 the third version is the second with four squares moved, the farthest by 0.0021,
and every tilt angle kept.
At 876 it is the second with most squares moved a little: 45 by more than $10^{-3}$, 8
by more than 0.01 and none by more than 0.1. At 999 it is a rearrangement: 444 of 999
squares sit more than 0.1 from where the second version has them, and the count of
tilted squares rises from 373 to 378.

## Fourth Pass: The Two Pinwheels Replaced Again

The author’s third comment, of 2026-12-16T17:44:49Z, kept as read in
[`programs/issue-1278-comments-pass4.json`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/programs/issue-1278-comments-pass4.json),
says the packings for 876 and 937 are refined slightly and that the files in
`pinwheels_dec16/` are replaced.
The issue had three comments when read, all the author’s. The first two are unchanged
since the third pass, and the issue body still states the first-version figures.

**Subject.**
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/4d837b7774be62fbf86707f1e17df99a9ce4fee7)
at commit `4d837b7774be62fbf86707f1e17df99a9ce4fee7` (2026-12-16T18:43:08+01:00, “Refine
the pinwheel packings for n = 876 and 937”), the head of the source’s `main` when read
at 17:53 UTC, and four commits after the third pin.
Of the 31 reviewed paths, 5 changed since the third pin, all in `pinwheels_dec16/`:
`README.md`, two `.pin` certificates and two witness files.
The folder’s three programs, its files at 343, 421, 556, 707, 999 and 1000, and all of
`n735_n912_n978/` are byte-identical at the third and fourth commits, so the earlier
passes are also the review of those nine counts at this head.
The other three commits add folders outside the reviewed paths, which this pass did not
read.
[`out/pass4/custody.json`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/out/pass4/custody.json)
pins all 31 files at the new commit and lists the 5 that changed.

| Replaced witness file | Bytes | SHA-256 |
| --- | ---: | --- |
| `pinwheels_dec16/witnesses/n0876.yaml` | 547,821 | `0d56cd30768affc9e6bdf70e99f26c4174e766fff5310c5bd2e64039eab4bc41` |
| `pinwheels_dec16/witnesses/n0937.yaml` | 408,629 | `4d6c6e2c0ed5eaedff767012f618cd2665019ee3f80588245cfa1658954aea6b` |

**Versions.** This is the fourth version of 876 and the third of 937. The 937 file the
second pass read was unchanged at the third pin, so “previous version” below means the
third pass’s file at 876 and the second pass’s at 937.

**Method.** The two files were extracted with `git show` from a clone made with
`--no-checkout` into a new empty directory, and decided by `r1278_exact.py` and
`r1278_route1_controls_v2.py`, neither changed since its freeze.
Every process that read them ran with `-I`, and nothing of the source was run.
Receipts are under
[`out/pass4/`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/README.md#fourth-pass-receipts),
and the receipts of the first three passes are untouched.
This pass was run by a different lane from the first three, which had read their results
(deviation D12 in `frozen/pass4-findings.txt`).

### Exact Verification of the Two

Both routes accept both files, and they agree exactly on the side, the least wall
clearance and the least pair gap of each (`out/pass4/route1-sqpack.json`,
`out/pass4/route2-cleanroom.json`). No pair touches and no square touches a wall.
As submitted, the loader refuses both for the missing `claim` block, as it did the
earlier versions (F23).

| $n$ | Pairs decided by Route 1 | Pairs within reach, decided twice by Route 2 | Method A/B disagreements | Least pair gap | Least wall clearance | Both routes |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 876 | 383,250 | 8,488 | 0 | $1.0 \times 10^{-33}$ | $5.0 \times 10^{-34}$ | valid |
| 937 | 438,516 | 9,077 | 0 | $1.0 \times 10^{-33}$ | $5.0 \times 10^{-34}$ | valid |

Each least pair gap is just under $10^{-33}$, not equal to it; the previous versions had
$10^{-57}$ (F27).

`r1278_pin_equivalence.py`, with its count list set to the two, finds each replaced
`.pin` certificate identical to its replaced witness file in side, centres and bases
(`out/pass4/pin-equivalence.json`).

Controls `K1` to `K4` on the two: 8 of 8 mutants refused by Route 1 and by Route 2, with
no Method A/B disagreement (`out/pass4/controls.json`).

### The Two Against the Record and Against the Earlier Versions

The two standing witnesses were verified again in the same run
(`out/pass4/standing-comparison.json`); they are the files the earlier passes read.
Sides are exact; differences are exact and shown to 12 places, or to 20 where 12 would
show nothing (`out/pass4/pin-comparison.json`).

| $n$ | Previous version, side | Newest version, side | Previous less newest | First less newest | Standing side | Newest version’s margin | Comment’s decrease |
| ---: | --- | --- | ---: | ---: | --- | ---: | ---: |
| 876 | `29.989254462626044805…` | `29.989254462591215976…` | `0.00000000003482882949` | `0.000021209131` | `29.9933577094396452` | `0.004103246848` | `0.004103246848` |
| 937 | `30.993108152816798893…` | `30.993108152722321063…` | `0.00000000009447783031` | `0.000001233087` | `30.9997513292432128` | `0.006643176521` | `0.006643176520` |

At 876 the newest side is also below the second version’s, by `0.000000034483`. At 876
the comment’s decrease is the exact margin against the standing witness, rounded to
nearest. At 937 the exact margin is `0.00664317652089…`, which rounds to
`0.006643176521`; the comment’s figure is that margin cut at 12 places, and equally the
difference of the two 12-place figures `30.999751329243` and `30.993108152723` (F24).

`devtools.contraction_margin --no-routes` reports `within_margin: false` at both against
the standing witness (`out/pass4/contraction-n*.json`), and at both with the previous
version as the certificate and the newest as the comparison
(`out/pass4/contraction-pins-n*.json`).

| $n$ | Gain over the standing witness | Gain over the standing margin | Gain over the previous version | Previous version’s own margin | Gain over that margin | `within_margin`, both |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 876 | $4.103 \times 10^{-3}$ | $6.98 \times 10^{8}$ | $3.483 \times 10^{-11}$ | $3.00 \times 10^{-56}$ | $1.2 \times 10^{45}$ | `false` |
| 937 | $6.643 \times 10^{-3}$ | $1.01 \times 10^{7}$ | $9.448 \times 10^{-11}$ | $3.10 \times 10^{-56}$ | $3.0 \times 10^{45}$ | `false` |

No earlier version is on record, so the measurement against the previous version bears
on no recorded decision; it says only that neither newest version is its predecessor
with padding removed.
Against the manifest’s standing sides, the two newest sides move no neighbouring count.

### Identity of the Two

`devtools.measure_identity` compared each newest version with the standing packing
(`out/pass4/identity-n*.json`) and with the previous version
(`out/pass4/identity-pins-n*.json`). These are measurements; kind is the owner’s to
record.

| $n$ | Tilted beyond $1^\circ$, newest version (positive / negative) | Against standing: largest move | Against standing: moved beyond 0.1 | Against previous version: pairs one to one | Against previous version: largest move | Against previous version: moved beyond $10^{-9}$ | Against previous version: moved beyond 0.1 | Tilt angles shared with the previous version |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 876 | 344 (344 / 0) | 1.119 | 574 | yes | 0.0072 | 137 | 0 | 330 |
| 937 | 361 (361 / 0) | 1.152 | 583 | yes | 0.362 | 225 | 3 | 360 |

Neither pairs one to one with its standing packing, and neither shares a tilt angle with
it. At 876 the newest version is the previous one with 137 squares moved, 28 of them by
more than $10^{-3}$ and none by more than 0.01. At 937 it is the previous one with 225
squares moved: three by more than 0.1, the farthest by 0.362, one more by more than
0.01, and 22 in all by more than $10^{-3}$.

## Stated Provenance and Licences Found

Facts as read in the issue, the two READMEs, `notes/n0735.md` and the witness metadata.
None was checked against a source packing, and none is a decision about credit.

| Counts | Stated derivation | People and sources named |
| --- | --- | --- |
| 343, 421, 556, 707, 876, 937, 999, 1000 | pinwheels: a tilted core and four arms of aligned squares, core size and arm lengths varied, contacts refined, then converted to rationals; starting positions “partly from Evan Daniel’s atlas” | Evan Daniel (the pinwheels of cases 157 and 308) |
| 735 | a tilted diagonal band whose two ends come from a 534-square packing; 56 squares in 18 new rows between them | mizeroluckygall (534), through prvsiyan’s collection, version 105; JoeGun (`jonathan1506`), 735-square packing in version 106, “a structural reference and a comparison” |
| 912 | from the 912-square packing of the Squares-Feeder collection; a tilted region with a $21 \times 9$ footprint duplicated and transposed, the rest refilled | goodpjw2008 (credited by “the public Kaggle data”); the witness names `AHFE0924/Squares-Feeder` |
| 978 | a tilted section of the Squares-Feeder 540-square packing combined with one from the 978-square packing in Evan Daniel’s atlas, the second transposed, contacts refined | areebbb (978, through Evan Daniel’s atlas); the 540-square packing’s author is not named |

The issue asks: “Please keep these credits.”
`n735_n912_n978/README.md` asks to keep the credits to mizeroluckygall, jonathan1506,
prvsiyan, goodpjw2008, areebbb and Evan Daniel.
Both READMEs and the issue attribute the work to GPT-6.3 Astra.

Licence files found at the pinned commit:

| Path | What it is | SHA-256 |
| --- | --- | --- |
| `LICENSE` (repository root) | MIT, “Copyright (c) 2026 Joost de Winter” | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |
| `pinwheels_dec16/LICENSE-Evan-Daniel.txt` | MIT, “Copyright (c) 2026 Evan Daniel” | `c51886c0f7e6724a7d89fc22cb237a1688ba1bbff04cb21a13b8e1a01fb15578` |
| `n735_n912_n978/credits/EVAND_LICENSE.txt` | the same MIT notice, byte for byte | `c51886c0f7e6724a7d89fc22cb237a1688ba1bbff04cb21a13b8e1a01fb15578` |
| `n735_n912_n978/credits/Apache-2.0.txt` | Apache License 2.0 text | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |
| `n735_n912_n978/credits/CC-BY-SA-4.0.txt` | Creative Commons Attribution-ShareAlike 4.0 text | `28a9529c7d0bb4dc51f4bf5c116a3d16ef247a052f7591466768ddf563fd1cf5` |

`notes/n0735.md` says prvsiyan’s collection “lists CC BY-SA 4.0”. Neither README says
which source the Apache-2.0 text covers, and no licence is named for the Squares-Feeder
collection. The root MIT licence is the same file the review of #1269 and #1270 pinned.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2` 2.3.1 and `sqpack.verify`’s separating-axis
  test over all pairs, and `sqpack.witness`’s materialization of centre-basis squares.
- **Route 2** trusts CPython’s `int` and `Fraction`, PyYAML’s `CSafeLoader` for parsing,
  and its own 470 lines, held by 8 self-tests and 44 subject controls.
  It shares no code with Route 1 or with the source.
- **What the two share:** the Python interpreter, PyYAML’s parser, the witness bytes,
  and this reviewer. A fault common to both would have to lie in one of those.
- **The measurements** (`contraction_margin`, `measure_identity`) read copies of the
  witnesses re-serialized with the review’s claim block; `out/derived-digests.json`
  shows each copy equals its source apart from that block.
- **Confirmation wording:** the eleven bounds are independently re-implemented here on
  Route 2 and reproduced with this repository’s verifier on Route 1. They are not
  reproduced with the producer’s code, which was not run.

## Findings

First pass: one minor finding and eight notes.
Second pass: one minor finding and six notes.
Third pass: one minor finding and five notes.
Fourth pass: one minor finding and five notes.
None is blocking. F1 to F8 are the frozen findings of the first pass, and F9 was added
while this document was written.
F10 to F16 are the frozen findings of the second pass, F17 to F22 those of the third and
F23 to F28 those of the fourth.

- **F1 (minor, `pinwheels_dec16/witnesses/n*.yaml`, eight files; `to_witness.py` lines
  16–20):** the files carry no `claim` block.
  `witness.schema.yaml` lists `claim` among its required properties, so
  `sqpack.witness.load_witness` refuses each with “witness: ‘claim’ is a required
  property”, and no maintained adapter of `devtools.upper_bound_reports` reads them as
  submitted. They also omit `softschema.schema`, which the loader defaults to
  `witness.schema.yaml`. The geometry is unaffected, and the three files of
  `n735_n912_n978/` load as they are.
  A `to_witness.py` that writes a claim block, as the three files of `n735_n912_n978/`
  carry, would let the eight load.
- **F2 (note, the issue’s table at 1000):** the “current bound” `31.996998725105` is the
  claim-only figure in the manifest’s `claim_only_note`, a Kaggle side with no public
  coordinates. The record’s witness is the integer grid of side 32. The margin against
  the record is `0.003086358824`; the issue’s `0.000085083929` is the margin against the
  note’s figure.
- **F3 (note, the issue’s “current bound” column):** at 707, 912, 937 and 978 the figure
  is $10^{-12}$ below the 12-place ceiling of the standing side, so it was rounded to
  nearest where the new bounds are rounded up.
  The “decrease” column agrees with the exact margin to 12 places at the ten counts
  other than 1000.
- **F4 (note, metadata of `n735_n912_n978/witnesses/*.yaml`):** `source.path` is
  `../lineage.csv`, which the folder does not hold; `certificate.replay` is
  `python verify.py N`, where the folder holds `check.py`; `certificate.pairs_tested` is
  $n(n-1)/2$ (269,745, 415,416 and 477,753), where `check.py` counts only close pairs.
  None of this bears on the geometry.
- **F5 (note, the author’s programs):** `verify.py` and `check.py` fail by `assert`,
  which `python -O` removes; `verify_vertices.py` raises on an overlap and asserts on a
  wall. `verify.py` prints $n(n-1)/2$ as its third column, not the number of pairs it
  tested. `check.py` prints the side as a binary64 number and still accepts basis keys
  `u` and `direction` that no file here uses.
- **F6 (note, AI disclosure):** the issue and both READMEs say GPT-6.3 Astra did the
  work. The two commits that added these folders, `5a3ea6fe` and `52aabe54`, carry
  `Co-Authored-By: Claude Opus 5.5` and `Claude-Session` trailers, as the commits
  reviewed for #1269 and #1270 did.
  This review ran on Claude, so it shares a system family with the trailer and none with
  the system the issue names.
- **F7 (note, an earlier commit):** commit `5a3ea6fe` held a fourth witness,
  `n735_n912_n973_n978/witnesses/n0973.yaml`; commit `33046981` removed it with the
  message “Remove n = 304 and n = 973, which tie earlier public packings”.
  The issue claims nothing at 973, and nothing at 973 was reviewed.
  The files at 735, 912 and 978 are byte-identical at `33046981` and at the pinned head.
- **F8 (note, side-only and collection comparisons):** the Kaggle leaderboard figures of
  15 December 2026 are scores with no coordinates.
  The statement that each side beats Alex Chilton’s starter kit, goodpjw2008’s Union and
  Register dataset and Squares-Feeder was not checked: none of the three was fetched.
- **F9 (note, padding left in the new certificates):** every file is strictly separated,
  with a least pair gap from $10^{-69}$ at 556 to $1.45 \times 10^{-11}$ at 999, so each
  stated side sits slightly above its own first-contact side.
  The bounds proved are the stated sides.
- **F10 (minor, the six replaced files under `pinwheels_dec16/witnesses/`):** they still
  carry no `claim` block, and the loader refuses all six as submitted, as in F1.
  `to_witness.py` is unchanged at the second pin.
- **F11 (note, the comment’s table at 1000):** the decrease `0.000207836238` is against
  the claim-only figure `31.996998725105293`, as in F2. Against the record’s witness of
  side 32 the margin is `0.003209111133`.
- **F12 (note, the comment’s “decrease” column):** at the five counts other than 1000 it
  agrees with the exact margin against the standing witness, rounded to nearest at 12
  places.
- **F13 (note, two versions of six counts):** the issue body still states the
  first-version figures, and the first-version files are no longer at the source’s head.
  They remain reachable at commit `52aabe54`. Both versions are valid, and the second is
  the smaller at every count.
  Four of the six second versions are the first with each square moved by less than 0.1;
  421 and 1000 are rearranged.
- **F14 (note, AI disclosure):** the commit that replaced the six carries a
  `Co-Authored-By: Claude Opus 5.5` trailer, as in F6.
- **F15 (note, padding left in the replaced certificates):** the least pair gap is just
  under $10^{-57}$ at 421, 707, 937 and 1000, and about $10^{-13}$ at 876 and 999, as in
  F9. The frozen text of this finding says “exactly” $10^{-57}$; the four gaps are
  within 5 parts in $10^{11}$ of that and not equal to it.
- **F16 (note, statements read only):** the comment says 421 now ties the best Kaggle
  score of 15 December 2026 and that 876, 937 and 1000 are shorter than it by about
  $6.3 \times 10^{-5}$, $1.1 \times 10^{-4}$ and $2.1 \times 10^{-4}$. The revised
  `README.md` says Kaggle teams report shorter sides at 707 and 999. These are side-only
  scores with no coordinates, and none was checked.
- **F17 (minor, the three replaced files under `pinwheels_dec16/witnesses/`):** they
  still carry no `claim` block, and the loader refuses all three as submitted, as in F1
  and F10. `to_witness.py` is unchanged at the third pin.
- **F18 (note, the second comment’s “decrease” column):** it agrees with the exact
  margin against the standing witness, rounded to nearest at 12 places, at all three
  counts.
- **F19 (note, three versions of three counts):** the issue body still states the
  first-version figures.
  The second-version files are no longer at the source’s head; they remain reachable at
  commit `84c36205`, and the first at `52aabe54`. All three versions of each count are
  valid, and the third is the smallest.
  At 421 the third is the second with four squares moved and a side shorter by
  $6.0 \times 10^{-12}$; at 876 it is the second with every square moved by less than
  0.016 and a side shorter by $3.4 \times 10^{-8}$; at 999 it is a rearrangement,
  shorter by $7.2 \times 10^{-4}$.
- **F20 (note, AI disclosure):** the commit that replaced the three carries a
  `Co-Authored-By: Claude Opus 5.5` trailer, as in F6 and F14.
- **F21 (note, padding left in the replaced certificates):** the least pair gap is just
  under $10^{-57}$ at all three, within 1 part in $10^{10}$ of it.
  At 876 and 999 the second versions had about $10^{-13}$.
- **F22 (note, statements read only):** `pinwheels_dec16/README.md` at the third pin
  changes only the three table rows.
  Its sentence that Kaggle teams report shorter sides at 707 and 999 is unchanged,
  though the side at 999 changed; it was not checked.
  The second comment makes no Kaggle statement.
- **F23 (minor, the two replaced files under `pinwheels_dec16/witnesses/`):** they still
  carry no `claim` block, and the loader refuses both as submitted, as in F1, F10 and
  F17. `to_witness.py` is unchanged at the fourth pin.
- **F24 (note, the third comment’s “decrease” column):** at 876 it agrees with the exact
  margin against the standing witness, rounded to nearest at 12 places.
  At 937 it is `0.006643176520`, where the exact margin `0.00664317652089…` rounds to
  `0.006643176521`. The stated figure is the margin cut at 12 places, and also the
  difference of the two 12-place figures in the folder’s README. The difference is
  $10^{-12}$ and bears on no verdict.
- **F25 (note, four versions of 876 and three of 937):** the issue body still states the
  first-version figures.
  The previous files are no longer at the source’s head; they remain reachable at
  commits `8a6dbbf6` (876, third version) and `84c36205` (937, second version).
  Every version of each count is valid, and the newest is the smallest.
  Both replacements are the previous packing moved a little: at 876 no square moves by
  more than 0.0072, and at 937 three squares move by more than 0.1. The sides shorten by
  $3.5 \times 10^{-11}$ and $9.4 \times 10^{-11}$.
- **F26 (note, AI disclosure):** the commit that replaced the two carries a
  `Co-Authored-By: Claude Opus 5.5` trailer, as in F6, F14 and F20.
- **F27 (note, padding left in the replaced certificates):** the least pair gap is just
  under $10^{-33}$ and the least wall clearance exactly $5 \times 10^{-34}$ at both,
  where the previous versions had $10^{-57}$. The sides have 51 and 52 decimal places
  where the previous versions had 73.
- **F28 (note, statements read only):** `pinwheels_dec16/README.md` at the fourth pin
  changes only the two table rows.
  The third comment makes no Kaggle statement.

## Open Questions for the Owner

This review decides none of these.

1. **Credit.** How each count is credited, given the author’s request to keep the
   credits to Evan Daniel, mizeroluckygall, prvsiyan, JoeGun (`jonathan1506`),
   goodpjw2008 and areebbb, the unnamed author of the Squares-Feeder 540-square packing,
   and the holders the manifest already records at these counts.
2. **Licence acceptability.** Whether material derived from sources under Apache-2.0 and
   CC BY-SA 4.0, and from the Squares-Feeder collection whose licence the folder does
   not name, may enter the corpus, and under what notice.
3. **Kind.** Whether each count is a new arrangement or a refinement.
   The measurements are above; 912 and 978 are the two that stay closest to the standing
   packings.
4. **Registration and its path.** Whether and how these enter the `n = 325..1024`
   partition, and whether with the pending bounds of #1269, #1270 and #1271. The review
   of #1271 audits that path.
5. **The reference at 1000.** Whether the reply states the margin against the record
   (side 32) or against the claim-only note.
6. **The eight claim-less witness files.** Whether to ask the author for files with a
   claim block or to read these through an adapter at import.
7. **Two versions of six counts.** Which version of 421, 707, 876, 937, 999 and 1000 an
   import reads, and whether the first versions are recorded at all.
   Both are valid, the second is smaller at each count, and only the second is at the
   source’s head.
8. **Three versions of three counts.** Which version of 421, 876 and 999 an import
   reads, now of three, and whether the earlier versions are recorded at all.
   All are valid, the third is the smallest at each count, and only the third is at the
   source’s head. This extends question 7.
9. **Four versions of 876 and three of 937.** Which version of 876 and 937 an import
   reads, and whether the earlier versions are recorded at all.
   All are valid, the newest is the smallest at each count by less than $10^{-10}$, and
   only the newest is at the source’s head.
   This extends questions 7 and 8.

## What Was Not Checked

- The author’s programs were not run, so no offline replay of `verify.py`,
  `verify_vertices.py` or `check.py` is on file.
- No source packing was fetched: the derivations, the comparison with three public
  collections and the Kaggle leaderboard figures are as the author states them.
- No statement about optimality, local or global, was reviewed; the issue makes none.
- The second pass was not blind to the first, and the author’s statement that both of
  his checkers pass on the six replacements was not replayed.
- The third pass was not blind to the first two, and the author’s statement that both of
  his checkers pass on the three replacements was not replayed.
- A commit to the source after `8a6dbbf6889ffd0d731dee3c0ee4f3cc78ba67f8`, its head when
  the third pass read it, is not covered; nor is a comment on the issue after
  2026-12-16T10:15:56Z.
- The third pass did not download the standing partition again.
  It read the copy the first two passes used, whose files match `_receipt.json` and the
  digests in `out/pass2/standing-comparison.json`.
- The fourth pass was not blind to the first three, and the author’s statement that both
  of his checkers pass on the two replacements was not replayed.
- A commit to the source after `4d837b7774be62fbf86707f1e17df99a9ce4fee7`, its head when
  the fourth pass read it, is not covered; nor is a comment on the issue after
  2026-12-16T17:44:49Z. The folders the source added outside `pinwheels_dec16/` and
  `n735_n912_n978/` since the third pin were not read in this review.
- The fourth pass did not download the standing partition again.
  It read the copy the earlier passes used, whose files match `_receipt.json`.
- The comparison is with the partition pinned on `main` at `22987ee03e`; the pin is the
  same at `a6bf72dca8`, where the second pass ran, at `2dd2058b57`, where the third ran,
  and at `7ee3f3cc5a`, where the fourth ran.
  A bound adopted after that commit is not in it.
- Neighbour monotonicity was read from the manifest’s sides, exact where the entry is
  rational and binary64 for its nine algebraic entries.

## What I Ran

Everything ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`). The lane used
about one CPU-hour over the first two passes, the third about a quarter of an hour more
and the fourth under five CPU-minutes, against a cap of 40.

| Program or step | Output | Wall time |
| --- | --- | ---: |
| `r1278_exact.py --selftest` | `8/8`, `all_passed: true` (`out/selftest.json`) | under 1 s |
| `r1278_route1_controls_v2.py` (Route 1, Route 2, 44 controls, 11 standing witnesses; 4 workers) | 11 of 11 valid on both routes with exact agreement, 44 of 44 controls refused by both, `ALL_OK True` | 22 min on a shared machine |
| `r1278_pin_equivalence.py` | 8 of 8 `.pin` files equal their witnesses (`out/pin-equivalence.json`) | under 1 min |
| `devtools.contraction_margin --no-routes`, 11 counts | `within_margin: false` at all (`out/contraction-n*.json`) | 2 min |
| `devtools.measure_identity`, 11 counts | `out/identity-n*.json` | 9 s |
| Second pass: `r1278_route1_controls_v2.py` on the six replaced files (Route 1, Route 2, 24 controls, 6 standing witnesses; 4 workers) | 6 of 6 valid on both routes with exact agreement, 24 of 24 controls refused by both, `ALL_OK True` | 8 min on a shared machine |
| Second pass: `r1278_pass2_compare.py` | 6 of 6 `.pin` files equal their witnesses; 6 of 6 sides below the first version’s and below the standing side (`out/pass2/pin-comparison.json`) | under 1 min |
| Second pass: `devtools.contraction_margin --no-routes`, 6 counts | `within_margin: false` at all (`out/pass2/contraction-n*.json`) | 1 min |
| Second pass: `devtools.measure_identity`, 6 counts against standing and 6 against the first version | `out/pass2/identity-n*.json`, `out/pass2/identity-pins-n*.json` | 10 s |
| Third pass: `r1278_route1_controls_v2.py` on the three replaced files (Route 1, Route 2, 12 controls, 3 standing witnesses; 4 workers) | 3 of 3 valid on both routes with exact agreement, 12 of 12 controls refused by both, `ALL_OK True` | 6.5 min on a shared machine |
| Third pass: `r1278_pass3_compare.py` | 3 of 3 `.pin` files equal their witnesses; 3 of 3 sides below both earlier versions’ and below the standing side (`out/pass3/pin-comparison.json`) | under 1 min |
| Third pass: `devtools.contraction_margin --no-routes`, 3 counts against standing and 3 with the second version as certificate | `within_margin: false` at all (`out/pass3/contraction-n*.json`, `out/pass3/contraction-pins-n*.json`) | 2 min |
| Third pass: `devtools.measure_identity`, 3 counts against standing and 3 against the second version | `out/pass3/identity-n*.json`, `out/pass3/identity-pins-n*.json` | 10 s |
| Fourth pass: `r1278_route1_controls_v2.py` on the two replaced files (Route 1, Route 2, 8 controls, 2 standing witnesses; 2 workers) | 2 of 2 valid on both routes with exact agreement, 8 of 8 controls refused by both, `ALL_OK True` | 6.6 min on a shared machine |
| Fourth pass: `r1278_pass4_compare.py` | 2 of 2 `.pin` files equal their witnesses; 2 of 2 sides below every earlier version’s and below the standing side; exit 1 on the decrease at 937 (F24) (`out/pass4/pin-comparison.json`) | under 1 min |
| Fourth pass: `devtools.contraction_margin --no-routes`, 2 counts against standing and 2 with the previous version as certificate | `within_margin: false` at all (`out/pass4/contraction-n*.json`, `out/pass4/contraction-pins-n*.json`) | 2 min |
| Fourth pass: `devtools.measure_identity`, 2 counts against standing and 2 against the previous version | `out/pass4/identity-n*.json`, `out/pass4/identity-pins-n*.json` | 10 s |

## Relation to the Import

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry, no
`result-requests.yaml` or `intake-watch.yaml` row and no published partition.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the source’s files; an
import lane can reuse the receipts and the digests in `out/custody.json`,
`out/pass2/custody.json`, `out/pass3/custody.json` and `out/pass4/custody.json`. The
import bead is `think-8f45`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
