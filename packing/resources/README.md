# Research Resources: Square Packing

This directory is a local, greppable archive of the primary literature behind
[research-2026-08-22-packing-11-unit-squares.md](../../docs/project/research/research-2026-08-22-packing-11-unit-squares.md).
It keeps the literature searchable without refetching, re-extracting, or fighting
paywalls and bot blocks.

**[Pingyou Fibonacci torus abstract 2026]** — the owner’s undated first-page
[screenshot packet](web/pingyou-fibonacci-torus-2026-10-07/README.md), received 7
October 2026: original image, raw OCR, visually corrected transcription, and explicit
source gaps. The
[X-050 audit](../campaign/explorations/X-050-fibonacci-torus-and-boundary-information.md)
contains the dispositions; no full manuscript or geometric torus inverse was supplied.

**[Berthold et al. 2026b]** — the already retained arXiv:2605.04850v1 PDF and raw
extraction were rechecked against a fresh download on October 8, 2026. The
[n17 paper review](../../docs/project/reviews/review-2026-10-08-n17-global-optimization-and-sos.md)
assesses its Farkas formulation and relevance to exact sum-of-squares certificates.
It adds no packing bound or optimality result.

**SOS certificate methods** — the
[October 8 source packet](web/n17-sos-sources-2026-10-08/README.md) records extraction
quality for the Blekherman–Parrilo–Thomas book and Laplagne’s facial-reduction paper.
The
[extended n17 review](../../docs/project/reviews/review-2026-10-08-n17-global-optimization-and-sos.md)
includes the derived exact weighted-vertex screen and conditional SOS plan.

## Layout

```
packing/resources/
├── bibliography.yaml       Citation fields for the keys something cites; see below
├── papers/                 Academic papers: original .pdf, cleaned .md, and faithful .raw.md
├── private-correspondence/ Unpublished letters and email, transcribed verbatim
└── web/                    Web sources: original .html and maintained .md capture
```

**The tables in this file are the index of citation keys; `bibliography.yaml` is the
same keys as data.** It carries only what a line of citation text is built from — each
cited source’s authors as a citation prints them, its year, a short venue, and, where a
line would otherwise run past the width the stage sets, a shorter venue still — and the
surname each credited finder is cited under.
[`devtools.build_bound_citations`](../devtools/build_bound_citations.py) reads it to
write the stage’s citation lines, and
[`tests/test_bound_citations.py`](../tests/test_bound_citations.py) checks that every
key in it is defined in bold here, that a paper’s year and authors agree with the Papers
table below, and that every source key the frontier register uses is defined here.
It is not an archived source and is edited like any other record; a key it needs that
this file does not define fails that test rather than being added silently.

**Large retained data in `web/` is stored as deterministic gzip.** A packet keeps a
retained data file (JSON, JSON Lines, a text certificate, a ledger or a log) of more
than 1,000 lines as `X.gz`, made by `gzip -9n` so no name or timestamp enters the bytes,
following the [R052 packet](web/n17-guzhou-r052-2026-09-25/README.md); source code stays
plain at any size. The packet README’s Compressed Files table gives each file’s Git blob
and the SHA-256 of its decompressed bytes, and the `gunzip -k` command that restores the
upstream tree for a manual replay.
Readers go through [`devtools.retained_data`](../devtools/retained_data.py), which reads
`X` or `X.gz`, and [`tests/test_retained_data.py`](../tests/test_retained_data.py)
re-derives every table.

The archive’s normal form stores a paper three ways; the documented exceptions follow:

| File | What it is | Use it for |
| --- | --- | --- |
| `<name>.pdf` | The original, byte-for-byte as retrieved | Authority; figures; anything the text loses |
| `<name>.md` | Cleaned Markdown, headings and LaTeX restored | Reading and quoting |
| `<name>.raw.md` | Unedited extraction or OCR output | Check the clean copy against this; for image-only scans, the PDF remains the ground truth |

The `.raw.md` files are deliberately retained.
Cleanup was done by language models, so the raw extraction is the fallback whenever a
formula in a `.md` looks suspicious.

**Transcription status, stated exactly.** The archive normally stores an original
source, a cleaned `.md` transcription, and a faithful `.raw.md` extraction.
One hundred and ten entries currently fall short in ways worth naming rather than
hiding:

- `gensane-ryckelynck-2005-improved-dense-packings`,
  `nagamochi-2005-packing-unit-squares-in-a-rectangle`,
  `wang-dong-li-2016-new-result-packing-unit-squares` and
  `basic-slivkova-2018-optimal-piercing-square`,
  `alpert-bauer-kahle-macpherson-spendlove-2023-hard-squares-configuration-spaces`,
  `alvarado-garduno-gonzalez-2025-square-section-braid-groups`,
  `el-moumni-1999-optimal-packings-unit-squares`, and
  `trump-2023-packing-11-unit-squares`, plus `bal-2026-64-rectangle-wegner-lp-gaps`,
  `dewar-2024-contacts-oriented-squares`,
  `connelly-whiteley-1996-second-order-rigidity`,
  `donev-torquato-stillinger-connelly-2004-jamming-lp`,
  `donev-connelly-stillinger-torquato-2007-underconstrained-jammed-packings`, and
  `connelly-packings-of-circles-and-spheres-lecture-notes` are **raw-only**: PDF and
  faithful extraction, no cleaned transcription yet.
  All fourteen were read directly from the PDF, and the claims resting on them were
  checked there.
- `laplagne-2018-facial-reduction-exact-polynomial-sos-1810.04215v1` is **raw-only**:
  original PDF, unedited text and original TeX, with no cleaned Markdown transcription.
  The [source packet](web/n17-sos-sources-2026-10-08/README.md) records PDF/TeX checks
  and glyph artifacts.
  The book’s full source remains outside Git; its extraction status is also recorded
  there.
- The fifteen search-method sources retained on 2026-09-08 for
  [the annealing report](../../docs/project/research/research-2026-09-08-annealing-for-square-packing.md)
  are **raw-only** on the same terms:
  `ye-huang-lu-2013-iterated-tabu-search-unequal-circles`,
  `gensane-2004-dense-packings-equal-spheres-cube`,
  `addis-locatelli-schoen-2008-disk-packing-square`,
  `grosso-jamali-locatelli-schoen-2010-packing-equal-unequal-circles`,
  `lai-hao-xiao-glover-2023-perturbation-thresholding-search`,
  `odriozola-2009-replica-exchange-hard-spheres`,
  `johnson-aragon-mcgeoch-schevon-1989-annealing-part-i`,
  `johnson-aragon-mcgeoch-schevon-1991-annealing-part-ii`,
  `blair-santangelo-machta-2012-packing-squares-in-a-torus`,
  `berthold-kamp-mexi-pokutta-polik-2026-global-optimization-combinatorial-geometry`,
  `berthold-kamp-mexi-pokutta-polik-2026-out-of-the-box-packing-problems`,
  `ninarello-berthier-coslovich-2017-next-generation-glass-transition`,
  `xu-xiao-amos-2008-simulated-annealing-weighted-polygon-packing`,
  `anderson-irrgang-glotzer-2016-scalable-metropolis-hard-shapes`, and
  `gardeyn-vandenberghe-wauters-2025-sparrow-2d-nesting`. These are method sources
  rather than results about congruent squares, and a cleaned transcription would buy
  little: the report’s readings from them are specific numbered observations and tables.
  Three of those readings were checked against the retained bytes and the check is
  recorded in
  [the acquisition packet](web/annealing-methods-audit-2026-09-08/README.md); the rest
  are cited from abstracts, tables, or the report’s own reading, and the packet says
  which.
- The **seventy-two** simulation- and physics-method sources retained on 2026-09-09 for
  [the simulation mechanisms report](../../docs/project/research/research-2026-09-09-simulation-mechanisms-for-packing.md)
  are **raw-only** on the same terms, and are listed in
  [their own table](#simulation-and-physics-method-sources) below.
  Like the 2026-09-08 batch these are method sources rather than results about congruent
  squares, and a cleaned transcription would buy little: the report’s readings from them
  are specific numbered parameters, quoted sentences and tables.
  Eight of those readings were checked against the retained bytes and the check is
  recorded in
  [the acquisition packet](web/simulation-methods-audit-2026-09-09/README.md), which
  also names every source the pass could not obtain and says what the report does and
  does not claim from it.
  One of the seventy-two, `more-wu-1997-global-continuation-distance-geometry`, is an
  **image-only raster scan**: its faithful extraction is 28 bytes of form feeds and
  `pdftotext` reported no warning at all, so an `.ocr.md` sidecar is retained beside it
  on the same terms as the Stromquist memoranda, and the formulas the report quotes were
  read off rendered page images rather than off the OCR.
- Six papers retrieved on 2026-10-05, once this environment reached their hosts, are
  **raw-only** for now: `chung-graham-2009-packing-equal-squares-into-a-large-square`
  and `chung-graham-2020-efficient-packings-unit-squares-large-square`, in the Papers
  table, and four contact-dynamics papers from HAL, in
  [the simulation table](#simulation-and-physics-method-sources).
  Each `.raw.md` is `pdftotext -layout`; no reading rests on them yet.
- `gobel-1979-geometrical-packing-and-covering-problems` is **PDF-only**: the source is
  retained, but neither a cleaned transcription nor a faithful extraction has been
  produced. Claims resting on it must be checked against the page images.
- `roth-vaughan-1978-inefficiency-packing-squares` carries a **partial** cleaned
  transcription: abstract, introduction and Theorem, read from the rendered page image
  and reproduced verbatim; Sections 2–7 are not transcribed.
  The 1978 scan’s OCR loses subscripts, superscripts and interval notation, and
  transcribing it would mean reconstructing mathematics rather than reformatting it.
  The file opens with a banner saying so.
- The three `stromquist-1984-packing-unit-squares-inside-squares-*` memoranda are
  **image-only scans with concise reading aids**, not cleaned transcriptions.
  Their `.raw.md` files are unedited page-ordered Tesseract OCR for search, not source
  ground truth; formulas and figures must be checked against the PDFs.
- The three [MacIver 2026 manuscripts](web/maciver-square-packing-2026-09-07/README.md)
  have original PDFs, faithful `pdftotext -layout` extractions, and one shared reading
  aid. They have no cleaned transcriptions.
  The packet records their source claims, incomplete local verification, and the missing
  computational artifacts for the seventeen-square proof.

Writing the missing transcriptions is deferred deliberately rather than done hastily—
model-assisted cleanup is exactly what produced the reconstruction hazards tabulated in
the next section, and Roth–Vaughan is the argument for that caution: two independent
secondary sources reported a constant the paper does not contain.

## Reconstructed Passages: Read This Before Quoting a Formula

Cleanup was model-assisted, and on badly-extracted PDFs the models sometimes
**reconstructed** damaged mathematics rather than only reformatting it.
Every such passage is annotated inline with `GARBLED` or `NOTE`, and any file containing
them opens with a ⚠️ banner giving the count.

| File stem | Annotated | Notes |
| --- | --- | --- |
| `stromquist-2003-packing-10-or-11-unit-squares` | 3 | Figure 13’s four defining coordinates were interleaved by the raw multi-column extraction and then reconstructed incorrectly. The lists are now read directly from rendered PDF page 9. A second annotation preserves but corrects the paper’s own extraneous-root error in the middle Lemma 4 table. A third gives an explicit box escaping the printed Figure 14 set and distinguishes that proof gap from the separately proposed one-coordinate repair. |
| `erdos-graham-1975-on-packing-squares-with-equal-squares` | 20 | **Heavily damaged** 1975 typescript scan. The central theorem was *not extracted at all*—raw shows only `Theorem.` then `(1)`—and until 2026-10-02 the transcription supplied `w(α) = Θ(α^{7/11})` as a flagged reconstruction, a two-sided bound the paper does not state ([D-514](../../defects.md)). Three notes of that date read the rendered pages instead: PDF page 4 prints (1) as the upper bound `W(α) = O(α^{7/11})`, and printed page 6 says the authors have no nontrivial lower estimate; the proof’s two-sided symbol is the paper’s own `Ω`, defined as bounded on both sides and restored at every occurrence where the transcription had `Θ`; and the closing “just `Ω(α^{7/11})`” is the waste of the one construction, which gives the upper bound only. Most passages still marked `GARBLED` are legible on the rendered pages and have not been re-read. A reading aid, not a source. |
| `compound-perfect-squared-squares-1303.0599` | 9 | Nine passages, nearly all **tables and matrices** scrambled by multi-column extraction. Do not cite its tables. The cell read `10` until 2026-09-21, when `check_archive_annotations` first compared it with the file: the count is of markers, and one marker repairs two objects at once — the reduction vector `R` and the reduced currents matrix `B` share a single `GARBLED` note — which is the likeliest source of the tenth. |
| `bentz-2016-optimal-packings-22-and-33` | 9 | Probable “Stromberg” → “Stromquist” correction and a reconstructed distance bound in Lemma 7. Two notes, added 2026-09-20, correct the finishing line of Theorems 9 and 11, which the interleaved extraction had turned into `(√2−1)/2 ≈ 0.2071`: the PDF prints the line at `√2 − 1/2 ≈ 0.9142` and the midpoint standoff as `½√2 − ½ ≈ 0.2071`, which are the constants the last step needs. Two more, of the same date, repair Lemma 7’s proof: its bound is `0.505√2 ≈ 0.7142`, not the transcribed `0.505/√2 ≈ 0.3571`, and the printed lemma reference “Lemma 5” is restored with the note that Lemma 4 is the applicable one, so the transcription no longer silently corrects its source. An eighth, same date, restores the factor 2 the transcription dropped from the Theorem 9 budget line: PDF page 5 prints `2(√2 − ½) + 2·0.8 + 3·½√3 ≈ 6.0265 > 6`, and without the factor the transcribed left side is `≈ 5.1123`, below 6 and so false. A ninth records a slip of the source rather than of the transcription: PDF page 8 names case 2’s end point `(0.5, √2 − ½)` where Figure 3 has `(0.5, 0.9)`, and that step holds with either value (`0.49733` against `0.48444`, both under `½`), so the text is left as printed. |
| `friedman-ds7-packing-unit-squares-in-squares` | 3 | **The “Optimal?” column of Table 1 was INFERRED, not read**—the column exists in the original but its per-row values were lost, and the transcriber deduced them from the survey’s own theorems. Both appendix tables (53 and 29 rows) were likewise reassembled from interleaved extractions. The survey predates later results, so a blank means “not proved as of that revision”. **The research doc’s proof-status claims do not rest on this file**—they use Kingbird’s explicit “Proved by” attributions and the individual papers. |
| `square-packing-x06-wasted-area-2508.04603` | 6 | Three cells of the Section 5 comparison table; two Section 5 repairs (the omitted $\nu$ condition in Proposition 7 and the lost division bar in the reduction waste term); and the omitted upper bound on Section 3.1’s replacement index. Do not cite that table. |
| `arslanov-improved-packings-n-n-1` | 1 | One orientation-constraint formula unrecoverable; its numeric value is preserved. |
| `bentz-2010-optimal-packings-13-and-46` | 2 | Corollary 7: segments reconstructed **and an inequality direction changed** (`2√2−2 > b` in raw vs `b > 2√2−2` here). Direction UNVERIFIED. The leading claim—intersection length ≥ `2√2−2 ≈ 0.828`—is unambiguous in the raw and unaffected. A second annotation, audited 2026-08-31 under BC-106, records that published Lemma 10 prints `(1, 1.74)` where the argument needs `(1.74, 1)`: the lemma is refuted as printed by an exact escape certificate and certified under the corrected reading, and the rendered PDF places the transposition in the journal rather than in the extraction, so the text is left as printed. This row read `1` until 2026-09-21. |
| `kearney-shiu-2002-efficient-packing-unit-squares` | 1 | One chain of inequalities in Theorem 2’s proof not reconstructed; the conclusion is stated. |
| `mcclenagan-2026-optimally-packing-large-square` | 4 | One exponent `(3−√3)/2` reconstructed from fragments, flagged as possibly wrong; plus a source-level contradictory chain in Section 3. H-037 gives an independent local repair of the chain; it does not certify the full theorem. Two notes of 2026-10-02 correct the introduction’s history paragraph against rendered PDF page 1 ([D-515](../../defects.md)): the transcription had swapped the paragraph’s exponents, giving Montgomery `(3+√2)/7` where the page prints `(3−√3)/2` and the restored bound `(3−√3)/2` where it prints `(3+√2)/7`, and had written `√(log x)` twice where the page prints `log x`. The flagged reconstruction was the wrong one, and the unflagged Montgomery exponent was wrong as well. |

Files not listed carry no annotations.
Resolving `(cid:NN)` ligature artifacts, running headers, and page numbers is ordinary
cleanup, not reconstruction, and is not flagged.

**The rule:** if a formula sits near an annotation, check it against the `.raw.md`
before relying on it.
The research document cites only claims that are unambiguous in the raw extractions.

## Why This Archive Is Not Auto-Formatted

The repository auto-formats maintained Markdown with Flowmark on commit.
The paper and web archives are excluded for two independent reasons.
First, `.raw.md` files are byte-level ground truth, so reflowing them would void the
comparison with the model-assisted transcriptions.
Second, the cleaned `.md` files are archival transcriptions: formatting would retype
source characters such as straight quotes and ellipses merely to make them look tidy.

Inline mathematics is no longer the reason for the exclusion.
The pinned `flowmark-rs==0.4.0` keeps every `$...$` span whole, and
`devtools.check_math_spans` remeasures that property on copies.
The archive remains excluded because source and transcription fidelity still require it.

The same byte-level rule applies to whitespace.
Some faithful `pdfminer` output contains spaces on blank lines, so the root
`.gitattributes` disables Git whitespace diagnostics only for `resources/**/*.raw.md`.
Hand-written Markdown keeps the normal check; raw extraction bytes are never normalized
to satisfy a presentation rule.

`packing/resources/README.md` is formatted normally.

## Searching

Paths below are written from the repository root.

```bash
# Find every mention of a bound across the whole archive
grep -rn "unavoidable" packing/resources/ --include=*.md

# Search only cleaned papers, not raw extractions or HTML
grep -rn "3.877" packing/resources/papers/*.md

# Check a formula in a cleaned paper against the raw extraction
grep -n "sqrt" packing/resources/papers/stromquist-2003-*.raw.md
```

## Papers

Citation keys match those used in the research document.
This table holds sources about packing congruent squares.
Two further tables below hold method analogues from adjacent problems:
[rigidity and verification](#rigidity-and-verification-method-sources), and
[search and annealing](#search-and-annealing-method-sources).

| Key | Title | Authors | Year | Venue | File stem |
| --- | --- | --- | --- | --- | --- |
| **[Stromquist Memo I]** | Packing Unit Squares Inside Squares, I (Six Unit Squares) | W. Stromquist | 1984 | Daniel H. Wagner, Associates internal memorandum, September 11 | `stromquist-1984-packing-unit-squares-inside-squares-i-six-unit-squares` |
| **[Stromquist Memo II]** | Packing Unit Squares Inside Squares, II (Ten Unit Squares) | W. Stromquist | 1984 | Daniel H. Wagner, Associates internal memorandum, October 15 | `stromquist-1984-packing-unit-squares-inside-squares-ii-ten-unit-squares` |
| **[Stromquist Memo III]** | Packing Unit Squares Inside Squares, III (Cases with n ≤ 65 and Martin Gardner’s Conjecture for n = 11) | W. Stromquist | 1984 | Daniel H. Wagner, Associates internal memorandum, November 15 | `stromquist-1984-packing-unit-squares-inside-squares-iii-cases-through-65-and-gardner-conjecture` |
| **[Stromquist 2003]** | Packing 10 or 11 Unit Squares in a Square | W. Stromquist | 2003 | Electron. J. Combin. 10, #R8 | `stromquist-2003-packing-10-or-11-unit-squares` |
| **[Friedman DS7]** | Packing Unit Squares in Squares: A Survey and New Results | E. Friedman | 2009 | Electron. J. Combin., Dynamic Survey DS7 (first published 1998; the retained copy is the 2009 revision) | `friedman-ds7-packing-unit-squares-in-squares` |
| **[Kearney–Shiu 2002]** | Efficient packing of unit squares in a square | M. J. Kearney, P. Shiu | 2002 | Electron. J. Combin. 9, #R14 | `kearney-shiu-2002-efficient-packing-unit-squares` |
| **[Göbel 1979]** | Geometrical Packing and Covering Problems | F. Göbel | 1979 | *Packing and Covering in Combinatorics*, Math. Centre Tracts 106, 179–199 | `gobel-1979-geometrical-packing-and-covering-problems` |
| **[Bentz 2010]** | Optimal Packings of 13 and 46 Unit Squares in a Square | W. Bentz | 2010 | Electron. J. Combin. 17, #R126 | `bentz-2010-optimal-packings-13-and-46` |
| **[Bentz 2016]** | Optimal Packings of 22 and 33 Unit Squares in a Square | W. Bentz | 2016 | arXiv:1606.03746 | `bentz-2016-optimal-packings-22-and-33` |
| **[Erdős–Graham 1975]** | On packing squares with equal squares | P. Erdős, R. L. Graham | 1975 | JCTA 19, 119–123 (Stanford CS-TR-75-483) | `erdos-graham-1975-on-packing-squares-with-equal-squares` |
| **[Caoduro–Sebő]** | Packing, Hitting, and Colouring Squares | M. Caoduro, A. Sebő | 2022/24 | arXiv:2206.02185 | `caoduro-sebo-packing-hitting-colouring-squares` |
| **[Wegner-CE 2026]** | Counterexamples to Wegner’s Conjecture for Rectangles | see file | 2026 | arXiv:2606.17854 | `wegner-counterexamples-rectangles` |
| **[Martin 2000]** | Compactness Theorems for Geometric Packings | G. Martin | 2000 | arXiv:math/0005054 | `martin-2000-compactness-theorems-geometric-packings` |
| **[McClenagan 2026]** | Optimally Packing a Large Square by Unit Squares | R. McClenagan | 2026 | arXiv:2602.01484 | `mcclenagan-2026-optimally-packing-large-square` |
| **[Good-Squares 2025]** | Square Packing with Asymptotically Smallest Waste Only Needs Good Squares | H. D. Bui | 2025 | arXiv:2504.09489 | `square-packing-good-squares-2504.09489` |
| **[Waste-0.6 2025]** | Square packing with O(x^0.6) wasted area | H. D. Bui | 2025 | arXiv:2508.04603 | `square-packing-x06-wasted-area-2508.04603` |
| **[Arslanov et al.]** | Improved packings of n(n−1) unit squares in a square | M. Z. Arslanov, S. A. Mustafin, Z. K. Shangitbayev | 2021 | Electron. J. Combin. 28(4) | `arslanov-improved-packings-n-n-1` |
| **[CPSS 2013]** | Compound Perfect Squared Squares of the Order Twenties | see file | 2013 | arXiv:1303.0599 | `compound-perfect-squared-squares-1303.0599` |
| **[Gensane–Ryckelynck 2005]** | Improved Dense Packings of Congruent Squares in a Square | T. Gensane, P. Ryckelynck | 2005 | Discrete Comput. Geom. 34, 97–109 | `gensane-ryckelynck-2005-improved-dense-packings` |
| **[Nagamochi 2005]** | Packing Unit Squares in a Rectangle | H. Nagamochi | 2005 | Electron. J. Combin. 12, #R37 | `nagamochi-2005-packing-unit-squares-in-a-rectangle` |
| **[Wang–Dong–Li 2016]** | A New Result on Packing Unit Squares into a Large Square | S. Wang, T. Dong, J. Li | 2016 | arXiv:1603.02368 | `wang-dong-li-2016-new-result-packing-unit-squares` |
| **[Basic-Slivkova 2018]** | On optimal piercing of a square | B. Bašić, A. Slivková | 2018 | Discrete Applied Mathematics 247 | `basic-slivkova-2018-optimal-piercing-square` |
| **[Alpert et al. 2023]** | Homology of configuration spaces of hard squares in a rectangle | H. Alpert, U. Bauer, M. Kahle, R. MacPherson, K. Spendlove | 2023 | Algebraic & Geometric Topology 23, 2593–2626; arXiv:2010.14480 | `alpert-bauer-kahle-macpherson-spendlove-2023-hard-squares-configuration-spaces` |
| **[Alvarado-Garduño–González 2025]** | Square-section braid groups and Higman–Neumann–Neumann extensions | O. Alvarado-Garduño, J. González | 2025 | arXiv:2510.17707 | `alvarado-garduno-gonzalez-2025-square-section-braid-groups` |
| **[Roth–Vaughan 1978]** | Inefficiency in Packing Squares with Unit Squares | K. F. Roth, R. C. Vaughan | 1978 | JCTA 24, 170–186 | `roth-vaughan-1978-inefficiency-packing-squares` |
| **[El Moumni 1999]** | Optimal Packings of Unit Squares in a Square | S. El Moumni | 1999 | Studia Sci. Math. Hungar. 35, 281–290 | `el-moumni-1999-optimal-packings-unit-squares` |
| **[Trump 2023]** | Packing of 11 unit squares in a square with minimum size | W. Trump | 2023 | Author preprint | `trump-2023-packing-11-unit-squares` |
| **[Bal 2026]** | A 64-Rectangle Counterexample to Wegner’s Conjecture and LP Gaps up to 5/2 | A. K. Bal | 2026 | arXiv:2607.11318v2 | `bal-2026-64-rectangle-wegner-lp-gaps` |
| **[Dewar 2024]** | How many contacts can exist between oriented squares of various sizes? | S. Dewar | 2024 | Discrete Math. 347(4), 113879; arXiv:2210.10422v2 | `dewar-2024-contacts-oriented-squares` |
| **[Karakuş 2026]** | A counterexample to Nagamochi’s scoring lemma and a new rectangle packing bound | H. Karakuş | 2026 | arXiv:2609.37410v1, 29 September 2026; CC BY 4.0; retrieved 2026-10-02, cleaned copy written from the author’s LaTeX source | `karakus-2026-counterexample-nagamochi-scoring-lemma` |
| **[Chung–Graham 2009]** | Packing equal squares into a large square | F. Chung, R. Graham | 2009 | J. Combin. Theory Ser. A 116, 1167–1175; the authors’ 14-page copy, retrieved 2026-10-05 | `chung-graham-2009-packing-equal-squares-into-a-large-square` |
| **[Chung–Graham 2020]** | Efficient packings of unit squares in a large square | F. Chung, R. Graham | 2020 | Discrete Comput. Geom.; the authors’ 13-page preprint, retrieved 2026-10-05 | `chung-graham-2020-efficient-packings-unit-squares-large-square` |

## Contributed Research Packets

The owner-supplied
[complete n=11 research bundle](papers/n11-complete-research-bundle-2026-09-07/INTAKE.md)
was received on 2026-09-07 UTC; its complete 57-file distribution remains in the local
`attic/`. The tracked archive retains its research reports, source snapshot, figures,
checkers, replay outputs and delivered PDFs.
PDF publishing helpers and original distribution-integrity files stay in the attic.
The intake note records this selection, the adapted packaging documentation and the
scope of the replayed controls.
This is a contributed analysis packet; its proposals and supplied checks are not
automatically accepted campaign results.

[X-017](../campaign/explorations/X-017-compatibility-and-complete-case-covers.md) owns
the critical adaptation and complete source-to-record map.
[Agenda 027](../campaign/agendas/agenda-027-compatibility-and-restricted-families.md)
organizes the proposed work as a separate agenda.

## Private Correspondence

`private-correspondence/` holds unpublished letters and email that bear on the
mathematics, supplied by the project owner, transcribed verbatim and named for the
correspondent and the first message in the exchange.
The transcriptions are archived source in the sense the rest of this directory uses: not
edited to read more tidily, and cited where they are used.

Correspondence is weaker evidence than a paper, and is cited as such.
It is unrefereed, often written quickly, and its author may revise or withdraw a claim
in a later message—the one file here does exactly that twice.
Cite it for what its author says, never for what this project has established.

| Source | Correspondent | Dates | File |
| --- | --- | --- | --- |
| **[Stromquist 2026]** | Walter Stromquist | 2026-09-07 and 2026-09-09 | `email-stromquist-2026-09-07.md` |

Four things arrive in that exchange, and the record already speaks to each:

- **The repair for the 2003 Figure 14 proof.** The quadrilateral southwest of point `G`
  is not covered by Lemma 4, and Stromquist gives the coordinate he intended: `G` evenly
  spaced between `F` and the leftmost `A`, so `G = (0.8, s/2 - 0.05)`—`(0.8, 1.845)`
  serves—rather than the printed `(0.8, 1.85)`, with a row for `a = 0.945, b = 0.8` in
  the table after Lemma 4. This project found the printed point set unsound
  independently on 2026-08-24 ([D-152](../../defects.md)); what the letter adds is the
  author’s own intended coordinate, which no memo supplies.
- **Fractional packings, and a conjectured duality.** Weighted collections of squares
  under a unit depth constraint at every point, which any dots proof bans at total
  weight `n` alongside genuine `n`-packings.
  If the smallest container admitting fractional weight 11 is strictly smaller than the
  smallest admitting eleven squares, no certificate of this kind can reach the packing
  bound—which makes helper arguments necessary rather than convenient.
  Stromquist expects an LP duality here, and a continuous analogue matching largest
  fractional packing to smallest measure, but states he has never written the proof.
- **“Dots proofs” and helper arguments.** The 1980s terminology for the certificates
  this project builds, the finding from that period that `n = 6` admits no pure dots
  proof but does admit one preceded by a helper argument, the same shape he used for
  `n = 11`, and the open question of making helper arguments systematic.
- **Two withdrawals.** The `n = 26` contribution, on the ground that
  `5.62132 < 5.650629`, and the `n = 18` contribution, which he reports was not new even
  in 1984.

The exchange also points at three unpublished square-packing notes on the author’s own
site, linked as `-I`, `-II` and `-III` under Geometry on his research and publications
list; those are the 1984 memoranda already archived under `papers/`.

## Rigidity and Verification Method Sources

These papers and notes support the local-rigidity and certified-search program.
They are method analogues, not direct theorems about the global optimum for eleven
congruent squares. In particular, smooth-particle or tensegrity results require their
hypotheses to be matched to the square pose chart and its nonsmooth feature changes.

| Key | Title | Authors | Year | Venue | File stem |
| --- | --- | --- | --- | --- | --- |
| **[Connelly–Whiteley 1996]** | Second-Order Rigidity and Prestress Stability for Tensegrity Frameworks | R. Connelly, W. Whiteley | 1996 | SIAM J. Discrete Math. 9(3), 453–491 | `connelly-whiteley-1996-second-order-rigidity` |
| **[Donev et al. 2004]** | A Linear Programming Algorithm to Test for Jamming in Hard-Sphere Packings | A. Donev, S. Torquato, F. H. Stillinger, R. Connelly | 2004 | J. Comput. Phys. 197, 139–166 | `donev-torquato-stillinger-connelly-2004-jamming-lp` |
| **[Donev et al. 2007]** | Underconstrained Jammed Packings of Nonspherical Hard Particles: Ellipses and Ellipsoids | A. Donev, R. Connelly, F. H. Stillinger, S. Torquato | 2007 | Phys. Rev. E 75, 051304 | `donev-connelly-stillinger-torquato-2007-underconstrained-jammed-packings` |
| **[Connelly notes]** | Packings of Circles and Spheres, Lectures III and IV | R. Connelly | undated | Institut Henri Poincaré lecture slides | `connelly-packings-of-circles-and-spheres-lecture-notes` |

## Search and Annealing Method Sources

Retained on 2026-09-08 for
[Annealing for Square Packing](../../docs/project/research/research-2026-09-08-annealing-for-square-packing.md).
Only two of them are about squares at all, and neither sets a record for `s(n)`. They
are here because the report’s argument is about **search methods**, and the methods that
set packing records were developed on circles, disks and spheres, or measured on graph
problems. Every entry is raw-only.
The retrieval receipts, the checked readings, and the sources that could not be
retrieved are in
[`web/annealing-methods-audit-2026-09-08`](web/annealing-methods-audit-2026-09-08/README.md).

| Key | Title | Authors | Year | Venue | File stem |
| --- | --- | --- | --- | --- | --- |
| **[Gensane 2004]** | Dense Packings of Equal Spheres in a Cube | T. Gensane | 2004 | Electron. J. Combin. 11, #R33 | `gensane-2004-dense-packings-equal-spheres-cube` |
| **[Addis–Locatelli–Schoen 2008]** | Disk Packing in a Square: A New Global Optimization Approach | B. Addis, M. Locatelli, F. Schoen | 2008 | INFORMS J. Comput. 20(4), 516–524 (preprint) | `addis-locatelli-schoen-2008-disk-packing-square` |
| **[Grosso et al. 2010]** | Solving the problem of packing equal and unequal circles in a circular container | A. Grosso, A. R. M. J. U. Jamali, M. Locatelli, F. Schoen | 2010 | J. Global Optim. 47, 63–81 (preprint) | `grosso-jamali-locatelli-schoen-2010-packing-equal-unequal-circles` |
| **[Ye–Huang–Lü 2013]** | Iterated Tabu Search Algorithm for Packing Unequal Circles in a Circle | F. Ye, W. Huang, Z. Lü | 2013 | arXiv:1306.0694 | `ye-huang-lu-2013-iterated-tabu-search-unequal-circles` |
| **[Lai et al. 2023]** | Perturbation-based thresholding search for packing equal circles and spheres | X. Lai, J.-K. Hao, R. Xiao, F. Glover | 2023 | INFORMS J. Comput. (accepted manuscript) | `lai-hao-xiao-glover-2023-perturbation-thresholding-search` |
| **[Odriozola 2009]** | Replica Exchange Monte Carlo applied to Hard Spheres | G. Odriozola | 2009 | J. Chem. Phys. 131, 144107; arXiv:1010.2923 | `odriozola-2009-replica-exchange-hard-spheres` |
| **[Johnson et al. Part I]** | Optimization by Simulated Annealing: An Experimental Evaluation; Part I, Graph Partitioning | D. S. Johnson, C. R. Aragon, L. A. McGeoch, C. Schevon | 1989 | Oper. Res. 37(6), 865–892 | `johnson-aragon-mcgeoch-schevon-1989-annealing-part-i` |
| **[Johnson et al. Part II]** | Optimization by Simulated Annealing: An Experimental Evaluation; Part II, Graph Coloring and Number Partitioning | D. S. Johnson, C. R. Aragon, L. A. McGeoch, C. Schevon | 1991 | Oper. Res. 39(3), 378–406 | `johnson-aragon-mcgeoch-schevon-1991-annealing-part-ii` |
| **[Blair et al. 2012]** | Packing Squares in a Torus | D. W. Blair, C. Santangelo, J. Machta | 2012 | arXiv:1110.5348; J. Stat. Mech. | `blair-santangelo-machta-2012-packing-squares-in-a-torus` |
| **[Xu–Xiao–Amos 2008]** | Simulated Annealing for Weighted Polygon Packing | Y.-C. Xu, R.-B. Xiao, M. Amos | 2008 | arXiv:0809.5005 | `xu-xiao-amos-2008-simulated-annealing-weighted-polygon-packing` |
| **[Anderson et al. 2016]** | Scalable Metropolis Monte Carlo for simulation of hard shapes (HOOMD-blue HPMC) | J. A. Anderson, M. E. Irrgang, S. C. Glotzer | 2016 | Comput. Phys. Commun. 204, 21–30; arXiv:1509.04692 | `anderson-irrgang-glotzer-2016-scalable-metropolis-hard-shapes` |
| **[Ninarello et al. 2017]** | Models and algorithms for the next generation of glass transition studies | A. Ninarello, L. Berthier, D. Coslovich | 2017 | Phys. Rev. X 7, 021039; arXiv:1704.08864 | `ninarello-berthier-coslovich-2017-next-generation-glass-transition` |
| **[Berthold et al. 2026a]** | Global Optimization for Combinatorial Geometry Problems Revisited in the Era of LLMs | T. Berthold, D. Kamp, G. Mexi, S. Pokutta, I. Pólik | 2026 | arXiv:2601.05943 | `berthold-kamp-mexi-pokutta-polik-2026-global-optimization-combinatorial-geometry` |
| **[Berthold et al. 2026b]** | Out-of-the-Box Global Optimization for Packing Problems: New Models and Improved Solutions | T. Berthold, D. Kamp, G. Mexi, S. Pokutta, I. Pólik | 2026 | arXiv:2605.04850 | `berthold-kamp-mexi-pokutta-polik-2026-out-of-the-box-packing-problems` |
| **[Sparrow 2025]** | An open-source heuristic to reboot 2D nesting research | J. Gardeyn, G. Vanden Berghe, T. Wauters | 2025 | arXiv:2509.13329 | `gardeyn-vandenberghe-wauters-2025-sparrow-2d-nesting` |

## Simulation and Physics Method Sources

Retained on 2026-09-09 for
[Physics and Simulation Mechanisms for Square Packing](../../docs/project/research/research-2026-09-09-simulation-mechanisms-for-packing.md).
None of them is about congruent squares in a square, and none sets a record for `s(n)`.
They are here because that report’s argument is about **mechanisms that move bodies
under a simulated physical or geometric rule**, and those mechanisms were developed on
disks, spheres, ellipses, polyhedra and, in the graphics half, on nothing in particular.
Every entry is raw-only, with the one image-only exception named above.
The acquisition URLs, retrieval timestamps, per-file SHA-256 hashes, the eight readings
checked against the retained bytes, the screened-out material, and every source that
could not be retrieved are in
[`web/simulation-methods-audit-2026-09-09`](web/simulation-methods-audit-2026-09-09/README.md).

### Inflation, event-driven dynamics and billiards

| Source | File stem |
| --- | --- |
| Lubachevsky, *How to Simulate Billiards and Similar Systems*, J. Comput. Phys. 94, 1991 | `lubachevsky-1991-how-to-simulate-billiards` |
| Donev, Torquato & Stillinger, *Neighbor list collision-driven molecular dynamics for nonspherical hard particles*, 2005 | `donev-torquato-stillinger-2005-neighbor-list-collision-driven-nonspherical` |
| Skoge, Donev, Stillinger & Torquato, *Packing hyperspheres in high-dimensional Euclidean spaces*, 2006 | `skoge-donev-stillinger-torquato-2006-packing-hyperspheres-high-dimensional-euclidean-spaces` |
| Torquato & Stillinger, *Jammed hard-particle packings: from Kepler to Bernal and beyond*, Rev. Mod. Phys. 82, 2010 | `torquato-stillinger-2010-jammed-hard-particle-packings-kepler-bernal` |
| Jiao, Stillinger & Torquato, *Optimal packings of superdisks*, 2008 | `jiao-stillinger-torquato-2008-dense-packings-superdisks` |
| Jiao, Stillinger & Torquato, *Maximally random jammed packings of superballs*, 2010 | `jiao-stillinger-torquato-2010-mrj-packings-superballs` |
| Klement, Lee, Anderson & Engel, *Newtonian event-chain Monte Carlo and collision prediction with polyhedral particles*, 2021 | `klement-engel-2021-newtonian-event-chain-monte-carlo-collision-prediction-polyhedra` |
| Hoover, Hoover & Bannerman, *Single-speed molecular dynamics of hard parallel squares and cubes*, 2009 | `hoover-hoover-bannerman-2009-single-speed-md-hard-parallel-squares-cubes` |
| Hoy, *Ultradense jammed ellipse packings via biased SWAP*, 2024 | `hoy-2024-ultradense-jammed-ellipse-packings-biased-swap` |
| Bannerman, Sargant & Lue, *DynamO: a free O(N) general event-driven molecular dynamics simulator*, 2011 | `bannerman-sargant-lue-2011-dynamo-free-event-driven-md-simulator` |
| Boll, Donovan, Graham & Lubachevsky, *Improving dense packings of equal disks in a square*, 2000 | `boll-donovan-graham-lubachevsky-2000-improving-dense-packings-disks-square` |
| Graham & Lubachevsky, *Repeated patterns of dense packings of equal disks in a square*, 1996 | `graham-lubachevsky-1996-repeated-patterns-dense-packings-disks-square` |
| Graham & Lubachevsky, *Dense packings of equal disks in an equilateral triangle*, 1995 | `graham-lubachevsky-1995-dense-packings-disks-equilateral-triangle` |
| Lubachevsky & Graham, *Curved hexagonal packings of equal disks in a circle*, 1997 | `lubachevsky-graham-1997-curved-hexagonal-packings-disks-circle` |

### Adaptive shrinking cell, and contact dynamics

| Source | File stem |
| --- | --- |
| Torquato & Jiao, *Dense packings of the Platonic and Archimedean solids*, Nature 460, 2009 | `torquato-jiao-2009-dense-packings-platonic-archimedean-solids` |
| Torquato & Jiao, *Dense packings of polyhedra: Platonic and Archimedean solids*, Phys. Rev. E 80, 2009 | `torquato-jiao-2009-dense-packings-polyhedra-platonic-archimedean` |
| Torquato & Jiao, *Robust algorithm to generate a diverse class of dense sphere packings via linear programming*, Phys. Rev. E 82, 2010 | `torquato-jiao-2010-robust-algorithm-sphere-packings-linear-programming` |
| Jiao, Stillinger & Torquato, *Optimal packings of superballs*, 2009 | `jiao-stillinger-torquato-2009-optimal-packings-superballs` |
| Atkinson, Jiao & Torquato, *Maximally dense packings of two-dimensional convex and concave noncircular particles*, 2012 | `atkinson-jiao-torquato-2012-maximally-dense-packings-2d-noncircular` |
| Maher, Stillinger & Torquato, *Kinetic frustration effects on dense two-dimensional packings of convex particles*, 2021 | `maher-stillinger-torquato-2021-kinetic-frustration-2d-convex-packings` |
| Fu, Steinhardt, Zhao, Socolar & Charbonneau, *Hard sphere packings within cylinders*, 2016 | `fu-steinhardt-zhao-socolar-charbonneau-2016-hard-sphere-packings-within-cylinders` |
| Fayen, Jagannathan & Foffi, *Infinite-pressure phase diagram of binary mixtures of hard disks*, 2020 | `fayen-jagannathan-foffi-2020-infinite-pressure-phase-diagram-binary-hard-disks` |
| Unger & Kertesz, *The contact dynamics method for granular media*, 2003 | `unger-kertesz-2003-contact-dynamics-method-granular-media` |
| Unger, Kertesz & Wolf, *Force indeterminacy in the jammed state of hard disks*, 2005 | `unger-kertesz-wolf-2005-force-indeterminacy-jammed-hard-disks` |
| Dubois, Acary & Jean, *The Contact Dynamics method: a nonsmooth story*, C. R. Mecanique 346, 2018 | `dubois-acary-jean-2018-contact-dynamics-method-nonsmooth-story` |
| Shaebani, Unger & Kertesz, *Generation of homogeneous granular packings: contact dynamics at constant pressure*, 2008 | `shaebani-unger-kertesz-2008-homogeneous-granular-packings-contact-dynamics-pressure-bath` |
| Shojaaee, Shaebani, Brendel, Torok & Wolf, *Parallel contact dynamics by adaptive hierarchical domain decomposition*, 2012 | `shojaaee-shaebani-brendel-torok-wolf-2012-parallel-contact-dynamics-domain-decomposition` |
| Olsen & Kamrin, *Resolving force indeterminacy in contact dynamics using compatibility conditions*, 2018 | `olsen-kamrin-2018-force-indeterminacy-contact-dynamics` |
| Preclik & Rude, *Ultrascale simulations of non-smooth granular dynamics*, 2015 | `preclik-rude-2015-ultrascale-simulations-nonsmooth-granular-dynamics` |
| Mazhar, Heyn & Pazouki et al., *Chrono: a parallel multi-physics library*, 2013 | `mazhar-heyn-pazouki-2013-chrono-parallel-multiphysics-library` |
| Azema, Estrada & Radjai, *Particle shape dependence in 2D granular media*, 2012 | `azema-estrada-radjai-2012-particle-shape-dependence-2d-granular` |
| Azema, Radjai & Saussine, *Quasistatic rheology of irregular polyhedral particles*, 2009 | `azema-radjai-saussine-2009-quasistatic-rheology-irregular-polyhedral-particles` |
| Moreau, *Some numerical methods in multibody dynamics: application to granular materials*, Eur. J. Mech. A/Solids 13, 1994; retrieved 2026-10-05 | `moreau-1994-numerical-methods-multibody-dynamics-granular-materials` |
| Jean, *The non-smooth contact dynamics method*, Comput. Methods Appl. Mech. Engrg. 177, 1999; retrieved 2026-10-05 | `jean-1999-non-smooth-contact-dynamics-method` |
| Radjai & Richefeu, *Contact dynamics as a nonsmooth discrete element method*, Mech. Mater. 41, 2009; retrieved 2026-10-05 | `radjai-richefeu-2009-contact-dynamics-nonsmooth-discrete-element-method` |
| Radjai, Jean, Moreau & Roux, *Force distributions in dense two-dimensional granular systems*, Phys. Rev. Lett. 77, 1996; retrieved 2026-10-05 | `radjai-jean-moreau-roux-1996-force-distributions-dense-2d-granular-systems` |

### Constraint projection, position-based dynamics and differentiable simulation

| Source | File stem |
| --- | --- |
| Gravel & Elser, *Divide and concur: a general approach to constraint satisfaction*, Phys. Rev. E 78, 2008 | `gravel-elser-2008-divide-and-concur` |
| Kallus, Elser & Gravel, *A method for dense packing discovery*, 2010 | `kallus-elser-gravel-2010-method-dense-packing-discovery` |
| Kallus, Elser & Gravel, *Dense periodic packings of tetrahedra with small repeating units*, 2010 | `kallus-elser-gravel-2010-dense-periodic-packings-tetrahedra` |
| Kallus, *Solving geometric puzzles with divide and concur*, Cornell thesis, 2011 | `kallus-2011-solving-geometric-puzzles-with-divide-and-concur` |
| Elser, *How densely can spheres be packed with moderate effort in high dimensions?*, 2023 | `elser-2023-how-densely-can-spheres-be-packed-moderate-effort` |
| Elser, *The complexity of bit retrieval*, 2016 | `elser-2016-complexity-of-bit-retrieval` |
| Elser, *Learning without loss*, 2019 | `elser-2019-learning-without-loss` |
| Lal, *The flow limit of reflect-reflect-relax*, 2025 | `lal-2025-flow-limit-reflect-reflect-relax` |
| Mueller, Heidelberger, Hennix & Ratcliff, *Position based dynamics*, 2007 | `muller-heidelberger-hennix-2007-position-based-dynamics` |
| Macklin, Mueller & Chentanez, *XPBD: position-based simulation of compliant constrained dynamics*, 2016 | `macklin-muller-chentanez-2016-xpbd` |
| Macklin, Storey, Lu et al., *Small steps in physics simulation*, 2019 | `macklin-storey-lu-2019-small-steps-physics-simulation` |
| Mueller, Macklin, Chentanez et al., *Detailed rigid body simulation with extended position based dynamics*, 2020 | `muller-macklin-chentanez-2020-detailed-rigid-body-xpbd` |
| Bender, Mueller & Macklin, *A survey on position based dynamics*, 2017 | `bender-muller-macklin-2017-survey-position-based-dynamics` |
| Stuyck & Chen, *DiffXPBD: differentiable position-based simulation of compliant constraint dynamics*, 2023 | `stuyck-chen-2023-diffxpbd` |
| Hu, Anderson, Li et al., *DiffTaichi: differentiable programming for physical simulation*, 2020 | `hu-anderson-li-2020-difftaichi` |
| Freeman, Frey, Raichuk et al., *Brax: a differentiable physics engine for large scale rigid body simulation*, 2021 | `freeman-frey-raichuk-2021-brax` |
| Werling, Omens, Lee et al., *Fast and feature-complete differentiable physics*, 2021 | `werling-omens-lee-2021-fast-feature-complete-differentiable-physics` |
| Howell, Le Cleac’h, Kolter et al., *Dojo: a differentiable physics engine for robotics*, 2022 | `howell-le-cleach-kolter-2022-dojo-differentiable-physics-engine` |
| Suh, Simchowitz, Zhang et al., *Do differentiable simulators give better policy gradients?*, ICML 2022 | `suh-simchowitz-zhang-2022-do-differentiable-simulators-give-better-policy-gradients` |
| Metz, Freeman, Schoenholz & Kachman, *Gradients are not all you need*, 2021 | `metz-freeman-schoenholz-2021-gradients-are-not-all-you-need` |
| Zhong, Han & Brikis, *Differentiable physics simulations with contacts: do they have correct gradients?*, 2022 | `zhong-han-brikis-2022-differentiable-physics-contacts-correct-gradients` |
| Antonova, Yang, Jatavallabhula et al., *Rethinking optimization with differentiable simulation*, 2022 | `antonova-yang-jatavallabhula-2022-rethinking-optimization-differentiable-simulation` |
| Gupta & Raman, *Differentiable packing of irregular 3D objects with adaptive container estimation*, 2026 | `gupta-raman-2026-differentiable-packing-irregular-3d-objects` |
| Wang & Lu, *Image-space collage and packing with differentiable rendering*, 2024 (screened) | `wang-lu-2024-image-space-collage-and-packing-differentiable-rendering` |
| Debnath, Tiwari, Sadekar & Raman, *RASP: shadow-guided packing*, 2025 (screened) | `debnath-tiwari-sadekar-2025-rasp-shadow-guided-packing` |
| Zhang, Lyu, Rudra et al., *Sequential object placement with convex decomposition*, 2026 (screened) | `zhang-lyu-rudra-2026-sequential-object-placement-convex-decomposition` |

### Smoothed penalties, continuation, and nonlinear-programming packing

| Source | File stem |
| --- | --- |
| Nurmela & Ostergard, *Packing up to 50 equal circles in a square*, DCG 18, 1997 | `nurmela-ostergard-1997-packing-up-to-50-equal-circles-in-a-square` |
| Nurmela & Ostergard, *More optimal packings of equal circles in a square*, DCG 22, 1999 | `nurmela-ostergard-1999-more-optimal-packings-of-equal-circles-in-a-square` |
| More & Wu, *Global continuation for distance geometry problems*, Argonne MCS-P505-0395, 1995 | `more-wu-1997-global-continuation-distance-geometry` |
| Birgin & Sobral, *Minimizing the object dimensions in circle and sphere packing problems*, 2008 | `birgin-sobral-2008-minimizing-object-dimensions-circle-sphere-packing` |
| Birgin & Gentil, *New and improved results for packing identical unitary radius circles*, 2010 | `birgin-gentil-2010-packing-unitary-radius-circles-triangles-rectangles-strips` |
| Birgin, Martinez & Nishihara, *Orthogonal packing of rectangular items within arbitrary convex regions*, 2006 | `birgin-martinez-nishihara-2006-orthogonal-packing-arbitrary-convex-regions` |
| Birgin, *Applications of nonlinear programming to packing problems*, 2016 | `birgin-2016-applications-nonlinear-programming-packing` |
| Romanova, Bennell, Stoyan & Pankratov, *Packing of concave polyhedra with continuous rotations*, EJOR, 2018 | `romanova-bennell-stoyan-2018-packing-concave-polyhedra-continuous-rotations` |
| Peralta, Andretta & Oliveira, *Solving irregular strip packing problems with free rotations using separation lines*, 2018 | `peralta-andretta-oliveira-2018-irregular-strip-packing-free-rotations-separation-lines` |
| Yaskov & Chugay, *Packing equal spheres by block coordinate descent*, 2020 | `yaskov-chugay-2020-packing-equal-spheres-block-coordinate-descent` |
| Lopez & Beasley, *Packing unequal rectangles and squares using formulation space search*, 2018 | `lopez-beasley-2018-packing-unequal-rectangles-squares-formulation-space-search` |
| He, Ye & Wang, *An efficient quasi-physical quasi-human algorithm for packing equal circles in a circular container*, 2018 | `he-ye-wang-2018-quasi-physical-quasi-human-equal-circles` |
| Zhou, He & Zheng, *Geometric batch optimization for packing equal circles*, 2023 | `zhou-he-zheng-2023-geometric-batch-optimization-equal-circles` |
| Hansmann & Wille, *Global optimization by energy landscape paving*, 2002 | `hansmann-wille-2002-global-optimization-energy-landscape-paving` |

## Web Sources

The
[September 22 external certificate packet](web/external-square-certificates-2026-09-22/README.md)
retains complete pinned Tokoharu, Marc Leonard Overbeck (Kleddamag), Hiroaki Hosono
(wand125) and Guzhou source trees, the supplied social threads, executable replay
receipts and independent audit controls.
Its Frontier keys are **[Tokoharu density 2026]**, **[Kleddamag n11 2026]** and
**[wand125 point bounds 2026]**. The
[integration review](../../docs/project/reviews/review-2026-09-22-external-square-certificates-integration.md)
distinguishes literal reported bounds, verified replays and proposed native extensions.

The [Wang–Li packet](web/wang-li-n11-2026-09-29/README.md) retains Ke Wang and Can Li’s
Zenodo record 23038546: Overbeck’s `s(11)` certificate reweighted and scaled to
`s(11) > 3875000000/999999999`, its two verifiers, the preprint, and this repository’s
full replays, native coverage and controls, under **[Wang Li n11 2026]**, T-061.

Hosono’s
[September 27 rectangle packet](web/wand125-rectangle-certificates-2026-09-27/README.md)
pins his later rectangle-density certificates for 44 counts from `n = 18` to `n = 78`,
built with Tokoharu’s solver and decided by Tokoharu’s interval verifier, under
**[wand125 rectangle bounds 2026]**. It retains each standing certificate’s exact
candidate and upstream run record, digests every other file of the source tree, and
keeps the first-party preflight and coverage-replay receipts.

The [September 28 update](web/wand125-x-update-2026-09-28/README.md), under
**[wand125 X update 2026-09-28]**, keeps three messages Hosono sent the owner on X,
where he posts as @wand_125, two on 28 September and one on 29 September, and a byte
capture of the `n ≤ 100` lower-bound table the first two link.
They report evand’s `s(21) = 5` and `s(45) = 7`, rectangle-density bounds to `n = 95`
and `s(50) ≥ 37/5`, none of it acquired here when they arrived; the packet maps each
claim to the record and to the bead that owns its intake, and each has since been
retained in its own packet.
The third announces `wand125/square-packing-tools`, the tools behind those certificates.

Four packets of 28 September retain those results:
[Hosono’s 50 standing rectangle certificates at `39d8ecc`](web/wand125-rectangle-certificates-2026-09-28/README.md),
[its point-only and mixed certificates](web/wand125-point-and-mixed-2026-09-28/README.md)
for `s(21)`, `s(45)` and `s(50)`,
[Evan Daniel’s mixed covers](web/evand-square-packing-2026-09-28/README.md) for
`s(21) = 5` and `s(45) = 7`, and
[Guzhou0806’s R067 and R068](web/n17-guzhou-r068-2026-09-28/README.md) at `n = 17`.

Three packets of 29 September retain parallel upper bounds:
[Francisco Couzo’s 49 packings](web/franciscouzo-square-packing-2026-09-27/README.md)
for `n = 68…307`, which issue #227 asked this project to register,
[Joost de Winter’s `s(211) < 15`](web/de-winter-square-packing-211-2026-09-16/README.md),
and [Griffin Casson’s 39 packings](web/casson-square-packing-2026-09-23/README.md) for
`n = 103…307`, each of which Couzo’s beats.
The first two publish no licence, and their packets take the derived-only form of the
[known-best retention policy](web/known-best-packings/README.md), keeping derived facts
and metadata only; Casson’s packings are CC BY 4.0 and retained byte for byte.
Every Couzo and de Winter packing is certified here by an exact rational replay whose
certificates are under `packing/witnesses/`. A fourth, of 5 October,
[retains the seven packings Couzo lowered on 3 October](web/franciscouzo-square-packing-2026-10-03/README.md),
at `n = 208, 209, 228, 263, 272, 303` and `306`, and certifies them the same two ways
(T-092).

### Recent External GitHub Repositories

The repository links below are the moving discovery points for current work.
A branch head is not evidence for a registered claim: each claim, replay and review
cites an immutable tag or full commit and a retained packet under `web/`. When an
upstream branch moves, a dated intake may add a new pin; the older packet and citation
key remain bound to the bytes they originally named.

| Repository | Role in this record | Pinned record |
| --- | --- | --- |
| [Queuingtheorydotcom/Jatloe12SquaresFormalized, n12 Lean](https://github.com/Queuingtheorydotcom/Jatloe12SquaresFormalized/tree/d0caf4532a7ead68be1389ef87387b126fc2e0ab/Lean/Proofs/N12-jatloe) | Jatloe’s Lean 4 proof `N12Compact.Final.optimality : S12.packingConstant12 = 4` of 16 October 2026, that $s(12) = 4$, formalized with Ben Gurevitch and Lewis and published by Manasseh Ahmed, tracked on #810; 5,377 project modules with 2,572 uses of `native_decide`, accepted upstream on reused compiled objects; reported, not built here | **[Jatloe n12 Lean 2026-10-16]**; [16 October packet](web/jatloe-n12-lean-2026-10-16/README.md), pin `d0caf4532a7ead68be1389ef87387b126fc2e0ab`, no licence; the statement closure, the assembly, the run’s evidence and the written mathematics retained, the release’s two archives pinned by size and SHA-256 |
| [wand125/square-packing-bounds, n21 zero-margin Lean](https://github.com/wand125/square-packing-bounds/tree/77636c63f45a90d9a829417a1722a3bf9bfef37d/point_n21_L5/lean/zero-margin) | Hiroaki Hosono’s hypothesis-free Lean proof `n21pts_eq_5 : minSide 21 = 5` of 29 September 2026, registered as T-234, a formalization of the point-only route of T-055 on Evan Daniel’s zero-margin box tree; reported, not built here | **[wand125 n21 zero-margin Lean 2026-09-29]**; [29 September packet](web/wand125-n21-zero-margin-lean-2026-09-29/README.md), MIT-licensed pin `77636c63f45a90d9a829417a1722a3bf9bfef37d`; the library it builds on at evand `6aa82ba4` is retained byte for byte in earlier evand packets |
| [wand125/square-packing, n59 Lean kernel proof](https://github.com/wand125/square-packing/tree/f9a77b7d38fd60144b78fe290c94f841ab626156/problems/square-lower-bounds/certificates/k2m5_n59_L8/lean) | Hiroaki Hosono’s Lean kernel proof `s59_eq_8 : minSide 59 = 8` of 11 October 2026, registered as T-235, a formalization of T-066 on Evan Daniel’s mixed-measure checker; 43,444 generated files not stored, 862 CPU-hours by the source’s receipt; reported, not built here | **[wand125 n59 Lean kernel 2026-10-11]**; [11 October packet](web/wand125-n59-lean-kernel-2026-10-11/README.md), MIT-licensed pin `f9a77b7d38fd60144b78fe290c94f841ab626156`; the library at evand `1718a580` is retained byte for byte in the 7 October evand packet |
| [evand/square-packing, S12HLower Lean kernel proof](https://github.com/evand/square-packing/tree/f58a01774a733b232a88576470332185d8d11641/s12/lean) | Evan Daniel’s Lean kernel proof `s12_ge_15680_3951 : (15680/3951 : ℝ) ≤ minSide 12`, first committed on 28 September 2026, from T-049’s certificate through the BoxTree verifier; its 320 part files generated and not stored; registered as T-249, a formalization of T-049; reported, not built here | **[Daniel S12H Lean 2026-09-28]**; retained in the [7 October evand packet](web/evand-exact-and-local-reports-2026-10-07/README.md), MIT, pin `f58a01774a733b232a88576470332185d8d11641`, with its nine-module closure receipt |
| [evand/square-packing, Valid7 Lean kernel proof at 060c1a1](https://github.com/evand/square-packing/tree/060c1a1052029f81f30c8a97134ee03666b1bb77/lean) | Hiroaki Hosono’s Lean kernel proof of Evan Daniel’s Valid7 and so of s(k² − 3) = k for every k ≥ 6, merged as PR #6 on 11 October 2026; the 9,800 root modules generated from the release `data/valid7-lean-certs-v1`, whose pickles carry the run’s 9,800 root names (`devtools.audit_valid7_roots`); registered with version 2 as T-250, a formalization of T-064; reported, not built here | **[wand125 Valid7 Lean 2026-10-11]**; [11 October packet](web/evand-valid7-lean-2026-10-11/README.md), MIT, pin `060c1a1052029f81f30c8a97134ee03666b1bb77`: the closure (55 modules), the generators and VALID7.md; `v7cert.tar.zst` pinned by SHA-256 in its root-name receipt |
| [wand125/square-packing, Valid7 Lean kernel proof version 2](https://github.com/wand125/square-packing/tree/649a92042b4b79dda1eca1749c34029aee60990e/lean/valid7) | Version 2 of Hosono’s Valid7 kernel proof, 17 October 2026: the same theorem from the same certificates with re-certified leaves, 62,626 generated files in the release `valid7-lean-v2`, a recorded run of 798 CPU-hours; T-250 with version 1; reported, not built here | **[wand125 Valid7 Lean v2 2026-10-17]**; [17 October packet](web/wand125-valid7-lean-v2-2026-10-17/README.md), pin `649a92042b4b79dda1eca1749c34029aee60990e`; the folder states no licence, so its twelve files are pinned by digest and none retained |
| [wand125/square-packing, ValidTilt9 Lean kernel proof](https://github.com/wand125/square-packing/tree/319a779efcc78db2f92bffc87844446f8723b01d/problems/square-lower-bounds/certificates/k2m4_n77_L9/lean) | Hosono’s Lean kernel proof of Daniel’s ValidTilt9 and so of s(k² − 4) = k for every k ≥ 8, 16 October 2026, #643; 1,275,911 generated files not stored, about 7,390 CPU-hours and 230 GB by the source’s receipts; registered as T-251, a formalization of T-081; reported, not built here | **[wand125 ValidTilt9 Lean 2026-10-16]**; [16 October packet](web/wand125-validtilt9-lean-2026-10-16/README.md), MIT-licensed pin `319a779efcc78db2f92bffc87844446f8723b01d`; every file of the closure retained here, the release’s assets pinned by digest |
| [evand/square-packing, Fang and Ryu in Lean](https://github.com/evand/square-packing/tree/8475bdf41571c59c8c240aedaddc48e19e0e4707/lean/Sqpack) | Evan Daniel’s Lean proofs, 18 October 2026, of Kevin Fang’s Theorems 1 and 2 (T-163), unconditional, on 18 exact piece certificates, registered as T-236, and of Sungjoon Ryu’s $c^*(k) \le 8\lceil\sqrt{k-4}\rceil - 1$ for every $k \ge 6$ (the asymptotic register’s row from #471); reported, not built here | **[Daniel Fang and Ryu Lean 2026-10-18]**; [18 October packet](web/evand-fang-ryu-lean-2026-10-18/README.md), MIT-licensed pin `8475bdf41571c59c8c240aedaddc48e19e0e4707` |
| [evand/square-packing, c*(k) ≤ 4⌈√(2k − 7)⌉ − 1 in Lean](https://github.com/evand/square-packing/tree/aa12b989aa7d4244c57ea6c3b06bb36318bd41ea/certificates/k2-minus-c) | Evan Daniel’s Lean proof, 18 October 2026, of $c^*(k) \le 4\lceil\sqrt{2k-7}\rceil - 1$ for every $k \ge 7$ (`packs_sub_4sqrt2_layers`, first at `4b456fe`): Ryu’s L-shaped packing with axis-parallel layers in the band ends; a reported row of the asymptotic register, credited before Kevin Fang’s Theorem A; with the write-up *Short of a Square*; reported, not built here | **[Daniel k2-minus-c Lean 2026-10-18]**; [18 October packet](web/evand-k2-minus-c-lean-2026-10-18/README.md), MIT-licensed pin `aa12b989aa7d4244c57ea6c3b06bb36318bd41ea` |
| [evand/square-packing, small-n rectangles in Lean](https://github.com/evand/square-packing/tree/7051f4eabf7f9b2509ad1e7cc296f57d19482027/lean/Sqpack) | Evan Daniel’s Lean proofs, 21 October 2026, of which rectangles hold two to four unit squares and of the four-point bound for five, which at equal sides give $s(2) = s(3) = s(4) = 2$ and $s(5) = 2 + 1/\sqrt{2}$; a second machine route after chelokot’s, registered with it as T-238, a formalization of T-237; reported, not built here | **[Daniel small-n rectangles Lean 2026-10-22]**; [22 October packet](web/evand-rect-small-n-lean-2026-10-22/README.md), MIT-licensed pin `7051f4eabf7f9b2509ad1e7cc296f57d19482027` |
| [chelokot/square-packing-archive, small n in Lean](https://github.com/chelokot/square-packing-archive/tree/753079eb37d8d16225a5dc1f56e493a3c3b243f4/formal/SquarePackingArchive/Records) | chelokot’s Lean proofs, August 2026, of $s(2) = s(3) = s(4) = 2$ and `s5_eq_goebel`, $s(5) = 2 + \sqrt{2}/2$, by Friedman’s four unavoidable points, registered with Daniel’s route as T-238, a formalization of T-237; the archive at this commit was built here on 2 October 2026 for T-086, and its log prints these theorems’ axioms | **[chelokot small-n Lean 2026-09-05]**; [5 September packet](web/chelokot-small-n-lean-2026-09-05/README.md), Apache-2.0 pin `753079eb37d8d16225a5dc1f56e493a3c3b243f4`, the pin of **[chelokot Nagamochi counterexample 2026]** |
| [evand/square-packing, n229 opening](https://github.com/evand/square-packing/tree/e0338c7becf95dbc7584b48d8868c0a1cd21079c/search/packer/candidates) | Daniel’s opening upper-bound report in #674, `15.650163254859`, preserving Daniel after Couzo #672 after de Winter #668 | **[Daniel n229 dilation 2026-10-17]**; [17 October packet](web/evand-n229-dilation-2026-10-17/README.md), MIT-licensed pin `e0338c7becf95dbc7584b48d8868c0a1cd21079c`; [T-198](../frontier/RESULTS.md), V3/C3 after the [review of 19 October 2026](../../docs/project/reviews/review-2026-10-19-upper-bound-imports-659-664-669-674.md); superseded at 229 by the update, T-199 |
| [evand/square-packing, n229 update](https://github.com/evand/square-packing/tree/00e68dfbe1d29ab5dbab1cddfb8f6ca19d5470db/search/packer/candidates) | Daniel’s current requested upper bound in #674, `15.650161513896`, after its retained opening report and with the same lineage | **[Daniel n229 dilation update 2026-10-18]**; [18 October packet](web/evand-n229-dilation-update-2026-10-18/README.md), MIT-licensed pin `00e68dfbe1d29ab5dbab1cddfb8f6ca19d5470db`; [T-199](../frontier/RESULTS.md), V3/C3 after the [review of 19 October 2026](../../docs/project/reviews/review-2026-10-19-upper-bound-imports-659-664-669-674.md); the house at 229 from 19 October 2026 |
| [JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) | Joost de Winter’s reported upper bounds at 227, 229 and 260, issue #668; [T-196](../frontier/RESULTS.md), V3/C3 on both project exact routes, which accept all 3 certificates and refuse all 6 controls, and accepted by the [20 October review](../../docs/project/reviews/review-2026-10-20-de-winter-668-upper-bounds.md); the house best packing at 227 from 20 October 2026 until Evan Daniel’s solved view of Couzo’s #672 refinement (T-225) replaced it on 22 October, and at 260 from 20 October until T-223 replaced it on 21 October (#706); T-199 was kept at 229 until T-225 replaced it there on 22 October | **[de Winter upper bounds 2026-10-17]**; [17 October packet](web/de-winter-upper-bounds-227-229-260-2026-10-17/README.md), retained at MIT-licensed `9bf5d9be4d0ca13a1dbef7d7953032fe87d4e81d`; the three witness directories are unchanged from original claim pin `c95c4938f068ed44a1819ef973e770ec241aa567` |
| [JoostdeWinter/joostdewinter.github.io, square-packing-above-324](https://github.com/JoostdeWinter/joostdewinter.github.io/tree/643dc9ad4d3dbd71a9a05558c7f6116b809ba930/square-packing-above-324) | Joost de Winter’s 19 reported upper bounds beyond the corpus, issue #666: 464, and 509 to 1568 below the integer grid, by the staircase-rectangle and four-block method of Arslanov, Mustafin and Shangitbayev; the 11 at or below 1024 are dated beyond-horizon rows, recorded in report order by the [backlog ledger of 22 October](../campaign/issue-intake/upper-bounds-backlog-20261022/README.md) and each superseded by a later report; the 8 above 1024 wait on the owner (think-f2io) | **[de Winter issue 666 2026-10-17]**; [17 October packet](web/de-winter-issue666-2026-10-17/README.md), all 19 certificates, the checker, records and README retained under MIT at `643dc9ad4d3dbd71a9a05558c7f6116b809ba930`, whose folder is the issue pin `b3152f52`’s unchanged (that commit is on no branch; `b9cdc16b` holds the same tree); the 11 at or below 1024 decided by the filtered two-route exact replay with six controls each (`devtools.beyond_horizon_replay`) |
| [evand/square-packing, n155](https://github.com/evand/square-packing/tree/59326b86291b76c39d843f3f156e8f25fa0f6e3f/search/packer/candidates) | Evan Daniel’s reported upper bound at 155 and same-side display certificate, issue #669; [T-197](../frontier/RESULTS.md), V3/C3 after the [review of 19 October 2026](../../docs/project/reviews/review-2026-10-19-upper-bound-imports-659-664-669-674.md), with the views’ `by` field a bug in the author’s tooling, as [his comment on #669 of 20 October](https://github.com/jlevy/squares/issues/669#issuecomment-6302893217) says | **[Daniel n155 explorer 2026-10-17]**; [17 October packet](web/evand-n155-explorer-2026-10-17/README.md), MIT-licensed pin `59326b86291b76c39d843f3f156e8f25fa0f6e3f`; the house at 155 from 19 October 2026 |
| [evand/square-packing, n236](https://github.com/evand/square-packing/tree/5ad00693899ef50ccf6502f0346187cc422cc914/search/packer/candidates) | Evan Daniel’s upper bound at 236 and same-side display certificate, issue #659, after Nate Chaoweeraprasit’s #481 composition; [T-218](../frontier/RESULTS.md), V3/C3 after the [review of 19 October 2026](../../docs/project/reviews/review-2026-10-19-upper-bound-imports-659-664-669-674.md) | **[Daniel n236 2026-10-16]**; [16 October packet](web/evand-n236-2026-10-16/README.md), MIT-licensed pin `5ad00693899ef50ccf6502f0346187cc422cc914`; the house at 236 from 19 October 2026 |
| [evand/square-packing, n271](https://github.com/evand/square-packing/tree/757b40bc6c5f681033ff1572177d408afbf26dfe/search/packer/candidates) | Evan Daniel’s upper bound at 271 and same-side display certificate, issue #664, continuing Francisco Couzo’s #561 arrangement of Nate Chaoweeraprasit’s design; [T-219](../frontier/RESULTS.md), V3/C3 after the [review of 19 October 2026](../../docs/project/reviews/review-2026-10-19-upper-bound-imports-659-664-669-674.md) | **[Daniel n271 2026-10-17]**; [17 October packet](web/evand-n271-2026-10-17/README.md), MIT-licensed pin `757b40bc6c5f681033ff1572177d408afbf26dfe`; the house at 271 from 19 October 2026 |
| [evand/square-packing, n183](https://github.com/evand/square-packing/tree/3a9948c781be668b1547cc2bf64a0d1e614f9bca/search/packer/candidates) | Evan Daniel’s reported sub-grid bound at 183, exact side `13.999580178736252502081470897571`, issue #680; same-side display certificate and Couzo n182 donor credit | **[Daniel n183 subgrid 2026-10-19]**; [19 October packet](web/evand-n183-subgrid-2026-10-19/README.md), MIT-licensed pin `3a9948c781be668b1547cc2bf64a0d1e614f9bca`; registered as [T-220](../frontier/RESULTS.md), V3/C3, and adopted as the n183 house on 19 October 2026 |
| [evand/square-packing, n308](https://github.com/evand/square-packing/tree/bc0708fc75c84cffd241e1901c71fbdd120542a3/search/packer/candidates) | Evan Daniel’s upper bound at 308 and same-side display certificate, issue #689, another arrangement of Kevin Fang’s two-wedge design, found from Nate Chaoweeraprasit’s #481 packing of 307; [T-221](../frontier/RESULTS.md), V3/C3 after the [review of 20 October 2026](../../docs/project/reviews/review-2026-10-20-upper-bound-imports-689-694.md) | **[Daniel n308 2026-10-19]**; [19 October packet](web/evand-n308-2026-10-19/README.md), MIT-licensed pin `bc0708fc75c84cffd241e1901c71fbdd120542a3`; the house best packing at 308 from 20 October 2026 |
| [evand/square-packing, n154 sweep](https://github.com/evand/square-packing/tree/1d2bb82035af4b7eb4658488543e46b67d1099ca/search/packer/candidates) | Evan Daniel’s upper bound at 154 and same-side display certificate, issue #694, continuing Francisco Couzo’s #586 arrangement; [T-222](../frontier/RESULTS.md), V3/C3 after the [review of 20 October 2026](../../docs/project/reviews/review-2026-10-20-upper-bound-imports-689-694.md) | **[Daniel n154 sweep 2026-10-20]**; [20 October packet](web/evand-n154-sweep-2026-10-20/README.md), MIT-licensed pin `1d2bb82035af4b7eb4658488543e46b67d1099ca`; the house best packing at 154 from 20 October 2026 |
| [evand/square-packing, n303](https://github.com/evand/square-packing/tree/f06521f4bde9e379a91c1ea88053f3e43df8ede5/search/packer/candidates) | Evan Daniel’s upper bound at 303, issue #728, a dilation certificate of another arrangement of Daniil Ostashev’s two-band design with one tilted band reflected, found from Ostashev’s #562 packing; [T-230](../frontier/RESULTS.md), V3/C3 after the [review of 22 October 2026](../../docs/project/reviews/review-2026-10-22-daniel-728.md) | **[Daniel n303 2026-10-22]**; [22 October packet](web/evand-n303-2026-10-22/README.md), MIT-licensed pin `f06521f4bde9e379a91c1ea88053f3e43df8ede5` |
| [amundsk gist, n303](https://gist.github.com/amundsk/78f9f0e7b4669f2f509a281845081768/511f56bf6e6afb4eb22f12d31371c2a2fe7b4767) | Amund Kristiansen’s upper bound at 303, issue #755, a dilation certificate of a new arrangement near Evan Daniel’s T-230 packing, found from it by a perturb-and-polish search; retained under the author’s CC0 1.0 dedication of 24 October 2026, with the derived exact fact of 23 October kept beside it; [T-239](../frontier/RESULTS.md), V3/C3 after the [review of 23 October 2026](../../docs/project/reviews/review-2026-10-23-amundsk-n303.md) | **[Kristiansen n303 2026-10-23]**; [23 October packet](web/amundsk-n303-2026-10-23/README.md), pin `511f56bf6e6afb4eb22f12d31371c2a2fe7b4767`, CC0 1.0 by the author’s [comment on #755](https://github.com/jlevy/squares/issues/755#issuecomment-6388401978) |
| [franciscouzo/square-packing, issue 678](https://github.com/franciscouzo/square-packing/tree/7b6c87e129cf80b5ff9847b90b47fd30b4563c54/certificates/best) | Francisco Couzo’s 85 reported upper bounds for n = 204 to 998, issue #678, after #675’s `c6da0fc`: 83 exact rational certificates, two of them also giving 545 and 641 by deleting one square; each below every earlier report and the record in the [19 October ledger](../campaign/issue-intake/upper-bounds-20261019/README.md) | **[Couzo issue 678 2026-10-18]**; [18 October packet](web/couzo-issue678-2026-10-18/README.md), certificates retained as factual data with the source’s MIT-licensed checker at `7b6c87e129cf80b5ff9847b90b47fd30b4563c54`; exact replay with controls in the packet’s receipts; [T-223](../frontier/RESULTS.md) at 204 and 260, V3/C3 after the [review of 20 October 2026](../../docs/project/reviews/review-2026-10-20-upper-bound-imports-678.md), the house best packing at 204 from 20 October and at 260 from 21 October 2026, and 83 beyond-horizon rows; the full-kernel all-pairs replay stays with think-fpnd |
| [evand/square-packing, n270 sweep](https://github.com/evand/square-packing/tree/88385abc95ab25d520302282d1946cbb07bc9cf3/search/packer/candidates) | Evan Daniel’s upper bound at 270 and same-side display certificate, issue #703, another arrangement of the design of Nate Chaoweeraprasit’s #500 packing, found from it; [T-224](../frontier/RESULTS.md), V3/C3 after the [review of 21 October 2026](../../docs/project/reviews/review-2026-10-21-upper-bound-import-703.md), with [its erratum](../../docs/project/reviews/review-2026-10-21-upper-bound-import-703-erratum.md) | **[Daniel n270 sweep 2026-10-20]**; [20 October packet](web/evand-n270-sweep-2026-10-20/README.md), MIT-licensed pin `88385abc95ab25d520302282d1946cbb07bc9cf3`; the house best packing at 270 from 21 October 2026 |
| [jlevy/squares#686 attachment](https://github.com/jlevy/squares/issues/686) | Darius Muglich’s 100 reported upper bounds for n = 328 to 998, one exact rational certificate each, in the issue’s attachment pinned by address and SHA-256 `6b711d6e80c9828497ba09d44673ee490c00ccae51b80587ec591d940722a874`; each below every earlier report and the record in the [20 October ledger](../campaign/issue-intake/upper-bounds-20261020/README.md) | **[Muglich issue 686 2026-10-19]**; [19 October packet](web/muglich-issue686-2026-10-19/README.md), derived facts, member digests and per-case provenance as SQUISH #401’s attachment was kept, CC BY 4.0 granted 20 October 2026; complete two-route exact replay with controls in the packet’s receipts; 100 beyond-horizon rows, review pending on think-9vjn |
| [jlevy/squares#804 attachment](https://github.com/jlevy/squares/issues/804) | Hyukdong Kim’s exact sides at 88, 126, 172, 199 and 263, each a stated root of an integer polynomial irreducible over Q, found numerically by KKT closure and LLL from Evan Daniel’s atlas, in the issue’s attachment pinned by address and SHA-256 `c770f9c37dee6b248543f3e661318630a0f279bc6a8c7663cb2efc53e2814ee7`; at 88, 126 and 199 the polynomials are T-193’s, and at 172 and 263 the sides are new, below T-174’s certificates, as the [ledger of 25 October for issue 804](../campaign/issue-intake/upper-bounds-issue804-20261025/README.md) records; [T-244](../frontier/RESULTS.md), V3/C3 since the author’s exact configurations at both sides, attached to a later comment the same day, were decided on two exact routes on 31 October 2026 | **[Kim exact forms 2026-10-25]**; [25 October packet](web/hyukdongkim-exact-forms-2026-10-25/README.md), no licence when read, so first the derived polynomials and printed sides, member digests and the pinned inputs, as #755’s packet was kept before its CC0, and since 1 November 2026 the archive’s seven files too, under the author’s CC0 1.0 dedication, from his public copy at `f480441e`; the [configurations packet](web/hyukdongkim-t244-configurations-2026-10-25/README.md) keeps the configurations as derived facts and, since 2 November 2026, the attachment’s seven files from the same copy |
| [jlevy/squares#804, comment of 12:23:57Z](https://github.com/jlevy/squares/issues/804#issuecomment-6397593690) | Hyukdong Kim’s exact side at 297, the only real root of a printed degree-21 polynomial irreducible over Q, 3.359e-90 below T-174’s certificate, as the [ledger of 25 October for issue 804 at 297](../campaign/issue-intake/upper-bounds-issue804-297-20261025/README.md) records; [T-247](../frontier/RESULTS.md), V3/C3 since the author’s attached configuration, CC0, was decided on two exact routes on 1 November 2026; an exact configuration at the side, every contact an identity in its degree-21 field, built here from T-174’s certificate and not yet decided feasible | **[Kim s297 2026-10-25]**; [297 packet](web/hyukdongkim-s297-2026-10-25/README.md): the two comments, the polynomial as a derived fact, the attachment’s six files since 1 November 2026, from the author’s public copy at `f480441e`, and this repository’s exact configuration and receipts |
| [evand/square-packing, n343 sweep](https://github.com/evand/square-packing/tree/88385abc95ab25d520302282d1946cbb07bc9cf3/search/packer/candidates) | Evan Daniel’s upper bound at 343, beyond the case corpus, and same-side display certificate, issue #702, a different local minimum in Kevin Fang’s two-wedge design (#484), found in a near-record sweep over packings from #489’s Hunt 3; both project exact routes accept it and refuse both controls | **[Daniel n343 sweep 2026-10-20]**; [20 October packet](web/evand-n343-sweep-2026-10-20/README.md), MIT-licensed pin `88385abc95ab25d520302282d1946cbb07bc9cf3`; the beyond-horizon row at 343 in the source register from 21 October, superseding #678’s, until #715’s superseded it on 22 October; no register entry |
| [evand/square-packing, regularized lists at 0075967](https://github.com/evand/square-packing/tree/0075967bace18a3deabcc0baa64c2fb294fc80a0/search/regularize/lists/certs) | Evan Daniel’s solved and regularized views at 204, 227, 229 and 260, which no issue reports: Francisco Couzo’s #678 packings at 204 and 260, the refinement of Joost de Winter’s #668 packing that his #672 reports at 227 and Evan Daniel’s #674 packing at 229, each solved to its exact side and drawn regularized; [T-225](../frontier/RESULTS.md), V3/C3 after the [review of 21 October 2026](../../docs/project/reviews/review-2026-10-21-evand-regularized-views.md), both project exact routes accepting all four and refusing all eight controls, and the house best packing at all four counts from 22 October 2026 | **[Daniel regularized lists 2026-10-20]**; [20 October packet](web/evand-regularized-2026-10-20/README.md), MIT-licensed pin `0075967bace18a3deabcc0baa64c2fb294fc80a0` |
| [franciscouzo/square-packing, issue 670](https://github.com/franciscouzo/square-packing/tree/23aff0c6f992271e1ad13a148d44f392c4b386c0/certificates) | Francisco Couzo’s 73 reported upper bounds for n = 204 and 330 to 993, issue #670: the in-corpus certificate at 204, recorded in report order by the [18 October ledger](../campaign/issue-intake/upper-bounds-20261018/README.md) and since superseded by his own #675 and #678; [T-226](../frontier/RESULTS.md), V3/C3 after the [review of 22 October 2026](../../docs/project/reviews/review-2026-10-22-couzo-670-672-675.md), both project exact routes accepting it and refusing both controls; the 72 rows beyond the corpus are dated beyond-horizon rows, recorded in report order by the [backlog ledger of 22 October](../campaign/issue-intake/upper-bounds-backlog-20261022/README.md): 8 current (364, 370, 382, 403, 444, 452, 536 and 922) and 64 superseded by later reports | **[Couzo issue 670 2026-10-17]**; [17 October packet](web/couzo-issue670-2026-10-17/README.md), all 73 certificates the issue links and their per-count JSON retained as factual data at `23aff0c6f992271e1ad13a148d44f392c4b386c0`, the MIT-licensed checker pinned by digest; the 72 beyond the corpus decided by the filtered two-route exact replay with six controls each (`devtools.beyond_horizon_replay`) |
| [franciscouzo/square-packing, issue 672](https://github.com/franciscouzo/square-packing/tree/af8cb7959aead318c0cf5e9f873de3caa763f77a/certificates) | Francisco Couzo’s 46 reported upper bounds for n = 227, 229 and 330 to 996, issue #672: the in-corpus certificates at 227 and 229, refinements of Joost de Winter’s #668 packings, recorded in report order by the [18 October ledger](../campaign/issue-intake/upper-bounds-20261018/README.md); [T-227](../frontier/RESULTS.md), V3/C3 after the [review of 22 October 2026](../../docs/project/reviews/review-2026-10-22-couzo-670-672-675.md), both project exact routes accepting both and refusing all four controls; at 227 the packing Evan Daniel’s view (T-225) regularizes; the 44 rows beyond the corpus are dated beyond-horizon rows, each recorded in report order by the [backlog ledger of 22 October](../campaign/issue-intake/upper-bounds-backlog-20261022/README.md) and superseded by a later report | **[Couzo issue 672 2026-10-17]**; [17 October packet](web/couzo-issue672-2026-10-17/README.md), all 46 certificates the issue links and their per-count JSON retained as factual data at `af8cb7959aead318c0cf5e9f873de3caa763f77a`, the MIT-licensed checker pinned by digest, with the pose-by-pose measurement; the 44 beyond the corpus decided by the filtered two-route exact replay with six controls each (`devtools.beyond_horizon_replay`) |
| [franciscouzo/square-packing, issue 675](https://github.com/franciscouzo/square-packing/tree/c6da0fc7524d667bf3d224559724ba9b60762e60/certificates/best) | Francisco Couzo’s 79 reported upper bounds for n = 204 and 419 to 998, issue #675: the in-corpus certificate at 204, recorded in report order by the [18 October ledger](../campaign/issue-intake/upper-bounds-20261018/README.md) and since superseded by his #678; [T-228](../frontier/RESULTS.md), V3/C3 after the [review of 22 October 2026](../../docs/project/reviews/review-2026-10-22-couzo-670-672-675.md), both project exact routes accepting it and refusing both controls; the 78 rows beyond the corpus, two of them deletions, are dated beyond-horizon rows, each recorded in report order by the [backlog ledger of 22 October](../campaign/issue-intake/upper-bounds-backlog-20261022/README.md) and superseded by a later report | **[Couzo issue 675 2026-10-18]**; [18 October packet](web/couzo-issue675-2026-10-18/README.md), all 77 certificates the issue links and the per-count JSON retained as factual data at `c6da0fc7524d667bf3d224559724ba9b60762e60`, the MIT-licensed checker pinned by digest; the 78 rows beyond the corpus decided by the filtered two-route exact replay with six controls on each certificate (`devtools.beyond_horizon_replay`) |
| [franciscouzo/square-packing, issue 715](https://github.com/franciscouzo/square-packing/tree/6b7391de820fd01f3ff6984e4a081e8c86845588/certificates) | Francisco Couzo’s 1285 reported upper bounds for n = 328 to 9913, issue #715, after #678’s `7b6c87e`: at each of the 173 counts at or below 1024 an explicit exact rational certificate, 109 of them his own new reports, each below every earlier report and the record in the [22 October ledger](../campaign/issue-intake/upper-bounds-20261022/README.md); 30 re-certify his 4e4c8ce certificates under the print’s resolution and 34 restate earlier publications | **[Couzo issue 715 2026-10-21]**; [21 October packet](web/couzo-issue715-2026-10-21/README.md), 139 certificates retained as factual data at `6b7391de820fd01f3ff6984e4a081e8c86845588`; filtered two-route exact replay with six controls each in the packet’s receipts; 109 beyond-horizon rows; the 30 re-certifications restate the `4e4c8ce` certificates (think-fwa9, answered 23 October 2026) and the 1112 rows above 1024 wait on the owner (think-f2io) |
| [Mishapolk/square-packing-records, issue 719](https://github.com/Mishapolk/square-packing-records/tree/12fc46678fa8eefa3f156ff37dfffd84c8f3a580/certificates) | Mykhailo Polkovskyi’s 122 reported upper bounds for n = 105 to 1568, issue #719: at 105 and 204 re-solves of the case’s house packings, T-174’s and, from Couzo’s #678 certificate as the author says, Couzo’s 204 packing, registered as one entry, [T-229](../frontier/RESULTS.md), V3/C3 after the [review of 22 October 2026](../../docs/project/reviews/review-2026-10-22-mishapolk-719.md) and the house best packing at 105 since 23 October 2026, and at 204 from 23 to 24 October 2026, when T-231 superseded it; 111 of the 112 rows beyond the corpus at or below 1024 are dated beyond-horizon rows, each current and recorded in report order by the [ledger of 22 October for issue 719](../campaign/issue-intake/upper-bounds-issue719-20261022/README.md); 366 is not recorded, below an earlier Couzo certificate; the 8 rows above 1024 wait on the owner | **[Mishapolk issue 719 2026-10-22]**; [22 October packet](web/mishapolk-issue719-2026-10-22/README.md), no licence, so 114 certificates kept as derived exact facts and 173 files pinned by digest at `12fc46678fa8eefa3f156ff37dfffd84c8f3a580`; the 112 beyond the corpus decided by the filtered two-route exact replay with six controls each (`devtools.beyond_horizon_replay`), 105 and 204 by both project exact routes with both controls |
| [Mishapolk/square-packing-records, issue 719, n204](https://github.com/Mishapolk/square-packing-records/blob/12fc46678fa8eefa3f156ff37dfffd84c8f3a580/certificates/n204.cert) | Mykhailo Polkovskyi’s second 204 file of the #719 release, `certificates/n204.cert`, 1.48e-11 below the `n-204.cert` T-229 registers and published in the same commit, which the author claimed on #719 on 22 October: a re-solve of Couzo’s #678 packing; [T-231](../frontier/RESULTS.md), V3/C3 after the [review of 23 October 2026](../../docs/project/reviews/review-2026-10-23-mishapolk-n204.md) and the house best packing at 204 since 24 October 2026 | **[Mishapolk n204 2026-10-22]**; [22 October packet](web/mishapolk-n204-2026-10-22/README.md), retained under the author’s written grant on #719 (the MIT licence of `17cc220`, whose tree no longer holds the file), pin `12fc46678fa8eefa3f156ff37dfffd84c8f3a580`; both project exact routes with both controls and three sharp controls |
| [Mishapolk/square-packing-records, issue 732](https://github.com/Mishapolk/square-packing-records/tree/17cc220131360ef290750eb845a3544c30ccb389/certificates/0000-0999) | Mykhailo Polkovskyi’s 5,468 reported upper bounds for n = 328 to 9913, issue #732: of the 390 at or below 1024, 77 are dated beyond-horizon rows, each current and recorded in report order by the [ledger of 23 October for issue 732](../campaign/issue-intake/upper-bounds-issue732-20261023/README.md), 76 first published at `8a488a1` and 539 at `1851c2c`; 499 restates #719’s row, a re-certification below the 12-place print (think-fwa9, answered 23 October 2026); the other 312 equal or lie above an earlier report, Göbel’s construction among them; the 5,078 above 1024 wait on the owner (think-f2io) | **[Mishapolk issue 732 2026-10-22]**; [22 October packet](web/mishapolk-issue732-2026-10-22/README.md), the 77 certificates the walk records retained under the MIT licence of `17cc220131360ef290750eb845a3544c30ccb389`, the other 313 at or below 1024 and the five indexes pinned by digest; the 77 decided by the filtered two-route exact replay with six controls each (`devtools.beyond_horizon_replay`) |
| [Mishapolk/square-packing-records, issue 732, f1ceee4](https://github.com/Mishapolk/square-packing-records/tree/f1ceee4c1dd69f97d8e50e6ddaf1a14084dceda7/certificates/0000-0999) | Mykhailo Polkovskyi’s 138 rewritten certificates at n = 328 to 989, which his comment of 23 October on issue #732 reports: all 138 are dated beyond-horizon rows, each current and recorded in report order by the [ledger of 24 October for f1ceee4](../campaign/issue-intake/upper-bounds-issue732-f1ceee4-20261024/README.md), superseding 59 of #715’s rows, 47 of #732’s, 21 of #719’s, 9 of Couzo’s `4e4c8ce` index, 1 of his `487b058` bounds and his 8 October row at 335; the three later commits in the corpus (`34e59f3`, `c0bf150`, `7e82c64`) are not recorded | **[Mishapolk issue 732 f1ceee4 2026-10-23]**; [23 October packet](web/mishapolk-issue732-f1ceee4-2026-10-23/README.md), the 138 certificates retained under the MIT licence of `17cc220`, the other 252 at or below 1024 and the five indexes pinned by digest; the 138 decided by the filtered two-route exact replay with six controls each (`devtools.beyond_horizon_replay`) |
| [franciscouzo/square-packing, issue 763](https://github.com/franciscouzo/square-packing/tree/964ee2bdf301d0c8912d956d4010f478dcbbd5ea/certificates/best) | Francisco Couzo’s 436 reported upper bounds at n = 268 to 9802, issue #763, re-derived from the source’s indexes since the issue has no table: at 268 and 303 two in-corpus certificates, [T-240](../frontier/RESULTS.md), V3/C3 after the [review of 24 October 2026](../../docs/project/reviews/review-2026-10-24-couzo-n268-n303.md) and the house best packings there from 25 October 2026; at 325 to 1024, 184 certificates and 13 L-border recipes that are beyond-horizon rows in the [ledger of 24 October for issue 763](../campaign/issue-intake/upper-bounds-issue763-20261024/README.md), the recipes decided by the construction checker in `43f666c`’s import, a deletion bound held, and 3 restatements of `f1ceee4`’s rows; 10 index rows the issue does not request are rows of their own; the 233 above 1024 wait on think-llit | **[Couzo issue 763 2026-10-23]**; [23 October packet](web/couzo-issue763-2026-10-23/README.md), 209 certificates (304’s for its own import), the four indexes, the two Kaggle parents and the README retained at `964ee2bdf301d0c8912d956d4010f478dcbbd5ea` on the presumption of permission from submission; filtered two-route exact replay with six controls each, and the corpus pair’s complete replay, in the packet’s receipts |
| [franciscouzo/square-packing, notebook rows at 964ee2b](https://github.com/franciscouzo/square-packing/blob/964ee2bdf301d0c8912d956d4010f478dcbbd5ea/certified_bounds.json) | The push of 2026-10-23T23:38:42Z, read commit by commit at the counts of the sides of seven Kaggle notebooks it published in Couzo’s index, credited to their authors and reported by no issue: 99 at n = 325 to 1024 that no earlier publication states, each below Göbel’s construction, 39 first committed at `fa6237e` and 60 at `964ee2b`, and 91 more sides `efef7d1` and `fa6237e` state at 63 of those counts. The [ledger of 24 October for the notebook rows](../campaign/issue-intake/upper-bounds-couzo-964ee2b-notebooks-20261024/README.md) takes the three commits in commit order and records 185: the 99 are current beyond-horizon rows, the 12 L-border recipes among them from their own n-square certificates, and 86 earlier sides are rows superseded within the push; 5 of `efef7d1`’s restate earlier publications. Couzo’s own at `efef7d1` (35) and `fa6237e` (37), Kirill Tymchishin’s “CPU Alternating Reclosure” v3 (42) and “22-3662-cpu-cuda-mps-eda-union” (15), Vladislav Lavrentev’s “CUDA Packing Search” v11 (11) and a later run of it (7), and the notebooks of the accounts kyleluecke (18), alexchilton (11) and aqibrazadev (9), credited by handle; at 378 and 405 kyleluecke’s rows refine Lavrentev’s packings | **[Couzo issue 763 2026-10-23]**, **[Tymchishin CPU Alternating Reclosure v3 2026-10-23]**, **[Tymchishin 22-3662 2026-10-23]**, **[Lavrentev CUDA Packing Search v11 2026-10-23]**, **[Lavrentev CUDA Packing Search run 361589987 2026-10-23]**, **[kyleluecke inos 2026-10-23]**, **[alexchilton fault-line 2026-10-23]**, **[aqibrazadev blending 2026-10-23]**; the [23 October packet](web/couzo-issue763-2026-10-23/README.md#the-notebook-rows) retains the 190 certificates as factual data at `964ee2bdf301d0c8912d956d4010f478dcbbd5ea` (the notebooks’ licences are followed up on think-m8f4); filtered two-route exact replay with six controls each, in the packet’s `receipts/push/` |
| [franciscouzo/square-packing, live records at 43f666c](https://github.com/franciscouzo/square-packing/blob/43f666c23933fbc5cc418fa4e851218268fed0ed/certified_bounds.json) | Francisco Couzo’s commit `43f666c`, pushed with `73eac5b` and `1c17153` at 2026-10-24T06:10:44Z and reported by no issue: certified bounds lowered below `964ee2b`’s at 957 counts, 126 at n = 330 to 997 (108 certificates, a deletion at 690 and 17 L-border recipes) and 831 recipes above 1024. The [ledger of 24 October for 43f666c](../campaign/issue-intake/upper-bounds-couzo-43f666c-20261024/README.md), walked after #763’s claims with no row on `main` and the push of 23:38:42Z, records 106 certificates and 16 recipes as current beyond-horizon rows; 797 and 847 restate #763’s rows, 367 is above a held deletion from Friedman’s construction, and 690 has no row by the D6 answer. Credited to Couzo, mostly after the Kaggle notebook packings of Vladislav Lavrentev (74) and Kirill Tymchishin (40) | **[Couzo 43f666c 2026-10-24]**; the [24 October packet](web/couzo-43f666c-2026-10-24/README.md) retains the 108 certificates and the four indexes at `1c1715399709bc955e9b402947ab8b52bbacdfc3` as factual data; filtered two-route exact replay with six controls each, and the construction checker’s recipe decisions, in the packet’s receipts |
| [franciscouzo/square-packing, n304 at fa6237e](https://github.com/franciscouzo/square-packing/blob/fa6237e288cf3fc53b53fc43438c91f3f59c40e9/certificates/best/n304.cert) | Francisco Couzo’s exact certificate at 304 of the packing his index credits to Kirill Tymchishin’s Kaggle notebook “CPU Alternating Reclosure” v3; his manifest names Mykhailo Polkovskyi’s #593 packing, T-186’s, as the record his catalogue held there before, not as a seed, so the credit names no link before Tymchishin (M-1 of the 24 October review); first committed at `fa6237e` and made public by the push of 23 October 2026 with the release #763 names, which does not claim it; 2.53e-3 below T-186; [T-241](../frontier/RESULTS.md), confirmed, V3/C3 | **[Couzo n304 2026-10-23]**; [23 October packet](web/couzo-n304-2026-10-23/README.md), which retains no byte: the certificate is the [issue-763 packet](web/couzo-issue763-2026-10-23/README.md)’s copy, pinned against it at `fa6237e288cf3fc53b53fc43438c91f3f59c40e9`; both project exact routes with both controls and three sharp controls |
| [evand/square-packing, Kaggle descents at 8a8879a](https://github.com/evand/square-packing/tree/8a8879a2972c32cbd2d906049228cc9f0762b02a/search/packer/candidates) | Evan Daniel’s exact descents of public Kaggle packings, pushed on 24 October 2026 and not posted: at 268 Vladislav Lavrentev’s packing, 4.48e-12 below T-240, the house best packing there from 25 October 2026, and another placement of its arrangement; at 304 the packing T-241 certifies (Tymchishin’s), 3.04e-9 below it; [T-242](../frontier/RESULTS.md), confirmed, V3/C3; the commit’s 303, of Chris Deotte’s packing, is above #763’s and not recorded | **[Daniel Kaggle descents 2026-10-24]**; [24 October packet](web/evand-kaggle-descents-2026-10-24/README.md), MIT, pin `8a8879a2972c32cbd2d906049228cc9f0762b02a`; both project exact routes with both controls at 268, 303 and 304, and three sharp controls at 268 and 304 |
| [amundsk gist, issue 798](https://gist.github.com/amundsk/e4df936fb09c68446598d4c8309d0166/c9be7b70e2220c2eccb2c5ea746094bc85dda405) | Amund Kristiansen’s fourteen upper bounds at n = 334 to 504, issue #798, dilation certificates of packings the author says he found from the packing at each count in Francisco Couzo’s `964ee2b` index: the [ledger of 24 October for issue 798](../campaign/issue-intake/upper-bounds-issue798-20261024/README.md) records twelve as current beyond-horizon rows, and 372 and 412 are above Couzo’s `43f666c`, an earlier publication; both project exact routes accept the twelve with the gross and sharp controls as expected; no register entry | **[Kristiansen issue 798 2026-10-24]**; [24 October packet](web/amundsk-issue798-2026-10-24/README.md), all 29 files retained at `c9be7b70e2220c2eccb2c5ea746094bc85dda405` under the author’s CC0 1.0 dedication in a [comment on #755](https://github.com/jlevy/squares/issues/755#issuecomment-6388401978) |
| [evand/square-packing, n182 at d99925d](https://github.com/evand/square-packing/tree/d99925d1298262c4ddb81c95abbb6f45adca8d3d/search/packer/candidates) | Evan Daniel’s upper bound at 182, issue #806, a new arrangement the source found from an L-cut of 29 squares of Francisco Couzo’s 211 packing (T-188), an arrangement of Daniil Ostashev’s design, and a local search, 3.17e-3 below T-174 and another arrangement than its packing; the house best packing at 182 since 25 October 2026; [T-243](../frontier/RESULTS.md), confirmed, V3/C3 after the [review of 25 October 2026](../../docs/project/reviews/review-2026-10-25-evand-n182.md) | **[Daniel n182 2026-10-25]**; [25 October packet](web/evand-n182-2026-10-25/README.md), MIT, pin `d99925d1298262c4ddb81c95abbb6f45adca8d3d`; both project exact routes with both controls and the sharp controls at 182 |
| [evand/square-packing, n299 at 1be69ca](https://github.com/evand/square-packing/tree/6067db5bf4d41dab7f0e1475e9fa845c0c6d2133/search/packer/candidates) | Evan Daniel’s upper bound at 299, issue #824, a new arrangement the source built by its implementation of Chris Deotte’s multi-gadget fault-line DP from a start the issue credits to Deotte’s public Kaggle s(334) packing, 1.92e-2 below the Kingbird catalogue’s 33/2 + √7/2, the house, and another arrangement than its packing; [T-248](../frontier/RESULTS.md), reported, V0/C0 | **[Daniel n299 2026-10-26]**; [26 October packet](web/evand-n299-2026-10-26/README.md), MIT, pin `6067db5bf4d41dab7f0e1475e9fa845c0c6d2133` (the certificate first committed at `1be69ca`); both project exact routes with both controls and the sharp controls at 299 |
| [amundsk gist, issue 819](https://gist.github.com/amundsk/18ada41ec384b6ff2c96f58b7ce7d1a6/f916f69f0ae570935991440712a08ad930469da3) | Amund Kristiansen’s upper bound at 344, issue #819, a dilation certificate of a packing the author says he found by stretching the register’s 307 record design (Nate Chaoweeraprasit, with PingYou Ltd’s certificate, PR #574) one step: the [ledger of 26 October for issue 819](../campaign/issue-intake/upper-bounds-issue819-20261026/README.md) records it as the current beyond-horizon row, 1.60e-4 below Francisco Couzo’s `964ee2b` row; both project exact routes accept it with the gross and sharp controls as expected; no register entry | **[Kristiansen issue 819 2026-10-25]**; [25 October packet](web/amundsk-issue819-2026-10-25/README.md), all 3 files retained at `f916f69f0ae570935991440712a08ad930469da3` under the CC0 1.0 dedication the gist and the issue state |
| [Mishapolk/square-packing-records, 23 October at e386aab to fbc1749](https://github.com/Mishapolk/square-packing-records/tree/52aa2672c74c91931686d60a49bdf97ec798291c/certificates/0000-0999) | Mykhailo Polkovskyi’s certificates of 23 October, which no issue reports: re-certifications 1.3e-19 to 1.7e-19 below the houses at 154, 155, 183, 211, 227, 236, 237, 241 and 271, which the [ledger of 31 October](../campaign/issue-intake/upper-bounds-843-846-20261031/README.md) records as refinements of each house’s packing, and certificates at 88, 126, 152, 204 and 270 it does not record; [T-253](../frontier/RESULTS.md), reported, V0/C0 | **[Mishapolk refinements 2026-10-23]**; [packet](web/mishapolk-1023-refinements-2026-10-30/README.md), MIT, pin `52aa2672c74c91931686d60a49bdf97ec798291c`; both project exact routes with both controls and the sharp controls at every count |
| [franciscouzo/square-packing, n130 at 3a4d95c](https://github.com/franciscouzo/square-packing/tree/712c6a6e9ef58a9521784e6b7e236af813422de7/certificates) | Francisco Couzo’s upper bound at 130, issue #843, a packing the issue calls new, found from PR #574’s by his searches, 2.05e-3 below T-174, the house; [T-254](../frontier/RESULTS.md), reported, V0/C0 | **[Couzo n130 2026-10-27]**; [packet](web/couzo-issue843-2026-10-28/README.md), retained on the presumption of permission from submission and as factual data, pin `712c6a6e9ef58a9521784e6b7e236af813422de7` (first committed at `3a4d95c`); both project exact routes with both controls and the sharp controls at 130 |
| [franciscouzo/square-packing, a5a5d76](https://github.com/franciscouzo/square-packing/tree/a5a5d76790679902ef57270f6d4c2d01786c5a56/certificates) | Francisco Couzo’s certificates at 260 and 307 of 28 October, which no issue reports: his refinements of ntumlnoob’s Kaggle notebook packings, below T-225 and T-174, recorded by the [ledger of 31 October](../campaign/issue-intake/upper-bounds-843-846-20261031/README.md) before issue #844’s lower certificates; [T-255](../frontier/RESULTS.md), reported, V0/C0 | **[Couzo a5a5d76 2026-10-28]**; [packet](web/couzo-a5a5d76-2026-10-28/README.md), factual data, pin `a5a5d76790679902ef57270f6d4c2d01786c5a56`; both project exact routes with both controls and the sharp controls at both counts |
| [franciscouzo/square-packing, issue 844 at 712c6a6](https://github.com/franciscouzo/square-packing/tree/712c6a6e9ef58a9521784e6b7e236af813422de7/certificates) | Francisco Couzo’s upper bounds at 232, 260 and 307, issue #844, his refinements of Alex Chilton’s and ntumlnoob’s Kaggle notebook packings, 2.51e-3, 8.72e-3 and 1.61e-3 below the houses; [T-256](../frontier/RESULTS.md), reported, V0/C0 | **[Couzo issue 844 2026-10-28]**; [packet](web/couzo-issue844-2026-10-28/README.md), retained on the presumption of permission from submission and as factual data, pin `712c6a6e9ef58a9521784e6b7e236af813422de7`; both project exact routes with both controls and the sharp controls at each count |
| [evand/square-packing, issue 845 at d2d5dd9](https://github.com/evand/square-packing/tree/0e76d9fe5e48fc2a614e3c132a0a3fd67e0a6a8d/search/packer/candidates) | Evan Daniel’s upper bounds at 172, 204, 260 and 293, issue #845, four packings the source calls new (an exact KKT point at 172, dilation certificates at the others), 1.64e-4 to 1.18e-2 below the houses; [T-257](../frontier/RESULTS.md), reported, V0/C0 | **[Daniel issue 845 2026-10-29]**; [packet](web/evand-issue845-2026-10-29/README.md), MIT, pin `0e76d9fe5e48fc2a614e3c132a0a3fd67e0a6a8d` (first committed at `d2d5dd9`); both project exact routes with both controls and the sharp controls at each count |
| [evand/square-packing, n299 update at 0e76d9f](https://github.com/evand/square-packing/tree/0e76d9fe5e48fc2a614e3c132a0a3fd67e0a6a8d/search/packer/candidates) | Evan Daniel’s updated upper bound at 299, his update to issue #824, an exact KKT certificate of a packing found from T-248’s by refill and exact descent, 2.46e-3 below T-248; [T-258](../frontier/RESULTS.md), reported, V0/C0 | **[Daniel n299 update 2026-10-29]**; [packet](web/evand-n299-update-2026-10-29/README.md), MIT, pin `0e76d9fe5e48fc2a614e3c132a0a3fd67e0a6a8d`; both project exact routes with both controls and the sharp controls at 299 |
| [Mishapolk/square-packing-records, issue 846 at 52aa267](https://github.com/Mishapolk/square-packing-records/tree/52aa2672c74c91931686d60a49bdf97ec798291c/certificates/0000-0999) | Mykhailo Polkovskyi’s 14 upper bounds of issue #846: refinements below the print of the houses at 105, 146, 156, 229 and 308 and of Couzo’s #843 packing at 130, which the [ledger of 31 October](../campaign/issue-intake/upper-bounds-843-846-20261031/README.md) records, and eight it does not; [T-259](../frontier/RESULTS.md), reported, V0/C0 | **[Mishapolk issue 846 2026-10-30]**; [packet](web/mishapolk-issue846-2026-10-30/README.md), MIT, pin `52aa2672c74c91931686d60a49bdf97ec798291c`; both project exact routes with both controls and the sharp controls at every count |
| [kenaznia-doga/s299-upper-bound, 6486ead](https://github.com/kenaznia-doga/s299-upper-bound/tree/6486ead9be5e3348f64ad39aecc1950f22910de4) | Doğa Özden’s upper bound at 299, issue #893, a rational Witness/v2 of a packing found from T-258’s, 1.54e-8 below it, which the [ledger of 4 November](../campaign/issue-intake/upper-bounds-893-895-20261104/README.md) records; [T-263](../frontier/RESULTS.md), reported, V0/C0 | **[Özden s299 upper bound 2026-11-03]**; [packet](web/ozden-s299-upper-bound-2026-11-03/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` of `0c61a555`, retained, pin `6486ead9be5e3348f64ad39aecc1950f22910de4`; both project exact routes with both controls and the sharp controls at 299 |
| [kenaznia-doga/s204-upper-bound, d4b8b05](https://github.com/kenaznia-doga/s204-upper-bound/tree/d4b8b05c45e3be464476c94712a4dbc063009875) | Doğa Özden’s upper bound at 204, issue #894, a rational Witness/v2 of a packing started from T-257’s, 6.48e-6 below it, which the [ledger of 4 November](../campaign/issue-intake/upper-bounds-893-895-20261104/README.md) records; [T-264](../frontier/RESULTS.md), reported, V0/C0 | **[Özden s204 upper bound 2026-11-03]**; [packet](web/ozden-s204-upper-bound-2026-11-03/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` of `06b0bf99`, retained, pin `d4b8b05c45e3be464476c94712a4dbc063009875`; both project exact routes with both controls and the sharp controls at 204 |
| [vitamoon/vitamoon, d11a8a1](https://github.com/vitamoon/vitamoon/tree/d11a8a1ce798f7c0b4f801e922e242d22cedcd73) | Kaelan Yim’s upper bound at 260, issue #895, a rational centre/half-angle certificate in Evan Daniel’s format of a further arrangement of T-257’s packing, 1.99e-10 below it, which the [ledger of 4 November](../campaign/issue-intake/upper-bounds-893-895-20261104/README.md) records; [T-265](../frontier/RESULTS.md), reported, V0/C0 | **[Yim s260 upper bound 2026-11-05]**; [packet](web/yim-s260-upper-bound-2026-11-05/README.md), CC BY 4.0 by the author’s reply on #895, retained, pin `d11a8a1ce798f7c0b4f801e922e242d22cedcd73` (first committed at `e7cab3a`; no digest stated); both project exact routes with both controls and the sharp controls at 260 |
| [evand/square-packing, bb4cc78](https://github.com/evand/square-packing/tree/bb4cc78e5b35103c1f177db55e9cf08974e66563/search/packer/candidates) | Evan Daniel’s seven upper bounds of issue #914 at 175, 204, 260, 268, 293, 303 and 304, new packings built by his fault-line composer after Chris Deotte’s multi-gadget fault DP, 1.24e-4 to 1.09e-2 below each house, which the [ledger of 5 November](../campaign/issue-intake/upper-bounds-914-20261105/README.md) records; [T-267 to T-273](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 5 November](../../docs/project/reviews/review-2026-11-05-evand-914-seven.md), each now its count’s house best packing | **[Daniel issue 914 2026-11-05]** (204, 268, 293, 303 and 304), **[Daniel issue 914 n175 2026-11-05]** and **[Daniel issue 914 n260 2026-11-05]**, the 175 and 260 under keys of their own whose credits are those counts’; [packet](web/evand-issue914-2026-11-05/README.md), MIT, the 56 files of the seven sets retained, pin `bb4cc78e5b35103c1f177db55e9cf08974e66563`, and the six regularized views pinned against them in the [views packet](web/evand-issue914-views-2026-11-05/README.md), **[Daniel issue 914 views 2026-11-05]**; both project exact routes with both controls and the sharp controls on all seven certificates and all six views, and the review’s clean-room checker |
| [kenaznia-doga/s232-upper-bound, 09e324f](https://github.com/kenaznia-doga/s232-upper-bound/tree/09e324f447d20e10b79de410ad9950a2772c955d) | Doğa Özden’s upper bound at 232, issue #927, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote`, a further arrangement of T-256’s packing, 2.52e-04 below it, which the [ledger of 9 November](../campaign/issue-intake/upper-bounds-927-931-20261109/README.md) records; [T-275](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-ozden-927-931-five.md), now its count’s house best packing | **[Özden s232 upper bound 2026-11-09]**; [packet](web/ozden-s232-upper-bound-2026-11-09/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, retained, pin `09e324f447d20e10b79de410ad9950a2772c955d`; both project exact routes with both controls and the sharp controls at 232, and the review’s clean-room checker |
| [kenaznia-doga/s268-upper-bound, a40a15d](https://github.com/kenaznia-doga/s268-upper-bound/tree/a40a15d91081be002805b6eea35e099c9a2656db) | Doğa Özden’s upper bound at 268, issue #928, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote`, a further arrangement of T-270’s packing, 2.96e-05 below it, which the [ledger of 9 November](../campaign/issue-intake/upper-bounds-927-931-20261109/README.md) records; [T-276](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-ozden-927-931-five.md), now its count’s house best packing | **[Özden s268 upper bound 2026-11-09]**; [packet](web/ozden-s268-upper-bound-2026-11-09/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, retained, pin `a40a15d91081be002805b6eea35e099c9a2656db`; both project exact routes with both controls and the sharp controls at 268, and the review’s clean-room checker |
| [kenaznia-doga/s299-upper-bound-17801004, a042eab](https://github.com/kenaznia-doga/s299-upper-bound-17801004/tree/a042eab017caeb07ca5f79afcdc5fbb89103cda2) | Doğa Özden’s upper bound at 299, issue #929, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote`, a further arrangement of T-263’s packing, 2.34e-04 below it, which the [ledger of 9 November](../campaign/issue-intake/upper-bounds-927-931-20261109/README.md) records; [T-277](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-ozden-927-931-five.md), now its count’s house best packing | **[Özden s299 upper bound 2026-11-09]**; [packet](web/ozden-s299-upper-bound-2026-11-09/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, retained, pin `a042eab017caeb07ca5f79afcdc5fbb89103cda2`; both project exact routes with both controls and the sharp controls at 299, and the review’s clean-room checker |
| [kenaznia-doga/s303-upper-bound, b43ca09](https://github.com/kenaznia-doga/s303-upper-bound/tree/b43ca090fc2ff5e750fecc71d8514298fe164514) | Doğa Özden’s upper bound at 303, issue #930, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote`, a further arrangement of T-272’s packing, 4.35e-05 below it, which the [ledger of 9 November](../campaign/issue-intake/upper-bounds-927-931-20261109/README.md) records; [T-278](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-ozden-927-931-five.md), now its count’s house best packing | **[Özden s303 upper bound 2026-11-09]**; [packet](web/ozden-s303-upper-bound-2026-11-09/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, retained, pin `b43ca090fc2ff5e750fecc71d8514298fe164514`; both project exact routes with both controls and the sharp controls at 303, and the review’s clean-room checker |
| [kenaznia-doga/s307-upper-bound, dbe8838](https://github.com/kenaznia-doga/s307-upper-bound/tree/dbe8838a7273dc8458fef1f5a16ef4384867ca19) | Doğa Özden’s upper bound at 307, issue #931, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote`, a further arrangement of T-256’s packing, 2.03e-05 below it, which the [ledger of 9 November](../campaign/issue-intake/upper-bounds-927-931-20261109/README.md) records; [T-279](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-ozden-927-931-five.md), now its count’s house best packing | **[Özden s307 upper bound 2026-11-09]**; [packet](web/ozden-s307-upper-bound-2026-11-09/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, retained, pin `dbe8838a7273dc8458fef1f5a16ef4384867ca19`; both project exact routes with both controls and the sharp controls at 307, and the review’s clean-room checker |
| [kenaznia-doga/s172-upper-bound, 2ce1f7c](https://github.com/kenaznia-doga/s172-upper-bound/tree/2ce1f7c7621859437e0bcc1f9ad2b00822b2c605) | Doğa Özden’s upper bound at 172, issue #935, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a further arrangement of T-257’s packing, not one to one with it by nearest centres, 3.25e-03 below it, which the [ledger of 9 November](../campaign/issue-intake/upper-bounds-935-936-20261109/README.md) records; [T-282](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-ozden-935-936.md), now its count’s house best packing | **[Özden s172 upper bound 2026-11-09]**; [packet](web/ozden-s172-upper-bound-2026-11-09/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `2ce1f7c7621859437e0bcc1f9ad2b00822b2c605`; both project exact routes with both controls and the sharp controls at 172, and the review’s clean-room checker |
| [kenaznia-doga/s270-upper-bound, 78ab8ce](https://github.com/kenaznia-doga/s270-upper-bound/tree/78ab8cec9085e4e1d6489127113f0af2550e749b) | Doğa Özden’s upper bound at 270, issue #936, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a further arrangement of T-224’s packing, one to one with it, 1.36e-05 below it, which the [ledger of 9 November](../campaign/issue-intake/upper-bounds-935-936-20261109/README.md) records; [T-283](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-ozden-935-936.md), now its count’s house best packing | **[Özden s270 upper bound 2026-11-09]**; [packet](web/ozden-s270-upper-bound-2026-11-09/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `78ab8cec9085e4e1d6489127113f0af2550e749b`; both project exact routes with both controls and the sharp controls at 270, and the review’s clean-room checker |
| [kenaznia-doga/s199-upper-bound, d03ee0b](https://github.com/kenaznia-doga/s199-upper-bound/tree/d03ee0bdb223e00fe124e818ed242f6cbd714fad) | Doğa Özden’s upper bound at 199, issue #938, his #935 certificate at 172 (T-282), its rational corners unchanged, with an L of 27 unit grid squares at side S₁₇₂ + 1, 2.88e-03 below T-127’s packing, which the [ledger of 9 November](../campaign/issue-intake/upper-bounds-938-20261109/README.md) records; [T-284](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-ozden-938.md), now its count’s house best packing | **[Özden s199 upper bound 2026-11-09]**; [packet](web/ozden-s199-upper-bound-2026-11-09/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `d03ee0bdb223e00fe124e818ed242f6cbd714fad`; both project exact routes with both controls and the sharp controls at 199, and the review’s clean-room checker |
| [JoostdeWinter/square-packing, 702c7af](https://github.com/JoostdeWinter/square-packing/tree/702c7af2db04c9b69696455ee3d33883a2935e8a) | Joost de Winter’s upper bound at 199, issue #939, T-284’s packing with its 172-square core re-solved to what the source calls the exact local optimum of T-282’s arrangement, 2.63e-12 below T-284 and 1.04 times the padding T-284 carries from T-282 through the L step, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-939-946-20261111/README.md) records as a refinement; [T-285](../frontier/RESULTS.md), V0/C1 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-de-winter-939-946.md), held for the owner (think-ruu2’s RV-3); the core is the KKT point the record holds unregistered at 172 (think-wju3) | **[de Winter s199 upper bound 2026-11-09]**; [packet](web/de-winter-s199-upper-bound-2026-11-09/README.md), MIT by the `LICENSE` at the pin, retained, pin `702c7af2db04c9b69696455ee3d33883a2935e8a`; both project exact routes with both controls and the sharp controls at 199, through two readers written for the source’s files, and the margin through the L step (`devtools.contraction_margin` with `l-base`), and the review’s clean-room checker |
| [JoostdeWinter/square-packing, c4e65d0](https://github.com/JoostdeWinter/square-packing/tree/c4e65d0b8c4d32e45bf32a907e8b760502f137af) | Joost de Winter’s upper bound at 172, issue #946, T-282’s packing re-solved to what the source calls the exact local optimum of its arrangement, 1.6e-319 above the root of a quintic, 2.63e-12 below T-282 and 1.04 times T-282’s own uniform-contraction margin, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-939-946-20261111/README.md) records as a refinement; [T-286](../frontier/RESULTS.md), V0/C1 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-de-winter-939-946.md), held for the owner (think-ruu2’s RV-3); the core of #939 and the KKT point the record holds unregistered (think-wju3) | **[de Winter s172 upper bound 2026-11-10]**; [packet](web/de-winter-s172-upper-bound-2026-11-10/README.md), MIT by the `LICENSE` at the pin, retained, pin `c4e65d0b8c4d32e45bf32a907e8b760502f137af`; both project exact routes with both controls and the sharp controls at 172, T-282’s contraction margin (`devtools.contraction_margin`), and the review’s clean-room checker |
| [kenaznia-doga/s156-upper-bound, 87c9292](https://github.com/kenaznia-doga/s156-upper-bound/tree/87c92921a64216d38914a7af488a7d7a91cf1eb7) | Doğa Özden’s upper bound at 156, issue #943, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a packing seeded from the registry’s 182, a new arrangement relative to T-186’s, 2.11e-03 below it, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-943-947-20261111/README.md) records; [T-287](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-ozden-943-947.md), now its count’s house best packing | **[Özden s156 upper bound 2026-11-10]**; [packet](web/ozden-s156-upper-bound-2026-11-10/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `87c92921a64216d38914a7af488a7d7a91cf1eb7`; both project exact routes with both controls and the sharp controls at 156, and the review’s clean-room checker |
| [kenaznia-doga/s180-upper-bound, 4cfcb90](https://github.com/kenaznia-doga/s180-upper-bound/tree/4cfcb9058a5bc5e8e6986bda31c072ccefc3731f) | Doğa Özden’s upper bound at 180, issue #944, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a packing seeded from the registry’s 154, a new arrangement relative to T-174’s, 1.38e-03 below it, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-943-947-20261111/README.md) records; [T-288](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-ozden-943-947.md), now its count’s house best packing | **[Özden s180 upper bound 2026-11-10]**; [packet](web/ozden-s180-upper-bound-2026-11-10/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `4cfcb9058a5bc5e8e6986bda31c072ccefc3731f`; both project exact routes with both controls and the sharp controls at 180, and the review’s clean-room checker |
| [kenaznia-doga/s268-upper-bound-16872029849, b027aba](https://github.com/kenaznia-doga/s268-upper-bound-16872029849/tree/b027aba9280d453ea075bd9b80694a5345257f4e) | Doğa Özden’s upper bound at 268, issue #945, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a packing seeded from the registry’s 302, a new arrangement relative to T-276’s, 4.40e-04 below it, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-943-947-20261111/README.md) records; [T-289](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-ozden-943-947.md), now its count’s house best packing | **[Özden s268 upper bound 2026-11-10]**; [packet](web/ozden-s268-upper-bound-2026-11-10/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `b027aba9280d453ea075bd9b80694a5345257f4e`; both project exact routes with both controls and the sharp controls at 268, and the review’s clean-room checker |
| [kenaznia-doga/s269-upper-bound, 6f93b07](https://github.com/kenaznia-doga/s269-upper-bound/tree/6f93b07eac91e5f7b299c9a6420041d9a695a478) | Doğa Özden’s upper bound at 269, issue #947, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a packing seeded from the registry’s 304, a new arrangement relative to T-174’s, 5.19e-04 below it, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-943-947-20261111/README.md) records; [T-290](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-ozden-943-947.md), now its count’s house best packing | **[Özden s269 upper bound 2026-11-11]**; [packet](web/ozden-s269-upper-bound-2026-11-11/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `6f93b07eac91e5f7b299c9a6420041d9a695a478`; both project exact routes with both controls and the sharp controls at 269, and the review’s clean-room checker |
| [kenaznia-doga/s179-upper-bound, bd262d8](https://github.com/kenaznia-doga/s179-upper-bound/tree/bd262d8ba2966000e827547597fe6da24d0e118c) | Doğa Özden’s upper bound at 179, issue #954, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a band built from the tilted squares of the registry’s 70, a new arrangement relative to T-174’s packing, 2.43e-03 below it, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-954-20261111/README.md) records; [T-291](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-ozden-954.md), its count’s house best packing until T-294, the author’s #959, replaced it on 12 November | **[Özden s179 upper bound 2026-11-11]**; [packet](web/ozden-s179-upper-bound-2026-11-11/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `bd262d8ba2966000e827547597fe6da24d0e118c`; both project exact routes with both controls and the sharp controls at 179, and the review’s clean-room checker |
| [kenaznia-doga/s179-upper-bound-13880960371, 6ab3cfe](https://github.com/kenaznia-doga/s179-upper-bound-13880960371/tree/6ab3cfe60db4d081092bed3b6bbb44c76b067230) | Doğa Özden’s second upper bound at 179, issue #959, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a further arrangement of his own T-291 band, 4.07e-04 below it and 2.6e-12 above s(70) + 5, the 70’s band ends kept in place to 1e-9, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-959-20261111/README.md) records; [T-294](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-12-ozden-959.md), now its count’s house best packing | **[Özden s179 issue 959 2026-11-11]**; [packet](web/ozden-s179-issue959-2026-11-11/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `6ab3cfe60db4d081092bed3b6bbb44c76b067230`; both project exact routes with both controls and the sharp controls at 179, the contraction margins, and the 70’s placement (`devtools.measure_core`), and the review’s clean-room checker |
| [kenaznia-doga/s228-upper-bound, 8bebf3f](https://github.com/kenaznia-doga/s228-upper-bound/tree/8bebf3f78ef50baa0b47341a836b5e45717c49cc) | Doğa Özden’s upper bound at 228, issue #983, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a column-band design, a new arrangement relative to T-174’s packing, 3.80e-03 below it, which the [ledger of 14 November](../campaign/issue-intake/upper-bounds-983-20261114/README.md) records; [T-300](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 14 November](../../docs/project/reviews/review-2026-11-14-ozden-983.md), now its count’s house best packing in place of T-174 | **[Özden s228 upper bound 2026-11-14]**; [packet](web/ozden-s228-upper-bound-2026-11-14/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `8bebf3f78ef50baa0b47341a836b5e45717c49cc`; both project exact routes with both controls and the sharp controls at 228, the house’s and its own contraction margins (`devtools.contraction_margin`), and the review’s clean-room checker |
| [RobertoOno/squares-in-square, b5636fd](https://github.com/RobertoOno/squares-in-square/tree/b5636fd6694d2cc7aa5811ae33f441268b81b714) | Roberto Ono’s upper bound at 228, issue #984, an exact rational certificate of centres and half-angle tangents from his harness’s run of 11 November, five band periods cut from Francisco Couzo’s 404, a new arrangement relative to T-300’s packing, 4.76e-03 below it, which the [ledger of 14 November](../campaign/issue-intake/upper-bounds-984-985-20261114/README.md) records; [T-301](../frontier/RESULTS.md), V3/C3 on the replay, its stage 4 review a separate lane | **[Ono issue 984 2026-11-14]**; [packet](web/ono-issue984-2026-11-14/README.md), MIT by the `LICENSE` at the pin, retained, pin `b5636fd6694d2cc7aa5811ae33f441268b81b714`; both project exact routes with both controls and the sharp controls at 228, through the `ono-json` reader, and T-300’s, T-174’s and its own contraction margins (`devtools.contraction_margin`) |
| [RobertoOno/squares-in-square, b5636fd](https://github.com/RobertoOno/squares-in-square/tree/b5636fd6694d2cc7aa5811ae33f441268b81b714) | Roberto Ono’s upper bound at 147, issue #985, from the same run, one band period cut from Evan Daniel’s 229, the first packing below 7 + 4√2 at 147 the record holds, a new arrangement relative to the house’s 45-degree packing, 5.81e-03 below it, which the [ledger of 14 November](../campaign/issue-intake/upper-bounds-984-985-20261114/README.md) records; [T-302](../frontier/RESULTS.md), V3/C3 on the replay, its stage 4 review a separate lane | **[Ono issue 985 2026-11-14]**; [packet](web/ono-issue985-2026-11-14/README.md), MIT by the `LICENSE` the 228 packet retains, pin `b5636fd6694d2cc7aa5811ae33f441268b81b714`; both project exact routes with both controls and the sharp controls at 147, and the house’s and its own contraction margins (`devtools.contraction_margin`) |
| [dpre4ai/n90-square-packing, f9b31b4](https://github.com/dpre4ai/n90-square-packing/tree/f9b31b4ebddb278a128b6cb5c43836a305a24dca) | jazivxt’s upper bound at 90, issue #989, posted by the account dpre4ai, an exact rational certificate of centres and half-angle tangents in Evan Daniel’s text format, a window of shifted copies of a crop of Joost de Winter’s 157, the first packing below the 10 × 10 grid at 90 the record holds, 1.72e-03 below it, which the [ledger of 15 November](../campaign/issue-intake/upper-bounds-989-20261115/README.md) records; [T-303](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 15 November](../../docs/project/reviews/review-2026-11-15-jazivxt-989.md), now its count’s house best packing in place of the grid | **[jazivxt s90 upper bound 2026-11-15]**; [packet](web/jazivxt-s90-upper-bound-2026-11-15/README.md), no licence stated, retained under the presumption for a source its author submits, with de Winter’s MIT notice for the donor pinned, pin `f9b31b4ebddb278a128b6cb5c43836a305a24dca`; both project exact routes with both controls and the sharp controls at 90, through the `evand-cert` reader, the grid’s and its own contraction margins (`devtools.contraction_margin`), and the review’s clean-room checker |
| [JoostdeWinter/square-packing, fa53fb0](https://github.com/JoostdeWinter/square-packing/tree/fa53fb0d734fbf438bcfb73c1434a15894bb2bc5/n90) | Joost de Winter’s upper bound at 90, issue #997, which replaces the certificate issue #996 named at `64d5ee7`, 9.09e-8 larger ([the superseded packet](web/de-winter-s90-64d5ee7-2026-11-15/README.md)): T-303, jazivxt’s packing, improved by a local search over small groups of squares, 4.24e-03 below it and a further arrangement of it, which the [ledger of 15 November](../campaign/issue-intake/upper-bounds-996-997-20261115/README.md) records; [T-304](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 15 November and its addendum](../../docs/project/reviews/review-2026-11-15-de-winter-996.md), now its count’s house best packing in place of T-303; the README’s Kaggle note is a submission’s side above this one | **[de Winter s90 upper bound 2026-11-15]**; [packet](web/de-winter-s90-upper-bound-2026-11-15/README.md), MIT by the `LICENSE` at the pin, retained, pin `fa53fb0d734fbf438bcfb73c1434a15894bb2bc5`; both project exact routes with both controls and the sharp controls at 90, through the `center-direction-json` reader, the twin held to it through `witness-corners-opposite`, the contraction margins of T-303, the replaced certificate and its own (`devtools.contraction_margin`), the identity against T-303 and the replaced certificate, and the L-step scan |
| [JonathanGun/square-packing-upper-bounds, bc10ce4](https://github.com/JonathanGun/square-packing-upper-bounds/tree/bc10ce471c9d7841b9a53b383dae87d23dbe5a99) | JoeGun’s upper bounds at 127, 204, 232, 264 and 305, issue #1001, five rational corner Witness/v2 files made with this repository’s `packing-witness promote` from decimal poses the source retains: Tomáš Kodaj’s public Kaggle packings, which the issue says JoeGun improved further by a fault-line DP and by quenches with Evan Daniel’s code, each a new arrangement relative to its house’s packing, 9.28e-04 to 9.12e-03 below it, which the [ledger of 16 November](../campaign/issue-intake/upper-bounds-1001-20261116/README.md) records; [T-305 to T-309](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 16 November](../../docs/project/reviews/review-2026-11-16-joegun-1001.md), now each count’s house best packing in place of T-174, T-268, T-275, T-186 and T-174; Kodaj’s notebook was not reachable here, and his 270 the issue quotes is not claimed; the source’s later numerical local-minimum check, a KKT point and local minimum, not rigid, at the exact touching point near four of the certificates and no result at 204, is [its own packet](web/joegun-local-minimum-2026-11-16/README.md), the same points the regularization driver holds for RV-3, and registers nothing | **[JoeGun upper bounds 2026-11-16]**; [packet](web/joegun-upper-bounds-2026-11-16/README.md), CC BY 4.0 and MIT by `LICENSE.md` at the pin, retained, pin `bc10ce471c9d7841b9a53b383dae87d23dbe5a99`, and the local-minimum packet at `5971b95f7141bb9bd1bac4b501bc3a094fb84822`; both project exact routes with both controls and the sharp controls at all five counts, through the `witness-corners` reader, each house’s and certificate’s contraction margin (`devtools.contraction_margin`), the identity against each house, and the L-step scan |
| [kenaznia-doga/s292-upper-bound, dec930b](https://github.com/kenaznia-doga/s292-upper-bound/tree/dec930bdaa5f58077af6c05bc13c0fca0a58a3ed) | Doğa Özden’s upper bound at 292, issue #1005, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a column-band design re-angled segment by segment, a new arrangement relative to T-146’s packing, 1.27e-03 below it, the first of two reports at 292 that day, which the [ledger of 17 November](../campaign/issue-intake/upper-bounds-1005-1007-20261117/README.md) records; [T-310](../frontier/RESULTS.md), V3/C3, confirmed by the replay and the [stage 4 review of 17 November](../../docs/project/reviews/review-2026-11-17-ozden-de-winter-1005-1007.md); T-311 and #1009’s T-323 are smaller at 292 | **[Özden s292 upper bound 2026-11-16]**; [packet](web/ozden-s292-upper-bound-2026-11-16/README.md), CC BY 4.0 and MIT by `LICENSE.md` at the pin, retained, pin `dec930bdaa5f58077af6c05bc13c0fca0a58a3ed`; both project exact routes with both controls and the sharp controls at 292, through the `witness-corners` reader, the house’s and the certificate’s contraction margins (`devtools.contraction_margin`), the identity against T-146, and the L-step scan |
| [JoostdeWinter/square-packing, 796ff3b](https://github.com/JoostdeWinter/square-packing/tree/796ff3b76e7816f9df24bf4f6ef0bb3b9cacef24/n292) | Joost de Winter’s upper bound at 292, issue #1006, filed 11 minutes 38 seconds after #1005 and 8.78e-05 below it: a ribbon of 59 tilted squares extending that of the record’s packing of 146 (T-187, Evan Daniel’s from Ryan Xu’s), which the issue credits to David W. Cantrell and which measures as Xu’s arrangement, not Cantrell’s, beside axis-aligned squares an integer program placed, a new arrangement relative to T-146’s packing and to #1005’s, 1.36e-03 below T-146, which the [ledger of 17 November](../campaign/issue-intake/upper-bounds-1005-1007-20261117/README.md) records after #1005; [T-311](../frontier/RESULTS.md), V3/C3, confirmed by the replay and the [stage 4 review of 17 November](../../docs/project/reviews/review-2026-11-17-ozden-de-winter-1005-1007.md); #1009’s T-323 is smaller at 292 | **[de Winter s292 upper bound 2026-11-16]**; [packet](web/de-winter-s292-upper-bound-2026-11-16/README.md), MIT by the `LICENSE` at the pin, retained, pin `796ff3b76e7816f9df24bf4f6ef0bb3b9cacef24`; both project exact routes with both controls and the sharp controls at 292, through the `center-direction-json` reader, the twin held to it through `witness-corners-opposite`, the contraction margins of T-146, #1005’s certificate and its own, the identity against T-146 and #1005, and the L-step scan |
| [JoostdeWinter/square-packing, 853b92e](https://github.com/JoostdeWinter/square-packing/tree/853b92ee2236f418160782dd2871d38ea75271a4) | Joost de Winter’s upper bounds at 262 and 295, issue #1007, one band of 72 tilted squares beside axis-aligned squares an integer program placed, new arrangements relative to the houses’ packings, 7.41e-03 below 16 + √2/2 at 262 and 4.54e-03 below T-193’s (22 + 22√2)/3 at 295, which the [ledger of 17 November](../campaign/issue-intake/upper-bounds-1005-1007-20261117/README.md) records; the issue’s L border from 262 to 295 is its account, the sides 1 less 1.883e-10 apart; [T-312 and T-313](../frontier/RESULTS.md), V3/C3, confirmed by the replay and the [stage 4 review of 17 November](../../docs/project/reviews/review-2026-11-17-ozden-de-winter-1005-1007.md), which finds that the 295 file’s first 262 squares prove 1.9e-10 more at 262, not registered; #1009’s T-319 and T-324 are smaller at both counts | **[de Winter upper bounds 262 295 2026-11-16]**; [packet](web/de-winter-upper-bounds-262-295-2026-11-16/README.md), MIT by the `LICENSE` at the pin, retained, pin `853b92ee2236f418160782dd2871d38ea75271a4`; both project exact routes with both controls and the sharp controls at both counts, through the `center-direction-json` reader, the twins held to them through `witness-corners`, 295’s house read as T-193’s algebraic side, each house’s and certificate’s contraction margin, the identity against each house, and the L-step scan |
| [Mishapolk/square-packing-records, issue 1009 at b637e6c](https://github.com/Mishapolk/square-packing-records/tree/b637e6cf59c23781c813e8442bfdccb5aa5f3954/certificates/0000-0999) | Mykhailo Polkovskyi’s 13 upper bounds of issue #1009, centre/half-angle certificates each beside a Witness/v2 corner file of the same packing: new or continued arrangements at 210, 260, 262, 268, 272, 292 and 295, 1.10e-08 to 8.99e-03 below each house, and refinements of the houses at 147, 156, 180, 270, 299 and 307, which the [ledger of 17 November](../campaign/issue-intake/upper-bounds-1009-20261117/README.md) records; [T-314 to T-326](../frontier/RESULTS.md), V3/C3, confirmed by the replay and the [stage 4 review of 17 November](../../docs/project/reviews/review-2026-11-17-polkovskyi-1009.md), the refinements at 156, 180, 270, 299 and 307 new results under the owner’s option D, each now its count’s house best packing | **[Mishapolk issue 1009 2026-11-16]**; [packet](web/mishapolk-issue1009-2026-11-16/README.md), MIT, pin `b637e6cf59c23781c813e8442bfdccb5aa5f3954`; both project exact routes with both controls and the sharp controls at all 13 counts, through the `evand-cert` reader held to each Witness/v2 file, each house’s and certificate’s contraction margin (`devtools.contraction_margin`), the identity against each house and the earlier reports, and the L-step scan |
| [Samanyu-dev/squares_in_squares, 53551d7](https://github.com/Samanyu-dev/squares_in_squares/tree/53551d77513a9f5c180a731f291baf7eda7c3009) | Samanyu-dev’s public 109-square pinwheel of 7 November, 4.58e-04 below the catalogue packing. The [canonical rational derivation](web/samanyu-n109-2026-11-07/README.md) gives [T-335](../frontier/RESULTS.md), V3/C3. Both maintained routes and the independent corners checker accepted it | **[Samanyu-dev square packing 2026-11-07]**; upstream CSV and README pinned by digest; the source distinguishes its own code from third-party work |
| [JoostdeWinter/square-packing, aae089c](https://github.com/JoostdeWinter/square-packing/tree/aae089c37a2d3fb91b161a1b3a45f06a41277d18/n109_kaggle) | de Winter’s exact transcription of Tomáš Kodaj’s 13 November Kaggle rows, attached to issue #1012 on 18 November. Its gain is 0.9723 of the canonical Samanyu-dev packing’s contraction margin. Option D leaves it as a restatement of T-335 | **[de Winter Kodaj n109 2026-11-18]**; [packet](web/de-winter-kodaj-n109-2026-11-18/README.md), credited to de Winter after Kodaj, Samanyu-dev. CC0 for the coordinates per the source and MIT for the retained licence. Both maintained routes, the sharp controls and the [independent review](../../docs/project/reviews/review-2026-11-20-de-winter-1012-n109.md) accepted the exact certificate |
| [JoostdeWinter/square-packing, db8efcb](https://github.com/JoostdeWinter/square-packing/tree/db8efcb6bf05906e977bc62f1f6d8ccfcaa296ef/n305) | Joost de Winter’s refinement of Kodaj and JoeGun’s arrangement at 305, about 6.52e-06 below T-309; [T-336](../frontier/RESULTS.md), S2/V3/C3, a new result under option D after the [accepted review](../../docs/project/reviews/review-2026-11-20-de-winter-1052-n305.md). House adoption remains pending under think-kzwl | **[de Winter n305 certificate 2026-11-20]**; [packet](web/de-winter-n305-2026-11-20/README.md), MIT at the pin, credited to de Winter after Kodaj, JoeGun. The primary rational JSON, original corner file, maintained replay and sharp controls are retained; the review discloses the corner metadata defect and independently checks the primary certificate |
| [Issue 1038 later attachment](https://github.com/jlevy/squares/issues/1038#issuecomment-7046716722) | Exact degree-seven finite certificate at 228, independently checked for all 25,878 pairs and eleven controls; [T-368](../frontier/RESULTS.md), S2/V3/C3, strictly below T-334 at first contact | **[de Winter n228 algebraic certificate 2026-11-20]**; [packet](web/de-winter-1038-followup-2026-11-20/README.md), public compilation by jazivxt, starting certificate by Doğa Özden, refinement and algebraic reconstruction by Codex under Joost de Winter’s direction. Original finder and Nevska leaderboard connection unresolved |
| [Issue 959 algebraic attachment](https://github.com/jlevy/squares/issues/959#issuecomment-7050119161) | Exact finite certificate at 179, S=L70+5=L207-1; [T-339](../frontier/RESULTS.md), S2/V3/C3, independently replayed, strictly below T-294 at first contact | **[de Winter n179 algebraic certificate 2026-11-20]**; [packet](web/de-winter-959-followup-2026-11-20/README.md), construction by Doğa Özden after Ryan Xu and Evan Daniel; algebraic certificate by Joost de Winter. Original mathematical attachment retained; reported GeiserX input identity unresolved |
| [Joost de Winter, issue 997 follow-up](https://github.com/jlevy/squares/issues/997#issuecomment-7058975230) | Exact rational enclosure at 90, about 2.69816e-11 below T-304 and below its first-contact bound; [T-338](../frontier/RESULTS.md), S2/V3/C3 after the [independent review](../../docs/project/reviews/review-2026-11-21-de-winter-997-n90-rational-followup.md). The [earlier project KKT receipt](../cases/regularized_drawings/think-32cl-2026-11-16/README.md) already reported the matching limiting-side display; no pose identity is established | **[de Winter issue 997 follow-up 2026-11-21]**; [packet](web/de-winter-997-followup-2026-11-21/README.md), jazivxt, improved and refined by Joost de Winter. The four factual attachment members, native exact replay, sharp controls and bounded row 3 comparison are retained. No specific licence is stated |
| [Joost de Winter, issue 1037](https://github.com/jlevy/squares/issues/1037) | Sergio Fernández Rubio’s seven packings at 202, 204, 210, 263, 264, 295 and 297, refined and certified by Joost de Winter. The packet holds the rational replays and the independent review of the rational and quadratic witnesses at 202 and 263. | **[GeiserX issue 1037 2026-11-18]**; [certificate data and scoped review](web/geiserx-exact-1037-2026-11-22/README.md) |
| [zengxiaohan66-ui/square-packing-18-case-exclusion, 096d5e4](https://github.com/zengxiaohan66-ui/square-packing-18-case-exclusion/tree/096d5e4aa92c365dabb3c4efbfbc0aa8972573b6) | zengxiaohan66-ui’s written proof, issue #1115, that 18 unit squares with 16 parallel to the container and two of reduced tilt in $[36°, 45°]$ need side at least $603/125$: a case exclusion, not a bound on $s(18)$; [T-345](../frontier/RESULTS.md), V3/C1 after the [stage 4 review](../../docs/project/reviews/review-2026-12-02-zeng-1115-n18-case.md). No licence stated; retained on the presumption for a submitted source | **[zengxiaohan66-ui n18 case exclusion 2026-11-27]**; [source packet](web/zengxiaohan66-ui-n18-case-exclusion-2026-11-27/README.md), [review programs and receipts](web/zeng-n18-1115-review-2026-12-02/README.md) |
| [zengxiaohan33/n18-bc-transverse-exclusion, ac1d077](https://github.com/zengxiaohan33/n18-bc-transverse-exclusion/tree/ac1d077c530503332dbf0d5f7151b00cf8d03992) | zengxiaohan66-ui’s restricted local branch exclusion, issue #1133, at $n = 18$ and fixed side $4.82287$ under 14 marked parallel squares, fixed $\pm 0.20$ tilted boxes, and transverse $B/C$ separation: a case exclusion, not a bound on $s(18)$; [T-356](../frontier/RESULTS.md), V3/C1 after the [stage 4 review](../../docs/project/reviews/review-2026-12-06-zeng-1133-n18-bc.md). No licence stated; retained on the presumption for a submitted source | **[zengxiaohan66-ui n18 bc transverse 2026-12-04]**; [source packet](web/zengxiaohan66-ui-n18-bc-transverse-2026-12-04/README.md), [review programs and receipts](web/zeng-n18-1133-review-2026-12-06/README.md) |
| [JoostdeWinter/square-packing, 443a5d2](https://github.com/JoostdeWinter/square-packing/tree/443a5d2d090001780cb0eba149bb86e2515856a8) | Joost de Winter’s exact degree-734 minimal side polynomial, full symmetric Galois group $S_{734}$, and exact side-field reconstruction for `T-293` at $n = 157$, issue #1129; [T-357](../frontier/RESULTS.md), V3/C3 (`S3`) after the [stage 4 review](../../docs/project/reviews/review-2026-12-06-de-winter-1128-1129-exact-polys.md). MIT; bulk archive pinned by SHA-256 under OR-18 | **[de Winter n157 exact side 2026-12-02]**; [source packet](web/de-winter-n157-exact-side-2026-12-02/README.md), [review programs and receipts](web/de-winter-1128-1129-review-2026-12-06/README.md) |
| [zengxiaohan33/n18-at-least-four-tilted, a0b24b2](https://github.com/zengxiaohan33/n18-at-least-four-tilted/tree/a0b24b275c08f97933ad5fca8af9ec82302e640a) | zengxiaohan66-ui’s computational case exclusion, issue #1131, showing any 18-square packing at side $L \le 60286/12500 = 4.82288$ requires at least four tilted squares (574 CP-SAT subproblems): a case exclusion, not a bound on $s(18)$; [T-358](../frontier/RESULTS.md), V3/C1 (`S2`) after the [stage 4 review](../../docs/project/reviews/review-2026-12-06-zeng-1131-n18-four-tilted.md). No licence stated; retained on the presumption for a submitted source | **[zengxiaohan66-ui n18 four tilted 2026-12-03]**; [source packet](web/zengxiaohan66-ui-n18-four-tilted-2026-12-03/README.md), [review programs and receipts](web/zeng-n18-1131-review-2026-12-06/README.md) |
| [JoostdeWinter/square-packing, f077f87](https://github.com/JoostdeWinter/square-packing/tree/f077f8770257bf3c6e0a313f656aefa1449df6e9) | Joost de Winter’s exact algebraic-side realizations for eleven existing packings ($n \in \{55, 71, 83, 84, 86, 206, 227, 234, 235, 236, 261\}$) and finite-neighborhood local-optimality proof for Ryan Xu’s $n = 261$ layout, issue #1127 Part 1; [T-363](../frontier/RESULTS.md) and [T-364](../frontier/RESULTS.md), V3/C3 (`S2`) after the [stage 4 review](../../docs/project/reviews/review-2026-12-06-de-winter-1127-exact-11.md). MIT; bulk archive pinned by SHA-256 under OR-18 | **[de Winter exact sides 11 2026-12-02]**; [source packet](web/de-winter-exact-sides-11-2026-12-02/README.md), [review programs and receipts](web/de-winter-1127-exact11-review-2026-12-06/README.md) |
| [Joost de Winter, issue 1042 public replay](https://github.com/jlevy/squares/issues/1042#issuecomment-7022143149) | Custody and scalar triage for 155 reported lower bounds, with 148 primary rows and seven monotonicity consequences. The retained exact scalars do not certify geometric coverage | **[de Winter issue 1042 public replay 2026-11-20]**; [source and triage packet](web/de-winter-1042-public-replay-2026-11-20/README.md) |
| [Joost de Winter, issue 1040](https://github.com/jlevy/squares/issues/1040) | Sergio Fernández Rubio’s tilted-band construction at 259, refined and certified by Joost de Winter. T-337 confirms finite feasibility at the smaller exact rational side. | **[GeiserX issue 1040 2026-11-19]**; [attachment facts and review](web/geiserx-n259-1040-2026-11-19/README.md) |
| [GeiserX/squares-in-squares, f822b34](https://github.com/GeiserX/squares-in-squares/tree/f822b34456b29addec9b59478aac4eb2306f7566) | Sergio Fernández Rubio’s (GeiserX) Kaggle code and layouts, the public source of issue #1040’s pointer at 259: binary64 rows in his best submission at 16.590016439573, his join of tilted bands from his own 292 and 445, below the former T-193 house. De Winter’s exact refinement is verified and adopted as T-337 ([certificate packet](web/geiserx-n259-1040-2026-11-19/README.md)) | **[GeiserX squares-in-squares 2026-11-18]**; [packet](web/geiserx-squares-in-squares-2026-11-18/README.md), CC BY 4.0 for the layouts and Apache 2.0 for the code by `NOTICE` at the pin, the attribution files and the provenance table retained, the submission pinned by digest only, pin `f822b34456b29addec9b59478aac4eb2306f7566` |
| [JoostdeWinter/square-packing, cc20a26](https://github.com/JoostdeWinter/square-packing/tree/cc20a26845789c2502950041c26709eda8a71081/lower_n108) | Joost de Winter’s lower bound at 108 and 109, issue #1018: Hosono’s T-216 measure dilated by 1063/1062 onto a declared net of 401 directions at core side 12487/12500, decided by this repository’s `sqverify-fast`, with a one-page rational enlargement from 10.63 to $s(108) \ge 10.6300379408297\ldots$, 0.0100 above T-216, and at 109 by monotonicity; [T-327](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 18 November](../../docs/project/reviews/review-2026-11-18-de-winter-1018.md), both lower lanes at both counts | **[de Winter s108 lower bound 2026-11-17]**; [packet](web/de-winter-s108-lower-bound-2026-11-17/README.md), MIT by the `LICENSE` at the pin, retained but for pinned copies of this repository’s files and T-216’s candidate, pin `cc20a26845789c2502950041c26709eda8a71081`; the premises, the dilation, the regeneration and the enlargement’s arithmetic recomputed exactly (`devtools.audit_dilated_measure`), the author’s twelve runs audited, the complete census replay at 401 directions and its whole-net controls |
| [JoostdeWinter/square-packing, 35b576a](https://github.com/JoostdeWinter/square-packing/tree/35b576a355297942bca9c195bee5cd74f0b27f40/n127) | Joost de Winter’s upper bound at 127, issue #1015, the first of his three that evening: a tilted band of 57 squares inside a frame of axis-aligned squares, from an arrangement in the Kaggle compilations of Alex Chilton and Asterios Panoras, measured close to T-305’s arrangement but not one to one with it, 9.58e-04 below T-305, which the [ledger of 18 November](../campaign/issue-intake/upper-bounds-1015-1020-20261118/README.md) records; [T-328](../frontier/RESULTS.md), V3/C3 since the [stage 4 reviews of 18 November](../../docs/project/reviews/review-2026-11-18-de-winter-1015-1017-1020-r127b.md) (R-127b, of record, and R-127) | **[de Winter s127 issue 1015 2026-11-17]**; [packet](web/de-winter-s127-issue1015-2026-11-17/README.md), MIT by the `LICENSE` at the pin, retained, pin `35b576a355297942bca9c195bee5cd74f0b27f40`; both project exact routes with both controls and the sharp controls at 127, through the `center-direction-json` reader, the twin held to it through `witness-corners-opposite`, the contraction margins of T-305 and its own, the identity against T-305, and the L-step scan |
| [JoostdeWinter/square-packing, cc20a26](https://github.com/JoostdeWinter/square-packing/tree/cc20a26845789c2502950041c26709eda8a71081/n127) | Joost de Winter’s upper bound at 127, issue #1017, #1015’s band with its tilted cap shifted, one to one with #1015’s packing and 1.96e-06 below it, which the [ledger of 18 November](../campaign/issue-intake/upper-bounds-1015-1020-20261118/README.md) records after #1015; [T-329](../frontier/RESULTS.md), V3/C3 since the [stage 4 reviews of 18 November](../../docs/project/reviews/review-2026-11-18-de-winter-1015-1017-1020-r127b.md) (R-127b, of record, and R-127) | **[de Winter s127 issue 1017 2026-11-17]**; [packet](web/de-winter-s127-issue1017-2026-11-17/README.md), MIT by the `LICENSE` at the pin, retained, pin `cc20a26845789c2502950041c26709eda8a71081`; both project exact routes with both controls and the sharp controls at 127, through the `center-direction-json` reader, the twin held to it through `witness-corners-opposite`, the contraction margins of T-305, #1015’s certificate and its own, the identity against T-305 and #1015, and the L-step scan |
| [JoostdeWinter/square-packing, a1ba501](https://github.com/JoostdeWinter/square-packing/tree/a1ba5019e787e407646293d7bef81d63c9951b32/n127) | Joost de Winter’s upper bound at 127, issue #1020, #1017’s band with two groups shifted lengthwise, one to one with #1017’s packing and 1.80e-13 below it, 4.29 times its contraction margin, so a new result under option D, which the [ledger of 18 November](../campaign/issue-intake/upper-bounds-1015-1020-20261118/README.md) records last; [T-330](../frontier/RESULTS.md), V3/C3 since the [stage 4 reviews of 18 November](../../docs/project/reviews/review-2026-11-18-de-winter-1015-1017-1020-r127b.md) (R-127b, of record, and R-127), and the house at 127 since the pass of 18 November | **[de Winter s127 issue 1020 2026-11-17]**; [packet](web/de-winter-s127-issue1020-2026-11-17/README.md), MIT by the `LICENSE` at the pin, retained, pin `a1ba5019e787e407646293d7bef81d63c9951b32`; both project exact routes with both controls and the sharp controls at 127, through the `center-direction-json` reader, the twin held to it through `witness-corners-opposite`, the contraction margins of T-305, #1017’s certificate and its own, the identity against T-305, #1015 and #1017, and the L-step scan |
| [JoostdeWinter/square-packing, a1ba501](https://github.com/JoostdeWinter/square-packing/tree/a1ba5019e787e407646293d7bef81d63c9951b32/n268) | Joost de Winter’s upper bound at 268, issue #1021, nine diagonal slices of published packings, Daniil Ostashev’s at 129 and PingYou Ltd’s at 153 and 302, through the compilations of Navneet Prabhat and Danil Malyshev and Francisco Couzo’s certificate, a new arrangement relative to T-320’s packing, 1.85e-03 below it, which the [ledger of 18 November](../campaign/issue-intake/upper-bounds-1021-1022-20261118/README.md) records after #1009’s; [T-331](../frontier/RESULTS.md), V3/C3, its stage 4 review (#1033) mapped, the house at 268 from 20 November 2026 | **[de Winter s268 upper bound 2026-11-17]**; [packet](web/de-winter-s268-upper-bound-2026-11-17/README.md), MIT by the `LICENSE` at the pin, retained, pin `a1ba5019e787e407646293d7bef81d63c9951b32`; both project exact routes with both controls and the sharp controls at 268, through the `center-direction-json` reader, the twin held to it through `witness-corners-opposite`, the contraction margins of T-320 and its own, the identity against T-320 and T-289, and the L-step scan |
| [JoostdeWinter/square-packing, a1ba501](https://github.com/JoostdeWinter/square-packing/tree/a1ba5019e787e407646293d7bef81d63c9951b32/n270) | Joost de Winter’s upper bound at 270, issue #1022, the 270-square packing in Asterios Panoras’s public Kaggle compilation, its end regions relaxed and a 68-square region compressed, every square re-optimized, a new arrangement relative to T-321’s packing, 8.34e-04 below it, which the [ledger of 18 November](../campaign/issue-intake/upper-bounds-1021-1022-20261118/README.md) records after #1009’s; [T-332](../frontier/RESULTS.md), V3/C3, its stage 4 review (#1033) mapped, the house at 270 from 20 November 2026 | **[de Winter s270 upper bound 2026-11-17]**; [packet](web/de-winter-s270-upper-bound-2026-11-17/README.md), MIT by the `LICENSE` at the pin, retained, pin `a1ba5019e787e407646293d7bef81d63c9951b32`; both project exact routes with both controls and the sharp controls at 270, through the `center-direction-json` reader, the twin held to it through `witness-corners-opposite`, the contraction margins of T-321 and its own, the identity against T-321 and T-283, and the L-step scan |
| [JoostdeWinter/square-packing, 497eb47](https://github.com/JoostdeWinter/square-packing/tree/497eb478b790175ea8690671b66785b70c97f9f2/n299) | Joost de Winter’s upper bound at 299, issue #1031, diagonal slices of the 372- and 335-square packings in Asterios Panoras’s public Kaggle compilation, locally optimized, with part of one tilted group reflected across the diagonal, 7.37e-03 below T-325, which the [ledger of 20 November](../campaign/issue-intake/upper-bounds-1031-20261120/README.md) records, a new arrangement relative to every packing the record holds at 299; [T-333](../frontier/RESULTS.md), V3/C3, its stage 4 review (#1036) mapped | **[de Winter s299 upper bound 2026-11-18]**; [packet](web/de-winter-s299-upper-bound-2026-11-18/README.md), MIT by the `LICENSE` at the pin, retained, pin `497eb478b790175ea8690671b66785b70c97f9f2`; both project exact routes with both controls and the sharp controls at 299, through the `center-direction-json` reader, the twin held to it through `witness-corners-opposite`, the contraction margins of T-325, T-277 and its own, the identity against T-325 and T-277, and the L-step scan |
| [kenaznia-doga/s228-upper-bound-1559604311, 46ab8bf](https://github.com/kenaznia-doga/s228-upper-bound-1559604311/tree/46ab8bf425f5cad886a8bc4023bfff904f43af99) | Doğa Özden’s exact certificate at 228, issue #1038, a rational centre-basis Witness/v2 his lab converted from a public Kaggle snapshot published by jazivxt (Boxed In Sub, Boxed In v63) under one uniform clearance dilation, the original finder unresolved; measured one to one with the packing attributed to Roberto Ono in T-301, 4.29e-09 below it and 1.23 times its contraction margin, so a new result under option D, which the [ledger of 20 November](../campaign/issue-intake/upper-bounds-1038-20261120/README.md) records; pose matching alone establishes neither publication order nor the original finder. [T-334](../frontier/RESULTS.md), registered on 20 November 2026, V3/C3, confirmed by the replay and the [stage 4 review of 20 November](../../docs/project/reviews/review-2026-11-20-ozden-1038.md), adopted at 228 in the pass of 21 November 2026 UTC in place of T-301 | **[Özden s228 upper bound 2026-11-18]**; [packet](web/ozden-s228-upper-bound-2026-11-18/README.md), CC BY 4.0 and MIT by `LICENSE.md` at the pin, the coordinates Apache 2.0 as the source declares them, retained, pin `46ab8bf425f5cad886a8bc4023bfff904f43af99`; both project exact routes with both controls and the sharp controls at 228, through the `witness-center-basis` reader, T-301’s and the certificate’s contraction margins (`devtools.contraction_margin`), the identity against T-301, and the L-step scan |
| [Özden’s 264-square certificate](https://github.com/kenaznia-doga/s264-upper-bound-1677216830/tree/72c4d195c85b6099002ad6c675b27df40fdaceac) | In [#1099](https://github.com/jlevy/squares/issues/1099), Doğa Özden reports a rational refinement of the Kodaj–JoeGun packing, about 0.00164 below T-308 and 0.000675 below the earlier #1037 certificate. T-343 records the submitted bound. | **[Özden s264 upper bound 2026-11-23]**; [packet](web/ozden-s264-upper-bound-2026-11-23/README.md), CC BY 4.0 for the witness and text, with separate MIT notices for the source code and optimizer. |
| [vitamoon/vitamoon, d8b6574](https://github.com/vitamoon/vitamoon/tree/d8b657429a91d67d3f73ce006f116a3da8ffa328) | Kaelan Yim’s exact compaction of Özden’s T-343 packing at 264, about 5.02e-12 below it and 6.30e-13 below it shrunk to first contact; [T-346](../frontier/RESULTS.md), S1/V3/C3, a new result under option D after the [accepted review](../../docs/project/reviews/review-2026-12-02-yim-n264.md). A publication in a watched repository, with no issue | **[Yim s264 upper bound 2026-12-01]**; [packet](web/yim-s264-upper-bound-2026-12-01/README.md), CC BY 4.0 by the certificate’s comment line, credited to Yim after Kodaj, JoeGun, Ozden, Daniel, Levy. The certificate, the maintained replay, its sharp controls and the identity and contraction receipts are retained |
| [evand/square-packing, e4fa0bc](https://github.com/evand/square-packing/tree/e4fa0bc3cf12b7a3212a53608415cac8f541c0d8/search/packer/candidates) | Evan Daniel’s eight upper bounds of issue #1135 at 209, 229, 234, 240, 261, 271, 273 and 308, 7.71e-6 to 1.83e-2 below each house (refuting 234’s conjectured optimum `(29+sqrt(7))/2`, disclosed non-KKT at 261, rigid at 308); [T-347 to T-354](../frontier/RESULTS.md), S3/V3/C3 after the [accepted stage 4 review of 6 December](../../docs/project/reviews/review-2026-12-06-evand-1135-eight.md), each now its count’s house best packing | **[Daniel issue 1135 2026-12-05]** (209, 229, 234, 240, 261, 273 and 308) and **[Daniel issue 1135 n271 2026-12-05]** (271, keeping Couzo and Chaoweeraprasit in the start chain); [packet](web/evand-issue1135-2026-12-05/README.md), MIT, all 16 certificates plus `LICENSE` and `CREDITS.md` retained, pin `e4fa0bc3cf12b7a3212a53608415cac8f541c0d8`; both maintained exact routes with controls, sharp controls, identity and Option D receipts, and the [clean-room review packet](web/evand-1135-review-2026-12-06/README.md) |
| [JoostdeWinter/square-packing, f077f87](https://github.com/JoostdeWinter/square-packing/tree/f077f8770257bf3c6e0a313f656aefa1449df6e9/attachments) | Joost de Winter’s rational refinement at 264, issue #1127 Part 2 (`attachments/n264-rational.zip`), exact side `16.7721683022601861` (12-place ceiling `16.772168302261`), 2.780e-9 below T-343 (633.09× T-343’s contraction margin) and 2.775e-9 below T-346; [T-355](../frontier/RESULTS.md), S2/V3/C3 after the [accepted review](../../docs/project/reviews/review-2026-12-06-de-winter-1127-n264.md), adopted as the house at 264 on 7 December 2026 in place of T-346 | **[de Winter s264 upper bound 2026-12-02]**; [packet](web/de-winter-s264-upper-bound-2026-12-02/README.md), CC BY-SA 4.0 for the modified packing data (`n264.cert`, `n264.yaml`, `packing.svg`) per enclosed `README.md` and `CC-BY-SA-4.0.txt` (root `LICENSE` MIT), retained at pin `f077f8770257bf3c6e0a313f656aefa1449df6e9`; both project exact routes with both controls and sharp controls, identity and contraction receipts, and the clean-room review checker |
| [JoostdeWinter/square-packing, 62fed1f](https://github.com/JoostdeWinter/square-packing/tree/62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7) | Joost de Winter’s new arrangements at 298 and 264, issue #1198 (filed by `JoostdeWinter641`, review finding F7), descending from T-333 (`n = 299`): exact sides `17.7768803893052212` (12-place ceiling `17.776880389306`, 1.294e-3 below T-101) and `16.7702885277151732` (12-place ceiling `16.770288527716`, 1.880e-3 below T-355); [T-390](../frontier/RESULTS.md), S3/V3/C3 after the [accepted Stage 4 review](../../docs/project/reviews/review-2026-12-11-de-winter-1198-n298-n264-upper.md), adopted as the houses at 298 and 264 on 11 December 2026 | **[de Winter n298 n264 upper bounds 1198 2026-12-11]**; [packet](web/de-winter-1198-n298-n264-2026-12-11/README.md), MIT by root `LICENSE` at pin `62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7`, certificates and corner witnesses retained as deterministic gzip; both project exact routes with gross and sharp controls, plus the [clean-room review packet](web/de-winter-1198-review-2026-12-11/README.md) |
| [kenaznia-doga/s237-upper-bound, 13c4b23](https://github.com/kenaznia-doga/s237-upper-bound/tree/13c4b231bb16437a6ee3751e75113ef95113b235) | Doğa Özden’s upper bound at 237, issue #960, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a band built from two copies of the tilted squares of the registry’s 70, a new arrangement relative to T-190’s packing, 8.80e-03 below it, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-960-20261111/README.md) records; [T-295](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-ozden-960.md), now its count’s house best packing | **[Özden s237 upper bound 2026-11-11]**; [packet](web/ozden-s237-upper-bound-2026-11-11/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `13c4b231bb16437a6ee3751e75113ef95113b235`; both project exact routes with both controls and the sharp controls at 237, each predecessor’s contraction margin (`devtools.contraction_margin`), and the review’s clean-room checker |
| [kenaznia-doga/s269-upper-bound-1688973007, f496016](https://github.com/kenaznia-doga/s269-upper-bound-1688973007/tree/f496016d3ebccb00c00cbf146efe85e0cc952dda) | Doğa Özden’s third upper bound at 269, issue #967, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a column-band design, a new arrangement relative to his own T-296’s packing, 9.74e-03 below it, which the [ledger of 12 November](../campaign/issue-intake/upper-bounds-967-20261112/README.md) records; [T-297](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 12 November](../../docs/project/reviews/review-2026-11-12-ozden-967.md), now its count’s house best packing in place of T-296 | **[Özden s269 upper bound 2026-11-12]**; [packet](web/ozden-s269-upper-bound-2026-11-12/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `f496016d3ebccb00c00cbf146efe85e0cc952dda`; both project exact routes with both controls and the sharp controls at 269, the house’s and its own contraction margins (`devtools.contraction_margin`), and the review’s clean-room checker |
| [kenaznia-doga/s269-upper-bound-16899469076, fdab2c0](https://github.com/kenaznia-doga/s269-upper-bound-16899469076/tree/fdab2c0073ea91701d0d8429663faa6e5c7f831f) | Doğa Özden’s second upper bound at 269, issue #962, a rational corner Witness/v2 his lab promoted to exact rationals with this repository’s `packing-witness promote` from a decimal pose the source retains, a band built from tilted squares of the registry’s 207 and 70 and his own 179, a new arrangement relative to his own T-290’s packing, 1.53e-03 below it, which the [ledger of 12 November](../campaign/issue-intake/upper-bounds-962-20261112/README.md) records; [T-296](../frontier/RESULTS.md), V3/C3 since the [stage 4 review of 12 November](../../docs/project/reviews/review-2026-11-12-ozden-962.md), now its count’s house best packing in place of T-290 | **[Özden s269 issue 962 2026-11-11]**; [packet](web/ozden-s269-issue962-2026-11-11/README.md), CC BY 4.0 data and MIT code by the `LICENSE.md` at the pin, with Evan Daniel’s MIT notice, retained, pin `fdab2c0073ea91701d0d8429663faa6e5c7f831f`; both project exact routes with both controls and the sharp controls at 269, the house’s and its own contraction margins (`devtools.contraction_margin`), and the review’s clean-room checker |
| [vitamoon/vitamoon, ac14112](https://github.com/vitamoon/vitamoon/tree/ac14112009f5668b464170dcd979334a5537521d) | Kaelan Yim’s 14 certificates of 9 November, which no issue reports, walked by the [ledger of 9 November](../campaign/issue-intake/upper-bounds-yim-certificates-20261109/README.md): eleven beyond-horizon rows at 553 to 700, 3.6e-6 to 1.7e-3 below Francisco Couzo’s, which they supersede; re-solves of Doğa Özden’s houses at 299 and 303, 1.18e-12 and 3.29e-12 below them and within each certificate’s own uniform-contraction margin, [T-280](../frontier/RESULTS.md); and T-259 translated at 130, 1.96e-14 below it at the same print, [T-281](../frontier/RESULTS.md); both V0/C1 since the [stage 4 review of 9 November](../../docs/project/reviews/review-2026-11-09-yim-vitamoon.md), held for the owner (think-ruu2’s RV-3, think-ikku), and the eleven rows verified by the replay and the review’s clean-room run. The first n303 of `78eb9ea`, overwritten at `546928a` and 1.39e-10 above #930, is not recorded and stays in its own [packet](web/yim-n303-2026-11-09/README.md) | **[Yim certificates 2026-11-09]**; [packet](web/yim-certificates-2026-11-09/README.md), retained as factual data (no licence stated; Polkovskyi’s MIT and Özden’s CC BY 4.0 notices pinned), pin `ac14112009f5668b464170dcd979334a5537521d`; both project exact routes with both controls and the sharp controls at all 14 counts and at the first n303, and each house’s contraction margin (`devtools.contraction_margin`) |
| [JoostdeWinter/square-packing, 71da0d5](https://github.com/JoostdeWinter/square-packing/tree/71da0d56fd91b7061addca2a728ee72ec9728b0b/above324) | Joost de Winter’s fifteen upper bounds beyond the corpus at 413 to 910, issue #941, nine of them first committed at `d3a020e`: square sub-windows of Francisco Couzo’s packings at larger counts, re-optimized, their borders and one deletion, walked by the [ledger of 11 November](../campaign/issue-intake/upper-bounds-941-942-20261111/README.md); fifteen verified beyond-horizon rows, 7.1e-5 to 5.3e-3 below the rows they supersede, 809 among them, a deletion bound from the 810 with a certificate file of its own, held for the owner (think-kzme) until the owner’s answer of 17 November 2026 gave it its row (think-gmoj); accepted by the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-dewinter-941-942-upper-bounds.md) | **[de Winter issue 941 2026-11-10]**; [packet](web/de-winter-issue941-2026-11-10/README.md), MIT by `LICENSE` at the pin, retained, pin `71da0d56fd91b7061addca2a728ee72ec9728b0b`; both project exact routes with both controls and the sharp controls at all 15 counts, and each row certificate’s contraction margin (`devtools.contraction_margin`), and the review’s clean-room checker |
| [JoostdeWinter/square-packing, a9486ed](https://github.com/JoostdeWinter/square-packing/tree/a9486ede74cd75996f488605f27d7fce32a73b3a/above324_refined) | Joost de Winter’s sixteen upper bounds beyond the corpus at 632 to 989, issue #942: public Kaggle packings from the merged file of `Samanyu-dev/squares_in_squares` `53551d7`, re-optimized locally with the arrangements unchanged, walked by the [ledger of 11 November](../campaign/issue-intake/upper-bounds-941-942-20261111/README.md); sixteen verified beyond-horizon rows, 5.4e-3 to 2.7e-2 below the rows they supersede (at 655, 3.3e-4 below the grid), accepted by the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-dewinter-941-942-upper-bounds.md); no licence is stated for the Kaggle starting packings (public Kaggle notebooks default to Apache 2.0), none traced per packing, and their authors are not identified per puzzle | **[de Winter issue 942 2026-11-10]**; [packet](web/de-winter-issue942-2026-11-10/README.md), MIT by `LICENSE` at the pin, retained, pin `a9486ede74cd75996f488605f27d7fce32a73b3a`; both project exact routes with both controls and the sharp controls at all 16 counts, and each row certificate’s contraction margin, and the review’s clean-room checker |
| [JoostdeWinter/square-packing, a0c4fc8](https://github.com/JoostdeWinter/square-packing/tree/a0c4fc80db67e9806026921654dce49a155ac31b/above324_refined) | Joost de Winter’s six further upper bounds at 597, 754, 864, 865, 869 and 991, reported by #942’s addendum comment 25 minutes after the commit, from the same procedure; six verified beyond-horizon rows, 1.0e-3 to 3.3e-2 below the rows they supersede, accepted by the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-dewinter-941-942-upper-bounds.md) | **[de Winter a0c4fc8 2026-11-10]**; [packet](web/de-winter-a0c4fc8-2026-11-10/README.md), MIT by `LICENSE` at the pin, retained, pin `a0c4fc80db67e9806026921654dce49a155ac31b`; both project exact routes with both controls and the sharp controls at all 6 counts, and the review’s clean-room checker |
| [JoostdeWinter/square-packing, 6617869](https://github.com/JoostdeWinter/square-packing/tree/6617869a3491b5872c6ecdff55db05cbee57d516/n132) | Joost de Winter’s upper bound at 132, issue #958 (first committed at `a491dad`, 6.6 minutes earlier): a pinwheel he derives from Samanyu-dev’s public 109-square packing by one cut-and-fill step, 9.63e-3 below T-174 and a new arrangement relative to it, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-de-winter-132-157-20261111/README.md) records; [T-292](../frontier/RESULTS.md), V3/C3, accepted by the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-dewinter-132-157.md) and adopted as the house that day; the README’s Kaggle caveat is that the per-puzzle leaderboard lists sides without packings | **[de Winter s132 upper bound 2026-11-11]**; [packet](web/de-winter-s132-upper-bound-2026-11-11/README.md), MIT by the `LICENSE` at the pin, retained, pin `6617869a3491b5872c6ecdff55db05cbee57d516`; both project exact routes with both controls and the sharp controls at 132, T-174’s contraction margin (`devtools.contraction_margin`), the L-step scan with both sides, and the review’s clean-room checker |
| [JoostdeWinter/square-packing, 6617869](https://github.com/JoostdeWinter/square-packing/tree/6617869a3491b5872c6ecdff55db05cbee57d516/n157) | Joost de Winter’s upper bound at 157, issue #958 (first committed at `a491dad`, 6.6 minutes earlier): a pinwheel he derives from Samanyu-dev’s public 109-square packing by two cut-and-fill steps through his 132, 6.70e-3 below the 13 × 13 grid, the first packing of 157 squares below it on record, which the [ledger of 11 November](../campaign/issue-intake/upper-bounds-de-winter-132-157-20261111/README.md) records; [T-293](../frontier/RESULTS.md), V3/C3, accepted by the [stage 4 review of 11 November](../../docs/project/reviews/review-2026-11-11-dewinter-132-157.md) and adopted as the house that day | **[de Winter s157 upper bound 2026-11-11]**; [packet](web/de-winter-s157-upper-bound-2026-11-11/README.md), MIT by the `LICENSE` at the pin, retained, pin `6617869a3491b5872c6ecdff55db05cbee57d516`; both project exact routes with both controls and the sharp controls at 157, the grid’s contraction margin, and the review’s clean-room checker |
| [JoostdeWinter/square-packing, 57de046](https://github.com/JoostdeWinter/square-packing/tree/57de0465c07f7ba94bbd1fd2a317ee3f08cfedca/method_n132_n157) | Joost de Winter’s method for his 132 and 157 (T-292, T-293), which his answers on issue #958 name: the growth step, the IPOPT model, the 900-bit Newton solver, the certificate scripts, the 250-digit solutions and binary64 and Shapely checks, and both witness files with the Witness/v2 header, a claim block and a lowercase id, the squares and sides unchanged by the Git diff; no new bound; the reproduction from Samanyu-dev’s public 109 is the author’s claim, not run here | **[de Winter method 132 157 2026-11-12]**; [packet](web/de-winter-method-132-157-2026-11-12/README.md), MIT by the `LICENSE` at the pin, retained, pin `57de0465c07f7ba94bbd1fd2a317ee3f08cfedca`; custody and `packing-witness inspect` only, no source program run |
| [JoostdeWinter/square-packing, 7b4701f](https://github.com/JoostdeWinter/square-packing/tree/7b4701f35e815301e4f467d214fab4205ded5eb1/n297) | Joost de Winter’s upper bound at 297, issue #977 (first committed at `e008214`, 10.4 minutes earlier): T-174’s layout with a double step in each staircase, taken from his 132 and 157, and the band’s lean changing direction once, 9.62e-4 below T-174 and a new arrangement relative to it, which the [ledger of 14 November](../campaign/issue-intake/upper-bounds-977-979-20261114/README.md) records; [T-299](../frontier/RESULTS.md); the README’s Kaggle note is a leaderboard side with no packing, above this one | **[de Winter s297 upper bound 2026-11-14]**; [packet](web/de-winter-s297-upper-bound-2026-11-14/README.md), MIT by the `LICENSE` at the pin, retained, pin `7b4701f35e815301e4f467d214fab4205ded5eb1`; both project exact routes with both controls and the sharp controls at 297, T-174’s contraction margin (`devtools.contraction_margin`), the identity against T-174 and the L-step scan |
| [JoostdeWinter/square-packing, c70defa](https://github.com/JoostdeWinter/square-packing/tree/c70defaf39af47db220d1e7c2922590637ffb664/above324_from_n297) | Joost de Winter’s upper bounds beyond the corpus at 332 and 409, issue #979: his 297 of #977 with a border at its side plus 1 and an L-border and ten corner squares at its side plus 3, walked by the [ledger of 14 November](../campaign/issue-intake/upper-bounds-977-979-20261114/README.md); two beyond-horizon rows, each 9.62e-4 below the row it supersedes and below Göbel’s construction | **[de Winter issue 979 2026-11-14]**; [packet](web/de-winter-issue979-2026-11-14/README.md), MIT by the `LICENSE` at the pin, retained, pin `c70defaf39af47db220d1e7c2922590637ffb664`; both project exact routes with both controls and the sharp controls at both counts, and each superseded row certificate’s contraction margin (`devtools.contraction_margin`) |
| [franciscouzo/square-packing, 4e4c8ce](https://github.com/franciscouzo/square-packing/tree/4e4c8ce23cb5e87f033021687010992c40575480/certificates/best) | Francisco Couzo’s index of 15 October for every count below 1024, which no issue reports: 253 certificates beyond the corpus are dated beyond-horizon rows recorded in report order by the [history walk of 22 October](../campaign/issue-intake/upper-bounds-couzo-history-20261022/README.md), 91 current and 162 superseded on entry; 89 more of its publications wait on a decision (Göbel’s constructions, deletion bounds, re-certifications below the print) | **[Couzo index 2026-10-15]**; [15 October packet](web/couzo-index-2026-10-15/README.md), the 253 certificates retained as factual data at `4e4c8ce23cb5e87f033021687010992c40575480`, the manifest and indexes pinned by digest; decided by the filtered two-route exact replay with six controls each (`devtools.beyond_horizon_replay`) |
| [franciscouzo/square-packing, 5a299b4](https://github.com/franciscouzo/square-packing/tree/5a299b4708ab1ae4870d0fc1ab155738144f6ab8/certificates) | Francisco Couzo’s reconciliation through n = 10000, committed 20 October and public from the push of 21 October after #715, which no issue reports: 20 root certificates at or below 1024 are dated beyond-horizon rows recorded by the [history walk of 22 October](../campaign/issue-intake/upper-bounds-couzo-history-20261022/README.md), 9 current; its re-certifications below the 12-place print restate the reports they beat (think-fwa9, answered 23 October 2026), and its bounds above 1024 wait on the owner (D1) | **[Couzo reconcile 2026-10-20]**; [20 October packet](web/couzo-reconcile-2026-10-20/README.md), the 20 certificates retained as factual data at `5a299b4708ab1ae4870d0fc1ab155738144f6ab8`, the held re-certifications and indexes pinned by digest |
| [franciscouzo/square-packing, f311f08](https://github.com/franciscouzo/square-packing/tree/f311f08901c24b2a6c5f720710a45adec23e926a/certificates) | Francisco Couzo’s certificates of 11 October at 340, 378, 379 and 380, the parent of #506’s pin, which no issue reports: dated beyond-horizon rows recorded by the [history walk of 22 October](../campaign/issue-intake/upper-bounds-couzo-history-20261022/README.md), 340 current | **[Couzo extended certificates 2026-10-11]**; [11 October packet](web/couzo-extended-certificates-2026-10-11/README.md), retained as factual data |
| [franciscouzo/square-packing, a7067d7](https://github.com/franciscouzo/square-packing/tree/a7067d7b92b1e0208499b26d93e898648f0e8667/certificates) | Francisco Couzo’s intermediate certificate at 344 of 12 October, which no issue reports: a dated beyond-horizon row recorded by the [history walk of 22 October](../campaign/issue-intake/upper-bounds-couzo-history-20261022/README.md), superseded on entry | **[Couzo updates 2026-10-12]**; [12 October packet](web/couzo-updates-2026-10-12/README.md), retained as factual data |
| [franciscouzo/square-packing, 93570ef](https://github.com/franciscouzo/square-packing/tree/93570ef79474fd8c35d1293addf095f9eee6a658/certificates) | Francisco Couzo’s intermediate certificates at 344 and 378 of 12 October, which no issue reports: dated beyond-horizon rows recorded by the [history walk of 22 October](../campaign/issue-intake/upper-bounds-couzo-history-20261022/README.md), superseded on entry | **[Couzo retained certificates 2026-10-12]**; [12 October packet](web/couzo-retained-certificates-2026-10-12/README.md), retained as factual data |
| [evand/square-packing, f7a2325](https://github.com/evand/square-packing/tree/f7a2325df1e396f46ee373c6d00a880795b749b7/search/packer/candidates) | Evan Daniel’s Hunt 3 certificate at 343 from the hunt’s first hour, 10 October, which no issue reports: a dated beyond-horizon row recorded by the [history walk of 22 October](../campaign/issue-intake/upper-bounds-couzo-history-20261022/README.md), superseded on entry by his Hunt 3 row of the same day | **[Daniel Hunt 3 first hour 2026-10-10]**; [10 October packet](web/evand-hunt3-first-hour-2026-10-10/README.md), MIT-licensed certificate retained |
| [TheSnakeFang/squarepack-certs, bef5c42](https://github.com/TheSnakeFang/squarepack-certs/tree/bef5c42d58257fe38ed010a5d1ff9b8fc608df57/composites) | Kevin Fang’s composite certificates at 703 and 994 of 12 October, which no issue reports: dated beyond-horizon rows recorded by the [history walk of 22 October](../campaign/issue-intake/upper-bounds-couzo-history-20261022/README.md), superseded on entry; the table’s recipe bounds with no certificate file wait on the owner’s D2 | **[Fang composites 2026-10-12]**; [12 October packet](web/fang-composites-2026-10-12/README.md), the two composites retained as factual data, the table pinned by digest |
| [Kevin Fang’s note, DOI 10.5281/zenodo.23463481](https://doi.org/10.5281/zenodo.23463481) | Kevin Fang’s note *Packing n² − n + 1 unit squares in a square of side less than n, for every n ≥ 15*, draft v0.9 of 18 October 2026, issue #603: the proof of Theorems 1 and 2 (T-163), a published proof whose statements equal the register’s; its 18 finite pieces rest on the bundle’s exact certificates | **[Fang excess note 2026-10-19]**; [19 October packet](web/fang-excess-note-2026-10-19/README.md), the PDF and LaTeX source under CC BY 4.0 with the Zenodo receipt, and the same text in Markdown from `TheSnakeFang/squarepack-certs` at `9ffba0f3a84b38f0c92790c1d3089f979ef53f0b` |
| [Kevin Fang’s Theorem A, DOI 10.5281/zenodo.23624565](https://doi.org/10.5281/zenodo.23624565) | Kevin Fang’s note *Packing k² − ⌈√(32k)⌉ − 1 unit squares in a square of side less than k*, v0.2 of 24 October 2026 (v0.1: 10.5281/zenodo.23624412), issue #797: $c^*(k) < 4\sqrt{2k} + 1$ for every $k \ge 6$, an independent second proof of a bound of the strength Evan Daniel proved first; code, 36 certificates and the note in `theorem-a/` of `TheSnakeFang/squarepack-certs` | **[Fang Theorem A 2026-10-24]**; [24 October packet](web/fang-theorem-a-2026-10-24/README.md), pin `db1ed6220731fce432fa3b1ef3b994b5ab6c3663`, the code MIT, the certificates CC0 1.0 and the note CC BY 4.0, with both Zenodo records |
| [Mohsen Karimi’s two-strip records, DOI 10.5281/zenodo.23624433](https://doi.org/10.5281/zenodo.23624433) | Mohsen Karimi’s upper bounds of issue #799: 683 at n = 1184 to 3775 in V1.0 of 24 October 2026, and 2,824 at 1184 to 9944 in version 2 ([10.5281/zenodo.23628190](https://doi.org/10.5281/zenodo.23628190)), which restates 682 of them, refines 2459 and adds 2,141 above 3775. Each row of `records.csv` states an exact side below ⌈√n⌉ and the parameters of a two-strip L-packing (Ryu’s Theorem 1.3 shape with the two strips chosen independently), with no certificate file. The maintained `devtools.two_strip_checker` decides every row of both versions from its parameters, and the certificates it writes out at five counts pass both exact routes. No row is recorded until the walk above 1024 (think-llit); the author’s preprint (10.5281/zenodo.23627827 and 23633300) takes no row | **[Karimi issue 799 2026-10-24]**; [24 October packet](web/karimi-two-strip-2026-10-24/README.md): version 1’s three archive members and issue text and version 2’s rows and README, under the records’ CC BY 4.0 (each deposit’s README: data CC BY 4.0, code MIT), with the Zenodo captures; the preprint pinned by digest only |
| [TheSnakeFang/squarepack-lean, 947bdae](https://github.com/TheSnakeFang/squarepack-lean/tree/947bdaec40ead1105cfb00c2968e2484b7d1b40b) | Kevin Fang’s Lean 4 proof of his Theorem 1, with its side $n - 1/10000$ form, and of the larger of the two single-step bounds of his Theorem 2 (T-163), over Evan Daniel’s `Spec.lean`; the mixed-step Theorem 2 is not stated; reported, not built here | **[Fang excess Lean 2026-10-18]**; [18 October packet](web/fang-excess-lean-2026-10-18/README.md), MIT-licensed pin `947bdaec40ead1105cfb00c2968e2484b7d1b40b`, the whole tree but the generator and files retained elsewhere |
| [Queuingtheorydotcom/11SquaresOptimal](https://github.com/Queuingtheorydotcom/11SquaresOptimal) | **Priority proof review:** claimed global optimality of Trump’s eleven-square packing; distinct from the `s(11) > 31/8` bound and Hosono’s row checks | **[Ahmed n11 optimality 2026]**, T-060; [29 September intake](web/n11-optimality-2026-09-29/README.md); pinned `f9e0de713a0949d1bc6a0fa6b59d96edf6c3d65c`; [GPT-6 Pro’s review evidence of 3 October](web/n11-optimality-gpt6-pro-review-2026-10-03/README.md) |
| [Queuingtheorydotcom/11SquaresFormalized](https://github.com/Queuingtheorydotcom/11SquaresFormalized) | The Lean 4 formalization of `T-060`’s proof, `ElevenSquare.optimality`, announced on 6 October 2026: the source reports a full verification run and axiom audit, private and resumed from earlier receipts, trusting Lean’s compiler for 13,308 `native_decide` axioms | **[Ahmed 11SquaresFormalized 2026]**, T-060; [6 October packet](web/queuingtheorydotcom-n11-lean-2026-10-06/README.md), pinned `cdc746ed907d258057c283aeb6d077cb2c27e349`; [statement audit](../../docs/project/reviews/review-2026-10-06-n11-lean-formalization-statement-audit.md) |
| [wand125/square-packing-tools](https://github.com/wand125/square-packing-tools) | MIT-licensed drivers for moving rectangle-density certificates in `n` and `L`, performance variants around Tokoharu’s solver, and the exact `general_pose_tree` checker | **[wand125 tools 2026]**; [29 September packet](web/wand125-tools-2026-09-29/README.md) |
| [wand125/square-packing-bounds](https://github.com/wand125/square-packing-bounds) | Point, rectangle-density and mixed certificate releases | **[wand125 point bounds 2026]**, **[wand125 rectangle bounds 2026-09-28]**, **[wand125 point and mixed bounds 2026-09-28]**, **[wand125 rectangle bounds 2026-10-01]**, **[wand125 exact covers 2026-10-01]**, **[wand125 mixed bounds 2026-10-01]**, **[wand125 mixed bounds 2026-10-02]**, **[wand125 mixed bounds n76 2026-10-02]**, **[wand125 point n61 2026-09-30]**, **[wand125 linear certificates 2026-10-02]**, **[wand125 mixed bounds afternoon 2026-10-02]**, **[wand125 linear n82 2026-10-02]**, **[wand125 rectangle bounds 2026-10-02]**, **[wand125 mixed bounds 2026-10-03]**, **[wand125 mixed bounds 2026-10-04]**, **[wand125 mixed bounds evening 2026-10-04]**, **[wand125 record updates 2026-10-04]**, **[wand125 mixed bounds 2026-10-05]**, **[wand125 mixed bounds finer net 2026-10-05]** and **[wand125 mixed bounds finer net 2026-10-06]** |
| [wand125/valid7-independent-check](https://github.com/wand125/valid7-independent-check) | A separately written exact-rational checker of Daniel’s Valid7, the finite premise of `s(k² − 3) = k`, and from 6 October of his ValidTilt9, the finite premise of `s(k² − 4) = k` | **[wand125 valid7 independent check 2026-10-02]**, **[wand125 valid7 independent check 2026-10-03]** and **[wand125 valid7 independent check 2026-10-06]**; [2 October packet](web/wand125-valid7-independent-check-2026-10-02/README.md), [3 October packet](web/wand125-valid7-independent-check-2026-10-03/README.md), [6 October packet](web/wand125-valid7-independent-check-2026-10-06/README.md) |
| [tokoharu/square-packing-density-bounds](https://github.com/tokoharu/square-packing-density-bounds) | Rectangle-density solver and the interval verifier used to accept its certificates | **[Tokoharu density 2026]**; [22 September packet](web/external-square-certificates-2026-09-22/README.md) |
| [evand/square-packing](https://github.com/evand/square-packing) | Weighted point, segment and area covers, exact and interval verifiers, and Lean reductions | **[evand square-packing 2026-10-01]**, **[evand square-packing 2026-10-02]**, **[evand square-packing 2026-10-03]**, **[evand square-packing 2026-10-04]**, **[evand exact optima 2026-10-05]** and, for its site, **[evand square packing atlas 2026-10-04]**; [1 October selective packet](web/evand-square-packing-2026-10-01/README.md), [2 October selective packet](web/evand-square-packing-2026-10-02/README.md), [3 October `k2m4` packet](web/evand-square-packing-2026-10-03/README.md), [4 October site packet](web/evand-square-packing-2026-10-04/README.md), [5 October exact-optima packet](web/evand-square-packing-2026-10-05/README.md), [the `zmx2` source of its `s(32)` run without the D4 fold](web/evand-zmx2-sym-atoms-2026-09-30/README.md), [source audit](../../docs/project/reviews/review-2026-10-01-evand-source-coverage.md) [mathematical review](../../docs/project/reviews/review-2026-10-01-evand-mathematical-transfer.md) and [site review](../../docs/project/reviews/review-2026-10-05-evand-square-packing-atlas.md) |
| [squarepacker/s12-lower-bound](https://github.com/squarepacker/s12-lower-bound) | Ryu Sungjoon’s `s(12) ≥ 31360/7901` (v1.0): Evan Daniel’s `s(12)` certificate with every coordinate and the side multiplied by `7902/7901`, Daniel’s verifier and the author’s own checker at the angle net `N = 24000`, archived as Zenodo [10.5281/zenodo.23106582](https://doi.org/10.5281/zenodo.23106582) and reported on jlevy/squares#309; and his `s(12) ≥ 7943/2000` (v1.1): Daniel’s points dilated and re-weighted, checked by both at `N = 96000`, with a write-up, archived as Zenodo [10.5281/zenodo.23157015](https://doi.org/10.5281/zenodo.23157015) and reported on jlevy/squares#363 | **[squarepacker s12 2026]**; [2 October packet](web/squarepacker-s12-lower-bound-2026-10-02/README.md), pinned `8c53049025b94bb589ed25a90203f0a34c2945e4`, with the replays and controls here; **[squarepacker s12 2026-10-05]**; [5 October packet](web/squarepacker-s12-lower-bound-2026-10-05/README.md), pinned `7a96bec36bc6811c3715ef581598f22ff9b7ba3a` |
| [unnir/s12-lower-bound-3.9716](https://github.com/unnir/s12-lower-bound-3.9716) | unnir’s (Numaro) `s(12) ≥ 9929/2500`: a new 4,996-point weighted cover in Daniel’s format, with Daniel’s verifier and Ryu Sungjoon’s `indep_scan.cpp` vendored and run by the producer at the angle net `N = 96000`; issue #924 | **[unnir s12 2026-11-08]**; [8 November packet](web/unnir-s12-lower-bound-2026-11-08/README.md), pinned `064c2955670765321aaf1c0a2d5c778949daab6b`, with the exact audit, the replays, the controls and the stage 4 review’s programs here; MIT |
| [squarepacker/k2-minus-c](https://github.com/squarepacker/k2-minus-c) | Sungjoon Ryu’s preprint `k² − M(k) ≥ 0.033 log k` for closed packings of `[0,k]²`, so `s(k² − c) = k` for every fixed `c` and all large `k`, with the ball-arithmetic certificate of its Lemma 4.10; archived as Zenodo [10.5281/zenodo.23165736](https://doi.org/10.5281/zenodo.23165736), reported on jlevy/squares#368 | **[squarepacker k2-minus-c 2026]**; [5 October packet](web/squarepacker-k2-minus-c-2026-10-05/README.md), pinned `25f645e8fcadb3c2768f4da42d80e977fb1a508d`, with the replay here and the three Zenodo records, the `v1.0` preprint PDF among them |
| [squarepacker/k2-minus-c v1.2](https://github.com/squarepacker/k2-minus-c/tree/e16a5cfa7eed489ea8d84b500e590bf6855a5f2f) | Ryu’s revised closed-packing deficiency constants; issue #368, DOI 10.5281/zenodo.23194031 | **[squarepacker k2-minus-c v1.2 2026]**; [version 1.2 packet](web/squarepacker-k2-minus-c-v12-2026-10-06/README.md), all 78 source files bound; arithmetic reviewed, independent labelling remains open |
| [squarepacker/k2-minus-c-quarter](https://github.com/squarepacker/k2-minus-c-quarter) | Ryu’s reported quarter-power deficiency theorem, with its separate analytic variant; issue #414, DOI 10.5281/zenodo.23211207 | **[squarepacker quarter-power 2026]**; [7 October packet](web/squarepacker-k2-minus-c-quarter-2026-10-07/README.md), pinned `abbedcf4bba2e4053f0278e669d84966a89c8b73`; scoped proof review and conditional interval arithmetic retained; the [strongest-tier review of 2 November](../../docs/project/reviews/review-2026-11-02-ryu-quarter-cube-strongest-tier.md) accepts the chain conditionally, with its programs and receipts kept in the packet’s [`review/quarter-cube-strongest-tier-2026-11-02/`](web/squarepacker-k2-minus-c-quarter-2026-10-07/review/quarter-cube-strongest-tier-2026-11-02/README.md); independent box labelling remains open |
| [squarepacker/k2-minus-c-cube-root](https://github.com/squarepacker/k2-minus-c-cube-root) | Ryu’s reported cube-root deficiency theorem and intermediate square-root regimes; issue #414, DOI 10.5281/zenodo.23212059 | **[squarepacker cube-root 2026]**; [7 October packet](web/squarepacker-k2-minus-c-cube-root-2026-10-07/README.md), pinned `15045f9c6b74bd52f60394b9be593ebe4fb3debc`; scoped proof review and conditional interval arithmetic retained; the [strongest-tier review of 2 November](../../docs/project/reviews/review-2026-11-02-ryu-quarter-cube-strongest-tier.md) accepts the argument conditionally, with its programs kept in the quarter-power packet; independent box labelling remains open |
| [squarepacker/k2-minus-c-upper](https://github.com/squarepacker/k2-minus-c-upper) | Ryu’s reported upper bounds on the deficiency c*(k) just below integer sides: 8⌈√(k−4)⌉ − 1 (k ≥ 6), 20.668 k^{2/5} + 0.623 (k ≥ 1.6·10⁷), O(k^{3/8}) (v1.0 from 4·10²⁶; v1.1 twelve tiers from 2.48·10¹²) and five certified values c*(10⁵) ≤ 1583 to c*(10⁸) ≤ 24790; issues #471 and #486, DOIs 10.5281/zenodo.23256655 and 10.5281/zenodo.23278927 | **[squarepacker k2-minus-c-upper 2026]**; [9 October packet](web/squarepacker-k2-minus-c-upper-2026-10-09/README.md), pinned `700668795e6b95f0bf2a2c6de104adaf3a3ebce0`, two certificates pinned by digest, to be hosted once the owner publishes their release; **[squarepacker k2-minus-c-upper v1.1 2026]**; [10 October packet](web/squarepacker-k2-minus-c-upper-v11-2026-10-10/README.md), pinned `5742311db220b4bd8e825167aeae689a1bd65ce9`; source replays and independent checks in both; [review](../../docs/project/reviews/review-2026-10-10-squarepacker-k2-minus-c-upper.md) |
| [Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing) | Hakan Karakuş’s Lean 4 formalizations and manuscripts for two asymptotic lower bounds: $W(k + \tfrac{1}{2}) = \Omega(k^{3/5})$ (`halfInteger_three_fifths`, every $k \in \mathbb{N}$) and $c^*(k) = \Omega(k^{3/8})$ (`cStar_three_eighths`), with three companion theorems (`uniformWaste_three_fifths`, `minimumWaste_fixed_fraction_three_fifths`, `tendsto_minimumWaste_left_cStar`); issue #1117 | **[Karakuş half-integer and deficiency 2026]**; [29 November packet](web/karakus-asymptotic-lean-2026-11-29/README.md), pinned `258736fca644fadeb8b562fccb0b3fea76d844e6` (Apache-2.0 Lean source and scripts, CC BY 4.0 manuscripts; 112 of 114 files retained, 2 decorative README GIFs pinned by SHA-256; `receipts/lean-closure.json`, 93 modules, 0 escape tokens); [stage 4 review](../../docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md) and [review receipts](web/karakus-1117-review-2026-12-02/README.md) (Lean 4.36.0 / Mathlib `fc4f59e5` build, 3 standard axioms, independent packing bridge, 4 refused controls) |
| [ArabesE/unit-square-packing-palomar](https://github.com/ArabesE/unit-square-packing-palomar) | Huilong Bian’s (`ArabesE`, ORCID `0009-0004-9227-8954`) Palomar-registered Lean 4.35 formalization (`PALOMAR-2026-11-29-000043` v1, Hexagon `2611.01326v1`; AI-generated with Codex GPT-6.2 Astra, no human author claimed on Hexagon) proving $W(L) \ge c_\delta L^{5/9}$ for bounded-away-from-integer sides (`unrestricted_five_ninths`, `least_waste_lower_bound`, `half_integer_divergence`); issue #1143 | **[Bian five-ninths Lean 2026]**; [29 November packet](web/arabese-five-ninths-lean-2026-11-29/README.md), pinned `67a53665dd04ffe0e9756e151dd235ce71fefb92` (Apache-2.0, all 101 files / 511,926 bytes retained; `receipts/lean-closure.json`, 70 `Solution` modules, 0 escape tokens; companion unlicensed `ArabesE/unit-square-packing-review@026b89d7a63d4fbf202de13a9eff4ee2aa292a98` pinned by URL and commit/tree digest only); [stage 4 audit](../../docs/project/reviews/review-2026-12-07-arabese-1143-five-ninths.md) (producer/Palomar Lean 4.35.0, Comparator, NanoDa, and `con-ron` receipts on 48,131 declarations; `V3/C1`, local Lean replay pending for `C3`) |
| [Kleddamag/11-squares-certified-bound](https://github.com/Kleddamag/11-squares-certified-bound) | The `s(11) > 31/8` certificate and its two source checkers | **[Kleddamag n11 2026]**; [retained source](web/external-square-certificates-2026-09-22/kleddamag-11/README.md) |
| [Kleddamag/17-squares-certified-bound](https://github.com/Kleddamag/17-squares-certified-bound) | The `n = 17` mixed-charge certificate line through `466001/100000` | **[Kleddamag n17 4.66001]**; [27 September packet](web/n17-kleddamag-466001-2026-09-27/README.md) |
| [Kleddamag/the-seventeenth-square-candidate](https://github.com/Kleddamag/the-seventeenth-square-candidate) | Marc Leonard Overbeck’s verification edition of a candidate proof that `s(17) = L`, Bidwell’s side | **[Overbeck n17 candidate 2026]**; [12 October packet](web/kleddamag-n17-candidate-2026-10-12/README.md) |
| [ofitzharding/sq17-lean](https://github.com/ofitzharding/sq17-lean) | Oscar Fitzharding’s Lean 4 proof that `s(17) = L`, `Sq17.square17_optimality`, announced on 13 October 2026: the source reports a clean rebuild of the theorem’s 4,951-module import closure, trusting Lean’s compiler for 13,343 `native_decide` facts | **[Fitzharding n17 Lean 2026]**; [13 October packet](web/fitzharding-n17-lean-2026-10-13/README.md), pinned `e6ee548090dc1dbf938ecf8590481de837a6a454` |
| [ofitzharding/sq19](https://github.com/ofitzharding/sq19) | Oscar Fitzharding’s Lean 4 proof that `s(19) = 3 + 4√2/3`, `Sq19.square19_optimality`, announced on 16 October 2026: the source reports a kernel replay of the theorem’s 13,143-module import closure, trusting Lean’s compiler for 4,320 `native_decide` facts | **[Fitzharding n19 Lean 2026]**; [16 October packet](web/fitzharding-n19-lean-2026-10-16/README.md), pinned `34fb2b7bc39465db368c45cb48d4db58829d3051` |
| [bengreff/s76-certificate](https://github.com/bengreff/s76-certificate) | Benjamin Greff’s mixed cover for `s(76) = 9`, decided by Evan Daniel’s `zmx2` and `zm_mixed.py`; issue #594 | **[bengreff s76 certificate 2026-10-14]**; [14 October packet](web/bengreff-s76-certificate-2026-10-14/README.md), pinned `1cb924fa2fb7e8e30d8ddeb9b5e0dfcfae4f9f1f` |
| [bengreff/s95-certificate](https://github.com/bengreff/s95-certificate) | Benjamin Greff’s mixed cover for `s(95) = 10`, decided by Evan Daniel’s `zmx2` and `zm_mixed.py`; issue #610 | **[bengreff s95 certificate 2026-10-15]**; [15 October packet](web/bengreff-s95-certificate-2026-10-15/README.md), pinned `dd7297d06adc664268c65005369b895e4ded7547` |
| [moh63-dev/s44-equals-7](https://github.com/moh63-dev/s44-equals-7) | Mohsen Khalili and Sara Gharabaghi’s closed mixed cover for `s(44) = 7`, decided by Evan Daniel’s `zmx2`; issue #842 | **[Khalili Gharabaghi s44 cover 2026-10-29]**; [29 October packet](web/moh63-dev-s44-equals-7-2026-10-29/README.md), pinned `b5b1bc9d7354a8f62efcb6b7abeb30d1eb576aaf` |
| [moh63-dev/k2m5-family](https://github.com/moh63-dev/k2m5-family) | Mohsen Khalili and Sara Gharabaghi’s `s(k² − 5) = k` for every `k ≥ 7`: one family of measures for `k ≥ 10`, reduced to an 11 × 11 board decided by Evan Daniel’s `zmx2` and `qx2_zm.py` and the authors’ Tight-Tile checker, with a Lean reduction; the paper archived as Zenodo [10.5281/zenodo.24237740](https://doi.org/10.5281/zenodo.24237740) and release v1.1 as Zenodo [10.5281/zenodo.24237941](https://doi.org/10.5281/zenodo.24237941); issue #973 | **[Khalili Gharabaghi k2m5 family 2026-11-13]**; [13 November packet](web/moh63-dev-k2m5-family-2026-11-13/README.md), pinned `2c0b1b9979bcb67d92eb215366dc5ee19286c1d8`, with the import lane’s replay receipts; `tight_tile/cov.tar.xz` pinned by digest; MIT; and **[evand square-packing 2026-10-24]**, the [checker files at `659ee62`](web/evand-square-packing-2026-10-24/README.md) it pins |
| [kenaznia-doga/s94-lower-bound](https://github.com/kenaznia-doga/s94-lower-bound) | Doğa Özden’s `s(94) ≥ 1993/200`, Hosono’s `mixed_n94_L995` measure dilated onto a 600-direction declared net and decided by this repository’s `sqverify-fast`; issue #890 | **[Özden s94 dilation 2026-11-03]**; [3 November packet](web/ozden-s94-lower-bound-2026-11-03/README.md), pinned `9d76ad5549e99e952c899462b36d2bd765517969`; CC BY 4.0 data and MIT code by the `LICENSE.md` of `484ad20f`, retained |
| [kenaznia-doga/s94-lower-bound-9972](https://github.com/kenaznia-doga/s94-lower-bound-9972) | Doğa Özden’s `s(94) ≥ 2493/250`, Hosono’s `mixed_n94_L995` measure dilated onto a 4,972-direction declared net, with the lab’s receipts of this repository’s `sqverify-fast` at every direction; issue #910 | **[Özden s94 lower bound 2026-11-05]**; [5 November packet](web/ozden-s94-lower-bound-9972-2026-11-05/README.md), pinned `7d21f9bdf707102dd4ebf47e52f81b502a01004d`; CC BY 4.0 data and MIT code by its `LICENSE.md` |
| [Guzhou0806/n17-square-packing](https://github.com/Guzhou0806/n17-square-packing) | Parent-angle and mixed-charge certificates for `n = 17`, including R068 and R071 | **[Guzhou0806 n17 R068]**; [28 September packet](web/n17-guzhou-r068-2026-09-28/README.md); **[Guzhou0806 n17 R071]**; [30 September packet](web/n17-guzhou-r071-2026-09-30/README.md), pinned `8c11f6962506940c5de67a9fa73b3d1e2e151196` |
| [Guzhou0806/n40-square-packing](https://github.com/Guzhou0806/n40-square-packing) | The clipped-corner transfer `s(40) > 335427/50000` on Hosono’s `rect_n40_L67` density, with its 401-direction nodal run and exact finite checks, and then the continuous-pose kernel `s(40) > 1340000/199529` on the same density, with its 43-slab interval cover, exact axis certificate and finite checks, and the same kernels’ `s(40) > 3359/500` on a new density of 685 rectangle orbits | **[Guzhou0806 n40 clipped corner 2026-10-10]**; [10 October packet](web/guzhou-n40-clipped-corner-2026-10-10/README.md), pinned `e5abeb4d078a5c5b35df6204dd9b93378e5a7880`; **[Guzhou0806 n40 continuous pose 2026-10-10]**; [10 October continuous-pose packet](web/guzhou-n40-continuous-pose-2026-10-10/README.md), pinned `71c97d07553d7d5ff5c5c82f0c9d1c75a150a4e3`; **[Guzhou0806 n40 new supports 2026-10-11]**; [11 October new-supports packet](web/guzhou-n40-new-supports-2026-10-11/README.md), pinned `6a65957e6c5c51cdf267917d882dab7f5b4928dd` |
| [Mira-acc/17squares](https://github.com/Mira-acc/17squares) | Exact point and weighted certificates used in the `n = 17` lineage | **[n17 weighted certificates 2026-09-20]**; [20 September packet](web/n17-weighted-certificates-2026-09-20/README.md) |
| [sam-bee/squarl](https://github.com/sam-bee/squarl) | Search-pipeline documentation and exact-rational lower-bound sources | **[Squarl n17 2026]**; [retained source](web/squarl-n17-2026/README.md) |

Since 22 August 2026 the archive has retained every public certificate that moved a
lower bound here. Some build on this project’s certificates or pipeline (Overbeck,
Guzhou0806, Mira, Hosono) or credit it second-hand (Tokoharu, and Hosono’s point-only
and mixed certificates); others are independent of it (Evan Daniel, on Burns’s and
Massaccesi’s method).
Each key’s `credit` in [`bibliography.yaml`](bibliography.yaml) names the authors and
the work they build on, “after Levy” where the source credits this project, and its
`lineage` records how the source stands to this project, as the source says; the policy
is [epistemics.md → Results by Others](../../epistemics.md#results-by-others).

| Key | What | Source | File stem (in `web/`) |
| --- | --- | --- | --- |
| **[Friedman Center]** | Packing Center record tables and diagrams | erich-friedman.github.io | `friedman-packing-center-squares` |
| **[Guzhou R038 2026]** | The pinned R038 parent-angle certificate and verifier used in the external n17 comparison | github.com/Guzhou0806/N17 | `external-square-certificates-2026-09-22/dependencies/guzhou-n17-full/certificates/R038/` |
| **[Friedman DS7 html]** | 2009 HTML edition of the DS7 survey | combinatorics.org | `friedman-ds7-survey-2009-html` |
| **[Kingbird]** | Squares-in-Squares catalogue: exact minimal polynomials, rigidity flags; captured 2026-09-30 (page dated 2026-09-24). The capture of 2026-08-22 that the UnitSquare and certified-packet intakes read is kept byte for byte under `kingbird-squares-in-squares-2026-08-22`, whose header still names the undated files it was archived as; `devtools.diff_kingbird_catalogue` compares the two count by count. Read again on 2026-10-05 by `devtools.capture_kingbird_catalogue`, with the same bytes and the same `Last-Modified`, so the retained capture stands; the pictures behind the 98 retained Kingbird witnesses were read again the same day ([receipt](web/known-best-packings/receipts/kingbird-2026-10-05-pictures.json)) | kingbird.myphotos.cc | `kingbird-squares-in-squares` |
| **[Kingbird-compared]** | Supersession history: which record fell to which method, when, `n ≤ 100`; retrieved 2026-10-05 (page dated 2026-09-24), with the capture of 2026-08-22 kept beside it | kingbird.myphotos.cc | `kingbird-squares-in-squares-compared`, `kingbird-squares-in-squares-compared-2026-08-22` |
| **[Kingbird-rigid]** | Author-maintained rigid-packing classification | kingbird.myphotos.cc | `kingbird-squares-in-squares-rigid` |
| **[Kingbird-Göbel-squares]** | The Göbel-square family in closed form, `n = 2(a+1)a + b²` at side `a + 1 + (b/2)√2`, with its rendered members: 32 picture panels over 18 distinct `n`, from 5 to 9465; retrieved 2026-09-07 | kingbird.myphotos.cc | `kingbird-squares-in-squares-gobel-squares` |
| **[Kingbird-Göbel-strips]** | The Göbel-strip family in closed form, `n = (a+1)a + 2 + b` with `b = 1 + ⌊(a−1)√2⌋`, at side `a + 1 + (1/2)√2`, with its rendered members: 152 picture panels over 58 distinct `n`, from 5 to 2135; retrieved 2026-09-07 | kingbird.myphotos.cc | `kingbird-squares-in-squares-gobel-strips` |
| **[Kingbird analytic minimization]** | Author notes on stationary equations for underdetermined packing systems | kingbird.myphotos.cc | `kingbird-squares-in-squares-analytic-minimization` |
| **[Kingbird run statistics]** | First-party simulated-annealing basin frequencies and setup-specific search costs for `n = 51, 55` | kingbird.myphotos.cc | `kingbird-run-statistics-2026/` |
| **[Kingbird-triangular-table]** | The catalogue’s triangular table view of the same best known packings; retrieved 2026-10-02 (page dated 2026-09-24) | kingbird.myphotos.cc | `kingbird-squares-in-squares-triangular-table` |
| **[Kingbird-n²-n-1]** | DeVincentis’s 2014 `s(n² − n − 1)` pattern beside the packings that beat it; the page reports that Schadt’s annealing has shown the pattern not optimal for every `n > 3`; retrieved 2026-10-02 (page dated 2026-09-09) | kingbird.myphotos.cc | `kingbird-squares-in-squares-n2-n-1` |
| **[Kingbird-compared2]** | Older and alternative packings, `n = 101…196`, continuing **[Kingbird-compared]**; retrieved 2026-10-02 (page dated 2026-09-20) | kingbird.myphotos.cc | `kingbird-squares-in-squares-compared2` |
| **[Kingbird-compared3]** | Older and alternative packings, `n ≥ 197`; retrieved 2026-10-02 (page dated 2026-09-24) | kingbird.myphotos.cc | `kingbird-squares-in-squares-compared3` |
| **[Ellsworth DS7 edit]** | David Ellsworth’s edited copy of Friedman’s DS7 survey, linked from the catalogue as “David Ellsworth’s edit”; retrieved 2026-10-02 (page dated 2024-12-19); not compared with **[Friedman DS7 html]** | kingbird.myphotos.cc | `kingbird-squares-ellsworth-ds7-edit` |
| **[UnitSquare 2026]** | Results Release 1: six reported construction-only improvements and its public structured record | hmbelvedere.com | `unitsquare-release1-2026/` |
| **[Burns–Massaccesi n17]** | Exact-rational weighted lower-bound sources at 4.4811 and 4.5058, their public verifiers, and a distinct near-record topology; retained as method provenance and controls after later project bounds | sam-burns.com; gus-massa.blogspot.com | `n17-lower-bounds-2026/` |
| **[Burns n17 2026-08-06]** | Sam Burns’s 6 August 2026 blog note and retained exact-rational verifier proving `s(17) >= 44811/10000 = 4.4811` (268 atoms), retained in `n17-lower-bounds-2026/` | sam-burns.com | `n17-lower-bounds-2026/` |
| **[Brandwijk n17 capsule]** | Exact 16-point certificate capsule for `s(17) > 89/20`, offline checker, metadata, local audit, and later supersession context | zenodo.org | `literature-refresh-2026-09-05/` |
| **[Burns n17 addendum 2026-09-07]** | The rest of Burns’s series: the introduction post, the near-record arrangement’s coordinates file and five figures, the two post images, a replay receipt for the retained `4.4811` verifier, and a Squarl repository pointer; extends `[Burns–Massaccesi n17]` without editing its frozen README | sam-burns.com; github.com/sam-bee/squarl | `burns-n17-series-addendum-2026-09-07/` |
| **[GitHub n17 certificates 2026]** | Three August 2026 GitHub certificate repositories for `s(17)` found outside the indexed corpus: Mira’s exact 16-point pose-space certificates (`4.450837`, then `4.468292` with triangle-piercing leaves), Fort’s `4.456575` on the same architecture, and anabologyco-maker’s weighted-measure candidate `9141/2000 = 4.5705` with an exact orientation partition and a Lean layer; retained with their checkers, replay scripts and receipts | github.com | `n17-github-certificates-2026/` |
| **[n17 weighted certificates 2026-09-20]** | Two September 2026 GitHub repositories claiming weighted lower bounds on `s(17)` above this repository’s verified `459/100`, both descended from `T-019`: Mira’s 1620-atom certificate for `s(17) > 4.613028635886`, published hours after the 7 September check that produced `[GitHub n17 certificates 2026]`, and Guzhou0806’s R012 parent-angle catalogue for `s(17) >= 461300/99999` over Mira’s measure, with its earlier 197-direction M19 milestone; retained with their checkers, first-party replay instruments and receipts | github.com | `n17-weighted-certificates-2026-09-20/` |
| **[Kleddamag n17 certified bound]** | Overbeck’s `v1.0.0` release claiming `s(17) > 461300/99853 = 4.61979109…` by a weighted-covering certificate with two-of-three threshold atoms over 7,853 exact angle intervals; the full release tree byte-identical with its `NOTICES/` and `LICENSE`, plus the pinned R038 checker input and its reconstruction so a replay needs no network. Replayed here in 16 min 41 s to a byte-identical `RESULT.json`; reviewed at `V4`/`C3` with `C4` blocked on method independence, and no bound moved | github.com/Kleddamag | `n17-kleddamag-certified-bound-2026-09-21/` |
| **[Guzhou0806 n17 R052]** | Guzhou0806 / N17 project’s R052 release of 2026-09-25 claiming `s(17) > 231001/50000 = 4.62002` on Overbeck’s mixed point/threshold parent-core architecture, with 2,354 point, 514 two-of-three and 54 three-of-five orbits over 15,721 angle intervals and a counting surplus of 2 units of `10⁻¹²`; 31 files byte-identical at `3bf1095c`, the publication records of the superseded R042 (**[Guzhou0806 n17 R042]**, `115325/24963`), R043 (**[Guzhou0806 n17 R043]**, `461300/99851`) and R050 (**[Guzhou0806 n17 R050]**, `4613000/998509`), none of them replayed, and receipts for four passing source replays and the native route’s coverage refusal. Verified at `V4`/`C3`; `C4` needs a method-distinct coverage decision | github.com/Guzhou0806 | `n17-guzhou-r052-2026-09-25/` |
| **[Kleddamag n17 4.640020]** | Overbeck, building on Squares Project (Joshua Levy), Mira and Guzhou0806: the `v1.1.0` release of 2026-09-26 claiming `s(17) > 232001/50000 = 4.640020` by a weighted-covering certificate over 2,048 exact angle intervals whose 546 charge orbits add weighted thresholds and pairwise-intersecting winning-subset rules to point and `k`-of-`m` threshold charges, with a counting surplus of 5,629 units of `10⁻⁹`; the 37 files that changed or were added since `v1.0.0`, byte-identical at `13821ddf`, the other 74 being those already retained in **[Kleddamag n17 certified bound]**, plus receipts for the full two-checker replay (36 min 44 s here, every interval ledger identical to the source’s), the integrity check and the controls. Verified at `V4`/`C3`; `C4` needs a method-distinct coverage decision that can read the new feature kinds. Superseded on 2026-09-27 by **[Kleddamag n17 4.66001]** and kept as the previous verified bound | github.com/Kleddamag | `n17-kleddamag-4640020-2026-09-26/` |
| **[Kleddamag n17 4.66001]** | Overbeck, building on Squares Project (Joshua Levy), Mira and Guzhou0806: an exact weighted-certificate proof over 2,168 orientation intervals that `s(17) > 466001/100000 = 4.66001`, published on 2026-09-27 at the untagged commit `57519bb7` as `bounds/4.66001/` beside `v1.1.0`, whose two checkers it keeps byte for byte. Its 889 charge orbits, every rule of capacity one, combine two completed charge candidates, and eight of an original 2,048 intervals are split sixteen ways; counting surplus 54,340 units of `10⁻⁹`. The 33 files that changed or were added since `v1.1.0`, byte-identical, the other 103 being those already retained in **[Kleddamag n17 4.640020]** and **[Kleddamag n17 certified bound]**, plus receipts for the full two-checker replay (36 min 44 s here on one worker per checker, every interval ledger identical to the source’s), the integrity check and the controls. Verified at `V4`/`C3`; `C4` needs a method-distinct coverage decision that can read its feature kinds. Superseded on 2026-09-29 by **[Guzhou0806 n17 R068]** and kept as the previous verified bound | github.com/Kleddamag | `n17-kleddamag-466001-2026-09-27/` |
| **[Guzhou0806 n17 R068]** | Guzhou0806 / N17 project’s R068 release of 28 September 2026 at `815b1626`, continuing Overbeck’s public `4.66001` charge (Overbeck building on Squares Project (Joshua Levy), Mira and Guzhou0806) and disclosing AI assistance: `s(17) > 116511/25000 = 4.66044` from that charge’s 889 rule orbits unchanged, one zero-weight site orbit moved and one weighted four-site point orbit added, over 4,991 angle intervals, counting surplus 7,404 units of `10⁻⁹`; its publisher ran no local validation and did not observe CI. The same day’s **[Guzhou0806 n17 R067]**, `233009/50000 = 4.66018` on the unchanged charge over 2,808 intervals, is retained beside it. The 93 files that changed or were added since `6f64e4b2`, byte-identical, plus complete paired replays of both here, Guzhou0806’s own C++ checker and Overbeck’s Node BigInt checker agreeing with the published ledgers on every row (0 of 4 × 4,991 and 4 × 2,808 differing), and a structural comparison with `4.66001`. One event-cell method, so `V4`/`C3` | github.com/Guzhou0806 | `n17-guzhou-r068-2026-09-28/` |
| **[Guzhou0806 n17 R071]** | Guzhou0806 / N17 project’s R071 release of 30 September 2026 at `8c11f696`, keeping unchanged R068’s continuation of Overbeck’s public `4.66001` charge (Overbeck building on Squares Project (Joshua Levy), Mira and Guzhou0806) and disclosing AI assistance: `s(17) > 18641771/4000000 = 4.66044275`, `11/4000000` above R068, from that charge at parent side `18452000/18641771` over 5,114 angle intervals, counting surplus 7,404 units of `10⁻⁹`. Its partition records are missing and a completion summary is retained; the source’s own CI replay passed and its publisher did not observe it. The previous day’s **[Guzhou0806 n17 R070]**, `46604427/10000000 = 4.6604427` over 5,107 intervals with complete four-partition ledgers, is retained beside it, with both releases’ research material that carries no bound: R070’s same-budget overlay and fixed-class obstruction and R071’s conditional joint geometry at `9321/2000`. The 45 retained of the 186 files the two commits changed or added since `815b1626`, byte-identical, the other 141 pinned by digest: 32 byte-identical to the R068 packet’s checker and notices, and 109 research files that carry no bound and that neither bound, the replay nor the audit reads; the CI run records; a pre-replay audit against R068; and the complete paired replay of R071 here on 5 October 2026, Guzhou0806’s C++ checker and Overbeck’s Node BigInt checker agreeing on every row (0 of 4 × 5,114 differing), with two mutated certificates both checkers refuse. One event-cell method, so `V3`/`C3` | github.com/Guzhou0806 | `n17-guzhou-r071-2026-09-30/` |
| **[Guzhou0806 n40 clipped corner 2026-10-10]** | Guzhou0806’s release `n40-670854-20261010` of 10 October 2026 at `e5abeb4d`, reported on jlevy/squares#485 with AI assistance disclosed: `s(40) > 335427/50000 = 6.70854`, `427/50000` above `T-068`’s `67/10` on the same density, Hosono’s `rect_n40_L67`, unchanged and pinned by digest. Every side-`9977/10000` square at each of 401 half-angle tangents of step `83/80000` captures at least `10001/10000` of the density, and a continuous-angle transfer with a clipped-corner loss bound and the density’s essential supremum carries that to every unit square; the weaker full-core bound `s(40) > 67000√6400006889/798988091` needs no peak. Twenty files retained, the density and the vendored copy of this repository’s `sqverify_fast` pinned by digest; the release ZIP’s CI receipt kept beside the tree’s local one. Replayed here on 10 October 2026: the nodal statement by `sqverify-fast` at all 401 directions, the producer’s own nodal code, and the finite steps by a first-party exact audit that shares no code with the release’s, with controls A to H; the mathematics reviewed the same day with no blocking defect | github.com/Guzhou0806 | `guzhou-n40-clipped-corner-2026-10-10/` |
| **[Guzhou0806 n40 continuous pose 2026-10-10]** | Guzhou0806’s release `n40-continuous-1340000-199529-20261010` of 10 October 2026 at `71c97d07`, reported in a follow-up comment on jlevy/squares#485 with AI assistance disclosed: `s(40) > 1340000/199529 = 6.7158157…`, `72586117/9976450000` above `T-133` on the same density, Hosono’s `rect_n40_L67`, unchanged and pinned by digest. Every side-`199529/200000` square captures at least `4999/5000`: a continuous-pose interval kernel over 43 slabs of `tan(θ/2)` in `[10^-6, 83/200]` and an exact integer certificate at side `997643/1000000` for the rest. Twenty-seven files retained, the density pinned by digest; the release ZIP’s CI receipt kept beside the tree’s local one. Replayed here on 10 October 2026: both kernels rebuilt into the CI binaries and run in full, the producer’s own code, with controls A to H; the finite steps by a first-party exact audit that shares no code with the release’s; the near-axis statement and the 401-direction necessary condition by `sqverify-fast`; the mathematics reviewed the same day with no blocking defect. `T-145` records it at V3/C3 | github.com/Guzhou0806 | `guzhou-n40-continuous-pose-2026-10-10/` |
| **[Guzhou0806 n40 new supports 2026-10-11]** | Guzhou0806’s release `n40-new-supports-6718-20261011` of 11 October 2026 at `6a65957e`, reported in a comment on jlevy/squares#485 with AI assistance disclosed: `s(40) > 3359/500 = 6.718`, `217911/99764500` above `T-145`, by the 10 October release’s two kernels, byte for byte, on a new rational density of 685 `D4` rectangle orbits, 522 rows of Hosono’s `rect_n40_L67` pool and 163 generated outside it, every weight new. Every side-`3350/3359` square captures at least `4999/5000`: the continuous-pose kernel over the same 43 slabs of `tan(θ/2)` and the exact axis certificate at side `249329659/250000000`. The release also states an exact obstruction for the full original support family at `168/25`, which bears on no bound. Thirty-four files retained, the original pool pinned by digest; the release ZIP’s CI receipt kept beside the tree’s local one. Checked here on 11 October 2026: the finite steps by a first-party exact audit that shares no code with the release’s, with controls; the axis kernel rebuilt into the CI binary and run; the near-axis statement again by `sqverify-fast`. On 12 October both kernels were rebuilt into the CI run’s binaries and replayed in full here (the axis certificate, all 43 slabs, the contract’s controls, `sqverify-fast`’s two runs and the release’s dual programs, every output equal to both receipts apart from timing), and the 12 October review found no blocking defect; registered as `T-157`, and both lower-bound lanes of `n-040.md` move to `3359/500` | github.com/Guzhou0806 | `guzhou-n40-new-supports-2026-10-11/` |
| **[wand125 rectangle bounds 2026-09-28]** | Hosono’s rectangle-density certificates at `39d8ecc` (28 September 2026), built with Tokoharu’s solver and decided by his unchanged interval verifier: 50 standing certificates from `n = 18` to `95`, 32 raised and six new (`n = 86, 88, 89, 91, 94, 95`) since the September 27 packet, whose 12 unchanged certificates and licence it reads rather than copies; the exact first-party preflight of all 50 passes, and coverage replays are recorded in each packet’s receipts as they complete | github.com/wand125 | `wand125-rectangle-certificates-2026-09-28/` |
| **[wand125 point and mixed bounds 2026-09-28]** | Hosono’s three non-rectangle certificate families at `39d8ecc` (28 September 2026): a point-only `s(45) = 7` (12,645 `D4`-invariant points, total `12666371418707823/2^48`) decided by Evan Daniel’s unmodified `zmx2`; a point-only `s(21) = 5` on Daniel’s support (4,604 weights, threshold `249987/250000`, gap `999979/125000000000`) decided by the source’s rational replay, with a Lean 4 reduction of all but the capture step; and `s(50) ≥ 37/5` from 553 rectangle orbits, checked by a research copy of Tokoharu’s `verify.cpp` at threshold one, with the superseded `147/20` and `3659/500`. No priority claimed for `s(21)` or `s(45)`. 64 files byte-identical, MIT; the 464 MB `s(21)` bundle and the three `n = 50` tarballs pinned by SHA-256. The exact audit passes; `zmx2` re-certifies `s(45)` here with the source’s box count and depth, recorded at `V4`/`C3` as a second certificate beside Daniel’s mixed cover; the complete `s(21)` and `n = 50` replays ran here on 29 September and are in the packet’s receipts, which verifies `s(50) ≥ 37/5` (and `s(51) ≥ 37/5` by its mass) and gives `s(21) = 5` a second, point-only route | github.com/wand125 | `wand125-point-and-mixed-2026-09-28/` |
| **[wand125 rectangle bounds 2026-10-01]** | Hosono’s rectangle-density certificates at `1a25a5ed` (1 October 2026), built with Tokoharu’s solver and decided by his unchanged interval verifier: the standing certificates raised or added since the September 28 packet, 34 of them requested for registration in jlevy/squares#281, with the standing certificates at `n = 59, 77, 78` that the request leaves out for exact values. The packet reads the unchanged certificates from the earlier packets; the exact first-party preflight passes, and no coverage replay of the new certificates has run | github.com/wand125 | `wand125-rectangle-certificates-2026-10-01/` |
| **[wand125 exact covers 2026-10-01]** | Hosono’s mixed covers at `1a25a5ed` for `s(59) = 8` (26,308 points and 5,240 segments, total `1474762899/25000000`) and `s(77) = 9` (28,273 points and 6,420 segments, total `43347137744028965/2^49`), in Evan Daniel’s format, built from his `s(60) = 8` cover and reported accepted by his `zmx2` and `zm_mixed.py` pinned at evand/square-packing `b91d70b6`; requested in jlevy/squares#280 and #279. The `zmx2` sweeps of both covers were replayed here on 2 October 2026, which verifies `s(59) = 8` and `s(77) = s(78) = 9`. The directories’ checksum files list run logs that are not published, and the `s(59)` exact-rational evidence is two runs whose joint coverage the published files do not decide | github.com/wand125 | `wand125-point-and-mixed-2026-10-01/` |
| **[wand125 mixed bounds 2026-10-01]** | Hosono’s mixed rectangle-measure certificates at `1a25a5ed` for `s(37) ≥ 161/25`, `s(65) ≥ 167/20`, `s(66) ≥ 421/50`, `s(90) ≥ 48/5` and `s(92) ≥ 969/100`: rectangle densities of mass `n − 1/100000` checked at coverage one by the research copy of Tokoharu’s `verify.cpp` that the `n = 50` certificate uses; requested in jlevy/squares#282. The complete replay of each here on 2 October 2026 matched the shipped run at all 201 directions, which verifies all five; the proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-point-and-mixed-2026-10-01/` |
| **[wand125 mixed bounds 2026-10-02]** | Hosono’s mixed rectangle-measure certificates at `52af997` (2 October 2026) for `s(84) ≥ 47/5` and `s(85) ≥ 471/50`, of the kind and checker of **[wand125 mixed bounds 2026-10-01]** and each above Green’s reported value at its count; requested in a comment on jlevy/squares#282. The complete replay of each here on 2 October 2026 matched the shipped run at all 201 directions, which verifies both, and `s(86)`, `s(87) ≥ 471/50` by the mass of the second; the proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-2026-10-02/` |
| **[wand125 mixed bounds n76 2026-10-02]** | Hosono’s mixed rectangle-measure certificate at `7975030` (2 October 2026) for `s(76) ≥ 447/50`, of the kind and checker of **[wand125 mixed bounds 2026-10-02]** and above the source’s rectangle certificate `357/40`; requested in a comment on jlevy/squares#282. Its complete replay here on 2 October 2026 matched the shipped run at all 201 directions, which verifies `s(76) ≥ 447/50`; the proof-bundle tarball is pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-n76-2026-10-02/` |
| **[wand125 point n61 2026-09-30]** | Hosono’s point-only cover at `f8846cec` (30 September 2026) for `s(61) = 8`: 15,193 `D4`-invariant points, total `8584985072679551 / 2^47`, whose capture condition the source checks with Daniel’s `zmx2`; requested in a comment on jlevy/squares#238. Replayed here with `zmx2` `6b7f0f79`: `VERIFIED-D4`, 6,400 roots, 800,042 boxes, no uncertified box, and two mutated covers refused | github.com/wand125 | `wand125-point-n61-2026-09-30/` |
| **[wand125 linear certificates 2026-10-02]** | Hosono’s linear certificates at `0c35d909` (2 October 2026) for `s(101) ≥ 257/25` and `s(83) ≥ 187/20`: measures of point masses, uniform segments and uniform rectangles in `D4` orbits, checked by `code/unified_linear_verify.cpp`, a certificate kind and checker this record had not registered; requested in jlevy/squares#294. The exact audit passes; the complete replay of the `n = 101` certificate here on 2 October 2026 matched the shipped run at all 201 directions, which verifies `s(101)` and, by its mass, `s(102)` to `s(105)`, and the `n = 83` certificate’s on 3 October did too; a negative control refused two mutated `n = 101` measures, the checker’s seven new files are retained, and the proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-linear-certificates-2026-10-02/` |
| **[wand125 rectangle bounds 2026-10-02]** | Hosono’s rectangle-density certificates at `b00fc70f` (2 October 2026), seven rungs raised since `1a25a5ed` in three commits and built with Tokoharu’s solver and decided by his unchanged interval verifier: `s(20) ≥ 49/10`, `s(42) ≥ 2731/400` and `s(70) ≥ 3451/400` raise the reported bounds there, and the rungs at `n = 59`, 77, 91 and 93 are below bounds held separately. Not requested; taken in with the afternoon’s requests. The exact preflight of all 53 standing certificates passes; none of the seven is replayed here yet | github.com/wand125 | `wand125-rectangle-certificates-2026-10-02/` |
| **[wand125 mixed bounds afternoon 2026-10-02]** | Hosono’s six mixed rectangle-measure certificates of the afternoon of 2 October 2026, pinned at `b00fc70f`, for `s(83) ≥ 937/100`, `s(85) ≥ 473/50`, `s(87) ≥ 237/25`, `s(91) ≥ 97/10`, `s(92) ≥ 39/4` and `s(96) ≥ 249/25`, of the kind and checker of **[wand125 mixed bounds 2026-10-02]**; requested in four comments on jlevy/squares#282. Two supersede that key’s and the 1 October key’s certificates at `n = 85` and 92, and by mass they also bound `n = 86`, 88 and 93. The complete replay of each here on 2 and 3 October 2026 matched the shipped run at all 201 directions, which verifies all six and the three counts they carry; `sqverify-fast`, this repository’s clean-room measure verifier, also decided all six at all 201 net directions on 3 October, with controls refused on 6 October, an independent second implementation. The proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-afternoon-2026-10-02/` |
| **[wand125 mixed bounds 2026-10-03]** | Hosono’s 22 mixed rectangle-measure certificates of 3 October 2026, pinned at `2aff2076`, for `s(51) ≥ 373/50`, `s(52) ≥ 151/20`, `s(55) ≥ 966/125`, `s(58) ≥ 1581/200`, `s(69) ≥ 2153/250`, `s(70) ≥ 3459/400`, `s(71) ≥ 1741/200`, `s(73) ≥ 8809/1000`, `s(74) ≥ 3547/400`, `s(75) ≥ 223/25`, `s(76) ≥ 224/25`, `s(86) ≥ 19/2`, `s(87) ≥ 191/20`, `s(88) ≥ 48/5`, `s(89) ≥ 193/20`, `s(90) ≥ 389/40`, `s(91) ≥ 39/4`, `s(92) ≥ 977/100`, `s(93) ≥ 493/50`, `s(94) ≥ 248/25`, `s(95) ≥ 249/25` and `s(96) ≥ 997/100`, of the kind and checker of **[wand125 mixed bounds afternoon 2026-10-02]**; requested in 22 comments on jlevy/squares#282. Six supersede earlier certificates of the source at `n = 76`, 87, 90, 91, 92 and 96. Exact premises and every pre-replay check pass; on 6 October 2026 `sqverify-fast`, this repository’s clean-room measure verifier, decided all 22 at all 201 net directions, which verifies them, the one at n = 96 once the control’s repair refused its mutants (think-0uia), and the source’s own checker was not run here. The later certificates of **[wand125 mixed bounds 2026-10-04]** and **[wand125 mixed bounds evening 2026-10-04]** are higher at 16 of the counts. The proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-2026-10-03/` |
| **[wand125 mixed bounds 2026-10-04]** | Hosono’s 16 mixed rectangle-measure certificates of 3 October 19:33 UTC to 4 October 07:17 UTC, pinned at `8aa6a10b`, for `s(42) ≥ 2739/400`, `s(43) ≥ 2763/400`, `s(44) ≥ 2789/400`, `s(51) ≥ 747/100`, `s(56) ≥ 3121/400`, `s(57) ≥ 3149/400`, `s(67) ≥ 339/40`, `s(69) ≥ 431/50`, `s(72) ≥ 219/25`, `s(75) ≥ 447/50`, `s(84) ≥ 3763/400`, `s(86) ≥ 9503/1000`, `s(88) ≥ 769/80`, `s(93) ≥ 247/25`, `s(94) ≥ 497/50` and `s(95) ≥ 1993/200`, of the kind and checker of **[wand125 mixed bounds 2026-10-03]**; requested in 16 comments on jlevy/squares#282. Nine supersede earlier certificates of the source at `n = 51`, 69, 75, 84, 86, 88, 93, 94 and 95. The directories carry no `completion-audit.json`, so each tarball is bound by its digest at the pin. The packet also holds the source’s answer to review findings OC-1 and OC-2 on the 3 October key: `150939e` removes those directories’ `completion-audit.json` and nothing else. Exact premises and every pre-replay check pass; on 6 October 2026 `sqverify-fast`, this repository’s clean-room measure verifier, decided all 16 at all 201 net directions, which verifies them, and the source’s own checker was not run here. At `n = 88` and 94 **[wand125 mixed bounds evening 2026-10-04]** is higher, and at `n = 67` and 84 **[wand125 mixed bounds 2026-10-05]**. The proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-2026-10-04/` |
| **[wand125 mixed bounds evening 2026-10-04]** | Hosono’s 12 mixed rectangle-measure certificates of 4 October 07:51 to 19:03 UTC, pinned at `797bdf6e`, for `s(53) ≥ 3051/400`, `s(54) ≥ 1537/200`, `s(58) ≥ 1587/200`, `s(70) ≥ 3463/400`, `s(71) ≥ 8721/1000`, `s(73) ≥ 8813/1000`, `s(76) ≥ 1793/200`, `s(87) ≥ 479/50`, `s(88) ≥ 481/50`, `s(90) ≥ 973/100`, `s(91) ≥ 781/80` and `s(94) ≥ 199/20`, of the kind and checker of **[wand125 mixed bounds 2026-10-04]**; requested in 12 comments on jlevy/squares#282. Ten supersede earlier certificates of the source, at `n = 58`, 70, 71, 73, 76, 87, 88, 90, 91 and 94; `n = 53` and 54 are its first mixed certificates there. The directories carry no `completion-audit.json`, so each tarball is bound by its digest at the pin. The packet also pins `mixed_n69_L862` and `mixed_n86_L9503`, unchanged since **[wand125 mixed bounds 2026-10-04]** retained them. Exact premises and every pre-replay check pass; on 5 and 6 October 2026 `sqverify-fast`, this repository’s clean-room measure verifier, decided all 12 at all 201 net directions, which verifies them and the five counts they carry by mass, and the source’s own checker was not run here. The proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-evening-2026-10-04/` |
| **[wand125 record updates 2026-10-04]** | Hosono’s four updates of 4 October 2026 to certificates the record holds, pinned at `797bdf6e`: the run records, an exact record checker and a complete checksum list for the `s(59) = 8` cover, a fixed D4 check and the reference run for the `s(45) = 7` cover, run logs, a replay record and a hardened `verify.sh` for the `s(77) = 9` cover, and relativized paths and a corrected lemma-code map for the `s(21) = 5` archive. No certificate changes; each is an evidence update on its entry, retained and not run here; the `s(21) = 5` bundle parts are pinned through its archive index | github.com/wand125 | `wand125-record-updates-2026-10-04/` |
| **[wand125 mixed bounds 2026-10-05]** | Hosono’s two mixed rectangle-measure certificates of 5 October 2026 at 06:06 and 06:07 UTC, pinned at `a541afbe`, for `s(67) ≥ 212/25` and `s(84) ≥ 9411/1000`, of the kind and checker of **[wand125 mixed bounds evening 2026-10-04]**; requested in two comments on jlevy/squares#282. They supersede `mixed_n67_L8475` and `mixed_n84_L94075` of **[wand125 mixed bounds 2026-10-04]**. The directories carry no `completion-audit.json`, so each tarball is bound by its digest at the pin. Exact premises and every pre-replay check pass; on 5 October 2026 `sqverify-fast`, this repository’s clean-room measure verifier, decided both at all 201 net directions, which verifies them, and the source’s own checker was not run here. The proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-2026-10-05/` |
| **[wand125 mixed bounds finer net 2026-10-05]** | Hosono’s two mixed rectangle-measure certificates added on 5 October 2026 after `a541afbe`, pinned at `43050edc`: `s(66) ≥ 843/100` (`d73ce20`, requested in a comment on jlevy/squares#282), superseding `mixed_n66_L842` of **[wand125 mixed bounds 2026-10-01]**, and `s(18) ≥ 47/10` (requested in jlevy/squares#366), the source’s first on a net its candidate declares: core `999/1000` and 416 half-angle tangents of step `1/1001`, which this repository’s `sqverify-fast` reads under its lemma N0. Same checker and driver as **[wand125 mixed bounds 2026-10-05]**. The directories carry no `completion-audit.json`, so each tarball is bound by its digest at the pin. Exact premises and every pre-replay check pass; on 6 October 2026 `sqverify-fast`, this repository’s clean-room measure verifier, decided `mixed_n66_L843` at all 201 net directions, which verifies it, and the source’s own checker ran here at 12 of its directions and not in full. The proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-finer-net-2026-10-05/` |
| **[wand125 mixed bounds finer net 2026-10-06]** | Hosono’s two mixed rectangle-measure certificates added on 6 October 2026 after `43050edc`, pinned at `65e408c9`, each on a net its candidate declares and requested in a comment on jlevy/squares#366: `s(18) ≥ 588/125` on core `1999/2000` and 832 half-angle tangents of step `1/2006`, superseding `mixed_n18_L470` of **[wand125 mixed bounds finer net 2026-10-05]**, and `s(19) ≥ 48229/10000` on that certificate’s net, superseding `rect_n19_L48175` of **[wand125 rectangle bounds 2026-10-01]**. Same checker as every earlier mixed certificate; `mixed_n18_L4704`’s driver differs from the earlier copies only in allowing more workers. The commit’s `verification/sqverify-net`, the source’s adaptation of this repository’s `sqverify_fast`, is pinned by digest and not retained. Exact premises and every pre-replay check pass; on 6 October 2026 `sqverify-fast`, this repository’s clean-room measure verifier, decided both at every direction of their declared nets, which verifies them, and the source’s own checker ran here at 10 directions of each and not in full. The proof-bundle tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-finer-net-2026-10-06/` |
| **[wand125 mixed bounds check2 2026-10-06]** | Hosono’s ten mixed rectangle-measure certificates added on 6 October 2026 after `65e408c9`, pinned at `2fad66e0`, each on a net its candidate declares, none requested here: `s(29) ≥ 581/100`, a complete proof bundle with the checker of every earlier mixed certificate, and nine check2 bundles, at `n = 18, 19, 20, 26, 27, 28, 30, 39, 41`, which ship no C++ record and are checked at the source by its copy of this repository’s `sqverify_fast` changed to read a declared net, pinned by digest and not retained. `s(18) ≥ 941/200` and `s(19) ≥ 193/40` are on 2073 half-angle tangents of step `1/5002` at core `4999/5000`, superseding **[wand125 mixed bounds finer net 2026-10-06]**. Exact premises and every bundle binding pass; on 6 October 2026 `sqverify-fast`, this repository’s clean-room measure verifier, decided all ten at every direction of their declared nets, which verifies them, independently of the producer’s checker for `s(29)` and sharing its components for the nine check2 bundles, whose own check is a copy of the same crate; the source’s C++ checker ran here at sampled nodes and not in full. The tarballs are pinned by SHA-256 and not retained | github.com/wand125 | `wand125-mixed-bounds-check2-2026-10-06/` |
| **[wand125 linear n82 2026-10-02]** | Hosono’s linear certificate for `s(82) ≥ 233/25`, pinned at `b00fc70f` (first committed at `58f153f8`, 2 October 2026): the support of **[wand125 linear certificates 2026-10-02]**’s `n = 83` measure scaled by `932/935`, with its masses solved again, checked by the same `unified_linear_verify.cpp`; above Green’s reported value at `n = 82` and not resting on Green’s argument; requested in a comment on jlevy/squares#294. The complete replay here on 3 October 2026 matched the shipped run at all 201 directions, which verifies it; the proof-bundle tarball is pinned by SHA-256 and not retained | github.com/wand125 | `wand125-linear-n82-2026-10-02/` |
| **[wand125 linear n122 2026-10-10]** | Hosono’s linear certificate for `s(122) ≥ 563/50 = 11.26`, pinned at `a9f76c38` (10 October 2026, wand125/square-packing): 502 point, 1,268 segment and 3 rectangle orbits on the net of **[wand125 linear certificates 2026-10-02]**, checked by the same `unified_linear_verify.cpp`; by its mass also `s(123)` to `s(126)`, above Green’s reported value at 122 to 125 and Nagamochi’s at 126; no issue reports it. The T-080 route’s readers accept its exact premises and all 201 inputs, and two angles replayed here returned the certificate’s records; T-144 records it at V0/C0, and a complete replay is priced at about 11 CPU-hours and waits for a budget. The 31.8 MB release asset is pinned by size and SHA-256 and not retained | github.com/wand125 | `wand125-linear-n122-2026-10-10/` |
| **[wand125 linear n145 2026-10-13]** | Hosono’s linear certificate for `s(145) ≥ 306/25 = 12.24`, pinned at `22f06b31` (13 October 2026, wand125/square-packing): 594 point, 1,541 segment and 9 rectangle orbits on the net of **[wand125 linear certificates 2026-10-02]**, checked by the same `unified_linear_verify.cpp`; by its mass also `s(146)` to `s(149)`, above Green’s reported value at 145 to 148 and Nagamochi’s at 149; no issue reports it. The T-080 route’s readers accept its exact premises and all 201 inputs, and its complete replay here, from 2 November 2026 to 4 November 2026, returned the certificate’s own record at all 201 angles and the route’s control refused both mutations, so T-179 stands at V3/C3 and the lower lanes at 145 to 149 take it (the reported lane at 149 stays T-180’s). The directory’s four MIT documents are retained, its `code/` is pinned as byte-identical to retained copies, and the 38.6 MB release asset is pinned by size and SHA-256, its candidate and certificate retained and its proof bundle pinned by digest | github.com/wand125 | `wand125-linear-n145-2026-10-13/` |
| **[wand125 closed form 2026-10-14]** | Hosono’s closed-form lower bound `s(N) ≥ a(N)` for every non-square `N ≥ 49`, pinned at `9a28a84b` (14 October 2026, wand125/square-packing; added in `eb0fd193` on 13 October): one square root on each of 34 intervals of the fractional part, from a measure of line segments whose 68 families and 136 region records the source replayed with its Rust checker `replay4d` in 4,294 CPU-hours; no issue reports it. It is above the reported lower bound at 156 counts and the verified one at 189, and it gives `s(n² − 1) = s(n² − 2) = s(n² − 3) = n` for `n ≥ 8`. The source’s structure check passed here on all 68 families, and an exact evaluation here of `a(N)` from the retained intervals agrees with the source’s own at every count to 3600; no replay of the records has run here. The 815.7 MB release is pinned by digest and not retained | github.com/wand125 | `wand125-closed-form-2026-10-14/` |
| **[wand125 cfcheck 2026-10-14]** | Hosono’s second checker of **[wand125 closed form 2026-10-14]**, cfcheck, pinned at `746e2c5a` (14 October 2026, wand125/square-packing `problems/closed-form/indep-checker`, the child of that key’s pin): a Rust checker that its README says was written from SPEC.md and the published bundles only and shares no code with `replay4d`; the source reports intervals 1 and 34 of the 34 replayed completely, 3,138,681 leaves accepted with no refusal, and jlevy/squares#600 cites it. Here no file, line, comment, local crate or arithmetic kernel is shared with the producer’s checker, and its structural overlap traces to SPEC.md, the producer’s own description of its checker’s procedures; its premise checks passed in full on both intervals and a sample of 2,909 leaves was accepted, with three re-sealed mutants refused. The two intervals carry the record’s 33 counts `m² − 1`, `m² − 2`, `m² − 3`, already proved, and none of the counts the bound raises; a complete replay of both is priced at 288 worker-hours | github.com/wand125 | `wand125-closed-form-cfcheck-2026-10-14/` |
| **[wand125 valid7 independent check 2026-10-02]** | Hosono’s separately written exact-rational checker of Valid7 at `38dd31b3` (2 October 2026), run on Daniel’s `k = 7` cover: 156,800 root boxes of the unreduced pose space, 9,640,060 leaves, none uncertified, about 626 core-hours; its read log says Daniel’s checker and lemma write-ups were not read. Requested in jlevy/squares#296. The code is retained and the release records pinned by SHA-256; its `verify.sh` record check and an audit passed here on 2 October, and the complete run was repeated here on 2 and 3 October 2026 with review finding D-1’s line guarded: all 156,800 roots `VERIFIED` in 9,808,968 leaves, none uncertified, each of the 124,975 roots the source ran under V2 with its published leaves | github.com/wand125 | `wand125-valid7-independent-check-2026-10-02/` |
| **[wand125 valid7 independent check 2026-10-03]** | The same checker at `da469ecf` (3 October 2026), fixing the three implementation findings of this repository’s 2 October method review: `tier_b2.nonneg_open` and `rf.nonneg_on` no longer accept a polynomial that vanishes at the sample (D-1, D-2), and `tier_b2` keys its line and value caches by exact text rather than Python’s `hash` (D-3); `check_record.py` gains `--seed` and `--claim tilt`. The release records are unchanged. Its `verify.sh` ran here on 5 October 2026 on the unchanged records, `RECORD OK`, and a probe of both revisions shows each finding present before and gone after | github.com/wand125 | `wand125-valid7-independent-check-2026-10-03/` |
| **[wand125 valid7 independent check 2026-10-06]** | The same checker at `c561dbb3` (6 October 2026), run on Daniel’s box-9 cover for ValidTilt9, the finite premise of `s(k² − 4) = k` for `k ≥ 8` (`T-081`): 28,350 root boxes over centres `[0, 9/2]²` and `u = tan(θ/2)` in `[0, 7/16]`, 9,537,343 leaves, none uncertified, about 766 core-hours, with `da469ec`’s checking modules and a driver extended mid-run; its read log says Daniel’s checker, lemma write-ups and k2m4 run records were not read. The code is retained and the release `records-tilt9-v1` pinned by SHA-256. Its `verify_tilt9.sh` and an audit of the records passed here on 6 October 2026, and a sample of roots re-ran with their published leaves; the full run was not repeated here | github.com/wand125 | `wand125-valid7-independent-check-2026-10-06/` |
| **[wand125 Green DS7 Theorem 9 2026-10-02]** | Hosono’s note of 2 October 2026, a gist at `9d6de784`: the sixteen points DS7’s Figure 34 calls unavoidable for Green’s `s(17) ≥ (40√2 + 19)/17` miss a closed unit square at that side, and Green’s pattern reconstructed for every `k` fails the same way for `k ≥ 4`, so the published material does not establish DS7 Theorem 9 there; not a counterexample to the bound. Requested in jlevy/squares#308. All four files retained, no licence stated; the illustrated claude.ai page it links is not retained. `devtools.check_green_ds7` confirms the failure for `k = 4…17` in exact arithmetic and finds the pattern fails at `k = 2` too, through its side margin | gist.github.com/wand125 | `wand125-green-ds7-theorem9-2026-10-02/` |
| **[ahyangyi 17squares v1.1.1]** | ahyangyi’s `17squares` `v1.1.1` at `1a320e7f`, 23 September 2026, reporting `s(17) > 184547267428061/40000000000000 ≈ 4.6136817`, below both Guzhou0806’s R038 and the verified `n = 17` bound; its author’s commit message calls it no longer frontier. Named in the `n = 17` case file for completeness and deliberately not retained or replayed | github.com/ahyangyi | not retained |
| **[evand square-packing 2026]** | Evan Daniel’s `evand/square-packing` (formerly `square-packing-12`) at `167d842c`, 26 September 2026, building on Sam Burns’s and Gustavo Massaccesi’s weighted exact-rational covering method and, per its `CREDITS.md`, produced with an AI agent under human direction: a zero-margin weighted closed cover of `[0,6]²` for `s(32) = 6` with its two exact checkers’ run records and a Lean top theorem from one computational hypothesis; angle-net certificates for `s(12) ≥ 15680/3951`, `s(21) ≥ 5000/1001` and `s(11) ≥ 3040/797`; and a case-free closed cover for Bentz’s `s(13) = 4`. 56 files byte-identical, MIT. The Rust verifier on the `s(12)` and `s(21)` certificates passes here, registered at `V4`/`C3`, and this repository’s native parent-core interval route decides the `s(12)` certificate in full, so `s(12)` is at `V4`/`C4`; `s(32) = 6` is registered at `V4`/`C4` on a complete re-sweep here of all 7,200 roots, every census matching the source’s run, beside a complete run here of the source’s `zmx2`, from **[evand square-packing 2026-09-28]**, on the same cover; the `zmcheck` sweeps and the Lean build were not replayed, and the `s(13)` cover only by `zmx2`. Its `s(21)` bound is superseded by **[evand square-packing 2026-09-28]** | github.com/evand | `evand-square-packing-2026-09-26/` |
| **[evand square-packing 2026-09-28]** | Evan Daniel’s `evand/square-packing` at `6aa82ba4`, 28 September 2026, building on Sam Burns’s and Gustavo Massaccesi’s weighted exact-rational covering method and, per its `CREDITS.md`, produced with an AI agent under human direction: mixed covers (weighted points plus uniform mass on interior grid-line segments) for `s(21) = 5` and `s(45) = 7`, each certified at margin zero by `zm_mixed.py` (exact) and `zmx2` (Rust, binary64 enclosure), with a Lean top theorem for `s(21)` from one hypothesis; the source also reports hypothesis-free Lean checks of `s(13) = 4` and `s(32) = 6`. 91 changed files byte-identical, MIT. Both fast tiers pass here, fresh `zmx2` `--d4`/`--full` censuses equal the source’s for all 66,600 roots, and a 64-root `zm_mixed.py` sample matches, so both values are registered at `V4`/`C3`; the full `zm_mixed.py` re-sweeps run separately; Lean not built (Mathlib cache unreachable) | github.com/evand | `evand-square-packing-2026-09-28/` |
| **[evand square-packing 2026-10-01]** | Evan Daniel’s repository at `08e8a5faa54c0a7b0bb1cb0134c77d3565ce40c5`: `s(60) = 8`, its `s(61) = 8` consequence, and the periodic segment-and-area family `s(k² − 3) = k` for every `k ≥ 6`. Selective pinned source packet, citation audit and mathematical review; the `s(60)` cover’s `zmx2` sweeps were replayed here on 2 October 2026, which verifies `s(60) = s(61) = 8`. The finite family premise remains computational and the Lean reduction conditional. Recovered side-4 and side-5 fractional-dual inputs are reviewed but not freshly replayed here. The `zmx2` source that made its `s(32)` run without the D4 fold, `92a4cfe8…` at `e4af291c`, is retained in `evand-zmx2-sym-atoms-2026-09-30/`, and that run was replayed here on 2 October 2026, every root’s census equal to the source’s. See the packet for retained files and omissions. | github.com/evand | `evand-square-packing-2026-10-01/` and `evand-zmx2-sym-atoms-2026-09-30/` |
| **[evand square-packing 2026-10-02]** | Evan Daniel’s repository at `7d6f46d9`, 2 October 2026: his replay of Hosono’s point-only `s(61) = 8` cover by `zeromargin.py` and `zmcheck`, with its run records; Lemma 2 of the clique family in Lean; the `dual_exact.py` fixes; and the claims audit, which restates checker independence and records a gap in Nagamochi’s Lemma 1. Selective packet, MIT; the cover and every checker its manifest names are retained here, and nothing was replayed | github.com/evand | `evand-square-packing-2026-10-02/` |
| **[evand square-packing 2026-10-03]** | Evan Daniel’s repository at `2eb15455`, 3 October 2026, the commit jlevy/squares#316 names: the `k2m4` bundle for $s(k^2 - 4) = k$ for every $k \ge 5$, with the box-9 cover and family, the `qx2_zm.py` run record over 16,200 roots, and the Lean closure of `bentz4_of_validTilt9`. MIT; the bundle’s fast `verify.sh` passed here on the retained bytes, and the full run has not been replayed | github.com/evand | `evand-square-packing-2026-10-03/` |
| **[evand square-packing 2026-10-04]** | Evan Daniel’s repository at `7ff3b211`, 4 October 2026: what it added after `2eb15455`, among it a 12,864-point cover for $s(20) > 3 + 4\sqrt{2}/3$, below this record’s verified $1959/400$, with the source’s own review of it; exact pure-cover ceilings for $n = 17$ to $20$; Lean for the LEB and CAP leaves of `ValidTilt7` and the reduction of `Valid7` to it; and a Lean bridge to chelokot’s definitions. Added on 5 October from the same commit: what earlier commits changed that no packet retained and that bears on registered entries, among it `zmx2`’s area-density run deciding `Valid7`, the source’s `k² − 3` and `k² − 4` review reports, the claims audit’s bundle READMEs, the brief of `zmx2`, and the Lean attainment theorem and specification bridges. MIT; nothing was replayed | github.com/evand | `evand-square-packing-2026-10-04/` |
| **[evand exact optima 2026-10-05]** | Evan Daniel’s repository at `13ee36e5`, 5 October 2026: an exact-contact solver run on this register’s known-best witnesses, with exact rational certificates of $s(n) \le S'$ at 321 counts. At 48 the certified side lies $3.5 \times 10^{-13}$ to $5.0 \times 10^{-11}$ below the register’s, the exact optimum of the same packing, Francisco Couzo’s at 46 counts and Joost de Winter’s at $n = 126$ and $211$ (T-098); at 77 more, $1.2 \times 10^{-16}$ to $9.8 \times 10^{-15}$ above the printed side, it lowers the verified ceiling, off the integer grid at 74 (T-101). MIT; every certificate but $n = 17$’s replayed here by the source’s two checkers and this repository’s two, the 125 the record cites retained, and the $n = 17$ certificate held | github.com/evand | `evand-square-packing-2026-10-05/` |
| **[evand square packing atlas 2026-10-04]** | Evan Daniel’s Square Packing Atlas, <https://evand.github.io/square-packing/>, as the same commit builds it: the overview, explorer, comparison, bounds, proofs, sources and `k2m4` pages, and the open-problems page <https://evand.github.io/square-packing/problems.html>, with their scripts and their floors table for $n \le 100$. The packings are David Ellsworth’s catalogue’s. The deployed site, fetched on 2026-10-05 once the egress policy allowed it, serves exactly these files: all 37 pages, scripts, data and covers the build copies are byte-identical to the commit’s. The floors table agrees with this record’s verified lower bounds at 99 of its 100 counts and at every count it marks verified; it is [reviewed](../../docs/project/reviews/review-2026-10-05-evand-square-packing-atlas.md) | evand.github.io/square-packing | `evand-square-packing-2026-10-04/` |
| **[chelokot Nagamochi counterexample 2026]** | chelokot’s note of 4 September 2026 (UTC) in `square-packing-archive`, unchanged to head `753079eb`: a square of side `1.0001` in the `4 × 4` container scoring `0.977543… < 1` under Nagamochi 2005’s Section 3 weights, against that paper’s Lemma 1, with the same Case 6 edge-incidence gap **[Karakuş 2026]** finds; CC BY 4.0, note and figure byte-identical, its checker, Lean files and the linked compensation proof of `s(n² − 2) = n` pinned by digest; the Lean development replayed at the pin for T-086 (update of 4 October 2026), not retained | github.com/chelokot | `chelokot-nagamochi-counterexample-2026-09-05/` |
| **[evand atlas explorer 2026-10-02]** | Evan Daniel’s deployed Square Packing Atlas, which colours the catalogue’s record packings by kind of packing, symmetry, free squares, year of record or wasted area and names no families; seen 2026-10-02 at 06:51 UTC (HTTP 200, `Last-Modified` 2026-10-02 00:55:33 GMT). A mutable deployment of the repository already pinned as **[evand square-packing 2026-10-01]**, so a dated reference only | evand.github.io/square-packing | not retained |
| **[Guzhou0806 n17 R052 continuation]** | Guzhou0806’s continuation of R052 at `6f64e4b2`, published 25 September 2026 (UTC), claiming `s(17) > 462003/100000 = 4.62003` from an exact `D4` site deformation of R052 and two more four-way angle splits over 15,727 rows; superseded by Overbeck’s public `232001/50000` of 26 September. Its publication record and validation record byte-identical, plus local receipts for the records, containment and new C++ full modes; no review, no bound moved | github.com/Guzhou0806 | `n17-guzhou-r052-continuation-2026-09-26/` |
| **[MacIver 2026 papers]** | Three author-hosted manuscripts: a reported `s(17), s(18) > 4.450208382…`, the center-area lemma, and center-count bounds; original PDFs, faithful extractions, source revision, upstream CI receipt, and a reading aid with verification limits | github.com/DRMacIver; drmaciver.github.io | `maciver-square-packing-2026-09-07/` |
| **[n26 current-source audit 2026]** | Current n26 catalogues, recent solver and proof projects, and an exact comparison of MinMax Arena’s reciprocal score; no smaller public upper bound found in the scoped search | primary catalogues; GitHub; minmaxarena.com | `n26-best-known-2026-09-07/` |
| **[De Winter 2026]** | Mutable author report of proposed construction improvements at `n = 68, 126, 206`; coordinates unavailable and values unreplayed | researchgate.net | `de-winter-improved-packings-2026/` |
| **[SQUISH ten packings 2026-10-07]** | Nate Chaoweeraprasit’s SQUISH rational packing certificates for ten counts, n = 108, 126, 129, 130, 154, 155, 180, 209, 238 and 303, at `07fe6dde`, committed 7 October 2026. New upper bounds independently re-verified as T-113; no optimality claim. Credits David Ellsworth’s records and tools and states human-directed Claude Opus 5.5 assistance. No licence, so derived packing facts and source metadata only | github.com/itsnaka | `squish-401-2026-10-07/` |
| **[SQUISH n153 2026-10-07]** | Nate Chaoweeraprasit’s later rational packing certificate for n = 153, attached to issue #401 comment 6031977107 on 7 October 2026. Upper bound independently re-verified as T-114 with the same credit, AI disclosure and retention policy; the attachment is pinned by digest | github.com/itsnaka | `squish-401-2026-10-07/` |
| **[SQUISH update 2026-10-07]** | Nate Chaoweeraprasit’s thirteen pinned update certificates: seven additional counts, five tighter packings and unchanged n153. Twelve improvements were independently replayed and confirmed at V3/C3 as T-115; their evidence remains retained when later reports supersede selected poses. Per-count Couzo and SQUISH seed attribution; no licence, derived facts only | github.com/itsnaka | `squish-401-update-2026-10-07/` |
| **[SQUISH second update 2026-10-07]** | Nate Chaoweeraprasit’s nine pinned new or smaller rational packing reports at e63e4e5, V0/C0; previous verified bounds retained. Ellsworth, Couzo and SQUISH seeds; human-directed Claude Opus5.5 assistance; no licence, derived facts only | github.com/itsnaka | `squish-422-second-update-2026-10-07/` |
| **[Daniel exact and local reports 2026]** | Evan Daniel’s pinned exact-form catalogue and non-strict local-minimum reports at f58a017; four new feasible-side forms and178 source configurations retained as V0/C0. Full source metadata and Lean code, without independent geometry, minimality or Lean replay | github.com/evand | `evand-exact-and-local-reports-2026-10-07/` |
| **[franciscouzo square-packing 2026-09-27]** | Francisco Couzo’s `square-packing` at `f3c5a529`, 27 September 2026: 49 packings for `n = 68…307`, each below both this project’s recorded side and the live catalogue on 29 September. No licence, so the packet keeps each packing as derived Witness/v2 facts with the upstream digests and the per-case commit history, never the files. Every packing certifies exactly over `ℚ` here at centre dilation 1 (`packing-witness promote --strategy robust-rational`, then the independent Fraction checker), the side moving by less than `2.2e-15` either way; rounded up at the printed 15 decimals it lands one unit above the printed side at 26 counts, which the record’s agreement rule accepts, and 2–3 units above at `n = 206, 259, 305`, recorded as conflicts. Registered as T-056 at `V4`/`C3`; issue #227 | github.com/franciscouzo | `franciscouzo-square-packing-2026-09-27/` |
| **[franciscouzo square-packing 2026-10-03]** | Francisco Couzo’s `square-packing` at `6042c56b`, 3 October 2026, the revision after `f3c5a529`: it lowers seven of the 49 packings, at `n = 208, 209, 228, 263, 272, 303, 306`, each below his earlier side and the catalogue captured on 30 September. Still no licence, so the packet keeps the seven as derived Witness/v2 facts with the upstream digests of all 99 files and the per-case commit history. Each certifies exactly over `ℚ` at centre dilation 1 and again by interval arithmetic on the printed pose; rounded up at 15 decimals the certificate lands one unit above the printed side at three counts and two units above at `n = 306`, recorded as a conflict. Registered as T-092 at `V3`/`C3`; no issue | github.com/franciscouzo | `franciscouzo-square-packing-2026-10-03/` |
| **[de Winter n211 2026-09-16]** | Joost de Winter’s `square-packing-211` at `702df9bb`, 16 September 2026: 211 unit squares at side `14.99796070496771500150`, the first `s(211) < 15` on the catalogue or this record, with the author’s 80-digit interval verification summary. No licence, so derived facts only. Certified exactly over `ℚ` here, the certificate `2.1e-14` inside the printed side; registered as T-057 at `V4`/`C3` | github.com/JoostdeWinter | `de-winter-square-packing-211-2026-09-16/` |
| **[de Winter n211 2026-11-18]** | Joost de Winter’s `square-packing-211` at `43e15330`, 18 November 2026: the README revision he named on jlevy/squares#1008, which changes the README alone. It names the packing’s sources, Arslanov, Mustafin and Shangitbayev (2021) for the construction and the 64-square component, and Erich Friedman’s collection and survey and David Ellsworth’s records as starting points and comparisons, and the AI assistance (GPT-6 Astra; Claude Opus and earlier GPT models). The README is retained on the submission presumption (think-zx9y follows up the licence); T-057’s credit is read from it | github.com/JoostdeWinter | `de-winter-square-packing-211-2026-11-18/` |
| **[griffcass square-packing 2026-09-23]** | Griffin Casson’s `square-packing` at `82661bc`, 23 September 2026 (UTC−6): 39 SLP-polished and annealed packings for `n = 103…307`, 50-digit checked by the author, with MIT code and CC BY 4.0 packings. The packings, summary, README, LICENSE and CITATION.cff are retained byte for byte and every other file pinned by digest. Couzo’s packings are smaller at all 39, so none holds a field here; published before Couzo’s at 36 of them by the authors’ clocks, not replayed here | github.com/griffcass | `casson-square-packing-2026-09-23/` |
| **[Ellsworth n69 2026-09-24]** | David Ellsworth’s `s(69) ≤ 8.82719465572973`, a degree-38 root, as the **[Kingbird]** capture of 2026-09-30 prints it (page dated 2026-09-24; the entry says September 2026): the packing hmbelvedere’s UnitSquare release reported in July 2026, refound with his modified version of Thomas Schadt’s annealing program from Maurizio Morandi’s `s(69)` and optimized. Registered as T-088; the witness is read from Evan Daniel’s binary64 parse of the catalogue SVG at `evand/square-packing@7ff3b21`, which the registering session could not fetch; the SVG, fetched on 2026-10-05, agrees with the parse at binary64 and dates the optimization 7 September 2026 ([receipt](web/known-best-packings/receipts/kingbird-2026-10-05-pictures.json)) | kingbird.myphotos.cc | `kingbird-squares-in-squares` |
| **[Chang n83 2026-09-24]** | Allen Chang’s `s(83) ≤ 9.63475764863108`, a degree-672 root, optimized by David Ellsworth, as the same capture prints it: an improvement of the Hajba and Cantrell packing made “with GPT-5.6 Sol and GPT-6 Astra”, whose polynomial is printed only in the SVG, as a Mathematica `Root` object read on 2026-10-05, when the comment’s dates (4 to 10 September 2026) were read too. Registered as T-089, with `n = 87`; witness as for `n = 69` | kingbird.myphotos.cc | `kingbird-squares-in-squares` |
| **[Chang n87 2026-09-24]** | Allen Chang’s `s(87) ≤ 9.83881526994826`, a degree-41 root, as the same capture prints it: an improvement and optimization of Ellsworth’s and Cantrell’s packing made “working with GPT-6 Astra, with help from ‘TheMagicAnimals’”; the SVG, read on 2026-10-05, dates it 10 September 2026, says “with GPT-5.6 Sol and/or GPT-6 Astra”, and dates Ellsworth’s reconstruction 16 September. Registered as T-089, with `n = 83`; witness as for `n = 69` | kingbird.myphotos.cc | `kingbird-squares-in-squares` |
| **[Schadt n=29 repository]** | Thomas Schadt’s `n = 29` record repository: the packing, its Python verifier, the rendered SVG, and his four-sentence methodology note | github.com/BalthasarStrauss | `schadt-s29-2025/` |
| **[Squarl n17 2026]** | Sam Burns’s open `n = 17` pipeline documentation at a pinned commit: the formulation and move set, the deep-polish architecture and its tolerances, the final nine-hour production search’s own accounting, and the earlier topology drain | github.com/sam-bee/squarl | `squarl-n17-2026/` |
| **[Literature refresh 2026-09-05]** | Frozen arXiv, Crossref, OpenAlex, and Zenodo receipts; additions, currentness checks, and nearby-problem exclusions | primary sources and scholarly indexes | `literature-refresh-2026-09-05/` |
| **[Annealing methods audit 2026-09-08]** | Frozen arXiv, Crossref and OpenAlex receipts for the search-method corpus; the fifteen-paper acquisition manifest, three readings checked against the retained bytes, the screened-out adjacent problems, and the open-access verdict on every source that could not be retrieved | primary sources and scholarly indexes | `annealing-methods-audit-2026-09-08/` |
| **[Simulation methods audit 2026-09-09]** | Frozen arXiv, Crossref, OpenAlex, Semantic Scholar, GitHub and publisher receipts for the physics- and simulation-mechanism corpus, in four disjoint lanes; 101 responses, the seventy-two-paper acquisition manifest with per-file hashes, eight readings checked against the retained bytes, four searches whose zero counts are themselves findings, the screened-out adjacent problems, and every source that could not be retrieved with its obstacle | primary sources and scholarly indexes | `simulation-methods-audit-2026-09-09/` |
| **[`s(11)` lower-bound audit 2026]** | Exact-value, reciprocal, catalogue, citation-chain, and method-lineage search supporting the scoped novelty claim for `381/100` | primary papers; author pages; scholarly indexes; public catalogues | `s11-lower-bound-literature-audit-2026/` |
| **[`s(11)` exact-endpoint audit 2026-09-06]** | Dated exact-value and topic-query receipt for `38100*sqrt(8100042893309449)/899996306539`; a bounded currentness check, not absolute-priority proof | arXiv; Crossref; OpenAlex; general web index | `s11-exact-endpoint-literature-audit-2026-09-06/` |
| **[Finite-case literature audit 2026]** | Repeatable queries and bounded negative result for recent papers on the prioritized cases | arxiv.org; combinatorics.org; author pages | `finite-case-literature-audit-2026/` |
| **[`n = 54` source/formula audit 2026]** | Revision-keyed genealogy, live-SVG formula receipt, quartic-field replay, and typed pose-correspondence gap | combinatorics.org; kingbird.myphotos.cc | `n54-source-formula-audit-2026/` |
| **[Montanher et al. 2018]** | Rigorous packing of unit squares into a circle (full text via PMC) | pmc.ncbi.nlm.nih.gov | `montanher-2018-rigorous-packing-unit-squares-circle` |
| **[Markót 2021]** | Improved interval methods for circle packing in the unit square (full text via PMC) | pmc.ncbi.nlm.nih.gov | `markot-2021-improved-interval-methods-circle-packing` |
| **[squaring.net BSST]** | The Smith-diagram / Kirchhoff correspondence, in detail | squaring.net | `squaring-net-brooks-smith-stone-tutte-II` |
| **[squaring.net Sprague]** | Priority for the first published perfect squared square | squaring.net | `squaring-net-sprague` |
| **[Wikipedia]** | Square packing overview | en.wikipedia.org | `wikipedia-square-packing` |
| **[`n = 19–21` lower-bound audit 2026]** | Versioned DS7 history, evidential status, and bounded priority check for the `24/5` certificate | combinatorics.org; retained papers and web captures | `n19-n21-lower-bound-literature-audit-2026/` |

The MacIver packet preserves three separate citation identities at commit
`9e2cd597047e040a63b7dcd103e79962cfc2d781` (10 August 2026). Its
[reading aid](web/maciver-square-packing-2026-09-07/README.md) distinguishes the
manuscripts’ printed dates from that source revision and the September retrieval date.
No journal venue or DOI for them was identified in the inspected source.

| Key | Manuscript | Printed date | Retained source |
| --- | --- | --- | --- |
| **[MacIver 2026 n17]** | *An improved lower bound for packing seventeen unit squares in a square, via a deformation of Green’s scaffold with certified defect charging* | 8 August 2026 | [PDF](web/maciver-square-packing-2026-09-07/maciver-2026-seventeen-unit-squares-lower-bound.pdf) |
| **[MacIver 2026 center-area]** | *The Center-Area Lemma: Three disjoint unit squares whose centers form a non-obtuse triangle span area at least 1/2* | No date printed; present at the pinned August commit | [PDF](web/maciver-square-packing-2026-09-07/maciver-2026-center-area-lemma.pdf) |
| **[MacIver 2026 nmax]** | *Counting unit squares by their centers: sharp convex bounds and exact strip laws* | August 2026 | [PDF](web/maciver-square-packing-2026-09-07/maciver-2026-counting-unit-squares-by-centers.pdf) |

## Special Kingbird SVG Witnesses

These are not papers, but they carry the source geometry rather than a rendered picture.
Each is named by the key the frontier records cite it under.

- **[Ellsworth SVG]** `papers/kingbird-square-11-provenance.svg` is the single most
  information-dense source found on `n = 11`. Its XML comments carry David Ellsworth’s
  provenance notes, the two contact equations, the derived placement constants, and the
  full exact-solution history (Gensane–Ryckelynck 2004 → Ellsworth 2023 → Alexeev’s
  independent confirmation).
  It is preserved verbatim.
- **[Kingbird n=29 SVG]** `papers/kingbird-square-29-provenance.svg` carries Thomas
  Schadt and David Ellsworth’s `n = 29` construction, 100-digit placement constants, the
  six defining equations, and the full SVG transform tree.
  The upstream response was retrieved on 2026-08-24. The retained text differs only by
  CRLF-to-LF normalization and a terminal newline.
  The H-024 experiment records the URL, retrieval date, normalization, and retained
  path; Git retains the source bytes.
- **[Kingbird n=5 SVG]** is the catalogue’s `square-5.svg`
  (<https://kingbird.myphotos.cc/packing/square-5.svg>), the source
  `cases/gobel5/packing.py` names for Göbel’s five-square construction.
  Its bytes are **not** retained here; `web/known-best-packings/sources.json` records
  its retrieval, and the construction is replayed exactly from the case module.

## Not Retrievable

The archive records these sources to avoid duplicate searches.
**Re-test this list rather than inheriting it.** On 2026-08-22 three entries were
removed because they turned out to be freely available: Gensane–Ryckelynck (Springer
serves the PDF openly at its `/content/pdf/` URL—the earlier attempt had fetched the
article landing page), Nagamochi (open access in the *Electronic Journal of
Combinatorics*, and cited by its exact title in the archived DS7 reference list all
along), and Wang–Dong–Li (arXiv).
A “not retrievable” verdict is a negative search result, and this archive has now been
wrong about it **ten** times.
On 2026-08-27 the full El Moumni article was found inside the Hungarian Academy’s public
volume scan and Trump’s 2023 note on the author’s own site.
Earlier corrections include Markót 2021 at PMC, Roth & Vaughan (1978) supplied on
request, and Stromquist’s three memoranda on the author’s publication page.
On 2026-10-05 both Chung–Graham papers were found on Ron Graham’s publication page,
which the environment had not reached before.
Reading Roth–Vaughan produced two corrections to the published secondary literature.

[`../frontier/source-availability.yaml`](../frontier/source-availability.yaml) records
the maintained list, each obstacle, its dependants, and a route to obtaining the source;
the research document renders it as a table.
The short version below is kept for readers of this archive.

| Source | Obstacle |
| --- | --- |
| Arslanov & Bui, *Note on “efficient packings of unit squares in a large square”*, DCG (2025) | Springer; not open access. |
| Brooks, Smith, Stone & Tutte, *The dissection of rectangles into squares*, Duke Math. J. 7 (1940) | Project Euclid; not open access |
| Gustafsson & Thulin (1980), *Ronden* | Swedish company periodical; Ellsworth notes he has not read it directly either |
| MacIver (2026), supporting C1-C14 certificates and exact ledger/replay scripts | Absent from the inspected public commit of 10 August 2026; checked 7 September. The manuscript itself is archived. |

Six search-method sources were attempted on **2026-09-08** and not retrieved.
[The annealing audit packet](web/annealing-methods-audit-2026-09-08/README.md) records
each attempt, its HTTP result, and its open-access verdict from the retained OpenAlex
probe; the short version is that Basurto et al.
2024 (J. Chem. Phys.
161:044110) and Oakley et al.
2013 (Phys. Chem. Chem.
Phys. 15:3965) are nominally hybrid open access but returned HTTP 403, and that Basurto
et al. 2026 (Comput.
Phys. Commun. 320:109990), Müller et al.
2009 (Phys. Rev. E 79:021102), Gomes & Oliveira 2006 (Eur.
J. Oper. Res. 171:811) and the TAMSASS-PECS chapter are closed.
These are not in
[`../frontier/source-availability.yaml`](../frontier/source-availability.yaml), which
tracks sources bearing on square-packing bounds; these bear on search method.

Twenty further simulation-method sources or groups of them were attempted on
**2026-09-09** and not retrieved.
[The simulation methods audit packet](web/simulation-methods-audit-2026-09-09/README.md)
records each attempt, its HTTP result and its open-access verdict; these too bear on
method rather than on bounds and are not in `source-availability.yaml`. Three patterns
are worth carrying forward rather than rediscovering.
**HAL is gated from this host by an Anubis proof-of-work challenge that returns HTTP 200
with a challenge page**, which is what hides the open copies of the four foundational
contact-dynamics papers (Moreau 1994, Jean 1999, Radjai and Richefeu 2009, Radjai et al.
1996). **The American Physical Society refuses plain `curl` with HTTP 403** even on
bronze open-access articles.
And **a Cloudflare interstitial returns HTTP 200**, so a fetch can appear to succeed and
write an HTML file to a `.pdf` path; one such file was written and deleted in this pass,
and the packet says so.

## Provenance and Licence

The original archive was retrieved on **2026-08-22** from the URLs recorded in each
file’s metadata header.
The El Moumni volume scan was retrieved on **2026-08-27** from the Hungarian Academy’s
REAL-J repository; its article occupies PDF pages 287–296. Trump’s 2023 preprint was
retrieved the same day from his public author page.
The three Stromquist memoranda were retrieved on **2026-08-24** from the author’s
[official publication page](https://www.walterstromquist.com/publications.html), which
links the exact archived PDFs as `squares1.pdf`, `squares2.pdf`, and `squares3.pdf`. All
three PDFs are image-only scans; their raw aids are unedited Tesseract 5.5.0 English OCR
from 300 dpi Poppler-rendered page images, concatenated in page order with form-feed and
newline separators. All 47 pages were visually reviewed on **2026-09-07**, and the
author’s [publication page](https://walterstromquist.com/publications.html) still links
the three notes under Geometry and Topology.
The expanded reading aids describe
[Memo I’s six-square helper argument](papers/stromquist-1984-packing-unit-squares-inside-squares-i-six-unit-squares.md),
[Memo II’s forced incidences](papers/stromquist-1984-packing-unit-squares-inside-squares-ii-ten-unit-squares.md),
and
[Memo III’s historical claims and restricted proof](papers/stromquist-1984-packing-unit-squares-inside-squares-iii-cases-through-65-and-gardner-conjecture.md).
[Stromquist’s Memos and Helper Arguments](../../docs/project/research/research-2026-09-07-stromquist-memos-and-helper-arguments.md)
records their implications for the research program.
The review retains source-level formula slips as explicit reading notes and leaves the
PDFs and raw OCR unchanged.
The fifteen search-method papers and the Squarl documentation were retrieved on
**2026-09-08**; every URL, timestamp and SHA-256 is in
[the audit packet](web/annealing-methods-audit-2026-09-08/README.md), and each `.raw.md`
is `pdftotext -layout` on its retained PDF. The seventy-two simulation- and
physics-method papers were retrieved on **2026-09-09** on the same terms, from arXiv,
from open-access journal and repository mirrors, from author and institutional pages,
and in three cases from the Internet Archive’s copy of a publisher PDF; every URL,
timestamp and SHA-256 is in
[the simulation methods packet](web/simulation-methods-audit-2026-09-09/README.md).
Four contact-dynamics papers that HAL’s bot challenge had kept from that pass were
retrieved from HAL on **2026-10-05**, on the same terms; the packet records them under
“Retrieved on 2026-10-05”. The single OCR sidecar in that batch was produced with
`pdftoppm -r 300 -gray -png` and Tesseract at `--psm 6`, the same method as the
Stromquist aids. The two Chung–Graham papers were retrieved on **2026-10-05** from
<https://mathweb.ucsd.edu/~ronspubs/>, which links them as `09_03_square_packing.pdf`
(SHA-256 `77e96eb4…`, 513,202 bytes) and `pre_square_packing.pdf` (SHA-256 `bd54b4cd…`,
626,971 bytes); each `.raw.md` is `pdftotext -layout` (poppler 24.02.0) on its retained
PDF, and no cleaned transcription has been written.
Archive PDFs are marked binary in the repository’s `.gitattributes`; this prevents Git
from interpreting compressed scan streams as text without changing any source bytes.
The arXiv and Electronic Journal of Combinatorics items are open access; the Stanford
technical report and PMC item are publicly posted.
Retained for private research use.
Consult the original publisher before redistributing.

## Rational certificate refinements, 7 October 2026

- **[Rehwaldt Couzo refinements 2026-10-07]**: Seth Rehwaldt after Couzo and earlier
  contributors, with OpenAI Codex assistance.
  Finite rational ceilings from issue 425, pinned at
  `bc389ddf7d65277cd19a9b08fb285d86346d6806`;
  [packet](web/rehwaldt-couzo-refinements-2026-10-07/README.md).
- **[Rehwaldt n68 refinement 2026-10-07]**: Seth Rehwaldt after Couzo and earlier
  contributors, with OpenAI Codex assistance.
  Finite rational ceilings from issue 428, pinned at
  `fded686668e29258dad2eb29d0482fa3fd51bd6b`;
  [packet](web/rehwaldt-n68-refinement-2026-10-07/README.md).

## Three new rational arrangements, 7 October 2026

**[Daniel new arrangements 2026-10-07]**: Evan Daniel’s complete certificates for n =
266, 270 and 272, pinned at `7eef24f7221b8c3371d6171dd664b52541bbd479`;
[packet](web/evand-new-arrangements-2026-10-07/README.md).
Both project exact routes accept all three and reject all six complete-roster controls.
Source novelty and local/global optimality remain unestablished.
The source credits Ellsworth, Couzo, Cleemann, Arslanov, Mustafin, Shangitbayev and
Stead, with register data from the Squares Project (Joshua Levy) under CC BY 4.0 and
Claude assistance under Daniel’s direction.
Source MIT licences and the earlier #375 namespace remain unchanged.

## Ryan Xu’s rational and radical packings

- **[ry-xu square packing 2026]** — Ryan Xu’s complete packing reports, pinned at
  `8dc415296f697f5140caea27c7a0193d52deb4e6`;
  [packet](web/ry-xu-new-packings-2026-10-08/README.md).
  All 25 rational certificates have complete exact finite-feasibility replay (T-125).
  The separate undilated n = 51 construction in $Q(\sqrt 2)$ is confirmed by T-126.
  Since 11 October 2026 smaller confirmed certificates hold every case the rational
  packings held, refinements and regularizations of Xu’s packings among them, so the
  atlas draws only the radical construction and all 25 rational certificates remain as
  nonselected evidence.
  Native exact checks find 119 touching pairs at n = 51; the source’s count of 191
  remains unconfirmed.
  These results establish finite upper bounds, without local or global optimality.
  The packet preserves factual inputs and credits Xu’s direction and LLM assistance; it
  does not treat the unlicensed source programs as a licensed software bundle.

- **[Gupta rational refinements 2026-10-08]** — Siddharth Gupta’s seventeen complete
  rational source cases at `9643cb5a78c1d4dcfc867c80a6920c3a6219d05a`; fourteen finite
  upper-bound improvements and three withdrawals, T-127 at V3/C3. Since 11 October 2026
  seven of the fourteen cases hold smaller confirmed certificates, and the other seven
  keep these. [Factual packet](web/gupta-square-packing-refinements-2026-10-08/README.md).
  Independently re-implemented deciding code verified every complete source certificate
  and full-roster control; actual private custody admitted the complete retained
  inputs/results without repeating geometry.
  These results establish finite feasibility, not optimality or human oversight.
  SQUISH credit remains with Nate Chaoweeraprasit, and Evan Daniel’s optimizer is
  credited. Unlicensed programs/prose remain hash-pinned; the solver MIT notice is not
  treated as a bundle licence.

## Exact-Root Report for n68, v1.2

**[Rehwaldt n68 exact-root report v1.2]**: Seth Rehwaldt after Couzo and earlier
contributors, with OpenAI Codex assistance.
The [authored packet](web/rehwaldt-n68-exact-root-2026-10-08/README.md) records
exact-root feasibility and restricted-family attainment at pinned revision
`495238e3d5a542008ff2f01a1dbbb78527cbe732`. Both claims remain unconfirmed here; the
earlier finite rational T-118 result remains unchanged.
Complete original custody is preserved outside live Git; public files contain attributed
factual metadata and external-byte identities only.

## Reported Fine-Net Lower Bounds

**[wand125 fine-net lower bounds 2026-10-08]**: Hosono, using the project’s maintained
geometric kernel, reports seven finer-net measure certificates for n19, n20, n26, n27,
n28, n29 and n31. The
[authored factual packet](web/wand125-fine-net-lower-bounds-2026-10-08/README.md)
records the reported bounds and complete source references.
The [release packet](web/wand125-fine-net-lower-bounds-446-release-2026-10-08/README.md)
retains, at revision `bf85d6b` and under OR-18, the candidates, receipts and logs of the
four certificates T-233 registers (n19, n20, n26 and the n27 follow-up), with their
maintained premise checks.
This repository’s census replayed those four at all 2,073 directions on 23 October, and
their whole-net controls passed, n26’s on 4 November under the enclosure rule of #892,
so T-233 is `V3/C3`, re-implemented sharing the producer’s components, and the four
cases’ lower bounds are $1931/400$, $393/80$, $1111/200$ and $1131/200$. The n28, n29
and n31 originals have no replay here.

**[wand125 fine-net n29 2026-10-10]**: Hosono’s later n29 certificate, `mixed_n29_L582`,
reports $s(29) \ge 291/50 = 5.82$ on the same 2,073-direction net, superseding the
1163/200 above. The
[authored factual packet](web/wand125-fine-net-n29-2026-10-10/README.md) pins revision
`22a23c8` and its release asset by digest, with the maintained premise check and a
diagnostic eight-direction sample; since 2 November 2026 it also retains the asset’s
data members, where the census reads the candidate.
The
[stage 4 review of 4 November](../../docs/project/reviews/review-2026-11-04-wand125-fine-net-n29.md)
read the certificate and accepted it, and the complete replay and whole-net controls of
that day passed, so T-132 is `V3/C3`, re-implemented sharing the producer’s components,
and the case’s lower bound is $291/50$.

**[wand125 fine-net n28 n30 2026-10-10]**: Hosono’s n28 and n30 certificates,
`mixed_n28_L57425` and `mixed_n30_L58925`, report $s(28) \ge 2297/400 = 5.7425$ and
$s(30) \ge 2357/400 = 5.8925$ on the same 2,073-direction net; no issue reports them.
The [authored factual packet](web/wand125-fine-net-n28-n30-2026-10-10/README.md) pins
revisions `36b85b9` and `ff9f269` and their release assets by digest, with the
maintained premise checks and diagnostic eight-direction samples; since 4 November it
retains, under OR-18, each asset’s candidate, receipts and logs.
The
[stage 4 review of 4 November](../../docs/project/reviews/review-2026-11-04-wand125-fine-net-n28-n30.md)
and the separately prompted
[review of 11 November](../../docs/project/reviews/review-2026-11-11-wand125-fine-net-n28-n30.md)
accept both, and the complete census replays of 4 November, with their whole-net
controls, confirm them, re-implemented sharing the producer’s components: T-142 and
T-143 are V3/C3 and hold both lower lanes at n = 28 and 30 since the pass of 17
November, when the owner lifted the hold of 11 October.

**[wand125 fine-net n31 2026-10-11]**: Hosono’s n31 certificate, `mixed_n31_L59775`,
reports $s(31) \ge 2391/400 = 5.9775$ on the same 2,073-direction net, above both lower
lanes’ $2381/400$ and #446’s unadopted $597/100$; no issue reports it.
The [packet](web/wand125-fine-net-n31-2026-10-11/README.md) retains the directory’s MIT
documents at revision `23e3186` and, under OR-18, the release asset’s candidate,
receipts and logs, with the maintained premise check and a diagnostic eight-direction
sample; the nested verifier archive is pinned by digest.
T-232 records the bound at V3/C3 after the complete maintained replay, its whole-net
controls and the mathematical review of 23 October, and n31’s lower lanes hold it.

**[wand125 fine-net n37 n39 n44 2026-10-13]**: Hosono’s n37, n39 and n44 certificates,
`mixed_n37_L64975`, `mixed_n39_L66625` and `mixed_n44_L69975`, report
$s(37) \ge 2599/400 = 6.4975$, $s(39) \ge 533/80 = 6.6625$ and
$s(44) \ge 2799/400 = 6.9975$ on the same 2,073-direction net; no issue reports them.
The [packet](web/wand125-fine-net-n37-n39-n44-2026-10-13/README.md) retains the
directories’ MIT documents at revision `7a42c16` and pins their release assets by
digest, with the maintained premise checks, diagnostic eight-direction samples and the
whole-net control’s mutant at two directions each; at n39 the axis refusal fell outside
the census’s constant rounding allowance, which #892 has since replaced with the sweep’s
own enclosure. The n37 asset’s data members are retained in the packet’s `release/`, and
its complete replay and whole-net controls ran on 2 November 2026: T-178 records the
bound at V3/C3, and n37’s lower lanes hold it.
The n39 asset’s members are retained the same way, and its complete capture ran the same
day and verified at every direction; its whole-net control failed closed on the constant
axis allowance and, rerun on 3 November under #892’s enclosure rule, ends
`CONTROLS_REFUSED`: T-176 records the bound at V3/C3, and n39’s lower lanes hold it.
At n44 a complete replay and whole-net controls remain pending.

**[wand125 fine-net lower bounds 2026-10-16]**: wand125’s 18 certificates of 16 October,
`mixed_n38_L65775` to `mixed_n110_L1073`, report lower bounds at n = 38, 40, 41, 43 and
51 on the 2,073-direction net and at n = 68, 84 to 86, 88 to 92 and 106 to 110 on the
201-direction standard net, each above both lower lanes of its case; wand125 reports
them in jlevy/squares#446. The
[packet](web/wand125-fine-net-lower-bounds-2026-10-16/README.md) retains the
directories’ MIT documents at revision `718887c` and, under OR-18, each release asset’s
candidate, receipts and logs, with the maintained premise checks; the nested verifier
archive is pinned by digest.
T-200 to T-217 record these bounds.
T-216 adopts n108 at V3/C3 after its complete replay and mathematical reviews; the other
seventeen remain V0/C0, with census and whole-net controls owned by think-f40c.

- **[Couzo exact refinements 2026-10-08]** — Francisco Couzo’s eight complete rational
  certificates and separate decimal context poses.
  T-128 is at V3/C3 on the
  [review of 10 October](../../docs/project/reviews/review-2026-10-10-couzo-daniel-refinement-replays.md),
  which reproduced every job and decided all eight by a third exact route; since 11
  October 2026 the cases at 108, 127, 180, 228 and 306 hold its certificates as the
  house. All 24 native jobs completed their finite-feasibility and control outcomes in
  6.64 wall minutes; actual private-worker custody passed complete stored-input and
  mutation-restoration checks.
  [Factual packet](web/couzo-exact-refinements-2026-10-08/README.md).
  Ryan Xu, Nate Chaoweeraprasit, Siddharth Gupta, David Ellsworth and Evan Daniel
  receive the source’s construction/refinement credits; no optimality is asserted.

- **[Daniel dated certificates 105 and 130 2026-10-07]** — Evan Daniel’s complete dated
  certificate reports and matching inputs for Francisco Couzo constructions at 105 and
  130, pinned at 7eef24f.
  [Historical source packet](web/evand-batch-105-130-2026-10-07/README.md).
  T-129 records V0/C0/S1; both sides are superseded by smaller currently verified
  bounds. Code is MIT; batch data credits Joshua Levy and this project under CC BY 4.0.
  No geometry replay or selected-case change.

- **[Daniel dated certificate 292 2026-10-07]** — Evan Daniel’s complete dated
  certificate report and matching input for Francisco Couzo’s 292 construction, pinned
  at f58a017. [Historical source packet](web/evand-batch-292-2026-10-07/README.md).
  T-129 records V0/C0/S1; its side is superseded by the current verified bound.
  Code is MIT; batch data credits Joshua Levy and this project under CC BY 4.0. The
  [separate wrapper correction](web/evand-batch-wrapper-2026-10-07/README.md) is pinned
  at cca7bf1; its reported rerun earns no replay credit here.

- **[Couzo extended-range reports 2026-10-08]** — Francisco Couzo’s twenty complete
  decimal poses beyond n324, retained as numerical facts and Git custody metadata.
  [Source packet](web/couzo-extended-reports-2026-10-08/README.md).
  All twenty remain author reports outside the standing-case corpus; no result row,
  geometry replay, selected bound or verification from the separate issue451
  certificates. Raw upstream text, SVGs, prose and programs remain outside Git under the
  existing retention policy; no redistribution permission is asserted.
  Since 2026-10-09 its $n = 375$ and $378$ reports are dated history, superseded in the
  source register by the later reports below.

- **[Couzo extended-range updates 2026-10-08]** — Francisco Couzo’s later decimal poses
  at $n = 375$ and $378$, pinned at 2d32a6e and retained as numerical facts and Git
  custody metadata. [Source packet](web/couzo-extended-updates-2026-10-08/README.md).
  Each side is below the same count’s ffd900d report, by exact comparison of the printed
  decimals; both remain author reports outside the standing-case corpus, with no result
  row, geometry replay or selected bound.
  No upstream byte is retained, and no redistribution permission is asserted.

- **[Couzo follow-up refinements 2026-10-08]** — Francisco Couzo’s five follow-up exact
  rational certificates at 84, 86, 105, 175 and 270, pinned at 2d32a6e and kept as
  derived exact facts with the complete pinned tree; no upstream byte is retained.
  [Derived packet](web/couzo-followup-refinements-2026-10-08/README.md).
  All five positives passed both maintained exact routes and both routes refused all ten
  controls; T-130 is at V3/C3 on the
  [review of 10 October](../../docs/project/reviews/review-2026-10-10-couzo-daniel-refinement-replays.md),
  and since 11 October 2026 the cases at 84, 86 and 105 hold its certificates as the
  house. Ryan Xu, Evan Daniel and David Ellsworth receive the source’s seed and
  refinement credits; no optimality is asserted.

## Evan Daniel’s record-hunt certificates, 9 October 2026

**[Daniel record hunt 2026-10-09]**: Evan Daniel’s exact rational certificates for n =
132 and 155 from his `hunt1` record hunt, pinned at
`e0081804736a4613c2cf44c693ef1afe92518927` and retained under the source’s MIT licence
with their KKT points, inputs and solver reports;
[packet](web/evand-record-hunt-2026-10-09/README.md).
Both project exact routes accept both certificates and refuse all four controls.
T-131 records the n = 132 side at V3/C3 on the
[review of 10 October](../../docs/project/reviews/review-2026-10-10-couzo-daniel-refinement-replays.md);
since 11 October 2026 the case at 132 holds issue 489’s smaller side (T-141) as the
house. The n = 155 side equals Couzo’s earlier issue451 certificate (T-128), with which
it shares 152 of 155 exact poses, differing only in the free and flat-motion squares the
source’s report lists; it is recorded as an evidence update to T-128. The source credits
Couzo’s and Chaoweeraprasit’s packings as starting points and discloses Claude
assistance under Daniel’s direction.

## Upper-bound imports of 9 and 10 October 2026

The intake pass of 10 October 2026 imported these releases through
`devtools.upper_bound_reports`; the
[review of 10 October](../../docs/project/reviews/review-2026-10-10-upper-bound-imports-476-481-483-484.md)
replayed the four that issues #476, #481, #483 and #484 report.
On 11 October 2026 the case records adopted the smallest of them at each count as its
house, each earlier house kept as history.

**[Couzo exact certificates 2026-10-09]**: Francisco Couzo’s exact rational certificates
for n = 132, 237, 263, 267, 270 and 303, pinned at
`02f969075f79d5e13fa21e09e381a44e8647b452`, retained as the source wrote them;
[packet](web/couzo-exact-certificates-2026-10-09/README.md).
Both project exact routes accept all 17 replayed certificates and refuse all 34
controls, and a third exact route agrees on the six.
T-134 records the six sides at V3/C3; the case at 267 holds its side as the house since
11 October 2026, and smaller certificates hold the other five.
The other 59 certificates of the commit are compared in the packet’s claim record and
registered by no entry.

**[Fang two-wedge certificates 2026-10-10]**: Kevin Fang’s exact rational certificates
for n = 308, 343 and 344, pinned at `c75bebd87933416d3e1c7aba35ec733ea8ac7da0`, retained
as the source wrote them;
[packet](web/fang-two-wedge-certificates-2026-10-10/README.md).
Both project exact routes accept all 3 replayed certificates and refuse all 6 controls,
and a third exact route agrees.
T-135 records the n = 308 side at V3/C3, verified and not selected: the case adopted
issue #489’s smaller side (T-141). The n = 343 and 344 sides lie beyond the case corpus
and are verified beyond-horizon rows.

**[Fang direct certificates 2026-10-13]**: Kevin Fang’s exact rational certificates for
n = 380, 381, 382, 421, 422, 463, 464, 507, 508, 553, 601, 651, 758 and 814, first
committed in `e646c47` and `c284cd0` with no issue and pinned at
`078789a4cfd36f915f1bfbe76d742413d79b2965`, retained as the source wrote them;
[packet](web/fang-direct-certificates-2026-10-13/README.md).
Both project exact routes accept all 14 replayed certificates and refuse all 28
controls. All fourteen sides lie beyond the case corpus, for the record’s beyond-horizon
rows.

**[Fang excess theorem 2026-10-13]**: Kevin Fang’s Theorems 1 and 2,
$s(n^2 - n + 1) < n$ for every $n \ge 15$ and $s(n^2 - n + F(n)) < n$ with
$F(n) = 1 + \max\{p + 2q : 16p + 21q \le n - 15\}$, as the README at
`078789a4cfd36f915f1bfbe76d742413d79b2965` states them for the note draft v0.6, which is
not in the repository, with the six squeezable rectangles, the gluing program, Evan
Daniel’s pieces and the tables of the theorem inventory, retained as the source wrote
them; of the inventory’s 76 exact certificates at side $n - 1/20000$ for $n = 15..64$,
six are retained and 70, 16 MB, are pinned by digest with their headers frozen in the
packet; [packet](web/fang-excess-theorem-2026-10-13/README.md).
Every header and table of the release holds exactly, and both project exact routes
accept the six retained certificates and refuse their twelve controls; the other 70 wait
for a hosted-data release and a W7 route, and the rectangles in both dimensions for a W7
route. Bead `think-0esw` owns its stage 3 entries.

**[SQUISH third request 2026-10-09]**: Nate Chaoweeraprasit’s exact rational
certificates for n = 131, 153, 154, 207, 209, 232, 236, 237, 259, 263, 269, 270, 292,
302, 303, 305 and 307, pinned at `d45669b48cc97ad3aa17a6c847a8d06630f66eac`, kept as
derived exact facts, no upstream byte retained;
[packet](web/squish-481-third-request-2026-10-09/README.md).
Both project exact routes accept all 17 replayed certificates and refuse all 34
controls, and a third exact route agrees and held each fact to its pinned upstream file.
T-136 records the seventeen sides at V3/C3; since 11 October 2026 the cases at 131, 259
and 307 hold them as the house, and at 154 and 232 until 12 October 2026, when Evan
Daniel’s (T-160) and Daniil Ostashev’s (T-158) smaller certificates replaced them;
smaller certificates hold the other twelve.

**[Deleeuw n70 refinement 2026-10-10]**: Eric Deleeuw’s exact rational certificate for n
= 70, a refinement of Ryan Xu’s packing, pinned at
`24221d5e51244ca5290d5b1c43f1fbe36f9749e0`, kept as a derived exact fact, no upstream
byte retained; [packet](web/ebdeleeuw-n70-refinement-2026-10-10/README.md).
Both project exact routes accept the replayed certificate and refuse both controls, and
a third exact route agrees and held the fact to its pinned upstream file.
T-137 records the side at V3/C3, verified and not selected: the case adopted Evan
Daniel’s smaller regularized certificate (T-146).

**[Mishapolk decimal poses 2026-10-09]**: Mishapolk’s decimal centre-and-angle poses at
30 counts of the case corpus, pinned at `dd3da5c753c5ded6cb3b89476193b7b801005415`, kept
as derived exact facts, no upstream byte retained;
[packet](web/mishapolk-decimal-poses-2026-10-09/README.md).
The exact rational witnesses are this repository’s: centres dilated about the box centre
to each printed 12-decimal ceiling and half-angle tangents rounded down at 32 decimals.
An interval measurement proves every dilated pose a packing at its ceiling, and both
project exact routes accept all 30 witnesses and refuse all 60 controls.
T-138 records the sixteen counts whose ceiling is below the case’s at V3/C3 on the
[review of 10 October](../../docs/project/reviews/review-2026-10-10-upper-bound-imports-470-and-trio126.md),
which derived every witness again from its pinned file; the other 14 in-horizon poses
have no entry.

**[Daniel trio126 2026-10-09]**: Evan Daniel’s exact rational certificates of three n =
126 packings reconstructed from a picture, pinned at
`268af529546176a25224ea3b2c7d29cef8d9e911` and retained under the source’s MIT licence;
[packet](web/evand-trio126-2026-10-09/README.md).
Both project exact routes accept `n126_xu.cert`, the one below the case, and refuse both
controls, and a third exact route agrees.
T-139 records its side at V3/C3, a more precise certificate of Ryan Xu’s arrangement, 68
of whose 126 squares sit elsewhere than in T-125’s; the case holds it as the house since
11 October 2026.

## Francisco Couzo’s exact certificates, 10 October 2026

**[Couzo certificates 2026-10-10]**: Francisco Couzo’s exact rational certificates for n
= 132, 175, 209, 237, 270 and 305, pinned at `3ef76349025bf4bfa99c9c3600bcc273f4c33e02`;
the nine certificates the commit adds or changes are retained as factual data, and the
other 54 are pinned against the issue-476 packet’s identical copies;
[packet](web/couzo-certificates-2026-10-10/README.md).
Both project exact routes accept all 9 replayed certificates and refuse all 18 controls,
and the third route accepts the six requested ones.
T-140 records the six sides at V3/C3 on the
[review of 10 October](../../docs/project/reviews/review-2026-10-10-upper-bound-imports-488-489.md),
and since 11 October 2026 the cases at 209 and 237 hold them as the house; at 175, 270
and 305 they were the house until smaller certificates replaced them on 12 October 2026
(T-158, T-151, T-152), and at n = 132 issue #489’s side is smaller.

## Evan Daniel’s Hunt 3 certificates, 10 October 2026

**[Daniel record hunt 3 2026-10-10]**: Evan Daniel’s exact rational certificates for n =
132, 308, 343 and 344 from his Hunt 3 record hunt, pinned at the branch head
`76a529bc6f36ed05827cae3d1412d6acb5be00fc` (byte-identical to `c013f43`, which the issue
names) and retained under the source’s MIT licence with their KKT points, inputs and
solver reports; [packet](web/evand-record-hunt3-2026-10-10/README.md).
Both project exact routes accept all 5 replayed certificates and refuse all 10 controls,
and the third route accepts the four requested ones.
T-141 records the n = 132 and 308 sides at V3/C3 on the same review; both cases hold
them as the house since 11 October 2026. The n = 343 and 344 sides lie beyond the case
corpus and are verified beyond-horizon rows that supersede issue #484’s. The unnamed n =
305 certificate has exactly issue #488’s side there, and the source’s log drops it as
Couzo’s. The source credits Kevin Fang’s #484 packings at 308, 343 and 344 and discloses
Claude assistance.

## Evan Daniel’s regularized record lists, 10 October 2026

**[Daniel regularized lists 2026-10-10]**: Evan Daniel’s exact rational certificates
from his display-regularized record lists for n = 70, 102, 103, 123, 129, 146, 153, 236,
258, 263, 269, 292, 295, 302 and 303, the fifteen below every value the record held,
pinned at `ea1a2f23678a13bd1d252f9f4c95ca5dd2ffd2b7` and retained as their upstream gzip
under the source’s MIT licence; [packet](web/evand-regularized-2026-10-10/README.md).
Both project exact routes accept all fifteen and refuse all 30 controls, and a third
exact route agrees. The source calls each a display view at the same side and not a new
bound; T-146 records the sides at V3/C3 on the review of 11 October, which accepted all
fifteen for finite feasibility only, and as regularizations of the packings the record
credits to their finders; since 11 October 2026 thirteen of the cases hold their
certificates as the house, and at 146 and 153 smaller certificates do (T-150, T-148).

## PingYou Ltd’s exact certificates, 11 October 2026

**[PingYou n207 certificate 2026-10-11]**: PingYou Ltd’s exact rational certificate for
n = 207, two placed patches of Ryan Xu’s n70 construction from Evan Daniel’s exact n70
certificate with two upright grids, pinned at
`9dc93b6ac2f8fefe038062a74c9a75bf05afdba6`, kept as a derived exact fact, no upstream
byte retained; [packet](web/pingyou-n207-certificate-2026-10-11/README.md).
Both project exact routes accept the replayed certificate and refuse both controls, and
a third exact route agrees and held the fact to the pinned certificate and witness.
T-147 records the side at V3/C3 on the
[review of 11 October](../../docs/project/reviews/review-2026-10-11-upper-bound-imports-503-504.md),
and the case at 207 holds it as the house since 11 October 2026. The first commit
disclosed OpenAI Codex assistance, and the pinned commit removed the disclosure; asked
which account stands, the author answered on jlevy/squares#503 on 12 October 2026, for
this release and the n153 one: “Both solutions were AI assisted by ‘PY’, an unreleased
agentic AI offering by PingYou Ltd.”

**[PingYou n153 certificate 2026-10-11]**: PingYou Ltd’s exact rational certificate for
n = 153, by its account Ryan Xu’s n70 construction composed with its reflection and an
upright completion, its contacts reclosed at a new angle, pinned at
`bc328a7d727aedd0eabebd6ea80285f572b65d2d`, kept as a derived exact fact, no upstream
byte retained; [packet](web/pingyou-n153-certificate-2026-10-11/README.md).
Both project exact routes accept the replayed certificate and refuse both controls, and
a third exact route agrees and held the fact to the pinned certificate and witness.
T-148 records the side at V3/C3 on the same review, and the case at 153 holds it as the
house since 11 October 2026; the lineage from the n70 is by construction, not by pose.
The release makes no statement about AI assistance; on jlevy/squares#503 the author
answered on 12 October 2026, for this release and the n207 one: “Both solutions were AI
assisted by ‘PY’, an unreleased agentic AI offering by PingYou Ltd.”

## Daniil Ostashev’s and Robert Barnett’s certificates, 11 October 2026

**[Ostashev records 2026-10-11]**: Daniil Ostashev’s exact rational certificates for n =
155, 156 and 211, new packings his README says were built from scratch, pinned at the
head the record read, `c3d17ab08bd5db65dc5ffe69e41f7b2ff0c2fc49`, and retained as the
source wrote them under its MIT licence;
[packet](web/dostashev-records-2026-10-11/README.md).
Both project exact routes accept all three and refuse all six controls, and a third
exact route agrees and held every file to its pinned bytes.
T-149 records the sides at V3/C3 on the
[review of 11 October](../../docs/project/reviews/review-2026-10-11-upper-bound-imports-505-501.md),
and the cases at all three hold them as the house since 11 October 2026; the issue
prints the larger sides the head replaced.
The source states nothing about AI assistance.

**[Barnett refinements 2026-10-11]**: Robert Barnett’s exact rational certificates for n
= 146 and 261, refinements of Ryan Xu’s packings, pinned at
`2573ff51c4b160c952bbb2d1c399e7430d9f9ae2`, kept as derived exact facts, no upstream
byte retained; [packet](web/barnett-refinements-2026-10-11/README.md).
Both project exact routes accept all seven replayed certificates, the five the README
marks superseded among them, and refuse all 14 controls, and a third exact route agrees
on the two requested and held each fact to its pinned certificate.
T-150 records the two sides at V3/C3 on the same review, and the cases at 146 and 261
hold them as the house since 11 October 2026; the five superseded certificates are
registered nowhere. OpenAI Codex assistance disclosed.

## SQUISH’s fourth request and Francisco Couzo’s certificates, 11 October 2026

**[SQUISH fourth request 2026-10-11]**: Nate Chaoweeraprasit’s exact rational
certificates for n = 176, 181, 238, 239, 270, 271, 272, 304 and 305, composed by
SQUISH’s Mondrian method from pieces of earlier packings, pinned at
`aeacc6c124df339074f7370e1e010bb6e8c1b5ca`, kept as derived exact facts, no upstream
byte retained; [packet](web/squish-500-fourth-request-2026-10-11/README.md).
Both project exact routes accept all nine and refuse all 18 controls, and a third exact
route agrees and held each fact to its pinned certificate and summary.csv row.
T-151 records the exact fractions at V3/C3 on the
[review of 11 October](../../docs/project/reviews/review-2026-10-11-upper-bound-imports-500.md),
and the cases at 176, 181, 238, 239, 270, 271 and 272 hold them as the house since 12
October 2026; the issue’s 15-digit sides are cuts of them, and at 304 and 305 Francisco
Couzo’s certificates below, built from these packings, are smaller.
Claude Opus 5.5 assistance disclosed.

**[Couzo certificates 2026-10-11]**: Francisco Couzo’s exact rational certificates for n
= 304, 305, 338, 339, 344, 375, 376, 378, 379, 380 and 381, pinned at
`337078ca3e05153aceb099237b175cf64af5748a`, retained as the source wrote them;
[packet](web/couzo-certificates-2026-10-11/README.md).
Both project exact routes accept all 15 certificates the two source commits add or
change and refuse all 30 controls, and a third exact route agrees on the eleven
requested and held every file to its pinned bytes.
T-152 records the 304 and 305 sides, refinements of SQUISH’s Mondrian packings above, at
V3/C3 on the
[review of 12 October](../../docs/project/reviews/review-2026-10-11-upper-bound-imports-506.md),
and the cases at 304 and 305 hold them as the house since 12 October 2026. The nine
sides beyond the case corpus are verified beyond-horizon rows that supersede the rows
tracked at 338, 339, 344, 375, 376, 378 and 379. Of the four certificates the issue does
not name, 175 has a key of its own, below; 308, 340 and 343 are registered nowhere.
Claude assistance disclosed.

**[Couzo n175 2026-10-11]**: Francisco Couzo’s exact rational certificate for n = 175 in
the same release, which #506 does not name;
[packet](web/couzo-certificates-2026-10-11/README.md).
T-185 records it at V0/C0, at the author’s request of 14 October 2026, superseded by
T-158; the source’s standing table says it was seeded from Ryan Xu.
Claude assistance disclosed.

## Evan Daniel’s regularizer, vendored 11 October 2026

**[Daniel regularizer 2026-10-11]**: Evan Daniel’s exact solver, its two exact checkers
and his display regularizer, from
[evand/square-packing](https://github.com/evand/square-packing/tree/675a5eaa8712542daac8b4515b0f69ad7044df44/search/regularize)
at its 11 October 2026 revision, vendored unmodified under the MIT licence in
[`vendor/evand-regularize/`](../../vendor/evand-regularize/README.md), whose manifest
records the pin and every file.
It is the generator of this project’s regularized drawing layer and decides nothing
here.
The exact views of its runs whose sides lie below a case’s verified upper bound are
this project’s certificates of T-155, which credits it through `builds_on`; T-156, whose
view this project’s port of its coincidence placement made, credits it the same way.

## Overbeck’s candidate proof that s(17) = L, 12 October 2026

**[Overbeck n17 candidate 2026]**: Marc Leonard Overbeck’s (GitHub Kleddamag)
verification edition of a candidate proof that John Bidwell’s 1998 packing of seventeen
squares is optimal, $s(17) = L = 4.67553009360455095163\ldots$, conditional on the 210
obligations it lists, 15 of them mathematical premises, in
[Kleddamag/the-seventeenth-square-candidate](https://github.com/Kleddamag/the-seventeenth-square-candidate)
at `653b9589d0f8a152f01adc56b1d48ba53d49abc3` with its release `large-files-v1`;
[packet](web/kleddamag-n17-candidate-2026-10-12/README.md).
The edition grants no licence for reuse, so the packet keeps digests, derived facts and
receipts and no upstream byte.
Its `STATEMENT.md` defines $L$ by this repository’s H-255 chart, so its upper half is
the certified endpoint the case already holds.
Here the author’s `check.py` passed, 34 capture rows and three of the 13 tree
certificates were reproduced with the producer’s code, 34 rows were decided again by a
checker written here from the proof text, and the root was isolated independently, all
agreeing with the source; the complete capture recomputation (about 1,273 CPU-hours with
the Python checker, the one C3 needs, and 2,347 with both checkers) and ten trees were
not run. T-153 records the claim, with the
[review of 12 October](../../docs/project/reviews/review-2026-10-12-kleddamag-n17-candidate.md)
on file; the case’s verified bounds are unchanged.
The source says Codex (OpenAI) and Claude (Anthropic) produced the mathematics, engines,
certificates, checkers, reviews and text under his direction, and that within the
project no human has read the mathematics.

## Fitzharding’s Lean proof that s(17) = L, 13 October 2026

**[Fitzharding n17 Lean 2026]**: Oscar Fitzharding’s (GitHub and X ofitzharding) Lean 4
proof `Sq17.square17_optimality (L : ℝ) : PlainPacking L ↔ EndpointGeometry.side ≤ L`:
seventeen closed unit squares, freely translated and rotated with disjoint interiors,
fit in an axis-aligned square of side $L$ exactly when $L$ is at least the side of John
Bidwell’s 1998 packing, $4.675530093604551\ldots$. It is pinned in
[ofitzharding/sq17-lean](https://github.com/ofitzharding/sq17-lean) at
`e6ee548090dc1dbf938ecf8590481de837a6a454`, with the three certificate-source archives
of its release `v1.0.0` (1,962,867,415 bytes) pinned by size and SHA-256 and not
retained; [packet](web/fitzharding-n17-lean-2026-10-13/README.md).
MIT licence. The packet keeps the statement’s files, the build pins, the source’s
`manifest.json` of every module’s digest, and its clean-rebuild receipt and axiom
report: 13,343 `native_decide` facts and the three standard axioms, no `sorryAx`. The
source trusts Lean’s compiler, native evaluator and C toolchain for those facts, and
nothing here has built the proof.
Its README credits Bidwell, Hämäläinen, Friedman’s survey, this project, Manasseh Ahmed
and collaborators’ eleven-square formalization and David MacIver’s earlier Lean work,
and names Overbeck’s candidate proof of 12 October 2026 as independent; it says the
project “was developed with substantial assistance from Claude and Codex”.
The author’s announcement of 13 October says it was “Built with @OpenAI Astra +
@AnthropicAI Opus 5.5”. The author asked for its registration in issue #565 on 12
October 2026, and the owner reported it on 13 October 2026.

## Fitzharding’s Lean proof that s(19) = 3 + 4√2/3, 16 October 2026

**[Fitzharding n19 Lean 2026]**: Oscar Fitzharding’s (GitHub and X ofitzharding) Lean 4
proof `Sq19.square19_optimality (L : ℝ) : Feasible19 L ↔ 3 + 4 * Real.sqrt 2 / 3 ≤ L`:
nineteen closed unit squares, freely translated and rotated with disjoint interiors, fit
in an axis-aligned square of side $L$ exactly when $L$ is at least the side of Robert
Wainwright’s 1979 packing, $3 + 4\sqrt{2}/3 \approx 4.885618$. It is pinned in
[ofitzharding/sq19](https://github.com/ofitzharding/sq19) at
`34fb2b7bc39465db368c45cb48d4db58829d3051`, the tag of its release `v1.0.0`, and
retained whole. The release’s five archives of generated certificate modules
(1,110,588,236 bytes) are pinned by size and SHA-256 and not retained;
[packet](web/fitzharding-n19-lean-2026-10-16/README.md).
MIT licence. Its axiom report lists 4,320 `native_decide` facts and the three standard
axioms, and no `sorryAx`. The source reports a kernel replay of the import closure, and
says a complete rebuild from source has not yet been run.
Nothing here has built the proof.
It builds on the author’s s(17) proof, **[Fitzharding n17 Lean 2026]**, whose checker
modules it compiles from sq17-lean `v1.0.0`. It thanks this project and Manasseh Ahmed,
and says it was “Developed with substantial assistance from Claude and Codex”.
The author announced it on X at 2026-10-16T03:27:40Z
(<https://x.com/ofitzharding/status/2110935681597874374>), retained in the packet, and
asked for its registration in issue #640 at 03:41:08Z. T-194 records the claim at V0/C0,
pending a mathematical review and a complete build.

## Daniil Ostashev’s and Rio Calle’s certificates, 12 October 2026

**[Ostashev records 2026-10-12]**: Daniil Ostashev’s exact rational certificates for n =
175, 232 and 264, compositions with his new 38-square rectangle, pinned at
`a8db6ff941fc93d1d68d4d7aed90bb2a18a3a41f` and retained as the source wrote them under
its MIT licence; [packet](web/dostashev-records-2026-10-12/README.md).
Both project exact routes accept all three and refuse all six controls, and a third
exact route agrees and held every retained file to its pinned bytes.
T-158 records the sides at V3/C3 on the
[review of 12 October](../../docs/project/reviews/review-2026-10-12-upper-bound-imports-528-529.md),
and the cases at all three hold them as the house since 12 October 2026. The issue
states that AI agents wrote and ran the search, composition and verification code.

**[Calle n102 2026-10-12]**: Rio Calle’s decimal layout for n = 102, another arrangement
of Ryan Xu’s design, pinned at `831368623f2d4dcef2e9434fd85c3e154083c97d`, kept as an
exact certificate derived here, no upstream byte retained;
[packet](web/riocalle-n102-2026-10-12/README.md).
Both project exact routes accept the derived certificate and refuse both controls, and
the third exact route agrees and derived it again from the layout at the pin.
T-159 records the side at V3/C3 on the same review; the case at 102 holds a smaller
certificate (T-146) and is unchanged.
Claude assistance disclosed.

## Evan Daniel’s n = 154 certificate, 12 October 2026

**[Daniel n154 2026-10-12]**: Evan Daniel’s exact rational certificate for n = 154,
pinned at `597e660c9a078a552991ab893cda3ab693cb5ac8`, retained as the source wrote it
under its MIT licence with the regularized drawing of the same packing beside it;
[packet](web/evand-n154-2026-10-12/README.md).
Both project exact routes accept it and refuse its two controls, and the third exact
route agrees and held the retained file to its pinned bytes.
T-160 records the side at V3/C3 on the
[review of 12 October](../../docs/project/reviews/review-2026-10-12-upper-bound-import-552.md),
and the case at 154 holds it as the house since 12 October 2026, its start credited to
Francisco Couzo’s 5 October packing of 155 squares as the author asks.
Claude assistance disclosed.

## Evan Daniel’s s(29) polynomial and grade-C local minima, 12 October 2026

**[Daniel exact and local reports 2026-10-12]**: two exact reports that Evan Daniel’s
evand/square-packing carried at `ad86d42d0f743076d735036702ba04a41ce24a8c` on no issue,
tracked on #545: the minimal polynomial, of degree 7213, of the s(29) record side, and
Theorem C with `gradec.py`, a certificate of local minimality modulo exact flat motions,
reported VALID at 233 configurations of field degree at most 4;
[packet](web/evand-exact-and-local-reports-2026-10-12/README.md).
The data release `exact-data-2026-10-12` that #545 asked for is the sibling
[packet](web/evand-exact-data-2026-10-12/README.md): the s(29) polynomial archive pinned
by digest, the grade-C certificates retained as published, and the 233 exact forms those
certificates read. The
[review of 23 October](../../docs/project/reviews/review-2026-10-23-evand-grade-c-theorem-c.md)
found Theorem C true under its hypotheses, repaired a gap in its proof, and decided all
233 configurations again with a checker written here.
Neither report bounds anything.
The s(29) polynomial is registered as T-246, the exact side of the record configuration,
and the packet retains the first post of its announcement on X of 13 October; the
grade-C report is not registered yet.
MIT; Claude assistance disclosed.

## E. Summins’ stratification series, 12 October 2026

**[Summins stratification series 2026-10-12]**: the outreach series of E. Summins’ n =
11 lab, issues #521 to #527, at Esummins/packing
`651a9a54688341880e9c0dc9fcfc19f2c04cd3cb`: the simple-square stratification and its n =
11 Lean layer, a census at the n = 17 and n = 19 windows, a conjecture, structural
theorems, a toolkit, and a third party’s re-run of Overbeck’s certificate for T-037;
[packet](web/esummins-packing-2026-10-12/README.md).
No bound is claimed, and none is registered; the T-037 re-run is recorded beside its
rung as the lab’s report, and its spot check was re-run here.
Code MIT, documents and data CC BY 4.0; the lab states that AI agents (Claude) produced
its work under the PI’s direction.

## Benjamin Greff’s certificate for s(76) = 9, 14 October 2026

**[bengreff s76 certificate 2026-10-14]**: Benjamin Greff’s (GitHub bengreff) mixed
cover for $s(76) \ge 9$, hence $s(76) = 9$ with the $9 \times 9$ grid: 41,633 points and
9,744 segments of $[0,9]^2$ in Evan Daniel’s `mixed 1` format, total
$3788361049/50000000 < 76$, exactly D4-invariant.
It is pinned in [bengreff/s76-certificate](https://github.com/bengreff/s76-certificate)
at `1cb924fa2fb7e8e30d8ddeb9b5e0dfcfae4f9f1f`, committed on 14 October 2026, and
retained whole; [packet](web/bengreff-s76-certificate-2026-10-14/README.md).
MIT licence. The source decides the covering statement with two of Daniel’s checkers
pinned at evand/square-packing `b91d70b6`: `zmx2` on 8,096 of the 8,100 root cells of
the D4 region and `zm_mixed.py` on the 64 cells that tile the other four.
Its Lean wrapper on Daniel’s `Sqpack` takes that statement as a hypothesis.
Its README credits Evan Daniel for the method, the format, the checkers and the Lean
library, and Hosono for the $s(59) = 8$ cover reused in the corners and the
band-insertion construction, and says the search, LP and verification pipeline “were
built and run with Claude (Anthropic) as an AI assistant” under the author’s direction.
The author asked for its registration in issue #594 on 14 October 2026.

## The Intake of 14 October 2026

The packets the per-count ledger of 14 October records, registered in report order as
T-161 to T-184 with their beyond-horizon rows.

**[Couzo certificates 2026-10-12]**: Francisco Couzo’s exact rational certificates for n
= 156, 176, 237, 271, 338, 344, 375, 376 and 378, pinned at
`0fa0e0de2ef0b414655e871b1baffcfe0d33c815`, retained as the source wrote them;
[packet](web/couzo-certificates-2026-10-12/README.md).
Both project exact routes accept all 9 replayed certificates and refuse all 18 controls.
T-161 records the in-horizon sides at V0/C0, pending independent review and adoption.
The n = 338, 344, 375, 376 and 378 sides lie beyond the case corpus and are tracked as
beyond-horizon rows.

**[Ostashev compositions 2026-10-12]**: Daniil Ostashev’s exact rational certificates
for n = 129, 204 and 303, pinned at `fe43a64ecf2581cdbd11830e8a5be0989746c5d3`, retained
as the source wrote them; [packet](web/dostashev-compositions-2026-10-12/README.md).
Both project exact routes accept all 3 replayed certificates and refuse all 6 controls.
T-162 records the in-horizon sides at V0/C0, pending independent review and adoption.

**[PingYou n302 certificate 2026-10-12]**: PingYou Ltd’s exact rational certificate for
n = 302, pinned at `5a86ac3ec09beae5f11e2a8f7115954e76fa616a`, kept as derived exact
facts, no upstream byte retained;
[packet](web/pingyou-n302-certificate-2026-10-12/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-164 records the in-horizon side at V0/C0, pending independent review and adoption.

**[Couzo certificates 2026-10-13]**: Francisco Couzo’s exact rational certificates for n
= 154, 176, 211, 241, 302, 339, 344, 375, 376, 378, 379, 380, 381 and 382, pinned at
`b85dee2b964e7f7fb9f765227e60c44cdcd3aa4d`, retained as the source wrote them;
[packet](web/couzo-certificates-2026-10-13/README.md).
Both project exact routes accept all 14 replayed certificates and refuse all 28
controls. T-165 and T-182 record the in-horizon sides at V0/C0, pending independent
review and adoption.
The n = 339, 344, 375, 376, 378, 379, 380, 381 and 382 sides lie beyond the case corpus
and are tracked as beyond-horizon rows.

**[PingYou n153 refinement 2026-10-12]**: PingYou Ltd’s exact rational certificate for n
= 153, pinned at `431186b6c20d444b26b5d321a1cd85d2f2d63274`, kept as derived exact
facts, no upstream byte retained;
[packet](web/pingyou-n153-refinement-2026-10-12/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-166 records the in-horizon side at V0/C0, pending independent review and adoption.

**[PingYou n207 refinement 2026-10-12]**: PingYou Ltd’s exact rational certificate for n
= 207, pinned at `10418630bfb00853a539ad7ad9908b2d746147c0`, kept as derived exact
facts, no upstream byte retained;
[packet](web/pingyou-n207-refinement-2026-10-12/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-167 records the in-horizon side at V0/C0, pending independent review and adoption.

**[PingYou n146 refinement 2026-10-12]**: PingYou Ltd’s exact rational certificate for n
= 146, pinned at `820b9ffb11dd602d735f7a03cd472db98a2d3bb6`, kept as derived exact
facts, no upstream byte retained;
[packet](web/pingyou-n146-refinement-2026-10-12/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-168 records the in-horizon side at V0/C0, pending independent review and adoption.

**[PingYou n261 refinement 2026-10-12]**: PingYou Ltd’s exact rational certificate for n
= 261, pinned at `e70342d149f9363b32ef6043ecfa8d0e0c4b51aa`, kept as derived exact
facts, no upstream byte retained;
[packet](web/pingyou-n261-refinement-2026-10-12/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-169 records the in-horizon side at V0/C0, pending independent review and adoption.

**[PingYou n105 refinement 2026-10-12]**: PingYou Ltd’s exact rational certificate for n
= 105, pinned at `260aaf50230483654802790589c2dfce73237604`, kept as derived exact
facts, no upstream byte retained;
[packet](web/pingyou-n105-refinement-2026-10-12/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-170 records the in-horizon side at V0/C0, pending independent review and adoption.

**[PingYou n272 refinement 2026-10-12]**: PingYou Ltd’s exact rational certificate for n
= 272, pinned at `260aaf50230483654802790589c2dfce73237604`, kept as derived exact
facts, no upstream byte retained;
[packet](web/pingyou-n272-refinement-2026-10-12/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-171 records the in-horizon side at V0/C0, pending independent review and adoption.

**[Couzo issue-583 certificates 2026-10-13]**: Francisco Couzo’s exact rational
certificates for n = 154, 211, 241, 339, 379, 380 and 382, pinned at
`45966700cf15d3f42e064fd6da51fcb9a5def2be`, retained as the source wrote them;
[packet](web/couzo-issue583-2026-10-13/README.md).
Both project exact routes accept all 7 replayed certificates and refuse all 14 controls.
T-172 and T-181 record the in-horizon sides at V0/C0, pending independent review and
adoption. The n = 339, 379, 380 and 382 sides lie beyond the case corpus and are tracked
as beyond-horizon rows.

**[Mishapolk exact certificates 2026-10-12]**: Mykhailo Polkovskyi’s exact rational
certificates for n = 103, 153, 207, 209, 258 and 270, pinned at
`336bdf5efab4784e54e0ac32edf3ed12f9c8af7e`, kept as derived exact facts, no upstream
byte retained; [packet](web/mishapolk-exact-certificates-2026-10-12/README.md).
Both project exact routes accept all 4 replayed certificates and refuse all 8 controls.
T-173 records the in-horizon sides at V0/C0, pending independent review and adoption.

**[PingYou PR 574 certificates 2026-10-13]**: PingYou Ltd’s exact rational certificates
for n = 28, 37, 39, 41, 50, 55, 68, 69, 71, 83, 84, 86, 87, 88, 102, 103, 105, 106, 108,
110, 123, 126, 127, 128, 129, 130, 131, 132, 146, 152, 155, 156, 171, 172, 175, 176,
177, 179, 180, 181, 182, 198, 199, 204, 205, 206, 208, 209, 210, 211, 228, 230, 232,
235, 236, 237, 238, 239, 240, 241, 258, 259, 261, 263, 264, 266, 267, 268, 269, 270,
271, 272, 273, 292, 293, 295, 297, 300, 301, 303, 304, 305, 306, 307 and 308, pinned at
`4c319c24a6217dbbbf05e79ebb7e2dc5be0a2cde`, kept as derived exact facts, no upstream
byte retained; [packet](web/pingyou-pr574-certificates-2026-10-13/README.md).
Both project exact routes accept all 64 replayed rational certificates and refuse all
128 controls; sqpack’s exact witness verifier accepts the four algebraic ones over their
fields and refuses their eight controls; and check --replay decided every recorded count
again. T-174 records the in-horizon sides at V0/C0, pending independent review and
adoption.

**[Ostashev merged bands 2026-10-13]**: Daniil Ostashev’s exact rational certificates
for n = 176, 211, 241 and 304, pinned at `b909e1b74cda50906e12b4373e010ddee39e47e4`,
retained as the source wrote them;
[packet](web/dostashev-merged-bands-2026-10-13/README.md).
Both project exact routes accept all 4 replayed certificates and refuse all 8 controls.
T-175 records the in-horizon sides at V0/C0, pending independent review and adoption.

**[Mishapolk records 2026-10-14]**: Mykhailo Polkovskyi’s exact rational certificates
for n = 68, 70, 84, 86, 88, 102, 103, 105, 106, 108, 110, 123, 126, 127, 129, 130, 131,
132, 146, 152, 153, 154, 155, 156, 172, 175, 176, 177, 179, 180, 181, 182, 199, 204,
206, 207, 208, 209, 210, 211, 228, 232, 236, 237, 238, 239, 240, 241, 258, 259, 261,
263, 264, 266, 267, 268, 269, 270, 271, 272, 273, 292, 295, 297, 301, 302, 303, 304,
305, 306, 307 and 308, pinned at `46f638ce0537beeb1bad24242c6a3d357eecd9ee`, kept as
derived exact facts, no upstream byte retained;
[packet](web/mishapolk-records-2026-10-14/README.md).
Both project exact routes accept all 3 replayed certificates and refuse all 6 controls.
T-183 records the in-horizon sides at V0/C0, pending independent review and adoption.

**[Daniel compositions 2026-10-13]**: Evan Daniel’s exact rational certificates for n =
339, 364 and 375, pinned at `231d41df7a03fccd89aa6e9ef5a540348a8214cc`, retained as the
source wrote them; [packet](web/evand-compositions-2026-10-13/README.md).
Both project exact routes accept all 3 replayed certificates and refuse all 6 controls.
The n = 339, 364 and 375 sides lie beyond the case corpus and are tracked as
beyond-horizon rows.

**[Daniel fresh compositions 2026-10-14]**: Evan Daniel’s exact rational certificates
for n = 365, 370 and 460, pinned at `622cd2e21407700fe8d5ac5943af820725107921`, retained
as the source wrote them; [packet](web/evand-fresh-compositions-2026-10-14/README.md).
Both project exact routes accept all 3 replayed certificates and refuse all 6 controls.
The n = 365, 370 and 460 sides lie beyond the case corpus and are tracked as
beyond-horizon rows.

## The Evening Intake of 14 October 2026

The two packets of the evening intake lane, registered in report order on 15 October as
T-186 and T-187, after Francisco Couzo’s 175 (T-185, above).

**[Mishapolk KKT refinements 2026-10-14]**: Mykhailo Polkovskyi’s exact rational
certificates for n = 129, 154, 156, 175, 176, 204, 232, 264, 271, 302, 303 and 304,
pinned at `70a033f0ecfa9e643cd5fb5dbac190cb7f4ffb94`, kept as derived exact facts, no
upstream byte retained; [packet](web/mishapolk-kkt-refinements-2026-10-14/README.md).
Both project exact routes accept all 24 replayed certificates and refuse all 48
controls. T-186 records the twelve in-horizon sides below every earlier report at their
counts at V0/C0, each a measured refinement of the certificate it tightens, pending
independent review and adoption; at the commit’s other twelve counts PR #574’s
certificates are smaller, and they are not recorded.

**[Daniel n146 2026-10-14]**: Evan Daniel’s exact rational certificate for n = 146,
pinned at `e006ce6230f2240457b083199755a3a5d287692c`, retained as the source wrote it;
[packet](web/evand-n146-2026-10-14/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-187 records the side, a new packing below every report at 146, at V0/C0, pending
independent review and adoption.
Claude assistance disclosed.

## The Intake of 15 October 2026

The five packets of the 15 October intake, registered in report order as T-188 to T-192.
A certificate published in a watched repository with no issue is a report from its first
commit.

**[Couzo verified bounds 2026-10-14]**: Francisco Couzo’s verified-bounds index, pinned
at `487b05809099d8f7d006aaeb6bfc1ebe95cb8d0d` and published with no issue: the exact
rational certificate for n = 211, retained as the source wrote it, and 296 certificates
beyond the case corpus, pinned by digest as bulk data and not retained;
[packet](web/couzo-verified-bounds-2026-10-14/README.md).
Both project exact routes accept the 211 certificate and refuse both controls.
T-188 records the side, 9.29e-6 below issue 586’s, at V0/C0, pending independent review
and adoption. 252 of the 296 are beyond-horizon rows of the source register, and the
author’s later `4e4c8ce` index, not yet recorded (think-yfoo), is smaller at the 238 of
them still current; 812 and 930 are not recorded, and the 42 above Göbel’s classical
constructions wait on the owner’s answer on #613. The pinned files state nothing about
AI assistance; the author’s issues of 13 and 14 October disclose OpenAI Codex and Claude
Code assistance. The history walk of Couzo’s watched publications records the `4e4c8ce`
index ([packet](web/couzo-index-2026-10-15/README.md)), and 199 of the 252 rows name it
as the report that beat them first, 64 of them current before that walk.

**[Couzo certificates 2026-10-14]**: Francisco Couzo’s exact rational certificates for n
= 237, 339, 342, 382, 409, 419, 450, 461, 542, 552, 599, 648, 649, 651, 703, 757, 804,
812, 930, 931, 992, 993 and 994, pinned at `43ac7d29cfeb7b71ea1eb09939cb30b9f71850f2`,
retained as the source wrote them;
[packet](web/couzo-certificates-2026-10-14/README.md).
Both project exact routes accept all 23 replayed certificates and refuse all 46
controls. T-189 records the 237 side at V0/C0, pending independent review and adoption,
and the 15 sides from 339 to 804 are beyond-horizon rows.
The seven at 703, 812, 930, 931, 992, 993 and 994 are Kevin Fang’s composites byte for
byte, which the issue credits to him; they tie his earlier rows and are not recorded as
Couzo’s. OpenAI Codex and Claude Code assistance disclosed.

**[Couzo n237 2026-10-15]**: Francisco Couzo’s exact rational certificate for n = 237,
first committed with no issue and pinned at `58a783368d4b7e70bb800f0009ea9ca03e578739`,
retained as the source wrote it; [packet](web/couzo-n237-2026-10-15/README.md).
Both project exact routes accept the 1 replayed certificate and refuse both controls.
T-190 records the side, 2.40e-11 below T-189, at V0/C0, pending independent review and
adoption. The pinned files state nothing about AI assistance; #607, the day before,
discloses OpenAI Codex and Claude Code assistance.

**[bengreff s95 certificate 2026-10-15]**: Benjamin Greff’s (GitHub bengreff) mixed
cover for $s(95) \ge 10$, hence $s(95) = 10$ with the $10 \times 10$ grid: 48,352 points
and 11,438 segments of $[0,10]^2$ in Evan Daniel’s `mixed 1` format, total
$3791753447/40000000 < 95$, exactly D4-invariant.
It is pinned in [bengreff/s95-certificate](https://github.com/bengreff/s95-certificate)
at `dd7297d06adc664268c65005369b895e4ded7547`, committed on 15 October 2026, and
retained whole; [packet](web/bengreff-s95-certificate-2026-10-15/README.md).
MIT licence. The source decides the covering statement with two of Daniel’s checkers
pinned at evand/square-packing `b91d70b6`: `zmx2` on 9,981 of the 10,000 root cells of
the D4 region and `zm_mixed.py` on the 304 cells that tile the other 19. Its Lean
wrapper on Daniel’s `Sqpack` takes that statement as a hypothesis.
Its README credits Evan Daniel for the method, the format, the checkers and the Lean
library, and wand125 for the $s(59) = 8$ cover reused in the corners and the
band-insertion construction, and says the search, LP and verification pipeline “were
built and run with Claude (Anthropic) as an AI assistant” under the author’s direction.
The author asked for its registration in issue #610 on 15 October 2026; T-191 records it
at V0/C0.

**[Khalili Gharabaghi s44 cover 2026-10-29]**: Mohsen Khalili and Sara Gharabaghi’s
(GitHub moh63-dev) closed mixed cover for $s(44) \ge 7$, hence $s(44) = 7$ with the
$7 \times 7$ grid: 15,525 points and 3,912 segments of length $1/50$ on the interior
grid lines of $[0,7]^2$ in Evan Daniel’s mixed format v1, total
$2199755099/50000000 < 44$, D4-invariant.
It is pinned in [moh63-dev/s44-equals-7](https://github.com/moh63-dev/s44-equals-7) at
`b5b1bc9d7354a8f62efcb6b7abeb30d1eb576aaf` (v1.1, 29 October 2026; the certificate was
first committed on 26 October in v1.0) and retained whole but for `.gitignore`;
[packet](web/moh63-dev-s44-equals-7-2026-10-29/README.md).
MIT licence for the scripts, the certificate CC0. The source decides the covering
statement with Daniel’s `zmx2` at evand/square-packing `659ee62`, over the D4 region and
the unreduced pose space, and reports his `zm_mixed.py` over the D4 region as well.
Its README credits Daniel for the method, the format, the checkers and the $s(45) = 7$
cover it started from, Burns and Massaccesi for LP-weighted exact covers and Hosono for
public mixed-cover certificates, and says the search, the certificate, the separation
tool and the verification runs “were produced with Claude (Anthropic) under our
direction”. The authors asked for its registration in issue #842 on 26 October 2026;
T-252 records it.

**[Khalili Gharabaghi k2m5 family 2026-11-13]**: Mohsen Khalili and Sara Gharabaghi’s
(GitHub moh63-dev) $s(k^2 - 5) = k$ for every $k \ge 7$. The cases $k = 7, 8, 9$ are the
$s(44)$, $s(59)$ and $s(76)$ certificates (theirs, Hiroaki Hosono’s and Benjamin
Greff’s); every $k \ge 10$ is one family of measures $\mu_k$ on $[0,k]^2$, a corner
module, a period-1 wall pattern of depth 4 and Lebesgue measure in the middle, of total
$k^2 - 4D$ with $D = 1340566927759/10^{12} > 5/4$, reduced by locality to the board
$\mu_{11}$, `certificate/sol_exact_box11.txt`. It is pinned in
[moh63-dev/k2m5-family](https://github.com/moh63-dev/k2m5-family) at
`2c0b1b9979bcb67d92eb215366dc5ee19286c1d8` (13 November 2026, the repository’s one
commit) and retained but for `.gitignore` and the 8.7 MB `tight_tile/cov.tar.xz`, which
is pinned by digest; [packet](web/moh63-dev-k2m5-family-2026-11-13/README.md).
MIT licence; the README adds CC BY 4.0 for text and data.
The paper is archived as
[10.5281/zenodo.24237740](https://doi.org/10.5281/zenodo.24237740), and release v1.1,
whose certificate is the pin’s, as
[10.5281/zenodo.24237941](https://doi.org/10.5281/zenodo.24237941); its `LICENSE` grants
MIT for the code and CC BY 4.0 for the text and data.
The source decides the board with Daniel’s `zmx2` (first-order, D4-reduced) on 12,024 of
12,100 roots, with `zmx2` and his `qx2_zm.py` on root 9632, and with its own Tight-Tile
Lemma and checker on the other 75; its Lean reduction `k2m5_of_valid11` takes the
board’s validity as a hypothesis.
Its paper thanks Daniel for the linear program, checkers, format and Lean reductions it
builds on, Hosono and Greff for their public certificates and the Squares Project for
its records, and says the search, the certificate, the Tight-Tile checker and its proof,
and the verification runs “were produced with Claude (Anthropic) under the authors’
direction”. The authors asked for its registration in issue #973 on 14 November 2026.

**[evand square-packing 2026-10-24]**: Evan Daniel’s repository at `659ee62e`, the
commit Khalili and Gharabaghi’s releases pin for `zmx2` and `qx2_zm.py`. Only
`search/zeromargin.py` (`3cb95fb7`), which `qx2_zm.py` imports there and no earlier
packet holds, `LICENSE` and `CREDITS.md` are retained; the other checker files are
byte-identical to copies earlier evand packets keep and are pinned to them;
[packet](web/evand-square-packing-2026-10-24/README.md).
MIT.

**[Özden s94 dilation 2026-11-03]**: Doğa Özden’s certificate for
$s(94) \ge 1993/200 = 9.965$: Hiroaki Hosono’s `mixed_n94_L995` rectangle measure
(T-091) with every coordinate multiplied by $\lambda = 1993/1990$ and the masses
unchanged, total $9399999/100000 < 94$, core side $19884161/19900000$, on a net it
declares of 600 half-angle directions of step $83/120000$. It is pinned in
[kenaznia-doga/s94-lower-bound](https://github.com/kenaznia-doga/s94-lower-bound) at
`9d76ad5549e99e952c899462b36d2bd765517969` (3 November 2026, the repository’s one
commit) and retained whole but for `.gitignore`;
[packet](web/ozden-s94-lower-bound-2026-11-03/README.md).
Its certificate, receipts, data and write-ups are published under CC BY 4.0 and its code
under the MIT licence, by the `LICENSE.md` the lab added at `484ad20f` on 4 November
2026, the pin’s one successor, which the packet retains; until then it was retained on
the presumption of permission the author’s submission carries.
The source decides it with this repository’s `sqverify-fast`, unmodified, at all 600
directions, and reports an exact-integer second checker written for it by an OpenAI
Codex agent, with that agent’s review of the argument.
Its README credits the measure, the format and the method to Hosono after Tokoharu,
declared nets to issue #366 and the dilation to this repository’s T-022 and T-024, and
says Claude (Anthropic) agents in the author’s research lab found the dilation, built
the certificate, ran the checks and drafted the write-up under his direction.
The issue asking for its registration, #890 of 3 November 2026, was posted on his behalf
by his AI agent’s account, `kenaznia-doga`; T-262 records it.
This repository’s census replayed it at all 600 directions on 3 November and its
whole-net control passed on 4 November, so T-262 is `V3/C3`, reproduced with the
producer’s code, and n = 94’s verified lower bound was $1993/200$ until T-266 (5
November 2026).

**[Özden s94 lower bound 2026-11-05]**: Doğa Özden’s certificate for
$s(94) \ge 2493/250 = 9.972$: the same measure of Hosono’s with every coordinate
multiplied by $\lambda = 4986/4975$ and the masses unchanged, core side
$24872661/24875000$, on a net it declares of 4,972 half-angle directions of step
$1/12000$. It is pinned in
[kenaznia-doga/s94-lower-bound-9972](https://github.com/kenaznia-doga/s94-lower-bound-9972)
at `7d21f9bdf707102dd4ebf47e52f81b502a01004d` (5 November 2026, the repository’s one
commit) and retained whole but for `.gitignore` and the copy of Hosono’s candidate this
repository already keeps; [packet](web/ozden-s94-lower-bound-9972-2026-11-05/README.md).
Its certificates, witnesses, receipts, data and write-ups are published under CC BY 4.0
and its code under the MIT licence, by the same `LICENSE.md` as the 3 November
repository’s. The lab’s receipts of this repository’s `sqverify-fast`, unmodified, cover
all 4,972 directions, assembled from six native runs, with a 99/100 mass control at two
directions. Its README credits the measure to Hosono after Tokoharu and the declared
nets, the verifier, its review and T-262 to Joshua Levy and this project, and says AI
agents in the author’s lab, Claude and OpenAI Codex agents, constructed and rescaled the
certificate, ran the checks, audited the receipts and prepared the submission under his
direction. The issue asking for its registration, #910 of 5 November 2026, was posted on
his behalf by his AI agent’s account, `kenaznia-doga`; T-266 records it.
This repository’s census replayed it at all 4,972 directions on 5 November and its
whole-net control passed the same day, so T-266 is `V3/C3`, reproduced with the
producer’s code, and n = 94’s verified lower bound is $2493/250$.

**[wand125 continuous n28 2026-10-15]**: Hiroaki Hosono’s (wand125’s) continuous-pose
certificate for $s(28) > 1149/200 = 5.745$, pinned at
`8530bafb03d48444f30f241fbc1f29f01cd7c96c` in
[wand125/square-packing](https://github.com/wand125/square-packing) with no issue: 884
rectangle orbits of mass $2799999/100000$, every square of side $499/500$ at every angle
reported to capture mass at least 1, decided at the source by `sqverify_continuous` v4
and by `contpose_check3` around Guzhou0806’s T-145 kernels;
[packet](web/wand125-continuous-n28-2026-10-15/README.md).
The directory’s MIT documents and `check2`’s source are retained, and the release asset
is pinned by size and SHA-256 and kept outside Git.
T-192 records the claim, after T-142, pending a complete replay; T-142 holds both lower
lanes at n = 28 since its adoption in the pass of 17 November.
The source says parts of the work were produced with AI assistance under human
direction.

## The Intake of 16 October 2026

**[Daniel exact current records 2026-10-16]**: Evan Daniel’s exact algebraic sides of
the record’s best-known packings at 23 counts, each the one root of an integer
polynomial of degree 2 to 41 in a rational interval, realised by an exact configuration
over a number field, pinned at `7d1407a0b66c46e32cdbcbd5619586fe2bdd52a1` and asked for
in issue #639. 19 of the 23 data files are retained as their upstream gzip and the four
largest are pinned by size and SHA-256;
[packet](web/evand-exact-cur-2026-10-16/README.md).
The source’s `verify_exact.py`, read and run here from the retained copy, accepts all 23
and refuses every mutated control.
T-193 records the 16 counts the
[16 October ledger](../campaign/issue-intake/upper-bounds-20261016/README.md) records,
below every earlier report there, at V0/C0, pending review and adoption; at 51, 70, 153
and 207 the side ties a side the record holds, and at 172, 263 and 297 PR #574’s
rational certificates are smaller.
Claude assistance disclosed.

**[PingYou PR 622 certificate 2026-10-15]**: PingYou Ltd’s exact rational certificate
for n = 29, a refinement of Thomas Schadt’s packing, improved by David Ellsworth, pinned
at `31155575ce1e6b461f77bfc9f3e201adf101115b` with its release asset pinned by size and
SHA-256, kept as a derived exact fact, no upstream byte retained;
[packet](web/pingyou-pr622-certificate-2026-10-15/README.md).
Both project exact routes accept it and refuse both controls, and the 16 October review
accepted it for finite feasibility.
T-195 records it at V3/C3, 1.57e-36 below T-155, by exception in the
[per-count ledger](../campaign/issue-intake/upper-bounds-n29-20261016/README.md), on the
owner’s standing house rule (PR #660), pending adoption.
The author says its submissions are assisted by PingYou Ltd’s PY agentic offering.

## T-174 Adoption Integration Diagnostic, 19 October 2026

The
[retained diagnostic packet](web/t174-adoption-integration-diagnostic-2026-10-19/README.md)
keeps the exact source, JSON output, README and local review of the prospective 37-count
T-174 adoption. It is an unregistered integration diagnostic cited by no evidence entry;
it adds no result, rung or geometric replay.
Its historical custody observation leaves the fresh 66-house custody gate open.

## wand125’s Continuous-Angle Verifier, 12 October 2026

**[wand125 sqverify continuous 2026-10-12]**: Hiroaki Hosono’s (wand125’s)
`sqverify_continuous`, this repository’s `sqverify_fast` crate with a continuous-angle
mode that checks a rectangle-density certificate at every angle and every centre and
concludes $s(n) > L/B$, pinned at `f30cc2cf` (v3, the version the source’s n = 40
examples ran) and its child `d4a19815` (v4, the first program of
**[wand125 continuous n28 2026-10-15]**), both of 12 October 2026, in
[wand125/square-packing](https://github.com/wand125/square-packing/tree/d4a19815e2b0cca5faa562f00c7a80b93d3402ef/tools/sqverify_continuous);
packets [v4](web/wand125-sqverify-continuous-v4-2026-10-12/README.md) and
[v3](web/wand125-sqverify-continuous-v3-2026-10-12/README.md).
It is independent code with the same method as Guzhou0806’s T-145 kernel, whose author
read that kernel before writing it, and it keeps this repository’s interval, exact, axis
and oracle modules byte for byte.
The
[soundness review of 23 October 2026](../../docs/project/reviews/review-2026-10-23-wand125-sqverify-continuous-soundness.md)
found no blocking defect; no complete run of it has been replayed here.

## Exact rational certificate for 232 squares

**[de Winter n232 rational certificate 2026-11-21]** records Joost de Winter’s
[submission](https://github.com/jlevy/squares/issues/1062) after Kodaj and JoeGun, using
Alex Chilton’s compilation.
The
[original fact and exact replay](web/de-winter-1060-1063-2026-11-21/n232/review/README.md)
support [T-340](../frontier/RESULTS.md).
The maintained writer adopted the original exact source as T-340 on 22 November 2026,
with complete native exact jobs and the independent review retained.

## Exact number-field realizations and side identities (#1061)

**[de Winter exact constructions 1061 2026-11-21]** records Joost de Winter’s
[submission](https://github.com/jlevy/squares/issues/1061) of twelve exact irreducible
number-field realizations (eleven requested counts `109, 129, 172, 175, 199, 237, 262,
268, 269, 292, 295` of degrees 5–12 and degree 44 at `n = 109`, plus dependency-only
`259`) and three exact construction-side identities (`L199 = L172 + 1`,
`L268 = L129 + 5`, `L292 = L259 + 1`), retained in
[`web/de-winter-1060-1063-2026-11-21/algebraic/`](web/de-winter-1060-1063-2026-11-21/README.md).
The clean-room exact $\mathbb{Q}[t]/(f)$ review programs and receipts live in
[`web/de-winter-1061-review-2026-12-07/`](web/de-winter-1061-review-2026-12-07/README.md)
and support [T-371](../frontier/RESULTS.md).

## Supplementary exact rational enclosures (#1063)

**[de Winter rational enclosures 1063 2026-11-21]** records Joost de Winter’s
[submission](https://github.com/jlevy/squares/issues/1063) of 13 supplementary exact
rational enclosures ($n = 105, 127, 130, 156, 180, 182, 260, 270, 272, 299, 304, 307,$
and $308$) tightening the standing register houses by $10^{-16}$ to $10^{-13}$ while
keeping every 12-place upward ceiling and standing construction credit unchanged.
The
[clean-room exact review](web/de-winter-1060-1063-2026-11-21/supplements/review/README.md)
and per-count native exact GMP receipts support [T-369](../frontier/RESULTS.md).
The maintained writer adopted the 11 improving houses ($105, 130, 156, 180, 182, 260,
270, 272, 299, 304,$ and $307$) as T-369 on 7 December 2026, staging $n = 127$ under
`think-3iqa` while $n = 308$ remains housed on T-354.

## Project Regularization Certificates

- **[squares project regularized n127 2026-11-23]** records the
  [exact refinement at 127 squares](../cases/register_candidates/think-4z8z-2026-11-23/README.md).
- **[squares project regularized n305 2026-11-23]** records the
  [exact refinement at 305 squares](../cases/register_candidates/think-huum-2026-11-23/README.md).
- **[squares project regularized n72 2026-12-27]** records the
  [exact regularization at 72 squares](../cases/register_candidates/think-vaoh-2026-12-27/README.md).

## Exact side polynomials for 83, 84, and 86 squares

**[de Winter n83 n84 n86 exact sides 2026-12-02]** records Joost de Winter’s
[submission](https://github.com/jlevy/squares/issues/1128) pinning exact minimal
polynomials and full symmetric Galois groups for the registered packings at $n = 83$
(degree 672, $S_{672}$, matching Allen Chang’s SVG polynomial), $n = 84$ (degree 640,
$S_{640}$), and $n = 86$ (degree 258, $S_{258}$), supporting `T-359`, `T-360`, and
`T-361` at `V3/C1`
([packet](web/de-winter-n83-n84-n86-exact-sides-2026-12-02/README.md)); the 2.59 MiB
attachment archive is pinned by SHA-256 only under OR-18, and non-MIT `n83/original.svg`
is not copied into Git.

## Cut-and-Insert Lower Bounds (n = 53–133), 5 December 2026

**[de Winter cut lower bounds 2026-12-05]** records Joost de Winter’s eight strict
rational lower bounds at $n \in \{53, 55, 56, 57, 58, 93, 132, 133\}$ submitted in
[jlevy/squares#1134](https://github.com/jlevy/squares/issues/1134) at
`JoostdeWinter/square-packing@8f472738aecd880d0e93445145a970d343331477` (MIT),
digest-pinned under OR-18 in
[web/de-winter-n53-n133-cut-lower-bounds-2026-12-05/](web/de-winter-n53-n133-cut-lower-bounds-2026-12-05/README.md),
with the Stage 4 clean-room review packet in
[web/de-winter-1134-review-2026-12-06/](web/de-winter-1134-review-2026-12-06/README.md),
supporting [T-362](../frontier/RESULTS.md).

## Derived Lower Bounds (n = 110–112, 122–126), 28 November 2026

**[He derived lower bounds 2026-11-28]** records Jiahao He’s (`Grotex`) eight derived
rational lower bounds at $n \in \{110, 111, 112, 122, 123, 124, 125, 126\}$ submitted in
[jlevy/squares#1116](https://github.com/jlevy/squares/issues/1116) from `T-327`
monotonicity and the unconditional one-layer L-extension contrapositive on `T-179`,
digest-pinned without redistributing unlicensed CSV bytes in
[web/grotex-1116-derived-lower-2026-11-28/](web/grotex-1116-derived-lower-2026-11-28/README.md),
with the Stage 4 clean-room verification packet in
[web/grotex-1116-review-2026-12-07/](web/grotex-1116-review-2026-12-07/README.md),
supporting [T-365](../frontier/RESULTS.md).

## Dilated rectangle-measure lower bound for 31 squares

**[wlo2 n31 lower bound 2026-11-26]** records `wlo2`’s
[submission](https://github.com/jlevy/squares/issues/1112) after Hosono, Tokoharu,
Özden, and Levy (`wlo2/s31-lower-bound-5978` at
`e637aa6afdc1a645b2c850655fce5752f63303c4`, MIT / CC BY 4.0): Hiroaki Hosono’s
`mixed_n31_L59775` (T-232) dilated by `11956/11955` onto a 5,925-direction declared net
with an enlarged core `99993/100000`, reporting $s(31) \ge 2989/500 = 5.978$. The
[source packet](web/wlo2-n31-lower-5978-2026-11-26/README.md) retains
`candidate.json.gz` (32 KiB) and metadata while pinning bulk receipt archives by SHA-256
under `OR-18`, and the [review packet](web/wlo2-n31-1112-review-2026-12-07/README.md)
holds the Stage 4 clean-room programs and JSON receipts supporting
[T-366](../frontier/RESULTS.md) (`V0/C1`).

## wlo2’s Exact Optimality Proof for 27 Squares, 2 December 2026

**[wlo2 s27 exact proof 2026-12-02]** records `wlo2`’s computer-assisted proof of
$s(27) = 5 + \sqrt{2}/2$
([jlevy/squares#1130](https://github.com/jlevy/squares/issues/1130)), extending Michael
Lingzhi Li’s 32-mark proof-tree framework with a nine-square Göbel endpoint lemma to
match Frits Göbel’s 1979 diagonal-strip packing.
The [source packet](web/wlo2-s27-exact-proof-2026-12-02/README.md) retains 160 compact
source, Lean, script, recipe, and receipt files from `wlo2/s27-exact-proof` at
`679c718d91e3c7b2df69f1d180cf96c46df082ab` (tag `claim-2026-12-03`), pins the 13 bulk
archives and logs (≥ 1 MiB) by exact byte size and SHA-256 per `OR-18`, and holds the
receipts of this repository’s complete 6.1542 CPU-hour exact C++ replay (`T-367`,
`V3/C3`, `S5`). The blind stage 4 review’s clean-room programs and receipts are retained
in [wlo2-n27-1130-review-2026-12-06](web/wlo2-n27-1130-review-2026-12-06/README.md).
`docs/AI_ASSISTANCE.md` states that Claude models (Anthropic, Claude Code) produced the
non-upstream code, proofs, and computations under `wlo2`’s direction with no human
review.

## De Winter’s November 2026 Non-`T-180` Lower-Bound Corpus (#1039, #1041, #1042, #1060)

- **[de Winter lower bounds 1039 2026-11-19]** records Joost de Winter’s 56 reweighted
  rectangle, heterogeneous-core, and mixed-projection lower bounds ($n = 19\text{–}148$,
  [jlevy/squares#1039](https://github.com/jlevy/squares/issues/1039),
  `lower-bounds-56.zip` SHA-256 `9641ca15…` at `JoostdeWinter/square-packing@21d944c4`,
  MIT), supporting [T-372](../frontier/RESULTS.md) (`V3/C3`, `S3`; $n = 19$ current on
  `main`), with compact Wave B1 replay and control receipts in
  [web/de-winter-lower-bounds-2026-11-19/](web/de-winter-lower-bounds-2026-11-19/README.md).

- **[de Winter octagon lower bounds 1041 2026-11-19]** records Joost de Winter’s 34
  standalone exact-rational octagon-gram lower bounds ($n = 50\text{–}137$,
  [jlevy/squares#1041](https://github.com/jlevy/squares/issues/1041),
  `JoostdeWinter/square-packing@21d944c4`, MIT), supporting
  [T-373](../frontier/RESULTS.md) (`V3/C3`, `S3`; superseded in report order), with
  independent frozen R1 sample receipts in
  [web/de-winter-lower-r1-review-2026-11-20/](web/de-winter-lower-r1-review-2026-11-20/README.md).

- **[de Winter issue 1042 lower bounds 2026-11-19]** records the 43 standalone
  octagon-gram certificates and 6 derived repeated-strip, four-region envelope, and
  corner-trim transfers of
  [jlevy/squares#1042](https://github.com/jlevy/squares/issues/1042)
  (`JoostdeWinter/square-packing@21d944c4` and comment `7020627554` at $n = 161$, MIT),
  registered together with exclusive $n = 18, 20$ of
  **[de Winter issue 1042 public replay 2026-11-20]** as [T-374](../frontier/RESULTS.md)
  (`V3/C3`, `S3`), with R2 receipts in
  [web/de-winter-1042-r2-review-2026-11-20/](web/de-winter-1042-r2-review-2026-11-20/README.md).

- **[de Winter issue 1060 lower bounds 2026-11-21]** records Joost de Winter’s 95 active
  non-`T-180` rational lower bounds across six proof families ($n = 26\text{–}318$,
  [jlevy/squares#1060](https://github.com/jlevy/squares/issues/1060), Attachment D
  `claims-final.csv`, four external ZIPs 57.83 MB kept by SHA-256 under `OR-18`, MIT),
  supporting [T-375](../frontier/RESULTS.md) (`V3/C3`, `S4`), with Wave B2 replay
  receipts in
  [web/de-winter-1060-1063-2026-11-21/](web/de-winter-1060-1063-2026-11-21/README.md)
  and the frozen Stage 4 clean-room premise verifier and receipt in
  [web/de-winter-1060-review-2026-12-07/](web/de-winter-1060-review-2026-12-07/README.md).

- **[de Winter n146 n293 exact sides 2026-12-08]** records Joost de Winter’s exact
  irreducible minimal side polynomials, full symmetric Galois groups, coordinate fields,
  real-conjugate exclusions ($n = 293$), and global contact-family obstructions for Evan
  Daniel’s standing packings at $n = 146$ (`T-187`, degree 2,128, $S_{2128}$) and
  $n = 293$ (`T-271`, degree 2,717, $S_{2717}$),
  [jlevy/squares#1163](https://github.com/jlevy/squares/issues/1163)
  (`JoostdeWinter/square-packing@ea30ecbc`, MIT, both bulk ZIPs 10.81 MiB pinned by
  SHA-256 only under `OR-18`), supporting [T-376 and T-377](../frontier/RESULTS.md)
  (`exact-side`, `V3/C3`, `S3`), with source metadata in
  [web/de-winter-n146-n293-exact-sides-2026-12-08/](web/de-winter-n146-n293-exact-sides-2026-12-08/README.md)
  and frozen clean-room review programs and unified receipt in
  [web/de-winter-1163-review-2026-12-08/](web/de-winter-1163-review-2026-12-08/README.md).

- **[de Winter n227 exact poly 2026-12-08]** records Joost de Winter’s exact primitive
  irreducible degree-480 minimal side polynomial $P_{227}(W)$ (height 616 digits, 33rd
  of 50 real roots), full symmetric Galois group $S_{480}$, coordinate-field equality
  $\mathbb{Q}(x^*, y^*, z^*) = \mathbb{Q}(W^*)$, and zero-tolerance geometry for the
  standing $n = 227$ packing (`T-225`), follow-up comment
  [#7530091215](https://github.com/jlevy/squares/issues/1127#issuecomment-7530091215) on
  [jlevy/squares#1127](https://github.com/jlevy/squares/issues/1127)
  (`JoostdeWinter/square-packing@ea30ecbc`, MIT, `exact-227-polynomial.zip` 193,286
  bytes pinned by SHA-256 only under `OR-18`), supporting
  [T-378](../frontier/RESULTS.md) (`exact-side`, `V3/C3`, `S3`), with source metadata in
  [web/de-winter-n227-exact-poly-2026-12-08/](web/de-winter-n227-exact-poly-2026-12-08/README.md)
  and frozen clean-room review programs and receipts in
  [web/de-winter-1127-n227-review-2026-12-08/](web/de-winter-1127-n227-review-2026-12-08/README.md).

- **[de Winter n31 wall extension 1177 2026-12-09]** records Joost de Winter’s
  concentric wall-crossing extension of `wlo2`’s `T-366` measure proving
  $s(31) > 11956481/2000000 = 5.9782405$,
  [jlevy/squares#1177](https://github.com/jlevy/squares/issues/1177)
  (`JoostdeWinter/square-packing@db4638ed`, MIT, `n31-wall-extension.zip` 133,502 bytes
  pinned by SHA-256 only under `OR-18`), supporting [T-379](../frontier/RESULTS.md)
  (`lower-bound`, `V3/C3`, `S3`), with blind Stage 4 clean-room review programs and
  receipts in
  [web/de-winter-n31-1177-review-2026-12-09/](web/de-winter-n31-1177-review-2026-12-09/README.md).

- **[de Winter n161 n188 slit densities 1185 2026-12-10]** records Joost de Winter’s
  slit-density lower bounds $s(161) > 128646284261/10000000000 = 12.8646284261$ and
  $s(188) > 346612557/25000000 = 13.86450228$,
  [jlevy/squares#1185](https://github.com/jlevy/squares/issues/1185)
  (`JoostdeWinter/square-packing@90dbab52`, MIT, `lower-161-188.zip` 1,119,235 bytes
  pinned by SHA-256 only under `OR-18`), supporting [T-380](../frontier/RESULTS.md)
  (`lower-bound`, `V3/C3`, `S3`), with blind Stage 4 clean-room whole-pose-space review
  programs and receipts in
  [web/de-winter-n161-n188-1185-review-2026-12-10/](web/de-winter-n161-n188-1185-review-2026-12-10/README.md).

- **[de Winter n20 restricted 1055 2026-11-21]** records the three pure-Python
  MIT-licensed restricted-orientation theorems at $n = 20$ (`common-orientation`,
  `n20-one-axis-equal-magnitude`, and `small-equal-tilt`) from Joost de Winter’s
  follow-up comment
  [#7058955337](https://github.com/jlevy/squares/issues/1055#issuecomment-7058955337) on
  [jlevy/squares#1055](https://github.com/jlevy/squares/issues/1055)
  (`JoostdeWinter/square-packing@dad9c3fd`, `n20-proof-499755.zip` 1,425,895 bytes
  pinned by SHA-256 only under `OR-18`), supporting [T-381](../frontier/RESULTS.md)
  (`case-exclusion`, `V3/C3`, `S2`), with preparation receipts and Stage 4 pure-Python
  verifiers in
  [web/de-winter-n20-1055-preparation-2026-11-21/](web/de-winter-n20-1055-preparation-2026-11-21/README.md)
  and
  [web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/](web/de-winter-n20-1055-preparation-2026-11-21/review-2026-12-07/README.md).
  Unrestricted `#1055` lower bounds and `[1/24, 23/25]` large-angle claims remain
  blocked on unlicensed `Mira-Cult/math@78bec6aa` files and are excluded.

- **[wlo2 s31 exact proof 2026-12-03]** pins `wlo2`’s reported optimality proof of
  $s(31) = 6$, [jlevy/squares#1132](https://github.com/jlevy/squares/issues/1132)
  (`wlo2/s31-exact-proof@c9e65f42`, tag `claim-2026-12-03`, MIT / CC BY 4.0 for `wlo2`’s
  files, Apache-2.0 for ported `Geometry.lean`; depends on unlicensed
  `Mira-Cult/math@78bec6aa`, pinned by digest only with zero unlicensed source copied,
  and bulk proof archives kept out of Git under `OR-18`), supporting
  [T-382](../frontier/RESULTS.md) (`optimality`, `V0/C1`, `S5`), with Stage 4 review
  checkers and receipts in
  [web/wlo2-n31-1132-review-2026-12-06/](web/wlo2-n31-1132-review-2026-12-06/README.md).

- **[Mira Cult n18 exact proof 2026-11-20]** pins Mira Cult’s reported optimality proof
  of $s(18) = (7 + \sqrt{7})/2$,
  [jlevy/squares#1050](https://github.com/jlevy/squares/issues/1050)
  (`Mira-Cult/math@78bec6aa`, `notes/geometry/unit-square-packing-18/`, no open-source
  licence, pinned by commit and digest only with zero unlicensed source copied; factual
  `six-tilt18.json` retained in
  [web/mira-cult-n18-construction-2026-11-20/](web/mira-cult-n18-construction-2026-11-20/README.md)),
  supporting [T-383](../frontier/RESULTS.md) (`optimality`, `V0/C1`, `S5`), with Stage 4
  review checkers and receipts in
  [web/mira-cult-n18-1050-review-2026-11-20/](web/mira-cult-n18-1050-review-2026-11-20/README.md).

- **[Li n26 exact proof 2026-11-27]** pins Michael Lingzhi Li’s reported optimality
  proof of $s(26) = (7 + 3\sqrt{2})/2$ and strict lower bounds $28/5$, $279/50$, and
  $1113/200$, [jlevy/squares#1114](https://github.com/jlevy/squares/issues/1114)
  (`MichaelLLi/packing-26-unit-squares@62c2534d` and `00d2fe1a`, MIT), supporting
  [T-384](../frontier/RESULTS.md) (`optimality`, `V0/C1`, `S5`), with initial Stage 4
  review checkers and receipts in
  [web/li-n26-1114-review-2026-12-02/](web/li-n26-1114-review-2026-12-02/README.md).

- **[Li n26 response 2026-12-11]** pins Michael Lingzhi Li’s 11 December 2026 response
  on [jlevy/squares#1114](https://github.com/jlevy/squares/issues/1114)
  (`MichaelLLi/packing-26-unit-squares@249c2d99`, tag `h1-trees-2026-12-11`, MIT;
  release assets and regenerated certificates pinned by SHA-256 under OR-18), closing
  findings F1/F2/F4/F5/F6/F7, supplying the two-stage Lean build log and 14,116 axiom
  names (F3), and backing the complete 13,755-orbit replay of board $1113/200$ as
  [T-391](../frontier/RESULTS.md) (`lower-bound`, `V3/C3`, `S3`), with Stage 4 re-review
  programs and receipts in
  [web/li-1114-response-review-2026-12-11/](web/li-1114-response-review-2026-12-11/README.md).

- **[Lee HOL Light square packing 2026-12-03]** pins Juneyoung Lee’s pure-kernel HOL
  Light formalizations of $s(12) = 4$, $s(10) = 3 + \sqrt{2}/2$ (repairing Stromquist
  2003 Steps 3–4), and $s(5) = 2 + \sqrt{2}/2$,
  [jlevy/squares#1142](https://github.com/jlevy/squares/issues/1142)
  (`hol-light-family/SquarePacking@5507e1c4`, no open-source licence, pinned by commit
  and digest only with zero unlicensed source copied), supporting
  [T-385](../frontier/RESULTS.md) (`optimality`, `V0/C1`, `S5`).

- **[Karakuş strip measure Lean 2026-11-29]** pins Hakan Karakuş’s Lean 4.36.0
  formalization of the strip-measure lower bound (`T-083`) and $s(k^2 - 1) = k$
  (`T-084`), [jlevy/squares#1144](https://github.com/jlevy/squares/issues/1144)
  (`Hakkush-07/square-packing@07ca7183`, Apache-2.0 for Lean source, CC BY 4.0 for
  manuscripts), supporting [T-386](../frontier/RESULTS.md) (`formalization`, `V3/C3`,
  `S3`). The source at the pin is retained in
  [`web/karakus-strip-measure-lean-2026-11-29/`](web/karakus-strip-measure-lean-2026-11-29/README.md):
  20 files there, and 100 files unchanged since the issue 1117 pin by their named copies
  in `web/karakus-asymptotic-lean-2026-11-29/`. The build and kernel replay made here on
  30 December 2026, with its programs, receipts and controls, is in
  [`web/karakus-1144-replay-2026-12-30/`](web/karakus-1144-replay-2026-12-30/README.md).

- **[Daniel n209 exact side 2026-12-11]** records Evan Daniel’s exact degree-8 algebraic
  side ($p(x)$ irreducible of degree 8, Galois group $S_8$) and exact $C_4$ quarter-turn
  symmetry (52 orbits of four plus centre square 179, all 209 centres in
  $K = \mathbb{Q}[t]/(f_8)$) for the regularized view of `T-347` at $n = 209$,
  [jlevy/squares#1194](https://github.com/jlevy/squares/issues/1194)
  (`evand/square-packing@412e5306`, MIT, `s209_1204_sym.minpoly.json` 100,544 bytes
  retained compressed in
  [web/evand-1194-n209-exact-2026-12-11/](web/evand-1194-n209-exact-2026-12-11/README.md)),
  supporting [T-389](../frontier/RESULTS.md) (`exact-side`, `V3/C3`, `S3`), with frozen
  clean-room review programs and receipts in
  [web/evand-1194-review-2026-12-11/](web/evand-1194-review-2026-12-11/README.md).

- **[de Winter n38 lower 2026-12-12]** pins Joost de Winter’s reweighted rectangle
  density proving $s(38) > 329/50 = 6.58$ (with bundled baseline $131577/20000 =
  6.57885$), [jlevy/squares#1225](https://github.com/jlevy/squares/issues/1225)
  (`JoostdeWinter/square-packing@97eaa74b`, `attachments/SquareMath-s38-6.58.zip`, MIT),
  supporting [T-392](../frontier/RESULTS.md) (`lower-bound`, `V3/C3`, `S3`), with Stage
  4 review receipts in
  [web/de-winter-1225-review-2026-12-13/](web/de-winter-1225-review-2026-12-13/README.md).

- **[de Winter eight lower 2026-12-12]** pins Joost de Winter’s eight strict rectangle
  density lower bounds at $n = 53, 55, 56, 57, 58, 161, 188, 217$ (superseding and
  folding unreviewed #1219, #1220, and #1221),
  [jlevy/squares#1224](https://github.com/jlevy/squares/issues/1224)
  (`JoostdeWinter/square-packing@97eaa74b`, `attachments/eight-lower-bounds.zip`, MIT),
  supporting [T-393](../frontier/RESULTS.md) (`lower-bound`, `V3/C3`, `S3`), with Stage
  4 review programs and full 8/8 whole-board validation receipts in
  [web/de-winter-1224-review-2026-12-13/](web/de-winter-1224-review-2026-12-13/README.md).

- **[Park n30 lower 2026-12-13]** pins David Park’s Revision 2 certificate proving
  $s(30) > 7369/1250 = 5.8952$ (superseding Revision 1 $11789/2000 = 5.8945$, plus four
  verified supplementary results),
  [jlevy/squares#1226](https://github.com/jlevy/squares/issues/1226)
  (`Frontier-30-58952.zip` and `Thirty-Squares-Public.zip`, pinned by SHA-256 with zero
  submission files copied; Park confirmed the MIT licence for his new files on 14
  December 2026), supporting [T-394](../frontier/RESULTS.md) (`lower-bound`, `V3/C3`,
  `S3`), with blind clean-room review checkers and receipts in
  [web/park-1226-review-2026-12-13/](web/park-1226-review-2026-12-13/README.md).

- **[Karakuş half-integer lower 2026-12-12]** pins Hakan Karakuş’s half-integer
  lower-bound family $s(k^2 + k - 5) > k + 1/2$ for $k \ge 6$ (sharp at $k = 6$ with
  $s(37) > 13/2$), $L + 1/(84L)$ for $k \ge 16$, 15 finite rectangle measures, and 39
  improved register counts,
  [jlevy/squares#1228](https://github.com/jlevy/squares/issues/1228)
  (`Hakkush-07/square-packing@f87a0485`, Apache-2.0 code and Lean, CC BY 4.0 paper),
  supporting [T-395](../frontier/RESULTS.md) (`lower-bound`, `V3/C3`, `S4`), with Stage
  4 review programs and 15/15 clean-room measure receipts in
  [web/karakus-1228-review-2026-12-13/](web/karakus-1228-review-2026-12-13/README.md).

- **[de Winter derived lower 2026-12-12]** pins Joost de Winter’s verified-lane closure
  under deletion monotonicity and one-layer integer borders from `T-375` and `T-367` (20
  active counts after row 127 is superseded by `T-395`),
  [jlevy/squares#1222](https://github.com/jlevy/squares/issues/1222)
  (`JoostdeWinter/square-packing@97eaa74b`, `attachments/lower-derived-21.zip`, MIT),
  supporting [T-396](../frontier/RESULTS.md) (`lower-bound`, `V3/C3`, `S1`), with frozen
  clean-room exact derivation programs and receipts in
  [web/de-winter-1222-review-2026-12-13/](web/de-winter-1222-review-2026-12-13/README.md).

- **[de Winter s20 claim 2026-12-12]** pins Joost de Winter’s reported computer-assisted
  optimality proof $s(20) = 5$,
  [jlevy/squares#1227](https://github.com/jlevy/squares/issues/1227)
  (`JoostdeWinter/square-packing@97eaa74b`, `s20_proof/`, MIT; review supplements pinned
  at `c55e2ef`, `a01a436`, and `6fa79e0`), supporting [T-397](../frontier/RESULTS.md)
  (`optimality`, `V0/C1`, `S5`), with Stage 4 review checkers and receipts in
  [web/de-winter-1227-review-2026-12-13/](web/de-winter-1227-review-2026-12-13/README.md).

- **[de Winter issue 1214 n210 upper bound 2026-12-12]** retains Joost de Winter’s exact
  rational refinement of `T-370` at $n = 210$ ($s(210) \le 14.971210632446$,
  $2.977 \times 10^{-8}$ below `T-370`),
  [jlevy/squares#1214](https://github.com/jlevy/squares/issues/1214)
  (`JoostdeWinter/square-packing@4336db05`, `n210/`, MIT), crediting `jazivxt` and
  `GeiserX` (Sergio Fernández Rubio) for the construction refined by Joost de Winter,
  supporting [T-398](../frontier/RESULTS.md) (`upper-bound`, `V3/C3`, `S2`), retained in
  [web/de-winter-1214-n210-2026-12-12/](web/de-winter-1214-n210-2026-12-12/README.md)
  with Stage 4 review programs and receipts in
  [web/de-winter-1214-review-2026-12-12/](web/de-winter-1214-review-2026-12-12/README.md).

- **[de Winter issue 1218 n199 upper bound 2026-12-12]** retains Joost de Winter’s exact
  rational certificate for a new 199-square arrangement ($s(199) \le 14.613209875632$,
  $1.480 \times 10^{-3}$ below `T-285`),
  [jlevy/squares#1218](https://github.com/jlevy/squares/issues/1218)
  (`JoostdeWinter/square-packing@97eaa74b`, `attachments/upper-199.zip`, MIT),
  supporting [T-399](../frontier/RESULTS.md) (`upper-bound`, `V3/C3`, `S3`), retained in
  [web/de-winter-1218-n199-2026-12-12/](web/de-winter-1218-n199-2026-12-12/README.md)
  with Stage 4 review programs and receipts in
  [web/de-winter-1218-review-2026-12-13/](web/de-winter-1218-review-2026-12-13/README.md).

- **[de Winter issue 1223 n261 upper bound 2026-12-12]** retains the exact rational
  inner packing at $n = 261$ ($s(261) \le 16.671025212791$, $1.813 \times 10^{-11}$
  below `T-351`) derived from `main/algebraic/n261.json` in
  `JoostdeWinter/square-packing@97eaa74b` `attachments/local-minima-22.zip` (MIT),
  registered on author request in
  [jlevy/squares#1223](https://github.com/jlevy/squares/issues/1223#issuecomment-7668847129)
  (Evan Daniel’s `T-351` arrangement refined by Joost de Winter), supporting
  [T-400](../frontier/RESULTS.md) (`upper-bound`, `V3/C3`, `S2`), retained in
  [web/de-winter-1223-local-minima-2026-12-12/](web/de-winter-1223-local-minima-2026-12-12/README.md).

- **[de Winter issue 1223 n303 upper bound 2026-12-12]** retains the exact rational
  inner packing at $n = 303$ ($s(303) \le 17.901789273154$, $3.482 \times 10^{-12}$
  below `T-278`) derived from `main/algebraic/n303.json` in
  `JoostdeWinter/square-packing@97eaa74b` `attachments/local-minima-22.zip` (MIT),
  registered on author request in
  [jlevy/squares#1223](https://github.com/jlevy/squares/issues/1223#issuecomment-7668847129)
  (Evan Daniel and Doğa Özden’s `T-278` arrangement refined by Joost de Winter, from
  Alex Chilton’s public Kaggle output), supporting [T-401](../frontier/RESULTS.md)
  (`upper-bound`, `V3/C3`, `S2`), retained in
  [web/de-winter-1223-local-minima-2026-12-12/](web/de-winter-1223-local-minima-2026-12-12/README.md).

- **[de Winter issue 1223 local minima 2026-12-12]** pins Joost de Winter’s local
  minimality certificates for 22 algebraic square packings below 325 (including the
  explicit neighbourhood box at $n = 206$),
  [jlevy/squares#1223](https://github.com/jlevy/squares/issues/1223)
  (`JoostdeWinter/square-packing@97eaa74b`, `attachments/local-minima-22.zip`, MIT),
  supporting [T-402](../frontier/RESULTS.md) (`restricted-optimality`, `V3/C3`, `S2`),
  pinned in
  [web/de-winter-1223-local-minima-2026-12-12/](web/de-winter-1223-local-minima-2026-12-12/README.md)
  with Stage 4 review programs, receipts, and PR `#1239` validation addendum in
  [web/de-winter-1223-review-2026-12-13/](web/de-winter-1223-review-2026-12-13/README.md).

- **[Daniel above-integer Lean 2026-12-14]** pins Evan Daniel’s Lean 4.36.0 asymptotic
  just-above-integer lower bounds $s(k^2 + 1) - k \ge c\,k^{-1/2}$, exact grid
  optimality $N(x) = k^2$ on $[k, k + c\,k^{-1/2})$, and
  $s(k^2 + m) - k \ge c\max(k^{-1/2}, m^{3/8}k^{-5/8})$ for $1 \le m \le k$,
  [jlevy/squares#1245](https://github.com/jlevy/squares/issues/1245)
  (`evand/square-packing@dcf08a68`, `lean-above-int/` and
  `notes/above-integer-lower-bounds-2026-12-13.md`, MIT, building on
  `Hakkush-07/square-packing@c2dc5122`, Apache-2.0), recorded in
  [asymptotic-waste-bounds.yaml](../frontier/asymptotic-waste-bounds.yaml)
  (`lower_bounds`, `V0/C1`, `S4`, local Lean 4.36.0 replay pending for `V3/C3`), with
  Stage 4 audit checkers and custody pins in
  [web/evand-1245-review-2026-12-14/](web/evand-1245-review-2026-12-14/README.md).

- **[wand125 square deficiency 2026-12-14]** pins Hiroaki Hosono’s (`wand125`) uniform
  deficiency upper bound $c^*(K) \le \lceil 25 K^{3/8} \rceil - 2$ for every integer
  $K \ge 2$ and asymptotic bound
  $c^*(K) \le 64(\sqrt{2}/6)^{3/4} K^{3/8} + O(K^{7/20})$,
  [jlevy/squares#1249](https://github.com/jlevy/squares/issues/1249)
  (`wand125/square-packing@b4ed3157`, `problems/square-deficiency/`, and release
  `square-deficiency-v1`, pinned by commit and SHA-256 checksums only pending explicit
  folder-level licence), recorded in
  [asymptotic-waste-bounds.yaml](../frontier/asymptotic-waste-bounds.yaml)
  (`deficiency_upper_bounds`, `V3/C1`, `S4`), with clean-room exact `Fraction` interval,
  tail, and SAT checkers and replay receipts in
  [web/wand125-1249-review-2026-12-14/](web/wand125-1249-review-2026-12-14/README.md).

- **[de Winter 220 lower bounds 2026-12-14]** pins Joost de Winter’s 220 strict rational
  lower bounds raising every remaining non-reported-proved open count below 325,
  [jlevy/squares#1246](https://github.com/jlevy/squares/issues/1246)
  (`JoostdeWinter/square-packing@284c9ff0`, `attachments/SquarePacking-LowerBounds.zip`,
  pinned by commit and SHA-256 digest only with zero archive certificate files copied
  under `OR-18`), combining 200 cutting-plane symmetric tensor grids, 10 JSON rectangle
  fields (including David Park’s field at $n = 30$), 9 extended finite fields (building
  on Hakan Karakuş’s upstream package), and 1 deletion transfer ($n = 112$ from
  $n = 111$), supporting [T-403](../frontier/RESULTS.md) (`lower-bound`, `V3/C3`, `S4`),
  with blind Stage 4 clean-room checkers, offline 219-proof whole-board replay receipts,
  clean-room `__int128` C decisions on 4 major grids (5 counts), and 3 UBSan reference
  replays in
  [web/de-winter-1246-review-2026-12-14/](web/de-winter-1246-review-2026-12-14/README.md).

- **[Daniel issue 1243 2026-12-13]** retains Evan Daniel’s six primary exact rational
  KKT certificates and six same-side regularized display views at
  $n = 155, 206, 271, 292, 306$, and $308$,
  [jlevy/squares#1243](https://github.com/jlevy/squares/issues/1243)
  (`evand/square-packing@d9f827b1`, MIT), supporting
  [T-404–T-409](../frontier/RESULTS.md) (`upper-bound`, `V3/C3`, `S3`), with retained
  sources, maintained dual-route certification and sharp controls in
  [web/evand-issue1243-2026-12-13/](web/evand-issue1243-2026-12-13/README.md) and blind
  cross-family Stage 4 clean-room receipts in
  [web/evand-1243-review-2026-12-14/](web/evand-1243-review-2026-12-14/README.md).

- **[de Winter issue 1247 exact polys 2026-12-14]** pins Joost de Winter’s exact
  primitive irreducible minimal side polynomials, $S_d$ Galois certificates, and
  zero-tolerance contact-system packings for $n = 206$ (deg 508, `T-405`), $n = 240$
  (deg 1,566, `T-350`), and $n = 292$ (deg 59, `T-407`),
  [jlevy/squares#1247](https://github.com/jlevy/squares/issues/1247)
  (`JoostdeWinter/square-packing@284c9ff0`,
  `attachments/Squaremath-Polynomials-206-240-292.zip` pinned by digest under `OR-18`,
  MIT), supporting [T-410–T-412](../frontier/RESULTS.md) (`exact-side`, `V3/C2` at 206
  and 292, `V3/C1` at 240, `S3`), in
  [web/de-winter-1247-exact-polys-2026-12-14/](web/de-winter-1247-exact-polys-2026-12-14/README.md)
  with blind Stage 4 clean-room receipts in
  [web/de-winter-1247-1248-review-2026-12-14/](web/de-winter-1247-1248-review-2026-12-14/README.md).

- **[de Winter issue 1248 exact polys 2026-12-14]** pins Joost de Winter’s exact
  primitive irreducible minimal side polynomials, $S_d$ Galois certificates, and
  zero-tolerance contact-system packings for $n = 71$ (deg 13,708, Schadt / `#1127`),
  $n = 273$ (deg 8,544, `T-353`), $n = 304$ (deg 26,910, `T-369` / `T-273`), and
  $n = 308$ (deg 11,576, historical `T-354`, not `T-409` / `#1243`),
  [jlevy/squares#1248](https://github.com/jlevy/squares/issues/1248)
  (`JoostdeWinter/square-packing@6c6d0e4d`, both bulk ZIPs pinned by digest under
  `OR-18`, MIT), supporting [T-413–T-416](../frontier/RESULTS.md) (`exact-side`,
  `V3/C1`, `S3`), in
  [web/de-winter-1248-exact-polys-2026-12-14/](web/de-winter-1248-exact-polys-2026-12-14/README.md)
  with blind Stage 4 clean-room receipts in
  [web/de-winter-1247-1248-review-2026-12-14/](web/de-winter-1247-1248-review-2026-12-14/README.md).

- **[DrTorkal s17 six-ball 2026-12-15]** pins DrTorkal’s global optimality proof
  $s(17) = L$ at Bidwell’s exact degree-18 algebraic side (`T-417`, `V3/C3`, `S5`,
  closing open case $n = 17$), exact classification of all optimal packings as a closed
  six-ball $D^6$ modulo $D_4 \times S_{17}$ (`T-418`, `V3/C3`, `S3`), $560(S - L)$
  steep-tilt stability and exchange barrier past $4.676$ (`T-419`, `V3/C3`, `S3`), and
  $\operatorname{Gal}(S/\mathbb{Q}) = S_{18}$ (`T-420`, `V3/C3`, `S2`),
  [jlevy/squares#1253](https://github.com/jlevy/squares/issues/1253) (no licence
  specified per F2 so zero third-party bytes are retained in Git), with blind Stage 4
  and W1 clean-room receipts in
  [web/drtorkal-1253-review-2026-12-15/](web/drtorkal-1253-review-2026-12-15/README.md).

- **[Vachharajani s190 Lean 2026-12-15]** pins Poojan Vachharajani’s Lean 4.36.0 proof
  that $s(190) = 14$ (`T-421`, `V3/C3`, `S5`, closing open case $n = 190$ and
  establishing $k = 14$ of $s(k^2 - 6) = k$),
  [jlevy/squares#1261](https://github.com/jlevy/squares/issues/1261)
  (`pj-mathematician/square-packing-proofs@3a9d0641`, `v1.0.0`, Apache-2.0, Zenodo DOI
  `10.5281/zenodo.25241145`), with blind Stage 4 clean-room C++17 and static Lean audit
  receipts in
  [web/vachharajani-1261-review-2026-12-15/](web/vachharajani-1261-review-2026-12-15/README.md).

- **[Gold14526 n28 lower and isolation 2026-12-15]** pins Gold14526’s strict lower bound
  $s(28) > 35913/6250 = 5.74608$ (`T-422`, `V3/C3`, `S2`) and simultaneous-motion local
  isolation of David Ellsworth’s $n = 28$ packing at fixed side $L_{\ast}$ (`T-423`,
  `V3/C3`, `S2`), [jlevy/squares#1260](https://github.com/jlevy/squares/issues/1260) (no
  licence covering newly authored files per F3 so zero third-party bytes are retained in
  Git), with blind Stage 4 clean-room receipts in
  [web/gold14526-1260-review-2026-12-15/](web/gold14526-1260-review-2026-12-15/README.md).

- **[Karakuş s75 and k2m6 2026-12-16]** pins Hakan Karakuş’s optimality proof
  $s(75) = 9$ (`T-424`, `V3/C3`, `S5`, closing open case $n = 75$), uniform rectangle
  bound for integers $a, b \ge 14$ ($\le ab - 7$ unit squares) and $s(k^2 - 6) = k$ for
  every $k \ge 14$ completing every $k \ge 9$ (`T-427`, `V3/C3`, `S5`),
  [jlevy/squares#1309](https://github.com/jlevy/squares/issues/1309)
  (`Hakkush-07/square-packing@a0a6adbc`, zero third-party bytes retained under OR-18),
  with blind Stage 4 clean-room C++17 and replay receipts in
  [web/karakus-1309-review-2026-12-16/](web/karakus-1309-review-2026-12-16/README.md).

- **[de Winter k2m6 and lower bounds 2026-12-16]** pins Joost de Winter’s optimality
  proofs $s(94) = 10$ (`T-425`, `V3/C3`, `S5`, closing open case $n = 94$) and
  $s(k^2 - 6) = k$ for $11 \le k \le 31$ (`T-426`, `V3/C3`, `S5`, closing 7 direct and
  16 monotonicity open cases in $n \le 324$), plus clean-room verified Class B lower
  bound $s(106) > 211766771/20000000 = 10.58833855$ (`T-429`, `V3/C3`, `S2`),
  [jlevy/squares#1290](https://github.com/jlevy/squares/issues/1290)
  (`JoostdeWinter/square-packing@9547af04`, MIT licence, zero third-party bytes retained
  under OR-18), with blind Stage 4 clean-room and replay receipts in
  [web/de-winter-1290-review-2026-12-16/](web/de-winter-1290-review-2026-12-16/README.md).

- **[Vachharajani k2m6 Lean 2026-12-16]** pins Poojan Vachharajani’s Lean 4.36.0
  formalization of $s(k^2 - 6) = k$ for every $k \ge 11$ (`T-428`, `V0/C1`, `S5`, first
  claimant for $k \ge 32$ and first full Lean 4 proof for $k \ge 11$, full ~1,700 CPU-h
  replay deferred under `think-gyoy`),
  [jlevy/squares#1306](https://github.com/jlevy/squares/issues/1306)
  (`pj-mathematician/square-packing-proofs@55900d3b`, `v1.1.0`, Apache-2.0, zero
  third-party bytes retained under OR-18), with blind Stage 4 two-kernel partial replay
  and manifest/escape audit receipts in
  [web/vachharajani-1306-review-2026-12-16/](web/vachharajani-1306-review-2026-12-16/README.md).

- **[de Winter issue 1277 five upper bounds 2026-12-16]** and
  **[de Winter issue 1277 after Daniel 2026-12-16]** retain Joost de Winter’s five
  active MIT-licensed `Witness/v2` `center-basis` certificates at $n = 127, 232, 271$
  (`T-430` to `T-432`, `V3/C3`, `S3`, new arrangements), $n = 306$ (`T-433`, `V3/C3`,
  `S2`, refinement of `T-408`), and $n = 308$ (`T-434`, `V3/C3`, `S3`, further
  arrangement of `T-409`),
  [jlevy/squares#1277](https://github.com/jlevy/squares/issues/1277)
  (`JoostdeWinter/square-packing@15f6f778`, $n = 304$ withdrawn by author and excluded
  for CC BY-SA 4.0), in
  [web/de-winter-1277-five-upper-bounds-2026-12-16/](web/de-winter-1277-five-upper-bounds-2026-12-16/README.md),
  with blind Stage 4 clean-room receipts in
  [web/de-winter-1277-review-2026-12-16/](web/de-winter-1277-review-2026-12-16/README.md).

- **[de Winter issue 1326 n211 2026-12-18]** retains Joost de Winter’s MIT-licensed
  `Witness/v2` `center-basis` certificate for an asymmetric pinwheel packing at
  $n = 211$ (`T-435`, `V3/C3`, `S3`, $2.799 \times 10^{-4}$ below `T-188`),
  [jlevy/squares#1326](https://github.com/jlevy/squares/issues/1326)
  (`JoostdeWinter/square-packing@d5f316a4`), in
  [web/de-winter-1326-n211-upper-2026-12-18/](web/de-winter-1326-n211-upper-2026-12-18/README.md).

- **[Strydom s19 2026-12-19]** pins Migael Strydom’s computer-assisted proof of
  $s(19) = 3 + 4\sqrt{2}/3$ (`T-436`, `V3/C3`, `S5`, closing open case $n = 19$ while
  preserving Oscar Fitzharding’s `T-194` first-report priority),
  [jlevy/squares#1329](https://github.com/jlevy/squares/issues/1329)
  (`migaelstrydom/s19-square-packing` tag `v1.1`, `88d92ec9`, Apache-2.0, zero
  third-party bytes retained under OR-18), with Stage 4 independent
  endgame/tiling/census verifiers and full replay receipts in
  [web/strydom-1329-review-2026-12-19/](web/strydom-1329-review-2026-12-19/README.md).

- **[Karakuş k2m7 11-14 and lower bounds 2026-12-19]** pins Hakan Karakuş’s optimality
  proofs $s(k^2 - 7) = k$ for $11 \le k \le 14$ ($n = 114, 137, 162, 189$; `T-437`,
  `V3/C3`, `S5`) and four strict lower bounds at $n = 42, 57, 74, 93$ up to
  $s(93) > 399/40$ (`T-438`, `V3/C3`, `S3`),
  [jlevy/squares#1333](https://github.com/jlevy/squares/issues/1333)
  (`Hakkush-07/square-packing@27aca0cc`, Apache-2.0 with MIT notice, zero third-party
  bytes retained under OR-18), with Stage 4 clean-room budget/graph checks and sanitized
  replay logs in
  [web/karakus-1333-review-2026-12-19/](web/karakus-1333-review-2026-12-19/README.md).

- **[de Winter k2m7 15-18 and lower bounds 2026-12-18]** pins Joost de Winter’s
  optimality proofs $s(k^2 - 7) = k$ for $15 \le k \le 18$ ($n = 218, 249, 282, 317$;
  `T-439`, `V3/C3`, `S5`) and 205 raised lower bounds below 325 (189 standing; `T-440`,
  `V3/C3`, `S4`), [jlevy/squares#1325](https://github.com/jlevy/squares/issues/1325)
  (`JoostdeWinter/square-packing@294c1eb0`, MIT licence, zero third-party bytes retained
  under OR-18), with Stage 4 clean-room budget/comparison checks and UBSan/full replay
  logs in
  [web/de-winter-1325-review-2026-12-18/](web/de-winter-1325-review-2026-12-18/README.md).

- **[de Winter k2m7 19-33 and lower bounds 2026-12-19]** pins Joost de Winter’s
  optimality proofs $s(k^2 - 7) = k$ for $19 \le k \le 33$ ($n = 354$ to $1082$;
  `T-442`, `V3/C3`, `S5`) and 25 raised lower bounds across $n = 30$ to $833$ (8
  standing below 325, 14 beyond-horizon; `T-441`, `V3/C3`, `S3`),
  [jlevy/squares#1330](https://github.com/jlevy/squares/issues/1330)
  (`JoostdeWinter/square-packing@8a1b4c47`, MIT / Apache-2.0, zero third-party bytes
  retained under OR-18), with Stage 4 40/40 replay and UBSan mutant receipts in
  [web/de-winter-1330-review-2026-12-19/](web/de-winter-1330-review-2026-12-19/README.md).

- **[Vachharajani k2m7 family 2026-12-19]** pins Poojan Vachharajani’s uniform infinite
  family $s(k^2 - 7) = k$ for every $k \ge 22$ (`T-443`, `V3/C3`, `S5`, `FAMILY66P`
  side-23 periodic measure and Lean transfer) plus reported Lean 4 cell proofs for
  $k = 19, 20, 21$ ($n = 354, 393, 434$; `T-444`, `V0/C1`, `S4`),
  [jlevy/squares#1331](https://github.com/jlevy/squares/issues/1331)
  (`pj-mathematician/square-packing-proofs@e544dcb0`, tag `v1.3.0`, Apache-2.0, zero
  third-party bytes retained under OR-18), with Stage 4 clean-room board/transfer/pose
  checks and full UBSan replay receipts in
  [web/vachharajani-1331-review-2026-12-19/](web/vachharajani-1331-review-2026-12-19/README.md).

- **[Gold14526 n18 n19 lower 2026-12-16]** pins Gold14526’s strict lower bounds
  $s(18) > 963/200 = 4.815$ and $s(19) > 4883/1000 = 4.883$ by 21-mark exclusion
  (`T-445`, `V3/C3`, `S4`, standing at $n = 18$ and superseded by `T-436` at $n = 19$),
  [jlevy/squares#1287](https://github.com/jlevy/squares/issues/1287)
  (`squares18-19-verification.zip`, SHA-256 `8360aef7…1829908`, unlicensed, zero
  third-party bytes retained under OR-18), with Stage 4 clean-room orbit/hitting
  checkers and 2026-12-19 sanitizer replay receipts in
  [web/gold14526-1287-review-2026-12-16/](web/gold14526-1287-review-2026-12-16/README.md).

- **[Gold14526 n28 lower stability parallel 2026-12-17]** pins Gold14526’s three
  $n = 28$ results: strict lower bound $s(28) > 57467/10000 = 5.74670$ (`T-446`,
  `V3/C3`, `S2`, superseded by `T-440`), centre-only $7/16$ stability ($17h$/$22h$) and
  escape barrier past $L_\star + 0.0002$ (`T-447`, `V3/C3`, `S3`), and near-axis
  restriction ($\ge 25$ parallel tiles force $L \ge 5 + 2/\sqrt{5}$; `T-448`, `V3/C2`,
  `S2`), [jlevy/squares#1314](https://github.com/jlevy/squares/issues/1314)
  (`squares28-574670.zip`, SHA-256 `02bf1251…125986ad`, unlicensed, zero third-party
  bytes retained under OR-18), with Stage 4 checkers and 2026-12-19 replay receipts in
  [web/gold14526-1314-review-2026-12-17/](web/gold14526-1314-review-2026-12-17/README.md).

- **[Gold14526 n38 lower and staircase 2026-12-16]** pins Gold14526’s $n = 38$ strict
  lower bound $s(38) > 6580002039/1000000000 = 6.580002039$ (`T-449`, `V3/C3`, `S2`,
  superseded by `T-441`) and restricted Göbel staircase theorem with exact threshold
  $6 + 1/\sqrt{2}$ (`T-450`, `V3/C3`, `S2`, clean-room independent re-implementation),
  [jlevy/squares#1286](https://github.com/jlevy/squares/issues/1286)
  (`squares38-verification.zip`, SHA-256 `10a643d3…a46cec74`, unlicensed, zero
  third-party bytes retained under OR-18), with Stage 4 checkers and 2026-12-19 replay
  receipts in
  [web/gold14526-1286-review-2026-12-16/](web/gold14526-1286-review-2026-12-16/README.md).

- **[Bystrov s18 Lean 2026-12-16]** pins Viktor Bystrov’s reported kernel-only Lean
  4.36.0 formalization of $s(18) = (7 + \sqrt{7})/2$ (`T-451`, `V0/C1`, `S5`,
  formalizing `T-383`, full replay tracked under `think-x6d4`),
  [jlevy/squares#1293](https://github.com/jlevy/squares/issues/1293)
  (`ViktorBystrov72/math@b8287ded`, MIT licence, `packing18-lean.tar.xz` SHA-256
  `75d8c52a…1ab76db045`, zero third-party bytes retained under OR-18), with Stage 4
  two-kernel partial replay and receipts in
  [web/bystrov-1293-review-2026-12-16/](web/bystrov-1293-review-2026-12-16/README.md).

- **[wand125 n11 Lean eight layouts 2026-12-16]** pins Hiroaki Hosono’s (`wand125`)
  reported kernel-only Lean 4.29.0-rc8 formalization (`P1 Clip r9`, 114 modules, 0
  `native_decide`) of `T-060` optimality and `T-112` eight optimal layouts (`T-452`,
  `V0/C1`, `S3`, witness-chain replay tracked under `think-r88c`),
  [jlevy/squares#1297](https://github.com/jlevy/squares/issues/1297)
  (`wand125/square-packing@e2c24cab`, new files unlicensed per F5, zero third-party
  bytes retained under OR-18), with Stage 4 partial replay and `leanchecker` receipts in
  [web/wand125-1297-review-2026-12-16/](web/wand125-1297-review-2026-12-16/README.md).

- **[Park de Winter n30 13 centers 2026-12-18]** pins David Park and Joost de Winter’s
  structural necessary condition that any packing of 30 unit squares in side $< 6$ has
  at least 13 centers within distance $< 497/400$ of a wall (`T-453`, `V3/C3`, `S2`),
  [jlevy/squares#1328](https://github.com/jlevy/squares/issues/1328)
  (`davidpark7500-code/frontier-square-packing@2dea559c`, `Boundary-check.zip` SHA-256
  `e0fa272d…0c5f0b67`, MIT licence, zero third-party bytes retained under OR-18), with
  Stage 4 26,680/26,680 replay and 5,137,712-entry Decimal audit receipts in
  [web/park-1328-review-2026-12-19/](web/park-1328-review-2026-12-19/README.md).

- **[de Winter n325-733 lower bounds 2026-12-19]** pins Joost de Winter’s beyond-horizon
  corpus advance raising 94 strict lower bounds across $n = 325$ to $733$ (89 area, 1
  new line at $n = 351$, 4 by deletion), upgrading 6 `#1330` line bounds at
  $352, 353, 391, 392, 432, 433$ from `>=` to `>`, and extending $s(n)^2 > n + 49/8$
  through $k = 20$ (`T-454`, `V3/C3`, `S4`),
  [jlevy/squares#1344](https://github.com/jlevy/squares/issues/1344)
  (`JoostdeWinter/square-packing@370c42de4507`, `lower_bounds_dec19_area/`, MIT licence,
  zero third-party bytes retained under OR-18), with Stage 4 96/96 offline replay,
  clean-room audit, and 8/8 UBSan negative-mutant receipts in
  [web/de-winter-1344-review-2026-12-19/](web/de-winter-1344-review-2026-12-19/README.md).

- **[Gold14526 n18 verification 2026-12-20]** pins Gold14526’s full third-party replay,
  428-terminal rational domain-coverage audit (`check_domains.py`), independent
  $\mathbb{Z}[\sqrt{7}]$ eight-tilt upper-bound check (`upper18.py`), and independent
  185/187-orbit UBSan alternate-chart exclusion (`alternate/verify.py`, 464 terminals)
  verifying Mira Cult’s `T-383` optimality theorem $s(18) = (7 + \sqrt{7})/2$ (`T-383`
  promoted to `V3/C3`, `S5`, closing `n = 18`; companion audit `T-455`, `V3/C3`, `S3`),
  [jlevy/squares#1348](https://github.com/jlevy/squares/issues/1348) (`s18-exact.zip`
  SHA-256 `e4716a53…8bdb863`, unlicensed; upstream `Mira-Cult/math@78bec6aa`,
  unlicensed; zero third-party bytes retained under OR-18), with Stage 4 three-way 10/10
  ordered verdict SHA-256 parity and 21/21 controls and mutants receipts in
  [web/gold14526-1348-review-2026-12-20/](web/gold14526-1348-review-2026-12-20/README.md).

- **[de Winter T-180 fast verification 2026-12-20]** pins Joost de Winter’s fast
  alternative C++17+GMP finite-contact and Bernstein verification package for Hiroaki
  Hosono’s closed-form lower bound `T-180` ($s(N) \ge a(N)$ for every non-square
  $N \ge 49$, all 34 measure families and 136 `(family, region)` records / 187,183,108
  original leaves, `T-180` promoted from `V0/C1` to `V3/C3`, `S4`, keeping Hosono’s
  theorem credit; companion audit `T-456`, `V3/C3`, `S3`),
  [jlevy/squares#1350](https://github.com/jlevy/squares/issues/1350) /
  [wand125/square-packing#23](https://github.com/wand125/square-packing/issues/23)
  (`T180-alternative-verification.zip`, 1,732,837 bytes, SHA-256 `d9d0a170…91cdea4`, 173
  extracted files, all three `SHA256SUMS` manifests verified, MIT licence; zero
  third-party bytes retained under OR-18), with Stage 4 full local replay (`fast`
  138.958 s wall / 0.1085 CPU-h, `review` UBSan 920.015 s wall / 1.5134 CPU-h with 0
  UBSan trips, 47/47 exact parity vs Linux/GCC 14.2, 5,218,494-candidate byte-identical
  `vertices.csv`, 19/19 built-in controls plus 9/9 independent reviewer controls and
  mutants) receipts in
  [web/de-winter-1350-review-2026-12-20/](web/de-winter-1350-review-2026-12-20/README.md).

- **[de Winter nine lower bounds 2026-12-20]** pins Joost de Winter’s nine raised strict
  frontier lower bounds at $n = 112, 113, 135, 136, 160, 161, 187, 188$ (eight direct
  rule-0 area-density certificates crossing empty-area milestones $25/4$ at $n = 112$
  and $20/3$ at $n = 188$) and $n = 316$ ($s(316) > 719/40 = 17.975$ via weighted
  incompatible-cell clique cover and Karakuş’s nonintegral-board perturbation, gap
  $0.025$ to $18$; `T-457`, `V3/C3`, `S3`),
  [jlevy/squares#1351](https://github.com/jlevy/squares/issues/1351)
  (`JoostdeWinter/square-packing@f3e1105391d6`, `eight_deletions_dec20/`, MIT licence,
  zero third-party bytes retained under OR-18), with Stage 4 full local optimized and
  fatal UBSan replays across all 8 area boards and both `n = 316` C++17 line checkers,
  clean-room exact `Fraction` audit, and 8/8 UBSan mutant receipts in
  [web/de-winter-1351-review-2026-12-20/](web/de-winter-1351-review-2026-12-20/README.md).

- **[de Winter k2m8 family 2026-12-20]** pins Joost de Winter’s uniform eight-deletion
  shrinkage family $k - s(k^2 - 8) < 0.95/k$ for every integer $k \ge 10$ (with
  $s(k^2 - 8) > k - 0.875/k$ and $s(k^2 - 9) > k - 1.75/k$ for all $k \ge 32$) and five
  raised strict beyond-horizon lower bounds at $n = 833, 891, 892, 952, 953$ building on
  Poojan Vachharajani’s `T-443` side-23 periodic measure (`T-458`, `V3/C2`, `S4`),
  [jlevy/squares#1352](https://github.com/jlevy/squares/issues/1352)
  (`JoostdeWinter/square-packing@f3e1105391d6`, `eight_deletions_dec20/`, MIT licence,
  zero third-party bytes retained under OR-18), with Stage 4 side-23 UBSan replay (100%
  SHA-256 parity with `T-443`), fast contraction/literal replay, clean-room exact
  `Fraction` audit, first-principles prose proof audit of Sections 2–8, and 8/8 negative
  mutant receipts in
  [web/de-winter-1352-review-2026-12-20/](web/de-winter-1352-review-2026-12-20/README.md).

- **[de Winter s31 chords verification 2026-12-20]** pins Joost de Winter’s short second
  computation for `wlo2`’s optimality theorem $s(31) = 6$ (`T-382` promoted from `V0/C1`
  to `V3/C3`, `S5`, closing open case `n = 31`; companion audit `T-459`, `V3/C3`, `S3`),
  [jlevy/squares#1355](https://github.com/jlevy/squares/issues/1355)
  (`JoostdeWinter/square-packing@a51d037df022`, `s31_chords_dec20/`, 26 files, 24/24
  `SHA256SUMS` verified, MIT licence, sharing `wlo2`’s MIT-licensed `cover6.py`,
  `initial-64`, `cert-64`, and `classes.csv` at `c9e65f42`, zero dependency on
  unlicensed `Mira-Cult/math`, zero third-party bytes retained under OR-18), with Stage
  4 optimized, `--plain`, and strict fatal UBSan replays (0.11 / 0.16 / 0.21 CPU-h, 0
  trips, 127,123 end states), 10/10 cross-platform canonical table parity, and 16/16
  independent controls and mutants receipts in
  [web/de-winter-1355-review-2026-12-20/](web/de-winter-1355-review-2026-12-20/README.md).

- **[de Winter issue 1372 n110 2026-12-22]** pins Joost de Winter’s exact rational
  bent-band packing of 110 unit squares (`T-460`, `V3/C3`, `S3`, adopted as
  `W-known-best-n110`),
  [jlevy/squares#1372](https://github.com/jlevy/squares/issues/1372)
  (`JoostdeWinter/square-packing@c2621e8b51b3`, `n110/`, MIT licence, zero third-party
  source bytes retained in Git beyond the adopted house witness under OR-18), with
  first-party derived `Witness/v2` fact and maintained dual-route certification and
  sharp controls in
  [web/de-winter-1372-n110-upper-2026-12-22/](web/de-winter-1372-n110-upper-2026-12-22/README.md)
  and blind Stage 4 clean-room receipts in
  [web/upper-bounds-1359-1372-review-2026-12-23/](web/upper-bounds-1359-1372-review-2026-12-23/README.md).

- **[de Winter n29 mark cover 2026-12-21]** pins Joost de Winter’s strict lower bound
  $s(29) > 5849/1000 = 5.849$ (`T-461`, `V3/C3`, `S3`),
  [jlevy/squares#1363](https://github.com/jlevy/squares/issues/1363)
  (`JoostdeWinter/square-packing@a6fbedaa3dac`, `s29_5849_dec21/`, MIT licence, zero
  third-party source bytes retained under OR-18), with Stage 4 clean-room exact cover
  and dual complete 1,255/1,255 class-exclusion receipts and K0–K5 controls in
  [web/lower-bounds-1363-1373-review-2026-12-23/](web/lower-bounds-1363-1373-review-2026-12-23/README.md).

- **[cyanseek contraction bounds 2026-12-23]** pins `cyanseek`’s six strict
  beyond-horizon lower bounds (`832, 833, 891, 892, 952, 953`) and wider uniform
  $k \ge 32$ contraction range (`T-462`, `V3/C2`, `S3`, after Joost de Winter and Poojan
  Vachharajani), [jlevy/squares#1379](https://github.com/jlevy/squares/issues/1379)
  (`cyanseek/square-contraction-bounds@5ee4e41406d1`, MIT licence, zero third-party
  source bytes retained under OR-18), with Stage 4 clean-room exact `Fraction` board,
  theorem, witness, control, and `T-180` comparison receipts in
  [web/cyanseek-1379-review-2026-12-23/](web/cyanseek-1379-review-2026-12-23/README.md).

- **[de Winter exact replay T121 T123 2026-12-21]** pins Joost de Winter’s exact
  algebraic geometry replay pointer (`SquareMath-419-Replay.zip`,
  [jlevy/squares#1361](https://github.com/jlevy/squares/issues/1361), zero third-party
  bytes retained under OR-18) promoting `T-121` ($n = 106$), `T-122` ($n = 152$), and
  `T-123` ($n = 177$) from `V0/C0` to `V3/C3` (`S2`, credit retained with Francisco
  Couzo and Evan Daniel), with Stage 4 three-route replay and mutant receipts in
  [web/de-winter-1361-review-2026-12-23/](web/de-winter-1361-review-2026-12-23/README.md).

- **[de Winter exact sides 30 counts 2026-12-23]** pins Joost de Winter’s exact
  implicit/angle side descriptions and strict reduced-model local-minimality proofs
  across the last 30 counts below 325 (`T-463`, `V3/C3`, `S3`,
  [jlevy/squares#1385](https://github.com/jlevy/squares/issues/1385),
  `JoostdeWinter/square-packing@f6ec49eba070`, `attachments/exact-sides-30.zip`, MIT
  code / CC BY 4.0 data, zero third-party bytes retained under OR-18), with Stage 4
  independent exact-interval receipts in
  [web/de-winter-1385-review-2026-12-23/](web/de-winter-1385-review-2026-12-23/README.md)
  (Pass 1, PR #1391) and
  [web/de-winter-1385-review-pass2-2026-12-23/](web/de-winter-1385-review-pass2-2026-12-23/README.md)
  (Pass 2, Gemini).

- **[de Winter s30 optimality 2026-12-22]** pins Joost de Winter’s computer-assisted
  optimality proof of $s(30) = 6$ (`T-464`, `V3/C2`, `S5`, after `wlo2`, Mira Cult, and
  Bentz, [jlevy/squares#1368](https://github.com/jlevy/squares/issues/1368),
  `JoostdeWinter/square-packing@1f416463539f`, `s30_proof/`, MIT licence, zero
  third-party bytes retained under OR-18), with Pass-1 receipts in
  [web/de-winter-1368-review-2026-12-23/](web/de-winter-1368-review-2026-12-23/README.md)
  and Pass-2 distinct-family Gemini full 2,751-class replay, UBSan, mutant, and
  Group-Width Lemma audit receipts in
  [web/de-winter-1368-pass2-review-2026-12-23/](web/de-winter-1368-pass2-review-2026-12-23/README.md).

- **[FFMeat s28 exact Lean 2026-12-21]** pins FFMeat’s Lean 4 optimality and uniqueness
  proof for $s(28) = (7 + 6t - t^2)/(1 + 2t - t^2)$ (`T-465`, `V0/C1`, `S5`, after David
  Ellsworth, [jlevy/squares#1357](https://github.com/jlevy/squares/issues/1357),
  `FFMeat/packing-28-unit-squares@d0f86062a086`, zero third-party bytes retained under
  OR-18; the author added the MIT licence on 25 December 2026 at `c3952fcc`, which by
  [the author’s comment](https://github.com/jlevy/squares/issues/1357#issuecomment-8070015533)
  covers the files at the pin), with Stage 4 blind Claude audit receipts in
  [web/ffmeat-1357-review-2026-12-23/](web/ffmeat-1357-review-2026-12-23/README.md).

- **[Vachharajani s38 and families Lean 2026-12-23]** pins Poojan Vachharajani’s Lean 4
  proofs of $s(38) = 6 + \sqrt{2}/2$ (`T-466`, `V0/C1`, `S5`) and $s(317) = 18$,
  $s(477) = 22$, $s(k^2 - 5) = k$ ($k \ge 9$), and $s(k^2 - 7) = k$ ($k \ge 22$)
  (`T-467`, `V0/C1`, `S4`,
  [jlevy/squares#1375](https://github.com/jlevy/squares/issues/1375),
  `pj-mathematician/square-packing-proofs@49a0236ef76e`, tag `v1.5.0`, Apache-2.0, zero
  third-party bytes retained under OR-18), with Stage 4 audit receipts in
  [web/vachharajani-1375-review-2026-12-23/](web/vachharajani-1375-review-2026-12-23/README.md).

- **[Vachharajani s43 s248 s521 Lean 2026-12-24]** pins Poojan Vachharajani’s Lean 4
  proofs of $s(43) = 7$ (`T-530`, `V0/C0`, `S5` drafted), $s(248) = 16$ (`T-531`,
  `V0/C0`, `S5` drafted) and $s(521) = 23$ (retained and not registered: Tessera’s
  [#1405](https://github.com/jlevy/squares/issues/1405) reported that value first, and
  its order and kind wait on the owner),
  [jlevy/squares#1444](https://github.com/jlevy/squares/issues/1444)
  (`pj-mathematician/square-packing-proofs@f086496c8a74`, tag `v1.5.1`, Apache-2.0),
  each on the three standard axioms and 269, 6,145 and 1,537 `native_decide`
  evaluations, retained in
  [web/vachharajani-s43-s248-s521-lean-2026-12-24/](web/vachharajani-s43-s248-s521-lean-2026-12-24/README.md).

- **[Yubin Kim n29 n41 n42 lower 2026-12-23]** pins Yubin Kim’s mark-cover lower bounds
  at $n = 29, 41, 42$ (`T-468`, `V0/C1`, `S3`,
  [jlevy/squares#1373](https://github.com/jlevy/squares/issues/1373),
  `ybkim95/squares-lower-bounds@229359883bbc`, zero third-party bytes retained under
  OR-18), with Stage 4 cover, orbit-count, and sampled-exclusion receipts in
  [web/lower-bounds-1363-1373-review-2026-12-23/](web/lower-bounds-1363-1373-review-2026-12-23/README.md).

- **[de Winter three lower bounds 2026-12-25]** pins Joost de Winter’s strict lower
  bounds $s(281) > 278171/16384$, $s(315) > 73467/4096$ and $s(316) > 147411/8192$, by
  tables of weights on fine cells and grid lines checked by a branch-and-bound C program
  changed from Hakan Karakuş’s eight-deletions checker, after Poojan Vachharajani,
  asa.jp and Karakuş (`JoostdeWinter/square-packing@4d6eee8452be`,
  `three_lower_bounds_dec25/`, MIT, no issue; import bead `think-jpdt`), retained in
  [web/de-winter-three-lower-bounds-2026-12-25/](web/de-winter-three-lower-bounds-2026-12-25/README.md)
  with its three guides pinned by digest under OR-18.

- **[de Winter eight lower bounds 2026-12-25]** pins Joost de Winter’s lower bounds
  $s(n) \ge L$ at $n = 52, 53, 54, 56, 73, 88, 89$ and $90$, from $s(52) \ge 7.59788518$
  to $s(90) \ge 9.82545282$, by weights on line segments at general heights after the
  line charges of #1325, checked by an exact integer driver and two C++17 programs
  (`JoostdeWinter/square-packing@5ccd72bb7602`, `lower_bounds_dec22_lines/`, MIT,
  [jlevy/squares#1454](https://github.com/jlevy/squares/issues/1454); import bead
  `think-md5c`), the folder retained whole in
  [web/de-winter-eight-lower-bounds-2026-12-25/](web/de-winter-eight-lower-bounds-2026-12-25/README.md).

- **[Bailey issue 1467 n72 2026-12-26]** pins Ender Bailey’s exact rational packing of
  72 unit squares below the 9 x 9 grid, claiming $s(72) \le 8.999562863581$, made by
  shrinking Joost de Winter’s packing of 90, which improves jazivxt’s, with a Lean
  statement of the bound against Michael Lingzhi Li’s `Sq26.Packs`
  (`ender-bailey/square-packing-results@50b18cdae2e1`, `n072/` and `lean/`, MIT,
  [jlevy/squares#1467](https://github.com/jlevy/squares/issues/1467); import bead
  `think-307l`), retained in
  [web/bailey-1467-n72-upper-2026-12-26/](web/bailey-1467-n72-upper-2026-12-26/README.md)
  with the replay here on this repository’s two maintained exact routes and the #1318
  review’s clean-room verifier.

- **[Zhang issue 1470 2026-12-27]** pins YiMing Zhang’s partial result on Q-022, four
  claims about the strict tiling inequality $s(q^2n) < q\,s(n)$ at small multipliers
  proved in the issue body, after Evan Daniel’s question, Hakan Karakuş, Sungjoon Ryu
  and Alex Gerko ([jlevy/squares#1470](https://github.com/jlevy/squares/issues/1470);
  import bead `think-sb7j`), retained in
  [web/zhang-1470-q022-multipliers-2026-12-26/](web/zhang-1470-q022-multipliers-2026-12-26/README.md)
  with the issue as fetched and the four inputs it cites from
  `Hakkush-07/square-packing@5debee2a3b81`, Gerko’s preprint pinned by digest.

- **Public Kaggle upper bounds at 46 counts (#1358 and #1362):** Stage 4 dual-route
  exact rational verification receipts (46/46 valid, queued for beyond-324 batch
  adoption under `think-31o1`, zero third-party witness bytes retained under OR-18) live
  in
  [web/de-winter-1358-1362-review-2026-12-23/](web/de-winter-1358-1362-review-2026-12-23/README.md).

- **[Bailey issue 1467 n72 Lean 2026-12-26]** pins Ender Bailey’s kernel-checked Lean
  4.36.0 formalization `Packings.N072.packs` without `native_decide` for `T-532` at
  $n = 72$ (`ender-bailey/square-packing-results@50b18cdae2e1`, `lean/N072.lean`, MIT,
  [jlevy/squares#1467](https://github.com/jlevy/squares/issues/1467); `T-536`, `V3/C3`,
  bead `think-u0z9`), with local `lake build` and `leanchecker` receipts in
  [web/wave6-lean-formalizations-review-2026-12-27/](web/wave6-lean-formalizations-review-2026-12-27/lean-builds-summary.log).

- **[Kleddamag s17 Lean 2026-12-26]** pins Marc Leonard Overbeck’s kernel-checked Lean
  4.36.0 formalization without `native_decide` of $s(17)$ optimality (`goal`) and the
  6-DOF optimal-packing family (`allBest`) (`Kleddamag/seventeen-squares-lean@a10c84f6`,
  MIT, [jlevy/squares#1464](https://github.com/jlevy/squares/issues/1464); `T-537`,
  `V3/C3`, reviewed under narrow owner exception `think-v5er` / `think-752p` A4 without
  reopening `#557`), with local build and `leanchecker` receipts in
  [web/wave6-lean-formalizations-review-2026-12-27/](web/wave6-lean-formalizations-review-2026-12-27/lean-builds-summary.log).

- **[Kleddamag s19 Lean 2026-12-26]** pins Marc Leonard Overbeck’s kernel-checked Lean
  4.36.0 formalization without `native_decide` of $s(19) = 3 + 4\sqrt{2}/3$ (`goal`) and
  coordinate-free Euclidean isometry equivalence (`Own.goal_iff`)
  (`Kleddamag/nineteen-squares-lean@0903f2fd`, MIT + Apache-2.0,
  [jlevy/squares#1465](https://github.com/jlevy/squares/issues/1465); `T-538`, `V3/C3`,
  bead `think-qvw8`), with local build and `leanchecker` receipts in
  [web/wave6-lean-formalizations-review-2026-12-27/](web/wave6-lean-formalizations-review-2026-12-27/lean-builds-summary.log).

- **[Karimi n5 uniqueness 2026-12-24]** pins Mohsen Karimi’s 12-page preprint and the
  attached 1-page elementary inscribed-square companion proof `Squares-1440.2.pdf`
  proving global uniqueness of Göbel’s optimal five-square packing at
  $s(5) = 2 + 1/\sqrt{2}$
  ([jlevy/squares#1440](https://github.com/jlevy/squares/issues/1440); `T-539`, `V3/C2`,
  bead `think-52j2`), with SHA-256 digests and audit pointer in
  [web/karimi-1440-n5-uniqueness-2026-12-24/](web/karimi-1440-n5-uniqueness-2026-12-24/README.md).

- **[asa.jp k2m8 Lean 2026-12-23]** — asa.jp (asa20261224),
  asa20261224/squares-k2-minus-8@c393827610a703c1f017c534c4a9905e49971070 (MIT licence,
  jlevy/squares#1399; Claude Opus 5.6 disclosed): Lean 4.37.1 proof of s(k^2 - 8) = k
  for every integer k >= 24 (SqCover.main and SqCover.main_range) via three
  area-and-line measure certificates and 54 native_decide evaluations, all 54 replayed
  here in PR #1413.

- **[de Winter s476 exact 2026-12-24]** — Joost de Winter,
  JoostdeWinter/square-packing@97b89e9a519832ac046898290b77a35e8565c92a (s476_proof/,
  MIT licence, jlevy/squares#1416; GPT-6.3 Astra and Claude Opus 5.6 disclosed): finite
  area-and-line covering certificate cover_k22.txt proving s(476) = 22 using asa.jp’s
  unmodified exact C checker verify_exact.c, replayed in full here in PR #1419.

- **[Tessera s521 exact 2026-12-23]** — Tessera (Tessera868), jlevy/squares#1405 (MIT
  licence on code/certificates, CC BY 4.0 on text; OpenAI ChatGPT Dot disclosed): finite
  area-and-line covering certificate side23-cover.txt proving s(521) = 23 using asa.jp’s
  unmodified verify_exact.c, replayed across all 12 columns under Apple Clang UBSan in
  Wave 6 PR 0.

- **[de Winter strip contraction 2026-12-24]** — Joost de Winter,
  JoostdeWinter/square-packing@2236f8f613735057a82aeb81a700e8d48ab3f61f
  (seven_lower_bounds_dec24/, MIT licence, jlevy/squares#1421; GPT-6.3 Astra and Claude
  Opus 5.6 disclosed): strip-contraction argument on asa.jp’s k >= 26 cover giving 7
  strict lower bounds at n = 775, 832, 891, 951, 952, 1014, 1015 and two general bounds
  for s(k^2 - 8 - j).

- **[Tessera contraction 1012-1015 2026-12-23]** — Tessera (Tessera868),
  jlevy/squares#1402 (Tessera_Contraction_Proofs.zip, MIT licence; OpenAI ChatGPT Dot
  and GPT-6.2 Astra disclosed): exact trapezoid integral, widened inset a_0 = 10.75, and
  matched-angle rule on T-443/T-458/T-462 proving strict lower bounds at n = 1012, 1013,
  1014, 1015 and sharper uniform contraction budgets for k >= 42.

- **[Karakuş k2m8 19-21 2026-12-24]** — Hakan Karakuş (Hakkush-07),
  Hakkush-07/square-packing@182e923753df4b49286f67a5726b23400e8812ce
  (verification/external/eight-deletions/, jlevy/squares#1424; ChatGPT and Codex
  disclosed): reported covering certificates for s(353) = 19, s(392) = 20, and s(433) =
  21\.

- **[Karakuş k2m8 17-18 2026-12-25]** — Hakan Karakuş (Hakkush-07),
  Hakkush-07/square-packing@eded2dcbab72b6fbb4a9354e29db55b1489490a9
  (verification/external/eight-deletions/selectors/, jlevy/squares#1447; ChatGPT and
  Codex disclosed): reported directional-selector certificates for s(281) = 17 and
  s(316) = 18.

- **[asa.jp k2m9 Lean 2026-12-25]** — asa.jp (asa20261224),
  asa20261224/squares-k2-minus-9 (MIT licence, jlevy/squares#1450): reported Lean 4.37.1
  proof of s(k^2 - 9) = k for every integer k >= 32 (158 native_decide evaluations) plus
  single-measure cover limits at (k, c) = (5,5), (7,6), (9,7), and (10,7).

- **[de Winter 673 lower bounds 2026-12-26]** — Joost de Winter,
  JoostdeWinter/square-packing (lower_bounds_dec26_walls/, MIT licence,
  jlevy/squares#1461): reported 673 raised weak lower bounds from n = 102 to n = 1000
  via cell-and-segment weights including 62 periodic wall patterns.

- **[FFMeat s40 exact Lean 2026-12-26]** — FFMeat,
  FFMeat/packing-40-unit-squares@bdbb40757e1f20e85f843e656bbfe03a88526cbf (tag v1.0, MIT
  licence, jlevy/squares#1462): reported Lean 4 optimality proof
  Packing40.squares_in_squares_40 for Göbel’s packing s(40) = 4 + 2*sqrt(2).

- **[FFMeat s29 exact Lean 2026-12-26]** — FFMeat,
  FFMeat/packing-29-unit-squares@73578bcc (MIT licence, jlevy/squares#1463): reported
  Lean 4 optimality proof squares_in_squares_29 and Sq29.least_side for the known
  29-square packing (5.9338334626759 < s(29) < 5.9338334626779).

- **[Bailey s41 s42 lower 2026-12-26]** — Ender Bailey,
  ender-bailey/square-packing-results (MIT licence, jlevy/squares#1466): reported
  45-mark computer-assisted lower bounds s(42) >= 6.95 (improving 6.94) and s(41) >=
  6.90 with dual C++/Numba checkers and companion lean-42 soundness library.

- **[Budnitz s354 line charge 2026-12-26]** — Jacob Budnitz (budnitzjacob-design),
  jlevy/squares#1468: reported line-segment measure certificate charges/354/lines.txt
  proving s(354) = 19, submitted with an attribution and certificate registration
  request.

- **[asa.jp k2m10 Lean 2026-12-27]** — asa.jp (asa20261224),
  asa20261224/squares-k2-minus-10@8c7ba69290 (MIT licence, think-fzru): Lean 4.37.1
  proof of s(k^2 - 10) = k for every integer k >= 42 (n = 1,754 first; 248 native_decide
  evaluations, exact mass deficit 83902855/8388608 > 10), audited read-only in Wave 6 PR
  0\.

- **[de Winter issue 1318 upper bounds 2026-12-17]** — Joost de Winter,
  JoostdeWinter/square-packing (kaggle_level_dec17/, MIT licence, Pass 1 @94b9193c and
  Pass 2 @3448143e, jlevy/squares#1318; GPT-6.3 Astra and Claude Opus 5.5 disclosed):
  eight exact rational packings at n = 533, 544, 549, 581, 789, 847, 902, and 907,
  dual-route verified at V3/C3 in PR #1341.

- **[de Winter issue 1359 upper bounds 2026-12-21]** — Joost de Winter,
  JoostdeWinter/square-packing@c2621e8b (kaggle_level_dec21/, MIT licence,
  jlevy/squares#1359; upstream Union Register v234): two exact rational packings at n =
  548 and n = 693, dual-route verified at V3/C3.

- **[de Winter issue 1365 upper bounds 2026-12-22]** — Joost de Winter (submitted via
  JoostdeWinter641, merged into Joost de Winter under owner decision A2),
  JoostdeWinter/square-packing@c2621e8b (kaggle_level_dec22/, MIT licence,
  jlevy/squares#1365): four exact rational packings at n = 593, 735, 924, 925.

- **[de Winter issue 1366 upper bounds 2026-12-22]** — Joost de Winter (submitted via
  JoostdeWinter641, merged under owner decision A2),
  JoostdeWinter/square-packing@c2621e8b (n464_n509_n817/, MIT licence,
  jlevy/squares#1366): three exact rational packings at n = 464, 509, and 817.

- **[de Winter issue 1367 n861 2026-12-22]** — Joost de Winter,
  JoostdeWinter/square-packing@c2621e8b (n861/, MIT licence, jlevy/squares#1367; after
  cosmorin and jazivxt): exact rational packing at n = 861.

- **[prvsiyan issue 1369 upper bounds 2026-12-22]** — prvsiyan (filed by cubres),
  cubres/unit-square-certificates@d0551b8a (Apache-2.0, jlevy/squares#1369; upstream
  jazivxt, akibshaikh07, avazaku): fifteen exact rational packings across n = 461..986,
  dual-route verified at V3/C3.

- **[de Winter issue 1370 n862 2026-12-22]** — Joost de Winter,
  JoostdeWinter/square-packing@c2621e8b (n862/, MIT licence, jlevy/squares#1370; after
  Alessandro Daldossi): exact rational packing at n = 862.

- **[de Winter issue 1371 n932 2026-12-22]** — Joost de Winter,
  JoostdeWinter/square-packing@c2621e8b (n932/, MIT licence, jlevy/squares#1371; after
  akibshaikh07): exact rational packing at n = 932.

- **[prvsiyan issue 1390 upper bounds 2026-12-23]** — prvsiyan (filed by cubres),
  cubres/unit-square-certificates@2142d6b4 (batches/2026-12-23-astra/, MIT batch over
  Apache-2.0 starting packings, jlevy/squares#1390; GPT-6.3 Astra disclosed): five exact
  rational packings at n = 603, 654, 707, 762, and 819.

- **[de Winter issue 1395 upper bounds 2026-12-23]** — Joost de Winter,
  JoostdeWinter/square-packing@8ae6f7c6 (fourteen_packings_dec23/, MIT licence with
  upstream CC BY 4.0 / Apache-2.0 notices, jlevy/squares#1395; GPT-6.3 Astra and Claude
  Opus 5.6 disclosed): fourteen exact rational packings across n = 342..999.

- **[de Winter issue 1418 upper bounds 2026-12-24]** — Joost de Winter,
  JoostdeWinter/square-packing@91e42d40 (seventeen_packings_dec24/, MIT licence with
  upstream CC BY 4.0 / CC BY-SA 4.0 / Apache-2.0 notices per F19, jlevy/squares#1418;
  GPT-6.3 Astra and Claude Opus 5.6 disclosed): seventeen exact rational packings across
  n = 342..975.

- **[Dewever issue 1443 upper bounds 2026-12-24]** — Jeoffrey Dewever (Nevska; submitted
  and n = 757 refined by Joost de Winter with GPT-6.3 Astra, Nevska-Seven-Refined.zip,
  CC BY 4.0 / Apache-2.0, jlevy/squares#1443): six beyond-horizon exact rational
  packings at n = 334, 648, 755, 757, 929, and 992 (in-horizon n = 304 is adopted
  separately in Wave 6 PR 4).

- **[de Winter issue 1448 n341 2026-12-25]** — Joost de Winter,
  JoostdeWinter/square-packing@5aa5ddde (n341/, MIT licence, jlevy/squares#1448; Claude
  Opus 5.6 disclosed; starts from Nevska’s n = 304 + row of 37): exact rational packing
  at n = 341.

- **[de Winter issue 1455 upper bounds 2026-12-25]** — Joost de Winter,
  JoostdeWinter/square-packing@5aa5ddde (n704_n759_n966/, updated 26 December 2026 at
  bf0abe9, MIT licence, jlevy/squares#1455; Claude Opus 5.6 disclosed): three exact
  rational packings at n = 704, 759, and 966.

- **[de Winter issue 1458 upper bounds 2026-12-26]** — Joost de Winter,
  JoostdeWinter/square-packing@5aa5ddde (n378/ and n412_n413_n547/, MIT licence,
  jlevy/squares#1458; Claude Opus 5.6 disclosed): four exact rational packings at n =
  378, 412, 413, and 547.

- **[de Winter issue 1459 upper bounds 2026-12-26]** — Joost de Winter,
  JoostdeWinter/square-packing@5aa5ddde (kaggle_level_dec26/, MIT licence,
  jlevy/squares#1459; upstream prvsiyan, akibshaikh07, Union Register): six exact
  rational packings at n = 342, 457, 553, 602, 653, and 802.

- **[de Winter issue 1472 upper bounds 2026-12-27]** — Joost de Winter,
  JoostdeWinter/square-packing@5aa5ddde (n412_n591_n654_n746/, MIT licence,
  jlevy/squares#1472; GPT-6.3 Astra and Claude Opus 5.6 disclosed): four exact rational
  packings at n = 412, 591, 654, and 746.

- **[de Winter issue 1474 upper bounds 2026-12-27]** — Joost de Winter,
  JoostdeWinter/square-packing@5aa5ddde (n460_n984/, MIT licence, jlevy/squares#1474;
  GPT-6.3 Astra and Claude Opus 5.6 disclosed): two exact rational packings at n = 460
  and n = 984.

- **[de Winter issue 1449 n295 2026-12-25]** — Joost de Winter (submitted via
  JoostdeWinter641, merged with Joost de Winter under owner decision A2; Claude Opus 5.6
  disclosed), JoostdeWinter/square-packing@4d6eee84 (n295_dec25/, MIT licence,
  jlevy/squares#1449): exact Q(sqrt(2)) packing of 295 unit squares at side (17 +
  13*sqrt(2))/2 = 17.6923881554251178 …, beating T-370 by 5.654774e-3.

- **[de Winter s41 exact 2026-12-28]** — Joost de Winter,
  JoostdeWinter/square-packing@8acb4985 (`s41_proof/`, MIT licence, jlevy/squares#1489):
  a candidate computer-assisted proof that $s(41) = 6.92669309446880223158\ldots$, the
  side of Thomas Schadt’s packing as David Ellsworth refined and optimized it, by 45
  marks with four left empty in 37,526 classes, after FFMeat’s mark proofs for 29 and
  40; AI models (Claude Opus 5.6, Gemini Neon, GPT-6.3 Astra) did the work under his
  direction, as the folder states.
  Retained in part, the rest pinned by digest, in
  [web/de-winter-1489-s41-exact-2026-12-28/](web/de-winter-1489-s41-exact-2026-12-28/README.md).

- **[Nevska issue 1443 n304 2026-12-24]** — Jeoffrey Dewever (Nevska; submitted by Joost
  de Winter in Nevska-Seven-Refined.zip, upstream Kaggle dataset
  nevska/squares-in-squares-explorer-files v22, CC BY 4.0 / Apache-2.0,
  jlevy/squares#1443): exact 60-digit rational packing of 304 unit squares at side
  17.9180054728258519... (12-place ceiling 17.918005472826), beating T-369 by
  2.938621e-3.

- **[de Winter selectors 58 93 217 2026-12-28]** — Joost de Winter,
  JoostdeWinter/square-packing@c1e86ec56c124257a32ed5da6a04dd1cafee2b07 (s58_proof/ and
  s93_s217_proof/, MIT licence, jlevy/squares#1485 and #1486; Claude Opus 5.6
  disclosed): directional-selector tables with free shifts proving s(58) = 8, s(93) = 10
  and s(217) = 15, checked by verify.cpp in integer arithmetic; reported, un-audited
  here.

- **[de Winter s952 exact 2026-12-28]** — Joost de Winter,
  JoostdeWinter/square-packing@591f56ddbdb416f62257b5b25cbd105a5f668aa9 (s952_proof/,
  MIT licence, jlevy/squares#1490; GPT-6.3 Astra and Claude Opus 5.6 disclosed):
  cell-and-segment covering table reported to prove s(952) = 31, checked by verify31.c,
  a modified copy of asa.jp’s exact C checker; reported, un-audited here.

- **[de Winter s891 s1671 exact 2026-12-29]** — Joost de Winter,
  JoostdeWinter/square-packing@1dd41886ad8a6249396958e79bc7ecb7f724f611
  (s891_s1671_proof/, MIT licence, jlevy/squares#1496; GPT-6.3 Astra and Claude Opus 5.6
  disclosed): two cell-and-segment covering tables reported to prove s(891) = 30 and
  s(1671) = 41, checked by verify.c, an adaptation of asa.jp’s exact C checker by way of
  verify31.c; reported, un-audited here.
  Retained in
  [web/de-winter-s891-s1671-exact-2026-12-29/](web/de-winter-s891-s1671-exact-2026-12-29/README.md).

- **[de Winter s775 s832 exact 2026-12-29]** — Joost de Winter,
  JoostdeWinter/square-packing@2b8a0ac8d28a4c70e0114b2bccb360b3d5e08ad4
  (s775_s832_proof/, MIT licence, jlevy/squares#1498; GPT-6.3 Astra and Claude Opus 5.6
  disclosed): two cell-and-segment covering tables reported to prove s(775) = 28 and
  s(832) = 29, checked by verify.c, whose part from `#include <stdint.h>` to
  `#ifndef NO_MAIN` is byte-identical to the checker of
  [de Winter s891 s1671 exact 2026-12-29]; reported, un-audited here.
  Retained in
  [web/de-winter-s775-s832-exact-2026-12-29/](web/de-winter-s775-s832-exact-2026-12-29/README.md).

- **[de Winter s1590 exact 2026-12-29]** — Joost de Winter,
  JoostdeWinter/square-packing@07982abaf876930b0223a467ea08da125f794533 (s1590_proof/,
  MIT licence, jlevy/squares#1500; GPT-6.3 Astra and Claude Opus 5.6 disclosed): a
  cell-and-segment covering table reported to prove s(1590) = 40, checked by verify.c,
  whose part from `#include <stdint.h>` to `#ifndef NO_MAIN` is byte-identical to the
  checker of [de Winter s891 s1671 exact 2026-12-29]; reported, un-audited here.
  Retained in
  [web/de-winter-s1590-exact-2026-12-29/](web/de-winter-s1590-exact-2026-12-29/README.md).

- **[de Winter five units 2026-12-29]** — Joost de Winter,
  JoostdeWinter/square-packing@c94cd7679ba1e71d93152e3f64fc8ed097516d4b
  (five_units_dec29/, MIT licence, jlevy/squares#1501; GPT-6.3 Astra and Claude Opus 5.6
  disclosed): $s(n)^2 \ge \min\{(k + 1)^2, n + 5\}$ for $6 \le k \le 31$ and
  $k^2 < n < (k + 1)^2$, strict where $s(n) < k + 1$, so $P(\sqrt{k^2 + 6}) = k^2$,
  citing Karakuş’s *Five units above the area bound* for $k \le 20$, which it also
  settles from earlier results, and by earlier reported bounds with 19 new area tables
  for $21 \le k \le 31$; reported, un-audited here.
  Retained in
  [web/de-winter-five-units-2026-12-29/](web/de-winter-five-units-2026-12-29/README.md).

- **[de Winter 22 lower bounds 2026-12-29]** — Joost de Winter, the same revision
  (five_units_dec29/area/, MIT licence, jlevy/squares#1501; GPT-6.3 Astra and Claude
  Opus 5.6 disclosed): 19 area tables of total mass below $n$, checked by the unchanged
  geometric engine of #1290, reported to give 22 strict lower bounds from
  $s(442) > 21.149$ to $s(965) > 31.145$, three of them by one border step; reported,
  un-audited here. Retained in the same packet.

- **[de Winter s41 second check 2026-12-29]** — Joost de Winter,
  JoostdeWinter/square-packing@79b8acae (`s41_proof/second_check/`, MIT licence,
  jlevy/squares#1489): a second check of 21 of the 37 exceptional cases of
  [de Winter s41 exact 2026-12-28], by the checker of its ordinary cases on a board of
  side 6.9266931, above the exact side; the other 16 cases and the exact side rest on
  the folder’s `gpt/` programs alone.
  Claude Opus 5.6 is disclosed as making the check; reported, not run here.
  Retained in
  [web/de-winter-1489-s41-second-check-2026-12-29/](web/de-winter-1489-s41-second-check-2026-12-29/README.md).

- **[de Winter PDF sources 2026-12-29]** — Joost de Winter,
  JoostdeWinter/square-packing@8323c898 (`pdf_sources/`, MIT licence,
  jlevy/squares#1498): the Python and ReportLab scripts of `SquareMath-775-832.pdf` of
  [de Winter s775 s832 exact 2026-12-29], the originals, and of `Proof.pdf` of
  [de Winter s891 s1671 exact 2026-12-29], written afterwards to give the same PDF;
  there is no TeX. GPT-6.3 Astra and Claude Opus 5.6 disclosed.
  Retained, but its fonts, in
  [web/de-winter-pdf-sources-2026-12-29/](web/de-winter-pdf-sources-2026-12-29/README.md).

- **[goodpjw2008 Union Register v324 2026-12-28]** pins goodpjw2008’s Kaggle dataset
  Squares in Squares Union and Register Packings, version 324 (CC BY 4.0), by its
  versioned address and the SHA-256 digests of `submission.csv` and `per_n.csv`, which
  credits each count’s layout and its improvements.
  Joost de Winter pointed to its packings at 17 counts in
  [jlevy/squares#1488](https://github.com/jlevy/squares/issues/1488) and asks no credit.
  This repository’s exact reading of the public rows, decided on both maintained routes,
  gives `T-581`, `V3/C3`; the receipts are in the packet below, which keeps of the
  source only four `per_n.csv` columns at the 17 counts, for the credit:
  [web/kaggle-1488-review-2026-12-29/](web/kaggle-1488-review-2026-12-29/README.md)
  (bead `think-pu2m`).

- **[Miranda Kaggle verified packings v4 2026-12-28]** pins Emanuele Miranda’s Kaggle
  dataset Squares in Squares: Verified Packings, version 4 (CC BY 4.0), by its versioned
  address and the SHA-256 digests of its zip and `packings.csv`, packings from his own
  search started from public layouts his notebooks credit.
  Joost de Winter pointed to them at six counts in #1488 and asks no credit; the exact
  reading gives `T-582`, `V3/C3`, with the same receipts.

- **[FFMeat s40 uniqueness Lean 2026-12-28]** — FFMeat,
  FFMeat/packing-40-unit-squares@a0a9abc0cca1f5ccff784ab66a209b49f76a90b5 (tag v1.1,
  uniqueness/, MIT licence, comment on jlevy/squares#1462): reported Lean 4 theorem
  CheckForty.minimum_and_uniqueness, that Göbel’s packing is the only packing of 40 unit
  squares at side 4 + 2*sqrt(2), up to numbering (`T-583`, `V0/C0`, bead `think-ccbc`).

- **[Karakuş sharp waste Lean 2026-12-28]** — Hakan Karakuş (Hakkush-07),
  Hakkush-07/square-packing@67b915fc4a47e7d2af7c763e2f30c10cb22c62d8
  (SquarePacking/WastedSpace/Row.lean, papers/sharp-waste-at-a-fixed-fractional-part,
  Apache-2.0 Lean and CC BY 4.0 papers, jlevy/squares#1491; ChatGPT and Codex
  disclosed): review-audited Lean 4 proof (A-047, local Lean build pending `think-hxer`)
  that $W(k + r) = 2\min\{kr, A(1 - r)^{2/5}k^{3/5}\} + o(k^{3/5})$ uniformly in
  $0 \le r \le 1$, $A = 10/3^{3/5}$, with its consequences;
  [stage 4 review](../../docs/project/reviews/review-2026-12-30-karakus-1491-sharp-leading-waste.md)
  and [review receipts](web/karakus-1491-review-2026-12-30/README.md).

- **[Karakuş orientations Lean 2026-12-28]** — Hakan Karakuş (Hakkush-07),
  Hakkush-07/square-packing@67b915fc4a47e7d2af7c763e2f30c10cb22c62d8
  (SquarePacking/WastedSpace/NonintegerOptima/ and the orientation modules, Apache-2.0
  Lean and CC BY 4.0 papers, jlevy/squares#1492; ChatGPT and Codex disclosed):
  review-audited Lean 4 proofs (A-048, subsuming A-045; local Lean build pending
  `think-hxer`) that for large $n$ two orientations suffice for an optimum iff $s(n)$ is
  an integer and large noninteger optima need three inclinations, with sharp orders by
  orientation count, $W_2(L) \le 5 L^{2/3}$, and $W(L) \le W_3(L) \le 1800 L^{3/5}$ for
  $L \ge 2000^5$;
  [stage 4 review](../../docs/project/reviews/review-2026-12-30-karakus-1492-1493-orientations-and-grid.md)
  and [review receipts](web/karakus-1492-1493-review-2026-12-30/README.md).

- **[Karakuş first extra square Lean 2026-12-28]** — Hakan Karakuş (Hakkush-07),
  Hakkush-07/square-packing@67b915fc4a47e7d2af7c763e2f30c10cb22c62d8
  (GridThreshold.lean, OrientationThreshold.lean, Finite/UniformGap.lean,
  Transition.lean, Apache-2.0 Lean and CC BY 4.0 papers, jlevy/squares#1493; ChatGPT and
  Codex disclosed): review-audited Lean 4 proofs (A-032, local Lean build pending
  `think-hxer`) that $s(k^2 + 1) - k = \Theta(k^{-2/5})$ with both bounds unconditional,
  exact grid optimality on $[k, k + c k^{-2/5})$, $s(k^2 + m) - k = \Theta(k^{-2/5} +
  m/k)$, and the coefficient $A$ for $m = o(k)$;
  [stage 4 review](../../docs/project/reviews/review-2026-12-30-karakus-1492-1493-orientations-and-grid.md)
  and [review receipts](web/karakus-1492-1493-review-2026-12-30/README.md).

- **[Karakuş simple lower bound 2026-12-28]** — Hakan Karakuş (Hakkush-07),
  Hakkush-07/square-packing@67b915fc4a47e7d2af7c763e2f30c10cb22c62d8
  (papers/a-simple-lower-bound-for-square-packing, CC BY 4.0, jlevy/squares#1494;
  ChatGPT and Codex disclosed): reported s(n) >= min{k + 1, sqrt(n + 5), 4 + sqrt((k -
  4)^2 + m)} for every n >= 36, dominating Hosono’s T-180, with a finite step on de
  Winter’s 21.1936 cover.

- **[Karakuş 229 lower bounds 2026-12-28]** — Hakan Karakuş (Hakkush-07),
  Hakkush-07/square-packing@67b915fc4a47e7d2af7c763e2f30c10cb22c62d8
  (verification/external/interpolation/, Apache-2.0, with Joost de Winter’s MIT
  witnesses of #1461, jlevy/squares#1494; ChatGPT and Codex disclosed): reported 229
  weak lower bounds from s(315) >= 17.9474575694 to s(1014) >= 31.9484028893 by
  whole-period extension and tapered interpolation of de Winter’s periodic covers.

- **[Karakuş limiting grid deficiency Lean 2026-12-29]** — Hakan Karakuş (Hakkush-07),
  Hakkush-07/square-packing@fb098468dd0c894b28db1ca261bce46affb1d104
  (SquarePacking/Deficiency/WallSequence.lean, SharpLimit.lean,
  papers/the-limiting-grid-deficiency-in-square-packing, Apache-2.0 Lean and CC BY 4.0
  papers, jlevy/squares#1505; ChatGPT and Codex disclosed): review-audited Lean 4 proof
  (A-049 and A-050, local Lean build pending `think-6eev`), with no hypothesis, that
  $\liminf c^*(k)/k^{3/8} \ge 64/18^{3/8} \approx 21.6497$, and conditional limit
  $\lim c^*(k)/k^{3/8} = 64/18^{3/8}$ given Hiroaki Hosono’s Theorem 2 (A-024);
  [stage 4 review](../../docs/project/reviews/review-2026-12-30-karakus-1505-limiting-deficiency.md)
  and [review receipts](web/karakus-1505-review-2026-12-30/README.md).

- **[Li three-phase wasted area Lean 2026-12-30]** — Xingchen Li (lixc21),
  lixc21/square-packing@4070f3cc76f126a5db341c4f28f7589e13ab83e0 (paper/main.tex and
  main.pdf, SquarePacking/Main.lean, CC BY 4.0 manuscript and MIT Lean,
  jlevy/squares#1506; AI assistance stated in the issue): review-audited manuscript and
  statically audited Lean 4 three-phase bounds (A-051 to A-054, local Lean build pending
  `think-wi9d`) $c\max(k^{3/8}, k^{6/11}\delta^{3/11}, k^{3/5}\delta^{2/5}) \le
  W(k - \delta) \le C\max(\dots)$ for every integer $k \ge 2$ and $0 < \delta \le 1/2$,
  with explicit rationals $c_{\mathrm{lb}} \approx 8.2251\times 10^{-171}$ and
  $C_{\mathrm{ub}} = 2\times 10^{24}$ in Lean and $c = 10^{-20}, C = 10^6$ in the
  manuscript;
  [stage 4 review](../../docs/project/reviews/review-2026-12-30-li-1506-three-phase-waste.md)
  and [review receipts](web/li-1506-review-2026-12-30/README.md).

- **[de Winter issue 1269 upper bounds 2026-12-15]** — Joost de Winter,
  JoostdeWinter/square-packing at 56662d3998ed55f216c1bca5cd948a8f9b0f4e1a (n497_n592/,
  added at 4d72ad16, MIT licence, jlevy/squares#1269; 497 refines prvsiyan’s packing and
  592 combines tilted sections from areebbb and avazaku; GPT-6.3 Astra disclosed): exact
  rational packings at n = 497 and 592, dual-route verified at V3/C3 (T-593).

- **[de Winter issue 1270 n636 2026-12-15]** — Joost de Winter,
  JoostdeWinter/square-packing at 56662d3998ed55f216c1bca5cd948a8f9b0f4e1a (n636/, MIT
  licence, jlevy/squares#1270; construction credits to samanyu1808, goodpjw2008, Alex
  Chilton, Sergio Fernández Rubio and Evan Daniel; GPT-6.3 Astra disclosed): an exact
  rational packing at n = 636 below Göbel’s 1979 bound 13 + 9*sqrt(2), dual-route
  verified at V3/C3 (T-594) and superseded at 636 by T-561.

- **[Kaggle layouts refined in issue 1271 2026-12-15]** — Alex Chilton, Squares in
  Squares Starter Kit version 193 (328, 335, 374, 379, 423 and 908), and Evgen Dvorkin,
  Squares in Squares Dataset v1 (Packing Atlas) version 55 (737 and 971), Kaggle
  datasets: public layouts that Joost de Winter refined lightly and attached as exact
  rational Witness/v2 files in eight-refinements.zip to jlevy/squares#1271 (SHA-256
  6e5ebf1394c342d3b0c778e20e92619374afe2474c9adeccc4983e1d57fef245; no refinement credit
  asked; GPT-6.3 Astra disclosed).
  Dual-route verified at V3/C3 (T-595). Licences of the two datasets not recorded here.

- **[de Winter issue 1278 pinwheels 2026-12-16]** — Joost de Winter,
  JoostdeWinter/square-packing at 4d837b7774be62fbf86707f1e17df99a9ce4fee7
  (pinwheels_dec16/, MIT licence with Evan Daniel’s MIT notice, jlevy/squares#1278;
  GPT-6.3 Astra disclosed): eight exact rational pinwheel packings at n = 343, 421, 556,
  707, 876, 937, 999 and 1000, the latest version at each count, dual-route verified at
  V3/C3 in four passes (T-596); the lineage is the author’s comment of 23 December 2026
  (earliest pinwheels of the type by Guilherme Dias da Fonseca and Samanyu-dev on
  Kaggle, then the author’s 157 of #958 and Evan Daniel’s). The issue’s 735, 912 and 978
  are left out at the author’s request.

- **[Kaggle layouts refined in issue 1281 2026-12-19]** — Public Kaggle layouts whose
  per-count credits are those of goodpjw2008’s Squares in Squares Union and Register
  Packings (per_n.csv), lightly refined by Joost de Winter, who asks no credit, and
  attached to jlevy/squares#1281 as three-refinements.2.zip (16 December 2026) and
  SquareMath-1281-805-911-980.zip (19 December 2026, both under the MIT licence as the
  author states; GPT-6.3 Astra disclosed): exact rational packings at n = 805, 911 and
  980, dual-route verified at V3/C3 (T-597). Receipts outside Git.

- **[de Winter issue 1302 n373 2026-12-16]** — Joost de Winter,
  JoostdeWinter/square-packing at da4722b87cb17e8c2f1f2cb7bebf682a71f50589 (n373_dec16/,
  MIT licence, jlevy/squares#1302; two 84-square blocks cropped from the 498-square
  packing in pablodiegoo’s CC0 Kaggle dataset, which the issue asks to credit; GPT-6.3
  Astra disclosed): an exact rational packing at n = 373, dual-route verified at V3/C3
  (T-598).

- **[de Winter issue 1332 upper bounds 2026-12-19]** — Joost de Winter,
  JoostdeWinter/square-packing at d0c696d31dfbc6cf2961de4282b0e471ceb8e809 (n678_n731/,
  MIT licence, jlevy/squares#1332; both start from the public 731-square layout of
  goodpjw2008’s Kaggle Union Register credited to JoeGun (jonathan1506), Malyshev Danil
  and Alessandro Daldossi; GPT-6.3 Astra disclosed): exact rational packings at n = 678
  and 731, dual-route verified at V3/C3 (T-599). Receipts outside Git.

- **[goodpjw2008 Union Register v234 via issue 1358 2026-12-20]** — goodpjw2008, Kaggle
  dataset Squares in Squares Union and Register Packings, version 234 of 20 December
  2026 (CC BY 4.0 as jlevy/squares#1358 gives it), whose credits name each count’s
  authors; pointed to in #1358 by Joost de Winter, who asks no credit and attached exact
  rational certificates (Squares-1358.zip, SHA-256
  63dad161bfaf4b9c09c38951c1af7056aa863c1bd3446346f1560cd187370218). Three counts, 934,
  982 and 993, registered as T-600.

- **[goodpjw2008 Union Register v245 via issue 1362 2026-12-21]** — goodpjw2008, Kaggle
  dataset Squares in Squares Union and Register Packings, version 245 of 21 December
  2026 (CC BY 4.0 as jlevy/squares#1362 gives it); the per-count credits are those of
  the archive’s credits.csv.
  Joost de Winter converted 43 public packings to exact rational Witness/v2 files
  (Squares-43.1.zip, SHA-256
  b015227c6d9c19e180219beadac7bd3466141762b951e0018bdda63e514be92d) and asks no credit.
  The 43 counts from 327 to 987 registered as T-601, superseded at 14 of them by shorter
  registered packings.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
