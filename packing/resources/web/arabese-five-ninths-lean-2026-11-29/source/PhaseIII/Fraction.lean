module

public import PhaseIII.Forcing
public import Mathlib.Analysis.SpecialFunctions.Complex.Log

@[expose] public section

open Complex PackingAudit Set MeasureTheory

namespace PackingPhaseIII

theorem wall_mismatch {δ : ℝ} (hd : 0<δ) (hh : δ≤1/2) :
    ∃ e : ℝ, 0<e ∧ ∀ L : ℝ, δ≤Int.fract L → Int.fract L≤1-δ → e≤‖cexp (frequencyL L)-1‖ := by
  let f := fun x : ℝ => ‖cexp (frequencyL x)-1‖
  have cont : Continuous f := by dsimp [f,frequencyL]; fun_prop
  obtain ⟨x,hx,hmin⟩ := isCompact_Icc.exists_isMinOn (nonempty_Icc.mpr (show δ≤1-δ by linarith)) cont.continuousOn
  have formula (t : ℝ) : frequencyL t=(t:ℂ)*(2*Real.pi*I) := by dsimp [frequencyL,iw,freq]; push_cast; ring
  have pos : 0<f x := by
    apply norm_pos_iff.mpr (sub_ne_zero.mpr _)
    intro one
    obtain ⟨k,eq⟩ := Complex.exp_eq_one_iff.mp one
    rw [formula] at eq
    have nz : (2*(Real.pi:ℂ)*I)≠0 := mul_ne_zero (mul_ne_zero (by norm_num) (Complex.ofReal_ne_zero.mpr Real.pi_ne_zero)) I_ne_zero
    have y : (x:ℂ)=(k:ℂ) := mul_right_cancel₀ nz eq
    have r : x=(k:ℝ) := by exact_mod_cast y
    have left : (0:ℤ)<k := by exact_mod_cast (show (0:ℝ)<(k:ℝ) by linarith [hx.1])
    have right : k<(1:ℤ) := by exact_mod_cast (show (k:ℝ)<(1:ℝ) by linarith [hx.2])
    omega
  refine ⟨f x,pos,fun L a b => ?_⟩
  have eq : f L=f (Int.fract L) := by
    have split : frequencyL L=(⌊L⌋:ℂ)*(2*Real.pi*I)+frequencyL (Int.fract L) := by
      rw [formula,formula,←add_mul,←Complex.ofReal_intCast,←Complex.ofReal_add,Int.floor_add_fract]
    simp [f,split,Complex.exp_add,Complex.exp_int_mul_two_pi_mul_I]
  change _≤f L; rw [eq]; exact hmin ⟨a,b⟩

end PackingPhaseIII
