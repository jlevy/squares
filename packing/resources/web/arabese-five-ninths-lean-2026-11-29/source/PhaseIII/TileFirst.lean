module

public import PhaseIII.TileModes

@[expose] public section

open Set Complex PackingAudit MeasureTheory Real
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def axisVector (b : Bool) : ℂ := if b then 1 else I
noncomputable def coord (b : Bool) (z : ℂ) : ℝ := if b then z.re else z.im
noncomputable def iw : ℂ := (freq:ℂ)*I
noncomputable def Mode.first (p : Mode) (b : Bool) : ℂ :=
  match p,b with | .horizontal,true | .vertical,false => iw⁻¹ | _,_ => 0

private noncomputable def A0 (a : ℝ) := ∫ x in -(1/2:ℝ)..1/2, character (a*x)
private noncomputable def A1 (a : ℝ) := ∫ x in -(1/2:ℝ)..1/2, (x:ℂ)*character (a*x)

theorem iw_ne : iw≠0 := mul_ne_zero (Complex.ofReal_ne_zero.mpr (by dsimp [freq]; positivity)) Complex.I_ne_zero

private theorem zero_masses : A0 0=1 ∧ A0 freq=0 := by
  have h (a : ℝ) : A0 a=(sinc (a/2):ℂ) := by
    simpa only [A0,character,mul_comm a] using unitSymbol a
  rw [h,h]; simp [freq,sinc_of_ne_zero Real.pi_ne_zero]

private theorem first_at_root : A1 freq= -iw⁻¹ := by
  let χ := fun x : ℝ => character (freq*x)
  have repr (x : ℝ) : χ x=cexp (iw*x) := by dsimp [χ,character,iw]; push_cast; congr 1; ring
  have deriv (x : ℝ) : HasDerivAt χ (iw*χ x) x := by
    simp_rw [funext repr]
    rw [mul_comm iw (cexp _)]
    apply (Complex.hasDerivAt_exp _).comp x
    simpa using ((hasDerivAt_id (x:ℂ)).const_mul iw).comp_ofReal
  have cχ : Continuous χ := continuous_iff_continuousAt.mpr fun x => (deriv x).continuousAt
  have cc : Continuous (fun x => iw*χ x) := continuous_const.mul cχ
  have H := intervalIntegral.integral_deriv_mul_eq_sub (a:= -(1/2:ℝ)) (b:=1/2)
    (fun x _ => ((hasDerivAt_id (x:ℂ)).comp_ofReal : HasDerivAt (fun a : ℝ => (a:ℂ)) 1 x)) (fun x _ => deriv x)
    (continuous_const.intervalIntegrable _ _) (cc.intervalIntegrable _ _)
  have cont : Continuous (fun x : ℝ => (x:ℂ)*(iw*χ x)) := by fun_prop
  simp only [one_mul,id_eq] at H
  rw [intervalIntegral.integral_add (cχ.intervalIntegrable _ _) (cont.intervalIntegrable _ _)] at H
  have eq (x : ℝ) : (x:ℂ)*(iw*χ x)=iw*((x:ℂ)*χ x) := by ring
  simp_rw [eq,intervalIntegral.integral_const_mul] at H
  have top : χ (1/2)= -1 := by
    change character (freq*(1/2))=_
    rw [show freq*(1/2)=π by dsimp [freq]; ring]; exact Complex.exp_pi_mul_I
  have bot : χ (-(1/2))= -1 := by
    change character (freq* -(1/2))=_
    rw [show freq* -(1/2)= -π by dsimp [freq]; ring]
    simp [character,neg_mul,Complex.exp_neg,Complex.exp_pi_mul_I]
  change A0 freq+iw*A1 freq= _ at H
  rw [zero_masses.2,top,bot] at H
  norm_num at H
  apply (mul_left_cancel₀ iw_ne)
  rw [mul_neg,mul_inv_cancel₀ iw_ne]; exact H

private theorem aligned_value (p : Mode) (b : Bool) :
    firstMoment p.vector (axisVector b) 1 norm_one=(p.sign:ℂ)*p.first b := by
  let a := p.vector.re
  let d := p.vector.im
  let f := fun x y : ℝ => character (a*x)*character (d*y)
  let D := fun x : ℝ => ∫ y in -(1/2:ℝ)..1/2, if b then ((x:ℂ)*character (a*x))*character (d*y)
           else character (a*x)*((y:ℂ)*character (d*y))
  have base : firstMoment p.vector (axisVector b) 1 norm_one = ∫ x in -(1/2:ℝ)..1/2, D x := by
    rw [firstMoment,actual_tile_integral _ _ (by unfold momentIntegrand frequency character; fun_prop)]
    apply intervalIntegral.integral_congr
    intro x _
    apply intervalIntegral.integral_congr
    intro y _
    cases b <;> simp [axisVector,D,centerTile,Tile.point,momentIntegrand,frequency,a,d,character_add] <;> ring
  rw [base]
  cases b
  · change (∫ x in -(1/2:ℝ)..1/2, ∫ y in -(1/2:ℝ)..1/2, character (a*x)*((y:ℂ)*character (d*y)))=_
    simp_rw [intervalIntegral.integral_const_mul]
    rw [intervalIntegral.integral_mul_const]
    change A0 a*A1 d=_
    cases p <;> simp [a,d,Mode.vector,Mode.first,Mode.sign,zero_masses.1,zero_masses.2,first_at_root]
  · change (∫ x in -(1/2:ℝ)..1/2, ∫ y in -(1/2:ℝ)..1/2, ((x:ℂ)*character (a*x))*character (d*y))=_
    simp_rw [intervalIntegral.integral_const_mul]
    rw [intervalIntegral.integral_mul_const]
    change A1 a*A0 d=_
    cases p <;> simp [a,d,Mode.vector,Mode.first,Mode.sign,zero_masses.1,zero_masses.2,first_at_root]

private theorem translated_firstMoment (p : Mode) (b : Bool) (q : Tile) :
    (∫ z in q.closed, (coord b (z-q.center):ℂ)*p.carrier z)=
      p.carrier q.center*firstMoment p.vector (axisVector b) q.direction q.unit := by
  have cont : Continuous (fun z => (coord b (z-q.center):ℂ)*p.carrier z) := by
    cases b <;> simp only [coord,Bool.false_eq_true,ite_false,ite_true,Mode.carrier,frequency,character] <;> fun_prop
  rw [actual_tile_integral q _ cont,firstMoment,actual_tile_integral _ _ (by unfold momentIntegrand frequency character; fun_prop)]
  rw [←intervalIntegral.integral_const_mul]
  apply intervalIntegral.integral_congr
  intro x _
  dsimp only
  rw [←intervalIntegral.integral_const_mul]
  apply intervalIntegral.integral_congr
  intro y _
  simp only [Tile.point,add_sub_cancel_left,Mode.carrier,frequency_add,character_add,centerTile,zero_add,momentIntegrand]
  cases b <;> simp [coord,axisVector,frequency] <;> ring

/-- Both projected first moments of all three recentered characters on
actual tiles. The constant depends on frequency only. -/
theorem first_symbol (p : Mode) (b : Bool) (q : Tile) :
    ‖(∫ z in q.inside, (coord b (z-q.center):ℂ)*p.carrier z)-p.phase q*p.first b‖ ≤
      4*(1+2*coeff p.vector)*tilt q := by
  obtain ⟨t,center,closed,_,phase,can⟩ := canonical_tile_phase q
  have te : tilt t=tilt q := by simp [tilt,phase]
  rw [setIntegral_congr_set (f:=fun z => (coord b (z-q.center):ℂ)*p.carrier z) (interior_ae_closed q),←closed,←center,
    translated_firstMoment]
  have signSq : (p.sign:ℂ)*(p.sign:ℂ)=1 := by cases p <;> norm_num [Mode.sign]
  have eq : p.phase q*p.first b = p.carrier t.center*firstMoment p.vector (axisVector b) 1 norm_one := by
    rw [aligned_value,center,Mode.phase]; ring
  rw [eq,←mul_sub,norm_mul,mode_carrier_norm,one_mul]
  have H := first_moment_bound p.vector (axisVector b) t.direction t.unit
  have one : coeff (axisVector b)=1 := by cases b <;> simp [coeff,axisVector]
  rw [one,one_mul] at H
  have pos : 0≤1+2*coeff p.vector := by dsimp [coeff]; positivity
  have dist := canonical_distance t can
  rw [te] at dist
  nlinarith [mul_le_mul_of_nonneg_left dist pos]

end PackingPhaseIII
