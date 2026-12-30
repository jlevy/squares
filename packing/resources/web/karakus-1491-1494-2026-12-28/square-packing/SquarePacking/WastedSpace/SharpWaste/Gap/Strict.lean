module

public import SquarePacking.WastedSpace.SharpWaste.Gap.ClosingScale
public import SquarePacking.WastedSpace.SharpWaste.Gap.ClosingBoard
public import SquarePacking.WastedSpace.SharpWaste.Gap.MeshConflict
public import SquarePacking.WastedSpace.SharpWaste.Gap.Counts
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # A strict waste gap for every fixed nonintegral offset -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.WastedSpace.SharpWaste.Gap

open Charging Filter Spans Real Typical ThreeAngles Spans.Joint FourAngles
open scoped Topology

set_option maxHeartbeats 1600000 in
-- Keep a single family of matched flows through the label and mesh selections.
/-- The strip height and block length are fixed before sampling. First
fix the tolerance for the return tests, then the fine scale and stride.
The clock accuracy can still be prescribed after these choices. -/
theorem no_sharp_sequence {r : ℝ} (hr : 0 < r) (hu : r < 1) : ¬ SharpSequence r := by
  rintro ⟨k,n,P,grow,three,conv⟩
  let a := optimizer r
  let S := 2 * (1 - r) / a ^ 2
  let C := |coefficientAt r| + 1
  let H := S + 1 + 8 * √(2 * a)
  have pa : 0 < a := optimizer_pos hu
  have ps : 0 < S := by unfold S; have := sub_pos.mpr hu; positivity
  have pc : 0 < C := by unfold C; positivity
  have ph : 0 ≤ H := by unfold H; positivity
  obtain ⟨D,pD,sb,meshSmall,reach,narrow⟩ := choose_block pa ps
  let b := 1 / (D : ℝ)
  have pb : 0 < b := by unfold b; positivity
  obtain ⟨ε,pe,prices⟩ := low_price_choice pa ps pb
  let depth := b ^ 2 / (64 * a)
  have dep : 0 < depth := by unfold depth; positivity
  obtain ⟨ω,pω,labels⟩ := TraceGrid.return_tests hu (by linarith only [ph] : 1 ≤ H + 14)
    pc dep pb zero_lt_one
  let err := min ω (b ^ 3 / (16 * (a + 1)))
  have perr : 0 < err := lt_min pω (by positivity)
  have fee : 16 * (a + 1) * err ≤ b ^ 3 :=
    (le_div_iff₀' (by positivity)).mp (min_le_right _ _)
  have cost : err ∈ Icc 0 (b ^ 3) :=
    ⟨perr.le,by linarith only [fee,perr,mul_pos pa perr]⟩
  have runs := history_sequence hr hu ph pe pD (le_refl 1) perr P grow three conv
  have finer : Tendsto (fun g : ℕ => ((g * D : ℕ) : ℝ)) atTop atTop :=
    tendsto_atTop_mono (fun i => Nat.cast_le.mpr (Nat.le_mul_of_pos_right i pD))
      tendsto_natCast_atTop_atTop
  obtain ⟨g,⟨θ,st,select⟩,pg,hstep,hfine⟩ := (runs.and ((eventually_gt_atTop 0).and
    ((finer.eventually (eventually_ge_atTop (1 / a))).and
      (finer.eventually (eventually_ge_atTop (1 / b ^ 3)))))).exists
  let d := g * D
  have pd : 0 < d := Nat.mul_pos pg pD
  have fineStep : 1 ≤ d * a := (div_le_iff₀ pa).mp hstep
  have fine : 1 / (d : ℝ) ≤ b ^ 3 := (div_le_iff₀' (by positivity)).mpr
    ((div_le_iff₀ (by positivity : 0 < b ^ 3)).mp hfine)
  obtain ⟨k',grids⟩ := CoverGrid.grid_ready pa ps pc.le perr pd fineStep (le_refl 1)
  have mesh : Tendsto (fun i : ℕ => 10 * (S + 1) / ((i * d : ℕ) : ℝ)) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop (tendsto_atTop_mono
      (fun i => Nat.cast_le.mpr (Nat.le_mul_of_pos_right i pd)) tendsto_natCast_atTop_atTop)
  obtain ⟨stride,run,grid,⟨short,slow,price⟩,pk,small⟩ :=
    (select.and (grids.and ((prices d pd).and
      ((eventually_gt_atTop 0).and (mesh.eventually (ge_mem_nhds pω)))))).exists
  let m := stride * d
  let η := 10 * (S + 1) / (m : ℝ)
  have pn : 0 < η := by unfold η m; positivity
  obtain ⟨κ,pκ,traces⟩ := labels η ⟨pn,small⟩
  obtain ⟨e,ce,q,cq,τ,ct,boards⟩ := run (min κ 1) (lt_min pκ zero_lt_one)
  have unit := ce.2.trans (min_le_right _ _)
  have acc := ce.2.trans (min_le_left _ _)
  have time : τ ∈ Ioc 0 (1 / (m * a)) :=
    ⟨ct.1,ct.2.trans (div_le_div_of_nonneg_right unit (by have := optimizer_pos hu; positivity))⟩
  have len : b = g / (d : ℝ) := by unfold d b; push_cast; field_simp
  have length : g * (stride / (m : ℝ)) = b := by
    rw [len]
    unfold m
    push_cast
    field_simp
  have roots := (root_grows hr).comp grow
  have fail : ∀ᶠ i : ℕ in atTop, False := by
    filter_upwards [boards,((large_side hr).comp grow).eventually (eventually_ge_atTop 1),
      roots.eventually (late_board (C := C) pa ps pb perr g d),
      roots.eventually price,roots.eventually grid,
      roots.eventually (traces q ⟨cq.1,cq.2.trans acc⟩)]
        with i board hL sizes low walls test
    let L := (k i : ℝ) + r
    let x := rootScale L
    obtain ⟨hx,wide,large,extra,long,flux⟩ := sizes
    change 1 ≤ (k i : ℝ) + r at hL
    change 8 ≤ x at hx
    have px : 0 < x := by linarith only [hx]
    have hl := zero_le_one.trans hL
    obtain ⟨δ,p,σ,e',positive,hp,cap,pp,cs,cb,clock,_,_,_,_,z,l,u,sign,_,col,
      _,_,_,_,_,s,v,M,α,N,k₀,K,J,A,ρ,ξ,D₀,h,γ,Z,f,R,data,str,_,speed,
      β,Q',band,clear,safe,thin,hist⟩ := board
    have cheap : (P i).waste ≤ C * x ^ 18 := by
      obtain ⟨_,_,c,hc,_,_,_,_,est,_⟩ := clock.2.2.1
      rw [(root_laws hL).2.1] at est
      exact est.trans (mul_le_mul_of_nonneg_right
        (add_le_add (le_abs_self _) (hc.2.trans (cs.2.trans (cb.2.trans unit)))) (by positivity))
    have scale := (root_laws hL).1
    obtain ⟨W,pad,wall⟩ := walls
    have ready := wall (P i) scale hp cap pp clock.1.2 time cheap
    have hz : z ∈ Icc 0 L := ⟨by linarith only [hl,col.1.1],by linarith only [hl,col.1.2]⟩
    obtain ⟨span,cover⟩ := col.strip_bound scale px (cs.2.trans (cb.2.trans unit)) clock.1.2
    obtain ⟨eq,shape,_⟩ := band clock speed
    obtain ⟨U,mu,allow,tests⟩ := test hL rfl cheap pp eq speed cs
      ⟨cb.1,cb.2.trans acc⟩ hz clock data.1
    obtain ⟨side,outward⟩ := BandMesh.outward_span L z sign
    have width : 0 < ω * x ^ 12 := by positivity
    have sample := hist.phase_sample thin hl cap px pa pk pd ct eq shape clear safe
      side mu width allow
    dsimp only at sample
    rw [length] at sample
    obtain ⟨Q,bit,_,Msh,history,_,base,_,_,off,narrowStrip,_⟩ := sample
    have start := data.1.1
    have stop := data.1.2.1
    have room : Icc (0 : ℝ) L ⊆ Icc s v := Icc_subset_Icc (by linarith) (by linarith)
    have size : 64 * (depth * x ^ 12) = b ^ 2 * x ^ 12 / a := by
      unfold depth
      field_simp
    have window : 64 * (depth * x ^ 12) ≤ 2 * b ^ 2 * x ^ 12 / a := by
      rw [size,mul_assoc 2,mul_div_assoc 2]
      linarith only [show 0 < b ^ 2 * x ^ 12 / a by positivity]
    exact Msh.mesh_conflict ready rfl rfl band hL clock speed cover str narrowStrip outward
      ph st time off span hz room (fun _ h => h.1.2) (tick_length px pa pk pd rfl)
      hx pa ps pk pd pg wide large len sb fine meshSmall (by rw [one_mul]; exact reach) window
      perr.le (flux (P i) hl hp cap cheap) base pe.le ⟨pn.le,short⟩ (time.2.trans slow) fee cost
      (low τ time.2) extra fineStep history width.le mu (tests b le_rfl err (min_le_left _ _))
      rfl short size.ge long narrow
  exact fail.exists.choose_spec

/-- Three orientations have a strictly larger lower limiting coefficient
than unrestricted packings at every fixed offset in the open unit interval. -/
theorem strict_gap {r : ℝ} (hr : 0 < r) (hu : r < 1) : StrictGap r :=
  (strict_iff_no_sequence hr hu).mpr (no_sharp_sequence hr hu)

/-- A fourth orientation gains the full order of the wasted area. -/
theorem count_gain {r : ℝ} (hr : 0 < r) (hu : r < 1) : CountGain r :=
  (strict_iff_count_gain hr hu).mp (strict_gap hr hu)

/-- Even an adaptively chosen triple of orientations misses many tiles. -/
theorem many_outside {r : ℝ} (hr : 0 < r) (hu : r < 1) : ManyOutside r :=
  (strict_iff_many_outside hr).mp (strict_gap hr hu)

/-- At any fixed interior offset, the three-orientation waste is eventually
bounded away from the unrestricted waste by a fixed relative amount. -/
theorem strict_comparison {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    ∃ c > (1 : ℝ), ∀ᶠ k : ℕ in atTop, c * minimumWaste (k + r) ≤ orientationWaste 3 (k + r) := by
  obtain ⟨c,pc,gain⟩ := count_gain hr hu
  refine ⟨1 + c / 1800,lt_add_of_pos_right _ (by positivity),?_⟩
  filter_upwards [gain,(large_side hr).eventually (eventually_ge_atTop (2000 ^ 5))]
    with k more large
  have upper := minimumWaste_three_fifths_upper large
  have bound := minimumWaste_le_orientationWaste 4 (by linarith only [large] : 0 ≤ k + r)
  have extra := more.1
  unfold orientationWaste at bound ⊢
  linarith only [bound,extra,mul_le_mul_of_nonneg_left upper pc.le]

end SquarePacking.WastedSpace.SharpWaste.Gap
