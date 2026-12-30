import SqPack.O1.RectDeficit

/-!
# Boxes of unit squares, turned by `0` to `45` degrees: the bound without error terms

The turn is measured by `σ = tan (angle)`, `0 ≤ σ ≤ 1`; lengths are counted in ticks (`P` ticks a side, `h = P / 2`), and `κ = 1 / cos = √(1 + σ²)`.
A line at the offset `o` from the centre runs inside the square from the foot of the centre up to the reach `min (h κ + o σ) ((h κ - o) / σ)`.

* `Chord`, `Bi`, `Tri` : a function that lies above its chords in each variable is at least the least of its values at the corners of a box (`Tri.least`);
* `tangent_le`, `root_low`, `inv_low` : the three inequalities from which every lower bound of a reach comes;
* `Adm` : an admissible reach; `adm_col`, `adm_row` : the points up to it are in the square; `adm_plain`, `adm_whole`, `adm_outer` : the bounds that the checker uses
  are admissible.

The page is `work/opus/r28/TANGENT.md`.
-/

set_option linter.style.longLine false

namespace SqPack.O1.Tangent

/-! ### Functions above their chords -/

/-- Between `a` and `b` the function lies above the line through its two end values. -/
def Chord (f : ℝ → ℝ) (a b : ℝ) : Prop := ∀ t : ℝ, 0 ≤ t → t ≤ 1 → (1-t) * f a + t * f b ≤ f ((1-t)*a + t*b)

theorem Chord.affine {f : ℝ → ℝ} (p q : ℝ) (same : ∀ x, f x = p + q*x) (a b : ℝ) : Chord f a b := by
  intro t _ _
  rw [same, same, same]
  exact le_of_eq (by ring)

theorem Chord.add {f g : ℝ → ℝ} {a b : ℝ} (hf : Chord f a b) (hg : Chord g a b) : Chord (fun x => f x + g x) a b := by
  intro t low high
  have one := hf t low high
  have two := hg t low high
  show (1-t) * (f a + g a) + t * (f b + g b) ≤ f ((1-t)*a + t*b) + g ((1-t)*a + t*b)
  linarith

theorem Chord.min {f g : ℝ → ℝ} {a b : ℝ} (hf : Chord f a b) (hg : Chord g a b) : Chord (fun x => Min.min (f x) (g x)) a b := by
  intro t low high
  have one := hf t low high
  have two := hg t low high
  have rest : 0 ≤ 1-t := by linarith
  show (1-t) * Min.min (f a) (g a) + t * Min.min (f b) (g b) ≤ Min.min (f ((1-t)*a + t*b)) (g ((1-t)*a + t*b))
  refine le_min ?_ ?_
  · exact (add_le_add (mul_le_mul_of_nonneg_left (min_le_left _ _) rest) (mul_le_mul_of_nonneg_left (min_le_left _ _) low)).trans one
  · exact (add_le_add (mul_le_mul_of_nonneg_left (min_le_right _ _) rest) (mul_le_mul_of_nonneg_left (min_le_right _ _) low)).trans two

theorem Chord.mul {f : ℝ → ℝ} {a b c : ℝ} (pos : 0 ≤ c) (hf : Chord f a b) : Chord (fun x => c * f x) a b := by
  intro t low high
  have one := mul_le_mul_of_nonneg_left (hf t low high) pos
  show (1-t) * (c * f a) + t * (c * f b) ≤ c * f ((1-t)*a + t*b)
  have split : c * ((1-t) * f a + t * f b) = (1-t) * (c * f a) + t * (c * f b) := by ring
  rw [← split]
  exact one

theorem Chord.sum {ι : Type*} (s : Finset ι) {f : ι → ℝ → ℝ} {a b : ℝ} (hf : ∀ i ∈ s, Chord (f i) a b) : Chord (fun x => ∑ i ∈ s, f i x) a b := by
  intro t low high
  show (1-t) * ∑ i ∈ s, f i a + t * ∑ i ∈ s, f i b ≤ ∑ i ∈ s, f i ((1-t)*a + t*b)
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  exact Finset.sum_le_sum fun i mem => hf i mem t low high

theorem Chord.least {f : ℝ → ℝ} {a b x L : ℝ} (hf : Chord f a b) (low : a ≤ x) (high : x ≤ b) (first : L ≤ f a) (last : L ≤ f b) : L ≤ f x := by
  rcases low.eq_or_lt with same | more
  · rw [← same]; exact first
  have pos : 0 < b - a := by linarith
  obtain ⟨t, t0, t1, place⟩ : ∃ t : ℝ, 0 ≤ t ∧ t ≤ 1 ∧ (1-t)*a + t*b = x := by
    refine ⟨(x-a)/(b-a), div_nonneg (by linarith) pos.le, (div_le_one pos).mpr (by linarith), ?_⟩
    have cancel : (x-a)/(b-a)*(b-a) = x-a := div_mul_cancel₀ _ pos.ne'
    linear_combination cancel
  have main := hf t t0 t1
  rw [place] at main
  have one := mul_le_mul_of_nonneg_left first (sub_nonneg.mpr t1)
  have two := mul_le_mul_of_nonneg_left last t0
  linarith

/-- Above its chords in the turn (between `a` and `b`) and in one coordinate (everywhere). -/
structure Bi (a b : ℝ) (f : ℝ → ℝ → ℝ) : Prop where
  turn : ∀ v, Chord (fun s => f s v) a b
  place : ∀ s c d, Chord (fun v => f s v) c d

/-- Above its chords in the turn (between `a` and `b`) and in both coordinates (everywhere). -/
structure Tri (a b : ℝ) (F : ℝ → ℝ → ℝ → ℝ) : Prop where
  turn : ∀ x y, Chord (fun s => F s x y) a b
  west : ∀ s y c d, Chord (fun x => F s x y) c d
  south : ∀ s x c d, Chord (fun y => F s x y) c d

variable {a b : ℝ}

theorem Bi.affine {f : ℝ → ℝ → ℝ} (p q r u : ℝ) (same : ∀ s v, f s v = p + q*s + r*v + u*s*v) : Bi a b f :=
  ⟨fun v => Chord.affine (p + r*v) (q + u*v) (fun s => by rw [same]; ring) a b, fun s c d => Chord.affine (p + q*s) (r + u*s) (fun v => by rw [same]; ring) c d⟩

theorem Bi.add {f g : ℝ → ℝ → ℝ} (hf : Bi a b f) (hg : Bi a b g) : Bi a b (fun s v => f s v + g s v) :=
  ⟨fun v => (hf.turn v).add (hg.turn v), fun s c d => (hf.place s c d).add (hg.place s c d)⟩

theorem Bi.min {f g : ℝ → ℝ → ℝ} (hf : Bi a b f) (hg : Bi a b g) : Bi a b (fun s v => Min.min (f s v) (g s v)) :=
  ⟨fun v => (hf.turn v).min (hg.turn v), fun s c d => (hf.place s c d).min (hg.place s c d)⟩

theorem Bi.inX {f : ℝ → ℝ → ℝ} (hf : Bi a b f) : Tri a b (fun s x _ => f s x) :=
  ⟨fun x _ => hf.turn x, fun s _ c d => hf.place s c d, fun s x c d => Chord.affine (f s x) 0 (fun _ => by ring) c d⟩

theorem Bi.inY {f : ℝ → ℝ → ℝ} (hf : Bi a b f) : Tri a b (fun s _ y => f s y) :=
  ⟨fun _ y => hf.turn y, fun s y c d => Chord.affine (f s y) 0 (fun _ => by ring) c d, fun s _ c d => hf.place s c d⟩

theorem Tri.const (c : ℝ) : Tri a b (fun _ _ _ => c) :=
  ⟨fun _ _ => Chord.affine c 0 (fun _ => by ring) a b, fun _ _ c' d => Chord.affine c 0 (fun _ => by ring) c' d, fun _ _ c' d => Chord.affine c 0 (fun _ => by ring) c' d⟩

theorem Tri.add {F G : ℝ → ℝ → ℝ → ℝ} (hf : Tri a b F) (hg : Tri a b G) : Tri a b (fun s x y => F s x y + G s x y) :=
  ⟨fun x y => (hf.turn x y).add (hg.turn x y), fun s y c d => (hf.west s y c d).add (hg.west s y c d), fun s x c d => (hf.south s x c d).add (hg.south s x c d)⟩

theorem Tri.min {F G : ℝ → ℝ → ℝ → ℝ} (hf : Tri a b F) (hg : Tri a b G) : Tri a b (fun s x y => Min.min (F s x y) (G s x y)) :=
  ⟨fun x y => (hf.turn x y).min (hg.turn x y), fun s y c d => (hf.west s y c d).min (hg.west s y c d), fun s x c d => (hf.south s x c d).min (hg.south s x c d)⟩

theorem Tri.mul {F : ℝ → ℝ → ℝ → ℝ} {c : ℝ} (pos : 0 ≤ c) (hf : Tri a b F) : Tri a b (fun s x y => c * F s x y) :=
  ⟨fun x y => (hf.turn x y).mul pos, fun s y c' d => (hf.west s y c' d).mul pos, fun s x c' d => (hf.south s x c' d).mul pos⟩

theorem Tri.sum {ι : Type*} (S : Finset ι) {F : ι → ℝ → ℝ → ℝ → ℝ} (hf : ∀ i ∈ S, Tri a b (F i)) : Tri a b (fun s x y => ∑ i ∈ S, F i s x y) :=
  ⟨fun x y => Chord.sum S fun i mem => (hf i mem).turn x y, fun s y c d => Chord.sum S fun i mem => (hf i mem).west s y c d,
    fun s x c d => Chord.sum S fun i mem => (hf i mem).south s x c d⟩

/-- **Eight corners are enough.** -/
theorem Tri.least {F : ℝ → ℝ → ℝ → ℝ} (tri : Tri a b F) {s x y x0 x1 y0 y1 L : ℝ} (hs : a ≤ s ∧ s ≤ b) (hx : x0 ≤ x ∧ x ≤ x1) (hy : y0 ≤ y ∧ y ≤ y1)
    (corner : ∀ s', s' = a ∨ s' = b → ∀ x', x' = x0 ∨ x' = x1 → ∀ y', y' = y0 ∨ y' = y1 → L ≤ F s' x' y') : L ≤ F s x y := by
  have one : ∀ s', s' = a ∨ s' = b → ∀ x', x' = x0 ∨ x' = x1 → L ≤ F s' x' y := fun s' hs' x' hx' =>
    (tri.south s' x' y0 y1).least hy.1 hy.2 (corner s' hs' x' hx' y0 (Or.inl rfl)) (corner s' hs' x' hx' y1 (Or.inr rfl))
  have two : ∀ s', s' = a ∨ s' = b → L ≤ F s' x y := fun s' hs' =>
    (tri.west s' y x0 x1).least hx.1 hx.2 (one s' hs' x0 (Or.inl rfl)) (one s' hs' x1 (Or.inr rfl))
  exact (tri.turn x y).least hs.1 hs.2 (two a (Or.inl rfl)) (two b (Or.inr rfl))

/-! ### Three inequalities -/

theorem le_of_squares {x y : ℝ} (pos : 0 ≤ y) (sq : x^2 ≤ y^2) : x ≤ y := by
  by_contra more
  have less : y < x := not_le.mp more
  nlinarith

/-- Cauchy and Schwarz: a line below `√(1 + σ²)` for every point `(C, S)` of the unit disc. -/
theorem tangent_le {κ σ C S : ℝ} (pos : 0 ≤ κ) (sq : κ^2 = 1+σ^2) (disc : C^2+S^2 ≤ 1) : C + S*σ ≤ κ := by
  refine le_of_squares pos ?_
  have room := mul_le_mul_of_nonneg_right disc (show 0 ≤ 1+σ^2 by positivity)
  have rest := sq_nonneg (C*σ - S)
  rw [sq]
  linarith [show (C+S*σ)^2 = (C^2+S^2)*(1+σ^2) - (C*σ-S)^2 by ring]

theorem root_low {κ σ lam : ℝ} (pos : 0 ≤ κ) (sq : κ^2 = 1+σ^2) (room : 2*lam + lam^2*σ^2 ≤ 1) : 1 + lam*σ^2 ≤ κ := by
  refine le_of_squares pos ?_
  have less := mul_le_mul_of_nonneg_left room (sq_nonneg σ)
  rw [sq]
  linarith [show (1+lam*σ^2)^2 = 1 + σ^2*(2*lam + lam^2*σ^2) by ring]

theorem root_high {κ σ : ℝ} (sq : κ^2 = 1+σ^2) : κ ≤ 1 + σ^2/2 := by
  refine le_of_squares (by positivity) ?_
  rw [sq]
  linarith [sq_nonneg (σ^2/2), show (1+σ^2/2)^2 = 1 + σ^2 + (σ^2/2)^2 by ring]

theorem inv_low {σ : ℝ} (pos : 0 < σ) (ρ : ℝ) : 2*ρ - ρ^2*σ ≤ 1/σ := by
  rw [le_div_iff₀ pos]
  linarith [sq_nonneg (1-ρ*σ), show (1-ρ*σ)^2 = 1 - (2*ρ - ρ^2*σ)*σ by ring]

/-! ### The reach of a line inside the square -/

/-- `r` ticks from the foot of the centre the line at the offset `o` is still inside: the flat and the steep side. -/
def Adm (h κ σ o r : ℝ) : Prop := r ≤ h*κ + o*σ ∧ r*σ ≤ h*κ - o

section tiles

variable {tile : USq} {σ κ P h X Y : ℝ}

theorem inside_of_frame (hP : 0 < P) (half : 2*h = P) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1) {p : Plane} {U V : ℝ}
    (eu : P * tile.u p = U * Real.cos tile.angle) (ev : P * tile.v p = V * Real.cos tile.angle) (hU : -(h*κ) ≤ U ∧ U ≤ h*κ) (hV : -(h*κ) ≤ V ∧ V ≤ h*κ) :
    p ∈ tile.closedSet := by
  have pull : ∀ {w W : ℝ}, P*w = W * Real.cos tile.angle → -(h*κ) ≤ W ∧ W ≤ h*κ → |w| ≤ 1/2 := by
    intro w W e range
    have one := mul_le_mul_of_nonneg_right range.1 pos.le
    have two := mul_le_mul_of_nonneg_right range.2 pos.le
    have unit : h*κ*Real.cos tile.angle = h := by rw [mul_assoc, hc, mul_one]
    have low : P * (-(1/2)) ≤ P * w := by rw [e]; linarith
    have high : P * w ≤ P * (1/2) := by rw [e]; linarith
    exact abs_le.mpr ⟨le_of_mul_le_mul_left low hP, le_of_mul_le_mul_left high hP⟩
  exact USq.mem_closedSet.mpr ⟨pull eu hU, pull ev hV⟩

/-- The points of a vertical line between two admissible reaches are in the square. -/
theorem adm_col (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {n r r' z : ℝ}
    (up : Adm h κ σ (n-X) r) (dn : Adm h κ σ (X-n) r') (low : Y - r' ≤ z) (high : z ≤ Y + r) : (![n/P, z/P] : Plane) ∈ tile.closedSet := by
  have e1 : P*(n/P) = n := mul_div_cancel₀ n hP.ne'
  have e2 : P*(z/P) = z := mul_div_cancel₀ z hP.ne'
  have eu : P * tile.u ![n/P, z/P] = ((n-X) + (z-Y)*σ) * Real.cos tile.angle := by
    show P * ((n/P - tile.x) * Real.cos tile.angle + (z/P - tile.y) * Real.sin tile.angle) = _
    rw [hs, hX, hY]
    linear_combination Real.cos tile.angle * e1 + σ * Real.cos tile.angle * e2
  have ev : P * tile.v ![n/P, z/P] = ((z-Y) - (n-X)*σ) * Real.cos tile.angle := by
    show P * (-(n/P - tile.x) * Real.sin tile.angle + (z/P - tile.y) * Real.cos tile.angle) = _
    rw [hs, hX, hY]
    linear_combination (-(σ * Real.cos tile.angle)) * e1 + Real.cos tile.angle * e2
  have step1 := mul_le_mul_of_nonneg_right (show z - Y ≤ r by linarith) hσ
  have step2 := mul_le_mul_of_nonneg_right (show -r' ≤ z - Y by linarith) hσ
  obtain ⟨u1, u2⟩ := up
  obtain ⟨d1, d2⟩ := dn
  exact inside_of_frame hP half pos hc eu ev ⟨by linarith, by linarith⟩ ⟨by linarith, by linarith⟩

/-- The points of a horizontal line between two admissible reaches are in the square. -/
theorem adm_row (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {m r r' z : ℝ}
    (right : Adm h κ σ (Y-m) r) (left : Adm h κ σ (m-Y) r') (low : X - r' ≤ z) (high : z ≤ X + r) : (![z/P, m/P] : Plane) ∈ tile.closedSet := by
  have e1 : P*(z/P) = z := mul_div_cancel₀ z hP.ne'
  have e2 : P*(m/P) = m := mul_div_cancel₀ m hP.ne'
  have eu : P * tile.u ![z/P, m/P] = ((z-X) + (m-Y)*σ) * Real.cos tile.angle := by
    show P * ((z/P - tile.x) * Real.cos tile.angle + (m/P - tile.y) * Real.sin tile.angle) = _
    rw [hs, hX, hY]
    linear_combination Real.cos tile.angle * e1 + σ * Real.cos tile.angle * e2
  have ev : P * tile.v ![z/P, m/P] = ((m-Y) - (z-X)*σ) * Real.cos tile.angle := by
    show P * (-(z/P - tile.x) * Real.sin tile.angle + (m/P - tile.y) * Real.cos tile.angle) = _
    rw [hs, hX, hY]
    linear_combination (-(σ * Real.cos tile.angle)) * e1 + Real.cos tile.angle * e2
  have step1 := mul_le_mul_of_nonneg_right (show z - X ≤ r by linarith) hσ
  have step2 := mul_le_mul_of_nonneg_right (show -r' ≤ z - X by linarith) hσ
  obtain ⟨u1, u2⟩ := right
  obtain ⟨d1, d2⟩ := left
  exact inside_of_frame hP half pos hc eu ev ⟨by linarith, by linarith⟩ ⟨by linarith, by linarith⟩

end tiles

/-! ### The lower bounds of the checker are admissible -/

section reach

variable {h κ σ C S : ℝ}

/-- Both sides asked, `σ > 0`. -/
theorem adm_plain (hh : 0 ≤ h) (pos : 0 < σ) (tan : C + S*σ ≤ κ) {o r : ℝ} (one : r ≤ h*C + (h*S+o)*σ) (two : r ≤ h*S + (h*C-o)/σ) : Adm h κ σ o r := by
  have big := mul_le_mul_of_nonneg_left tan hh
  refine ⟨by linarith, ?_⟩
  have three := mul_le_mul_of_nonneg_right two pos.le
  have cancel : (h*C-o)/σ*σ = h*C-o := div_mul_cancel₀ _ pos.ne'
  rw [add_mul, cancel] at three
  linarith

/-- A line that no steep side cuts: only the flat side is asked. -/
theorem adm_whole (hh : 0 ≤ h) (hσ : 0 ≤ σ) (one' : σ ≤ 1) (hκ : 0 < κ) (sq : κ^2 = 1+σ^2) (tan : C + S*σ ≤ κ) {o r : ℝ} (one : r ≤ h*C + (h*S+o)*σ)
    (small : o ≤ h*(1-σ-σ^2/2)) : Adm h κ σ o r := by
  have big := mul_le_mul_of_nonneg_left tan hh
  have first : r ≤ h*κ + o*σ := by linarith
  refine ⟨first, ?_⟩
  have near : o*κ ≤ h*(1-σ) := by
    rcases le_total 0 o with plus | minus
    · have a := mul_le_mul_of_nonneg_left (root_high sq) plus
      have b := mul_le_mul_of_nonneg_right small (show 0 ≤ 1+σ^2/2 by positivity)
      have c : 0 ≤ h*(σ^3/2+σ^4/4) := by positivity
      linarith [show h*(1-σ-σ^2/2)*(1+σ^2/2) = h*(1-σ) - h*(σ^3/2+σ^4/4) by ring]
    · have a := mul_nonneg (neg_nonneg.mpr minus) hκ.le
      have b := mul_nonneg hh (sub_nonneg.mpr one')
      linarith
  have a := mul_le_mul_of_nonneg_right first hσ
  have b := mul_le_mul_of_nonneg_right near hκ.le
  have c : o*κ*κ = o*(1+σ^2) := by rw [← sq]; ring
  linarith

/-- The outermost line of a square that is almost upright: the offset is `h + σ ψ`. -/
theorem adm_outer (hh : 0 ≤ h) (hσ : 0 ≤ σ) (tan : C + S*σ ≤ κ) {lam ψ r : ℝ} (root : 1 + lam*σ^2 ≤ κ) (one : r ≤ h*C + (h*S+h)*σ + ψ*σ^2)
    (two : r ≤ h*lam*σ - ψ) : Adm h κ σ (h+σ*ψ) r := by
  have big := mul_le_mul_of_nonneg_left tan hh
  have more := mul_le_mul_of_nonneg_left root hh
  refine ⟨by linarith, ?_⟩
  have a := mul_le_mul_of_nonneg_right two hσ
  linarith

end reach

#print axioms Tri.least
#print axioms adm_col
#print axioms adm_row
#print axioms adm_plain
#print axioms adm_whole
#print axioms adm_outer

end SqPack.O1.Tangent
