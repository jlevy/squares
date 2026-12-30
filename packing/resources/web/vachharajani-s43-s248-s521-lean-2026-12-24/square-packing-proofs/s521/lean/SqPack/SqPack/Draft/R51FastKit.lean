import SqPack.Draft.R51FastTotals
import SqPack.Draft.R51Total
import SqPack.Draft.R51Inject
import SqPack.Draft.R51Join
import SqPack.Draft.R51ChartReach
import SqPack.Draft.R51CommonStack

open MeasureTheory

noncomputable section

namespace SqPack.Fast51

open Ticket51 Common51 Chord49

structure Kit where
  leaf : Leaf
  radius : ℚ
  grid : ℕ
  den : ℕ
  rden : ℕ
  base : ℕ
  extra : ℕ → ℕ → ℕ
  credits : Fin 4 → ℚ
  low : End
  high : End
  sites : Sites
  slots : List Slot

def address (slot : Slot) := (slot.axis,slot.normal,slot.segment)

def rate (normal segment : ℕ) := Board49.rail 23 (Board49.railRow (normal/10) (normal%10)) (10*Board49.column (segment/10)+segment%10)

def Kit.rails (kit : Kit) := kit.slots.map (Slot.rail kit.low kit.high kit.grid kit.sites)

structure Kit.OK (kit : Kit) : Prop where
  proper : kit.leaf.Proper
  gridPos : 0 < kit.grid
  denPos : 0 < kit.den
  railPos : 0 < kit.rden
  radiusPos : 0 ≤ kit.radius
  radiusOK : chartQ (2*kit.radius+1) 1 (2*kit.radius-1) kit.leaf.lo kit.leaf.hi
  lo : Calibrated kit.low kit.leaf.lo (feeQ kit.leaf.lo kit.leaf.hi)
  hi : Calibrated kit.high kit.leaf.hi (feeQ kit.leaf.lo kit.leaf.hi)
  matched : ∀ slot ∈ kit.slots, Matched kit.leaf slot.axis slot.normal kit.grid (kit.sites slot.axis slot.normal)
  weights : ∀ slot ∈ kit.slots, Board49.unit * slot.weight ≤ kit.rden * (10*rate slot.normal slot.segment)
  ids : (kit.slots.map address).Nodup ∧ ∀ id ∈ kit.slots.map address, id.2.1 < 230 ∧ id.2.2 < 230
  pixels : ∀ east, east < 23 → ∀ north, north < 23 → InRadius kit.leaf kit.radius east north →
    Board49.unit * (kit.base + kit.extra east north) ≤ kit.den * (100*Board49.pixel 23 (Board49.column north) (Board49.column east))
  totals : ∀ site, 1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + net kit.low kit.grid kit.rden kit.sites kit.slots site ∧
    1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + net kit.high kit.grid kit.rden kit.sites kit.slots site

theorem Kit.rail_payment (kit : Kit) (ok : kit.OK) (tile : USq) (turn : ℝ) (inside : Inside kit.leaf tile turn) :
    ENNReal.ofReal (poseSum kit.rden kit.rails (alpha kit.leaf tile) (beta kit.leaf tile) (rho kit.leaf turn)) ≤
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, Board49.railsOnly east north tile.closedSet := by
  have faces := slots_ok kit.leaf _ kit.low kit.high ok.lo ok.hi kit.grid ok.gridPos kit.sites kit.slots ok.matched
  have money (rail : Rail) (mem : rail ∈ kit.rails) : ENNReal.ofReal ((rail.weight : ℝ)/kit.rden) *
      volume (Leaf50.sectionSet rail.vertical tile rail.level rail.start rail.stop) ≤ railTerm tile.closedSet rail.vertical rail.normal rail.segment := by
    obtain ⟨slot,listed,rfl⟩ := List.mem_map.mp mem
    have weights := ok.weights slot listed
    have hd : (0 : ℝ) < kit.rden := by exact_mod_cast ok.railPos
    have hu : (0 : ℝ) < Board49.unit := by norm_num [Board49.unit]
    have cast : ((Board49.unit * slot.weight : ℕ) : ℝ) ≤ ((kit.rden * (10 * rate slot.normal slot.segment) : ℕ) : ℝ) := by exact_mod_cast weights
    have dense : ENNReal.ofReal ((slot.weight : ℝ)/kit.rden) ≤ Board49.normalized (10*rate slot.normal slot.segment) := by
      apply ENNReal.ofReal_le_ofReal; rw [div_le_div_iff₀ hd hu]; push_cast at cast ⊢; linarith only [cast]
    rw [section_eq]
    exact mul_le_mul dense le_rfl zero_le zero_le
  have charged := rails_mass kit.rden kit.rails tile (alpha kit.leaf tile) (beta kit.leaf tile) (rho kit.leaf turn)
    (fun rail listed => rail_sound kit.leaf ok.proper rail (faces rail listed) tile turn inside)
  have subset := list_le_cells tile.closedSet (kit.slots.map address) ok.ids.1 ok.ids.2
  rw [List.map_map] at subset
  refine charged.trans ((sum_mono kit.rails _ _ money).trans ?_)
  simpa only [Kit.rails,List.map_map,Function.comp_def,address,Slot.rail] using subset

theorem Kit.fitted (kit : Kit) (ok : kit.OK) (tile : USq) (turn : ℝ) (inside : Inside kit.leaf tile turn) (fits : tile.closedSet ⊆ box 23)
    (pixels : ENNReal.ofReal (mix (bilinear (alpha kit.leaf tile) (beta kit.leaf tile)) (fun site => (kit.credits site : ℝ))) ≤
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, Board49.ticks kit.den (kit.extra east north) * volume (tile.closedSet ∩ Board49.cellAt east north)) :
    1 ≤ Painted42.board Board49.seed Board49.paint 10 23 tile.closedSet := by
  let pix := mix (bilinear (alpha kit.leaf tile) (beta kit.leaf tile)) (fun site => (kit.credits site : ℝ))
  let lines := poseSum kit.rden kit.rails (alpha kit.leaf tile) (beta kit.leaf tile) (rho kit.leaf turn)
  have safe (east : ℕ) (he : east ∈ Finset.range 23) (north : ℕ) (hn : north ∈ Finset.range 23) :
      Board49.ticks kit.den kit.base + Board49.ticks kit.den (kit.extra east north) ≤ Board49.normalized
        (100*Board49.pixel 23 (Board49.column north) (Board49.column east)) ∨ volume (tile.closedSet ∩ Board49.cellAt east north) = 0 := by
    by_cases reach : InRadius kit.leaf kit.radius east north
    · left; have sum := Board49.rounded_density _ kit.base _ _ ok.denPos (Nat.le_add_right _ _)
            (ok.pixels east (Finset.mem_range.mp he) north (Finset.mem_range.mp hn) reach)
      rwa [Nat.add_sub_cancel_left] at sum
    · exact Or.inr (outside_chart_reach kit.leaf ok.proper kit.radius ok.radiusPos ok.radiusOK tile turn inside east north reach)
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
  apply leaf_join tile fits (Board49.ticks kit.den kit.base) (fun east north => Board49.ticks kit.den (kit.extra east north))
    safe (ENNReal.ofReal pix) (ENNReal.ofReal lines) pixels (kit.rail_payment ok tile turn inside)
  rw [add_assoc] at funded
  calc
    (1 : ENNReal) = ENNReal.ofReal (1 : ℝ) := ENNReal.ofReal_one.symm
    _ ≤ _ := (ENNReal.ofReal_le_ofReal funded).trans (ENNReal.ofReal_add_le.trans (add_le_add le_rfl ENNReal.ofReal_add_le))

#print axioms Kit.rail_payment
#print axioms Kit.fitted

end SqPack.Fast51
