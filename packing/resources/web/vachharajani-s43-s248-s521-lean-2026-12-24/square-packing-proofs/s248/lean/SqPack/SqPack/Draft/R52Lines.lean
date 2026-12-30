import SqPack.Draft.R52Hoist

/-!
Round 52 (Fable).  THE SLOTS OF A LEAF BY LINES.  The reviewer's `Fast51.total` evaluates the two moving faces of a
rail (`End.linear` twice, a minimum or a maximum) for EVERY slot, although they depend only on the line
`(axis, normal)` and the site.  Here the slots of a kit are the expansion of a list of lines (`expand`), the faces are
computed once a line (`faceOf`) and a segment costs one product and one comparison (`segSum`).

`lines_total`: her `total` on the expansion EQUALS the sum by lines (`linesTotal`), so `net_lines` rewrites her `net`
and `CheapLines.ok` gives her `Kit.OK` (hence her `Kit.fitted`) from the tests by lines:

* `matched`  once a line, without the pass that collects the distinct lines (`matched_expand`);
* `totals`   with the faces shared by the line (`netLines`);
* `order`, `bounds`, the window and the pixels as in `Hoist52.Cheap`, on the expansion.

Nothing is assumed: every statement is a theorem on the three standard axioms or on none.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Hoist52

open Ticket51 Fast51

/-- One rail line of a leaf with its listed segments `(segment, weight)`. -/
structure Line where
  axis : Bool
  normal : ℕ
  segs : List (ℕ × ℕ)

def Line.slots (line : Line) : List Slot := line.segs.map fun sw => ⟨line.axis, line.normal, sw.1, sw.2⟩

def expand : List Line → List Slot
  | [] => []
  | line :: rest => line.slots ++ expand rest

/-- The moving face of a line at one site: the reviewer's inner minimum (upper) or maximum (lower). -/
def faceOf (params : End) (grid : ℕ) (sample : Sample) (upper : Bool) : ℕ :=
  if upper then min (params.linear grid sample (params.upW 0) (params.upE 0))
      (params.linear grid sample (params.upW 1) (params.upE 1))
  else max (params.linear grid sample (params.dnW 0) (params.dnE 0))
      (params.linear grid sample (params.dnW 1) (params.dnE 1))

def segSum (params : End) (grid : ℕ) (upper : Bool) (face : ℕ) : List (ℕ × ℕ) → ℕ
  | [] => 0
  | sw :: rest => sw.2 * (if upper then min ((sw.1+1+params.bias)*params.scale grid) face
      else max ((sw.1+params.bias)*params.scale grid) face) + segSum params grid upper face rest

def linesTotal (params : End) (grid : ℕ) (sites : Sites) (site : Fin 4) (upper : Bool) : List Line → ℕ
  | [] => 0
  | line :: rest => segSum params grid upper (faceOf params grid (sites line.axis line.normal site) upper) line.segs
      + linesTotal params grid sites site upper rest

def netLines (params : End) (grid den : ℕ) (sites : Sites) (lines : List Line) (site : Fin 4) : ℚ :=
  ((linesTotal params grid sites site true lines : ℚ) - (linesTotal params grid sites site false lines : ℚ))
    /params.scale grid/10/den

theorem head_term (params : End) (grid : ℕ) (sample : Sample) (upper : Bool) (segment : ℕ) :
    (if upper then params.stop else params.start) grid segment sample =
      (if upper then min ((segment+1+params.bias)*params.scale grid) (faceOf params grid sample upper)
        else max ((segment+params.bias)*params.scale grid) (faceOf params grid sample upper)) := by
  cases upper <;> rfl

theorem seg_total (params : End) (grid : ℕ) (sites : Sites) (site : Fin 4) (upper : Bool) (axis : Bool) (normal : ℕ) :
    ∀ segs : List (ℕ × ℕ), total params grid sites (segs.map fun sw => (⟨axis, normal, sw.1, sw.2⟩ : Slot)) site upper =
      segSum params grid upper (faceOf params grid (sites axis normal site) upper) segs
  | [] => rfl
  | sw :: rest => by
    have ih := seg_total params grid sites site upper axis normal rest
    have step : total params grid sites ((sw :: rest).map fun sw => (⟨axis, normal, sw.1, sw.2⟩ : Slot)) site upper =
        sw.2 * (if upper then params.stop else params.start) grid sw.1 (sites axis normal site) +
          total params grid sites (rest.map fun sw => (⟨axis, normal, sw.1, sw.2⟩ : Slot)) site upper := rfl
    rw [step, ih, head_term]
    rfl

theorem total_append (params : End) (grid : ℕ) (sites : Sites) (first second : List Slot) (site : Fin 4) (upper : Bool) :
    total params grid sites (first ++ second) site upper =
      total params grid sites first site upper + total params grid sites second site upper := by
  unfold total
  rw [List.map_append, List.sum_append]

/-- The reviewer's `total` on the expansion is the sum by lines. -/
theorem lines_total (params : End) (grid : ℕ) (sites : Sites) (site : Fin 4) (upper : Bool) :
    ∀ lines : List Line, total params grid sites (expand lines) site upper = linesTotal params grid sites site upper lines
  | [] => rfl
  | line :: rest => by
    have ih := lines_total params grid sites site upper rest
    have split : expand (line :: rest) = line.slots ++ expand rest := rfl
    have head : total params grid sites line.slots site upper =
        segSum params grid upper (faceOf params grid (sites line.axis line.normal site) upper) line.segs :=
      seg_total params grid sites site upper line.axis line.normal line.segs
    rw [split, total_append, ih, head]
    rfl

theorem net_lines (params : End) (grid den : ℕ) (sites : Sites) (lines : List Line) (site : Fin 4) :
    net params grid den sites (expand lines) site = netLines params grid den sites lines site := by
  unfold net netLines
  rw [lines_total, lines_total]

theorem matched_expand (leaf : Leaf) (grid : ℕ) (sites : Sites) : ∀ lines : List Line,
    (∀ line ∈ lines, Matched leaf line.axis line.normal grid (sites line.axis line.normal)) →
    ∀ slot ∈ expand lines, Matched leaf slot.axis slot.normal grid (sites slot.axis slot.normal)
  | [], _, slot, mem => by
    have empty : slot ∈ ([] : List Slot) := mem
    cases empty
  | line :: rest, ok, slot, mem => by
    have split : slot ∈ line.slots ++ expand rest := mem
    rcases List.mem_append.mp split with here | later
    · obtain ⟨sw, -, same⟩ := List.mem_map.mp here
      subst same
      exact ok line (List.mem_cons.mpr (Or.inl rfl))
    · exact matched_expand leaf grid sites rest
        (fun other listed => ok other (List.mem_cons.mpr (Or.inr listed))) slot later

/-- The cheap tests of one leaf whose slots are given by lines. -/
structure CheapLines (kit : Kit) (lines : List Line) (e0 e1 n0 n1 : ℕ) : Prop where
  proper : kit.leaf.Proper
  gridPos : 0 < kit.grid
  denPos : 0 < kit.den
  railPos : 0 < kit.rden
  radiusPos : 0 ≤ kit.radius
  radiusOK : chartQ (2*kit.radius+1) 1 (2*kit.radius-1) kit.leaf.lo kit.leaf.hi
  lo : Calibrated kit.low kit.leaf.lo (feeQ kit.leaf.lo kit.leaf.hi)
  hi : Calibrated kit.high kit.leaf.hi (feeQ kit.leaf.lo kit.leaf.hi)
  order : ascending ((expand lines).map slotCode) = true
  bounds : ∀ slot ∈ expand lines, slot.normal < 230 ∧ slot.segment < 230 ∧
    Board49.unit * slot.weight ≤ kit.rden * (10 * Rate52.fastRate slot.normal slot.segment)
  matched : ∀ line ∈ lines, Matched kit.leaf line.axis line.normal kit.grid (kit.sites line.axis line.normal)
  westOK : (e0 : ℚ) ≤ kit.leaf.west - kit.radius
  eastOK : kit.leaf.east + kit.radius < (e1 : ℚ)
  southOK : (n0 : ℚ) ≤ kit.leaf.south - kit.radius
  northOK : kit.leaf.north + kit.radius < (n1 : ℚ)
  pixels : ∀ east, east < e1 → ∀ north, north < n1 → (e0 ≤ east ∧ n0 ≤ north ∧ east < 23 ∧ north < 23) →
    Board49.unit * (kit.base + kit.extra east north) ≤
      kit.den * (100*Board49.pixel 23 (Board49.column north) (Board49.column east))
  totals : ∀ site, 1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + netLines kit.low kit.grid kit.rden kit.sites lines site ∧
    1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + netLines kit.high kit.grid kit.rden kit.sites lines site

/-- THE HOIST BY LINES: the cheap tests give the reviewer's `Kit.OK` for a kit whose slots are the expansion. -/
theorem CheapLines.ok {kit : Kit} {lines : List Line} {e0 e1 n0 n1 : ℕ} (shape : kit.slots = expand lines)
    (cheap : CheapLines kit lines e0 e1 n0 n1) : kit.OK := by
  have bounds : ∀ slot ∈ kit.slots, slot.normal < 230 ∧ slot.segment < 230 ∧
      Board49.unit * slot.weight ≤ kit.rden * (10 * Rate52.fastRate slot.normal slot.segment) := by
    rw [shape]; exact cheap.bounds
  refine ⟨cheap.proper, cheap.gridPos, cheap.denPos, cheap.railPos, cheap.radiusPos, cheap.radiusOK,
    cheap.lo, cheap.hi, ?_, ?_, ?_, ?_, ?_⟩
  · rw [shape]; exact matched_expand kit.leaf kit.grid kit.sites lines cheap.matched
  · intro slot listed
    obtain ⟨small, short, paid⟩ := bounds slot listed
    rw [rate_eq slot.normal slot.segment small short]
    exact paid
  · apply ids_of_codes kit.slots
    · rw [shape]; exact cheap.order
    · exact fun slot listed => ⟨(bounds slot listed).1, (bounds slot listed).2.1⟩
  · exact pixels_of_window kit.leaf kit.radius e0 e1 n0 n1
      (fun east north => Board49.unit * (kit.base + kit.extra east north) ≤
        kit.den * (100*Board49.pixel 23 (Board49.column north) (Board49.column east)))
      cheap.westOK cheap.eastOK cheap.southOK cheap.northOK cheap.pixels
  · intro site
    rw [shape, net_lines, net_lines]
    exact cheap.totals site

#print axioms lines_total
#print axioms net_lines
#print axioms matched_expand
#print axioms CheapLines.ok

end SqPack.Hoist52
