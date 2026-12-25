import SqPack.O1.SelectorSown

/-!
# The fold for tables whose mirror image exchanges rows

In `SelectorSown` every row is its own mirror image.  A row with two shift functions (`SelectorTwo`) is not: the mirror carries it into the row with the two functions exchanged.  Here `μ i` is the
mirror image of the row `i` and `ρ i` the row seen from above; the column `i` is the row `i` with the two coordinates exchanged.

* `Sown.Twisted`                    : what the table must satisfy;
* `Sown.turn_flip`, `Sown.turn_quarter` : a tile is paid if its mirror image is, and if the tile turned by a quarter is;
* `Sown.fold_of`                    : with these two, one quarter of the centres and the angles from 0 to 45 degrees decide (the proof of `Sown.fold`);
* `Sown.optimal_of_twisted`         : such a table with less mass than `k² - d` gives `s(k² - d) = k`.

Nothing is assumed (text made by `work/opus/r43/mk_twofold.py`).
-/

open MeasureTheory Set

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

noncomputable section

namespace SqPack.O1

variable {k : ℕ} {ρ μ : ℕ → ℕ} {T : Sown}

/-- The table belongs to the `k × k` square and is unchanged by its eight symmetries; `μ i` = the mirror image of the row `i`, `ρ i` = the row `i` seen from above. -/
structure Sown.Twisted (T : Sown) (k : ℕ) (ρ μ : ℕ → ℕ) : Prop where
  w : T.w = k
  B : T.B = k
  lines : T.m = T.n
  both : ∀ i < T.n, ∀ t < T.P*k, T.v i t = T.h i t
  back : ∀ i < T.n, ρ i < T.n ∧ ρ (ρ i) = i
  turn : ∀ i < T.n, μ i < T.n ∧ μ (μ i) = i
  flipCol : ∀ i < T.n, ∀ (z : ℝ) (v : Plane), T.col i z v = T.col (ρ i) z ![-v 0, v 1] + k * v 0
  flipRow : ∀ i < T.n, ∀ (z : ℝ) (v : Plane), T.row i z v = T.row (μ i) (k-z) ![-v 0, v 1] + k * v 0
  turnCol : ∀ i < T.n, ∀ (z : ℝ) (v : Plane), T.col i z v = T.row (μ i) (k-z) ![-v 1, v 0] + k * v 1
  turnRow : ∀ i < T.n, ∀ (z : ℝ) (v : Plane), T.row i z v = T.col (ρ i) z ![-v 1, v 0] + k * v 1
  twin : ∀ i < T.n, ∀ t < T.P*k, T.h (ρ i) t = T.h i t
  even : ∀ i < T.n, ∀ t < T.P*k, T.h (μ i) (T.P*k-1-t) = T.h i t

/-- Rows exchanged by `μ` and their ticks reversed: the same payment. -/
theorem part_turn {f g : ℕ → ℕ → ℕ} {n N : ℕ} (turn : ∀ i < n, μ i < n ∧ μ (μ i) = i) (even : ∀ i < n, ∀ t < N, g (μ i) (N-1-t) = f i t)
    {I : Finset ℕ} {K : ℕ → Finset ℕ} (hI : I ⊆ Finset.range n) (hK : ∀ i ∈ I, K i ⊆ Finset.range N) (a b : ℕ → ℝ) :
    part g ((Finset.range n).filter fun i => μ i ∈ I) (fun i => (Finset.range N).filter fun t => N-1-t ∈ K (μ i)) (fun i => (N:ℝ) - b (μ i)) (fun i => (N:ℝ) - a (μ i)) = part f I K a b := by
  have one := part_back (f := f) (g := fun i t => f i (N-1-t)) (n := n) (N := N) (fun i _ t short => by show f i (N-1-(N-1-t)) = f i t; rw [show N-1-(N-1-t) = t by omega]) hI hK a b
  have two := part_swap (f := fun i t => f i (N-1-t)) (g := g) (n := n) (N := N) (ρ := μ) turn
    (fun i less t short => by
      have here := even i less (N-1-t) (by omega)
      rw [show N-1-(N-1-t) = t by omega] at here
      exact here) hI (K := fun i => (Finset.range N).filter fun t => N-1-t ∈ K i) (fun i _ => Finset.filter_subset _ _) (fun i => (N:ℝ) - b i) (fun i => (N:ℝ) - a i)
  exact two.trans one

/-- Left and right exchanged. -/
theorem Sown.turn_flip (sym : T.Twisted k ρ μ) (hP : 0 < T.P) (tile : USq) (paid : T.Paid (flipTile k tile)) : T.Paid tile := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  rw [sym.lines] at hI
  rw [sym.B] at hK
  rw [sym.w] at hL
  refine ⟨(Finset.range T.n).filter fun i => ρ i ∈ I, (Finset.range T.n).filter fun j => μ j ∈ J, fun i => K (ρ i), fun j => (Finset.range (T.P*k)).filter fun t => T.P*k-1-t ∈ L (μ j),
    fun i => dn (ρ i), fun i => up (ρ i), fun j => ((T.P*k : ℕ):ℝ) - rt (μ j), fun j => ((T.P*k : ℕ):ℝ) - lf (μ j), ?_, Finset.filter_subset _ _, ?_, ?_, ?_, ?_, ?_⟩
  · rw [sym.lines]
    exact Finset.filter_subset _ _
  · intro i mem
    rw [sym.B]
    exact hK _ (Finset.mem_filter.mp mem).2
  · intro j _
    rw [sym.w]
    exact Finset.filter_subset _ _
  · intro i mem z low high
    obtain ⟨small, chosen⟩ := Finset.mem_filter.mp mem
    have less := Finset.mem_range.mp small
    exact claims_flip (fun v => sym.flipCol i less _ v) (col _ chosen z low high)
  · intro j mem z low high
    obtain ⟨small, chosen⟩ := Finset.mem_filter.mp mem
    have less := Finset.mem_range.mp small
    refine claims_flip (fun v => ?_) (line _ chosen (((T.P*k : ℕ):ℝ) - z) (by linarith) (by linarith))
    rw [place_away hP]
    exact sym.flipRow j less _ v
  · have one := part_swap (f := T.v) (g := T.v) sym.back
      (fun i less t short => by rw [sym.both _ (sym.back i less).1 t short, sym.twin i less t short, sym.both i less t short]) hI hK dn up
    have two := part_turn (f := T.h) (g := T.h) sym.turn sym.even hJ hL lf rt
    unfold part at one two
    exact enough.trans (le_of_eq (congrArg₂ (· + ·) one.symm two.symm))

/-- A quarter turn. -/
theorem Sown.turn_quarter (sym : T.Twisted k ρ μ) (hP : 0 < T.P) (tile : USq) (paid : T.Paid (quarterTile k tile)) : T.Paid tile := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  rw [sym.lines] at hI
  rw [sym.B] at hK
  rw [sym.w] at hL
  refine ⟨(Finset.range T.n).filter fun j => μ j ∈ J, (Finset.range T.n).filter fun i => ρ i ∈ I, fun j => (Finset.range (T.P*k)).filter fun t => T.P*k-1-t ∈ L (μ j), fun i => K (ρ i),
    fun j => ((T.P*k : ℕ):ℝ) - rt (μ j), fun j => ((T.P*k : ℕ):ℝ) - lf (μ j), fun i => dn (ρ i), fun i => up (ρ i), ?_, Finset.filter_subset _ _, ?_, ?_, ?_, ?_, ?_⟩
  · rw [sym.lines]
    exact Finset.filter_subset _ _
  · intro j _
    rw [sym.B]
    exact Finset.filter_subset _ _
  · intro i mem
    rw [sym.w]
    exact hK _ (Finset.mem_filter.mp mem).2
  · intro j mem z low high
    obtain ⟨small, chosen⟩ := Finset.mem_filter.mp mem
    have less := Finset.mem_range.mp small
    refine claims_quarter (fun v => ?_) (line _ chosen (((T.P*k : ℕ):ℝ) - z) (by linarith) (by linarith))
    rw [place_away hP]
    exact sym.turnCol j less _ v
  · intro i mem z low high
    obtain ⟨small, chosen⟩ := Finset.mem_filter.mp mem
    have less := Finset.mem_range.mp small
    exact claims_quarter (fun v => sym.turnRow i less _ v) (col _ chosen z low high)
  · have one := part_turn (f := T.h) (g := T.v) (n := T.n) (N := T.P*k) sym.turn
      (fun i less t short => by rw [sym.both _ (sym.turn i less).1 _ (by omega), sym.even i less t short]) hJ hL lf rt
    have two := part_swap (f := T.v) (g := T.h) (N := T.P*k) sym.back (fun i less t short => by rw [sym.twin i less t short, sym.both i less t short]) hI hK dn up
    unfold part at one two
    rw [add_comm] at enough
    exact enough.trans (le_of_eq (congrArg₂ (· + ·) one.symm two.symm))

/-- **One quarter of the centres and the angles from 0 to 45 degrees decide**, for every table that is paid for a tile when it is paid for the mirror image and for the tile turned by a quarter. -/
theorem Sown.fold_of (flip : ∀ tile : USq, T.Paid (flipTile k tile) → T.Paid tile) (quarter : ∀ tile : USq, T.Paid (quarterTile k tile) → T.Paid tile) (corner : T.Corner k) (tile : USq) (fits : tile.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)]) : T.Paid tile := by
  have west : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → t.x ≤ (k:ℝ)/2 → T.Paid t := by
    intro t inside zero less left
    rcases le_total t.y ((k:ℝ)/2) with low | high
    · exact corner t inside left low zero less
    · refine quarter _ (corner (quarterTile k t) (quarter_inside inside) ?_ left zero less)
      show (k:ℝ) - t.y ≤ (k:ℝ)/2
      linarith
  have north : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → (k:ℝ)/2 ≤ t.y → T.Paid t := by
    intro t inside zero less high
    refine quarter _ (west (quarterTile k t) (quarter_inside inside) zero less ?_)
    show (k:ℝ) - t.y ≤ (k:ℝ)/2
    linarith
  have half : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → T.Paid t := by
    intro t inside zero less
    rcases le_total t.x ((k:ℝ)/2) with left | right
    · exact west t inside zero less left
    · exact quarter _ (north (quarterTile k t) (quarter_inside inside) zero less right)
  obtain ⟨first, e1, -, -, c1, s1⟩ := tile.exists_quadrant
  refine T.paid_same e1 ?_
  have inside : first.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] := by rw [e1]; exact fits
  rcases le_total (Real.sin first.angle) (Real.cos first.angle) with small | large
  · exact half first inside s1 small
  · refine flip _ (half (flipTile k first) ?_ ?_ ?_)
    · intro p mem
      rw [flip_closed] at mem
      have image : leftRight k p ∈ first.closedSet := mem
      obtain ⟨⟨a, b⟩, c⟩ := in_rect.mp (inside image)
      have a' : 0 ≤ (k:ℝ) - p 0 := a
      have b' : (k:ℝ) - p 0 ≤ (k:ℝ) := b
      exact in_rect.mpr ⟨⟨by linarith, by linarith⟩, c⟩
    · show 0 ≤ Real.sin (Real.pi/2 - first.angle)
      rw [Real.sin_pi_div_two_sub]
      exact c1
    · show Real.sin (Real.pi/2 - first.angle) ≤ Real.cos (Real.pi/2 - first.angle)
      rw [Real.sin_pi_div_two_sub, Real.cos_pi_div_two_sub]
      exact large

/-- **A symmetric table that pays the tiles of one quarter with angles from 0 to 45 degrees and weighs less than `k² - d` gives `s(k² - d) = k`.** -/
theorem Sown.optimal_of_twisted (T : Sown) (hP : 0 < T.P) (hone : 0 < T.one) {k d : ℕ} {ρ μ : ℕ → ℕ} (few : d < k*k) (sym : T.Twisted k ρ μ) (corner : T.Corner k)
    (less : ∑ i ∈ Finset.range T.m, ∑ t ∈ Finset.range (T.P*T.B), T.v i t + ∑ j ∈ Finset.range T.n, ∑ t ∈ Finset.range (T.P*T.w), T.h j t < (k*k-d) * T.one) :
    IsOptimal (k*k-d) k :=
  T.optimal hP hone few (Sown.fold_of (Sown.turn_flip sym hP) (Sown.turn_quarter sym hP) corner) less

#print axioms Sown.fold_of
#print axioms Sown.optimal_of_twisted

end SqPack.O1
