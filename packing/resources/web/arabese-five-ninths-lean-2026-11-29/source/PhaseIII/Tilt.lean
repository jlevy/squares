module

public import PhaseIII.Wall
public import PhaseIII.Symbols

@[expose] public section

open PackingAudit MeasureTheory Complex Real

namespace PackingPhaseIII

/-- A quarter-turn-invariant scalar measuring rotation from the axes. Its
square is the common leading coefficient of the three recentered characters. -/
noncomputable def tilt (q : Tile) : ℝ := ‖q.direction^4-1‖/4

theorem tilt_nonneg (q : Tile) : 0≤tilt q := by unfold tilt; positivity

theorem tilt_coordinates (q : Tile) : tilt q=|q.direction.re*q.direction.im| := by
  let z := q.direction
  have e : z^4-1 = z^2*(z^2-starRingEnd ℂ (z^2)) := by
    rw [map_pow]
    have one : (z*starRingEnd ℂ z)^2=1 := by rw [rotation_inv q]; norm_num
    linear_combination (norm := ring_nf) one
  have im : (z^2).im=2*(z.re*z.im) := by rw [pow_two,Complex.mul_im]; ring
  change ‖z^4-1‖/4=|z.re*z.im|
  rw [e,Complex.sub_conj,im,norm_mul,norm_pow,show ‖z‖=1 from q.unit,norm_mul,Complex.norm_I,
    Complex.norm_real,Real.norm_eq_abs,abs_mul,abs_mul]
  norm_num; ring

theorem tilt_le_half (q : Tile) : tilt q≤1/2 := by
  have he := norm_sub_le (q.direction^4) 1
  rw [norm_pow,q.unit,one_pow,norm_one] at he
  unfold tilt; linarith

theorem tilt_diff (q t : Tile) : |tilt q-tilt t| ≤ ‖q.direction^4-t.direction^4‖/4 := by
  rw [tilt,tilt,←sub_div,abs_div,abs_of_pos (by norm_num : (0:ℝ)<4)]
  gcongr
  calc _ ≤ ‖(q.direction^4-1) - (t.direction^4-1)‖ := abs_norm_sub_norm_le _ _
       _ = _ := congrArg norm (by ring)

theorem tilt_pair {L : ℝ} {n : ℕ} (P : Packing L n) (p q : Fin n)
    (near : ‖(P.tile q).center-(P.tile p).center‖ ≤ 3) :
    |tilt (P.tile p)-tilt (P.tile q)| ≤ (corridorCost 144/4)*volume.real (localVoid P (P.tile p).center) := by
  have h := paired_local_rigidity P p q near
  linarith [tilt_diff (P.tile p) (P.tile q)]

theorem tilt_wall {L : ℝ} {n : ℕ} (P : Packing L n) (p : Fin n) (w : Wall)
    (near : w.margin L (P.tile p).center ≤ 5/2) :
    tilt (P.tile p) ≤ (corridorCost 144/4)*volume.real (localVoid P (P.tile p).center) := by
  have h := wall_local_rigidity P p w near
  unfold tilt; linarith

/-- Signed Fourier-symbol expansions in the same scalar directly controlled
by local geometric waste. No trigonometric angle or choice of branch occurs. -/
theorem tilt_symbols (q : Tile) (can : |q.direction.im|≤q.direction.re) (small : tilt q≤1/16) :
    let c := q.direction.re
    let s := q.direction.im
    let t := tilt q
    |-(sinc (π*c)*sinc (π*s))+t^2/2| ≤ 240*t^3 ∧
    |sinc (π*(c+s))*sinc (π*(c-s))+t^2| ≤ 1850*t^3 := by
  intro c s t
  have unit : c^2+s^2=1 := by
    have H := Complex.sq_norm q.direction
    rw [q.unit] at H
    simpa [Complex.normSq_apply,pow_two,c,s] using H.symm
  change |s|≤c at can
  have c0 : 0≤c := (abs_nonneg s).trans can
  have c1 : c≤1 := by nlinarith [sq_nonneg s,sq_nonneg (c-1)]
  have cl : 1/2≤c := by
    have ss := mul_self_le_mul_self (abs_nonneg s) can
    rw [←sq,sq_abs] at ss
    by_contra! he
    nlinarith [mul_nonneg (sub_nonneg.mpr he.le) (show 0≤1/2+c by linarith)]
  have eq : t=c*|s| := by dsimp [t,c,s]; rw [tilt_coordinates,abs_mul,abs_of_nonneg c0]
  have sb : |s|≤2*t := by rw [eq]; nlinarith [mul_le_mul_of_nonneg_right cl (abs_nonneg s)]
  have t0 : 0≤t := tilt_nonneg _
  change t≤1/16 at small
  let b := 1-c
  have b0 : 0≤b := sub_nonneg.mpr c1
  have bs : b ≤ |s|^2 := by rw [sq_abs]; dsimp [b]; nlinarith [mul_nonneg c0 b0]
  have b4 : b≤4*t^2 := by
    have H := mul_self_le_mul_self (abs_nonneg s) sb
    nlinarith
  have bs' : b≤|s| := by nlinarith [mul_nonneg (abs_nonneg s) (show 0≤1-|s| by linarith)]
  have identity : 2*b-t^2=b^2*(c^2+2*c+2) := by
    rw [eq,mul_pow,sq_abs]
    dsimp [b]
    linear_combination (norm := ring_nf) -c^2*unit
  have c5 : c^2+2*c+2≤5 := by nlinarith [mul_nonneg c0 b0]
  have cubic : b*|s|≤8*t^3 := by
    nlinarith [mul_le_mul b4 sb (abs_nonneg s) (by positivity : (0:ℝ)≤4*t^2)]
  have dc : 0≤2*b-t^2 := by rw [identity]; positivity
  have db : 2*b-t^2≤40*t^3 := by
    rw [identity]
    nlinarith [mul_le_mul_of_nonneg_left c5 (sq_nonneg b),mul_le_mul_of_nonneg_left bs' b0]
  obtain ⟨A,B⟩ := symbol_bounds unit c0 (by linarith)
  change |_ + b| ≤ 26*b*|s| at A
  change |_ + 2*b| ≤ 220*b*|s| at B
  rw [abs_le] at A B
  constructor <;> rw [abs_le] <;> constructor <;> linarith [A.1,A.2,B.1,B.2,pow_nonneg t0 3]

end PackingPhaseIII
