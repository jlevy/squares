"""Makes the PDFs of the two proof notes again.

    python build.py          both
    python build.py 775      SquareMath-775-832.pdf
    python build.py 891      Proof.pdf (891 and 1671 squares)

The PDFs appear in the folder output. The tables and logs are read from ../s775_s832_proof and ../s891_s1671_proof.
"""
import os, sys
from pathlib import Path
from reportlab.pdfbase import ttfonts

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
OUT = HERE/'output'

def note_775():
    # note.py looks for its fonts in the Linux font folders. Here they come from the folder fonts.
    original = ttfonts.TTFOpenFile
    ttfonts.TTFOpenFile = lambda f: original(str(HERE/'fonts'/Path(f).name) if str(f).startswith('/usr/share/fonts/') else f)
    import refs
    refs.root = TOP/'s775_s832_proof'
    import note
    note.create([note.page1, note.page2, note.page3, note.page4, note.page5], str(OUT/'SquareMath-775-832.pdf'))
    ttfonts.TTFOpenFile = original

def note_891():
    import make_proof
    make_proof.build(OUT/'Proof.pdf', TOP/'s891_s1671_proof')

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'both'
    if what not in ('both', '775', '891'): sys.exit(__doc__)
    os.chdir(HERE); sys.path.insert(0, str(HERE)); OUT.mkdir(exist_ok=True)
    if what != '891': note_775()
    if what != '775': note_891()
    print('Written to', OUT)
