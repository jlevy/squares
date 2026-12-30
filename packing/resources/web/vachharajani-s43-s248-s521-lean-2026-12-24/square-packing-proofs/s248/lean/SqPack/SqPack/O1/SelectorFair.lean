import SqPack.O1.SelectorTwoSound

/-!
# A box is paid by any fair picks

`Shelf3.bound_sound` (`SelectorTwoSound`) says: if the program's own numbers pay all eight corners of a box, every closed unit square of the box is paid.  Its proof uses four things about these numbers only: every
line and row is named once, the rows are met (`Shelf3.use`), the windows lie on the board, and NO REACH IS LARGER THAN THE EXACT ONE.  `Shelf3.fair_sound` is that statement.  So a faster program may choose its windows
as it likes and round every reach down.

Nothing is assumed.  Text made by `work/opus/r45/mk_fair45.py` from the proved modules with counted changes.  Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-- What the lines pay at one corner. -/
theorem Board.corner_fair (b : Board) (goodV : b.V.good = true) (goodH : b.H.good = true) (t : Turn) (A D : Axis) {s r : ℕ × ℕ} {f g : ℕ → Pick}
    (nameV : ∀ n, (f n).n = n) (nameH : ∀ n, (g n).n = n) (okV : picksOk b.V A b.half (picksOf s f) = true) (okH : picksOk b.H D b.half (picksOf r g) = true)
    {m m' : ℤ} (one : A.kind = .plain → 0 < m ∧ 0 < m') (two : D.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) {x y : ℤ} {u d u' d' : Pick → ℤ}
    (hu : ∀ n, u (f n) ≤ A.reachZ b.half t m m' n 1 x) (hd : ∀ n, d (f n) ≤ A.reachZ b.half t m m' n (-1) x)
    (hu' : ∀ n, u' (g n) ≤ D.reachZ b.half t m m' n (-1) y) (hd' : ∀ n, d' (g n) ≤ D.reachZ b.half t m m' n 1 y) :
    ((lineSum b.V (fun q => D.lowZ b.half m y + u q) (fun q => D.highZ b.half m y - d q) (picksOf s f) : ℤ):ℝ) +
      ((lineSum b.H (fun q => A.lowZ b.half m x + u' q) (fun q => A.highZ b.half m x - d' q) (picksOf r g) : ℤ):ℝ) ≤
    1073741824 * b.total t A D (spanSet s) (spanSet r) f g ((m:ℝ)/268435456) ((x:ℝ)/65536) ((y:ℝ)/65536) := by
  have x0 := A.lowZ_le b.half m x
  have x1 := A.le_highZ b.half m x
  have y0 := D.lowZ_le b.half m y
  have y1 := D.le_highZ b.half m y
  have cols := lineSum_le goodV nameV okV (F := fun q => D.lowZ b.half m y + u q) (G := fun q => D.highZ b.half m y - d q)
    (U := fun n => D.coord b.half ((m:ℝ)/268435456) ((y:ℝ)/65536) + A.reach b.half t n 1 ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (N := fun n => A.reach b.half t n (-1) ((m:ℝ)/268435456) ((x:ℝ)/65536) + -D.coord b.half ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (fun n => by
      have z := A.reachZ_le b.half t one sum n 1 x
      try dsimp only
      have w := (Int.cast_le (R := ℝ)).mpr (hu n)
      push_cast at z w ⊢
      linarith)
    (fun n => by
      have z := A.reachZ_le b.half t one sum n (-1) x
      try dsimp only
      have w := (Int.cast_le (R := ℝ)).mpr (hd n)
      push_cast at z w ⊢
      linarith)
  have rows := lineSum_le goodH nameH okH (F := fun q => A.lowZ b.half m x + u' q) (G := fun q => A.highZ b.half m x - d' q)
    (U := fun n => A.coord b.half ((m:ℝ)/268435456) ((x:ℝ)/65536) + D.reach b.half t n (-1) ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (N := fun n => D.reach b.half t n 1 ((m:ℝ)/268435456) ((y:ℝ)/65536) + -A.coord b.half ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (fun n => by
      have z := D.reachZ_le b.half t two sum n (-1) y
      try dsimp only
      have w := (Int.cast_le (R := ℝ)).mpr (hu' n)
      push_cast at z w ⊢
      linarith)
    (fun n => by
      have z := D.reachZ_le b.half t two sum n 1 y
      try dsimp only
      have w := (Int.cast_le (R := ℝ)).mpr (hd' n)
      push_cast at z w ⊢
      linarith)
  unfold Board.total
  linarith

/-- What the shifted rows pay at one corner. -/
theorem Shelf3.corner_fair (T : Shelf3) (hh : 0 ≤ T.S.b.half) (good : T.S.R.good = true) (t : Turn) {c : ℤ} (hc : 0 ≤ c) (A D : Axis) {I J : List ℕ} (nI : I.Nodup) (nJ : J.Nodup)
    {f g : ℕ → Pick} (nameV : ∀ i, (f i).n = i) (nameH : ∀ i, (g i).n = i) (fineV : ∀ i ∈ I, i < T.S.R.count ∧ (f i).a ≤ (f i).b ∧ (f i).b ≤ T.S.R.ticks)
    (fineH : ∀ i ∈ J, i < T.S.R.count ∧ (g i).a ≤ (g i).b ∧ (g i).b ≤ T.S.R.ticks)
    {m m' : ℤ} (hm : 0 ≤ m) (hk : (1:ℤ) < T.ray) (zone : T.low t = true → (T.ray:ℤ)*m ≤ 268435456) (one : A.kind = .plain → 0 < m ∧ 0 < m') (two : D.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) {x y : ℤ} {u d u' d' : Pick → ℤ}
    (hu : ∀ i, u (f i) ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) m m' (T.S.height i) 1 x ((T.dneb i).times (-1)) ((T.bend i).times (-1))) (hd : ∀ i, d (f i) ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) m m' (T.S.height i) (-1) x ((T.dneb i).times 1) ((T.bend i).times 1))
    (hu' : ∀ i, u' (g i) ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) m m' (T.S.height i) (-1) y ((T.bend i).times 1) ((T.dneb i).times 1)) (hd' : ∀ i, d' (g i) ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) m m' (T.S.height i) 1 y ((T.bend i).times (-1)) ((T.dneb i).times (-1))) :
    ((lineSum T.S.R (fun q => D.lowZ T.S.b.half m y + u q) (fun q => D.highZ T.S.b.half m y - d q) (I.map f) : ℤ):ℝ) +
      ((lineSum T.S.R (fun q => A.lowZ T.S.b.half m x + u' q) (fun q => A.highZ T.S.b.half m x - d' q) (J.map g) : ℤ):ℝ) ≤
    1073741824 * T.total t c A D I.toFinset J.toFinset f g ((m:ℝ)/268435456) ((x:ℝ)/65536) ((y:ℝ)/65536) := by
  have x0 := A.lowZ_le T.S.b.half m x
  have x1 := A.le_highZ T.S.b.half m x
  have y0 := D.lowZ_le T.S.b.half m y
  have y1 := D.le_highZ T.S.b.half m y
  have plus (i : ℕ) : ((T.bend i).times 1).real = T.off i := (T.bend i).real_plus
  have minus (i : ℕ) : ((T.bend i).times (-1)).real = (T.off i).neg := (T.bend i).real_minus
  have plus' (i : ℕ) : ((T.dneb i).times 1).real = T.ffo i := (T.dneb i).real_plus
  have minus' (i : ℕ) : ((T.dneb i).times (-1)).real = (T.ffo i).neg := (T.dneb i).real_minus
  have cols := lineSum_list_le good nI nameV fineV (F := fun q => D.lowZ T.S.b.half m y + u q) (G := fun q => D.highZ T.S.b.half m y - d q)
    (U := fun i => D.coord T.S.b.half ((m:ℝ)/268435456) ((y:ℝ)/65536) + A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.ffo i).neg (T.off i).neg ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (N := fun i => A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.ffo i) (T.off i) ((m:ℝ)/268435456) ((x:ℝ)/65536) + -D.coord T.S.b.half ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (fun i => by
      have z := A.rowZ3_le hh t hc hk hm one sum zone (T.S.height i) 1 x ((T.dneb i).times (-1)) ((T.bend i).times (-1))
      rw [minus i, minus' i] at z
      try dsimp only
      have w := (Int.cast_le (R := ℝ)).mpr (hu i)
      rw [Int.cast_add]
      linarith)
    (fun i => by
      have z := A.rowZ3_le hh t hc hk hm one sum zone (T.S.height i) (-1) x ((T.dneb i).times 1) ((T.bend i).times 1)
      rw [plus i, plus' i] at z
      try dsimp only
      have w := (Int.cast_le (R := ℝ)).mpr (hd i)
      rw [Int.cast_sub]
      linarith)
  have rows := lineSum_list_le good nJ nameH fineH (F := fun q => A.lowZ T.S.b.half m x + u' q) (G := fun q => A.highZ T.S.b.half m x - d' q)
    (U := fun i => A.coord T.S.b.half ((m:ℝ)/268435456) ((x:ℝ)/65536) + D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.off i) (T.ffo i) ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (N := fun i => D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.off i).neg (T.ffo i).neg ((m:ℝ)/268435456) ((y:ℝ)/65536) + -A.coord T.S.b.half ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (fun i => by
      have z := D.rowZ3_le hh t hc hk hm two sum zone (T.S.height i) (-1) y ((T.bend i).times 1) ((T.dneb i).times 1)
      rw [plus i, plus' i] at z
      try dsimp only
      have w := (Int.cast_le (R := ℝ)).mpr (hu' i)
      rw [Int.cast_add]
      linarith)
    (fun i => by
      have z := D.rowZ3_le hh t hc hk hm two sum zone (T.S.height i) 1 y ((T.bend i).times (-1)) ((T.dneb i).times (-1))
      rw [minus i, minus' i] at z
      try dsimp only
      have w := (Int.cast_le (R := ℝ)).mpr (hd' i)
      rw [Int.cast_sub]
      linarith)
  unfold Shelf3.total
  linarith

/-- What the picks pay at one corner of a box: the lines and the shifted rows of both directions. -/
abbrev Shelf3.at4 (T : Shelf3) (A D : Axis) (s r : ℕ × ℕ) (I J : List ℕ) (f g f' g' : ℕ → Pick) (m x y : ℤ) (u d u' d' : Pick → ℤ) : ℤ :=
  (lineSum T.S.b.V (fun q => D.lowZ T.S.b.half m y + u q) (fun q => D.highZ T.S.b.half m y - d q) (picksOf s f) +
    lineSum T.S.R (fun q => D.lowZ T.S.b.half m y + u q) (fun q => D.highZ T.S.b.half m y - d q) (I.map f')) +
  (lineSum T.S.b.H (fun q => A.lowZ T.S.b.half m x + u' q) (fun q => A.highZ T.S.b.half m x - d' q) (picksOf r g) +
    lineSum T.S.R (fun q => A.lowZ T.S.b.half m x + u' q) (fun q => A.highZ T.S.b.half m x - d' q) (J.map g'))

/-- **A box that is paid by fair picks at its eight corners is paid.** -/
theorem Shelf3.fair_sound (T : Shelf3) (shape : T.shape = true) {t : Turn} {c : ℤ} {A D : Axis} {x0 x1 y0 y1 : ℤ}
    (tok : t.ok = true) (hc : 0 ≤ c) (away' : A.kind = .plain ∨ D.kind = .plain → 0 < t.m0) (side_ : T.zone t A D = true)
    {I J : List ℕ} (nV : I.Nodup) (nH : J.Nodup) (listV : ∀ i ∈ I, T.use t c A x0 x1 i = true) (listH : ∀ i ∈ J, T.use t c D y0 y1 i = true)
    {s r : ℕ × ℕ} {f g f' g' : ℕ → Pick} (okV : picksOk T.S.b.V A T.S.b.half (picksOf s f) = true) (okH : picksOk T.S.b.H D T.S.b.half (picksOf r g) = true)
    (specV : ∀ n : ℕ, (f n).n = n ∧ ((f n).u00 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n 1 x0 ∧ (f n).u01 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n 1 x1 ∧ (f n).u10 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n 1 x0 ∧ (f n).u11 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n 1 x1) ∧ ((f n).d00 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n (-1) x0 ∧ (f n).d01 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n (-1) x1 ∧ (f n).d10 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n (-1) x0 ∧ (f n).d11 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n (-1) x1))
    (specH : ∀ n : ℕ, (g n).n = n ∧ ((g n).u00 ≤ D.reachZ T.S.b.half t t.m0 t.m1 n (-1) y0 ∧ (g n).u01 ≤ D.reachZ T.S.b.half t t.m0 t.m1 n (-1) y1 ∧ (g n).u10 ≤ D.reachZ T.S.b.half t t.m1 t.m0 n (-1) y0 ∧ (g n).u11 ≤ D.reachZ T.S.b.half t t.m1 t.m0 n (-1) y1) ∧ ((g n).d00 ≤ D.reachZ T.S.b.half t t.m0 t.m1 n 1 y0 ∧ (g n).d01 ≤ D.reachZ T.S.b.half t t.m0 t.m1 n 1 y1 ∧ (g n).d10 ≤ D.reachZ T.S.b.half t t.m1 t.m0 n 1 y0 ∧ (g n).d11 ≤ D.reachZ T.S.b.half t t.m1 t.m0 n 1 y1))
    (rowV : ∀ i : ℕ, (f' i).n = i ∧
      ((f' i).u00 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) 1 x0 ((T.dneb i).times (-1)) ((T.bend i).times (-1)) ∧
        (f' i).u01 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) 1 x1 ((T.dneb i).times (-1)) ((T.bend i).times (-1)) ∧
        (f' i).u10 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) 1 x0 ((T.dneb i).times (-1)) ((T.bend i).times (-1)) ∧
        (f' i).u11 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) 1 x1 ((T.dneb i).times (-1)) ((T.bend i).times (-1))) ∧
      ((f' i).d00 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-1) x0 ((T.dneb i).times 1) ((T.bend i).times 1) ∧
        (f' i).d01 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-1) x1 ((T.dneb i).times 1) ((T.bend i).times 1) ∧
        (f' i).d10 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-1) x0 ((T.dneb i).times 1) ((T.bend i).times 1) ∧
        (f' i).d11 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-1) x1 ((T.dneb i).times 1) ((T.bend i).times 1)) ∧
      (f' i).a ≤ (f' i).b ∧ (f' i).b ≤ T.S.R.ticks)
    (rowH : ∀ i : ℕ, (g' i).n = i ∧
      ((g' i).u00 ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-1) y0 ((T.bend i).times 1) ((T.dneb i).times 1) ∧
        (g' i).u01 ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-1) y1 ((T.bend i).times 1) ((T.dneb i).times 1) ∧
        (g' i).u10 ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-1) y0 ((T.bend i).times 1) ((T.dneb i).times 1) ∧
        (g' i).u11 ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-1) y1 ((T.bend i).times 1) ((T.dneb i).times 1)) ∧
      ((g' i).d00 ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) 1 y0 ((T.bend i).times (-1)) ((T.dneb i).times (-1)) ∧
        (g' i).d01 ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) 1 y1 ((T.bend i).times (-1)) ((T.dneb i).times (-1)) ∧
        (g' i).d10 ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) 1 y0 ((T.bend i).times (-1)) ((T.dneb i).times (-1)) ∧
        (g' i).d11 ≤ D.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) 1 y1 ((T.bend i).times (-1)) ((T.dneb i).times (-1))) ∧
      (g' i).a ≤ (g' i).b ∧ (g' i).b ≤ T.S.R.ticks)
    (c000 : (T.S.b.one:ℤ)*1073741824 ≤ T.at4 A D s r I J f g f' g' t.m0 x0 y0 Pick.u00 Pick.d00 Pick.u00 Pick.d00)
    (c001 : (T.S.b.one:ℤ)*1073741824 ≤ T.at4 A D s r I J f g f' g' t.m0 x0 y1 Pick.u00 Pick.d00 Pick.u01 Pick.d01)
    (c010 : (T.S.b.one:ℤ)*1073741824 ≤ T.at4 A D s r I J f g f' g' t.m0 x1 y0 Pick.u01 Pick.d01 Pick.u00 Pick.d00)
    (c011 : (T.S.b.one:ℤ)*1073741824 ≤ T.at4 A D s r I J f g f' g' t.m0 x1 y1 Pick.u01 Pick.d01 Pick.u01 Pick.d01)
    (c100 : (T.S.b.one:ℤ)*1073741824 ≤ T.at4 A D s r I J f g f' g' t.m1 x0 y0 Pick.u10 Pick.d10 Pick.u10 Pick.d10)
    (c101 : (T.S.b.one:ℤ)*1073741824 ≤ T.at4 A D s r I J f g f' g' t.m1 x0 y1 Pick.u10 Pick.d10 Pick.u11 Pick.d11)
    (c110 : (T.S.b.one:ℤ)*1073741824 ≤ T.at4 A D s r I J f g f' g' t.m1 x1 y0 Pick.u11 Pick.d11 Pick.u10 Pick.d10)
    (c111 : (T.S.b.one:ℤ)*1073741824 ≤ T.at4 A D s r I J f g f' g' t.m1 x1 y1 Pick.u11 Pick.d11 Pick.u11 Pick.d11)
    {E : ℝ} {tile : USq} {σ vx vy : ℝ} (frame : Frame4 T.S E A D tile σ vx vy) (hs : (t.m0:ℝ)/268435456 ≤ σ ∧ σ ≤ (t.m1:ℝ)/268435456)
    (hx : (x0:ℝ)/65536 ≤ vx ∧ vx ≤ (x1:ℝ)/65536) (hy : (y0:ℝ)/65536 ≤ vy ∧ vy ≤ (y1:ℝ)/65536) : T.table.Paid tile := by
  obtain ⟨shape, rayOk⟩ := Bool.and_eq_true_iff.mp shape
  have ray2 : 2 ≤ T.ray := of_decide_eq_true rayOk
  have hk : (1:ℤ) < T.ray := by omega
  have hk' : (1:ℝ) < ((T.ray:ℤ):ℝ) := by exact_mod_cast hk
  obtain ⟨shapeB, rest⟩ := Bool.and_eq_true_iff.mp shape
  obtain ⟨goodR, sizeR⟩ := Bool.and_eq_true_iff.mp rest
  obtain ⟨tR, tR', posM⟩ := of_decide_eq_true sizeR
  obtain ⟨size, goods⟩ := Bool.and_eq_true_iff.mp shapeB
  obtain ⟨goodV, goodH⟩ := Bool.and_eq_true_iff.mp goods
  obtain ⟨even, half1, wide, tall, onePos, cV, tV, cH, tH⟩ := of_decide_eq_true size
  obtain ⟨m0, order, m1, _⟩ := of_decide_eq_true tok
  have wayA : A.kind = .plain → 0 < t.m0 := fun k => away' (Or.inl k)
  have wayD : D.kind = .plain → 0 < t.m0 := fun k => away' (Or.inr k)
  have h1 : 1 ≤ T.S.b.half := by unfold Board.half; exact_mod_cast half1
  have hh : 0 ≤ T.S.b.half := by omega
  -- the side of the ray
  have scale : (0:ℝ) < 268435456 := by norm_num
  have side_' : T.low t = true ∨ (268435456 ≤ (T.ray : ℤ)*t.m0 ∧ A.kind = .plain ∧ D.kind = .plain) := by
    unfold Shelf3.zone at side_
    rcases Bool.or_eq_true_iff.mp side_ with one | two
    · exact Or.inl one
    · exact Or.inr (of_decide_eq_true two)
  have scaledA : A.kind ≠ .plain → T.low t = true := fun k => side_'.resolve_right fun z => k z.2.1
  have scaledD : D.kind ≠ .plain → T.low t = true := fun k => side_'.resolve_right fun z => k z.2.2
  have rayPos : (0:ℤ) ≤ T.ray := by omega
  have zone1 : T.low t = true → (T.ray:ℤ)*t.m1 ≤ 268435456 := fun k => of_decide_eq_true k
  have zone0 : T.low t = true → (T.ray:ℤ)*t.m0 ≤ 268435456 := fun k => (mul_le_mul_of_nonneg_left order rayPos).trans (zone1 k)
  have zone : ∀ p q : ℝ, (t.m0:ℝ)/268435456 ≤ p → q ≤ (t.m1:ℝ)/268435456 → Zone ((T.ray:ℤ):ℝ) (T.low t) p q := by
    intro p q above below
    have pos : (0:ℝ) ≤ ((T.ray:ℤ):ℝ) := by linarith
    unfold Zone
    split_ifs with k
    · have cast : (((T.ray:ℤ):ℝ))*(t.m1:ℝ) ≤ 268435456 := by exact_mod_cast zone1 k
      calc ((T.ray:ℤ):ℝ)*q ≤ ((T.ray:ℤ):ℝ)*((t.m1:ℝ)/268435456) := mul_le_mul_of_nonneg_left below pos
        _ = (((T.ray:ℤ):ℝ)*(t.m1:ℝ))/268435456 := by ring
        _ ≤ 1 := (div_le_one scale).mpr cast
    · have cast : (268435456:ℝ) ≤ ((T.ray:ℤ):ℝ)*(t.m0:ℝ) := by exact_mod_cast (side_'.resolve_left k).1
      calc (1:ℝ) ≤ (((T.ray:ℤ):ℝ)*(t.m0:ℝ))/268435456 := (one_le_div scale).mpr cast
        _ = ((T.ray:ℤ):ℝ)*((t.m0:ℝ)/268435456) := by ring
        _ ≤ ((T.ray:ℤ):ℝ)*p := mul_le_mul_of_nonneg_left above pos
  have zoneS := zone σ σ hs.1 hs.2
  have nameV : ∀ n, (f n).n = n := fun n => (specV n).1
  have nameH : ∀ n, (g n).n = n := fun n => (specH n).1
  have nameV' : ∀ n, (f' n).n = n := fun n => (rowV n).1
  have nameH' : ∀ n, (g' n).n = n := fun n => (rowH n).1
  have used {A : Axis} {v0 v1 : ℤ} {i : ℕ} (ok : T.use t c A v0 v1 i = true) : (i < T.S.R.count ∧ -T.S.M ≤ T.S.shift i ∧ T.S.shift i ≤ T.S.M) ∧ A.sees T.S.b.half (T.S.height i) = true ∧
      (∀ m, m = t.m0 ∨ m = t.m1 → ∀ w, w = v0 ∨ w = v1 → A.metZ T.S.b.half c t.m1 (T.S.height i) 1 m w = true) ∧
      (|(T.off i).high ((T.ray:ℤ):ℝ)| ≤ (T.S.M:ℝ)/1073741824 ∧ |(T.ffo i).e| ≤ (T.S.M:ℝ)/1073741824 ∧ |(T.ffo i).high ((T.ray:ℤ):ℝ)| ≤ (T.S.M:ℝ)/1073741824) := by
    obtain ⟨ok, more⟩ := Bool.and_eq_true_iff.mp ok
    obtain ⟨m1, m2, m3⟩ := of_decide_eq_true more
    unfold Shelf.use at ok
    simp only [Bool.and_eq_true] at ok
    obtain ⟨⟨range, sees⟩, ⟨a, b⟩, a', b'⟩ := ok
    refine ⟨of_decide_eq_true range, sees, ?_, ?_⟩
    swap
    · have scaled {z : ℤ} {r : ℝ} (value : (z:ℝ) = 1073741824*r) (range : -T.S.M ≤ z ∧ z ≤ T.S.M) : |r| ≤ (T.S.M:ℝ)/1073741824 := by
        have one : -(T.S.M:ℝ) ≤ z := by exact_mod_cast range.1
        have two : (z:ℝ) ≤ T.S.M := by exact_mod_cast range.2
        rw [value] at one two
        exact abs_le.mpr ⟨by linarith, by linarith⟩
      exact ⟨scaled ((T.bend i).high_real T.ray) m1, scaled (r := (T.ffo i).e) (by unfold Shelf3.ffo Bend.real; ring) m2, scaled ((T.dneb i).high_real T.ray) m3⟩
    rintro m (rfl | rfl) w (rfl | rfl)
    · exact a
    · exact b
    · exact a'
    · exact b'
  have fineV : ∀ i ∈ I, i < T.S.R.count ∧ (f' i).a ≤ (f' i).b ∧ (f' i).b ≤ T.S.R.ticks := fun i mem => ⟨(used (listV i mem)).1.1, (rowV i).2.2.2⟩
  have fineH : ∀ i ∈ J, i < T.S.R.count ∧ (g' i).a ≤ (g' i).b ∧ (g' i).b ≤ T.S.R.ticks := fun i mem => ⟨(used (listH i mem)).1.1, (rowH i).2.2.2⟩
  -- the eight corners
  have order' : (t.m0:ℝ)/268435456 ≤ (t.m1:ℝ)/268435456 := div_le_div_of_nonneg_right (by exact_mod_cast order) (by norm_num)
  have zero' : (0:ℝ) ≤ (t.m0:ℝ)/268435456 := div_nonneg (by exact_mod_cast m0) (by norm_num)
  have low1 : A.kind = .plain → 0 < t.m0 ∧ 0 < t.m1 := fun k => ⟨wayA k, m1⟩
  have low2 : D.kind = .plain → 0 < t.m0 ∧ 0 < t.m1 := fun k => ⟨wayD k, m1⟩
  have top1 : A.kind = .plain → 0 < t.m1 ∧ 0 < t.m0 := fun k => ⟨m1, wayA k⟩
  have top2 : D.kind = .plain → 0 < t.m1 ∧ 0 < t.m0 := fun k => ⟨m1, wayD k⟩
  have wayA' : A.kind = .plain → (0:ℝ) < (t.m0:ℝ)/268435456 := fun k => div_pos (by exact_mod_cast wayA k) scale
  have wayD' : D.kind = .plain → (0:ℝ) < (t.m0:ℝ)/268435456 := fun k => div_pos (by exact_mod_cast wayD k) scale
  have tri := (T.S.b.total_tri t A D (spanSet s) (spanSet r) f g order' wayA' wayD').add (T.total_tri hh t hc A D I.toFinset J.toFinset f' g' zero' order' hk' (zone _ _ le_rfl le_rfl) wayA' wayD')
  have join4 {p q u v need : ℤ} {Z Z' : ℝ} (enough : need ≤ (p + q) + (u + v)) (first : (p:ℝ) + u ≤ 1073741824*Z) (second : (q:ℝ) + v ≤ 1073741824*Z') :
      (need:ℝ) ≤ 1073741824*(Z + Z') := by
    have cast : (need:ℝ) ≤ (p + q) + (u + v) := by exact_mod_cast enough
    linarith
  have unscale {Z : ℝ} (big : (((T.S.b.one:ℤ)*1073741824 : ℤ):ℝ) ≤ 1073741824*Z) : (T.S.b.one:ℝ) ≤ Z := by
    push_cast at big
    linarith
  have main : (T.S.b.one:ℝ) ≤ T.S.b.total t A D (spanSet s) (spanSet r) f g σ vx vy + T.total t c A D I.toFinset J.toFinset f' g' σ vx vy := by
    refine tri.least hs hx hy ?_
    rintro s' (rfl | rfl) x' (rfl | rfl) y' (rfl | rfl)
    · exact unscale (join4 (show (T.S.b.one:ℤ)*1073741824 ≤ (_ + _) + (_ + _) from c000)
        (T.S.b.corner_fair goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.1) (fun n => (specV n).2.2.1) (fun n => (specH n).2.1.1) (fun n => (specH n).2.2.1))
        (T.corner_fair hh goodR t hc A D nV nH nameV' nameH' fineV fineH m0 hk zone0 low1 low2 rfl (fun n => (rowV n).2.1.1) (fun n => (rowV n).2.2.1.1) (fun n => (rowH n).2.1.1) (fun n => (rowH n).2.2.1.1)))
    · exact unscale (join4 (show (T.S.b.one:ℤ)*1073741824 ≤ (_ + _) + (_ + _) from c001)
        (T.S.b.corner_fair goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.1) (fun n => (specV n).2.2.1) (fun n => (specH n).2.1.2.1) (fun n => (specH n).2.2.2.1))
        (T.corner_fair hh goodR t hc A D nV nH nameV' nameH' fineV fineH m0 hk zone0 low1 low2 rfl (fun n => (rowV n).2.1.1) (fun n => (rowV n).2.2.1.1) (fun n => (rowH n).2.1.2.1) (fun n => (rowH n).2.2.1.2.1)))
    · exact unscale (join4 (show (T.S.b.one:ℤ)*1073741824 ≤ (_ + _) + (_ + _) from c010)
        (T.S.b.corner_fair goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.2.1) (fun n => (specV n).2.2.2.1) (fun n => (specH n).2.1.1) (fun n => (specH n).2.2.1))
        (T.corner_fair hh goodR t hc A D nV nH nameV' nameH' fineV fineH m0 hk zone0 low1 low2 rfl (fun n => (rowV n).2.1.2.1) (fun n => (rowV n).2.2.1.2.1) (fun n => (rowH n).2.1.1) (fun n => (rowH n).2.2.1.1)))
    · exact unscale (join4 (show (T.S.b.one:ℤ)*1073741824 ≤ (_ + _) + (_ + _) from c011)
        (T.S.b.corner_fair goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.2.1) (fun n => (specV n).2.2.2.1) (fun n => (specH n).2.1.2.1) (fun n => (specH n).2.2.2.1))
        (T.corner_fair hh goodR t hc A D nV nH nameV' nameH' fineV fineH m0 hk zone0 low1 low2 rfl (fun n => (rowV n).2.1.2.1) (fun n => (rowV n).2.2.1.2.1) (fun n => (rowH n).2.1.2.1) (fun n => (rowH n).2.2.1.2.1)))
    · exact unscale (join4 (show (T.S.b.one:ℤ)*1073741824 ≤ (_ + _) + (_ + _) from c100)
        (T.S.b.corner_fair goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.1) (fun n => (specV n).2.2.2.2.1) (fun n => (specH n).2.1.2.2.1) (fun n => (specH n).2.2.2.2.1))
        (T.corner_fair hh goodR t hc A D nV nH nameV' nameH' fineV fineH m1.le hk zone1 top1 top2 (add_comm _ _) (fun n => (rowV n).2.1.2.2.1) (fun n => (rowV n).2.2.1.2.2.1) (fun n => (rowH n).2.1.2.2.1) (fun n => (rowH n).2.2.1.2.2.1)))
    · exact unscale (join4 (show (T.S.b.one:ℤ)*1073741824 ≤ (_ + _) + (_ + _) from c101)
        (T.S.b.corner_fair goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.1) (fun n => (specV n).2.2.2.2.1) (fun n => (specH n).2.1.2.2.2) (fun n => (specH n).2.2.2.2.2))
        (T.corner_fair hh goodR t hc A D nV nH nameV' nameH' fineV fineH m1.le hk zone1 top1 top2 (add_comm _ _) (fun n => (rowV n).2.1.2.2.1) (fun n => (rowV n).2.2.1.2.2.1) (fun n => (rowH n).2.1.2.2.2) (fun n => (rowH n).2.2.1.2.2.2)))
    · exact unscale (join4 (show (T.S.b.one:ℤ)*1073741824 ≤ (_ + _) + (_ + _) from c110)
        (T.S.b.corner_fair goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.2) (fun n => (specV n).2.2.2.2.2) (fun n => (specH n).2.1.2.2.1) (fun n => (specH n).2.2.2.2.1))
        (T.corner_fair hh goodR t hc A D nV nH nameV' nameH' fineV fineH m1.le hk zone1 top1 top2 (add_comm _ _) (fun n => (rowV n).2.1.2.2.2) (fun n => (rowV n).2.2.1.2.2.2) (fun n => (rowH n).2.1.2.2.1) (fun n => (rowH n).2.2.1.2.2.1)))
    · exact unscale (join4 (show (T.S.b.one:ℤ)*1073741824 ≤ (_ + _) + (_ + _) from c111)
        (T.S.b.corner_fair goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.2) (fun n => (specV n).2.2.2.2.2) (fun n => (specH n).2.1.2.2.2) (fun n => (specH n).2.2.2.2.2))
        (T.corner_fair hh goodR t hc A D nV nH nameV' nameH' fineV fineH m1.le hk zone1 top1 top2 (add_comm _ _) (fun n => (rowV n).2.1.2.2.2) (fun n => (rowV n).2.2.1.2.2.2) (fun n => (rowH n).2.1.2.2.2) (fun n => (rowH n).2.2.1.2.2.2)))
  -- the geometry
  have hP : 0 < T.S.b.P := by omega
  have hP' : (0:ℝ) < T.S.b.P := by exact_mod_cast hP
  have half : 2*((T.S.b.half : ℤ):ℝ) = T.S.b.P := by
    have cast : ((2*(T.S.b.P/2) : ℕ):ℝ) = ((T.S.b.P : ℕ):ℝ) := by rw [← even]
    unfold Board.half
    push_cast at cast ⊢
    exact cast
  have hκ : 0 < 1/Real.cos tile.angle := div_pos one_pos frame.pos
  have hc1 : 1/Real.cos tile.angle * Real.cos tile.angle = 1 := div_mul_cancel₀ 1 frame.pos.ne'
  have sq := root_facts frame.pos (Real.sin_sq_add_cos_sq tile.angle) frame.sin
  obtain ⟨tan, root⟩ := Turn.sound tok hκ.le sq frame.low hs.2
  have cr : (0:ℝ) ≤ (c:ℝ)/1048576 := div_nonneg (by exact_mod_cast hc) (by norm_num)
  have Mr : (0:ℝ) ≤ (T.S.M:ℝ)/1073741824 := div_nonneg (by exact_mod_cast posM) (by norm_num)
  have validX := frame.holdX.valid hh Mr frame.low
  have validY := frame.holdY.valid hh Mr frame.low
  have seen {L : Lines} {A : Axis} {s : ℕ × ℕ} {f : ℕ → Pick} (name : ∀ n, (f n).n = n) (ok : picksOk L A T.S.b.half (picksOf s f) = true) {n : ℕ} (mem : n ∈ spanSet s) :
      n < L.count ∧ (f n).b ≤ L.ticks ∧ A.sees T.S.b.half n = true := by
    have listed : f n ∈ picksOf s f := List.mem_map.mpr ⟨n, List.mem_toFinset.mp mem, rfl⟩
    obtain ⟨range, sees⟩ := Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok _ listed)
    rw [name n] at sees
    have few := (of_decide_eq_true range).1
    rw [name n] at few
    exact ⟨few, (of_decide_eq_true range).2.2, sees⟩
  have tiny {i : ℕ} (range : -T.S.M ≤ T.S.shift i ∧ T.S.shift i ≤ T.S.M) : |(T.off i).e| ≤ (T.S.M:ℝ)/1073741824 := by
    have one : -(T.S.M:ℝ) ≤ T.S.shift i := by exact_mod_cast range.1
    have two : (T.S.shift i:ℝ) ≤ T.S.M := by exact_mod_cast range.2
    show |(T.S.shift i:ℝ)/1073741824| ≤ _
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  have lowV : ∀ i ∈ spanSet s, i < T.S.b.V.count := fun i mem => (seen nameV okV mem).1
  have lowH : ∀ i ∈ spanSet r, i < T.S.b.H.count := fun i mem => (seen nameH okH mem).1
  refine ⟨joinSet T.S.b.V.count (spanSet s) I.toFinset, joinSet T.S.b.H.count (spanSet r) J.toFinset,
    join T.S.b.V.count (fun n => Finset.Ico (f n).a (f n).b) (fun n => Finset.Ico (f' n).a (f' n).b),
    join T.S.b.H.count (fun n => Finset.Ico (g n).a (g n).b) (fun n => Finset.Ico (g' n).a (g' n).b),
    join T.S.b.V.count (fun n => D.coord T.S.b.half σ vy - A.reach T.S.b.half t n (-1) σ vx) (fun i => D.coord T.S.b.half σ vy - A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.ffo i) (T.off i) σ vx),
    join T.S.b.V.count (fun n => D.coord T.S.b.half σ vy + A.reach T.S.b.half t n 1 σ vx) (fun i => D.coord T.S.b.half σ vy + A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.ffo i).neg (T.off i).neg σ vx),
    join T.S.b.H.count (fun n => A.coord T.S.b.half σ vx - D.reach T.S.b.half t n 1 σ vy) (fun i => A.coord T.S.b.half σ vx - D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.off i).neg (T.ffo i).neg σ vy),
    join T.S.b.H.count (fun n => A.coord T.S.b.half σ vx + D.reach T.S.b.half t n (-1) σ vy) (fun i => A.coord T.S.b.half σ vx + D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.off i) (T.ffo i) σ vy),
    ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro i mem
    show i ∈ Finset.range (T.S.b.V.count + T.S.R.count)
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · exact Finset.mem_range.mpr (by have := lowV i one; omega)
    · exact Finset.mem_range.mpr (by have := (fineV j (List.mem_toFinset.mp two)).1; omega)
  · intro i mem
    show i ∈ Finset.range (T.S.b.H.count + T.S.R.count)
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · exact Finset.mem_range.mpr (by have := lowH i one; omega)
    · exact Finset.mem_range.mpr (by have := (fineH j (List.mem_toFinset.mp two)).1; omega)
  · intro i mem
    show _ ⊆ Finset.range (T.S.b.P*T.S.b.B)
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · rw [join_low _ _ (lowV i one)]
      intro k hk
      have few := (seen nameV okV one).2.1
      have less := (Finset.mem_Ico.mp hk).2
      exact Finset.mem_range.mpr (by omega)
    · rw [join_high]
      intro k hk
      have few := (fineV j (List.mem_toFinset.mp two)).2.2
      have less := (Finset.mem_Ico.mp hk).2
      exact Finset.mem_range.mpr (by omega)
  · intro i mem
    show _ ⊆ Finset.range (T.S.b.P*T.S.b.w)
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · rw [join_low _ _ (lowH i one)]
      intro k hk
      have few := (seen nameH okH one).2.1
      have less := (Finset.mem_Ico.mp hk).2
      exact Finset.mem_range.mpr (by omega)
    · rw [join_high]
      intro k hk
      have few := (fineH j (List.mem_toFinset.mp two)).2.2
      have less := (Finset.mem_Ico.mp hk).2
      exact Finset.mem_range.mpr (by omega)
  · intro i mem z low high
    show Claims tile (join T.S.b.V.count (fun i : ℕ => column ((i:ℝ)/(T.S.b.P:ℝ)) 0) (fun i : ℕ => twoColumn ((T.S.height i:ℝ)/(T.S.b.P:ℝ)) ((T.ray:ℤ):ℝ) ((T.ffo i).e/(T.S.b.P:ℝ)) ((T.ffo i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.ffo i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.off i).e/(T.S.b.P:ℝ)) ((T.off i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.off i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))) i (z/T.S.b.P))
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · rw [join_low _ _ (lowV i one)] at low high ⊢
      rw [column_zero]
      have sees := (seen nameV okV one).2.2
      have up := A.reach_adm hh t (side := 1) (Or.inl rfl) frame.low frame.one hκ sq tan root validX sees
      have dn := A.reach_adm hh t (side := -1) (Or.inr rfl) frame.low frame.one hκ sq tan root validX sees
      rw [Int.cast_one, one_mul, Int.cast_natCast] at up
      rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub, Int.cast_natCast] at dn
      exact claims_point (adm_col hP' half frame.low frame.pos hc1 frame.sin frame.x.symm frame.y.symm up dn low high)
    · rw [join_high] at low high ⊢
      obtain ⟨range, sees, met, wide_⟩ := used (listV j (List.mem_toFinset.mp two))
      have up := A.row10_gets hh t (side := 1) (Or.inl rfl) hk' frame.low frame.one hκ cr sq tan root (x := (T.ffo j).neg) (y := (T.off j).neg) (show |-(T.ffo j).e| ≤ _ by rw [abs_neg]; exact wide_.2.1) (by rw [BendR.high_neg, abs_neg]; exact wide_.1) frame.holdX sees zoneS scaledA
      have dn := A.row10_gets hh t (side := -1) (Or.inr rfl) hk' frame.low frame.one hκ cr sq tan root (x := T.ffo j) (y := T.off j) wide_.2.1 wide_.1 frame.holdX sees zoneS scaledA
      have near := A.met h1 hc m0 (Or.inl rfl) Mr hκ sq hs.1 hs.2 hx.1 hx.2 met frame.holdX sees
      rw [Int.cast_one, one_mul] at up near
      rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub] at dn
      rw [abs_sub_comm] at near
      exact gets_two_column hP' half frame.low frame.one frame.pos hc1 frame.sin frame.x.symm frame.y.symm hk' near dn up low high
  · intro i mem z low high
    show Claims tile (join T.S.b.H.count (fun i : ℕ => row ((i:ℝ)/(T.S.b.P:ℝ)) 0) (fun i : ℕ => SqPack.O1.two ((T.S.height i:ℝ)/(T.S.b.P:ℝ)) ((T.ray:ℤ):ℝ) ((T.off i).e/(T.S.b.P:ℝ)) ((T.off i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.off i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.ffo i).e/(T.S.b.P:ℝ)) ((T.ffo i).far ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ)) ((T.ffo i).high ((T.ray:ℤ):ℝ)/(T.S.b.P:ℝ))) i (z/T.S.b.P))
    rcases mem_joinSet mem with one | ⟨j, two, rfl⟩
    · rw [join_low _ _ (lowH i one)] at low high ⊢
      rw [row_zero]
      have sees := (seen nameH okH one).2.2
      have left := D.reach_adm hh t (side := 1) (Or.inl rfl) frame.low frame.one hκ sq tan root validY sees
      have right := D.reach_adm hh t (side := -1) (Or.inr rfl) frame.low frame.one hκ sq tan root validY sees
      rw [Int.cast_one, one_mul, Int.cast_natCast] at left
      rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub, Int.cast_natCast] at right
      exact claims_point (adm_row hP' half frame.low frame.pos hc1 frame.sin frame.x.symm frame.y.symm right left low high)
    · rw [join_high] at low high ⊢
      obtain ⟨range, sees, met, wide_⟩ := used (listH j (List.mem_toFinset.mp two))
      have small := tiny range.2
      have left := D.row10_gets hh t (side := 1) (Or.inl rfl) hk' frame.low frame.one hκ cr sq tan root (x := (T.off j).neg) (y := (T.ffo j).neg) (show |-(T.off j).e| ≤ _ by rw [abs_neg]; exact small) (by rw [BendR.high_neg, abs_neg]; exact wide_.2.2) frame.holdY sees zoneS scaledD
      have right := D.row10_gets hh t (side := -1) (Or.inr rfl) hk' frame.low frame.one hκ cr sq tan root (x := T.off j) (y := T.ffo j) small wide_.2.2 frame.holdY sees zoneS scaledD
      have near := D.met h1 hc m0 (Or.inl rfl) Mr hκ sq hs.1 hs.2 hy.1 hy.2 met frame.holdY sees
      rw [Int.cast_one, one_mul] at left near
      rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub] at right
      rw [abs_sub_comm] at near
      exact gets_two_row hP' half frame.low frame.one frame.pos hc1 frame.sin frame.x.symm frame.y.symm hk' near right left low high
  · refine main.trans (le_of_eq ?_)
    rw [sum_joinSet lowV, sum_joinSet lowH]
    have a1 : ∑ i ∈ spanSet s, T.S.b.V.payR i (f i).a (f i).b (D.coord T.S.b.half σ vy + A.reach T.S.b.half t i 1 σ vx) (A.reach T.S.b.half t i (-1) σ vx + -D.coord T.S.b.half σ vy) =
        ∑ i ∈ spanSet s, ∑ k ∈ join T.S.b.V.count (fun n => Finset.Ico (f n).a (f n).b) (fun n => Finset.Ico (f' n).a (f' n).b) i, (T.table.v i k : ℝ) * (min ((k:ℝ)+1)
          (join T.S.b.V.count (fun n => D.coord T.S.b.half σ vy + A.reach T.S.b.half t n 1 σ vx) (fun i => D.coord T.S.b.half σ vy + A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.ffo i).neg (T.off i).neg σ vx) i) -
          max (k:ℝ) (join T.S.b.V.count (fun n => D.coord T.S.b.half σ vy - A.reach T.S.b.half t n (-1) σ vx) (fun i => D.coord T.S.b.half σ vy - A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.ffo i) (T.off i) σ vx) i)) := by
      refine Finset.sum_congr rfl fun i mem => ?_
      have same : T.table.v i = T.S.b.V.mass i := join_low _ _ (lowV i mem)
      rw [join_low _ _ (lowV i mem), join_low _ _ (lowV i mem), join_low _ _ (lowV i mem), same]
      exact (Lines.pay_eq _ _ _ _ _ _ _).symm
    have a2 : ∑ i ∈ I.toFinset, T.S.R.payR i (f' i).a (f' i).b (D.coord T.S.b.half σ vy + A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.ffo i).neg (T.off i).neg σ vx)
          (A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.ffo i) (T.off i) σ vx + -D.coord T.S.b.half σ vy) =
        ∑ i ∈ I.toFinset, ∑ k ∈ join T.S.b.V.count (fun n => Finset.Ico (f n).a (f n).b) (fun n => Finset.Ico (f' n).a (f' n).b) (T.S.b.V.count+i), (T.table.v (T.S.b.V.count+i) k : ℝ) * (min ((k:ℝ)+1)
          (join T.S.b.V.count (fun n => D.coord T.S.b.half σ vy + A.reach T.S.b.half t n 1 σ vx) (fun i => D.coord T.S.b.half σ vy + A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.ffo i).neg (T.off i).neg σ vx) (T.S.b.V.count+i)) -
          max (k:ℝ) (join T.S.b.V.count (fun n => D.coord T.S.b.half σ vy - A.reach T.S.b.half t n (-1) σ vx) (fun i => D.coord T.S.b.half σ vy - A.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.ffo i) (T.off i) σ vx) (T.S.b.V.count+i))) := by
      refine Finset.sum_congr rfl fun i _ => ?_
      have same : T.table.v (T.S.b.V.count+i) = T.S.R.mass i := join_high _ _ i
      rw [join_high, join_high, join_high, same]
      exact (Lines.pay_eq _ _ _ _ _ _ _).symm
    have b1 : ∑ i ∈ spanSet r, T.S.b.H.payR i (g i).a (g i).b (A.coord T.S.b.half σ vx + D.reach T.S.b.half t i (-1) σ vy) (D.reach T.S.b.half t i 1 σ vy + -A.coord T.S.b.half σ vx) =
        ∑ i ∈ spanSet r, ∑ k ∈ join T.S.b.H.count (fun n => Finset.Ico (g n).a (g n).b) (fun n => Finset.Ico (g' n).a (g' n).b) i, (T.table.h i k : ℝ) * (min ((k:ℝ)+1)
          (join T.S.b.H.count (fun n => A.coord T.S.b.half σ vx + D.reach T.S.b.half t n (-1) σ vy) (fun i => A.coord T.S.b.half σ vx + D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.off i) (T.ffo i) σ vy) i) -
          max (k:ℝ) (join T.S.b.H.count (fun n => A.coord T.S.b.half σ vx - D.reach T.S.b.half t n 1 σ vy) (fun i => A.coord T.S.b.half σ vx - D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.off i).neg (T.ffo i).neg σ vy) i)) := by
      refine Finset.sum_congr rfl fun i mem => ?_
      have same : T.table.h i = T.S.b.H.mass i := join_low _ _ (lowH i mem)
      rw [join_low _ _ (lowH i mem), join_low _ _ (lowH i mem), join_low _ _ (lowH i mem), same]
      exact (Lines.pay_eq _ _ _ _ _ _ _).symm
    have b2 : ∑ i ∈ J.toFinset, T.S.R.payR i (g' i).a (g' i).b (A.coord T.S.b.half σ vx + D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.off i) (T.ffo i) σ vy)
          (D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.off i).neg (T.ffo i).neg σ vy + -A.coord T.S.b.half σ vx) =
        ∑ i ∈ J.toFinset, ∑ k ∈ join T.S.b.H.count (fun n => Finset.Ico (g n).a (g n).b) (fun n => Finset.Ico (g' n).a (g' n).b) (T.S.b.H.count+i), (T.table.h (T.S.b.H.count+i) k : ℝ) * (min ((k:ℝ)+1)
          (join T.S.b.H.count (fun n => A.coord T.S.b.half σ vx + D.reach T.S.b.half t n (-1) σ vy) (fun i => A.coord T.S.b.half σ vx + D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) (-1) (T.off i) (T.ffo i) σ vy) (T.S.b.H.count+i)) -
          max (k:ℝ) (join T.S.b.H.count (fun n => A.coord T.S.b.half σ vx - D.reach T.S.b.half t n 1 σ vy) (fun i => A.coord T.S.b.half σ vx - D.row10 T.S.b.half t ((c:ℝ)/1048576) ((T.ray:ℤ):ℝ) (T.low t) (T.S.height i) 1 (T.off i).neg (T.ffo i).neg σ vy) (T.S.b.H.count+i))) := by
      refine Finset.sum_congr rfl fun i _ => ?_
      have same : T.table.h (T.S.b.H.count+i) = T.S.R.mass i := join_high _ _ i
      rw [join_high, join_high, join_high, same]
      exact (Lines.pay_eq _ _ _ _ _ _ _).symm
    unfold Board.total Shelf3.total
    rw [a1, a2, b1, b2]
    ring

#print axioms Shelf3.fair_sound

end SqPack.O1.Tangent
