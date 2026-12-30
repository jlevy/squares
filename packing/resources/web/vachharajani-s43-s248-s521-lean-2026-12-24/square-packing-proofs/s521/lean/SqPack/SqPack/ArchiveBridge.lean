import SqPack.Basic
import SquarePackingArchive.Geometry

/-!
# The bridge to a second vendored library: `SquarePackingArchive`

`SquarePackingArchive/` holds modules of the Lean archive of chelokot (Vlasenko),
github.com/chelokot/square-packing-archive, commit e1e9ef5de4cf419f62cd7971f7a8faaffaa7771e (Apache-2.0); see
`SquarePackingArchive/VENDORED.md` (byte for byte except the porting edits to Lean 4.36 listed there).

The archive's formal statement (`SquarePackingArchive/Geometry.lean`): a unit square is a centre `Point` and a
`Frame` (`cosine`, `sine` with `cosine ^ 2 + sine ^ 2 = 1`); `Contains` / `InteriorContains` say that the point is
`centre + a (cos, sin) + b (-sin, cos)` with `|a|, |b| ≤ 1/2` (resp. `< 1/2`); a `Packing n side` has
`0 ≤ side`, every square inside `[0, side]²` (`Fits`) and no point in two open squares (`InteriorDisjoint`);
`IsMinimumSide n side` is "a packing exists at `side`, and every side that has a packing is at least `side`".

Our `USq.mem_closedSet_iff_exists` / `mem_openSet_iff_exists` (`SqPack/Basic.lean`) are the same descriptions with
`cos angle`, `sin angle` for the frame. So:
* `Packable.hasPacking`       : a packing of ours is a packing of the archive (same centres, the frame of the angle);
* `packable_of_hasPacking`    : a packing of the archive is a packing of ours (every frame is the frame of an angle:
  `exists_angle`);
* `isOptimal_of_isMinimumSide`: for `n ≥ 1`, an exact value of the archive is an optimum in our sense.
-/

set_option linter.style.longLine false

noncomputable section

namespace SqPack

/-- The same unit square (same centre, the frame of the same angle) in the archive's type. -/
def USq.toArchive (s : USq) : SquarePackingArchive.PlacedSquare :=
  ⟨⟨s.x, s.y⟩, ⟨Real.cos s.angle, Real.sin s.angle, Real.cos_sq_add_sin_sq s.angle⟩⟩

/-- The closed squares agree. -/
theorem USq.toArchive_contains (s : USq) (px py : ℝ) :
    s.toArchive.Contains ⟨px, py⟩ ↔ ![px, py] ∈ s.closedSet := by
  rw [s.mem_closedSet_iff_exists]
  constructor
  · rintro ⟨a, b, ha, hb, hp⟩
    have hx : px = s.x + (a * Real.cos s.angle - b * Real.sin s.angle) :=
      congrArg SquarePackingArchive.Point.x hp
    have hy : py = s.y + (a * Real.sin s.angle + b * Real.cos s.angle) :=
      congrArg SquarePackingArchive.Point.y hp
    refine ⟨a, b, ha, hb, ?_, ?_⟩
    · change px = s.x + a * Real.cos s.angle - b * Real.sin s.angle
      linarith
    · change py = s.y + a * Real.sin s.angle + b * Real.cos s.angle
      linarith
  · rintro ⟨a, b, ha, hb, h0, h1⟩
    have h0' : px = s.x + a * Real.cos s.angle - b * Real.sin s.angle := h0
    have h1' : py = s.y + a * Real.sin s.angle + b * Real.cos s.angle := h1
    refine ⟨a, b, ha, hb, ?_⟩
    change SquarePackingArchive.Point.mk px py =
      SquarePackingArchive.Point.mk (s.x + (a * Real.cos s.angle - b * Real.sin s.angle))
        (s.y + (a * Real.sin s.angle + b * Real.cos s.angle))
    rw [h0', h1']
    congr 1 <;> ring

/-- The open squares agree. -/
theorem USq.toArchive_interiorContains (s : USq) (px py : ℝ) :
    s.toArchive.InteriorContains ⟨px, py⟩ ↔ ![px, py] ∈ s.openSet := by
  rw [s.mem_openSet_iff_exists]
  constructor
  · rintro ⟨a, b, ha, hb, hp⟩
    have hx : px = s.x + (a * Real.cos s.angle - b * Real.sin s.angle) :=
      congrArg SquarePackingArchive.Point.x hp
    have hy : py = s.y + (a * Real.sin s.angle + b * Real.cos s.angle) :=
      congrArg SquarePackingArchive.Point.y hp
    refine ⟨a, b, ha, hb, ?_, ?_⟩
    · change px = s.x + a * Real.cos s.angle - b * Real.sin s.angle
      linarith
    · change py = s.y + a * Real.sin s.angle + b * Real.cos s.angle
      linarith
  · rintro ⟨a, b, ha, hb, h0, h1⟩
    have h0' : px = s.x + a * Real.cos s.angle - b * Real.sin s.angle := h0
    have h1' : py = s.y + a * Real.sin s.angle + b * Real.cos s.angle := h1
    refine ⟨a, b, ha, hb, ?_⟩
    change SquarePackingArchive.Point.mk px py =
      SquarePackingArchive.Point.mk (s.x + (a * Real.cos s.angle - b * Real.sin s.angle))
        (s.y + (a * Real.sin s.angle + b * Real.cos s.angle))
    rw [h0', h1']
    congr 1 <;> ring

/-- A packing in our sense is a packing in the sense of the archive: the same squares, the same container
`[0, L]²`, no point in two open squares. -/
def toArchivePacking {n : ℕ} {L : ℝ} {s : Fin n → USq} (h : IsPacking L s) (hL : 0 ≤ L) :
    SquarePackingArchive.Packing n L where
  squares i := (s i).toArchive
  side_nonnegative := hL
  fits i := by
    intro p hp
    obtain ⟨px, py⟩ := p
    have hmem : ![px, py] ∈ (s i).closedSet := ((s i).toArchive_contains px py).mp hp
    have hb := mem_box.mp (h.1 i hmem)
    have h0 : 0 ≤ px ∧ px ≤ L := hb 0
    have h1 : 0 ≤ py ∧ py ≤ L := hb 1
    change 0 ≤ px ∧ px ≤ L ∧ 0 ≤ py ∧ py ≤ L
    exact ⟨h0.1, h0.2, h1.1, h1.2⟩
  disjoint i j hij := by
    intro p hp
    obtain ⟨px, py⟩ := p
    exact Set.disjoint_left.mp (h.2 i j hij) (((s i).toArchive_interiorContains px py).mp hp.1)
      (((s j).toArchive_interiorContains px py).mp hp.2)

/-- A side we can pack has a packing in the archive's sense. -/
theorem Packable.hasPacking {n : ℕ} {L : ℝ} (h : Packable n L) (hL : 0 ≤ L) :
    SquarePackingArchive.HasPacking n L := by
  obtain ⟨s, hs⟩ := h
  exact ⟨toArchivePacking hs hL⟩

/-- Every frame is the frame of an angle. -/
theorem exists_angle (c s : ℝ) (h : c ^ 2 + s ^ 2 = 1) : ∃ θ : ℝ, Real.cos θ = c ∧ Real.sin θ = s := by
  have hc1 : -1 ≤ c := by nlinarith [sq_nonneg s]
  have hc2 : c ≤ 1 := by nlinarith [sq_nonneg s]
  have hs2 : 1 - c ^ 2 = s ^ 2 := by linarith
  rcases le_or_gt 0 s with hs | hs
  · refine ⟨Real.arccos c, Real.cos_arccos hc1 hc2, ?_⟩
    rw [Real.sin_arccos, hs2, Real.sqrt_sq hs]
  · refine ⟨-Real.arccos c, ?_, ?_⟩
    · rw [Real.cos_neg, Real.cos_arccos hc1 hc2]
    · rw [Real.sin_neg, Real.sin_arccos, hs2, Real.sqrt_sq_eq_abs, abs_of_neg hs, neg_neg]

/-- A point of our closed square with the archive square's centre and an angle of its frame lies in the archive
square. -/
theorem archive_contains_of_mem {q : SquarePackingArchive.PlacedSquare} {θ : ℝ}
    (hc : Real.cos θ = q.frame.cosine) (hs : Real.sin θ = q.frame.sine) (p : Plane)
    (hp : p ∈ (USq.mk q.center.x q.center.y θ).closedSet) : q.Contains ⟨p 0, p 1⟩ := by
  obtain ⟨a, b, ha, hb, h0, h1⟩ := (USq.mem_closedSet_iff_exists _ p).mp hp
  have h0' : p 0 = q.center.x + a * Real.cos θ - b * Real.sin θ := h0
  have h1' : p 1 = q.center.y + a * Real.sin θ + b * Real.cos θ := h1
  rw [hc, hs] at h0' h1'
  refine ⟨a, b, ha, hb, ?_⟩
  change SquarePackingArchive.Point.mk (p 0) (p 1) =
    SquarePackingArchive.Point.mk (q.center.x + (a * q.frame.cosine - b * q.frame.sine))
      (q.center.y + (a * q.frame.sine + b * q.frame.cosine))
  rw [h0', h1']
  congr 1 <;> ring

/-- The same for the open squares. -/
theorem archive_interiorContains_of_mem {q : SquarePackingArchive.PlacedSquare} {θ : ℝ}
    (hc : Real.cos θ = q.frame.cosine) (hs : Real.sin θ = q.frame.sine) (p : Plane)
    (hp : p ∈ (USq.mk q.center.x q.center.y θ).openSet) : q.InteriorContains ⟨p 0, p 1⟩ := by
  obtain ⟨a, b, ha, hb, h0, h1⟩ := (USq.mem_openSet_iff_exists _ p).mp hp
  have h0' : p 0 = q.center.x + a * Real.cos θ - b * Real.sin θ := h0
  have h1' : p 1 = q.center.y + a * Real.sin θ + b * Real.cos θ := h1
  rw [hc, hs] at h0' h1'
  refine ⟨a, b, ha, hb, ?_⟩
  change SquarePackingArchive.Point.mk (p 0) (p 1) =
    SquarePackingArchive.Point.mk (q.center.x + (a * q.frame.cosine - b * q.frame.sine))
      (q.center.y + (a * q.frame.sine + b * q.frame.cosine))
  rw [h0', h1']
  congr 1 <;> ring

/-- A packing in the archive's sense is a packing in ours: the same centres, an angle for each frame. -/
theorem packable_of_hasPacking {n : ℕ} {L : ℝ} (h : SquarePackingArchive.HasPacking n L) :
    Packable n L := by
  obtain ⟨P⟩ := h
  have hθ : ∀ i, ∃ θ : ℝ, Real.cos θ = (P.squares i).frame.cosine ∧
      Real.sin θ = (P.squares i).frame.sine :=
    fun i => exists_angle _ _ (P.squares i).frame.unit
  choose θ hcos hsin using hθ
  refine ⟨fun i => USq.mk (P.squares i).center.x (P.squares i).center.y (θ i), ?_, ?_⟩
  · intro i p hp
    have hc := archive_contains_of_mem (hcos i) (hsin i) p hp
    have hcont : 0 ≤ p 0 ∧ p 0 ≤ L ∧ 0 ≤ p 1 ∧ p 1 ≤ L := P.fits i hc
    exact mem_box.mpr (Fin.forall_fin_two.mpr ⟨⟨hcont.1, hcont.2.1⟩, ⟨hcont.2.2.1, hcont.2.2.2⟩⟩)
  · intro i j hij
    refine Set.disjoint_left.mpr fun p hpi hpj => ?_
    exact P.disjoint i j hij ⟨p 0, p 1⟩
      ⟨archive_interiorContains_of_mem (hcos i) (hsin i) p hpi,
        archive_interiorContains_of_mem (hcos j) (hsin j) p hpj⟩

/-- The two notions of "n unit squares can be packed in side L" agree (the archive also asks `0 ≤ L`). -/
theorem hasPacking_iff {n : ℕ} {L : ℝ} :
    SquarePackingArchive.HasPacking n L ↔ Packable n L ∧ 0 ≤ L :=
  ⟨fun h => ⟨packable_of_hasPacking h, h.some.side_nonnegative⟩, fun h => h.1.hasPacking h.2⟩

/-- For `n ≥ 1`, an exact value of the archive is an optimum in our sense. -/
theorem isOptimal_of_isMinimumSide {n : ℕ} {L : ℝ} (hn : 0 < n)
    (h : SquarePackingArchive.IsMinimumSide n L) : IsOptimal n L :=
  ⟨packable_of_hasPacking h.1, fun L' h' => h.2 L' (h'.hasPacking (h'.nonneg hn))⟩

/-- For `n ≥ 1` the converse holds too: the two formal statements "s(n) = L" are equivalent. -/
theorem isMinimumSide_iff_isOptimal {n : ℕ} {L : ℝ} (hn : 0 < n) :
    SquarePackingArchive.IsMinimumSide n L ↔ IsOptimal n L :=
  ⟨isOptimal_of_isMinimumSide hn, fun h =>
    ⟨h.1.hasPacking (h.1.nonneg hn), fun L' h' => h.2 L' (packable_of_hasPacking h')⟩⟩

end SqPack
