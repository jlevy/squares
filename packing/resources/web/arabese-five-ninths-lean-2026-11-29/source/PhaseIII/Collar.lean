module

public import PhaseIII.Raster

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators Classical ENNReal

namespace PackingPhaseIII

noncomputable def indexAt (s x : ℝ) : ℤ := ⌊x/s⌋

theorem index_bounds {s : ℝ} (hs : 0<s) (x : ℝ) :
    (indexAt s x:ℝ)*s≤x ∧ x<((indexAt s x:ℝ)+1)*s :=
  ⟨(le_div_iff₀ hs).mp (Int.floor_le _),(div_lt_iff₀ hs).mp (Int.lt_floor_add_one _)⟩

noncomputable def raster {k : ℕ} (s : ℝ) (U : Cell k → Bool) (z : ℂ) :=
  latticeValue false U (indexAt s z.re) (indexAt s z.im)

noncomputable def collar {m : ℕ} (U : Cell (m+1) → Bool) (s : ℝ) :=
  ⋃ e ∈ boundaryFaces U, box (anchor s e) 4

private theorem crossing_position {s a b : ℝ} (hs : 0<s) {j : ℤ}
    (lo : min (indexAt s a) (indexAt s b) ≤ j) (hi : j < max (indexAt s a) (indexAt s b)) :
    min a b ≤ ((j:ℝ)+1)*s ∧ ((j:ℝ)+1)*s ≤ max a b := by
  have forward (u v : ℝ) (lo : indexAt s u≤j) (hi : j < indexAt s v) :
      u≤((j:ℝ)+1)*s ∧ ((j:ℝ)+1)*s≤v := by
    have jl : (indexAt s u:ℝ)≤j := by exact_mod_cast lo
    have jh : (j:ℝ)+1≤(indexAt s v:ℝ) := by exact_mod_cast (show j+1 ≤ indexAt s v by omega)
    exact ⟨(index_bounds hs u).2.le.trans (mul_le_mul_of_nonneg_right (by linarith) hs.le),
           (mul_le_mul_of_nonneg_right jh hs.le).trans (index_bounds hs v).1⟩
  rcases le_total a b with h|h
  · have ord : indexAt s a ≤ indexAt s b := Int.floor_mono (div_le_div_of_nonneg_right h hs.le)
    rw [min_eq_left ord] at lo; rw [max_eq_right ord] at hi
    simpa only [min_eq_left h,max_eq_right h] using forward a b lo hi
  · have ord : indexAt s b ≤ indexAt s a := Int.floor_mono (div_le_div_of_nonneg_right h hs.le)
    rw [min_eq_right ord] at lo; rw [max_eq_left ord] at hi
    simpa only [min_eq_right h,max_eq_left h] using forward b a lo hi

private def along (b : Bool) (z : ℂ) := if b then z.re else z.im
private def across (b : Bool) (z : ℂ) := if b then z.im else z.re

/-- Any color change between two physical points at distance at most two
forces the first point into a width-four collar of a *counted* boundary
edge, including color changes at the exterior of the container. -/
theorem changed_in_collar {m : ℕ} (U : Cell (m+1) → Bool) {s : ℝ} (h0 : 0<s) (hs : s≤1/4)
    {z w : ℂ} (near : ‖z-w‖≤2) (changeColor : raster s U z≠raster s U w) : z∈collar U s := by
  have leg (b : Bool) (r t v : ℝ) (hr : |r-across b z|≤2)
      (ht : |t-along b z|≤2) (hv : |v-along b z|≤2)
      (ne : orientedValue b false U (indexAt s r) (indexAt s t) ≠ orientedValue b false U (indexAt s r) (indexAt s v)) :
      z∈collar U s := by
    obtain ⟨j,lo,hi,jump⟩ := integer_crossing _ _ _ ne
    obtain ⟨e,he,dir,rr,jj⟩ := transition_face U b (indexAt s r) j jump
    apply Set.mem_iUnion₂.mpr ⟨e,he,?_⟩
    have pos := crossing_position h0 lo hi
    have bounds := index_bounds h0 r
    have axis : along b (anchor s e)=((j:ℝ)+1)*s := by
      have hj : (e.2.2.val:ℝ)=(j:ℝ)+1 := by exact_mod_cast jj
      cases b <;> simp [anchor,dir,along,hj]
    have off : across b (anchor s e)=((indexAt s r:ℝ)+1/2)*s := by
      have hr' : (e.2.1.val:ℝ)=(indexAt s r:ℝ) := by exact_mod_cast rr
      cases b <;> simp [anchor,dir,across,hr']
    have coordA : along b (anchor s e)-4≤along b z ∧ along b z≤along b (anchor s e)+4 := by
      rw [axis]
      have lower : along b z-2 ≤ min t v := le_min (by linarith [(abs_le.mp ht).1]) (by linarith [(abs_le.mp hv).1])
      have upper : max t v≤along b z+2 := max_le (by linarith [(abs_le.mp ht).2]) (by linarith [(abs_le.mp hv).2])
      constructor <;> linarith [pos.1,pos.2]
    have coordB : across b (anchor s e)-4≤across b z ∧ across b z≤across b (anchor s e)+4 := by
      rw [off]
      constructor <;> linarith [bounds.1,bounds.2,(abs_le.mp hr).1,(abs_le.mp hr).2]
    cases b
    · exact ⟨coordB,coordA⟩
    · exact ⟨coordA,coordB⟩
  let mid := latticeValue false U (indexAt s w.re) (indexAt s z.im)
  have hr : |w.re-z.re|≤2 := by rw [abs_sub_comm]; exact (abs_re_le_norm (z-w)).trans near
  have hi : |w.im-z.im|≤2 := by rw [abs_sub_comm]; exact (abs_im_le_norm (z-w)).trans near
  by_cases first : raster s U z=mid
  · exact leg false w.re z.im w.im hr (by simp [along]) hi (fun e => changeColor (first.trans e))
  · exact leg true z.im z.re w.re (by simp [across]) (by simp [along]) hr first

theorem collar_area {m : ℕ} (U : Cell (m+1) → Bool) (s : ℝ) :
    volume (collar U s) ≤ (perimeterCount U:ℝ≥0∞)*64 := by
  calc volume (collar U s) ≤ ∑ e ∈ boundaryFaces U, volume (box (anchor s e) 4) :=
         measure_biUnion_finset_le _ _
       _ = _ := by
         simp [box_area _ (show (0:ℝ)≤4 by norm_num),perimeterCount,boundaryFaces,nsmul_eq_mul] <;> norm_num

end PackingPhaseIII
