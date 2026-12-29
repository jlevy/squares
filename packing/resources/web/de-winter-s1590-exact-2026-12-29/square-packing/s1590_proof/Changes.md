# Provenance and review

The geometry, integer operations and subdivision of [verify.c](verify.c) are byte-for-byte identical between the `#include <stdint.h>` and `#ifndef NO_MAIN` markers to [the source for 891 and 1671](https://github.com/JoostdeWinter/square-packing/blob/1dd41886ad8a6249396958e79bc7ecb7f724f611/s891_s1671_proof/verify.c). Its SHA-256 is `d14e0de214b4c6f019802d814ed7ea4fb773ae60a4fb65d913737a7e98f62e3a`. Only two conditions in `main` differ. The reader now expects a side of 40 and requires the greatest integer strictly below the deficit to equal ten. The checker carries the original MIT notice. The supporting notes preserve the prior derivations with the side-specific replay instructions adjusted.

## Finding the table

The starting point was `side41.txt` from the earlier `SquareMath-LP-30-41.zip`, SHA-256 `01df9fb1184e0126176e84abf9fd83ab6a10ebf4b5f76acf0800553b5a403753`. Copying a smaller quadrant and reflecting it can reduce the weight of squares near a midline. We searched for low-weight positions, solved for nonnegative increments to restore the sampled inequalities and checked the remaining problematic boxes. The intermediate table had deficit approximately 10.0431081. Multiplying its weights by $T/(T-199298549565)$, with $T=576\cdot2^{44}$, and rounding each density upwards in units of $2^{-32}$ gave the final data.

The full check starts again from the released table with no numerical search, allowance, borrowed coverage result or omitted region. The [first run](search-replay.log) used a more permissive input guard for a range of sides. The packaged source restricts the side and deficit as stated above. Both use the same geometric core. [replay.py](replay.py) checks the source, table, symmetry and mass before compiling, requires a complete transcript and checks the final numerical conclusion.

The [license for the original implementation](LICENSE-asa.txt) is included. The proof uses the finite case of the original method. Its periodic family at a different deficit is background material.
