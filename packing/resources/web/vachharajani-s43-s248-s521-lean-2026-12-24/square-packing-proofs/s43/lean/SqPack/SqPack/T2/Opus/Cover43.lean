import SqPack.T2.Review43Marks

/-! The 45 marks of the side 7 rack meet every closed unit square in `[0,7]²`, by hand: lattice triangles with sides at most one,
a chord of length one at the first and the last row, and one inequality at the left and right walls. -/

set_option linter.style.longLine false

namespace SqPack.T2.Opus.Rack43

open SqPack.T2.Review43Marks

/-- The point `(a, b)` lies in the closed unit square with centre `(x, y)` and side directions `(c, s)`, `(-s, c)`. -/
abbrev Holds (c s x y a b : ℝ) : Prop :=
  |(a - x) * c + (b - y) * s| ≤ 1 / 2 ∧ |-(a - x) * s + (b - y) * c| ≤ 1 / 2

theorem holds_congr {c s x y a b a' b' : ℝ} (h : Holds c s x y a b) (ha : a = a') (hb : b = b') : Holds c s x y a' b' := by
  subst ha hb; exact h

theorem holds_neg {c s x y a b : ℝ} (h : Holds (-c) (-s) x y a b) : Holds c s x y a b := by
  obtain ⟨h1, h2⟩ := h
  rw [abs_le] at h1 h2
  exact ⟨abs_le.mpr ⟨by linarith [h1.2], by linarith [h1.1]⟩, abs_le.mpr ⟨by linarith [h2.2], by linarith [h2.1]⟩⟩

theorem holds_rot {c s x y a b : ℝ} (h : Holds (-s) c x y a b) : Holds c s x y a b := by
  obtain ⟨h1, h2⟩ := h
  rw [abs_le] at h1 h2
  exact ⟨abs_le.mpr ⟨by linarith [h2.2], by linarith [h2.1]⟩, abs_le.mpr ⟨by linarith [h1.1], by linarith [h1.2]⟩⟩

theorem holds_flipX {c s x y a b : ℝ} (k : ℝ) (h : Holds s c (k - x) y (k - a) b) : Holds c s x y a b := by
  obtain ⟨h1, h2⟩ := h
  rw [abs_le] at h1 h2
  exact ⟨abs_le.mpr ⟨by linarith [h2.1], by linarith [h2.2]⟩, abs_le.mpr ⟨by linarith [h1.1], by linarith [h1.2]⟩⟩

theorem holds_flipY {c s x y a b : ℝ} (k : ℝ) (h : Holds s c x (k - y) a (k - b)) : Holds c s x y a b := by
  obtain ⟨h1, h2⟩ := h
  rw [abs_le] at h1 h2
  exact ⟨abs_le.mpr ⟨by linarith [h2.2], by linarith [h2.1]⟩, abs_le.mpr ⟨by linarith [h1.2], by linarith [h1.1]⟩⟩

/-! ### Triangles -/

theorem pos_comb {α β γ p q r : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β) (hγ : 0 ≤ γ) (one : α + β + γ = 1)
    (hp : 0 < p) (hq : 0 < q) (hr : 0 < r) (zero : α * p + β * q + γ * r = 0) : False := by
  have h1 := mul_nonneg hα hp.le
  have h2 := mul_nonneg hβ hq.le
  have h3 := mul_nonneg hγ hr.le
  have ha : α * p = 0 := by linarith
  have hb : β * q = 0 := by linarith
  have hc : γ * r = 0 := by linarith
  have ha' : α = 0 := (mul_eq_zero.mp ha).resolve_right hp.ne'
  have hb' : β = 0 := (mul_eq_zero.mp hb).resolve_right hq.ne'
  have hc' : γ = 0 := (mul_eq_zero.mp hc).resolve_right hr.ne'
  linarith

/-- Three points of which each has a coordinate above `1/2`, pairwise at most one apart in both coordinates: the origin is no
convex combination of them. -/
theorem quadrant {α β γ a1 a2 b1 b2 c1 c2 : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β) (hγ : 0 ≤ γ) (one : α + β + γ = 1)
    (z1 : α * a1 + β * b1 + γ * c1 = 0) (z2 : α * a2 + β * b2 + γ * c2 = 0)
    (ab1 : a1 - b1 ≤ 1 ∧ b1 - a1 ≤ 1) (ac1 : a1 - c1 ≤ 1 ∧ c1 - a1 ≤ 1) (bc1 : b1 - c1 ≤ 1 ∧ c1 - b1 ≤ 1)
    (ab2 : a2 - b2 ≤ 1 ∧ b2 - a2 ≤ 1) (ac2 : a2 - c2 ≤ 1 ∧ c2 - a2 ≤ 1) (bc2 : b2 - c2 ≤ 1 ∧ c2 - b2 ≤ 1)
    (ha : 1 / 2 < a1 ∨ 1 / 2 < a2) (hb : 1 / 2 < b1 ∨ 1 / 2 < b2) (hc : 1 / 2 < c1 ∨ 1 / 2 < c2) : False := by
  obtain ⟨p1, p2⟩ := ab1
  obtain ⟨p3, p4⟩ := ac1
  obtain ⟨p5, p6⟩ := bc1
  obtain ⟨q1, q2⟩ := ab2
  obtain ⟨q3, q4⟩ := ac2
  obtain ⟨q5, q6⟩ := bc2
  have z3 : α * (a1 + a2) + β * (b1 + b2) + γ * (c1 + c2) = 0 := by linear_combination z1 + z2
  rcases ha with ha | ha <;> rcases hb with hb | hb <;> rcases hc with hc | hc
  · exact pos_comb hα hβ hγ one (by linarith) (by linarith) (by linarith) z1
  · exact pos_comb hα hβ hγ one (by linarith) (by linarith) (by linarith) z3
  · exact pos_comb hα hβ hγ one (by linarith) (by linarith) (by linarith) z3
  · exact pos_comb hα hβ hγ one (by linarith) (by linarith) (by linarith) z3
  · exact pos_comb hα hβ hγ one (by linarith) (by linarith) (by linarith) z3
  · exact pos_comb hα hβ hγ one (by linarith) (by linarith) (by linarith) z3
  · exact pos_comb hα hβ hγ one (by linarith) (by linarith) (by linarith) z3
  · exact pos_comb hα hβ hγ one (by linarith) (by linarith) (by linarith) z2

theorem out {p q : ℝ} (h : ¬(|p| ≤ 1 / 2 ∧ |q| ≤ 1 / 2)) : (1 / 2 < p ∨ 1 / 2 < -p) ∨ (1 / 2 < q ∨ 1 / 2 < -q) := by
  by_cases h1 : |p| ≤ 1 / 2
  · exact Or.inr (lt_abs.mp (not_le.mp fun h2 => h ⟨h1, h2⟩))
  · exact Or.inl (lt_abs.mp (not_le.mp h1))

theorem pick {P P' Q Q' : Prop} (h : (P ∨ P') ∨ (Q ∨ Q')) (hp : ¬P') (hq : ¬Q') : P ∨ Q := by
  rcases h with (h | h) | (h | h)
  · exact Or.inl h
  · exact absurd h hp
  · exact Or.inr h
  · exact absurd h hq

theorem signs {a b c : ℝ} (ab : a - b ≤ 1 ∧ b - a ≤ 1) (ac : a - c ≤ 1 ∧ c - a ≤ 1) (bc : b - c ≤ 1 ∧ c - b ≤ 1) :
    (¬1 / 2 < -a ∧ ¬1 / 2 < -b ∧ ¬1 / 2 < -c) ∨ (¬1 / 2 < a ∧ ¬1 / 2 < b ∧ ¬1 / 2 < c) := by
  obtain ⟨p1, p2⟩ := ab
  obtain ⟨p3, p4⟩ := ac
  obtain ⟨p5, p6⟩ := bc
  by_cases h : 1 / 2 < -a ∨ 1 / 2 < -b ∨ 1 / 2 < -c
  · right
    rcases h with h | h | h
    · exact ⟨fun k => by linarith, fun k => by linarith, fun k => by linarith⟩
    · exact ⟨fun k => by linarith, fun k => by linarith, fun k => by linarith⟩
    · exact ⟨fun k => by linarith, fun k => by linarith, fun k => by linarith⟩
  · left
    exact ⟨fun k => h (Or.inl k), fun k => h (Or.inr (Or.inl k)), fun k => h (Or.inr (Or.inr k))⟩

theorem near_neg {p q : ℝ} (h : p - q ≤ 1 ∧ q - p ≤ 1) : -p - -q ≤ 1 ∧ -q - -p ≤ 1 :=
  ⟨by linarith [h.2], by linarith [h.1]⟩

/-- A closed unit square whose centre lies in a triangle with sides at most one holds a vertex (frame coordinates of the vertices). -/
theorem triangle {α β γ a1 a2 b1 b2 c1 c2 : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β) (hγ : 0 ≤ γ) (one : α + β + γ = 1)
    (z1 : α * a1 + β * b1 + γ * c1 = 0) (z2 : α * a2 + β * b2 + γ * c2 = 0)
    (ab1 : a1 - b1 ≤ 1 ∧ b1 - a1 ≤ 1) (ac1 : a1 - c1 ≤ 1 ∧ c1 - a1 ≤ 1) (bc1 : b1 - c1 ≤ 1 ∧ c1 - b1 ≤ 1)
    (ab2 : a2 - b2 ≤ 1 ∧ b2 - a2 ≤ 1) (ac2 : a2 - c2 ≤ 1 ∧ c2 - a2 ≤ 1) (bc2 : b2 - c2 ≤ 1 ∧ c2 - b2 ≤ 1) :
    (|a1| ≤ 1 / 2 ∧ |a2| ≤ 1 / 2) ∨ (|b1| ≤ 1 / 2 ∧ |b2| ≤ 1 / 2) ∨ (|c1| ≤ 1 / 2 ∧ |c2| ≤ 1 / 2) := by
  by_contra h
  rw [not_or, not_or] at h
  obtain ⟨na, nb, nc⟩ := h
  have oa := out na
  have ob := out nb
  have oc := out nc
  have w1 : α * -a1 + β * -b1 + γ * -c1 = 0 := by linear_combination -z1
  have w2 : α * -a2 + β * -b2 + γ * -c2 = 0 := by linear_combination -z2
  rcases signs ab1 ac1 bc1 with ⟨ua, ub, uc⟩ | ⟨ua, ub, uc⟩ <;> rcases signs ab2 ac2 bc2 with ⟨va, vb, vc⟩ | ⟨va, vb, vc⟩
  · exact quadrant hα hβ hγ one z1 z2 ab1 ac1 bc1 ab2 ac2 bc2 (pick oa ua va) (pick ob ub vb) (pick oc uc vc)
  · exact quadrant hα hβ hγ one z1 w2 ab1 ac1 bc1 (near_neg ab2) (near_neg ac2) (near_neg bc2)
      (pick (oa.imp id Or.symm) ua va) (pick (ob.imp id Or.symm) ub vb) (pick (oc.imp id Or.symm) uc vc)
  · exact quadrant hα hβ hγ one w1 z2 (near_neg ab1) (near_neg ac1) (near_neg bc1) ab2 ac2 bc2
      (pick (oa.imp Or.symm id) ua va) (pick (ob.imp Or.symm id) ub vb) (pick (oc.imp Or.symm id) uc vc)
  · exact quadrant hα hβ hγ one w1 w2 (near_neg ab1) (near_neg ac1) (near_neg bc1) (near_neg ab2) (near_neg ac2) (near_neg bc2)
      (pick (oa.imp Or.symm Or.symm) ua va) (pick (ob.imp Or.symm Or.symm) ub vb) (pick (oc.imp Or.symm Or.symm) uc vc)

theorem unit_bound {z w : ℝ} (h : z ^ 2 + w ^ 2 ≤ 1) : (z ≤ 1 ∧ -z ≤ 1) ∧ (w ≤ 1 ∧ -w ≤ 1) := by
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩⟩
  · nlinarith [sq_nonneg (z - 1), sq_nonneg w]
  · nlinarith [sq_nonneg (z + 1), sq_nonneg w]
  · nlinarith [sq_nonneg (w - 1), sq_nonneg z]
  · nlinarith [sq_nonneg (w + 1), sq_nonneg z]

/-- The lattice triangle on the marks `(p, q)`, `(p + 1, q)`, `(p + 1/2, q + h)`, for either sign of `h`. -/
theorem lattice_tri {c s x y p q h t : ℝ} (h1 : c ^ 2 + s ^ 2 = 1) (hh : h ^ 2 ≤ 3 / 4) (hy : y = q + t * h) (ht : 0 ≤ t)
    (hl : t / 2 ≤ x - p) (hr : x - p ≤ 1 - t / 2) :
    Holds c s x y p q ∨ Holds c s x y (p + 1) q ∨ Holds c s x y (p + 1 / 2) (q + h) := by
  subst hy
  have e1 : (c / 2 + h * s) ^ 2 + (s / 2 - h * c) ^ 2 ≤ 1 := by
    have e : (c / 2 + h * s) ^ 2 + (s / 2 - h * c) ^ 2 = (1 / 4 + h ^ 2) * (c ^ 2 + s ^ 2) := by ring
    rw [e, h1]; linarith
  have e2 : (c / 2 - h * s) ^ 2 + (s / 2 + h * c) ^ 2 ≤ 1 := by
    have e : (c / 2 - h * s) ^ 2 + (s / 2 + h * c) ^ 2 = (1 / 4 + h ^ 2) * (c ^ 2 + s ^ 2) := by ring
    rw [e, h1]; linarith
  obtain ⟨⟨c1, c2⟩, ⟨s1, s2⟩⟩ := unit_bound h1.le
  obtain ⟨⟨u1, u2⟩, ⟨v1, v2⟩⟩ := unit_bound e1
  obtain ⟨⟨u3, u4⟩, ⟨v3, v4⟩⟩ := unit_bound e2
  exact triangle (α := 1 - t / 2 - (x - p)) (β := (x - p) - t / 2) (γ := t)
    (by linarith) (by linarith) ht (by ring) (by ring) (by ring)
    ⟨by linarith, by linarith⟩ ⟨by linarith, by linarith⟩ ⟨by linarith, by linarith⟩
    ⟨by linarith, by linarith⟩ ⟨by linarith, by linarith⟩ ⟨by linarith, by linarith⟩

/-! ### The chord of length one at a row -/

theorem room {c s : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) :
    1 ≤ c + s ∧ c + s ≤ 3 / 2 ∧ 227 / 250 ≤ c + s - c * s := by
  have hp := mul_nonneg hc hs
  have hw := add_nonneg hc hs
  have e : (c + s) ^ 2 = 1 + 2 * (c * s) := by linear_combination h1
  have lo : 1 ≤ c + s := by nlinarith [mul_nonneg hw hw]
  have hi : c + s ≤ 14143 / 10000 := by nlinarith [sq_nonneg (c - s), sq_nonneg (c + s - 14143 / 10000)]
  refine ⟨lo, by linarith, ?_⟩
  nlinarith [mul_nonneg (sub_nonneg.mpr lo) (sub_nonneg.mpr hi)]

/-- A horizontal line at distance at most `(c + s) / 2 - c s` from the centre holds a segment of length one of the tile. -/
theorem chord {c s x y Y : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (hd : |Y - y| ≤ (c + s) / 2 - c * s) :
    ∃ z : ℝ, ∀ X : ℝ, |X - z| ≤ 1 / 2 → Holds c s x y X Y := by
  obtain ⟨⟨c1, -⟩, ⟨s1, -⟩⟩ := unit_bound h1.le
  obtain ⟨-, hi, rm⟩ := room hc hs h1
  have hpos : 0 < (c + s) / 2 - c * s := by linarith
  obtain ⟨t, ht, e⟩ : ∃ t : ℝ, |t| ≤ 1 ∧ Y - y = t * ((c + s) / 2 - c * s) := by
    refine ⟨(Y - y) / ((c + s) / 2 - c * s), ?_, ?_⟩
    · rw [abs_div, abs_of_pos hpos]; exact (div_le_one hpos).mpr hd
    · first
      | exact (div_mul_cancel₀ _ hpos.ne').symm
      | (have hne := hpos.ne'; field_simp)
  refine ⟨x + t * ((1 - c) * c - (1 - s) * s) / 2, fun X hX => ?_⟩
  obtain ⟨r, hr⟩ : ∃ r : ℝ, r = X - (x + t * ((1 - c) * c - (1 - s) * s) / 2) := ⟨_, rfl⟩
  rw [← hr] at hX
  obtain ⟨r0, r1⟩ := abs_le.mp hX
  obtain ⟨t0, t1⟩ := abs_le.mp ht
  have hu : (X - x) * c + (Y - y) * s = t * (1 - c) / 2 + r * c := by
    linear_combination (t / 2 * (1 - c)) * h1 + s * e - c * hr
  have hv : -(X - x) * s + (Y - y) * c = t * (1 - s) / 2 - r * s := by
    linear_combination (t / 2 * (1 - s)) * h1 + c * e + s * hr
  have a1 := mul_nonneg (sub_nonneg.mpr t1) (sub_nonneg.mpr c1)
  have a2 := mul_nonneg (by linarith : (0 : ℝ) ≤ 1 + t) (sub_nonneg.mpr c1)
  have a3 := mul_nonneg (sub_nonneg.mpr t1) (sub_nonneg.mpr s1)
  have a4 := mul_nonneg (by linarith : (0 : ℝ) ≤ 1 + t) (sub_nonneg.mpr s1)
  have b1 := mul_nonneg (sub_nonneg.mpr r1) hc
  have b2 := mul_nonneg (by linarith : (0 : ℝ) ≤ 1 / 2 + r) hc
  have b3 := mul_nonneg (sub_nonneg.mpr r1) hs
  have b4 := mul_nonneg (by linarith : (0 : ℝ) ≤ 1 / 2 + r) hs
  refine ⟨?_, ?_⟩
  · rw [hu]; exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [hv]; exact abs_le.mpr ⟨by linarith, by linarith⟩

theorem extent {c s x y X Y : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (h : Holds c s x y X Y) :
    x - (c + s) / 2 ≤ X ∧ X ≤ x + (c + s) / 2 := by
  obtain ⟨hu, hv⟩ := h
  obtain ⟨u1, u2⟩ := abs_le.mp hu
  obtain ⟨v1, v2⟩ := abs_le.mp hv
  have e : X - x = ((X - x) * c + (Y - y) * s) * c - (-(X - x) * s + (Y - y) * c) * s := by
    linear_combination (-(X - x)) * h1
  have a := mul_le_mul_of_nonneg_right u1 hc
  have b := mul_le_mul_of_nonneg_right u2 hc
  have d := mul_le_mul_of_nonneg_right v1 hs
  have f := mul_le_mul_of_nonneg_right v2 hs
  constructor <;> linarith

theorem bracket (n : ℕ) {z : ℝ} (h0 : 0 ≤ z) (h1 : z ≤ n + 1) : ∃ j : ℕ, j ≤ n ∧ (j : ℝ) ≤ z ∧ z ≤ j + 1 := by
  induction n with
  | zero => exact ⟨0, le_rfl, by simpa using h0, h1⟩
  | succ n ih =>
    by_cases h : z ≤ (n : ℝ) + 1
    · obtain ⟨j, hj, a, b⟩ := ih h
      exact ⟨j, by omega, a, b⟩
    · exact ⟨n + 1, le_rfl, by push_cast; linarith [not_le.mp h], h1⟩

theorem even_chord {c s x y Y : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (hd : |Y - y| ≤ (c + s) / 2 - c * s)
    (x0 : (c + s) / 2 ≤ x) (x1 : x ≤ 7 - (c + s) / 2) : ∃ m : ℕ, m ≤ 5 ∧ Holds c s x y (m + 1) Y := by
  obtain ⟨z, hz⟩ := chord (x := x) hc hs h1 hd
  have l := (extent hc hs h1 (hz (z - 1 / 2) (abs_le.mpr ⟨by linarith, by linarith⟩))).1
  have r := (extent hc hs h1 (hz (z + 1 / 2) (abs_le.mpr ⟨by linarith, by linarith⟩))).2
  obtain ⟨m, hm, a, b⟩ := bracket 5 (z := z - 1 / 2) (by linarith) (by push_cast; linarith)
  exact ⟨m, hm, hz _ (abs_le.mpr ⟨by linarith, by linarith⟩)⟩

/-! ### The left wall -/

theorem side_core {c s a d : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (d0 : 0 ≤ d) (d1 : d ≤ 108 / 125)
    (wall : (c + s) / 2 ≤ a + 1 / 2) (zig : 216 / 125 * a ≤ d)
    (hP : 1 / 2 < d * s - a * c ∨ 1 / 2 < a * s + d * c)
    (hE : 1 / 2 < (108 / 125 - d) * s - (1 / 2 - a) * c ∨ 1 / 2 < (1 / 2 - a) * s + (108 / 125 - d) * c) : False := by
  obtain ⟨⟨c1, -⟩, ⟨s1, -⟩⟩ := unit_bound h1.le
  obtain ⟨lo, -, rm⟩ := room hc hs h1
  have a0 : 0 ≤ a := by linarith
  have a1 : a ≤ 1 / 2 := by linarith
  have e : a * (c ^ 2 + s ^ 2) = a := by rw [h1, mul_one]
  have ps : 0 ≤ 1 - s := by linarith
  have ac := mul_nonneg a0 hc
  have bc := mul_nonneg (sub_nonneg.mpr a1) hc
  rcases hP with hP | hP <;> rcases hE with hE | hE
  · linarith
  · have spos : 0 < s := lt_of_le_of_ne hs fun h => by rw [← h] at hP; linarith
    have m1 := mul_pos spos (sub_pos.mpr hE)
    have m2 := mul_nonneg hc (sub_nonneg.mpr hP.le)
    have m3 := mul_nonneg ps (sub_nonneg.mpr (by linarith : 1 - s ≤ c))
    have m4 := mul_nonneg hc ps
    linarith
  · have spos : 0 < s := lt_of_le_of_ne hs fun h => by rw [← h] at hE; linarith
    have m1 := mul_pos spos (sub_pos.mpr hP)
    have m2 := mul_nonneg hc (sub_nonneg.mpr hE.le)
    have big : 1 / 4 < a := by linarith [sq_nonneg (c - 91 / 250 * s), sq_nonneg c]
    have m3 := mul_le_mul_of_nonneg_right zig hs
    have m4 := mul_nonneg (sub_nonneg.mpr a1) (by linarith : (0 : ℝ) ≤ 1 / 2 + c / 4 - 54 / 125 * s)
    linarith
  · have u : (s / 2 + 108 / 125 * c) ^ 2 + (c / 2 - 108 / 125 * s) ^ 2 ≤ 1 := by
      have e' : (s / 2 + 108 / 125 * c) ^ 2 + (c / 2 - 108 / 125 * s) ^ 2 = (1 / 4 + (108 / 125) ^ 2) * (c ^ 2 + s ^ 2) := by ring
      rw [e', h1]; norm_num
    linarith [(unit_bound u).1.1]

theorem side_above {c s x y d : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (d0 : 0 ≤ d) (d1 : d ≤ 108 / 125)
    (wall : (c + s) / 2 ≤ x) (zig : 216 / 125 * (x - 1 / 2) ≤ d) :
    Holds c s x y (1 / 2) (y + d) ∨ Holds c s x y 1 (y - (108 / 125 - d)) := by
  obtain ⟨⟨c1, -⟩, ⟨s1, -⟩⟩ := unit_bound h1.le
  obtain ⟨lo, -, -⟩ := room hc hs h1
  have a0 : 0 ≤ x - 1 / 2 := by linarith
  have b0 : 0 ≤ 1 - x := by linarith
  have k1 := mul_nonneg a0 (sub_nonneg.mpr c1)
  have k2 := mul_nonneg d0 hs
  have k3 := mul_nonneg a0 hs
  have k4 := mul_nonneg d0 hc
  have k5 := mul_nonneg b0 (sub_nonneg.mpr c1)
  have k6 := mul_nonneg (sub_nonneg.mpr d1) hs
  have k7 := mul_nonneg b0 hs
  have k8 := mul_nonneg (sub_nonneg.mpr d1) hc
  by_contra hn
  obtain ⟨nP, nE⟩ := not_or.mp hn
  have p1 : ¬1 / 2 < -((1 / 2 - x) * c + (y + d - y) * s) := fun h => by linarith
  have p2 : ¬1 / 2 < -(-(1 / 2 - x) * s + (y + d - y) * c) := fun h => by linarith
  have e1 : ¬1 / 2 < (1 - x) * c + (y - (108 / 125 - d) - y) * s := fun h => by linarith
  have e2 : ¬1 / 2 < -(1 - x) * s + (y - (108 / 125 - d) - y) * c := fun h => by linarith
  have hP := pick (out nP) p1 p2
  have hE := pick ((out nE).imp Or.symm Or.symm) e1 e2
  exact side_core (a := x - 1 / 2) (d := d) hc hs h1 d0 d1 (by linarith) zig
    (hP.imp (fun h => by linarith) (fun h => by linarith)) (hE.imp (fun h => by linarith) (fun h => by linarith))

/-- Left of the zigzag between an odd row at height `Yo` and an even row at height `Yo + g`. -/
theorem side_left {c s x y g t Yo : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (hg : g = 108 / 125 ∨ g = -(108 / 125))
    (t0 : 0 ≤ t) (t1 : t ≤ 1) (hy : y = Yo + t * g) (x0 : (c + s) / 2 ≤ x) (zig : x - 1 / 2 ≤ t / 2) :
    Holds c s x y (1 / 2) Yo ∨ Holds c s x y 1 (Yo + g) := by
  have d0 : 0 ≤ t * (108 / 125) := mul_nonneg t0 (by norm_num)
  have d1 : t * (108 / 125) ≤ 108 / 125 := by linarith
  have z : 216 / 125 * (x - 1 / 2) ≤ t * (108 / 125) := by linarith
  rcases hg with rfl | rfl
  · rcases side_above (c := s) (s := c) (x := x) (y := 0 - y) (d := t * (108 / 125)) hs hc (by linarith) d0 d1 (by linarith) z with h | h
    · exact Or.inl (holds_flipY 0 (holds_congr h rfl (by rw [hy]; ring)))
    · exact Or.inr (holds_flipY 0 (holds_congr h rfl (by rw [hy]; ring)))
  · rcases side_above (c := c) (s := s) (x := x) (y := y) (d := t * (108 / 125)) hc hs h1 d0 d1 x0 z with h | h
    · exact Or.inl (holds_congr h rfl (by rw [hy]; ring))
    · exact Or.inr (holds_congr h rfl (by rw [hy]; ring))

theorem side_right {c s x y g t Yo : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (hg : g = 108 / 125 ∨ g = -(108 / 125))
    (t0 : 0 ≤ t) (t1 : t ≤ 1) (hy : y = Yo + t * g) (x1 : x ≤ 7 - (c + s) / 2) (zig : 13 / 2 - x ≤ t / 2) :
    Holds c s x y (13 / 2) Yo ∨ Holds c s x y 6 (Yo + g) := by
  rcases side_left (c := s) (s := c) (x := 7 - x) (y := y) hs hc (by linarith) hg t0 t1 hy (by linarith) (by linarith) with h | h
  · exact Or.inl (holds_flipX 7 (holds_congr h (by norm_num) rfl))
  · exact Or.inr (holds_flipX 7 (holds_congr h (by norm_num) rfl))

/-- A tile whose centre lies between two neighbouring rows holds a mark of one of them. -/
theorem between {c s x y g t Yo : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (hg : g = 108 / 125 ∨ g = -(108 / 125))
    (t0 : 0 ≤ t) (t1 : t ≤ 1) (hy : y = Yo + t * g) (x0 : (c + s) / 2 ≤ x) (x1 : x ≤ 7 - (c + s) / 2) :
    (∃ j : ℕ, j ≤ 6 ∧ Holds c s x y (j + 1 / 2) Yo) ∨ ∃ m : ℕ, m ≤ 5 ∧ Holds c s x y (m + 1) (Yo + g) := by
  have hh : g ^ 2 ≤ 3 / 4 := by rcases hg with h | h <;> rw [h] <;> norm_num
  have hh' : (-g) ^ 2 ≤ 3 / 4 := by rw [neg_sq]; exact hh
  by_cases hl : x - 1 / 2 ≤ t / 2
  · rcases side_left hc hs h1 hg t0 t1 hy x0 hl with h | h
    · exact Or.inl ⟨0, by norm_num, holds_congr h (by norm_num) rfl⟩
    · exact Or.inr ⟨0, by norm_num, holds_congr h (by norm_num) rfl⟩
  by_cases hr : 13 / 2 - x ≤ t / 2
  · rcases side_right hc hs h1 hg t0 t1 hy x1 hr with h | h
    · exact Or.inl ⟨6, by norm_num, holds_congr h (by norm_num) rfl⟩
    · exact Or.inr ⟨5, by norm_num, holds_congr h (by norm_num) rfl⟩
  have hl' := not_le.mp hl
  have hr' := not_le.mp hr
  obtain ⟨j, hj, a, b⟩ := bracket 5 (z := x - 1 / 2) (by linarith) (by push_cast; linarith)
  by_cases f1 : x - 1 / 2 - j < t / 2
  · obtain ⟨k, rfl⟩ : ∃ k, j = k + 1 := by
      rcases Nat.eq_zero_or_pos j with h0 | h0
      · exfalso
        rw [h0, Nat.cast_zero] at f1
        linarith
      · exact ⟨j - 1, by omega⟩
    push_cast at a b f1
    rcases lattice_tri (c := c) (s := s) (x := x) (y := y) (p := (k : ℝ) + 1) (q := Yo + g) (h := -g) (t := 1 - t) h1
      hh' (by rw [hy]; ring) (by linarith) (by linarith) (by linarith) with h | h | h
    · exact Or.inr ⟨k, by omega, h⟩
    · exact Or.inr ⟨k + 1, by omega, holds_congr h (by push_cast <;> ring) rfl⟩
    · exact Or.inl ⟨k + 1, by omega, holds_congr h (by push_cast <;> ring) (by ring)⟩
  by_cases f2 : 1 - t / 2 < x - 1 / 2 - j
  · have j4 : j ≤ 4 := by
      by_contra hn
      have h5 : j = 5 := by omega
      rw [h5] at f2
      push_cast at f2
      linarith
    rcases lattice_tri (c := c) (s := s) (x := x) (y := y) (p := (j : ℝ) + 1) (q := Yo + g) (h := -g) (t := 1 - t) h1
      hh' (by rw [hy]; ring) (by linarith) (by linarith) (by linarith) with h | h | h
    · exact Or.inr ⟨j, hj, h⟩
    · exact Or.inr ⟨j + 1, by omega, holds_congr h (by push_cast <;> ring) rfl⟩
    · exact Or.inl ⟨j + 1, by omega, holds_congr h (by push_cast <;> ring) (by ring)⟩
  have f1' := not_lt.mp f1
  have f2' := not_lt.mp f2
  rcases lattice_tri (c := c) (s := s) (x := x) (y := y) (p := (j : ℝ) + 1 / 2) (q := Yo) (h := g) (t := t) h1 hh hy t0
    (by linarith) (by linarith) with h | h | h
  · exact Or.inl ⟨j, by omega, h⟩
  · exact Or.inl ⟨j + 1, by omega, holds_congr h (by push_cast <;> ring) rfl⟩
  · exact Or.inr ⟨j, hj, holds_congr h (by ring) rfl⟩

/-! ### The rack -/

/-- Coordinates of mark `n` in units of 1/1000000 (the order of `marks/p7000000.txt`; see `listed`). -/
def nx (n : ℕ) : ℤ := if n % 13 < 6 then 1000000 * ((n % 13 : ℕ) : ℤ) + 1000000 else 1000000 * ((n % 13 : ℕ) : ℤ) - 5500000

def ny (n : ℕ) : ℤ := if n % 13 < 6 then 1728000 * ((n / 13 : ℕ) : ℤ) + 908000 else 1728000 * ((n / 13 : ℕ) : ℤ) + 1772000

noncomputable def rack (i : Fin 45) : Plane := ![(nx i.val : ℝ) / 1000000, (ny i.val : ℝ) / 1000000]

/-- The rack is the file `marks/p7000000.txt`. -/
theorem listed : (List.range 45).map (fun n => (nx n, ny n)) =
    [(1000000, 908000), (2000000, 908000), (3000000, 908000), (4000000, 908000), (5000000, 908000), (6000000, 908000),
     (500000, 1772000), (1500000, 1772000), (2500000, 1772000), (3500000, 1772000), (4500000, 1772000), (5500000, 1772000), (6500000, 1772000),
     (1000000, 2636000), (2000000, 2636000), (3000000, 2636000), (4000000, 2636000), (5000000, 2636000), (6000000, 2636000),
     (500000, 3500000), (1500000, 3500000), (2500000, 3500000), (3500000, 3500000), (4500000, 3500000), (5500000, 3500000), (6500000, 3500000),
     (1000000, 4364000), (2000000, 4364000), (3000000, 4364000), (4000000, 4364000), (5000000, 4364000), (6000000, 4364000),
     (500000, 5228000), (1500000, 5228000), (2500000, 5228000), (3500000, 5228000), (4500000, 5228000), (5500000, 5228000), (6500000, 5228000),
     (1000000, 6092000), (2000000, 6092000), (3000000, 6092000), (4000000, 6092000), (5000000, 6092000), (6000000, 6092000)] := by
  decide +kernel

theorem rack_even (q m : ℕ) (hq : q ≤ 3) (hm : m ≤ 5) :
    ∃ i : Fin 45, rack i 0 = (m : ℝ) + 1 ∧ rack i 1 = 227 / 250 + 216 / 125 * (q : ℝ) := by
  have e1 : (13 * q + m) % 13 = m := by omega
  have e2 : (13 * q + m) / 13 = q := by omega
  have c0 : m < 6 := by omega
  have h0 : nx (13 * q + m) = 1000000 * (m : ℤ) + 1000000 := by unfold nx; rw [e1, if_pos c0]
  have h1 : ny (13 * q + m) = 1728000 * (q : ℤ) + 908000 := by unfold ny; rw [e1, if_pos c0, e2]
  refine ⟨⟨13 * q + m, by omega⟩, ?_, ?_⟩
  · show ((nx (13 * q + m) : ℤ) : ℝ) / 1000000 = _
    rw [h0]; push_cast; ring
  · show ((ny (13 * q + m) : ℤ) : ℝ) / 1000000 = _
    rw [h1]; push_cast; ring

theorem rack_odd (q j : ℕ) (hq : q ≤ 2) (hj : j ≤ 6) :
    ∃ i : Fin 45, rack i 0 = (j : ℝ) + 1 / 2 ∧ rack i 1 = 227 / 250 + 108 / 125 + 216 / 125 * (q : ℝ) := by
  have e1 : (13 * q + 6 + j) % 13 = 6 + j := by omega
  have e2 : (13 * q + 6 + j) / 13 = q := by omega
  have c0 : ¬6 + j < 6 := by omega
  have h0 : nx (13 * q + 6 + j) = 1000000 * (j : ℤ) + 500000 := by
    unfold nx; rw [e1, if_neg c0]; push_cast; ring
  have h1 : ny (13 * q + 6 + j) = 1728000 * (q : ℤ) + 1772000 := by unfold ny; rw [e1, if_neg c0, e2]
  refine ⟨⟨13 * q + 6 + j, by omega⟩, ?_, ?_⟩
  · show ((nx (13 * q + 6 + j) : ℤ) : ℝ) / 1000000 = _
    rw [h0]; push_cast; ring
  · show ((ny (13 * q + 6 + j) : ℤ) : ℝ) / 1000000 = _
    rw [h1]; push_cast; ring

/-! ### Every fitted tile holds a mark -/

theorem core {c s x y : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (h1 : c ^ 2 + s ^ 2 = 1) (x0 : (c + s) / 2 ≤ x) (x1 : x ≤ 7 - (c + s) / 2)
    (y0 : (c + s) / 2 ≤ y) (y1 : y ≤ 7 - (c + s) / 2) : ∃ i, Holds c s x y (rack i 0) (rack i 1) := by
  obtain ⟨-, hi, rm⟩ := room hc hs h1
  have even : ∀ (q m : ℕ) (Y : ℝ), q ≤ 3 → m ≤ 5 → Y = 227 / 250 + 216 / 125 * (q : ℝ) → Holds c s x y (m + 1) Y →
      ∃ i, Holds c s x y (rack i 0) (rack i 1) := by
    intro q m Y hq hm hY h
    obtain ⟨i, e0, e1⟩ := rack_even q m hq hm
    exact ⟨i, holds_congr h e0.symm (hY.trans e1.symm)⟩
  have odd : ∀ (q j : ℕ) (Y : ℝ), q ≤ 2 → j ≤ 6 → Y = 227 / 250 + 108 / 125 + 216 / 125 * (q : ℝ) →
      Holds c s x y (j + 1 / 2) Y → ∃ i, Holds c s x y (rack i 0) (rack i 1) := by
    intro q j Y hq hj hY h
    obtain ⟨i, e0, e1⟩ := rack_odd q j hq hj
    exact ⟨i, holds_congr h e0.symm (hY.trans e1.symm)⟩
  by_cases bot : y ≤ 227 / 250
  · obtain ⟨m, hm, h⟩ := even_chord (x := x) (y := y) (Y := 227 / 250) hc hs h1 (abs_le.mpr ⟨by linarith, by linarith⟩) x0 x1
    exact even 0 m _ (by norm_num) hm (by norm_num) h
  by_cases top : 1523 / 250 ≤ y
  · obtain ⟨m, hm, h⟩ := even_chord (x := x) (y := y) (Y := 1523 / 250) hc hs h1 (abs_le.mpr ⟨by linarith, by linarith⟩) x0 x1
    exact even 3 m _ (by norm_num) hm (by norm_num) h
  have bot' := not_le.mp bot
  have top' := not_le.mp top
  obtain ⟨z, hz⟩ : ∃ z : ℝ, y = 227 / 250 + 108 / 125 * z := ⟨(y - 227 / 250) * (125 / 108), by ring⟩
  obtain ⟨r, hr, a, b⟩ := bracket 5 (z := z) (by linarith) (by push_cast; linarith)
  obtain ⟨q, hq | hq⟩ : ∃ q, r = 2 * q ∨ r = 2 * q + 1 := ⟨r / 2, by omega⟩
  · subst hq
    push_cast at a b
    rcases between (x := x) (y := y) (g := -(108 / 125)) (t := 2 * (q : ℝ) + 1 - z) (Yo := 227 / 250 + 108 / 125 + 216 / 125 * (q : ℝ)) hc hs h1
      (Or.inr rfl) (by linarith) (by linarith) (by rw [hz]; ring) x0 x1 with ⟨j, hj, h⟩ | ⟨m, hm, h⟩
    · exact odd q j _ (by omega) hj rfl h
    · exact even q m _ (by omega) hm (by ring) h
  · subst hq
    push_cast at a b
    rcases between (x := x) (y := y) (g := 108 / 125) (t := z - (2 * (q : ℝ) + 1)) (Yo := 227 / 250 + 108 / 125 + 216 / 125 * (q : ℝ)) hc hs h1
      (Or.inl rfl) (by linarith) (by linarith) (by rw [hz]; ring) x0 x1 with ⟨j, hj, h⟩ | ⟨m, hm, h⟩
    · exact odd q j _ (by omega) hj rfl h
    · exact even (q + 1) m _ (by omega) hm (by push_cast; ring) h

theorem core_all {c s x y : ℝ} (h1 : c ^ 2 + s ^ 2 = 1) (x0 : (|c| + |s|) / 2 ≤ x) (x1 : x ≤ 7 - (|c| + |s|) / 2)
    (y0 : (|c| + |s|) / 2 ≤ y) (y1 : y ≤ 7 - (|c| + |s|) / 2) : ∃ i, Holds c s x y (rack i 0) (rack i 1) := by
  rcases le_total 0 c with hc | hc <;> rcases le_total 0 s with hs | hs
  · rw [abs_of_nonneg hc, abs_of_nonneg hs] at x0 x1 y0 y1
    exact core hc hs h1 x0 x1 y0 y1
  · rw [abs_of_nonneg hc, abs_of_nonpos hs] at x0 x1 y0 y1
    obtain ⟨i, h⟩ := core (c := -s) (s := c) (x := x) (y := y) (by linarith) hc (by linear_combination h1)
      (by linarith) (by linarith) (by linarith) (by linarith)
    exact ⟨i, holds_rot h⟩
  · rw [abs_of_nonpos hc, abs_of_nonneg hs] at x0 x1 y0 y1
    obtain ⟨i, h⟩ := core (c := s) (s := -c) (x := x) (y := y) hs (by linarith) (by linear_combination h1)
      (by linarith) (by linarith) (by linarith) (by linarith)
    exact ⟨i, holds_neg (holds_rot (by rw [neg_neg]; exact h))⟩
  · rw [abs_of_nonpos hc, abs_of_nonpos hs] at x0 x1 y0 y1
    obtain ⟨i, h⟩ := core (c := -c) (s := -s) (x := x) (y := y) (by linarith) (by linarith) (by linear_combination h1)
      (by linarith) (by linarith) (by linarith) (by linarith)
    exact ⟨i, holds_neg h⟩

/-- **The cover.** Every closed unit square inside `[0,7]²`, at any angle, holds a mark of the rack. -/
theorem hits : Hits 7 rack := by
  intro T fit
  obtain ⟨x0, x1, y0, y1⟩ := USq.center_bounds fit
  obtain ⟨i, h⟩ := core_all (Real.cos_sq_add_sin_sq T.angle) x0 x1 y0 y1
  exact ⟨i, USq.mem_closedSet.mpr h⟩

#print axioms hits

/-! ### The two mirrors -/

theorem mem_iff_distance (T : USq) (p : Plane) : p ∈ T.closedSet ↔ distance T p ≤ 1 / 2 := by
  unfold distance; rw [USq.mem_closedSet, max_le_iff]

theorem realizes_image {F : USq → USq} {m : Plane → Plane} {σ : Equiv.Perm (Fin 45)}
    (dist : ∀ T p, distance (F T) (m p) = distance T p) (inv : ∀ p, m (m p) = p) (inbox : ∀ p, p ∈ box 7 → m p ∈ box 7)
    (marks : ∀ i, rack (σ i) = m (rack i)) {V : Finset (Fin 45)} (h : Realizes 7 rack V) :
    Realizes 7 rack (V.map σ.toEmbedding) := by
  obtain ⟨tiles, assign, fit, apart, rfl, inside, nearest⟩ := h
  have mem : ∀ T p, m p ∈ (F T).closedSet ↔ p ∈ T.closedSet := by
    intro T p
    rw [mem_iff_distance, mem_iff_distance, dist]
  have pull : ∀ T p, p ∈ (F T).closedSet → m p ∈ T.closedSet := by
    intro T p hp
    exact (mem T (m p)).mp (by rw [inv]; exact hp)
  refine ⟨fun k => F (tiles k), assign.trans σ.toEmbedding, ?_, ?_, ?_, ?_, ?_⟩
  · intro k p hp
    have h := inbox _ (fit k (pull _ _ hp))
    rwa [inv] at h
  · intro i j ne
    exact Set.disjoint_left.mpr fun p hi hj => Set.disjoint_left.mp (apart i j ne) (pull _ _ hi) (pull _ _ hj)
  · ext i
    rw [← Finset.map_map, Finset.mem_map_equiv, Finset.mem_compl, Finset.mem_compl, Finset.mem_map_equiv]
  · intro k
    change rack (σ (assign k)) ∈ (F (tiles k)).closedSet
    rw [marks]
    exact (mem _ _).mpr (inside k)
  · intro k l
    obtain ⟨l', rfl⟩ := σ.surjective l
    change distance (F (tiles k)) (rack (σ (assign k))) ≤ distance (F (tiles k)) (rack (σ l'))
    rw [marks, marks, dist, dist]
    exact nearest k l'

def mx (n : ℕ) : ℕ := if n % 13 < 6 then 13 * (n / 13) + (5 - n % 13) else 13 * (n / 13) + (18 - n % 13)

def my (n : ℕ) : ℕ := if n % 13 < 6 then 13 * (3 - n / 13) + n % 13 else 13 * (2 - n / 13) + n % 13

theorem mx_lt {n : ℕ} (h : n < 45) : mx n < 45 := by unfold mx; split <;> omega

theorem my_lt {n : ℕ} (h : n < 45) : my n < 45 := by unfold my; split <;> omega

def idxX (i : Fin 45) : Fin 45 := ⟨mx i.val, mx_lt i.isLt⟩

def idxY (i : Fin 45) : Fin 45 := ⟨my i.val, my_lt i.isLt⟩

theorem idxX_twice : ∀ i, idxX (idxX i) = i := by decide +kernel

theorem idxY_twice : ∀ i, idxY (idxY i) = i := by decide +kernel

theorem coords_x : ∀ i : Fin 45, nx (mx i.val) = 7000000 - nx i.val ∧ ny (mx i.val) = ny i.val := by decide +kernel

theorem coords_y : ∀ i : Fin 45, nx (my i.val) = nx i.val ∧ ny (my i.val) = 7000000 - ny i.val := by decide +kernel

theorem realizes_x {V : Finset (Fin 45)} (h : Realizes 7 rack V) :
    Realizes 7 rack (V.map (Function.Involutive.toPerm idxX idxX_twice).toEmbedding) := by
  refine realizes_image (F := fun T => ⟨7 - T.x, T.y, -T.angle⟩) (m := fun p => ![7 - p 0, p 1]) ?_ ?_ ?_ ?_ h
  · intro T p
    have hu : USq.u ⟨7 - T.x, T.y, -T.angle⟩ ![7 - p 0, p 1] = -(T.u p) := by
      change (7 - p 0 - (7 - T.x)) * Real.cos (-T.angle) + (p 1 - T.y) * Real.sin (-T.angle) =
        -((p 0 - T.x) * Real.cos T.angle + (p 1 - T.y) * Real.sin T.angle)
      rw [Real.cos_neg, Real.sin_neg]; ring
    have hv : USq.v ⟨7 - T.x, T.y, -T.angle⟩ ![7 - p 0, p 1] = T.v p := by
      change -(7 - p 0 - (7 - T.x)) * Real.sin (-T.angle) + (p 1 - T.y) * Real.cos (-T.angle) =
        -(p 0 - T.x) * Real.sin T.angle + (p 1 - T.y) * Real.cos T.angle
      rw [Real.cos_neg, Real.sin_neg]; ring
    change max |USq.u ⟨7 - T.x, T.y, -T.angle⟩ ![7 - p 0, p 1]| |USq.v ⟨7 - T.x, T.y, -T.angle⟩ ![7 - p 0, p 1]| = max |T.u p| |T.v p|
    rw [hu, hv, abs_neg]
  · intro p
    funext k; fin_cases k
    · change (7 : ℝ) - (7 - p 0) = p 0; ring
    · rfl
  · intro p hp k
    fin_cases k
    · change (0 : ℝ) ≤ 7 - p 0 ∧ 7 - p 0 ≤ 7
      have h := hp 0
      constructor <;> linarith [h.1, h.2]
    · exact hp 1
  · intro i
    funext k; fin_cases k
    · change ((nx (mx i.val) : ℤ) : ℝ) / 1000000 = 7 - ((nx i.val : ℤ) : ℝ) / 1000000
      rw [(coords_x i).1]; push_cast; ring
    · change ((ny (mx i.val) : ℤ) : ℝ) / 1000000 = ((ny i.val : ℤ) : ℝ) / 1000000
      rw [(coords_x i).2]

theorem realizes_y {V : Finset (Fin 45)} (h : Realizes 7 rack V) :
    Realizes 7 rack (V.map (Function.Involutive.toPerm idxY idxY_twice).toEmbedding) := by
  refine realizes_image (F := fun T => ⟨T.x, 7 - T.y, -T.angle⟩) (m := fun p => ![p 0, 7 - p 1]) ?_ ?_ ?_ ?_ h
  · intro T p
    have hu : USq.u ⟨T.x, 7 - T.y, -T.angle⟩ ![p 0, 7 - p 1] = T.u p := by
      change (p 0 - T.x) * Real.cos (-T.angle) + (7 - p 1 - (7 - T.y)) * Real.sin (-T.angle) =
        (p 0 - T.x) * Real.cos T.angle + (p 1 - T.y) * Real.sin T.angle
      rw [Real.cos_neg, Real.sin_neg]; ring
    have hv : USq.v ⟨T.x, 7 - T.y, -T.angle⟩ ![p 0, 7 - p 1] = -(T.v p) := by
      change -(p 0 - T.x) * Real.sin (-T.angle) + (7 - p 1 - (7 - T.y)) * Real.cos (-T.angle) =
        -(-(p 0 - T.x) * Real.sin T.angle + (p 1 - T.y) * Real.cos T.angle)
      rw [Real.cos_neg, Real.sin_neg]; ring
    change max |USq.u ⟨T.x, 7 - T.y, -T.angle⟩ ![p 0, 7 - p 1]| |USq.v ⟨T.x, 7 - T.y, -T.angle⟩ ![p 0, 7 - p 1]| = max |T.u p| |T.v p|
    rw [hu, hv, abs_neg]
  · intro p
    funext k; fin_cases k
    · rfl
    · change (7 : ℝ) - (7 - p 1) = p 1; ring
  · intro p hp k
    fin_cases k
    · exact hp 0
    · change (0 : ℝ) ≤ 7 - p 1 ∧ 7 - p 1 ≤ 7
      have h := hp 1
      constructor <;> linarith [h.1, h.2]
  · intro i
    funext k; fin_cases k
    · change ((nx (my i.val) : ℤ) : ℝ) / 1000000 = ((nx i.val : ℤ) : ℝ) / 1000000
      rw [(coords_y i).1]
    · change ((ny (my i.val) : ℤ) : ℝ) / 1000000 = 7 - ((ny i.val : ℤ) : ℝ) / 1000000
      rw [(coords_y i).2]; push_cast; ring

/-! ### The 269 classes of vacant pairs -/

def key (a b : ℕ) : ℕ := 45 * min a b + max a b

/-- `a < b`, and `(a, b)` is the least of its four sorted images. -/
def canonical (a b : ℕ) : Bool :=
  decide (a < b) && decide (key a b ≤ key (mx a) (mx b)) && decide (key a b ≤ key (my a) (my b)) &&
    decide (key a b ≤ key (mx (my a)) (mx (my b)))

/-- The representatives, as in `runs/S700.led` and `receipt.py`. -/
def reps : List (Fin 45 × Fin 45) :=
  [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (0, 8), (0, 9), (0, 10), (0, 11), (0, 12), (0, 13), (0, 14),
  (0, 15), (0, 16), (0, 17), (0, 18), (0, 19), (0, 20), (0, 21), (0, 22), (0, 23), (0, 24), (0, 25), (0, 26), (0, 27), (0, 28),
  (0, 29), (0, 30), (0, 31), (0, 32), (0, 33), (0, 34), (0, 35), (0, 36), (0, 37), (0, 38), (0, 39), (0, 40), (0, 41), (0, 42),
  (0, 43), (0, 44), (1, 2), (1, 3), (1, 4), (1, 6), (1, 7), (1, 8), (1, 9), (1, 10), (1, 11), (1, 12), (1, 13), (1, 14),
  (1, 15), (1, 16), (1, 17), (1, 18), (1, 19), (1, 20), (1, 21), (1, 22), (1, 23), (1, 24), (1, 25), (1, 26), (1, 27), (1, 28),
  (1, 29), (1, 30), (1, 31), (1, 32), (1, 33), (1, 34), (1, 35), (1, 36), (1, 37), (1, 38), (1, 40), (1, 41), (1, 42), (1, 43),
  (2, 3), (2, 6), (2, 7), (2, 8), (2, 9), (2, 10), (2, 11), (2, 12), (2, 13), (2, 14), (2, 15), (2, 16), (2, 17), (2, 18),
  (2, 19), (2, 20), (2, 21), (2, 22), (2, 23), (2, 24), (2, 25), (2, 26), (2, 27), (2, 28), (2, 29), (2, 30), (2, 31), (2, 32),
  (2, 33), (2, 34), (2, 35), (2, 36), (2, 37), (2, 38), (2, 41), (2, 42), (6, 7), (6, 8), (6, 9), (6, 10), (6, 11), (6, 12),
  (6, 13), (6, 14), (6, 15), (6, 16), (6, 17), (6, 18), (6, 19), (6, 20), (6, 21), (6, 22), (6, 23), (6, 24), (6, 25), (6, 26),
  (6, 27), (6, 28), (6, 29), (6, 30), (6, 31), (6, 32), (6, 33), (6, 34), (6, 35), (6, 36), (6, 37), (6, 38), (7, 8), (7, 9),
  (7, 10), (7, 11), (7, 13), (7, 14), (7, 15), (7, 16), (7, 17), (7, 18), (7, 19), (7, 20), (7, 21), (7, 22), (7, 23), (7, 24),
  (7, 25), (7, 26), (7, 27), (7, 28), (7, 29), (7, 30), (7, 31), (7, 33), (7, 34), (7, 35), (7, 36), (7, 37), (8, 9), (8, 10),
  (8, 13), (8, 14), (8, 15), (8, 16), (8, 17), (8, 18), (8, 19), (8, 20), (8, 21), (8, 22), (8, 23), (8, 24), (8, 25), (8, 26),
  (8, 27), (8, 28), (8, 29), (8, 30), (8, 31), (8, 34), (8, 35), (8, 36), (9, 13), (9, 14), (9, 15), (9, 19), (9, 20), (9, 21),
  (9, 22), (9, 26), (9, 27), (9, 28), (9, 35), (13, 14), (13, 15), (13, 16), (13, 17), (13, 18), (13, 19), (13, 20), (13, 21), (13, 22),
  (13, 23), (13, 24), (13, 25), (13, 26), (13, 27), (13, 28), (13, 29), (13, 30), (13, 31), (14, 15), (14, 16), (14, 17), (14, 19), (14, 20),
  (14, 21), (14, 22), (14, 23), (14, 24), (14, 25), (14, 27), (14, 28), (14, 29), (14, 30), (15, 16), (15, 19), (15, 20), (15, 21), (15, 22),
  (15, 23), (15, 24), (15, 25), (15, 28), (15, 29), (19, 20), (19, 21), (19, 22), (19, 23), (19, 24), (19, 25), (20, 21), (20, 22), (20, 23),
  (20, 24), (21, 22), (21, 23)]

theorem reps_length : reps.length = 269 := by decide +kernel

/-- The list is exactly the set of canonical pairs. -/
theorem reps_eq : reps = (List.finRange 45 ×ˢ List.finRange 45).filter (fun p => canonical p.1.val p.2.val) := by
  decide +kernel

theorem mem_reps {i j : Fin 45} (h : canonical i.val j.val = true) : (i, j) ∈ reps := by
  rw [reps_eq, List.mem_filter]
  refine ⟨?_, h⟩
  first
  | exact List.mem_product.mpr ⟨List.mem_finRange i, List.mem_finRange j⟩
  | simp [List.mem_finRange]

def good (i j : Fin 45) : Bool := canonical i.val j.val || canonical j.val i.val

/-- Every pair of different marks is carried to a representative by one of the four symmetries. -/
theorem pair_covered : ∀ i j : Fin 45, i ≠ j →
    (good i j || good (idxX i) (idxX j) || good (idxY i) (idxY j) || good (idxX (idxY i)) (idxX (idxY j))) = true := by
  decide +kernel

theorem map_pair (σ : Equiv.Perm (Fin 45)) (i j : Fin 45) :
    ({i, j} : Finset (Fin 45)).map σ.toEmbedding = {σ i, σ j} := by
  first
  | (rw [Finset.map_insert, Finset.map_singleton]; rfl)
  | simp

theorem empty_of_classes (h : ∀ p ∈ reps, ¬Realizes 7 rack {p.1, p.2}) :
    ∀ V : Finset (Fin 45), V.card = 2 → ¬Realizes 7 rack V := by
  intro V card real
  obtain ⟨i, j, ne, rfl⟩ := Finset.card_eq_two.mp card
  have kill : ∀ a b : Fin 45, good a b = true → Realizes 7 rack {a, b} → False := by
    intro a b k r
    unfold good at k
    rw [Bool.or_eq_true] at k
    rcases k with k | k
    · exact h (a, b) (mem_reps k) r
    · exact h (b, a) (mem_reps k) (by rw [Finset.pair_comm]; exact r)
  have rx : ∀ a b : Fin 45, Realizes 7 rack {a, b} → Realizes 7 rack {idxX a, idxX b} := by
    intro a b r
    have q := realizes_x r
    rw [map_pair] at q
    exact q
  have ry : ∀ a b : Fin 45, Realizes 7 rack {a, b} → Realizes 7 rack {idxY a, idxY b} := by
    intro a b r
    have q := realizes_y r
    rw [map_pair] at q
    exact q
  have cov := pair_covered i j ne
  simp only [Bool.or_eq_true] at cov
  rcases cov with ((k | k) | k) | k
  · exact kill _ _ k real
  · exact kill _ _ k (rx _ _ real)
  · exact kill _ _ k (ry _ _ real)
  · exact kill _ _ k (rx _ _ (ry _ _ real))

/-- `s(43) ≥ 7` from the 269 classes: the only hypothesis left is that no class of vacant pairs is realized at side 7. -/
theorem lower_bound_43_of_classes (h : ∀ p ∈ reps, ¬Realizes 7 rack {p.1, p.2}) {side : ℝ} (hp : Packable 43 side) :
    7 ≤ side :=
  lower_bound hits (empty_of_classes h) hp

theorem isOptimal_43_of_classes (h : ∀ p ∈ reps, ¬Realizes 7 rack {p.1, p.2}) : IsOptimal 43 7 :=
  isOptimal_43_of_empty hits (empty_of_classes h)

#print axioms lower_bound_43_of_classes
#print axioms isOptimal_43_of_classes

end SqPack.T2.Opus.Rack43
