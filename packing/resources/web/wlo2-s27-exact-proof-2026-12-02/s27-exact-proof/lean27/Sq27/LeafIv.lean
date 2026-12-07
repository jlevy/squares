import Mathlib
import SqLeaf27

/-!
Interval calculus for the leaf test (`SqLeaf27`): `Iv.Mem a x` says the real `x` lies in the rational
interval `a`; the operations of `SqLeaf27.Iv` preserve membership.
-/

namespace Sq27

open SqLeaf27

/-- The real `x` lies in the interval `a`. -/
def Iv.Mem (a : Iv) (x : ℝ) : Prop := (a.lo : ℝ) ≤ x ∧ x ≤ (a.hi : ℝ)

theorem cast_qmin (a b : Rat) : ((qmin a b : Rat) : ℝ) = min (a : ℝ) (b : ℝ) := by
  unfold qmin
  split_ifs with h
  · rw [min_eq_left (by exact_mod_cast h)]
  · rw [min_eq_right (by exact_mod_cast (not_le.1 h).le)]

theorem cast_qmax (a b : Rat) : ((qmax a b : Rat) : ℝ) = max (a : ℝ) (b : ℝ) := by
  unfold qmax
  split_ifs with h
  · rw [max_eq_right (by exact_mod_cast h)]
  · rw [max_eq_left (by exact_mod_cast (not_le.1 h).le)]

theorem Iv.pt_mem (q : Rat) : Iv.Mem (Iv.pt q) (q : ℝ) := ⟨le_rfl, le_rfl⟩

theorem Iv.add_mem {a b : Iv} {x y : ℝ} (hx : Iv.Mem a x) (hy : Iv.Mem b y) :
    Iv.Mem (a.add b) (x + y) := by
  refine ⟨?_, ?_⟩ <;> simp only [Iv.add] <;> push_cast <;> linarith [hx.1, hx.2, hy.1, hy.2]

theorem Iv.sub_mem {a b : Iv} {x y : ℝ} (hx : Iv.Mem a x) (hy : Iv.Mem b y) :
    Iv.Mem (a.sub b) (x - y) := by
  refine ⟨?_, ?_⟩ <;> simp only [Iv.sub] <;> push_cast <;> linarith [hx.1, hx.2, hy.1, hy.2]

theorem min4_le_mul {x y a b c d : ℝ} (hx1 : a ≤ x) (hx2 : x ≤ b) (hy1 : c ≤ y) (hy2 : y ≤ d) :
    min (min (a * c) (a * d)) (min (b * c) (b * d)) ≤ x * y := by
  rcases le_total 0 y with hy | hy
  · have h1 : a * y ≤ x * y := mul_le_mul_of_nonneg_right hx1 hy
    rcases le_total 0 a with ha | ha
    · have h2 : a * c ≤ a * y := mul_le_mul_of_nonneg_left hy1 ha
      calc _ ≤ a * c := by
            exact (min_le_left _ _).trans (min_le_left _ _)
        _ ≤ x * y := by linarith
    · have h2 : a * d ≤ a * y := mul_le_mul_of_nonpos_left hy2 ha
      calc _ ≤ a * d := (min_le_left _ _).trans (min_le_right _ _)
        _ ≤ x * y := by linarith
  · have h1 : b * y ≤ x * y := mul_le_mul_of_nonpos_right hx2 hy
    rcases le_total 0 b with hb | hb
    · have h2 : b * c ≤ b * y := mul_le_mul_of_nonneg_left hy1 hb
      calc _ ≤ b * c := (min_le_right _ _).trans (min_le_left _ _)
        _ ≤ x * y := by linarith
    · have h2 : b * d ≤ b * y := mul_le_mul_of_nonpos_left hy2 hb
      calc _ ≤ b * d := (min_le_right _ _).trans (min_le_right _ _)
        _ ≤ x * y := by linarith

theorem mul_le_max4 {x y a b c d : ℝ} (hx1 : a ≤ x) (hx2 : x ≤ b) (hy1 : c ≤ y) (hy2 : y ≤ d) :
    x * y ≤ max (max (a * c) (a * d)) (max (b * c) (b * d)) := by
  have h := min4_le_mul (x := -x) (y := y) (a := -b) (b := -a) (c := c) (d := d)
    (by linarith) (by linarith) hy1 hy2
  have e1 : min (min (-b * c) (-b * d)) (min (-a * c) (-a * d)) =
      -max (max (a * c) (a * d)) (max (b * c) (b * d)) := by
    simp only [neg_mul, min_neg_neg]
    rw [max_comm (max (b * c) (b * d)) (max (a * c) (a * d))]
  rw [e1] at h
  linarith

theorem Iv.mul_mem {a b : Iv} {x y : ℝ} (hx : Iv.Mem a x) (hy : Iv.Mem b y) :
    Iv.Mem (a.mul b) (x * y) := by
  obtain ⟨hx1, hx2⟩ := hx
  obtain ⟨hy1, hy2⟩ := hy
  constructor
  · simp only [Iv.mul, cast_qmin]
    simpa only [Rat.cast_mul] using min4_le_mul hx1 hx2 hy1 hy2
  · simp only [Iv.mul, cast_qmax]
    simpa only [Rat.cast_mul] using mul_le_max4 hx1 hx2 hy1 hy2

theorem Iv.abs_le_absMax {a : Iv} {x : ℝ} (hx : Iv.Mem a x) : |x| ≤ (a.absMax : ℝ) := by
  simp only [Iv.absMax, cast_qmax]
  push_cast
  rw [abs_le]
  constructor
  · exact le_trans (neg_le_neg_iff.mpr (le_max_left _ _)) (by linarith [hx.1])
  · exact le_trans hx.2 (le_max_right _ _)

end Sq27
