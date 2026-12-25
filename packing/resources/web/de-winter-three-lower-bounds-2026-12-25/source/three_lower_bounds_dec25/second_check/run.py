"""Compile weights.c for each count and compare it with the box bounds of the checker. Needs gcc."""
import subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent.parent
CASES=[(281,17,42,R/'verifier/src',R/'proofs/s281/cover_281.txt'),(315,18,116,R/'verifier/src',R/'proofs/s315/cover_315.txt'),(316,18,10,R/'n316/src',R/'n316/cover_316.txt')]
boxes,starts=(sys.argv[1:3]+['60000','300000'][len(sys.argv)-1:])[:2]
for n,k,gap,src,cert in CASES:
    with tempfile.TemporaryDirectory() as t:
        exe=str(Path(t)/'weights')
        subprocess.run(['gcc','-O3','-std=gnu11','-march=native',f'-DBOARD={k}',f'-DTARGET={n}',f'-DGAP={gap}',f'-I{src}',str(R/'second_check/weights.c'),'-lm','-o',exe],check=True)
        print('==',n,flush=True)
        subprocess.run([exe,str(cert),boxes,starts,'1'],check=True)
