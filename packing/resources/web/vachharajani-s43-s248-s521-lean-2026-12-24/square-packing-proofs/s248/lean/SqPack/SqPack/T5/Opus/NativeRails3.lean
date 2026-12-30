import SqPack.T5.Opus.NativeCore3
import SqPack.Draft.R52Clamped

/-!
Team 5, Opus seat, round 4 (third checker: ticks of 1/163840).  SOUNDNESS OF THE COMPILED CHECKER, PART 1: THE RAILS AND THE BOARD TABLES.
The accumulators of `segGo` / `linesGo` are `Hoist52.linesTotal`, a line list that passes `chain` is an increasing slot
list on the board (`Hoist52.ascending`), and the table entries are lowered densities of the board.
-/

namespace SqPack.T5.Opus.Native3

open Ticket51 Fast51 Hoist52

/-- The reviewer's end of a chart. -/
def EndN.toEnd (en : EndN) : End := ⟨1048576, 256, ![en.w0, en.w1], ![en.e0, en.e1], ![en.p0, en.p1], ![en.q0, en.q1]⟩

/-- The reviewer's line. -/
def LineN.toLine (l : LineN) : Line :=
  ⟨l.axis, l.normal, (List.range' l.s0 l.cnt).map fun s => (s, table.getD (230 * l.normal + s) 0)⟩

theorem scale_eq (en : EndN) : en.toEnd.scale 16384 = 309237645312 := by
  show 18 * 16384 * 1048576 = 309237645312
  norm_num

/-! ## The bills -/

theorem segGo_eq (en : EndN) (row up dn cnt : ℕ) : ∀ s edge pos neg : ℕ, edge = (s + 256) * 309237645312 →
    ((segGo table row up dn cnt s edge pos neg).1 : ℤ) - ((segGo table row up dn cnt s edge pos neg).2 : ℤ) =
      (pos : ℤ) - neg +
        ((segSum en.toEnd 16384 true up ((List.range' s cnt).map fun s => (s, table.getD (row + s) 0)) : ℕ) : ℤ) -
        ((segSum en.toEnd 16384 false dn ((List.range' s cnt).map fun s => (s, table.getD (row + s) 0)) : ℕ) : ℤ) := by
  induction cnt with
  | zero => intro s edge pos neg _; simp [segGo, segSum]
  | succ cnt ih =>
    intro s edge pos neg same
    have next : edge + 309237645312 = (s + 1 + 256) * 309237645312 := by omega
    have top : (s + 1 + en.toEnd.bias) * en.toEnd.scale 16384 = edge + 309237645312 := by
      rw [scale_eq, next]; rfl
    have low : (s + en.toEnd.bias) * en.toEnd.scale 16384 = edge := by
      rw [scale_eq, same]; rfl
    rw [List.range'_succ, List.map_cons]
    simp only [segGo, segSum, reduceIte, Bool.false_eq_true]
    rw [top, low]
    by_cases order : max edge dn ≤ min (edge + 309237645312) up
    · simp only [order, reduceIte]
      rw [ih _ _ _ _ next]
      push_cast [Nat.cast_sub order]
      ring
    · simp only [order, reduceIte]
      rw [ih _ _ _ _ next]
      push_cast [Nat.cast_sub (le_of_not_ge order)]
      ring

theorem linesGo_eq (en : EndN) (x0 x1 y0 y1 : ℕ) (i : Fin 4) : ∀ (lines : List LineN) (pos neg : ℕ),
    ((linesGo table en (sx x0 x1 i) (sy y0 y1 i) lines pos neg).1 : ℤ) -
        ((linesGo table en (sx x0 x1 i) (sy y0 y1 i) lines pos neg).2 : ℤ) =
      (pos : ℤ) - neg +
        ((linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i true (lines.map LineN.toLine) : ℕ) : ℤ) -
        ((linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i false (lines.map LineN.toLine) : ℕ) : ℤ)
  | [], pos, neg => by simp [linesGo, linesTotal]
  | l :: rest, pos, neg => by
    have up : faceOf en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1) l.axis l.normal i) true =
        upFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i)) (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)) := by
      obtain ⟨axis, normal, s0, cnt⟩ := l
      cases axis <;> rfl
    have dn : faceOf en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1) l.axis l.normal i) false =
        dnFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i)) (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)) := by
      obtain ⟨axis, normal, s0, cnt⟩ := l
      cases axis <;> rfl
    have ih := linesGo_eq en x0 x1 y0 y1 i rest
    have head := segGo_eq en (230 * l.normal)
      (upFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i)) (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)))
      (dnFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i)) (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)))
      l.cnt l.s0 ((l.s0 + 256) * 309237645312) pos neg rfl
    have one : linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i true ((l :: rest).map LineN.toLine) =
        segSum en.toEnd 16384 true (upFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i))
          (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)))
          ((List.range' l.s0 l.cnt).map fun s => (s, table.getD (230 * l.normal + s) 0)) +
        linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i true (rest.map LineN.toLine) := by
      rw [← up]; rfl
    have two : linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i false ((l :: rest).map LineN.toLine) =
        segSum en.toEnd 16384 false (dnFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i))
          (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)))
          ((List.range' l.s0 l.cnt).map fun s => (s, table.getD (230 * l.normal + s) 0)) +
        linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i false (rest.map LineN.toLine) := by
      rw [← dn]; rfl
    rw [one, two]
    simp only [linesGo]
    rw [ih]
    push_cast
    linarith [head]

/-- The net rails of a corner at an end of the chart, as the checker's two accumulators. -/
theorem rails_net (en : EndN) (x0 x1 y0 y1 : ℕ) (i : Fin 4) (lines : List LineN) :
    netLines en.toEnd 16384 268435456 (stdSites 16384 (sx x0 x1) (sy y0 y1)) (lines.map LineN.toLine) i =
      (((linesGo table en (sx x0 x1 i) (sy y0 y1 i) lines 0 0).1 : ℚ) -
        ((linesGo table en (sx x0 x1 i) (sy y0 y1 i) lines 0 0).2 : ℚ)) / 830103483316929822720 := by
  have h := linesGo_eq en x0 x1 y0 y1 i lines 0 0
  unfold netLines
  rw [scale_eq]
  generalize linesGo table en (sx x0 x1 i) (sy y0 y1 i) lines 0 0 = out at h ⊢
  generalize linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i true (lines.map LineN.toLine) = a at h ⊢
  generalize linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i false (lines.map LineN.toLine) = b at h ⊢
  have cast : ((out.1 : ℚ) - (out.2 : ℚ)) = (a : ℚ) - (b : ℚ) := by
    have q := congrArg (fun z : ℤ => (z : ℚ)) h
    push_cast at q
    linarith
  rw [cast]
  push_cast
  ring

/-! ## The order and the bounds of the slots -/

theorem above_run (base : ℕ) (rest : List ℕ) : ∀ cnt s last : ℕ, last < base + s →
    (∀ later, later < base + s + cnt → above later rest = true) →
    above last ((List.range' s cnt).map (fun s => base + s) ++ rest) = true
  | 0, s, last, before, tail => by
    have h := tail last (by omega)
    simpa using h
  | cnt + 1, s, last, before, tail => by
    rw [List.range'_succ, List.map_cons, List.cons_append]
    show (decide (last < base + s) && above (base + s) _) = true
    rw [Bool.and_eq_true]
    exact ⟨decide_eq_true before, above_run base rest cnt (s + 1) (base + s) (by omega) fun later h => tail later (by omega)⟩

theorem codes_cons (l : LineN) (rest : List LineN) : (expand ((l :: rest).map LineN.toLine)).map slotCode =
    (List.range' l.s0 l.cnt).map (fun s => ((cond l.axis 65536 0) + 256 * l.normal) + s) ++
      (expand (rest.map LineN.toLine)).map slotCode := by
  simp only [List.map_cons, expand, Line.slots, LineN.toLine, List.map_append, List.map_map]
  rfl

theorem chain_above : ∀ (lines : List LineN) (b : ℕ), chain b lines = true → ∀ last, last < b →
    above last ((expand (lines.map LineN.toLine)).map slotCode) = true
  | [], _, _, _, _ => rfl
  | l :: rest, b, ok, last, before => by
    simp only [chain, Bool.and_eq_true, decide_eq_true_eq] at ok
    obtain ⟨⟨⟨first, _⟩, _⟩, later⟩ := ok
    have code : lineCode l = (cond l.axis 65536 0) + 256 * l.normal + l.s0 := rfl
    rw [codes_cons]
    exact above_run _ _ _ _ _ (by omega) fun last' before' => chain_above rest _ later last' (by omega)

theorem order_of_chain (lines : List LineN) (ok : chain 1 lines = true) :
    ascending ((expand (lines.map LineN.toLine)).map slotCode) = true := by
  have h := chain_above lines 1 ok 0 (by omega)
  generalize (expand (lines.map LineN.toLine)).map slotCode = codes at h ⊢
  cases codes with
  | nil => rfl
  | cons first rest =>
    have both : (decide (0 < first) && above first rest) = true := h
    rw [Bool.and_eq_true] at both
    exact both.2

theorem weight_ok (n s : ℕ) (hn : n < 230) (hs : s < 230) :
    Board49.unit * table.getD (230 * n + s) 0 ≤ 268435456 * (10 * Rate52.fastRate n s) := by
  have idx : 230 * n + s < 52900 := by omega
  have a : (230 * n + s) / 230 = n := by omega
  have b : (230 * n + s) % 230 = s := by omega
  have val : table.getD (230 * n + s) 0 = weightN n s := by
    simp [table, Array.getD_eq_getD_getElem?, idx, a, b]
  have rate : rateN n s = Rate52.fastRate n s := Rate52.rate_fast n hn s hs
  rw [val, weightN, rate]
  exact Nat.mul_div_le _ _

theorem bounds_of_chain : ∀ (lines : List LineN) (b : ℕ), chain b lines = true →
    ∀ slot ∈ expand (lines.map LineN.toLine), slot.normal < 230 ∧ slot.segment < 230 ∧
      Board49.unit * slot.weight ≤ 268435456 * (10 * Rate52.fastRate slot.normal slot.segment)
  | [], _, _, slot, mem => by
    have none : slot ∈ ([] : List Slot) := mem
    cases none
  | l :: rest, b, ok, slot, mem => by
    simp only [chain, Bool.and_eq_true, decide_eq_true_eq] at ok
    obtain ⟨⟨⟨_, small⟩, short⟩, later⟩ := ok
    have both : slot ∈ l.toLine.slots ++ expand (rest.map LineN.toLine) := mem
    rcases List.mem_append.mp both with here | there
    · obtain ⟨sw, listed, rfl⟩ := List.mem_map.mp here
      obtain ⟨s, run, rfl⟩ := List.mem_map.mp listed
      have range := List.mem_range'_1.mp run
      have seg : s < 230 := by omega
      have paid := weight_ok l.normal s small seg
      dsimp only [LineN.toLine]
      exact ⟨small, seg, paid⟩
    · exact bounds_of_chain rest _ later slot there

theorem fits_of_test (x0 x1 y0 y1 : ℕ) (lines : List LineN) (ok : lines.all (lineFit x0 x1 y0 y1) = true) :
    ∀ line ∈ lines.map LineN.toLine, LineFit 16384 (sx x0 x1) (sy y0 y1) line.axis line.normal := by
  intro line mem
  obtain ⟨l, listed, rfl⟩ := List.mem_map.mp mem
  have h := List.all_eq_true.mp ok l listed
  obtain ⟨axis, normal, s0, cnt⟩ := l
  intro site
  cases axis
  · simp only [lineFit, Bool.false_eq_true, reduceIte, Bool.and_eq_true, decide_eq_true_eq] at h
    obtain ⟨⟨⟨a, b⟩, c⟩, d⟩ := h
    show sy y0 y1 site ≤ normal * 16384 + 9 * 16384 ∧ normal * 16384 + 9 * 16384 ≤ sy y0 y1 site + 18 * 16384
    match site with
    | 0 => exact ⟨a, b⟩
    | 1 => exact ⟨a, b⟩
    | 2 => exact ⟨c, d⟩
    | 3 => exact ⟨c, d⟩
  · simp only [lineFit, reduceIte, Bool.and_eq_true, decide_eq_true_eq] at h
    obtain ⟨⟨⟨a, b⟩, c⟩, d⟩ := h
    show normal * 16384 ≤ sx x0 x1 site + 9 * 16384 ∧ sx x0 x1 site + 9 * 16384 ≤ normal * 16384 + 18 * 16384
    match site with
    | 0 => exact ⟨a, b⟩
    | 1 => exact ⟨c, d⟩
    | 2 => exact ⟨a, b⟩
    | 3 => exact ⟨c, d⟩

#print axioms rails_net
#print axioms order_of_chain
#print axioms bounds_of_chain
#print axioms fits_of_test

end SqPack.T5.Opus.Native3
