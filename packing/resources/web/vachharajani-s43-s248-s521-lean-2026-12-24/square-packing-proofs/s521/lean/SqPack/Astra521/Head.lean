import Astra521.B00
import Astra521.B01
import Astra521.B02
import Astra521.B03
import Astra521.B04
import Astra521.B05
import Astra521.B06
import Astra521.B07
import Astra521.B08
import Astra521.B09
import Astra521.B10
import Astra521.B11
import Astra521.B12
import Astra521.B13
import Astra521.B14
import Astra521.B15
import Astra521.B16
import Astra521.B17
import Astra521.B18
import Astra521.B19
import Astra521.B20
import Astra521.B21
import Astra521.B22
import Astra521.B23
import Astra521.B24
import Astra521.B25
import Astra521.B26
import Astra521.B27
import Astra521.B28
import Astra521.B29
import Astra521.B30
import Astra521.B31
import Astra521.B32
import Astra521.B33
import Astra521.B34
import Astra521.B35
import Astra521.B36
import Astra521.B37
import Astra521.B38
import Astra521.B39
import Astra521.B40
import Astra521.B41
import Astra521.B42
import Astra521.B43
import Astra521.B44
import Astra521.B45
import Astra521.B46
import Astra521.B47

namespace Astra521

theorem first : ∀ group < 48, Glue.stripe receipt 48 32 group = true
  | 0, _ => stripe00
  | 1, _ => stripe01
  | 2, _ => stripe02
  | 3, _ => stripe03
  | 4, _ => stripe04
  | 5, _ => stripe05
  | 6, _ => stripe06
  | 7, _ => stripe07
  | 8, _ => stripe08
  | 9, _ => stripe09
  | 10, _ => stripe10
  | 11, _ => stripe11
  | 12, _ => stripe12
  | 13, _ => stripe13
  | 14, _ => stripe14
  | 15, _ => stripe15
  | 16, _ => stripe16
  | 17, _ => stripe17
  | 18, _ => stripe18
  | 19, _ => stripe19
  | 20, _ => stripe20
  | 21, _ => stripe21
  | 22, _ => stripe22
  | 23, _ => stripe23
  | 24, _ => stripe24
  | 25, _ => stripe25
  | 26, _ => stripe26
  | 27, _ => stripe27
  | 28, _ => stripe28
  | 29, _ => stripe29
  | 30, _ => stripe30
  | 31, _ => stripe31
  | 32, _ => stripe32
  | 33, _ => stripe33
  | 34, _ => stripe34
  | 35, _ => stripe35
  | 36, _ => stripe36
  | 37, _ => stripe37
  | 38, _ => stripe38
  | 39, _ => stripe39
  | 40, _ => stripe40
  | 41, _ => stripe41
  | 42, _ => stripe42
  | 43, _ => stripe43
  | 44, _ => stripe44
  | 45, _ => stripe45
  | 46, _ => stripe46
  | 47, _ => stripe47
  | group+48, more => by omega

theorem groupsPaid : ∀ group < 1536, receipt group = true :=
  Glue.all_of_stripes (by decide) first

theorem allParts : ∀ index < 12288, run index = true := by
  apply Glue.all_of_stripes (groups := 1536) (slots := 8) (by decide)
  exact groupsPaid

theorem ready : candidate23.ready candidatePlan 8 = true := by decide +native

theorem isOptimal_521 : SqPack.IsOptimal 521 23 :=
  (SqPack.O1.bothShorter_square_iff (k := 23) (d := 8) (by decide)).mp
    ((candidate23.cover candidatePlan ready (by decide) allParts).bothShorter (by decide))

end Astra521

#print axioms Astra521.isOptimal_521
