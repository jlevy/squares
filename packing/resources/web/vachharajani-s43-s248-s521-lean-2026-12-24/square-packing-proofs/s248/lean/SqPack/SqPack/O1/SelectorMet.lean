import SqPack.O1.SelectorRound

/-!
# Where a shifted row is met at all, in whole numbers

A tile claims elements of a shifted row only when its centre is not too far from the row: `|o| κ ≤ h (1 + σ)`.  `Axis.met` proves this for a whole box of centres and turns from
the test `Axis.metZ` at the corners (`ROWREACH.md`, section 4).
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

noncomputable section

namespace SqPack.O1.Tangent

theorem gap_low {h m1 : ℤ} (hh : 0 ≤ h) {s : ℝ} (hs : 0 ≤ s) (high : s ≤ (m1:ℝ)/268435456) :
    ((gapZ h m1 : ℤ):ℝ) ≤ 65536*(h*(1-s/2-s^2/2)) := by
  have cut := div_low (h*65536*(144115188075855872-268435456*m1-m1*m1)) 144115188075855872 (by norm_num)
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have square : s^2 ≤ ((m1:ℝ)/268435456)^2 := pow_le_pow_left₀ hs high 2
  have more := mul_le_mul_of_nonneg_left (show 1-(m1:ℝ)/268435456/2-((m1:ℝ)/268435456)^2/2 ≤ 1-s/2-s^2/2 by linarith) hr
  refine (show ((gapZ h m1 : ℤ):ℝ) ≤ _ from cut).trans ?_
  have same : ((h*65536*(144115188075855872-268435456*m1-m1*m1) : ℤ):ℝ)/(144115188075855872:ℤ) = 65536*(h*(1-(m1:ℝ)/268435456/2-((m1:ℝ)/268435456)^2/2)) := by
    push_cast; ring
  rw [same]
  linarith

/-- **A row that passes the test at the corners of a box is met by every tile of the box.** -/
theorem Axis.met (A : Axis) {h : ℤ} (hh : 1 ≤ h) {c m0 m1 v0 v1 n side : ℤ} (hc : 0 ≤ c) (h0 : 0 ≤ m0) (hside : side = 1 ∨ side = -1) {E M κ s v : ℝ} (hM : 0 ≤ M) (hκ : 0 < κ)
    (sq : κ^2 = 1+s^2) (low : (m0:ℝ)/268435456 ≤ s) (high : s ≤ (m1:ℝ)/268435456) (west : (v0:ℝ)/65536 ≤ v) (east : v ≤ (v1:ℝ)/65536)
    (corner : ∀ m, m = m0 ∨ m = m1 → ∀ w, w = v0 ∨ w = v1 → A.metZ h c m1 n side m w = true) (valid : A.Holds4 h E M s v) (sees : A.sees h n = true) :
    |side*(n - A.coord h s v)| * κ ≤ h*(1+s) := by
  have h' : 0 ≤ h := by omega
  have hr : (1:ℝ) ≤ h := by exact_mod_cast hh
  have m0r : (0:ℝ) ≤ m0 := by exact_mod_cast h0
  have hs : 0 ≤ s := (by positivity : (0:ℝ) ≤ (m0:ℝ)/268435456).trans low
  have order : (m0:ℝ)/268435456 ≤ (m1:ℝ)/268435456 := low.trans high
  have m1r : (0:ℝ) ≤ m1 := by
    have one : (0:ℝ) ≤ (m1:ℝ)/268435456 := hs.trans high
    linarith
  have h1 : 0 ≤ m1 := by exact_mod_cast m1r
  obtain ⟨kind, base⟩ := A
  cases kind
  · -- plain: the bound less the distance lies above its chords
    have cr : (0:ℝ) ≤ (c:ℝ)/1048576 := by
      have : (0:ℝ) ≤ c := by exact_mod_cast hc
      positivity
    have offset : Bi ((m0:ℝ)/268435456) ((m1:ℝ)/268435456) (fun _ v : ℝ => (side:ℝ)*(n-v)) := Bi.affine (side*n) 0 (-side) 0 fun s v => by ring
    have mirror : Bi ((m0:ℝ)/268435456) ((m1:ℝ)/268435456) (fun _ v : ℝ => -((side:ℝ)*(n-v))) := Bi.affine (-(side*n)) 0 side 0 fun s v => by ring
    have shape := ((Bi.ofTurn (chord_side (by linarith : (0:ℝ) ≤ h) cr (by positivity) order)).add (bi_near offset mirror)).inX
    have least := shape.least (L := 0) (x := v) (y := 0) (x0 := (v0:ℝ)/65536) (x1 := (v1:ℝ)/65536) (y0 := 0) (y1 := 0) ⟨low, high⟩ ⟨west, east⟩ ⟨le_rfl, le_rfl⟩ (by
      have point : ∀ m w : ℤ, 0 ≤ m → Axis.metZ ⟨.plain, base⟩ h c m1 n side m w = true →
          (0:ℝ) ≤ h*(1+(m:ℝ)/268435456)*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+((m:ℝ)/268435456)^2))/2) + -|(side:ℝ)*(n-(w:ℝ)/65536)| := by
        intro m w pos ok
        have test : max (side*(n*1073741824 - w*16384)) (-(side*(n*1073741824 - w*16384))) ≤ sideZ h c m := of_decide_eq_true ok
        have cast : ((max (side*(n*1073741824 - w*16384)) (-(side*(n*1073741824 - w*16384))) : ℤ):ℝ) ≤ ((sideZ h c m : ℤ):ℝ) := by exact_mod_cast test
        have bound := cast.trans (sideZ_le h' hc pos)
        have same : ((side*(n*1073741824 - w*16384) : ℤ):ℝ) = 1073741824*((side:ℝ)*(n-(w:ℝ)/65536)) := by push_cast; ring
        rw [Int.cast_max, Int.cast_neg, same] at bound
        have size : 1073741824*|(side:ℝ)*(n-(w:ℝ)/65536)| ≤ max (1073741824*((side:ℝ)*(n-(w:ℝ)/65536))) (-(1073741824*((side:ℝ)*(n-(w:ℝ)/65536)))) := by
          rcases abs_cases ((side:ℝ)*(n-(w:ℝ)/65536)) with ⟨eq, _⟩ | ⟨eq, _⟩ <;> rw [eq]
          · exact le_max_left _ _
          · exact le_max_of_le_right (by linarith)
        linarith
      intro s' hs' x' hx' y' _
      rcases hs' with e1 | e1 <;> rcases hx' with e2 | e2 <;> subst e1 <;> subst e2
      · exact point m0 v0 h0 (corner m0 (Or.inl rfl) v0 (Or.inl rfl))
      · exact point m0 v1 h0 (corner m0 (Or.inl rfl) v1 (Or.inr rfl))
      · exact point m1 v0 h1 (corner m1 (Or.inr rfl) v0 (Or.inl rfl))
      · exact point m1 v1 h1 (corner m1 (Or.inr rfl) v1 (Or.inr rfl)))
    have room : |(side:ℝ)*(n-v)| ≤ h*(1+s)*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+s^2))/2) := by
      have here : (0:ℝ) ≤ h*(1+s)*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+s^2))/2) + -|(side:ℝ)*(n-v)| := least
      linarith
    simp only [Axis.coord]
    exact side_of (by linarith) hs hκ.le cr sq room
  · -- near a wall
    obtain ⟨inside, wide⟩ := valid
    obtain ⟨n1, n2⟩ := abs_le.mp inside
    have range : base ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
    have grow : s*E ≤ 1 := by
      have one : 0 ≤ s*(h*(1+s) + M) := mul_nonneg hs (add_nonneg (mul_nonneg (by linarith) (by linarith)) hM)
      linarith
    have up := mul_le_mul_of_nonneg_left n2 hs
    have down := mul_le_mul_of_nonneg_left n1 hs
    have gap := gap_low h' hs high
    obtain ⟨a1, a2⟩ : (side*(n-base-h) = h → -side*v0 ≤ gapZ h m1) ∧ (side*(n-base-h) = -h → side*v0 ≤ gapZ h m1) := of_decide_eq_true (corner m0 (Or.inl rfl) v0 (Or.inl rfl))
    obtain ⟨b1, b2⟩ : (side*(n-base-h) = h → -side*v1 ≤ gapZ h m1) ∧ (side*(n-base-h) = -h → side*v1 ≤ gapZ h m1) := of_decide_eq_true (corner m0 (Or.inl rfl) v1 (Or.inr rfl))
    simp only [Axis.coord]
    have place : (side:ℝ)*(n - (base + h + s*v)) = ((side*(n-base-h) : ℤ):ℝ) + s*(-side*v) := by push_cast; ring
    rw [place]
    by_cases top : side*(n-base-h) = h
    · have p := a1 top
      have q := b1 top
      have pr : ((-side*v0 : ℤ):ℝ) ≤ ((gapZ h m1 : ℤ):ℝ) := by exact_mod_cast p
      have qr : ((-side*v1 : ℤ):ℝ) ≤ ((gapZ h m1 : ℤ):ℝ) := by exact_mod_cast q
      rw [top]
      refine met_outer (by linarith) hs hκ.le sq ?_ ?_
      · rcases hside with one | one <;> subst one <;> push_cast <;> linarith
      · rcases hside with one | one <;> subst one <;> push_cast at pr qr ⊢ <;> linarith
    · by_cases bottom : side*(n-base-h) = -h
      · have p := a2 bottom
        have q := b2 bottom
        have pr : ((side*v0 : ℤ):ℝ) ≤ ((gapZ h m1 : ℤ):ℝ) := by exact_mod_cast p
        have qr : ((side*v1 : ℤ):ℝ) ≤ ((gapZ h m1 : ℤ):ℝ) := by exact_mod_cast q
        rw [bottom, show (((-h : ℤ):ℝ) + s*(-side*v)) = -((h:ℝ) + s*(side*v)) by push_cast; ring, abs_neg]
        refine met_outer (by linarith) hs hκ.le sq ?_ ?_
        · rcases hside with one | one <;> subst one <;> push_cast <;> linarith
        · rcases hside with one | one <;> subst one <;> push_cast at pr qr ⊢ <;> linarith
      · have q1 : side*(n-base-h) ≤ h - 1 := by rcases hside with one | one <;> subst one <;> omega
        have q2 : -(h - 1) ≤ side*(n-base-h) := by rcases hside with one | one <;> subst one <;> omega
        have q1' : ((side*(n-base-h) : ℤ):ℝ) ≤ h - 1 := by exact_mod_cast q1
        have q2' : -((h:ℝ) - 1) ≤ ((side*(n-base-h) : ℤ):ℝ) := by exact_mod_cast q2
        refine met_inner (by linarith) hs hκ.le sq (abs_le.mpr ?_)
        generalize ((side*(n-base-h) : ℤ):ℝ) = q at q1' q2' ⊢
        rcases hside with one | one <;> subst one <;> push_cast <;> constructor <;> linarith
  · -- regular
    obtain ⟨v1', v2', wide⟩ := valid
    have range : base + 1 ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
    have r1 : (base:ℝ) + 1 ≤ n := by exact_mod_cast range.1
    have r2 : (n:ℝ) ≤ base + 2*h := by exact_mod_cast range.2
    have Epos : 0 ≤ E*s := mul_nonneg (by have : 0 ≤ (h:ℝ)*(1+s) := mul_nonneg (by linarith) (by linarith)
                                          linarith) hs
    simp only [Axis.coord]
    refine met_inner (by linarith) hs hκ.le sq (abs_le.mpr ?_)
    rcases hside with one | one <;> subst one <;> push_cast <;> constructor <;> linarith

#print axioms gap_low
#print axioms Axis.met

end SqPack.O1.Tangent
