import SqPack.T2.Opus.N43.Prog43
import SqPack.T2.Opus.Root43

/-! # The cut of `Prog43` removes only points of the region

`hullP p` = the convex hull of the corners of `p`. `carve_sound`: a point of `hullP p` that is not in the hull of `carve inn clo .. p` satisfies every
half-plane that the test `inn` implies strictly and the test `clo` weakly. The chord `s t` and the split of the corners are checked by the program
(orientation tests on natural numbers), so nothing about the order of the corners or the choice of the chord is assumed. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.N43.Sound43

open SqPack.T2.Opus.Rules43 (Vec dot)
open SqPack.T2.Opus.N43.Prog43
open SqPack.T2.Opus.Calculus43 (Places Refuted grid)

/-- An integer point as a point of the plane. -/
def up (z : Pt) : Vec := ((z.1 : ℝ) / 1000000, (z.2 : ℝ) / 1000000)

def corners (p : Poly) : Set Vec := {v | ∃ z ∈ p, v = up z}

def hullP (p : Poly) : Set Vec := convexHull ℝ (corners p)

theorem mem_hullP_of_mem {p : Poly} {z : Pt} (h : z ∈ p) : up z ∈ hullP p := subset_convexHull ℝ _ ⟨z, h, rfl⟩

theorem hullP_mono {p q : Poly} (h : ∀ z ∈ p, z ∈ q) : hullP p ⊆ hullP q := by
  refine convexHull_mono ?_
  rintro v ⟨z, hz, rfl⟩
  exact ⟨z, h z hz, rfl⟩

theorem hullP_nil : hullP [] = ∅ := by
  have e : corners [] = ∅ := by
    ext v
    constructor
    · rintro ⟨z, hz, _⟩
      simp at hz
    · intro h
      exact ((Set.mem_empty_iff_false _).mp h).elim
  unfold hullP
  rw [e, convexHull_empty]

theorem dot_lin (n : Vec) (s t : ℝ) (p q : Vec) : dot n (s • p + t • q) = s * dot n p + t * dot n q := by
  simp only [dot, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]; ring

/-- A half-plane test on the corners passes to the hull. -/
theorem hull_lt {p : Poly} {x n : Vec} {c : ℝ} (hx : x ∈ hullP p) (h : ∀ z ∈ p, dot n (up z) < c) : dot n x < c := by
  have conv : Convex ℝ {v : Vec | dot n v < c} := by
    intro a ha b hb s t hs ht hst
    simp only [Set.mem_setOf_eq] at ha hb ⊢
    rw [dot_lin]
    have one : s * c + t * c = c := by rw [← add_mul, hst, one_mul]
    rcases eq_or_lt_of_le hs with h0 | h0
    · have t1 : t = 1 := by linarith
      rw [← h0, t1]; linarith
    · linarith [mul_lt_mul_of_pos_left ha h0, mul_le_mul_of_nonneg_left hb.le ht]
  refine convexHull_min (t := {v : Vec | dot n v < c}) ?_ conv hx
  rintro v ⟨z, hz, rfl⟩
  exact h z hz

theorem hull_le {p : Poly} {x n : Vec} {c : ℝ} (hx : x ∈ hullP p) (h : ∀ z ∈ p, dot n (up z) ≤ c) : dot n x ≤ c := by
  have conv : Convex ℝ {v : Vec | dot n v ≤ c} := by
    intro a ha b hb s t hs ht hst
    simp only [Set.mem_setOf_eq] at ha hb ⊢
    rw [dot_lin]
    have one : s * c + t * c = c := by rw [← add_mul, hst, one_mul]
    linarith [mul_le_mul_of_nonneg_left ha hs, mul_le_mul_of_nonneg_left hb ht]
  refine convexHull_min (t := {v : Vec | dot n v ≤ c}) ?_ conv hx
  rintro v ⟨z, hz, rfl⟩
  exact h z hz

/-! ## 1. One chord -/

/-- Twice the signed area of `a b p`. -/
def area (a b p : Vec) : ℝ := (b.1 - a.1) * (p.2 - a.2) - (b.2 - a.2) * (p.1 - a.1)

theorem area_up (a b p : Pt) : area (up a) (up b) (up p) = ((pos a b p : ℝ) - (neg a b p : ℝ)) / 1000000 ^ 2 := by
  unfold area up pos neg
  push_cast
  ring

/-- `x` = a point of the hull of `A ∪ B`: it lies on a segment between the two hulls. -/
theorem two_parts {A B : Set Vec} {x : Vec} (hx : x ∈ convexHull ℝ (A ∪ B)) (hA : A.Nonempty) (hB : B.Nonempty) :
    ∃ a ∈ convexHull ℝ A, ∃ b ∈ convexHull ℝ B, ∃ s t : ℝ, 0 ≤ s ∧ 0 ≤ t ∧ s + t = 1 ∧ s • a + t • b = x := by
  rw [convexHull_union hA hB, mem_convexJoin] at hx
  obtain ⟨a, ha, b, hb, s, t, hs, ht, hst, e⟩ := hx
  exact ⟨a, ha, b, hb, s, t, hs, ht, hst, e⟩

/-- The crossing condition passes from the corners to the hulls: `area v k s ≥ 0` for all `v` in `A`, `k` in `B`. -/
theorem area_hull {A B : Set Vec} {s v k : Vec} (h : ∀ v ∈ A, ∀ k ∈ B, 0 ≤ area v k s) (hv : v ∈ convexHull ℝ A) (hk : k ∈ convexHull ℝ B) :
    0 ≤ area v k s := by
  have lin1 : ∀ (k : Vec), Convex ℝ {v : Vec | 0 ≤ area v k s} := by
    intro k a ha b hb r t hr ht hrt
    simp only [Set.mem_setOf_eq] at ha hb ⊢
    have e : area (r • a + t • b) k s = r * area a k s + t * area b k s := by
      unfold area
      simp only [Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
      have ht' : t = 1 - r := by linarith
      subst ht'; ring
    rw [e]; exact add_nonneg (mul_nonneg hr ha) (mul_nonneg ht hb)
  have lin2 : ∀ (v : Vec), Convex ℝ {k : Vec | 0 ≤ area v k s} := by
    intro v a ha b hb r t hr ht hrt
    simp only [Set.mem_setOf_eq] at ha hb ⊢
    have e : area v (r • a + t • b) s = r * area v a s + t * area v b s := by
      unfold area
      simp only [Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
      have ht' : t = 1 - r := by linarith
      subst ht'; ring
    rw [e]; exact add_nonneg (mul_nonneg hr ha) (mul_nonneg ht hb)
  have step : ∀ k ∈ B, 0 ≤ area v k s := fun k hk => convexHull_min (t := {v : Vec | 0 ≤ area v k s}) (fun v hv => h v hv k hk) (lin1 k) hv
  exact convexHull_min (t := {k : Vec | 0 ≤ area v k s}) step (lin2 v) hk

theorem area_hull_line {A : Set Vec} {s t v : Vec} (h : ∀ v ∈ A, area s t v < 0) (hv : v ∈ convexHull ℝ A) : area s t v < 0 := by
  have conv : Convex ℝ {v : Vec | area s t v < 0} := by
    intro a ha b hb r u hr hu hru
    simp only [Set.mem_setOf_eq] at ha hb ⊢
    have e : area s t (r • a + u • b) = r * area s t a + u * area s t b := by
      unfold area
      simp only [Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
      have hu' : u = 1 - r := by linarith
      subst hu'; ring
    rw [e]
    rcases eq_or_lt_of_le hr with h0 | h0
    · have u1 : u = 1 := by linarith
      rw [← h0, u1]; linarith
    · have k1 := mul_neg_of_pos_of_neg h0 ha
      have k2 : u * area s t b ≤ 0 := mul_nonpos_of_nonneg_of_nonpos hu hb.le
      linarith
  exact convexHull_min (t := {v : Vec | area s t v < 0}) h conv hv

theorem area_hull_ge {A : Set Vec} {s t v : Vec} (h : ∀ v ∈ A, 0 ≤ area s t v) (hv : v ∈ convexHull ℝ A) : 0 ≤ area s t v := by
  have conv : Convex ℝ {v : Vec | 0 ≤ area s t v} := by
    intro a ha b hb r u hr hu hru
    simp only [Set.mem_setOf_eq] at ha hb ⊢
    have e : area s t (r • a + u • b) = r * area s t a + u * area s t b := by
      unfold area
      simp only [Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
      have hu' : u = 1 - r := by linarith
      subst hu'; ring
    rw [e]; exact add_nonneg (mul_nonneg hr ha) (mul_nonneg hu hb)
  exact convexHull_min (t := {v : Vec | 0 ≤ area s t v}) h conv hv

theorem times_quot (a y : ℝ) (h : y ≠ 0) : y * (a / y) = a := by
  rw [mul_comm, div_mul_cancel₀ a h]

/-- A convex combination of three points. -/
theorem three_mem {C : Set Vec} (conv : Convex ℝ C) {k t s : Vec} {a b c : ℝ} (mk : k ∈ C) (mt : t ∈ C) (ms : s ∈ C)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (one : a + b + c = 1) : a • k + b • t + c • s ∈ C := by
  rcases eq_or_lt_of_le (add_nonneg ha hb) with y | y
  · have a0 : a = 0 := by linarith
    have b0 : b = 0 := by linarith
    have c1 : c = 1 := by linarith
    rw [a0, b0, c1]
    simpa using ms
  · have m1 := conv mk mt (div_nonneg ha y.le) (div_nonneg hb y.le) (by rw [← add_div, div_self y.ne'])
    have m2 := conv m1 ms y.le hc one
    have e : (a + b) • ((a / (a + b)) • k + (b / (a + b)) • t) = a • k + b • t := by
      rw [smul_add, smul_smul, smul_smul, times_quot _ _ y.ne', times_quot _ _ y.ne']
    rw [e] at m2
    exact m2

/-- **One chord.** `A` = the corners cut off, `B` = the corners kept, `s t` = the new edge; every segment between the two sides crosses the line `s t` inside the
segment `s t`. A point of the hull is in the hull of `B`, `s`, `t`, or it satisfies every half-plane that holds strictly on `A` and weakly at `s`, `t`. -/
theorem chord {A B : Set Vec} {s t x : Vec} (hA : A.Nonempty) (hB : B.Nonempty) (hx : x ∈ convexHull ℝ (A ∪ B))
    (out : ∀ v ∈ A, area s t v < 0) (inn : ∀ k ∈ B, 0 ≤ area s t k)
    (h1 : ∀ v ∈ A, ∀ k ∈ B, 0 ≤ area v k s) (h2 : ∀ v ∈ A, ∀ k ∈ B, area v k t ≤ 0) :
    x ∈ convexHull ℝ (B ∪ {s, t}) ∨ ∀ (n : Vec) (c : ℝ), (∀ v ∈ A, dot n v < c) → dot n s ≤ c → dot n t ≤ c → dot n x < c := by
  obtain ⟨v, hv, k, hk, r, u, hr, hu, hru, rfl⟩ := two_parts hx hA hB
  have lv := area_hull_line out hv
  have lk := area_hull_ge inn hk
  have a1 := area_hull h1 hv hk
  have a2 : area v k t ≤ 0 := by
    have q : 0 ≤ area k v t := by
      refine area_hull (A := B) (B := A) (s := t) ?_ hk hv
      intro k hk v hv
      have e : area k v t = -area v k t := by unfold area; ring
      rw [e]; linarith [h2 v hv k hk]
    have e : area k v t = -area v k t := by unfold area; ring
    linarith
  -- `D c = (area s t k) v - (area s t v) k = (area v k s) t - (area v k t) s`, with `D = area s t k - area s t v > 0`
  have D : 0 < area s t k - area s t v := by linarith
  have sum : area v k s - area v k t = area s t k - area s t v := by unfold area; ring
  have id1 : area s t k * v.1 - area s t v * k.1 = area v k s * t.1 - area v k t * s.1 := by unfold area; ring
  have id2 : area s t k * v.2 - area s t v * k.2 = area v k s * t.2 - area v k t * s.2 := by unfold area; ring
  have ux : area s t (r • v + u • k) = r * area s t v + u * area s t k := by
    unfold area
    simp only [Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
    have hu' : u = 1 - r := by linarith
    subst hu'; ring
  rcases le_or_gt 0 (r * area s t v + u * area s t k) with side | side
  · -- on the side that is kept: `x = α k + β t + γ s`, weights over `area s t k`
    left
    have conv := convex_convexHull ℝ (B ∪ {s, t})
    have ms : s ∈ convexHull ℝ (B ∪ {s, t}) := subset_convexHull ℝ _ (Or.inr (Or.inl rfl))
    have mt : t ∈ convexHull ℝ (B ∪ {s, t}) := subset_convexHull ℝ _ (Or.inr (Or.inr rfl))
    have mk : k ∈ convexHull ℝ (B ∪ {s, t}) := convexHull_mono Set.subset_union_left hk
    rcases eq_or_lt_of_le lk with z | z
    · -- `k` on the line: then `x = k`
      rw [← z, mul_zero, add_zero] at side
      have r0 : r = 0 := by
        by_contra ne
        have rp : 0 < r := lt_of_le_of_ne hr (Ne.symm ne)
        have := mul_neg_of_pos_of_neg rp lv
        linarith
      have u1 : u = 1 := by linarith
      rw [r0, u1, zero_smul, one_smul, zero_add]
      exact mk
    · have w0 : 0 ≤ (r * area s t v + u * area s t k) / area s t k := div_nonneg side z.le
      have w1 : 0 ≤ r * area v k s / area s t k := div_nonneg (mul_nonneg hr a1) z.le
      have w2 : 0 ≤ r * -area v k t / area s t k := div_nonneg (mul_nonneg hr (by linarith)) z.le
      have one : (r * area s t v + u * area s t k) / area s t k + r * area v k s / area s t k + r * -area v k t / area s t k = 1 := by
        rw [← add_div, ← add_div, div_eq_one_iff_eq z.ne']
        have hu' : u = 1 - r := by linarith
        subst hu'
        linear_combination r * sum
      have e : ((r * area s t v + u * area s t k) / area s t k) • k + (r * area v k s / area s t k) • t + (r * -area v k t / area s t k) • s =
          r • v + u • k := by
        have ne := z.ne'
        refine Prod.ext ?_ ?_
        · simp only [Prod.fst_add, Prod.smul_fst, smul_eq_mul]
          rw [div_mul_eq_mul_div, div_mul_eq_mul_div, div_mul_eq_mul_div, ← add_div, ← add_div, div_eq_iff ne]
          linear_combination -r * id1
        · simp only [Prod.snd_add, Prod.smul_snd, smul_eq_mul]
          rw [div_mul_eq_mul_div, div_mul_eq_mul_div, div_mul_eq_mul_div, ← add_div, ← add_div, div_eq_iff ne]
          linear_combination -r * id2
      rw [← e]
      exact three_mem conv mk mt ms w0 w1 w2 one
  · -- on the side that is cut off
    right
    intro n c hn hs ht
    have gv : dot n v < c := by
      have conv : Convex ℝ {v : Vec | dot n v < c} := by
        intro a ha b hb s t hs ht hst
        simp only [Set.mem_setOf_eq] at ha hb ⊢
        rw [dot_lin]
        have one : s * c + t * c = c := by rw [← add_mul, hst, one_mul]
        rcases eq_or_lt_of_le hs with h0 | h0
        · have t1 : t = 1 := by linarith
          rw [← h0, t1]; linarith
        · linarith [mul_lt_mul_of_pos_left ha h0, mul_le_mul_of_nonneg_left hb.le ht]
      exact convexHull_min (t := {v : Vec | dot n v < c}) hn conv hv
    rw [dot_lin]
    -- `lk (c - n v) - lv (c - n k) = a1 (c - n t) - a2 (c - n s) ≥ 0`
    have id3 : area s t k * dot n v - area s t v * dot n k = area v k s * dot n t - area v k t * dot n s := by
      unfold dot; linear_combination n.1 * id1 + n.2 * id2
    have g : 0 ≤ area s t k * (c - dot n v) - area s t v * (c - dot n k) := by
      have g1 := mul_nonneg a1 (sub_nonneg.mpr ht)
      have g2 := mul_nonneg (by linarith : 0 ≤ -area v k t) (sub_nonneg.mpr hs)
      have e : area s t k * (c - dot n v) - area s t v * (c - dot n k) = area v k s * (c - dot n t) + -area v k t * (c - dot n s) := by
        linear_combination -id3 - c * sum
      rw [e]; exact add_nonneg g1 g2
    have rpos : 0 < r := by
      rcases eq_or_lt_of_le hr with h0 | h0
      · exfalso
        rw [← h0] at side
        linarith [mul_nonneg hu lk]
      · exact h0
    -- `-lv (c - n x) = (−lv r − u lk)(c − n v) + u (lk (c − n v) − lv (c − n k))`
    have fin : 0 < -area s t v * (c - (r * dot n v + u * dot n k)) := by
      have p1 := mul_pos (by linarith : 0 < -(r * area s t v + u * area s t k)) (sub_pos.mpr gv)
      have p2 := mul_nonneg hu g
      have e : -area s t v * (c - (r * dot n v + u * dot n k)) = -(r * area s t v + u * area s t k) * (c - dot n v) +
          u * (area s t k * (c - dot n v) - area s t v * (c - dot n k)) := by
        have hu' : u = 1 - r := by linarith
        subst hu'; ring
      rw [e]; linarith
    by_contra no
    have k0 : c - (r * dot n v + u * dot n k) ≤ 0 := by linarith [not_lt.mp no]
    have k1 : 0 ≤ -area s t v * -(c - (r * dot n v + u * dot n k)) := mul_nonneg (by linarith) (by linarith)
    rw [mul_neg] at k1
    linarith

/-! ## 2. The program's cut -/

theorem pick_good {good : Pt → Bool} {cand : Nat → Pt} : ∀ {n r : Nat} {q : Pt}, pick good cand n r = some q → good q = true := by
  intro n
  induction n with
  | zero =>
    intro r q h
    have h' : (none : Option Pt) = some q := h
    cases h'
  | succ n ih =>
    intro r q h
    have h' : (if good (cand r) = true then some (cand r) else pick good cand n (if r = 0 then 1 else 2 * r)) = some q := h
    by_cases g : good (cand r) = true
    · rw [if_pos g] at h'
      have k := Option.some.inj h'
      rw [← k]; exact g
    · rw [if_neg g] at h'
      exact ih h'

theorem area_nonneg {a b p : Pt} (h : Nat.ble (neg a b p) (pos a b p) = true) : 0 ≤ area (up a) (up b) (up p) := by
  rw [area_up]
  have k : (neg a b p : ℝ) ≤ (pos a b p : ℝ) := by exact_mod_cast Nat.le_of_ble_eq_true h
  exact div_nonneg (by linarith) (by positivity)

theorem area_nonpos {a b p : Pt} (h : Nat.ble (pos a b p) (neg a b p) = true) : area (up a) (up b) (up p) ≤ 0 := by
  rw [area_up]
  have k : (pos a b p : ℝ) ≤ (neg a b p : ℝ) := by exact_mod_cast Nat.le_of_ble_eq_true h
  exact div_nonpos_of_nonpos_of_nonneg (by linarith) (by positivity)

theorem area_neg {a b p : Pt} (h : Nat.blt (pos a b p) (neg a b p) = true) : area (up a) (up b) (up p) < 0 := by
  rw [area_up]
  have k0 : pos a b p < neg a b p := Nat.le_of_ble_eq_true h
  have k : (pos a b p : ℝ) < (neg a b p : ℝ) := by exact_mod_cast k0
  exact div_neg_of_neg_of_pos (by linarith) (by positivity)

theorem getLastD_mem {l : List Pt} (h : l ≠ []) (a : Pt) : l.getLastD a ∈ l := by
  cases l with
  | nil => exact absurd rfl h
  | cons y ys => exact List.getLast_mem (List.cons_ne_nil y ys)

theorem headD_mem {l : List Pt} (h : l ≠ []) (a : Pt) : l.headD a ∈ l := by
  cases l with
  | nil => exact absurd rfl h
  | cons y ys => exact List.mem_cons_self

/-- The two ends of the new edge are corners of the result, or they are the corners next to them. -/
theorem mem_ends {kept : Poly} {s t v1 : Pt} (ke : kept ≠ []) :
    s ∈ kept ++ ((if s = kept.getLastD v1 then [] else [s]) ++ (if t = kept.headD v1 then [] else [t])) ∧
      t ∈ kept ++ ((if s = kept.getLastD v1 then [] else [s]) ++ (if t = kept.headD v1 then [] else [t])) := by
  constructor
  · by_cases e : s = kept.getLastD v1
    · have k : s ∈ kept := by rw [e]; exact getLastD_mem ke v1
      exact List.mem_append.mpr (Or.inl k)
    · refine List.mem_append.mpr (Or.inr (List.mem_append.mpr (Or.inl ?_)))
      rw [if_neg e]; exact List.mem_singleton.mpr rfl
  · by_cases e : t = kept.headD v1
    · have k : t ∈ kept := by rw [e]; exact headD_mem ke v1
      exact List.mem_append.mpr (Or.inl k)
    · refine List.mem_append.mpr (Or.inr (List.mem_append.mpr (Or.inr ?_)))
      rw [if_neg e]; exact List.mem_singleton.mpr rfl

/-! The rotation of the marked corners: first those outside, then those inside, then the rest. -/

theorem rot_mem {f : List (Pt × Bool)} {q : Pt × Bool} (h : q ∈ f) :
    q ∈ f.dropWhile (fun q => q.2) ++ f.takeWhile (fun q => q.2) := by
  have e := List.takeWhile_append_dropWhile (p := fun q : Pt × Bool => q.2) (l := f)
  have k : q ∈ f.takeWhile (fun q => q.2) ++ f.dropWhile (fun q => q.2) := by rw [e]; exact h
  rcases List.mem_append.mp k with k | k
  · exact List.mem_append.mpr (Or.inr k)
  · exact List.mem_append.mpr (Or.inl k)

theorem rot_parts {r : List (Pt × Bool)} {q : Pt × Bool} (h : q ∈ r) :
    q ∈ (r.dropWhile (fun q => !q.2)).takeWhile (fun q => q.2) ∨
      q ∈ (r.dropWhile (fun q => !q.2)).dropWhile (fun q => q.2) ++ r.takeWhile (fun q => !q.2) := by
  have e := List.takeWhile_append_dropWhile (p := fun q : Pt × Bool => !q.2) (l := r)
  have e2 := List.takeWhile_append_dropWhile (p := fun q : Pt × Bool => q.2) (l := r.dropWhile (fun q => !q.2))
  have k : q ∈ r.takeWhile (fun q => !q.2) ++ r.dropWhile (fun q => !q.2) := by rw [e]; exact h
  rcases List.mem_append.mp k with k | k
  · exact Or.inr (List.mem_append.mpr (Or.inr k))
  · have k2 : q ∈ (r.dropWhile (fun q => !q.2)).takeWhile (fun q => q.2) ++ (r.dropWhile (fun q => !q.2)).dropWhile (fun q => q.2) := by
      rw [e2]; exact k
    rcases List.mem_append.mp k2 with k2 | k2
    · exact Or.inl k2
    · exact Or.inr (List.mem_append.mpr (Or.inl k2))

/-- The two ends of the new edge are corners of `joinEnds`, or they are the corners next to them. -/
theorem mem_joinEnds {kept : Poly} {s t v1 : Pt} (ke : kept ≠ []) :
    s ∈ joinEnds kept (kept.getLastD v1) (kept.headD v1) s t ∧ t ∈ joinEnds kept (kept.getLastD v1) (kept.headD v1) s t := mem_ends ke

/-- What an answer of `trim` means: `cut` = corners of `out` that go, `kept'` = the others. -/
def TrimOk (clo : Pt → Bool) (out kept res : Poly) : Prop :=
  ∃ cut kept' : Poly, ∃ s t : Pt, (∀ z, z ∈ out ∨ z ∈ kept → z ∈ cut ∨ z ∈ kept') ∧ (∀ z ∈ cut, z ∈ out) ∧ cut ≠ [] ∧
    goodS clo cut kept' s = true ∧ goodT clo cut kept' t = true ∧ sides s t cut kept' = true ∧
    (∀ z ∈ kept', z ∈ res) ∧ (kept' ≠ [] → s ∈ res) ∧ (kept' ≠ [] → t ∈ res)

/-- A try with fewer corners to go answers for the first list too. -/
theorem TrimOk.mono {clo : Pt → Bool} {out kept out' kept' res : Poly} (h : TrimOk clo out' kept' res)
    (h1 : ∀ z, z ∈ out ∨ z ∈ kept → z ∈ out' ∨ z ∈ kept') (h2 : ∀ z ∈ out', z ∈ out) : TrimOk clo out kept res := by
  obtain ⟨cut, k, s, t, a1, a2, a3, a4⟩ := h
  exact ⟨cut, k, s, t, fun z hz => a1 z (h1 z hz), fun z hz => h2 z (a2 z hz), a3, a4⟩

theorem mem_dropLast_or {l : List Pt} {z d : Pt} (h : z ∈ l) : z ∈ l.dropLast ∨ z = l.getLastD d := by
  have ne : l ≠ [] := List.ne_nil_of_mem h
  have e := List.dropLast_append_getLast ne
  have g : l.getLastD d = l.getLast ne := by
    cases l with
    | nil => exact absurd rfl ne
    | cons y ys => rfl
  rw [← e] at h
  rcases List.mem_append.mp h with k | k
  · exact Or.inl k
  · exact Or.inr (by rw [g]; exact List.mem_singleton.mp k)

theorem trim_ok (clo deep : Pt → Bool) (ext : Pt → Pt → Nat) : ∀ (n : Nat) (out kept res : Poly), trim clo deep ext n out kept = some res → TrimOk clo out kept res := by
  intro n
  induction n with
  | zero => intro out kept res h; simp [trim] at h
  | succ n ih =>
    intro out kept res h
    cases out with
    | nil => simp [trim] at h
    | cons v1 vs =>
      unfold trim at h
      dsimp only at h
      split at h
      · cases h
      · split at h
        · -- both ends are found
          rename_i s t es et
          have gs := pick_good es
          have gt := pick_good et
          split at h
          · rename_i hside
            have e := Option.some.inj h
            refine ⟨v1 :: vs, kept, s, t, fun z hz => hz, fun z hz => hz, List.cons_ne_nil _ _, gs, gt, hside, ?_, ?_, ?_⟩
            · intro z hz; rw [← e]; exact List.mem_append.mpr (Or.inl hz)
            · intro ke; rw [← e]; exact (mem_joinEnds ke).1
            · intro ke; rw [← e]; exact (mem_joinEnds ke).2
          · split at h
            · cases h
            · refine (ih _ _ _ h).mono ?_ ?_
              · -- every corner is in one of the four parts
                intro z hz
                rcases hz with hz | hz
                · have e1 := List.takeWhile_append_dropWhile (p := fun v => !beyond s t v) (l := v1 :: vs)
                  rw [← e1] at hz
                  rcases List.mem_append.mp hz with k | k
                  · exact Or.inr (List.mem_append.mpr (Or.inr (List.mem_append.mpr (Or.inr k))))
                  · have k' : z ∈ ((v1 :: vs).dropWhile (fun v => !beyond s t v)).reverse := List.mem_reverse.mpr k
                    have e2 := List.takeWhile_append_dropWhile (p := fun v => !beyond s t v) (l := ((v1 :: vs).dropWhile (fun v => !beyond s t v)).reverse)
                    rw [← e2] at k'
                    rcases List.mem_append.mp k' with k2 | k2
                    · exact Or.inr (List.mem_append.mpr (Or.inl (List.mem_reverse.mpr k2)))
                    · exact Or.inl (List.mem_reverse.mpr k2)
                · exact Or.inr (List.mem_append.mpr (Or.inr (List.mem_append.mpr (Or.inl hz))))
              · intro z hz
                have k := (List.dropWhile_sublist (fun v => !beyond s t v)).subset (List.mem_reverse.mp hz)
                exact (List.dropWhile_sublist (fun v => !beyond s t v)).subset (List.mem_reverse.mp k)
        · -- no first end: the first corner stays
          refine (ih _ _ _ h).mono ?_ (fun z hz => List.mem_cons_of_mem _ hz)
          intro z hz
          rcases hz with hz | hz
          · rcases List.mem_cons.mp hz with e | k
            · exact Or.inr (List.mem_append.mpr (Or.inr (by rw [e]; exact List.mem_singleton.mpr rfl)))
            · exact Or.inl k
          · exact Or.inr (List.mem_append.mpr (Or.inl hz))
        · -- no second end: the last corner stays
          refine (ih _ _ _ h).mono ?_ (fun z hz => (List.dropLast_sublist _).subset hz)
          intro z hz
          rcases hz with hz | hz
          · rcases mem_dropLast_or (d := v1) hz with k | k
            · exact Or.inl k
            · exact Or.inr (List.mem_cons.mpr (Or.inl k))
          · exact Or.inr (List.mem_cons_of_mem _ hz)
        · -- neither: both stay
          split at h
          · cases h
          · rename_i hne
            have vne : vs ≠ [] := fun k => hne (by rw [k]; rfl)
            have last : (v1 :: vs).getLastD v1 = vs.getLastD v1 := by
              cases vs with
              | nil => exact absurd rfl vne
              | cons y ys => rfl
            refine (ih _ _ _ h).mono ?_ (fun z hz => List.mem_cons_of_mem _ ((List.dropLast_sublist _).subset hz))
            intro z hz
            rcases hz with hz | hz
            · rcases List.mem_cons.mp hz with e | k
              · exact Or.inr (List.mem_cons_of_mem _ (List.mem_append.mpr (Or.inr (by rw [e]; exact List.mem_singleton.mpr rfl))))
              · rcases mem_dropLast_or (d := v1) k with k | k
                · exact Or.inl k
                · exact Or.inr (List.mem_cons.mpr (Or.inl (by rw [k, last])))
            · exact Or.inr (List.mem_cons_of_mem _ (List.mem_append.mpr (Or.inl hz)))

/-- **What the program's cut returns**: nothing (all corners inside), the polygon as it was, or the corners kept with a new edge that passed the tests. The statement
is that of `T2/Opus/Cut43.lean`, word for word. -/
theorem carve_cases (inn clo deep : Pt → Bool) (ext : Pt → Pt → Nat) (p : Poly) :
    (∀ z ∈ p, inn z = true) ∨ carve inn clo deep ext p = p ∨
      ∃ cut kept : Poly, ∃ s t : Pt, (∀ z ∈ p, z ∈ cut ∨ z ∈ kept) ∧ (∀ z ∈ cut, inn z = true) ∧ cut ≠ [] ∧
        goodS clo cut kept s = true ∧ goodT clo cut kept t = true ∧ sides s t cut kept = true ∧
        (∀ z ∈ kept, z ∈ carve inn clo deep ext p) ∧ (kept ≠ [] → s ∈ carve inn clo deep ext p) ∧
        (kept ≠ [] → t ∈ carve inn clo deep ext p) := by
  generalize hc : carve inn clo deep ext p = res
  have back : ∀ z ∈ p, (z, inn z) ∈ p.map (fun z => (z, inn z)) := fun z hz => List.mem_map.mpr ⟨z, hz, rfl⟩
  unfold carve at hc
  dsimp only at hc
  split at hc
  · -- all corners are inside
    rename_i e
    refine Or.inl fun z hz => ?_
    have cutAt := List.takeWhile_append_dropWhile (p := fun q : Pt × Bool => q.2) (l := p.map fun z => (z, inn z))
    rw [e, List.append_nil] at cutAt
    have k : (z, inn z) ∈ (p.map fun z => (z, inn z)).takeWhile (fun q => q.2) := by rw [cutAt]; exact back z hz
    have k' := List.mem_takeWhile_imp k
    exact k'
  · rename_i q0 R e
    rw [← e] at hc
    split at hc
    · exact Or.inr (Or.inl hc.symm)
    · rename_i o1 os eo
      try rw [← eo] at hc
      split at hc
      · exact Or.inr (Or.inl hc.symm)
      · rename_i res' ht
        obtain ⟨cut, kept, s, t, a1, a2, a3, a4, a5, a6, a7, a8, a9⟩ := trim_ok clo deep ext _ _ _ _ ht
        rw [hc] at a7 a8 a9
        refine Or.inr (Or.inr ⟨cut, kept, s, t, ?_, ?_, a3, a4, a5, a6, a7, a8, a9⟩)
        · intro z hz
          rcases rot_parts (rot_mem (back z hz)) with k | k
          · exact a1 z (Or.inl (List.mem_map.mpr ⟨_, k, rfl⟩))
          · exact a1 z (Or.inr (List.mem_map.mpr ⟨_, k, rfl⟩))
        · intro z hz
          obtain ⟨q, hq, rfl⟩ := List.mem_map.mp (a2 z hz)
          have q2 : q.2 = true := List.mem_takeWhile_imp hq
          have m1 := (List.dropWhile_sublist (fun q : Pt × Bool => !q.2)).subset ((List.takeWhile_sublist (fun q : Pt × Bool => q.2)).subset hq)
          have m2 : q ∈ p.map (fun z => (z, inn z)) := by
            rcases List.mem_append.mp m1 with k | k
            · exact (List.dropWhile_sublist (fun q : Pt × Bool => q.2)).subset k
            · exact (List.takeWhile_sublist (fun q : Pt × Bool => q.2)).subset k
          obtain ⟨y, _, hy⟩ := List.mem_map.mp m2
          rw [← hy] at q2 ⊢
          exact q2

/-- The geometry of a cut that passed the tests: `cut`, `kept` = the corners, `s`, `t` = the ends of the new edge, `rest` = the result. -/
theorem cut_core {inn clo : Pt → Bool} {p cut kept rest : Poly} {s t : Pt} {x : Vec} (hx : x ∈ hullP p)
    (parts : ∀ z ∈ p, z ∈ cut ∨ z ∈ kept) (cutIn : ∀ z ∈ cut, inn z = true) (ne : cut ≠ [])
    (gs : goodS clo cut kept s = true) (gt : goodT clo cut kept t = true) (hside : sides s t cut kept = true)
    (hk : ∀ z ∈ kept, z ∈ rest) (hs : kept ≠ [] → s ∈ rest) (ht : kept ≠ [] → t ∈ rest)
    (hout : x ∉ hullP rest) {n : Vec} {c : ℝ} (h1 : ∀ z, inn z = true → dot n (up z) < c)
    (h2 : ∀ z, clo z = true → dot n (up z) ≤ c) : dot n x < c := by
  have gs' : (clo s && cut.all fun v => kept.all fun k => Nat.ble (neg v k s) (pos v k s)) = true := gs
  have gt' : (clo t && cut.all fun v => kept.all fun k => Nat.ble (pos v k t) (neg v k t)) = true := gt
  have hside' : ((cut.all fun v => Nat.blt (pos s t v) (neg s t v)) && kept.all fun k => Nat.ble (neg s t k) (pos s t k)) = true := hside
  rw [Bool.and_eq_true] at gs' gt' hside'
  obtain ⟨cs, gs1⟩ := gs'
  obtain ⟨ct, gt1⟩ := gt'
  obtain ⟨so, sk⟩ := hside'
  by_cases ke : kept = []
  · -- nothing kept: all corners are cut off
    refine hull_lt hx fun z hz => h1 z (cutIn z ?_)
    rcases parts z hz with k | k
    · exact k
    · rw [ke] at k; simp at k
  have hA : (corners cut).Nonempty := by
    obtain ⟨y, ys, e⟩ := List.exists_cons_of_ne_nil ne
    exact ⟨up y, y, by rw [e]; exact List.mem_cons_self, rfl⟩
  have hB : (corners kept).Nonempty := by
    obtain ⟨y, ys, e⟩ := List.exists_cons_of_ne_nil ke
    exact ⟨up y, y, by rw [e]; exact List.mem_cons_self, rfl⟩
  have hx' : x ∈ convexHull ℝ (corners cut ∪ corners kept) := by
    refine convexHull_mono (s := corners p) ?_ hx
    rintro v ⟨z, hz, rfl⟩
    rcases parts z hz with k | k
    · exact Or.inl ⟨z, k, rfl⟩
    · exact Or.inr ⟨z, k, rfl⟩
  have o1 : ∀ v ∈ corners cut, area (up s) (up t) v < 0 := by
    rintro v ⟨z, hz, rfl⟩
    exact area_neg (List.all_eq_true.mp so z hz)
  have o2 : ∀ k ∈ corners kept, 0 ≤ area (up s) (up t) k := by
    rintro v ⟨z, hz, rfl⟩
    exact area_nonneg (List.all_eq_true.mp sk z hz)
  have o3 : ∀ v ∈ corners cut, ∀ k ∈ corners kept, 0 ≤ area v k (up s) := by
    rintro v ⟨z, hz, rfl⟩ k ⟨w, hw, rfl⟩
    exact area_nonneg (List.all_eq_true.mp (List.all_eq_true.mp gs1 z hz) w hw)
  have o4 : ∀ v ∈ corners cut, ∀ k ∈ corners kept, area v k (up t) ≤ 0 := by
    rintro v ⟨z, hz, rfl⟩ k ⟨w, hw, rfl⟩
    exact area_nonpos (List.all_eq_true.mp (List.all_eq_true.mp gt1 z hz) w hw)
  rcases chord hA hB hx' o1 o2 o3 o4 with k | k
  · refine absurd ?_ hout
    refine convexHull_min (t := hullP rest) ?_ (convex_convexHull ℝ (corners rest)) k
    rintro v (⟨z, hz, rfl⟩ | rfl | rfl)
    · exact mem_hullP_of_mem (hk z hz)
    · exact mem_hullP_of_mem (hs ke)
    · exact mem_hullP_of_mem (ht ke)
  · exact k n c (by rintro v ⟨z, hz, rfl⟩; exact h1 z (cutIn z hz)) (h2 s cs) (h2 t ct)

/-- **The cut.** -/
theorem carve_sound {inn clo deep : Pt → Bool} {ext : Pt → Pt → Nat} {p : Poly} {x : Vec} (hx : x ∈ hullP p)
    (hout : x ∉ hullP (carve inn clo deep ext p)) {n : Vec} {c : ℝ} (h1 : ∀ z, inn z = true → dot n (up z) < c)
    (h2 : ∀ z, clo z = true → dot n (up z) ≤ c) : dot n x < c := by
  rcases carve_cases inn clo deep ext p with all | e | ⟨cut, kept, s, t, parts, cutIn, ne, gs, gt, hside, hk, hs, ht⟩
  · exact hull_lt hx fun z hz => h1 z (all z hz)
  · rw [e] at hout; exact absurd hx hout
  · exact cut_core hx parts cutIn ne gs gt hside hk hs ht hout h1 h2

/-! ## 3. The two kinds of regions -/

/-- The four half-planes of a band, for a point in real coordinates. -/
def BandHolds (b : Band) (x : Vec) : Prop :=
  (b.c * x.1 + b.s * x.2) * 1000000 < b.hu ∧ (b.lu : ℝ) < (b.c * x.1 + b.s * x.2) * 1000000 + 1 ∧
    (b.c * x.2 - b.s * x.1) * 1000000 + b.k < b.hv ∧ (b.lv : ℝ) < (b.c * x.2 - b.s * x.1) * 1000000 + b.k + 1

theorem innB_mem : ∀ {bs : List Band} {z : Pt}, innB bs z = true → ∀ b ∈ bs, b.inn z = true := by
  intro bs
  induction bs with
  | nil => intro z _ b hb; simp at hb
  | cons a as ih =>
    intro z h b hb
    have h' : (a.inn z && innB as z) = true := h
    rw [Bool.and_eq_true] at h'
    rcases List.mem_cons.mp hb with e | hb
    · rw [e]; exact h'.1
    · exact ih h'.2 b hb

theorem cloB_mem : ∀ {bs : List Band} {z : Pt}, cloB bs z = true → ∀ b ∈ bs, b.clo z = true := by
  intro bs
  induction bs with
  | nil => intro z _ b hb; simp at hb
  | cons a as ih =>
    intro z h b hb
    have h' : (a.clo z && cloB as z) = true := h
    rw [Bool.and_eq_true] at h'
    rcases List.mem_cons.mp hb with e | hb
    · rw [e]; exact h'.1
    · exact ih h'.2 b hb

theorem inn_iff (b : Band) (z : Pt) : b.inn z = true ↔ b.c * z.1 + b.s * z.2 < b.hu ∧ b.lu ≤ b.c * z.1 + b.s * z.2 ∧
    b.c * z.2 + b.k < b.hv + b.s * z.1 ∧ b.lv + b.s * z.1 ≤ b.c * z.2 + b.k := by
  unfold Band.inn
  simp only [Bool.and_eq_true, Nat.blt_eq, Nat.ble_eq, and_assoc]

theorem clo_iff (b : Band) (z : Pt) : b.clo z = true ↔ b.c * z.1 + b.s * z.2 ≤ b.hu ∧ b.lu ≤ b.c * z.1 + b.s * z.2 + 1 ∧
    b.c * z.2 + b.k ≤ b.hv + b.s * z.1 ∧ b.lv + b.s * z.1 ≤ b.c * z.2 + b.k + 1 := by
  unfold Band.clo
  simp only [Bool.and_eq_true, Nat.ble_eq, and_assoc]

theorem carveB_sound {bs : List Band} {m : Nat} {p : Poly} {x : Vec} (hx : x ∈ hullP p) (hout : x ∉ hullP (carveB bs m p)) :
    ∀ b ∈ bs, BandHolds b x := by
  intro b hb
  unfold carveB at hout
  have I : ∀ z, innB bs z = true → (b.c * z.1 + b.s * z.2 : ℝ) < b.hu ∧ (b.lu : ℝ) ≤ b.c * z.1 + b.s * z.2 ∧
      (b.c * z.2 + b.k : ℝ) < b.hv + b.s * z.1 ∧ (b.lv + b.s * z.1 : ℝ) ≤ b.c * z.2 + b.k := by
    intro z hz
    obtain ⟨h1, h2, h3, h4⟩ := (inn_iff b z).mp (innB_mem hz b hb)
    exact ⟨by exact_mod_cast h1, by exact_mod_cast h2, by exact_mod_cast h3, by exact_mod_cast h4⟩
  have C : ∀ z, cloB bs z = true → (b.c * z.1 + b.s * z.2 : ℝ) ≤ b.hu ∧ (b.lu : ℝ) ≤ b.c * z.1 + b.s * z.2 + 1 ∧
      (b.c * z.2 + b.k : ℝ) ≤ b.hv + b.s * z.1 ∧ (b.lv + b.s * z.1 : ℝ) ≤ b.c * z.2 + b.k + 1 := by
    intro z hz
    obtain ⟨h1, h2, h3, h4⟩ := (clo_iff b z).mp (cloB_mem hz b hb)
    exact ⟨by exact_mod_cast h1, by exact_mod_cast h2, by exact_mod_cast h3, by exact_mod_cast h4⟩
  have r1 := carve_sound hx hout (n := ((b.c : ℝ), (b.s : ℝ))) (c := (b.hu : ℝ) / 1000000)
    (fun z hz => by simp only [dot, up]; linarith [(I z hz).1]) (fun z hz => by simp only [dot, up]; linarith [(C z hz).1])
  have r2 := carve_sound hx hout (n := (-(b.c : ℝ), -(b.s : ℝ))) (c := (1 - (b.lu : ℝ)) / 1000000)
    (fun z hz => by simp only [dot, up]; linarith [(I z hz).2.1]) (fun z hz => by simp only [dot, up]; linarith [(C z hz).2.1])
  have r3 := carve_sound hx hout (n := (-(b.s : ℝ), (b.c : ℝ))) (c := ((b.hv : ℝ) - b.k) / 1000000)
    (fun z hz => by simp only [dot, up]; linarith [(I z hz).2.2.1]) (fun z hz => by simp only [dot, up]; linarith [(C z hz).2.2.1])
  have r4 := carve_sound hx hout (n := ((b.s : ℝ), -(b.c : ℝ))) (c := ((b.k : ℝ) + 1 - b.lv) / 1000000)
    (fun z hz => by simp only [dot, up]; linarith [(I z hz).2.2.2]) (fun z hz => by simp only [dot, up]; linarith [(C z hz).2.2.2])
  simp only [dot] at r1 r2 r3 r4
  exact ⟨by linarith, by linarith, by linarith, by linarith⟩

def HPHolds (h : HP) (x : Vec) : Prop :=
  (h.a * x.1 + h.b * x.2) * 1000000 + h.c < (h.a' * x.1 + h.b' * x.2) * 1000000 + h.c'

theorem innH_mem : ∀ {hs : List HP} {z : Pt}, innH hs z = true → ∀ h ∈ hs, h.lt z = true := by
  intro hs
  induction hs with
  | nil => intro z _ b hb; simp at hb
  | cons a as ih =>
    intro z h b hb
    have h' : (a.lt z && innH as z) = true := h
    rw [Bool.and_eq_true] at h'
    rcases List.mem_cons.mp hb with e | hb
    · rw [e]; exact h'.1
    · exact ih h'.2 b hb

theorem cloH_mem : ∀ {hs : List HP} {z : Pt}, cloH hs z = true → ∀ h ∈ hs, h.le z = true := by
  intro hs
  induction hs with
  | nil => intro z _ b hb; simp at hb
  | cons a as ih =>
    intro z h b hb
    have h' : (a.le z && cloH as z) = true := h
    rw [Bool.and_eq_true] at h'
    rcases List.mem_cons.mp hb with e | hb
    · rw [e]; exact h'.1
    · exact ih h'.2 b hb

theorem carveH_sound {hs : List HP} {p : Poly} {x : Vec} (hx : x ∈ hullP p) (hout : x ∉ hullP (carveH hs p)) :
    ∀ h ∈ hs, HPHolds h x := by
  intro h hh
  unfold carveH at hout
  have r1 := carve_sound hx hout (n := ((h.a : ℝ) - h.a', (h.b : ℝ) - h.b')) (c := ((h.c' : ℝ) - h.c) / 1000000)
    (fun z hz => by
      have k := innH_mem hz h hh
      unfold HP.lt at k
      have k0 : h.a * z.1 + h.b * z.2 + h.c < h.a' * z.1 + h.b' * z.2 + h.c' := Nat.le_of_ble_eq_true k
      have k' : (h.a * z.1 + h.b * z.2 + h.c : ℝ) < h.a' * z.1 + h.b' * z.2 + h.c' := by exact_mod_cast k0
      simp only [dot, up]; linarith)
    (fun z hz => by
      have k := cloH_mem hz h hh
      unfold HP.le at k
      have k0 : h.a * z.1 + h.b * z.2 + h.c ≤ h.a' * z.1 + h.b' * z.2 + h.c' := Nat.le_of_ble_eq_true k
      have k' : (h.a * z.1 + h.b * z.2 + h.c : ℝ) ≤ h.a' * z.1 + h.b' * z.2 + h.c' := by exact_mod_cast k0
      simp only [dot, up]; linarith)
  simp only [dot] at r1
  unfold HPHolds
  linarith

/-! ## 4. States as sets of places -/

/-- The places of a tile: turn in some bin, centre in the hull of the polygon of that bin. -/
def sem (t : Tile) : Set USq := Places grid fun u => hullP (t.getD u [])

def semS (s : State) : Fin 45 → Set USq := fun i => sem (Prog43.get s i.val)

theorem getD_mapIdx (f : ℕ → Poly → Poly) (hf : ∀ u, f u [] = []) (t : Tile) (u : ℕ) : (t.mapIdx f).getD u [] = f u (t.getD u []) := by
  rw [Array.getD_eq_getD_getElem?, Array.getD_eq_getD_getElem?, Array.getElem?_mapIdx]
  cases t[u]? with
  | none => simp [hf]
  | some p => simp

theorem get_put_self (s : State) {i : ℕ} (t : Tile) (h : i < s.size) : Prog43.get (put s i t) i = t := by
  unfold Prog43.get Prog43.put
  simp [Array.getD_eq_getD_getElem?, Array.getElem?_setIfInBounds_self, h]

theorem put_big (s : State) {i : ℕ} (t : Tile) (h : ¬i < s.size) : put s i t = s := by
  unfold Prog43.put
  first
    | exact Array.setIfInBounds_eq_of_size_le (Nat.le_of_not_lt h)
    | simp [Array.setIfInBounds, h]

theorem semS_put (s : State) (i : Fin 45) (t : Tile) (h : i.val < s.size) : semS (put s i.val t) = Function.update (semS s) i (sem t) := by
  funext j
  by_cases e : j = i
  · subst e
    rw [Function.update_self]
    change sem (Prog43.get (put s j.val t) j.val) = sem t
    rw [get_put_self s t h]
  · rw [Function.update_of_ne e]
    change sem (Prog43.get (put s i.val t) j.val) = sem (Prog43.get s j.val)
    rw [get_put_ne s t (fun k => e (Fin.ext k.symm))]

/-- A step on tile `i`: enough to prove it for the updated family. -/
theorem put_step {V : Finset (Fin 45)} {s : State} {i : Fin 45} {t : Tile} (next : Refuted V (semS (put s i.val t)))
    (k : Refuted V (Function.update (semS s) i (sem t)) → Refuted V (semS s)) : Refuted V (semS s) := by
  by_cases h : i.val < s.size
  · rw [semS_put s i t h] at next
    exact k next
  · rw [put_big s t h] at next
    exact next

theorem free_iff (p q i : Fin 45) : free p.val q.val i.val = true ↔ i ∉ ({p, q} : Finset (Fin 45)) := by
  unfold free
  simp only [Bool.and_eq_true, decide_eq_true_eq, Finset.mem_insert, Finset.mem_singleton, not_or, Fin.ext_iff, ne_eq]
  constructor
  · rintro ⟨⟨_, h1⟩, h2⟩; exact ⟨h1, h2⟩
  · rintro ⟨h1, h2⟩; exact ⟨⟨i.isLt, h1⟩, h2⟩

end SqPack.T2.Opus.N43.Sound43
