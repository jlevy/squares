/-
This lane's own negative test, after the source's reject.py (read, not run): a trace with a
well-formed header that claims tile 0 alone, unrestricted, on a grid of size 8, is impossible,
with no edits. Both decoders must fail in the kernel.
-/
module
import ConjectureLab.Pack18.Access64
import ConjectureLab.Pack18.SparseRead
set_option Elab.async false
set_option maxRecDepth 10000
#check18 r1293FalseDense "$S/r1293/lean/false.p18"
#exclude18 r1293FalseSparse "$S/r1293/lean/false.p18"
