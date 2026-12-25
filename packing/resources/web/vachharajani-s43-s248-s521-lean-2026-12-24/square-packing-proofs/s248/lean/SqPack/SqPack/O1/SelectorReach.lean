import SqPack.O1.TanReach
import SqPack.O1.Selector

/-!
# The reach of a shifted row: four sides

`TanChord` measures how far a line runs inside a tile: two sides (`Adm`).  A shifted row (`row`, `column` of `Selector`) has four.  All lengths are in ticks (`P` ticks a side,
`2 h = P`), `σ = tan (angle)` with `0 ≤ σ ≤ 1`, `κ = √(1 + σ²)`, `e` = the shift, `o` = how far the centre stands above the row.

* `Reach`, `reach_row`, `reach_column` : between two reaches the tile claims every element of the row (of the column);
* `inv_root_low` : `1 / κ ≥ c (3 - c² κ²) / 2`, the fifth inequality; `side_of`, `diag_of`, `flat_of`, `steep_of` : the four lower bounds that the second exact program uses;
* `steep_free` : where the steep side need not be asked;
* `met_inner`, `met_outer` : where the row is met at all;
* `chord_side`, `chord_diag`, `bi_near` : the two new sides lie above their chords, so that eight corners of a box are enough (`Tri.least`).

The page is `work/opus/r39/ROWREACH.md`, sections 1 to 5.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-! ### What a tile claims -/

/-- `r` ticks from the foot of the centre the tile still claims the row: the flat side, the steep side, the shadow on the axis, the shadow on the diagonal. -/
structure Reach (h κ σ o e r : ℝ) : Prop where
  flat : r ≤ h*κ + (o-e)*σ
  steep : (r-e)*σ ≤ h*κ - o
  side : r*κ ≤ h*(1+σ)
  diag : (r+|o-e|)*κ ≤ 2*h

theorem onRow_of_reach {C S κ σ h P o e r r' U : ℝ} (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (pos : 0 < C) (hc : κ*C = 1) (hs : S = σ*C)
    (met : |o| * κ ≤ h*(1+σ)) (right : Reach h κ σ o e r) (left : Reach h κ σ (-o) (-e) r') (low : -r' ≤ U) (high : U ≤ r) :
    OnRow C S (e/P) (U/P) (o/P) := by
  have hκ : 0 ≤ κ := by
    by_contra neg
    have := mul_neg_of_neg_of_pos (not_le.mp neg) pos
    linarith
  have pull : ∀ {x y : ℝ}, x*κ ≤ y → x ≤ y*C := by
    intro x y le
    have one := mul_le_mul_of_nonneg_right le pos.le
    rwa [mul_assoc, hc, mul_one] at one
  have push : ∀ {x y : ℝ}, x ≤ y*κ → x*C ≤ y := by
    intro x y le
    have one := mul_le_mul_of_nonneg_right le pos.le
    rwa [mul_assoc, hc, mul_one] at one
  have wide : (C+S)/2*P = h*(1+σ)*C := by rw [hs, ← half]; ring
  have turn : |-o - -e| = |o-e| := by rw [show -o - -e = -(o-e) by ring, abs_neg]
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · rw [abs_div, abs_of_pos hP, div_le_iff₀ hP, wide]
    have one := pull right.side
    have two := pull left.side
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [abs_div, abs_of_pos hP, div_le_iff₀ hP, wide]
    exact pull met
  · rw [← sub_div, abs_div, abs_div, abs_of_pos hP, ← add_div, div_le_iff₀ hP]
    have one := pull right.diag
    have two := pull left.diag
    rw [turn] at two
    have full : C*P = 2*h*C := by rw [half]; ring
    rw [full]
    have three : |U| ≤ 2*h*C - |o-e| := abs_le.mpr ⟨by linarith, by linarith⟩
    linarith
  · rw [show U/P*C - (o/P-e/P)*S = (U-(o-e)*σ)*C/P by rw [hs]; ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, show (1:ℝ)/2*P = h by linarith]
    have one := push (x := U-(o-e)*σ) (y := h) (by linarith [right.flat])
    have two := push (x := -(U-(o-e)*σ)) (y := h) (by linarith [left.flat, show (-o - -e)*σ = -((o-e)*σ) by ring])
    exact abs_le.mpr ⟨by linarith, one⟩
  · rw [show (U/P-e/P)*S + o/P*C = ((U-e)*σ+o)*C/P by rw [hs]; ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, show (1:ℝ)/2*P = h by linarith]
    have more := mul_le_mul_of_nonneg_right (sub_le_sub_right high e) hσ
    have less := mul_le_mul_of_nonneg_right (sub_le_sub_right (show -U ≤ r' by linarith) (-e)) hσ
    have one := push (x := (U-e)*σ+o) (y := h) (by linarith [right.steep])
    have two := push (x := -((U-e)*σ+o)) (y := h) (by linarith [left.steep, show (-U - -e)*σ = -((U-e)*σ) by ring])
    exact abs_le.mpr ⟨by linarith, one⟩

section tiles

variable {tile : USq} {σ κ P h X Y : ℝ}

/-- **The elements of a shifted row between two reaches are claimed.** -/
theorem reach_row (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {m e r r' z : ℝ}
    (met : |Y-m| * κ ≤ h*(1+σ)) (right : Reach h κ σ (Y-m) e r) (left : Reach h κ σ (m-Y) (-e) r') (low : X - r' ≤ z) (high : z ≤ X + r) :
    Claims tile (row (m/P) (e/P) (z/P)) := by
  have zero : 0 ≤ Real.sin tile.angle := by rw [hs]; exact mul_nonneg hσ pos.le
  have less : Real.sin tile.angle ≤ Real.cos tile.angle := by
    rw [hs]
    have one := mul_le_mul_of_nonneg_right hσ1 pos.le
    linarith
  refine claims_row zero less ?_
  have on := onRow_of_reach (U := z-X) hP half hσ pos hc hs met right (by rwa [neg_sub]) (by linarith) (by linarith)
  have first : z/P - tile.x = (z-X)/P := by rw [hX, sub_div, mul_div_cancel_left₀ _ hP.ne']
  have second : tile.y - m/P = (Y-m)/P := by rw [hY, sub_div, mul_div_cancel_left₀ _ hP.ne']
  rw [first, second]
  exact on

/-- **The elements of a shifted column between two reaches are claimed**; here the first reach goes down. -/
theorem reach_column (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {n e r r' z : ℝ}
    (met : |X-n| * κ ≤ h*(1+σ)) (down : Reach h κ σ (X-n) e r) (up : Reach h κ σ (n-X) (-e) r') (low : Y - r ≤ z) (high : z ≤ Y + r') :
    Claims tile (column (n/P) (e/P) (z/P)) := by
  have zero : 0 ≤ Real.sin tile.angle := by rw [hs]; exact mul_nonneg hσ pos.le
  have less : Real.sin tile.angle ≤ Real.cos tile.angle := by
    rw [hs]
    have one := mul_le_mul_of_nonneg_right hσ1 pos.le
    linarith
  refine claims_column zero less ?_
  have on := onRow_of_reach (U := Y-z) hP half hσ pos hc hs met down (by rwa [neg_sub]) (by linarith) (by linarith)
  have first : tile.y - z/P = (Y-z)/P := by rw [hY, sub_div, mul_div_cancel_left₀ _ hP.ne']
  have second : tile.x - n/P = (X-n)/P := by rw [hX, sub_div, mul_div_cancel_left₀ _ hP.ne']
  rw [first, second]
  exact on

end tiles

/-! ### Lower bounds of the four sides -/

section bounds

variable {h κ σ c C S o e r : ℝ}

/-- The fifth inequality: `1 / κ ≥ c (3 - c² κ²) / 2` for every `c ≥ 0`. -/
theorem inv_root_low (hκ : 0 ≤ κ) (hc : 0 ≤ c) : c*(3-c^2*κ^2)/2*κ ≤ 1 := by
  have good : 0 ≤ (1-c*κ)^2*(2+c*κ) := mul_nonneg (sq_nonneg _) (by linarith [mul_nonneg hc hκ])
  linarith [show (1-c*κ)^2*(2+c*κ) = 2 - 2*(c*(3-c^2*κ^2)/2*κ) by ring]

theorem side_of (hh : 0 ≤ h) (hσ : 0 ≤ σ) (hκ : 0 ≤ κ) (hc : 0 ≤ c) (sq : κ^2 = 1+σ^2) (low : r ≤ h*(1+σ)*(c*(3-c^2*(1+σ^2))/2)) : r*κ ≤ h*(1+σ) := by
  have one := mul_le_mul_of_nonneg_right low hκ
  have two := mul_le_mul_of_nonneg_left (inv_root_low hκ hc) (mul_nonneg hh (show 0 ≤ 1+σ by linarith))
  rw [sq] at two
  linarith [show h*(1+σ)*(c*(3-c^2*(1+σ^2))/2*κ) = h*(1+σ)*(c*(3-c^2*(1+σ^2))/2)*κ by ring]

theorem diag_of (hh : 0 ≤ h) (hκ : 0 ≤ κ) (hc : 0 ≤ c) (sq : κ^2 = 1+σ^2) (low : r ≤ h*(c*(3-c^2*(1+σ^2))) - |o-e|) : (r+|o-e|)*κ ≤ 2*h := by
  have one := mul_le_mul_of_nonneg_right (show r+|o-e| ≤ h*(c*(3-c^2*(1+σ^2))) by linarith) hκ
  have two := mul_le_mul_of_nonneg_left (inv_root_low hκ hc) hh
  rw [sq] at two
  linarith [show h*(c*(3-c^2*(1+σ^2))/2*κ)*2 = h*(c*(3-c^2*(1+σ^2)))*κ by ring]

theorem flat_of (hh : 0 ≤ h) (tan : C + S*σ ≤ κ) (low : r ≤ h*C + (h*S+(o-e))*σ) : r ≤ h*κ + (o-e)*σ := by
  have big := mul_le_mul_of_nonneg_left tan hh
  linarith

theorem steep_of (hh : 0 ≤ h) (pos : 0 < σ) (tan : C + S*σ ≤ κ) (low : r ≤ h*S + (h*C-o)/σ + e) : (r-e)*σ ≤ h*κ - o := by
  have big := mul_le_mul_of_nonneg_left tan hh
  have one := mul_le_mul_of_nonneg_right (show r-e ≤ h*S + (h*C-o)/σ by linarith) pos.le
  rw [add_mul, div_mul_cancel₀ _ pos.ne'] at one
  linarith

/-- Where the steep side need not be asked. -/
theorem steep_free (hh : 0 ≤ h) (hσ : 0 ≤ σ) (big : 1 ≤ κ) (side : r*κ ≤ h*(1+σ)) (room : (h*(1+σ)-e)*σ ≤ h*κ - o) : (r-e)*σ ≤ h*κ - o := by
  have wide : 0 ≤ h*(1+σ) := mul_nonneg hh (by linarith)
  have less : r ≤ h*(1+σ) := by
    rcases le_total 0 r with plus | minus
    · have one := mul_le_mul_of_nonneg_left big plus
      linarith
    · linarith
  exact (mul_le_mul_of_nonneg_right (sub_le_sub_right less e) hσ).trans room

/-- The four lower bounds together (`σ > 0`). -/
theorem reach_of (hh : 0 ≤ h) (pos : 0 < σ) (hκ : 0 ≤ κ) (hc : 0 ≤ c) (sq : κ^2 = 1+σ^2) (tan : C + S*σ ≤ κ) (one : r ≤ h*C + (h*S+(o-e))*σ)
    (two : r ≤ h*S + (h*C-o)/σ + e) (three : r ≤ h*(1+σ)*(c*(3-c^2*(1+σ^2))/2)) (four : r ≤ h*(c*(3-c^2*(1+σ^2))) - |o-e|) : Reach h κ σ o e r :=
  ⟨flat_of hh tan one, steep_of hh pos tan two, side_of hh pos.le hκ hc sq three, diag_of hh hκ hc sq four⟩

/-! ### Where the row is met at all -/

theorem met_inner (hh : 0 ≤ h) (hσ : 0 ≤ σ) (hκ : 0 ≤ κ) (sq : κ^2 = 1+σ^2) (small : |o| ≤ h) : |o| * κ ≤ h*(1+σ) := by
  have root : κ ≤ 1+σ := le_of_squares (by linarith) (by rw [sq]; linarith [show (1+σ)^2 = 1+σ^2+2*σ by ring])
  exact (mul_le_mul_of_nonneg_right small hκ).trans (mul_le_mul_of_nonneg_left root hh)

/-- The outermost row of a tile that is almost upright: the offset is `h + σ ψ`. -/
theorem met_outer (hh : 0 ≤ h) (hσ : 0 ≤ σ) (hκ : 0 ≤ κ) (sq : κ^2 = 1+σ^2) {ψ : ℝ} (plus : 0 ≤ h+σ*ψ) (cut : ψ ≤ h*(1-σ/2-σ^2/2)) : |h+σ*ψ| * κ ≤ h*(1+σ) := by
  rw [abs_of_nonneg plus]
  have one := mul_le_mul_of_nonneg_left (root_high sq) plus
  have two := mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left cut hσ) (show 0 ≤ 1+σ^2/2 by positivity)
  have rest : 0 ≤ h*(1+σ)*(σ^4/4) := by positivity
  linarith [show (h+σ*ψ)*(1+σ^2/2) = h*(1+σ^2/2) + σ*ψ*(1+σ^2/2) by ring,
    show h*(1+σ^2/2) + σ*(h*(1-σ/2-σ^2/2))*(1+σ^2/2) = h*(1+σ) - h*(1+σ)*(σ^4/4) by ring]

end bounds

/-! ### The new sides lie above their chords -/

section chords

variable {a b : ℝ}

theorem chord_cube {ψ : ℝ} (neg : ψ ≤ 0) (pos : 0 ≤ a) (order : a ≤ b) : Chord (fun s => ψ*s^3) a b := by
  intro t low high
  have rest : 0 ≤ 1-t := by linarith
  have pb : 0 ≤ b := pos.trans order
  have extra : 0 ≤ t*(1-t)*(a-b)^2*((2-t)*a+(1+t)*b) :=
    mul_nonneg (by positivity) (add_nonneg (mul_nonneg (by linarith) pos) (mul_nonneg (by linarith) pb))
  show (1-t) * (ψ*a^3) + t * (ψ*b^3) ≤ ψ*((1-t)*a + t*b)^3
  linarith [mul_nonneg (neg_nonneg.mpr neg) extra,
    show (1-t) * (ψ*a^3) + t * (ψ*b^3) = ψ*((1-t)*a + t*b)^3 + ψ*(t*(1-t)*(a-b)^2*((2-t)*a+(1+t)*b)) by ring]

/-- The shadow on the axis. -/
theorem chord_side {h c : ℝ} (hh : 0 ≤ h) (hc : 0 ≤ c) (pos : 0 ≤ a) (order : a ≤ b) : Chord (fun s => h*(1+s)*(c*(3-c^2*(1+s^2))/2)) a b := by
  have neg : -(h*c^3/2) ≤ 0 := by have : 0 ≤ h*c^3/2 := by positivity
                                  linarith
  have sum := ((Chord.affine (f := fun s => h*c*(3-c^2)/2 + h*c*(3-c^2)/2*s) (h*c*(3-c^2)/2) (h*c*(3-c^2)/2) (fun _ => rfl) a b).add (chord_sq (a := a) (b := b) neg)).add
    (chord_cube neg pos order)
  have same : (fun s : ℝ => h*c*(3-c^2)/2 + h*c*(3-c^2)/2*s + -(h*c^3/2)*s^2 + -(h*c^3/2)*s^3) = fun s => h*(1+s)*(c*(3-c^2*(1+s^2))/2) := by
    funext s; ring
  rw [← same]
  exact sum

/-- The shadow on the diagonal, for a centre on the row. -/
theorem chord_diag {h c : ℝ} (hh : 0 ≤ h) (hc : 0 ≤ c) : Chord (fun s => h*(c*(3-c^2*(1+s^2)))) a b := by
  have neg : -(h*c^3) ≤ 0 := by have : 0 ≤ h*c^3 := by positivity
                                linarith
  have sum := (Chord.affine (f := fun _ => h*c*(3-c^2)) (h*c*(3-c^2)) 0 (fun _ => by ring) a b).add (chord_sq (a := a) (b := b) neg)
  have same : (fun s : ℝ => h*c*(3-c^2) + -(h*c^3)*s^2) = fun s => h*(c*(3-c^2*(1+s^2))) := by
    funext s; ring
  rw [← same]
  exact sum

theorem neg_abs_min (x : ℝ) : -|x| = Min.min x (-x) := by
  rcases le_total 0 x with plus | minus
  · rw [abs_of_nonneg plus, min_eq_right (by linarith)]
  · rw [abs_of_nonpos minus, min_eq_left (by linarith), neg_neg]

/-- How far the centre is from the row, with the sign that counts. -/
theorem bi_near {f : ℝ → ℝ → ℝ} (hf : Bi a b f) (hg : Bi a b (fun s v => -f s v)) : Bi a b (fun s v => -|f s v|) := by
  have both := hf.min hg
  have same : (fun s v => Min.min (f s v) (-f s v)) = fun s v => -|f s v| := by
    funext s v; rw [neg_abs_min]
  rwa [same] at both

/-- A function of the turn alone. -/
theorem Bi.ofTurn {g : ℝ → ℝ} (hg : Chord g a b) : Bi a b (fun s _ => g s) :=
  ⟨fun _ => hg, fun s c d => Chord.affine (g s) 0 (fun _ => by ring) c d⟩

/-- **The fourth side of a row, for every kind of coordinate**: `f` is the offset less the shift. -/
theorem bi_diag {h c : ℝ} (hh : 0 ≤ h) (hc : 0 ≤ c) {f : ℝ → ℝ → ℝ} (hf : Bi a b f) (hg : Bi a b (fun s v => -f s v)) :
    Bi a b (fun s v => h*(c*(3-c^2*(1+s^2))) - |f s v|) := by
  have sum := (Bi.ofTurn (chord_diag (a := a) (b := b) hh hc)).add (bi_near hf hg)
  have same : (fun s v : ℝ => h*(c*(3-c^2*(1+s^2))) + -|f s v|) = fun s v => h*(c*(3-c^2*(1+s^2))) - |f s v| := by
    funext s v; ring
  rwa [same] at sum

end chords

#print axioms reach_row
#print axioms reach_column
#print axioms reach_of
#print axioms steep_free
#print axioms met_outer
#print axioms chord_side
#print axioms bi_diag

end SqPack.O1.Tangent
