import SqPack.O1.SelectorCover
import SqPack.O1.SelectorData

/-!
# The theorem for boards with shifted rows, with the search split by single roots

* `Shelf.single_of_parts` : every root lies in one of the parts of `Shelf.partQ`;
* `Shelf.optimalQ`        : **the tests and these parts give `s(k² - d) = k`** (`Shelf.optimal` with the finer split).

The numbering and its proof are those of `FineQuarter` (`Board.rootQ_of_parts`).
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false

namespace SqPack.O1.Tangent

theorem Shelf.single_of_parts {S : Shelf} {p : Plan} {R : ℕ} (hR : 0 < R) (runs : ∀ r < R, S.partQ p R r = true) {k i j : ℕ} (hk : k < 256) (hi : i < S.b.P*S.b.w+1)
    (hj : j < S.b.P*S.b.w+1) : S.single p k i j = true := by
  have run := runs (((k*(S.b.P*S.b.w+1)+i)*(S.b.P*S.b.w+1)+j)%R) (Nat.mod_lt _ hR)
  unfold Shelf.partQ at run
  generalize S.b.P*S.b.w+1 = W at run hi hj
  have posW : 0 < W := by omega
  have one : ((k*W+i)*W+j)/W = k*W+i := by rw [Nat.add_comm, Nat.add_mul_div_right _ _ posW, Nat.div_eq_of_lt hj, Nat.zero_add]
  have two : ((k*W+i)*W+j)%W = j := by rw [Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hj]
  have three : (k*W+i)/W = k := by rw [Nat.add_comm, Nat.add_mul_div_right _ _ posW, Nat.div_eq_of_lt hi, Nat.zero_add]
  have four : (k*W+i)%W = i := by rw [Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hi]
  have room : (k*W+i)*W+j ≤ 256*(W*W) := by
    have below : k*W+i+1 ≤ 256*W := by
      have more : (k+1)*W ≤ 256*W := Nat.mul_le_mul_right _ hk
      have same : (k+1)*W = k*W+W := by ring
      omega
    have more : (k*W+i+1)*W ≤ 256*W*W := Nat.mul_le_mul_right _ below
    have same : (k*W+i+1)*W = (k*W+i)*W+W := by ring
    rw [← Nat.mul_assoc]
    omega
  have here := List.all_eq_true.mp run (((k*W+i)*W+j)/R) (List.mem_range.mpr (Nat.lt_succ_of_le (Nat.div_le_div_right room)))
  rw [Nat.div_add_mod', one, two, three, four] at here
  rcases Bool.or_eq_true_iff.mp here with bad | good
  · exact absurd (of_decide_eq_true bad) (by omega)
  · exact good

theorem Shelf.halfAxes_short (S : Shelf) (p : Plan) (k : ℕ) (half : 1 ≤ S.b.P/2) (wide : 2 ≤ S.b.w) : (S.halfAxes p k).length < S.b.P*S.b.w+1 := by
  have bound : (S.halfAxes p k).length ≤ max (2*(S.b.P/2*S.b.w-S.b.P/2)+1) (S.b.P/2*S.b.w) := axes_length _ _ _
  have double : 2*(S.b.P/2*S.b.w) ≤ S.b.P*S.b.w := by
    rw [← Nat.mul_assoc]
    exact Nat.mul_le_mul_right _ (Nat.mul_div_le _ _)
  have cells : S.b.P/2*2 ≤ S.b.P/2*S.b.w := Nat.mul_le_mul_left _ wide
  omega

/-- **The tests and the parts of the search, split by single roots, give `s(k² - d) = k`.** -/
theorem Shelf.optimalQ (S : Shelf) (p : Plan) {d R : ℕ} (few : d < S.b.w*S.b.w) (ready : S.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, S.partQ p R r = true) :
    IsOptimal (S.b.w*S.b.w-d) S.b.w := by
  have shape : S.shape = true := (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp ready).1).1
  obtain ⟨-, half, wide, -⟩ := of_decide_eq_true (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp shape).1).1
  refine S.optimal p few ready (R := 1) Nat.one_pos fun r hr => ?_
  obtain rfl : r = 0 := by omega
  unfold Shelf.part
  refine List.all_eq_true.mpr fun q _ => ?_
  rw [Nat.mul_one, Nat.add_zero]
  rcases Nat.lt_or_ge (q/(S.b.P*S.b.w+1)) 256 with low | high
  · refine Bool.or_eq_true_iff.mpr (Or.inr ?_)
    unfold Shelf.task
    split
    · rfl
    · next A place =>
      refine List.all_eq_true.mpr fun D memD => ?_
      obtain ⟨j, placeD⟩ := List.mem_iff_getElem?.mp memD
      have short := (List.getElem?_eq_some_iff.mp placeD).1
      have run := Shelf.single_of_parts hR runs low (i := q%(S.b.P*S.b.w+1)) (j := j) (Nat.mod_lt _ (Nat.succ_pos _)) (short.trans (S.halfAxes_short p _ half wide))
      unfold Shelf.single at run
      rw [place] at run
      dsimp only at run
      rw [placeD] at run
      exact run
  · exact Bool.or_eq_true_iff.mpr (Or.inl (decide_eq_true high))

#print axioms Shelf.single_of_parts
#print axioms Shelf.optimalQ

end SqPack.O1.Tangent
