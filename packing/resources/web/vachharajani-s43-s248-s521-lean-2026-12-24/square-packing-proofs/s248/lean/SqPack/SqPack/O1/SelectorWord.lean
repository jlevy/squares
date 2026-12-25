import SqPack.O1.SelectorTwoFast
import SqPack.O1.SelectorWordReach

/-!
# The test of a box in machine words is sound

Third part.  `Shelf3.boundW_sound`: **if the test `Shelf3.boundW` (`SelectorWordCore`) of a box answers `true`, the table pays every closed unit square of the box.**  The windows and the reaches of the word program are fair
picks in the sense of `Shelf3.fair_sound` (`SelectorFair`): the reaches are at most the exact ones (`reachL_lo`, `reachW_lo`), a line or a row that is left out has an empty window, and the sums in words are the true sums,
because the mass of all windows is below `2^35`.

Nothing is assumed.  Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-! ### Which lines and rows are met -/

theorem tick_low {a b : ℤ} (h : -((-a)/67108864) ≤ b) : a ≤ b*67108864 := by omega

theorem tick_high {a b : ℤ} (h : b ≤ a/67108864) : b*67108864 ≤ a := by omega

/-- The lines that are looked at lie near the centre. -/
theorem lines_near (A : Axis) {h m1 v0 v1 s0 s1 n : ℤ} (ends : A.near2 v0 v1 = true) (low : (A.heights h m1 v0 v1 s0 s1).2.1 ≤ n) (high : n ≤ (A.heights h m1 v0 v1 s0 s1).2.2) :
    (A.sees h n = true) ∧ A.near3 h n v0 ∧ A.near3 h n v1 := by
  unfold Axis.near2 at ends
  obtain ⟨base, ends⟩ := Bool.and_eq_true_iff.mp ends
  have base := of_decide_eq_true base
  unfold Axis.near3 Axis.sees
  unfold Axis.heights at low high
  cases kind : A.kind <;> rw [kind] at ends low high <;> dsimp only at ends low high ⊢
  · obtain ⟨⟨a0, a1⟩, b0, b1⟩ := of_decide_eq_true ends
    have one := tick_low low
    have two := tick_high high
    exact ⟨rfl, ⟨base, ⟨a0, a1⟩, by omega, by omega⟩, ⟨base, ⟨b0, b1⟩, by omega, by omega⟩⟩
  · obtain ⟨⟨a0, a1⟩, b0, b1⟩ := of_decide_eq_true ends
    exact ⟨decide_eq_true ⟨low, high⟩, ⟨base, ⟨a0, a1⟩, low, high⟩, ⟨base, ⟨b0, b1⟩, low, high⟩⟩
  · obtain ⟨⟨a0, a1⟩, b0, b1⟩ := of_decide_eq_true ends
    exact ⟨decide_eq_true ⟨low, high⟩, ⟨base, ⟨a0, a1⟩, by omega, high⟩, ⟨base, ⟨b0, b1⟩, by omega, high⟩⟩

/-- The rows that are used are known to the kind and met at all four corners. -/
theorem rows_near (A : Axis) {h m1 v0 v1 s0 s1 n : ℤ} (hh : 1 ≤ h) (ends : A.near2 v0 v1 = true) (small0 : s0/16 ≤ 8589934592) (small1 : s1/16 ≤ 8589934592) (low : (A.heights h m1 v0 v1 s0 s1).1.1 ≤ n)
    (high : n ≤ (A.heights h m1 v0 v1 s0 s1).1.2) : (A.sees h n = true) ∧ (A.near3 h n v0 ∧ A.near3 h n v1) ∧
      ((A.metF h m1 n 1 v0 s0 = true ∧ A.metF h m1 n 1 v1 s0 = true) ∧ (A.metF h m1 n 1 v0 s1 = true ∧ A.metF h m1 n 1 v1 s1 = true)) := by
  unfold Axis.near2 at ends
  obtain ⟨base, ends⟩ := Bool.and_eq_true_iff.mp ends
  have base := of_decide_eq_true base
  unfold Axis.near3 Axis.sees Axis.metF
  unfold Axis.heights at low high
  cases kind : A.kind <;> rw [kind] at ends low high <;> dsimp only at ends low high ⊢
  · obtain ⟨⟨a0, a1⟩, b0, b1⟩ := of_decide_eq_true ends
    have one := tick_low low
    have two := tick_high high
    have t0 : 16*(s0/16) ≤ s0 := by omega
    have t1 : 16*(s1/16) ≤ s1 := by omega
    refine ⟨rfl, ⟨⟨base, ⟨a0, a1⟩, by omega, by omega⟩, ⟨base, ⟨b0, b1⟩, by omega, by omega⟩⟩, ⟨decide_eq_true ?_, decide_eq_true ?_⟩, decide_eq_true ?_, decide_eq_true ?_⟩ <;> omega
  · obtain ⟨⟨a0, a1⟩, b0, b1⟩ := of_decide_eq_true ends
    have low' : A.base ≤ n := by split_ifs at low <;> omega
    have high' : n ≤ A.base+2*h := by split_ifs at high <;> omega
    have first : n = A.base → v0 ≤ gapZ h m1 ∧ v1 ≤ gapZ h m1 := by
      intro e
      by_contra k
      rw [if_neg k] at low
      omega
    have last : n = A.base+2*h → -v0 ≤ gapZ h m1 ∧ -v1 ≤ gapZ h m1 := by
      intro e
      by_contra k
      rw [if_neg k] at high
      omega
    refine ⟨decide_eq_true ⟨low', high'⟩, ⟨⟨base, ⟨a0, a1⟩, low', high'⟩, ⟨base, ⟨b0, b1⟩, low', high'⟩⟩, ⟨decide_eq_true ?_, decide_eq_true ?_⟩, decide_eq_true ?_, decide_eq_true ?_⟩ <;>
      refine ⟨fun e => ?_, fun e => ?_⟩
    all_goals first
      | (have := last (by omega); omega)
      | (have := first (by omega); omega)
  · obtain ⟨⟨a0, a1⟩, b0, b1⟩ := of_decide_eq_true ends
    exact ⟨decide_eq_true ⟨low, high⟩, ⟨⟨base, ⟨a0, a1⟩, by omega, high⟩, ⟨base, ⟨b0, b1⟩, by omega, high⟩⟩, ⟨rfl, rfl⟩, rfl, rfl⟩

/-! ### The table of words -/

/-- What the tests of `Shelf3.rowW` give. -/
theorem Shelf3.rowW_fair (T : Shelf3) {low col : Bool} {i : ℕ} (hr : 2 ≤ T.ray ∧ T.ray ≤ 64) (hM : T.S.M ≤ 17179869184) (good : (T.rowW low col i).good = true) :
    ((i < T.S.R.count ∧ 0 ≤ T.S.height i ∧ T.S.height i ≤ 1023) ∧ (-T.S.M ≤ (T.bend i).e ∧ (T.bend i).e ≤ T.S.M) ∧ (-T.S.M ≤ (T.bend i).high T.ray ∧ (T.bend i).high T.ray ≤ T.S.M) ∧
      (-T.S.M ≤ (T.dneb i).e ∧ (T.dneb i).e ≤ T.S.M) ∧ (-T.S.M ≤ (T.dneb i).high T.ray ∧ (T.dneb i).high T.ray ≤ T.S.M)) ∧
    (T.rowW low col i).Fair (T.S.height i) T.ray low (if col then T.dneb i else T.bend i) (if col then T.bend i else T.dneb i) := by
  unfold Shelf3.rowW at good
  dsimp only at good
  obtain ⟨one, two⟩ := Bool.and_eq_true_iff.mp good
  have one := of_decide_eq_true one
  have two := of_decide_eq_true two
  refine ⟨one, ?_⟩
  obtain ⟨⟨_, n0, n1⟩, b1, b2, d1, d2⟩ := one
  unfold Shelf3.rowW
  have xM : (-T.S.M ≤ (if col then T.dneb i else T.bend i).e ∧ (if col then T.dneb i else T.bend i).e ≤ T.S.M) ∧ (-T.S.M ≤ (if col then T.dneb i else T.bend i).high T.ray ∧ (if col then T.dneb i else T.bend i).high T.ray ≤ T.S.M) := by
    cases col
    · exact ⟨b1, b2⟩
    · exact ⟨d1, d2⟩
  have yM : (-T.S.M ≤ (if col then T.bend i else T.dneb i).e ∧ (if col then T.bend i else T.dneb i).e ≤ T.S.M) ∧ (-T.S.M ≤ (if col then T.bend i else T.dneb i).high T.ray ∧ (if col then T.bend i else T.dneb i).high T.ray ≤ T.S.M) := by
    cases col
    · exact ⟨d1, d2⟩
    · exact ⟨b1, b2⟩
  generalize (if col then T.dneb i else T.bend i) = x at two xM ⊢
  generalize (if col then T.bend i else T.dneb i) = y at two yM ⊢
  obtain ⟨⟨xe, xf, xq⟩, ⟨ye, yf, yq⟩, fx, qy, farx, fary⟩ := two
  obtain ⟨ex, hx⟩ := xM
  obtain ⟨ey, hy⟩ := yM
  generalize T.S.height i = n at n0 n1 ⊢
  have k2 : (2:ℤ) ≤ (T.ray:ℤ) := by exact_mod_cast hr.1
  have k64 : (T.ray:ℤ) ≤ 64 := by exact_mod_cast hr.2
  generalize (T.ray:ℤ) = k at k2 k64 hx hy farx fary ⊢
  have dxe := Int.dvd_of_emod_eq_zero xe
  have dxf := Int.dvd_of_emod_eq_zero xf
  have dxq := Int.dvd_of_emod_eq_zero xq
  have dye := Int.dvd_of_emod_eq_zero ye
  have dyf := Int.dvd_of_emod_eq_zero yf
  have dyq := Int.dvd_of_emod_eq_zero yq
  have dn : (16:ℤ) ∣ n*1073741824 := Dvd.dvd.mul_left (by norm_num) n
  have far {b : Bend} (e : (16:ℤ) ∣ b.e) (f : (16:ℤ) ∣ b.f) : (16:ℤ) ∣ b.far k := dvd_add e (Dvd.dvd.mul_left f _)
  have hig {b : Bend} (e : (16:ℤ) ∣ b.e) (q : (16:ℤ) ∣ b.q) : (16:ℤ) ∣ b.high k := dvd_add e (Dvd.dvd.mul_left q _)
  have kn0 : 0 ≤ k*(n*1073741824) := mul_nonneg (by omega) (by omega)
  have kn1 : k*(n*1073741824) ≤ 64*(1023*1073741824) := mul_le_mul k64 (by omega) (by omega) (by norm_num)
  have f1 : (-34359738368 ≤ x.F1 low k ∧ x.F1 low k ≤ 34359738368) ∧ (16:ℤ) ∣ x.F1 low k := by
    unfold Bend.F1
    split_ifs
    · exact ⟨by omega, far dxe dxf⟩
    · exact ⟨by omega, dvd_sub dxe dxf⟩
  have f0 : (-17179869184 ≤ x.F0 low ∧ x.F0 low ≤ 17179869184) ∧ (16:ℤ) ∣ x.F0 low := by
    unfold Bend.F0
    split_ifs
    · exact ⟨by norm_num, dvd_zero _⟩
    · exact ⟨fx, dxf⟩
  have q0 : (-17179869184 ≤ y.Q0 low ∧ y.Q0 low ≤ 17179869184) ∧ (16:ℤ) ∣ y.Q0 low := by
    unfold Bend.Q0
    split_ifs
    · exact ⟨by norm_num, dvd_zero _⟩
    · exact ⟨qy, dyq⟩
  have q1 : (-34359738368 ≤ y.Q1 low k ∧ y.Q1 low k ≤ 34359738368) ∧ (16:ℤ) ∣ y.Q1 low k := by
    unfold Bend.Q1
    split_ifs
    · exact ⟨by omega, hig dye dyq⟩
    · exact ⟨by omega, dvd_sub dye dyq⟩
  exact ⟨⟨⟨rfl, by omega, n1⟩, n0, Ex.of (dvd_add dn f1.2) (by omega) (by omega), Ex.of f0.2 (by omega) (by omega), Ex.of (dvd_add dn q0.2) (by omega) (by omega), Ex.of q1.2 (by omega) (by omega), f1.1, by omega⟩,
    Ex.of (dvd_add dn dxe) (by omega) (by omega), Ex.of (dvd_add dn dye) (by omega) (by omega), Ex.of (dvd_add dn (far dxe dxf)) (by omega) (by omega), Ex.of (dvd_add dn (far dye dyf)) (by omega) (by omega),
    Ex.of (dvd_add (Dvd.dvd.mul_left dn k) (hig dxe dxq)) (by omega) (by omega), Ex.of (dvd_add (Dvd.dvd.mul_left dn k) (hig dye dyq)) (by omega) (by omega), rfl⟩

/-! ### Sums over lines and rows -/

/-- The reaches of a pick upwards and downwards, as functions of the ends (turn, coordinate). -/
def Pick.up (q : Pick) : Bool → Bool → ℤ := pair4 q.u00 q.u01 q.u10 q.u11

def Pick.dn (q : Pick) : Bool → Bool → ℤ := pair4 q.d00 q.d01 q.d10 q.d11

theorem FamW.lines_sum {F : FamW} {L : Lines} {P : ℕ → Bool → Bool → Bool → ℤ} {M : ℕ → ℕ} : ∀ (j n : ℕ), (∀ x, n ≤ x → x < n+j → ∀ c, F.line L x c = c.plus (P x) (M x)) →
    ∀ c, F.lines L j n c = c.plus (fun a b d => ((List.range' n j).map fun x => P x a b d).sum) ((List.range' n j).map M).sum
  | 0, n, _, c => by simp only [FamW.lines, List.range'_zero, List.map_nil, List.sum_nil]; exact c.plus_zero.symm
  | j+1, n, one, c => by
    rw [FamW.lines, one n le_rfl (by omega) c, FamW.lines_sum j (n+1) (fun x h0 h1 => one x (by omega) (by omega)), Acc.plus_plus]
    simp only [List.range'_succ, List.map_cons, List.sum_cons]

theorem FamW.rows_sum {F : FamW} {L : Lines} {tab : Array RowW} {P : ℕ → Bool → Bool → Bool → ℤ} {M : ℕ → ℕ} (one : ∀ x c, F.row L (tab.getD x default) c = c.plus (P x) (M x)) : ∀ (j n : ℕ) (c : Acc),
    F.rows L tab j n c = c.plus (fun a b d => ((List.range' n j).map fun x => P x a b d).sum) ((List.range' n j).map M).sum
  | 0, n, c => by simp only [FamW.rows, List.range'_zero, List.map_nil, List.sum_nil]; exact c.plus_zero.symm
  | j+1, n, c => by
    rw [FamW.rows, one n c, FamW.rows_sum one j (n+1), Acc.plus_plus]
    simp only [List.range'_succ, List.map_cons, List.sum_cons]

theorem sum_filter_zero {β : Type} [AddCommMonoid β] (l : List ℕ) (test : ℕ → Bool) (f : ℕ → β) (zero : ∀ x, test x = false → f x = 0) : (l.map f).sum = ((l.filter test).map f).sum := by
  induction l with
  | nil => rfl
  | cons x l ih =>
    by_cases t : test x = true
    · rw [List.filter_cons_of_pos t, List.map_cons, List.map_cons, List.sum_cons, List.sum_cons, ih]
    · rw [List.filter_cons_of_neg t, List.map_cons, List.sum_cons, ih, zero x (by simpa using t), zero_add]

theorem sum_abs_le (l : List ℕ) (p : ℕ → ℤ) (M : ℕ → ℕ) (each : ∀ x, |p x| ≤ 201326592*(M x : ℤ)) : |(l.map p).sum| ≤ 201326592*(((l.map M).sum : ℕ) : ℤ) := by
  induction l with
  | nil => simp
  | cons x l ih =>
    simp only [List.map_cons, List.sum_cons]
    push_cast at ih ⊢
    have := abs_add_le (p x) (l.map p).sum
    have := each x
    linarith

/-! ### One direction of a box -/

/-- The turn and the coordinate that a figure of a corner means. -/
def pick2 (a b : ℤ) : Bool → ℤ
  | false => a
  | true => b

/-- What is used about a board and its table of words. -/
structure Shelf3.Sizes (T : Shelf3) : Prop where
  half : 1 ≤ T.S.b.half ∧ T.S.b.half ≤ 32
  ray : 2 ≤ T.ray ∧ T.ray ≤ 64
  M : T.S.M ≤ 17179869184
  few : T.S.b.P*T.S.b.w ≤ 1022

set_option maxHeartbeats 1600000 in
/-- **One direction of a box**: the lines `s`, the rows `I`, fair picks for them, and the payments `P`. -/
theorem famW_sound (T : Shelf3) (sizes : T.Sizes) {L : Lines} (goodL : L.good = true) (countL : L.count ≤ 1023) (ticksL : L.ticks = T.S.b.P*T.S.b.w) (goodR : T.S.R.good = true) (ticksR : T.S.R.ticks = T.S.b.P*T.S.b.w)
    {t : Turn} {c : ℤ} {A D : Axis} {v0 v1 y0 y1 : ℤ} (m0 : 0 ≤ t.m0) (m1 : 0 ≤ t.m1) (order : t.m0 ≤ t.m1) (away : A.kind = .plain → 1048576 ≤ t.m0) (scaled : A.kind ≠ .plain → T.low t = true)
    (ok0 : (turnW T.S.b.half t t.m0 t.m1 (shadeOf T.S.b.half c T.ray (T.low t) t.m0)).ok = true) (ok1 : (turnW T.S.b.half t t.m1 t.m0 (shadeOf T.S.b.half c T.ray (T.low t) t.m1)).ok = true)
    {W : Words} {κ : ℕ} (hks : W.ks = Int64.ofNat κ) (hκ : κ ≤ 6) (hk : (T.ray:ℤ) = 2^κ) (hkw : W.k = Int64.ofNat T.ray) {sw : Int64} {σ : ℤ} (hs : Is 1 sw σ) (sign : σ = 1 ∨ σ = -1) (col : Bool) {tab : Array RowW}
    (htab : tab = ((List.range T.S.R.count).map (T.rowW (T.low t) col)).toArray) {F : FamW}
    (hF : F = famW T.S.b.half t (turnW T.S.b.half t t.m0 t.m1 (shadeOf T.S.b.half c T.ray (T.low t) t.m0)) (turnW T.S.b.half t t.m1 t.m0 (shadeOf T.S.b.half c T.ray (T.low t) t.m1))
      (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1) W (T.S.b.P*T.S.b.w) A v0 v1 D y0 y1 sw) (ok : F.ok = true)
    (s rs : ℕ × ℕ) (inside : s.1+s.2 ≤ L.count) (seen : ∀ n, s.1 ≤ n → n < s.1+s.2 → A.sees T.S.b.half n = true) :
    ∃ (I : List ℕ) (f f' : ℕ → Pick) (P : Bool → Bool → Bool → ℤ) (M : ℕ), I.Nodup ∧ (∀ i ∈ I, T.use t c A v0 v1 i = true) ∧ picksOk L A T.S.b.half (picksOf s f) = true ∧
      (∀ n : ℕ, (f n).n = n ∧ ((f n).u00 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n σ v0 ∧ (f n).u01 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n σ v1 ∧ (f n).u10 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n σ v0 ∧ (f n).u11 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n σ v1) ∧
        ((f n).d00 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n (-σ) v0 ∧ (f n).d01 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n (-σ) v1 ∧ (f n).d10 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n (-σ) v0 ∧ (f n).d11 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n (-σ) v1)) ∧
      (∀ i : ℕ, (f' i).n = i ∧
        ((f' i).u00 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) σ v0 ((if col then T.dneb i else T.bend i).times (-σ)) ((if col then T.bend i else T.dneb i).times (-σ)) ∧
          (f' i).u01 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) σ v1 ((if col then T.dneb i else T.bend i).times (-σ)) ((if col then T.bend i else T.dneb i).times (-σ)) ∧
          (f' i).u10 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) σ v0 ((if col then T.dneb i else T.bend i).times (-σ)) ((if col then T.bend i else T.dneb i).times (-σ)) ∧
          (f' i).u11 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) σ v1 ((if col then T.dneb i else T.bend i).times (-σ)) ((if col then T.bend i else T.dneb i).times (-σ))) ∧
        ((f' i).d00 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-σ) v0 ((if col then T.dneb i else T.bend i).times σ) ((if col then T.bend i else T.dneb i).times σ) ∧
          (f' i).d01 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-σ) v1 ((if col then T.dneb i else T.bend i).times σ) ((if col then T.bend i else T.dneb i).times σ) ∧
          (f' i).d10 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-σ) v0 ((if col then T.dneb i else T.bend i).times σ) ((if col then T.bend i else T.dneb i).times σ) ∧
          (f' i).d11 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-σ) v1 ((if col then T.dneb i else T.bend i).times σ) ((if col then T.bend i else T.dneb i).times σ)) ∧
        (f' i).a ≤ (f' i).b ∧ (f' i).b ≤ T.S.R.ticks) ∧
      (∀ a : Acc, F.rows T.S.R tab rs.2 rs.1 (F.lines L s.2 s.1 a) = a.plus P M) ∧
      ∀ i j k : Bool, |P i j k| ≤ 201326592*(M:ℤ) ∧
        16*P i j k ≤ lineSum L (fun q => D.lowZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) + q.up i j) (fun q => D.highZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) - q.dn i j) (picksOf s f) +
          lineSum T.S.R (fun q => D.lowZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) + q.up i j) (fun q => D.highZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) - q.dn i j) (I.map f') := by
  obtain ⟨h1, h32⟩ := sizes.half
  have τ0 := turnW_fair ok0
  have τ1 := turnW_fair ok1
  have side0 : sideZ T.S.b.half c t.m0/16 ≤ 8589934592 := by
    unfold turnW at ok0
    simp only [Bool.and_eq_true] at ok0
    have z : small ((shadeOf T.S.b.half c T.ray (T.low t) t.m0).side/16) = true := ok0.1.2.1.1.1.2
    exact (of_decide_eq_true z).2
  have side1 : sideZ T.S.b.half c t.m1/16 ≤ 8589934592 := by
    unfold turnW at ok1
    simp only [Bool.and_eq_true] at ok1
    have z : small ((shadeOf T.S.b.half c T.ray (T.low t) t.m1).side/16) = true := ok1.1.2.1.1.1.2
    exact (of_decide_eq_true z).2
  have away1 : A.kind = .plain → 1048576 ≤ t.m1 := fun k => (away k).trans order
  -- the words of the family
  subst hF
  unfold famW at ok
  simp only [Bool.and_eq_true] at ok
  obtain ⟨⟨⟨⟨near, ⟨⟨bl00, bl01⟩, bl10⟩, bl11⟩, ⟨⟨bg00, bg01⟩, bg10⟩, bg11⟩, ⟨⟨bz1, bz2⟩, bz3⟩, bz4⟩, few⟩ := ok
  have bl00 := of_decide_eq_true bl00
  have bl01 := of_decide_eq_true bl01
  have bl10 := of_decide_eq_true bl10
  have bl11 := of_decide_eq_true bl11
  have bg00 := of_decide_eq_true bg00
  have bg01 := of_decide_eq_true bg01
  have bg10 := of_decide_eq_true bg10
  have bg11 := of_decide_eq_true bg11
  have bz1 := of_decide_eq_true bz1
  have bz2 := of_decide_eq_true bz2
  have bz3 := of_decide_eq_true bz3
  have bz4 := of_decide_eq_true bz4
  have few := of_decide_eq_true few
  have wide {x : ℤ} (h : -137438953472 ≤ x ∧ x ≤ 137438953472) : Is 137438953472 (Int64.ofInt x) x := ⟨rfl, h.1, h.2⟩
  have word {x : ℤ} (h : -137438953472 ≤ x ∧ x ≤ 137438953472) : In x := ⟨by omega, by omega⟩
  obtain ⟨Lw, hLw⟩ : ∃ Lw : Bool → Bool → ℤ, Lw = fun i k => D.lowZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k)/16 := ⟨_, rfl⟩
  obtain ⟨Gw, hGw⟩ : ∃ Gw : Bool → Bool → ℤ, Gw = fun i k => -(-D.highZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k)/16) := ⟨_, rfl⟩
  have Lw16 : ∀ i k, 16*Lw i k ≤ D.lowZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) := by intro i k; rw [hLw]; dsimp only; omega
  have Gw16 : ∀ i k, D.highZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) ≤ 16*Gw i k := by intro i k; rw [hGw]; dsimp only; omega
  generalize hF : famW T.S.b.half t (turnW T.S.b.half t t.m0 t.m1 (shadeOf T.S.b.half c T.ray (T.low t) t.m0)) (turnW T.S.b.half t t.m1 t.m0 (shadeOf T.S.b.half c T.ray (T.low t) t.m1))
      (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1) W (T.S.b.P*T.S.b.w) A v0 v1 D y0 y1 sw = F
  have ends : F.Ends (T.S.b.P*T.S.b.w) Lw Gw := by
    rw [← hF, hLw, hGw]
    exact ⟨wide bl00, wide bl01, wide bl10, wide bl11, wide bg00, wide bg01, wide bg10, wide bg11, rfl, rfl, rfl, rfl,
      ((wide bl00).add (wide bl01)).add ((wide bl10).add (wide bl11)), ofNat_word _, few⟩
  have hhalf : Is 32 (Int64.ofInt T.S.b.half) T.S.b.half := ⟨rfl, by omega, h32⟩
  have base := of_decide_eq_true (Bool.and_eq_true_iff.mp near).1
  have hmid : Is 1055 (Int64.ofInt (A.base+T.S.b.half)) (A.base+T.S.b.half) := ⟨rfl, by omega, by omega⟩
  have range : (-134217728 ≤ v0 ∧ v0 ≤ 134217728) ∧ (-134217728 ≤ v1 ∧ v1 ≤ 134217728) := by
    have z := (Bool.and_eq_true_iff.mp near).2
    cases kind : A.kind <;> rw [kind] at z <;> dsimp only at z <;> have z := of_decide_eq_true z <;> omega
  have hv0 : Is 134217728 (Int64.ofInt v0) v0 := ⟨rfl, range.1.1, range.1.2⟩
  have hv1 : Is 134217728 (Int64.ofInt v1) v1 := ⟨rfl, range.2.1, range.2.2⟩
  have hs' : Is 1 (-sw) (-σ) := hs.neg
  have sign' : -σ = 1 ∨ -σ = -1 := by omega
  have kwide : Is 64 W.k (T.ray:ℤ) := ⟨by rw [hkw, ofNat_word], by have := sizes.ray; omega, by have := sizes.ray; omega⟩
  -- one line
  have line : ∀ n : ℕ, ∃ (q : Pick) (P : Bool → Bool → Bool → ℤ) (M : ℕ), q.n = n ∧
      (q.u00 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n σ v0 ∧ q.u01 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n σ v1 ∧ q.u10 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n σ v0 ∧ q.u11 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n σ v1) ∧
      (q.d00 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n (-σ) v0 ∧ q.d01 ≤ A.reachZ T.S.b.half t t.m0 t.m1 n (-σ) v1 ∧ q.d10 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n (-σ) v0 ∧ q.d11 ≤ A.reachZ T.S.b.half t t.m1 t.m0 n (-σ) v1) ∧
      (n < L.count → (q.a ≤ q.b ∧ q.b ≤ L.ticks) ∧ (∀ c, F.line L n c = c.plus P M) ∧
        ∀ i j k, 16*P i j k ≤ L.payZ q.n q.a q.b (D.lowZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) + q.up i j) (D.highZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) - q.dn i j)) ∧
      ∀ i j k, |P i j k| ≤ 201326592*(M:ℤ) := by
    intro n
    by_cases tests : n < L.count ∧ (A.heights T.S.b.half t.m1 v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1)).2.1 ≤ n ∧ (n:ℤ) ≤ (A.heights T.S.b.half t.m1 v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1)).2.2
    · obtain ⟨hn, low, high⟩ := tests
      obtain ⟨_, near0, near1⟩ := lines_near A near low high
      have hz : Is 1023 (Int64.ofNat n) (n:ℤ) := ⟨ofNat_word n, by omega, by omega⟩
      have pn : (0:ℤ) ≤ n := by omega
      obtain ⟨U00, w00, l00⟩ := reachL_lo A τ0 ⟨h1, h32⟩ m1 away hhalf hmid hs sign hv0 near0 hz pn
      obtain ⟨U01, w01, l01⟩ := reachL_lo A τ0 ⟨h1, h32⟩ m1 away hhalf hmid hs sign hv1 near1 hz pn
      obtain ⟨U10, w10, l10⟩ := reachL_lo A τ1 ⟨h1, h32⟩ m0 away1 hhalf hmid hs sign hv0 near0 hz pn
      obtain ⟨U11, w11, l11⟩ := reachL_lo A τ1 ⟨h1, h32⟩ m0 away1 hhalf hmid hs sign hv1 near1 hz pn
      obtain ⟨V00, x00, k00⟩ := reachL_lo A τ0 ⟨h1, h32⟩ m1 away hhalf hmid hs' sign' hv0 near0 hz pn
      obtain ⟨V01, x01, k01⟩ := reachL_lo A τ0 ⟨h1, h32⟩ m1 away hhalf hmid hs' sign' hv1 near1 hz pn
      obtain ⟨V10, x10, k10⟩ := reachL_lo A τ1 ⟨h1, h32⟩ m0 away1 hhalf hmid hs' sign' hv0 near0 hz pn
      obtain ⟨V11, x11, k11⟩ := reachL_lo A τ1 ⟨h1, h32⟩ m0 away1 hhalf hmid hs' sign' hv1 near1 hz pn
      have more : (35184372088832:ℤ) ≤ 70368744177664 := by norm_num
      obtain ⟨a, b, P, M, ab, bt, sum, pays⟩ := Acc.add_spec goodL hn (by rw [ticksL]; exact ends) (U := pair4 U00 U01 U10 U11) (V := pair4 V00 V01 V10 V11) (w00.up more) (w01.up more) (w10.up more) (w11.up more) (x00.up more) (x01.up more) (x10.up more) (x11.up more)
      refine ⟨⟨n, a, b, 16*U00, 16*U01, 16*U10, 16*U11, 16*V00, 16*V01, 16*V10, 16*V11⟩, P, M, rfl, ⟨l00, l01, l10, l11⟩, ⟨k00, k01, k10, k11⟩, fun _ => ⟨⟨ab, bt⟩, fun acc => ?_, fun i j k => ?_⟩, fun i j k => (pays i j k).2⟩
      · rw [← sum acc, ← hF]
        unfold FamW.line famW
        dsimp only
        have t1 := (w_le (word bz3) (hz.inside (by norm_num))).mpr low
        have t2 := (w_le (hz.inside (by norm_num)) (word bz4)).mpr high
        rw [← ofNat_word n] at t1 t2
        rw [if_pos t1, if_pos t2, if_pos hn]
      · rw [← (pays i j k).1]
        refine Lines.payZ_mono goodL hn ab bt ?_ ?_
        · have := Lw16 i k
          cases i <;> cases j <;> simp only [Pick.up, pair4] <;> linarith
        · have := Gw16 i k
          cases i <;> cases j <;> simp only [Pick.dn, pair4] <;> linarith
    · refine ⟨⟨n, 0, 0, _, _, _, _, _, _, _, _⟩, fun _ _ _ => 0, 0, rfl, ⟨le_rfl, le_rfl, le_rfl, le_rfl⟩, ⟨le_rfl, le_rfl, le_rfl, le_rfl⟩, fun hn => ⟨⟨le_rfl, Nat.zero_le _⟩, fun acc => ?_, fun i j k => ?_⟩, fun i j k => by simp⟩
      · rw [Acc.plus_zero, ← hF]
        unfold FamW.line famW
        dsimp only
        have hz : Is 1023 (Int64.ofNat n) (n:ℤ) := ⟨ofNat_word n, by omega, by omega⟩
        by_cases t1 : Int64.ofInt (A.heights T.S.b.half t.m1 v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1)).2.1 ≤ Int64.ofNat n
        · by_cases t2 : Int64.ofNat n ≤ Int64.ofInt (A.heights T.S.b.half t.m1 v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1)).2.2
          · exfalso
            rw [ofNat_word n] at t1 t2
            exact tests ⟨hn, (w_le (word bz3) (hz.inside (by norm_num))).mp t1, (w_le (hz.inside (by norm_num)) (word bz4)).mp t2⟩
          · rw [if_pos t1, if_neg t2]
        · rw [if_neg t1]
      · change (16*0:ℤ) ≤ L.payZ n 0 0 _ _
        rw [L.payZ_none]
        norm_num
  -- one row
  obtain ⟨used, hused⟩ : ∃ used : ℕ → Bool, used = fun i => (T.rowW (T.low t) col i).good && (decide ((A.heights T.S.b.half t.m1 v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1)).1.1 ≤ T.S.height i) &&
      decide (T.S.height i ≤ (A.heights T.S.b.half t.m1 v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1)).1.2)) := ⟨_, rfl⟩
  have entry : ∀ i : ℕ, tab.getD i default = if i < T.S.R.count then T.rowW (T.low t) col i else default := by
    intro i
    rw [htab]
    by_cases hi : i < T.S.R.count <;> simp [hi]
  have row : ∀ i : ℕ, ∃ (q : Pick) (P : Bool → Bool → Bool → ℤ) (M : ℕ), (q.n = i ∧
        (q.u00 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) σ v0 ((if col then T.dneb i else T.bend i).times (-σ)) ((if col then T.bend i else T.dneb i).times (-σ)) ∧
          q.u01 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) σ v1 ((if col then T.dneb i else T.bend i).times (-σ)) ((if col then T.bend i else T.dneb i).times (-σ)) ∧
          q.u10 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) σ v0 ((if col then T.dneb i else T.bend i).times (-σ)) ((if col then T.bend i else T.dneb i).times (-σ)) ∧
          q.u11 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) σ v1 ((if col then T.dneb i else T.bend i).times (-σ)) ((if col then T.bend i else T.dneb i).times (-σ))) ∧
        (q.d00 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-σ) v0 ((if col then T.dneb i else T.bend i).times σ) ((if col then T.bend i else T.dneb i).times σ) ∧
          q.d01 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-σ) v1 ((if col then T.dneb i else T.bend i).times σ) ((if col then T.bend i else T.dneb i).times σ) ∧
          q.d10 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-σ) v0 ((if col then T.dneb i else T.bend i).times σ) ((if col then T.bend i else T.dneb i).times σ) ∧
          q.d11 ≤ A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-σ) v1 ((if col then T.dneb i else T.bend i).times σ) ((if col then T.bend i else T.dneb i).times σ)) ∧
        q.a ≤ q.b ∧ q.b ≤ T.S.R.ticks) ∧
      (∀ c, F.row T.S.R (tab.getD i default) c = c.plus P M) ∧ (∀ i j k, |P i j k| ≤ 201326592*(M:ℤ)) ∧
      (used i = true → T.use t c A v0 v1 i = true ∧
        ∀ i j k, 16*P i j k ≤ T.S.R.payZ q.n q.a q.b (D.lowZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) + q.up i j) (D.highZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) - q.dn i j)) ∧
      (used i = false → P = (fun _ _ _ => 0) ∧ M = 0) := by
    intro i
    by_cases tests : used i = true
    · have tests' := tests
      rw [hused] at tests
      simp only [Bool.and_eq_true] at tests
      obtain ⟨good, low, high⟩ := tests
      have low := of_decide_eq_true low
      have high := of_decide_eq_true high
      obtain ⟨facts, fair⟩ := T.rowW_fair sizes.ray sizes.M good
      obtain ⟨⟨hi, n0, n1⟩, be, bh, de, dh⟩ := facts
      obtain ⟨sees, ⟨near0, near1⟩, ⟨p0, p1⟩, p2, p3⟩ := rows_near A h1 near side0 side1 low high
      have big : T.use t c A v0 v1 i = true := by
        rw [← T.useF_eq]
        unfold Shelf3.useF
        have a1 : decide (i < T.S.R.count ∧ -T.S.M ≤ T.S.shift i ∧ T.S.shift i ≤ T.S.M) = true := decide_eq_true ⟨hi, be⟩
        have a2 := decide_eq_true (And.intro bh (And.intro de dh))
        simp only [p0, p1, p2, p3, sees, a1, a2, Bool.and_self]
      obtain ⟨U00, w00, l00⟩ := reachW_lo A τ0 ⟨h1, h32⟩ m1 away scaled hks hκ hk kwide hhalf hmid hs sign hv0 near0 fair
      obtain ⟨U01, w01, l01⟩ := reachW_lo A τ0 ⟨h1, h32⟩ m1 away scaled hks hκ hk kwide hhalf hmid hs sign hv1 near1 fair
      obtain ⟨U10, w10, l10⟩ := reachW_lo A τ1 ⟨h1, h32⟩ m0 away1 scaled hks hκ hk kwide hhalf hmid hs sign hv0 near0 fair
      obtain ⟨U11, w11, l11⟩ := reachW_lo A τ1 ⟨h1, h32⟩ m0 away1 scaled hks hκ hk kwide hhalf hmid hs sign hv1 near1 fair
      obtain ⟨V00, x00, k00⟩ := reachW_lo A τ0 ⟨h1, h32⟩ m1 away scaled hks hκ hk kwide hhalf hmid hs' sign' hv0 near0 fair
      obtain ⟨V01, x01, k01⟩ := reachW_lo A τ0 ⟨h1, h32⟩ m1 away scaled hks hκ hk kwide hhalf hmid hs' sign' hv1 near1 fair
      obtain ⟨V10, x10, k10⟩ := reachW_lo A τ1 ⟨h1, h32⟩ m0 away1 scaled hks hκ hk kwide hhalf hmid hs' sign' hv0 near0 fair
      obtain ⟨V11, x11, k11⟩ := reachW_lo A τ1 ⟨h1, h32⟩ m0 away1 scaled hks hκ hk kwide hhalf hmid hs' sign' hv1 near1 fair
      rw [neg_neg] at k00 k01 k10 k11
      obtain ⟨a, b, P, M, ab, bt, sum, pays⟩ := Acc.add_spec goodR hi (by rw [ticksR]; exact ends) (U := pair4 U00 U01 U10 U11) (V := pair4 V00 V01 V10 V11) w00 w01 w10 w11 x00 x01 x10 x11
      refine ⟨⟨i, a, b, 16*U00, 16*U01, 16*U10, 16*U11, 16*V00, 16*V01, 16*V10, 16*V11⟩, P, M, ⟨rfl, ⟨l00, l01, l10, l11⟩, ⟨k00, k01, k10, k11⟩, ab, bt⟩, fun acc => ?_, fun i j k => (pays i j k).2, fun _ => ⟨big, fun i j k => ?_⟩, fun no => ?_⟩
      · rw [← sum acc, entry i, if_pos hi, ← hF]
        unfold FamW.row famW
        dsimp only
        have hz := fair.four.hn
        have t1 := (w_le (word bz1) (hz.inside (by norm_num))).mpr low
        have t2 := (w_le (hz.inside (by norm_num)) (word bz2)).mpr high
        rw [← hz.1] at t1 t2
        rw [if_pos t1, if_pos t2, if_pos good]
        rfl
      · rw [← (pays i j k).1]
        refine Lines.payZ_mono goodR hi ab bt ?_ ?_
        · have := Lw16 i k
          cases i <;> cases j <;> simp only [Pick.up, pair4] <;> linarith
        · have := Gw16 i k
          cases i <;> cases j <;> simp only [Pick.dn, pair4] <;> linarith
      · rw [tests'] at no
        exact absurd no (by decide)
    · refine ⟨⟨i, 0, 0, _, _, _, _, _, _, _, _⟩, fun _ _ _ => 0, 0, ⟨rfl, ⟨le_rfl, le_rfl, le_rfl, le_rfl⟩, ⟨le_rfl, le_rfl, le_rfl, le_rfl⟩, le_rfl, Nat.zero_le _⟩, fun acc => ?_, fun i j k => by simp, fun yes => absurd yes tests, fun _ => ⟨rfl, rfl⟩⟩
      rw [Acc.plus_zero, entry i]
      by_cases hi : i < T.S.R.count
      · rw [if_pos hi, ← hF]
        unfold FamW.row famW
        dsimp only
        by_cases t1 : Int64.ofInt (A.heights T.S.b.half t.m1 v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1)).1.1 ≤ (T.rowW (T.low t) col i).n
        · by_cases t2 : (T.rowW (T.low t) col i).n ≤ Int64.ofInt (A.heights T.S.b.half t.m1 v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1)).1.2
          · by_cases t3 : (T.rowW (T.low t) col i).good = true
            · exfalso
              have fair := (T.rowW_fair sizes.ray sizes.M t3).2
              have hz := fair.four.hn
              rw [hz.1] at t1 t2
              have low := (w_le (word bz1) (hz.inside (by norm_num))).mp t1
              have high := (w_le (hz.inside (by norm_num)) (word bz2)).mp t2
              apply tests
              rw [hused]
              simp only [Bool.and_eq_true]
              exact ⟨t3, decide_eq_true low, decide_eq_true high⟩
            · rw [if_pos t1, if_pos t2, if_neg t3]
          · rw [if_pos t1, if_neg t2]
        · rw [if_neg t1]
      · rw [if_neg hi]
        unfold FamW.row
        have bad : (default : RowW).good = false := rfl
        simp only [bad, Bool.false_eq_true, if_false, ite_self]
  choose f P M nameL specU specD payL sizeL using line
  choose f' P' M' specR rowsum sizeR payR zeroR using row
  have lineSum' : ∀ a, F.lines L s.2 s.1 a = a.plus (fun i j k => ((List.range' s.1 s.2).map fun x => P x i j k).sum) ((List.range' s.1 s.2).map M).sum :=
    FamW.lines_sum s.2 s.1 fun x x0 x1 c => (payL x (by omega)).2.1 c
  have rowSum' := FamW.rows_sum (L := T.S.R) (tab := tab) (F := F) rowsum rs.2 rs.1
  refine ⟨(List.range' rs.1 rs.2).filter used, f, f', fun i j k => ((List.range' s.1 s.2).map fun x => P x i j k).sum + ((List.range' rs.1 rs.2).map fun x => P' x i j k).sum,
    ((List.range' s.1 s.2).map M).sum + ((List.range' rs.1 rs.2).map M').sum, (List.nodup_range' 1).filter _, fun i mem => (payR i (List.mem_filter.mp mem).2).1, ?_, fun n => ⟨nameL n, specU n, specD n⟩, specR, fun a => by rw [lineSum', rowSum', Acc.plus_plus], fun i j k => ⟨?_, ?_⟩⟩
  · unfold picksOk picksOf
    rw [List.all_map, List.all_eq_true]
    intro n mem
    obtain ⟨n0, n1⟩ := List.mem_range'_1.mp mem
    have fine := (payL n (by omega)).1
    simp only [Function.comp, nameL n, Bool.and_eq_true]
    exact ⟨decide_eq_true ⟨by omega, fine⟩, seen n n0 n1⟩
  · have one := sum_abs_le (List.range' s.1 s.2) (fun x => P x i j k) M fun x => sizeL x i j k
    have two := sum_abs_le (List.range' rs.1 rs.2) (fun x => P' x i j k) M' fun x => sizeR x i j k
    have three := abs_add_le ((List.range' s.1 s.2).map fun x => P x i j k).sum ((List.range' rs.1 rs.2).map fun x => P' x i j k).sum
    push_cast at one two ⊢
    linarith
  · have one : 16*((List.range' s.1 s.2).map fun x => P x i j k).sum ≤ lineSum L (fun q => D.lowZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) + q.up i j) (fun q => D.highZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) - q.dn i j) (picksOf s f) := by
      rw [lineSum_eq, picksOf, List.map_map, ← List.sum_map_mul_left]
      refine List.sum_le_sum fun x mem => ?_
      obtain ⟨n0, n1⟩ := List.mem_range'_1.mp mem
      exact (payL x (by omega)).2.2 i j k
    have two : 16*((List.range' rs.1 rs.2).map fun x => P' x i j k).sum ≤ lineSum T.S.R (fun q => D.lowZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) + q.up i j) (fun q => D.highZ T.S.b.half (pick2 t.m0 t.m1 i) (pick2 y0 y1 k) - q.dn i j)
        (((List.range' rs.1 rs.2).filter used).map f') := by
      rw [sum_filter_zero (List.range' rs.1 rs.2) used (fun x => P' x i j k) (fun x no => by rw [(zeroR x no).1]), lineSum_eq, List.map_map, ← List.sum_map_mul_left]
      refine List.sum_le_sum fun x mem => ?_
      exact (payR x (List.mem_filter.mp mem).2).2 i j k
    linarith

/-! ### The test of a box -/

/-- What `Shelf3.words` tests. -/
theorem Shelf3.words_good (T : Shelf3) (good : T.words.good = true) : T.Sizes ∧ (T.ray = 2^Nat.log2 T.ray ∧ Nat.log2 T.ray ≤ 6) ∧ T.S.b.one ≤ 34359738368 := by
  obtain ⟨half, ⟨pow, ray⟩, M, few, one⟩ := of_decide_eq_true good
  refine ⟨⟨half, ray, M.2, few⟩, ⟨pow, ?_⟩, one⟩
  by_contra more
  have : 2^7 ≤ 2^Nat.log2 T.ray := Nat.pow_le_pow_right (by norm_num) (by omega)
  omega

/-- The lines that are looked at are known to the kind. -/
theorem Axis.span_seen (A : Axis) (L : Lines) {h v0 v1 : ℤ} (hh : 0 ≤ h) (base : 0 ≤ A.base) (n : ℕ) (low : (A.span L h v0 v1).1 ≤ n) (high : n < (A.span L h v0 v1).1 + (A.span L h v0 v1).2) : A.sees h n = true := by
  unfold Axis.span at low high
  cases kind : A.kind with
  | plain => simp [Axis.sees, kind]
  | near =>
    rw [kind] at low high
    dsimp only at low high
    simp only [Axis.sees, kind]
    exact decide_eq_true ⟨by omega, by omega⟩
  | regular =>
    rw [kind] at low high
    dsimp only at low high
    simp only [Axis.sees, kind]
    exact decide_eq_true ⟨by omega, by omega⟩

set_option maxHeartbeats 1600000 in
/-- **A box that passes the test in machine words is paid.** -/
theorem Shelf3.boundW_sound (T : Shelf3) (shape : T.shape = true) (square : T.S.b.w = T.S.b.B) (good : T.words.good = true) {t : Turn} {c : ℤ} {A D : Axis} {x0 x1 y0 y1 : ℤ} (ok : T.boundW T.words t c A D x0 x1 y0 y1 = true)
    {E : ℝ} {tile : USq} {σ vx vy : ℝ} (frame : Frame4 T.S E A D tile σ vx vy) (hs : (t.m0:ℝ)/268435456 ≤ σ ∧ σ ≤ (t.m1:ℝ)/268435456)
    (hx : (x0:ℝ)/65536 ≤ vx ∧ vx ≤ (x1:ℝ)/65536) (hy : (y0:ℝ)/65536 ≤ vy ∧ vy ≤ (y1:ℝ)/65536) : T.table.Paid tile := by
  obtain ⟨sizes, ⟨pow, log6⟩, one⟩ := T.words_good good
  obtain ⟨shapeS, _⟩ := Bool.and_eq_true_iff.mp shape
  obtain ⟨shapeB, rest⟩ := Bool.and_eq_true_iff.mp shapeS
  obtain ⟨goodR, sizeR⟩ := Bool.and_eq_true_iff.mp rest
  obtain ⟨_, tR, _⟩ := of_decide_eq_true sizeR
  obtain ⟨size, goods⟩ := Bool.and_eq_true_iff.mp shapeB
  obtain ⟨goodV, goodH⟩ := Bool.and_eq_true_iff.mp goods
  obtain ⟨_, _, _, _, _, cV, tV, cH, tH⟩ := of_decide_eq_true size
  rw [← square] at tV cH
  have few := sizes.few
  unfold Shelf3.boundW at ok
  dsimp only at ok
  split at ok
  swap
  · exact absurd ok Bool.false_ne_true
  rename_i tests
  split at ok
  swap
  · exact absurd ok Bool.false_ne_true
  rename_i spans
  simp only [Bool.and_eq_true] at tests
  obtain ⟨⟨⟨⟨tok, cok⟩, away⟩, side_⟩, ⟨ok0, ok1⟩, okV, okH⟩ := tests
  have hc : 0 ≤ c := of_decide_eq_true cok
  have away := of_decide_eq_true away
  obtain ⟨m0, order, m1, _⟩ := of_decide_eq_true tok
  have side_' : T.low t = true ∨ (268435456 ≤ (T.ray : ℤ)*t.m0 ∧ A.kind = .plain ∧ D.kind = .plain) := by
    unfold Shelf3.zone at side_
    rcases Bool.or_eq_true_iff.mp side_ with one | two
    · exact Or.inl one
    · exact Or.inr (of_decide_eq_true two)
  have scaledA : A.kind ≠ .plain → T.low t = true := fun k => side_'.resolve_right fun z => k z.2.1
  have scaledD : D.kind ≠ .plain → T.low t = true := fun k => side_'.resolve_right fun z => k z.2.2
  have hk : (T.ray:ℤ) = 2^Nat.log2 T.ray := by exact_mod_cast pow
  have baseA : 0 ≤ A.base := by
    unfold famW at okV
    simp only [Bool.and_eq_true] at okV
    exact (of_decide_eq_true (Bool.and_eq_true_iff.mp okV.1.1.1.1).1).1
  have baseD : 0 ≤ D.base := by
    unfold famW at okH
    simp only [Bool.and_eq_true] at okH
    exact (of_decide_eq_true (Bool.and_eq_true_iff.mp okH.1.1.1.1).1).1
  have hh : 0 ≤ T.S.b.half := by have := sizes.half; omega
  obtain ⟨I, f, f', P, M, nI, useI, okf, specV, rowV, sumV, payV⟩ := famW_sound T sizes goodV (by omega) tV goodR tR (t := t) (c := c) (A := A) (D := D) (v0 := x0) (v1 := x1) (y0 := y0) (y1 := y1) m0 m1.le order (fun k => away (Or.inl k)) scaledA
    ok0 ok1 (W := T.words) rfl log6 hk rfl (sw := 1) (σ := 1) ⟨rfl, by norm_num, le_rfl⟩ (Or.inl rfl) true (tab := if T.low t then T.words.colLow else T.words.colHigh) (by cases T.low t <;> rfl) rfl okV
    (A.span T.S.b.V T.S.b.half x0 x1) (T.S.span A x0 x1) spans.1 (A.span_seen T.S.b.V hh baseA)
  obtain ⟨J, g, g', Q, N, nJ, useJ, okg, specH, rowH, sumH, payH⟩ := famW_sound T sizes goodH (by omega) tH goodR tR (t := t) (c := c) (A := D) (D := A) (v0 := y0) (v1 := y1) (y0 := x0) (y1 := x1) m0 m1.le order (fun k => away (Or.inr k)) scaledD
    ok0 ok1 (W := T.words) rfl log6 hk rfl (sw := -1) (σ := -1) ⟨rfl, le_rfl, by norm_num⟩ (Or.inr rfl) false (tab := if T.low t then T.words.rowLow else T.words.rowHigh) (by cases T.low t <;> rfl) rfl okH
    (D.span T.S.b.H T.S.b.half y0 y1) (T.S.span D y0 y1) spans.2 (D.span_seen T.S.b.H hh baseD)
  have side0 : (shadeOf T.S.b.half c T.ray (T.low t) t.m0).side = sideZ T.S.b.half c t.m0 := rfl
  have side1 : (shadeOf T.S.b.half c T.ray (T.low t) t.m1).side = sideZ T.S.b.half c t.m1 := rfl
  rw [side0, side1, sumV, sumH] at ok
  unfold Acc.paid at ok
  simp only [Bool.and_eq_true] at ok
  obtain ⟨mass, ⟨⟨p000, p001⟩, p010, p011⟩, ⟨p100, p101⟩, p110, p111⟩ := ok
  have mass := of_decide_eq_true mass
  have mass' : (M:ℤ) + N < 34359738368 := by
    have z : 0 + M + N < 34359738368 := mass
    omega
  have need : Int64.ofNat (T.S.b.one*67108864) = Int64.ofInt ((T.S.b.one:ℤ)*67108864) := by rw [ofNat_word]; push_cast; rfl
  have inNeed : In ((T.S.b.one:ℤ)*67108864) := ⟨by omega, by omega⟩
  -- a corner in whole numbers
  have corner {x : Int64} {i a b : Bool} (word : x = 0 + Int64.ofInt (P i a b) + Int64.ofInt (Q i b a)) (paid : decide (Int64.ofNat (T.S.b.one*67108864) ≤ x) = true) : (T.S.b.one:ℤ)*1073741824 ≤ 16*P i a b + 16*Q i b a := by
    have paid := of_decide_eq_true paid
    have one := abs_le.mp (payV i a b).1
    have two := abs_le.mp (payH i b a).1
    rw [word, need, Int64.zero_add, ← Int64.ofInt_add] at paid
    have := (w_le inNeed ⟨by omega, by omega⟩).mp paid
    linarith
  refine T.fair_sound (g' := g') shape tok hc (fun k => by have := away k; omega) side_ nI nJ useI useJ (s := A.span T.S.b.V T.S.b.half x0 x1) (r := D.span T.S.b.H T.S.b.half y0 y1) okf okg specV ?_ rowV ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ frame hs hx hy
  · intro n
    have z := specH n
    rw [neg_neg] at z
    exact z
  · intro i
    have z := rowH i
    rw [neg_neg] at z
    exact z
  · exact (corner (i := false) (a := false) (b := false) rfl p000).trans (add_le_add (payV false false false).2 (payH false false false).2)
  · exact (corner (i := false) (a := false) (b := true) rfl p010).trans (add_le_add (payV false false true).2 (payH false true false).2)
  · exact (corner (i := false) (a := true) (b := false) rfl p001).trans (add_le_add (payV false true false).2 (payH false false true).2)
  · exact (corner (i := false) (a := true) (b := true) rfl p011).trans (add_le_add (payV false true true).2 (payH false true true).2)
  · exact (corner (i := true) (a := false) (b := false) rfl p100).trans (add_le_add (payV true false false).2 (payH true false false).2)
  · exact (corner (i := true) (a := false) (b := true) rfl p110).trans (add_le_add (payV true false true).2 (payH true true false).2)
  · exact (corner (i := true) (a := true) (b := false) rfl p101).trans (add_le_add (payV true true false).2 (payH true false true).2)
  · exact (corner (i := true) (a := true) (b := true) rfl p111).trans (add_le_add (payV true true true).2 (payH true true true).2)

#print axioms Shelf3.boundW_sound

end SqPack.O1.Tangent
