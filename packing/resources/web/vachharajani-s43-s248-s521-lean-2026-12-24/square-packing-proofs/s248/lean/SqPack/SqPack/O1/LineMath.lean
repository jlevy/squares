import SqPack.Basic

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# What vertical lines cut from a unit square

Weights `a j` on the lines `x = j/m`.  A unit square with `|cos| = C`, `|sin| = S`, left end at `e`, cuts from the line `x = e + D`
a chord of length `trap C S D / (C S)`.

* `chord_volume` : the chord is at least that long;
* `all_positions` : for symmetric weights, a lower bound of `lines` (the price times `C S`) at the left ends `i/m` holds at every
  position in the strip (between two events the price is concave in `e`);
* `knot_lower` : at a left end `i/m` the price is bounded below by an expression that is linear in `C` and `S`, with prefix sums of
  the weights as coefficients;
* `quartic` : such an expression, multiplied out in `t = tan (θ/2)`, is nonnegative on an interval if five numbers are.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

/-! ### The trapezoid -/

/-- `C S` times the chord at the distance `D` from the left end. -/
def trap (C S D : ℝ) : ℝ := max 0 (min (min S C) (min D (C + S - D)))

theorem trap_nonneg (C S D : ℝ) : 0 ≤ trap C S D := le_max_left _ _

theorem trap_swap (C S D : ℝ) : trap C S D = trap S C D := by
  unfold trap
  rw [min_comm S C, add_comm C S]

theorem trap_mirror (C S D : ℝ) : trap C S (C + S - D) = trap C S D := by
  unfold trap
  have back : C + S - (C + S - D) = D := by ring
  rw [back, min_comm (C + S - D) D]

theorem trap_eq {C S : ℝ} (hC : 0 ≤ C) (hS : 0 ≤ S) (D : ℝ) :
    trap C S D = max 0 (0 - D) - max 0 (S - D) - max 0 (C - D) + max 0 (C + S - D) := by
  have value (v : ℝ) (v0 : 0 ≤ v) (l1 : v ≤ S) (l2 : v ≤ C) (l3 : v ≤ D) (l4 : v ≤ C + S - D)
      (h : v = S ∨ v = C ∨ v = D ∨ v = C + S - D) : trap C S D = v := by
    have top : min (min S C) (min D (C + S - D)) = v := by
      refine le_antisymm ?_ (le_min (le_min l1 l2) (le_min l3 l4))
      rcases h with h | h | h | h
      · exact ((min_le_left _ _).trans (min_le_left _ _)).trans h.ge
      · exact ((min_le_left _ _).trans (min_le_right _ _)).trans h.ge
      · exact ((min_le_right _ _).trans (min_le_left _ _)).trans h.ge
      · exact ((min_le_right _ _).trans (min_le_right _ _)).trans h.ge
    unfold trap
    rw [top, max_eq_right v0]
  rcases le_total D 0 with low | low
  · have zero : trap C S D = 0 := max_eq_left ((min_le_right _ _).trans ((min_le_left _ _).trans low))
    have m1 : max 0 (0 - D) = 0 - D := max_eq_right (by linarith)
    have m2 : max 0 (S - D) = S - D := max_eq_right (by linarith)
    have m3 : max 0 (C - D) = C - D := max_eq_right (by linarith)
    have m4 : max 0 (C + S - D) = C + S - D := max_eq_right (by linarith)
    rw [zero, m1, m2, m3, m4]
    ring
  have m1 : max 0 (0 - D) = 0 := max_eq_left (by linarith)
  rcases le_total (C + S) D with high | high
  · have zero : trap C S D = 0 := max_eq_left ((min_le_right _ _).trans ((min_le_right _ _).trans (by linarith)))
    have m2 : max 0 (S - D) = 0 := max_eq_left (by linarith)
    have m3 : max 0 (C - D) = 0 := max_eq_left (by linarith)
    have m4 : max 0 (C + S - D) = 0 := max_eq_left (by linarith)
    rw [zero, m1, m2, m3, m4]
    ring
  have m4 : max 0 (C + S - D) = C + S - D := max_eq_right (by linarith)
  rcases le_total D S with s | s
  · have m2 : max 0 (S - D) = S - D := max_eq_right (by linarith)
    rcases le_total D C with c | c
    · have m3 : max 0 (C - D) = C - D := max_eq_right (by linarith)
      rw [value D low s c le_rfl (by linarith) (Or.inr (Or.inr (Or.inl rfl))), m1, m2, m3, m4]
      ring
    · have m3 : max 0 (C - D) = 0 := max_eq_left (by linarith)
      rw [value C hC (by linarith) le_rfl c (by linarith) (Or.inr (Or.inl rfl)), m1, m2, m3, m4]
      ring
  · have m2 : max 0 (S - D) = 0 := max_eq_left (by linarith)
    rcases le_total D C with c | c
    · have m3 : max 0 (C - D) = C - D := max_eq_right (by linarith)
      rw [value S hS le_rfl (by linarith) s (by linarith) (Or.inl rfl), m1, m2, m3, m4]
      ring
    · have m3 : max 0 (C - D) = 0 := max_eq_left (by linarith)
      rw [value (C + S - D) (by linarith) (by linarith) (by linarith) (by linarith) le_rfl
        (Or.inr (Or.inr (Or.inr rfl))), m1, m2, m3, m4]
      ring

theorem trap_mix {C S D0 D1 l : ℝ} (hC : 0 ≤ C) (hS : 0 ≤ S) (l0 : 0 ≤ l) (l1 : l ≤ 1)
    (cell : (D0 ≤ 0 ∧ D1 ≤ 0) ∨ (C + S ≤ D0 ∧ C + S ≤ D1) ∨ ((0 ≤ D0 ∧ D0 ≤ C + S) ∧ (0 ≤ D1 ∧ D1 ≤ C + S))) :
    (1 - l) * trap C S D0 + l * trap C S D1 ≤ trap C S ((1 - l) * D0 + l * D1) := by
  have l2 : 0 ≤ 1 - l := by linarith
  rcases cell with ⟨a, b⟩ | ⟨a, b⟩ | ⟨⟨a, a'⟩, b, b'⟩
  · have z0 : trap C S D0 = 0 := max_eq_left ((min_le_right _ _).trans ((min_le_left _ _).trans a))
    have z1 : trap C S D1 = 0 := max_eq_left ((min_le_right _ _).trans ((min_le_left _ _).trans b))
    rw [z0, z1, mul_zero, mul_zero, add_zero]
    exact trap_nonneg C S _
  · have z0 : trap C S D0 = 0 := max_eq_left ((min_le_right _ _).trans ((min_le_right _ _).trans (by linarith)))
    have z1 : trap C S D1 = 0 := max_eq_left ((min_le_right _ _).trans ((min_le_right _ _).trans (by linarith)))
    rw [z0, z1, mul_zero, mul_zero, add_zero]
    exact trap_nonneg C S _
  · obtain ⟨x0, h0⟩ : ∃ x0, x0 = min (min S C) (min D0 (C + S - D0)) := ⟨_, rfl⟩
    obtain ⟨x1, h1⟩ : ∃ x1, x1 = min (min S C) (min D1 (C + S - D1)) := ⟨_, rfl⟩
    have v0 : trap C S D0 = x0 := by
      rw [h0]; exact max_eq_right (le_min (le_min hS hC) (le_min a (by linarith)))
    have v1 : trap C S D1 = x1 := by
      rw [h1]; exact max_eq_right (le_min (le_min hS hC) (le_min b (by linarith)))
    have s0 : x0 ≤ S := by rw [h0]; exact (min_le_left _ _).trans (min_le_left _ _)
    have c0 : x0 ≤ C := by rw [h0]; exact (min_le_left _ _).trans (min_le_right _ _)
    have d0 : x0 ≤ D0 := by rw [h0]; exact (min_le_right _ _).trans (min_le_left _ _)
    have f0 : x0 ≤ C + S - D0 := by rw [h0]; exact (min_le_right _ _).trans (min_le_right _ _)
    have s1 : x1 ≤ S := by rw [h1]; exact (min_le_left _ _).trans (min_le_left _ _)
    have c1 : x1 ≤ C := by rw [h1]; exact (min_le_left _ _).trans (min_le_right _ _)
    have d1 : x1 ≤ D1 := by rw [h1]; exact (min_le_right _ _).trans (min_le_left _ _)
    have f1 : x1 ≤ C + S - D1 := by rw [h1]; exact (min_le_right _ _).trans (min_le_right _ _)
    rw [v0, v1]
    unfold trap
    refine le_trans (le_min (le_min ?_ ?_) (le_min ?_ ?_)) (le_max_right _ _)
    · linarith [mul_le_mul_of_nonneg_left s0 l2, mul_le_mul_of_nonneg_left s1 l0]
    · linarith [mul_le_mul_of_nonneg_left c0 l2, mul_le_mul_of_nonneg_left c1 l0]
    · linarith [mul_le_mul_of_nonneg_left d0 l2, mul_le_mul_of_nonneg_left d1 l0]
    · linarith [mul_le_mul_of_nonneg_left f0 l2, mul_le_mul_of_nonneg_left f1 l0]

/-! ### The chord -/

/-- The chord of a turned unit square on the line `x = X` is at least as long as the trapezoid says. -/
theorem chord_volume (tile : USq) (X : ℝ) (hc : Real.cos tile.angle ≠ 0) (hs : Real.sin tile.angle ≠ 0) :
    ENNReal.ofReal (trap |Real.cos tile.angle| |Real.sin tile.angle|
        (X - (tile.x - (|Real.cos tile.angle| + |Real.sin tile.angle|)/2)) / (|Real.cos tile.angle| * |Real.sin tile.angle|)) ≤
      (volume : Measure ℝ) {y : ℝ | (![X, y] : Plane) ∈ tile.closedSet} := by
  have circle := Real.sin_sq_add_cos_sq tile.angle
  obtain ⟨c, hcdef⟩ : ∃ c, c = Real.cos tile.angle := ⟨_, rfl⟩
  obtain ⟨s, hsdef⟩ : ∃ s, s = Real.sin tile.angle := ⟨_, rfl⟩
  rw [← hcdef] at hc circle ⊢
  rw [← hsdef] at hs circle ⊢
  have C0 : 0 < |c| := abs_pos.mpr hc
  have S0 : 0 < |s| := abs_pos.mpr hs
  have C1 : |c| ≠ 0 := C0.ne'
  have S1 : |s| ≠ 0 := S0.ne'
  have CS : 0 < |c| * |s| := mul_pos C0 S0
  have unit : c*c + s*s = 1 := by linear_combination circle
  obtain ⟨d, hd⟩ : ∃ d, d = X - tile.x := ⟨_, rfl⟩
  obtain ⟨P, hP⟩ : ∃ P, P = d*c/s := ⟨_, rfl⟩
  obtain ⟨Q, hQ⟩ : ∃ Q, Q = d*s/c := ⟨_, rfl⟩
  obtain ⟨A, hA⟩ : ∃ A, A = (1/2)/|s| := ⟨_, rfl⟩
  obtain ⟨B, hB⟩ : ∃ B, B = (1/2)/|c| := ⟨_, rfl⟩
  have cancel (v k : ℝ) (k0 : k ≠ 0) : k * (v/k) = v := by rw [mul_comm]; exact div_mul_cancel₀ v k0
  have eP : s * P = d*c := by rw [hP]; exact cancel _ _ hs
  have eQ : c * Q = d*s := by rw [hQ]; exact cancel _ _ hc
  have eA : |s| * A = 1/2 := by rw [hA]; exact cancel _ _ S1
  have eB : |c| * B = 1/2 := by rw [hB]; exact cancel _ _ C1
  have slabU (Y : ℝ) (h : |Y + P| ≤ A) : |d*c + Y*s| ≤ 1/2 := by
    have eq : d*c + Y*s = s * (Y + P) := by linear_combination (-1:ℝ) * eP
    rw [eq, abs_mul]
    calc |s| * |Y + P| ≤ |s| * A := mul_le_mul_of_nonneg_left h S0.le
      _ = 1/2 := eA
  have slabV (Y : ℝ) (h : |Y - Q| ≤ B) : |-d*s + Y*c| ≤ 1/2 := by
    have eq : -d*s + Y*c = c * (Y - Q) := by linear_combination eQ
    rw [eq, abs_mul]
    calc |c| * |Y - Q| ≤ |c| * B := mul_le_mul_of_nonneg_left h C0.le
      _ = 1/2 := eB
  obtain ⟨lo, hlo⟩ : ∃ lo, lo = max (-P - A) (Q - B) := ⟨_, rfl⟩
  obtain ⟨hi, hhi⟩ : ∃ hi, hi = min (-P + A) (Q + B) := ⟨_, rfl⟩
  have lo1 : -P - A ≤ lo := by rw [hlo]; exact le_max_left _ _
  have lo2 : Q - B ≤ lo := by rw [hlo]; exact le_max_right _ _
  have hi1 : hi ≤ -P + A := by rw [hhi]; exact min_le_left _ _
  have hi2 : hi ≤ Q + B := by rw [hhi]; exact min_le_right _ _
  have inside : Icc (tile.y + lo) (tile.y + hi) ⊆ {y : ℝ | (![X, y] : Plane) ∈ tile.closedSet} := by
    intro y hy
    have y1 : tile.y + lo ≤ y := hy.1
    have y2 : y ≤ tile.y + hi := hy.2
    have hu : tile.u ![X, y] = d*c + (y - tile.y)*s := by
      rw [hcdef, hsdef, hd]; rfl
    have hv : tile.v ![X, y] = -d*s + (y - tile.y)*c := by
      rw [hcdef, hsdef, hd]; rfl
    show (![X, y] : Plane) ∈ tile.closedSet
    rw [USq.mem_closedSet, hu, hv]
    exact ⟨slabU _ (abs_le.mpr ⟨by linarith, by linarith⟩), slabV _ (abs_le.mpr ⟨by linarith, by linarith⟩)⟩
  obtain ⟨D, hD⟩ : ∃ D, D = X - (tile.x - (|c| + |s|)/2) := ⟨_, rfl⟩
  have hDd : D = d + (|c| + |s|)/2 := by rw [hD, hd]; ring
  rw [← hD]
  obtain ⟨τ, hτ⟩ : ∃ τ, τ = min (min |s| |c|) (min D (|c| + |s| - D)) := ⟨_, rfl⟩
  have form : trap |c| |s| D = max 0 τ := by rw [hτ]; rfl
  rcases le_total τ 0 with neg | pos
  · rw [form, max_eq_left neg, zero_div, ENNReal.ofReal_zero]
    exact bot_le
  rw [form, max_eq_right pos]
  have τs : τ ≤ |s| := by rw [hτ]; exact (min_le_left _ _).trans (min_le_left _ _)
  have τc : τ ≤ |c| := by rw [hτ]; exact (min_le_left _ _).trans (min_le_right _ _)
  have τD : τ ≤ D := by rw [hτ]; exact (min_le_right _ _).trans (min_le_left _ _)
  have τF : τ ≤ |c| + |s| - D := by rw [hτ]; exact (min_le_right _ _).trans (min_le_right _ _)
  have τd : τ ≤ (|c| + |s|)/2 - |d| := by
    rcases abs_cases d with ⟨h, _⟩ | ⟨h, _⟩ <;> rw [h] <;> linarith
  obtain ⟨T, hT⟩ : ∃ T, T = τ/(|c| * |s|) := ⟨_, rfl⟩
  have eT : T * (|c| * |s|) = τ := by rw [hT]; exact div_mul_cancel₀ _ CS.ne'
  have ePQ : |P + Q| * (|c| * |s|) = |d| := by
    rw [← abs_mul c s, ← abs_mul]
    congr 1
    linear_combination c * eP + s * eQ + d * unit
  have t1 : T ≤ 2*A := by
    refine le_of_mul_le_mul_right ?_ CS
    have value : 2*A*(|c| * |s|) = |c| := by linear_combination 2*|c| * eA
    rw [eT, value]; exact τc
  have t2 : T ≤ 2*B := by
    refine le_of_mul_le_mul_right ?_ CS
    have value : 2*B*(|c| * |s|) = |s| := by linear_combination 2*|s| * eB
    rw [eT, value]; exact τs
  have t3 : T ≤ A + B - |P + Q| := by
    refine le_of_mul_le_mul_right ?_ CS
    have value : (A + B - |P + Q|)*(|c| * |s|) = (|c| + |s|)/2 - |d| := by
      linear_combination |c| * eA + |s| * eB - ePQ
    rw [eT, value]; exact τd
  have above := le_abs_self (P + Q)
  have below := neg_abs_le (P + Q)
  have long : lo + T ≤ hi := by
    have b1 : lo ≤ -P + A - T := by rw [hlo]; exact max_le (by linarith) (by linarith)
    have b2 : lo ≤ Q + B - T := by rw [hlo]; exact max_le (by linarith) (by linarith)
    rw [hhi]; exact le_min (by linarith) (by linarith)
  rw [← hT]
  calc ENNReal.ofReal T ≤ ENNReal.ofReal ((tile.y + hi) - (tile.y + lo)) := ENNReal.ofReal_le_ofReal (by linarith)
    _ = (volume : Measure ℝ) (Icc (tile.y + lo) (tile.y + hi)) := Real.volume_Icc.symm
    _ ≤ _ := measure_mono inside

/-- The leftmost and the rightmost point of a unit square. -/
theorem ends_mem (tile : USq) :
    (∃ p ∈ tile.closedSet, p 0 = tile.x - (|Real.cos tile.angle| + |Real.sin tile.angle|)/2) ∧
      ∃ p ∈ tile.closedSet, p 0 = tile.x + (|Real.cos tile.angle| + |Real.sin tile.angle|)/2 := by
  have half (v : ℝ) : ∃ a : ℝ, |a| ≤ 1/2 ∧ a*v = |v|/2 := by
    rcases abs_cases v with ⟨h, _⟩ | ⟨h, _⟩
    · exact ⟨1/2, by rw [abs_le]; constructor <;> norm_num, by rw [h]; ring⟩
    · exact ⟨-1/2, by rw [abs_le]; constructor <;> norm_num, by rw [h]; ring⟩
  obtain ⟨a, ha, ea⟩ := half (Real.cos tile.angle)
  obtain ⟨b, hb, eb⟩ := half (Real.sin tile.angle)
  constructor
  · refine ⟨![tile.x + (-a) * Real.cos tile.angle - b * Real.sin tile.angle,
      tile.y + (-a) * Real.sin tile.angle + b * Real.cos tile.angle],
      (USq.mem_closedSet_iff_exists _ _).mpr ⟨-a, b, by rw [abs_neg]; exact ha, hb, rfl, rfl⟩, ?_⟩
    show tile.x + (-a) * Real.cos tile.angle - b * Real.sin tile.angle = _
    linear_combination (-1:ℝ) * ea - eb
  · refine ⟨![tile.x + a * Real.cos tile.angle - (-b) * Real.sin tile.angle,
      tile.y + a * Real.sin tile.angle + (-b) * Real.cos tile.angle],
      (USq.mem_closedSet_iff_exists _ _).mpr ⟨a, -b, ha, by rw [abs_neg]; exact hb, rfl, rfl⟩, ?_⟩
    show tile.x + a * Real.cos tile.angle - (-b) * Real.sin tile.angle = _
    linear_combination ea + eb

/-! ### All lines together -/

/-- `C S` times the price of a unit square with its left end at `e`. -/
def lines (m n : ℕ) (a : ℕ → ℝ) (C S e : ℝ) : ℝ := ∑ j ∈ Finset.range (n+1), a j * trap C S ((j:ℝ)/m - e)

theorem lines_swap (m n : ℕ) (a : ℕ → ℝ) (C S e : ℝ) : lines m n a C S e = lines m n a S C e :=
  Finset.sum_congr rfl fun _ _ => by rw [trap_swap]

theorem lines_mirror {m w : ℕ} (mpos : 0 < m) {a : ℕ → ℝ} (symm : ∀ j ≤ m*w, a (m*w - j) = a j) (C S e : ℝ) :
    lines m (m*w) a C S ((w:ℝ) - (C + S) - e) = lines m (m*w) a C S e := by
  have m0 : (m:ℝ) ≠ 0 := Nat.cast_ne_zero.mpr mpos.ne'
  have flip := (Finset.sum_range_reflect
    (fun j : ℕ => a j * trap C S ((j:ℝ)/m - ((w:ℝ) - (C + S) - e))) (m*w+1)).symm
  refine flip.trans (Finset.sum_congr rfl fun j hj => ?_)
  have le : j ≤ m*w := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
  have idx : m*w + 1 - 1 - j = m*w - j := by omega
  have cast : ((m*w - j : ℕ) : ℝ) = (m:ℝ)*w - j := by rw [Nat.cast_sub le, Nat.cast_mul]
  have whole : (m:ℝ)*w/m = w := by rw [mul_comm, mul_div_assoc, div_self m0, mul_one]
  have arg : ((m*w - j : ℕ):ℝ)/m - ((w:ℝ) - (C + S) - e) = C + S - ((j:ℝ)/m - e) := by
    rw [cast, sub_div, whole]; ring
  show a (m*w + 1 - 1 - j) * trap C S (((m*w + 1 - 1 - j : ℕ):ℝ)/m - ((w:ℝ) - (C + S) - e)) = _
  rw [idx, symm j le, arg, trap_mirror]

/-- A lower bound at the left ends `i/m` is a lower bound at every position. -/
theorem all_positions {m w : ℕ} (mpos : 0 < m) {a : ℕ → ℝ} (nonneg : ∀ j, 0 ≤ a j)
    (symm : ∀ j ≤ m*w, a (m*w - j) = a j) {C S K : ℝ} (hC : 0 ≤ C) (hS : 0 ≤ S)
    (knots : ∀ i : ℕ, (i:ℝ)/m + (C + S) ≤ w → K ≤ lines m (m*w) a C S ((i:ℝ)/m))
    {e : ℝ} (left : 0 ≤ e) (right : e + (C + S) ≤ w) : K ≤ lines m (m*w) a C S e := by
  have m0 : (0:ℝ) < m := Nat.cast_pos.mpr mpos
  have m1 : (m:ℝ) ≠ 0 := m0.ne'
  obtain ⟨z, hz⟩ : ∃ z, z = C + S := ⟨_, rfl⟩
  obtain ⟨i, hi⟩ : ∃ i : ℕ, i = ⌊(m:ℝ)*e⌋₊ := ⟨_, rfl⟩
  obtain ⟨k, hk⟩ : ∃ k : ℕ, k = ⌊(m:ℝ)*((w:ℝ) - z - e)⌋₊ := ⟨_, rfl⟩
  have i1 : (i:ℝ) ≤ m*e := by rw [hi]; exact Nat.floor_le (mul_nonneg m0.le left)
  have i2 : (m:ℝ)*e < i + 1 := by rw [hi]; exact Nat.lt_floor_add_one _
  have k1 : (k:ℝ) ≤ m*((w:ℝ) - z - e) := by rw [hk]; exact Nat.floor_le (mul_nonneg m0.le (by linarith))
  have k2 : (m:ℝ)*((w:ℝ) - z - e) < k + 1 := by rw [hk]; exact Nat.lt_floor_add_one _
  have mono (x y : ℕ) (h : x ≤ y) : (x:ℝ)/m ≤ (y:ℝ)/m := by
    have cast : (x:ℝ) ≤ y := Nat.cast_le.mpr h
    exact div_le_div_of_nonneg_right cast m0.le
  have whole : (((m*w : ℕ)) : ℝ)/m = w := by rw [Nat.cast_mul, mul_comm, mul_div_assoc, div_self m1, mul_one]
  have I0 : (i:ℝ)/m ≤ e := by rw [div_le_iff₀ m0]; linarith
  have I1 : e ≤ ((i+1 : ℕ):ℝ)/m := by rw [le_div_iff₀ m0]; push_cast; linarith
  have J0 : (w:ℝ) - z - ((k+1 : ℕ):ℝ)/m ≤ e := by
    have h : (w:ℝ) - z - e ≤ ((k+1 : ℕ):ℝ)/m := by rw [le_div_iff₀ m0]; push_cast; linarith
    linarith
  have J1 : e ≤ (w:ℝ) - z - (k:ℝ)/m := by
    have h : (k:ℝ)/m ≤ (w:ℝ) - z - e := by rw [div_le_iff₀ m0]; linarith
    linarith
  have pos (x : ℕ) : (0:ℝ) ≤ (x:ℝ)/m := div_nonneg (Nat.cast_nonneg _) m0.le
  have atRight (x : ℕ) (fits : (x:ℝ)/m + z ≤ w) : K ≤ lines m (m*w) a C S ((w:ℝ) - z - (x:ℝ)/m) := by
    rw [hz] at fits ⊢
    rw [lines_mirror mpos symm]
    exact knots x fits
  have atLeft (x : ℕ) (fits : (x:ℝ)/m + z ≤ w) : K ≤ lines m (m*w) a C S ((x:ℝ)/m) := by
    rw [hz] at fits
    exact knots x fits
  obtain ⟨e0, he0⟩ : ∃ e0, e0 = max ((i:ℝ)/m) ((w:ℝ) - z - ((k+1 : ℕ):ℝ)/m) := ⟨_, rfl⟩
  obtain ⟨e1, he1⟩ : ∃ e1, e1 = min (((i+1 : ℕ):ℝ)/m) ((w:ℝ) - z - (k:ℝ)/m) := ⟨_, rfl⟩
  have e0I : (i:ℝ)/m ≤ e0 := by rw [he0]; exact le_max_left _ _
  have e0J : (w:ℝ) - z - ((k+1 : ℕ):ℝ)/m ≤ e0 := by rw [he0]; exact le_max_right _ _
  have e1I : e1 ≤ ((i+1 : ℕ):ℝ)/m := by rw [he1]; exact min_le_left _ _
  have e1J : e1 ≤ (w:ℝ) - z - (k:ℝ)/m := by rw [he1]; exact min_le_right _ _
  have low : e0 ≤ e := by rw [he0]; exact max_le I0 J0
  have high : e ≤ e1 := by rw [he1]; exact le_min I1 J1
  have v0 : K ≤ lines m (m*w) a C S e0 := by
    rcases max_choice ((i:ℝ)/m) ((w:ℝ) - z - ((k+1 : ℕ):ℝ)/m) with h | h
    · rw [he0, h]; exact atLeft i (by linarith)
    · rw [← he0] at h
      rw [h]; exact atRight (k+1) (by linarith [pos i])
  have v1 : K ≤ lines m (m*w) a C S e1 := by
    rcases min_choice (((i+1 : ℕ):ℝ)/m) ((w:ℝ) - z - (k:ℝ)/m) with h | h
    · rw [← he1] at h
      rw [h]; exact atLeft (i+1) (by linarith [pos k])
    · rw [← he1] at h
      rw [h]; exact atRight k (by linarith)
  rcases eq_or_lt_of_le (low.trans high) with same | less
  · have at0 : e = e0 := by linarith
    rw [at0]; exact v0
  have gap : 0 < e1 - e0 := by linarith
  have gap' : e1 - e0 ≠ 0 := gap.ne'
  obtain ⟨l, hl⟩ : ∃ l, l = (e - e0)/(e1 - e0) := ⟨_, rfl⟩
  have el : l * (e1 - e0) = e - e0 := by rw [hl]; exact div_mul_cancel₀ _ gap'
  have l0 : 0 ≤ l := by rw [hl]; exact div_nonneg (by linarith) gap.le
  have l1 : l ≤ 1 := by rw [hl, div_le_one gap]; linarith
  have comb : e = (1 - l)*e0 + l*e1 := by linear_combination (-1:ℝ) * el
  have mix : (1 - l) * lines m (m*w) a C S e0 + l * lines m (m*w) a C S e1 ≤ lines m (m*w) a C S e := by
    unfold lines
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
    refine Finset.sum_le_sum fun j hj => ?_
    have le : j ≤ m*w := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
    have arg : (j:ℝ)/m - e = (1 - l)*((j:ℝ)/m - e0) + l*((j:ℝ)/m - e1) := by linear_combination (-1:ℝ) * comb
    have cell : ((j:ℝ)/m - e0 ≤ 0 ∧ (j:ℝ)/m - e1 ≤ 0) ∨ (C + S ≤ (j:ℝ)/m - e0 ∧ C + S ≤ (j:ℝ)/m - e1) ∨
        ((0 ≤ (j:ℝ)/m - e0 ∧ (j:ℝ)/m - e0 ≤ C + S) ∧ (0 ≤ (j:ℝ)/m - e1 ∧ (j:ℝ)/m - e1 ≤ C + S)) := by
      rw [← hz]
      rcases Nat.lt_or_ge i j with after | before
      · have h1 := mono (i+1) j after
        rcases Nat.lt_or_ge (j + k) (m*w) with within | beyond
        · have h2 := mono (j + (k+1)) (m*w) (by omega)
          rw [whole, Nat.cast_add, add_div] at h2
          exact Or.inr (Or.inr ⟨⟨by linarith, by linarith⟩, by linarith, by linarith⟩)
        · have h2 := mono (m*w) (j + k) beyond
          rw [whole, Nat.cast_add, add_div] at h2
          exact Or.inr (Or.inl ⟨by linarith, by linarith⟩)
      · have h1 := mono j i before
        exact Or.inl ⟨by linarith, by linarith⟩
    have base := trap_mix hC hS l0 l1 cell
    rw [arg]
    calc (1 - l) * (a j * trap C S ((j:ℝ)/m - e0)) + l * (a j * trap C S ((j:ℝ)/m - e1))
        = a j * ((1 - l) * trap C S ((j:ℝ)/m - e0) + l * trap C S ((j:ℝ)/m - e1)) := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_left base (nonneg j)
  calc K = (1 - l)*K + l*K := by ring
    _ ≤ (1 - l) * lines m (m*w) a C S e0 + l * lines m (m*w) a C S e1 :=
      add_le_add (mul_le_mul_of_nonneg_left v0 (by linarith)) (mul_le_mul_of_nonneg_left v1 l0)
    _ ≤ _ := mix

/-! ### Prefix sums -/

/-- The weights of the lines `0 .. k`. -/
def pre (a : ℕ → ℝ) (k : ℕ) : ℝ := ∑ j ∈ Finset.range (k+1), a j
/-- The moments of the lines `0 .. k`. -/
def mom (a : ℕ → ℝ) (k : ℕ) : ℝ := ∑ j ∈ Finset.range (k+1), (j:ℝ) * a j
/-- The weighted sum of the positive parts of `x - j/m`. -/
def ramp (m n : ℕ) (a : ℕ → ℝ) (x : ℝ) : ℝ := ∑ j ∈ Finset.range (n+1), a j * max 0 (x - (j:ℝ)/m)

theorem lines_ramp {m n : ℕ} {a : ℕ → ℝ} {C S : ℝ} (hC : 0 ≤ C) (hS : 0 ≤ S) (e : ℝ) :
    lines m n a C S e = ramp m n a e - ramp m n a (e + S) - ramp m n a (e + C) + ramp m n a (e + C + S) := by
  unfold lines ramp
  rw [← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun j _ => ?_
  have h1 : (0:ℝ) - ((j:ℝ)/m - e) = e - (j:ℝ)/m := by ring
  have h2 : S - ((j:ℝ)/m - e) = e + S - (j:ℝ)/m := by ring
  have h3 : C - ((j:ℝ)/m - e) = e + C - (j:ℝ)/m := by ring
  have h4 : C + S - ((j:ℝ)/m - e) = e + C + S - (j:ℝ)/m := by ring
  rw [trap_eq hC hS, h1, h2, h3, h4]
  ring

theorem ramp_form {m n k : ℕ} (le : k ≤ n) (a : ℕ → ℝ) (x : ℝ) :
    x * pre a k - mom a k / m = ∑ j ∈ Finset.range (n+1), if j ≤ k then a j * (x - (j:ℝ)/m) else 0 := by
  have same : (Finset.range (n+1)).filter (fun j => j ≤ k) = Finset.range (k+1) := by
    ext j
    simp only [Finset.mem_filter, Finset.mem_range]
    omega
  have cut : ∑ j ∈ Finset.range (k+1), a j * (x - (j:ℝ)/m) =
      ∑ j ∈ Finset.range (n+1), if j ≤ k then a j * (x - (j:ℝ)/m) else 0 := by
    rw [← same, Finset.sum_filter]
  rw [← cut]
  unfold pre mom
  rw [Finset.mul_sum, Finset.sum_div, ← Finset.sum_sub_distrib]
  exact Finset.sum_congr rfl fun j _ => by ring

theorem ramp_ge {m n k : ℕ} (le : k ≤ n) {a : ℕ → ℝ} (nonneg : ∀ j, 0 ≤ a j) (x : ℝ) :
    x * pre a k - mom a k / m ≤ ramp m n a x := by
  rw [ramp_form le]
  unfold ramp
  refine Finset.sum_le_sum fun j _ => ?_
  by_cases h : j ≤ k
  · rw [if_pos h]; exact mul_le_mul_of_nonneg_left (le_max_right _ _) (nonneg j)
  · rw [if_neg h]; exact mul_nonneg (nonneg j) (le_max_left _ _)

theorem ramp_le {m n k : ℕ} (mpos : 0 < m) (le : k ≤ n) {a : ℕ → ℝ} (nonneg : ∀ j, 0 ≤ a j) {x δ : ℝ} (hδ : 0 ≤ δ)
    (low : (k:ℝ)/m - δ ≤ x) (high : x ≤ ((k:ℝ)+1)/m + δ) :
    ramp m n a x ≤ x * pre a k - mom a k / m + δ * pre a n := by
  have m0 : (0:ℝ) < m := Nat.cast_pos.mpr mpos
  rw [ramp_form le]
  unfold ramp pre
  rw [Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun j _ => ?_
  by_cases h : j ≤ k
  · rw [if_pos h]
    have cast : (j:ℝ) ≤ k := Nat.cast_le.mpr h
    have less : (j:ℝ)/m ≤ (k:ℝ)/m := div_le_div_of_nonneg_right cast m0.le
    have top : max 0 (x - (j:ℝ)/m) ≤ x - (j:ℝ)/m + δ := max_le (by linarith) (by linarith)
    linarith [mul_le_mul_of_nonneg_left top (nonneg j)]
  · rw [if_neg h, zero_add]
    have cast : (k:ℝ) + 1 ≤ j := by exact_mod_cast Nat.lt_of_not_le h
    have less : ((k:ℝ)+1)/m ≤ (j:ℝ)/m := div_le_div_of_nonneg_right cast m0.le
    have top : max 0 (x - (j:ℝ)/m) ≤ δ := max_le hδ (by linarith)
    linarith [mul_le_mul_of_nonneg_left top (nonneg j)]

/-- The price at a left end `i/m`, bounded below by an expression linear in `C` and `S`. -/
theorem knot_lower {m n : ℕ} (mpos : 0 < m) {a : ℕ → ℝ} (nonneg : ∀ j, 0 ≤ a j) {C S δ : ℝ} (hC : 0 ≤ C) (hS : 0 ≤ S)
    (hδ : 0 ≤ δ) {i r q p : ℕ} (ir : i + r ≤ n) (iq : i + q ≤ n) (ip : i + p ≤ n)
    (r1 : (r:ℝ)/m - δ ≤ S) (r2 : S ≤ ((r:ℝ)+1)/m + δ) (q1 : (q:ℝ)/m - δ ≤ C) (q2 : C ≤ ((q:ℝ)+1)/m + δ) :
    (i:ℝ) * (pre a i + pre a (i+p) - pre a (i+r) - pre a (i+q)) + mom a (i+r) + mom a (i+q) - mom a i - mom a (i+p)
        + m * (pre a (i+p) - pre a (i+q)) * C + m * (pre a (i+p) - pre a (i+r)) * S - 2 * (m * δ * pre a n)
      ≤ m * lines m n a C S ((i:ℝ)/m) := by
  have m0 : (0:ℝ) < m := Nat.cast_pos.mpr mpos
  have m1 : (m:ℝ) ≠ 0 := m0.ne'
  have g1 := ramp_ge (m := m) (by omega : i ≤ n) nonneg ((i:ℝ)/m)
  have g4 := ramp_ge (m := m) ip nonneg ((i:ℝ)/m + C + S)
  have g2 := ramp_le (x := (i:ℝ)/m + S) mpos ir nonneg hδ (by push_cast; rw [add_div]; linarith)
    (by push_cast; rw [add_div, add_div]; rw [add_div] at r2; linarith)
  have g3 := ramp_le (x := (i:ℝ)/m + C) mpos iq nonneg hδ (by push_cast; rw [add_div]; linarith)
    (by push_cast; rw [add_div, add_div]; rw [add_div] at q2; linarith)
  have key : ((i:ℝ)/m * pre a i - mom a i / m) - (((i:ℝ)/m + S) * pre a (i+r) - mom a (i+r) / m + δ * pre a n)
      - (((i:ℝ)/m + C) * pre a (i+q) - mom a (i+q) / m + δ * pre a n)
      + (((i:ℝ)/m + C + S) * pre a (i+p) - mom a (i+p) / m) ≤ lines m n a C S ((i:ℝ)/m) := by
    rw [lines_ramp hC hS]
    linarith
  refine le_trans (le_of_eq ?_) (mul_le_mul_of_nonneg_left key m0.le)
  have cancel (v : ℝ) : (m:ℝ) * (v/m) = v := by rw [mul_comm]; exact div_mul_cancel₀ v m1
  linear_combination (-(pre a i) + pre a (i+r) + pre a (i+q) - pre a (i+p)) * cancel (i:ℝ) + cancel (mom a i) - cancel (mom a (i+r))
    - cancel (mom a (i+q)) + cancel (mom a (i+p))

/-! ### One polynomial of degree 4 on an interval -/

/-- Five numbers decide: `p`, `n`, `r` are the coefficients of `1 + t²`, `1 - t²`, `2 t` on the interval `[A/D, B/D]`. -/
theorem quartic {A B D t K Xp Xn Y Yn Zn p0 p1 p2 n0 n1 n2 r0 r1 r2 : ℝ} (hAB : A < B) (hD : 0 < D)
    (t1 : A ≤ D*t) (t2 : D*t ≤ B)
    (hp0 : p0 = D*D + A*A) (hp1 : p1 = D*D + A*B) (hp2 : p2 = D*D + B*B)
    (hn0 : n0 = D*D - A*A) (hn1 : n1 = D*D - A*B) (hn2 : n2 = D*D - B*B)
    (hr0 : r0 = 2*D*A) (hr1 : r1 = D*(A+B)) (hr2 : r2 = 2*D*B)
    (c0 : K*(r0*n0) + Xn*(p0*p0) + (Yn*(n0*p0) + Zn*(r0*p0)) ≤ Xp*(p0*p0) + Y*(n0*p0 + r0*p0))
    (c1 : K*(2*(r0*n1+r1*n0)) + Xn*(2*(p0*p1+p1*p0)) + (Yn*(2*(n0*p1+n1*p0)) + Zn*(2*(r0*p1+r1*p0))) ≤
      Xp*(2*(p0*p1+p1*p0)) + Y*(2*(n0*p1+n1*p0) + 2*(r0*p1+r1*p0)))
    (c2 : K*(r0*n2+4*(r1*n1)+r2*n0) + Xn*(p0*p2+4*(p1*p1)+p2*p0) + (Yn*(n0*p2+4*(n1*p1)+n2*p0) + Zn*(r0*p2+4*(r1*p1)+r2*p0)) ≤
      Xp*(p0*p2+4*(p1*p1)+p2*p0) + Y*(n0*p2+4*(n1*p1)+n2*p0 + (r0*p2+4*(r1*p1)+r2*p0)))
    (c3 : K*(2*(r1*n2+r2*n1)) + Xn*(2*(p1*p2+p2*p1)) + (Yn*(2*(n1*p2+n2*p1)) + Zn*(2*(r1*p2+r2*p1))) ≤
      Xp*(2*(p1*p2+p2*p1)) + Y*(2*(n1*p2+n2*p1) + 2*(r1*p2+r2*p1)))
    (c4 : K*(r2*n2) + Xn*(p2*p2) + (Yn*(n2*p2) + Zn*(r2*p2)) ≤ Xp*(p2*p2) + Y*(n2*p2 + r2*p2)) :
    K*(2*t*(1-t^2)) ≤ (Xp-Xn)*(1+t^2)^2 + (Y-Yn)*((1-t^2)*(1+t^2)) + (Y-Zn)*(2*t*(1+t^2)) := by
  obtain ⟨u, hu⟩ : ∃ u, u = B - D*t := ⟨_, rfl⟩
  obtain ⟨v, hv⟩ : ∃ v, v = D*t - A := ⟨_, rfl⟩
  obtain ⟨E, hE⟩ : ∃ E, E = D*(B-A) := ⟨_, rfl⟩
  have u0 : 0 ≤ u := by linarith
  have v0 : 0 ≤ v := by linarith
  have E0 : 0 < E := by rw [hE]; exact mul_pos hD (by linarith)
  have hP : p0*u^2 + 2*p1*u*v + p2*v^2 = E^2*(1+t^2) := by rw [hp0, hp1, hp2, hu, hv, hE]; ring
  have hN : n0*u^2 + 2*n1*u*v + n2*v^2 = E^2*(1-t^2) := by rw [hn0, hn1, hn2, hu, hv, hE]; ring
  have hR : r0*u^2 + 2*r1*u*v + r2*v^2 = E^2*(2*t) := by rw [hr0, hr1, hr2, hu, hv, hE]; ring
  have m0 : 0 ≤ u^4 := by positivity
  have m1 : 0 ≤ u^3*v := by positivity
  have m2 : 0 ≤ u^2*v^2 := by positivity
  have m3 : 0 ≤ u*v^3 := by positivity
  have m4 : 0 ≤ v^4 := by positivity
  have total : E^4 * ((Xp-Xn)*(1+t^2)^2 + (Y-Yn)*((1-t^2)*(1+t^2)) + (Y-Zn)*(2*t*(1+t^2)) - K*(2*t*(1-t^2))) =
      (Xp-Xn)*((p0*u^2 + 2*p1*u*v + p2*v^2)*(p0*u^2 + 2*p1*u*v + p2*v^2))
        + (Y-Yn)*((n0*u^2 + 2*n1*u*v + n2*v^2)*(p0*u^2 + 2*p1*u*v + p2*v^2))
        + (Y-Zn)*((r0*u^2 + 2*r1*u*v + r2*v^2)*(p0*u^2 + 2*p1*u*v + p2*v^2))
        - K*((r0*u^2 + 2*r1*u*v + r2*v^2)*(n0*u^2 + 2*n1*u*v + n2*v^2)) := by
    rw [hP, hN, hR]; ring
  have parts := add_le_add (add_le_add (add_le_add (add_le_add (mul_le_mul_of_nonneg_left c0 m0) (mul_le_mul_of_nonneg_left c1 m1))
    (mul_le_mul_of_nonneg_left c2 m2)) (mul_le_mul_of_nonneg_left c3 m3)) (mul_le_mul_of_nonneg_left c4 m4)
  have sum : 0 ≤ E^4 * ((Xp-Xn)*(1+t^2)^2 + (Y-Yn)*((1-t^2)*(1+t^2)) + (Y-Zn)*(2*t*(1+t^2)) - K*(2*t*(1-t^2))) := by
    rw [total]
    refine le_trans (sub_nonneg.mpr parts) (le_of_eq ?_)
    ring
  have positive : 0 < E^4 := by positivity
  have last : 0 ≤ (Xp-Xn)*(1+t^2)^2 + (Y-Yn)*((1-t^2)*(1+t^2)) + (Y-Zn)*(2*t*(1+t^2)) - K*(2*t*(1-t^2)) := by
    first
      | exact (mul_nonneg_iff_of_pos_left positive).mp sum
      | exact nonneg_of_mul_nonneg_right sum positive
      | exact nonneg_of_mul_nonneg_left sum positive
      | nlinarith [sum, positive]
  linarith

#print axioms chord_volume
#print axioms all_positions
#print axioms knot_lower
#print axioms quartic

end SqPack.O1
