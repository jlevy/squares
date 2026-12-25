import SqPack.Draft.R51Rail

namespace SqPack.Fast51

open Ticket51

structure End where
  den : ℕ
  bias : ℕ
  upW : Fin 2 → ℕ
  upE : Fin 2 → ℕ
  dnW : Fin 2 → ℕ
  dnE : Fin 2 → ℕ

structure Sample where
  center : ℕ
  offset : ℕ

def End.atEdge (params : End) (value : ℕ) : ℚ := ((value : ℚ)/params.den - params.bias)/10
def End.scale (params : End) (grid : ℕ) := 18*grid*params.den
def End.read (params : End) (grid value : ℕ) : ℚ := ((value : ℚ)/params.scale grid - params.bias)/10
def End.linear (params : End) (grid : ℕ) (sample : Sample) (left right : ℕ) :=
  18*params.den*sample.center + (18*grid-sample.offset)*left + sample.offset*right
def Sample.cx (sample : Sample) (grid : ℕ) : ℚ := (sample.center : ℚ)/(10*grid)
def Sample.dx (sample : Sample) (grid : ℕ) : ℚ := ((sample.offset : ℚ)/grid-9)/10
def ratio (sample : Sample) (grid : ℕ) : ℚ := (sample.offset : ℚ)/(18*grid)
def blend (weight low high : ℚ) := (1-weight)*low + weight*high

def chord (side off turn : ℚ) : Fin 2 → ℚ := ![secQ side (10*off) turn/10, cscQ side (10*off) turn/10]

def Calibrated (params : End) (turn : ℚ) (fee : Fin 3 → ℚ) : Prop :=
  0 < params.den ∧ fee 0 = 0 ∧ ∀ idx : Fin 2,
    params.atEdge (params.upW idx) ≤ chord 5 (-9/10) turn idx - fee idx.succ ∧
    params.atEdge (params.upE idx) ≤ chord 5 (9/10) turn idx - fee idx.succ ∧
    chord (-5) (-9/10) turn idx + fee idx.succ ≤ params.atEdge (params.dnW idx) ∧
    chord (-5) (9/10) turn idx + fee idx.succ ≤ params.atEdge (params.dnE idx)

instance (params : End) (turn : ℚ) (fee : Fin 3 → ℚ) : Decidable (Calibrated params turn fee) := by
  unfold Calibrated; infer_instance

theorem ratio_range (grid : ℕ) (positive : 0 < grid) (sample : Sample) (short : sample.offset ≤ 18*grid) :
    0 ≤ ratio sample grid ∧ ratio sample grid ≤ 1 := by
  unfold ratio
  have denom : (0 : ℚ) < 18*(grid : ℚ) := by positivity
  constructor
  · positivity
  · apply (div_le_iff₀ denom).mpr; simpa using (show (sample.offset : ℚ) ≤ ↑(18*grid : ℕ) by exact_mod_cast short)

theorem linear_value (params : End) (grid : ℕ) (positive : 0 < grid) (valid : 0 < params.den)
    (sample : Sample) (short : sample.offset ≤ 18*grid) (first last : ℕ) :
    params.read grid (params.linear grid sample first last) = sample.cx grid +
      blend (ratio sample grid) (params.atEdge first) (params.atEdge last) := by
  unfold End.read End.linear End.scale Sample.cx blend ratio End.atEdge
  push_cast [Nat.cast_sub short]
  field_simp
  <;> ring

theorem chord_blend (side turn fee : ℚ) (grid : ℕ) (positive : 0 < grid) (sample : Sample) (idx : Fin 2) :
    blend (ratio sample grid) (chord side (-9/10) turn idx + fee) (chord side (9/10) turn idx + fee) =
      chord side (sample.dx grid) turn idx + fee := by
  fin_cases idx <;> simp [chord,secQ,cscQ,blend,ratio,Sample.dx,div_eq_mul_inv] <;> ring

theorem blend_le {weight a b c d : ℚ} (low : 0 ≤ weight) (high : weight ≤ 1) (one : a ≤ c) (two : b ≤ d) :
    blend weight a b ≤ blend weight c d := add_le_add (mul_le_mul_of_nonneg_left one (sub_nonneg.mpr high))
      (mul_le_mul_of_nonneg_left two low)

theorem upper_line (params : End) (turn : ℚ) (fee : Fin 3 → ℚ) (cal : Calibrated params turn fee)
    (grid : ℕ) (positive : 0 < grid) (sample : Sample) (short : sample.offset ≤ 18*grid) (idx : Fin 2) :
    params.read grid (params.linear grid sample (params.upW idx) (params.upE idx)) ≤
      sample.cx grid + chord 5 (sample.dx grid) turn idx - fee idx.succ := by
  have good := cal.2.2 idx
  obtain ⟨low,high⟩ := ratio_range grid positive sample short
  have bound := blend_le low high good.1 good.2.1
  simp only [sub_eq_add_neg, chord_blend _ _ _ _ positive] at bound
  rw [linear_value params grid positive cal.1 sample short]
  linarith only [bound]

theorem lower_line (params : End) (turn : ℚ) (fee : Fin 3 → ℚ) (cal : Calibrated params turn fee)
    (grid : ℕ) (positive : 0 < grid) (sample : Sample) (short : sample.offset ≤ 18*grid) (idx : Fin 2) :
    sample.cx grid + chord (-5) (sample.dx grid) turn idx + fee idx.succ ≤
      params.read grid (params.linear grid sample (params.dnW idx) (params.dnE idx)) := by
  have good := cal.2.2 idx
  obtain ⟨low,high⟩ := ratio_range grid positive sample short
  have bound := blend_le low high good.2.2.1 good.2.2.2
  rw [chord_blend _ _ _ _ positive] at bound
  rw [linear_value params grid positive cal.1 sample short]
  linarith only [bound]

#print axioms linear_value
#print axioms chord_blend
#print axioms upper_line
#print axioms lower_line

end SqPack.Fast51
