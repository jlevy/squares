module

public import Audit
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

@[expose] public section

open Real

namespace PackingPhaseIII

private theorem sinc_close_pos (x : ℝ) (hx : 0 ≤ x) : |sinc x-1| ≤ 2*x := by
  rw [abs_of_nonpos (sub_nonpos.mpr (sinc_le_one x))]
  by_cases h : x ≤ 1
  · rcases hx.eq_or_lt with he|he
    · simp [← he]
    · rw [sinc_of_ne_zero he.ne']
      have p := (sin_gt_sub_cube he).le
      have h3 := mul_le_mul_of_nonneg_left h (sq_nonneg x)
      have h2 := mul_le_mul_of_nonneg_left h hx
      have r : 1-2*x ≤ sin x / x := (le_div_iff₀ he).mpr (by nlinarith)
      linarith
  · linarith [neg_one_le_sinc x]

theorem sinc_close (x : ℝ) : |sinc x - 1| ≤ 2*|x| := by
  rcases le_total 0 x with h|h
  · simpa [abs_of_nonneg h] using sinc_close_pos x h
  · simpa [abs_of_nonpos h] using sinc_close_pos (-x) (neg_nonneg.mpr h)

/-- Factor out the simple zero of sinc at frequency one. -/
noncomputable def rootFactor (u : ℝ) := sinc (π*u)/(1+u)

theorem root_identity (u : ℝ) (hu : 1+u ≠ 0) :
    sinc (π*(1+u)) = -u * rootFactor u := by
  by_cases h : u = 0
  · simp [h, sinc_of_ne_zero Real.pi_ne_zero]
  rw [sinc_of_ne_zero (mul_ne_zero Real.pi_ne_zero hu), rootFactor,
    sinc_of_ne_zero (mul_ne_zero Real.pi_ne_zero h)]
  rw [show sin (π*(1+u)) = -sin (π*u) by rw [show π*(1+u) = π*u+π by ring, sin_add_pi]]
  field_simp [Real.pi_ne_zero, hu, h]

private theorem root_bounds {u : ℝ} (hu : |u| ≤ 1/2) :
    |rootFactor u| ≤ 2 ∧ |rootFactor u-1| ≤ 18*|u| := by
  have hp : 0 < 1+u := by linarith [(abs_le.mp hu).1]
  have hp2 : 1/2 ≤ 1+u := by linarith [(abs_le.mp hu).1]
  constructor
  · rw [rootFactor, abs_div, abs_of_pos hp, div_le_iff₀ hp]
    linarith [abs_sinc_le_one (π*u)]
  · rw [rootFactor, div_sub_one hp.ne', abs_div, abs_of_pos hp, div_le_iff₀ hp]
    have he := sinc_close (π*u)
    rw [abs_mul, abs_of_pos pi_pos] at he
    have ht := abs_sub (sinc (π*u)-1) u
    rw [show sinc (π*u)-(1+u) = (sinc (π*u)-1)-u by ring]
    nlinarith [mul_le_mul_of_nonneg_right Real.pi_le_four (abs_nonneg u),
      mul_le_mul_of_nonneg_right hp2 (abs_nonneg u)]

/-- Actual two projected frequencies of a unit edge (c,s). Errors use 1-c,
which is nonnegative and at most s². Both signs of the transverse slope occur. -/
theorem symbol_bounds {c s : ℝ} (hunit : c^2+s^2=1) (hc : 0 ≤ c) (hs : |s| ≤ 1/8) :
    |-(sinc (π*c) * sinc (π*s)) + (1-c)| ≤ 26*(1-c)*|s| ∧
    |sinc (π*(c+s))*sinc (π*(c-s)) + 2*(1-c)| ≤ 220*(1-c)*|s| := by
  let b := 1-c
  have hc1 : c ≤ 1 := by nlinarith [sq_nonneg s, sq_nonneg (c-1)]
  have hb : 0 ≤ b := sub_nonneg.mpr hc1
  have hb2 : b ≤ s^2 := by dsimp [b]; nlinarith [mul_nonneg hc (sub_nonneg.mpr hc1)]
  have hbs : b ≤ |s| := by
    have h := mul_le_mul_of_nonneg_right (show |s| ≤ 1 by linarith) (abs_nonneg s)
    rw [← sq, sq_abs, one_mul] at h
    exact hb2.trans h
  let p := s-b
  let m := -s-b
  have hp : |p| ≤ 2*|s| := by
    have h := abs_sub s b; rw [abs_of_nonneg hb] at h; dsimp [p]; linarith
  have hm : |m| ≤ 2*|s| := by
    have h := abs_sub (-s) b; rw [abs_neg, abs_of_nonneg hb] at h; dsimp [m]; linarith
  have hb' : |-b| ≤ 1/2 := by rw [abs_neg, abs_of_nonneg hb]; linarith
  have hp' : |p| ≤ 1/2 := by linarith
  have hm' : |m| ≤ 1/2 := by linarith
  have nz {v : ℝ} (h : |v| ≤ 1/2) : 1+v ≠ 0 := by linarith [(abs_le.mp h).1]
  have B := root_bounds hb'
  rw [abs_neg, abs_of_nonneg hb] at B
  have P := root_bounds hp'
  have M := root_bounds hm'
  have near (a d : ℝ) : |a*d-1| ≤ |a-1| * |d| + |d-1| := by
    rw [show a*d-1 = (a-1)*d+(d-1) by ring]
    simpa [abs_mul] using abs_add_le ((a-1)*d) (d-1)
  constructor
  · rw [show c = 1+(-b) by dsimp [b]; ring, root_identity _ (nz hb')]
    rw [show -(- -b * rootFactor (-b) * sinc (π*s)) + (1-(1+ -b)) =
      (-b)*(rootFactor (-b)*sinc (π*s)-1) by ring, abs_mul, abs_neg, abs_of_nonneg hb]
    have h := near (rootFactor (-b)) (sinc (π*s))
    have hsinc := sinc_close (π*s)
    rw [abs_mul, abs_of_pos pi_pos] at hsinc
    have aux := mul_le_mul B.2 (abs_sinc_le_one (π*s)) (abs_nonneg _) (by positivity)
    have bound : |rootFactor (-b)*sinc (π*s)-1| ≤ 26*|s| := by
      nlinarith [mul_le_mul_of_nonneg_right Real.pi_le_four (abs_nonneg s)]
    nlinarith [mul_le_mul_of_nonneg_left bound hb]
  · have e : p*m = -(2*c*b) := by dsimp [p,m,b]; nlinarith
    rw [show c+s=1+p by dsimp [p,b]; ring, show c-s=1+m by dsimp [m,b]; ring,
      root_identity _ (nz hp'), root_identity _ (nz hm')]
    change |(-p * rootFactor p)*(-m * rootFactor m) + 2*b| ≤ 220*b*|s|
    rw [show (-p * rootFactor p)*(-m * rootFactor m) + 2*b =
      p*m*(rootFactor p*rootFactor m)+2*b by ring, e]
    have hmul := near (rootFactor p) (rootFactor m)
    have hprod := mul_le_mul P.2 M.1 (abs_nonneg _) (by positivity)
    have e1 : |rootFactor p*rootFactor m-1| ≤ 108*|s| := by linarith
    have ee : |c*(rootFactor p*rootFactor m)-1| ≤ 109*|s| := by
      have h := near (rootFactor p*rootFactor m) c
      have hcabs : |c-1|=b := by rw [abs_of_nonpos (sub_nonpos.mpr hc1)]; dsimp [b]; ring
      rw [abs_of_nonneg hc, hcabs, mul_comm (rootFactor p*rootFactor m) c] at h
      nlinarith [mul_le_mul_of_nonneg_left hc1 (abs_nonneg (rootFactor p*rootFactor m-1))]
    rw [show -(2*c*b)*(rootFactor p*rootFactor m)+2*b =
      (-2*b)*(c*(rootFactor p*rootFactor m)-1) by ring, abs_mul, abs_mul,
      abs_of_nonneg hb]
    norm_num
    nlinarith [mul_le_mul_of_nonneg_left ee hb, mul_nonneg hb (abs_nonneg s)]

end PackingPhaseIII
