Exit codes for the tables for 37, 51, 50, in that order. "Not reached" means this lane's reader refused the file before `r1550_cover` saw it.

| Control | What was altered | A tile below $\theta$ is known | The author's program | His bound with no tree, at the tile | `r1550_cover` | `r1550_mass.py` | The two on the unaltered table at that tile |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `weight-lowered` | one weight lowered until a known tile is $10^{-4}$ below $\theta$ | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `weights-scaled` | every weight scaled down until the same tile is $10^{-4}$ below $\theta$ | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `rows-removed` | the row that gives that tile most, removed | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `threshold-raised` | $\theta$ raised to $10^{-4}$ above the least claim found | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | not run |
| `shift-altered` | one of a row's 14 shift values changed | yes, yes, yes | 5, 5, 5 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `height-moved` | one height moved by a few units of $1/1024$ | yes, yes, yes | 4, 4, 4 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 and 0, 0, 0 |
| `side-raised-1` | side raised by $1/1024$, rows where they were | yes, yes, no | 3, 3, 3 | 3, 3, 3 | 1, 1, 0 | 0, 0, 0 | not run |
| `side-raised-4` | side raised by $4/1024$, rows where they were | yes, yes, yes | 4, 4, 4 | 5, 5, 5 | 1, 1, 1 | 0, 0, 0 | not run |
| `mass-above` | one weight raised until $M > n\theta$ | not applicable | 2, 2, 2 | not run | 1, 1, 1 | 1, 1, 1 | not run |
| `mass-equal` | $\theta$ and two weights raised until $M = n\theta$ exactly | not applicable | 2, 2, 2 | not run | 1, 1, 1 | 1, 1, 1 | not run |
| `threshold-overflow` | $n = 1$ and $\theta = 2^{38}$ | not applicable | 0, 0, 0 | not run | 2, 2, 2 | 0, 0, 0 | not run |
| `malformed-negative-weight` | a negative weight | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-piece-out-of-range` | a piece index out of range | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-heights-not-increasing` | heights out of order | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-odd-side` | `SIDE` raised by 1 and nothing else | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-u-not-power-of-two` | `U = 1000` | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-cut-short` | the last line cut off | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-not-an-integer` | a weight with a fractional part | not applicable | 1, 1, 1 | not run | not reached | 1, 1, 1 | not run |
| `malformed-trailing` | three integers after the threshold | not applicable | 0, 0, 0 | not run | not reached | 1, 1, 1 | not run |
| `rows-reversed` | the rows in reverse order | not applicable | 0, 0, 0 | not run | 0, 0, 0 | 0, 0, 0 | not run |
| `tree-done` | the unaltered table with a tree that halves nothing | not applicable | 4, 4, 4 | not run | not run | not run | not run |
| `tree-empty` | the unaltered table with an empty tree | not applicable | 4, 4, 4 | not run | not run | not run | not run |

66 altered tables over 3 counts; 4 are probes and not judged; 3 of the others did not behave as their kind requires.
- threshold-overflow for 37: not as its kind requires: verify
- threshold-overflow for 51: not as its kind requires: verify
- threshold-overflow for 50: not as its kind requires: verify
