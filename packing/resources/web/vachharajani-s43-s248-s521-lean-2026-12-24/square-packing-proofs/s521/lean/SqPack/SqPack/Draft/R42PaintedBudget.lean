import SqPack.Draft.R42PaintedFamily

open MeasureTheory Set

noncomputable section

namespace SqPack.Painted42

abbrev Slot (extra : ℕ) := Bool ⊕ Fin extra

def representative {extra : ℕ} : Slot extra → Slot 1
  | .inl edge => .inl edge
  | .inr _ => .inr 0

def offset {extra : ℕ} : Slot extra → ℤ
  | .inl false => 0
  | .inl true => (extra : ℤ) - 1
  | .inr index => (index.val : ℤ)

def band (depth : ℕ) {extra : ℕ} : Slot extra → Set ℝ
  | .inl false => Icc 0 ((depth : ℝ) + 1)
  | .inl true => Ioc ((depth : ℝ) + 1 + extra) (2 * (depth : ℝ) + 2 + extra)
  | .inr idx => Ioc ((depth : ℝ) + 1 + idx.val) ((depth : ℝ) + 2 + idx.val)

theorem band_measurable (depth : ℕ) {extra : ℕ} (slot : Slot extra) : MeasurableSet (band depth slot) := by
  rcases slot with edge | idx
  · cases edge <;> first | exact measurableSet_Icc | exact measurableSet_Ioc
  · exact measurableSet_Ioc

theorem band_moves (depth : ℕ) {extra : ℕ} (slot : Slot extra) (pos : ℝ) :
    pos ∈ band depth (representative slot) ↔ pos + offset slot ∈ band depth slot := by
  rcases slot with edge | idx
  · cases edge
    · simp [band,representative,offset]
    · simp only [band,representative,offset,mem_Ioc,Int.cast_sub,Int.cast_one,
        Nat.cast_one,Int.cast_natCast]; constructor <;> rintro ⟨lo,hi⟩ <;> constructor <;> linarith
  · simp only [band,representative,offset,mem_Ioc,Fin.val_zero,Nat.cast_zero,
      add_zero,Int.cast_natCast]; constructor <;> rintro ⟨lo,hi⟩ <;> constructor <;> linarith

theorem band_label (depth : ℕ) {extra : ℕ} (slot : Slot extra) {pos : ℝ}
    (inside : pos ∈ band depth (representative slot)) :
    marker depth (2 * depth + 3 : ℕ) pos = marker depth (2 * depth + 2 + extra : ℕ) (pos + offset slot) := by
  have hd : 0 ≤ (depth : ℝ) := Nat.cast_nonneg _
  have he : 0 ≤ (extra : ℝ) := Nat.cast_nonneg _
  push_cast
  rcases slot with edge | idx
  · cases edge
    · change 0 ≤ pos ∧ pos ≤ (depth : ℝ) + 1 at inside
      have old : pos < 2 * (depth : ℝ) + 3 - depth := by linarith
      have new : pos < 2 * (depth : ℝ) + 2 + extra - depth := by linarith
      simp [marker,offset,not_le_of_gt old,not_le_of_gt new]
    · change (depth : ℝ) + 1 + (1 : ℕ) < pos ∧ pos ≤ 2 * (depth : ℝ) + 2 + (1 : ℕ) at inside
      have cast : (offset (Sum.inl true : Slot extra) : ℝ) = (extra : ℝ) - 1 := by simp [offset]
      have old : (depth : ℝ) < pos := by push_cast at inside; linarith
      have new : (depth : ℝ) < pos + offset (Sum.inl true : Slot extra) := by rw [cast]; push_cast at inside; linarith
      have far : (2*(depth:ℝ)+2+extra-depth ≤ pos+offset (Sum.inl true : Slot extra)) ↔
          2*(depth:ℝ)+3-depth ≤ pos := by rw [cast]; constructor <;> intro found <;> linarith
      simp only [marker,not_le_of_gt old,not_le_of_gt new,if_false,far,Int.fract_add_intCast]
      rw [cast]; congr 2 <;> ring
  · have within : (depth : ℝ) + 1 < pos ∧ pos ≤ (depth : ℝ) + 2 := by simpa [band,representative] using inside
    have bound : (idx.val : ℝ) + 1 ≤ extra := by exact_mod_cast idx.isLt
    have old : (depth : ℝ) < pos := by linarith
    have oldRight : pos < 2*(depth:ℝ)+3-depth := by linarith
    have new : (depth : ℝ) < pos + offset (Sum.inr idx) := by simp [offset]; linarith [Nat.cast_nonneg (α := ℝ) idx.val]
    have newRight : pos + offset (Sum.inr idx) < 2*(depth:ℝ)+2+extra-depth := by simp [offset]; linarith
    simp [marker,not_le_of_gt old,not_le_of_gt oldRight,not_le_of_gt new,not_le_of_gt newRight,Int.fract_add_intCast]

theorem band_covers (depth extra : ℕ) {pos : ℝ} (lo : 0 ≤ pos) (hi : pos ≤ 2*(depth:ℝ)+2+extra) :
    ∃ slot : Slot extra, pos ∈ band depth slot := by
  by_cases west : pos ≤ (depth : ℝ)+1
  · exact ⟨.inl false,lo,west⟩
  by_cases east : (depth : ℝ)+1+extra < pos
  · exact ⟨.inl true,east,hi⟩
  have cubes (num : ℕ) (h : pos ≤ (depth : ℝ)+1+num) :
      ∃ idx : Fin num, (depth:ℝ)+1+idx.val < pos ∧ pos ≤ (depth:ℝ)+2+idx.val := by
    induction num with
    | zero => simp at h; exact (west h).elim
    | succ prior ih =>
      by_cases near : pos ≤ (depth:ℝ)+1+prior
      · obtain ⟨idx,bounds⟩ := ih near
        exact ⟨idx.castSucc,bounds⟩
      · refine ⟨Fin.last prior,lt_of_not_ge near,?_⟩
        change pos ≤ (depth:ℝ)+2+prior
        push_cast at h; linarith
  obtain ⟨idx,bounds⟩ := cubes extra (le_of_not_gt east)
  exact ⟨.inr idx,bounds⟩

def rectangle (depth : ℕ) {extra : ℕ} (east north : Slot extra) : Set Plane :=
  {point | point 0 ∈ band depth east ∧ point 1 ∈ band depth north}

theorem rectangle_measurable (depth : ℕ) {extra : ℕ} (east north : Slot extra) :
    MeasurableSet (rectangle depth east north) :=
  ((band_measurable depth east).preimage (measurable_pi_apply 0)).inter
    ((band_measurable depth north).preimage (measurable_pi_apply 1))

def massTable (seed : Measure Plane) (paint : Paint) (depth : ℕ) (east north : Slot 1) : ENNReal :=
  board seed paint depth (2*depth+3) (rectangle depth east north)

theorem rectangle_price (seed : Measure Plane) (paint : Paint) (depth extra : ℕ) (east north : Slot extra) :
    board seed paint depth (2*depth+2+extra) (rectangle depth east north) =
      massTable seed paint depth (representative east) (representative north) := by
  let shift : Lattice := ![offset east,offset north]
  symm
  apply region_mass seed paint (rectangle_measurable ..) (rectangle_measurable ..) shift
  · intro point
    exact and_congr (band_moves depth east _) (band_moves depth north _)
  · intro point mem
    funext axis
    fin_cases axis
    · exact band_label depth east mem.1
    · exact band_label depth north mem.2

def outside (table : Slot 1 → Slot 1 → ENNReal) : ENNReal := ∑ east : Bool, ∑ north : Bool, table (.inl east) (.inl north)
def walls (table : Slot 1 → Slot 1 → ENNReal) : ENNReal := (∑ edge : Bool, table (.inl edge) (.inr 0)) +
  ∑ edge : Bool, table (.inr 0) (.inl edge)
def core (table : Slot 1 → Slot 1 → ENNReal) : ENNReal := table (.inr 0) (.inr 0)

theorem count_rectangles (table : Slot 1 → Slot 1 → ENNReal) (extra : ℕ) :
    ∑ east : Slot extra, ∑ north : Slot extra, table (representative east) (representative north) =
      outside table + extra * walls table + (extra:ENNReal)^2 * core table := by
  simp [Slot,Fintype.sum_sum_type,representative,outside,walls,core,Finset.sum_add_distrib,
    nsmul_eq_mul,Finset.mul_sum,Fintype.sum_bool,pow_two] <;> ring

theorem budget (seed : Measure Plane) (paint : Paint) (depth extra : ℕ) :
    let table := massTable seed paint depth
    board seed paint depth (2*depth+2+extra) (box (2*depth+2+extra : ℕ)) ≤
      outside table + extra * walls table + (extra:ENNReal)^2 * core table := by
  let mass := board seed paint depth (2*depth+2+extra)
  have cover : box (2*depth+2+extra : ℕ) ⊆ ⋃ east : Slot extra, ⋃ north : Slot extra, rectangle depth east north := by
    intro point mem
    have bounds (axis : Fin 2) : 0 ≤ point axis ∧ point axis ≤ 2*(depth:ℝ)+2+extra := by simpa using mem axis
    obtain ⟨east,xx⟩ := band_covers depth extra (bounds 0).1 (bounds 0).2
    obtain ⟨north,yy⟩ := band_covers depth extra (bounds 1).1 (bounds 1).2
    exact mem_iUnion.mpr ⟨east,mem_iUnion.mpr ⟨north,xx,yy⟩⟩
  calc
    _ ≤ mass (⋃ east : Slot extra, ⋃ north : Slot extra, rectangle depth east north) := measure_mono cover
    _ ≤ ∑ east : Slot extra, mass (⋃ north : Slot extra, rectangle depth east north) := measure_iUnion_fintype_le ..
    _ ≤ ∑ east : Slot extra, ∑ north : Slot extra, mass (rectangle depth east north) :=
      Finset.sum_le_sum fun _ _ => measure_iUnion_fintype_le ..
    _ = _ := by simp only [mass,rectangle_price,count_rectangles]

theorem deficit_from_finite_prices {depth : ℕ} (positive : 0 < depth) (seed : Measure Plane) (paint : Paint)
    (reference : IsMeasureCover (2*depth+3 : ℕ) (board seed paint depth (2*depth+3)))
    (cheap : outside (massTable seed paint depth) < (((2*depth+2)^2-7 : ℕ) : ENNReal))
    (wall : walls (massTable seed paint depth) ≤ ((2*(2*depth+2) : ℕ) : ENNReal))
    (middle : core (massTable seed paint depth) ≤ 1) {side : ℕ} (wide : 2*depth+2 ≤ side) :
    IsOptimal (side^2-7) side := by
  apply optimal_of_reference seed paint reference _ wide
  intro size enough
  obtain ⟨extra,rfl⟩ := Nat.exists_eq_add_of_le enough
  let base := 2*depth+2
  let table := massTable seed paint depth
  have large : 7 ≤ base^2 := by
    have lower : 3 ≤ base := by dsimp [base]; omega
    exact le_trans (by decide : 7 ≤ 3^2) (Nat.pow_le_pow_left lower 2)
  have arithmetic : base^2-7 + (extra*(2*base)+extra^2) = (base+extra)^2-7 := by
    have expand : (base+extra)^2 = base^2+(extra*(2*base)+extra^2) := by ring
    omega
  have price : (extra:ENNReal)*walls table + (extra:ENNReal)^2*core table ≤
      ((extra*(2*base)+extra^2 : ℕ) : ENNReal) := by
    calc
      _ ≤ (extra:ENNReal)*((2*base : ℕ) : ENNReal) + (extra:ENNReal)^2*1 :=
        add_le_add (mul_le_mul_of_nonneg_left wall bot_le) (mul_le_mul_of_nonneg_left middle bot_le)
      _ = _ := by push_cast; ring
  apply (budget seed paint depth extra).trans_lt
  change outside table + _ + _ < _
  rw [add_assoc]
  calc
    _ ≤ outside table + ((extra*(2*base)+extra^2 : ℕ) : ENNReal) := add_le_add le_rfl price
    _ < ((base^2-7 : ℕ) : ENNReal) + ((extra*(2*base)+extra^2 : ℕ) : ENNReal) :=
      ENNReal.add_lt_add_right (ENNReal.natCast_ne_top _) cheap
    _ = _ := by rw [← Nat.cast_add, arithmetic]

#print axioms rectangle_price
#print axioms count_rectangles
#print axioms budget
#print axioms deficit_from_finite_prices

end SqPack.Painted42
