module

public import PhaseIII.GridLines

@[expose] public section

open Set PackingAudit MeasureTheory Complex
open scoped BigOperators Classical

namespace PackingPhaseIII

theorem physical_mesh {L : ℝ} (hL : 1≤L) :
    ∃ (m : ℕ) (s : ℝ), ((m+1:ℕ):ℝ)*s=L ∧ 1/5≤s ∧ s≤1/4 := by
  let k := ⌈4*L⌉₊
  have hk : (0:ℕ)<k := Nat.one_le_ceil_iff.mpr (by linarith)
  have hp : 0<(k:ℝ) := by exact_mod_cast hk
  have low : 4*L≤(k:ℝ) := Nat.le_ceil _
  have hi : (k:ℝ)<4*L+1 := Nat.ceil_lt_add_one (by linarith)
  refine ⟨k-1,L/k,?_,(le_div_iff₀ hp).mpr (by linarith),(div_le_iff₀ hp).mpr (by linarith)⟩
  rw [Nat.sub_add_cancel hk]; field_simp

private theorem cover_axis {s : ℝ} (m : ℕ) {x : ℝ} (hx : 0≤x)
    (cap : x≤((m+1:ℕ):ℝ)*s) :
    ∃ i : Fin (m+1), ((i.val:ℝ)+1/2)*s-s/2 ≤ x ∧ x ≤ ((i.val:ℝ)+1/2)*s+s/2 := by
  induction m with
  | zero => refine ⟨0,?_,?_⟩ <;> norm_num at * <;> linarith
  | succ m ih =>
    by_cases h : x≤((m+1:ℕ):ℝ)*s
    · obtain ⟨i,hi⟩ := ih h
      exact ⟨i.castSucc,hi⟩
    · refine ⟨Fin.last (m+1),?_,?_⟩ <;> simp only [Fin.val_last] <;> push_cast at * <;> linarith

theorem cell_cover {L s : ℝ} {m : ℕ} (side : ((m+1:ℕ):ℝ)*s=L) (_hs : 0≤s) {z : ℂ} (hz : z∈container L) :
    ∃ C : Cell (m+1), z∈cell s C := by
  obtain ⟨a,b,c,d⟩ := hz
  obtain ⟨i,hi⟩ := cover_axis m a (b.trans_eq side.symm)
  obtain ⟨j,hj⟩ := cover_axis m c (d.trans_eq side.symm)
  exact ⟨(i,j),hi,hj⟩

/-- Quadratic angular energy estimated solely by the *original* geometric
waste. This uses the product of row and column variations instead of paths. -/
theorem packing_energy {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 1≤L) :
    (∑ i, (tilt (P.tile i))^2) ≤ 36*(40000*geomConstant*waste L n)^2 := by
  obtain ⟨m,s,side,hs,hs'⟩ := physical_mesh hL
  have s0 : 0≤s := by linarith
  let V := fun (b : Bool) (r : Fin (m+1)) => lineVar (fun i => cellTilt (s:=s) P (lineCell b r i))
  have major (b : Bool) (r j : Fin (m+1)) : cellTilt (s:=s) P (lineCell b r j) ≤ V b r := by
    have hh := variation_controls (fun i => cellTilt (s:=s) P (lineCell b r i)) j
    rwa [abs_of_nonneg (cellTilt_bounds _ _).1] at hh
  have V0 (b : Bool) (r : Fin (m+1)) : 0≤V b r := (cellTilt_bounds _ _).1.trans (major b r 0)
  have localE (C : Cell (m+1)) (i : Fin n) (hi : i∈touching P s C) :
      (tilt (P.tile i))^2 ≤ V true C.2*V false C.1 := by
    have h := tile_le_cell P C hi
    rw [pow_two]
    exact mul_le_mul (h.trans (major true C.2 C.1)) (h.trans (major false C.1 C.2)) (tilt_nonneg _) (V0 _ _)
  let f := fun (C : Cell (m+1)) (i : Fin n) => if i∈touching P s C then (tilt (P.tile i))^2 else 0
  have cover (i : Fin n) : tilt (P.tile i)^2≤∑ C, f C i := by
    obtain ⟨C,hc⟩ := cell_cover side s0 (P.contained i (inside_closed _ (center_inside _)))
    have hi := (touches P s C i).mpr ⟨_,inside_closed _ (center_inside _),hc⟩
    have nonneg (D : Cell (m+1)) : 0≤f D i := by dsimp [f]; split_ifs <;> positivity
    have bd := Finset.single_le_sum (s:=Finset.univ) (fun j _ => nonneg j) (Finset.mem_univ C)
    simpa only [f,if_pos hi] using bd
  have count (C : Cell (m+1)) : (∑ i, f C i)≤36*(V true C.2*V false C.1) := by
    simp only [f,← Finset.sum_filter]
    have st : Finset.univ.filter (fun i => i∈touching P s C) = touching P s C := by ext; simp
    rw [st]
    have h := Finset.sum_le_sum (localE C)
    rw [Finset.sum_const,nsmul_eq_mul] at h
    apply h.trans (mul_le_mul_of_nonneg_right _ (mul_nonneg (V0 _ _) (V0 _ _)))
    exact_mod_cast cell_incidence P C hs'
  have total := Finset.sum_le_sum (s:=Finset.univ) (fun i _ => cover i)
  rw [Finset.sum_comm] at total
  have bound := total.trans (Finset.sum_le_sum (fun C _ => count C))
  rw [←Finset.mul_sum,Fintype.sum_prod_type] at bound
  simp only [← Finset.sum_mul, ← Finset.mul_sum] at bound
  have ht := mesh_variation P true (show 0≤L by linarith) side hs hs'
  have hf := mesh_variation P false (show 0≤L by linarith) side hs hs'
  let K := 40000*geomConstant*waste L n
  change (∑ r, V true r) ≤ K at ht
  change (∑ r, V false r) ≤ K at hf
  have kn : 0≤K := (Finset.sum_nonneg (fun i _ => V0 true i)).trans ht
  change _ ≤ 36*K^2
  rw [pow_two]
  exact bound.trans (mul_le_mul_of_nonneg_left (mul_le_mul ht hf (Finset.sum_nonneg (fun i _ => V0 false i)) kn) (by norm_num))

end PackingPhaseIII
