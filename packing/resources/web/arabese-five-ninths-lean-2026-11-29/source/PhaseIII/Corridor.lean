module

public import PhaseIII.Active

@[expose] public section

open Set PackingAudit Complex MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

/-- Charge each consecutive gap to the measured void in a finite corridor.
Only gaps lying between the designated endpoint tiles enter the telescope. -/
theorem corridor_charge {m : ℕ} (phase : Fin m → ℂ) (l u : Fin m → Edge)
    {a h bottom top : ℝ} (hh : 0<h)
    (wide : ∀ x ∈ Icc a (a+h), ∀ i, (l i).atX x < (u i).atX x)
    (order : ∀ x ∈ Icc a (a+h), ∀ i j, i < j → (u i).atX x ≤ (l j).atX x)
    (pl : ∀ i, edgePhase (l i).slope = phase i)
    (pu : ∀ i, edgePhase (u i).slope = phase i)
    (p q : Fin m) (bot : ∀ x ∈ Icc a (a+h), bottom ∈ Icc ((l p).atX x) ((u p).atX x))
    (cap : ∀ x ∈ Icc a (a+h), top ∈ Icc ((l q).atX x) ((u q).atX x))
    (different : bottom < top)
    (V : Set (ℝ × ℝ)) (finite : volume V ≠ ⊤)
    (void : ∀ x ∈ Icc 0 h, ∀ y ∈ Ioo bottom top,
      (∀ j, y ∉ Icc ((l j).atX (a+x)) ((u j).atX (a+x))) → (x,y) ∈ V) :
    h^2*‖phase p-phase q‖ ≤ 8*m*volume.real V := by
  have ha : a ∈ Icc a (a+h) := ⟨le_rfl,by linarith⟩
  have pq : p ≤ q := le_of_not_gt fun bad => by
    have eo := order a ha q p bad
    linarith [(bot a ha).1,(cap a ha).2]
  let idx (k : ℕ) : Fin m := ⟨min k (m-1),by have := p.isLt; omega⟩
  have idx_eq {k : ℕ} (hk : k<m) : (idx k).val = k := min_eq_left (by omega)
  have recov (i : Fin m) : idx i.val=i := Fin.ext (idx_eq i.isLt)
  let cost := 8*volume.real V/h^2
  have hc : 0 ≤ cost := by dsimp [cost]; positivity
  have step (k : ℕ) (hk : k ∈ Finset.Ico p.val q.val) : dist (phase (idx k)) (phase (idx (k+1))) ≤ cost := by
    obtain ⟨pk,kq⟩ := Finset.mem_Ico.mp hk
    have km := q.isLt
    let i := idx k
    let j := idx (k+1)
    have ei : i.val=k := idx_eq (by omega)
    have ej : j.val=k+1 := idx_eq (by omega)
    have ij : i<j := by change i.val<j.val; omega
    let A := gap h ((u i).atX a) (u i).slope ((l j).atX a) (l j).slope
    have shift (e : Edge) (x : ℝ) : e.atX a+e.slope*x=e.atX (a+x) := by unfold Edge.atX; ring
    have subset : A ⊆ V := by
      rintro ⟨x,y⟩ ⟨hx,hy⟩
      have hax : a+x ∈ Icc a (a+h) := ⟨by linarith [hx.1],by linarith [hx.2]⟩
      change _ < y ∧ y < _ at hy
      simp only [shift] at hy
      have monotoneU {v w : Fin m} (vw : v≤w) : (u v).atX (a+x) ≤ (u w).atX (a+x) := by
        rcases vw.eq_or_lt with e|e
        · rw [e]
        · exact (order _ hax _ _ e).trans (wide _ hax _).le
      have monotoneL {v w : Fin m} (vw : v≤w) : (l v).atX (a+x) ≤ (l w).atX (a+x) := by
        rcases vw.eq_or_lt with e|e
        · rw [e]
        · exact (wide _ hax _).le.trans (order _ hax _ _ e)
      have p_le_i : p ≤ i := by change p.val ≤ i.val; omega
      have jq : j≤q := by change j.val ≤ q.val; omega
      apply void x hx y ⟨((bot _ hax).2.trans (monotoneU p_le_i)).trans_lt hy.1,
        hy.2.trans_le ((monotoneL jq).trans (cap _ hax).1)⟩
      intro v bad
      by_cases vi : v ≤ i
      · linarith [bad.2,monotoneU vi,hy.1]
      · have jv : j≤v := by change ¬ (v.val ≤ i.val) at vi; change j.val≤v.val; omega
        linarith [bad.1,monotoneL jv,hy.2]
    have hb : a+h ∈ Icc a (a+h) := ⟨by linarith,le_rfl⟩
    have bd := gap_pays_phase h ((u i).atX a) (u i).slope ((l j).atX a) (l j).slope hh.le
      (order _ ha _ _ ij) (by rw [shift,shift]; exact order _ hb _ _ ij)
    rw [pu,pl] at bd
    rw [dist_eq_norm]
    change ‖phase i-phase j‖ ≤ 8*volume.real V/h^2
    apply (le_div_iff₀ (sq_pos_of_pos hh)).mpr
    have mono := measureReal_mono subset finite
    change (volume A).toReal ≤ _ at mono
    change _ ≤ 8*(volume A).toReal at bd
    linarith
  have hd := dist_le_Ico_sum_of_dist_le (f := fun k => phase (idx k)) pq (fun hp hq => step _ (Finset.mem_Ico.mpr ⟨hp,hq⟩))
  simp only [recov,Finset.sum_const,Nat.card_Ico,nsmul_eq_mul,dist_eq_norm] at hd
  have hm : ((q.val-p.val : ℕ):ℝ) ≤ m := by exact_mod_cast (show q.val-p.val ≤ m by have := q.isLt; omega)
  have bound := hd.trans (mul_le_mul_of_nonneg_right hm hc)
  change _ ≤ (m:ℝ)*(8*volume.real V/h^2) at bound
  rw [← mul_div_assoc,le_div_iff₀ (sq_pos_of_pos hh)] at bound
  linarith

end PackingPhaseIII
