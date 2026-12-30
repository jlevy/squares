# square-packing

**Three-phase law for the wasted area of packing unit squares into $[0, k - \delta]^2$.**

An integer-sided square $[0, k]^2$ can be tiled cleanly by $k^2$ unit squares with zero wasted area. As soon as the side length drops slightly below an integer—to $L = k - \delta$ with $k \in \mathbb{Z}_{\ge 2}$ and $0 < \delta \le \tfrac{1}{2}$—the integer grid breaks, and any packing of freely rotated, pairwise interior-disjoint unit squares must leave a minimum wasted area $W_2(k - \delta) := (k - \delta)^2 - N(k - \delta)$.

## Main Result

There exist explicit universal constants $c, C > 0$ (for instance $c = 10^{-20}$ and $C = 10^6$) such that for every integer $k \ge 2$ and every $\delta \in (0, \tfrac{1}{2}]$,

$$
c \max\bigl(k^{3/8}, k^{6/11}\delta^{3/11}, k^{3/5}\delta^{2/5}\bigr) \le W_2(k - \delta) \le C \max\bigl(k^{3/8}, k^{6/11}\delta^{3/11}, k^{3/5}\delta^{2/5}\bigr).
$$

As the shortfall $\delta$ varies across $(0, \tfrac{1}{2}]$, the wasted area passes through three distinct power-law regimes separated by transitions at $\delta \asymp k^{-5/8}$ and $\delta \asymp k^{-3/7}$:

| Regime | Shortfall $\delta$ | Wasted area $W_2(k - \delta)$ | Geometric mechanism |
| :--- | :--- | :--- | :--- |
| **Phase I** | $(0, k^{-5/8}]$ | $\Theta(k^{3/8})$ | Grid breaking: even a tiny shortfall forces $\Omega(k^{3/8})$ wasted area. |
| **Phase II** | $[k^{-5/8}, k^{-3/7}]$ | $\Theta(k^{6/11}\delta^{3/11})$ | Intermediate band: border compression balances against lattice phase drift. |
| **Phase III** | $[k^{-3/7}, \tfrac{1}{2}]$ | $\Theta(k^{3/5}\delta^{2/5})$ | Macroscopic compression: two tilted border strips absorb the full shortfall $\delta$. |

## Key Ideas of the Proof

- **Upper bound (bent-cut border strips):** Retain an axis-aligned core $[0, k - b]^2$ with zero waste and absorb $\delta$ in two thin tilted border strips of width $b - \delta$. Packing each strip's end-trapezoids with a two-level recursive chain of bent-cut blocks and choosing the strip width $b$ and block slope $T$ yields all three regimes.
- **Lower bound (characteristic-flow phase tracking):** Extend the packing periodically outside $[0, L]^2$ and follow square alignment inward along smooth flow lines driven by the local tilt, quantifying how many squares drift out of phase with the exterior grid.
- **Lower bound (disjoint level-set localization):** Slice a single smoothed tilt field into pairwise disjoint dyadic level bands so that every angular scale draws from one shared $O(W_2)$ total-variation budget.

## Repository Contents

- [`paper/main.pdf`](paper/main.pdf) — Full manuscript ([`main.tex`](paper/main.tex))
- [`SquarePacking/`](SquarePacking/) — Lean 4 formalization of the main theorem ([`SquarePacking/Main.lean`](SquarePacking/Main.lean), built with `lake build`, with explicit positive rational constants `c_lb` and `C_ub`)
- [`CITATION.cff`](CITATION.cff) — Citation metadata

## Building the Formalization

```bash
lake build
```

## Background

This problem originates with Erdős and Graham (1975) and Roth and Vaughan (1978), with subsequent advances by Chung and Graham (2020), Bui (2025/2026), McClenagan (2026), Ryu (2026), Gerko (2026), and Karakuş (2026)—who proposed the three-phase profile above and determined the sharp leading constant in the regime $\delta k^{3/7} \to \infty$. Full references and historical context appear in Section 1 of the paper.

## License

Manuscript and documentation: [CC-BY-4.0](LICENSE). Lean 4 code: [MIT](LICENSE).
