import SqPack.Draft.R51FastKit
import SqPack.Draft.R52RateTable

/-!
Round 52 (Fable).  THE HOISTED FORM OF THE PER-LEAF KERNEL CHECKS of the reviewer's `Fast51.Kit.OK` (her gate of
round 51: "hoist ... line provenance, nodup/bounds, rate tables and reusable pixel reach checks").

`Cheap kit e0 e1 n0 n1` is a list of decidable tests that are cheap in the kernel, and `Cheap.ok` proves her `kit.OK`
from them, field by field and letter for letter, so that her `Kit.fitted` applies unchanged:

* `ids`      her quadratic `List.Nodup` of the addresses  <-  the natural-number codes of the slots are strictly
             increasing (`ascending`, one pass) and every slot is inside the board (`ids_of_codes`);
* `matched`  her eight rational equalities a SLOT  <-  the same test once a LINE (the distinct line codes of the
             slots: `matched_of_lines`; `Matched` does not depend on the segment);
* `weights`  her `Board49.rail` lookup a slot (a walk through an `Array` literal)  <-  one shift and one remainder
             (`Rate52.rate_fast`, proved once for the whole board);
* `pixels`   her 529 rational reach tests  <-  four rational comparisons that put the reach inside a window of
             cells, and the pixel test on the window only (`pixels_of_window`).

The other fields (`proper`, the positivity tests, the chart radius, the two calibrations, the eight totals) are hers,
unchanged.  Nothing is assumed: every statement below is a theorem on the three standard axioms or on none.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Hoist52

open Ticket51 Fast51

/-- The natural-number code of an address `(axis, normal, segment)`. -/
def codeOf (id : Bool × ℕ × ℕ) : ℕ := (cond id.1 65536 0) + 256 * id.2.1 + id.2.2

def slotCode (slot : Slot) : ℕ := codeOf (address slot)

/-- The natural-number code of the line of a slot. -/
def lineCode (slot : Slot) : ℕ := (cond slot.axis 256 0) + slot.normal

def lineAxis (code : ℕ) : Bool := decide (256 ≤ code)

def lineNormal (code : ℕ) : ℕ := code % 256

def above : ℕ → List ℕ → Bool
  | _, [] => true
  | last, next :: rest => decide (last < next) && above next rest

/-- A strictly increasing list of natural numbers: one pass. -/
def ascending : List ℕ → Bool
  | [] => true
  | first :: rest => above first rest

theorem above_lt : ∀ (rest : List ℕ) (last : ℕ), above last rest = true → ∀ value ∈ rest, last < value
  | [], _, _, _, mem => by cases mem
  | next :: rest, last, ok, value, mem => by
    have step : (decide (last < next) && above next rest) = true := ok
    have parts : last < next ∧ above next rest = true := by simpa using step
    rcases List.mem_cons.mp mem with same | later
    · rw [same]; exact parts.1
    · exact parts.1.trans (above_lt rest next parts.2 value later)

theorem above_nodup : ∀ (rest : List ℕ) (last : ℕ), above last rest = true → (last :: rest).Nodup
  | [], _, _ => List.nodup_singleton _
  | next :: rest, last, ok => by
    have step : (decide (last < next) && above next rest) = true := ok
    have parts : last < next ∧ above next rest = true := by simpa using step
    refine List.nodup_cons.mpr ⟨fun mem => ?_, above_nodup rest next parts.2⟩
    exact lt_irrefl last (above_lt (next :: rest) last ok last mem)

theorem ascending_nodup (codes : List ℕ) (ok : ascending codes = true) : codes.Nodup := by
  cases codes with
  | nil => exact List.nodup_nil
  | cons first rest => exact above_nodup rest first ok

/-- The reviewer's field `ids` from one pass over the codes. -/
theorem ids_of_codes (slots : List Slot) (order : ascending (slots.map slotCode) = true)
    (bounds : ∀ slot ∈ slots, slot.normal < 230 ∧ slot.segment < 230) :
    (slots.map address).Nodup ∧ ∀ id ∈ slots.map address, id.2.1 < 230 ∧ id.2.2 < 230 := by
  constructor
  · have codes : (slots.map slotCode).Nodup := ascending_nodup _ order
    apply List.Nodup.of_map codeOf
    rw [List.map_map]
    exact codes
  · intro id mem
    obtain ⟨slot, listed, same⟩ := List.mem_map.mp mem
    rw [← same]
    exact bounds slot listed

theorem line_axis (axis : Bool) (normal : ℕ) (small : normal < 230) :
    lineAxis ((cond axis 256 0) + normal) = axis := by
  cases axis
  · show lineAxis (0 + normal) = false
    exact decide_eq_false (by omega)
  · show lineAxis (256 + normal) = true
    exact decide_eq_true (by omega)

theorem line_normal (axis : Bool) (normal : ℕ) (small : normal < 230) :
    lineNormal ((cond axis 256 0) + normal) = normal := by
  cases axis
  · show (0 + normal) % 256 = normal
    omega
  · show (256 + normal) % 256 = normal
    omega

/-- The reviewer's field `matched` from the same test once a line. -/
theorem matched_of_lines (leaf : Leaf) (grid : ℕ) (sites : Sites) (slots : List Slot)
    (bounds : ∀ slot ∈ slots, slot.normal < 230)
    (lines : ∀ code ∈ (slots.map lineCode).dedup,
      Matched leaf (lineAxis code) (lineNormal code) grid (sites (lineAxis code) (lineNormal code))) :
    ∀ slot ∈ slots, Matched leaf slot.axis slot.normal grid (sites slot.axis slot.normal) := by
  intro slot listed
  have small := bounds slot listed
  have mem : lineCode slot ∈ (slots.map lineCode).dedup :=
    List.mem_dedup.mpr (List.mem_map.mpr ⟨slot, listed, rfl⟩)
  have result := lines _ mem
  have axisEq : lineAxis (lineCode slot) = slot.axis := line_axis slot.axis slot.normal small
  have normalEq : lineNormal (lineCode slot) = slot.normal := line_normal slot.axis slot.normal small
  rw [axisEq, normalEq] at result
  exact result

/-- The reviewer's `rate` is the fast table on the board. -/
theorem rate_eq (normal segment : ℕ) (small : normal < 230) (short : segment < 230) :
    rate normal segment = Rate52.fastRate normal segment :=
  Rate52.rate_fast normal small segment short

/-- The reviewer's field `pixels` from a window of cells that holds the reach. -/
theorem pixels_of_window (leaf : Leaf) (radius : ℚ) (e0 e1 n0 n1 : ℕ) (P : ℕ → ℕ → Prop)
    (westOK : (e0 : ℚ) ≤ leaf.west - radius) (eastOK : leaf.east + radius < (e1 : ℚ))
    (southOK : (n0 : ℚ) ≤ leaf.south - radius) (northOK : leaf.north + radius < (n1 : ℚ))
    (inner : ∀ east, east < e1 → ∀ north, north < n1 →
      (e0 ≤ east ∧ n0 ≤ north ∧ east < 23 ∧ north < 23) → P east north) :
    ∀ east, east < 23 → ∀ north, north < 23 → InRadius leaf radius east north → P east north := by
  intro east eastLt north northLt reach
  obtain ⟨a, b, c, d⟩ := reach
  have h1 : (e0 : ℚ) < (east : ℚ) + 1 := lt_of_le_of_lt westOK a
  have h2 : (east : ℚ) < (e1 : ℚ) := lt_of_le_of_lt b eastOK
  have h3 : (n0 : ℚ) < (north : ℚ) + 1 := lt_of_le_of_lt southOK c
  have h4 : (north : ℚ) < (n1 : ℚ) := lt_of_le_of_lt d northOK
  have g1 : e0 < east + 1 := by exact_mod_cast h1
  have g2 : east < e1 := by exact_mod_cast h2
  have g3 : n0 < north + 1 := by exact_mod_cast h3
  have g4 : north < n1 := by exact_mod_cast h4
  exact inner east g2 north g4 ⟨by omega, by omega, eastLt, northLt⟩

/-- The cheap tests of one leaf: every field is decidable and cheap in the kernel. -/
structure Cheap (kit : Kit) (e0 e1 n0 n1 : ℕ) : Prop where
  proper : kit.leaf.Proper
  gridPos : 0 < kit.grid
  denPos : 0 < kit.den
  railPos : 0 < kit.rden
  radiusPos : 0 ≤ kit.radius
  radiusOK : chartQ (2*kit.radius+1) 1 (2*kit.radius-1) kit.leaf.lo kit.leaf.hi
  lo : Calibrated kit.low kit.leaf.lo (feeQ kit.leaf.lo kit.leaf.hi)
  hi : Calibrated kit.high kit.leaf.hi (feeQ kit.leaf.lo kit.leaf.hi)
  order : ascending (kit.slots.map slotCode) = true
  bounds : ∀ slot ∈ kit.slots, slot.normal < 230 ∧ slot.segment < 230 ∧
    Board49.unit * slot.weight ≤ kit.rden * (10 * Rate52.fastRate slot.normal slot.segment)
  lines : ∀ code ∈ (kit.slots.map lineCode).dedup,
    Matched kit.leaf (lineAxis code) (lineNormal code) kit.grid (kit.sites (lineAxis code) (lineNormal code))
  westOK : (e0 : ℚ) ≤ kit.leaf.west - kit.radius
  eastOK : kit.leaf.east + kit.radius < (e1 : ℚ)
  southOK : (n0 : ℚ) ≤ kit.leaf.south - kit.radius
  northOK : kit.leaf.north + kit.radius < (n1 : ℚ)
  pixels : ∀ east, east < e1 → ∀ north, north < n1 → (e0 ≤ east ∧ n0 ≤ north ∧ east < 23 ∧ north < 23) →
    Board49.unit * (kit.base + kit.extra east north) ≤
      kit.den * (100*Board49.pixel 23 (Board49.column north) (Board49.column east))
  totals : ∀ site, 1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + net kit.low kit.grid kit.rden kit.sites kit.slots site ∧
    1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + net kit.high kit.grid kit.rden kit.sites kit.slots site

/-- THE HOIST: the cheap tests give the reviewer's `Kit.OK`, so her `Kit.fitted` applies unchanged. -/
theorem Cheap.ok {kit : Kit} {e0 e1 n0 n1 : ℕ} (cheap : Cheap kit e0 e1 n0 n1) : kit.OK where
  proper := cheap.proper
  gridPos := cheap.gridPos
  denPos := cheap.denPos
  railPos := cheap.railPos
  radiusPos := cheap.radiusPos
  radiusOK := cheap.radiusOK
  lo := cheap.lo
  hi := cheap.hi
  matched := matched_of_lines kit.leaf kit.grid kit.sites kit.slots
    (fun slot listed => (cheap.bounds slot listed).1) cheap.lines
  weights := by
    intro slot listed
    obtain ⟨small, short, paid⟩ := cheap.bounds slot listed
    rw [rate_eq slot.normal slot.segment small short]
    exact paid
  ids := ids_of_codes kit.slots cheap.order
    (fun slot listed => ⟨(cheap.bounds slot listed).1, (cheap.bounds slot listed).2.1⟩)
  pixels := pixels_of_window kit.leaf kit.radius e0 e1 n0 n1
    (fun east north => Board49.unit * (kit.base + kit.extra east north) ≤
      kit.den * (100*Board49.pixel 23 (Board49.column north) (Board49.column east)))
    cheap.westOK cheap.eastOK cheap.southOK cheap.northOK cheap.pixels
  totals := cheap.totals

#print axioms ascending_nodup
#print axioms ids_of_codes
#print axioms matched_of_lines
#print axioms rate_eq
#print axioms pixels_of_window
#print axioms Cheap.ok

end SqPack.Hoist52
