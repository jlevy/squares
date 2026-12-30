import SqPack.O1.TanCore

namespace Astra521

open SqPack.O1.Tangent

def quarter23 : String := include_str "Table.dat"

def encoded23 : Nat := Id.run do
  let mut result := 0
  for line in (quarter23.splitOn "\n").reverse do
    if !line.isEmpty then
      let mut row := 0
      for entry in (line.splitOn " ").reverse do
        row := (row <<< 32) + entry.toNat!
      result := (result <<< 7360) + row
  return result

def candidate23 := Board.ofRaw 20 23 23 encoded23

def candidatePlan := Plan.of 20 12 90

def run (index : Nat) : Bool := candidate23.part candidatePlan 12288 index

def receipt (group : Nat) : Bool :=
  (List.range 8).all fun slot => run (group + 1536 * slot)

end Astra521
