# De Winter’s Sources of the Proof Notes on 775, 832, 891 and 1671 Squares, Pinned 2026-12-29

This packet retains the folder `pdf_sources/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing): the
Python and ReportLab scripts that make `SquareMath-775-832.pdf`, the proof note of
$s(775) = 28$ and $s(832) = 29$ (T-588, T-589,
[#1498](https://github.com/jlevy/squares/issues/1498)), and `Proof.pdf`, the proof note of
$s(891) = 30$ and $s(1671) = 41$ (T-586, T-587,
[#1496](https://github.com/jlevy/squares/issues/1496)).

Its Frontier key is **[de Winter PDF sources 2026-12-29]**. The author published the
folder in answer to the question the project’s final reply on #1498 put, whether the
TeX of the two folders’ PDFs would be published, in his comment of 17:05:21Z on
29 December 2026
([issuecomment-8193301717](https://github.com/jlevy/squares/issues/1498#issuecomment-8193301717)).
The bead `think-cokq` owns its intake.
The claims below are stated as the source states them.
Nothing here has built either PDF or run any program of the source; the scripts are data.
The two PDFs themselves are retained in
[`de-winter-s775-s832-exact-2026-12-29`](../de-winter-s775-s832-exact-2026-12-29/README.md)
and
[`de-winter-s891-s1671-exact-2026-12-29`](../de-winter-s891-s1671-exact-2026-12-29/README.md).

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/JoostdeWinter/square-packing> |
| Revision | [`8323c89818e0e86e75db62065306ac96e7745492`](https://github.com/JoostdeWinter/square-packing/tree/8323c89818e0e86e75db62065306ac96e7745492/pdf_sources), tree `cc6e860a7990868b3f155ec025e051dc73395cc2`, folder tree `facddad1fc55bf4b46d02446dbcd34c714e6f207`, “Add the sources of the proof notes on 775, 832, 891 and 1671 squares”, with a Co-Authored-By trailer naming Claude Opus 5.6 |
| Committed | 2026-12-29T17:01:11Z (authored at the same second), by Joost de Winter, the only commit that touches `pdf_sources/`; besides the folder it changes one line of `README.md` and of `SHA256SUMS` in each of `s775_s832_proof/` and `s891_s1671_proof/` |
| Head when retrieved | The same commit, by `git ls-remote` at 2026-12-29T17:16:20Z |
| Pin | The commit the comment links |
| Retrieved | 2026-12-29T17:16Z: a clone without blobs and a sparse checkout of `pdf_sources/` and the two proof folders at the pin |
| Licence | MIT, copyright (c) 2026 Joost de Winter, the root `LICENSE`; `pdf_sources/` has no licence file of its own. The fonts in `pdf_sources/fonts/` carry their own: `DejaVu-license.txt` for the five DejaVu fonts (the Bitstream Vera licence, DejaVu’s changes in the public domain), `Inter-OFL.txt` and `Lora-OFL.txt` for the three Inter and Lora fonts (SIL Open Font License 1.1) |
| Pinned subtree | 26 files, 3,453,359 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 14 files, 70,212 bytes, byte-identical under [`square-packing/`](square-packing/) |
| Request | The comment above, on the closed issue [#1498](https://github.com/jlevy/squares/issues/1498) |

## Credit and AI Assistance, as the Source States Them

The folder’s `README.md` says: “GPT-6.3 Astra wrote the notes and these scripts under
the direction of Joost de Winter.
Claude Opus 5.6 wrote `build.py`, adapted `make_proof.py` to this folder and compared the
PDFs.” The comment says: “GPT-6.3 Astra wrote the notes and the scripts.
Claude Opus 5.6 prepared the folder and compared the PDFs.” `note.py` and `refs.py` begin
with the line `# GPT-6.3 Astra`. The commit carries a Co-Authored-By trailer naming
Claude Opus 5.6.

## What the Source Claims

- There is no TeX: both PDFs were made with Python and the ReportLab library.
- `note.py`, with its helper `refs.py`, is the original source of
  `SquareMath-775-832.pdf`. `refs.py` reads the tables and logs of `s775_s832_proof/`,
  and the four files `plain28.json`, `plain29.json`, `guided28.json` and `guided29.json`
  hold the measured times `note.py` prints.
- The original script of `Proof.pdf` could not be found. `make_proof.py` was written
  afterwards to give the same PDF; its docstring calls it “This editable reconstruction”
  that reads the tables, the verifier logs and the recorded CPU times of
  `s891_s1671_proof/` and reads no PDF.
- `python build.py` makes both PDFs again into a folder `output`, with `requirements.txt`
  (`numpy>=1.24`, `Pillow>=10`, `reportlab==4.4.10`) and the fonts in `fonts/`. It makes
  only the PDFs and does not repeat the proofs.
- On 29 December 2026 both PDFs were made again with these files: compared with the PDFs
  in the proof folders, “the text is the same and every page is the same picture at 150
  dots per inch” (the README); “the text is the same and every page looks identical”
  (the comment).
- The comment adds that the tables, the logs and the program `verify.c` did not change.
  The folder’s README also says that the files of the 952-square note are in
  `s952_proof/`, “including its TeX source”.

## What Is Retained

Of the 26 files in the manifest, 14 are retained byte-identical at their upstream paths:
`pdf_sources/README.md`, `build.py`, `note.py`, `refs.py`, `make_proof.py`,
`requirements.txt` and the four timing files, and `README.md` and `SHA256SUMS` of
`s775_s832_proof/` and of `s891_s1671_proof/` as this commit changes them.
Those four belong to subjects whose packets,
[`de-winter-s775-s832-exact-2026-12-29`](../de-winter-s775-s832-exact-2026-12-29/README.md)
and
[`de-winter-s891-s1671-exact-2026-12-29`](../de-winter-s891-s1671-exact-2026-12-29/README.md),
pin `2b8a0ac` and `1dd4188`; they are kept here because a new packet for either subject
at this pin would take the existing packet’s name, on the same date.
Twelve are **pinned by digest only**:

- the eleven files of `pdf_sources/fonts/`, eight TrueType fonts of 3,369,416 bytes and
  their three licence texts (12,659 bytes). The scripts embed the fonts in the PDFs; they
  decide nothing in either proof, and no project tool builds the PDFs.
- the root `LICENSE`, byte-identical to the copy the packet
  [`de-winter-s952-exact-2026-12-28`](../de-winter-s952-exact-2026-12-28/) retains; its
  basis, the MIT licence stated above, is this packet’s too.

## Checks Made Here

One program written for the intake, kept in [`checks/`](checks/) with its output. It
reads the files as data, and it neither runs nor imports any program of the source. It
decides what the commit changes in the two proof folders and that the PDFs it gives
sources for are the ones the record retains, and nothing about whether the scripts make
those PDFs.

- [`checks/pdf_sources.py`](checks/pdf_sources.py) ([output](checks/pdf-sources.txt)):
  the SHA-256 that each folder’s `SHA256SUMS` at this pin states for its PDF,
  `8e939af7…` for `SquareMath-775-832.pdf` and `19f73819…` for `Proof.pdf`, is the
  SHA-256 of the copy the folder’s packet retains (at `2b8a0ac` and `1dd4188`), so the
  PDFs have not changed. Each `SHA256SUMS` differs from the retained one in the README’s
  line only, whose new digest is that of the README retained here, so every other file
  the two lists name, the tables, the logs and `verify.c` among them, keeps the digest it
  had, as the comment says. Each README differs
  from the retained one in one line (line 5 and line 54), and deleting the sentence “Its
  source is in [pdf_sources](../pdf_sources).” from it gives the old line, so the change
  adds that link and nothing else. The four timing files equal the eight-thread native
  rows of `s775_s832_proof/Replay.md` (713.58, 723.74, 380.34 and 406.89 CPU-seconds;
  95.12, 102.60, 48.56 and 59.31 wall-seconds). Its two controls, a README with one more
  word changed and a `SHA256SUMS` with the PDF’s digest altered, are refused.

Run from `packing/` as
`.venv/bin/python -I resources/web/de-winter-pdf-sources-2026-12-29/checks/pdf_sources.py NEW_ROOT OLD_775_FOLDER OLD_891_FOLDER`,
with the command in the output’s first line; it takes under a second.

The claim that the scripts make the published PDFs, the same text and the same pages, is
the source’s and is not checked here: checking it would mean running the scripts.

## Check

From `packing/`:
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source de-winter-pdf-sources-2026-12-29 --check`
re-derives the record and the manifest from the retained files.

## Still to Do

One rebuild, which `think-6uza`’s notes carry: making both PDFs again from the retained
scripts, in a sandbox with ReportLab pinned and the fonts fetched by their digests, would
test the source’s claim that they give the published PDFs.
The audits of the two proofs, which read the PDFs, are `think-6uza`’s too.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
