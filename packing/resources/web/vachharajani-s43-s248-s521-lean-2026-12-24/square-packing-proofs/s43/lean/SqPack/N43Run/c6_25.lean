import SqPack.T2.Opus.N43.Deep43

/-- The class of n = 43 with the marks 6 and 25 vacant: refuted at side 7 by the compiled total search with the finer end. -/
theorem SqPack.T2.Opus.N43.Run.c6_25 : SqPack.T2.Opus.N43.Prog43.Deep.runDeep 6 25 40 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 36, 44, 54, 70, 1000] = true := by native_decide

#print axioms SqPack.T2.Opus.N43.Run.c6_25
