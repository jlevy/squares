import SqPack.O1.SelectorWordPay

/-!
# The reach of a row in machine words is at most a sixteenth of the exact one

Second part of the proof that the test of a box in machine words (`SelectorWordCore`) is sound.

* `Ex B x e`      : sixteen times the word `x` is exactly `e`;
* `TurnW.Fair`    : what the tests `TurnW.ok` give for the constants of one end of the turn interval;
* `shiftW_lo`     : the flat and the steep side;  `reachL_lo` : **the reach of a line**;  `reachW_lo` : **the reach of a shifted row.**

Nothing is assumed.  Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

/-- The word `x` is a number between `-B` and `B`, sixteen times of which is `e`. -/
def Ex (B : ℤ) (x : Int64) (e : ℤ) : Prop := ∃ z : ℤ, Is B x z ∧ 16*z = e

theorem Ex.lo {B : ℤ} {x : Int64} {e : ℤ} (h : Ex B x e) : Lo B x e := by
  obtain ⟨z, h, k⟩ := h
  exact ⟨z, h, k.le⟩

theorem Ex.add {A B : ℤ} {x y : Int64} {e f : ℤ} (h : Ex A x e) (k : Ex B y f) : Ex (A+B) (x+y) (e+f) := by
  obtain ⟨a, h, h'⟩ := h
  obtain ⟨b, k, k'⟩ := k
  exact ⟨a+b, h.add k, by linarith⟩

theorem Ex.sub {A B : ℤ} {x y : Int64} {e f : ℤ} (h : Ex A x e) (k : Ex B y f) : Ex (A+B) (x-y) (e-f) := by
  obtain ⟨a, h, h'⟩ := h
  obtain ⟨b, k, k'⟩ := k
  exact ⟨a-b, h.sub k, by linarith⟩

theorem Ex.neg {A : ℤ} {x : Int64} {e : ℤ} (h : Ex A x e) : Ex A (-x) (-e) := by
  obtain ⟨a, h, h'⟩ := h
  exact ⟨-a, h.neg, by linarith⟩

/-- A sign. -/
theorem Ex.sign {A σ : ℤ} {s x : Int64} {e : ℤ} (hs : Is 1 s σ) (h : Ex A x e) : Ex A (s*x) (σ*e) := by
  obtain ⟨a, h, h'⟩ := h
  have z := hs.mul h
  rw [one_mul] at z
  exact ⟨σ*a, z, by rw [← h']; ring⟩

/-- The size is read off the number. -/
theorem Ex.tight {A B : ℤ} {x : Int64} {e : ℤ} (h : Ex A x e) (low : -(16*B) ≤ e) (high : e ≤ 16*B) : Ex B x e := by
  obtain ⟨a, h, h'⟩ := h
  exact ⟨a, ⟨h.1, by omega, by omega⟩, h'⟩

theorem Ex.of {B e : ℤ} (whole : 16 ∣ e) (low : -(16*B) ≤ e) (high : e ≤ 16*B) : Ex B (Int64.ofInt (e/16)) e := by
  obtain ⟨z, rfl⟩ := whole
  have : 16*z/16 = z := by omega
  rw [this]
  exact ⟨z, ⟨rfl, by omega, by omega⟩, rfl⟩

theorem Is.ex {B : ℤ} {x : Int64} {z e : ℤ} (h : Is B x z) (same : 16*z = e) : Ex B x e := ⟨z, h, same⟩

/-- Two cases that are the same in words and in numbers. -/
theorem Lo.cases {B : ℤ} {p q : Prop} [Decidable p] [Decidable q] (same : p ↔ q) {x y : Int64} {e f : ℤ} (yes : q → Lo B x e) (no : ¬q → Lo B y f) : Lo B (if p then x else y) (if q then e else f) := by
  by_cases h : q
  · rw [if_pos (same.mpr h), if_pos h]
    exact yes h
  · rw [if_neg (fun k => h (same.mp k)), if_neg h]
    exact no h

/-! ### The constants of a turn -/

/-- What the tests of `turnW` give. -/
structure TurnW.Fair (τ : TurnW) (h : ℤ) (t : Turn) (m m' : ℤ) (w : Shades) (s : ℕ) : Prop where
  wm : Is 268435456 τ.m m
  pos : 0 ≤ m
  wC : Ex 8589934592 τ.C (16*(h*t.C/16))
  wS : Ex 8589934592 τ.S (16*(h*t.S/16))
  wl : Ex 8589934592 τ.lam (16*(h*t.lam*m/268435456/16))
  wside : Lo 8589934592 τ.side w.side
  wdiag : Lo 8589934592 τ.diag w.diag
  wout : Lo 1099511627776 τ.out w.out
  winn : Lo 1099511627776 τ.inn w.inn
  ws : τ.s = Int64.ofNat s
  s64 : s < 64
  wdn : ∃ a, Is 268435456 τ.dn a ∧ 0 ≤ a ∧ (0 < m → 2^(28+s) ≤ a*m)
  wup : ∃ a, Is 268435456 τ.up a ∧ 0 ≤ a ∧ (0 < m → 0 ≤ m' → a*((m+m')*(m+m')) ≤ 2^(30+s)*m')
  wq1 : ∃ a, Is 68719476736 τ.q1 a ∧ a*4194304 ≤ 4*(m*m) - (m-m')*(m-m')
  wq2 : ∃ a, Is 68719476736 τ.q2 a ∧ 4*(m*m) ≤ a*4194304
  big : 1048576 ≤ m → 19 ≤ s

theorem turnW_fair {h : ℤ} {t : Turn} {m m' : ℤ} {w : Shades} (ok : (turnW h t m m' w).ok = true) : (turnW h t m m' w).Fair h t m m' w (Nat.log2 m.toNat - 1) := by
  unfold turnW at ok
  simp only [Bool.and_eq_true] at ok
  obtain ⟨⟨hs, ⟨⟨⟨⟨⟨⟨hC, hS⟩, hl⟩, hside⟩, hdiag⟩, hout⟩, hinn⟩⟩, range⟩ := ok
  have hs := of_decide_eq_true hs
  obtain ⟨m0, m1, d0, d1, u0, u1, q10, q11, q20, q21⟩ := of_decide_eq_true range
  have small' {x : ℤ} (h : small x = true) : -8589934592 ≤ x ∧ x ≤ 8589934592 := of_decide_eq_true h
  have large' {x : ℤ} (h : large x = true) : -1099511627776 ≤ x ∧ x ≤ 1099511627776 := of_decide_eq_true h
  have sixteenth (x : ℤ) : 16*(x/16) ≤ x := by omega
  refine ⟨⟨rfl, le_trans (by norm_num) m0, m1⟩, m0, ⟨_, ⟨rfl, small' hC⟩, rfl⟩, ⟨_, ⟨rfl, small' hS⟩, rfl⟩, ⟨_, ⟨rfl, small' hl⟩, rfl⟩, ⟨_, ⟨rfl, small' hside⟩, sixteenth _⟩, ⟨_, ⟨rfl, small' hdiag⟩, sixteenth _⟩,
    ⟨_, ⟨rfl, large' hout⟩, sixteenth _⟩, ⟨_, ⟨rfl, large' hinn⟩, sixteenth _⟩, rfl, hs, ⟨_, ⟨rfl, le_trans (by norm_num) d0, d1⟩, d0, fun p => ?_⟩, ⟨_, ⟨rfl, le_trans (by norm_num) u0, u1⟩, u0, fun p p' => ?_⟩, ⟨_, ⟨rfl, q10, q11⟩, ?_⟩,
    ⟨_, ⟨rfl, le_trans (by norm_num) q20, q21⟩, ?_⟩, fun p => ?_⟩
  · have z := Int.ediv_mul_le (-((2^(28+(Nat.log2 m.toNat - 1)) : ℕ) : ℤ)) p.ne'
    push_cast at z ⊢
    linarith
  · have q : 0 < (m+m')*(m+m') := by have : 0 < m+m' := by omega
                                     exact mul_pos this this
    have z := Int.ediv_mul_le (((2^(30+(Nat.log2 m.toNat - 1)) : ℕ) : ℤ)*m') q.ne'
    push_cast at z ⊢
    exact z
  · exact Int.ediv_mul_le _ (by norm_num)
  · have z := Int.ediv_mul_le (-(4*(m*m))) (show (4194304:ℤ) ≠ 0 by norm_num)
    linarith
  · have : 20 ≤ Nat.log2 m.toNat := (Nat.le_log2 (by omega)).mpr (by omega)
    omega

theorem pow_nineteen {s : ℕ} (hs : 19 ≤ s) : (524288:ℤ) ≤ 2^s := by
  calc (524288:ℤ) = 2^19 := by norm_num
    _ ≤ 2^s := pow_le_pow_right₀ (by norm_num) hs

/-- The steep side. -/
theorem TurnW.Fair.steep_lo {τ : TurnW} {h : ℤ} {t : Turn} {m m' : ℤ} {w : Shades} {s : ℕ} (f : τ.Fair h t m m' w s) (hm : 1048576 ≤ m) (hm' : 0 ≤ m') {d : Int64} {e : ℤ} (hd : Lo 19327352832 d e) :
    Lo 17592186044416 (τ.steep d) (if e ≤ 0 then e*268435456/m else e*1073741824*m'/((m+m')*(m+m'))) := by
  obtain ⟨z, hz, less⟩ := hd
  have s19 := pow_nineteen (f.big hm)
  have pm : 0 < m := by omega
  have ps : (0:ℤ) < 2^s := by positivity
  have pD : 0 < (m+m')*(m+m') := by have : 0 < m+m' := by omega
                                    exact mul_pos this this
  have sign : d ≤ 0 ↔ z ≤ 0 := by
    have := w_le (hz.inside (by norm_num)) (show In 0 by constructor <;> norm_num)
    rw [← hz.1] at this
    exact this
  have size : (19327352832*268435456:ℤ) ≤ 17592186044416*2^s := by linarith
  unfold TurnW.steep
  by_cases low : z ≤ 0
  · rw [if_pos (sign.mpr low)]
    obtain ⟨a, ha, a0, a1⟩ := f.wdn
    refine ⟨z*a/2^s, (hz.mul ha).shr (by norm_num) f.ws f.s64 size, ?_⟩
    have q := Int.ediv_mul_le (z*a) ps.ne'
    have a1 := a1 pm
    rw [pow_add] at a1
    split_ifs with neg
    · rw [Int.le_ediv_iff_mul_le pm]
      have one : z*(a*m) ≤ z*(2^28*2^s) := mul_le_mul_of_nonpos_left a1 low
      have two : z*a/2^s*2^s*m ≤ z*a*m := mul_le_mul_of_nonneg_right q pm.le
      have three : (z*a/2^s*m)*2^s ≤ (z*268435456)*2^s := by
        calc (z*a/2^s*m)*2^s = z*a/2^s*2^s*m := by ring
          _ ≤ z*a*m := two
          _ = z*(a*m) := by ring
          _ ≤ z*(2^28*2^s) := one
          _ = (z*268435456)*2^s := by ring
      have four := le_of_mul_le_mul_right three ps
      linarith
    · have one : z*a/2^s ≤ 0 := Int.ediv_le_of_le_mul ps (by rw [zero_mul]; exact mul_nonpos_of_nonpos_of_nonneg low a0)
      have two : 0 ≤ e*1073741824*m'/((m+m')*(m+m')) := Int.ediv_nonneg (mul_nonneg (by omega) hm') pD.le
      linarith
  · rw [if_neg (fun k => low (sign.mp k)), if_neg (by omega)]
    obtain ⟨a, ha, a0, a1⟩ := f.wup
    refine ⟨z*a/2^s, (hz.mul ha).shr (by norm_num) f.ws f.s64 size, ?_⟩
    have q := Int.ediv_mul_le (z*a) ps.ne'
    have a1 := a1 pm hm'
    rw [pow_add] at a1
    rw [Int.le_ediv_iff_mul_le pD]
    have one : z*(a*((m+m')*(m+m'))) ≤ z*(2^30*2^s*m') := mul_le_mul_of_nonneg_left a1 (by omega)
    have two : z*a/2^s*2^s*((m+m')*(m+m')) ≤ z*a*((m+m')*(m+m')) := mul_le_mul_of_nonneg_right q pD.le
    have three : (z*a/2^s*((m+m')*(m+m')))*2^s ≤ (z*1073741824*m')*2^s := by
      calc (z*a/2^s*((m+m')*(m+m')))*2^s = z*a/2^s*2^s*((m+m')*(m+m')) := by ring
        _ ≤ z*a*((m+m')*(m+m')) := two
        _ = z*(a*((m+m')*(m+m'))) := by ring
        _ ≤ z*(2^30*2^s*m') := one
        _ = (z*1073741824*m')*2^s := by ring
    have four := le_of_mul_le_mul_right three ps
    have five : 16*z*(1073741824*m') ≤ e*(1073741824*m') := mul_le_mul_of_nonneg_right less (by positivity)
    linarith

/-- The square of the turn. -/
theorem TurnW.Fair.bend_lo {τ : TurnW} {h : ℤ} {t : Turn} {m m' : ℤ} {w : Shades} {s : ℕ} (f : τ.Fair h t m m' w s) {p : Int64} {ψ : ℤ} (hp : Is 4194304 p ψ) :
    Lo 4294967296 (if 0 < p then (p*τ.q1) >>> 26 else (p*τ.q2) >>> 26) (bendZ m m' ψ) := by
  have sign : 0 < p ↔ 0 < ψ := by
    have := w_lt (show In 0 by constructor <;> norm_num) (hp.inside (by norm_num))
    rw [← hp.1] at this
    exact this
  unfold bendZ
  by_cases pos : 0 < ψ
  · rw [if_pos (sign.mpr pos), if_pos pos]
    obtain ⟨a, ha, a1⟩ := f.wq1
    refine ⟨ψ*a/2^26, (hp.mul ha).shr (by norm_num) rfl (by norm_num) (by norm_num), ?_⟩
    rw [Int.le_ediv_iff_mul_le (by norm_num)]
    have q := Int.ediv_mul_le (ψ*a) (show (2^26:ℤ) ≠ 0 by norm_num)
    have one := mul_le_mul_of_nonneg_left a1 pos.le
    rw [show (2:ℤ)^26 = 67108864 by norm_num] at q ⊢
    linarith
  · rw [if_neg (fun k => pos (sign.mp k)), if_neg pos]
    obtain ⟨a, ha, a1⟩ := f.wq2
    refine ⟨ψ*a/2^26, (hp.mul ha).shr (by norm_num) rfl (by norm_num) (by norm_num), ?_⟩
    rw [Int.le_ediv_iff_mul_le (by norm_num)]
    have q := Int.ediv_mul_le (ψ*a) (show (2^26:ℤ) ≠ 0 by norm_num)
    have one := mul_le_mul_of_nonpos_left a1 (show ψ ≤ 0 by omega)
    rw [show (2:ℤ)^26 = 67108864 by norm_num] at q ⊢
    linarith

/-- The flat side. -/
theorem TurnW.Fair.flat_lo {τ : TurnW} {h : ℤ} {t : Turn} {m m' : ℤ} {w : Shades} {s : ℕ} (f : τ.Fair h t m m' w s) {K0 F0 g : Int64} {k0 f0 e : ℤ} (hK : Lo 17179869184 K0 k0) (hF : Ex 2147483648 F0 f0) (hg : Ex 19327352832 g e) :
    Lo 38654705664 (K0 + F0 + ((g*τ.m) >>> 28)) (k0 + f0 + e*m/268435456) := by
  obtain ⟨z, hz, less⟩ := hg.lo
  have cut : Lo 19327352832 ((g*τ.m) >>> 28) (e*m/268435456) := by
    refine ⟨z*m/2^28, (hz.mul f.wm).shr (by norm_num) rfl (by norm_num) (by norm_num), ?_⟩
    have one : 16*(z*m) ≤ e*m := by have := mul_le_mul_of_nonneg_right less f.pos; linarith
    rw [show (2:ℤ)^28 = 268435456 by norm_num]
    exact sixteen_div (by norm_num) one
  exact ((hK.add hF.lo).add cut).up (by norm_num) le_rfl

/-! ### The sides of a row -/

/-- What is known of the words of a row: its height `n`, and the sums with the values of the shift functions. -/
structure Row4 (nw A1 F0 B0 Q1 : Int64) (n f0 f1 q0 q1 : ℤ) : Prop where
  hn : Is 1023 nw n
  pos : 0 ≤ n
  hA : Ex 70866960384 A1 (n*1073741824 + f1)
  hF : Ex 2147483648 F0 f0
  hB : Ex 70866960384 B0 (n*1073741824 + q0)
  hQ : Ex 2147483648 Q1 q1
  f1r : -34359738368 ≤ f1 ∧ f1 ≤ 34359738368
  q0r : -34359738368 ≤ q0 ∧ q0 ≤ 34359738368

/-- The ends `v` that a kind allows, and the rows that it can meet. -/
def Axis.near3 (A : Axis) (h n v : ℤ) : Prop := (0 ≤ A.base ∧ A.base ≤ 1023) ∧ match A.kind with
  | .plain => (-134217728 ≤ v ∧ v ≤ 134217728) ∧ (-137438953472 ≤ n*1073741824 - v*16384 ∧ n*1073741824 - v*16384 ≤ 137438953472)
  | _ => (-4194304 ≤ v ∧ v ≤ 4194304) ∧ (A.base ≤ n ∧ n ≤ A.base + 2*h)

/-- **The flat and the steep side of a row in words.** -/
theorem shiftW_lo (A : Axis) {τ : TurnW} {h : ℤ} {t : Turn} {m m' : ℤ} {w : Shades} {s : ℕ} (f : τ.Fair h t m m' w s) (hh : 1 ≤ h ∧ h ≤ 32) (hm' : 0 ≤ m') (away : A.kind = .plain → 1048576 ≤ m)
    {half mid sw vw nw A1 F0 B0 Q1 : Int64} {σ v n f0 f1 q0 q1 : ℤ} (hhalf : Is 32 half h) (hmid : Is 1055 mid (A.base+h)) (hs : Is 1 sw σ) (sign : σ = 1 ∨ σ = -1) (hv : Is 134217728 vw v)
    (near : A.near3 h n v) (r : Row4 nw A1 F0 B0 Q1 n f0 f1 q0 q1) (scaled : A.kind ≠ .plain → f0 = 0 ∧ q0 = 0) :
    Lo 35184372088832 (shiftW A.kind τ (endW A.kind half mid τ sw vw) sw nw A1 F0 B0 Q1) (A.shiftZ2 h t m m' n σ v (-σ*f0) (-σ*f1) (-σ*q0) (-σ*q1)) := by
  have hv' : Ex 137438953472 (vw*1024) (v*16384) := ((hv.mul (show Is 1024 (1024:Int64) 1024 from ⟨rfl, by norm_num, le_rfl⟩)).up (by norm_num)).ex (by ring)
  have S1 : 16*(h*t.S/16) ≤ h*t.S := by omega
  have C1 : 16*(h*t.C/16) ≤ h*t.C := by omega
  obtain ⟨sz, ⟨_, s0, s1⟩, s2⟩ := f.wS
  obtain ⟨cz, ⟨_, c0, c1⟩, c2⟩ := f.wC
  have f1' := r.f1r
  have q0' := r.q0r
  have pos := r.pos
  -- the flat side from the parts
  have flat {K0 K1 : Int64} {k0 k1 : ℤ} (hK0 : Lo 17179869184 K0 k0) (hK1 : Ex 1099511627776 K1 k1) (b0 : -309237645312 ≤ σ*(n*1073741824+f1) + k1) (b1 : σ*(n*1073741824+f1) + k1 ≤ 309237645312) :
      Lo 38654705664 (K0 + sw*F0 + (((sw*A1 + K1)*τ.m) >>> 28)) (k0 + σ*f0 + (σ*(n*1073741824+f1) + k1)*m/268435456) :=
    f.flat_lo hK0 (r.hF.sign hs) (((r.hA.sign hs).add hK1).tight (by linarith) (by linarith))
  have grow {a b : ℤ} (le : a ≤ b) : a*m/268435456 ≤ b*m/268435456 := Int.ediv_le_ediv (by norm_num) (mul_le_mul_of_nonneg_right le f.pos)
  obtain ⟨⟨base0, base1⟩, near⟩ := near
  cases kind : A.kind with
  | plain =>
    rw [kind] at near
    obtain ⟨⟨v0, v1⟩, n0, n1⟩ := near
    have hm := away kind
    simp only [shiftW, endW, Axis.shiftZ2, kind]
    refine Lo.least (B := 35184372088832) ?_ ?_ (by norm_num)
    · have K1 : Ex 1099511627776 (τ.S - sw*(vw*1024)) (16*(h*t.S/16) - σ*(v*16384)) := (f.wS.sub (hv'.sign hs)).tight (by rcases sign with rfl | rfl <;> omega) (by rcases sign with rfl | rfl <;> omega)
      have z := flat (f.wC.lo.up (by norm_num) le_rfl) K1 (by rcases sign with rfl | rfl <;> omega) (by rcases sign with rfl | rfl <;> omega)
      refine z.up (by norm_num) ?_
      have g := grow (a := σ*(n*1073741824+f1) + (16*(h*t.S/16) - σ*(v*16384))) (b := h*t.S + (σ*(n*1073741824 - v*16384) - -σ*f1)) (by linarith)
      unfold flatZ
      linarith
    · have Kd : Ex 19327352832 (τ.C + sw*(vw*1024) - sw*B0) (16*(h*t.C/16) + σ*(v*16384) - σ*(n*1073741824+q0)) :=
        ((f.wC.add (hv'.sign hs)).sub (r.hB.sign hs)).tight (by rcases sign with rfl | rfl <;> omega) (by rcases sign with rfl | rfl <;> omega)
      have st := f.steep_lo hm hm' (Kd.lo.up le_rfl (show _ ≤ h*t.C - (σ*(n*1073741824 - v*16384) - -σ*q0) by linarith))
      have z := (f.wS.lo.add st).sub ((r.hQ.sign hs).neg.lo)
      refine z.up (by norm_num) ?_
      unfold steepZ
      dsimp only
      linarith
  | near =>
    rw [kind] at near
    obtain ⟨⟨v0, v1⟩, n0, n1⟩ := near
    obtain ⟨f00, q00⟩ := scaled (by rw [kind]; decide)
    have psi : Is 4194304 (-(sw*vw)) (-(σ*v)) := by
      have z := (hs.mul hv).neg
      exact ⟨z.1, by rcases sign with rfl | rfl <;> omega, by rcases sign with rfl | rfl <;> omega⟩
    have psi' : -σ*v = -(σ*v) := by ring
    have mid16 : Ex 70866960384 (mid*67108864) ((A.base+h)*1073741824) := ((hmid.mul (show Is 67108864 (67108864:Int64) 67108864 from ⟨rfl, by norm_num, le_rfl⟩)).up (by norm_num)).ex (by ring)
    have K0 : Lo 17179869184 (τ.C + (if 0 < -(sw*vw) then (-(sw*vw)*τ.q1) >>> 26 else (-(sw*vw)*τ.q2) >>> 26)) (16*(h*t.C/16) + bendZ m m' (-(σ*v))) := (f.wC.lo.add (f.bend_lo psi)).up (by norm_num) le_rfl
    have K1 : Ex 1099511627776 (τ.S - sw*(mid*67108864)) (16*(h*t.S/16) - σ*((A.base+h)*1073741824)) := (f.wS.sub (mid16.sign hs)).tight (by rcases sign with rfl | rfl <;> omega) (by rcases sign with rfl | rfl <;> omega)
    have z := flat K0 K1 (by rcases sign with rfl | rfl <;> omega) (by rcases sign with rfl | rfl <;> omega)
    have g := grow (a := σ*(n*1073741824+f1) + (16*(h*t.S/16) - σ*((A.base+h)*1073741824))) (b := h*t.S + (σ*(n-A.base-h)*1073741824 - -σ*f1)) (by linarith)
    have star : Is 1087 (mid + sw*half) (A.base+h+σ*h) := by
      have z := hmid.add (hs.mul hhalf)
      exact z.up (by norm_num)
    have same : nw = mid + sw*half ↔ σ*(n-A.base-h) = h := by
      have z := w_eq (r.hn.inside (by norm_num)) (star.inside (by norm_num))
      rw [← r.hn.1, ← star.1] at z
      rw [z]
      rcases sign with rfl | rfl <;> omega
    simp only [shiftW, endW, Axis.shiftZ2, kind, psi']
    refine Lo.cases same (fun _ => ?_) (fun _ => ?_)
    · refine Lo.least (B := 35184372088832) (z.up (by norm_num) ?_) ?_ (by norm_num)
      · unfold flatZ
        rw [f00]
        linarith
      · have p16 : Ex 4294967296 (-(sw*vw)*1024) (-(σ*v)*16384) := ((psi.mul (show Is 1024 (1024:Int64) 1024 from ⟨rfl, by norm_num, le_rfl⟩)).up (by norm_num)).ex (by ring)
        have y := (f.wl.sub p16).lo.sub ((r.hQ.sign hs).neg.lo)
        refine y.up (by norm_num) ?_
        have l1 : 16*(h*t.lam*m/268435456/16) ≤ h*t.lam*m/268435456 := by omega
        linarith
    · refine z.up (by norm_num) ?_
      unfold flatZ
      rw [f00]
      linarith
  | regular =>
    rw [kind] at near
    obtain ⟨⟨v0, v1⟩, n0, n1⟩ := near
    obtain ⟨f00, q00⟩ := scaled (by rw [kind]; decide)
    have mid16 : Ex 70866960384 (mid*67108864) ((A.base+h)*1073741824) := ((hmid.mul (show Is 67108864 (67108864:Int64) 67108864 from ⟨rfl, by norm_num, le_rfl⟩)).up (by norm_num)).ex (by ring)
    have K1 : Ex 1099511627776 (τ.S - sw*(mid*67108864 + vw*1024)) (16*(h*t.S/16) - σ*((A.base+h)*1073741824 + v*16384)) :=
      (f.wS.sub ((mid16.add hv').sign hs)).tight (by rcases sign with rfl | rfl <;> omega) (by rcases sign with rfl | rfl <;> omega)
    have z := flat (f.wC.lo.up (by norm_num) le_rfl) K1 (by rcases sign with rfl | rfl <;> omega) (by rcases sign with rfl | rfl <;> omega)
    have g := grow (a := σ*(n*1073741824+f1) + (16*(h*t.S/16) - σ*((A.base+h)*1073741824 + v*16384))) (b := h*t.S + (σ*((n-A.base-h)*1073741824 - v*16384) - -σ*f1)) (by linarith)
    simp only [shiftW, endW, Axis.shiftZ2, kind]
    refine z.up (by norm_num) ?_
    unfold flatZ
    rw [f00]
    linarith

theorem Axis.reachZ_shift (A : Axis) (h : ℤ) (t : Turn) (m m' n σ v : ℤ) : A.reachZ h t m m' n σ v = A.shiftZ2 h t m m' n σ v 0 0 0 0 := by
  unfold Axis.reachZ Axis.shiftZ2
  cases A.kind <;> simp [plainZ, nearZ, steepZ]

/-- **The reach of a line in words.** -/
theorem reachL_lo (A : Axis) {τ : TurnW} {h : ℤ} {t : Turn} {m m' : ℤ} {w : Shades} {s : ℕ} (f : τ.Fair h t m m' w s) (hh : 1 ≤ h ∧ h ≤ 32) (hm' : 0 ≤ m') (away : A.kind = .plain → 1048576 ≤ m)
    {half mid sw vw nw : Int64} {σ v n : ℤ} (hhalf : Is 32 half h) (hmid : Is 1055 mid (A.base+h)) (hs : Is 1 sw σ) (sign : σ = 1 ∨ σ = -1) (hv : Is 134217728 vw v)
    (near : A.near3 h n v) (hn : Is 1023 nw n) (pos : 0 ≤ n) :
    Lo 35184372088832 (reachL A.kind τ (endW A.kind half mid τ sw vw) sw nw) (A.reachZ h t m m' n σ v) := by
  have none : Ex 2147483648 0 0 := ⟨0, ⟨rfl, by norm_num, by norm_num⟩, by norm_num⟩
  have whole : Ex 70866960384 (nw*67108864) (n*1073741824 + 0) := ((hn.mul (show Is 67108864 (67108864:Int64) 67108864 from ⟨rfl, by norm_num, le_rfl⟩)).up (by norm_num)).ex (by ring)
  have z := shiftW_lo A f hh hm' away hhalf hmid hs sign hv near (f0 := 0) (f1 := 0) (q0 := 0) (q1 := 0) ⟨hn, pos, whole, none, whole, none, by norm_num, by norm_num⟩ (fun _ => ⟨rfl, rfl⟩)
  simp only [mul_zero] at z
  rw [A.reachZ_shift]
  exact z

/-! ### All sides of a shifted row -/

/-- A sum in words. -/
theorem word_out (a b : Int64) : -(-a - b) = a + b := by
  rw [Int64.neg_sub, Int64.sub_eq_add_neg, Int64.neg_neg, Int64.add_comm]

/-- The distance of the centre from a row, split into the row and the centre. -/
theorem endW_off (A : Axis) {τ : TurnW} {h : ℤ} {t : Turn} {m m' : ℤ} {w : Shades} {s : ℕ} (f : τ.Fair h t m m' w s) (hh : 1 ≤ h ∧ h ≤ 32) {half mid sw vw : Int64} {σ v : ℤ}
    (hmid : Is 1055 mid (A.base+h)) (hs : Is 1 sw σ) (sign : σ = 1 ∨ σ = -1) (hv : Is 134217728 vw v) {n : ℤ} (near : A.near3 h n v) :
    ∃ lo hi : ℤ, A.offLowZ h m n σ v = σ*(n*1073741824) + lo ∧ -A.offHighZ h m n σ v = -(σ*(n*1073741824)) + hi ∧
      Lo 274877906944 (endW A.kind half mid τ sw vw).L0 lo ∧ Lo 274877906944 (-(endW A.kind half mid τ sw vw).H0) hi := by
  have hv' : Ex 137438953472 (vw*1024) (v*16384) := ((hv.mul (show Is 1024 (1024:Int64) 1024 from ⟨rfl, by norm_num, le_rfl⟩)).up (by norm_num)).ex (by ring)
  have mid16 : Ex 70866960384 (mid*67108864) ((A.base+h)*1073741824) := ((hmid.mul (show Is 67108864 (67108864:Int64) 67108864 from ⟨rfl, by norm_num, le_rfl⟩)).up (by norm_num)).ex (by ring)
  obtain ⟨⟨base0, base1⟩, near⟩ := near
  cases kind : A.kind with
  | plain =>
    simp only [endW, Axis.offLowZ, Axis.offHighZ, kind]
    refine ⟨-(σ*(v*16384)), σ*(v*16384), by ring, by ring, (hv'.sign hs).neg.lo.up (by norm_num) le_rfl, ?_⟩
    rw [Int64.neg_neg]
    exact (hv'.sign hs).lo.up (by norm_num) le_rfl
  | near =>
    rw [kind] at near
    obtain ⟨⟨v0, v1⟩, n0, n1⟩ := near
    have psi : Is 4194304 (-(sw*vw)) (-(σ*v)) := by
      have z := (hs.mul hv).neg
      exact ⟨z.1, by rcases sign with rfl | rfl <;> omega, by rcases sign with rfl | rfl <;> omega⟩
    have pm := psi.mul f.wm
    have low : Lo 8589934592 ((-(sw*vw)*τ.m) >>> 18) (-(σ*v)*m/16384) := by
      refine ⟨_, pm.shr (by norm_num) rfl (s := 18) (by norm_num) (by norm_num), ?_⟩
      rw [show (2:ℤ)^18 = 262144 by norm_num]
      omega
    have high : Lo 8589934592 ((-(-(sw*vw)*τ.m)) >>> 18) (-(-(σ*v)*m)/16384) := by
      refine ⟨_, pm.neg.shr (by norm_num) rfl (s := 18) (by norm_num) (by norm_num), ?_⟩
      rw [show (2:ℤ)^18 = 262144 by norm_num]
      omega
    have psi' : -σ*v = -(σ*v) := by ring
    simp only [endW, Axis.offLowZ, Axis.offHighZ, kind, psi']
    refine ⟨-(σ*((A.base+h)*1073741824)) + -(σ*v)*m/16384, σ*((A.base+h)*1073741824) + -(-(σ*v)*m)/16384, by ring, by ring, ((mid16.sign hs).neg.lo.add low).up (by norm_num) le_rfl, ?_⟩
    have z := (mid16.sign hs).lo.add high
    rw [word_out]
    exact z.up (by norm_num) le_rfl
  | regular =>
    have c := (mid16.add hv').sign hs
    simp only [endW, Axis.offLowZ, Axis.offHighZ, kind]
    refine ⟨-(σ*((A.base+h)*1073741824 + v*16384)), σ*((A.base+h)*1073741824 + v*16384), by ring, by ring, c.neg.lo.up (by norm_num) le_rfl, ?_⟩
    rw [Int64.neg_neg]
    exact c.lo.up (by norm_num) le_rfl

/-- What is known of a row of the table of words: the functions `x`, `y` are those along the two normals. -/
structure RowW.Fair (r : RowW) (n k : ℤ) (low : Bool) (x y : Bend) : Prop where
  four : Row4 r.n r.A1 r.F0 r.B0 r.Q1 n (x.F0 low) (x.F1 low k) (y.Q0 low) (y.Q1 low k)
  Ex' : Tangent.Ex 70866960384 r.Ex (n*1073741824 + x.e)
  Ey' : Tangent.Ex 70866960384 r.Ey (n*1073741824 + y.e)
  Gx' : Tangent.Ex 70866960384 r.Gx (n*1073741824 + x.far k)
  Gy' : Tangent.Ex 70866960384 r.Gy (n*1073741824 + y.far k)
  Jx' : Tangent.Ex 4535485464576 r.Jx (k*(n*1073741824) + x.high k)
  Jy' : Tangent.Ex 4535485464576 r.Jy (k*(n*1073741824) + y.high k)
  bent : r.bent = !decide ((x.f = 0 ∧ x.q = 0) ∧ (y.f = 0 ∧ y.q = 0) ∧ x.e = y.e)

theorem Axis.shiftZ2_once (A : Axis) (h : ℤ) (t : Turn) (m m' n σ v e : ℤ) : A.shiftZ2 h t m m' n σ v 0 e 0 e = A.shiftZ h t m m' n σ v e := by
  unfold Axis.shiftZ2 Axis.shiftZ
  cases A.kind <;> simp

theorem Axis.farZ_tilt (A : Axis) (h m n σ v e d : ℤ) : d - A.farZ h m n σ v e = min (d + (A.offLowZ h m n σ v - e)) (d - (A.offHighZ h m n σ v - e)) := by
  unfold Axis.farZ Axis.offLowZ Axis.offHighZ
  cases A.kind <;> dsimp only <;> omega

/-- **The reach of a shifted row in words.** -/
theorem reachW_lo (A : Axis) {τ : TurnW} {h c k : ℤ} {low : Bool} {t : Turn} {m m' : ℤ} {s : ℕ} (f : τ.Fair h t m m' (shadeOf h c k low m) s) (hh : 1 ≤ h ∧ h ≤ 32) (hm' : 0 ≤ m') (away : A.kind = .plain → 1048576 ≤ m)
    (scaled : A.kind ≠ .plain → low = true) {ks kw half mid sw vw : Int64} {κ : ℕ} {σ v n : ℤ} (hks : ks = Int64.ofNat κ) (hκ : κ ≤ 6) (hk : k = 2^κ) (hkw : Is 64 kw k)
    (hhalf : Is 32 half h) (hmid : Is 1055 mid (A.base+h)) (hs : Is 1 sw σ) (sign : σ = 1 ∨ σ = -1) (hv : Is 134217728 vw v)
    (near : A.near3 h n v) {r : RowW} {x y : Bend} (fair : r.Fair n k low x y) :
    Lo 70368744177664 (reachW A.kind τ (endW A.kind half mid τ sw vw) ks kw sw r) (A.rowZ3 h t c k low m m' n σ v (x.times (-σ)) (y.times (-σ))) := by
  have kpos : 0 < k := by rw [hk]; positivity
  have side := shiftW_lo A f hh hm' away hhalf hmid hs sign hv near fair.four (fun p => by have := scaled p; subst this; exact ⟨rfl, rfl⟩)
  obtain ⟨lo, hi, eLow, eHigh, hlo, hhi⟩ := endW_off A f hh (half := half) hmid hs sign hv near
  have F0 : (x.times (-σ)).F0 low = -σ*x.F0 low := by
    unfold Bend.F0
    split_ifs
    · rw [mul_zero]
    · rfl
  have F1 : (x.times (-σ)).F1 low k = -σ*x.F1 low k := by
    unfold Bend.F1
    split_ifs
    · change -σ*x.e + (k-1)*(-σ*x.f) = -σ*(x.e + (k-1)*x.f)
      ring
    · change -σ*x.e - -σ*x.f = -σ*(x.e - x.f)
      ring
  have Q0 : (y.times (-σ)).Q0 low = -σ*y.Q0 low := by
    unfold Bend.Q0
    split_ifs
    · rw [mul_zero]
    · rfl
  have Q1 : (y.times (-σ)).Q1 low k = -σ*y.Q1 low k := by
    unfold Bend.Q1
    split_ifs
    · change -σ*y.e + (k-1)*(-σ*y.q) = -σ*(y.e + (k-1)*y.q)
      ring
    · change -σ*y.e - -σ*y.q = -σ*(y.e - y.q)
      ring
  have xe : (x.times (-σ)).e = -σ*x.e := rfl
  have ye : (y.times (-σ)).e = -σ*y.e := rfl
  have xf : (x.times (-σ)).far k = -σ*x.far k := by
    change -σ*x.e + (k-1)*(-σ*x.f) = -σ*(x.e + (k-1)*x.f)
    ring
  have yf : (y.times (-σ)).far k = -σ*y.far k := by
    change -σ*y.e + (k-1)*(-σ*y.f) = -σ*(y.e + (k-1)*y.f)
    ring
  have xh : (x.times (-σ)).high k = -σ*x.high k := by
    change -σ*x.e + (k-1)*(-σ*x.q) = -σ*(x.e + (k-1)*x.q)
    ring
  have yh : (y.times (-σ)).high k = -σ*y.high k := by
    change -σ*y.e + (k-1)*(-σ*y.q) = -σ*(y.e + (k-1)*y.q)
    ring
  -- the shadow on the axis and the diagonals
  have d1 := (f.wdiag.add hlo).add (fair.Ex'.sign hs).lo
  have d2 := (f.wdiag.sub hhi).sub (fair.Ey'.sign hs).neg.lo
  have first := (side.up (show (35184372088832:ℤ) ≤ 70368744177664 by norm_num) le_rfl).least
    ((f.wside.up (show (8589934592:ℤ) ≤ 70368744177664 by norm_num) le_rfl).least ((d1.up (by norm_num) le_rfl).least (d2.up (by norm_num) le_rfl) (by norm_num)) (by norm_num)) (by norm_num)
  have tilt : min ((shadeOf h c k low m).diag + lo + σ*(n*1073741824 + x.e)) ((shadeOf h c k low m).diag + hi + -(σ*(n*1073741824 + y.e))) = A.tiltZ h c m n σ v (x.times (-σ)) (y.times (-σ)) := by
    unfold Axis.tiltZ
    rw [xe, ye]
    have s0 : (shadeOf h c k low m).diag = diagZ h c m := rfl
    rw [s0, show diagZ h c m - (A.offHighZ h m n σ v - -σ*y.e) = diagZ h c m + -A.offHighZ h m n σ v + -σ*y.e by ring, eLow, eHigh]
    congr 1 <;> ring
  rw [tilt] at first
  have sideEq : (shadeOf h c k low m).side = sideZ h c m := rfl
  rw [sideEq, ← F0, ← F1, ← Q0, ← Q1] at first
  have flag : ((x.times (-σ)).f = 0 ∧ (x.times (-σ)).q = 0) ∧ ((y.times (-σ)).f = 0 ∧ (y.times (-σ)).q = 0) ∧ (x.times (-σ)).e = (y.times (-σ)).e ↔ (x.f = 0 ∧ x.q = 0) ∧ (y.f = 0 ∧ y.q = 0) ∧ x.e = y.e := by
    change (-σ*x.f = 0 ∧ -σ*x.q = 0) ∧ (-σ*y.f = 0 ∧ -σ*y.q = 0) ∧ -σ*x.e = -σ*y.e ↔ _
    rcases sign with rfl | rfl <;> omega
  unfold reachW Axis.rowZ3
  rw [fair.bent]
  by_cases once : (x.f = 0 ∧ x.q = 0) ∧ (y.f = 0 ∧ y.q = 0) ∧ x.e = y.e
  · rw [if_pos (flag.mpr once), decide_eq_true once]
    simp only [Bool.not_true, Bool.false_eq_true, if_false]
    refine first.up le_rfl (le_of_eq ?_)
    obtain ⟨⟨xf0, xq0⟩, ⟨yf0, yq0⟩, same⟩ := once
    have G0 : (x.times (-σ)).F0 low = 0 := by rw [F0]; unfold Bend.F0; split_ifs <;> simp [xf0]
    have G1 : (x.times (-σ)).F1 low k = (x.times (-σ)).e := by rw [F1, xe]; unfold Bend.F1 Bend.far; split_ifs <;> simp [xf0]
    have R0 : (y.times (-σ)).Q0 low = 0 := by rw [Q0]; unfold Bend.Q0; split_ifs <;> simp [yq0]
    have R1 : (y.times (-σ)).Q1 low k = (x.times (-σ)).e := by rw [Q1, xe, same]; unfold Bend.Q1 Bend.high; split_ifs <;> simp [yq0]
    have E1 : (y.times (-σ)).e = (x.times (-σ)).e := by rw [xe, ye, same]
    unfold Axis.rowZ Axis.tiltZ
    rw [G0, G1, R0, R1, E1, A.shiftZ2_once, A.farZ_tilt]
  · rw [if_neg (fun z => once (flag.mp z)), decide_eq_false once]
    simp only [Bool.not_false, if_true]
    have pw : (2:ℤ)^κ ≤ 64 := (pow_le_pow_right₀ (by norm_num) hκ).trans (by norm_num)
    have pw' : (1:ℤ) ≤ 2^κ := one_le_pow₀ (by norm_num)
    have r1 := ((f.wout.add hlo).add (fair.Gx'.sign hs).lo).shr (C := 1099511627776+274877906944+70866960384) (by norm_num) hks (by omega) (by linarith)
    have r2 := ((f.winn.sub hhi).sub (fair.Gy'.sign hs).neg.lo).shr (C := 1099511627776+274877906944+70866960384) (by norm_num) hks (by omega) (by linarith)
    have r3 := (f.winn.add (hlo.times hkw kpos.le)).add (fair.Jx'.sign hs).lo
    have r4 := (f.wout.sub (hhi.times_neg hkw kpos.le)).sub (fair.Jy'.sign hs).neg.lo
    have all := first.least (((r1.up (by norm_num) le_rfl).least (r2.up (by norm_num) le_rfl) (by norm_num)).least ((r3.up (by norm_num) le_rfl).least (r4.up (by norm_num) le_rfl) (by norm_num)) (by norm_num)) (by norm_num)
    refine all.up le_rfl (le_of_eq ?_)
    rw [min_assoc]
    congr 1
    congr 1
    unfold Axis.rayZ3
    dsimp only
    rw [xf, yf, xh, yh, ← hk]
    have o0 : (shadeOf h c k low m).out = shadeZ h c (if low then k+1 else k-1) (if low then 1-k else k+1) m := rfl
    have i0 : (shadeOf h c k low m).inn = shadeZ h c (k+1) (k-1) m := rfl
    rw [← o0, ← i0]
    generalize (shadeOf h c k low m).out = O
    generalize (shadeOf h c k low m).inn = I
    have eHigh' : A.offHighZ h m n σ v = σ*(n*1073741824) - hi := by linarith
    rw [eLow, eHigh']
    congr 1
    · congr 1 <;> congr 1 <;> ring
    · congr 1 <;> ring

#print axioms reachL_lo
#print axioms reachW_lo

end SqPack.O1.Tangent
