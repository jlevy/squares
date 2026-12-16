/-
This lane's own control for the review of issue 1293. The trace is the source's 1ffe00.p18,
which proves that no scene owns marks 9 to 20 alone. Relabelled: its first integer, the mask,
is replaced by 0x1efbef, the marks Hamalainen's packing owns, so the trace now claims that a
real packing is impossible. Unaltered: the same bytes from the same path, as the positive
control of this file's own wiring.
-/
module
import ConjectureLab.Pack18.Shared64
set_option maxRecDepth 100000
set_option maxHeartbeats 3000000000
set_option Elab.async false
open ConjectureLab.Pack18 ConjectureLab.Pack18.Clip
#check18 r1293Relabelled "$S/r1293/lean/relabelled-1efbef.p18"
