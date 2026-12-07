module

public import PhaseIII.Corridor

@[expose] public section

open Set PackingAudit Complex MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

/-- A positive closed slab separated from *all* transverse vertex events,
with a width determined only by the number of relevant tiles. -/
private theorem family_window {ι : Type*} [Fintype ι] (event : ι → Bool × Bool → ℝ) (start : ℝ) :
    let m : ℝ := Fintype.card ι
    let h := 1/(2*(4*m+1))
    ∃ a, start ≤ a ∧ a+h ≤ start+1 ∧ ∀ i v, event i v ∉ Icc a (a+h) := by
  dsimp only
  let V := ι × (Bool × Bool)
  let d : ℝ := 1/(4*(Fintype.card ι:ℝ)+1)
  have hd : 0<d := by dsimp [d]; positivity
  have cards : Fintype.card V=4*Fintype.card ι := by simp [V,Fintype.card_prod,Nat.mul_comm]
  have total : (4*(Fintype.card ι:ℝ)+1)*d=1 := by dsimp [d]; field_simp
  have hh : 1/(2*(4*(Fintype.card ι:ℝ)+1))=d/2 := by dsimp [d]; rw [div_div, mul_comm (2:ℝ)]
  obtain ⟨j,hj⟩ := vertex_free_strip (V := V) (fun v => event v.1 v.2) start d hd
  have jt := j.isLt
  have hn : j.val+1 ≤ 4*Fintype.card ι+1 := by omega
  have hjr : (j.val:ℝ)+1 ≤ 4*(Fintype.card ι:ℝ)+1 := by exact_mod_cast hn
  refine ⟨start+j.val*d+d/4,by linarith [mul_nonneg (Nat.cast_nonneg j.val (α:=ℝ)) hd.le],?_,?_⟩
  · rw [hh]; linarith [mul_le_mul_of_nonneg_right hjr hd.le]
  · intro i v hit
    apply hj (i,v)
    rw [hh] at hit
    constructor <;> nlinarith [hit.1,hit.2]

noncomputable def corridorCost (m : ℕ) : ℝ := 8*(m:ℝ)*(2*(4*(m:ℝ)+1))^2

/-- Quantitative local angular rigidity for an actual finite collection of
independently rotated, interior-disjoint squares. Both horizontal caps are
inside designated tiles. V contains the uncovered part of this rectangle.
No hypothesis supplies edges, their ordering, or an angular estimate. -/
theorem tile_corridor {ι : Type*} [Fintype ι] (T : ι → Tile)
    (disj : Pairwise fun i j => Disjoint (T i).inside (T j).inside)
    (p q : ι) {start bottom top : ℝ} (hbt : bottom < top)
    (bot : ∀ x ∈ Icc start (start+1), (⟨x,bottom⟩:ℂ) ∈ (T p).closed)
    (cap : ∀ x ∈ Icc start (start+1), (⟨x,top⟩:ℂ) ∈ (T q).closed)
    (V : Set ℂ) (finite : volume V ≠ ⊤)
    (void : ∀ x ∈ Icc start (start+1), ∀ y ∈ Ioo bottom top,
      (∀ i, (⟨x,y⟩:ℂ) ∉ (T i).closed) → (⟨x,y⟩:ℂ) ∈ V) :
    ‖(T p).direction^4-(T q).direction^4‖ ≤ corridorCost (Fintype.card ι)*volume.real V := by
  classical
  choose Q _ sameC sameI ph can using fun i => canonical_tile_phase (T i)
  let m := Fintype.card ι
  let den : ℝ := 2*(4*(m:ℝ)+1)
  have dp : 0<den := by dsimp [den]; positivity
  let h := 1/den
  have hp : 0<h := one_div_pos.mpr dp
  obtain ⟨a,sa,ab,clear⟩ := family_window (fun i => abscissa (Q i)) start
  change a+h ≤ start+1 at ab
  change ∀ i v, abscissa (Q i) v ∉ Icc a (a+h) at clear
  let S := Finset.univ.filter (fun i => Nonempty (Active (Q i) a (a+h)))
  have act (i : ι) : i ∈ S ↔ Nonempty (Active (Q i) a (a+h)) := by simp [S]
  have off (i : ι) (hi : i ∉ S) : ∀ x ∈ Icc a (a+h), ∀ y, (⟨x,y⟩:ℂ) ∉ (Q i).closed :=
    (slab_dichotomy (Q i) (can i) (clear i)).resolve_right (fun H => hi ((act i).mpr H))
  let A := fun i : ↥S => Classical.choice ((act i).mp i.property)
  have ha : a ∈ Icc a (a+h) := ⟨le_rfl,by linarith⟩
  have sub (x : ℝ) (hx : x ∈ Icc a (a+h)) : x ∈ Icc start (start+1) :=
    ⟨sa.trans hx.1,hx.2.trans ab⟩
  have witness (i : ι) (y : ℝ) (hy : (⟨a,y⟩:ℂ) ∈ (T i).closed) : i ∈ S := by
    by_contra bad
    exact off i bad a ha y (by rwa [sameC])
  let P : ↥S := ⟨p,witness p bottom (bot a (sub a ha))⟩
  let R : ↥S := ⟨q,witness q top (cap a (sub a ha))⟩
  have sep (x : ℝ) (hx : x ∈ Icc a (a+h)) : Pairwise fun i j : ↥S =>
      Disjoint (Ioo ((A i).lower.atX x) ((A i).upper.atX x))
               (Ioo ((A j).lower.atX x) ((A j).upper.atX x)) := by
    intro i j neq
    apply Set.disjoint_left.mpr
    intro y hi hj
    have hi' := ((A i).inside x hx y).mpr hi
    have hj' := ((A j).inside x hx y).mpr hj
    rw [sameI] at hi' hj'
    exact Set.disjoint_left.mp (disj (fun h => neq (Subtype.ext h))) hi' hj'
  obtain ⟨e,order⟩ := order_fibers (fun i => (A i).lower) (fun i => (A i).upper) a (a+h)
    ha.2 (fun x hx i => (A i).wide x hx) sep
  let frame : Tile := ⟨(a:ℂ),1,by simp⟩
  have fp (x y : ℝ) : frame.chart (x,y) = (⟨a+x,y⟩:ℂ) := by
    rw [Tile.chart_point]; apply Complex.ext <;> simp [frame,Tile.point]
  have mes := frame.preserves.measure_preimage_equiv V
  have transport := corridor_charge (fun k => (Q (e k)).direction^4)
    (fun k => (A (e k)).lower) (fun k => (A (e k)).upper) hp
    (fun x hx k => (A (e k)).wide x hx) order (fun k => (A (e k)).phaseL)
    (fun k => (A (e k)).phaseU) (e.symm P) (e.symm R) (bottom := bottom) (top := top)
    (by intro x hx; change bottom ∈ Icc ((A (e (e.symm P))).lower.atX x) ((A (e (e.symm P))).upper.atX x); rw [e.apply_symm_apply]; apply ((A P).closed x hx bottom).mp; rw [sameC]; exact bot x (sub x hx))
    (by intro x hx; change top ∈ Icc ((A (e (e.symm R))).lower.atX x) ((A (e (e.symm R))).upper.atX x); rw [e.apply_symm_apply]; apply ((A R).closed x hx top).mp; rw [sameC]; exact cap x (sub x hx))
    hbt (frame.chart ⁻¹' V) (mes.trans_ne finite) (by
      intro x hx y hy free
      change frame.chart (x,y) ∈ V
      rw [fp]
      have ax : a+x ∈ Icc a (a+h) := ⟨by linarith [hx.1],by linarith [hx.2]⟩
      apply void (a+x) (sub _ ax) y hy
      intro i hit
      rw [← sameC i] at hit
      by_cases hi : i ∈ S
      · let t : ↥S := ⟨i,hi⟩
        have H := free (e.symm t)
        change y ∉ Icc ((A (e (e.symm t))).lower.atX (a+x)) ((A (e (e.symm t))).upper.atX (a+x)) at H
        rw [e.apply_symm_apply] at H
        exact H (((A t).closed _ ax y).mp hit)
      · exact off i hi _ ax y hit)
  simp only [Equiv.apply_symm_apply,ph,measureReal_def,mes] at transport
  change h^2 * ‖(T p).direction^4-(T q).direction^4‖ ≤ 8*(Fintype.card ↥S:ℝ)*(volume V).toReal at transport
  have card : (Fintype.card ↥S:ℝ) ≤ m := by exact_mod_cast (Fintype.card_le_of_injective (fun s : ↥S => s.val) Subtype.val_injective)
  have larger := transport.trans (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left card (by norm_num : (0:ℝ)≤8)) (ENNReal.toReal_nonneg))
  have mul : h^2*den^2=1 := by dsimp [h]; field_simp [dp.ne']
  change _ ≤ (8*(m:ℝ)*den^2)*(volume V).toReal
  calc _ = (h^2 * ‖(T p).direction^4-(T q).direction^4‖)*den^2 := by rw [mul_right_comm, mul,one_mul]
       _ ≤ _ := (mul_le_mul_of_nonneg_right larger (sq_nonneg den)).trans_eq (by ring)

end PackingPhaseIII
