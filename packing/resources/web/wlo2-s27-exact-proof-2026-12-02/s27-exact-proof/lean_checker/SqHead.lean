/-
SqHead -- `sqhead`, the header check of the exclusion certificates of the s(27) lower bound.

`sqhead SUPPORT file.cert` parses the certificate with the parser of `sqcheck` (`Parse.parseCert` of
`SqCli.lean`, packing-26-unit-squares, commit 62c2534d67872d16757482f12a92a4a87c42ed75, unchanged) and
checks `SqLeaf27.rackHeaderOk SUPPORT` on the result: the board is 71339/12500, the core half-side is
9999/20000, the 32 marks are those of the rack, and every assigned mark lies in the support (the bit mask
`SUPPORT`).  It does not run the checker.  On success it prints the same counts that `sqcheck` prints for
the same file (`steps`, `cuts`, `pair`, `leaves`, `splits`, `tiles`), which is how the driver
`s27_lean_headers.py` ties this run to the run of `sqcheck`: the same bytes (SHA-256), the same parser, the
same counts.

`lean27/Sq27/Proj.lean` proves `rackHeaderOk m c = true → HeaderOK27 m c` (`rackHeaderOk_sound`) and
`externalRun27_of_checks`: this check together with `SqCheck.checkCertFast c = .ok used` on the same
certificate `c` is the statement `ExternalRun27`.
-/
import SqCli
import SqLeaf27Header

open SqCheck

namespace SqHead

def headFile (mask : Nat) (path : String) : IO Bool := do
  let bytes ← IO.FS.readBinFile path
  match Parse.parseCert bytes with
  | .error (step, msg) =>
    IO.println s!"REJECT {path} step {step}: {msg} (parse)"
    return false
  | .ok cert =>
    let (cuts, pairs, splits, leaves) := countSteps cert.steps
    if SqLeaf27.rackHeaderOk mask cert then
      IO.println s!"HEADER-OK {path} support={mask} steps={cert.steps.length} cuts={cuts} pair={pairs} leaves={leaves} splits={splits} tiles={joinInt cert.tiles}"
      return true
    else
      IO.println s!"REJECT {path} header: the header is not the rack for this support"
      return false

def headMain (args : List String) : IO UInt32 := do
  match args with
  | [sup, path] =>
    match sup.toNat? with
    | none =>
      IO.println "usage: sqhead SUPPORT file.cert"
      return 2
    | some m => return (if (← headFile m path) then 0 else 1)
  | _ =>
    IO.println "usage: sqhead SUPPORT file.cert"
    return 2

end SqHead
