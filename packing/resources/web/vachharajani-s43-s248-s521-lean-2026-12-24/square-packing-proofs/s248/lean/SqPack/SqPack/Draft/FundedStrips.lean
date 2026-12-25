import SqPack.Draft.FundedArea

noncomputable section

open MeasureTheory Set

namespace SqPack.Funded

theorem rectArea_split (left right : ℝ) {bottom mid top : ℝ} (lower : bottom ≤ mid) (upper : mid ≤ top) :
    rectArea left right bottom top = rectArea left right bottom mid + rectArea left right mid top := by
  ext region hm
  rw [Measure.add_apply, rectArea_slices _ _ _ _ hm, rectArea_slices _ _ _ _ hm, rectArea_slices _ _ _ _ hm]
  simp only [← restrict_Ioc_eq_restrict_Icc]
  rw [← Ioc_union_Ioc_eq_Ioc lower upper, lintegral_union measurableSet_Ioc (Ioc_disjoint_Ioc_of_le le_rfl)]

inductive Strips : ℝ → ℝ → Type
  | skip (bottom top : ℝ) : Strips bottom top
  | keep (bottom top : ℝ) (ordered : bottom < top) : Strips bottom top
  | split {bottom mid top : ℝ} (lower : bottom ≤ mid) (upper : mid ≤ top)
      (first : Strips bottom mid) (rest : Strips mid top) : Strips bottom top

def Strips.edges (left right density : ℝ) {bottom top : ℝ} (bands : Strips bottom top) : List Layer :=
  match bands with
  | .skip .. => []
  | .keep low high _ =>
    [⟨low, left, right, density*(high-low)/2⟩, ⟨high, left, right, density*(high-low)/2⟩]
  | .split _ _ first rest => first.edges left right density ++ rest.edges left right density

theorem Strips.heights {left right density bottom top : ℝ} (nonneg : 0 ≤ density)
    (bands : Strips bottom top) : ∀ edge ∈ bands.edges left right density, 0 ≤ edge.height := by
  induction bands with
  | skip => simp [edges]
  | keep low high ordered =>
    intro edge member
    simp only [edges, List.mem_cons, List.not_mem_nil, or_false] at member
    rcases member with rfl | rfl <;> dsimp <;> positivity
  | split _ _ _ _ first rest =>
    intro edge member
    exact (List.mem_append.mp member).elim (first edge) (rest edge)

theorem Strips.mass (tile : USq) {left right density bottom top : ℝ} (nonneg : 0 ≤ density)
    (hc : 0 < Real.cos tile.angle) (hs : 0 < Real.sin tile.angle) (bands : Strips bottom top) :
    ENNReal.ofReal (hSum tile (bands.edges left right density)) ≤
      ENNReal.ofReal density * rectArea left right bottom top tile.closedSet := by
  induction bands with
  | skip => simp [edges,hSum]
  | keep low high ordered =>
    have trapezoid := rectArea_trapezoid tile (left := left) (right := right) ordered hc hs le_rfl le_rfl
    have expand : hSum tile ((keep low high ordered).edges left right density) = density *
        ((high-low)*(signedWidth tile left right low+signedWidth tile left right high)/2) := by
      simp [edges, hSum, hTerm, signedWidth]; ring
    rw [expand, ENNReal.ofReal_mul nonneg]
    gcongr
  | split lower upper first rest ihfirst ihrest =>
    rw [rectArea_split left right lower upper, Measure.add_apply, mul_add]
    simpa [edges,hSum] using ENNReal.ofReal_add_le.trans (add_le_add ihfirst ihrest)

theorem mixed_pose (tile : USq) (hor ver : List Layer) {left right density bottom top : ℝ}
    (bands : Strips bottom top) (nonneg : 0 ≤ density)
    (hc : 0 < Real.cos tile.angle) (hs : 0 < Real.sin tile.angle)
    (hh : ∀ edge ∈ hor, 0 ≤ edge.height) (vh : ∀ edge ∈ ver, 0 ≤ edge.height) :
    ENNReal.ofReal (hSum tile (hor ++ bands.edges left right density) + vSum tile ver) ≤
      (hBoard hor + vBoard ver + ENNReal.ofReal density • rectArea left right bottom top) tile.closedSet := by
  have bound := ENNReal.ofReal_add_le.trans (add_le_add (board_closedSet_ge tile hor ver hc hs hh vh)
    (bands.mass tile nonneg hc hs (left := left) (right := right)))
  rw [Measure.add_apply, Measure.smul_apply, smul_eq_mul]
  simpa only [hSum,List.map_append,List.sum_append,add_right_comm] using bound

theorem mixed_slab (arc : Arc) (tile : USq) (onArc : arc.Holds tile) (hor ver : List Layer)
    {left right density bottom top xlow xhigh ylow yhigh floor : ℝ} (bands : Strips bottom top)
    (nonneg : 0 ≤ density) (hh : ∀ edge ∈ hor, 0 ≤ edge.height) (vh : ∀ edge ∈ ver, 0 ≤ edge.height)
    (hx : tile.x ∈ Icc xlow xhigh) (hy : tile.y ∈ Icc ylow yhigh)
    (corners : ∀ xx ∈ ({xlow,xhigh} : Finset ℝ), ∀ yy ∈ ({ylow,yhigh} : Finset ℝ),
      floor ≤ boxSum ((hor ++ bands.edges left right density).map arc.enclH) (ver.map arc.enclV) xx yy) :
    ENNReal.ofReal floor ≤
      (hBoard hor + vBoard ver + ENNReal.ofReal density • rectArea left right bottom top) tile.closedSet := by
  classical
  let layers := hor ++ bands.edges left right density
  let hlist := layers.map arc.enclH
  let vlist := ver.map arc.enclV
  have allh : ∀ edge ∈ layers, 0 ≤ edge.height := by
    intro edge member
    exact (List.mem_append.mp member).elim (hh edge) (bands.heights nonneg edge)
  have hg : ∀ edge ∈ hlist, edge.Good := by
    intro edge member; obtain ⟨layer, atLayer, rfl⟩ := List.mem_map.mp member
    exact ⟨allh _ atLayer,concaveOn_upGen ..,convexOn_dnGen ..⟩
  have vg : ∀ edge ∈ vlist, edge.Good := by
    intro edge member; obtain ⟨layer, atLayer, rfl⟩ := List.mem_map.mp member
    exact ⟨vh _ atLayer,concaveOn_upGen ..,convexOn_dnGen ..⟩
  have center := corner_min_le (boxSum_concave_x hlist vlist hg vg) (boxSum_concave_y hlist vlist hg vg) hx hy
  have atCenter : floor ≤ boxSum hlist vlist tile.x tile.y := by
    apply le_trans _ center
    apply le_min <;> apply le_min <;> apply corners <;> simp
  have hseen := enclSum_le_hSum tile hlist hg (by
    intro edge member; obtain ⟨layer, _, rfl⟩ := List.mem_map.mp member
    exact ⟨arc.up_le_hRight onArc _, arc.hLeft_le_dn onArc _⟩)
  have vseen := enclSum_le_vSum tile vlist vg (by
    intro edge member; obtain ⟨layer, _, rfl⟩ := List.mem_map.mp member
    exact ⟨arc.up_le_vHigh onArc _, arc.vLow_le_dn onArc _⟩)
  have hback : hlist.map Encl.layer = layers := by
    dsimp [hlist]; rw [List.map_map]; exact List.map_id'' (fun _ => rfl) layers
  have vback : vlist.map Encl.layer = ver := by
    dsimp [vlist]; rw [List.map_map]; exact List.map_id'' (fun _ => rfl) ver
  rw [hback] at hseen; rw [vback] at vseen
  exact (ENNReal.ofReal_le_ofReal (atCenter.trans (add_le_add hseen vseen))).trans
    (mixed_pose tile hor ver bands nonneg onArc.1 onArc.2.1 hh vh)

#print axioms Strips.mass
#print axioms mixed_slab

end SqPack.Funded
