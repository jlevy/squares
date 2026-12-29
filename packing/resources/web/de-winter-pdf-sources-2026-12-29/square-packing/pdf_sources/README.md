# Sources of two proof notes

This folder holds the source text of two PDFs in this repository. Both PDFs were made with Python and the ReportLab library, so there is no TeX.

| PDF | Source here |
|---|---|
| [SquareMath-775-832.pdf](../s775_s832_proof/SquareMath-775-832.pdf), 775 and 832 unit squares | `note.py` with its helper `refs.py`. These are the original files. |
| [Proof.pdf](../s891_s1671_proof/Proof.pdf), 891 and 1671 unit squares | `make_proof.py`. The original script could not be found, so this one was written afterwards to give the same PDF. |

## Make the PDFs

You need Python 3.10 or newer.

    python -m pip install -r requirements.txt
    python build.py

The PDFs appear in the folder `output`. The tables and logs are read from the two proof folders. This makes only the PDFs. It does not repeat the proofs.

## Checked

On 29 December 2026 both PDFs were made again with these files. Compared with the PDFs in the proof folders, the text is the same and every page is the same picture at 150 dots per inch.

## Files

- `note.py`: the text and layout of the note on 775 and 832. Edit `page1` to `page5` to change it
- `refs.py`: reads the tables and logs for `note.py`
- `plain28.json`, `plain29.json`, `guided28.json`, `guided29.json`: the measured times that `note.py` prints
- `make_proof.py`: the text and layout of the note on 891 and 1671
- `build.py`: makes both PDFs
- `fonts/`: the fonts, with their own licences

GPT-6.3 Astra wrote the notes and these scripts under the direction of Joost de Winter. Claude Opus 5.6 wrote `build.py`, adapted `make_proof.py` to this folder and compared the PDFs. The files for the 952 squares note are in [s952_proof](../s952_proof), including its TeX source.
