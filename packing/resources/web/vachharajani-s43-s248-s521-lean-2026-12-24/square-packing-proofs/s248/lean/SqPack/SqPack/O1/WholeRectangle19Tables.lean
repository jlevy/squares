import SqPack.O1.WholeRectangle19
import SqPack.O1.MidTable6
import SqPack.O1.MidTable7
import SqPack.O1.MidTable8
import SqPack.O1.MidTable9
import SqPack.O1.MidTable10
import SqPack.O1.MidTable11
import SqPack.O1.MidTable12
import SqPack.O1.MidTable13
import SqPack.O1.MidTable14
import SqPack.O1.MidTable15
import SqPack.O1.MidTable16
import SqPack.O1.MidTable17
import SqPack.O1.MidTable18
import SqPack.O1.MidTable19
import SqPack.O1.LowTable20
import SqPack.O1.LowTable21

/-!
# The whole rectangle for all `a, b ≥ 19`, from the cover conditions of sixteen explicit tables

`WholeRectangle19` takes any sixteen measures with the properties of `LowTable`.  Here the measures are sixteen integer tables (`midTableOf`), one for
each width from 6 to 21: of height 20 for the widths 6 to 19, of height 21 for the widths 20 and 21 (`midHeight`).  Their period, their lines and
their masses are proved, by the kernel where numbers are compared.  What stays a hypothesis is `MidCovers w`, `6 ≤ w ≤ 21`: every closed unit square,
any rotation, inside `[0, w] × [0, midHeight w]` has mass at least 1 on the table of width `w`.  (The other hypothesis, the cover of side 23, is a
theorem of the family with native evaluation.)

* `one_side_full_19_of_tables` : `b ≥ 19`, `a ≥ 1`: `a b - 7` unit squares in `[0, A] × [0, b]` force `a ≤ A`;
* `whole_rectangle_19_of_tables` : `a, b ≥ 19`, `A ≤ a`, `B ≤ b`: `a b - 7` unit squares in `[0, A] × [0, B]` force `A = a` and `B = b`.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-- The table of the width `w`, `6 ≤ w ≤ 21`. -/
def midTableOf : ℕ → Grid
  | 6 => Mid6.table
  | 7 => Mid7.table
  | 8 => Mid8.table
  | 9 => Mid9.table
  | 10 => Mid10.table
  | 11 => Mid11.table
  | 12 => Mid12.table
  | 13 => Mid13.table
  | 14 => Mid14.table
  | 15 => Mid15.table
  | 16 => Mid16.table
  | 17 => Mid17.table
  | 18 => Mid18.table
  | 19 => Mid19.table
  | 20 => Low20.table
  | _ => Low21.table

/-- Its height: 20 up to the width 19, else 21. -/
def midHeight (w : ℕ) : ℕ := if w ≤ 19 then 20 else 21

/-- The cover condition of the table of width `w`: the one property that is not proved here. -/
def MidCovers (w : ℕ) : Prop := IsRectCover ![(w:ℝ), ((midHeight w : ℕ) : ℝ)] (midTableOf w).measure

theorem mid_of_table {w : ℕ} (least : 6 ≤ w) (most : w ≤ 19) (cover : MidCovers w) : LowTable w 19 (midTableOf w).measure := by
  interval_cases w
  · exact Mid6.light cover
  · exact Mid7.light cover
  · exact Mid8.light cover
  · exact Mid9.light cover
  · exact Mid10.light cover
  · exact Mid11.light cover
  · exact Mid12.light cover
  · exact Mid13.light cover
  · exact Mid14.light cover
  · exact Mid15.light cover
  · exact Mid16.light cover
  · exact Mid17.light cover
  · exact Mid18.light cover
  · exact Mid19.light cover

theorem twenty_of_table (cover : MidCovers 20) : LowTable 20 20 (midTableOf 20).measure := by
  have tall : Low20.table.B = 21 := rfl
  exact Low20.table.low_of_cover tall Low20.repeats Low20.whole Low20.row Low20.less cover

theorem twentyone_of_table (cover : MidCovers 21) : LowTable 21 21 (midTableOf 21).measure := by
  have tall : Low21.table.B = 21 := rfl
  exact Low21.table.last_of_cover tall Low21.repeats Low21.whole Low21.row Low21.less cover

/-- **One side full from the height 19 on**, from the cover conditions of the explicit tables. -/
theorem one_side_full_19_of_tables (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 21 → MidCovers w) {a b : ℕ} (pos : 1 ≤ a) (tall : 19 ≤ b) {A : ℝ}
    (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A :=
  one_side_full_from_19 cover (fun w least most => ⟨_, mid_of_table least most (tables w least (by omega))⟩)
    ⟨_, twenty_of_table (tables 20 (by norm_num) (by norm_num))⟩ ⟨_, twentyone_of_table (tables 21 (by norm_num) le_rfl)⟩ pos tall packed

/-- **The whole rectangle for all `a, b ≥ 19`**, from the cover conditions of the explicit tables. -/
theorem whole_rectangle_19_of_tables (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 21 → MidCovers w) {a b : ℕ} (wide : 19 ≤ a) (tall : 19 ≤ b) {A B : ℝ}
    (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b :=
  whole_rectangle_from_19 cover (fun w least most => ⟨_, mid_of_table least most (tables w least (by omega))⟩)
    ⟨_, twenty_of_table (tables 20 (by norm_num) (by norm_num))⟩ ⟨_, twentyone_of_table (tables 21 (by norm_num) le_rfl)⟩ wide tall inA inB packed

#print axioms mid_of_table
#print axioms twenty_of_table
#print axioms twentyone_of_table
#print axioms one_side_full_19_of_tables
#print axioms whole_rectangle_19_of_tables

end SqPack.O1
