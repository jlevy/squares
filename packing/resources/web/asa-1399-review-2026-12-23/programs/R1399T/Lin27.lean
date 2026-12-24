/- Replay of one evaluation of the source by the review lane of issue 1399: the statement is
the source's, character for character; the file is the lane's. -/
import SqWall.Skip
import SqWall.Data27
namespace R1399T
open SqCover
theorem tLin27 : linOK T27 = true := by native_decide
end R1399T
#print axioms R1399T.tLin27
