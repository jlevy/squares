import Sq27.LeafRow
import Sq26Lean.Framework.Concentric

/-!
Geometry for the leaf test: unit squares as `S27Endpoint.Tile`s, quarter-turn representatives,
the frames of the two rows, and the closed anchor against the open middle square.
-/

namespace Sq27

open S27Endpoint Sq26

/-- The tile of the square with centre `c` and angle `θ`, with the axes `(cos θ, sin θ)`, `(-sin θ, cos θ)`. -/
noncomputable def tileOf (c : Pt) (θ : ℝ) : Tile := ⟨c.1, c.2, Real.cos θ, Real.sin θ⟩

theorem ucoord_eq (c : Pt) (θ : ℝ) (p : Pt) :
    ucoord c θ p = Real.cos θ * (p.1 - c.1) + Real.sin θ * (p.2 - c.2) := by
  simp only [ucoord]; ring

theorem vcoord_eq (c : Pt) (θ : ℝ) (p : Pt) :
    vcoord c θ p = -Real.sin θ * (p.1 - c.1) + Real.cos θ * (p.2 - c.2) := by
  simp only [vcoord]; ring

theorem mem_unitSquare_tileOf (c : Pt) (θ : ℝ) (p : Pt) :
    p ∈ unitSquare c θ ↔ (tileOf c θ).closed p.1 p.2 := by
  simp only [unitSquare, Set.mem_ofPred_eq, ucoord_eq, vcoord_eq, tileOf, Tile.closed]

theorem mem_openSquare_tileOf (c : Pt) (θ : ℝ) (p : Pt) :
    p ∈ openSquare c θ ↔ (tileOf c θ).inside p.1 p.2 := by
  simp only [openSquare, Set.mem_ofPred_eq, ucoord_eq, vcoord_eq, tileOf, Tile.inside]

/-- `(C, S)` is a quarter-turn representative of the angle `θ`: the pair of absolute values of the
coordinates in the frame `(C, S)`, `(-S, C)` equals that of the frame of `θ`, possibly swapped. -/
def RepOf (θ C S : ℝ) : Prop :=
  ∀ u v : ℝ,
    (|Real.cos θ * u + Real.sin θ * v| = |C * u + S * v| ∧
      |-Real.sin θ * u + Real.cos θ * v| = |-S * u + C * v|) ∨
    (|Real.cos θ * u + Real.sin θ * v| = |-S * u + C * v| ∧
      |-Real.sin θ * u + Real.cos θ * v| = |C * u + S * v|)

/-- A quarter-turn representative of the square of angle `θ`: axes `(C, S)`, `(-S, C)` with `C ≥ 0`
and `|S| = min |sin θ| |cos θ|`; the same square, as a set (closed and open). -/
theorem exists_rep (θ : ℝ) : ∃ C S : ℝ, C ^ 2 + S ^ 2 = 1 ∧ 0 ≤ C ∧
    |S| = min |Real.sin θ| |Real.cos θ| ∧ RepOf θ C S := by
  have h1 := Real.sin_sq_add_cos_sq θ
  unfold RepOf
  set s := Real.sin θ with hs
  set c := Real.cos θ with hc
  have eq1 {a b : ℝ} (h : a = b) : |a| = |b| := by rw [h]
  have eq2 {a b : ℝ} (h : a = -b) : |a| = |b| := abs_eq_abs.2 (Or.inr h)
  rcases le_total |s| |c| with hsc | hcs
  · rcases le_total 0 c with hc0 | hc0
    · refine ⟨c, s, by nlinarith, hc0, ?_, fun u v => Or.inl ⟨eq1 (by ring), eq1 (by ring)⟩⟩
      rw [min_eq_left hsc]
    · refine ⟨-c, -s, by nlinarith, by linarith, ?_, fun u v => Or.inl ⟨eq2 (by ring), eq2 (by ring)⟩⟩
      rw [abs_neg, min_eq_left hsc]
  · rcases le_total 0 s with hs0 | hs0
    · refine ⟨s, -c, by nlinarith, hs0, ?_, fun u v => Or.inr ⟨eq1 (by ring), eq2 (by ring)⟩⟩
      rw [abs_neg, min_eq_right hcs]
    · refine ⟨-s, c, by nlinarith, by linarith, ?_, fun u v => Or.inr ⟨eq2 (by ring), eq1 (by ring)⟩⟩
      rw [min_eq_right hcs]

theorem RepOf.closed {θ C S : ℝ} (hr : RepOf θ C S) (c : Pt) (p : Pt) :
    p ∈ unitSquare c θ ↔ (⟨c.1, c.2, C, S⟩ : Tile).closed p.1 p.2 := by
  rw [mem_unitSquare_tileOf]
  simp only [tileOf, Tile.closed]
  rcases hr (p.1 - c.1) (p.2 - c.2) with ⟨h1, h2⟩ | ⟨h1, h2⟩
  · rw [h1, h2]
  · rw [h1, h2, and_comm]

theorem RepOf.inside {θ C S : ℝ} (hr : RepOf θ C S) (c : Pt) (p : Pt) :
    p ∈ openSquare c θ ↔ (⟨c.1, c.2, C, S⟩ : Tile).inside p.1 p.2 := by
  rw [mem_openSquare_tileOf]
  simp only [tileOf, Tile.inside]
  rcases hr (p.1 - c.1) (p.2 - c.2) with ⟨h1, h2⟩ | ⟨h1, h2⟩
  · rw [h1, h2]
  · rw [h1, h2, and_comm]

/-! ### The frames of the two rows -/

/-- The tile in the frame of the row along the north wall: `(u, w) = (x - t1, T2 - y)`. -/
def frameN (t1 T2 : ℝ) (W : Tile) : Tile := ⟨W.x - t1, T2 - W.y, W.c, -W.s⟩

/-- The tile in the frame of the row along the east wall: `(u, w) = (y - t2, T1 - x)`. -/
def frameE (t2 T1 : ℝ) (W : Tile) : Tile := ⟨W.y - t2, T1 - W.x, W.c, W.s⟩

theorem frameN_closed (t1 T2 : ℝ) (W : Tile) (u w : ℝ) :
    (frameN t1 T2 W).closed u w ↔ W.closed (u + t1) (T2 - w) := by
  simp only [frameN, Tile.closed]
  have e1 : W.c * (u + t1 - W.x) + W.s * (T2 - w - W.y) =
      W.c * (u - (W.x - t1)) + -W.s * (w - (T2 - W.y)) := by ring
  have e2 : -W.s * (u + t1 - W.x) + W.c * (T2 - w - W.y) =
      -(-(-W.s) * (u - (W.x - t1)) + W.c * (w - (T2 - W.y))) := by ring
  rw [e1, e2, abs_neg]

theorem frameN_inside (t1 T2 : ℝ) (W : Tile) (u w : ℝ) :
    (frameN t1 T2 W).inside u w ↔ W.inside (u + t1) (T2 - w) := by
  simp only [frameN, Tile.inside]
  have e1 : W.c * (u + t1 - W.x) + W.s * (T2 - w - W.y) =
      W.c * (u - (W.x - t1)) + -W.s * (w - (T2 - W.y)) := by ring
  have e2 : -W.s * (u + t1 - W.x) + W.c * (T2 - w - W.y) =
      -(-(-W.s) * (u - (W.x - t1)) + W.c * (w - (T2 - W.y))) := by ring
  rw [e1, e2, abs_neg]

theorem frameE_closed (t2 T1 : ℝ) (W : Tile) (u w : ℝ) :
    (frameE t2 T1 W).closed u w ↔ W.closed (T1 - w) (u + t2) := by
  simp only [frameE, Tile.closed]
  have e1 : W.c * (T1 - w - W.x) + W.s * (u + t2 - W.y) =
      -(-W.s * (u - (W.y - t2)) + W.c * (w - (T1 - W.x))) := by ring
  have e2 : -W.s * (T1 - w - W.x) + W.c * (u + t2 - W.y) =
      W.c * (u - (W.y - t2)) + W.s * (w - (T1 - W.x)) := by ring
  rw [e1, e2, abs_neg, and_comm]

theorem frameE_inside (t2 T1 : ℝ) (W : Tile) (u w : ℝ) :
    (frameE t2 T1 W).inside u w ↔ W.inside (T1 - w) (u + t2) := by
  simp only [frameE, Tile.inside]
  have e1 : W.c * (T1 - w - W.x) + W.s * (u + t2 - W.y) =
      -(-W.s * (u - (W.y - t2)) + W.c * (w - (T1 - W.x))) := by ring
  have e2 : -W.s * (T1 - w - W.x) + W.c * (u + t2 - W.y) =
      W.c * (u - (W.y - t2)) + W.s * (w - (T1 - W.x)) := by ring
  rw [e1, e2, abs_neg, and_comm]

/-! ### The tip of the anchor -/

theorem tip_closed (F : Tile) (hu : F.c ^ 2 + F.s ^ 2 = 1) :
    F.closed (F.x + (F.c - F.s) / 2) (F.y + (F.s + F.c) / 2) := by
  simp only [Tile.closed]
  have e1 : F.c * (F.x + (F.c - F.s) / 2 - F.x) + F.s * (F.y + (F.s + F.c) / 2 - F.y) = 1 / 2 := by
    linear_combination (1 / 2) * hu
  have e2 : -F.s * (F.x + (F.c - F.s) / 2 - F.x) + F.c * (F.y + (F.s + F.c) / 2 - F.y) = 1 / 2 := by
    linear_combination (1 / 2) * hu
  rw [e1, e2]
  norm_num

/-! ### The middle square -/

/-- The middle square has axes at an angle with `|sin|, |cos| ≥ 0.59`.  Then there are `a, b` in
`[0.59, 0.81]` with `a² + b² = 1` such that every point outside the open square is `Outside a b` of
`S27Endpoint` relative to the centre (`dx = x_centre - p1`, `dy = y_centre - p2`). -/
theorem middle_ab {M : Tile} (hM : M.c ^ 2 + M.s ^ 2 = 1) (hc : 59 / 100 ≤ |M.c|)
    (hs : 59 / 100 ≤ |M.s|) :
    ∃ a b : ℝ, a ^ 2 + b ^ 2 = 1 ∧ a ∈ Set.Icc (59 / 100 : ℝ) (81 / 100) ∧
      b ∈ Set.Icc (59 / 100 : ℝ) (81 / 100) ∧
      ∀ p1 p2 : ℝ, ¬ M.inside p1 p2 → Outside a b (M.x - p1) (M.y - p2) := by
  have hc81 : |M.c| ≤ 81 / 100 := by
    have : |M.c| ^ 2 ≤ (81 / 100) ^ 2 := by
      rw [sq_abs]; nlinarith [sq_nonneg M.s, mul_self_nonneg (|M.s|), sq_abs M.s]
    nlinarith [abs_nonneg M.c]
  have hs81 : |M.s| ≤ 81 / 100 := by
    have : |M.s| ^ 2 ≤ (81 / 100) ^ 2 := by
      rw [sq_abs]; nlinarith [sq_nonneg M.c, sq_abs M.c, mul_self_nonneg (|M.c|)]
    nlinarith [abs_nonneg M.s]
  have key : ∀ a b : ℝ, a ^ 2 + b ^ 2 = 1 → a ∈ Set.Icc (59 / 100 : ℝ) (81 / 100) →
      b ∈ Set.Icc (59 / 100 : ℝ) (81 / 100) →
      (∀ dx dy : ℝ, (|a * dx - b * dy| = |M.c * dx + M.s * dy| ∧
          |b * dx + a * dy| = |M.s * dx - M.c * dy|) ∨
        (|a * dx - b * dy| = |M.s * dx - M.c * dy| ∧
          |b * dx + a * dy| = |M.c * dx + M.s * dy|)) →
      ∃ a b : ℝ, a ^ 2 + b ^ 2 = 1 ∧ a ∈ Set.Icc (59 / 100 : ℝ) (81 / 100) ∧
        b ∈ Set.Icc (59 / 100 : ℝ) (81 / 100) ∧
        ∀ p1 p2 : ℝ, ¬ M.inside p1 p2 → Outside a b (M.x - p1) (M.y - p2) := by
    intro a b hab ha hb hpair
    refine ⟨a, b, hab, ha, hb, fun p1 p2 hnot => ?_⟩
    intro ⟨h1, h2⟩
    apply hnot
    simp only [Tile.inside]
    have e1 : M.c * (p1 - M.x) + M.s * (p2 - M.y) = -(M.c * (M.x - p1) + M.s * (M.y - p2)) := by ring
    have e2 : -M.s * (p1 - M.x) + M.c * (p2 - M.y) = (M.s * (M.x - p1) - M.c * (M.y - p2)) := by ring
    rw [e1, e2, abs_neg]
    rcases hpair (M.x - p1) (M.y - p2) with ⟨q1, q2⟩ | ⟨q1, q2⟩
    · rw [q1] at h1; rw [q2] at h2
      exact ⟨h1, h2⟩
    · rw [q1] at h1; rw [q2] at h2
      exact ⟨h2, h1⟩
  have hs' := abs_le.1 (le_refl |M.s|)
  rcases le_total 0 M.s with s0 | s0 <;> rcases le_total 0 M.c with c0 | c0
  · -- s, c ≥ 0: a = s, b = c
    rw [abs_of_nonneg s0] at hs hs81
    rw [abs_of_nonneg c0] at hc hc81
    refine key M.s M.c (by linarith) ⟨hs, hs81⟩ ⟨hc, hc81⟩ (fun dx dy => Or.inr ⟨?_, ?_⟩)
    · ring_nf
    · ring_nf
  · -- s ≥ 0, c ≤ 0: a = -c, b = s
    rw [abs_of_nonneg s0] at hs hs81
    rw [abs_of_nonpos c0] at hc hc81
    refine key (-M.c) M.s (by nlinarith) ⟨hc, hc81⟩ ⟨hs, hs81⟩ (fun dx dy => Or.inl ⟨?_, ?_⟩)
    · rw [← abs_neg]; ring_nf
    · ring_nf
  · -- s ≤ 0, c ≥ 0: a = c, b = -s
    rw [abs_of_nonpos s0] at hs hs81
    rw [abs_of_nonneg c0] at hc hc81
    refine key M.c (-M.s) (by nlinarith) ⟨hc, hc81⟩ ⟨hs, hs81⟩ (fun dx dy => Or.inl ⟨?_, ?_⟩)
    · ring_nf
    · rw [← abs_neg]; ring_nf
  · -- s, c ≤ 0: a = -s, b = -c
    rw [abs_of_nonpos s0] at hs hs81
    rw [abs_of_nonpos c0] at hc hc81
    refine key (-M.s) (-M.c) (by nlinarith) ⟨hs, hs81⟩ ⟨hc, hc81⟩ (fun dx dy => Or.inr ⟨?_, ?_⟩)
    · rw [← abs_neg]; ring_nf
    · rw [← abs_neg]; ring_nf

/-! ### A closed tile against an open one -/

/-- If the interiors of `A` and `B` are disjoint, no point of the closed tile `A` lies in the open
tile `B`.  (The point is a limit of interior points of `A`, and `B` is open.) -/
theorem closed_not_inside {A B : Tile} (hdisj : ∀ p1 p2, A.inside p1 p2 → ¬ B.inside p1 p2)
    {p1 p2 : ℝ} (hp : A.closed p1 p2) : ¬ B.inside p1 p2 := by
  intro hB
  let γ : ℝ → ℝ × ℝ := fun ε => (p1 - ε * (p1 - A.x), p2 - ε * (p2 - A.y))
  have hcont : Continuous γ := by fun_prop
  have hopen : IsOpen {q : ℝ × ℝ | B.inside q.1 q.2} := by
    have h1 : IsOpen {q : ℝ × ℝ | |B.c * (q.1 - B.x) + B.s * (q.2 - B.y)| < 1 / 2} :=
      isOpen_lt (by fun_prop) continuous_const
    have h2 : IsOpen {q : ℝ × ℝ | |-B.s * (q.1 - B.x) + B.c * (q.2 - B.y)| < 1 / 2} :=
      isOpen_lt (by fun_prop) continuous_const
    exact h1.inter h2
  have h0 : γ 0 = (p1, p2) := by simp [γ]
  have hnhds : {q : ℝ × ℝ | B.inside q.1 q.2} ∈ nhds (γ 0) :=
    hopen.mem_nhds (by rw [h0]; exact hB)
  have hpre := hcont.continuousAt.preimage_mem_nhds hnhds
  obtain ⟨δ, hδ, hball⟩ := Metric.mem_nhds_iff.1 hpre
  have hε0 : 0 < min (δ / 2) (1 / 2 : ℝ) := lt_min (half_pos hδ) (by norm_num)
  have hεδ : min (δ / 2) (1 / 2 : ℝ) ∈ Metric.ball (0 : ℝ) δ := by
    rw [Metric.mem_ball, Real.dist_eq, sub_zero, abs_of_pos hε0]
    exact lt_of_le_of_lt (min_le_left _ _) (half_lt_self hδ)
  have hBε : B.inside (γ (min (δ / 2) (1 / 2))).1 (γ (min (δ / 2) (1 / 2))).2 := hball hεδ
  have hε12 : min (δ / 2) (1 / 2 : ℝ) ≤ 1 / 2 := min_le_right _ _
  have hAε : A.inside (γ (min (δ / 2) (1 / 2))).1 (γ (min (δ / 2) (1 / 2))).2 := by
    obtain ⟨h1, h2⟩ := hp
    set ε := min (δ / 2) (1 / 2 : ℝ)
    simp only [Tile.inside, γ]
    have e1 : A.c * (p1 - ε * (p1 - A.x) - A.x) + A.s * (p2 - ε * (p2 - A.y) - A.y) =
        (1 - ε) * (A.c * (p1 - A.x) + A.s * (p2 - A.y)) := by ring
    have e2 : -A.s * (p1 - ε * (p1 - A.x) - A.x) + A.c * (p2 - ε * (p2 - A.y) - A.y) =
        (1 - ε) * (-A.s * (p1 - A.x) + A.c * (p2 - A.y)) := by ring
    rw [e1, e2, abs_mul, abs_mul, abs_of_pos (by linarith : 0 < 1 - ε)]
    constructor <;> nlinarith [abs_nonneg (A.c * (p1 - A.x) + A.s * (p2 - A.y)),
      abs_nonneg (-A.s * (p1 - A.x) + A.c * (p2 - A.y))]
  exact hdisj _ _ hAε hBε

end Sq27
