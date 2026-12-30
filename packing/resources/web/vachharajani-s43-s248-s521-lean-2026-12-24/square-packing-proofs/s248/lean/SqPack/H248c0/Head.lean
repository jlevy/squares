import H248c0.B00
import H248c0.B01
import H248c0.B02
import H248c0.B03
import H248c0.B04
import H248c0.B05
import H248c0.B06
import H248c0.B07
import H248c0.B08
import H248c0.B09
import H248c0.B10
import H248c0.B11
import H248c0.B12
import H248c0.B13
import H248c0.B14
import H248c0.B15
import H248c0.B16
import H248c0.B17
import H248c0.B18
import H248c0.B19
import H248c0.B20
import H248c0.B21
import H248c0.B22
import H248c0.B23
import H248c0.B24
import H248c0.B25
import H248c0.B26
import H248c0.B27
import H248c0.B28
import H248c0.B29
import H248c0.B30
import H248c0.B31
import H248c0.B32
import H248c0.B33
import H248c0.B34
import H248c0.B35
import H248c0.B36
import H248c0.B37
import H248c0.B38
import H248c0.B39
import H248c0.B40
import H248c0.B41
import H248c0.B42
import H248c0.B43
import H248c0.B44
import H248c0.B45
import H248c0.B46
import H248c0.B47
import H248c0.B48
import H248c0.B49
import H248c0.B50
import H248c0.B51
import H248c0.B52
import H248c0.B53
import H248c0.B54
import H248c0.B55
import H248c0.B56
import H248c0.B57
import H248c0.B58
import H248c0.B59
import H248c0.B60
import H248c0.B61
import H248c0.B62
import H248c0.B63
import H248c0.B64
import H248c0.B65
import H248c0.B66
import H248c0.B67
import H248c0.B68
import H248c0.B69
import H248c0.B70
import H248c0.B71
import H248c0.B72
import H248c0.B73
import H248c0.B74
import H248c0.B75
import H248c0.B76
import H248c0.B77
import H248c0.B78
import H248c0.B79
import H248c0.B80
import H248c0.B81
import H248c0.B82
import H248c0.B83
import H248c0.B84
import H248c0.B85
import H248c0.B86
import H248c0.B87
import H248c0.B88
import H248c0.B89
import H248c0.B90
import H248c0.B91
import H248c0.B92
import H248c0.B93
import H248c0.B94
import H248c0.B95

namespace H248c0

theorem first : ∀ group < 96, Glue.stripe receipt 96 64 group = true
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
  | 48, _ => stripe48
  | 49, _ => stripe49
  | 50, _ => stripe50
  | 51, _ => stripe51
  | 52, _ => stripe52
  | 53, _ => stripe53
  | 54, _ => stripe54
  | 55, _ => stripe55
  | 56, _ => stripe56
  | 57, _ => stripe57
  | 58, _ => stripe58
  | 59, _ => stripe59
  | 60, _ => stripe60
  | 61, _ => stripe61
  | 62, _ => stripe62
  | 63, _ => stripe63
  | 64, _ => stripe64
  | 65, _ => stripe65
  | 66, _ => stripe66
  | 67, _ => stripe67
  | 68, _ => stripe68
  | 69, _ => stripe69
  | 70, _ => stripe70
  | 71, _ => stripe71
  | 72, _ => stripe72
  | 73, _ => stripe73
  | 74, _ => stripe74
  | 75, _ => stripe75
  | 76, _ => stripe76
  | 77, _ => stripe77
  | 78, _ => stripe78
  | 79, _ => stripe79
  | 80, _ => stripe80
  | 81, _ => stripe81
  | 82, _ => stripe82
  | 83, _ => stripe83
  | 84, _ => stripe84
  | 85, _ => stripe85
  | 86, _ => stripe86
  | 87, _ => stripe87
  | 88, _ => stripe88
  | 89, _ => stripe89
  | 90, _ => stripe90
  | 91, _ => stripe91
  | 92, _ => stripe92
  | 93, _ => stripe93
  | 94, _ => stripe94
  | 95, _ => stripe95
  | group+96, more => by omega

theorem groupsPaid : ∀ group < 6144, receipt group = true :=
  Glue.all_of_stripes (by decide) first

theorem allParts : ∀ index < 12288, run index = true := by
  apply Glue.all_of_stripes (groups := 6144) (slots := 2) (by decide)
  exact groupsPaid

theorem ready : board.ready plan 8 = true := by decide +native

theorem isOptimal_248 : SqPack.IsOptimal 248 16 :=
  board.optimalW plan (d := 8) (by decide) ready (by decide) allParts

end H248c0

#print axioms H248c0.isOptimal_248
