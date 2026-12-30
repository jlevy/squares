import SqPack.O1.SelectorFair
import SqPack.O1.SelectorWordCore

/-!
# Machine words as whole numbers, and what a window pays in words

First part of the proof that the test of a box in machine words (`SelectorWordCore`) is sound.

* `Is B x z`  : the word `x` is the whole number `z`, and `z` lies between `-B` and `B`;
* `Lo B x e`  : the word `x` is a whole number between `-B` and `B`, sixteen times of which is at most `e` (the words count in `2^-26` ticks, the exact program in `2^-30`);
* `payW_eq`   : the payment of a window in words is the exact payment of the same window for the rounded ends, modulo `2^64`;
* `Lines.pay_bound` : that payment is at most three times the mass of the window, if no end lies more than two ticks inside the window;
* `Acc.add_spec`    : **one more row adds such payments at the eight corners.**

Nothing is assumed.  Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-! ### Words -/

/-- The whole numbers that are machine words. -/
def In (z : ℤ) : Prop := -9223372036854775808 ≤ z ∧ z ≤ 9223372036854775807

theorem w_toInt {a : ℤ} (ha : In a) : (Int64.ofInt a).toInt = a := by
  obtain ⟨h0, h1⟩ := ha
  exact Int64.toInt_ofInt_of_le (by omega) (by omega)

theorem w_le {a b : ℤ} (ha : In a) (hb : In b) : Int64.ofInt a ≤ Int64.ofInt b ↔ a ≤ b := by
  rw [Int64.le_iff_toInt_le, w_toInt ha, w_toInt hb]

theorem w_lt {a b : ℤ} (ha : In a) (hb : In b) : Int64.ofInt a < Int64.ofInt b ↔ a < b := by
  rw [Int64.lt_iff_toInt_lt, w_toInt ha, w_toInt hb]

theorem w_eq {a b : ℤ} (ha : In a) (hb : In b) : Int64.ofInt a = Int64.ofInt b ↔ a = b :=
  ⟨fun h => by rw [← w_toInt ha, h, w_toInt hb], fun h => by rw [h]⟩

theorem w_min {a b : ℤ} (ha : In a) (hb : In b) : min (Int64.ofInt a) (Int64.ofInt b) = Int64.ofInt (min a b) := by
  change (if Int64.ofInt a ≤ Int64.ofInt b then Int64.ofInt a else Int64.ofInt b) = _
  by_cases h : a ≤ b
  · rw [if_pos ((w_le ha hb).mpr h), min_eq_left h]
  · rw [if_neg (fun z => h ((w_le ha hb).mp z)), min_eq_right (by omega)]

theorem w_max {a b : ℤ} (ha : In a) (hb : In b) : max (Int64.ofInt a) (Int64.ofInt b) = Int64.ofInt (max a b) := by
  change (if Int64.ofInt a ≤ Int64.ofInt b then Int64.ofInt b else Int64.ofInt a) = _
  by_cases h : a ≤ b
  · rw [if_pos ((w_le ha hb).mpr h), max_eq_right h]
  · rw [if_neg (fun z => h ((w_le ha hb).mp z)), max_eq_left (by omega)]

theorem shift_word : ∀ s : ℕ, s < 64 → ((Int64.ofNat s).toBitVec.smod 64).toNat = s := by decide +kernel

theorem w_shr {a : ℤ} (ha : In a) {s : ℕ} (hs : s < 64) : Int64.ofInt a >>> Int64.ofNat s = Int64.ofInt (a / 2^s) := by
  have big : (Int64.ofInt a >>> Int64.ofNat s).toInt = a / 2^s := by
    change (BitVec.sshiftRight' (Int64.ofInt a).toBitVec ((Int64.ofNat s).toBitVec.smod 64)).toInt = _
    rw [BitVec.toInt_sshiftRight', shift_word s hs, Int64.toInt_toBitVec, w_toInt ha, Int.shiftRight_eq_div_pow, Nat.cast_pow, Nat.cast_ofNat]
  rw [← big, Int64.ofInt_toInt]

theorem ofNat_word (n : ℕ) : Int64.ofNat n = Int64.ofInt (n:ℤ) := (Int64.ofInt_eq_ofNat).symm

/-- An index in words. -/
theorem index_word {z : ℤ} (h0 : 0 ≤ z) (h1 : z ≤ 9223372036854775807) : (Int64.ofInt z).toUInt64.toNat = z.toNat := by
  change (BitVec.ofInt 64 z).toNat = _
  rw [BitVec.toNat_ofInt]
  omega

/-! ### Words with a size -/

/-- The word `x` is the number `z`, and `z` lies between `-B` and `B`. -/
def Is (B : ℤ) (x : Int64) (z : ℤ) : Prop := x = Int64.ofInt z ∧ -B ≤ z ∧ z ≤ B

/-- The word `x` is a number between `-B` and `B`, sixteen times of which is at most `e`. -/
def Lo (B : ℤ) (x : Int64) (e : ℤ) : Prop := ∃ z : ℤ, Is B x z ∧ 16*z ≤ e

theorem Is.inside {B : ℤ} {x : Int64} {z : ℤ} (h : Is B x z) (small : B ≤ 9223372036854775807) : In z := ⟨by have := h.2.1; omega, by have := h.2.2; omega⟩

theorem Is.up {A B : ℤ} {x : Int64} {z : ℤ} (h : Is A x z) (more : A ≤ B) : Is B x z := ⟨h.1, by have := h.2.1; omega, by have := h.2.2; omega⟩

theorem Is.add {A B : ℤ} {x y : Int64} {a b : ℤ} (h : Is A x a) (k : Is B y b) : Is (A+B) (x+y) (a+b) := by
  obtain ⟨rfl, h0, h1⟩ := h
  obtain ⟨rfl, k0, k1⟩ := k
  exact ⟨(Int64.ofInt_add a b).symm, by omega, by omega⟩

theorem Is.sub {A B : ℤ} {x y : Int64} {a b : ℤ} (h : Is A x a) (k : Is B y b) : Is (A+B) (x-y) (a-b) := by
  obtain ⟨rfl, h0, h1⟩ := h
  obtain ⟨rfl, k0, k1⟩ := k
  exact ⟨(Int64.ofInt_sub a b).symm, by omega, by omega⟩

theorem Is.neg {A : ℤ} {x : Int64} {a : ℤ} (h : Is A x a) : Is A (-x) (-a) := by
  obtain ⟨rfl, h0, h1⟩ := h
  exact ⟨(Int64.ofInt_neg a).symm, by omega, by omega⟩

theorem Is.mul {A B : ℤ} {x y : Int64} {a b : ℤ} (h : Is A x a) (k : Is B y b) : Is (A*B) (x*y) (a*b) := by
  obtain ⟨rfl, h0, h1⟩ := h
  obtain ⟨rfl, k0, k1⟩ := k
  have one : |a| ≤ A := abs_le.mpr ⟨h0, h1⟩
  have two : |b| ≤ B := abs_le.mpr ⟨k0, k1⟩
  have both : |a*b| ≤ A*B := by rw [abs_mul]; exact mul_le_mul one two (abs_nonneg _) ((abs_nonneg _).trans one)
  exact ⟨(Int64.ofInt_mul a b).symm, (abs_le.mp both).1, (abs_le.mp both).2⟩

theorem Is.least {B : ℤ} {x y : Int64} {a b : ℤ} (h : Is B x a) (k : Is B y b) (small : B ≤ 9223372036854775807) : Is B (min x y) (min a b) := by
  have h' := h.inside small
  have k' := k.inside small
  obtain ⟨rfl, h0, h1⟩ := h
  obtain ⟨rfl, k0, k1⟩ := k
  exact ⟨w_min h' k', by omega, by omega⟩

theorem Is.most {B : ℤ} {x y : Int64} {a b : ℤ} (h : Is B x a) (k : Is B y b) (small : B ≤ 9223372036854775807) : Is B (max x y) (max a b) := by
  have h' := h.inside small
  have k' := k.inside small
  obtain ⟨rfl, h0, h1⟩ := h
  obtain ⟨rfl, k0, k1⟩ := k
  exact ⟨w_max h' k', by omega, by omega⟩

/-- A shift to the right is a division; `C` = the new size. -/
theorem Is.shr {A C : ℤ} {x y : Int64} {a : ℤ} {s : ℕ} (h : Is A x a) (small : A ≤ 9223372036854775807) (hy : y = Int64.ofNat s) (hs : s < 64) (size : A ≤ C*2^s) : Is C (x >>> y) (a/2^s) := by
  have h' := h.inside small
  obtain ⟨rfl, h0, h1⟩ := h
  have p : (0:ℤ) < 2^s := by positivity
  refine ⟨by rw [hy, w_shr h' hs], ?_, ?_⟩
  · rw [Int.le_ediv_iff_mul_le p]
    linarith
  · exact Int.ediv_le_of_le_mul p (by linarith)

theorem Is.lo {B : ℤ} {x : Int64} {z e : ℤ} (h : Is B x z) (less : 16*z ≤ e) : Lo B x e := ⟨z, h, less⟩

theorem Lo.up {A B : ℤ} {x : Int64} {e f : ℤ} (h : Lo A x e) (more : A ≤ B) (less : e ≤ f) : Lo B x f := by
  obtain ⟨z, h, k⟩ := h
  exact ⟨z, h.up more, k.trans less⟩

theorem Lo.add {A B : ℤ} {x y : Int64} {e f : ℤ} (h : Lo A x e) (k : Lo B y f) : Lo (A+B) (x+y) (e+f) := by
  obtain ⟨a, h, h'⟩ := h
  obtain ⟨b, k, k'⟩ := k
  exact ⟨a+b, h.add k, by linarith⟩

/-- `x - y`, where `-y` is bounded from below. -/
theorem Lo.sub {A B : ℤ} {x y : Int64} {e f : ℤ} (h : Lo A x e) (k : Lo B (-y) f) : Lo (A+B) (x-y) (e+f) := by
  obtain ⟨a, h, h'⟩ := h
  obtain ⟨b, k, k'⟩ := k
  have y' : Is B y (-b) := by have z := k.neg; rwa [Int64.neg_neg] at z
  have z := h.sub y'
  rw [sub_neg_eq_add] at z
  exact ⟨a+b, z, by linarith⟩

theorem Lo.least {B : ℤ} {x y : Int64} {e f : ℤ} (h : Lo B x e) (k : Lo B y f) (small : B ≤ 9223372036854775807) : Lo B (min x y) (min e f) := by
  obtain ⟨a, h, h'⟩ := h
  obtain ⟨b, k, k'⟩ := k
  exact ⟨_, h.least k small, by omega⟩

/-- A factor that is not negative. -/
theorem Lo.times {A K : ℤ} {x k : Int64} {e c : ℤ} (hk : Is K k c) (pos : 0 ≤ c) (h : Lo A x e) : Lo (K*A) (k*x) (c*e) := by
  obtain ⟨a, h, h'⟩ := h
  exact ⟨c*a, hk.mul h, by have := mul_le_mul_of_nonneg_left h' pos; linarith⟩

/-- `-(k y)`, where `-y` is bounded from below. -/
theorem Lo.times_neg {A K : ℤ} {y k : Int64} {e c : ℤ} (hk : Is K k c) (pos : 0 ≤ c) (h : Lo A (-y) e) : Lo (K*A) (-(k*y)) (c*e) := by
  obtain ⟨a, h, h'⟩ := h
  have y' : Is A y (-a) := by have z := h.neg; rwa [Int64.neg_neg] at z
  have z := (hk.mul y').neg
  rw [show -(c * -a) = c*a by ring] at z
  exact ⟨c*a, z, by have := mul_le_mul_of_nonneg_left h' pos; linarith⟩

theorem sixteen_div {a b p : ℤ} (hp : 0 < p) (h : 16*a ≤ b) : 16*(a/p) ≤ b/p := by
  rw [Int.le_ediv_iff_mul_le hp]
  have := Int.ediv_mul_le a hp.ne'
  linarith

/-- The same after a shift to the right. -/
theorem Lo.shr {A C : ℤ} {x y : Int64} {e : ℤ} {s : ℕ} (h : Lo A x e) (small : A ≤ 9223372036854775807) (hy : y = Int64.ofNat s) (hs : s < 64) (size : A ≤ C*2^s) : Lo C (x >>> y) (e/2^s) := by
  obtain ⟨a, h, h'⟩ := h
  exact ⟨a/2^s, h.shr small hy hs size, sixteen_div (by positivity) h'⟩

/-! ### What a window pays -/

/-- `payZ` grows with the upper end and falls with the lower one. -/
theorem Lines.payZ_mono {L : Lines} (good : L.good = true) {n : ℕ} (hn : n < L.count) {a b : ℕ} (order : a ≤ b) (top : b ≤ L.ticks) {up up' dn dn' : ℤ} (one : up ≤ up') (two : dn' ≤ dn) :
    L.payZ n a b up dn ≤ L.payZ n a b up' dn' := by
  have h1 := Lines.payZ_eq good hn order top up dn
  have h2 := Lines.payZ_eq good hn order top up' dn'
  have c1 : (up:ℝ) ≤ up' := by exact_mod_cast one
  have c2 : (dn':ℝ) ≤ dn := by exact_mod_cast two
  have mono := L.payR_mono n a b (up := (up:ℝ)/1073741824) (up' := (up':ℝ)/1073741824) (nd := -((dn:ℝ)/1073741824)) (nd' := -((dn':ℝ)/1073741824)) (by linarith) (by linarith)
  have : ((L.payZ n a b up dn : ℤ):ℝ) ≤ ((L.payZ n a b up' dn' : ℤ):ℝ) := by rw [h1, h2]; linarith
  exact_mod_cast this

/-- An empty window pays nothing. -/
theorem Lines.payZ_none (L : Lines) (n : ℕ) (up dn : ℤ) : L.payZ n 0 0 up dn = 0 := by
  have r (x : ℤ) : (max ((0:ℕ):ℤ) (min ((0:ℕ):ℤ) x)).toNat = 0 := by omega
  unfold Lines.payZ
  simp only [r]
  ring

/-- No end more than two ticks inside the window: the payment is at most three times the mass. -/
theorem Lines.pay_bound {L : Lines} (good : L.good = true) {n : ℕ} (hn : n < L.count) {a b : ℕ} (order : a ≤ b) (top : b ≤ L.ticks) {up dn : ℤ}
    (hu : ((b:ℤ)-2)*1073741824 ≤ up) (hd : dn ≤ ((a:ℤ)+2)*1073741824) : |L.payZ n a b up dn| ≤ 3221225472*((L.at0 n b : ℤ) - L.at0 n a) := by
  have eq := Lines.payZ_eq good hn order top up dn
  have mass := (Lines.tele good hn order top).1
  have u' : (b:ℝ)-2 ≤ (up:ℝ)/1073741824 := by
    rw [le_div_iff₀ (by norm_num)]
    exact_mod_cast hu
  have d' : -((a:ℝ)+2) ≤ -((dn:ℝ)/1073741824) := by
    have : (dn:ℝ)/1073741824 ≤ (a:ℝ)+2 := by rw [div_le_iff₀ (by norm_num)]; exact_mod_cast hd
    linarith
  have term : |L.payR n a b ((up:ℝ)/1073741824) (-((dn:ℝ)/1073741824))| ≤ 3*((L.at0 n b : ℝ) - L.at0 n a) := by
    unfold Lines.payR
    rw [← mass, Finset.mul_sum]
    refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun k mem => ?_)
    obtain ⟨k0, k1⟩ := Finset.mem_Ico.mp mem
    have c0 : (a:ℝ) ≤ k := by exact_mod_cast k0
    have c1 : (k:ℝ)+1 ≤ b := by exact_mod_cast k1
    have w : (0:ℝ) ≤ (L.mass n k : ℝ) := Nat.cast_nonneg _
    rw [abs_mul, abs_of_nonneg w, mul_comm]
    refine mul_le_mul_of_nonneg_right (abs_le.mpr ⟨?_, ?_⟩) w
    · have p : (k:ℝ)-1 ≤ min ((k:ℝ)+1) ((up:ℝ)/1073741824) := le_min (by linarith) (by linarith)
      have q : -(k:ℝ)-2 ≤ min (-(k:ℝ)) (-((dn:ℝ)/1073741824)) := le_min (by linarith) (by linarith)
      linarith
    · have p := min_le_left ((k:ℝ)+1) ((up:ℝ)/1073741824)
      have q := min_le_left (-(k:ℝ)) (-((dn:ℝ)/1073741824))
      linarith
  have goal : |((L.payZ n a b up dn : ℤ):ℝ)| ≤ 3221225472*((L.at0 n b : ℝ) - L.at0 n a) := by
    rw [eq, abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 1073741824)]
    linarith
  exact_mod_cast goal

theorem clampW_eq {a b x : ℤ} (ha : In a) (hb : In b) (hx : In x) (order : a ≤ b) : clampW (Int64.ofInt a) (Int64.ofInt b) (Int64.ofInt x) = Int64.ofInt (max a (min b x)) := by
  unfold clampW
  by_cases one : x ≤ a
  · rw [if_pos ((w_le hx ha).mpr one)]
    congr 1
    omega
  · rw [if_neg (fun z => one ((w_le hx ha).mp z))]
    by_cases two : b ≤ x
    · rw [if_pos ((w_le hb hx).mpr two)]
      congr 1
      omega
    · rw [if_neg (fun z => two ((w_le hb hx).mp z))]
      congr 1
      omega

theorem readW_eq (s : Array ℕ) (o : ℕ) {z : ℤ} (h0 : 0 ≤ z) (h1 : z ≤ 9223372036854775807) : readW s o (Int64.ofInt z) = Int64.ofInt ((s.getD (o + z.toNat) 0 : ℕ):ℤ) := by
  unfold readW
  rw [index_word h0 h1, ofNat_word]

/-- **The payment of a window in words.** -/
theorem payW_eq (L : Lines) (n : ℕ) {a b : ℕ} (order : a ≤ b) (small : b ≤ 1023) {up dn : ℤ} (hu : -4611686018427387904 ≤ up ∧ up ≤ 4611686018427387904) (hd : -4611686018427387904 ≤ dn ∧ dn ≤ 4611686018427387904) :
    ∃ p : ℤ, payW L.s0 L.s1 (n*(L.ticks+1)) (Int64.ofInt a) (Int64.ofInt b) (Int64.ofInt (L.at0 n a)) (Int64.ofInt (L.at0 n b)) (Int64.ofInt ((L.at1 n a + L.at0 n a + L.at1 n b : ℕ):ℤ)) (Int64.ofInt up) (Int64.ofInt dn) = Int64.ofInt p ∧
      L.payZ n a b (16*up) (16*dn) = 16*p := by
  have ia : In (a:ℤ) := ⟨by omega, by omega⟩
  have ib : In (b:ℤ) := ⟨by omega, by omega⟩
  have iu : In up := ⟨by omega, by omega⟩
  have id' : In (-dn) := ⟨by omega, by omega⟩
  have su : Int64.ofInt up >>> 26 = Int64.ofInt (up/67108864) := w_shr iu (s := 26) (by norm_num)
  have sd : (-Int64.ofInt dn) >>> 26 = Int64.ofInt (-dn/67108864) := by rw [← Int64.ofInt_neg]; exact w_shr id' (s := 26) (by norm_num)
  have cu := clampW_eq ia ib (x := up/67108864) ⟨by omega, by omega⟩ (by exact_mod_cast order)
  have cd := clampW_eq ia ib (x := -(-dn/67108864)) ⟨by omega, by omega⟩ (by exact_mod_cast order)
  have ru : 16*up/1073741824 = up/67108864 := by omega
  have rd : -(16*dn)/1073741824 = -dn/67108864 := by omega
  have r0 : 0 ≤ max (a:ℤ) (min (b:ℤ) (up/67108864)) := by omega
  have r1 : max (a:ℤ) (min (b:ℤ) (up/67108864)) ≤ 9223372036854775807 := by omega
  have q0 : 0 ≤ max (a:ℤ) (min (b:ℤ) (-(-dn/67108864))) := by omega
  have q1 : max (a:ℤ) (min (b:ℤ) (-(-dn/67108864))) ≤ 9223372036854775807 := by omega
  unfold payW Lines.payZ
  dsimp only
  rw [su, sd, ← Int64.ofInt_neg, cu, cd, ru, rd]
  simp only [readW_eq _ _ r0 r1, readW_eq _ _ q0 q1]
  generalize (max (a:ℤ) (min (b:ℤ) (up/67108864))).toNat = r
  generalize (max (a:ℤ) (min (b:ℤ) (-(-dn/67108864)))).toNat = q
  refine ⟨((L.at1 n r : ℤ) + L.at0 n r + L.at1 n q - (L.at1 n a + L.at0 n a + L.at1 n b))*67108864 + up*((L.at0 n b : ℤ) - L.at0 n r) - dn*((L.at0 n q : ℤ) - L.at0 n a), ?_, ?_⟩
  · push_cast
    simp only [Int64.ofInt_add, Int64.ofInt_sub, Int64.ofInt_mul]
    rfl
  · push_cast
    ring

/-! ### One more row -/

/-- The reaches of a pick as a function of the two ends (turn, coordinate). -/
def pair4 {α : Type} (a00 a01 a10 a11 : α) : Bool → Bool → α
  | false, false => a00
  | false, true => a01
  | true, false => a10
  | true, true => a11

/-- The account after the payments `P` and the mass `M`. -/
def Acc.plus (c : Acc) (P : Bool → Bool → Bool → ℤ) (M : ℕ) : Acc :=
  ⟨c.p000 + Int64.ofInt (P false false false), c.p001 + Int64.ofInt (P false false true), c.p010 + Int64.ofInt (P false true false), c.p011 + Int64.ofInt (P false true true),
   c.p100 + Int64.ofInt (P true false false), c.p101 + Int64.ofInt (P true false true), c.p110 + Int64.ofInt (P true true false), c.p111 + Int64.ofInt (P true true true), c.mass + M⟩

theorem Acc.plus_zero (c : Acc) : c.plus (fun _ _ _ => 0) 0 = c := by
  have z : Int64.ofInt 0 = 0 := rfl
  unfold Acc.plus
  simp only [z, Int64.add_zero, Nat.add_zero]

theorem Acc.plus_plus (c : Acc) (P Q : Bool → Bool → Bool → ℤ) (M N : ℕ) : (c.plus P M).plus Q N = c.plus (fun i j k => P i j k + Q i j k) (M+N) := by
  unfold Acc.plus
  simp only [Int64.ofInt_add, Int64.add_assoc, Nat.add_assoc]

/-- The words of a family that `Acc.add` reads: the ends `Lw`, `Gw` of the other coordinate (turn, end), all at most `2^37`. -/
structure FamW.Ends (F : FamW) (ticks : ℕ) (Lw Gw : Bool → Bool → ℤ) : Prop where
  l00 : Is 137438953472 F.l00 (Lw false false)
  l01 : Is 137438953472 F.l01 (Lw false true)
  l10 : Is 137438953472 F.l10 (Lw true false)
  l11 : Is 137438953472 F.l11 (Lw true true)
  g00 : Is 137438953472 F.g00 (Gw false false)
  g01 : Is 137438953472 F.g01 (Gw false true)
  g10 : Is 137438953472 F.g10 (Gw true false)
  g11 : Is 137438953472 F.g11 (Gw true true)
  lm0 : F.lm0 = min F.l00 F.l01
  lm1 : F.lm1 = min F.l10 F.l11
  gm0 : F.gm0 = max F.g00 F.g01
  gm1 : F.gm1 = max F.g10 F.g11
  zt : Is 549755813888 F.zt (Lw false false + Lw false true + (Lw true false + Lw true true))
  wt : F.ticks = Int64.ofInt (ticks:ℤ)
  few : ticks ≤ 1023

/-- The least upper end is below every upper end. -/
theorem low_le (L U : Bool → Bool → ℤ) (i j k : Bool) :
    min (min (L false false) (L false true) + min (U false false) (U false true)) (min (L true false) (L true true) + min (U true false) (U true true)) ≤ L i k + U i j := by
  cases i
  · exact (min_le_left _ _).trans (add_le_add (by cases k; exacts [min_le_left _ _, min_le_right _ _]) (by cases j; exacts [min_le_left _ _, min_le_right _ _]))
  · exact (min_le_right _ _).trans (add_le_add (by cases k; exacts [min_le_left _ _, min_le_right _ _]) (by cases j; exacts [min_le_left _ _, min_le_right _ _]))

/-- The greatest lower end is above every lower end. -/
theorem le_top (G V : Bool → Bool → ℤ) (i j k : Bool) :
    G i k - V i j ≤ max (max (G false false) (G false true) - min (V false false) (V false true)) (max (G true false) (G true true) - min (V true false) (V true true)) := by
  cases i
  · exact (sub_le_sub (by cases k; exacts [le_max_left _ _, le_max_right _ _]) (by cases j; exacts [min_le_left _ _, min_le_right _ _])).trans (le_max_left _ _)
  · exact (sub_le_sub (by cases k; exacts [le_max_left _ _, le_max_right _ _]) (by cases j; exacts [min_le_left _ _, min_le_right _ _])).trans (le_max_right _ _)

/-- The upper end of the window lies at most two ticks above an upper end. -/
theorem up_two {T b Z x : ℤ} (h : Z ≤ x) : (min T (min b (Z/2^26 + 2)) - 2)*67108864 ≤ x := by
  have q := Int.ediv_mul_le Z (show (2^26:ℤ) ≠ 0 by norm_num)
  have m := (min_le_right T (min b (Z/2^26 + 2))).trans (min_le_right b (Z/2^26 + 2))
  have p : (min T (min b (Z/2^26 + 2)) - 2)*67108864 ≤ Z/2^26*67108864 := mul_le_mul_of_nonneg_right (by linarith) (by norm_num)
  rw [show Z/2^26*2^26 = Z/2^26*67108864 by norm_num] at q
  exact p.trans (q.trans h)

/-- The lower end of the window lies at most two ticks below a lower end. -/
theorem dn_two {a Z x : ℤ} (h : x ≤ Z) : x ≤ (max 0 (max a (-(-Z/2^26) - 2)) + 2)*67108864 := by
  have q := Int.ediv_mul_le (-Z) (show (2^26:ℤ) ≠ 0 by norm_num)
  have m := (le_max_right a (-(-Z/2^26) - 2)).trans (le_max_right 0 (max a (-(-Z/2^26) - 2)))
  have p : -(-Z/2^26)*67108864 ≤ (max 0 (max a (-(-Z/2^26) - 2)) + 2)*67108864 := mul_le_mul_of_nonneg_right (by linarith) (by norm_num)
  rw [show -Z/2^26*2^26 = -Z/2^26*67108864 by norm_num] at q
  linarith

set_option maxHeartbeats 1000000 in
/-- **One more row.**  The window is some `a ≤ b`, the payment at the corner `(i, j, k)` that of this window between the ends `Lw i k + U i j` and `Gw i k - V i j`, and it is at most three times the mass of the window. -/
theorem Acc.add_spec {L : Lines} (good : L.good = true) {n : ℕ} (hn : n < L.count) {F : FamW} {Lw Gw : Bool → Bool → ℤ} (ends : F.Ends L.ticks Lw Gw) {u00 u01 u10 u11 d00 d01 d10 d11 : Int64} {U V : Bool → Bool → ℤ}
    (h00 : Is 70368744177664 u00 (U false false)) (h01 : Is 70368744177664 u01 (U false true)) (h10 : Is 70368744177664 u10 (U true false)) (h11 : Is 70368744177664 u11 (U true true))
    (k00 : Is 70368744177664 d00 (V false false)) (k01 : Is 70368744177664 d01 (V false true)) (k10 : Is 70368744177664 d10 (V true false)) (k11 : Is 70368744177664 d11 (V true true)) :
    ∃ (a b : ℕ) (P : Bool → Bool → Bool → ℤ) (M : ℕ), a ≤ b ∧ b ≤ L.ticks ∧ (∀ c : Acc, c.add F L.s0 L.s1 (n*(L.ticks+1)) u00 u01 u10 u11 d00 d01 d10 d11 = c.plus P M) ∧
      ∀ i j k, L.payZ n a b (16*(Lw i k + U i j)) (16*(Gw i k - V i j)) = 16*P i j k ∧ |P i j k| ≤ 201326592*(M:ℤ) := by
  have none : ∃ (a b : ℕ) (P : Bool → Bool → Bool → ℤ) (M : ℕ), a ≤ b ∧ b ≤ L.ticks ∧ (∀ c : Acc, c = c.plus P M) ∧
      ∀ i j k, L.payZ n a b (16*(Lw i k + U i j)) (16*(Gw i k - V i j)) = 16*P i j k ∧ |P i j k| ≤ 201326592*(M:ℤ) :=
    ⟨0, 0, fun _ _ _ => 0, 0, le_rfl, Nat.zero_le _, fun c => c.plus_zero.symm, fun i j k => ⟨by rw [L.payZ_none]; ring, by simp⟩⟩
  have su := (h00.add h01).add (h10.add h11)
  have sd := (k00.add k01).add (k10.add k11)
  have lm0 := ends.l00.least ends.l01 (by norm_num)
  have lm1 := ends.l10.least ends.l11 (by norm_num)
  have gm0 := ends.g00.most ends.g01 (by norm_num)
  have gm1 := ends.g10.most ends.g11 (by norm_num)
  have low := (lm0.add (h00.least h01 (by norm_num))).least (lm1.add (h10.least h11 (by norm_num))) (by norm_num)
  have top := (gm0.sub (k00.least k01 (by norm_num))).most (gm1.sub (k10.least k11 (by norm_num))) (by norm_num)
  rw [← ends.lm0, ← ends.lm1] at low
  rw [← ends.gm0, ← ends.gm1] at top
  have zero : Is 0 (0 : Int64) 0 := ⟨rfl, le_rfl, le_rfl⟩
  have two : Is 2 (2 : Int64) 2 := ⟨rfl, by norm_num, le_rfl⟩
  have a1 := (ends.zt.sub sd).shr (C := 2097152) (y := 28) (s := 28) (by norm_num) rfl (by norm_num) (by norm_num)
  have a2 := ((top.neg.shr (C := 2097152) (y := 26) (s := 26) (by norm_num) rfl (by norm_num) (by norm_num)).neg).sub two
  have ha := (zero.up (by norm_num : (0:ℤ) ≤ 2097152+2)).most ((a1.up (by norm_num : (2097152:ℤ) ≤ 2097152+2)).most a2 (by norm_num)) (by norm_num)
  have b1 := ((ends.zt.add su).neg.shr (C := 2097152) (y := 28) (s := 28) (by norm_num) rfl (by norm_num) (by norm_num)).neg
  have b2 := (low.shr (C := 2097152) (y := 26) (s := 26) (by norm_num) rfl (by norm_num) (by norm_num)).add two
  have few := ends.few
  have tk : Is (2097152+2) F.ticks (L.ticks:ℤ) := ⟨ends.wt, by omega, by omega⟩
  have hb := tk.least ((b1.up (by norm_num : (2097152:ℤ) ≤ 2097152+2)).least b2 (by norm_num)) (by norm_num)
  unfold Acc.add
  dsimp only
  split_ifs with one less
  · have facts : ∃ A B : ℤ, max (0:Int64) (max ((F.zt - (d00 + d01 + (d10 + d11))) >>> (28:Int64)) (-((-(max (F.gm0 - min d00 d01) (F.gm1 - min d10 d11))) >>> (26:Int64)) - (2:Int64))) = Int64.ofInt A ∧
        min F.ticks (min (-((-(F.zt + (u00 + u01 + (u10 + u11)))) >>> (28:Int64))) (((min (F.lm0 + min u00 u01) (F.lm1 + min u10 u11)) >>> (26:Int64)) + (2:Int64))) = Int64.ofInt B ∧ 0 ≤ A ∧ A < B ∧ B ≤ L.ticks ∧
        (∀ i j k, (B-2)*67108864 ≤ Lw i k + U i j) ∧ (∀ i j k, Gw i k - V i j ≤ (A+2)*67108864) :=
      ⟨_, _, ha.1, hb.1, le_max_left _ _, (w_lt (ha.inside (by norm_num)) (hb.inside (by norm_num))).mp (by rw [← ha.1, ← hb.1]; exact less), min_le_left _ _,
        fun i j k => up_two (low_le Lw U i j k), fun i j k => dn_two (le_top Gw V i j k)⟩
    clear ha hb a1 a2 b1 b2 low top lm0 lm1 gm0 gm1 su sd
    obtain ⟨A, B, wa, wb, pA, less'', pB, up2, dn2⟩ := facts
    obtain ⟨a, rfl⟩ := Int.eq_ofNat_of_zero_le pA
    obtain ⟨b, rfl⟩ := Int.eq_ofNat_of_zero_le (show 0 ≤ B by omega)
    have order : a ≤ b := by omega
    have fits : b ≤ L.ticks := by omega
    rw [wa, wb]
    have ra0 := readW_eq L.s0 (n*(L.ticks+1)) (z := (a:ℤ)) (by omega) (by omega)
    have ra1 := readW_eq L.s1 (n*(L.ticks+1)) (z := (a:ℤ)) (by omega) (by omega)
    have rb0 := readW_eq L.s0 (n*(L.ticks+1)) (z := (b:ℤ)) (by omega) (by omega)
    have rb1 := readW_eq L.s1 (n*(L.ticks+1)) (z := (b:ℤ)) (by omega) (by omega)
    have ia := index_word (z := (a:ℤ)) (by omega) (by omega)
    have ib := index_word (z := (b:ℤ)) (by omega) (by omega)
    rw [Int.toNat_natCast] at ra0 ra1 rb0 rb1 ia ib
    have sum : Int64.ofInt ((L.s1.getD (n*(L.ticks+1)+a) 0 : ℕ):ℤ) + Int64.ofInt ((L.s0.getD (n*(L.ticks+1)+a) 0 : ℕ):ℤ) + Int64.ofInt ((L.s1.getD (n*(L.ticks+1)+b) 0 : ℕ):ℤ) =
        Int64.ofInt ((L.at1 n a + L.at0 n a + L.at1 n b : ℕ):ℤ) := by
      rw [← Int64.ofInt_add, ← Int64.ofInt_add]
      push_cast
      rfl
    have pay (i j k : Bool) := payW_eq L n order (by omega) (up := Lw i k + U i j) (dn := Gw i k - V i j)
      (by have := ends.l00.2; have := ends.l01.2; have := ends.l10.2; have := ends.l11.2; have := h00.2; have := h01.2; have := h10.2; have := h11.2; cases i <;> cases j <;> cases k <;> constructor <;> omega)
      (by have := ends.g00.2; have := ends.g01.2; have := ends.g10.2; have := ends.g11.2; have := k00.2; have := k01.2; have := k10.2; have := k11.2; cases i <;> cases j <;> cases k <;> constructor <;> omega)
    choose P word exact' using pay
    refine ⟨a, b, P, L.at0 n b - L.at0 n a, order, fits, fun c => ?_, fun i j k => ⟨exact' i j k, ?_⟩⟩
    · rw [ra0, ra1, rb0, rb1, sum, ia, ib]
      have w000 := word false false false
      have w001 := word false false true
      have w010 := word false true false
      have w011 := word false true true
      have w100 := word true false false
      have w101 := word true false true
      have w110 := word true true false
      have w111 := word true true true
      rw [ends.l00.1, ends.l01.1, ends.l10.1, ends.l11.1, ends.g00.1, ends.g01.1, ends.g10.1, ends.g11.1, h00.1, h01.1, h10.1, h11.1, k00.1, k01.1, k10.1, k11.1]
      simp only [Int64.ofInt_add, Int64.ofInt_sub] at w000 w001 w010 w011 w100 w101 w110 w111 ⊢
      unfold Acc.plus
      rw [← w000, ← w001, ← w010, ← w011, ← w100, ← w101, ← w110, ← w111]
      all_goals rfl
    · have bound := Lines.pay_bound good hn order fits (up := 16*(Lw i k + U i j)) (dn := 16*(Gw i k - V i j)) (by have := up2 i j k; linarith) (by have := dn2 i j k; linarith)
      rw [exact' i j k, abs_mul, show |(16:ℤ)| = 16 by norm_num] at bound
      have mono : L.at0 n a ≤ L.at0 n b := by
        have t := (Lines.tele good hn order fits).1
        have : (0:ℝ) ≤ (L.at0 n b : ℝ) - L.at0 n a := by rw [← t]; exact Finset.sum_nonneg fun k _ => Nat.cast_nonneg _
        have : (L.at0 n a : ℝ) ≤ L.at0 n b := by linarith
        exact_mod_cast this
      rw [Nat.cast_sub mono]
      linarith
  · exact none
  · exact none

#print axioms Acc.add_spec

end SqPack.O1.Tangent
