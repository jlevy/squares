import SqPack.O1.GridTable
import SqPack.Draft.R52Clamped
import SqPack.Draft.R53PixelBank

/-!
# A box of tiles is paid by an integer table

The library proves that one box of centres and turns is paid on the painted board of side 23 (`Fast51.Kit.fitted`).  The geometry in
that proof (rails, slabs, charts) does not know the board; the board enters by its densities only.  This module does the same for any
table `T : Grid`, with its own densities for vertical and for horizontal lines, on the rectangle `[0, w] × [0, B]`:

* `Grid.list_le` : distinct rail pieces of the table weigh at most what the table has on its lines;
* `Grid.join` : a base density, extra pixels and rails with sum at least 1 give mass at least 1;
* `Grid.OK` : the tests of a box, all of them comparisons of rational or whole numbers;
* `Grid.fitted` : **a box that passes is paid**: every closed unit square of the box inside `[0, w] × [0, B]` has mass at least 1.

Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open Ticket51 Common51 Fast51 Hoist52 Chord49

/-! ### Rail pieces -/

/-- The number of the piece `segment` of the line `normal`: vertical lines for `true`, horizontal lines for `false`. -/
def Grid.rate (T : Grid) (axis : Bool) (normal segment : ℕ) : ℕ := bif axis then T.v normal segment else T.h segment normal

/-- The piece belongs to the table and its line is not the far wall. -/
def Grid.Has (T : Grid) (axis : Bool) (normal segment : ℕ) : Prop :=
  normal < 10*(bif axis then T.w else T.B) ∧ segment < 10*(bif axis then T.B else T.w)

theorem tenth_index (n : ℕ) : ((n/10 : ℕ) : ℝ) + ((n%10 : ℕ) : ℝ)/10 = (n:ℝ)/10 := by
  have h : 10*(n/10) + n%10 = n := Nat.div_add_mod n 10
  have r : (10:ℝ)*((n/10 : ℕ) : ℝ) + ((n%10 : ℕ) : ℝ) = (n:ℝ) := by exact_mod_cast h
  linarith

theorem tenth_end (n : ℕ) : ((n/10 : ℕ) : ℝ) + (((n%10 : ℕ) : ℝ)+1)/10 = ((n:ℝ)+1)/10 := by
  have h := tenth_index n
  linarith

theorem section_col (S : Set Plane) (n s : ℕ) : boardSection true n s S = colOf S n ∩ tenth s := by
  unfold boardSection
  rw [if_pos rfl, tenth_index n, tenth_index s, tenth_end s]
  rfl

theorem section_row (S : Set Plane) (n s : ℕ) : boardSection false n s S = rowOf S n ∩ tenth s := by
  unfold boardSection
  rw [if_neg Bool.false_ne_true, tenth_index n, tenth_index s, tenth_end s]
  rfl

/-- What a set has on the piece `(axis, normal, segment)`, in units of `10^-7`. -/
def Grid.piece (T : Grid) (S : Set Plane) (id : Bool × ℕ × ℕ) : ENNReal :=
  ((T.rate id.1 id.2.1 id.2.2 : ℕ) : ENNReal) * volume (boardSection id.1 id.2.1 id.2.2 S)

/-- Distinct pieces of the table weigh at most what the table has on its lines. -/
theorem Grid.list_le (T : Grid) {S : Set Plane} (meas : MeasurableSet S) (ids : List (Bool × ℕ × ℕ)) (nodup : ids.Nodup)
    (inside : ∀ id ∈ ids, T.Has id.1 id.2.1 id.2.2) : (ids.map (T.piece S)).sum ≤ T.upright S + T.level S := by
  let eV : ℕ × ℕ ↪ Bool × ℕ × ℕ := ⟨fun p => (true, p), fun _ _ h => (Prod.mk.inj h).2⟩
  let eH : ℕ × ℕ ↪ Bool × ℕ × ℕ := ⟨fun p => (false, p), fun _ _ h => (Prod.mk.inj h).2⟩
  let V : Finset (Bool × ℕ × ℕ) := (Finset.range (10*T.w+1) ×ˢ Finset.range (10*T.B)).map eV
  let H : Finset (Bool × ℕ × ℕ) := (Finset.range (10*T.B+1) ×ˢ Finset.range (10*T.w)).map eH
  have ver : T.upright S = ∑ id ∈ V, T.piece S id := by
    change T.upright S = ∑ id ∈ (Finset.range (10*T.w+1) ×ˢ Finset.range (10*T.B)).map eV, T.piece S id
    rw [T.upright_apply meas, Finset.sum_map, Finset.sum_product]
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
    change _ = ((T.v i j : ℕ) : ENNReal) * volume (boardSection true i j S)
    rw [section_col]
  have hor : T.level S = ∑ id ∈ H, T.piece S id := by
    change T.level S = ∑ id ∈ (Finset.range (10*T.B+1) ×ˢ Finset.range (10*T.w)).map eH, T.piece S id
    rw [T.level_apply meas, Finset.sum_map, Finset.sum_product, Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
    change _ = ((T.h i j : ℕ) : ENNReal) * volume (boardSection false j i S)
    rw [section_row]
  have apart : Disjoint V H := by
    refine Finset.disjoint_left.mpr fun id one two => ?_
    obtain ⟨p, -, rfl⟩ := Finset.mem_map.mp one
    obtain ⟨q, -, same⟩ := Finset.mem_map.mp two
    exact Bool.false_ne_true (congrArg Prod.fst same)
  have sub : ids.toFinset ⊆ V ∪ H := by
    intro id mem
    have has := inside id (List.mem_toFinset.mp mem)
    obtain ⟨axis, normal, segment⟩ := id
    cases axis
    · refine Finset.mem_union_right _ (Finset.mem_map.mpr ⟨(normal, segment), ?_, rfl⟩)
      exact Finset.mem_product.mpr ⟨Finset.mem_range.mpr (Nat.lt_succ_of_lt has.1), Finset.mem_range.mpr has.2⟩
    · refine Finset.mem_union_left _ (Finset.mem_map.mpr ⟨(normal, segment), ?_, rfl⟩)
      exact Finset.mem_product.mpr ⟨Finset.mem_range.mpr (Nat.lt_succ_of_lt has.1), Finset.mem_range.mpr has.2⟩
  calc (ids.map (T.piece S)).sum = ∑ id ∈ ids.toFinset, T.piece S id := (List.sum_toFinset _ nodup).symm
    _ ≤ ∑ id ∈ V ∪ H, T.piece S id := Finset.sum_le_sum_of_subset sub
    _ = ∑ id ∈ V, T.piece S id + ∑ id ∈ H, T.piece S id := Finset.sum_union apart
    _ = T.upright S + T.level S := by rw [ver, hor]

/-! ### Cells -/

/-- The unit cells of the rectangle cover a tile up to a null set. -/
theorem Grid.spread (T : Grid) (tile : USq) (fits : tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)]) :
    (1 : ENNReal) ≤ ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, volume (tile.closedSet ∩ unitCell i j) := by
  have full : (1 : ENNReal) ≤ (volume : Measure Plane) tile.closedSet := Board49.tile_volume tile
  have xx : ∀ᵐ p : Plane, p 0 ≠ (T.w:ℝ) := Measure.ae_eval_ne (fun _ : Fin 2 => (volume : Measure ℝ)) _ _
  have yy : ∀ᵐ p : Plane, p 1 ≠ (T.B:ℝ) := Measure.ae_eval_ne (fun _ : Fin 2 => (volume : Measure ℝ)) _ _
  have r0 : (volume : Measure Plane) {p : Plane | p 0 = (T.w:ℝ)} = 0 := by
    have h := ae_iff.mp xx
    simpa only [ne_eq, not_not] using h
  have t0 : (volume : Measure Plane) {p : Plane | p 1 = (T.B:ℝ)} = 0 := by
    have h := ae_iff.mp yy
    simpa only [ne_eq, not_not] using h
  have sub : tile.closedSet ⊆ (⋃ i ∈ Finset.range T.w, ⋃ j ∈ Finset.range T.B, tile.closedSet ∩ unitCell i j) ∪
      ({p : Plane | p 0 = (T.w:ℝ)} ∪ {p : Plane | p 1 = (T.B:ℝ)}) := by
    intro p mem
    have box : ∀ i : Fin 2, 0 ≤ p i ∧ p i ≤ (![(T.w:ℝ), (T.B:ℝ)] : Fin 2 → ℝ) i := fits mem
    have b0 : 0 ≤ p 0 ∧ p 0 ≤ (T.w:ℝ) := box 0
    have b1 : 0 ≤ p 1 ∧ p 1 ≤ (T.B:ℝ) := box 1
    by_cases h0 : p 0 = (T.w:ℝ)
    · exact Or.inr (Or.inl h0)
    by_cases h1 : p 1 = (T.B:ℝ)
    · exact Or.inr (Or.inr h1)
    refine Or.inl ?_
    refine Set.mem_iUnion₂.mpr ⟨⌊p 0⌋₊, Finset.mem_range.mpr ((Nat.floor_lt b0.1).mpr (lt_of_le_of_ne b0.2 h0)), ?_⟩
    refine Set.mem_iUnion₂.mpr ⟨⌊p 1⌋₊, Finset.mem_range.mpr ((Nat.floor_lt b1.1).mpr (lt_of_le_of_ne b1.2 h1)), ?_⟩
    exact ⟨mem, ⟨Nat.floor_le b0.1, Nat.lt_floor_add_one _⟩, Nat.floor_le b1.1, Nat.lt_floor_add_one _⟩
  calc (1 : ENNReal) ≤ volume tile.closedSet := full
    _ ≤ volume ((⋃ i ∈ Finset.range T.w, ⋃ j ∈ Finset.range T.B, tile.closedSet ∩ unitCell i j) ∪
        ({p : Plane | p 0 = (T.w:ℝ)} ∪ {p : Plane | p 1 = (T.B:ℝ)})) := measure_mono sub
    _ ≤ volume (⋃ i ∈ Finset.range T.w, ⋃ j ∈ Finset.range T.B, tile.closedSet ∩ unitCell i j) +
        volume ({p : Plane | p 0 = (T.w:ℝ)} ∪ {p : Plane | p 1 = (T.B:ℝ)}) := measure_union_le _ _
    _ ≤ (∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, volume (tile.closedSet ∩ unitCell i j)) + 0 :=
        add_le_add ((measure_biUnion_finset_le _ _).trans (Finset.sum_le_sum fun i _ => measure_biUnion_finset_le _ _))
          (le_of_eq (measure_union_null r0 t0))
    _ = _ := add_zero _

/-- A number of the table as a density. -/
theorem tag_eq (n : ℕ) : ((10000000 : ℕ) : ENNReal)⁻¹ * ((n : ℕ) : ENNReal) = Board49.ticks 10000000 n := by
  unfold Board49.ticks
  rw [ENNReal.ofReal_div_of_pos (by norm_num), ENNReal.ofReal_natCast, ENNReal.ofReal_natCast, ENNReal.div_eq_inv_mul]

/-- **The join**: a base density below every cell the tile meets, extra pixels, and rails, with sum at least 1. -/
theorem Grid.join (T : Grid) (tile : USq) (fits : tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)]) (base : ENNReal)
    (extra : ℕ → ℕ → ENNReal)
    (safe : ∀ i ∈ Finset.range T.w, ∀ j ∈ Finset.range T.B,
      base + extra i j ≤ Board49.ticks 10000000 (T.c i j) ∨ (volume : Measure Plane) (tile.closedSet ∩ unitCell i j) = 0)
    (pixelPart railPart : ENNReal)
    (pixelsPaid : pixelPart ≤ ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, extra i j * volume (tile.closedSet ∩ unitCell i j))
    (railsPaid : railPart ≤ ((10000000 : ℕ) : ENNReal)⁻¹ * (T.upright tile.closedSet + T.level tile.closedSet))
    (total : 1 ≤ base + (pixelPart + railPart)) : 1 ≤ T.measure tile.closedSet := by
  have meas := measurable_tile tile
  have cells : base + pixelPart ≤ ((10000000 : ℕ) : ENNReal)⁻¹ * T.inner tile.closedSet := by
    rw [T.inner_apply meas, Finset.mul_sum]
    have low : base ≤ ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, base * volume (tile.closedSet ∩ unitCell i j) := by
      calc base = base * 1 := (mul_one _).symm
        _ ≤ base * ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, volume (tile.closedSet ∩ unitCell i j) :=
            mul_le_mul le_rfl (T.spread tile fits) zero_le zero_le
        _ = _ := by simp only [Finset.mul_sum]
    refine (add_le_add low pixelsPaid).trans ?_
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_le_sum fun i hi => ?_
    rw [← Finset.sum_add_distrib, Finset.mul_sum]
    refine Finset.sum_le_sum fun j hj => ?_
    rw [← mul_assoc, tag_eq, ← add_mul]
    rcases safe i hi j hj with paid | empty
    · exact mul_le_mul paid le_rfl zero_le zero_le
    · rw [empty, mul_zero, mul_zero]
  have split : T.measure tile.closedSet = ((10000000 : ℕ) : ENNReal)⁻¹ * T.inner tile.closedSet +
      ((10000000 : ℕ) : ENNReal)⁻¹ * (T.upright tile.closedSet + T.level tile.closedSet) := by
    rw [T.measure_apply]
    unfold Grid.mass
    rw [Measure.add_apply, Measure.add_apply, ← mul_add, add_comm]
  rw [split]
  refine total.trans ?_
  rw [← add_assoc]
  exact add_le_add cells railsPaid

/-! ### The tests of a box -/

/-- The tests of a box of centres and turns against the table `T`. -/
structure Grid.OK (T : Grid) (kit : Kit) : Prop where
  proper : kit.leaf.Proper
  gridPos : 0 < kit.grid
  denPos : 0 < kit.den
  railPos : 0 < kit.rden
  radiusPos : 0 ≤ kit.radius
  radiusOK : chartQ (2*kit.radius+1) 1 (2*kit.radius-1) kit.leaf.lo kit.leaf.hi
  lo : Calibrated kit.low kit.leaf.lo (feeQ kit.leaf.lo kit.leaf.hi)
  hi : Calibrated kit.high kit.leaf.hi (feeQ kit.leaf.lo kit.leaf.hi)
  matched : ∀ slot ∈ kit.slots, Matched kit.leaf slot.axis slot.normal kit.grid (kit.sites slot.axis slot.normal)
  weights : ∀ slot ∈ kit.slots, 10000000 * slot.weight ≤ kit.rden * T.rate slot.axis slot.normal slot.segment
  ids : (kit.slots.map address).Nodup ∧ ∀ id ∈ kit.slots.map address, T.Has id.1 id.2.1 id.2.2
  pixels : ∀ i, i < T.w → ∀ j, j < T.B → InRadius kit.leaf kit.radius i j →
    10000000 * (kit.base + kit.extra i j) ≤ kit.den * T.c i j
  totals : ∀ site, 1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + net kit.low kit.grid kit.rden kit.sites kit.slots site ∧
    1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + net kit.high kit.grid kit.rden kit.sites kit.slots site

theorem Grid.rail_payment (T : Grid) (kit : Kit) (ok : T.OK kit) (tile : USq) (turn : ℝ) (inside : Inside kit.leaf tile turn) :
    ENNReal.ofReal (poseSum kit.rden kit.rails (alpha kit.leaf tile) (beta kit.leaf tile) (rho kit.leaf turn)) ≤
      ((10000000 : ℕ) : ENNReal)⁻¹ * (T.upright tile.closedSet + T.level tile.closedSet) := by
  have faces := slots_ok kit.leaf _ kit.low kit.high ok.lo ok.hi kit.grid ok.gridPos kit.sites kit.slots ok.matched
  let term : Rail → ENNReal := fun rail =>
    ((10000000 : ℕ) : ENNReal)⁻¹ * T.piece tile.closedSet (rail.vertical, rail.normal, rail.segment)
  have money (rail : Rail) (mem : rail ∈ kit.rails) : ENNReal.ofReal ((rail.weight : ℝ)/kit.rden) *
      volume (Leaf50.sectionSet rail.vertical tile rail.level rail.start rail.stop) ≤ term rail := by
    obtain ⟨slot,listed,rfl⟩ := List.mem_map.mp mem
    have weights := ok.weights slot listed
    have hd : (0 : ℝ) < kit.rden := by exact_mod_cast ok.railPos
    have ht : (0 : ℝ) < ((10000000 : ℕ) : ℝ) := by norm_num
    have cast : ((10000000 * slot.weight : ℕ) : ℝ) ≤ ((kit.rden * T.rate slot.axis slot.normal slot.segment : ℕ) : ℝ) := by
      exact_mod_cast weights
    have dense : ENNReal.ofReal ((slot.weight : ℝ)/kit.rden) ≤
        Board49.ticks 10000000 (T.rate slot.axis slot.normal slot.segment) := by
      unfold Board49.ticks
      apply ENNReal.ofReal_le_ofReal
      rw [div_le_div_iff₀ hd ht]
      push_cast at cast ⊢
      linarith only [cast]
    rw [section_eq]
    change _ ≤ ((10000000 : ℕ) : ENNReal)⁻¹ * (((T.rate slot.axis slot.normal slot.segment : ℕ) : ENNReal) *
      volume (boardSection slot.axis slot.normal slot.segment tile.closedSet))
    rw [← mul_assoc, tag_eq]
    exact mul_le_mul dense le_rfl zero_le zero_le
  have charged := rails_mass kit.rden kit.rails tile (alpha kit.leaf tile) (beta kit.leaf tile) (rho kit.leaf turn)
    (fun rail listed => rail_sound kit.leaf ok.proper rail (faces rail listed) tile turn inside)
  have pull : ∀ slots : List Slot, ((slots.map (Slot.rail kit.low kit.high kit.grid kit.sites)).map term).sum =
      ((10000000 : ℕ) : ENNReal)⁻¹ * ((slots.map address).map (T.piece tile.closedSet)).sum := by
    intro slots
    induction slots with
    | nil => simp only [List.map_nil, List.sum_nil, mul_zero]
    | cons slot rest ih =>
      simp only [List.map_cons, List.sum_cons]
      rw [ih, mul_add]
      rfl
  refine charged.trans ((sum_mono kit.rails _ term money).trans ?_)
  change ((kit.slots.map (Slot.rail kit.low kit.high kit.grid kit.sites)).map term).sum ≤ _
  rw [pull]
  exact mul_le_mul le_rfl (T.list_le (measurable_tile tile) _ ok.ids.1 ok.ids.2) zero_le zero_le

theorem cell_same (i j : ℕ) : Board49.cellAt i j = unitCell i j := rfl

/-- **A box that passes the tests is paid by the table.** -/
theorem Grid.fitted (T : Grid) (kit : Kit) (ok : T.OK kit) (tile : USq) (turn : ℝ) (inside : Inside kit.leaf tile turn)
    (fits : tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)])
    (pixels : ENNReal.ofReal (mix (bilinear (alpha kit.leaf tile) (beta kit.leaf tile)) (fun site => (kit.credits site : ℝ))) ≤
      ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, Board49.ticks kit.den (kit.extra i j) * volume (tile.closedSet ∩ unitCell i j)) :
    1 ≤ T.measure tile.closedSet := by
  let pix := mix (bilinear (alpha kit.leaf tile) (beta kit.leaf tile)) (fun site => (kit.credits site : ℝ))
  let lines := poseSum kit.rden kit.rails (alpha kit.leaf tile) (beta kit.leaf tile) (rho kit.leaf turn)
  have safe (i : ℕ) (hi : i ∈ Finset.range T.w) (j : ℕ) (hj : j ∈ Finset.range T.B) :
      Board49.ticks kit.den kit.base + Board49.ticks kit.den (kit.extra i j) ≤ Board49.ticks 10000000 (T.c i j) ∨
        (volume : Measure Plane) (tile.closedSet ∩ unitCell i j) = 0 := by
    by_cases reach : InRadius kit.leaf kit.radius i j
    · left
      have h := ok.pixels i (Finset.mem_range.mp hi) j (Finset.mem_range.mp hj) reach
      have hd : (0 : ℝ) < kit.den := by exact_mod_cast ok.denPos
      have ht : (0 : ℝ) < ((10000000 : ℕ) : ℝ) := by norm_num
      have cast : ((10000000 * (kit.base + kit.extra i j) : ℕ) : ℝ) ≤ ((kit.den * T.c i j : ℕ) : ℝ) := by exact_mod_cast h
      unfold Board49.ticks
      rw [← ENNReal.ofReal_add (by positivity) (by positivity), ← add_div]
      apply ENNReal.ofReal_le_ofReal
      rw [div_le_div_iff₀ hd ht]
      push_cast at cast ⊢
      linarith only [cast]
    · right
      rw [← cell_same]
      exact outside_chart_reach kit.leaf ok.proper kit.radius ok.radiusPos ok.radiusOK tile turn inside i j reach
  have first (site : Fin 4) : 1 ≤ (kit.base : ℝ)/kit.den+(kit.credits site : ℝ)+firstSum kit.rden kit.rails site := by
    have val := (ok.totals site).1
    rw [← first_net kit.low kit.high] at val
    have h := (Rat.cast_le (K := ℝ)).mpr val
    simpa only [Rat.cast_one,Rat.cast_add,Rat.cast_div,Rat.cast_natCast,cast_ratSum,firstSum,Kit.rails] using h
  have last (site : Fin 4) : 1 ≤ (kit.base : ℝ)/kit.den+(kit.credits site : ℝ)+lastSum kit.rden kit.rails site := by
    have val := (ok.totals site).2
    rw [← last_net kit.low kit.high] at val
    have h := (Rat.cast_le (K := ℝ)).mpr val
    simpa only [Rat.cast_one,Rat.cast_add,Rat.cast_div,Rat.cast_natCast,cast_ratSum,lastSum,Kit.rails] using h
  obtain ⟨⟨a0,a1⟩,⟨b0,b1⟩,⟨r0,r1⟩,_,_,_⟩ := position kit.leaf ok.proper tile turn inside
  have funded : 1 ≤ (kit.base : ℝ)/kit.den + pix + lines := by
    dsimp only [pix,lines]; rw [poseSum_eq]
    exact moving_vertex_total _ _ _ _ _ _ (bilinear_nonneg a0 a1 b0 b1) (bilinear_sum _ _) r0 r1 first last
  apply T.join tile fits (Board49.ticks kit.den kit.base) (fun i j => Board49.ticks kit.den (kit.extra i j))
    safe (ENNReal.ofReal pix) (ENNReal.ofReal lines) pixels (T.rail_payment kit ok tile turn inside)
  rw [add_assoc] at funded
  calc
    (1 : ENNReal) = ENNReal.ofReal (1 : ℝ) := ENNReal.ofReal_one.symm
    _ ≤ _ := (ENNReal.ofReal_le_ofReal funded).trans (ENNReal.ofReal_add_le.trans (add_le_add le_rfl ENNReal.ofReal_add_le))

/-! ### Pixels of many cells, and the tests from lines -/

theorem Grid.mixed (T : Grid) (tile : USq) (weights : Fin 4 → ℝ) (den : ℕ) (extra : ℕ → ℕ → ℕ)
    (keys : Finset (ℕ × ℕ)) (areas : ℕ × ℕ → Fin 4 → ℚ)
    (bounded : ∀ key ∈ keys, key.1 < T.w ∧ key.2 < T.B)
    (paid : ∀ key ∈ keys, ENNReal.ofReal (mix weights (fun site => (areas key site : ℝ))) ≤
      volume (tile.closedSet ∩ unitCell key.1 key.2)) :
    ENNReal.ofReal (mix weights (fun site => ((∑ key ∈ keys,
      (extra key.1 key.2 : ℚ) / den * areas key site : ℚ) : ℝ))) ≤
      ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, Board49.ticks den (extra i j) * volume (tile.closedSet ∩ unitCell i j) := by
  let term (key : ℕ × ℕ) := Board49.ticks den (extra key.1 key.2) * volume (tile.closedSet ∩ unitCell key.1 key.2)
  have interchange : mix weights (fun site => ∑ key ∈ keys, (extra key.1 key.2 : ℝ) / den * (areas key site : ℝ)) =
      ∑ key ∈ keys, (extra key.1 key.2 : ℝ) / den * mix weights (fun site => (areas key site : ℝ)) := by
    unfold mix
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun key _ => Finset.sum_congr rfl fun site _ => by ring
  simp only [Rat.cast_sum, Rat.cast_mul, Rat.cast_div, Rat.cast_natCast, interchange]
  refine (ofReal_sum_le _ keys).trans ?_
  have first : ∑ key ∈ keys, ENNReal.ofReal ((extra key.1 key.2 : ℝ) / den * mix weights (fun site => (areas key site : ℝ))) ≤
      ∑ key ∈ keys, term key := by
    apply Finset.sum_le_sum
    intro key mem
    rw [ENNReal.ofReal_mul (by positivity : (0 : ℝ) ≤ (extra key.1 key.2 : ℝ) / den)]
    exact mul_le_mul le_rfl (paid key mem) zero_le zero_le
  have subset : keys ⊆ Finset.range T.w ×ˢ Finset.range T.B := by
    intro key mem
    simpa only [Finset.mem_product, Finset.mem_range] using bounded key mem
  have middle : ∑ key ∈ keys, term key ≤ ∑ key ∈ Finset.range T.w ×ˢ Finset.range T.B, term key :=
    Finset.sum_le_sum_of_subset subset
  exact first.trans (middle.trans_eq (Finset.sum_product' _ _ (fun i j => term (i,j))))

theorem Grid.pixels_of_window (T : Grid) (leaf : Leaf) (radius : ℚ) (west east south north : ℕ) (test : ℕ → ℕ → Prop)
    (left : (west : ℚ) ≤ max 0 (leaf.west - radius)) (right : leaf.east + radius < (east : ℚ))
    (bottom : (south : ℚ) ≤ max 0 (leaf.south - radius)) (top : leaf.north + radius < (north : ℚ))
    (within : ∀ col, col < east → ∀ row, row < north → (west ≤ col ∧ south ≤ row ∧ col < T.w ∧ row < T.B) → test col row) :
    ∀ col, col < T.w → ∀ row, row < T.B → InRadius leaf radius col row → test col row := by
  intro col colLt row rowLt reach
  obtain ⟨colLo, colHi, rowLo, rowHi⟩ := reach
  have one : (west : ℚ) < (col : ℚ) + 1 := left.trans_lt (max_lt (by positivity) colLo)
  have two : (south : ℚ) < (row : ℚ) + 1 := bottom.trans_lt (max_lt (by positivity) rowLo)
  have lowCol : west < col + 1 := by exact_mod_cast one
  have lowRow : south < row + 1 := by exact_mod_cast two
  have highCol : col < east := by exact_mod_cast colHi.trans_lt right
  have highRow : row < north := by exact_mod_cast rowHi.trans_lt top
  exact within col highCol row highRow ⟨by omega, by omega, colLt, rowLt⟩

/-- The tests of a box whose rails come in lines at the standard samples. -/
theorem Grid.std_ok (T : Grid) (small : 10*T.w ≤ 230 ∧ 10*T.B ≤ 230) (kit : Kit) (lines : List Line) (cx cy : Fin 4 → ℕ)
    (west east south north : ℕ)
    (shape : kit.slots = expand lines) (samples : kit.sites = stdSites kit.grid cx cy)
    (proper : kit.leaf.Proper) (gridPos : 0 < kit.grid) (denPos : 0 < kit.den) (railPos : 0 < kit.rden)
    (radiusPos : 0 ≤ kit.radius) (radiusOK : chartQ (2*kit.radius+1) 1 (2*kit.radius-1) kit.leaf.lo kit.leaf.hi)
    (low : Calibrated kit.low kit.leaf.lo (feeQ kit.leaf.lo kit.leaf.hi))
    (high : Calibrated kit.high kit.leaf.hi (feeQ kit.leaf.lo kit.leaf.hi))
    (order : ascending ((expand lines).map slotCode) = true)
    (bounds : ∀ slot ∈ expand lines, T.Has slot.axis slot.normal slot.segment ∧
      10000000 * slot.weight ≤ kit.rden * T.rate slot.axis slot.normal slot.segment)
    (corners : Corners kit.leaf kit.grid cx cy)
    (lineFit : ∀ line ∈ lines, LineFit kit.grid cx cy line.axis line.normal)
    (left : (west : ℚ) ≤ max 0 (kit.leaf.west - kit.radius)) (right : kit.leaf.east + kit.radius < (east : ℚ))
    (bottom : (south : ℚ) ≤ max 0 (kit.leaf.south - kit.radius)) (top : kit.leaf.north + kit.radius < (north : ℚ))
    (pixels : ∀ col, col < east → ∀ row, row < north → (west ≤ col ∧ south ≤ row ∧ col < T.w ∧ row < T.B) →
      10000000 * (kit.base + kit.extra col row) ≤ kit.den * T.c col row)
    (totals : ∀ site, 1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + netLines kit.low kit.grid kit.rden kit.sites lines site ∧
      1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + netLines kit.high kit.grid kit.rden kit.sites lines site) : T.OK kit := by
  have short : ∀ slot ∈ expand lines, slot.normal < 230 ∧ slot.segment < 230 := by
    intro slot listed
    obtain ⟨⟨one, two⟩, _⟩ := bounds slot listed
    cases h : slot.axis <;> rw [h] at one two <;> simp only [cond_true, cond_false] at one two <;> omega
  refine ⟨proper, gridPos, denPos, railPos, radiusPos, radiusOK, low, high, ?_, ?_, ?_, ?_, ?_⟩
  · rw [shape, samples]
    apply matched_expand
    exact fun line listed => matched_std kit.leaf kit.grid gridPos cx cy corners line.axis line.normal (lineFit line listed)
  · rw [shape]
    exact fun slot listed => (bounds slot listed).2
  · rw [shape]
    refine ⟨(ids_of_codes _ order short).1, fun id mem => ?_⟩
    obtain ⟨slot, listed, rfl⟩ := List.mem_map.mp mem
    exact (bounds slot listed).1
  · exact T.pixels_of_window kit.leaf kit.radius west east south north _ left right bottom top pixels
  · intro site
    rw [shape, net_lines, net_lines]
    exact totals site

#print axioms Grid.list_le
#print axioms Grid.join
#print axioms Grid.fitted
#print axioms Grid.std_ok

end SqPack.O1
