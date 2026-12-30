import SqPack.O1.LineMath

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# A finite check, in whole numbers, that vertical lines cover a strip

Data: whole weights `T k` (unit `U`) on the lines `x = k/m`, `k ≤ n = m w`, their prefix sums `F` and moments `M`, and a list of
pieces `A/D < t ≤ B/D` of the angles, `t = tan (θ/2)`.

* `tableOK` : `F`, `M` are the sums they should be, the weights are symmetric, every `m` neighbours add up to at least `U`;
* `run` : on every piece the cells `r`, `q` of `sin θ`, `cos θ` are right up to `loss/Δ`, and for every left end `i/m` that fits, five
  numbers are nonnegative;
* `cover_of_checks` : then every closed unit square of the strip `0 ≤ x ≤ w` has price at least 1.
-/

open MeasureTheory Set

namespace SqPack.O1

/-! ### The programs -/

/-- `f 0 && .. && f (n-1)`. -/
def upto : ℕ → (ℕ → Bool) → Bool
  | 0, _ => true
  | k+1, f => f k && upto k f

theorem upto_spec {f : ℕ → Bool} : ∀ {n : ℕ}, upto n f = true → ∀ k < n, f k = true
  | 0, _, k, less => absurd less (Nat.not_lt_zero k)
  | n+1, h, k, less => by
    have both : f n = true ∧ upto n f = true := by
      have h' : (f n && upto n f) = true := h
      rwa [Bool.and_eq_true] at h'
    rcases Nat.lt_succ_iff_lt_or_eq.mp less with small | rfl
    · exact upto_spec both.2 k small
    · exact both.1

/-- The entry `k` of a table packed into one number, `width` binary digits an entry. -/
def digit (big width k : ℕ) : ℕ := Nat.mod (Nat.shiftRight big (Nat.mul width k)) (Nat.pow 2 width)

/-- The sums, the symmetry, and the upright squares. -/
def tableOK (m n U : ℕ) (T F M : ℕ → ℕ) : Bool :=
  Nat.beq (T 0) 0 && (Nat.beq (F 0) 0 && (Nat.beq (M 0) 0 &&
    (upto n (fun k => Nat.beq (F (Nat.succ k)) (Nat.add (F k) (T (Nat.succ k))) &&
        Nat.beq (M (Nat.succ k)) (Nat.add (M k) (Nat.mul (Nat.succ k) (T (Nat.succ k))))) &&
      (upto (Nat.succ n) (fun k => Nat.beq (T (Nat.sub n k)) (T k)) &&
        upto (Nat.sub n m) (fun i => Nat.ble (Nat.add (F i) U) (F (Nat.add i m)))))))

/-- One of the five inequalities. -/
def one (K Xp Xn Y Yn Zn pp np rp rn : ℕ) : Bool :=
  Nat.ble (Nat.add (Nat.add (Nat.mul K rn) (Nat.mul Xn pp)) (Nat.add (Nat.mul Yn np) (Nat.mul Zn rp)))
    (Nat.add (Nat.mul Xp pp) (Nat.mul Y (Nat.add np rp)))

def k0 (a0 b0 : ℕ) : ℕ := Nat.mul a0 b0
def k1 (a0 a1 b0 b1 : ℕ) : ℕ := Nat.mul 2 (Nat.add (Nat.mul a0 b1) (Nat.mul a1 b0))
def k2 (a0 a1 a2 b0 b1 b2 : ℕ) : ℕ := Nat.add (Nat.add (Nat.mul a0 b2) (Nat.mul 4 (Nat.mul a1 b1))) (Nat.mul a2 b0)

/-- All five. -/
def five (K Xp Xn Y Yn Zn p0 p1 p2 n0 n1 n2 r0 r1 r2 : ℕ) : Bool :=
  one K Xp Xn Y Yn Zn (k0 p0 p0) (k0 n0 p0) (k0 r0 p0) (k0 r0 n0) &&
  (one K Xp Xn Y Yn Zn (k1 p0 p1 p0 p1) (k1 n0 n1 p0 p1) (k1 r0 r1 p0 p1) (k1 r0 r1 n0 n1) &&
  (one K Xp Xn Y Yn Zn (k2 p0 p1 p2 p0 p1 p2) (k2 n0 n1 n2 p0 p1 p2) (k2 r0 r1 r2 p0 p1 p2) (k2 r0 r1 r2 n0 n1 n2) &&
  (one K Xp Xn Y Yn Zn (k1 p1 p2 p1 p2) (k1 n1 n2 p1 p2) (k1 r1 r2 p1 p2) (k1 r1 r2 n1 n2) &&
  one K Xp Xn Y Yn Zn (k0 p2 p2) (k0 n2 p2) (k0 r2 p2) (k0 r2 n2))))

/-- The left end `i/m` on one piece. -/
def rowOK (m K loss : ℕ) (F M : ℕ → ℕ) (r q p p0 p1 p2 n0 n1 n2 r0 r1 r2 i : ℕ) : Bool :=
  five K
    (Nat.add (Nat.mul i (Nat.add (F i) (F (Nat.add i p)))) (Nat.add (M (Nat.add i r)) (M (Nat.add i q))))
    (Nat.add (Nat.mul i (Nat.add (F (Nat.add i r)) (F (Nat.add i q)))) (Nat.add (Nat.add (M i) (M (Nat.add i p))) loss))
    (Nat.mul m (F (Nat.add i p))) (Nat.mul m (F (Nat.add i q))) (Nat.mul m (F (Nat.add i r)))
    p0 p1 p2 n0 n1 n2 r0 r1 r2

/-- A piece `A/D < t ≤ B/D` (`A` is the end of the one before). -/
structure Piece where
  (B r q p count loss : ℕ)

/-- The cells of `sin θ` and `cos θ` on the piece, up to `loss/Δ`, and the number of left ends. -/
def cellOK (m w n D Δ A B r q p count loss : ℕ) : Bool :=
  Nat.ble (Nat.succ A) B && (Nat.ble B D &&
  (Nat.ble (r*Δ*(D*D+A*A)) (2*D*A*(m*Δ) + loss*m*(D*D+A*A)) &&
  (Nat.ble (2*D*B*(m*Δ)) (((r+1)*Δ + loss*m)*(D*D+B*B)) &&
  (Nat.ble (q*Δ*(D*D+B*B) + B*B*(m*Δ)) (D*D*(m*Δ) + loss*m*(D*D+B*B)) &&
  (Nat.ble (D*D*(m*Δ)) (((q+1)*Δ + loss*m)*(D*D+A*A) + A*A*(m*Δ)) &&
  (Nat.ble (m*w*(D*D+A*A) + m*(A*A)) (count*(D*D+A*A) + m*(D*D + 2*D*A)) &&
  (Nat.ble (count + p) (n+1) && (Nat.ble r p && Nat.ble q p))))))))

/-- All pieces, one after the other from `A/D` on. -/
def run (m w n K D Δ : ℕ) (F M : ℕ → ℕ) : ℕ → List Piece → Bool
  | _, [] => true
  | A, c :: cs => cellOK m w n D Δ A c.B c.r c.q c.p c.count c.loss &&
      (upto c.count (rowOK m K c.loss F M c.r c.q c.p (D*D+A*A) (D*D+A*c.B) (D*D+c.B*c.B) (D*D-A*A) (D*D-A*c.B) (D*D-c.B*c.B)
          (2*D*A) (D*(A+c.B)) (2*D*c.B)) &&
        run m w n K D Δ F M c.B cs)

/-- Where the pieces end. -/
def finish : ℕ → List Piece → ℕ
  | A, [] => A
  | _, c :: cs => finish c.B cs

/-! ### What they prove -/

noncomputable section

/-- `cos θ` and `sin θ` from `t = tan (θ/2)`. -/
def cosine (t : ℝ) : ℝ := (1 - t^2)/(1 + t^2)
def sine (t : ℝ) : ℝ := 2*t/(1 + t^2)

/-- The price at every left end `i/m` that fits is at least 1, at the angle given by `t`. -/
def Good (m w n U : ℕ) (a : ℕ → ℝ) (t : ℝ) : Prop :=
  ∀ i : ℕ, (i:ℝ)/m + (cosine t + sine t) ≤ w → (U:ℝ) * (cosine t * sine t) ≤ lines m n a (cosine t) (sine t) ((i:ℝ)/m)

theorem and_split {x y : Bool} (h : (x && y) = true) : x = true ∧ y = true := by
  rwa [Bool.and_eq_true] at h

theorem real_ble {x y : ℕ} (h : Nat.ble x y = true) : (x:ℝ) ≤ (y:ℝ) := Nat.cast_le.mpr (Nat.le_of_ble_eq_true h)

/-- The tables are prefix sums. -/
theorem table_pre {m n U : ℕ} {T F M : ℕ → ℕ} (h : tableOK m n U T F M = true) :
    ∀ k ≤ n, pre (fun j => (T j : ℝ)) k = F k ∧ mom (fun j => (T j : ℝ)) k = M k := by
  obtain ⟨hT, h⟩ := and_split h
  obtain ⟨hF, h⟩ := and_split h
  obtain ⟨hM, h⟩ := and_split h
  obtain ⟨steps, _⟩ := and_split h
  have T0 : T 0 = 0 := Nat.eq_of_beq_eq_true hT
  have F0 : F 0 = 0 := Nat.eq_of_beq_eq_true hF
  have M0 : M 0 = 0 := Nat.eq_of_beq_eq_true hM
  intro k
  induction k with
  | zero =>
    intro _
    constructor
    · first
        | (unfold pre; rw [Finset.sum_range_one, T0, F0]; done)
        | (simp [pre, T0, F0]; done)
    · first
        | (unfold mom; rw [Finset.sum_range_one, T0, M0, Nat.cast_zero, mul_zero]; done)
        | (simp [mom, T0, M0]; done)
  | succ k ih =>
    intro le
    obtain ⟨sumF, sumM⟩ := ih (by omega)
    obtain ⟨stepF, stepM⟩ := and_split (upto_spec steps k (by omega))
    have nextF : F (k+1) = F k + T (k+1) := Nat.eq_of_beq_eq_true stepF
    have nextM : M (k+1) = M k + (k+1) * T (k+1) := Nat.eq_of_beq_eq_true stepM
    constructor
    · have form : pre (fun j => (T j : ℝ)) (k+1) = pre (fun j => (T j : ℝ)) k + (T (k+1) : ℝ) := by
        unfold pre
        exact Finset.sum_range_succ _ _
      rw [form, sumF, nextF, Nat.cast_add]
    · have form : mom (fun j => (T j : ℝ)) (k+1) = mom (fun j => (T j : ℝ)) k + ((k+1 : ℕ):ℝ) * (T (k+1) : ℝ) := by
        unfold mom
        exact Finset.sum_range_succ _ _
      rw [form, sumM, nextM]
      push_cast <;> ring

theorem table_symm {m n U : ℕ} {T F M : ℕ → ℕ} (h : tableOK m n U T F M = true) : ∀ j ≤ n, T (n - j) = T j := by
  obtain ⟨_, h⟩ := and_split h
  obtain ⟨_, h⟩ := and_split h
  obtain ⟨_, h⟩ := and_split h
  obtain ⟨_, h⟩ := and_split h
  obtain ⟨sym, _⟩ := and_split h
  exact fun j le => Nat.eq_of_beq_eq_true (upto_spec sym j (Nat.lt_succ_of_le le))

theorem table_upright {m n U : ℕ} {T F M : ℕ → ℕ} (h : tableOK m n U T F M = true) : ∀ i < n - m, F i + U ≤ F (i+m) := by
  obtain ⟨_, h⟩ := and_split h
  obtain ⟨_, h⟩ := and_split h
  obtain ⟨_, h⟩ := and_split h
  obtain ⟨_, h⟩ := and_split h
  obtain ⟨_, up⟩ := and_split h
  exact fun i less => Nat.le_of_ble_eq_true (upto_spec up i less)

/-- The five comparisons as facts about real numbers. -/
theorem five_real {K Xp Xn Y Yn Zn p0 p1 p2 n0 n1 n2 r0 r1 r2 : ℕ}
    (h : five K Xp Xn Y Yn Zn p0 p1 p2 n0 n1 n2 r0 r1 r2 = true) {A B D t : ℝ} (hAB : A < B) (hD : 0 < D)
    (t1 : A ≤ D*t) (t2 : D*t ≤ B)
    (hp0 : (p0:ℝ) = D*D + A*A) (hp1 : (p1:ℝ) = D*D + A*B) (hp2 : (p2:ℝ) = D*D + B*B)
    (hn0 : (n0:ℝ) = D*D - A*A) (hn1 : (n1:ℝ) = D*D - A*B) (hn2 : (n2:ℝ) = D*D - B*B)
    (hr0 : (r0:ℝ) = 2*D*A) (hr1 : (r1:ℝ) = D*(A+B)) (hr2 : (r2:ℝ) = 2*D*B) :
    (K:ℝ)*(2*t*(1-t^2)) ≤ ((Xp:ℝ)-Xn)*(1+t^2)^2 + ((Y:ℝ)-Yn)*((1-t^2)*(1+t^2)) + ((Y:ℝ)-Zn)*(2*t*(1+t^2)) := by
  obtain ⟨h0, h⟩ := and_split h
  obtain ⟨h1, h⟩ := and_split h
  obtain ⟨h2, h⟩ := and_split h
  obtain ⟨h3, h4⟩ := and_split h
  have g0 := real_ble h0
  have g1 := real_ble h1
  have g2 := real_ble h2
  have g3 := real_ble h3
  have g4 := real_ble h4
  simp only [k0, k1, k2, Nat.add_eq, Nat.mul_eq, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat] at g0 g1 g2 g3 g4
  exact quartic hAB hD t1 t2 hp0 hp1 hp2 hn0 hn1 hn2 hr0 hr1 hr2 g0 g1 g2 g3 g4

/-- One piece: every left end that fits is paid. -/
theorem piece_good {m w n U D Δ : ℕ} {T F M : ℕ → ℕ} (mpos : 0 < m) (Dpos : 0 < D) (Δpos : 0 < Δ)
    (sums : ∀ k ≤ n, pre (fun j => (T j : ℝ)) k = F k ∧ mom (fun j => (T j : ℝ)) k = M k)
    (small : 2*m*F n ≤ Δ) {A : ℕ} {c : Piece}
    (cell : cellOK m w n D Δ A c.B c.r c.q c.p c.count c.loss = true)
    (rows : upto c.count (rowOK m (m*U) c.loss F M c.r c.q c.p (D*D+A*A) (D*D+A*c.B) (D*D+c.B*c.B) (D*D-A*A) (D*D-A*c.B)
      (D*D-c.B*c.B) (2*D*A) (D*(A+c.B)) (2*D*c.B)) = true)
    {t : ℝ} (after : (A:ℝ) < D*t) (within : (D:ℝ)*t ≤ c.B) (sharp : (t+1)^2 ≤ 2) : Good m w n U (fun j => (T j : ℝ)) t := by
  obtain ⟨B, r, q, p, count, loss⟩ := c
  dsimp only at cell rows within
  obtain ⟨hAB, cell⟩ := and_split cell
  obtain ⟨hBD, cell⟩ := and_split cell
  obtain ⟨hr1, cell⟩ := and_split cell
  obtain ⟨hr2, cell⟩ := and_split cell
  obtain ⟨hq1, cell⟩ := and_split cell
  obtain ⟨hq2, cell⟩ := and_split cell
  obtain ⟨hcount, cell⟩ := and_split cell
  obtain ⟨hp, cell⟩ := and_split cell
  obtain ⟨hrp, hqp⟩ := and_split cell
  have AB : A < B := Nat.le_of_ble_eq_true hAB
  have BD : B ≤ D := Nat.le_of_ble_eq_true hBD
  have cp : count + p ≤ n + 1 := Nat.le_of_ble_eq_true hp
  have rp : r ≤ p := Nat.le_of_ble_eq_true hrp
  have qp : q ≤ p := Nat.le_of_ble_eq_true hqp
  have m0 : (0:ℝ) < m := Nat.cast_pos.mpr mpos
  have D0 : (0:ℝ) < D := Nat.cast_pos.mpr Dpos
  have Δ0 : (0:ℝ) < Δ := Nat.cast_pos.mpr Δpos
  have A0 : (0:ℝ) ≤ A := Nat.cast_nonneg A
  have AB' : (A:ℝ) < B := Nat.cast_lt.mpr AB
  have BD' : (B:ℝ) ≤ D := Nat.cast_le.mpr BD
  have AD' : (A:ℝ) ≤ D := by linarith
  have t0 : 0 < t := by
    by_contra neg
    have low : (D:ℝ)*t ≤ D*0 := mul_le_mul_of_nonneg_left (not_lt.mp neg) D0.le
    linarith only [low, after, A0]
  have t1 : t ≤ 1 := by
    by_contra big
    have more : (D:ℝ)*1 < D*t := mul_lt_mul_of_pos_left (not_le.mp big) D0
    linarith only [more, within, BD']
  have tt : t*t ≤ t*1 := mul_le_mul_of_nonneg_left t1 t0.le
  have pos : (0:ℝ) < 1 + t^2 := by positivity
  have posA : (0:ℝ) < D*D + A*A := by positivity
  have posB : (0:ℝ) < D*D + B*B := by positivity
  have mΔ : (0:ℝ) < m*Δ := mul_pos m0 Δ0
  have cosPos : 0 ≤ cosine t := div_nonneg (by linarith only [tt, t1]) pos.le
  have sinPos : 0 ≤ sine t := div_nonneg (by linarith only [t0]) pos.le
  -- the facts of the cell, for real numbers
  have er1 := real_ble hr1
  have er2 := real_ble hr2
  have eq1 := real_ble hq1
  have eq2 := real_ble hq2
  have ec := real_ble hcount
  simp only [Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat, Nat.cast_one] at er1 er2 eq1 eq2 ec
  obtain ⟨δ, hδ⟩ : ∃ δ : ℝ, δ = (loss:ℝ)/Δ := ⟨_, rfl⟩
  have δ0 : 0 ≤ δ := by rw [hδ]; positivity
  have h1 : (0:ℝ) ≤ D*t - A := by linarith only [after]
  have h2 : (0:ℝ) ≤ B - D*t := by linarith only [within]
  have At : (A:ℝ)*t ≤ A*1 := mul_le_mul_of_nonneg_left t1 A0
  have Bt : (B:ℝ)*t ≤ B*1 := mul_le_mul_of_nonneg_left t1 (Nat.cast_nonneg B)
  have h3 : (0:ℝ) ≤ D - A*t := by linarith only [At, AD']
  have h4 : (0:ℝ) ≤ D - B*t := by linarith only [Bt, BD']
  have h5 : (0:ℝ) ≤ B + D*t := by positivity
  have h6 : (0:ℝ) ≤ A + D*t := by positivity
  have sinA : 2*(D:ℝ)*A/(D*D + A*A) ≤ sine t := by
    unfold sine
    rw [div_le_div_iff₀ posA pos]
    linarith only [mul_nonneg h1 h3]
  have sinB : sine t ≤ 2*(D:ℝ)*B/(D*D + B*B) := by
    unfold sine
    rw [div_le_div_iff₀ pos posB]
    linarith only [mul_nonneg h2 h4]
  have cosB : ((D:ℝ)*D - B*B)/(D*D + B*B) ≤ cosine t := by
    unfold cosine
    rw [div_le_div_iff₀ posB pos]
    linarith only [mul_nonneg h2 h5]
  have cosA : cosine t ≤ ((D:ℝ)*D - A*A)/(D*D + A*A) := by
    unfold cosine
    rw [div_le_div_iff₀ pos posA]
    linarith only [mul_nonneg h1 h6]
  have r1 : (r:ℝ)/m - δ ≤ sine t := by
    refine le_trans ?_ sinA
    rw [hδ, div_sub_div _ _ m0.ne' Δ0.ne', div_le_div_iff₀ mΔ posA]
    linarith only [er1]
  have r2 : sine t ≤ ((r:ℝ)+1)/m + δ := by
    refine le_trans sinB ?_
    rw [hδ, div_add_div _ _ m0.ne' Δ0.ne', div_le_div_iff₀ posB mΔ]
    linarith only [er2]
  have q1 : (q:ℝ)/m - δ ≤ cosine t := by
    refine le_trans ?_ cosB
    rw [hδ, div_sub_div _ _ m0.ne' Δ0.ne', div_le_div_iff₀ mΔ posB]
    linarith only [eq1]
  have q2 : cosine t ≤ ((q:ℝ)+1)/m + δ := by
    refine le_trans cosA ?_
    rw [hδ, div_add_div _ _ m0.ne' Δ0.ne', div_le_div_iff₀ posA mΔ]
    linarith only [eq2]
  intro i fits
  -- only the listed left ends fit
  have listed : i < count := by
    by_contra big
    have big' : (count:ℝ) ≤ i := Nat.cast_le.mpr (not_lt.mp big)
    have grow : (((D:ℝ)*D - A*A) + 2*D*A)/(D*D + A*A) < cosine t + sine t := by
      have form : cosine t + sine t = (1 - t^2 + 2*t)/(1 + t^2) := by unfold cosine sine; rw [add_div]
      rw [form, div_lt_div_iff₀ posA pos]
      have wide : (0:ℝ) < 2*D - (D + A)*(1 + t) := by
        have step : ((D:ℝ) + A)*(1 + t) < D*(1 + t)*(1 + t) := by
          refine mul_lt_mul_of_pos_right ?_ (by linarith only [t0])
          linarith only [after]
        have top : (D:ℝ)*(t + 1)^2 ≤ D*2 := mul_le_mul_of_nonneg_left sharp D0.le
        linarith only [step, top]
      have h1' : (0:ℝ) < D*t - A := by linarith only [after]
      linarith only [mul_pos h1' wide]
    have cover : (w:ℝ) ≤ (count:ℝ)/m + (((D:ℝ)*D - A*A) + 2*D*A)/(D*D + A*A) := by
      rw [div_add_div _ _ m0.ne' posA.ne', le_div_iff₀ (mul_pos m0 posA)]
      linarith only [ec]
    have less : (count:ℝ)/m ≤ (i:ℝ)/m := div_le_div_of_nonneg_right big' m0.le
    linarith only [grow, cover, less, fits]
  have ip : i + p ≤ n := by omega
  have ir : i + r ≤ n := by omega
  have iq : i + q ≤ n := by omega
  have row := upto_spec rows i listed
  have nonneg : ∀ j, (0:ℝ) ≤ (fun j => (T j : ℝ)) j := fun j => Nat.cast_nonneg _
  have price := knot_lower (a := fun j => (T j : ℝ)) mpos nonneg cosPos sinPos δ0 ir iq ip r1 r2 q1 q2
  rw [(sums i (by omega)).1, (sums i (by omega)).2, (sums _ ir).1, (sums _ ir).2, (sums _ iq).1, (sums _ iq).2,
    (sums _ ip).1, (sums _ ip).2, (sums n le_rfl).1] at price
  have AA : A*A ≤ D*D := Nat.mul_le_mul (by omega) (by omega)
  have ABn : A*B ≤ D*D := Nat.mul_le_mul (by omega) BD
  have BBn : B*B ≤ D*D := Nat.mul_le_mul BD BD
  have poly := five_real row AB' D0 after.le within (by push_cast <;> ring) (by push_cast <;> ring) (by push_cast <;> ring)
    (by rw [Nat.cast_sub AA]; push_cast <;> ring) (by rw [Nat.cast_sub ABn]; push_cast <;> ring)
    (by rw [Nat.cast_sub BBn]; push_cast <;> ring)
    (by push_cast <;> ring) (by push_cast <;> ring) (by push_cast <;> ring)
  simp only [Nat.add_eq, Nat.mul_eq, Nat.cast_add, Nat.cast_mul] at poly
  -- what the inexact cells can cost
  have cost : 2*((m:ℝ)*δ*(F n : ℝ)) ≤ loss := by
    have bound : (2:ℝ)*m*(F n : ℝ) ≤ Δ := by exact_mod_cast small
    have value : 2*((m:ℝ)*δ*(F n : ℝ)) = (2*m*(F n : ℝ)) * loss / Δ := by rw [hδ]; ring
    have scaled : (2:ℝ)*m*(F n : ℝ) * (loss:ℝ) ≤ Δ * (loss:ℝ) := mul_le_mul_of_nonneg_right bound (Nat.cast_nonneg loss)
    rw [value, div_le_iff₀ Δ0]
    linarith only [scaled]
  have ecos : cosine t * (1 + t^2) = 1 - t^2 := by unfold cosine; exact div_mul_cancel₀ _ pos.ne'
  have esin : sine t * (1 + t^2) = 2*t := by unfold sine; exact div_mul_cancel₀ _ pos.ne'
  obtain ⟨X, hX⟩ : ∃ X : ℝ, X = (i:ℝ) * ((F i : ℝ) + F (i+p) - F (i+r) - F (i+q)) + M (i+r) + M (i+q) - M i - M (i+p) - loss := ⟨_, rfl⟩
  have scaled : (m:ℝ)*U*(cosine t * sine t) ≤
      X + m*((F (i+p) : ℝ) - F (i+q))*cosine t + m*((F (i+p) : ℝ) - F (i+r))*sine t := by
    refine le_of_mul_le_mul_right ?_ (by positivity : (0:ℝ) < (1 + t^2)^2)
    have left : (m:ℝ)*U*(cosine t * sine t) * (1 + t^2)^2 = (m:ℝ)*U*(2*t*(1 - t^2)) := by
      rw [← ecos, ← esin]; ring
    have right : (X + m*((F (i+p) : ℝ) - F (i+q))*cosine t + m*((F (i+p) : ℝ) - F (i+r))*sine t) * (1 + t^2)^2 =
        X*(1 + t^2)^2 + m*((F (i+p) : ℝ) - F (i+q))*((cosine t * (1 + t^2))*(1 + t^2))
          + m*((F (i+p) : ℝ) - F (i+r))*((sine t * (1 + t^2))*(1 + t^2)) := by ring
    rw [left, right, ecos, esin, hX]
    refine poly.trans (le_of_eq ?_)
    ring
  have final : (m:ℝ)*(U*(cosine t * sine t)) ≤ m * lines m n (fun j => (T j : ℝ)) (cosine t) (sine t) ((i:ℝ)/m) := by
    refine le_trans ?_ price
    rw [hX] at scaled
    linarith only [scaled, cost]
  exact le_of_mul_le_mul_left final m0

/-- A list of pieces: every angle on it is paid. -/
theorem run_good {m w n U D Δ : ℕ} {T F M : ℕ → ℕ} (mpos : 0 < m) (Dpos : 0 < D) (Δpos : 0 < Δ)
    (sums : ∀ k ≤ n, pre (fun j => (T j : ℝ)) k = F k ∧ mom (fun j => (T j : ℝ)) k = M k) (small : 2*m*F n ≤ Δ) :
    ∀ (list : List Piece) (A : ℕ), run m w n (m*U) D Δ F M A list = true → ∀ t : ℝ, (A:ℝ) < D*t →
      (D:ℝ)*t ≤ finish A list → (t+1)^2 ≤ 2 → Good m w n U (fun j => (T j : ℝ)) t
  | [], A, _, t, after, before, _ => absurd after (not_lt.mpr before)
  | c :: cs, A, h, t, after, before, sharp => by
    rw [run, Bool.and_eq_true, Bool.and_eq_true] at h
    obtain ⟨cell, rows, rest⟩ := h
    rcases le_or_gt ((D:ℝ)*t) (c.B:ℝ) with within | beyond
    · exact piece_good mpos Dpos Δpos sums small cell rows after within sharp
    · exact run_good mpos Dpos Δpos sums small cs c.B rest t beyond before sharp

/-- Every turned square, at every position. -/
theorem turned_price {m w U : ℕ} {T : ℕ → ℕ} (mpos : 0 < m) (symm : ∀ j ≤ m*w, T (m*w - j) = T j)
    (good : ∀ t : ℝ, 0 < t → (t+1)^2 ≤ 2 → Good m w (m*w) U (fun j => (T j : ℝ)) t) {C S : ℝ} (hC : 0 < C) (hS : 0 < S)
    (circle : C^2 + S^2 = 1) {e : ℝ} (left : 0 ≤ e) (right : e + (C + S) ≤ w) :
    (U:ℝ) * (C * S) ≤ lines m (m*w) (fun j => (T j : ℝ)) C S e := by
  have nonneg : ∀ j, (0:ℝ) ≤ (fun j => (T j : ℝ)) j := fun j => Nat.cast_nonneg _
  have symm' : ∀ j ≤ m*w, (fun j => (T j : ℝ)) (m*w - j) = (fun j => (T j : ℝ)) j := fun j le => by
    show ((T (m*w - j) : ℕ):ℝ) = ((T j : ℕ):ℝ)
    rw [symm j le]
  -- the case S ≤ C
  have main {C S : ℝ} (hC : 0 < C) (hS : 0 < S) (circle : C^2 + S^2 = 1) (le : S ≤ C) (right : e + (C + S) ≤ w) :
      (U:ℝ) * (C * S) ≤ lines m (m*w) (fun j => (T j : ℝ)) C S e := by
    have p1 : 0 < 1 + C := by linarith
    obtain ⟨t, ht⟩ : ∃ t, t = S/(1 + C) := ⟨_, rfl⟩
    have t0 : 0 < t := by rw [ht]; exact div_pos hS p1
    have eS : t*(1 + C) = S := by rw [ht]; exact div_mul_cancel₀ _ p1.ne'
    have sq : t^2*(1 + C) = 1 - C := by
      refine mul_right_cancel₀ p1.ne' ?_
      have expand : t^2*(1 + C)*(1 + C) = (t*(1 + C))^2 := by ring
      rw [expand, eS]
      linear_combination circle
    have pos : (0:ℝ) < 1 + t^2 := by positivity
    have vC : cosine t = C := by
      unfold cosine
      rw [div_eq_iff pos.ne']
      linear_combination (-1:ℝ) * sq
    have vS : sine t = S := by
      unfold sine
      rw [div_eq_iff pos.ne']
      have twice : (1 + C)*(1 + t^2) = 2 := by linear_combination sq
      rw [← eS]
      linear_combination (-t) * twice
    have sharp : (t+1)^2 ≤ 2 := by
      have e1 : sine t * (1 + t^2) = 2*t := by unfold sine; exact div_mul_cancel₀ _ pos.ne'
      have e2 : cosine t * (1 + t^2) = 1 - t^2 := by unfold cosine; exact div_mul_cancel₀ _ pos.ne'
      rw [vS] at e1
      rw [vC] at e2
      have e3 : S*(1 + t^2) ≤ C*(1 + t^2) := mul_le_mul_of_nonneg_right le pos.le
      linarith only [e1, e2, e3]
    have paid := good t t0 sharp
    unfold Good at paid
    rw [vC, vS] at paid
    exact all_positions mpos nonneg symm' hC.le hS.le paid left right
  rcases le_total S C with le | le
  · exact main hC hS circle le right
  · have turned := main hS hC (by linarith) le (by linarith)
    rw [lines_swap, mul_comm C S]
    exact turned

/-- **The check suffices.**  `g m = 60`; the weight on the line `x = (g j)/60 = j/m` is `T j / U`. -/
def rates (g n U : ℕ) (T : ℕ → ℕ) (k : ℕ) : ENNReal :=
  ∑ j ∈ Finset.range (n+1), if k = g*j then ENNReal.ofReal ((T j : ℝ)/U) else 0

theorem rates_sum {g m w U : ℕ} (sixty : g*m = 60) (T : ℕ → ℕ) (V : ℕ → ENNReal) :
    ∑ k ∈ Finset.range (60*w+1), rates g (m*w) U T k * V k =
      ∑ j ∈ Finset.range (m*w+1), ENNReal.ofReal ((T j : ℝ)/U) * V (g*j) := by
  unfold rates
  have gpos : 0 < g := by
    rcases Nat.eq_zero_or_pos g with zero | pos
    · rw [zero, Nat.zero_mul] at sixty; omega
    · exact pos
  calc ∑ k ∈ Finset.range (60*w+1), (∑ j ∈ Finset.range (m*w+1), if k = g*j then ENNReal.ofReal ((T j : ℝ)/U) else 0) * V k
      = ∑ k ∈ Finset.range (60*w+1), ∑ j ∈ Finset.range (m*w+1), (if k = g*j then ENNReal.ofReal ((T j : ℝ)/U) else 0) * V k :=
        Finset.sum_congr rfl fun k _ => Finset.sum_mul _ _ _
    _ = ∑ j ∈ Finset.range (m*w+1), ∑ k ∈ Finset.range (60*w+1), (if k = g*j then ENNReal.ofReal ((T j : ℝ)/U) else 0) * V k :=
        Finset.sum_comm
    _ = _ := by
      refine Finset.sum_congr rfl fun j hj => ?_
      have le : j ≤ m*w := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
      have mem : g*j ∈ Finset.range (60*w+1) := by
        refine Finset.mem_range.mpr (Nat.lt_succ_of_le ?_)
        calc g*j ≤ g*(m*w) := Nat.mul_le_mul_left g le
          _ = 60*w := by rw [← Nat.mul_assoc, sixty]
      rw [Finset.sum_eq_single (g*j)]
      · rw [if_pos rfl]
      · intro k _ ne
        rw [if_neg ne, zero_mul]
      · intro out
        exact absurd mem out

theorem cover_of_checks {g m w U : ℕ} (sixty : g*m = 60) (wpos : 2 ≤ w) (Upos : 0 < U) {T : ℕ → ℕ}
    (symm : ∀ j ≤ m*w, T (m*w - j) = T j)
    (upright : ∀ i < m*w - m, (U:ℝ) ≤ pre (fun j => (T j : ℝ)) (i+m) - pre (fun j => (T j : ℝ)) i)
    (good : ∀ t : ℝ, 0 < t → (t+1)^2 ≤ 2 → Good m w (m*w) U (fun j => (T j : ℝ)) t) :
    ∀ tile : USq, (∀ p ∈ tile.closedSet, 0 ≤ p 0 ∧ p 0 ≤ (w:ℝ)) →
      1 ≤ ∑ k ∈ Finset.range (60*w+1), rates g (m*w) U T k * (volume : Measure ℝ) {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet} := by
  intro tile inside
  have mpos : 0 < m := by
    rcases Nat.eq_zero_or_pos m with zero | pos
    · rw [zero, Nat.mul_zero] at sixty; omega
    · exact pos
  have m0 : (0:ℝ) < m := Nat.cast_pos.mpr mpos
  have U0 : (0:ℝ) < U := Nat.cast_pos.mpr Upos
  have line (j : ℕ) : ((g*j : ℕ):ℝ)/60 = (j:ℝ)/m := by
    have sixty' : (g:ℝ)*m = 60 := by exact_mod_cast sixty
    rw [← sixty', Nat.cast_mul]
    have g0 : (g:ℝ) ≠ 0 := by
      intro zero
      rw [zero, zero_mul] at sixty'
      norm_num at sixty'
    exact mul_div_mul_left _ _ g0
  rw [rates_sum sixty T (fun k => (volume : Measure ℝ) {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet})]
  have rename : ∑ j ∈ Finset.range (m*w+1), ENNReal.ofReal ((T j : ℝ)/U) *
        (volume : Measure ℝ) {y : ℝ | (![((g*j : ℕ):ℝ)/60, y] : Plane) ∈ tile.closedSet} =
      ∑ j ∈ Finset.range (m*w+1), ENNReal.ofReal ((T j : ℝ)/U) *
        (volume : Measure ℝ) {y : ℝ | (![(j:ℝ)/m, y] : Plane) ∈ tile.closedSet} :=
    Finset.sum_congr rfl fun j _ => by rw [line j]
  refine le_of_le_of_eq ?_ rename.symm
  obtain ⟨⟨pl, inl, el⟩, pr, inr, er⟩ := ends_mem tile
  have leftEnd := (inside pl inl).1
  have rightEnd := (inside pr inr).2
  rw [el] at leftEnd
  rw [er] at rightEnd
  have circle := Real.sin_sq_add_cos_sq tile.angle
  by_cases turned : Real.cos tile.angle ≠ 0 ∧ Real.sin tile.angle ≠ 0
  · -- turned
    obtain ⟨hc, hs⟩ := turned
    have C0 : 0 < |Real.cos tile.angle| := abs_pos.mpr hc
    have S0 : 0 < |Real.sin tile.angle| := abs_pos.mpr hs
    obtain ⟨C, hCdef⟩ : ∃ C, C = |Real.cos tile.angle| := ⟨_, rfl⟩
    obtain ⟨S, hSdef⟩ : ∃ S, S = |Real.sin tile.angle| := ⟨_, rfl⟩
    have unit : C^2 + S^2 = 1 := by rw [hCdef, hSdef, sq_abs, sq_abs]; linarith
    have price := turned_price mpos symm good (C := C) (S := S) (by rw [hCdef]; exact C0) (by rw [hSdef]; exact S0) unit
      (e := tile.x - (C + S)/2) (by rw [hCdef, hSdef]; exact leftEnd) (by rw [← hCdef, ← hSdef] at rightEnd; linarith)
    have CS : 0 < C*S := by rw [hCdef, hSdef]; exact mul_pos C0 S0
    have chord (j : ℕ) : ENNReal.ofReal ((T j : ℝ)/U * (trap C S ((j:ℝ)/m - (tile.x - (C + S)/2)) / (C*S))) ≤
        ENNReal.ofReal ((T j : ℝ)/U) * (volume : Measure ℝ) {y : ℝ | (![(j:ℝ)/m, y] : Plane) ∈ tile.closedSet} := by
      rw [ENNReal.ofReal_mul (by positivity)]
      refine mul_le_mul_of_nonneg_left ?_ bot_le
      rw [hCdef, hSdef]
      exact chord_volume tile ((j:ℝ)/m) hc hs
    calc (1:ENNReal) = ENNReal.ofReal 1 := ENNReal.ofReal_one.symm
      _ ≤ ENNReal.ofReal (∑ j ∈ Finset.range (m*w+1), (T j : ℝ)/U * (trap C S ((j:ℝ)/m - (tile.x - (C + S)/2)) / (C*S))) := by
        refine ENNReal.ofReal_le_ofReal ?_
        have form : ∑ j ∈ Finset.range (m*w+1), (T j : ℝ)/U * (trap C S ((j:ℝ)/m - (tile.x - (C + S)/2)) / (C*S)) =
            lines m (m*w) (fun j => (T j : ℝ)) C S (tile.x - (C + S)/2) / (U*(C*S)) := by
          unfold lines
          rw [Finset.sum_div]
          exact Finset.sum_congr rfl fun j _ => by rw [div_mul_div_comm]
        rw [form, le_div_iff₀ (mul_pos U0 CS), one_mul]
        exact price
      _ = ∑ j ∈ Finset.range (m*w+1), ENNReal.ofReal ((T j : ℝ)/U * (trap C S ((j:ℝ)/m - (tile.x - (C + S)/2)) / (C*S))) :=
        ENNReal.ofReal_sum_of_nonneg fun j _ => mul_nonneg (by positivity) (div_nonneg (trap_nonneg _ _ _) CS.le)
      _ ≤ _ := Finset.sum_le_sum fun j _ => chord j
  · -- upright
    have flat : Real.sin tile.angle = 0 ∨ Real.cos tile.angle = 0 := by
      by_contra none
      rw [not_or] at none
      exact turned ⟨none.2, none.1⟩
    have unitOf (v : ℝ) (h : v^2 = 1) : |v| = 1 := by
      have low := abs_nonneg v
      have split : (|v| - 1)*(|v| + 1) = 0 := by linear_combination sq_abs v + h
      rcases mul_eq_zero.mp split with one | one
      · linarith only [one]
      · exfalso; linarith only [one, low]
    have total : |Real.cos tile.angle| + |Real.sin tile.angle| = 1 := by
      rcases flat with zero | zero
      · have value := unitOf (Real.cos tile.angle) (by rw [zero] at circle; linarith only [circle])
        rw [value, zero, abs_zero, add_zero]
      · have value := unitOf (Real.sin tile.angle) (by rw [zero] at circle; linarith only [circle])
        rw [value, zero, abs_zero, zero_add]
    rw [total] at leftEnd rightEnd
    have full (X : ℝ) (near : |X - tile.x| ≤ 1/2) :
        (1:ENNReal) ≤ (volume : Measure ℝ) {y : ℝ | (![X, y] : Plane) ∈ tile.closedSet} := by
      have sub : Icc (tile.y - 1/2) (tile.y + 1/2) ⊆ {y : ℝ | (![X, y] : Plane) ∈ tile.closedSet} := by
        intro y hy
        have low : tile.y - 1/2 ≤ y := hy.1
        have high : y ≤ tile.y + 1/2 := hy.2
        have near' : |y - tile.y| ≤ 1/2 := abs_le.mpr ⟨by linarith, by linarith⟩
        have hu : tile.u ![X, y] = (X - tile.x)*Real.cos tile.angle + (y - tile.y)*Real.sin tile.angle := rfl
        have hv : tile.v ![X, y] = -(X - tile.x)*Real.sin tile.angle + (y - tile.y)*Real.cos tile.angle := rfl
        have sinle := abs_nonneg (Real.sin tile.angle)
        have cosle := abs_nonneg (Real.cos tile.angle)
        have mix (v1 v2 c s : ℝ) (h1 : |v1| ≤ 1/2) (h2 : |v2| ≤ 1/2) (sum : |c| + |s| = 1) : |v1*c + v2*s| ≤ 1/2 := by
          calc |v1*c + v2*s| ≤ |v1*c| + |v2*s| := by first | exact abs_add_le _ _ | exact abs_add _ _
            _ = |v1| * |c| + |v2| * |s| := by rw [abs_mul, abs_mul]
            _ ≤ 1/2 * |c| + 1/2 * |s| := add_le_add (mul_le_mul_of_nonneg_right h1 (abs_nonneg c))
                (mul_le_mul_of_nonneg_right h2 (abs_nonneg s))
            _ = 1/2 := by rw [← mul_add, sum, mul_one]
        show (![X, y] : Plane) ∈ tile.closedSet
        rw [USq.mem_closedSet, hu, hv]
        refine ⟨mix _ _ _ _ near near' total, mix _ _ _ _ ?_ near' (by rw [add_comm]; exact total)⟩
        rw [abs_neg]; exact near
      calc (1:ENNReal) = ENNReal.ofReal ((tile.y + 1/2) - (tile.y - 1/2)) := by
            have : (tile.y + 1/2) - (tile.y - 1/2) = 1 := by ring
            rw [this, ENNReal.ofReal_one]
        _ = (volume : Measure ℝ) (Icc (tile.y - 1/2) (tile.y + 1/2)) := Real.volume_Icc.symm
        _ ≤ _ := measure_mono sub
    -- the m lines after `i/m`
    obtain ⟨i, less, start, stop⟩ : ∃ i : ℕ, i < m*w - m ∧ tile.x - 1/2 ≤ ((i:ℝ)+1)/m ∧ ((i:ℝ) + m)/m ≤ tile.x + 1/2 := by
      have wide : m*w - m = m*(w-1) := by
        first
          | exact (Nat.mul_sub_one m w).symm
          | rw [Nat.mul_sub, Nat.mul_one]
          | rw [Nat.mul_sub_le, Nat.mul_one]
      have room : (0:ℝ) ≤ m*(tile.x - 1/2) := mul_nonneg m0.le leftEnd
      obtain ⟨c, hc⟩ : ∃ c : ℕ, c = ⌈(m:ℝ)*(tile.x - 1/2)⌉₊ := ⟨_, rfl⟩
      have c1 : (m:ℝ)*(tile.x - 1/2) ≤ c := by rw [hc]; exact Nat.le_ceil _
      have c2 : (c:ℝ) < m*(tile.x - 1/2) + 1 := by rw [hc]; exact Nat.ceil_lt_add_one room
      have cast : ((w-1 : ℕ):ℝ) = (w:ℝ) - 1 := by rw [Nat.cast_sub (by omega : 1 ≤ w), Nat.cast_one]
      have c3 : c ≤ m*(w-1) := by
        rw [hc]
        refine Nat.ceil_le.mpr ?_
        rw [Nat.cast_mul, cast]
        exact mul_le_mul_of_nonneg_left (by linarith) m0.le
      have top : 0 < m*(w-1) := Nat.mul_pos mpos (by omega)
      rcases Nat.eq_zero_or_pos c with zero | positive
      · refine ⟨0, by omega, ?_, ?_⟩
        · rw [le_div_iff₀ m0]
          rw [zero, Nat.cast_zero] at c1
          push_cast
          linarith
        · rw [div_le_iff₀ m0]
          push_cast
          linarith only [room]
      · obtain ⟨i, rfl⟩ : ∃ i, c = i+1 := ⟨c-1, by omega⟩
        rw [Nat.cast_add, Nat.cast_one] at c1 c2
        refine ⟨i, by omega, ?_, ?_⟩
        · rw [le_div_iff₀ m0]; linarith
        · rw [div_le_iff₀ m0]; linarith
    have window : Finset.Ico (i+1) (i+m+1) ⊆ Finset.range (m*w+1) := by
      intro j hj
      rw [Finset.mem_Ico] at hj
      rw [Finset.mem_range]
      omega
    have each (j : ℕ) (hj : j ∈ Finset.Ico (i+1) (i+m+1)) : ENNReal.ofReal ((T j : ℝ)/U) ≤
        ENNReal.ofReal ((T j : ℝ)/U) * (volume : Measure ℝ) {y : ℝ | (![(j:ℝ)/m, y] : Plane) ∈ tile.closedSet} := by
      rw [Finset.mem_Ico] at hj
      have j1 : (i:ℝ) + 1 ≤ j := by exact_mod_cast hj.1
      have j2 : (j:ℝ) ≤ i + m := by exact_mod_cast (by omega : j ≤ i + m)
      have p1 : ((i:ℝ)+1)/m ≤ (j:ℝ)/m := div_le_div_of_nonneg_right j1 m0.le
      have p2 : (j:ℝ)/m ≤ ((i:ℝ) + m)/m := div_le_div_of_nonneg_right j2 m0.le
      calc ENNReal.ofReal ((T j : ℝ)/U) = ENNReal.ofReal ((T j : ℝ)/U) * 1 := (mul_one _).symm
        _ ≤ _ := mul_le_mul_of_nonneg_left (full _ (abs_le.mpr ⟨by linarith, by linarith⟩)) bot_le
    have sum : ∑ j ∈ Finset.Ico (i+1) (i+m+1), (T j : ℝ) = pre (fun j => (T j : ℝ)) (i+m) - pre (fun j => (T j : ℝ)) i := by
      have parts := Finset.sum_range_add_sum_Ico (fun j => (T j : ℝ)) (by omega : i+1 ≤ i+m+1)
      unfold pre
      linarith
    calc (1:ENNReal) = ENNReal.ofReal 1 := ENNReal.ofReal_one.symm
      _ ≤ ENNReal.ofReal (∑ j ∈ Finset.Ico (i+1) (i+m+1), (T j : ℝ)/U) := by
        refine ENNReal.ofReal_le_ofReal ?_
        rw [← Finset.sum_div, sum, le_div_iff₀ U0, one_mul]
        exact upright i less
      _ = ∑ j ∈ Finset.Ico (i+1) (i+m+1), ENNReal.ofReal ((T j : ℝ)/U) :=
        ENNReal.ofReal_sum_of_nonneg fun j _ => by positivity
      _ ≤ ∑ j ∈ Finset.Ico (i+1) (i+m+1), ENNReal.ofReal ((T j : ℝ)/U) *
          (volume : Measure ℝ) {y : ℝ | (![(j:ℝ)/m, y] : Plane) ∈ tile.closedSet} := Finset.sum_le_sum each
      _ ≤ _ := Finset.sum_le_sum_of_subset window

/-- The sum of the weights, in units of `1/U`. -/
theorem rates_total {g m w U total : ℕ} (sixty : g*m = 60) (Upos : 0 < U) {T : ℕ → ℕ}
    (value : pre (fun j => (T j : ℝ)) (m*w) = total) :
    (∑ k ∈ Finset.range (60*w+1), rates g (m*w) U T k) * (U : ENNReal) ≤ (total : ENNReal) := by
  have U0 : (0:ℝ) < U := Nat.cast_pos.mpr Upos
  have form := rates_sum (w := w) (U := U) sixty T (fun _ => 1)
  simp only [mul_one] at form
  have join : ∑ j ∈ Finset.range (m*w+1), ENNReal.ofReal ((T j : ℝ)/U) = ENNReal.ofReal (∑ j ∈ Finset.range (m*w+1), (T j : ℝ)/U) :=
    (ENNReal.ofReal_sum_of_nonneg fun j _ => div_nonneg (Nat.cast_nonneg _) U0.le).symm
  have sum : ∑ j ∈ Finset.range (m*w+1), (T j : ℝ) = total := value
  have whole : (total:ℝ)/U*U = total := div_mul_cancel₀ _ U0.ne'
  have positive : (0:ℝ) ≤ (total:ℝ)/U := div_nonneg (Nat.cast_nonneg _) U0.le
  refine le_of_eq ?_
  rw [form, join, ← Finset.sum_div, sum, ← ENNReal.ofReal_natCast U, ← ENNReal.ofReal_mul positive, whole, ENNReal.ofReal_natCast]

/-- A run that starts at 0 and ends beyond `√2 - 1` pays every angle. -/
theorem good_of_run {m w n U D Δ : ℕ} {T F M : ℕ → ℕ} (mpos : 0 < m) (Dpos : 0 < D) (Δpos : 0 < Δ)
    (table : tableOK m n U T F M = true) (small : Nat.ble (2*m*F n) Δ = true) {list : List Piece}
    (check : run m w n (m*U) D Δ F M 0 list = true)
    (far : Nat.ble (Nat.succ (2*D*D)) ((finish 0 list + D)*(finish 0 list + D)) = true) :
    ∀ t : ℝ, 0 < t → (t+1)^2 ≤ 2 → Good m w n U (fun j => (T j : ℝ)) t := by
  intro t t0 sharp
  have D0 : (0:ℝ) < D := Nat.cast_pos.mpr Dpos
  refine run_good mpos Dpos Δpos (table_pre table) (Nat.le_of_ble_eq_true small) list 0 check t ?_ ?_ sharp
  · rw [Nat.cast_zero]; exact mul_pos D0 t0
  · by_contra beyond
    have big := real_ble far
    simp only [Nat.succ_eq_add_one, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat, Nat.cast_one] at big
    have low : (0:ℝ) ≤ (finish 0 list : ℝ) := Nat.cast_nonneg _
    have step : ((finish 0 list : ℝ) + D)*((finish 0 list : ℝ) + D) ≤ (D*t + D)*(D*t + D) := by
      have less := not_le.mp beyond
      have Dt : (0:ℝ) < D*t := mul_pos D0 t0
      exact mul_le_mul (by linarith only [less]) (by linarith only [less]) (by linarith only [low, D0]) (by linarith only [Dt, D0])
    have top : (D:ℝ)*D*(t+1)^2 ≤ D*D*2 := mul_le_mul_of_nonneg_left sharp (mul_pos D0 D0).le
    linarith only [big, step, top]

/-- Everything in one statement: the checks give the cover and its total. -/
theorem lines_of_checks {g m w U : ℕ} {T F M : ℕ → ℕ} (sixty : g*m = 60) (wide : 2 ≤ w) (Upos : 0 < U)
    (table : tableOK m (m*w) U T F M = true)
    (good : ∀ t : ℝ, 0 < t → (t+1)^2 ≤ 2 → Good m w (m*w) U (fun j => (T j : ℝ)) t) :
    (∀ tile : USq, (∀ p ∈ tile.closedSet, 0 ≤ p 0 ∧ p 0 ≤ (w:ℝ)) → 1 ≤ ∑ k ∈ Finset.range (60*w+1),
        rates g (m*w) U T k * (volume : Measure ℝ) {y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ tile.closedSet}) ∧
      (∑ k ∈ Finset.range (60*w+1), rates g (m*w) U T k) * (U : ENNReal) ≤ (F (m*w) : ENNReal) := by
  have sums := table_pre table
  refine ⟨cover_of_checks sixty wide Upos (table_symm table) (fun i less => ?_) good, rates_total sixty Upos (sums _ le_rfl).1⟩
  have le := table_upright table i less
  rw [(sums i (by omega)).1, (sums (i+m) (by omega)).1]
  have cast : ((F i + U : ℕ):ℝ) ≤ ((F (i+m) : ℕ):ℝ) := Nat.cast_le.mpr le
  rw [Nat.cast_add] at cast
  linarith

#print axioms piece_good
#print axioms run_good
#print axioms cover_of_checks
#print axioms lines_of_checks

end

end SqPack.O1
