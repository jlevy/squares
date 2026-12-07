module

public import PhaseIII.Selected
public import PhaseIII.GoodRows

@[expose] public section

open Set Complex MeasureTheory PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def geomScale := 10000000*(1+geomConstant)
theorem geom_one : 1≤geomScale := by dsimp [geomScale]; linarith [geom_pos]
theorem packing_count {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0≤L) : (n:ℝ)≤L^2 := by
  have h := measureReal_nonneg (μ:=volume) (s:=voidSet P)
  change 0≤volume.real (container L \ ⋃ i, (P.tile i).inside) at h
  rw [packing_area P hL] at h; exact sub_nonneg.mp h

/-- All constants and fields used for smoothing a single replacement
packing, obtained below from arbitrary original geometric data. -/
structure GeometricData (L S w D : ℝ) where
  n : ℕ
  Q : Packing L n
  m : ℕ
  s : ℝ
  v : Cell (m+1)→ℝ
  hs : 0<s
  side : ((m+1:ℕ):ℝ)*s=L
  small : ∀ i, tilt (Q.tile i)≤1/16
  loss : waste L n≤2*geomScale*L*w/D
  linear : (∑ i, tilt (Q.tile i))≤L*(geomScale*S*w)
  square : (∑ i, tilt (Q.tile i)^2)≤(geomScale*S*w)^2
  cubic : (∑ i, tilt (Q.tile i)^3)≤(2*D/S)*(geomScale*S*w)^2
  density : (∑ i, densityCost L s v (Q.tile i))≤L*geomScale*S*w
  variation : s/L*(∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|)≤geomScale*D*w
  G : Set ℝ
  measurable : MeasurableSet G
  middle : G⊆Icc (1/4) (3/4)
  large : 1/4≤volume.real G
  nonneg : ∀ Z, 0≤field (s/L) v Z
  good : ∀ Z : ℂ, Z.im∈G → field (s/L) v Z≤(4*geomScale*w)^2

set_option maxHeartbeats 1000000 in
theorem geometric_data {L S w D : ℝ} {n : ℕ} (P : Packing L n) (hL : 1≤L) (hS : 1≤S) (hw : 1≤w)
    (hD : 1≤D) (sqL : S^2=L) (w0 : waste L n≤S*w) (d0 : 2*D/S≤1/16) :
    Nonempty (GeometricData L S w D) := by
  have lp : 0<L := by linarith
  have sp : 0<S := by linarith
  have wp : 0<w := by linarith
  have dp : 0<D := by linarith
  let t := D/S
  have tp : 0<t := div_pos dp sp
  have G0 : 0≤geomScale := by linarith [geom_one]
  have K0 := geom_pos.le
  have W0 : 0≤waste L n := sub_nonneg.mpr (packing_count P lp.le)
  obtain ⟨m,s,side,hs,hs'⟩ := physical_mesh hL
  have spos : 0<s := by linarith
  obtain ⟨cut,range,per,jump⟩ := coefficient_cutoff P lp.le side hs hs' tp
  let v := coefficient (k:=m+1) (s:=s) P cut
  let U := fun C : Cell (m+1) => decide (cut≤cellTilt (s:=s) P C)
  let Q := editPacking P side spos U
  have kpos : 0<((m+1:ℕ):ℝ) := by positivity
  have cutp := tp.trans range.1
  obtain ⟨G,mG,mid,vol,rows⟩ := good_rows P hL side hs hs'
  have st (i) : tilt (Q.tile i)≤2*D/S := (edited_tilt P side spos cutp.le i).trans (range.2.trans_eq (by dsimp [t]; ring))
  have e0 := (edited_energy P side spos U).trans (packing_energy P hL)
  have major (a : ℝ) (h : a≤10000000) : a*geomConstant≤geomScale := by
    dsimp [geomScale]; linarith [mul_le_mul_of_nonneg_right h K0]
  have e : (∑ i, tilt (Q.tile i)^2)≤(geomScale*S*w)^2 := by
    have e' : 6*(40000*geomConstant*waste L n)≤geomScale*(S*w) := by
      calc
        _ = (240000*geomConstant)*waste L n := by ring
        _ ≤ geomScale*(S*w) := mul_le_mul (major _ (by norm_num)) w0 W0 G0
    exact e0.trans (by nlinarith only [pow_le_pow_left₀ (by positivity : 0≤6*(40000*geomConstant*waste L n)) e' 2])
  have lin : (∑ i, tilt (Q.tile i))≤L*(geomScale*S*w) := by
    have cs := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun i => tilt (Q.tile i)) (fun _ => (1:ℝ))
    simp only [mul_one,one_pow,Finset.sum_const,Finset.card_univ,Fintype.card_fin,nsmul_eq_mul,mul_one] at cs
    have ee := mul_le_mul e (packing_count Q lp.le) (Nat.cast_nonneg _) (sq_nonneg _)
    have pos : 0≤L*(geomScale*S*w) := by positivity
    exact le_of_sq_le_sq (by nlinarith only [cs.trans ee]) pos
  have cube : (∑ i, tilt (Q.tile i)^3)≤(2*D/S)*(geomScale*S*w)^2 := by
    calc
      _ ≤ ∑ i, (2*D/S)*tilt (Q.tile i)^2 := Finset.sum_le_sum fun i _ => by nlinarith only [mul_le_mul_of_nonneg_right (st i) (sq_nonneg (tilt (Q.tile i)))]
      _ ≤ _ := by rw [←Finset.mul_sum]; exact mul_le_mul_of_nonneg_left e (by positivity)
  refine ⟨⟨_,Q,m,s,v,spos,side,fun i => (st i).trans d0,?_,lin,e,cube,?_,?_,G,mG,mid,vol,?_,?_⟩⟩
  · have loss := edited_waste P lp.le side spos hs' U
    change (perimeterCount U:ℝ)≤_ at per
    have bound := loss.trans (add_le_add le_rfl (mul_le_mul_of_nonneg_left per (by norm_num : (0:ℝ)≤64)))
    have ds : D≤S := by linarith only [(div_le_iff₀ sp).mp d0,sp]
    have raw : waste L n*D≤L*w := by
      have hh := mul_le_mul w0 ds dp.le (mul_nonneg sp.le wp.le)
      exact hh.trans_eq (by rw [←sqL]; ring)
    have sw := mul_le_mul_of_nonneg_right w0 sp.le
    have rw' : waste L n*S≤L*w := sw.trans_eq (by rw [←sqL]; ring)
    have charge := mul_le_mul (major 5120000 (by norm_num)) rw' (by positivity) G0
    have raw' := mul_le_mul_of_nonneg_right geom_one (show 0≤L*w by positivity)
    apply bound.trans
    dsimp [t]; apply (le_div_iff₀ dp).mpr
    field_simp
    nlinarith only [raw,charge,raw']
  · have h := edited_density (t:=cut) P lp.le side hs hs'
    change (∑ i, densityCost L s v (Q.tile i))≤_ at h
    exact h.trans ((mul_le_mul_of_nonneg_left (mul_le_mul (major 360000 (by norm_num)) w0 W0 G0) lp.le).trans_eq (by ring))
  · change (∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|)≤_ at jump
    have vv := mul_le_mul_of_nonneg_left jump (div_nonneg spos.le lp.le)
    have sj : s/L*(640000*L*t*geomConstant*waste L n)=s*(640000*geomConstant)*D*(waste L n/S) := by dsimp [t]; field_simp
    rw [sj] at vv
    have sG : s*(640000*geomConstant)≤geomScale := (mul_le_of_le_one_left (by positivity) (by linarith)).trans (major _ (by norm_num))
    have frac : waste L n/S≤w := (div_le_iff₀ sp).mpr (by linarith)
    exact vv.trans (mul_le_mul (mul_le_mul_of_nonneg_right sG dp.le) frac (div_nonneg W0 sp.le) (mul_nonneg G0 dp.le))
  · intro z; unfold field latticeValue
    split
    · exact (coeff_bounds P lp.le cutp _).1
    · exact le_rfl
  · intro z hz
    have r := rows cutp z hz
    apply r.trans
    have sw1 : 1≤S*w := one_le_mul_of_one_le_of_one_le hS hw
    have kk : 1+40000*geomConstant≤geomScale := by dsimp [geomScale]; linarith
    have A : 1+40000*geomConstant*waste L n≤geomScale*(S*w) := by
      nlinarith only [sw1,mul_le_mul_of_nonneg_left w0 (show 0≤40000*geomConstant by positivity),mul_le_mul_of_nonneg_right kk (show 0≤S*w by positivity)]
    have kl : L≤((m+1:ℕ):ℝ) := by rw [←side]; exact mul_le_of_le_one_right kpos.le (by linarith)
    have rr : S*(4*(1+40000*geomConstant*waste L n)/((m+1:ℕ):ℝ))≤4*geomScale*w := by
      rw [←mul_div_assoc]; apply (div_le_iff₀ kpos).mpr
      rw [←sqL] at kl; nlinarith only [mul_le_mul_of_nonneg_left A sp.le,mul_le_mul_of_nonneg_left kl (show 0≤4*geomScale*w by positivity)]
    nlinarith only [pow_le_pow_left₀ (by positivity : 0≤S*(4*(1+40000*geomConstant*waste L n)/((m+1:ℕ):ℝ))) rr 2,
      show L*(4*(1+40000*geomConstant*waste L n)/((m+1:ℕ):ℝ))^2=(S*(4*(1+40000*geomConstant*waste L n)/((m+1:ℕ):ℝ)))^2 by rw [←sqL]; ring]

end PackingPhaseIII
