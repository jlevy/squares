/- Replay of one evaluation of the source by the review lane of issue 1399: the statement is
the source's, character for character; the file is the lane's. -/
import SqWall.PerCheck
import SqWall.Data27
namespace R1399T
open SqCover
theorem tNear27 : ∀ j < 12, rowOK T27 j = true := by native_decide
end R1399T
#print axioms R1399T.tNear27
