import SqPack.O1.RectStrip
import SqPack.O1.FullColumn

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# `a b - 7` unit squares need the whole `a × b` rectangle, `a, b ≥ 71`

`strong_of_boards` (`FullColumn`) asks for a light cover of `[0, w] × [0, b]` for every width `w ≥ 2`.  Here:

* `w ≥ 22` : the family's painted table (`rectBoard`), from the cover of side 23;
* `w = 21` : the mended table `strip21`, from one cover of `[0, 21] × [0, 23]`;
* `2 ≤ w ≤ 20` : vertical lines alone, `lineBoard`; the hypothesis `LineCover` speaks of the endless strip and does not
  mention `b`.

* `one_side_full` : for `b ≥ 71` and every `a ≥ 1`, `a b - 7` unit squares in `[0, A] × [0, b]` force `a ≤ A`;
* `whole_rectangle` : for `a, b ≥ 71`, `A ≤ a`, `B ≤ b`, they force `A = a` and `B = b`.

The covers are hypotheses: they are checked by exact programs outside Lean.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-! ### Lines that no board charges -/

/-- A vertical line off the sixtieths, or a line that is not parallel to an axis. -/
inductive Slant : Set Plane → Prop
  | vertical (c : ℝ) (off : ∀ j : ℤ, c ≠ (j:ℝ)/60) : Slant {p : Plane | p 0 = c}
  | tilted (n0 n1 c : ℝ) (h0 : n0 ≠ 0) (h1 : n1 ≠ 0) : Slant {p : Plane | n0 * p 0 + n1 * p 1 = c}

theorem onRails_of_slant {μ : Measure Plane} (h : ∀ S, Slant S → μ S = 0) : OnRails μ :=
  ⟨fun c off => h _ (.vertical c off), fun n0 n1 c h0 h1 => h _ (.tilted n0 n1 c h0 h1)⟩

theorem Slant.measurable {S : Set Plane} (slant : Slant S) : MeasurableSet S := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  cases slant with
  | vertical c off => exact measurableSet_eq_fun m0 measurable_const
  | tilted n0 n1 c h0 h1 => exact measurableSet_eq_fun ((m0.const_mul n0).add (m1.const_mul n1)) measurable_const

/-- A line has no area. -/
theorem line_null {n0 n1 c : ℝ} (h : n0 ≠ 0 ∨ n1 ≠ 0) :
    (volume : Measure Plane) {p : Plane | n0 * p 0 + n1 * p 1 = c} = 0 := by
  let L : Plane →ₗ[ℝ] ℝ := n0 • (LinearMap.proj 0 : Plane →ₗ[ℝ] ℝ) + n1 • (LinearMap.proj 1 : Plane →ₗ[ℝ] ℝ)
  have form (p : Plane) : L p = n0 * p 0 + n1 * p 1 := rfl
  have proper : LinearMap.ker L ≠ ⊤ := by
    intro top
    have zero (p : Plane) : n0 * p 0 + n1 * p 1 = 0 := by
      have mem : p ∈ LinearMap.ker L := by rw [top]; exact Submodule.mem_top
      exact LinearMap.mem_ker.mp mem
    have e0 : n0 * 1 + n1 * 0 = 0 := zero ![1, 0]
    have e1 : n0 * 0 + n1 * 1 = 0 := zero ![0, 1]
    rcases h with h | h
    · exact h (by linarith)
    · exact h (by linarith)
  rcases Set.eq_empty_or_nonempty {p : Plane | n0 * p 0 + n1 * p 1 = c} with empty | ⟨q, hq⟩
  · rw [empty, measure_empty]
  · have same : {p : Plane | n0 * p 0 + n1 * p 1 = c} = (fun p : Plane => p + (-q)) ⁻¹' (LinearMap.ker L : Set Plane) := by
      ext p
      have base : n0 * q 0 + n1 * q 1 = c := hq
      have moved : L (p + (-q)) = n0 * (p 0 + -(q 0)) + n1 * (p 1 + -(q 1)) := rfl
      have unfolded : p ∈ (fun p : Plane => p + (-q)) ⁻¹' (LinearMap.ker L : Set Plane) ↔ L (p + (-q)) = 0 := by
        rw [Set.mem_preimage, SetLike.mem_coe, LinearMap.mem_ker]
      rw [unfolded, moved]
      show n0 * p 0 + n1 * p 1 = c ↔ _
      constructor <;> intro eq <;> linarith
    rw [same, measure_preimage_add_right]
    exact Measure.addHaar_submodule volume _ proper

theorem Slant.area {S : Set Plane} (slant : Slant S) : (volume : Measure Plane) S = 0 := by
  cases slant with
  | vertical c off =>
    have same : {p : Plane | p 0 = c} = {p : Plane | (1:ℝ) * p 0 + 0 * p 1 = c} := by
      ext p
      show p 0 = c ↔ (1:ℝ) * p 0 + 0 * p 1 = c
      rw [one_mul, zero_mul, add_zero]
    rw [same]
    exact line_null (Or.inl one_ne_zero)
  | tilted n0 n1 c h0 h1 => exact line_null (Or.inl h0)

/-- A horizontal line meets it in one point at most. -/
theorem Slant.row {S : Set Plane} (slant : Slant S) (h : ℝ) :
    (volume : Measure ℝ) {x : ℝ | (![x, h] : Plane) ∈ S} = 0 := by
  cases slant with
  | vertical c off =>
    refine measure_mono_null (fun x mem => ?_) (Real.volume_singleton (a := c))
    have eq : x = c := mem
    exact eq
  | tilted n0 n1 c h0 h1 =>
    refine measure_mono_null (fun x mem => ?_) (Real.volume_singleton (a := (c - n1*h)/n0))
    have eq : n0 * x + n1 * h = c := mem
    show x = (c - n1*h)/n0
    rw [eq_div_iff h0]
    linarith

/-- A vertical line on the sixtieths meets it in one point at most. -/
theorem Slant.col {S : Set Plane} (slant : Slant S) (j : ℤ) :
    (volume : Measure ℝ) {y : ℝ | (![(j:ℝ)/60, y] : Plane) ∈ S} = 0 := by
  cases slant with
  | vertical c off =>
    refine measure_mono_null (fun y mem => ?_) (measure_empty (μ := (volume : Measure ℝ)))
    have eq : (j:ℝ)/60 = c := mem
    exact absurd eq.symm (off j)
  | tilted n0 n1 c h0 h1 =>
    refine measure_mono_null (fun y mem => ?_) (Real.volume_singleton (a := (c - n0*((j:ℝ)/60))/n1))
    have eq : n0 * ((j:ℝ)/60) + n1 * y = c := mem
    show y = (c - n0*((j:ℝ)/60))/n1
    rw [eq_div_iff h1]
    linarith

/-- A shift by whole numbers gives a line of the same kind. -/
theorem Slant.shift {S : Set Plane} (slant : Slant S) (idx : Lattice) : Slant (place idx ⁻¹' S) := by
  cases slant with
  | vertical c off =>
    have same : place idx ⁻¹' {p : Plane | p 0 = c} = {p : Plane | p 0 = c - (idx 0 : ℝ)} := by
      ext p
      show p 0 + (idx 0 : ℝ) = c ↔ p 0 = c - (idx 0 : ℝ)
      constructor <;> intro eq <;> linarith
    rw [same]
    refine .vertical _ fun j eq => off (j + 60 * idx 0) ?_
    push_cast
    linarith
  | tilted n0 n1 c h0 h1 =>
    have same : place idx ⁻¹' {p : Plane | n0 * p 0 + n1 * p 1 = c} =
        {p : Plane | n0 * p 0 + n1 * p 1 = c - n0 * (idx 0 : ℝ) - n1 * (idx 1 : ℝ)} := by
      ext p
      show n0 * (p 0 + (idx 0 : ℝ)) + n1 * (p 1 + (idx 1 : ℝ)) = c ↔ n0 * p 0 + n1 * p 1 = c - n0 * (idx 0 : ℝ) - n1 * (idx 1 : ℝ)
      constructor <;> intro eq <;> linarith
    rw [same]
    exact .tilted _ _ _ h0 h1

/-! ### The family's table and the mended table charge no such line -/

theorem restrict_null {α : Type*} [MeasurableSpace α] {μ : Measure α} {T S : Set α} (meas : MeasurableSet S)
    (null : μ S = 0) : μ.restrict T S = 0 := by
  rw [Measure.restrict_apply meas]
  exact measure_mono_null inter_subset_left null

theorem seedSegment_null {S : Set Plane} (slant : Slant S) (vertical : Bool) (phase : Fin 10) :
    Board49.seedSegment vertical phase S = 0 := by
  rw [Board49.seedSegment_eq, Measure.map_apply (Board49.segMap_embedding vertical phase).measurable slant.measurable]
  refine restrict_null ((Board49.segMap_embedding vertical phase).measurable slant.measurable) ?_
  cases vertical
  · rw [Board49.segMap_false]
    exact slant.row _
  · rw [Board49.segMap_true]
    have tenth : (phase.val : ℝ)/10 = ((6 * (phase.val : ℤ) : ℤ) : ℝ)/60 := by push_cast; ring
    rw [tenth]
    exact slant.col _

theorem fin_sum_apply {ι : Type*} (I : Finset ι) (μ : ι → Measure Plane) (S : Set Plane) :
    (∑ i ∈ I, μ i) S = ∑ i ∈ I, μ i S := by
  classical
  refine Finset.induction_on I ?_ ?_
  · simp
  · intro a s ha ih
    rw [Finset.sum_insert ha, Finset.sum_insert ha, Measure.add_apply, ih]

theorem seed_null {S : Set Plane} (slant : Slant S) : Board49.seed S = 0 := by
  have area : (volume : Measure Plane).restrict Board49.cell S = 0 :=
    restrict_null slant.measurable slant.area
  have form : Board49.seed = (volume : Measure Plane).restrict Board49.cell +
      (∑ phase : Fin 10, Board49.seedSegment false phase) + ∑ phase : Fin 10, Board49.seedSegment true phase := rfl
  have rows : ∑ phase : Fin 10, Board49.seedSegment false phase S = 0 :=
    Finset.sum_eq_zero fun phase _ => seedSegment_null slant false phase
  have cols : ∑ phase : Fin 10, Board49.seedSegment true phase S = 0 :=
    Finset.sum_eq_zero fun phase _ => seedSegment_null slant true phase
  rw [form, Measure.add_apply, Measure.add_apply, fin_sum_apply, fin_sum_apply, area, rows, cols, add_zero, add_zero]

theorem rectBoard_null (paint : Paint) (depth : ℕ) (side : Fin 2 → ℕ) {S : Set Plane} (slant : Slant S) :
    rectBoard Board49.seed paint depth side S = 0 := by
  rw [rectBoard, Measure.sum_apply _ slant.measurable, ENNReal.tsum_eq_zero]
  intro idx
  have meas : Measurable (place idx) := by unfold place; fun_prop
  rw [rectPanel, Measure.map_apply meas slant.measurable]
  exact withDensity_absolutelyContinuous _ _ (seed_null (slant.shift idx))

theorem strip21_null (b : ℕ) {S : Set Plane} (slant : Slant S) : strip21 b S = 0 := by
  have middle : (21/2 : ℝ) = ((630:ℤ):ℝ)/60 := by norm_num
  have rail : endRail (21/2) (ENNReal.ofReal (3/2000)) 10 (b:ℝ) S = 0 := by
    rw [endRail_apply _ _ _ _ slant.measurable, middle]
    have null : (volume : Measure ℝ) ((fun y : ℝ => (![((630:ℤ):ℝ)/60, y] : Plane)) ⁻¹' S ∩ ends 10 (b:ℝ)) = 0 :=
      measure_mono_null inter_subset_left (slant.col 630)
    rw [null, mul_zero]
  rw [strip21, Measure.add_apply, rectBoard_null _ _ _ slant, rail, add_zero]

/-- The family's table of `[0, a] × [0, b]` weighs less than `a b - 7`. -/
theorem rectBoard_light {a b : ℕ} (wide : 22 ≤ a) (high : 22 ≤ b) :
    rectBoard Board49.seed Board49.paint 10 ![a, b] (rect ![(a:ℝ), (b:ℝ)]) < ((a*b-7 : ℕ) : ENNReal) := by
  obtain ⟨e, rfl⟩ := Nat.exists_eq_add_of_le wide
  obtain ⟨f, rfl⟩ := Nat.exists_eq_add_of_le high
  have table := rect_budget Board49.seed Board49.paint 10 e f
  rw [Board49.integrals, sideWalls_tape, endWalls_tape, Board49.core_tape, mul_one] at table
  have shape : (![((22+e : ℕ):ℝ), ((22+f : ℕ):ℝ)] : Fin 2 → ℝ) = fun axis => ((![2*10+2+e, 2*10+2+f] axis : ℕ) : ℝ) := by
    funext axis
    fin_cases axis <;> rfl
  have budget : rectBoard Board49.seed Board49.paint 10 ![22+e, 22+f] (rect ![((22+e : ℕ):ℝ), ((22+f : ℕ):ℝ)]) ≤
      outside Board49.tapeTable + ((f:ENNReal)*22 + (e:ENNReal)*22 + (e:ENNReal)*(f:ENNReal)) := by
    rw [shape]
    exact table
  have cast : (f:ENNReal)*22 + (e:ENNReal)*22 + (e:ENNReal)*(f:ENNReal) = ((f*22 + e*22 + e*f : ℕ) : ENNReal) := by
    first
      | (push_cast; ring1)
      | (push_cast; done)
      | (norm_cast; done)
      | (simp; done)
  rw [cast] at budget
  have count : 477 + (f*22 + e*22 + e*f) = (22+e)*(22+f) - 7 := by
    have product : (22+e)*(22+f) = 484 + (f*22 + e*22 + e*f) := by ring
    omega
  calc
    _ ≤ outside Board49.tapeTable + ((f*22 + e*22 + e*f : ℕ) : ENNReal) := budget
    _ < 477 + ((f*22 + e*22 + e*f : ℕ) : ENNReal) :=
      ENNReal.add_lt_add_right (ENNReal.natCast_ne_top _) Board49.outside_tape
    _ = _ := by
      rw [← count]
      first
        | (push_cast; ring1)
        | (push_cast; done)
        | (norm_cast; done)
        | (simp; done)

/-! ### Vertical lines alone -/

/-- The weight `r k` per unit of length on the line `x = k/60`, `0 ≤ k ≤ 60 w`, over the heights `[0, b]`. -/
def lineBoard (w : ℕ) (r : ℕ → ENNReal) (b : ℝ) : Measure Plane :=
  ∑ k ∈ Finset.range (60*w+1), r k • ((volume : Measure ℝ).restrict (Icc 0 b)).map (fun y : ℝ => (![(k:ℝ)/60, y] : Plane))

/-- Every closed unit square with `0 ≤ x ≤ w` cuts from the lines `x = k/60` lengths whose weighted sum is at least 1.
Nothing is said about heights: this is a condition on the endless strip. -/
def LineCover (w : ℕ) (r : ℕ → ENNReal) : Prop :=
  ∀ tile : USq, (∀ p ∈ tile.closedSet, 0 ≤ p 0 ∧ p 0 ≤ (w:ℝ)) →
    1 ≤ ∑ k ∈ Finset.range (60*w+1), r k * (volume : Measure ℝ) {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet}

theorem lineBoard_apply (w : ℕ) (r : ℕ → ENNReal) (b : ℝ) {S : Set Plane} (meas : MeasurableSet S) :
    lineBoard w r b S =
      ∑ k ∈ Finset.range (60*w+1), r k * (volume : Measure ℝ) ({y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ S} ∩ Icc 0 b) := by
  unfold lineBoard
  rw [fin_sum_apply]
  refine Finset.sum_congr rfl fun k _ => ?_
  have form : (r k • ((volume : Measure ℝ).restrict (Icc 0 b)).map (fun y : ℝ => (![(k:ℝ)/60, y] : Plane))) S =
      r k * (volume : Measure ℝ) ((fun y : ℝ => (![(k:ℝ)/60, y] : Plane)) ⁻¹' S ∩ Icc 0 b) := by
    rw [Measure.smul_apply, smul_eq_mul, Measure.map_apply (lift_measurable _) meas,
      Measure.restrict_apply (lift_measurable _ meas)]
  exact form

theorem lineBoard_null (w : ℕ) (r : ℕ → ENNReal) (b : ℝ) {S : Set Plane} (slant : Slant S) : lineBoard w r b S = 0 := by
  rw [lineBoard_apply w r b slant.measurable]
  refine Finset.sum_eq_zero fun k _ => ?_
  have line := slant.col (k:ℤ)
  rw [Int.cast_natCast] at line
  have null : (volume : Measure ℝ) ({y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ S} ∩ Icc 0 b) = 0 :=
    measure_mono_null inter_subset_left line
  rw [null, mul_zero]

theorem lineBoard_cover {w : ℕ} {r : ℕ → ENNReal} (cover : LineCover w r) (b : ℝ) :
    IsRectCover ![(w:ℝ), b] (lineBoard w r b) := by
  intro tile fits
  have wide : ∀ p ∈ tile.closedSet, 0 ≤ p 0 ∧ p 0 ≤ (w:ℝ) := fun p mem => fits mem 0
  rw [lineBoard_apply w r b (measurable_tile tile)]
  refine (cover tile wide).trans_eq (Finset.sum_congr rfl fun k _ => ?_)
  have inside : {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet} ⊆ Icc 0 b := by
    intro y mem
    have source : (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet := mem
    have bounds : 0 ≤ y ∧ y ≤ b := fits source 1
    exact bounds
  rw [inter_eq_left.mpr inside]

theorem lineBoard_mass (w : ℕ) (r : ℕ → ENNReal) (b : ℕ) {S : Set Plane} (meas : MeasurableSet S) :
    lineBoard w r (b:ℝ) S ≤ (∑ k ∈ Finset.range (60*w+1), r k) * (b:ENNReal) := by
  rw [lineBoard_apply w r _ meas, Finset.sum_mul]
  refine Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left ?_ bot_le
  calc
    _ ≤ (volume : Measure ℝ) (Icc (0:ℝ) (b:ℝ)) := measure_mono inter_subset_right
    _ = (b:ENNReal) := by rw [Real.volume_Icc, sub_zero, ENNReal.ofReal_natCast]

/-- The totals of the nineteen tables `work/opus/r4/strips/strip_w.json`, in units of `10^-7`. -/
def stripTotal : ℕ → ℕ
  | 2 => 12071093 | 3 => 24005447 | 4 => 35294202 | 5 => 46154022 | 6 => 56756948 | 7 => 67200600 | 8 => 77540849
  | 9 => 87826210 | 10 => 98048330 | 11 => 108230257 | 12 => 118389778 | 13 => 128545689 | 14 => 138699513
  | 15 => 148847584 | 16 => 158756231 | 17 => 168832522 | 18 => 178913307 | 19 => 188975901 | 20 => 199007323
  | _ => 0

/-- With these totals the lines weigh less than `w b - 7` from the height 71 on. -/
theorem light_of_total {w b : ℕ} (low : 2 ≤ w) (high : w ≤ 20) (tall : 71 ≤ b) {total : ENNReal}
    (bound : total * ((10000000 : ℕ) : ENNReal) ≤ (stripTotal w : ENNReal)) :
    total * (b:ENNReal) < ((w*b-7 : ℕ) : ENNReal) := by
  by_contra heavy
  have least : ((w*b-7 : ℕ) : ENNReal) ≤ total * b := not_lt.mp heavy
  have scaled : (((w*b-7)*10000000 : ℕ) : ENNReal) ≤ ((stripTotal w * b : ℕ) : ENNReal) := by
    rw [Nat.cast_mul, Nat.cast_mul]
    calc
      _ ≤ total * b * ((10000000 : ℕ) : ENNReal) := mul_le_mul_of_nonneg_right least bot_le
      _ = total * ((10000000 : ℕ) : ENNReal) * b := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right bound bot_le
  have count : (w*b-7)*10000000 ≤ stripTotal w * b := by
    first
      | exact Nat.cast_le.mp scaled
      | exact_mod_cast scaled
  clear scaled least heavy bound
  interval_cases w <;>
    first
      | (simp only [stripTotal] at count; omega)
      | (norm_num [stripTotal] at count; omega)
      | (unfold stripTotal at count; omega)

/-! ### The theorem -/

/-- **One side full.** Let `b ≥ 71` and `a ≥ 1`. If `a b - 7` unit squares with pairwise disjoint interiors, any
rotations, lie in `[0, A] × [0, b]`, then `a ≤ A`. -/
theorem one_side_full (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) (r : ℕ → ℕ → ENNReal)
    (lines : ∀ w, 2 ≤ w → w ≤ 20 → LineCover w (r w))
    (totals : ∀ w, 2 ≤ w → w ≤ 20 →
      (∑ k ∈ Finset.range (60*w+1), r w k) * ((10000000 : ℕ) : ENNReal) ≤ (stripTotal w : ENNReal))
    {a b : ℕ} (pos : 1 ≤ a) (tall : 71 ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A := by
  refine strong_of_boards pos (by omega) (fun w low _ => ?_) packed
  rcases Nat.lt_or_ge w 21 with small | large
  · have high : w ≤ 20 := by omega
    exact ⟨lineBoard w (r w) b, onRails_of_slant fun S slant => lineBoard_null w (r w) b slant,
      lineBoard_cover (lines w low high) b,
      (lineBoard_mass w (r w) b (rect_measurable _)).trans_lt (light_of_total low high tall (totals w low high))⟩
  rcases Nat.eq_or_lt_of_le large with rfl | wider
  · have width : ((21:ℕ):ℝ) = 21 := by norm_num
    rw [width]
    exact ⟨strip21 b, onRails_of_slant fun S slant => strip21_null b slant, strip21_cover strip (by omega),
      strip21_light (by omega)⟩
  · have shape : (![(w:ℝ), (b:ℝ)] : Fin 2 → ℝ) = fun axis => ((![w, b] axis : ℕ) : ℝ) := by
      funext axis
      fin_cases axis <;> rfl
    have enough : ∀ axis, 2 * 10 + 2 ≤ (![w, b] : Fin 2 → ℕ) axis :=
      Fin.forall_fin_two.mpr ⟨by show 22 ≤ w; omega, by show 22 ≤ b; omega⟩
    have whole : IsRectCover ![(w:ℝ), (b:ℝ)] (rectBoard Board49.seed Board49.paint 10 ![w, b]) := by
      rw [shape]
      exact rect_cover_of_reference (depth := 10) (side := ![w, b]) enough Board49.seed Board49.paint cover
    exact ⟨rectBoard Board49.seed Board49.paint 10 ![w, b],
      onRails_of_slant fun S slant => rectBoard_null _ _ _ slant, whole, rectBoard_light (by omega) (by omega)⟩

/-- **The whole rectangle.** Let `a, b ≥ 71`, `A ≤ a` and `B ≤ b`. If `a b - 7` unit squares with pairwise disjoint
interiors, any rotations, lie in `[0, A] × [0, B]`, then `A = a` and `B = b`. -/
theorem whole_rectangle (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) (r : ℕ → ℕ → ENNReal)
    (lines : ∀ w, 2 ≤ w → w ≤ 20 → LineCover w (r w))
    (totals : ∀ w, 2 ≤ w → w ≤ 20 →
      (∑ k ∈ Finset.range (60*w+1), r w k) * ((10000000 : ℕ) : ENNReal) ≤ (stripTotal w : ENNReal))
    {a b : ℕ} (wide : 71 ≤ a) (tall : 71 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b := by
  have first := one_side_full cover strip r lines totals (by omega) tall (packed.mono le_rfl inB)
  have turned : RectPackable (b*a-7) B A := by
    rw [Nat.mul_comm b a]
    exact packed.swap
  have second := one_side_full cover strip r lines totals (by omega) wide (turned.mono le_rfl inA)
  exact ⟨le_antisymm inA first, le_antisymm inB second⟩

#print axioms line_null
#print axioms seed_null
#print axioms rectBoard_null
#print axioms strip21_null
#print axioms rectBoard_light
#print axioms lineBoard_cover
#print axioms light_of_total
#print axioms one_side_full
#print axioms whole_rectangle

end SqPack.O1
