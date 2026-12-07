# A case exclusion for packing 18 unit squares

Proof snapshot v0.2

## Result

If 16 unit squares are parallel to the container and the remaining two independently have reduced tilts in $[36^\circ,45^\circ]$, packing all 18 with disjoint interiors requires a square container of side at least $603/125=4.824$. Reduced tilt is the least angle between an edge direction of the tile and an edge direction of the container. Boundary contact is allowed.

The restriction excludes this family at the known construction’s side of $(7+\sqrt7)/2$. [The 18-square case record](https://squaremath.org/cases/18.html)

## Proof and arithmetic check

[proof.md](proof.md) gives the definitions, geometric argument and related work. [proof.pdf](proof.pdf) is the typeset reading copy. Figure 1 shows the nine possible gaps, the four neighboring tiles, and the final overlap. The drawing is also available as a [vector PDF](n18-proof-geometry.pdf).

[verify.py](verify.py) checks the rational inequalities across $4.82\le L<4.824$ and enumerates the 45 unordered pairs of gaps, including equal pairs. Its final list gives the two opposite-corner pairs. The last paragraph of the proof excludes both by forced overlap of the middle parallel squares.

Extract the archive and run the following with Python 3 and assertions enabled. The checker uses only the Python standard library.

```bash
python verify.py
```

[replay.txt](replay.txt) records the output from the extracted snapshot. [SHA256SUMS](SHA256SUMS) lists file digests for the snapshot.

## Review

The note is shared for mathematical review. The two most useful places to check are the offset bounds on each diamond’s four neighbors and the forced overlap for opposite gaps. The proof note records the AI assistance and cites prior work.
