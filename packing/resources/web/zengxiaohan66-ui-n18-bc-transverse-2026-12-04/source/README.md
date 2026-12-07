# A transverse separation exclusion for 18 unit squares

At side length $4.82287$, two clockwise-rotated squares $B$ and $C$ can use the specified transverse separation alongside 14 marked axis-parallel squares. The 16-square witness is verified with rational arithmetic. In the same geometry, adding either $A$ or $D$ individually is infeasible. This excludes the corresponding 18-square branch.

![An exact 16-square witness with fourteen aligned squares and the clockwise-rotated squares B and C.](placement.png)

The result assumes the [two specified vacant marks, four prescribed center boxes, and clockwise angle range](PROOF.md). The center and angle variables are independent. All present tiles can move together. Boundary contact is allowed. Other placements, including those that use the other pair of B/C edge normals, remain outside this claim. The [project's 18-square record](https://squaremath.org/cases/18.html) gives the status of the unrestricted problem.

## Reproduce the result

The [proof and model derivation](PROOF.md), [exact 16-square coordinates](replay/n18_bc_transverse_witness_BC.json), [verification scripts](replay/), and [replay archive](n18-bc-transverse-replay.zip) are included. The archive preserves the original scripts and run logs.

```sh
python -m pip install -r requirements.txt
cd replay
python n18_bc_transverse_audit.py
```

The audit reconstructs the coverage of the stored solver verdicts and independently checks all 16-square coordinates. Regenerate the solver verdicts with Python 3.12 using the commands in the [proof and model derivation](PROOF.md).

## Credit

Please credit GitHub handle `zengxiaohan66-ui`. OpenAI Codex assisted with the derivation, implementation, computational checks, and report preparation. This report follows the distinct tilted-square-count result submitted in [The Squares Project #1131](https://github.com/jlevy/squares/issues/1131).
