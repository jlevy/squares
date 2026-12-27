import Sq26Lean.Defs
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Arctan
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination

/-!
# A checker for packings

It reads a packing with rational data and decides in whole numbers whether the squares fit. A square is
given by its centre `(x / d, y / d)`, with one `d` for the whole packing, and by `p / q = tan (θ / 2)`.
`check_sound` says that a list that passes is a packing, in the sense of `Sq26.IsPacking`.

Two squares are apart if a line along an edge of one of them separates them, so four directions are
tried. The program `src/verify` uses the same test. The Square Packing Archive of chelokot
(https://github.com/chelokot/square-packing-archive, Apache-2.0) has a Lean checker for rational packings
that also runs in the kernel. That showed that this is fast enough. No code was taken from it.
-/

namespace Theory

open Sq26

/-- A unit square with centre `(x / d, y / d)`, turned by `2 arctan (p / q)`. -/
structure RatSquare where
  (x y p q : ℤ)

namespace RatSquare

/-- `cos θ`, `sin θ` are `c / h`, `s / h`. -/
def c (a : RatSquare) : ℤ := a.q * a.q - a.p * a.p
@[inherit_doc c] def s (a : RatSquare) : ℤ := 2 * a.p * a.q
@[inherit_doc c] def h (a : RatSquare) : ℤ := a.q * a.q + a.p * a.p

/-- The square lies in the board of side `L / d`. -/
def fits (d L : ℤ) (a : RatSquare) : Bool :=
  let w := d * (|a.c| + |a.s|)
  let k := 2 * a.h
  decide (0 < a.q) && decide (w ≤ k * a.x) && decide (k * a.x + w ≤ k * L) &&
    decide (w ≤ k * a.y) && decide (k * a.y + w ≤ k * L)

/-- An edge of the first or of the second square separates them. -/
def apart (d : ℤ) (a b : RatSquare) : Bool :=
  let X := b.x - a.x
  let Y := b.y - a.y
  let w := d * (a.h * b.h + |a.c * b.c + a.s * b.s| + |a.c * b.s - a.s * b.c|)
  decide (w ≤ 2 * b.h * |X * a.c + Y * a.s|) || decide (w ≤ 2 * b.h * |Y * a.c - X * a.s|) ||
    decide (w ≤ 2 * a.h * |X * b.c + Y * b.s|) || decide (w ≤ 2 * a.h * |Y * b.c - X * b.s|)

/-- The centre and the angle. -/
noncomputable def centre (d : ℤ) (a : RatSquare) : ℝ × ℝ := (a.x / d, a.y / d)
@[inherit_doc centre] noncomputable def angle (a : RatSquare) : ℝ := 2 * Real.arctan (a.p / a.q)

end RatSquare

/-- All pairs of the list are apart. -/
def allApart (d : ℤ) : List RatSquare → Bool
  | [] => true
  | a :: l => l.all (a.apart d) && allApart d l

/-- The whole check for side `L / d`. -/
def check (d L : ℤ) (l : List RatSquare) : Bool :=
  decide (0 < d) && l.all (RatSquare.fits d L) && allApart d l

namespace RatSquare

theorem h_pos {a : RatSquare} (hq : 0 < a.q) : (0 : ℝ) < a.h := by
  have : 0 < a.h := by unfold h; nlinarith [mul_self_nonneg a.p]
  exact_mod_cast this

theorem trig {a : RatSquare} (hq : 0 < a.q) :
    Real.cos a.angle = a.c / a.h ∧ Real.sin a.angle = a.s / a.h := by
  have q0 : (0 : ℝ) < a.q := by exact_mod_cast hq
  have h0 := h_pos hq
  have e : 1 + ((a.p : ℝ) / a.q) ^ 2 = a.h / a.q ^ 2 := by
    simp only [h]; push_cast; field_simp
  have h1 : Real.cos (Real.arctan (a.p / a.q)) ^ 2 = a.q ^ 2 / a.h := by
    rw [Real.cos_sq_arctan, e, one_div_div]
  have h2 : Real.sin (Real.arctan (a.p / a.q)) =
      a.p / a.q * Real.cos (Real.arctan (a.p / a.q)) := by
    rw [← Real.tan_mul_cos (Real.cos_arctan_pos _).ne', Real.tan_arctan]
  constructor
  · rw [angle, Real.cos_two_mul, h1]
    field_simp
    simp only [h, c]; push_cast; ring
  · rw [angle, Real.sin_two_mul, h2]
    rw [show ∀ x y : ℝ, 2 * (x * y) * y = 2 * x * y ^ 2 from fun x y => by ring, h1]
    field_simp
    simp only [s]; push_cast; ring

theorem inside {d L : ℤ} (hd : 0 < d) {a : RatSquare} (H : a.fits d L = true) :
    unitSquare (a.centre d) a.angle ⊆ board (L / d) := by
  simp only [fits, Bool.and_eq_true, decide_eq_true_eq] at H
  obtain ⟨⟨⟨⟨hq, h1⟩, h2⟩, h3⟩, h4⟩ := H
  obtain ⟨ec, es⟩ := trig hq
  have h0 := h_pos hq
  have d0 : (0 : ℝ) < d := by exact_mod_cast hd
  have unit := Real.cos_sq_add_sin_sq a.angle
  have w : ((|a.c| + |a.s| : ℤ) : ℝ) = (|Real.cos a.angle| + |Real.sin a.angle|) * a.h := by
    rw [ec, es, abs_div, abs_div, abs_of_pos h0]; push_cast; field_simp
  have low : ∀ z : ℤ, d * (|a.c| + |a.s|) ≤ 2 * a.h * z →
      (|Real.cos a.angle| + |Real.sin a.angle|) / 2 ≤ z / d := fun z hz => by
    have : (d : ℝ) * ((|a.c| + |a.s| : ℤ) : ℝ) ≤ 2 * a.h * z := by exact_mod_cast hz
    rw [w] at this
    rw [le_div_iff₀ d0]
    refine le_of_mul_le_mul_right ?_ h0
    linarith
  have high : ∀ z : ℤ, 2 * a.h * z + d * (|a.c| + |a.s|) ≤ 2 * a.h * L →
      (z : ℝ) / d + (|Real.cos a.angle| + |Real.sin a.angle|) / 2 ≤ L / d := fun z hz => by
    have := low (L - z) (by linarith)
    push_cast at this
    rw [sub_div] at this
    linarith
  have x1 := low _ h1
  have x2 := high _ h2
  have y1 := low _ h3
  have y2 := high _ h4
  rintro z ⟨u, v⟩
  set C := Real.cos a.angle
  set S := Real.sin a.angle
  have ex : z.1 - a.x / d = ucoord (a.centre d) a.angle z * C - vcoord (a.centre d) a.angle z * S := by
    simp only [ucoord, vcoord, centre]; linear_combination -(z.1 - a.x / d) * unit
  have ey : z.2 - a.y / d = ucoord (a.centre d) a.angle z * S + vcoord (a.centre d) a.angle z * C := by
    simp only [ucoord, vcoord, centre]; linear_combination -(z.2 - a.y / d) * unit
  have bound : ∀ t r : ℝ, |t| ≤ 1 / 2 → |t * r| ≤ |r| / 2 := fun t r ht => by
    rw [abs_mul]; nlinarith [abs_nonneg r]
  have b1 := abs_le.1 (bound _ C u)
  have b2 := abs_le.1 (bound _ S v)
  have b3 := abs_le.1 (bound _ S u)
  have b4 := abs_le.1 (bound _ C v)
  exact ⟨by linarith, by linarith, by linarith, by linarith⟩

/-- Two squares with a common inner point overlap in the direction `(c, s)` of an edge of the first. -/
theorem overlap {c s c' s' X Y x y : ℝ} (h1 : c' ^ 2 + s' ^ 2 = 1) (h2 : |x * c + y * s| < 1 / 2)
    (h3 : |(x - X) * c' + (y - Y) * s'| < 1 / 2) (h4 : |-(x - X) * s' + (y - Y) * c'| < 1 / 2) :
    2 * |X * c + Y * s| < 1 + |c * c' + s * s'| + |c * s' - s * c'| := by
  have e : X * c + Y * s = (x * c + y * s) - ((x - X) * c' + (y - Y) * s') * (c * c' + s * s') +
      (-(x - X) * s' + (y - Y) * c') * (c * s' - s * c') := by
    linear_combination ((x - X) * c + (y - Y) * s) * h1
  have b3 := mul_le_mul_of_nonneg_right h3.le (abs_nonneg (c * c' + s * s'))
  have b4 := mul_le_mul_of_nonneg_right h4.le (abs_nonneg (c * s' - s * c'))
  rw [← abs_mul] at b3 b4
  rw [e]
  have t1 := abs_add_le ((x * c + y * s) - ((x - X) * c' + (y - Y) * s') * (c * c' + s * s'))
    ((-(x - X) * s' + (y - Y) * c') * (c * s' - s * c'))
  have t2 := abs_sub (x * c + y * s) (((x - X) * c' + (y - Y) * s') * (c * c' + s * s'))
  linarith

theorem disjoint {d : ℤ} (hd : 0 < d) {a b : RatSquare} (ha : 0 < a.q) (hb : 0 < b.q)
    (H : a.apart d b = true) :
    Disjoint (openSquare (a.centre d) a.angle) (openSquare (b.centre d) b.angle) := by
  obtain ⟨ec, es⟩ := trig ha
  obtain ⟨ec', es'⟩ := trig hb
  have h0 := h_pos ha
  have h0' := h_pos hb
  have d0 : (0 : ℝ) < d := by exact_mod_cast hd
  have unit := Real.cos_sq_add_sin_sq a.angle
  have unit' := Real.cos_sq_add_sin_sq b.angle
  refine Set.disjoint_left.2 fun z ⟨u, v⟩ ⟨u', v'⟩ => ?_
  simp only [ucoord, vcoord, centre] at u v u' v'
  rw [ec, es] at u v unit
  rw [ec', es'] at u' v' unit'
  set X : ℝ := b.x / d - a.x / d with hX
  set Y : ℝ := b.y / d - a.y / d with hY
  have r1 : z.1 - b.x / d = (z.1 - a.x / d) - X := by rw [hX]; ring
  have r2 : z.2 - b.y / d = (z.2 - a.y / d) - Y := by rw [hY]; ring
  have r3 : z.1 - a.x / d = (z.1 - b.x / d) - -X := by rw [hX]; ring
  have r4 : z.2 - a.y / d = (z.2 - b.y / d) - -Y := by rw [hY]; ring
  -- the four directions
  have k1 := overlap unit' u (r1 ▸ r2 ▸ u') (r1 ▸ r2 ▸ v')
  have k2 := overlap (c := -(a.s / a.h)) (s := a.c / a.h) unit'
    (show |(z.1 - a.x / d) * -(a.s / a.h : ℝ) + (z.2 - a.y / d) * (a.c / a.h)| < 1 / 2 by
      convert v using 2; ring) (r1 ▸ r2 ▸ u') (r1 ▸ r2 ▸ v')
  have k3 := overlap unit u' (r3 ▸ r4 ▸ u) (r3 ▸ r4 ▸ v)
  have k4 := overlap (c := -(b.s / b.h)) (s := b.c / b.h) unit
    (show |(z.1 - b.x / d) * -(b.s / b.h : ℝ) + (z.2 - b.y / d) * (b.c / b.h)| < 1 / 2 by
      convert v' using 2; ring) (r3 ▸ r4 ▸ u) (r3 ▸ r4 ▸ v)
  have fold : ∀ (N H : ℝ) (_ : 0 < H) (m : ℤ), N = m / H → |N| = ((|m| : ℤ) : ℝ) / H :=
    fun N H hH m e => by rw [e, abs_div, abs_of_pos hH, Int.cast_abs]
  have hh := mul_pos h0 h0'
  have dh := mul_pos d0 h0
  have dh' := mul_pos d0 h0'
  have g1 := fold (a.c / a.h * (b.c / b.h) + a.s / a.h * (b.s / b.h)) _ hh (a.c * b.c + a.s * b.s)
    (by push_cast; field_simp)
  have g2 := fold (a.c / a.h * (b.s / b.h) - a.s / a.h * (b.c / b.h)) _ hh (a.c * b.s - a.s * b.c)
    (by push_cast; field_simp)
  have g3 := fold (-(a.s / a.h) * (b.c / b.h) + a.c / a.h * (b.s / b.h)) _ hh
    (a.c * b.s - a.s * b.c) (by push_cast; field_simp; ring)
  have g4 := fold (-(a.s / a.h) * (b.s / b.h) - a.c / a.h * (b.c / b.h)) _ hh
    (-(a.c * b.c + a.s * b.s)) (by push_cast; field_simp; ring)
  have g5 := fold (b.c / b.h * (a.c / a.h) + b.s / b.h * (a.s / a.h)) _ hh (a.c * b.c + a.s * b.s)
    (by push_cast; field_simp)
  have g6 := fold (b.c / b.h * (a.s / a.h) - b.s / b.h * (a.c / a.h)) _ hh
    (-(a.c * b.s - a.s * b.c)) (by push_cast; field_simp; ring)
  have g7 := fold (-(b.s / b.h) * (a.c / a.h) + b.c / b.h * (a.s / a.h)) _ hh
    (-(a.c * b.s - a.s * b.c)) (by push_cast; field_simp; ring)
  have g8 := fold (-(b.s / b.h) * (a.s / a.h) - b.c / b.h * (a.c / a.h)) _ hh
    (-(a.c * b.c + a.s * b.s)) (by push_cast; field_simp; ring)
  have f1 := fold (X * (a.c / a.h) + Y * (a.s / a.h)) _ dh
    ((b.x - a.x) * a.c + (b.y - a.y) * a.s) (by rw [hX, hY]; push_cast; field_simp)
  have f2 := fold (X * -(a.s / a.h) + Y * (a.c / a.h)) _ dh
    ((b.y - a.y) * a.c - (b.x - a.x) * a.s) (by rw [hX, hY]; push_cast; field_simp; ring)
  have f3 := fold (-X * (b.c / b.h) + -Y * (b.s / b.h)) _ dh'
    (-((b.x - a.x) * b.c + (b.y - a.y) * b.s)) (by rw [hX, hY]; push_cast; field_simp; ring)
  have f4 := fold (-X * -(b.s / b.h) + -Y * (b.c / b.h)) _ dh'
    (-((b.y - a.y) * b.c - (b.x - a.x) * b.s)) (by rw [hX, hY]; push_cast; field_simp; ring)
  rw [abs_neg] at g4 g6 g7 g8 f3 f4
  rw [f1, g1, g2] at k1
  rw [f2, g3, g4] at k2
  rw [f3, g5, g6] at k3
  rw [f4, g7, g8] at k4
  simp only [apart, Bool.or_eq_true, decide_eq_true_eq] at H
  generalize |a.c * b.c + a.s * b.s| = A at *
  generalize |a.c * b.s - a.s * b.c| = B at *
  -- one direction, without fractions
  have no : ∀ (h1 h2 : ℤ) (M A' B' : ℤ), (0 : ℝ) < h1 → (0 : ℝ) < h2 → A' + B' = A + B →
      h1 * h2 = a.h * b.h → 2 * ((M : ℝ) / (d * h1)) < 1 + A' / (a.h * b.h) + B' / (a.h * b.h) →
      ¬ d * (a.h * b.h + A + B) ≤ 2 * h2 * M := fun h1 h2 M A' B' p1 p2 e1 e2 k hle => by
    have e2' : (h1 : ℝ) * h2 = a.h * b.h := by exact_mod_cast e2
    have e1' : (A' : ℝ) + B' = A + B := by exact_mod_cast e1
    have hle' : (d : ℝ) * (a.h * b.h + A + B) ≤ 2 * h2 * M := by exact_mod_cast hle
    rw [← e2'] at k hle'
    have pp := mul_pos p1 p2
    have := mul_lt_mul_of_pos_right k (mul_pos d0 pp)
    have t1 : 2 * ((M : ℝ) / (d * h1)) * (d * (h1 * h2)) = 2 * h2 * M := by field_simp
    have t2 : (1 + (A' : ℝ) / (h1 * h2) + B' / (h1 * h2)) * (d * (h1 * h2)) =
        d * (h1 * h2 + (A' + B')) := by field_simp; ring
    rw [t1, t2, e1'] at this
    linarith
  rcases H with ((H | H) | H) | H
  · exact no a.h b.h _ A B h0 h0' rfl rfl k1 H
  · exact no a.h b.h _ B A h0 h0' (add_comm _ _) rfl k2 H
  · exact no b.h a.h _ A B h0' h0 rfl (mul_comm _ _) k3 H
  · exact no b.h a.h _ B A h0' h0 (add_comm _ _) (mul_comm _ _) k4 H

end RatSquare

theorem apart_get {d : ℤ} : ∀ {l : List RatSquare}, allApart d l = true →
    ∀ i j : Fin l.length, i < j → (l.get i).apart d (l.get j) = true
  | a :: l, H, i, j, hij => by
    simp only [allApart, Bool.and_eq_true, List.all_eq_true] at H
    obtain ⟨j, rfl⟩ := Fin.exists_succ_eq.2 (Fin.ne_zero_of_lt hij)
    rcases Fin.eq_zero_or_eq_succ i with rfl | ⟨i, rfl⟩
    · exact H.1 _ (List.get_mem l j)
    · exact apart_get H.2 i j (Fin.succ_lt_succ_iff.1 hij)

/-- **A list that passes the check is a packing** in the square of side `L / d`. -/
theorem check_sound {d L : ℤ} {l : List RatSquare} (H : check d L l = true) :
    IsPacking l.length (L / d) (fun i => (l.get i).centre d) (fun i => (l.get i).angle) := by
  simp only [check, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at H
  obtain ⟨⟨hd, h1⟩, h2⟩ := H
  have fit : ∀ i, (l.get i).fits d L = true := fun i => h1 _ (List.get_mem l i)
  have hq : ∀ i, 0 < (l.get i).q := fun i => by
    have := fit i
    simp only [RatSquare.fits, Bool.and_eq_true, decide_eq_true_eq] at this
    exact this.1.1.1.1
  refine ⟨fun i => RatSquare.inside hd (fit i), fun i j hij => ?_⟩
  rcases lt_or_gt_of_ne hij with h | h
  · exact RatSquare.disjoint hd (hq i) (hq j) (apart_get h2 i j h)
  · exact (RatSquare.disjoint hd (hq j) (hq i) (apart_get h2 j i h)).symm

/-- A list that passes shows that so many squares fit in side `S`, if `S` is at least `L / d`. -/
theorem packs_of_check {d L : ℤ} {l : List RatSquare} (H : check d L l = true) {n : ℕ}
    (hn : l.length = n) {S : ℝ} (hS : (L : ℝ) / d ≤ S) : Packs n S := by
  subst hn
  have P := check_sound H
  exact ⟨_, _, fun i z hz => by
    obtain ⟨h1, h2, h3, h4⟩ := P.inside i hz
    exact ⟨h1, h2.trans hS, h3, h4.trans hS⟩, P.disjoint⟩

/-! Small tests: what must pass and what must be refused. Sides and centres are in tenths. -/

-- two squares side by side touch, and a tilted one with `cos θ = 4 / 5` just fits in side 1.4
example : check 10 20 [⟨5, 5, 0, 1⟩, ⟨15, 5, 0, 1⟩] = true := by decide +kernel
example : check 10 14 [⟨7, 7, 1, 3⟩] = true := by decide +kernel
-- overlap, one square twice, too small a side, a square past the lower wall, `q` not positive
example : check 10 20 [⟨5, 5, 0, 1⟩, ⟨14, 5, 0, 1⟩] = false := by decide +kernel
example : check 10 20 [⟨5, 5, 0, 1⟩, ⟨5, 5, 0, 1⟩] = false := by decide +kernel
example : check 10 13 [⟨7, 7, 1, 3⟩] = false := by decide +kernel
example : check 10 20 [⟨7, 6, 1, 3⟩] = false := by decide +kernel
example : check 10 20 [⟨5, 5, 0, 0⟩] = false := by decide +kernel
example : check 0 20 [] = false := by decide +kernel

end Theory
