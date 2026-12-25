import SqPack.Draft.R51BandTicket

/-!
Round 53 (Fable): THE NATURAL-NUMBER FORM OF THE REVIEWER'S MOVING-PANEL TEST.

Her band rule pays a pixel by moving panels (`Common51.Panel`, `Panel.OK`, `pixel_sound`): per panel sixteen
corner tests `cornerOK`, each four box comparisons and two absolute values of rational bilinear forms.
Here the same tests over ONE natural denominator `den` (every coordinate of the leaf, of the frame and of the
panel as a natural numerator): a corner is eight comparisons of natural numbers (`CornerN`), and

* `ok_of_nat` / `ok_all` : the natural tests give HER `Panel.OK` for the panel `PanelN.toQ den panel`,
* `ordered_of_nat`       : her order hypothesis of `pixel_sound`,
* `cost_sum`             : her `∑ idx, (panels idx).cost site` as one quotient of two natural sums,

so that `Common51.pixel_sound` is used unchanged: her statement and her soundness proof stay the control.
-/

noncomputable section

namespace SqPack.Panel53

open Ticket51 Common51

/-- One corner of a panel in natural numerators over `den` (frame `along / den`, `across / den`, both positive;
leaf corner `cx / den`, `cy / den`; point `xx / den`, `yy / den`; pixel `[east, east + 1] x [north, north + 1]`). -/
def CornerN (den along across cx cy east north xx yy : ℕ) : Prop :=
  east * den ≤ xx ∧ xx ≤ (east + 1) * den ∧ north * den ≤ yy ∧ yy ≤ (north + 1) * den ∧
  along * xx + across * yy ≤ along * along + across * across + along * cx + across * cy ∧
  along * cx + across * cy ≤ along * along + across * across + along * xx + across * yy ∧
  along * yy + across * cx ≤ along * along + across * across + along * cy + across * xx ∧
  along * cy + across * xx ≤ along * along + across * across + along * yy + across * cx

instance (den along across cx cy east north xx yy : ℕ) :
    Decidable (CornerN den along across cx cy east north xx yy) := by unfold CornerN; infer_instance

theorem abs_first (d a b x y c e A B X Y C E : ℚ) (hd : 0 < d)
    (ea : a * d = A) (eb : b * d = B) (ex : x * d = X) (ey : y * d = Y) (ec : c * d = C) (ee : e * d = E)
    (h1 : A * X + B * Y ≤ A * A + B * B + A * C + B * E)
    (h2 : A * C + B * E ≤ A * A + B * B + A * X + B * Y) :
    |a * (x - c) + b * (y - e)| ≤ a ^ 2 + b ^ 2 := by
  subst ea eb ex ey ec ee
  have dd : 0 < d * d := mul_pos hd hd
  rw [abs_le]
  constructor
  · have step : d * d * (-(a ^ 2 + b ^ 2)) ≤ d * d * (a * (x - c) + b * (y - e)) := by
      first | linarith [h2] | nlinarith [h1, h2]
    exact le_of_mul_le_mul_left step dd
  · have step : d * d * (a * (x - c) + b * (y - e)) ≤ d * d * (a ^ 2 + b ^ 2) := by
      first | linarith [h1] | nlinarith [h1, h2]
    exact le_of_mul_le_mul_left step dd

theorem abs_second (d a b x y c e A B X Y C E : ℚ) (hd : 0 < d)
    (ea : a * d = A) (eb : b * d = B) (ex : x * d = X) (ey : y * d = Y) (ec : c * d = C) (ee : e * d = E)
    (h1 : A * Y + B * C ≤ A * A + B * B + A * E + B * X)
    (h2 : A * E + B * X ≤ A * A + B * B + A * Y + B * C) :
    |a * (y - e) + (-b) * (x - c)| ≤ a ^ 2 + b ^ 2 := by
  subst ea eb ex ey ec ee
  have dd : 0 < d * d := mul_pos hd hd
  rw [abs_le]
  constructor
  · have step : d * d * (-(a ^ 2 + b ^ 2)) ≤ d * d * (a * (y - e) + (-b) * (x - c)) := by
      first | linarith [h2] | nlinarith [h1, h2]
    exact le_of_mul_le_mul_left step dd
  · have step : d * d * (a * (y - e) + (-b) * (x - c)) ≤ d * d * (a ^ 2 + b ^ 2) := by
      first | linarith [h1] | nlinarith [h1, h2]
    exact le_of_mul_le_mul_left step dd

theorem corner_of_nat (leaf : Leaf) (frame : Frame) (east north : ℕ) (site : Fin 4)
    (den along across cx cy xx yy : ℕ) (denPos : 0 < den)
    (ha : frame.along = (along : ℚ) / den) (hb : frame.across = (across : ℚ) / den)
    (hx : leaf.cornerX site = (cx : ℚ) / den) (hy : leaf.cornerY site = (cy : ℚ) / den)
    (test : CornerN den along across cx cy east north xx yy) :
    cornerOK leaf frame east north site ((xx : ℚ) / den) ((yy : ℚ) / den) := by
  obtain ⟨t1, t2, t3, t4, t5, t6, t7, t8⟩ := test
  have d : (0 : ℚ) < (den : ℚ) := by exact_mod_cast denPos
  have ne : (den : ℚ) ≠ 0 := d.ne'
  have cancel (value : ℕ) : (value : ℚ) / den * den = value := by
    first | exact div_mul_cancel₀ _ ne | field_simp
  unfold cornerOK
  rw [ha, hb, hx, hy]
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [le_div_iff₀ d]; exact_mod_cast t1
  · rw [div_le_iff₀ d]; exact_mod_cast t2
  · rw [le_div_iff₀ d]; exact_mod_cast t3
  · rw [div_le_iff₀ d]; exact_mod_cast t4
  · exact abs_first (den : ℚ) _ _ _ _ _ _ along across xx yy cx cy d (cancel along) (cancel across)
      (cancel xx) (cancel yy) (cancel cx) (cancel cy) (by exact_mod_cast t5) (by exact_mod_cast t6)
  · exact abs_second (den : ℚ) _ _ _ _ _ _ along across xx yy cx cy d (cancel along) (cancel across)
      (cancel xx) (cancel yy) (cancel cx) (cancel cy) (by exact_mod_cast t7) (by exact_mod_cast t8)

/-- A moving panel in natural numerators over a denominator given apart. -/
structure PanelN where
  low : ℕ
  high : ℕ
  left0 : Fin 4 → ℕ
  right0 : Fin 4 → ℕ
  left1 : Fin 4 → ℕ
  right1 : Fin 4 → ℕ

/-- The reviewer's rational panel of a natural one. -/
def PanelN.toQ (den : ℕ) (panel : PanelN) : Panel :=
  ⟨(panel.low : ℚ) / den, (panel.high : ℚ) / den, fun site => (panel.left0 site : ℚ) / den,
    fun site => (panel.right0 site : ℚ) / den, fun site => (panel.left1 site : ℚ) / den,
    fun site => (panel.right1 site : ℚ) / den⟩

/-- The natural copy of `Common51.Panel.OK` (`starts` = the numerators of her `starts`). -/
def PanelN.Test (panel : PanelN) (den along across : ℕ) (cx cy starts : Fin 4 → ℕ) (east north : ℕ) : Prop :=
  panel.low < panel.high ∧ ∀ site : Fin 4,
    CornerN den along across (cx site) (cy site) east north (panel.left0 site) (starts site + panel.low) ∧
    CornerN den along across (cx site) (cy site) east north (panel.right0 site) (starts site + panel.low) ∧
    CornerN den along across (cx site) (cy site) east north (panel.left1 site) (starts site + panel.high) ∧
    CornerN den along across (cx site) (cy site) east north (panel.right1 site) (starts site + panel.high)

instance (panel : PanelN) (den along across : ℕ) (cx cy starts : Fin 4 → ℕ) (east north : ℕ) :
    Decidable (panel.Test den along across cx cy starts east north) := by unfold PanelN.Test; infer_instance

/-- The link of a leaf and its frame with their natural numerators (ten rational equalities, once a leaf). -/
def Linked (leaf : Leaf) (frame : Frame) (den along across : ℕ) (cx cy : Fin 4 → ℕ) : Prop :=
  0 < den ∧ frame.along = (along : ℚ) / den ∧ frame.across = (across : ℚ) / den ∧
    (∀ site, leaf.cornerX site = (cx site : ℚ) / den) ∧ (∀ site, leaf.cornerY site = (cy site : ℚ) / den)

instance (leaf : Leaf) (frame : Frame) (den along across : ℕ) (cx cy : Fin 4 → ℕ) :
    Decidable (Linked leaf frame den along across cx cy) := by unfold Linked; infer_instance

theorem ok_of_nat (leaf : Leaf) (frame : Frame) (east north : ℕ) (startsQ : Fin 4 → ℚ)
    (den along across : ℕ) (cx cy starts : Fin 4 → ℕ) (panel : PanelN)
    (linked : Linked leaf frame den along across cx cy)
    (hs : ∀ site, startsQ site = (starts site : ℚ) / den)
    (test : panel.Test den along across cx cy starts east north) :
    (panel.toQ den).OK leaf frame east north startsQ := by
  obtain ⟨denPos, ha, hb, hx, hy⟩ := linked
  obtain ⟨order, corners⟩ := test
  have d : (0 : ℚ) < (den : ℚ) := by exact_mod_cast denPos
  unfold Panel.OK
  refine ⟨?_, fun site => ?_⟩
  · show (panel.low : ℚ) / den < (panel.high : ℚ) / den
    have lt : (panel.low : ℚ) < panel.high := by exact_mod_cast order
    first
      | exact div_lt_div_of_pos_right lt d
      | exact (div_lt_div_iff_of_pos_right d).mpr lt
      | (rw [div_lt_iff₀ d, div_mul_cancel₀ _ d.ne']; exact lt)
  · obtain ⟨c1, c2, c3, c4⟩ := corners site
    have move (value : ℕ) :
        startsQ site + (value : ℚ) / den = ((starts site + value : ℕ) : ℚ) / den := by
      rw [hs site, Nat.cast_add, add_div]
    refine ⟨?_, ?_, ?_, ?_⟩
    · show cornerOK leaf frame east north site ((panel.left0 site : ℚ) / den)
        (startsQ site + (panel.low : ℚ) / den)
      rw [move]
      exact corner_of_nat leaf frame east north site den along across (cx site) (cy site) _ _ denPos ha hb
        (hx site) (hy site) c1
    · show cornerOK leaf frame east north site ((panel.right0 site : ℚ) / den)
        (startsQ site + (panel.low : ℚ) / den)
      rw [move]
      exact corner_of_nat leaf frame east north site den along across (cx site) (cy site) _ _ denPos ha hb
        (hx site) (hy site) c2
    · show cornerOK leaf frame east north site ((panel.left1 site : ℚ) / den)
        (startsQ site + (panel.high : ℚ) / den)
      rw [move]
      exact corner_of_nat leaf frame east north site den along across (cx site) (cy site) _ _ denPos ha hb
        (hx site) (hy site) c3
    · show cornerOK leaf frame east north site ((panel.right1 site : ℚ) / den)
        (startsQ site + (panel.high : ℚ) / den)
      rw [move]
      exact corner_of_nat leaf frame east north site den along across (cx site) (cy site) _ _ denPos ha hb
        (hx site) (hy site) c4

/-- Every panel of a pixel: the first hypothesis of `Common51.pixel_sound`. -/
theorem ok_all {count : ℕ} (leaf : Leaf) (frame : Frame) (east north : ℕ) (startsQ : Fin 4 → ℚ)
    (den along across : ℕ) (cx cy starts : Fin 4 → ℕ) (panels : Fin count → PanelN)
    (linked : Linked leaf frame den along across cx cy)
    (hs : ∀ site, startsQ site = (starts site : ℚ) / den)
    (tests : ∀ idx, (panels idx).Test den along across cx cy starts east north) :
    ∀ idx, ((panels idx).toQ den).OK leaf frame east north startsQ :=
  fun idx => ok_of_nat leaf frame east north startsQ den along across cx cy starts (panels idx) linked hs
    (tests idx)

/-- The second hypothesis of `Common51.pixel_sound`. -/
theorem ordered_of_nat {count : ℕ} (den : ℕ) (panels : Fin count → PanelN)
    (order : ∀ first last, first < last → (panels first).high ≤ (panels last).low) :
    ∀ first last, first < last → ((panels first).toQ den).high ≤ ((panels last).toQ den).low := by
  intro first last before
  show ((panels first).high : ℚ) / den ≤ ((panels last).low : ℚ) / den
  have le : ((panels first).high : ℚ) ≤ (panels last).low := by exact_mod_cast order first last before
  first
    | exact div_le_div_of_nonneg_right le (Nat.cast_nonneg den)
    | gcongr

/-- The two natural sums of the costs of a pixel's panels. -/
def plusN {count : ℕ} (panels : Fin count → PanelN) (site : Fin 4) : ℕ :=
  ∑ idx, ((panels idx).high - (panels idx).low) * ((panels idx).right0 site + (panels idx).right1 site)

def minusN {count : ℕ} (panels : Fin count → PanelN) (site : Fin 4) : ℕ :=
  ∑ idx, ((panels idx).high - (panels idx).low) * ((panels idx).left0 site + (panels idx).left1 site)

theorem cost_sum {count : ℕ} (den : ℕ) (panels : Fin count → PanelN)
    (order : ∀ idx, (panels idx).low ≤ (panels idx).high) (site : Fin 4) :
    ∑ idx, ((panels idx).toQ den).cost site =
      ((plusN panels site : ℚ) - (minusN panels site : ℚ)) / (2 * den * den) := by
  unfold plusN minusN
  rw [Nat.cast_sum, Nat.cast_sum, ← Finset.sum_sub_distrib, Finset.sum_div]
  refine Finset.sum_congr rfl fun idx _ => ?_
  show (((panels idx).high : ℚ) / den - ((panels idx).low : ℚ) / den) *
      (((panels idx).right0 site : ℚ) / den - ((panels idx).left0 site : ℚ) / den +
        (((panels idx).right1 site : ℚ) / den - ((panels idx).left1 site : ℚ) / den)) / 2 = _
  rw [Nat.cast_mul, Nat.cast_mul, Nat.cast_sub (order idx), Nat.cast_add, Nat.cast_add]
  ring

#print axioms ok_all
#print axioms ordered_of_nat
#print axioms cost_sum

end SqPack.Panel53
