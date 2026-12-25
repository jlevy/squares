import SqPack.Draft.R53PanelN
import SqPack.Draft.R51SlabSum
import SqPack.Draft.R51MixedPrices
import SqPack.Draft.R51FastKit

open MeasureTheory

noncomputable section

namespace SqPack.Pixel53

open Ticket51 Common51 Fast51 Panel53 Chord49

structure Coordinates where
  den : ℕ
  along : ℕ
  across : ℕ
  cx : Fin 4 → ℕ
  cy : Fin 4 → ℕ

inductive Receipt where
  | fixed (pieces : List Slab)
  | moving (starts : Fin 4 → ℕ) (pieces : List PanelN)
  | rational (starts : Fin 4 → ℚ) (pieces : List Panel)

def Receipt.area (coord : Coordinates) (site : Fin 4) : Receipt → ℚ
  | .fixed pieces => ∑ idx : Fin pieces.length, (pieces.get idx).area
  | .moving _ pieces => ((plusN pieces.get site : ℚ) - (minusN pieces.get site : ℚ)) / (2 * coord.den * coord.den)
  | .rational _ pieces => ∑ idx : Fin pieces.length, (pieces.get idx).cost site

def Receipt.OK (leaf : Leaf) (frame : Frame) (coord : Coordinates) (east north : ℕ) : Receipt → Prop
  | .fixed pieces => (∀ idx, SlabOK leaf frame east north (pieces.get idx)) ∧
    (∀ idx, 0 ≤ (pieces.get idx).area) ∧ ∀ first last, first < last → (pieces.get first).high ≤ (pieces.get last).low
  | .moving starts pieces => (∀ idx, (pieces.get idx).Test coord.den coord.along coord.across coord.cx coord.cy starts east north) ∧
    ∀ first last, first < last → (pieces.get first).high ≤ (pieces.get last).low
  | .rational starts pieces => (∀ idx, (pieces.get idx).OK leaf frame east north starts) ∧
    ∀ first last, first < last → (pieces.get first).high ≤ (pieces.get last).low

instance (leaf : Leaf) (frame : Frame) (coord : Coordinates) (east north : ℕ) (bill : Receipt) :
    Decidable (bill.OK leaf frame coord east north) := by cases bill <;> unfold Receipt.OK <;> infer_instance

theorem Receipt.paid (leaf : Leaf) (proper : leaf.Proper) (frame : Frame) (frameOK : FrameOK leaf frame)
    (coord : Coordinates) (linked : Linked leaf frame coord.den coord.along coord.across coord.cx coord.cy)
    (east north : ℕ) (bill : Receipt) (ok : bill.OK leaf frame coord east north)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    ENNReal.ofReal (mix (location leaf tile) (fun site => (bill.area coord site : ℝ))) ≤
      volume (tile.closedSet ∩ Board49.cellAt east north) := by
  cases bill with
  | fixed pieces =>
    change ENNReal.ofReal (mix (location leaf tile) (fun _ => ((∑ idx : Fin pieces.length, (pieces.get idx).area : ℚ) : ℝ))) ≤ _
    rw [mix_const (location leaf tile) (bilinear_sum _ _)]
    exact slab_sum_credit leaf proper frame frameOK east north pieces.get ok.1 ok.2.1 ok.2.2 tile turn inside
  | rational starts pieces =>
    exact pixel_sound leaf proper frame frameOK east north starts pieces.get ok.1 ok.2 tile turn inside
  | moving starts pieces =>
    let startsQ := fun site => (starts site : ℚ) / coord.den
    have shapes (site : Fin 4) : ((Receipt.moving starts pieces).area coord site) =
        ∑ idx, ((pieces.get idx).toQ coord.den).cost site :=
      (cost_sum coord.den pieces.get (fun idx => (ok.1 idx).1.le) site).symm
    simp only [shapes]
    exact pixel_sound leaf proper frame frameOK east north startsQ (fun idx => (pieces.get idx).toQ coord.den)
      (ok_all leaf frame east north startsQ coord.den coord.along coord.across coord.cx coord.cy starts pieces.get linked
        (fun _ => rfl) ok.1) (ordered_of_nat coord.den pieces.get ok.2) tile turn inside

structure Entry where
  key : ℕ × ℕ
  extra : ℕ
  receipt : Receipt

def keys (bank : List Entry) := (bank.map Entry.key).toFinset

def read (bank : List Entry) (key : ℕ × ℕ) : Entry :=
  (bank.find? (fun entry => entry.key == key)).getD ⟨key, 0, .fixed []⟩

def extras (bank : List Entry) (east north : ℕ) := (read bank (east,north)).extra

def credits (bank : List Entry) (coord : Coordinates) (den : ℕ) (site : Fin 4) : ℚ :=
  ∑ key ∈ keys bank, ((read bank key).extra : ℚ) / den * (read bank key).receipt.area coord site

def BankOK (bank : List Entry) (leaf : Leaf) (frame : Frame) (coord : Coordinates) : Prop :=
  ∀ key ∈ keys bank, key.1 < 23 ∧ key.2 < 23 ∧ (read bank key).receipt.OK leaf frame coord key.1 key.2

instance (bank : List Entry) (leaf : Leaf) (frame : Frame) (coord : Coordinates) :
    Decidable (BankOK bank leaf frame coord) := by unfold BankOK; infer_instance

theorem fitted (kit : Kit) (valid : kit.OK) (frame : Frame) (frameOK : FrameOK kit.leaf frame)
    (coord : Coordinates) (linked : Linked kit.leaf frame coord.den coord.along coord.across coord.cx coord.cy)
    (bank : List Entry) (ok : BankOK bank kit.leaf frame coord)
    (extra : kit.extra = extras bank) (value : kit.credits = credits bank coord kit.den)
    (tile : USq) (turn : ℝ) (inside : Inside kit.leaf tile turn) (fits : tile.closedSet ⊆ box 23) :
    1 ≤ Painted42.board Board49.seed Board49.paint 10 23 tile.closedSet := by
  apply kit.fitted valid tile turn inside fits
  rw [extra,value]
  exact mixed_prices tile (location kit.leaf tile) kit.den (extras bank) (keys bank)
    (fun key site => (read bank key).receipt.area coord site)
    (fun key mem => ⟨(ok key mem).1,(ok key mem).2.1⟩)
    (fun key mem => (read bank key).receipt.paid kit.leaf valid.proper frame frameOK coord linked key.1 key.2
      (ok key mem).2.2 tile turn inside)

#print axioms Receipt.paid
#print axioms fitted

end SqPack.Pixel53
