import SqPack.O1.TanReach
import SqPack.O1.PitchTable

/-!
# The test of a box, and its soundness

`Board.bound` (in `TanCore`) is a program on whole numbers: for a box of turns and centres it adds up, at each of the eight corners, what the chosen lines and ticks pay.
`Board.bound_sound`: if it answers `true`, every closed unit square of the box has mass at least 1.  Which lines and ticks are chosen does not matter for the proof.
-/

open MeasureTheory

set_option linter.style.longLine false
set_option linter.style.whitespace false

namespace SqPack.O1.Tangent

/-! ### Lines with sums before each tick -/

/-- What the ticks `a ≤ k < b` of the line `n` pay up to `up` and from `-nd` on. -/
noncomputable def Lines.payR (L : Lines) (n a b : ℕ) (up nd : ℝ) : ℝ :=
  ∑ k ∈ Finset.Ico a b, (L.mass n k : ℝ) * (Min.min ((k:ℝ)+1) up + Min.min (-(k:ℝ)) nd)

theorem Lines.tele {L : Lines} (good : L.good = true) {n : ℕ} (hn : n < L.count) {p q : ℕ} (order : p ≤ q) (top : q ≤ L.ticks) :
    ∑ k ∈ Finset.Ico p q, (L.mass n k : ℝ) = (L.at0 n q : ℝ) - L.at0 n p ∧
    ∑ k ∈ Finset.Ico p q, (k:ℝ) * (L.mass n k : ℝ) = (L.at1 n q : ℝ) - L.at1 n p := by
  have step : ∀ k < L.ticks, (L.mass n k : ℝ) = (L.at0 n (k+1) : ℝ) - L.at0 n k ∧ (k:ℝ) * (L.mass n k : ℝ) = (L.at1 n (k+1) : ℝ) - L.at1 n k := by
    intro k hk
    have here := List.all_eq_true.mp (List.all_eq_true.mp good n (List.mem_range.mpr hn)) k (List.mem_range.mpr hk)
    obtain ⟨one, two⟩ := of_decide_eq_true here
    constructor
    · unfold Lines.mass
      rw [Nat.cast_sub one]
    · rw [two]
      push_cast
      ring
  induction q, order using Nat.le_induction with
  | base => simp
  | succ q hq ih =>
    obtain ⟨one, two⟩ := ih (by omega)
    obtain ⟨three, four⟩ := step q (by omega)
    constructor
    · rw [Finset.sum_Ico_succ_top hq, one, three]; ring
    · rw [Finset.sum_Ico_succ_top hq, two, four]; ring

theorem clamp (a b : ℕ) (x : ℤ) (order : a ≤ b) : a ≤ (max (a:ℤ) (min (b:ℤ) x)).toNat ∧ (max (a:ℤ) (min (b:ℤ) x)).toNat ≤ b ∧
    (∀ k : ℕ, k < (max (a:ℤ) (min (b:ℤ) x)).toNat → a ≤ k → (k:ℤ)+1 ≤ x) ∧ (∀ k : ℕ, (max (a:ℤ) (min (b:ℤ) x)).toNat ≤ k → k < b → x ≤ k) := by
  refine ⟨by omega, by omega, fun k h1 h2 => by omega, fun k h1 h2 => by omega⟩

theorem Lines.payZ_eq {L : Lines} (good : L.good = true) {n : ℕ} (hn : n < L.count) {a b : ℕ} (order : a ≤ b) (top : b ≤ L.ticks) (up dn : ℤ) :
    ((L.payZ n a b up dn : ℤ):ℝ) = 1073741824 * L.payR n a b ((up:ℝ)/1073741824) (-((dn:ℝ)/1073741824)) := by
  obtain ⟨r0, r1, r2, r3⟩ := clamp a b (up/1073741824) order
  obtain ⟨q0, q1, q2, q3⟩ := clamp a b (-((-dn)/1073741824)) order
  unfold Lines.payZ
  generalize (max (a:ℤ) (min (b:ℤ) (up/1073741824))).toNat = r at r0 r1 r2 r3 ⊢
  generalize (max (a:ℤ) (min (b:ℤ) (-((-dn)/1073741824)))).toNat = q at q0 q1 q2 q3 ⊢
  have upper : ∑ k ∈ Finset.Ico a b, (L.mass n k : ℝ) * Min.min ((k:ℝ)+1) ((up:ℝ)/1073741824) =
      ((L.at1 n r : ℝ) - L.at1 n a) + ((L.at0 n r : ℝ) - L.at0 n a) + (up:ℝ)/1073741824*((L.at0 n b : ℝ) - L.at0 n r) := by
    rw [← Finset.sum_Ico_consecutive _ r0 r1]
    have first : ∑ k ∈ Finset.Ico a r, (L.mass n k : ℝ) * Min.min ((k:ℝ)+1) ((up:ℝ)/1073741824) =
        ∑ k ∈ Finset.Ico a r, ((k:ℝ) * (L.mass n k : ℝ) + (L.mass n k : ℝ)) := by
      refine Finset.sum_congr rfl fun k mem => ?_
      obtain ⟨k0, k1⟩ := Finset.mem_Ico.mp mem
      have whole := r2 k k1 k0
      have whole' : ((k:ℤ)+1)*1073741824 ≤ up := by omega
      have cast : ((k:ℝ)+1)*1073741824 ≤ up := by exact_mod_cast whole'
      rw [min_eq_left ((le_div_iff₀ (by norm_num)).mpr cast)]
      ring
    have last : ∑ k ∈ Finset.Ico r b, (L.mass n k : ℝ) * Min.min ((k:ℝ)+1) ((up:ℝ)/1073741824) =
        ∑ k ∈ Finset.Ico r b, (up:ℝ)/1073741824 * (L.mass n k : ℝ) := by
      refine Finset.sum_congr rfl fun k mem => ?_
      obtain ⟨k0, k1⟩ := Finset.mem_Ico.mp mem
      have whole := r3 k k0 k1
      have whole' : up ≤ ((k:ℤ)+1)*1073741824 := by omega
      have cast : (up:ℝ) ≤ ((k:ℝ)+1)*1073741824 := by exact_mod_cast whole'
      rw [min_eq_right ((div_le_iff₀ (by norm_num)).mpr cast)]
      ring
    rw [first, last, Finset.sum_add_distrib, ← Finset.mul_sum, (Lines.tele good hn r0 (r1.trans top)).1, (Lines.tele good hn r0 (r1.trans top)).2,
      (Lines.tele good hn r1 top).1]
  have lower : ∑ k ∈ Finset.Ico a b, (L.mass n k : ℝ) * Min.min (-(k:ℝ)) (-((dn:ℝ)/1073741824)) =
      -((dn:ℝ)/1073741824*((L.at0 n q : ℝ) - L.at0 n a)) - ((L.at1 n b : ℝ) - L.at1 n q) := by
    rw [← Finset.sum_Ico_consecutive _ q0 q1]
    have first : ∑ k ∈ Finset.Ico a q, (L.mass n k : ℝ) * Min.min (-(k:ℝ)) (-((dn:ℝ)/1073741824)) =
        ∑ k ∈ Finset.Ico a q, (-((dn:ℝ)/1073741824)) * (L.mass n k : ℝ) := by
      refine Finset.sum_congr rfl fun k mem => ?_
      obtain ⟨k0, k1⟩ := Finset.mem_Ico.mp mem
      have whole := q2 k k1 k0
      have whole' : (k:ℤ)*1073741824 ≤ dn := by omega
      have cast : (k:ℝ)*1073741824 ≤ dn := by exact_mod_cast whole'
      rw [min_eq_right (neg_le_neg ((le_div_iff₀ (by norm_num)).mpr cast))]
      ring
    have last : ∑ k ∈ Finset.Ico q b, (L.mass n k : ℝ) * Min.min (-(k:ℝ)) (-((dn:ℝ)/1073741824)) =
        ∑ k ∈ Finset.Ico q b, (-1:ℝ) * ((k:ℝ) * (L.mass n k : ℝ)) := by
      refine Finset.sum_congr rfl fun k mem => ?_
      obtain ⟨k0, k1⟩ := Finset.mem_Ico.mp mem
      have whole := q3 k k0 k1
      have whole' : dn ≤ (k:ℤ)*1073741824 := by omega
      have cast : (dn:ℝ) ≤ (k:ℝ)*1073741824 := by exact_mod_cast whole'
      rw [min_eq_left (neg_le_neg ((div_le_iff₀ (by norm_num)).mpr cast))]
      ring
    rw [first, last, ← Finset.mul_sum, ← Finset.mul_sum, (Lines.tele good hn q0 (q1.trans top)).1, (Lines.tele good hn q1 top).2]
    ring
  have split : L.payR n a b ((up:ℝ)/1073741824) (-((dn:ℝ)/1073741824)) =
      ∑ k ∈ Finset.Ico a b, (L.mass n k : ℝ) * Min.min ((k:ℝ)+1) ((up:ℝ)/1073741824) +
      ∑ k ∈ Finset.Ico a b, (L.mass n k : ℝ) * Min.min (-(k:ℝ)) (-((dn:ℝ)/1073741824)) := by
    unfold Lines.payR
    rw [← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun k _ => mul_add _ _ _
  rw [split, upper, lower]
  push_cast
  ring

theorem Lines.payR_mono (L : Lines) (n a b : ℕ) {up up' nd nd' : ℝ} (one : up ≤ up') (two : nd ≤ nd') : L.payR n a b up nd ≤ L.payR n a b up' nd' :=
  Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left (add_le_add (min_le_min le_rfl one) (min_le_min le_rfl two)) (Nat.cast_nonneg _)

theorem Lines.payR_tri (L : Lines) (n p q : ℕ) {a b : ℝ} {U N : ℝ → ℝ → ℝ → ℝ} (hU : Tri a b U) (hN : Tri a b N) :
    Tri a b (fun s x y => L.payR n p q (U s x y) (N s x y)) := by
  unfold Lines.payR
  exact Tri.sum (Finset.Ico p q) fun k _ => Tri.mul (Nat.cast_nonneg _) (((Tri.const _).min hU).add ((Tri.const _).min hN))

/-! ### The board -/

def Board.pitch (b : Board) : Pitch := ⟨b.P, b.w, b.B, b.one, b.V.mass, b.H.mass⟩

noncomputable def Board.total (b : Board) (t : Turn) (A D : Axis) (I J : Finset ℕ) (f g : ℕ → Pick) (s x y : ℝ) : ℝ :=
  ∑ n ∈ I, b.V.payR n (f n).a (f n).b (D.coord b.half s y + A.reach b.half t n 1 s x) (A.reach b.half t n (-1) s x + -D.coord b.half s y) +
  ∑ n ∈ J, b.H.payR n (g n).a (g n).b (A.coord b.half s x + D.reach b.half t n (-1) s y) (D.reach b.half t n 1 s y + -A.coord b.half s x)

theorem Board.total_tri (b : Board) (t : Turn) (A D : Axis) (I J : Finset ℕ) (f g : ℕ → Pick) {p q : ℝ} (order : p ≤ q)
    (one : A.kind = .plain → 0 < p) (two : D.kind = .plain → 0 < p) : Tri p q (b.total t A D I J f g) :=
  (Tri.sum I fun n _ => b.V.payR_tri n (f n).a (f n).b ((D.coord_bi b.half).inY.add (A.reach_bi b.half t n 1 order one).inX)
    ((A.reach_bi b.half t n (-1) order one).inX.add (D.neg_coord_bi b.half).inY)).add
  (Tri.sum J fun n _ => b.H.payR_tri n (g n).a (g n).b ((A.coord_bi b.half).inX.add (D.reach_bi b.half t n (-1) order two).inY)
    ((D.reach_bi b.half t n 1 order two).inY.add (A.neg_coord_bi b.half).inX))

/-- The chosen lines as a finite set. -/
def spanSet (s : ℕ × ℕ) : Finset ℕ := (List.range' s.1 s.2).toFinset

theorem lineSum_eq (L : Lines) (F G : Pick → ℤ) (p : List Pick) : lineSum L F G p = (p.map fun q => L.payZ q.n q.a q.b (F q) (G q)).sum := by
  induction p with
  | nil => rfl
  | cons q p ih => rw [lineSum, ih, List.map_cons, List.sum_cons]

/-- The reaches that a pick carries are those of its line. -/
theorem pickOf_spec (L : Lines) (h : ℤ) (t : Turn) (A : Axis) (v0 v1 z side : ℤ) (n : ℕ) :
    (pickOf L h t A v0 v1 z side n).n = n ∧
    ((pickOf L h t A v0 v1 z side n).u00 = A.reachZ h t t.m0 t.m1 n side v0 ∧ (pickOf L h t A v0 v1 z side n).u01 = A.reachZ h t t.m0 t.m1 n side v1 ∧
      (pickOf L h t A v0 v1 z side n).u10 = A.reachZ h t t.m1 t.m0 n side v0 ∧ (pickOf L h t A v0 v1 z side n).u11 = A.reachZ h t t.m1 t.m0 n side v1) ∧
    ((pickOf L h t A v0 v1 z side n).d00 = A.reachZ h t t.m0 t.m1 n (-side) v0 ∧ (pickOf L h t A v0 v1 z side n).d01 = A.reachZ h t t.m0 t.m1 n (-side) v1 ∧
      (pickOf L h t A v0 v1 z side n).d10 = A.reachZ h t t.m1 t.m0 n (-side) v0 ∧ (pickOf L h t A v0 v1 z side n).d11 = A.reachZ h t t.m1 t.m0 n (-side) v1) := by
  unfold pickOf
  dsimp only
  split_ifs <;> exact ⟨rfl, ⟨rfl, rfl, rfl, rfl⟩, rfl, rfl, rfl, rfl⟩

theorem lineSum_le {L : Lines} (good : L.good = true) {A : Axis} {h : ℤ} {s : ℕ × ℕ} {c : ℕ → Pick} (name : ∀ n, (c n).n = n) (ok : picksOk L A h (picksOf s c) = true)
    {F G : Pick → ℤ} {U N : ℕ → ℝ} (up : ∀ n, ((F (c n) : ℤ):ℝ) ≤ 1073741824*U n) (dn : ∀ n, -((G (c n) : ℤ):ℝ) ≤ 1073741824*N n) :
    ((lineSum L F G (picksOf s c) : ℤ):ℝ) ≤ 1073741824 * ∑ n ∈ spanSet s, L.payR n (c n).a (c n).b (U n) (N n) := by
  have nodup : (List.range' s.1 s.2).Nodup := List.nodup_range'
  have same : lineSum L F G (picksOf s c) = ∑ n ∈ spanSet s, L.payZ n (c n).a (c n).b (F (c n)) (G (c n)) := by
    rw [lineSum_eq]
    unfold picksOf spanSet
    rw [List.map_map, List.sum_toFinset _ nodup]
    refine congrArg List.sum (List.map_congr_left fun n _ => ?_)
    change L.payZ (c n).n (c n).a (c n).b (F (c n)) (G (c n)) = _
    rw [name n]
  rw [same, Int.cast_sum, Finset.mul_sum]
  refine Finset.sum_le_sum fun n mem => ?_
  have listed : c n ∈ picksOf s c := List.mem_map.mpr ⟨n, List.mem_toFinset.mp mem, rfl⟩
  have test := List.all_eq_true.mp ok _ listed
  obtain ⟨range, -⟩ := Bool.and_eq_true_iff.mp test
  obtain ⟨one, two, three⟩ := of_decide_eq_true range
  rw [name n] at one
  rw [Lines.payZ_eq good one two three]
  refine mul_le_mul_of_nonneg_left (L.payR_mono n _ _ ?_ ?_) (by norm_num)
  · rw [div_le_iff₀ (by norm_num)]; linarith [up n]
  · rw [← neg_div, div_le_iff₀ (by norm_num)]; linarith [dn n]

/-- What the program finds at one corner is at most what the bounds of the reach pay there. -/
theorem Board.corner_le (b : Board) (goodV : b.V.good = true) (goodH : b.H.good = true) (t : Turn) (A D : Axis) {s r : ℕ × ℕ} {f g : ℕ → Pick}
    (nameV : ∀ n, (f n).n = n) (nameH : ∀ n, (g n).n = n) (okV : picksOk b.V A b.half (picksOf s f) = true) (okH : picksOk b.H D b.half (picksOf r g) = true)
    {m m' : ℤ} (one : A.kind = .plain → 0 < m ∧ 0 < m') (two : D.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) {x y : ℤ} {u d u' d' : Pick → ℤ}
    (hu : ∀ n, u (f n) = A.reachZ b.half t m m' n 1 x) (hd : ∀ n, d (f n) = A.reachZ b.half t m m' n (-1) x)
    (hu' : ∀ n, u' (g n) = D.reachZ b.half t m m' n (-1) y) (hd' : ∀ n, d' (g n) = D.reachZ b.half t m m' n 1 y)
    (enough : (b.one:ℤ)*1073741824 ≤ lineSum b.V (fun q => D.lowZ b.half m y + u q) (fun q => D.highZ b.half m y - d q) (picksOf s f) +
      lineSum b.H (fun q => A.lowZ b.half m x + u' q) (fun q => A.highZ b.half m x - d' q) (picksOf r g)) :
    (b.one:ℝ) ≤ b.total t A D (spanSet s) (spanSet r) f g ((m:ℝ)/268435456) ((x:ℝ)/65536) ((y:ℝ)/65536) := by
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
      rw [hu n]
      push_cast at z ⊢
      linarith)
    (fun n => by
      have z := A.reachZ_le b.half t one sum n (-1) x
      try dsimp only
      rw [hd n]
      push_cast at z ⊢
      linarith)
  have rows := lineSum_le goodH nameH okH (F := fun q => A.lowZ b.half m x + u' q) (G := fun q => A.highZ b.half m x - d' q)
    (U := fun n => A.coord b.half ((m:ℝ)/268435456) ((x:ℝ)/65536) + D.reach b.half t n (-1) ((m:ℝ)/268435456) ((y:ℝ)/65536))
    (N := fun n => D.reach b.half t n 1 ((m:ℝ)/268435456) ((y:ℝ)/65536) + -A.coord b.half ((m:ℝ)/268435456) ((x:ℝ)/65536))
    (fun n => by
      have z := D.reachZ_le b.half t two sum n (-1) y
      try dsimp only
      rw [hu' n]
      push_cast at z ⊢
      linarith)
    (fun n => by
      have z := D.reachZ_le b.half t two sum n 1 y
      try dsimp only
      rw [hd' n]
      push_cast at z ⊢
      linarith)
  have cast : (b.one:ℝ)*1073741824 ≤ ((lineSum b.V (fun q => D.lowZ b.half m y + u q) (fun q => D.highZ b.half m y - d q) (picksOf s f) : ℤ):ℝ) +
      ((lineSum b.H (fun q => A.lowZ b.half m x + u' q) (fun q => A.highZ b.half m x - d' q) (picksOf r g) : ℤ):ℝ) := by exact_mod_cast enough
  unfold Board.total
  linarith

/-- The facts about a unit square of a box that the bound uses. -/
structure Frame (b : Board) (E : ℝ) (A D : Axis) (tile : USq) (σ vx vy : ℝ) : Prop where
  pos : 0 < Real.cos tile.angle
  sin : Real.sin tile.angle = σ * Real.cos tile.angle
  low : 0 ≤ σ
  one : σ ≤ 1
  x : (b.P:ℝ)*tile.x = A.coord b.half σ vx
  y : (b.P:ℝ)*tile.y = D.coord b.half σ vy
  validX : A.Valid b.half E σ vx
  validY : D.Valid b.half E σ vy

theorem root_facts {c s σ : ℝ} (pos : 0 < c) (circle : s^2 + c^2 = 1) (hs : s = σ*c) : (1/c)^2 = 1+σ^2 := by
  have unit : c^2*(1+σ^2) = 1 := by rw [hs] at circle; linarith [circle, show (σ*c)^2 + c^2 = c^2*(1+σ^2) by ring]
  rw [div_pow, one_pow, div_eq_iff (by positivity)]
  linarith

/-- **A box that passes is paid.** -/
theorem Board.bound_sound (b : Board) (shape : b.shape = true) {t : Turn} {A D : Axis} {x0 x1 y0 y1 : ℤ} (ok : b.bound t A D x0 x1 y0 y1 = true)
    {E : ℝ} {tile : USq} {σ vx vy : ℝ} (frame : Frame b E A D tile σ vx vy) (hs : (t.m0:ℝ)/268435456 ≤ σ ∧ σ ≤ (t.m1:ℝ)/268435456)
    (hx : (x0:ℝ)/65536 ≤ vx ∧ vx ≤ (x1:ℝ)/65536) (hy : (y0:ℝ)/65536 ≤ vy ∧ vy ≤ (y1:ℝ)/65536) : 1 ≤ b.pitch.measure tile.closedSet := by
  obtain ⟨size, goods⟩ := Bool.and_eq_true_iff.mp shape
  obtain ⟨goodV, goodH⟩ := Bool.and_eq_true_iff.mp goods
  obtain ⟨even, half1, wide, tall, onePos, cV, tV, cH, tH⟩ := of_decide_eq_true size
  unfold Board.bound at ok
  simp only [Bool.and_eq_true] at ok
  obtain ⟨⟨⟨tok, away⟩, okV, okH⟩, ⟨⟨c000, c001⟩, c010, c011⟩, ⟨c100, c101⟩, c110, c111⟩ := ok
  have away' := of_decide_eq_true away
  obtain ⟨m0, order, m1, _⟩ := of_decide_eq_true tok
  have wayA : A.kind = .plain → 0 < t.m0 := fun k => away' (Or.inl k)
  have wayD : D.kind = .plain → 0 < t.m0 := fun k => away' (Or.inr k)
  have specV := pickOf_spec b.V b.half t A x0 x1 (D.lowZ b.half t.m0 y0 + D.lowZ b.half t.m0 y1 + D.lowZ b.half t.m1 y0 + D.lowZ b.half t.m1 y1) 1
  have specH := pickOf_spec b.H b.half t D y0 y1 (A.lowZ b.half t.m0 x0 + A.lowZ b.half t.m0 x1 + A.lowZ b.half t.m1 x0 + A.lowZ b.half t.m1 x1) (-1)
  generalize pickOf b.V b.half t A x0 x1 (D.lowZ b.half t.m0 y0 + D.lowZ b.half t.m0 y1 + D.lowZ b.half t.m1 y0 + D.lowZ b.half t.m1 y1) 1 = f
    at specV okV c000 c001 c010 c011 c100 c101 c110 c111
  generalize pickOf b.H b.half t D y0 y1 (A.lowZ b.half t.m0 x0 + A.lowZ b.half t.m0 x1 + A.lowZ b.half t.m1 x0 + A.lowZ b.half t.m1 x1) (-1) = g
    at specH okH c000 c001 c010 c011 c100 c101 c110 c111
  generalize A.span b.V b.half x0 x1 = s at okV c000 c001 c010 c011 c100 c101 c110 c111
  generalize D.span b.H b.half y0 y1 = r at okH c000 c001 c010 c011 c100 c101 c110 c111
  have nameV : ∀ n, (f n).n = n := fun n => (specV n).1
  have nameH : ∀ n, (g n).n = n := fun n => (specH n).1
  -- the eight corners
  have order' : (t.m0:ℝ)/268435456 ≤ (t.m1:ℝ)/268435456 := div_le_div_of_nonneg_right (by exact_mod_cast order) (by norm_num)
  have low1 : A.kind = .plain → 0 < t.m0 ∧ 0 < t.m1 := fun k => ⟨wayA k, m1⟩
  have low2 : D.kind = .plain → 0 < t.m0 ∧ 0 < t.m1 := fun k => ⟨wayD k, m1⟩
  have top1 : A.kind = .plain → 0 < t.m1 ∧ 0 < t.m0 := fun k => ⟨m1, wayA k⟩
  have top2 : D.kind = .plain → 0 < t.m1 ∧ 0 < t.m0 := fun k => ⟨m1, wayD k⟩
  have scale : (0:ℝ) < 268435456 := by norm_num
  have tri := b.total_tri t A D (spanSet s) (spanSet r) f g order' (fun k => div_pos (by exact_mod_cast wayA k) scale) (fun k => div_pos (by exact_mod_cast wayD k) scale)
  have main : (b.one:ℝ) ≤ b.total t A D (spanSet s) (spanSet r) f g σ vx vy := by
    refine tri.least hs hx hy ?_
    rintro s' (rfl | rfl) x' (rfl | rfl) y' (rfl | rfl)
    · exact b.corner_le goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.1) (fun n => (specV n).2.2.1)
        (fun n => (specH n).2.1.1) (fun n => (specH n).2.2.1) (of_decide_eq_true c000)
    · exact b.corner_le goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.1) (fun n => (specV n).2.2.1)
        (fun n => (specH n).2.1.2.1) (fun n => (specH n).2.2.2.1) (of_decide_eq_true c001)
    · exact b.corner_le goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.2.1) (fun n => (specV n).2.2.2.1)
        (fun n => (specH n).2.1.1) (fun n => (specH n).2.2.1) (of_decide_eq_true c010)
    · exact b.corner_le goodV goodH t A D nameV nameH okV okH low1 low2 rfl (fun n => (specV n).2.1.2.1) (fun n => (specV n).2.2.2.1)
        (fun n => (specH n).2.1.2.1) (fun n => (specH n).2.2.2.1) (of_decide_eq_true c011)
    · exact b.corner_le goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.1) (fun n => (specV n).2.2.2.2.1)
        (fun n => (specH n).2.1.2.2.1) (fun n => (specH n).2.2.2.2.1) (of_decide_eq_true c100)
    · exact b.corner_le goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.1) (fun n => (specV n).2.2.2.2.1)
        (fun n => (specH n).2.1.2.2.2) (fun n => (specH n).2.2.2.2.2) (of_decide_eq_true c101)
    · exact b.corner_le goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.2) (fun n => (specV n).2.2.2.2.2)
        (fun n => (specH n).2.1.2.2.1) (fun n => (specH n).2.2.2.2.1) (of_decide_eq_true c110)
    · exact b.corner_le goodV goodH t A D nameV nameH okV okH top1 top2 (add_comm _ _) (fun n => (specV n).2.1.2.2.2) (fun n => (specV n).2.2.2.2.2)
        (fun n => (specH n).2.1.2.2.2) (fun n => (specH n).2.2.2.2.2) (of_decide_eq_true c111)
  -- the geometry
  have hP : 0 < b.P := by omega
  have hP' : (0:ℝ) < b.P := by exact_mod_cast hP
  have half : 2*((b.half : ℤ):ℝ) = b.P := by
    have cast : ((2*(b.P/2) : ℕ):ℝ) = ((b.P : ℕ):ℝ) := by rw [← even]
    unfold Board.half
    push_cast at cast ⊢
    exact cast
  have hh : 0 ≤ b.half := by unfold Board.half; positivity
  have hκ : 0 < 1/Real.cos tile.angle := div_pos one_pos frame.pos
  have hc : 1/Real.cos tile.angle * Real.cos tile.angle = 1 := div_mul_cancel₀ 1 frame.pos.ne'
  have sq := root_facts frame.pos (Real.sin_sq_add_cos_sq tile.angle) frame.sin
  obtain ⟨tan, root⟩ := Turn.sound tok hκ.le sq frame.low hs.2
  have seen {L : Lines} {A : Axis} {s : ℕ × ℕ} {f : ℕ → Pick} (name : ∀ n, (f n).n = n) (ok : picksOk L A b.half (picksOf s f) = true) {n : ℕ} (mem : n ∈ spanSet s) :
      n < L.count ∧ (f n).b ≤ L.ticks ∧ A.sees b.half n = true := by
    have listed : f n ∈ picksOf s f := List.mem_map.mpr ⟨n, List.mem_toFinset.mp mem, rfl⟩
    obtain ⟨range, sees⟩ := Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok _ listed)
    rw [name n] at sees
    have few := (of_decide_eq_true range).1
    rw [name n] at few
    exact ⟨few, (of_decide_eq_true range).2.2, sees⟩
  refine Pitch.pays b.pitch hP onePos tile (spanSet s) (spanSet r) (fun n => Finset.Ico (f n).a (f n).b) (fun n => Finset.Ico (g n).a (g n).b)
    (fun n => D.coord b.half σ vy - A.reach b.half t n (-1) σ vx) (fun n => D.coord b.half σ vy + A.reach b.half t n 1 σ vx)
    (fun n => A.coord b.half σ vx - D.reach b.half t n 1 σ vy) (fun n => A.coord b.half σ vx + D.reach b.half t n (-1) σ vy) ?_ ?_ ?_ ?_ ?_ ?_ ?_
  · intro n mem
    have few := (seen nameV okV mem).1
    show n ≤ b.P*b.w
    omega
  · intro n mem
    have few := (seen nameH okH mem).1
    show n ≤ b.P*b.B
    omega
  · intro n mem k hk
    have few := (seen nameV okV mem).2.1
    have less := (Finset.mem_Ico.mp hk).2
    show k ∈ Finset.range (b.P*b.B)
    exact Finset.mem_range.mpr (by omega)
  · intro n mem k hk
    have few := (seen nameH okH mem).2.1
    have less := (Finset.mem_Ico.mp hk).2
    show k ∈ Finset.range (b.P*b.w)
    exact Finset.mem_range.mpr (by omega)
  · intro n mem z low high
    have sees := (seen nameV okV mem).2.2
    have up := A.reach_adm hh t (side := 1) (Or.inl rfl) frame.low frame.one hκ sq tan root frame.validX sees
    have dn := A.reach_adm hh t (side := -1) (Or.inr rfl) frame.low frame.one hκ sq tan root frame.validX sees
    rw [Int.cast_one, one_mul, Int.cast_natCast] at up
    rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub, Int.cast_natCast] at dn
    exact adm_col hP' half frame.low frame.pos hc frame.sin frame.x.symm frame.y.symm up dn low high
  · intro n mem z low high
    have sees := (seen nameH okH mem).2.2
    have left := D.reach_adm hh t (side := 1) (Or.inl rfl) frame.low frame.one hκ sq tan root frame.validY sees
    have right := D.reach_adm hh t (side := -1) (Or.inr rfl) frame.low frame.one hκ sq tan root frame.validY sees
    rw [Int.cast_one, one_mul, Int.cast_natCast] at left
    rw [Int.cast_neg, Int.cast_one, neg_one_mul, neg_sub, Int.cast_natCast] at right
    exact adm_row hP' half frame.low frame.pos hc frame.sin frame.x.symm frame.y.symm right left low high
  · refine main.trans (le_of_eq ?_)
    unfold Board.total Lines.payR
    have turn : ∀ k R Y : ℝ, Min.min (-k) (R + -Y) = -max k (Y - R) := by
      intro k R Y
      rw [show R + -Y = -(Y-R) by ring, min_neg_neg]
    refine congrArg₂ (· + ·) (Finset.sum_congr rfl fun n _ => Finset.sum_congr rfl fun k _ => ?_) (Finset.sum_congr rfl fun n _ => Finset.sum_congr rfl fun k _ => ?_)
    · rw [turn]
      show _ * (_ + -_) = _ * (_ - _)
      rw [sub_eq_add_neg]
      rfl
    · rw [turn]
      show _ * (_ + -_) = _ * (_ - _)
      rw [sub_eq_add_neg]
      rfl

#print axioms Board.bound_sound

end SqPack.O1.Tangent
