import SqPack.O1.GridKit
import SqPack.O1.GridCheck
import SqPack.T5.Opus.NativeSound3

/-!
# What the compiled checker accepts is paid by the table

`GridCheck.rowsG` is a program about whole numbers.  If it returns `true` on a turn band, every closed unit square of that band whose
centre lies in the left half of `[0, w] × [0, B]`, inside the rectangle, has mass at least 1 on the table (`band_paid`).  The proof follows
`NativeRails3` and `NativeSound3` of team 5; their lemmas about charts, samples and panels are used as they stand.  Nothing is assumed:
the arrays are tied to the table by `Holds`, which `Grid.board` satisfies (`board_holds`).
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1.GridCheck

open Ticket51 Common51 Fast51 Hoist52 Panel53 Pixel53
open SqPack.T5.Opus.Native3

/-! ### The arrays of a table -/

/-- The arrays of `b` hold the table `T`, rounded down to `1/2^28`. -/
structure Holds (T : Grid) (b : Board) : Prop where
  wide : b.w = T.w
  tall : b.B = T.B
  small : 10*T.w ≤ 230 ∧ 10*T.B ≤ 230
  rails : ∀ axis normal segment, T.Has axis normal segment →
    10000000 * b.rails.getD (start axis normal + segment) 0 ≤ 268435456 * T.rate axis normal segment
  cells : ∀ i j, i < T.w → j < T.B → 10000000 * b.dens i j ≤ 268435456 * T.c i j

/-- The rail weights of a table. -/
def railArray (T : Grid) : Array ℕ := Array.ofFn (n := 131072) fun k =>
  268435456 * T.rate (Nat.ble 65536 k.val) (k.val % 65536 / 256) (k.val % 256) / 10000000

/-- The cell weights of a table. -/
def cellArray (T : Grid) : Array ℕ := Array.ofFn (n := 65536) fun k => 268435456 * T.c (k.val / 256) (k.val % 256) / 10000000

/-- The table in the units of the checker. -/
def _root_.SqPack.O1.Grid.board (T : Grid) : Board := ⟨T.w, T.B, railArray T, cellArray T⟩

/-- An entry of an array given by a function. -/
theorem ofFn_getD {n : ℕ} (f : Fin n → ℕ) {k : ℕ} (h : k < n) : (Array.ofFn f).getD k 0 = f ⟨k, h⟩ := by
  have inside : k < (Array.ofFn f).size := by rw [Array.size_ofFn]; exact h
  first
    | (simp [Array.getD_eq_getD_getElem?, h]; done)
    | (unfold Array.getD; rw [dif_pos inside, Array.getElem_ofFn])
    | (simp [Array.getD, h]; done)

theorem rail_at (T : Grid) {k : ℕ} (h : k < 131072) : (railArray T).getD k 0 =
    268435456 * T.rate (Nat.ble 65536 k) (k % 65536 / 256) (k % 256) / 10000000 := by
  unfold railArray
  exact ofFn_getD _ h

theorem cell_at (T : Grid) {k : ℕ} (h : k < 65536) : (cellArray T).getD k 0 = 268435456 * T.c (k / 256) (k % 256) / 10000000 := by
  unfold cellArray
  exact ofFn_getD _ h

theorem rails_mk (w B : ℕ) (r c : Array ℕ) : (Board.mk w B r c).rails = r := rfl

theorem cells_mk (w B : ℕ) (r c : Array ℕ) : (Board.mk w B r c).cells = c := rfl

theorem board_rails (T : Grid) : T.board.rails = railArray T := by
  unfold SqPack.O1.Grid.board
  first
    | exact rails_mk T.w T.B (railArray T) (cellArray T)
    | (generalize railArray T = r; generalize cellArray T = c; rfl)

theorem board_cells (T : Grid) : T.board.cells = cellArray T := by
  unfold SqPack.O1.Grid.board
  first
    | exact cells_mk T.w T.B (railArray T) (cellArray T)
    | (generalize cellArray T = c; generalize railArray T = r; rfl)

theorem board_holds (T : Grid) (small : 10*T.w ≤ 230 ∧ 10*T.B ≤ 230) : Holds T T.board where
  wide := rfl
  tall := rfl
  small := small
  rails := by
    intro axis normal segment has
    obtain ⟨line, piece⟩ := has
    have n1 : normal < 256 := by cases axis <;> simp only [cond_true, cond_false] at line <;> omega
    have s1 : segment < 256 := by cases axis <;> simp only [cond_true, cond_false] at piece <;> omega
    rw [board_rails]
    cases axis
    · have place : start false normal + segment = 256*normal + segment := by unfold start; simp only [cond_false]; omega
      have idx : 256*normal + segment < 131072 := by omega
      have a : Nat.ble 65536 (256*normal + segment) = false := by
        cases h : Nat.ble 65536 (256*normal + segment)
        · rfl
        · have := Nat.le_of_ble_eq_true h; omega
      have b : (256*normal + segment) % 65536 / 256 = normal := by omega
      have c : (256*normal + segment) % 256 = segment := by omega
      rw [place, rail_at T idx, a, b, c]
      exact Nat.mul_div_le _ _
    · have place : start true normal + segment = 65536 + 256*normal + segment := by unfold start; simp only [cond_true]
      have idx : 65536 + 256*normal + segment < 131072 := by omega
      have a : Nat.ble 65536 (65536 + 256*normal + segment) = true := Nat.ble_eq_true_of_le (by omega)
      have b : (65536 + 256*normal + segment) % 65536 / 256 = normal := by omega
      have c : (65536 + 256*normal + segment) % 256 = segment := by omega
      rw [place, rail_at T idx, a, b, c]
      exact Nat.mul_div_le _ _
  cells := by
    intro i j hi hj
    have idx : 256*i + j < 65536 := by omega
    have a : (256*i + j) / 256 = i := by omega
    have b : (256*i + j) % 256 = j := by omega
    unfold Board.dens
    rw [board_cells, cell_at T idx, a, b]
    exact Nat.mul_div_le _ _

/-! ### Paid boxes -/

/-- Every tile of the leaf inside the rectangle has mass at least 1. -/
def Pays (T : Grid) (leaf : Leaf) : Prop := ∀ (tile : USq) (turn : ℝ),
  tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)] → Inside leaf tile turn → 1 ≤ T.measure tile.closedSet

theorem inside_box {lo hi x0 x1 y0 y1 : ℕ} {tile : USq} {turn : ℝ} : Inside (leafBox lo hi x0 x1 y0 y1) tile turn ↔
    ((x0:ℝ)/163840 ≤ tile.x ∧ tile.x ≤ (x1:ℝ)/163840 ∧ (y0:ℝ)/163840 ≤ tile.y ∧ tile.y ≤ (y1:ℝ)/163840) ∧
    ((lo:ℝ)/1048576 ≤ turn ∧ turn ≤ (hi:ℝ)/1048576) ∧
    Real.cos tile.angle * (1 + turn ^ 2) = 1 - turn ^ 2 ∧ Real.sin tile.angle * (1 + turn ^ 2) = 2 * turn := by
  have space (k : ℕ) : (((k:ℚ)/163840 : ℚ) : ℝ) = (k:ℝ)/163840 := by
    first | (push_cast; ring) | norm_num | simp
  have time (k : ℕ) : (((k:ℚ)/1048576 : ℚ) : ℝ) = (k:ℝ)/1048576 := by
    first | (push_cast; ring) | norm_num | simp
  constructor
  · intro h
    have w : (((x0:ℚ)/163840 : ℚ) : ℝ) ≤ tile.x := h.west
    have e : tile.x ≤ (((x1:ℚ)/163840 : ℚ) : ℝ) := h.east
    have s : (((y0:ℚ)/163840 : ℚ) : ℝ) ≤ tile.y := h.south
    have n : tile.y ≤ (((y1:ℚ)/163840 : ℚ) : ℝ) := h.north
    have l : (((lo:ℚ)/1048576 : ℚ) : ℝ) ≤ turn := h.lo
    have u : turn ≤ (((hi:ℚ)/1048576 : ℚ) : ℝ) := h.hi
    rw [space] at w e s n
    rw [time] at l u
    exact ⟨⟨w, e, s, n⟩, ⟨l, u⟩, h.cosFrame, h.sinFrame⟩
  · rintro ⟨⟨w, e, s, n⟩, ⟨l, u⟩, cf, sf⟩
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_, cf, sf⟩
    · change (((x0:ℚ)/163840 : ℚ) : ℝ) ≤ tile.x
      rwa [space]
    · change tile.x ≤ (((x1:ℚ)/163840 : ℚ) : ℝ)
      rwa [space]
    · change (((y0:ℚ)/163840 : ℚ) : ℝ) ≤ tile.y
      rwa [space]
    · change tile.y ≤ (((y1:ℚ)/163840 : ℚ) : ℝ)
      rwa [space]
    · change (((lo:ℚ)/1048576 : ℚ) : ℝ) ≤ turn
      rwa [time]
    · change turn ≤ (((hi:ℚ)/1048576 : ℚ) : ℝ)
      rwa [time]

theorem quartersG (T : Grid) (lo hi x0 mx x1 y0 my y1 : ℕ) (a : Pays T (leafBox lo hi x0 mx y0 my))
    (b : Pays T (leafBox lo hi mx x1 y0 my)) (c : Pays T (leafBox lo hi x0 mx my y1)) (d : Pays T (leafBox lo hi mx x1 my y1)) :
    Pays T (leafBox lo hi x0 x1 y0 y1) := by
  intro tile turn fits inside
  obtain ⟨⟨w, e, s, n⟩, t, cf, sf⟩ := inside_box.mp inside
  rcases le_total tile.x ((mx:ℝ)/163840) with hx | hx <;> rcases le_total tile.y ((my:ℝ)/163840) with hy | hy
  · exact a tile turn fits (inside_box.mpr ⟨⟨w, hx, s, hy⟩, t, cf, sf⟩)
  · exact c tile turn fits (inside_box.mpr ⟨⟨w, hx, hy, n⟩, t, cf, sf⟩)
  · exact b tile turn fits (inside_box.mpr ⟨⟨hx, e, s, hy⟩, t, cf, sf⟩)
  · exact d tile turn fits (inside_box.mpr ⟨⟨hx, e, hy, n⟩, t, cf, sf⟩)

theorem halvesG (T : Grid) (lo mid hi x0 x1 y0 y1 : ℕ) (a : Pays T (leafBox lo mid x0 x1 y0 y1))
    (b : Pays T (leafBox mid hi x0 x1 y0 y1)) : Pays T (leafBox lo hi x0 x1 y0 y1) := by
  intro tile turn fits inside
  obtain ⟨p, ⟨l, u⟩, cf, sf⟩ := inside_box.mp inside
  rcases le_total turn ((mid:ℝ)/1048576) with h | h
  · exact a tile turn fits (inside_box.mpr ⟨p, ⟨l, h⟩, cf, sf⟩)
  · exact b tile turn fits (inside_box.mpr ⟨p, ⟨h, u⟩, cf, sf⟩)

/-! ### The walls -/

/-- The centre of a tile inside the rectangle keeps the distance `(cos + sin) / 2` from the four walls. -/
theorem centre_walls (T : Grid) (tile : USq) (fits : tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)]) :
    ((Real.cos tile.angle + Real.sin tile.angle)/2 ≤ tile.x ∧ tile.x ≤ T.w - (Real.cos tile.angle + Real.sin tile.angle)/2) ∧
    ((Real.cos tile.angle + Real.sin tile.angle)/2 ≤ tile.y ∧ tile.y ≤ T.B - (Real.cos tile.angle + Real.sin tile.angle)/2) := by
  have plus : |(1/2 : ℝ)| ≤ 1/2 := by rw [abs_of_pos (by norm_num : (0:ℝ) < 1/2)]
  have minus : |(-(1/2) : ℝ)| ≤ 1/2 := by rw [abs_neg]; exact plus
  have point (a b : ℝ) (ha : |a| ≤ 1/2) (hb : |b| ≤ 1/2) :
      (0 ≤ tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle ∧
        tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle ≤ T.w) ∧
      (0 ≤ tile.y + a * Real.sin tile.angle + b * Real.cos tile.angle ∧
        tile.y + a * Real.sin tile.angle + b * Real.cos tile.angle ≤ T.B) := by
    have mem : (![tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle,
        tile.y + a * Real.sin tile.angle + b * Real.cos tile.angle] : Plane) ∈ tile.closedSet :=
      (tile.mem_closedSet_iff_exists _).mpr ⟨a, b, ha, hb, rfl, rfl⟩
    have both : ∀ i : Fin 2, 0 ≤ (![tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle,
        tile.y + a * Real.sin tile.angle + b * Real.cos tile.angle] : Plane) i ∧
      (![tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle,
        tile.y + a * Real.sin tile.angle + b * Real.cos tile.angle] : Plane) i ≤ (![(T.w:ℝ), (T.B:ℝ)] : Fin 2 → ℝ) i := fits mem
    exact ⟨both 0, both 1⟩
  have p1 := point (-(1/2)) (1/2) minus plus
  have p2 := point (1/2) (-(1/2)) plus minus
  have p3 := point (-(1/2)) (-(1/2)) minus minus
  have p4 := point (1/2) (1/2) plus plus
  refine ⟨⟨?_, ?_⟩, ?_, ?_⟩
  · linarith [p1.1.1]
  · linarith [p2.1.2]
  · linarith [p3.2.1]
  · linarith [p4.2.2]

/-- The certified radius of a turn interval keeps the centre from the walls. -/
theorem walls (T : Grid) (leaf : Leaf) (radius : ℚ) (cert : Atlas51.FitOK radius leaf.lo leaf.hi) (tile : USq) (turn : ℝ)
    (inside : Inside leaf tile turn) (fits : tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)]) :
    ((radius:ℝ) ≤ tile.x ∧ tile.x ≤ T.w - radius) ∧ ((radius:ℝ) ≤ tile.y ∧ tile.y ≤ T.B - radius) := by
  have left : 2*(radius : ℝ)*(1+(leaf.lo : ℝ)^2) ≤ 1+2*(leaf.lo : ℝ)-(leaf.lo : ℝ)^2 := by exact_mod_cast cert.2.1
  have right : 2*(radius : ℝ)*(1+(leaf.hi : ℝ)^2) ≤ 1+2*(leaf.hi : ℝ)-(leaf.hi : ℝ)^2 := by exact_mod_cast cert.2.2
  have rad : (0 : ℝ) ≤ radius := by exact_mod_cast cert.1
  have coeff : 0 ≤ 1+2*(radius : ℝ) := by linarith
  have central : 2*(radius : ℝ)*(1+turn^2) ≤ 1+2*turn-turn^2 := by
    by_cases slope : 0 ≤ 2-2*(1+2*(radius:ℝ))*turn
    · nlinarith only [left,mul_nonneg (sub_nonneg.mpr inside.lo) slope,mul_nonneg coeff (sq_nonneg (turn-(leaf.lo:ℝ)))]
    · nlinarith only [right,mul_nonneg (sub_nonneg.mpr inside.hi) (neg_nonneg.mpr (le_of_not_ge slope)),
        mul_nonneg coeff (sq_nonneg ((leaf.hi:ℝ)-turn))]
  have span : (radius : ℝ) ≤ (Real.cos tile.angle + Real.sin tile.angle)/2 := by
    apply le_of_mul_le_mul_right _ (show 0 < 1+turn^2 by positivity)
    nlinarith only [inside.cosFrame,inside.sinFrame,central]
  obtain ⟨⟨a, b⟩, c, d⟩ := centre_walls T tile fits
  exact ⟨⟨by linarith, by linarith⟩, by linarith, by linarith⟩

/-! ### The bills of the lines -/

/-- The reviewer's line, with the weights of an array. -/
def toLine (t : Array ℕ) (l : LineN) : Line :=
  ⟨l.axis, l.normal, (List.range' l.s0 l.cnt).map fun s => (s, t.getD (start l.axis l.normal + s) 0)⟩

theorem segG_eq (t : Array ℕ) (en : EndN) (row up dn cnt : ℕ) : ∀ s edge pos neg : ℕ, edge = (s + 256) * 309237645312 →
    ((segGo t row up dn cnt s edge pos neg).1 : ℤ) - ((segGo t row up dn cnt s edge pos neg).2 : ℤ) =
      (pos : ℤ) - neg +
        ((segSum en.toEnd 16384 true up ((List.range' s cnt).map fun s => (s, t.getD (row + s) 0)) : ℕ) : ℤ) -
        ((segSum en.toEnd 16384 false dn ((List.range' s cnt).map fun s => (s, t.getD (row + s) 0)) : ℕ) : ℤ) := by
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

theorem linesG_eq (t : Array ℕ) (en : EndN) (x0 x1 y0 y1 : ℕ) (i : Fin 4) : ∀ (lines : List LineN) (pos neg : ℕ),
    ((linesG t en (sx x0 x1 i) (sy y0 y1 i) lines pos neg).1 : ℤ) -
        ((linesG t en (sx x0 x1 i) (sy y0 y1 i) lines pos neg).2 : ℤ) =
      (pos : ℤ) - neg +
        ((linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i true (lines.map (toLine t)) : ℕ) : ℤ) -
        ((linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i false (lines.map (toLine t)) : ℕ) : ℤ)
  | [], pos, neg => by simp [linesG, linesTotal]
  | l :: rest, pos, neg => by
    have up : faceOf en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1) l.axis l.normal i) true =
        upFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i)) (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)) := by
      obtain ⟨axis, normal, s0, cnt⟩ := l
      cases axis <;> rfl
    have dn : faceOf en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1) l.axis l.normal i) false =
        dnFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i)) (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)) := by
      obtain ⟨axis, normal, s0, cnt⟩ := l
      cases axis <;> rfl
    have ih := linesG_eq t en x0 x1 y0 y1 i rest
    have head := segG_eq t en (start l.axis l.normal)
      (upFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i)) (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)))
      (dnFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i)) (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)))
      l.cnt l.s0 ((l.s0 + 256) * 309237645312) pos neg rfl
    have one : linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i true ((l :: rest).map (toLine t)) =
        segSum en.toEnd 16384 true (upFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i))
          (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)))
          ((List.range' l.s0 l.cnt).map fun s => (s, t.getD (start l.axis l.normal + s) 0)) +
        linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i true (rest.map (toLine t)) := by
      rw [← up]; rfl
    have two : linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i false ((l :: rest).map (toLine t)) =
        segSum en.toEnd 16384 false (dnFace en (ctrOf l.axis (sx x0 x1 i) (sy y0 y1 i))
          (offOf l.axis l.normal (sx x0 x1 i) (sy y0 y1 i)))
          ((List.range' l.s0 l.cnt).map fun s => (s, t.getD (start l.axis l.normal + s) 0)) +
        linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i false (rest.map (toLine t)) := by
      rw [← dn]; rfl
    rw [one, two]
    simp only [linesG]
    rw [ih]
    push_cast
    linarith [head]

/-- The net rails of a corner at an end of the chart, as the checker's two accumulators. -/
theorem railsG_net (t : Array ℕ) (en : EndN) (x0 x1 y0 y1 : ℕ) (i : Fin 4) (lines : List LineN) :
    netLines en.toEnd 16384 268435456 (stdSites 16384 (sx x0 x1) (sy y0 y1)) (lines.map (toLine t)) i =
      (((linesG t en (sx x0 x1 i) (sy y0 y1 i) lines 0 0).1 : ℚ) -
        ((linesG t en (sx x0 x1 i) (sy y0 y1 i) lines 0 0).2 : ℚ)) / 830103483316929822720 := by
  have h := linesG_eq t en x0 x1 y0 y1 i lines 0 0
  unfold netLines
  rw [scale_eq]
  generalize linesG t en (sx x0 x1 i) (sy y0 y1 i) lines 0 0 = out at h ⊢
  generalize linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i true (lines.map (toLine t)) = a at h ⊢
  generalize linesTotal en.toEnd 16384 (stdSites 16384 (sx x0 x1) (sy y0 y1)) i false (lines.map (toLine t)) = b at h ⊢
  have cast : ((out.1 : ℚ) - (out.2 : ℚ)) = (a : ℚ) - (b : ℚ) := by
    have q := congrArg (fun z : ℤ => (z : ℚ)) h
    push_cast at q
    linarith
  rw [cast]
  push_cast
  ring

/-! ### The order and the bounds of the pieces -/

theorem codesG_cons (t : Array ℕ) (l : LineN) (rest : List LineN) : (expand ((l :: rest).map (toLine t))).map slotCode =
    (List.range' l.s0 l.cnt).map (fun s => ((cond l.axis 65536 0) + 256 * l.normal) + s) ++
      (expand (rest.map (toLine t))).map slotCode := by
  simp only [List.map_cons, expand, Line.slots, toLine, List.map_append, List.map_map]
  rfl

theorem chainG_above (t : Array ℕ) (w B : ℕ) : ∀ (lines : List LineN) (b : ℕ), chainG w B b lines = true → ∀ last, last < b →
    above last ((expand (lines.map (toLine t))).map slotCode) = true
  | [], _, _, _, _ => rfl
  | l :: rest, b, ok, last, before => by
    simp only [chainG, Bool.and_eq_true, decide_eq_true_eq] at ok
    obtain ⟨⟨⟨first, _⟩, _⟩, later⟩ := ok
    have code : SqPack.T5.Opus.Native3.lineCode l = (cond l.axis 65536 0) + 256 * l.normal + l.s0 := rfl
    rw [codesG_cons]
    exact above_run _ _ _ _ _ (by omega) fun last' before' => chainG_above t w B rest _ later last' (by omega)

theorem order_of_chainG (t : Array ℕ) (w B : ℕ) (lines : List LineN) (ok : chainG w B 1 lines = true) :
    ascending ((expand (lines.map (toLine t))).map slotCode) = true := by
  have h := chainG_above t w B lines 1 ok 0 (by omega)
  generalize (expand (lines.map (toLine t))).map slotCode = codes at h ⊢
  cases codes with
  | nil => rfl
  | cons first rest =>
    have both : (decide (0 < first) && above first rest) = true := h
    rw [Bool.and_eq_true] at both
    exact both.2

theorem boundsG (T : Grid) (b : Board) (holds : Holds T b) : ∀ (lines : List LineN) (k : ℕ), chainG b.w b.B k lines = true →
    ∀ slot ∈ expand (lines.map (toLine b.rails)), T.Has slot.axis slot.normal slot.segment ∧
      10000000 * slot.weight ≤ 268435456 * T.rate slot.axis slot.normal slot.segment
  | [], _, _, slot, mem => by
    have none : slot ∈ ([] : List Slot) := mem
    cases none
  | l :: rest, k, ok, slot, mem => by
    simp only [chainG, Bool.and_eq_true, decide_eq_true_eq] at ok
    obtain ⟨⟨⟨_, small⟩, short⟩, later⟩ := ok
    have both : slot ∈ (toLine b.rails l).slots ++ expand (rest.map (toLine b.rails)) := mem
    rcases List.mem_append.mp both with here | there
    · obtain ⟨sw, listed, rfl⟩ := List.mem_map.mp here
      obtain ⟨s, run, rfl⟩ := List.mem_map.mp listed
      have range := List.mem_range'_1.mp run
      rw [holds.wide, holds.tall] at small short
      have has : T.Has l.axis l.normal s := ⟨small, by omega⟩
      exact ⟨has, holds.rails l.axis l.normal s has⟩
    · exact boundsG T b holds rest _ later slot there

theorem fitsG (t : Array ℕ) (x0 x1 y0 y1 : ℕ) (lines : List LineN) (ok : lines.all (lineFit x0 x1 y0 y1) = true) :
    ∀ line ∈ lines.map (toLine t), LineFit 16384 (sx x0 x1) (sy y0 y1) line.axis line.normal := by
  intro line mem
  obtain ⟨l, listed, rfl⟩ := List.mem_map.mp mem
  exact fits_of_test x0 x1 y0 y1 lines ok l.toLine (List.mem_map.mpr ⟨l, listed, rfl⟩)

/-! ### One box -/

/-- The kit of a box, for `Grid.fitted`. -/
def kitG (b : Board) (c : Chart) (x0 x1 y0 y1 base : ℕ) (lines : List LineN) (keys : List (ℕ × ℕ)) (cell : ℕ × ℕ → Cell) : Kit where
  leaf := leafBox c.lo c.hi x0 x1 y0 y1
  radius := (c.r : ℚ) / 163840
  grid := 16384
  den := 268435456
  rden := 268435456
  base := base
  extra := fun i j => b.dens i j - base
  credits := fun site => ∑ key ∈ keys.toFinset, ((b.dens key.1 key.2 - base : ℕ) : ℚ) / ((268435456 : ℕ) : ℚ) *
    (cell key).receipt.area (coordOf c x0 x1 y0 y1) site
  low := c.low.toEnd
  high := c.high.toEnd
  sites := stdSites 16384 (sx x0 x1) (sy y0 y1)
  slots := expand (lines.map (toLine b.rails))

theorem paidG_sound (T : Grid) (b : Board) (holds : Holds T b) (c : Chart) (good : SqPack.T5.Opus.Native3.Good c) (x0 x1 y0 y1 base : ℕ)
    (win keys : List (ℕ × ℕ)) (lines : List LineN) (cell : ℕ × ℕ → Cell)
    (ok : paidG b c x0 x1 y0 y1 base win keys lines
      (keys.map fun key => ⟨key, b.dens key.1 key.2 - base, cell key⟩) = true)
    (inWin : ∀ col row, (x0 - c.r) / 163840 ≤ col → col < (x1 + c.r) / 163840 + 1 → col < b.w → (y0 - c.r) / 163840 ≤ row →
      row < (y1 + c.r) / 163840 + 1 → row < b.B → (col, row) ∈ win) :
    Pays T (leafBox c.lo c.hi x0 x1 y0 y1) := by
  obtain ⟨⟨loPos, order, hiOne⟩, _, low, high, radius, frame, _⟩ := good
  unfold paidG at ok
  simp only [Bool.and_eq_true] at ok
  obtain ⟨⟨⟨⟨⟨⟨⟨⟨wide, tall⟩, winOK⟩, nodup⟩, keysOK⟩, chained⟩, lineOK⟩, totals⟩, cells⟩ := ok
  have wide := of_decide_eq_true wide
  have tall := of_decide_eq_true tall
  have nodup := of_decide_eq_true nodup
  have proper : (leafBox c.lo c.hi x0 x1 y0 y1).Proper := by
    refine ⟨?_, ?_, ?_, ?_, ?_⟩
    · show (x0 : ℚ) / 163840 < (x1 : ℚ) / 163840
      have q : (x0 : ℚ) < (x1 : ℚ) := by exact_mod_cast wide
      linarith only [q]
    · show (y0 : ℚ) / 163840 < (y1 : ℚ) / 163840
      have q : (y0 : ℚ) < (y1 : ℚ) := by exact_mod_cast tall
      linarith only [q]
    · show (0 : ℚ) < (c.lo : ℚ) / 1048576
      have q : (0 : ℚ) < (c.lo : ℚ) := by exact_mod_cast loPos
      linarith only [q]
    · show (c.lo : ℚ) / 1048576 < (c.hi : ℚ) / 1048576
      have q : (c.lo : ℚ) < (c.hi : ℚ) := by exact_mod_cast order
      linarith only [q]
    · show (c.hi : ℚ) / 1048576 < 1
      have q : (c.hi : ℚ) < 1048576 := by exact_mod_cast hiOne
      linarith only [q]
  have valid : T.OK (kitG b c x0 x1 y0 y1 base lines keys cell) := by
    refine T.std_ok holds.small (kitG b c x0 x1 y0 y1 base lines keys cell) (lines.map (toLine b.rails)) (sx x0 x1) (sy y0 y1)
      ((x0 - c.r) / 163840) ((x1 + c.r) / 163840 + 1) ((y0 - c.r) / 163840) ((y1 + c.r) / 163840 + 1) rfl rfl proper
      (show 0 < 16384 by norm_num) (show 0 < 268435456 by norm_num) (show 0 < 268435456 by norm_num)
      (show (0 : ℚ) ≤ (c.r : ℚ) / 163840 by positivity) radius low high (order_of_chainG b.rails b.w b.B lines chained)
      (boundsG T b holds lines 1 chained) (corners_box c.lo c.hi x0 x1 y0 y1) (fitsG b.rails x0 x1 y0 y1 lines lineOK)
      (win_low x0 c.r) (win_high x1 c.r) (win_low y0 c.r) (win_high y1 c.r) ?_ ?_
    · intro col below row under inside
      have colIn : col < b.w := by rw [holds.wide]; exact inside.2.2.1
      have rowIn : row < b.B := by rw [holds.tall]; exact inside.2.2.2
      have test := List.all_eq_true.mp winOK (col, row) (inWin col row inside.1 below colIn inside.2.1 under rowIn)
      have least : base ≤ b.dens col row := of_decide_eq_true test
      show 10000000 * (base + (b.dens col row - base)) ≤ 268435456 * T.c col row
      rw [Nat.add_sub_of_le least]
      exact holds.cells col row inside.2.2.1 inside.2.2.2
    · intro site
      have both := sites_all _ totals site
      simp only [siteG, Bool.and_eq_true] at both
      have one := funded_q _ _ _ _ both.1
      have two := funded_q _ _ _ _ both.2
      have credit := credit_eq c x0 x1 y0 y1 cell (fun key => b.dens key.1 key.2 - base) keys nodup site
      constructor
      · show (1 : ℚ) ≤ (base : ℚ) / ((268435456 : ℕ) : ℚ) + (∑ key ∈ keys.toFinset,
            ((b.dens key.1 key.2 - base : ℕ) : ℚ) / ((268435456 : ℕ) : ℚ) *
              (cell key).receipt.area (coordOf c x0 x1 y0 y1) site) +
          netLines c.low.toEnd 16384 268435456 (stdSites 16384 (sx x0 x1) (sy y0 y1)) (lines.map (toLine b.rails)) site
        rw [credit, railsG_net]
        exact one
      · show (1 : ℚ) ≤ (base : ℚ) / ((268435456 : ℕ) : ℚ) + (∑ key ∈ keys.toFinset,
            ((b.dens key.1 key.2 - base : ℕ) : ℚ) / ((268435456 : ℕ) : ℚ) *
              (cell key).receipt.area (coordOf c x0 x1 y0 y1) site) +
          netLines c.high.toEnd 16384 268435456 (stdSites 16384 (sx x0 x1) (sy y0 y1)) (lines.map (toLine b.rails)) site
        rw [credit, railsG_net]
        exact two
  intro tile turn fits inside
  refine T.fitted (kitG b c x0 x1 y0 y1 base lines keys cell) valid tile turn inside fits ?_
  refine T.mixed tile (location (leafBox c.lo c.hi x0 x1 y0 y1) tile) 268435456 (fun i j => b.dens i j - base)
    keys.toFinset (fun key site => (cell key).receipt.area (coordOf c x0 x1 y0 y1) site) ?_ ?_
  · intro key mem
    have test := List.all_eq_true.mp keysOK key (List.mem_toFinset.mp mem)
    rw [← holds.wide, ← holds.tall]
    simpa only [Bool.and_eq_true, decide_eq_true_eq] using test
  · intro key mem
    have test := List.all_eq_true.mp cells ⟨key, b.dens key.1 key.2 - base, cell key⟩
      (List.mem_map.mpr ⟨key, List.mem_toFinset.mp mem, rfl⟩)
    exact (cell key).receipt.paid (leafBox c.lo c.hi x0 x1 y0 y1) proper ⟨(c.a : ℚ) / 41943040, (c.b : ℚ) / 41943040⟩ frame
      (coordOf c x0 x1 y0 y1) (linked_box c x0 x1 y0 y1) key.1 key.2 (receipt_ok c _ _ x0 x1 y0 y1 _ test) tile turn inside

theorem ordinaryG_sound (T : Grid) (b : Board) (holds : Holds T b) (c : Chart) (good : SqPack.T5.Opus.Native3.Good c) (x0 x1 y0 y1 : ℕ)
    (ok : ordinaryG b c x0 x1 y0 y1 = true) : Pays T (leafBox c.lo c.hi x0 x1 y0 y1) :=
  paidG_sound T b holds c good x0 x1 y0 y1 _ (windowG b c x0 x1 y0 y1) _ _ (fun key => gen c x0 x1 y0 y1 key.1 key.2) ok
    fun col row h1 h2 h3 h4 h5 h6 => mem_window _ _ _ _ col row h1 (lt_min h2 h3) h4 (lt_min h5 h6)

/-! ### The test, the walk, the band -/

theorem sub_real (p q : ℕ) : (p:ℝ) - q ≤ ((p - q : ℕ) : ℝ) := by
  have h : p ≤ (p - q) + q := by omega
  have r : (p:ℝ) ≤ ((p - q : ℕ) : ℝ) + (q:ℝ) := by exact_mod_cast h
  linarith

theorem testG_sound (T : Grid) (b : Board) (holds : Holds T b) (c : Chart) (good : SqPack.T5.Opus.Native3.Good c) (x0 x1 y0 y1 : ℕ)
    (ok : testG b c x0 x1 y0 y1 = true) : Pays T (leafBox c.lo c.hi x0 x1 y0 y1) := by
  have fit := good.2.2.2.2.2.2.1
  have strictFit := good.2.2.2.2.2.2.2
  intro tile turn fits inside
  obtain ⟨⟨w, e, s, n⟩, t, cf, sf⟩ := inside_box.mp inside
  have far := walls T (leafBox c.lo c.hi x0 x1 y0 y1) ((2 * (c.f : ℚ) + 1) / 327680) strictFit tile turn inside fits
  have near := walls T (leafBox c.lo c.hi x0 x1 y0 y1) ((c.f : ℚ) / 163840) fit tile turn inside fits
  push_cast at far near
  obtain ⟨⟨f1, f2⟩, f3, f4⟩ := far
  obtain ⟨⟨n1, n2⟩, n3, n4⟩ := near
  unfold testG at ok
  simp only [Bool.or_eq_true, decide_eq_true_eq] at ok
  rw [holds.wide, holds.tall] at ok
  rcases ok with (((h | h) | h) | h) | main
  · exfalso
    have q : (x1:ℝ) ≤ (c.f:ℝ) := by exact_mod_cast h
    linarith
  · exfalso
    have q : (y1:ℝ) ≤ (c.f:ℝ) := by exact_mod_cast h
    linarith
  · exfalso
    have q : (T.w:ℝ) * 163840 ≤ (x0:ℝ) + (c.f:ℝ) := by exact_mod_cast h
    linarith
  · exfalso
    have q : (T.B:ℝ) * 163840 ≤ (y0:ℝ) + (c.f:ℝ) := by exact_mod_cast h
    linarith
  · refine ordinaryG_sound T b holds c good _ _ _ _ main tile turn fits (inside_box.mpr ⟨⟨?_, ?_, ?_, ?_⟩, t, cf, sf⟩)
    · rcases max_choice x0 c.f with h | h <;> rw [h]
      · exact w
      · linarith
    · rcases min_choice x1 (T.w * 163840 - c.f) with h | h <;> rw [h]
      · exact e
      · have r := sub_real (T.w * 163840) c.f
        push_cast at r
        linarith
    · rcases max_choice y0 c.f with h | h <;> rw [h]
      · exact s
      · linarith
    · rcases min_choice y1 (T.B * 163840 - c.f) with h | h <;> rw [h]
      · exact n
      · have r := sub_real (T.B * 163840) c.f
        push_cast at r
        linarith

theorem solveG_sound (T : Grid) (b : Board) (holds : Holds T b) (fuel : ℕ) : ∀ ct : CT, ct.Fine → ∀ x0 x1 y0 y1 : ℕ,
    solveG b fuel ct x0 x1 y0 y1 = true → Pays T (leafBox ct.root.lo ct.root.hi x0 x1 y0 y1) := by
  induction fuel with
  | zero =>
    intro ct _ x0 x1 y0 y1 ok
    rw [solveG] at ok
    exact absurd ok Bool.false_ne_true
  | succ k ih =>
    intro ct fine x0 x1 y0 y1 ok
    cases ct with
    | tip c =>
      rw [solveG, Bool.or_eq_true] at ok
      rcases ok with leaf | later
      · exact testG_sound T b holds c fine x0 x1 y0 y1 leaf
      · simp only [Bool.and_eq_true] at later
        obtain ⟨⟨⟨one, two⟩, three⟩, four⟩ := later
        exact quartersG T _ _ _ _ _ _ _ _ (ih (.tip c) fine _ _ _ _ one) (ih (.tip c) fine _ _ _ _ two)
          (ih (.tip c) fine _ _ _ _ three) (ih (.tip c) fine _ _ _ _ four)
    | fork c l h =>
      obtain ⟨good, first, middle, last, low, high⟩ := id fine
      rw [solveG, Bool.or_eq_true] at ok
      rcases ok with leaf | later
      · exact testG_sound T b holds c good x0 x1 y0 y1 leaf
      · by_cases early : decide ((x1 - x0) * 4 ≤ c.hi - c.lo) = true
        · rw [if_pos early, Bool.and_eq_true] at later
          have one := ih l low _ _ _ _ later.1
          have two := ih h high _ _ _ _ later.2
          rw [first, middle] at one
          rw [last] at two
          exact halvesG T _ _ _ _ _ _ _ one two
        · rw [if_neg early] at later
          simp only [Bool.and_eq_true] at later
          obtain ⟨⟨⟨one, two⟩, three⟩, four⟩ := later
          exact quartersG T _ _ _ _ _ _ _ _ (ih (.fork c l h) fine _ _ _ _ one) (ih (.fork c l h) fine _ _ _ _ two)
            (ih (.fork c l h) fine _ _ _ _ three) (ih (.fork c l h) fine _ _ _ _ four)

theorem root_treeG (depth lo hi : ℕ) : (treeG depth lo hi).root.lo = lo ∧ (treeG depth lo hi).root.hi = hi := by
  cases depth <;> exact ⟨rfl, rfl⟩

theorem rowsG_sound (T : Grid) (b : Board) (holds : Holds T b) (depth left right east count : ℕ)
    (fine : (treeG depth left right).fine = true) (ok : rowsG b depth left right east count = true) (e : ℕ) (low : east ≤ e)
    (high : e < east + count) (n : ℕ) (last : n < 10 * T.B) :
    Pays T (leafBox left right (e * 16384) ((e + 1) * 16384) (n * 16384) ((n + 1) * 16384)) := by
  unfold rowsG at ok
  rw [holds.tall] at ok
  have row := List.all_eq_true.mp ok e (List.mem_range'_1.mpr ⟨low, high⟩)
  have cell := List.all_eq_true.mp row n (List.mem_range'_1.mpr ⟨Nat.zero_le _, by omega⟩)
  have paid := solveG_sound T b holds 40 _ (CT.fine_sound _ fine) _ _ _ _ cell
  rw [(root_treeG depth left right).1, (root_treeG depth left right).2] at paid
  exact paid

theorem tenth_of {n : ℕ} (pos : 0 < n) {v : ℝ} (low : 0 ≤ v) (high : v ≤ (n:ℝ)/10) :
    ∃ k, k < n ∧ (k:ℝ)/10 ≤ v ∧ v ≤ ((k:ℝ)+1)/10 := by
  have ten : 0 ≤ 10*v := by linarith
  by_cases inside : ⌊10*v⌋₊ < n
  · refine ⟨⌊10*v⌋₊, inside, ?_, ?_⟩
    · linarith [Nat.floor_le ten]
    · linarith [Nat.lt_floor_add_one (10*v)]
  · refine ⟨n-1, by omega, ?_, ?_⟩
    · have a : (n:ℝ) ≤ (⌊10*v⌋₊ : ℝ) := by exact_mod_cast (not_lt.mp inside)
      have b : ((n-1 : ℕ) : ℝ) ≤ (n:ℝ) := by exact_mod_cast Nat.sub_le n 1
      linarith [Nat.floor_le ten]
    · have a : ((n-1 : ℕ) : ℝ) + 1 = (n:ℝ) := by exact_mod_cast Nat.sub_add_cancel pos
      rw [a]
      exact high

/-- **An accepted turn band is paid**: every closed unit square inside the rectangle, with its centre in the left half and its half-angle
tangent in the band, has mass at least 1. -/
theorem band_paid (T : Grid) (b : Board) (holds : Holds T b) (pos : 0 < T.w ∧ 0 < T.B) (depth left right : ℕ)
    (fine : (treeG depth left right).fine = true)
    (ok : ∀ e < 5 * T.w, rowsG b depth left right e 1 = true)
    (tile : USq) (turn : ℝ) (fits : tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)]) (half : tile.x ≤ (T.w:ℝ)/2)
    (low : (left:ℝ)/1048576 ≤ turn) (high : turn ≤ (right:ℝ)/1048576)
    (cosFrame : Real.cos tile.angle * (1 + turn ^ 2) = 1 - turn ^ 2) (sinFrame : Real.sin tile.angle * (1 + turn ^ 2) = 2 * turn) :
    1 ≤ T.measure tile.closedSet := by
  have zero : |(0:ℝ)| ≤ 1/2 := by rw [abs_zero]; norm_num
  have centre : (![tile.x + 0 * Real.cos tile.angle - 0 * Real.sin tile.angle,
      tile.y + 0 * Real.sin tile.angle + 0 * Real.cos tile.angle] : Plane) ∈ tile.closedSet :=
    (tile.mem_closedSet_iff_exists _).mpr ⟨0, 0, zero, zero, rfl, rfl⟩
  have both : ∀ i : Fin 2, 0 ≤ (![tile.x + 0 * Real.cos tile.angle - 0 * Real.sin tile.angle,
      tile.y + 0 * Real.sin tile.angle + 0 * Real.cos tile.angle] : Plane) i ∧
    (![tile.x + 0 * Real.cos tile.angle - 0 * Real.sin tile.angle,
      tile.y + 0 * Real.sin tile.angle + 0 * Real.cos tile.angle] : Plane) i ≤ (![(T.w:ℝ), (T.B:ℝ)] : Fin 2 → ℝ) i := fits centre
  have c0 : 0 ≤ tile.x + 0 * Real.cos tile.angle - 0 * Real.sin tile.angle := (both 0).1
  have c1 : 0 ≤ tile.y + 0 * Real.sin tile.angle + 0 * Real.cos tile.angle ∧
      tile.y + 0 * Real.sin tile.angle + 0 * Real.cos tile.angle ≤ (T.B:ℝ) := both 1
  obtain ⟨e, eIn, x0, x1⟩ := tenth_of (n := 5*T.w) (by omega) (v := tile.x) (by linarith) (by push_cast; linarith)
  obtain ⟨n, nIn, y0, y1⟩ := tenth_of (n := 10*T.B) (by omega) (v := tile.y) (by linarith [c1.1]) (by push_cast; linarith [c1.2])
  refine rowsG_sound T b holds depth left right e 1 fine (ok e eIn) e le_rfl (by omega) n nIn tile turn fits
    (inside_box.mpr ⟨⟨?_, ?_, ?_, ?_⟩, ⟨low, high⟩, cosFrame, sinFrame⟩)
  · push_cast; linarith
  · push_cast; linarith
  · push_cast; linarith
  · push_cast; linarith

#print axioms board_holds
#print axioms solveG_sound
#print axioms band_paid

end SqPack.O1.GridCheck
