import Sq27.LeafSound
import SqLeaf27State
import Sq26Lean.Checker.TreeInst

/-!
From the state of a node to the boxes of `SqLeaf27`: if a pose lies in the state (some bin whose polygon
contains the centre and whose cone contains the direction), then it lies in the box that `boxOfRow`
computes.
-/

namespace Sq27

open SqLeaf27 SqCheck Sq26

theorem foldl_min_le (f : SqCheck.Pt → Int) :
    ∀ (vs : List SqCheck.Pt) (init : Int) (v : SqCheck.Pt), v ∈ vs →
      vs.foldl (fun m p => min m (f p)) init ≤ f v
  | [], _, v, hv => by cases hv
  | p :: ps, init, v, hv => by
    simp only [List.foldl_cons]
    have hle : ∀ (qs : List SqCheck.Pt) (i : Int), qs.foldl (fun m p => min m (f p)) i ≤ i := by
      intro qs
      induction qs with
      | nil => intro i; exact le_refl _
      | cons q qs ih => intro i; exact (ih _).trans (min_le_left _ _)
    rcases List.mem_cons.1 hv with rfl | hv'
    · exact (hle ps _).trans (min_le_right _ _)
    · exact foldl_min_le f ps _ v hv'

theorem le_foldl_max (f : SqCheck.Pt → Int) :
    ∀ (vs : List SqCheck.Pt) (init : Int) (v : SqCheck.Pt), v ∈ vs →
      f v ≤ vs.foldl (fun m p => max m (f p)) init
  | [], _, v, hv => by cases hv
  | p :: ps, init, v, hv => by
    simp only [List.foldl_cons]
    have hle : ∀ (qs : List SqCheck.Pt) (i : Int), i ≤ qs.foldl (fun m p => max m (f p)) i := by
      intro qs
      induction qs with
      | nil => intro i; exact le_refl _
      | cons q qs ih => intro i; exact (le_max_left _ _).trans (ih _)
    rcases List.mem_cons.1 hv with rfl | hv'
    · exact (le_max_right _ _).trans (hle ps _)
    · exact le_foldl_max f ps _ v hv'

theorem foldl_min_nat_le (g : ℕ → Int) :
    ∀ (l : List ℕ) (init : Int) (a : ℕ), a ∈ l →
      l.foldl (fun m a => min m (g a)) init ≤ g a
  | [], _, a, ha => by cases ha
  | p :: ps, init, a, ha => by
    simp only [List.foldl_cons]
    have hle : ∀ (qs : List ℕ) (i : Int), qs.foldl (fun m a => min m (g a)) i ≤ i := by
      intro qs
      induction qs with
      | nil => intro i; exact le_refl _
      | cons q qs ih => intro i; exact (ih _).trans (min_le_left _ _)
    rcases List.mem_cons.1 ha with rfl | ha'
    · exact (hle ps _).trans (min_le_right _ _)
    · exact foldl_min_nat_le g ps _ a ha'

theorem le_foldl_max_nat (g : ℕ → Int) :
    ∀ (l : List ℕ) (init : Int) (a : ℕ), a ∈ l →
      g a ≤ l.foldl (fun m a => max m (g a)) init
  | [], _, a, ha => by cases ha
  | p :: ps, init, a, ha => by
    simp only [List.foldl_cons]
    have hle : ∀ (qs : List ℕ) (i : Int), i ≤ qs.foldl (fun m a => max m (g a)) i := by
      intro qs
      induction qs with
      | nil => intro i; exact le_refl _
      | cons q qs ih => intro i; exact (le_max_left _ _).trans (ih _)
    rcases List.mem_cons.1 ha with rfl | ha'
    · exact (le_max_right _ _).trans (hle ps _)
    · exact le_foldl_max_nat g ps _ a ha'

/-- Rounding down: `⌊n / d⌋ ≤ n / d` for a positive divisor. -/
theorem flo_le {n d : Int} (hd : 0 < d) : ((flo n d : Int) : ℝ) ≤ (n : ℝ) / (d : ℝ) := by
  have hd' : (0 : ℝ) < (d : ℝ) := by exact_mod_cast hd
  rw [le_div_iff₀ hd']
  have := Int.ediv_mul_le n (ne_of_gt hd)
  have h2 : (((n / d : Int) * d : Int) : ℝ) ≤ (n : ℝ) := by exact_mod_cast this
  simpa [flo] using h2

/-- Rounding up: `n / d ≤ ⌈n / d⌉`. -/
theorem le_cei {n d : Int} (hd : 0 < d) : (n : ℝ) / (d : ℝ) ≤ ((cei n d : Int) : ℝ) := by
  have h := flo_le (n := -n) hd
  simp only [flo] at h
  simp only [cei]
  push_cast at h ⊢
  rw [neg_div] at h
  linarith

theorem mem_rowVertices {K a : ℕ} {row : Array Poly} {v : SqCheck.Pt} (ha : a < K)
    (hv : v ∈ row.getD a []) : v ∈ rowVertices K row := by
  simp only [rowVertices, List.mem_flatMap, List.mem_range]
  exact ⟨a, ha, hv⟩

/-- The hull of a polygon with positive denominators lies in the box of the vertices. -/
theorem hull_box {P : Poly} {vs : List SqCheck.Pt} (hsub : ∀ q ∈ P, q ∈ vs)
    (hpos : ∀ q ∈ vs, 0 < q.d) {p : ℝ × ℝ} (hp : p ∈ hullR P) :
    (((lmin (fun q => flo (K5 * q.x) q.d) vs : Int) : ℝ) / (K5 : ℝ) ≤ p.1) ∧
    (p.1 ≤ ((lmax (fun q => cei (K5 * q.x) q.d) vs : Int) : ℝ) / (K5 : ℝ)) ∧
    (((lmin (fun q => flo (K5 * q.y) q.d) vs : Int) : ℝ) / (K5 : ℝ) ≤ p.2) ∧
    (p.2 ≤ ((lmax (fun q => cei (K5 * q.y) q.d) vs : Int) : ℝ) / (K5 : ℝ)) := by
  have hK : (0 : ℝ) < (K5 : ℝ) := by norm_num [K5]
  have gen : ∀ x ∈ {x : ℝ × ℝ | ∃ q ∈ P, q.toR = x}, ∀ (f g : SqCheck.Pt → Int), True → True := by
    intros; trivial
  -- each of the four bounds: the half-plane is convex and contains the vertices
  have key : ∀ (lo : ℝ) (hi : ℝ) (proj : ℝ × ℝ → ℝ), IsLinearMap ℝ proj →
      (∀ q ∈ P, lo ≤ proj q.toR ∧ proj q.toR ≤ hi) → lo ≤ proj p ∧ proj p ≤ hi := by
    intro lo hi proj hlin hq
    have h1 : convexHull ℝ {x : ℝ × ℝ | ∃ q ∈ P, q.toR = x} ⊆ {w | lo ≤ proj w} := by
      apply convexHull_min
      · rintro x ⟨q, hqP, rfl⟩; exact (hq q hqP).1
      · exact convex_halfSpace_ge hlin lo
    have h2 : convexHull ℝ {x : ℝ × ℝ | ∃ q ∈ P, q.toR = x} ⊆ {w | proj w ≤ hi} := by
      apply convexHull_min
      · rintro x ⟨q, hqP, rfl⟩; exact (hq q hqP).2
      · exact convex_halfSpace_le hlin hi
    exact ⟨h1 hp, h2 hp⟩
  have lin1 : IsLinearMap ℝ (fun w : ℝ × ℝ => w.1) := ⟨fun _ _ => rfl, fun _ _ => rfl⟩
  have lin2 : IsLinearMap ℝ (fun w : ℝ × ℝ => w.2) := ⟨fun _ _ => rfl, fun _ _ => rfl⟩
  have hX := key ((lmin (fun q => flo (K5 * q.x) q.d) vs : Int) / (K5 : ℝ))
    ((lmax (fun q => cei (K5 * q.x) q.d) vs : Int) / (K5 : ℝ)) (fun w => w.1) lin1 (by
      intro q hqP
      have hv := hsub q hqP
      have hd := hpos q hv
      have hd' : (0 : ℝ) < (q.d : ℝ) := by exact_mod_cast hd
      have h1 : lmin (fun q => flo (K5 * q.x) q.d) vs ≤ flo (K5 * q.x) q.d :=
        foldl_min_le _ vs _ q hv
      have h2 : cei (K5 * q.x) q.d ≤ lmax (fun q => cei (K5 * q.x) q.d) vs :=
        le_foldl_max _ vs _ q hv
      have a1 := flo_le (n := K5 * q.x) hd
      have a2 := le_cei (n := K5 * q.x) hd
      have h1' : ((lmin (fun q => flo (K5 * q.x) q.d) vs : Int) : ℝ) ≤ (flo (K5 * q.x) q.d : Int) := by
        exact_mod_cast h1
      have h2' : ((cei (K5 * q.x) q.d : Int) : ℝ) ≤ (lmax (fun q => cei (K5 * q.x) q.d) vs : Int) := by
        exact_mod_cast h2
      simp only [SqCheck.Pt.toR]
      constructor
      · rw [div_le_iff₀ hK]
        calc _ ≤ (flo (K5 * q.x) q.d : ℝ) := h1'
          _ ≤ _ := a1
          _ = (q.x : ℝ) / q.d * K5 := by simp only [K5]; push_cast; ring
      · rw [le_div_iff₀ hK]
        calc (q.x : ℝ) / q.d * K5 = ((K5 * q.x : Int) : ℝ) / q.d := by push_cast; ring
          _ ≤ ((cei (K5 * q.x) q.d : Int) : ℝ) := a2
          _ ≤ _ := h2')
  have hY := key ((lmin (fun q => flo (K5 * q.y) q.d) vs : Int) / (K5 : ℝ))
    ((lmax (fun q => cei (K5 * q.y) q.d) vs : Int) / (K5 : ℝ)) (fun w => w.2) lin2 (by
      intro q hqP
      have hv := hsub q hqP
      have hd := hpos q hv
      have hd' : (0 : ℝ) < (q.d : ℝ) := by exact_mod_cast hd
      have h1 : lmin (fun q => flo (K5 * q.y) q.d) vs ≤ flo (K5 * q.y) q.d :=
        foldl_min_le _ vs _ q hv
      have h2 : cei (K5 * q.y) q.d ≤ lmax (fun q => cei (K5 * q.y) q.d) vs :=
        le_foldl_max _ vs _ q hv
      have a1 := flo_le (n := K5 * q.y) hd
      have a2 := le_cei (n := K5 * q.y) hd
      have h1' : ((lmin (fun q => flo (K5 * q.y) q.d) vs : Int) : ℝ) ≤ (flo (K5 * q.y) q.d : Int) := by
        exact_mod_cast h1
      have h2' : ((cei (K5 * q.y) q.d : Int) : ℝ) ≤ (lmax (fun q => cei (K5 * q.y) q.d) vs : Int) := by
        exact_mod_cast h2
      simp only [SqCheck.Pt.toR]
      constructor
      · rw [div_le_iff₀ hK]
        calc _ ≤ (flo (K5 * q.y) q.d : ℝ) := h1'
          _ ≤ _ := a1
          _ = (q.y : ℝ) / q.d * K5 := by simp only [K5]; push_cast; ring
      · rw [le_div_iff₀ hK]
        calc (q.y : ℝ) / q.d * K5 = ((K5 * q.y : Int) : ℝ) / q.d := by push_cast; ring
          _ ≤ ((cei (K5 * q.y) q.d : Int) : ℝ) := a2
          _ ≤ _ := h2')
  exact ⟨hX.1, hX.2, hY.1, hY.2⟩

/-! ### The cone of a bin and min(sin, cos) -/

theorem cone_tilt {ca sa cb sb C S α β : ℝ} (hu : ca ^ 2 + sa ^ 2 = 1) (hv : cb ^ 2 + sb ^ 2 = 1)
    (ca0 : 0 ≤ ca) (sa0 : 0 ≤ sa) (cb0 : 0 ≤ cb) (sb0 : 0 ≤ sb)
    (cross : 0 < ca * sb - sa * cb)
    (hα : 0 ≤ α) (hβ : 0 ≤ β) (hsum : 1 ≤ α + β) (hC : C = α * ca + β * cb)
    (hS : S = α * sa + β * sb) (hw : C ^ 2 + S ^ 2 = 1) :
    0 ≤ C ∧ 0 ≤ S ∧ sa ≤ S ∧ cb ≤ C ∧ S ≤ sb ∧ C ≤ ca := by
  have hsasb : sa ≤ sb := by
    by_contra hlt
    rw [not_le] at hlt
    have hcb : ca < cb := by nlinarith
    nlinarith [mul_nonneg ca0 (sub_nonneg.2 hlt.le), mul_pos (lt_of_le_of_lt sb0 hlt) (sub_pos.2 hcb)]
  have hcbca : cb ≤ ca := by nlinarith
  have hC0 : 0 ≤ C := by rw [hC]; positivity
  have hS0 : 0 ≤ S := by rw [hS]; positivity
  have hsb : 0 < sb := by
    by_contra h0
    have : sb = 0 := le_antisymm (not_lt.1 h0) sb0
    rw [this] at cross
    nlinarith [mul_nonneg sa0 cb0]
  have hca : 0 < ca := by
    by_contra h0
    have : ca = 0 := le_antisymm (not_lt.1 h0) ca0
    rw [this] at cross
    nlinarith [mul_nonneg sa0 cb0]
  refine ⟨hC0, hS0, ?_, ?_, ?_, ?_⟩
  · -- sa ≤ S
    have : (α + β) * sa ≤ S := by rw [hS]; nlinarith [mul_nonneg hβ (sub_nonneg.2 hsasb)]
    nlinarith [mul_nonneg sa0 (sub_nonneg.2 hsum)]
  · -- cb ≤ C
    have : (α + β) * cb ≤ C := by rw [hC]; nlinarith [mul_nonneg hβ (sub_nonneg.2 hcbca)]
    nlinarith [mul_nonneg cb0 (sub_nonneg.2 hsum)]
  · -- S ≤ sb
    have h1 : C * sb - S * cb = α * (ca * sb - sa * cb) := by rw [hC, hS]; ring
    have h1' : 0 ≤ C * sb - S * cb := by rw [h1]; positivity
    by_contra hlt
    rw [not_le] at hlt
    have hCcb : C < cb := by nlinarith
    nlinarith [mul_pos hsb (sub_pos.2 hCcb), mul_nonneg cb0 (sub_nonneg.2 hlt.le)]
  · -- C ≤ ca
    have h1 : ca * S - sa * C = β * (ca * sb - sa * cb) := by rw [hC, hS]; ring
    have h1' : 0 ≤ ca * S - sa * C := by rw [h1]; positivity
    by_contra hlt
    rw [not_le] at hlt
    have hSsa : S < sa := by nlinarith
    nlinarith [mul_pos hca (sub_pos.2 hSsa), mul_nonneg sa0 (sub_nonneg.2 hlt.le)]

theorem mkInner_cross {ua ub : Int × Int} {ra rb : Int} {I : Inner}
    (h : mkInner ua ub ra rb = .ok I) : 0 < ua.1 * ub.2 - ua.2 * ub.1 := by
  have h2 : 0 < ua.1 * ub.2 - ua.2 * ub.1 ∧ 0 < ua.1 * ub.1 + ua.2 * ub.2 := by
    unfold mkInner at h
    dsimp only at h
    split at h
    · cases h
    · rename_i hsc
      simpa using hsc
  exact h2.1

/-- The tilt bounds of the box for the cone of a bin. -/
theorem tilt_bounds {geo : Geo} (hgeo : GeoOK geo) {a : ℕ} (ha : a < geo.K) {θ : ℝ}
    (hin : InBin (geo.U.getD a (1, 0)) (geo.U.getD (a + 1) (1, 0)) (geo.R.getD a 1)
      (geo.R.getD (a + 1) 1) (Real.cos θ) (Real.sin θ)) :
    ((tiltLo geo a : Int) : ℝ) / (K5 : ℝ) ≤ min |Real.sin θ| |Real.cos θ| ∧
    min |Real.sin θ| |Real.cos θ| ≤ ((tiltHi geo a : Int) : ℝ) / (K5 : ℝ) := by
  have hK : (0 : ℝ) < (K5 : ℝ) := by norm_num [K5]
  have hRa := hgeo.R_pos a ha.le
  have hRb := hgeo.R_pos (a + 1) ha
  have hRa' : (0 : ℝ) < (geo.R.getD a 1 : ℝ) := by exact_mod_cast hRa
  have hRb' : (0 : ℝ) < (geo.R.getD (a + 1) 1 : ℝ) := by exact_mod_cast hRb
  have nA := hgeo.U_norm a ha.le
  have nB := hgeo.U_norm (a + 1) ha
  have uA := hgeo.U_nonneg a ha.le
  have uB := hgeo.U_nonneg (a + 1) ha
  have cr := mkInner_cross (hgeo.inner a ha)
  obtain ⟨α, β, hα, hβ, hsum, hC, hS⟩ := hin
  set ua := geo.U.getD a (1, 0) with hua
  set ub := geo.U.getD (a + 1) (1, 0) with hub
  set ra := geo.R.getD a 1 with hra
  set rb := geo.R.getD (a + 1) 1 with hrb
  have nA' : ((ua.1 : ℝ) / ra) ^ 2 + ((ua.2 : ℝ) / ra) ^ 2 = 1 := by
    have : (ua.1 : ℝ) * ua.1 + ua.2 * ua.2 = ra * ra := by exact_mod_cast nA
    field_simp; nlinarith
  have nB' : ((ub.1 : ℝ) / rb) ^ 2 + ((ub.2 : ℝ) / rb) ^ 2 = 1 := by
    have : (ub.1 : ℝ) * ub.1 + ub.2 * ub.2 = rb * rb := by exact_mod_cast nB
    field_simp; nlinarith
  have cr' : 0 < ((ua.1 : ℝ) / ra) * ((ub.2 : ℝ) / rb) - ((ua.2 : ℝ) / ra) * ((ub.1 : ℝ) / rb) := by
    have : (0 : ℝ) < (ua.1 : ℝ) * ub.2 - ua.2 * ub.1 := by exact_mod_cast cr
    have e : ((ua.1 : ℝ) / ra) * ((ub.2 : ℝ) / rb) - ((ua.2 : ℝ) / ra) * ((ub.1 : ℝ) / rb) =
        ((ua.1 : ℝ) * ub.2 - ua.2 * ub.1) / (ra * rb) := by field_simp
    rw [e]; positivity
  have hw : Real.cos θ ^ 2 + Real.sin θ ^ 2 = 1 := Real.cos_sq_add_sin_sq θ
  have a1 : (0 : ℝ) ≤ (ua.1 : ℝ) / ra := div_nonneg (by exact_mod_cast uA.1) hRa'.le
  have a2 : (0 : ℝ) ≤ (ua.2 : ℝ) / ra := div_nonneg (by exact_mod_cast uA.2) hRa'.le
  have b1 : (0 : ℝ) ≤ (ub.1 : ℝ) / rb := div_nonneg (by exact_mod_cast uB.1) hRb'.le
  have b2 : (0 : ℝ) ≤ (ub.2 : ℝ) / rb := div_nonneg (by exact_mod_cast uB.2) hRb'.le
  obtain ⟨hC0, hS0, hsaS, hcbC, hSsb, hCca⟩ := cone_tilt nA' nB' a1 a2 b1 b2 cr' hα hβ hsum hC hS hw
  rw [abs_of_nonneg hS0, abs_of_nonneg hC0]
  constructor
  · -- lower bound
    rw [div_le_iff₀ hK]
    have l1 : ((tiltLo geo a : Int) : ℝ) ≤ ((flo (K5 * ua.2) ra : Int) : ℝ) := by
      exact_mod_cast min_le_left _ _
    have l2 : ((tiltLo geo a : Int) : ℝ) ≤ ((flo (K5 * ub.1) rb : Int) : ℝ) := by
      exact_mod_cast min_le_right _ _
    have f1 := flo_le (n := K5 * ua.2) hRa
    have f2 := flo_le (n := K5 * ub.1) hRb
    push_cast at f1 f2
    have g1 : ((tiltLo geo a : Int) : ℝ) ≤ ((ua.2 : ℝ) / ra) * (K5 : ℝ) := by
      calc _ ≤ _ := l1
        _ ≤ _ := f1
        _ = _ := by ring
    have g2 : ((tiltLo geo a : Int) : ℝ) ≤ ((ub.1 : ℝ) / rb) * (K5 : ℝ) := by
      calc _ ≤ _ := l2
        _ ≤ _ := f2
        _ = _ := by ring
    rcases le_total (Real.sin θ) (Real.cos θ) with h | h
    · rw [min_eq_left h]
      nlinarith [mul_le_mul_of_nonneg_right hsaS hK.le]
    · rw [min_eq_right h]
      nlinarith [mul_le_mul_of_nonneg_right hcbC hK.le]
  · -- upper bound
    rw [le_div_iff₀ hK]
    have u1 : ((cei (K5 * ub.2) rb : Int) : ℝ) ≥ ((ub.2 : ℝ) / rb) * (K5 : ℝ) := by
      have := le_cei (n := K5 * ub.2) hRb
      push_cast at this
      calc _ = _ := by ring
        _ ≤ _ := this
    have u2 : ((cei (K5 * ua.1) ra : Int) : ℝ) ≥ ((ua.1 : ℝ) / ra) * (K5 : ℝ) := by
      have := le_cei (n := K5 * ua.1) hRa
      push_cast at this
      calc _ = _ := by ring
        _ ≤ _ := this
    have hmin : ((tiltHi geo a : Int) : ℝ) =
        min ((cei (K5 * ub.2) rb : Int) : ℝ) ((cei (K5 * ua.1) ra : Int) : ℝ) := by
      simp only [tiltHi]
      exact_mod_cast rfl
    rw [hmin]
    apply le_min
    · calc _ ≤ Real.sin θ * K5 := mul_le_mul_of_nonneg_right (min_le_left _ _) hK.le
        _ ≤ ((ub.2 : ℝ) / rb) * K5 := mul_le_mul_of_nonneg_right hSsb hK.le
        _ ≤ _ := u1
    · calc _ ≤ Real.cos θ * K5 := mul_le_mul_of_nonneg_right (min_le_right _ _) hK.le
        _ ≤ ((ua.1 : ℝ) / ra) * K5 := mul_le_mul_of_nonneg_right hCca hK.le
        _ ≤ _ := u2

theorem Pt.toR_def (q : SqCheck.Pt) : q.toR = ((q.x : ℝ) / (q.d : ℝ), (q.y : ℝ) / (q.d : ℝ)) := rfl

/-- **A pose in the state is in the box of the tile.** -/
theorem boxOfRow_sound {geo : Geo} (hgeo : GeoOK geo) {row : Array Poly} {b : Box}
    (h : boxOfRow geo row = some b) {a : ℕ} (ha : a < geo.K) {p : ℝ × ℝ}
    (hp : p ∈ hullR (row.getD a [])) {θ : ℝ}
    (hin : InBin (geo.U.getD a (1, 0)) (geo.U.getD (a + 1) (1, 0)) (geo.R.getD a 1)
      (geo.R.getD (a + 1) 1) (Real.cos θ) (Real.sin θ)) :
    InBox b p θ := by
  have hne : row.getD a [] ≠ [] := by
    intro h0
    rw [h0] at hp
    simp [hullR] at hp
  unfold boxOfRow at h
  simp only at h
  split at h
  · cases h
  rename_i hc
  have hb := Option.some.inj h
  rw [← hb]
  simp only [Bool.or_eq_true, Bool.not_eq_true', not_or] at hc
  obtain ⟨⟨hvsne, hvall⟩, hliveall⟩ := hc
  have hvall' : (rowVertices geo.K row).all (fun p => decide (0 < p.d)) = true := by
    simpa using hvall
  have hvpos' : ∀ q ∈ rowVertices geo.K row, 0 < q.d := fun q hq => by
    have := List.all_eq_true.1 hvall' q hq
    simpa using this
  have hsub : ∀ q ∈ row.getD a [], q ∈ rowVertices geo.K row := fun q hq => mem_rowVertices ha hq
  obtain ⟨x1, x2, y1, y2⟩ := hull_box hsub hvpos' hp
  have hmem : a ∈ liveBins geo.K row := by
    simp only [liveBins, List.mem_filter, List.mem_range, Bool.not_eq_true']
    refine ⟨ha, ?_⟩
    cases hl : row.getD a [] with
    | nil => exact absurd hl hne
    | cons _ _ => rfl
  obtain ⟨t1, t2⟩ := tilt_bounds hgeo ha hin
  have hK : (0 : ℝ) < (K5 : ℝ) := by norm_num [K5]
  have l1 : boxOfRow.lmin' geo (liveBins geo.K row) ≤ tiltLo geo a :=
    foldl_min_nat_le (tiltLo geo) _ _ a hmem
  have l2 : tiltHi geo a ≤ boxOfRow.lmax' geo (liveBins geo.K row) :=
    le_foldl_max_nat (tiltHi geo) _ _ a hmem
  have l1' : ((boxOfRow.lmin' geo (liveBins geo.K row) : Int) : ℝ) ≤ (tiltLo geo a : Int) := by
    exact_mod_cast l1
  have l2' : ((tiltHi geo a : Int) : ℝ) ≤ (boxOfRow.lmax' geo (liveBins geo.K row) : Int) := by
    exact_mod_cast l2
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · push_cast; exact x1
  · push_cast; exact x2
  · push_cast; exact y1
  · push_cast; exact y2
  · push_cast
    exact le_trans (div_le_div_of_nonneg_right l1' hK.le) t1
  · push_cast
    exact le_trans t2 (div_le_div_of_nonneg_right l2' hK.le)

theorem boxesOf_size (geo : Geo) (n : Nat) (st : State) : (boxesOf geo n st).size = n := by
  simp [boxesOf]

theorem boxesOf_getD (geo : Geo) (n : Nat) (st : State) {i : ℕ} (hi : i < n) :
    (boxesOf geo n st).getD i default = (boxOfRow geo (st.getD i #[])).getD default := by
  simp [boxesOf, Array.getD_eq_getD_getElem?, hi]

/-- **The leaf test `leafOk27` is sound.**  The poses `(pc i, pθ i)` of the tiles `i < n` lie in the
state (`PoseIn`), the squares have disjoint interiors and lie in the container of side `s`: `H ≤ s`. -/
theorem leafOk27_sound {ctx : Ctx} (hgeo : GeoOK ctx.geo) {st : State}
    (h : leafOk27 ctx st = true) {pc : ℕ → ℝ × ℝ} {pθ : ℕ → ℝ}
    (hpose : ∀ i, i < ctx.tiles.size → Sq26.Tree.PoseIn ctx.geo st i (pc i) (pθ i))
    (hdisj : ∀ i j, i < ctx.tiles.size → j < ctx.tiles.size → i ≠ j →
      Disjoint (openSquare (pc i) (pθ i)) (openSquare (pc j) (pθ j)))
    {t : Sq26.Pt} {s : ℝ} (hin : ∀ i, i < ctx.tiles.size → unitSquare (pc i) (pθ i) ⊆ boardAt t s) :
    H ≤ s := by
  simp only [leafOk27, boxesOk, Bool.and_eq_true, List.all_eq_true, List.mem_range] at h
  obtain ⟨hok, htest⟩ := h
  have hbox : ∀ i, i < (boxesOf ctx.geo ctx.tiles.size st).size →
      InBox ((boxesOf ctx.geo ctx.tiles.size st).getD i default) (pc i) (pθ i) := by
    intro i hi
    rw [boxesOf_size] at hi
    rw [boxesOf_getD _ _ _ hi]
    have hs := hok i hi
    obtain ⟨b, hb⟩ := Option.isSome_iff_exists.1 hs
    rw [hb]
    obtain ⟨a, ha, hp, hbin⟩ := hpose i hi
    exact boxOfRow_sound hgeo hb ha hp hbin
  refine leafTest_sound htest pc pθ hbox ?_ (t := t) (s := s) ?_
  · intro i j hi hj hij
    rw [boxesOf_size] at hi hj
    exact hdisj i j hi hj hij
  · intro i hi
    rw [boxesOf_size] at hi
    exact hin i hi

end Sq27
