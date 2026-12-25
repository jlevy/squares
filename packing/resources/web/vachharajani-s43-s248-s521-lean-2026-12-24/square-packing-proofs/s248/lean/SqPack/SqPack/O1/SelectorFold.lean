import SqPack.O1.SelectorTable
import SqPack.O1.GridQuarter

/-!
# Tables with shifted rows: one quarter of the square and angles from 0 to 45 degrees are enough

A mirror carries a shifted row into a shifted row: left and right exchanged, the row `(h, s)` keeps its height and its shift and the column `(h, s)` becomes `(k - h, -s)`;
a quarter turn makes rows of the columns.  So a table that is symmetric in this sense (`Shifted.Square`) pays a tile when it pays its image.

* `claims_flip`, `claims_quarter`              : what the image of a tile claims;
* `Shifted.paid_flip`, `Shifted.paid_quarter`  : what the image is paid;
* `Shifted.fold`                               : the tiles with the centre in the lower left quarter and an angle from 0 to 45 degrees decide;
* `Shifted.optimal_of_corner`                  : a symmetric table that pays those tiles and weighs less than `k² - d` gives `s(k² - d) = k`.

Nothing is assumed.
-/

open Set

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

noncomputable section

namespace SqPack.O1

/-! ### Selectors in the mirror -/

theorem bend_left (a b : ℝ) : bend (-a) b = bend a b := by unfold bend; rw [abs_neg]

theorem bend_right (a b : ℝ) : bend a (-b) = -bend a b := by
  unfold bend
  rcases lt_trichotomy b 0 with neg | zero | pos
  · rw [if_pos (by linarith), if_neg (by linarith), abs_neg, neg_neg]
  · subst zero
    simp [min_eq_right (abs_nonneg a)]
  · rw [if_neg (by linarith), if_pos pos.le, abs_neg]

theorem claims_same {t t' : USq} (same : t.closedSet = t'.closedSet) {q : Plane → ℝ} (on : Claims t q) : Claims t' q := by
  intro v
  rw [← same]
  exact on v

theorem claims_flip {a : ℝ} {tile : USq} {q q' : Plane → ℝ} (same : ∀ v : Plane, q v = q' ![-v 0, v 1] + a * v 0) (on : Claims (flipTile a tile) q') : Claims tile q := by
  intro v
  obtain ⟨⟨p, mem, low⟩, p', mem', high⟩ := on ![-v 0, v 1]
  rw [flip_closed] at mem mem'
  have turn (p : Plane) : show_ (leftRight a p) v = show_ p ![-v 0, v 1] + a * v 0 := by
    show (a - p 0) * v 0 + p 1 * v 1 = (p 0 * -v 0 + p 1 * v 1) + a * v 0
    ring
  exact ⟨⟨leftRight a p, mem, by rw [turn, same]; linarith⟩, leftRight a p', mem', by rw [turn, same]; linarith⟩

theorem claims_quarter {b : ℝ} {tile : USq} {q q' : Plane → ℝ} (same : ∀ v : Plane, q v = q' ![-v 1, v 0] + b * v 1) (on : Claims (quarterTile b tile) q') : Claims tile q := by
  intro v
  obtain ⟨⟨p, mem, low⟩, p', mem', high⟩ := on ![-v 1, v 0]
  rw [quarter_closed] at mem mem'
  have turn (p : Plane) : show_ (upDown b (exchange p)) v = show_ p ![-v 1, v 0] + b * v 1 := by
    show p 1 * v 0 + (b - p 0) * v 1 = (p 0 * -v 1 + p 1 * v 0) + b * v 1
    ring
  exact ⟨⟨upDown b (exchange p), mem, by rw [turn, same]; linarith⟩, upDown b (exchange p'), mem', by rw [turn, same]; linarith⟩

/-! ### Sums in the mirror -/

/-- What chosen ticks of chosen lines pay when the tile is met between `a i` and `b i`. -/
def part (f : ℕ → ℕ → ℕ) (I : Finset ℕ) (K : ℕ → Finset ℕ) (a b : ℕ → ℝ) : ℝ :=
  ∑ i ∈ I, ∑ t ∈ K i, (f i t : ℝ) * (min ((t:ℝ)+1) (b i) - max (t:ℝ) (a i))

theorem part_swap {f g : ℕ → ℕ → ℕ} {n N : ℕ} {ρ : ℕ → ℕ} (back : ∀ i < n, ρ i < n ∧ ρ (ρ i) = i) (twin : ∀ i < n, ∀ t < N, g (ρ i) t = f i t)
    {I : Finset ℕ} {K : ℕ → Finset ℕ} (hI : I ⊆ Finset.range n) (hK : ∀ i ∈ I, K i ⊆ Finset.range N) (a b : ℕ → ℝ) :
    part g ((Finset.range n).filter fun i => ρ i ∈ I) (fun i => K (ρ i)) (fun i => a (ρ i)) (fun i => b (ρ i)) = part f I K a b := by
  unfold part
  refine Finset.sum_nbij' ρ ρ ?_ ?_ ?_ ?_ ?_
  · intro i mem
    exact (Finset.mem_filter.mp mem).2
  · intro i mem
    have small := Finset.mem_range.mp (hI mem)
    exact Finset.mem_filter.mpr ⟨Finset.mem_range.mpr (back i small).1, by rw [(back i small).2]; exact mem⟩
  · intro i mem
    exact (back i (Finset.mem_range.mp (Finset.mem_filter.mp mem).1)).2
  · intro i mem
    exact (back i (Finset.mem_range.mp (hI mem))).2
  · intro i mem
    obtain ⟨small, chosen⟩ := Finset.mem_filter.mp mem
    have less := Finset.mem_range.mp small
    refine Finset.sum_congr rfl fun t inside => ?_
    have one := twin (ρ i) (back i less).1 t (Finset.mem_range.mp (hK _ chosen inside))
    rw [(back i less).2] at one
    rw [one]

theorem part_back {f g : ℕ → ℕ → ℕ} {n N : ℕ} (even : ∀ i < n, ∀ t < N, g i (N-1-t) = f i t)
    {I : Finset ℕ} {K : ℕ → Finset ℕ} (hI : I ⊆ Finset.range n) (hK : ∀ i ∈ I, K i ⊆ Finset.range N) (a b : ℕ → ℝ) :
    part g I (fun i => (Finset.range N).filter fun t => N-1-t ∈ K i) (fun i => (N:ℝ) - b i) (fun i => (N:ℝ) - a i) = part f I K a b := by
  unfold part
  refine Finset.sum_congr rfl fun i mem => ?_
  have small := Finset.mem_range.mp (hI mem)
  refine Finset.sum_nbij' (fun t => N-1-t) (fun t => N-1-t) ?_ ?_ ?_ ?_ ?_
  · intro t inside
    exact (Finset.mem_filter.mp inside).2
  · intro t inside
    have short := Finset.mem_range.mp (hK i mem inside)
    exact Finset.mem_filter.mpr ⟨Finset.mem_range.mpr (by omega), by rw [show N-1-(N-1-t) = t by omega]; exact inside⟩
  · intro t inside
    have short := Finset.mem_range.mp (Finset.mem_filter.mp inside).1
    show N-1-(N-1-t) = t
    omega
  · intro t inside
    have short := Finset.mem_range.mp (hK i mem inside)
    show N-1-(N-1-t) = t
    omega
  · intro t inside
    have short := Finset.mem_range.mp (Finset.mem_filter.mp inside).1
    have one := even i small (N-1-t) (by omega)
    rw [show N-1-(N-1-t) = t by omega] at one
    have cast : ((N-1-t : ℕ) : ℝ) = (N:ℝ) - 1 - t := by
      have whole : (N-1-t) + (1+t) = N := by omega
      have real : ((N-1-t : ℕ) : ℝ) + (1+t) = N := by exact_mod_cast whole
      linarith
    have top : min ((t:ℝ)+1) ((N:ℝ) - a i) = N - max ((N:ℝ)-1-t) (a i) := by
      rcases le_total ((N:ℝ)-1-t) (a i) with le | le
      · rw [max_eq_right le, min_eq_right (by linarith)]
      · rw [max_eq_left le, min_eq_left (by linarith)]; ring
    have bottom : max (t:ℝ) ((N:ℝ) - b i) = N - min ((N:ℝ)-1-t+1) (b i) := by
      rcases le_total ((N:ℝ)-1-t+1) (b i) with le | le
      · rw [min_eq_left le, max_eq_left (by linarith)]; ring
      · rw [min_eq_right le, max_eq_right (by linarith)]
    show (g i t : ℝ) * (min ((t:ℝ)+1) ((N:ℝ) - a i) - max (t:ℝ) ((N:ℝ) - b i)) = (f i (N-1-t) : ℝ) * (min (((N-1-t : ℕ) : ℝ)+1) (b i) - max ((N-1-t : ℕ) : ℝ) (a i))
    rw [one, cast, top, bottom]
    ring

/-! ### Symmetric tables -/

/-- The table belongs to the `k × k` square and is unchanged by its eight symmetries: columns and rows carry the same numbers; the row `ρ i` is the row `i` seen from above, with the
opposite shift; every row is its own mirror image. -/
structure Shifted.Square (T : Shifted) (k : ℕ) (ρ : ℕ → ℕ) : Prop where
  w : T.w = k
  B : T.B = k
  lines : T.m = T.n
  place : ∀ i < T.n, T.vat i = T.hat i ∧ T.vs i = T.hs i
  both : ∀ i < T.n, ∀ t < T.P*k, T.v i t = T.h i t
  back : ∀ i < T.n, ρ i < T.n ∧ ρ (ρ i) = i
  far : ∀ i < T.n, T.hat (ρ i) = k - T.hat i ∧ T.hs (ρ i) = -T.hs i
  twin : ∀ i < T.n, ∀ t < T.P*k, T.h (ρ i) t = T.h i t
  even : ∀ i < T.n, ∀ t < T.P*k, T.h i (T.P*k-1-t) = T.h i t

variable {T : Shifted} {k : ℕ} {ρ : ℕ → ℕ}

theorem Shifted.paid_same {t t' : USq} (same : t.closedSet = t'.closedSet) (paid : T.Paid t) : T.Paid t' := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  exact ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, fun i mem z low high => claims_same same (col i mem z low high),
    fun j mem z low high => claims_same same (line j mem z low high), enough⟩

theorem away_place (hP : 0 < T.P) (z : ℝ) : (((T.P*k : ℕ) : ℝ) - z)/T.P = k - z/T.P := by
  have pos : (T.P:ℝ) ≠ 0 := by exact_mod_cast hP.ne'
  rw [Nat.cast_mul, sub_div, mul_div_cancel_left₀ _ pos]

/-- Left and right exchanged. -/
theorem Shifted.paid_flip (sym : T.Square k ρ) (hP : 0 < T.P) {tile : USq} (paid : T.Paid (flipTile k tile)) : T.Paid tile := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  rw [sym.lines] at hI
  rw [sym.B] at hK
  rw [sym.w] at hL
  refine ⟨(Finset.range T.n).filter fun i => ρ i ∈ I, J, fun i => K (ρ i), fun j => (Finset.range (T.P*k)).filter fun t => T.P*k-1-t ∈ L j, fun i => dn (ρ i), fun i => up (ρ i),
    fun j => ((T.P*k : ℕ):ℝ) - rt j, fun j => ((T.P*k : ℕ):ℝ) - lf j, ?_, hJ, ?_, ?_, ?_, ?_, ?_⟩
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
    refine claims_flip (fun v => ?_) (col _ chosen z low high)
    rw [(sym.place _ (sym.back i less).1).1, (sym.place _ (sym.back i less).1).2, (sym.place i less).1, (sym.place i less).2, (sym.far i less).1, (sym.far i less).2]
    show T.hat i * v 0 + z/T.P * v 1 + T.hs i * bend (v 1) (v 0) = (k - T.hat i) * -v 0 + z/T.P * v 1 + -T.hs i * bend (v 1) (-v 0) + k * v 0
    rw [bend_right]
    ring
  · intro j mem z low high
    refine claims_flip (fun v => ?_) (line j mem (((T.P*k : ℕ):ℝ) - z) (by linarith) (by linarith))
    rw [away_place hP]
    show z/T.P * v 0 + T.hat j * v 1 + T.hs j * bend (v 0) (v 1) = (k - z/T.P) * -v 0 + T.hat j * v 1 + T.hs j * bend (-v 0) (v 1) + k * v 0
    rw [bend_left]
    ring
  · have one := part_swap (f := T.v) (g := T.v) sym.back
      (fun i less t short => by rw [sym.both _ (sym.back i less).1 t short, sym.twin i less t short, sym.both i less t short]) hI hK dn up
    have two := part_back (f := T.h) (g := T.h) sym.even hJ hL lf rt
    unfold part at one two
    exact enough.trans (le_of_eq (congrArg₂ (· + ·) one.symm two.symm))

/-- A quarter turn. -/
theorem Shifted.paid_quarter (sym : T.Square k ρ) (hP : 0 < T.P) {tile : USq} (paid : T.Paid (quarterTile k tile)) : T.Paid tile := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  rw [sym.lines] at hI
  rw [sym.B] at hK
  rw [sym.w] at hL
  refine ⟨J, (Finset.range T.n).filter fun i => ρ i ∈ I, fun j => (Finset.range (T.P*k)).filter fun t => T.P*k-1-t ∈ L j, fun i => K (ρ i),
    fun j => ((T.P*k : ℕ):ℝ) - rt j, fun j => ((T.P*k : ℕ):ℝ) - lf j, fun i => dn (ρ i), fun i => up (ρ i), ?_, Finset.filter_subset _ _, ?_, ?_, ?_, ?_, ?_⟩
  · rw [sym.lines]
    exact hJ
  · intro j _
    rw [sym.B]
    exact Finset.filter_subset _ _
  · intro i mem
    rw [sym.w]
    exact hK _ (Finset.mem_filter.mp mem).2
  · intro j mem z low high
    have less := Finset.mem_range.mp (hJ mem)
    refine claims_quarter (fun v => ?_) (line j mem (((T.P*k : ℕ):ℝ) - z) (by linarith) (by linarith))
    rw [away_place hP, (sym.place j less).1, (sym.place j less).2]
    show T.hat j * v 0 + z/T.P * v 1 + T.hs j * bend (v 1) (v 0) = (k - z/T.P) * -v 1 + T.hat j * v 0 + T.hs j * bend (-v 1) (v 0) + k * v 1
    rw [bend_left]
    ring
  · intro i mem z low high
    obtain ⟨small, chosen⟩ := Finset.mem_filter.mp mem
    have less := Finset.mem_range.mp small
    refine claims_quarter (fun v => ?_) (col _ chosen z low high)
    rw [(sym.place _ (sym.back i less).1).1, (sym.place _ (sym.back i less).1).2, (sym.far i less).1, (sym.far i less).2]
    show z/T.P * v 0 + T.hat i * v 1 + T.hs i * bend (v 0) (v 1) = (k - T.hat i) * -v 1 + z/T.P * v 0 + -T.hs i * bend (v 0) (-v 1) + k * v 1
    rw [bend_right]
    ring
  · have one := part_back (f := T.h) (g := T.v) (n := T.n) (N := T.P*k)
      (fun i less t short => by rw [sym.both i less _ (by omega), sym.even i less t short]) hJ hL lf rt
    have two := part_swap (f := T.v) (g := T.h) (N := T.P*k) sym.back (fun i less t short => by rw [sym.twin i less t short, sym.both i less t short]) hI hK dn up
    unfold part at one two
    rw [add_comm] at enough
    exact enough.trans (le_of_eq (congrArg₂ (· + ·) one.symm two.symm))

/-! ### The fold -/

/-- The tiles that decide: inside the square, the centre in the lower left quarter, the angle from 0 to 45 degrees. -/
def Shifted.Corner (T : Shifted) (k : ℕ) : Prop := ∀ tile : USq, tile.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → tile.x ≤ (k:ℝ)/2 → tile.y ≤ (k:ℝ)/2 →
  0 ≤ Real.sin tile.angle → Real.sin tile.angle ≤ Real.cos tile.angle → T.Paid tile

theorem quarter_inside {k : ℝ} {tile : USq} (fits : tile.closedSet ⊆ rect ![k, k]) : (quarterTile k tile).closedSet ⊆ rect ![k, k] := by
  intro p mem
  rw [quarter_closed] at mem
  have image : upDown k (exchange p) ∈ tile.closedSet := mem
  obtain ⟨⟨a, b⟩, c, d⟩ := in_rect.mp (fits image)
  have a' : 0 ≤ p 1 := a
  have b' : p 1 ≤ k := b
  have c' : 0 ≤ k - p 0 := c
  have d' : k - p 0 ≤ k := d
  exact in_rect.mpr ⟨⟨by linarith, by linarith⟩, a', b'⟩

theorem Shifted.fold (sym : T.Square k ρ) (hP : 0 < T.P) (corner : T.Corner k) (tile : USq) (fits : tile.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)]) : T.Paid tile := by
  have west : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → t.x ≤ (k:ℝ)/2 → T.Paid t := by
    intro t inside zero less left
    rcases le_total t.y ((k:ℝ)/2) with low | high
    · exact corner t inside left low zero less
    · refine T.paid_quarter sym hP (corner (quarterTile k t) (quarter_inside inside) ?_ left zero less)
      show (k:ℝ) - t.y ≤ (k:ℝ)/2
      linarith
  have north : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → (k:ℝ)/2 ≤ t.y → T.Paid t := by
    intro t inside zero less high
    refine T.paid_quarter sym hP (west (quarterTile k t) (quarter_inside inside) zero less ?_)
    show (k:ℝ) - t.y ≤ (k:ℝ)/2
    linarith
  have half : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → T.Paid t := by
    intro t inside zero less
    rcases le_total t.x ((k:ℝ)/2) with left | right
    · exact west t inside zero less left
    · exact T.paid_quarter sym hP (north (quarterTile k t) (quarter_inside inside) zero less right)
  obtain ⟨first, e1, -, -, c1, s1⟩ := tile.exists_quadrant
  refine T.paid_same e1 ?_
  have inside : first.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] := by rw [e1]; exact fits
  rcases le_total (Real.sin first.angle) (Real.cos first.angle) with small | large
  · exact half first inside s1 small
  · refine T.paid_flip sym hP (half (flipTile k first) ?_ ?_ ?_)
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
theorem Shifted.optimal_of_corner (T : Shifted) (hP : 0 < T.P) (hone : 0 < T.one) {k d : ℕ} {ρ : ℕ → ℕ} (few : d < k*k) (sym : T.Square k ρ) (corner : T.Corner k)
    (less : ∑ i ∈ Finset.range T.m, ∑ t ∈ Finset.range (T.P*T.B), T.v i t + ∑ j ∈ Finset.range T.n, ∑ t ∈ Finset.range (T.P*T.w), T.h j t < (k*k-d) * T.one) :
    IsOptimal (k*k-d) k :=
  T.optimal hP hone few (Shifted.fold sym hP corner) less

#print axioms Shifted.fold
#print axioms Shifted.optimal_of_corner

end SqPack.O1
