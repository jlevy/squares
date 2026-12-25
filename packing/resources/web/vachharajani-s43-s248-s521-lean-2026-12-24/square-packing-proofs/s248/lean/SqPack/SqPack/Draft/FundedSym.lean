import SqPack.Draft.FundedSymBase

/-!
# The funded board is invariant under the two mirrors (round 15, draft; it closes no cell)

* §1 the orbit lists: `gridEdges seeds` is, up to the order, invariant under `pos ↦ 140 - pos` (`gridEdges_flipPos`)
  and, when every seed has `start + len ≤ 140`, under `start ↦ 140 - (start + len)` (`gridEdges_flipSpan`);
* §2 the mirrors `flipY`, `swapP` are measurable and preserve the area; segments and the patch under them;
* §3 `gridMeasure_flipY`, `gridMeasure_swap` : `gridMeasure seeds (m ⁻¹' S) = gridMeasure seeds S` for measurable `S`.
-/

set_option linter.style.longLine false

open MeasureTheory Set

noncomputable section

namespace SqPack.Funded

/-! ## 1. The orbit lists -/

/-- The mirror `pos ↦ 140 - pos` of a layer (tenths). -/
def GridLayer.flipPos (e : GridLayer) : GridLayer := ⟨140 - e.pos, e.start, e.len, e.units⟩

/-- The mirror `[start, start + len] ↦ [140 - (start + len), 140 - start]` of a layer (tenths). -/
def GridLayer.flipSpan (e : GridLayer) : GridLayer := ⟨e.pos, 140 - (e.start + e.len), e.len, e.units⟩

/-- The starts of the orbit of a layer. -/
def GridLayer.xsOf (e : GridLayer) : List ℕ :=
  if 2*e.start+e.len=140 then [e.start] else [e.start,140-(e.start+e.len)]

/-- The lines of the orbit of a layer. -/
def GridLayer.ysOf (e : GridLayer) : List ℕ := if e.pos=70 then [e.pos] else [e.pos,140-e.pos]

theorem GridLayer.orbit_eq (e : GridLayer) :
    e.orbit = e.ysOf.flatMap fun yy => e.xsOf.map fun xx => (⟨yy, xx, e.len, e.units⟩ : GridLayer) := rfl

theorem decode_pos (code : ℕ) : (decode code).pos ≤ 140 := by
  show code % 141 ≤ 140
  omega

theorem GridLayer.ysOf_flip (e : GridLayer) (hp : e.pos ≤ 140) :
    (e.ysOf.map fun yy => 140 - yy).Perm e.ysOf := by
  by_cases h : e.pos = 70
  · have eq : e.ysOf = [70] := by unfold GridLayer.ysOf; rw [if_pos h, h]
    rw [eq]
    exact List.Perm.of_eq (by decide)
  · have eq : e.ysOf = [e.pos, 140 - e.pos] := by unfold GridLayer.ysOf; rw [if_neg h]
    have back : 140 - (140 - e.pos) = e.pos := by omega
    rw [eq]
    refine (List.Perm.of_eq ?_).trans (List.Perm.swap e.pos (140 - e.pos) [])
    show [140 - e.pos, 140 - (140 - e.pos)] = [140 - e.pos, e.pos]
    rw [back]

theorem GridLayer.xsOf_flip (e : GridLayer) (hs : e.start + e.len ≤ 140) :
    (e.xsOf.map fun xx => 140 - (xx + e.len)).Perm e.xsOf := by
  by_cases h : 2*e.start+e.len=140
  · have eq : e.xsOf = [e.start] := by unfold GridLayer.xsOf; rw [if_pos h]
    have back : 140 - (e.start + e.len) = e.start := by omega
    rw [eq]
    refine List.Perm.of_eq ?_
    show [140 - (e.start + e.len)] = [e.start]
    rw [back]
  · have eq : e.xsOf = [e.start, 140 - (e.start + e.len)] := by unfold GridLayer.xsOf; rw [if_neg h]
    have back : 140 - (140 - (e.start + e.len) + e.len) = e.start := by omega
    rw [eq]
    refine (List.Perm.of_eq ?_).trans (List.Perm.swap e.start (140 - (e.start + e.len)) [])
    show [140 - (e.start + e.len), 140 - (140 - (e.start + e.len) + e.len)] = [140 - (e.start + e.len), e.start]
    rw [back]

theorem GridLayer.orbit_flipPos (e : GridLayer) (hp : e.pos ≤ 140) :
    (e.orbit.map GridLayer.flipPos).Perm e.orbit := by
  have key : e.orbit.map GridLayer.flipPos =
      (e.ysOf.map fun yy => 140 - yy).flatMap fun yy =>
        e.xsOf.map fun xx => (⟨yy, xx, e.len, e.units⟩ : GridLayer) := by
    rw [e.orbit_eq, List.map_flatMap, List.flatMap_map]
    refine congrArg (fun g => e.ysOf.flatMap g) (funext fun yy => ?_)
    simp only [List.map_map]
    exact List.map_congr_left fun xx _ => rfl
  rw [key, e.orbit_eq]
  exact (e.ysOf_flip hp).flatMap_right _

theorem GridLayer.orbit_flipSpan (e : GridLayer) (hs : e.start + e.len ≤ 140) :
    (e.orbit.map GridLayer.flipSpan).Perm e.orbit := by
  have key : e.orbit.map GridLayer.flipSpan =
      e.ysOf.flatMap fun yy => (e.xsOf.map fun xx => 140 - (xx + e.len)).map fun xx =>
        (⟨yy, xx, e.len, e.units⟩ : GridLayer) := by
    rw [e.orbit_eq, List.map_flatMap]
    refine congrArg (fun g => e.ysOf.flatMap g) (funext fun yy => ?_)
    simp only [List.map_map]
    exact List.map_congr_left fun xx _ => rfl
  rw [key, e.orbit_eq]
  exact List.Perm.flatMap_left _ fun yy _ => (e.xsOf_flip hs).map _

theorem GridLayer.orbit_bounds (e : GridLayer) (hp : e.pos ≤ 140) (hs : e.start + e.len ≤ 140) :
    ∀ e' ∈ e.orbit, e'.pos ≤ 140 ∧ e'.start + e'.len ≤ 140 := by
  intro e' mem
  rw [e.orbit_eq, List.mem_flatMap] at mem
  obtain ⟨yy, hy, mem⟩ := mem
  rw [List.mem_map] at mem
  obtain ⟨xx, hx, rfl⟩ := mem
  have hy' : yy ≤ 140 := by
    unfold GridLayer.ysOf at hy
    by_cases h : e.pos = 70
    · rw [if_pos h] at hy
      simp at hy
      omega
    · rw [if_neg h] at hy
      simp at hy
      omega
  have hx' : xx + e.len ≤ 140 := by
    unfold GridLayer.xsOf at hx
    by_cases h : 2*e.start+e.len=140
    · rw [if_pos h] at hx
      simp at hx
      omega
    · rw [if_neg h] at hx
      simp at hx
      omega
  exact ⟨hy', hx'⟩

theorem gridEdges_flipPos (seeds : List ℕ) :
    ((gridEdges seeds).map GridLayer.flipPos).Perm (gridEdges seeds) := by
  unfold gridEdges
  rw [List.map_flatMap]
  exact List.Perm.flatMap_left _ fun code _ => (decode code).orbit_flipPos (decode_pos code)

theorem gridEdges_flipSpan (seeds : List ℕ)
    (hspan : ∀ code ∈ seeds, (decode code).start + (decode code).len ≤ 140) :
    ((gridEdges seeds).map GridLayer.flipSpan).Perm (gridEdges seeds) := by
  unfold gridEdges
  rw [List.map_flatMap]
  exact List.Perm.flatMap_left _ fun code mem => (decode code).orbit_flipSpan (hspan code mem)

theorem gridEdges_bounds (seeds : List ℕ)
    (hspan : ∀ code ∈ seeds, (decode code).start + (decode code).len ≤ 140) :
    ∀ e ∈ gridEdges seeds, e.pos ≤ 140 ∧ e.start + e.len ≤ 140 := by
  intro e mem
  unfold gridEdges at mem
  rw [List.mem_flatMap] at mem
  obtain ⟨code, hcode, he⟩ := mem
  exact (decode code).orbit_bounds (decode_pos code) (hspan code hcode) e he

theorem GridLayer.real_flipPos_pos (e : GridLayer) (hp : e.pos ≤ 140) :
    e.flipPos.real.pos = 14 - e.real.pos := by
  show ((140 - e.pos : ℕ) : ℝ) / 10 = 14 - (e.pos : ℝ) / 10
  rw [Nat.cast_sub hp]
  push_cast
  ring

theorem GridLayer.real_flipSpan_lo (e : GridLayer) (hs : e.start + e.len ≤ 140) :
    e.flipSpan.real.lo = 14 - e.real.hi := by
  show ((140 - (e.start + e.len) : ℕ) : ℝ) / 10 = 14 - ((e.start + e.len : ℕ) : ℝ) / 10
  rw [Nat.cast_sub hs]
  push_cast
  ring

theorem GridLayer.real_flipSpan_hi (e : GridLayer) (hs : e.start + e.len ≤ 140) :
    e.flipSpan.real.hi = 14 - e.real.lo := by
  have eq : 140 - (e.start + e.len) + e.len = 140 - e.start := by omega
  have le : e.start ≤ 140 := by omega
  show ((140 - (e.start + e.len) + e.len : ℕ) : ℝ) / 10 = 14 - (e.start : ℝ) / 10
  rw [eq, Nat.cast_sub le]
  push_cast
  ring

/-! ## 2. The two mirrors of the plane -/

theorem measurable_flipY : Measurable flipY := by
  refine measurable_pi_iff.mpr fun i => ?_
  fin_cases i
  · show Measurable fun p : Plane => p 0
    exact measurable_pi_apply 0
  · show Measurable fun p : Plane => (14 : ℝ) - p 1
    exact measurable_const.sub (measurable_pi_apply 1)

theorem measurable_swapP : Measurable swapP := by
  refine measurable_pi_iff.mpr fun i => ?_
  fin_cases i
  · show Measurable fun p : Plane => p 1
    exact measurable_pi_apply 1
  · show Measurable fun p : Plane => p 0
    exact measurable_pi_apply 0

theorem flipY_hPoint (y0 ξ : ℝ) : flipY (hPoint y0 ξ) = hPoint (14 - y0) ξ := by
  funext i
  fin_cases i <;> rfl

theorem flipY_vPoint (x0 η : ℝ) : flipY (vPoint x0 η) = vPoint x0 (14 - η) := by
  funext i
  fin_cases i <;> rfl

theorem swapP_hPoint (y0 ξ : ℝ) : swapP (hPoint y0 ξ) = vPoint y0 ξ := by
  funext i
  fin_cases i <;> rfl

theorem swapP_vPoint (x0 η : ℝ) : swapP (vPoint x0 η) = hPoint x0 η := by
  funext i
  fin_cases i <;> rfl

theorem reflect_preserves : MeasurePreserving (fun t : ℝ => 14 - t) (volume : Measure ℝ) volume :=
  Measure.measurePreserving_sub_left volume (14 : ℝ)

theorem flipY_preserves : MeasurePreserving flipY (volume : Measure Plane) volume := by
  have comp : ∀ i : Fin 2, MeasurePreserving ((![id, fun t : ℝ => 14 - t] : Fin 2 → ℝ → ℝ) i)
      (volume : Measure ℝ) volume := by
    intro i
    fin_cases i
    · exact MeasurePreserving.id volume
    · exact reflect_preserves
  have eq : flipY = fun (a : Plane) (i : Fin 2) =>
      (![id, fun t : ℝ => 14 - t] : Fin 2 → ℝ → ℝ) i (a i) := by
    funext p i
    fin_cases i <;> rfl
  rw [eq]
  exact volume_preserving_pi comp

theorem swapP_preserves : MeasurePreserving swapP (volume : Measure Plane) volume := by
  have eq : swapP = pointYX ∘ ⇑(MeasurableEquiv.finTwoArrow : (Fin 2 → ℝ) ≃ᵐ ℝ × ℝ) := by
    funext p i
    fin_cases i <;> rfl
  rw [eq]
  exact pointYX_preserves.comp (volume_preserving_finTwoArrow ℝ)

theorem hSeg_flipY (y0 a b : ℝ) {S : Set Plane} (hS : MeasurableSet S) :
    hSeg y0 a b (flipY ⁻¹' S) = hSeg (14 - y0) a b S := by
  rw [hSeg_apply y0 a b (measurable_flipY hS), hSeg_apply (14 - y0) a b hS]
  have sets : hPoint y0 ⁻¹' (flipY ⁻¹' S) = hPoint (14 - y0) ⁻¹' S := by
    ext ξ
    show flipY (hPoint y0 ξ) ∈ S ↔ hPoint (14 - y0) ξ ∈ S
    rw [flipY_hPoint]
  rw [sets]

theorem vSeg_flipY (x0 a b : ℝ) {S : Set Plane} (hS : MeasurableSet S) :
    vSeg x0 a b (flipY ⁻¹' S) = vSeg x0 (14 - b) (14 - a) S := by
  rw [vSeg_apply x0 a b (measurable_flipY hS), vSeg_apply x0 (14 - b) (14 - a) hS]
  have sets : vPoint x0 ⁻¹' (flipY ⁻¹' S) ∩ Icc a b =
      (fun η : ℝ => 14 - η) ⁻¹' (vPoint x0 ⁻¹' S ∩ Icc (14 - b) (14 - a)) := by
    ext η
    show (flipY (vPoint x0 η) ∈ S ∧ η ∈ Icc a b) ↔
      (vPoint x0 (14 - η) ∈ S ∧ 14 - η ∈ Icc (14 - b) (14 - a))
    rw [flipY_vPoint]
    refine and_congr_right fun _ => ?_
    constructor
    · intro h
      exact ⟨by linarith [h.2], by linarith [h.1]⟩
    · intro h
      exact ⟨by linarith [h.2], by linarith [h.1]⟩
  rw [sets]
  exact reflect_preserves.measure_preimage
    (((measurable_vPoint x0) hS).inter measurableSet_Icc).nullMeasurableSet

theorem hSeg_swap (y0 a b : ℝ) {S : Set Plane} (hS : MeasurableSet S) :
    hSeg y0 a b (swapP ⁻¹' S) = vSeg y0 a b S := by
  rw [hSeg_apply y0 a b (measurable_swapP hS), vSeg_apply y0 a b hS]
  have sets : hPoint y0 ⁻¹' (swapP ⁻¹' S) = vPoint y0 ⁻¹' S := by
    ext ξ
    show swapP (hPoint y0 ξ) ∈ S ↔ vPoint y0 ξ ∈ S
    rw [swapP_hPoint]
  rw [sets]

theorem vSeg_swap (x0 a b : ℝ) {S : Set Plane} (hS : MeasurableSet S) :
    vSeg x0 a b (swapP ⁻¹' S) = hSeg x0 a b S := by
  rw [vSeg_apply x0 a b (measurable_swapP hS), hSeg_apply x0 a b hS]
  have sets : vPoint x0 ⁻¹' (swapP ⁻¹' S) = hPoint x0 ⁻¹' S := by
    ext η
    show swapP (vPoint x0 η) ∈ S ↔ hPoint x0 η ∈ S
    rw [swapP_vPoint]
  rw [sets]

theorem rectArea_flipY {a c : ℝ} (hac : a + c = 14) {S : Set Plane} (hS : MeasurableSet S) (l r : ℝ) :
    rectArea l r a c (flipY ⁻¹' S) = rectArea l r a c S := by
  rw [rectArea_eq_restrict, Measure.restrict_apply (measurable_flipY hS), Measure.restrict_apply hS]
  have sets : flipY ⁻¹' S ∩ rectangle l r a c = flipY ⁻¹' (S ∩ rectangle l r a c) := by
    ext p
    show (flipY p ∈ S ∧ (p 0 ∈ Icc l r ∧ p 1 ∈ Icc a c)) ↔
      (flipY p ∈ S ∧ (p 0 ∈ Icc l r ∧ 14 - p 1 ∈ Icc a c))
    refine and_congr_right fun _ => and_congr_right fun _ => ?_
    constructor
    · intro h
      exact ⟨by linarith [h.2], by linarith [h.1]⟩
    · intro h
      exact ⟨by linarith [h.2], by linarith [h.1]⟩
  rw [sets]
  exact flipY_preserves.measure_preimage (hS.inter (rect_measurable l r a c)).nullMeasurableSet

theorem rectArea_swap (a c : ℝ) {S : Set Plane} (hS : MeasurableSet S) :
    rectArea a c a c (swapP ⁻¹' S) = rectArea a c a c S := by
  rw [rectArea_eq_restrict, Measure.restrict_apply (measurable_swapP hS), Measure.restrict_apply hS]
  have sets : swapP ⁻¹' S ∩ rectangle a c a c = swapP ⁻¹' (S ∩ rectangle a c a c) := by
    ext p
    show (swapP p ∈ S ∧ (p 0 ∈ Icc a c ∧ p 1 ∈ Icc a c)) ↔
      (swapP p ∈ S ∧ (p 1 ∈ Icc a c ∧ p 0 ∈ Icc a c))
    exact and_congr_right fun _ => and_comm
  rw [sets]
  exact swapP_preserves.measure_preimage (hS.inter (rect_measurable a c a c)).nullMeasurableSet

/-! ## 3. The boards -/

theorem hBoard_apply (layers : List Layer) (S : Set Plane) :
    hBoard layers S = (layers.map fun l => ENNReal.ofReal l.height * hSeg l.pos l.lo l.hi S).sum := by
  induction layers with
  | nil => simp [hBoard]
  | cons l ls ih => simp [hBoard_cons, ih]

theorem vBoard_apply (layers : List Layer) (S : Set Plane) :
    vBoard layers S = (layers.map fun l => ENNReal.ofReal l.height * vSeg l.pos l.lo l.hi S).sum := by
  induction layers with
  | nil => simp [vBoard]
  | cons l ls ih => simp [vBoard_cons, ih]

theorem hBoard_swap (layers : List Layer) {S : Set Plane} (hS : MeasurableSet S) :
    hBoard layers (swapP ⁻¹' S) = vBoard layers S := by
  rw [hBoard_apply, vBoard_apply]
  refine congrArg List.sum (List.map_congr_left fun l _ => ?_)
  show ENNReal.ofReal l.height * hSeg l.pos l.lo l.hi (swapP ⁻¹' S) =
    ENNReal.ofReal l.height * vSeg l.pos l.lo l.hi S
  rw [hSeg_swap _ _ _ hS]

theorem vBoard_swap (layers : List Layer) {S : Set Plane} (hS : MeasurableSet S) :
    vBoard layers (swapP ⁻¹' S) = hBoard layers S := by
  rw [hBoard_apply, vBoard_apply]
  refine congrArg List.sum (List.map_congr_left fun l _ => ?_)
  show ENNReal.ofReal l.height * vSeg l.pos l.lo l.hi (swapP ⁻¹' S) =
    ENNReal.ofReal l.height * hSeg l.pos l.lo l.hi S
  rw [vSeg_swap _ _ _ hS]

theorem hBoard_flipY (G : List GridLayer) (hG : ∀ e ∈ G, e.pos ≤ 140)
    (perm : (G.map GridLayer.flipPos).Perm G) {S : Set Plane} (hS : MeasurableSet S) :
    hBoard (G.map GridLayer.real) (flipY ⁻¹' S) = hBoard (G.map GridLayer.real) S := by
  rw [hBoard_apply, hBoard_apply, List.map_map, List.map_map]
  refine Eq.trans ?_ (perm.map _).sum_eq
  refine congrArg List.sum ?_
  rw [List.map_map]
  refine List.map_congr_left fun e mem => ?_
  have pos := GridLayer.real_flipPos_pos e (hG e mem)
  show ENNReal.ofReal e.real.height * hSeg e.real.pos e.real.lo e.real.hi (flipY ⁻¹' S) =
    ENNReal.ofReal e.real.height * hSeg e.flipPos.real.pos e.real.lo e.real.hi S
  rw [hSeg_flipY _ _ _ hS, pos]

theorem vBoard_flipY (G : List GridLayer) (hG : ∀ e ∈ G, e.start + e.len ≤ 140)
    (perm : (G.map GridLayer.flipSpan).Perm G) {S : Set Plane} (hS : MeasurableSet S) :
    vBoard (G.map GridLayer.real) (flipY ⁻¹' S) = vBoard (G.map GridLayer.real) S := by
  rw [vBoard_apply, vBoard_apply, List.map_map, List.map_map]
  refine Eq.trans ?_ (perm.map _).sum_eq
  refine congrArg List.sum ?_
  rw [List.map_map]
  refine List.map_congr_left fun e mem => ?_
  have lo := GridLayer.real_flipSpan_lo e (hG e mem)
  have hi := GridLayer.real_flipSpan_hi e (hG e mem)
  show ENNReal.ofReal e.real.height * vSeg e.real.pos e.real.lo e.real.hi (flipY ⁻¹' S) =
    ENNReal.ofReal e.real.height * vSeg e.real.pos e.flipSpan.real.lo e.flipSpan.real.hi S
  rw [vSeg_flipY _ _ _ hS, lo, hi]

/-- The funded board has the same mass in a measurable set and in its mirror image under `flipY`. -/
theorem gridMeasure_flipY (seeds : List ℕ)
    (hspan : ∀ code ∈ seeds, (decode code).start + (decode code).len ≤ 140)
    (S : Set Plane) (hS : MeasurableSet S) :
    gridMeasure seeds (flipY ⁻¹' S) = gridMeasure seeds S := by
  have bounds := gridEdges_bounds seeds hspan
  have hor := hBoard_flipY (gridEdges seeds) (fun e mem => (bounds e mem).1) (gridEdges_flipPos seeds) hS
  have ver := vBoard_flipY (gridEdges seeds) (fun e mem => (bounds e mem).2) (gridEdges_flipSpan seeds hspan) hS
  have patch := rectArea_flipY (a := 58/10) (c := 82/10) (by norm_num) hS (58/10) (82/10)
  simp only [gridMeasure, Measure.add_apply, Measure.smul_apply, smul_eq_mul]
  rw [hor, ver, patch]

/-- The funded board has the same mass in a measurable set and in its mirror image under `swapP`. -/
theorem gridMeasure_swap (seeds : List ℕ) (S : Set Plane) (hS : MeasurableSet S) :
    gridMeasure seeds (swapP ⁻¹' S) = gridMeasure seeds S := by
  have hor := hBoard_swap ((gridEdges seeds).map GridLayer.real) hS
  have ver := vBoard_swap ((gridEdges seeds).map GridLayer.real) hS
  have patch := rectArea_swap (58/10) (82/10) hS
  simp only [gridMeasure, Measure.add_apply, Measure.smul_apply, smul_eq_mul]
  rw [hor, ver, patch, add_comm (vBoard _ S) (hBoard _ S)]

#print axioms gridMeasure_flipY
#print axioms gridMeasure_swap

end SqPack.Funded
