module

public import PhaseIII.PhysicalMoments

@[expose] public section

open Set Complex PackingAudit MeasureTheory Real
open scoped BigOperators

namespace PackingPhaseIII

inductive Mode where | horizontal | vertical | diagonal deriving DecidableEq

instance : Fintype Mode where
  elems := {.horizontal, .vertical, .diagonal}
  complete p := by cases p <;> simp

noncomputable def freq := 2*Real.pi
noncomputable def Mode.vector (p : Mode) : ℂ := match p with
  | .horizontal => ⟨freq,0⟩ | .vertical => ⟨0,freq⟩ | .diagonal => ⟨freq,freq⟩
noncomputable def Mode.sign (p : Mode) : ℝ := match p with
  | .horizontal | .vertical => -1 | .diagonal => 1
noncomputable def Mode.factor (p : Mode) : ℝ := match p with
  | .horizontal | .vertical => 1/2 | .diagonal => 1
noncomputable def Mode.carrier (p : Mode) (z : ℂ) := character (frequency p.vector z)
noncomputable def Mode.phase (p : Mode) (q : Tile) := (p.sign:ℂ)*p.carrier q.center

theorem mode_carrier_norm (p : Mode) (x : ℂ) : ‖p.carrier x‖=1 := char_norm _

theorem mode_phase_norm (p : Mode) (q : Tile) : ‖p.phase q‖=1 := by
  rw [Mode.phase,norm_mul,mode_carrier_norm,mul_one]; cases p <;> norm_num [Mode.sign]

theorem frequency_add (p z w : ℂ) : frequency p (z+w)=frequency p z+frequency p w := by unfold frequency; simp; ring

theorem character_add (x y : ℝ) : character (x+y)=character x*character y := by simp [character,add_mul,Complex.exp_add]

theorem mode_phase_eq (q : Tile) :
    Mode.horizontal.phase q=xPhase q ∧ Mode.vertical.phase q=yPhase q ∧
    Mode.diagonal.phase q=xPhase q*yPhase q := by
  have shift (x : ℝ) : character (freq*(x+1/2)) = -character (freq*x) := by
    rw [show freq*(x+1/2)=freq*x+Real.pi by dsimp [freq]; ring,character_add]
    simp [character,Complex.exp_pi_mul_I]
  change _=character (freq*(q.center.re+1/2)) ∧ _=character (freq*(q.center.im+1/2)) ∧
    _=character (freq*(q.center.re+1/2))*character (freq*(q.center.im+1/2))
  rw [shift,shift]
  simp [Mode.phase,Mode.vector,Mode.sign,Mode.carrier,frequency,character_add]

theorem canonical_distance (q : Tile) (can : |q.direction.im|≤q.direction.re) :
    ‖q.direction-1‖≤4*tilt q := by
  let c := q.direction.re
  let s := q.direction.im
  have unit : c^2+s^2=1 := by
    have u := Complex.sq_norm q.direction
    rw [q.unit] at u; simpa [Complex.normSq_apply,pow_two,c,s] using u.symm
  change |s|≤c at can
  have c0 := (abs_nonneg s).trans can
  have c1 : c≤1 := by nlinarith [sq_nonneg s,sq_nonneg (c-1)]
  have lower : 1/2≤c := by
    have h := mul_self_le_mul_self (abs_nonneg s) can
    rw [←sq,sq_abs] at h
    by_contra! H
    nlinarith [mul_nonneg (sub_nonneg.mpr H.le) (show 0≤1/2+c by linarith)]
  have eq : tilt q=c*|s| := by rw [tilt_coordinates,abs_mul,abs_of_nonneg c0]
  have b : 1-c≤|s| := by
    have norm := q.unit
    have h := Complex.abs_im_le_norm q.direction
    rw [norm] at h
    change |s|≤1 at h
    nlinarith [mul_nonneg c0 (sub_nonneg.mpr c1),mul_nonneg (abs_nonneg s) (sub_nonneg.mpr h),sq_abs s]
  have e : q.direction-1=((c-1:ℝ):ℂ)+(s:ℂ)*I := by apply Complex.ext <;> simp [c,s]
  rw [e,eq]
  apply (norm_add_le _ _).trans
  simp only [Complex.norm_real,Real.norm_eq_abs,norm_mul,norm_I,mul_one,abs_of_nonpos (sub_nonpos.mpr c1)]
  nlinarith [mul_le_mul_of_nonneg_right lower (abs_nonneg s)]

/-- Signed cubic error for the integral of each actual character on every
independently rotated physical tile below the cutoff. -/
theorem mass_symbol (p : Mode) (q : Tile) (small : tilt q≤1/16) :
    ‖(∫ z in q.inside, p.carrier z) - p.phase q*((-p.factor*tilt q^2:ℝ):ℂ)‖ ≤ 1850*tilt q^3 := by
  obtain ⟨t,center,closed,_,phase,can⟩ := canonical_tile_phase q
  have te : tilt t=tilt q := by simp [tilt,phase]
  have symb := tilt_symbols t can (te.trans_le small)
  have equal := setIntegral_congr_set (f:=p.carrier) (interior_ae_closed q)
  rw [equal,←closed]
  have raw := planar_symbol t p.vector.re p.vector.im
  change (∫ z in t.closed, p.carrier z) = p.carrier t.center * _ at raw
  rw [raw,center,Mode.phase]
  let c := t.direction.re
  let s := t.direction.im
  let A : ℝ := Real.sinc ((p.vector.re*c+p.vector.im*s)/2)*Real.sinc ((-p.vector.re*s+p.vector.im*c)/2)
  have eq : p.carrier q.center*((Real.sinc ((p.vector.re*c+p.vector.im*s)/2):ℝ):ℂ)*
      ((Real.sinc ((-p.vector.re*s+p.vector.im*c)/2):ℝ):ℂ) -
      (p.sign:ℂ)*p.carrier q.center*((-p.factor*tilt q^2:ℝ):ℂ) =
      p.carrier q.center*((A+p.sign*p.factor*tilt q^2:ℝ):ℂ) := by dsimp [A]; push_cast; ring
  rw [←mul_assoc,eq,norm_mul,mode_carrier_norm,one_mul,Complex.norm_real,Real.norm_eq_abs]
  dsimp only at symb
  change |-(sinc (π*c)*sinc (π*s))+tilt t^2/2| ≤ _ ∧ |sinc (π*(c+s))*sinc (π*(c-s))+tilt t^2| ≤ _ at symb
  rw [te] at symb
  have H₁ : |sinc (π*c)*sinc (π*s)-tilt q^2/2| ≤ 1850*tilt q^3 := by
    have e : sinc (π*c)*sinc (π*s)-tilt q^2/2= -(-(sinc (π*c)*sinc (π*s))+tilt q^2/2) := by ring
    rw [e,abs_neg]; linarith [symb.1,pow_nonneg (tilt_nonneg q) 3]
  cases p <;> simp only [A,Mode.vector,Mode.sign,Mode.factor,freq,zero_mul,neg_zero,add_zero,zero_add,one_mul]
  · rw [show 2*π*c/2=π*c by ring,show -(2*π)*s/2= -(π*s) by ring,sinc_neg]
    convert H₁ using 2 <;> ring
  · rw [show 2*π*s/2=π*s by ring,show 2*π*c/2=π*c by ring]
    convert H₁ using 2 <;> ring
  · rw [show (2*π*c+2*π*s)/2=π*(c+s) by ring,show (-(2*π)*s+2*π*c)/2=π*(c-s) by ring]
    simpa using symb.2

end PackingPhaseIII
