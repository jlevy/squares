I'd like to submit a lower bound for $s(n)$ valid for every $n\ge36$. It **dominates [Hiroaki Hosono's T-180](https://squaremath.org/result/t-180.html) on its entire domain**. The improvement is strict whenever T-180 falls short of the next integer.

I also propose **229 individual improvements** using the periodic covers from #1461. The full comparison table appears below the proof outline.

[Proof (3 pages)](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/papers/a-simple-lower-bound-for-square-packing.pdf) · [Source revision](https://github.com/Hakkush-07/square-packing/commit/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8) · [Verification guide](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/docs/verification.md#three-term-bound)

## The general bound

Let $s(n)$ be the least side of a square containing $n$ freely rotating unit squares with disjoint interiors. Put $k=\lfloor\sqrt n\rfloor$ and $m=n-k^2$. Then

```math
\boxed{s(n)\ge B(n)=\min\left\lbrace k+1,\sqrt{n+5},4+\sqrt{(k-4)^2+m}\right\rbrace.}
```

Equivalently, if $W(L)$ is the minimum uncovered area in a square of side $L$, then for every integer $k\ge6$ and every $0\le r<1$,

```math
\boxed{W(k+r)\ge\min\lbrace 5,8r\rbrace.}
```

The two estimates meet at $r=5/8$. The shift by four comes from the identity $(k+r)^2-n-8r=(k+r-4)^2-(k-4)^2-m$. In particular, the formula recovers the exact value $s(n)=k+1$ for the last five counts before $(k+1)^2$.

## Comparison with T-180

SquareMath marks T-180 as superseded for its 264 listed cases. The comparison here concerns the general formula. Write $a_H(n)$ for Hosono's bound. For **every nonsquare $n\ge49$**,

```math
B(n)\ge a_H(n),\qquad
B(n)=a_H(n)\iff (k+1)^2-n\in\lbrace 1,2,3\rbrace.
```

In all three ties, both formulas give the exact value $k+1$.

To see why, let $H(r)=4S^\ast(r)$ in Hosono's notation. His bound is $k$ plus the supremum of the offsets $0<r\le1$ satisfying $(k+r)^2-H(r)<n$. Checking both endpoints of each of the [34 affine pieces](https://github.com/wand125/square-packing/blob/eb0fd1938fcabf9b81b638f9d6b6db7f80b8985a/problems/closed-form/intervals.json) gives

```math
0\le H(r)\le\min\lbrace 3.412,6.918r\rbrace,\qquad H(1)>3.
```

Thus $H(r)<\min\lbrace 5,8r\rbrace$ at every positive offset $r\le1$. For $a=a_H(n)$, taking limits along admissible offsets tending to $a-k$ gives $a^2-n\le3.412$ and $a^2-n\le6.918(a-k)$. Since $a>k$, both radicals in $B(n)$ strictly exceed $a$. The first inequality rules out $a=k+1$ when $(k+1)^2-n\ge4$. For the other three counts, $H(1)>3$ makes $r=1$ admissible.

<details>
<summary>Comparison with the finite frontier through 1024</summary>

Among the 950 nonsquares from 49 through 1024, there are **875 strict improvements and 75 ties** against T-180. The [frontier](https://squaremath.org/frontier.html) also includes results for individual counts. Decimals below are rounded down.

| $n$ | T-180 | $B(n)$ | Separate result for this count |
|---:|---:|---:|---|
| 59 | 7.8660378314 | 8 | Hosono already proved $s(59)=8$ in [T-066](https://squaremath.org/result/t-066.html). |
| 680 | 26.0873807079 | 26.0907220343 | Joost de Winter reports $s(680)\ge26.17$ in #1461. |

On 29 December 2026, $B(n)$ exceeded all 588 lower bounds attributed to Hosono in the [325–1024 table](https://squaremath.org/atlas-data/frontier-cases-325-1024.json). I found stronger individual bounds for 526 of those counts in [the table behind #1461](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec26_walls/bounds.csv) and for another 46 in [the table behind #1290](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec16/best.csv). For the last 16, $1001\le n\le1016$, de Winter's [whole-period extension](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec26_walls/PROOF.md#2-one-pattern-for-many-boards) already gives stronger bounds. See #1434 and #1435 for the status of the table.

</details>

## Proof outline

A counterexample at side $k+r$ would have waste below both $5$ and $8r$. After applying the small-grid results and the [five-unit bound](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/papers/five-units-above-the-area-bound.pdf), a [perimeter estimate](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/papers/a-growing-area-correction-for-square-packing.pdf#page=2) leaves only 423 pairs $(k,m)$ satisfying

```math
21\le k<120,\qquad 2\le m<k/3,\qquad (k-8)(2k-8)<464m.
```

A single [periodic cover of side 21.1936](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/verification/external/interpolation/winter/witnesses/21.1936.txt) from de Winter's #1461 suffices for all 423. I extend the cover by whole periods and reduce the density to one deep inside the board. This handles 193 pairs without shortening the side. For the other 230 I use [tapered interpolation](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/papers/tapered-interpolation.pdf) to shorten the board slightly while reducing the mass of the cover below $n$.

## Individual improvements from the covering method

These bounds use the [interpolation calculator](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/verification/external/interpolation/bound.py) directly. The simple formula $B(n)$ alone gives no improvement over the earlier bounds I found through $n=1024$. At $n=680$, for example, $B(n)$ gives $26.0907220343$ to ten decimal places rounded down. De Winter reported $26.17$ and tapered interpolation gives **$26.1933690604$**, the largest gain in the table.

I compared the calculator with the [SquareMath frontier](https://squaremath.org/frontier.html) and recent claims through $n=1024$ on 29 December 2026. The table lists the **229 counts** where I found an improvement over the strongest earlier bound I could identify. I included reported results even where review is pending, in particular [T-550](https://squaremath.org/result/t-550.html).

The winning bounds use 59 of the 62 profiles. **228 cases use tapered interpolation**. For $n=924$, extending the cover of side $16.5108$ by fourteen periods gives a mass of about $924.003259$. Reducing the density to one deep inside the board brings it down to about $923.997269$. This gives $s(924)\ge30.5108$ without contraction. De Winter also used this density reduction in his [earlier work](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec16/PROOFS.md).

<details>
<summary>Sources for the previous bounds</summary>

All four groups use results by Joost de Winter.

- **216** are listed in [the table for #1461](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec26_walls/bounds.csv).
- **4** are listed in [the table for #1290](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec16/best.csv), at $n=445,531,844,903$.
- **1** follows from [the bound for 628 in #1344](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec19_area/Public-comparison.csv). A packing of 579 squares has side at least 24. Increasing its side by one leaves room for 49 more squares along two edges. Thus $s(628)>25.174$ gives $s(579)>24.174$.
- **8** beyond 1000 follow from [the extension rule in #1461](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec26_walls/PROOF.md#2-one-pattern-for-many-boards). Each uses fifteen extra periods. In the table, 1461 (+15) identifies these derived values. Subtract 15 from the previous bound to recover its base side.

</details>

Both bound columns refer to $s(n)$. I rounded the proposed sides down to ten decimal places. The increase is the difference between the two displayed endpoints.

<details>
<summary>n = 1–499 · 37 improvements</summary>

| $n$ | Previous bound | Source issue | Proposed bound | Increase |
|---:|---:|---:|---:|---:|
| 315 | ≥ 17.94652 | 1461 | ≥ 17.9474575694 | 0.0009375694 |
| 332 | ≥ 18.4 | 1461 | ≥ 18.4000211581 | 0.0000211581 |
| 335 | ≥ 18.4766 | 1461 | ≥ 18.4891839650 | 0.0125839650 |
| 347 | ≥ 18.806 | 1461 | ≥ 18.8159265355 | 0.0099265355 |
| 349 | ≥ 18.857 | 1461 | ≥ 18.8709036002 | 0.0139036002 |
| 350 | ≥ 18.8852 | 1461 | ≥ 18.8974777920 | 0.0122777920 |
| 368 | ≥ 19.35328 | 1461 | ≥ 19.3552104894 | 0.0019304894 |
| 373 | ≥ 19.4766 | 1461 | ≥ 19.4911266088 | 0.0145266088 |
| 376 | ≥ 19.56 | 1461 | ≥ 19.5610013439 | 0.0010013439 |
| 377 | ≥ 19.584 | 1461 | ≥ 19.5867221219 | 0.0027221219 |
| 387 | ≥ 19.84 | 1461 | ≥ 19.8480170278 | 0.0080170278 |
| 388 | ≥ 19.872 | 1461 | ≥ 19.8752256363 | 0.0032256363 |
| 415 | ≥ 20.5266 | 1461 | ≥ 20.5411554994 | 0.0145554994 |
| 418 | ≥ 20.6022 | 1461 | ≥ 20.6070344063 | 0.0048344063 |
| 420 | ≥ 20.6536 | 1461 | ≥ 20.6653083783 | 0.0117083783 |
| 425 | ≥ 20.7758 | 1461 | ≥ 20.7835016127 | 0.0077016127 |
| 427 | ≥ 20.8218 | 1461 | ≥ 20.8329404371 | 0.0111404371 |
| 429 | ≥ 20.88 | 1461 | ≥ 20.8842434893 | 0.0042434893 |
| 431 | ≥ 20.92 | 1461 | ≥ 20.9300475364 | 0.0100475364 |
| 443 | ≥ 21.17 | 1461 | ≥ 21.1794198969 | 0.0094198969 |
| 445 | > 21.21735262 | 1290 | ≥ 21.2395488452 | 0.0221962252 |
| 447 | ≥ 21.28 | 1461 | ≥ 21.2896928679 | 0.0096928679 |
| 448 | ≥ 21.316 | 1461 | ≥ 21.3177856211 | 0.0017856211 |
| 450 | ≥ 21.3568 | 1461 | ≥ 21.3706009112 | 0.0138009112 |
| 452 | ≥ 21.4068 | 1461 | ≥ 21.4138495593 | 0.0070495593 |
| 453 | ≥ 21.44 | 1461 | ≥ 21.4401227824 | 0.0001227824 |
| 457 | ≥ 21.5266 | 1461 | ≥ 21.5359102253 | 0.0093102253 |
| 461 | ≥ 21.623 | 1461 | ≥ 21.6310886809 | 0.0080886809 |
| 463 | ≥ 21.68 | 1461 | ≥ 21.6820146854 | 0.0020146854 |
| 464 | ≥ 21.699 | 1461 | ≥ 21.7000119788 | 0.0010119788 |
| 467 | ≥ 21.7614 | 1461 | ≥ 21.7741194442 | 0.0127194442 |
| 468 | ≥ 21.7912 | 1461 | ≥ 21.7966581771 | 0.0054581771 |
| 473 | ≥ 21.8996 | 1461 | ≥ 21.9080293261 | 0.0084293261 |
| 489 | ≥ 22.24 | 1461 | ≥ 22.2426034020 | 0.0026034020 |
| 493 | ≥ 22.34 | 1461 | ≥ 22.3472925977 | 0.0072925977 |
| 495 | ≥ 22.388 | 1461 | ≥ 22.3982073183 | 0.0102073183 |
| 496 | ≥ 22.4068 | 1461 | ≥ 22.4236086029 | 0.0168086029 |

</details>

<details>
<summary>n = 500–599 · 37 improvements</summary>

| $n$ | Previous bound | Source issue | Proposed bound | Increase |
|---:|---:|---:|---:|---:|
| 501 | ≥ 22.5266 | 1461 | ≥ 22.5319316158 | 0.0053316158 |
| 503 | ≥ 22.574 | 1461 | ≥ 22.5838805297 | 0.0098805297 |
| 506 | ≥ 22.64 | 1461 | ≥ 22.6482199643 | 0.0082199643 |
| 508 | ≥ 22.6834 | 1461 | ≥ 22.6929883745 | 0.0095883745 |
| 509 | ≥ 22.709 | 1461 | ≥ 22.7107908701 | 0.0017908701 |
| 512 | ≥ 22.7758 | 1461 | ≥ 22.7767505525 | 0.0009505525 |
| 515 | ≥ 22.84 | 1461 | ≥ 22.8436227944 | 0.0036227944 |
| 516 | ≥ 22.857 | 1461 | ≥ 22.8718293684 | 0.0148293684 |
| 517 | ≥ 22.8852 | 1461 | ≥ 22.8878427524 | 0.0026427524 |
| 520 | ≥ 22.9478 | 1461 | ≥ 22.9529440387 | 0.0051440387 |
| 531 | > 23.151424 | 1290 | ≥ 23.1547251194 | 0.0033011194 |
| 536 | ≥ 23.28 | 1461 | ≥ 23.2808962496 | 0.0008962496 |
| 537 | ≥ 23.2946 | 1461 | ≥ 23.3079187722 | 0.0133187722 |
| 538 | ≥ 23.32 | 1461 | ≥ 23.3288660684 | 0.0088660684 |
| 544 | ≥ 23.4602 | 1461 | ≥ 23.4612266241 | 0.0010266241 |
| 547 | ≥ 23.5266 | 1461 | ≥ 23.5287763449 | 0.0021763449 |
| 548 | ≥ 23.5426 | 1461 | ≥ 23.5566638771 | 0.0140638771 |
| 549 | ≥ 23.574 | 1461 | ≥ 23.5752971988 | 0.0012971988 |
| 553 | ≥ 23.6536 | 1461 | ≥ 23.6652798460 | 0.0116798460 |
| 555 | ≥ 23.699 | 1461 | ≥ 23.7089940563 | 0.0099940563 |
| 558 | ≥ 23.7614 | 1461 | ≥ 23.7693324149 | 0.0079324149 |
| 560 | ≥ 23.806 | 1461 | ≥ 23.8086864118 | 0.0026864118 |
| 561 | ≥ 23.8218 | 1461 | ≥ 23.8329927807 | 0.0111927807 |
| 563 | ≥ 23.872 | 1461 | ≥ 23.8749856155 | 0.0029856155 |
| 564 | ≥ 23.8852 | 1461 | ≥ 23.8982893190 | 0.0130893190 |
| 567 | ≥ 23.9478 | 1461 | ≥ 23.9574638444 | 0.0096638444 |
| 579 | > 24.174 | 1344 (628) | ≥ 24.1749525855 | 0.0009525855 |
| 580 | ≥ 24.1936 | 1461 | ≥ 24.2011056437 | 0.0075056437 |
| 581 | ≥ 24.2148 | 1461 | ≥ 24.2175993746 | 0.0027993746 |
| 582 | ≥ 24.24 | 1461 | ≥ 24.2439673748 | 0.0039673748 |
| 583 | ≥ 24.2612 | 1461 | ≥ 24.2734283613 | 0.0122283613 |
| 587 | ≥ 24.3568 | 1461 | ≥ 24.3599881498 | 0.0031881498 |
| 588 | ≥ 24.375 | 1461 | ≥ 24.3835993167 | 0.0085993167 |
| 592 | ≥ 24.4602 | 1461 | ≥ 24.4647591606 | 0.0045591606 |
| 596 | ≥ 24.5426 | 1461 | ≥ 24.5515761404 | 0.0089761404 |
| 598 | ≥ 24.584 | 1461 | ≥ 24.5930835833 | 0.0090835833 |
| 599 | ≥ 24.6022 | 1461 | ≥ 24.6133892876 | 0.0111892876 |

</details>

<details>
<summary>n = 600–699 · 35 improvements</summary>

| $n$ | Previous bound | Source issue | Proposed bound | Increase |
|---:|---:|---:|---:|---:|
| 604 | ≥ 24.709 | 1461 | ≥ 24.7174369389 | 0.0084369389 |
| 612 | ≥ 24.88 | 1461 | ≥ 24.8807478662 | 0.0007478662 |
| 615 | ≥ 24.933 | 1461 | ≥ 24.9351317643 | 0.0021317643 |
| 634 | ≥ 25.2946 | 1461 | ≥ 25.2977480546 | 0.0031480546 |
| 636 | ≥ 25.34 | 1461 | ≥ 25.3435919966 | 0.0035919966 |
| 642 | ≥ 25.4602 | 1461 | ≥ 25.4676533455 | 0.0074533455 |
| 646 | ≥ 25.5426 | 1461 | ≥ 25.5473465269 | 0.0047465269 |
| 647 | ≥ 25.56 | 1461 | ≥ 25.5722197840 | 0.0122197840 |
| 648 | ≥ 25.584 | 1461 | ≥ 25.5852952067 | 0.0012952067 |
| 649 | ≥ 25.6022 | 1461 | ≥ 25.6039773960 | 0.0017773960 |
| 650 | ≥ 25.623 | 1461 | ≥ 25.6289476785 | 0.0059476785 |
| 651 | ≥ 25.64 | 1461 | ≥ 25.6522507052 | 0.0122507052 |
| 653 | ≥ 25.6834 | 1461 | ≥ 25.6864482156 | 0.0030482156 |
| 655 | ≥ 25.7224 | 1461 | ≥ 25.7247452379 | 0.0023452379 |
| 657 | ≥ 25.7614 | 1461 | ≥ 25.7660906367 | 0.0046906367 |
| 658 | ≥ 25.7758 | 1461 | ≥ 25.7896765410 | 0.0138765410 |
| 661 | ≥ 25.84 | 1461 | ≥ 25.8411877060 | 0.0011877060 |
| 662 | ≥ 25.857 | 1461 | ≥ 25.8623199776 | 0.0053199776 |
| 666 | ≥ 25.933 | 1461 | ≥ 25.9403401693 | 0.0073401693 |
| 679 | ≥ 26.15 | 1461 | ≥ 26.1590818125 | 0.0090818125 |
| 680 | ≥ 26.17 | 1461 | ≥ 26.1933690604 | 0.0233690604 |
| 682 | ≥ 26.2148 | 1461 | ≥ 26.2227318366 | 0.0079318366 |
| 683 | ≥ 26.24 | 1461 | ≥ 26.2448027027 | 0.0048027027 |
| 684 | ≥ 26.2612 | 1461 | ≥ 26.2696012864 | 0.0084012864 |
| 685 | ≥ 26.28 | 1461 | ≥ 26.2931688313 | 0.0131688313 |
| 686 | ≥ 26.2946 | 1461 | ≥ 26.3137105487 | 0.0191105487 |
| 687 | ≥ 26.32 | 1461 | ≥ 26.3297447793 | 0.0097447793 |
| 688 | ≥ 26.34 | 1461 | ≥ 26.3556693766 | 0.0156693766 |
| 690 | ≥ 26.388 | 1461 | ≥ 26.3906225878 | 0.0026225878 |
| 691 | ≥ 26.4068 | 1461 | ≥ 26.4082595691 | 0.0014595691 |
| 692 | ≥ 26.424 | 1461 | ≥ 26.4251384800 | 0.0011384800 |
| 693 | ≥ 26.4428 | 1461 | ≥ 26.4465198359 | 0.0037198359 |
| 694 | ≥ 26.4602 | 1461 | ≥ 26.4700748599 | 0.0098748599 |
| 698 | ≥ 26.5426 | 1461 | ≥ 26.5437664233 | 0.0011664233 |
| 699 | ≥ 26.56 | 1461 | ≥ 26.5665708470 | 0.0065708470 |

</details>

<details>
<summary>n = 700–799 · 40 improvements</summary>

| $n$ | Previous bound | Source issue | Proposed bound | Increase |
|---:|---:|---:|---:|---:|
| 703 | ≥ 26.64 | 1461 | ≥ 26.6407675091 | 0.0007675091 |
| 704 | ≥ 26.6536 | 1461 | ≥ 26.6652366304 | 0.0116366304 |
| 706 | ≥ 26.699 | 1461 | ≥ 26.6993076359 | 0.0003076359 |
| 707 | ≥ 26.709 | 1461 | ≥ 26.7220102124 | 0.0130102124 |
| 709 | ≥ 26.75 | 1461 | ≥ 26.7599902174 | 0.0099902174 |
| 711 | ≥ 26.7912 | 1461 | ≥ 26.7975407749 | 0.0063407749 |
| 712 | ≥ 26.806 | 1461 | ≥ 26.8138640131 | 0.0078640131 |
| 713 | ≥ 26.8218 | 1461 | ≥ 26.8329155500 | 0.0111155500 |
| 714 | ≥ 26.84 | 1461 | ≥ 26.8525096164 | 0.0125096164 |
| 717 | ≥ 26.8996 | 1461 | ≥ 26.9048785912 | 0.0052785912 |
| 718 | ≥ 26.92 | 1461 | ≥ 26.9238214169 | 0.0038214169 |
| 719 | ≥ 26.933 | 1461 | ≥ 26.9447329287 | 0.0117329287 |
| 733 | ≥ 27.17 | 1461 | ≥ 27.1724268304 | 0.0024268304 |
| 744 | ≥ 27.388 | 1461 | ≥ 27.3983623755 | 0.0103623755 |
| 745 | ≥ 27.4068 | 1461 | ≥ 27.4147237974 | 0.0079237974 |
| 746 | ≥ 27.424 | 1461 | ≥ 27.4304855262 | 0.0064855262 |
| 747 | ≥ 27.4428 | 1461 | ≥ 27.4502716165 | 0.0074716165 |
| 748 | ≥ 27.4602 | 1461 | ≥ 27.4721347023 | 0.0119347023 |
| 753 | ≥ 27.56 | 1461 | ≥ 27.5617476905 | 0.0017476905 |
| 758 | ≥ 27.6536 | 1461 | ≥ 27.6537541368 | 0.0001541368 |
| 759 | ≥ 27.6672 | 1461 | ≥ 27.6781794993 | 0.0109794993 |
| 760 | ≥ 27.6834 | 1461 | ≥ 27.6948535892 | 0.0114535892 |
| 762 | ≥ 27.7224 | 1461 | ≥ 27.7280009661 | 0.0056009661 |
| 764 | ≥ 27.7614 | 1461 | ≥ 27.7637201512 | 0.0023201512 |
| 765 | ≥ 27.7758 | 1461 | ≥ 27.7843279584 | 0.0085279584 |
| 766 | ≥ 27.8 | 1461 | ≥ 27.8051779596 | 0.0051779596 |
| 770 | ≥ 27.872 | 1461 | ≥ 27.8747550453 | 0.0027550453 |
| 771 | ≥ 27.8852 | 1461 | ≥ 27.8917428693 | 0.0065428693 |
| 772 | ≥ 27.8996 | 1461 | ≥ 27.9112149881 | 0.0116149881 |
| 773 | ≥ 27.92 | 1461 | ≥ 27.9289373399 | 0.0089373399 |
| 787 | ≥ 28.13 | 1461 | ≥ 28.1351823081 | 0.0051823081 |
| 790 | ≥ 28.21 | 1461 | ≥ 28.2140791873 | 0.0040791873 |
| 791 | ≥ 28.2148 | 1461 | ≥ 28.2263567092 | 0.0115567092 |
| 792 | ≥ 28.24 | 1461 | ≥ 28.2453718116 | 0.0053718116 |
| 793 | ≥ 28.2612 | 1461 | ≥ 28.2668151304 | 0.0056151304 |
| 794 | ≥ 28.28 | 1461 | ≥ 28.2869799066 | 0.0069799066 |
| 795 | ≥ 28.2946 | 1461 | ≥ 28.3048501198 | 0.0102501198 |
| 797 | ≥ 28.34 | 1461 | ≥ 28.3413661920 | 0.0013661920 |
| 798 | ≥ 28.3568 | 1461 | ≥ 28.3637788522 | 0.0069788522 |
| 799 | ≥ 28.375 | 1461 | ≥ 28.3809372703 | 0.0059372703 |

</details>

<details>
<summary>n = 800–899 · 40 improvements</summary>

| $n$ | Previous bound | Source issue | Proposed bound | Increase |
|---:|---:|---:|---:|---:|
| 801 | ≥ 28.4068 | 1461 | ≥ 28.4202988424 | 0.0134988424 |
| 802 | ≥ 28.424 | 1461 | ≥ 28.4350881834 | 0.0110881834 |
| 803 | ≥ 28.4428 | 1461 | ≥ 28.4535036002 | 0.0107036002 |
| 804 | ≥ 28.4602 | 1461 | ≥ 28.4739106067 | 0.0137106067 |
| 810 | ≥ 28.574 | 1461 | ≥ 28.5832220846 | 0.0092220846 |
| 811 | ≥ 28.584 | 1461 | ≥ 28.6013024717 | 0.0173024717 |
| 812 | ≥ 28.6022 | 1461 | ≥ 28.6160348949 | 0.0138348949 |
| 813 | ≥ 28.623 | 1461 | ≥ 28.6361222726 | 0.0131222726 |
| 817 | ≥ 28.699 | 1461 | ≥ 28.7053535533 | 0.0063535533 |
| 820 | ≥ 28.75 | 1461 | ≥ 28.7585723944 | 0.0085723944 |
| 822 | ≥ 28.7912 | 1461 | ≥ 28.7915721191 | 0.0003721191 |
| 824 | ≥ 28.8218 | 1461 | ≥ 28.8225021680 | 0.0007021680 |
| 828 | ≥ 28.8852 | 1461 | ≥ 28.8984729355 | 0.0132729355 |
| 829 | ≥ 28.8996 | 1461 | ≥ 28.9167240747 | 0.0171240747 |
| 844 | > 29.122168 | 1290 | ≥ 29.1245702262 | 0.0024022262 |
| 845 | ≥ 29.15 | 1461 | ≥ 29.1605726627 | 0.0105726627 |
| 846 | ≥ 29.17 | 1461 | ≥ 29.1858946479 | 0.0158946479 |
| 847 | ≥ 29.1936 | 1461 | ≥ 29.2001678465 | 0.0065678465 |
| 851 | ≥ 29.2774 | 1461 | ≥ 29.2799273453 | 0.0025273453 |
| 854 | ≥ 29.32 | 1461 | ≥ 29.3302365161 | 0.0102365161 |
| 855 | ≥ 29.34 | 1461 | ≥ 29.3512454198 | 0.0112454198 |
| 858 | ≥ 29.4 | 1461 | ≥ 29.4050411696 | 0.0050411696 |
| 860 | ≥ 29.424 | 1461 | ≥ 29.4390957242 | 0.0150957242 |
| 861 | ≥ 29.4428 | 1461 | ≥ 29.4563195325 | 0.0135195325 |
| 862 | ≥ 29.4602 | 1461 | ≥ 29.4754589366 | 0.0152589366 |
| 868 | ≥ 29.574 | 1461 | ≥ 29.5779902767 | 0.0039902767 |
| 869 | ≥ 29.584 | 1461 | ≥ 29.5949692604 | 0.0109692604 |
| 870 | ≥ 29.6022 | 1461 | ≥ 29.6088220047 | 0.0066220047 |
| 871 | ≥ 29.623 | 1461 | ≥ 29.6277826937 | 0.0047826937 |
| 872 | ≥ 29.64 | 1461 | ≥ 29.6451495900 | 0.0051495900 |
| 873 | ≥ 29.6536 | 1461 | ≥ 29.6652013672 | 0.0116013672 |
| 876 | ≥ 29.709 | 1461 | ≥ 29.7119734658 | 0.0029734658 |
| 877 | ≥ 29.7224 | 1461 | ≥ 29.7304495515 | 0.0080495515 |
| 879 | ≥ 29.7614 | 1461 | ≥ 29.7619018833 | 0.0005018833 |
| 880 | ≥ 29.7758 | 1461 | ≥ 29.7802504035 | 0.0044504035 |
| 882 | ≥ 29.806 | 1461 | ≥ 29.8171158096 | 0.0111158096 |
| 883 | ≥ 29.8218 | 1461 | ≥ 29.8328358672 | 0.0110358672 |
| 884 | ≥ 29.84 | 1461 | ≥ 29.8489623288 | 0.0089623288 |
| 885 | ≥ 29.857 | 1461 | ≥ 29.8648916155 | 0.0078916155 |
| 888 | ≥ 29.9174 | 1461 | ≥ 29.9185912332 | 0.0011912332 |

</details>

<details>
<summary>n = 900–1024 · 40 improvements</summary>

| $n$ | Previous bound | Source issue | Proposed bound | Increase |
|---:|---:|---:|---:|---:|
| 903 | > 30.109661 | 1290 | ≥ 30.1139848664 | 0.0043238664 |
| 905 | ≥ 30.17 | 1461 | ≥ 30.1708695694 | 0.0008695694 |
| 908 | ≥ 30.2148 | 1461 | ≥ 30.2290642522 | 0.0142642522 |
| 909 | ≥ 30.24 | 1461 | ≥ 30.2457864852 | 0.0057864852 |
| 910 | ≥ 30.2612 | 1461 | ≥ 30.2646875471 | 0.0034875471 |
| 911 | ≥ 30.28 | 1461 | ≥ 30.2823076519 | 0.0023076519 |
| 912 | ≥ 30.2946 | 1461 | ≥ 30.2981444403 | 0.0035444403 |
| 920 | ≥ 30.44 | 1461 | ≥ 30.4416754470 | 0.0016754470 |
| 921 | ≥ 30.4428 | 1461 | ≥ 30.4587966255 | 0.0159966255 |
| 924 | ≥ 30.509 | 1461 | ≥ 30.5108000000 | 0.0018000000 |
| 929 | ≥ 30.584 | 1461 | ≥ 30.5893841540 | 0.0053841540 |
| 930 | ≥ 30.6022 | 1461 | ≥ 30.6024529133 | 0.0002529133 |
| 933 | ≥ 30.6536 | 1461 | ≥ 30.6557251425 | 0.0021251425 |
| 934 | ≥ 30.6672 | 1461 | ≥ 30.6760458022 | 0.0088458022 |
| 935 | ≥ 30.6834 | 1461 | ≥ 30.6898356650 | 0.0064356650 |
| 939 | ≥ 30.75 | 1461 | ≥ 30.7574726907 | 0.0074726907 |
| 940 | ≥ 30.7614 | 1461 | ≥ 30.7748373607 | 0.0134373607 |
| 965 | ≥ 31.13 | 1461 | ≥ 31.1421266000 | 0.0121266000 |
| 968 | ≥ 31.1936 | 1461 | ≥ 31.2067696720 | 0.0131696720 |
| 969 | ≥ 31.2148 | 1461 | ≥ 31.2157744597 | 0.0009744597 |
| 971 | ≥ 31.24 | 1461 | ≥ 31.2600119762 | 0.0200119762 |
| 973 | ≥ 31.28 | 1461 | ≥ 31.2945752747 | 0.0145752747 |
| 974 | ≥ 31.2946 | 1461 | ≥ 31.3094656923 | 0.0148656923 |
| 975 | ≥ 31.32 | 1461 | ≥ 31.3211654493 | 0.0011654493 |
| 977 | ≥ 31.3568 | 1461 | ≥ 31.3585446433 | 0.0017446433 |
| 979 | ≥ 31.388 | 1461 | ≥ 31.3928769319 | 0.0048769319 |
| 986 | ≥ 31.509 | 1461 | ≥ 31.5102244207 | 0.0012244207 |
| 987 | ≥ 31.5108 | 1461 | ≥ 31.5258885778 | 0.0150885778 |
| 989 | ≥ 31.5426 | 1461 | ≥ 31.5587530501 | 0.0161530501 |
| 991 | ≥ 31.584 | 1461 | ≥ 31.5844201732 | 0.0004201732 |
| 999 | ≥ 31.709 | 1461 | ≥ 31.7158834008 | 0.0068834008 |
| 1000 | ≥ 31.7224 | 1461 | ≥ 31.7323652165 | 0.0099652165 |
| 1003 | ≥ 31.7758 | 1461 (+15) | ≥ 31.7770293029 | 0.0012293029 |
| 1004 | ≥ 31.7912 | 1461 (+15) | ≥ 31.7979102731 | 0.0067102731 |
| 1005 | ≥ 31.806 | 1461 (+15) | ≥ 31.8100277099 | 0.0040277099 |
| 1006 | ≥ 31.8218 | 1461 (+15) | ≥ 31.8240904342 | 0.0022904342 |
| 1009 | ≥ 31.872 | 1461 (+15) | ≥ 31.8745977975 | 0.0025977975 |
| 1010 | ≥ 31.8852 | 1461 (+15) | ≥ 31.8880080086 | 0.0028080086 |
| 1011 | ≥ 31.8996 | 1461 (+15) | ≥ 31.9033219954 | 0.0037219954 |
| 1014 | ≥ 31.9478 | 1461 (+15) | ≥ 31.9484028893 | 0.0006028893 |

</details>

<details>
<summary>Reproduce the 229 bounds</summary>

From the repository root at [this revision](https://github.com/Hakkush-07/square-packing/commit/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8), the following command evaluates all 1,024 counts with Python 3.10 or later. It uses rational arithmetic and prints the winning base, number of periods and ramp width.

```sh
python3 -IB verification/external/interpolation/bound.py --details $(seq 1 1024)
```

The [calculator](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/verification/external/interpolation/bound.py) tests four ramp widths and takes four secant steps on admissible trials. Adding `--linear` gives the simpler affine rule, which also improves the previous endpoints in all 229 rows. At $n=924$ both modes return the uncontracted side.

</details>

## Verification

The two results can be reviewed separately. The [packing theorem](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/SquarePacking/Finite/Simple.lean#L100) is formalized in Lean **conditional on explicit inputs**. These include earlier packing results, external certificate checks and geometric arguments for the perimeter and interpolation estimates. The [comparison theorem](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/SquarePacking/Finite/Simple/Comparison.lean#L29) uses only the inequalities on $H$ above.

<details>
<summary>Reproduce the checks</summary>

The first two checks need only Python 3.10 or later.

```sh
git clone https://github.com/Hakkush-07/square-packing.git
cd square-packing
git switch --detach 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8
dir=verification/external/interpolation
python3 -IB "$dir/lower.py" --simple 59 680
python3 -IB "$dir/simple.py"
```

[The exact checker](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/verification/external/interpolation/simple.py) uses rational arithmetic on the 423 pairs and both endpoints of all 34 pieces. It reads the stored profiles and interval data. The following commands rebuild the profiles, rerun de Winter's C++17 checker on all 62 base boards, check the five-unit ranges and build both Lean theorems.

```sh
python3 -IB "$dir/verify.py" --geometry --jobs 2
python3 -IB "$dir/layers.py"
lake exe cache get
lake build SquarePacking.Finite.Simple.Comparison
```

The [CI run](https://github.com/Hakkush-07/square-packing/actions/runs/52400983798/job/162089100531) took about six minutes for the 62 covers. It uses de Winter's original geometry checker. The [verification guide](https://github.com/Hakkush-07/square-packing/blob/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/docs/verification.md#tapered-interpolation) lists the additional algebra checks and the geometric steps that remain on paper.

</details>

**Credit.** Hakan Karakuş. The proof uses Joost de Winter's periodic covers from #1461 and his [T-454](https://squaremath.org/result/t-454.html) and earlier bounds for the small grids. The comparison uses Hiroaki Hosono's exact interval data. My finite improvements build on de Winter's covers and their whole-period extensions.

**AI assistance.** I used ChatGPT in developing the mathematical arguments and Codex for the Lean formalization, computations and preparation of this issue.

