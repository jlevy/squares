/- Replay of one evaluation of the source by the review lane of issue 1399: the statement is
the source's, character for character; the file is the lane's. -/
import SqCheck.Data24
namespace R1399T
open SqCover
theorem tFalseK24 : T24.K = 25 := by native_decide
end R1399T
#print axioms R1399T.tFalseK24
