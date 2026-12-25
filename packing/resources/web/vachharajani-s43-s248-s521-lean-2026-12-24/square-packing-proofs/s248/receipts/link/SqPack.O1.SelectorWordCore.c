// Lean compiler output
// Module: SqPack.O1.SelectorWordCore
// Imports: public import Init public meta import Init public import SqPack.O1.SelectorTwoFastCore
#include <lean/lean.h>
#if defined(__clang__)
#pragma clang diagnostic ignored "-Wunused-parameter"
#pragma clang diagnostic ignored "-Wunused-label"
#elif defined(__GNUC__) && !defined(__CLANG__)
#pragma GCC diagnostic ignored "-Wunused-parameter"
#pragma GCC diagnostic ignored "-Wunused-label"
#pragma GCC diagnostic ignored "-Wunused-but-set-variable"
#endif
#ifdef __cplusplus
extern "C" {
#endif
uint64_t lean_int64_of_nat(lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
uint8_t lean_int64_dec_le(uint64_t, uint64_t);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lean_nat_mul(lean_object*, lean_object*);
uint64_t lean_int64_mul(uint64_t, uint64_t);
uint64_t lean_int64_add(uint64_t, uint64_t);
uint64_t lean_int64_shift_right(uint64_t, uint64_t);
uint64_t lean_int64_sub(uint64_t, uint64_t);
uint8_t lean_int64_dec_eq(uint64_t, uint64_t);
lean_object* lean_uint64_to_nat(uint64_t);
lean_object* lean_array_get_size(lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
uint64_t lean_int64_neg(uint64_t);
uint8_t lean_int64_dec_lt(uint64_t, uint64_t);
lean_object* lean_nat_to_int(lean_object*);
lean_object* lean_nat_div(lean_object*, lean_object*);
lean_object* l_List_range(lean_object*);
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
lean_object* lean_nat_mod(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(lean_object*, lean_object*, lean_object*);
lean_object* l_List_get_x3fInternal___redArg(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Board_half(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_cut(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t lean_int_dec_lt(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_turnOf(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_midC(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_low(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_shadeOf(lean_object*, lean_object*, lean_object*, uint8_t, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Turn_ok(lean_object*);
uint8_t lean_int_dec_le(lean_object*, lean_object*);
lean_object* l_Int_toNat(lean_object*);
lean_object* lean_nat_log2(lean_object*);
lean_object* lean_int_mul(lean_object*, lean_object*);
lean_object* lean_int_ediv(lean_object*, lean_object*);
lean_object* lean_nat_pow(lean_object*, lean_object*);
lean_object* lean_int_neg(lean_object*);
lean_object* lean_int_add(lean_object*, lean_object*);
lean_object* lean_int_sub(lean_object*, lean_object*);
uint64_t lean_int64_of_int(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_highZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_gapZ(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_zone(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_span(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_pick(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_List_reverse___redArg(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_height(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_bend(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_high(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_dneb(lean_object*, lean_object*);
lean_object* lean_int_emod(lean_object*, lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F1(lean_object*, uint8_t, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F0(lean_object*, uint8_t);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q0(lean_object*, uint8_t);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q1(lean_object*, uint8_t, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_far(lean_object*, lean_object*);
lean_object* lean_array_mk(lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_small___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_small___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_small___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_small___closed__1;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_small(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_small___boxed(lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_large___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_large___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_large___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_large___closed__1;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_large(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_large___boxed(lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_turnW___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_turnW___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_turnW___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_turnW___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___closed__3;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_turnW___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___closed__4;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_turnW___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___closed__5;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_turnW___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___closed__6;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_turnW(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_endW___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_endW___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_endW___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_endW___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_endW___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_endW___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_endW___closed__3;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_endW___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_endW___closed__4;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_endW(uint8_t, uint64_t, uint64_t, lean_object*, uint64_t, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_endW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW;
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0___boxed(lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__3;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW(lean_object*, uint8_t, uint8_t, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf3_words_spec__0(lean_object*, uint8_t, uint8_t, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf3_words_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0(lean_object*, lean_object*, uint8_t, uint8_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__1;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_words(lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_heights(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_heights___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__2;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_near2(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_near2___boxed(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__1;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_famW___lam__0(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_famW___lam__0___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_famW(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_famW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_TurnW_steep(lean_object*, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_TurnW_steep___boxed(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0;
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_shiftW(uint8_t, lean_object*, lean_object*, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shiftW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_reachW(uint8_t, lean_object*, lean_object*, uint64_t, uint64_t, uint64_t, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_reachW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_reachL(uint8_t, lean_object*, lean_object*, uint64_t, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_reachL___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_clampW(uint64_t, uint64_t, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_clampW___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_readW(lean_object*, lean_object*, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_readW___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_payW(lean_object*, lean_object*, lean_object*, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_payW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Acc_add___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_Acc_add___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Acc_add(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Acc_add___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_line(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_line___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_row(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_row___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_lines(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_lines___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_rows(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_rows___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Acc_swap(lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Acc_paid(lean_object*, uint64_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Acc_paid___boxed(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static uint64_t lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__3;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_singleW(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_singleW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf3_sweepW_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf3_sweepW_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_sweepW(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_sweepW___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_partW(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_partW___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_small___closed__0(void){
_start:
{
lean_object* v___x_1_; lean_object* v___x_2_; 
v___x_1_ = lean_cstr_to_nat("8589934592");
v___x_2_ = lean_nat_to_int(v___x_1_);
return v___x_2_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_small___closed__1(void){
_start:
{
lean_object* v___x_3_; lean_object* v___x_4_; 
v___x_3_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_small___closed__0, &lp_SqPack_SqPack_O1_Tangent_small___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_small___closed__0);
v___x_4_ = lean_int_neg(v___x_3_);
return v___x_4_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_small(lean_object* v_x_5_){
_start:
{
lean_object* v___x_6_; lean_object* v___x_7_; uint8_t v___x_8_; 
v___x_6_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_small___closed__0, &lp_SqPack_SqPack_O1_Tangent_small___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_small___closed__0);
v___x_7_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_small___closed__1, &lp_SqPack_SqPack_O1_Tangent_small___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_small___closed__1);
v___x_8_ = lean_int_dec_le(v___x_7_, v_x_5_);
if (v___x_8_ == 0)
{
return v___x_8_;
}
else
{
uint8_t v___x_9_; 
v___x_9_ = lean_int_dec_le(v_x_5_, v___x_6_);
return v___x_9_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_small___boxed(lean_object* v_x_10_){
_start:
{
uint8_t v_res_11_; lean_object* v_r_12_; 
v_res_11_ = lp_SqPack_SqPack_O1_Tangent_small(v_x_10_);
lean_dec(v_x_10_);
v_r_12_ = lean_box(v_res_11_);
return v_r_12_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_large___closed__0(void){
_start:
{
lean_object* v___x_13_; lean_object* v___x_14_; 
v___x_13_ = lean_cstr_to_nat("1099511627776");
v___x_14_ = lean_nat_to_int(v___x_13_);
return v___x_14_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_large___closed__1(void){
_start:
{
lean_object* v___x_15_; lean_object* v___x_16_; 
v___x_15_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_large___closed__0, &lp_SqPack_SqPack_O1_Tangent_large___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_large___closed__0);
v___x_16_ = lean_int_neg(v___x_15_);
return v___x_16_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_large(lean_object* v_x_17_){
_start:
{
lean_object* v___x_18_; lean_object* v___x_19_; uint8_t v___x_20_; 
v___x_18_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_large___closed__0, &lp_SqPack_SqPack_O1_Tangent_large___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_large___closed__0);
v___x_19_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_large___closed__1, &lp_SqPack_SqPack_O1_Tangent_large___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_large___closed__1);
v___x_20_ = lean_int_dec_le(v___x_19_, v_x_17_);
if (v___x_20_ == 0)
{
return v___x_20_;
}
else
{
uint8_t v___x_21_; 
v___x_21_ = lean_int_dec_le(v_x_17_, v___x_18_);
return v___x_21_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_large___boxed(lean_object* v_x_22_){
_start:
{
uint8_t v_res_23_; lean_object* v_r_24_; 
v_res_23_ = lp_SqPack_SqPack_O1_Tangent_large(v_x_22_);
lean_dec(v_x_22_);
v_r_24_ = lean_box(v_res_23_);
return v_r_24_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__0(void){
_start:
{
lean_object* v___x_25_; lean_object* v___x_26_; 
v___x_25_ = lean_unsigned_to_nat(16u);
v___x_26_ = lean_nat_to_int(v___x_25_);
return v___x_26_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__1(void){
_start:
{
lean_object* v___x_27_; lean_object* v___x_28_; 
v___x_27_ = lean_unsigned_to_nat(4u);
v___x_28_ = lean_nat_to_int(v___x_27_);
return v___x_28_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__2(void){
_start:
{
lean_object* v___x_29_; lean_object* v___x_30_; 
v___x_29_ = lean_unsigned_to_nat(4194304u);
v___x_30_ = lean_nat_to_int(v___x_29_);
return v___x_30_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__3(void){
_start:
{
lean_object* v___x_31_; lean_object* v___x_32_; 
v___x_31_ = lean_unsigned_to_nat(268435456u);
v___x_32_ = lean_nat_to_int(v___x_31_);
return v___x_32_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__4(void){
_start:
{
lean_object* v___x_33_; lean_object* v___x_34_; 
v___x_33_ = lean_unsigned_to_nat(0u);
v___x_34_ = lean_nat_to_int(v___x_33_);
return v___x_34_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__5(void){
_start:
{
lean_object* v___x_35_; lean_object* v___x_36_; 
v___x_35_ = lean_cstr_to_nat("68719476736");
v___x_36_ = lean_nat_to_int(v___x_35_);
return v___x_36_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__6(void){
_start:
{
lean_object* v___x_37_; lean_object* v___x_38_; 
v___x_37_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__5, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__5_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__5);
v___x_38_ = lean_int_neg(v___x_37_);
return v___x_38_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_turnW(lean_object* v_h_39_, lean_object* v_t_40_, lean_object* v_m_41_, lean_object* v_m_x27_42_, lean_object* v_w_43_){
_start:
{
lean_object* v_C_44_; lean_object* v_S_45_; lean_object* v_lam_46_; lean_object* v_side_47_; lean_object* v_diag_48_; lean_object* v_out_49_; lean_object* v_inn_50_; lean_object* v___x_51_; lean_object* v___x_52_; lean_object* v___x_53_; lean_object* v_s_54_; lean_object* v___x_55_; lean_object* v___x_56_; lean_object* v_C_57_; lean_object* v___x_58_; lean_object* v_S_59_; lean_object* v___x_60_; lean_object* v___x_61_; lean_object* v___x_62_; lean_object* v___x_63_; lean_object* v___x_64_; lean_object* v___x_65_; lean_object* v___x_66_; lean_object* v_dn_67_; lean_object* v___x_68_; lean_object* v___x_69_; lean_object* v___x_70_; lean_object* v___x_71_; lean_object* v___x_72_; lean_object* v___x_73_; lean_object* v___x_74_; lean_object* v_up_75_; lean_object* v___x_76_; lean_object* v___x_77_; lean_object* v___x_78_; lean_object* v___x_79_; lean_object* v___x_80_; lean_object* v___x_81_; lean_object* v___x_82_; lean_object* v_q1_83_; lean_object* v___x_84_; lean_object* v___x_85_; lean_object* v_q2_86_; lean_object* v___x_87_; lean_object* v___x_88_; lean_object* v___x_89_; lean_object* v___x_90_; lean_object* v_lam_91_; lean_object* v_side_92_; lean_object* v_diag_93_; lean_object* v_out_94_; lean_object* v_inn_95_; uint64_t v___x_96_; uint64_t v___x_97_; uint64_t v___x_98_; uint64_t v___x_99_; uint64_t v___x_100_; uint64_t v___x_101_; uint64_t v___x_102_; uint64_t v___x_103_; uint64_t v___x_104_; uint64_t v___x_105_; uint64_t v___x_106_; uint64_t v___x_107_; uint64_t v___x_108_; lean_object* v___x_109_; uint8_t v___x_110_; 
v_C_44_ = lean_ctor_get(v_t_40_, 2);
v_S_45_ = lean_ctor_get(v_t_40_, 3);
v_lam_46_ = lean_ctor_get(v_t_40_, 4);
v_side_47_ = lean_ctor_get(v_w_43_, 0);
v_diag_48_ = lean_ctor_get(v_w_43_, 1);
v_out_49_ = lean_ctor_get(v_w_43_, 2);
v_inn_50_ = lean_ctor_get(v_w_43_, 3);
v___x_51_ = l_Int_toNat(v_m_41_);
v___x_52_ = lean_nat_log2(v___x_51_);
lean_dec(v___x_51_);
v___x_53_ = lean_unsigned_to_nat(1u);
v_s_54_ = lean_nat_sub(v___x_52_, v___x_53_);
lean_dec(v___x_52_);
v___x_55_ = lean_int_mul(v_h_39_, v_C_44_);
v___x_56_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__0, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__0);
v_C_57_ = lean_int_ediv(v___x_55_, v___x_56_);
lean_dec(v___x_55_);
v___x_58_ = lean_int_mul(v_h_39_, v_S_45_);
v_S_59_ = lean_int_ediv(v___x_58_, v___x_56_);
lean_dec(v___x_58_);
v___x_60_ = lean_unsigned_to_nat(2u);
v___x_61_ = lean_unsigned_to_nat(28u);
v___x_62_ = lean_nat_add(v___x_61_, v_s_54_);
v___x_63_ = lean_nat_pow(v___x_60_, v___x_62_);
lean_dec(v___x_62_);
v___x_64_ = lean_nat_to_int(v___x_63_);
v___x_65_ = lean_int_neg(v___x_64_);
lean_dec(v___x_64_);
v___x_66_ = lean_int_ediv(v___x_65_, v_m_41_);
lean_dec(v___x_65_);
v_dn_67_ = lean_int_neg(v___x_66_);
lean_dec(v___x_66_);
v___x_68_ = lean_unsigned_to_nat(30u);
v___x_69_ = lean_nat_add(v___x_68_, v_s_54_);
v___x_70_ = lean_nat_pow(v___x_60_, v___x_69_);
lean_dec(v___x_69_);
v___x_71_ = lean_nat_to_int(v___x_70_);
v___x_72_ = lean_int_mul(v___x_71_, v_m_x27_42_);
lean_dec(v___x_71_);
v___x_73_ = lean_int_add(v_m_41_, v_m_x27_42_);
v___x_74_ = lean_int_mul(v___x_73_, v___x_73_);
lean_dec(v___x_73_);
v_up_75_ = lean_int_ediv(v___x_72_, v___x_74_);
lean_dec(v___x_74_);
lean_dec(v___x_72_);
v___x_76_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__1, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__1);
v___x_77_ = lean_int_mul(v_m_41_, v_m_41_);
v___x_78_ = lean_int_mul(v___x_76_, v___x_77_);
lean_dec(v___x_77_);
v___x_79_ = lean_int_sub(v_m_41_, v_m_x27_42_);
v___x_80_ = lean_int_mul(v___x_79_, v___x_79_);
lean_dec(v___x_79_);
v___x_81_ = lean_int_sub(v___x_78_, v___x_80_);
lean_dec(v___x_80_);
v___x_82_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__2, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__2);
v_q1_83_ = lean_int_ediv(v___x_81_, v___x_82_);
lean_dec(v___x_81_);
v___x_84_ = lean_int_neg(v___x_78_);
lean_dec(v___x_78_);
v___x_85_ = lean_int_ediv(v___x_84_, v___x_82_);
lean_dec(v___x_84_);
v_q2_86_ = lean_int_neg(v___x_85_);
lean_dec(v___x_85_);
v___x_87_ = lean_int_mul(v_h_39_, v_lam_46_);
v___x_88_ = lean_int_mul(v___x_87_, v_m_41_);
lean_dec(v___x_87_);
v___x_89_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__3, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__3);
v___x_90_ = lean_int_ediv(v___x_88_, v___x_89_);
lean_dec(v___x_88_);
v_lam_91_ = lean_int_ediv(v___x_90_, v___x_56_);
lean_dec(v___x_90_);
v_side_92_ = lean_int_ediv(v_side_47_, v___x_56_);
v_diag_93_ = lean_int_ediv(v_diag_48_, v___x_56_);
v_out_94_ = lean_int_ediv(v_out_49_, v___x_56_);
v_inn_95_ = lean_int_ediv(v_inn_50_, v___x_56_);
v___x_96_ = lean_int64_of_int(v_m_41_);
v___x_97_ = lean_int64_of_int(v_C_57_);
v___x_98_ = lean_int64_of_int(v_S_59_);
v___x_99_ = lean_int64_of_int(v_dn_67_);
v___x_100_ = lean_int64_of_int(v_up_75_);
v___x_101_ = lean_int64_of_nat(v_s_54_);
v___x_102_ = lean_int64_of_int(v_q1_83_);
v___x_103_ = lean_int64_of_int(v_q2_86_);
v___x_104_ = lean_int64_of_int(v_lam_91_);
v___x_105_ = lean_int64_of_int(v_side_92_);
v___x_106_ = lean_int64_of_int(v_diag_93_);
v___x_107_ = lean_int64_of_int(v_out_94_);
v___x_108_ = lean_int64_of_int(v_inn_95_);
v___x_109_ = lean_unsigned_to_nat(64u);
v___x_110_ = lean_nat_dec_lt(v_s_54_, v___x_109_);
lean_dec(v_s_54_);
if (v___x_110_ == 0)
{
lean_object* v___x_111_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_side_92_);
lean_dec(v_lam_91_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
lean_dec(v_S_59_);
lean_dec(v_C_57_);
v___x_111_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_111_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_111_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_111_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_111_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_111_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_111_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_111_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_111_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_111_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_111_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_111_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_111_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_111_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_111_, 104, v___x_110_);
return v___x_111_;
}
else
{
lean_object* v___x_112_; lean_object* v___x_113_; uint8_t v___x_114_; 
v___x_112_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_small___closed__0, &lp_SqPack_SqPack_O1_Tangent_small___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_small___closed__0);
v___x_113_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_small___closed__1, &lp_SqPack_SqPack_O1_Tangent_small___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_small___closed__1);
v___x_114_ = lean_int_dec_le(v___x_113_, v_C_57_);
if (v___x_114_ == 0)
{
lean_object* v___x_115_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_side_92_);
lean_dec(v_lam_91_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
lean_dec(v_S_59_);
lean_dec(v_C_57_);
v___x_115_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_115_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_115_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_115_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_115_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_115_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_115_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_115_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_115_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_115_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_115_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_115_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_115_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_115_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_115_, 104, v___x_114_);
return v___x_115_;
}
else
{
uint8_t v___x_116_; 
v___x_116_ = lean_int_dec_le(v_C_57_, v___x_112_);
lean_dec(v_C_57_);
if (v___x_116_ == 0)
{
lean_object* v___x_117_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_side_92_);
lean_dec(v_lam_91_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
lean_dec(v_S_59_);
v___x_117_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_117_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_117_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_117_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_117_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_117_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_117_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_117_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_117_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_117_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_117_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_117_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_117_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_117_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_117_, 104, v___x_116_);
return v___x_117_;
}
else
{
uint8_t v___x_118_; 
v___x_118_ = lean_int_dec_le(v___x_113_, v_S_59_);
if (v___x_118_ == 0)
{
lean_object* v___x_119_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_side_92_);
lean_dec(v_lam_91_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
lean_dec(v_S_59_);
v___x_119_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_119_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_119_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_119_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_119_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_119_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_119_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_119_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_119_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_119_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_119_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_119_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_119_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_119_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_119_, 104, v___x_118_);
return v___x_119_;
}
else
{
uint8_t v___x_120_; 
v___x_120_ = lean_int_dec_le(v_S_59_, v___x_112_);
lean_dec(v_S_59_);
if (v___x_120_ == 0)
{
lean_object* v___x_121_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_side_92_);
lean_dec(v_lam_91_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_121_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_121_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_121_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_121_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_121_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_121_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_121_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_121_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_121_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_121_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_121_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_121_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_121_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_121_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_121_, 104, v___x_120_);
return v___x_121_;
}
else
{
uint8_t v___x_122_; 
v___x_122_ = lean_int_dec_le(v___x_113_, v_lam_91_);
if (v___x_122_ == 0)
{
lean_object* v___x_123_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_side_92_);
lean_dec(v_lam_91_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_123_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_123_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_123_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_123_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_123_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_123_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_123_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_123_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_123_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_123_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_123_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_123_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_123_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_123_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_123_, 104, v___x_122_);
return v___x_123_;
}
else
{
uint8_t v___x_124_; 
v___x_124_ = lean_int_dec_le(v_lam_91_, v___x_112_);
lean_dec(v_lam_91_);
if (v___x_124_ == 0)
{
lean_object* v___x_125_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_side_92_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_125_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_125_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_125_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_125_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_125_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_125_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_125_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_125_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_125_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_125_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_125_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_125_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_125_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_125_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_125_, 104, v___x_124_);
return v___x_125_;
}
else
{
uint8_t v___x_126_; 
v___x_126_ = lean_int_dec_le(v___x_113_, v_side_92_);
if (v___x_126_ == 0)
{
lean_object* v___x_127_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_side_92_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_127_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_127_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_127_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_127_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_127_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_127_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_127_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_127_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_127_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_127_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_127_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_127_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_127_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_127_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_127_, 104, v___x_126_);
return v___x_127_;
}
else
{
uint8_t v___x_128_; 
v___x_128_ = lean_int_dec_le(v_side_92_, v___x_112_);
lean_dec(v_side_92_);
if (v___x_128_ == 0)
{
lean_object* v___x_129_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_129_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_129_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_129_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_129_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_129_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_129_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_129_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_129_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_129_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_129_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_129_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_129_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_129_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_129_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_129_, 104, v___x_128_);
return v___x_129_;
}
else
{
uint8_t v___x_130_; 
v___x_130_ = lean_int_dec_le(v___x_113_, v_diag_93_);
if (v___x_130_ == 0)
{
lean_object* v___x_131_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_diag_93_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_131_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_131_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_131_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_131_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_131_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_131_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_131_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_131_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_131_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_131_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_131_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_131_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_131_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_131_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_131_, 104, v___x_130_);
return v___x_131_;
}
else
{
uint8_t v___x_132_; 
v___x_132_ = lean_int_dec_le(v_diag_93_, v___x_112_);
lean_dec(v_diag_93_);
if (v___x_132_ == 0)
{
lean_object* v___x_133_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_133_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_133_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_133_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_133_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_133_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_133_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_133_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_133_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_133_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_133_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_133_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_133_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_133_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_133_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_133_, 104, v___x_132_);
return v___x_133_;
}
else
{
lean_object* v___x_134_; lean_object* v___x_135_; uint8_t v___x_136_; 
v___x_134_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_large___closed__0, &lp_SqPack_SqPack_O1_Tangent_large___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_large___closed__0);
v___x_135_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_large___closed__1, &lp_SqPack_SqPack_O1_Tangent_large___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_large___closed__1);
v___x_136_ = lean_int_dec_le(v___x_135_, v_out_94_);
if (v___x_136_ == 0)
{
lean_object* v___x_137_; 
lean_dec(v_inn_95_);
lean_dec(v_out_94_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_137_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_137_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_137_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_137_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_137_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_137_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_137_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_137_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_137_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_137_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_137_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_137_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_137_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_137_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_137_, 104, v___x_136_);
return v___x_137_;
}
else
{
uint8_t v___x_138_; 
v___x_138_ = lean_int_dec_le(v_out_94_, v___x_134_);
lean_dec(v_out_94_);
if (v___x_138_ == 0)
{
lean_object* v___x_139_; 
lean_dec(v_inn_95_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_139_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_139_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_139_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_139_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_139_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_139_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_139_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_139_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_139_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_139_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_139_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_139_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_139_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_139_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_139_, 104, v___x_138_);
return v___x_139_;
}
else
{
uint8_t v___x_140_; 
v___x_140_ = lean_int_dec_le(v___x_135_, v_inn_95_);
if (v___x_140_ == 0)
{
lean_object* v___x_141_; 
lean_dec(v_inn_95_);
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_141_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_141_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_141_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_141_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_141_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_141_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_141_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_141_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_141_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_141_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_141_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_141_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_141_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_141_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_141_, 104, v___x_140_);
return v___x_141_;
}
else
{
uint8_t v___x_142_; 
v___x_142_ = lean_int_dec_le(v_inn_95_, v___x_134_);
lean_dec(v_inn_95_);
if (v___x_142_ == 0)
{
lean_object* v___x_143_; 
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_143_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_143_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_143_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_143_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_143_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_143_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_143_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_143_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_143_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_143_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_143_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_143_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_143_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_143_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_143_, 104, v___x_142_);
return v___x_143_;
}
else
{
lean_object* v___x_144_; uint8_t v___x_145_; 
v___x_144_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__4, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__4);
v___x_145_ = lean_int_dec_le(v___x_144_, v_m_41_);
if (v___x_145_ == 0)
{
lean_object* v___x_146_; 
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_146_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_146_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_146_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_146_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_146_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_146_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_146_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_146_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_146_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_146_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_146_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_146_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_146_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_146_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_146_, 104, v___x_145_);
return v___x_146_;
}
else
{
uint8_t v___x_147_; 
v___x_147_ = lean_int_dec_le(v_m_41_, v___x_89_);
if (v___x_147_ == 0)
{
lean_object* v___x_148_; 
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_148_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_148_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_148_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_148_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_148_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_148_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_148_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_148_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_148_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_148_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_148_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_148_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_148_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_148_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_148_, 104, v___x_147_);
return v___x_148_;
}
else
{
uint8_t v___x_149_; 
v___x_149_ = lean_int_dec_le(v___x_144_, v_dn_67_);
if (v___x_149_ == 0)
{
lean_object* v___x_150_; 
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
lean_dec(v_dn_67_);
v___x_150_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_150_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_150_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_150_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_150_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_150_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_150_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_150_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_150_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_150_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_150_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_150_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_150_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_150_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_150_, 104, v___x_149_);
return v___x_150_;
}
else
{
uint8_t v___x_151_; 
v___x_151_ = lean_int_dec_le(v_dn_67_, v___x_89_);
lean_dec(v_dn_67_);
if (v___x_151_ == 0)
{
lean_object* v___x_152_; 
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
v___x_152_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_152_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_152_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_152_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_152_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_152_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_152_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_152_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_152_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_152_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_152_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_152_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_152_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_152_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_152_, 104, v___x_151_);
return v___x_152_;
}
else
{
uint8_t v___x_153_; 
v___x_153_ = lean_int_dec_le(v___x_144_, v_up_75_);
if (v___x_153_ == 0)
{
lean_object* v___x_154_; 
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
lean_dec(v_up_75_);
v___x_154_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_154_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_154_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_154_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_154_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_154_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_154_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_154_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_154_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_154_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_154_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_154_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_154_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_154_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_154_, 104, v___x_153_);
return v___x_154_;
}
else
{
uint8_t v___x_155_; 
v___x_155_ = lean_int_dec_le(v_up_75_, v___x_89_);
lean_dec(v_up_75_);
if (v___x_155_ == 0)
{
lean_object* v___x_156_; 
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
v___x_156_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_156_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_156_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_156_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_156_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_156_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_156_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_156_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_156_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_156_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_156_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_156_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_156_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_156_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_156_, 104, v___x_155_);
return v___x_156_;
}
else
{
lean_object* v___x_157_; lean_object* v___x_158_; uint8_t v___x_159_; 
v___x_157_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__5, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__5_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__5);
v___x_158_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__6, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__6);
v___x_159_ = lean_int_dec_le(v___x_158_, v_q1_83_);
if (v___x_159_ == 0)
{
lean_object* v___x_160_; 
lean_dec(v_q2_86_);
lean_dec(v_q1_83_);
v___x_160_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_160_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_160_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_160_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_160_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_160_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_160_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_160_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_160_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_160_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_160_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_160_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_160_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_160_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_160_, 104, v___x_159_);
return v___x_160_;
}
else
{
uint8_t v___x_161_; 
v___x_161_ = lean_int_dec_le(v_q1_83_, v___x_157_);
lean_dec(v_q1_83_);
if (v___x_161_ == 0)
{
lean_object* v___x_162_; 
lean_dec(v_q2_86_);
v___x_162_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_162_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_162_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_162_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_162_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_162_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_162_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_162_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_162_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_162_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_162_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_162_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_162_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_162_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_162_, 104, v___x_161_);
return v___x_162_;
}
else
{
uint8_t v___x_163_; 
v___x_163_ = lean_int_dec_le(v___x_144_, v_q2_86_);
if (v___x_163_ == 0)
{
lean_object* v___x_164_; 
lean_dec(v_q2_86_);
v___x_164_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_164_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_164_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_164_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_164_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_164_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_164_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_164_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_164_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_164_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_164_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_164_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_164_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_164_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_164_, 104, v___x_163_);
return v___x_164_;
}
else
{
uint8_t v___x_165_; lean_object* v___x_166_; 
v___x_165_ = lean_int_dec_le(v_q2_86_, v___x_157_);
lean_dec(v_q2_86_);
v___x_166_ = lean_alloc_ctor(0, 0, 105);
lean_ctor_set_uint64(v___x_166_, 0, v___x_96_);
lean_ctor_set_uint64(v___x_166_, 8, v___x_97_);
lean_ctor_set_uint64(v___x_166_, 16, v___x_98_);
lean_ctor_set_uint64(v___x_166_, 24, v___x_99_);
lean_ctor_set_uint64(v___x_166_, 32, v___x_100_);
lean_ctor_set_uint64(v___x_166_, 40, v___x_101_);
lean_ctor_set_uint64(v___x_166_, 48, v___x_102_);
lean_ctor_set_uint64(v___x_166_, 56, v___x_103_);
lean_ctor_set_uint64(v___x_166_, 64, v___x_104_);
lean_ctor_set_uint64(v___x_166_, 72, v___x_105_);
lean_ctor_set_uint64(v___x_166_, 80, v___x_106_);
lean_ctor_set_uint64(v___x_166_, 88, v___x_107_);
lean_ctor_set_uint64(v___x_166_, 96, v___x_108_);
lean_ctor_set_uint8(v___x_166_, 104, v___x_165_);
return v___x_166_;
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_turnW___boxed(lean_object* v_h_167_, lean_object* v_t_168_, lean_object* v_m_169_, lean_object* v_m_x27_170_, lean_object* v_w_171_){
_start:
{
lean_object* v_res_172_; 
v_res_172_ = lp_SqPack_SqPack_O1_Tangent_turnW(v_h_167_, v_t_168_, v_m_169_, v_m_x27_170_, v_w_171_);
lean_dec_ref(v_w_171_);
lean_dec(v_m_x27_170_);
lean_dec(v_m_169_);
lean_dec_ref(v_t_168_);
lean_dec(v_h_167_);
return v_res_172_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__0(void){
_start:
{
lean_object* v___x_173_; uint64_t v___x_174_; 
v___x_173_ = lean_unsigned_to_nat(1024u);
v___x_174_ = lean_int64_of_nat(v___x_173_);
return v___x_174_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1(void){
_start:
{
lean_object* v___x_175_; uint64_t v___x_176_; 
v___x_175_ = lean_unsigned_to_nat(0u);
v___x_176_ = lean_int64_of_nat(v___x_175_);
return v___x_176_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__2(void){
_start:
{
lean_object* v___x_177_; uint64_t v___x_178_; 
v___x_177_ = lean_unsigned_to_nat(67108864u);
v___x_178_ = lean_int64_of_nat(v___x_177_);
return v___x_178_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__3(void){
_start:
{
lean_object* v___x_179_; uint64_t v___x_180_; 
v___x_179_ = lean_unsigned_to_nat(18u);
v___x_180_ = lean_int64_of_nat(v___x_179_);
return v___x_180_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__4(void){
_start:
{
lean_object* v___x_181_; uint64_t v___x_182_; 
v___x_181_ = lean_unsigned_to_nat(26u);
v___x_182_ = lean_int64_of_nat(v___x_181_);
return v___x_182_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_endW(uint8_t v_kind_183_, uint64_t v_half_184_, uint64_t v_mid_185_, lean_object* v_t_186_, uint64_t v_s_187_, uint64_t v_v_188_){
_start:
{
switch(v_kind_183_)
{
case 0:
{
uint64_t v_C_189_; uint64_t v_S_190_; uint64_t v___x_191_; uint64_t v___x_192_; uint64_t v___x_193_; uint64_t v___x_194_; uint64_t v___x_195_; uint64_t v___x_196_; uint64_t v___x_197_; lean_object* v___x_198_; 
v_C_189_ = lean_ctor_get_uint64(v_t_186_, 8);
v_S_190_ = lean_ctor_get_uint64(v_t_186_, 16);
v___x_191_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__0, &lp_SqPack_SqPack_O1_Tangent_endW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__0);
v___x_192_ = lean_int64_mul(v_v_188_, v___x_191_);
v___x_193_ = lean_int64_mul(v_s_187_, v___x_192_);
v___x_194_ = lean_int64_sub(v_S_190_, v___x_193_);
v___x_195_ = lean_int64_add(v_C_189_, v___x_193_);
v___x_196_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_197_ = lean_int64_neg(v___x_193_);
v___x_198_ = lean_alloc_ctor(0, 0, 56);
lean_ctor_set_uint64(v___x_198_, 0, v_C_189_);
lean_ctor_set_uint64(v___x_198_, 8, v___x_194_);
lean_ctor_set_uint64(v___x_198_, 16, v___x_195_);
lean_ctor_set_uint64(v___x_198_, 24, v___x_196_);
lean_ctor_set_uint64(v___x_198_, 32, v___x_196_);
lean_ctor_set_uint64(v___x_198_, 40, v___x_197_);
lean_ctor_set_uint64(v___x_198_, 48, v___x_197_);
return v___x_198_;
}
case 1:
{
uint64_t v_m_199_; uint64_t v_C_200_; uint64_t v_S_201_; uint64_t v_q1_202_; uint64_t v_q2_203_; uint64_t v_lam_204_; uint64_t v___x_205_; uint64_t v_psi_206_; uint64_t v___x_207_; uint64_t v___x_208_; uint64_t v_c_209_; uint64_t v___x_210_; uint64_t v___y_212_; uint8_t v___x_229_; 
v_m_199_ = lean_ctor_get_uint64(v_t_186_, 0);
v_C_200_ = lean_ctor_get_uint64(v_t_186_, 8);
v_S_201_ = lean_ctor_get_uint64(v_t_186_, 16);
v_q1_202_ = lean_ctor_get_uint64(v_t_186_, 48);
v_q2_203_ = lean_ctor_get_uint64(v_t_186_, 56);
v_lam_204_ = lean_ctor_get_uint64(v_t_186_, 64);
v___x_205_ = lean_int64_mul(v_s_187_, v_v_188_);
v_psi_206_ = lean_int64_neg(v___x_205_);
v___x_207_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__2, &lp_SqPack_SqPack_O1_Tangent_endW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__2);
v___x_208_ = lean_int64_mul(v_mid_185_, v___x_207_);
v_c_209_ = lean_int64_mul(v_s_187_, v___x_208_);
v___x_210_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_229_ = lean_int64_dec_lt(v___x_210_, v_psi_206_);
if (v___x_229_ == 0)
{
uint64_t v___x_230_; uint64_t v___x_231_; uint64_t v___x_232_; 
v___x_230_ = lean_int64_mul(v_psi_206_, v_q2_203_);
v___x_231_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__4, &lp_SqPack_SqPack_O1_Tangent_endW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__4);
v___x_232_ = lean_int64_shift_right(v___x_230_, v___x_231_);
v___y_212_ = v___x_232_;
goto v___jp_211_;
}
else
{
uint64_t v___x_233_; uint64_t v___x_234_; uint64_t v___x_235_; 
v___x_233_ = lean_int64_mul(v_psi_206_, v_q1_202_);
v___x_234_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__4, &lp_SqPack_SqPack_O1_Tangent_endW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__4);
v___x_235_ = lean_int64_shift_right(v___x_233_, v___x_234_);
v___y_212_ = v___x_235_;
goto v___jp_211_;
}
v___jp_211_:
{
uint64_t v___x_213_; uint64_t v___x_214_; uint64_t v___x_215_; uint64_t v___x_216_; uint64_t v___x_217_; uint64_t v___x_218_; uint64_t v___x_219_; uint64_t v___x_220_; uint64_t v___x_221_; uint64_t v___x_222_; uint64_t v___x_223_; uint64_t v___x_224_; uint64_t v___x_225_; uint64_t v___x_226_; uint64_t v___x_227_; lean_object* v___x_228_; 
v___x_213_ = lean_int64_add(v_C_200_, v___y_212_);
v___x_214_ = lean_int64_sub(v_S_201_, v_c_209_);
v___x_215_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__0, &lp_SqPack_SqPack_O1_Tangent_endW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__0);
v___x_216_ = lean_int64_mul(v_psi_206_, v___x_215_);
v___x_217_ = lean_int64_sub(v_lam_204_, v___x_216_);
v___x_218_ = lean_int64_mul(v_s_187_, v_half_184_);
v___x_219_ = lean_int64_add(v_mid_185_, v___x_218_);
v___x_220_ = lean_int64_neg(v_c_209_);
v___x_221_ = lean_int64_mul(v_psi_206_, v_m_199_);
v___x_222_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__3, &lp_SqPack_SqPack_O1_Tangent_endW___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__3);
v___x_223_ = lean_int64_shift_right(v___x_221_, v___x_222_);
v___x_224_ = lean_int64_add(v___x_220_, v___x_223_);
v___x_225_ = lean_int64_neg(v___x_221_);
v___x_226_ = lean_int64_shift_right(v___x_225_, v___x_222_);
v___x_227_ = lean_int64_sub(v___x_220_, v___x_226_);
v___x_228_ = lean_alloc_ctor(0, 0, 56);
lean_ctor_set_uint64(v___x_228_, 0, v___x_213_);
lean_ctor_set_uint64(v___x_228_, 8, v___x_214_);
lean_ctor_set_uint64(v___x_228_, 16, v___x_210_);
lean_ctor_set_uint64(v___x_228_, 24, v___x_217_);
lean_ctor_set_uint64(v___x_228_, 32, v___x_219_);
lean_ctor_set_uint64(v___x_228_, 40, v___x_224_);
lean_ctor_set_uint64(v___x_228_, 48, v___x_227_);
return v___x_228_;
}
}
default: 
{
uint64_t v_C_236_; uint64_t v_S_237_; uint64_t v___x_238_; uint64_t v___x_239_; uint64_t v___x_240_; uint64_t v___x_241_; uint64_t v___x_242_; uint64_t v_c_243_; uint64_t v___x_244_; uint64_t v___x_245_; uint64_t v___x_246_; lean_object* v___x_247_; 
v_C_236_ = lean_ctor_get_uint64(v_t_186_, 8);
v_S_237_ = lean_ctor_get_uint64(v_t_186_, 16);
v___x_238_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__2, &lp_SqPack_SqPack_O1_Tangent_endW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__2);
v___x_239_ = lean_int64_mul(v_mid_185_, v___x_238_);
v___x_240_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__0, &lp_SqPack_SqPack_O1_Tangent_endW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__0);
v___x_241_ = lean_int64_mul(v_v_188_, v___x_240_);
v___x_242_ = lean_int64_add(v___x_239_, v___x_241_);
v_c_243_ = lean_int64_mul(v_s_187_, v___x_242_);
v___x_244_ = lean_int64_sub(v_S_237_, v_c_243_);
v___x_245_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_246_ = lean_int64_neg(v_c_243_);
v___x_247_ = lean_alloc_ctor(0, 0, 56);
lean_ctor_set_uint64(v___x_247_, 0, v_C_236_);
lean_ctor_set_uint64(v___x_247_, 8, v___x_244_);
lean_ctor_set_uint64(v___x_247_, 16, v___x_245_);
lean_ctor_set_uint64(v___x_247_, 24, v___x_245_);
lean_ctor_set_uint64(v___x_247_, 32, v___x_245_);
lean_ctor_set_uint64(v___x_247_, 40, v___x_246_);
lean_ctor_set_uint64(v___x_247_, 48, v___x_246_);
return v___x_247_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_endW___boxed(lean_object* v_kind_248_, lean_object* v_half_249_, lean_object* v_mid_250_, lean_object* v_t_251_, lean_object* v_s_252_, lean_object* v_v_253_){
_start:
{
uint8_t v_kind_boxed_254_; uint64_t v_half_boxed_255_; uint64_t v_mid_boxed_256_; uint64_t v_s_boxed_257_; uint64_t v_v_boxed_258_; lean_object* v_res_259_; 
v_kind_boxed_254_ = lean_unbox(v_kind_248_);
v_half_boxed_255_ = lean_unbox_uint64(v_half_249_);
lean_dec_ref(v_half_249_);
v_mid_boxed_256_ = lean_unbox_uint64(v_mid_250_);
lean_dec_ref(v_mid_250_);
v_s_boxed_257_ = lean_unbox_uint64(v_s_252_);
lean_dec_ref(v_s_252_);
v_v_boxed_258_ = lean_unbox_uint64(v_v_253_);
lean_dec_ref(v_v_253_);
v_res_259_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_boxed_254_, v_half_boxed_255_, v_mid_boxed_256_, v_t_251_, v_s_boxed_257_, v_v_boxed_258_);
lean_dec_ref(v_t_251_);
return v_res_259_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default___closed__0(void){
_start:
{
lean_object* v___x_260_; uint8_t v___x_261_; uint64_t v___x_262_; lean_object* v___x_263_; 
v___x_260_ = lean_unsigned_to_nat(0u);
v___x_261_ = 0;
v___x_262_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_263_ = lean_alloc_ctor(0, 1, 90);
lean_ctor_set(v___x_263_, 0, v___x_260_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 8, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 16, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 24, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 32, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 40, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 48, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 56, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 64, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 72, v___x_262_);
lean_ctor_set_uint64(v___x_263_, sizeof(void*)*1 + 80, v___x_262_);
lean_ctor_set_uint8(v___x_263_, sizeof(void*)*1 + 88, v___x_261_);
lean_ctor_set_uint8(v___x_263_, sizeof(void*)*1 + 89, v___x_261_);
return v___x_263_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default(void){
_start:
{
lean_object* v___x_264_; 
v___x_264_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default___closed__0, &lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default___closed__0);
return v___x_264_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW(void){
_start:
{
lean_object* v___x_265_; 
v___x_265_ = lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default;
return v___x_265_;
}
}
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(lean_object* v_v_266_){
_start:
{
lean_object* v___x_267_; lean_object* v___x_268_; uint64_t v___x_269_; 
v___x_267_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__0, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__0);
v___x_268_ = lean_int_ediv(v_v_266_, v___x_267_);
v___x_269_ = lean_int64_of_int(v___x_268_);
lean_dec(v___x_268_);
return v___x_269_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0___boxed(lean_object* v_v_270_){
_start:
{
uint64_t v_res_271_; lean_object* v_r_272_; 
v_res_271_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v_v_270_);
lean_dec(v_v_270_);
v_r_272_ = lean_box_uint64(v_res_271_);
return v_r_272_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0(void){
_start:
{
lean_object* v___x_273_; lean_object* v___x_274_; 
v___x_273_ = lean_unsigned_to_nat(1023u);
v___x_274_ = lean_nat_to_int(v___x_273_);
return v___x_274_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1(void){
_start:
{
lean_object* v___x_275_; lean_object* v___x_276_; 
v___x_275_ = lean_cstr_to_nat("17179869184");
v___x_276_ = lean_nat_to_int(v___x_275_);
return v___x_276_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__2(void){
_start:
{
lean_object* v___x_277_; lean_object* v___x_278_; 
v___x_277_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1, &lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1);
v___x_278_ = lean_int_neg(v___x_277_);
return v___x_278_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__3(void){
_start:
{
lean_object* v___x_279_; lean_object* v___x_280_; 
v___x_279_ = lean_unsigned_to_nat(1073741824u);
v___x_280_ = lean_nat_to_int(v___x_279_);
return v___x_280_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW(lean_object* v_T_281_, uint8_t v_low_282_, uint8_t v_col_283_, lean_object* v_i_284_){
_start:
{
uint64_t v___y_286_; uint64_t v___y_287_; uint64_t v___y_288_; uint64_t v___y_289_; uint64_t v___y_290_; uint64_t v___y_291_; uint64_t v___y_292_; lean_object* v_ticks_293_; uint64_t v___y_294_; uint64_t v___y_295_; uint64_t v___y_296_; uint8_t v___y_297_; uint64_t v___y_298_; uint8_t v___y_299_; lean_object* v_S_304_; lean_object* v_ray_305_; lean_object* v_n_306_; uint64_t v___y_308_; lean_object* v___y_309_; uint64_t v___y_310_; lean_object* v___y_311_; lean_object* v___y_312_; lean_object* v___y_313_; uint64_t v___y_314_; uint64_t v___y_315_; lean_object* v___y_316_; uint64_t v___y_317_; lean_object* v___y_318_; uint64_t v___y_319_; lean_object* v___y_320_; uint64_t v___y_321_; lean_object* v___y_322_; lean_object* v___y_323_; uint64_t v___y_324_; uint64_t v___y_325_; uint64_t v___y_326_; lean_object* v___y_327_; uint64_t v___y_328_; uint8_t v___y_329_; uint64_t v___y_377_; lean_object* v___y_378_; uint64_t v___y_379_; lean_object* v___y_380_; lean_object* v___y_381_; lean_object* v___y_382_; uint64_t v___y_383_; uint64_t v___y_384_; lean_object* v___y_385_; uint64_t v___y_386_; lean_object* v___y_387_; uint64_t v___y_388_; lean_object* v___y_389_; uint64_t v___y_390_; lean_object* v___y_391_; lean_object* v___y_392_; uint64_t v___y_393_; uint64_t v___y_394_; uint64_t v___y_395_; lean_object* v___y_396_; uint64_t v___y_397_; lean_object* v___y_400_; lean_object* v___y_401_; lean_object* v___y_447_; 
v_S_304_ = lean_ctor_get(v_T_281_, 0);
v_ray_305_ = lean_ctor_get(v_T_281_, 1);
v_n_306_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_304_, v_i_284_);
if (v_col_283_ == 0)
{
lean_object* v___x_450_; 
v___x_450_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_bend(v_T_281_, v_i_284_);
v___y_447_ = v___x_450_;
goto v___jp_446_;
}
else
{
lean_object* v___x_451_; 
v___x_451_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_dneb(v_T_281_, v_i_284_);
v___y_447_ = v___x_451_;
goto v___jp_446_;
}
v___jp_285_:
{
lean_object* v___x_300_; lean_object* v___x_301_; lean_object* v___x_302_; lean_object* v___x_303_; 
v___x_300_ = lean_unsigned_to_nat(1u);
v___x_301_ = lean_nat_add(v_ticks_293_, v___x_300_);
lean_dec(v_ticks_293_);
v___x_302_ = lean_nat_mul(v_i_284_, v___x_301_);
lean_dec(v___x_301_);
v___x_303_ = lean_alloc_ctor(0, 1, 90);
lean_ctor_set(v___x_303_, 0, v___x_302_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1, v___y_298_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 8, v___y_287_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 16, v___y_294_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 24, v___y_292_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 32, v___y_290_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 40, v___y_296_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 48, v___y_289_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 56, v___y_291_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 64, v___y_288_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 72, v___y_295_);
lean_ctor_set_uint64(v___x_303_, sizeof(void*)*1 + 80, v___y_286_);
lean_ctor_set_uint8(v___x_303_, sizeof(void*)*1 + 88, v___y_297_);
lean_ctor_set_uint8(v___x_303_, sizeof(void*)*1 + 89, v___y_299_);
return v___x_303_;
}
v___jp_307_:
{
lean_object* v_R_330_; lean_object* v_M_331_; lean_object* v_count_332_; lean_object* v_ticks_333_; uint8_t v___x_334_; 
v_R_330_ = lean_ctor_get(v_S_304_, 1);
v_M_331_ = lean_ctor_get(v_S_304_, 3);
lean_inc(v_M_331_);
v_count_332_ = lean_ctor_get(v_R_330_, 0);
v_ticks_333_ = lean_ctor_get(v_R_330_, 1);
lean_inc(v_ticks_333_);
v___x_334_ = lean_nat_dec_lt(v_i_284_, v_count_332_);
if (v___x_334_ == 0)
{
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
lean_dec(v_n_306_);
lean_dec_ref(v_T_281_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_334_;
goto v___jp_285_;
}
else
{
uint8_t v___x_335_; 
v___x_335_ = lean_int_dec_le(v___y_323_, v_n_306_);
if (v___x_335_ == 0)
{
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
lean_dec(v_n_306_);
lean_dec_ref(v_T_281_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_335_;
goto v___jp_285_;
}
else
{
lean_object* v___x_336_; uint8_t v___x_337_; 
v___x_336_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0);
v___x_337_ = lean_int_dec_le(v_n_306_, v___x_336_);
lean_dec(v_n_306_);
if (v___x_337_ == 0)
{
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
lean_dec_ref(v_T_281_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_337_;
goto v___jp_285_;
}
else
{
lean_object* v___x_338_; lean_object* v_e_339_; lean_object* v___x_340_; uint8_t v___x_341_; 
v___x_338_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_bend(v_T_281_, v_i_284_);
v_e_339_ = lean_ctor_get(v___x_338_, 0);
v___x_340_ = lean_int_neg(v_M_331_);
v___x_341_ = lean_int_dec_le(v___x_340_, v_e_339_);
if (v___x_341_ == 0)
{
lean_dec(v___x_340_);
lean_dec_ref(v___x_338_);
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
lean_dec_ref(v_T_281_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_341_;
goto v___jp_285_;
}
else
{
uint8_t v___x_342_; 
v___x_342_ = lean_int_dec_le(v_e_339_, v_M_331_);
if (v___x_342_ == 0)
{
lean_dec(v___x_340_);
lean_dec_ref(v___x_338_);
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
lean_dec_ref(v_T_281_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_342_;
goto v___jp_285_;
}
else
{
lean_object* v___x_343_; uint8_t v___x_344_; 
v___x_343_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v___x_338_, v___y_322_);
lean_dec_ref(v___x_338_);
v___x_344_ = lean_int_dec_le(v___x_340_, v___x_343_);
if (v___x_344_ == 0)
{
lean_dec(v___x_343_);
lean_dec(v___x_340_);
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
lean_dec_ref(v_T_281_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_344_;
goto v___jp_285_;
}
else
{
uint8_t v___x_345_; 
v___x_345_ = lean_int_dec_le(v___x_343_, v_M_331_);
lean_dec(v___x_343_);
if (v___x_345_ == 0)
{
lean_dec(v___x_340_);
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
lean_dec_ref(v_T_281_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_345_;
goto v___jp_285_;
}
else
{
lean_object* v___x_346_; lean_object* v_e_347_; uint8_t v___x_348_; 
v___x_346_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_dneb(v_T_281_, v_i_284_);
lean_dec_ref(v_T_281_);
v_e_347_ = lean_ctor_get(v___x_346_, 0);
v___x_348_ = lean_int_dec_le(v___x_340_, v_e_347_);
if (v___x_348_ == 0)
{
lean_dec_ref(v___x_346_);
lean_dec(v___x_340_);
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_348_;
goto v___jp_285_;
}
else
{
uint8_t v___x_349_; 
v___x_349_ = lean_int_dec_le(v_e_347_, v_M_331_);
if (v___x_349_ == 0)
{
lean_dec_ref(v___x_346_);
lean_dec(v___x_340_);
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_322_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_349_;
goto v___jp_285_;
}
else
{
lean_object* v___x_350_; uint8_t v___x_351_; 
v___x_350_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v___x_346_, v___y_322_);
lean_dec(v___y_322_);
lean_dec_ref(v___x_346_);
v___x_351_ = lean_int_dec_le(v___x_340_, v___x_350_);
lean_dec(v___x_340_);
if (v___x_351_ == 0)
{
lean_dec(v___x_350_);
lean_dec(v_M_331_);
lean_dec(v___y_327_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_351_;
goto v___jp_285_;
}
else
{
uint8_t v___x_352_; 
v___x_352_ = lean_int_dec_le(v___x_350_, v_M_331_);
lean_dec(v_M_331_);
lean_dec(v___x_350_);
if (v___x_352_ == 0)
{
lean_dec(v___y_327_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_313_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_352_;
goto v___jp_285_;
}
else
{
lean_object* v___x_353_; lean_object* v___x_354_; uint8_t v___x_355_; 
v___x_353_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__0, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__0);
v___x_354_ = lean_int_emod(v___y_313_, v___x_353_);
lean_dec(v___y_313_);
v___x_355_ = lean_int_dec_eq(v___x_354_, v___y_323_);
lean_dec(v___x_354_);
if (v___x_355_ == 0)
{
lean_dec(v___y_327_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_355_;
goto v___jp_285_;
}
else
{
lean_object* v___x_356_; uint8_t v___x_357_; 
v___x_356_ = lean_int_emod(v___y_312_, v___x_353_);
v___x_357_ = lean_int_dec_eq(v___x_356_, v___y_323_);
lean_dec(v___x_356_);
if (v___x_357_ == 0)
{
lean_dec(v___y_327_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
lean_dec(v___y_309_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_357_;
goto v___jp_285_;
}
else
{
lean_object* v___x_358_; uint8_t v___x_359_; 
v___x_358_ = lean_int_emod(v___y_309_, v___x_353_);
lean_dec(v___y_309_);
v___x_359_ = lean_int_dec_eq(v___x_358_, v___y_323_);
lean_dec(v___x_358_);
if (v___x_359_ == 0)
{
lean_dec(v___y_327_);
lean_dec(v___y_320_);
lean_dec(v___y_318_);
lean_dec(v___y_316_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_359_;
goto v___jp_285_;
}
else
{
lean_object* v___x_360_; uint8_t v___x_361_; 
v___x_360_ = lean_int_emod(v___y_318_, v___x_353_);
lean_dec(v___y_318_);
v___x_361_ = lean_int_dec_eq(v___x_360_, v___y_323_);
lean_dec(v___x_360_);
if (v___x_361_ == 0)
{
lean_dec(v___y_327_);
lean_dec(v___y_320_);
lean_dec(v___y_316_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_361_;
goto v___jp_285_;
}
else
{
lean_object* v___x_362_; uint8_t v___x_363_; 
v___x_362_ = lean_int_emod(v___y_327_, v___x_353_);
lean_dec(v___y_327_);
v___x_363_ = lean_int_dec_eq(v___x_362_, v___y_323_);
lean_dec(v___x_362_);
if (v___x_363_ == 0)
{
lean_dec(v___y_320_);
lean_dec(v___y_316_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_363_;
goto v___jp_285_;
}
else
{
lean_object* v___x_364_; uint8_t v___x_365_; 
v___x_364_ = lean_int_emod(v___y_316_, v___x_353_);
v___x_365_ = lean_int_dec_eq(v___x_364_, v___y_323_);
lean_dec(v___x_364_);
if (v___x_365_ == 0)
{
lean_dec(v___y_320_);
lean_dec(v___y_316_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_365_;
goto v___jp_285_;
}
else
{
lean_object* v___x_366_; lean_object* v___x_367_; uint8_t v___x_368_; 
v___x_366_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1, &lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1);
v___x_367_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__2, &lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__2);
v___x_368_ = lean_int_dec_le(v___x_367_, v___y_312_);
if (v___x_368_ == 0)
{
lean_dec(v___y_320_);
lean_dec(v___y_316_);
lean_dec(v___y_312_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_368_;
goto v___jp_285_;
}
else
{
uint8_t v___x_369_; 
v___x_369_ = lean_int_dec_le(v___y_312_, v___x_366_);
lean_dec(v___y_312_);
if (v___x_369_ == 0)
{
lean_dec(v___y_320_);
lean_dec(v___y_316_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_369_;
goto v___jp_285_;
}
else
{
uint8_t v___x_370_; 
v___x_370_ = lean_int_dec_le(v___x_367_, v___y_316_);
if (v___x_370_ == 0)
{
lean_dec(v___y_320_);
lean_dec(v___y_316_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_370_;
goto v___jp_285_;
}
else
{
uint8_t v___x_371_; 
v___x_371_ = lean_int_dec_le(v___y_316_, v___x_366_);
lean_dec(v___y_316_);
if (v___x_371_ == 0)
{
lean_dec(v___y_320_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_371_;
goto v___jp_285_;
}
else
{
uint8_t v___x_372_; 
v___x_372_ = lean_int_dec_le(v___x_367_, v___y_311_);
if (v___x_372_ == 0)
{
lean_dec(v___y_320_);
lean_dec(v___y_311_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_372_;
goto v___jp_285_;
}
else
{
uint8_t v___x_373_; 
v___x_373_ = lean_int_dec_le(v___y_311_, v___x_366_);
lean_dec(v___y_311_);
if (v___x_373_ == 0)
{
lean_dec(v___y_320_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_373_;
goto v___jp_285_;
}
else
{
uint8_t v___x_374_; 
v___x_374_ = lean_int_dec_le(v___x_367_, v___y_320_);
if (v___x_374_ == 0)
{
lean_dec(v___y_320_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_374_;
goto v___jp_285_;
}
else
{
uint8_t v___x_375_; 
v___x_375_ = lean_int_dec_le(v___y_320_, v___x_366_);
lean_dec(v___y_320_);
v___y_286_ = v___y_308_;
v___y_287_ = v___y_310_;
v___y_288_ = v___y_314_;
v___y_289_ = v___y_315_;
v___y_290_ = v___y_317_;
v___y_291_ = v___y_319_;
v___y_292_ = v___y_321_;
v_ticks_293_ = v_ticks_333_;
v___y_294_ = v___y_324_;
v___y_295_ = v___y_325_;
v___y_296_ = v___y_326_;
v___y_297_ = v___y_329_;
v___y_298_ = v___y_328_;
v___y_299_ = v___x_375_;
goto v___jp_285_;
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
}
v___jp_376_:
{
uint8_t v___x_398_; 
v___x_398_ = 1;
v___y_308_ = v___y_377_;
v___y_309_ = v___y_378_;
v___y_310_ = v___y_379_;
v___y_311_ = v___y_380_;
v___y_312_ = v___y_381_;
v___y_313_ = v___y_382_;
v___y_314_ = v___y_383_;
v___y_315_ = v___y_384_;
v___y_316_ = v___y_385_;
v___y_317_ = v___y_386_;
v___y_318_ = v___y_387_;
v___y_319_ = v___y_388_;
v___y_320_ = v___y_391_;
v___y_321_ = v___y_390_;
v___y_322_ = v___y_389_;
v___y_323_ = v___y_392_;
v___y_324_ = v___y_394_;
v___y_325_ = v___y_393_;
v___y_326_ = v___y_395_;
v___y_327_ = v___y_396_;
v___y_328_ = v___y_397_;
v___y_329_ = v___x_398_;
goto v___jp_307_;
}
v___jp_399_:
{
lean_object* v_k_402_; lean_object* v___x_403_; lean_object* v_N_404_; lean_object* v___x_405_; lean_object* v___x_406_; uint64_t v___x_407_; lean_object* v___x_408_; uint64_t v___x_409_; lean_object* v_e_410_; lean_object* v_f_411_; lean_object* v_q_412_; lean_object* v___x_413_; lean_object* v___x_414_; uint64_t v___x_415_; lean_object* v_e_416_; lean_object* v_f_417_; lean_object* v_q_418_; lean_object* v___x_419_; uint64_t v___x_420_; uint64_t v___x_421_; lean_object* v___x_422_; uint64_t v___x_423_; lean_object* v___x_424_; uint64_t v___x_425_; lean_object* v___x_426_; lean_object* v___x_427_; uint64_t v___x_428_; lean_object* v___x_429_; lean_object* v___x_430_; uint64_t v___x_431_; lean_object* v___x_432_; lean_object* v___x_433_; lean_object* v___x_434_; uint64_t v___x_435_; lean_object* v___x_436_; lean_object* v___x_437_; uint64_t v___x_438_; lean_object* v___x_439_; uint8_t v___x_440_; 
lean_inc(v_ray_305_);
v_k_402_ = lean_nat_to_int(v_ray_305_);
v___x_403_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__3, &lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__3);
v_N_404_ = lean_int_mul(v_n_306_, v___x_403_);
v___x_405_ = lp_SqPack_SqPack_O1_Tangent_Bend_F1(v___y_400_, v_low_282_, v_k_402_);
v___x_406_ = lean_int_add(v_N_404_, v___x_405_);
lean_dec(v___x_405_);
v___x_407_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_406_);
lean_dec(v___x_406_);
v___x_408_ = lp_SqPack_SqPack_O1_Tangent_Bend_F0(v___y_400_, v_low_282_);
v___x_409_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_408_);
lean_dec(v___x_408_);
v_e_410_ = lean_ctor_get(v___y_400_, 0);
lean_inc(v_e_410_);
v_f_411_ = lean_ctor_get(v___y_400_, 1);
lean_inc(v_f_411_);
v_q_412_ = lean_ctor_get(v___y_400_, 2);
lean_inc(v_q_412_);
v___x_413_ = lp_SqPack_SqPack_O1_Tangent_Bend_Q0(v___y_401_, v_low_282_);
v___x_414_ = lean_int_add(v_N_404_, v___x_413_);
lean_dec(v___x_413_);
v___x_415_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_414_);
lean_dec(v___x_414_);
v_e_416_ = lean_ctor_get(v___y_401_, 0);
lean_inc(v_e_416_);
v_f_417_ = lean_ctor_get(v___y_401_, 1);
lean_inc(v_f_417_);
v_q_418_ = lean_ctor_get(v___y_401_, 2);
lean_inc(v_q_418_);
v___x_419_ = lp_SqPack_SqPack_O1_Tangent_Bend_Q1(v___y_401_, v_low_282_, v_k_402_);
v___x_420_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_419_);
lean_dec(v___x_419_);
v___x_421_ = lean_int64_of_int(v_n_306_);
v___x_422_ = lean_int_add(v_N_404_, v_e_410_);
v___x_423_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_422_);
lean_dec(v___x_422_);
v___x_424_ = lean_int_add(v_N_404_, v_e_416_);
v___x_425_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_424_);
lean_dec(v___x_424_);
v___x_426_ = lp_SqPack_SqPack_O1_Tangent_Bend_far(v___y_400_, v_k_402_);
v___x_427_ = lean_int_add(v_N_404_, v___x_426_);
v___x_428_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_427_);
lean_dec(v___x_427_);
v___x_429_ = lp_SqPack_SqPack_O1_Tangent_Bend_far(v___y_401_, v_k_402_);
v___x_430_ = lean_int_add(v_N_404_, v___x_429_);
v___x_431_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_430_);
lean_dec(v___x_430_);
v___x_432_ = lean_int_mul(v_k_402_, v_N_404_);
lean_dec(v_N_404_);
v___x_433_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v___y_400_, v_k_402_);
lean_dec_ref(v___y_400_);
v___x_434_ = lean_int_add(v___x_432_, v___x_433_);
lean_dec(v___x_433_);
v___x_435_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_434_);
lean_dec(v___x_434_);
v___x_436_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v___y_401_, v_k_402_);
lean_dec_ref(v___y_401_);
v___x_437_ = lean_int_add(v___x_432_, v___x_436_);
lean_dec(v___x_436_);
lean_dec(v___x_432_);
v___x_438_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___lam__0(v___x_437_);
lean_dec(v___x_437_);
v___x_439_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__4, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__4);
v___x_440_ = lean_int_dec_eq(v_f_411_, v___x_439_);
if (v___x_440_ == 0)
{
v___y_377_ = v___x_438_;
v___y_378_ = v_q_412_;
v___y_379_ = v___x_407_;
v___y_380_ = v___x_426_;
v___y_381_ = v_f_411_;
v___y_382_ = v_e_410_;
v___y_383_ = v___x_431_;
v___y_384_ = v___x_425_;
v___y_385_ = v_q_418_;
v___y_386_ = v___x_420_;
v___y_387_ = v_e_416_;
v___y_388_ = v___x_428_;
v___y_389_ = v_k_402_;
v___y_390_ = v___x_415_;
v___y_391_ = v___x_429_;
v___y_392_ = v___x_439_;
v___y_393_ = v___x_435_;
v___y_394_ = v___x_409_;
v___y_395_ = v___x_423_;
v___y_396_ = v_f_417_;
v___y_397_ = v___x_421_;
goto v___jp_376_;
}
else
{
uint8_t v___x_441_; 
v___x_441_ = lean_int_dec_eq(v_q_412_, v___x_439_);
if (v___x_441_ == 0)
{
v___y_377_ = v___x_438_;
v___y_378_ = v_q_412_;
v___y_379_ = v___x_407_;
v___y_380_ = v___x_426_;
v___y_381_ = v_f_411_;
v___y_382_ = v_e_410_;
v___y_383_ = v___x_431_;
v___y_384_ = v___x_425_;
v___y_385_ = v_q_418_;
v___y_386_ = v___x_420_;
v___y_387_ = v_e_416_;
v___y_388_ = v___x_428_;
v___y_389_ = v_k_402_;
v___y_390_ = v___x_415_;
v___y_391_ = v___x_429_;
v___y_392_ = v___x_439_;
v___y_393_ = v___x_435_;
v___y_394_ = v___x_409_;
v___y_395_ = v___x_423_;
v___y_396_ = v_f_417_;
v___y_397_ = v___x_421_;
goto v___jp_376_;
}
else
{
uint8_t v___x_442_; 
v___x_442_ = lean_int_dec_eq(v_f_417_, v___x_439_);
if (v___x_442_ == 0)
{
v___y_377_ = v___x_438_;
v___y_378_ = v_q_412_;
v___y_379_ = v___x_407_;
v___y_380_ = v___x_426_;
v___y_381_ = v_f_411_;
v___y_382_ = v_e_410_;
v___y_383_ = v___x_431_;
v___y_384_ = v___x_425_;
v___y_385_ = v_q_418_;
v___y_386_ = v___x_420_;
v___y_387_ = v_e_416_;
v___y_388_ = v___x_428_;
v___y_389_ = v_k_402_;
v___y_390_ = v___x_415_;
v___y_391_ = v___x_429_;
v___y_392_ = v___x_439_;
v___y_393_ = v___x_435_;
v___y_394_ = v___x_409_;
v___y_395_ = v___x_423_;
v___y_396_ = v_f_417_;
v___y_397_ = v___x_421_;
goto v___jp_376_;
}
else
{
uint8_t v___x_443_; 
v___x_443_ = lean_int_dec_eq(v_q_418_, v___x_439_);
if (v___x_443_ == 0)
{
v___y_377_ = v___x_438_;
v___y_378_ = v_q_412_;
v___y_379_ = v___x_407_;
v___y_380_ = v___x_426_;
v___y_381_ = v_f_411_;
v___y_382_ = v_e_410_;
v___y_383_ = v___x_431_;
v___y_384_ = v___x_425_;
v___y_385_ = v_q_418_;
v___y_386_ = v___x_420_;
v___y_387_ = v_e_416_;
v___y_388_ = v___x_428_;
v___y_389_ = v_k_402_;
v___y_390_ = v___x_415_;
v___y_391_ = v___x_429_;
v___y_392_ = v___x_439_;
v___y_393_ = v___x_435_;
v___y_394_ = v___x_409_;
v___y_395_ = v___x_423_;
v___y_396_ = v_f_417_;
v___y_397_ = v___x_421_;
goto v___jp_376_;
}
else
{
uint8_t v___x_444_; 
v___x_444_ = lean_int_dec_eq(v_e_410_, v_e_416_);
if (v___x_444_ == 0)
{
v___y_377_ = v___x_438_;
v___y_378_ = v_q_412_;
v___y_379_ = v___x_407_;
v___y_380_ = v___x_426_;
v___y_381_ = v_f_411_;
v___y_382_ = v_e_410_;
v___y_383_ = v___x_431_;
v___y_384_ = v___x_425_;
v___y_385_ = v_q_418_;
v___y_386_ = v___x_420_;
v___y_387_ = v_e_416_;
v___y_388_ = v___x_428_;
v___y_389_ = v_k_402_;
v___y_390_ = v___x_415_;
v___y_391_ = v___x_429_;
v___y_392_ = v___x_439_;
v___y_393_ = v___x_435_;
v___y_394_ = v___x_409_;
v___y_395_ = v___x_423_;
v___y_396_ = v_f_417_;
v___y_397_ = v___x_421_;
goto v___jp_376_;
}
else
{
uint8_t v___x_445_; 
v___x_445_ = 0;
v___y_308_ = v___x_438_;
v___y_309_ = v_q_412_;
v___y_310_ = v___x_407_;
v___y_311_ = v___x_426_;
v___y_312_ = v_f_411_;
v___y_313_ = v_e_410_;
v___y_314_ = v___x_431_;
v___y_315_ = v___x_425_;
v___y_316_ = v_q_418_;
v___y_317_ = v___x_420_;
v___y_318_ = v_e_416_;
v___y_319_ = v___x_428_;
v___y_320_ = v___x_429_;
v___y_321_ = v___x_415_;
v___y_322_ = v_k_402_;
v___y_323_ = v___x_439_;
v___y_324_ = v___x_409_;
v___y_325_ = v___x_435_;
v___y_326_ = v___x_423_;
v___y_327_ = v_f_417_;
v___y_328_ = v___x_421_;
v___y_329_ = v___x_445_;
goto v___jp_307_;
}
}
}
}
}
}
v___jp_446_:
{
if (v_col_283_ == 0)
{
lean_object* v___x_448_; 
v___x_448_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_dneb(v_T_281_, v_i_284_);
v___y_400_ = v___y_447_;
v___y_401_ = v___x_448_;
goto v___jp_399_;
}
else
{
lean_object* v___x_449_; 
v___x_449_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_bend(v_T_281_, v_i_284_);
v___y_400_ = v___y_447_;
v___y_401_ = v___x_449_;
goto v___jp_399_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___boxed(lean_object* v_T_452_, lean_object* v_low_453_, lean_object* v_col_454_, lean_object* v_i_455_){
_start:
{
uint8_t v_low_boxed_456_; uint8_t v_col_boxed_457_; lean_object* v_res_458_; 
v_low_boxed_456_ = lean_unbox(v_low_453_);
v_col_boxed_457_ = lean_unbox(v_col_454_);
v_res_458_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW(v_T_452_, v_low_boxed_456_, v_col_boxed_457_, v_i_455_);
lean_dec(v_i_455_);
return v_res_458_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf3_words_spec__0(lean_object* v_T_459_, uint8_t v_low_460_, uint8_t v_col_461_, lean_object* v_a_462_, lean_object* v_a_463_){
_start:
{
if (lean_obj_tag(v_a_462_) == 0)
{
lean_object* v___x_464_; 
lean_dec_ref(v_T_459_);
v___x_464_ = l_List_reverse___redArg(v_a_463_);
return v___x_464_;
}
else
{
lean_object* v_head_465_; lean_object* v_tail_466_; lean_object* v___x_468_; uint8_t v_isShared_469_; uint8_t v_isSharedCheck_475_; 
v_head_465_ = lean_ctor_get(v_a_462_, 0);
v_tail_466_ = lean_ctor_get(v_a_462_, 1);
v_isSharedCheck_475_ = !lean_is_exclusive(v_a_462_);
if (v_isSharedCheck_475_ == 0)
{
v___x_468_ = v_a_462_;
v_isShared_469_ = v_isSharedCheck_475_;
goto v_resetjp_467_;
}
else
{
lean_inc(v_tail_466_);
lean_inc(v_head_465_);
lean_dec(v_a_462_);
v___x_468_ = lean_box(0);
v_isShared_469_ = v_isSharedCheck_475_;
goto v_resetjp_467_;
}
v_resetjp_467_:
{
lean_object* v___x_470_; lean_object* v___x_472_; 
lean_inc_ref(v_T_459_);
v___x_470_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW(v_T_459_, v_low_460_, v_col_461_, v_head_465_);
lean_dec(v_head_465_);
if (v_isShared_469_ == 0)
{
lean_ctor_set(v___x_468_, 1, v_a_463_);
lean_ctor_set(v___x_468_, 0, v___x_470_);
v___x_472_ = v___x_468_;
goto v_reusejp_471_;
}
else
{
lean_object* v_reuseFailAlloc_474_; 
v_reuseFailAlloc_474_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_474_, 0, v___x_470_);
lean_ctor_set(v_reuseFailAlloc_474_, 1, v_a_463_);
v___x_472_ = v_reuseFailAlloc_474_;
goto v_reusejp_471_;
}
v_reusejp_471_:
{
v_a_462_ = v_tail_466_;
v_a_463_ = v___x_472_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf3_words_spec__0___boxed(lean_object* v_T_476_, lean_object* v_low_477_, lean_object* v_col_478_, lean_object* v_a_479_, lean_object* v_a_480_){
_start:
{
uint8_t v_low_boxed_481_; uint8_t v_col_boxed_482_; lean_object* v_res_483_; 
v_low_boxed_481_ = lean_unbox(v_low_477_);
v_col_boxed_482_ = lean_unbox(v_col_478_);
v_res_483_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf3_words_spec__0(v_T_476_, v_low_boxed_481_, v_col_boxed_482_, v_a_479_, v_a_480_);
return v_res_483_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0(lean_object* v_R_484_, lean_object* v_T_485_, uint8_t v_low_486_, uint8_t v_col_487_){
_start:
{
lean_object* v_count_488_; lean_object* v___x_489_; lean_object* v___x_490_; lean_object* v___x_491_; lean_object* v___x_492_; 
v_count_488_ = lean_ctor_get(v_R_484_, 0);
lean_inc(v_count_488_);
lean_dec_ref(v_R_484_);
v___x_489_ = l_List_range(v_count_488_);
v___x_490_ = lean_box(0);
v___x_491_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf3_words_spec__0(v_T_485_, v_low_486_, v_col_487_, v___x_489_, v___x_490_);
v___x_492_ = lean_array_mk(v___x_491_);
return v___x_492_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0___boxed(lean_object* v_R_493_, lean_object* v_T_494_, lean_object* v_low_495_, lean_object* v_col_496_){
_start:
{
uint8_t v_low_boxed_497_; uint8_t v_col_boxed_498_; lean_object* v_res_499_; 
v_low_boxed_497_ = lean_unbox(v_low_495_);
v_col_boxed_498_ = lean_unbox(v_col_496_);
v_res_499_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0(v_R_493_, v_T_494_, v_low_boxed_497_, v_col_boxed_498_);
return v_res_499_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0(void){
_start:
{
lean_object* v___x_500_; lean_object* v___x_501_; 
v___x_500_ = lean_unsigned_to_nat(1u);
v___x_501_ = lean_nat_to_int(v___x_500_);
return v___x_501_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__1(void){
_start:
{
lean_object* v___x_502_; lean_object* v___x_503_; 
v___x_502_ = lean_unsigned_to_nat(32u);
v___x_503_ = lean_nat_to_int(v___x_502_);
return v___x_503_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_words(lean_object* v_T_504_){
_start:
{
lean_object* v_S_505_; lean_object* v_ray_506_; lean_object* v_b_507_; lean_object* v_R_508_; lean_object* v_M_509_; uint8_t v___y_511_; lean_object* v___x_522_; lean_object* v___x_523_; uint8_t v___x_524_; 
v_S_505_ = lean_ctor_get(v_T_504_, 0);
v_ray_506_ = lean_ctor_get(v_T_504_, 1);
v_b_507_ = lean_ctor_get(v_S_505_, 0);
v_R_508_ = lean_ctor_get(v_S_505_, 1);
lean_inc_ref(v_R_508_);
v_M_509_ = lean_ctor_get(v_S_505_, 3);
v___x_522_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0);
v___x_523_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_507_);
v___x_524_ = lean_int_dec_le(v___x_522_, v___x_523_);
if (v___x_524_ == 0)
{
lean_dec(v___x_523_);
v___y_511_ = v___x_524_;
goto v___jp_510_;
}
else
{
lean_object* v___x_525_; uint8_t v___x_526_; 
v___x_525_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__1, &lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__1);
v___x_526_ = lean_int_dec_le(v___x_523_, v___x_525_);
lean_dec(v___x_523_);
if (v___x_526_ == 0)
{
v___y_511_ = v___x_526_;
goto v___jp_510_;
}
else
{
lean_object* v___x_527_; lean_object* v___x_528_; lean_object* v___x_529_; uint8_t v___x_530_; 
v___x_527_ = lean_unsigned_to_nat(2u);
v___x_528_ = lean_nat_log2(v_ray_506_);
v___x_529_ = lean_nat_pow(v___x_527_, v___x_528_);
lean_dec(v___x_528_);
v___x_530_ = lean_nat_dec_eq(v_ray_506_, v___x_529_);
lean_dec(v___x_529_);
if (v___x_530_ == 0)
{
v___y_511_ = v___x_530_;
goto v___jp_510_;
}
else
{
uint8_t v___x_531_; 
v___x_531_ = lean_nat_dec_le(v___x_527_, v_ray_506_);
if (v___x_531_ == 0)
{
v___y_511_ = v___x_531_;
goto v___jp_510_;
}
else
{
lean_object* v___x_532_; uint8_t v___x_533_; 
v___x_532_ = lean_unsigned_to_nat(64u);
v___x_533_ = lean_nat_dec_le(v_ray_506_, v___x_532_);
if (v___x_533_ == 0)
{
v___y_511_ = v___x_533_;
goto v___jp_510_;
}
else
{
lean_object* v___x_534_; uint8_t v___x_535_; 
v___x_534_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__4, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__4);
v___x_535_ = lean_int_dec_le(v___x_534_, v_M_509_);
if (v___x_535_ == 0)
{
v___y_511_ = v___x_535_;
goto v___jp_510_;
}
else
{
lean_object* v___x_536_; uint8_t v___x_537_; 
v___x_536_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1, &lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__1);
v___x_537_ = lean_int_dec_le(v_M_509_, v___x_536_);
if (v___x_537_ == 0)
{
v___y_511_ = v___x_537_;
goto v___jp_510_;
}
else
{
lean_object* v_P_538_; lean_object* v_w_539_; lean_object* v_one_540_; lean_object* v___x_541_; lean_object* v___x_542_; uint8_t v___x_543_; 
v_P_538_ = lean_ctor_get(v_b_507_, 0);
v_w_539_ = lean_ctor_get(v_b_507_, 1);
v_one_540_ = lean_ctor_get(v_b_507_, 3);
v___x_541_ = lean_nat_mul(v_P_538_, v_w_539_);
v___x_542_ = lean_unsigned_to_nat(1022u);
v___x_543_ = lean_nat_dec_le(v___x_541_, v___x_542_);
lean_dec(v___x_541_);
if (v___x_543_ == 0)
{
v___y_511_ = v___x_543_;
goto v___jp_510_;
}
else
{
lean_object* v___x_544_; uint8_t v___x_545_; 
v___x_544_ = lean_cstr_to_nat("34359738368");
v___x_545_ = lean_nat_dec_le(v_one_540_, v___x_544_);
v___y_511_ = v___x_545_;
goto v___jp_510_;
}
}
}
}
}
}
}
}
v___jp_510_:
{
lean_object* v___x_512_; uint64_t v___x_513_; uint64_t v___x_514_; uint8_t v___x_515_; lean_object* v___x_516_; uint8_t v___x_517_; lean_object* v___x_518_; lean_object* v___x_519_; lean_object* v___x_520_; lean_object* v___x_521_; 
v___x_512_ = lean_nat_log2(v_ray_506_);
v___x_513_ = lean_int64_of_nat(v___x_512_);
lean_dec(v___x_512_);
v___x_514_ = lean_int64_of_nat(v_ray_506_);
v___x_515_ = 1;
lean_inc_ref_n(v_T_504_, 3);
lean_inc_ref_n(v_R_508_, 3);
v___x_516_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0(v_R_508_, v_T_504_, v___x_515_, v___x_515_);
v___x_517_ = 0;
v___x_518_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0(v_R_508_, v_T_504_, v___x_517_, v___x_515_);
v___x_519_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0(v_R_508_, v_T_504_, v___x_515_, v___x_517_);
v___x_520_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_words___lam__0(v_R_508_, v_T_504_, v___x_517_, v___x_517_);
v___x_521_ = lean_alloc_ctor(0, 4, 17);
lean_ctor_set(v___x_521_, 0, v___x_516_);
lean_ctor_set(v___x_521_, 1, v___x_518_);
lean_ctor_set(v___x_521_, 2, v___x_519_);
lean_ctor_set(v___x_521_, 3, v___x_520_);
lean_ctor_set_uint8(v___x_521_, sizeof(void*)*4 + 16, v___y_511_);
lean_ctor_set_uint64(v___x_521_, sizeof(void*)*4, v___x_513_);
lean_ctor_set_uint64(v___x_521_, sizeof(void*)*4 + 8, v___x_514_);
return v___x_521_;
}
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__0(void){
_start:
{
lean_object* v___x_546_; lean_object* v___x_547_; 
v___x_546_ = lean_unsigned_to_nat(2147483648u);
v___x_547_ = lean_nat_to_int(v___x_546_);
return v___x_547_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__1(void){
_start:
{
lean_object* v___x_548_; lean_object* v___x_549_; 
v___x_548_ = lean_unsigned_to_nat(67108864u);
v___x_549_ = lean_nat_to_int(v___x_548_);
return v___x_549_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__2(void){
_start:
{
lean_object* v___x_550_; lean_object* v___x_551_; 
v___x_550_ = lean_unsigned_to_nat(1024u);
v___x_551_ = lean_nat_to_int(v___x_550_);
return v___x_551_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3(void){
_start:
{
lean_object* v___x_552_; lean_object* v___x_553_; 
v___x_552_ = lean_unsigned_to_nat(2u);
v___x_553_ = lean_nat_to_int(v___x_552_);
return v___x_553_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_heights(lean_object* v_A_554_, lean_object* v_h_555_, lean_object* v_m1_556_, lean_object* v_v0_557_, lean_object* v_v1_558_, lean_object* v_s0_559_, lean_object* v_s1_560_){
_start:
{
lean_object* v___y_562_; lean_object* v___y_563_; lean_object* v___y_564_; lean_object* v___y_565_; lean_object* v___y_566_; lean_object* v___y_567_; lean_object* v___y_582_; lean_object* v___y_583_; lean_object* v___y_584_; lean_object* v___y_592_; uint8_t v_kind_599_; lean_object* v_base_600_; lean_object* v___y_602_; lean_object* v___y_603_; lean_object* v___y_611_; 
v_kind_599_ = lean_ctor_get_uint8(v_A_554_, sizeof(void*)*1);
v_base_600_ = lean_ctor_get(v_A_554_, 0);
lean_inc(v_base_600_);
lean_dec_ref(v_A_554_);
switch(v_kind_599_)
{
case 0:
{
uint8_t v___x_617_; 
lean_dec(v_base_600_);
v___x_617_ = lean_int_dec_le(v_v0_557_, v_v1_558_);
if (v___x_617_ == 0)
{
v___y_592_ = v_v0_557_;
goto v___jp_591_;
}
else
{
v___y_592_ = v_v1_558_;
goto v___jp_591_;
}
}
case 1:
{
lean_object* v___x_618_; lean_object* v___y_620_; uint8_t v___x_631_; 
v___x_618_ = lp_SqPack_SqPack_O1_Tangent_gapZ(v_h_555_, v_m1_556_);
v___x_631_ = lean_int_dec_le(v_v0_557_, v___x_618_);
if (v___x_631_ == 0)
{
goto v___jp_628_;
}
else
{
uint8_t v___x_632_; 
v___x_632_ = lean_int_dec_le(v_v1_558_, v___x_618_);
if (v___x_632_ == 0)
{
goto v___jp_628_;
}
else
{
lean_inc(v_base_600_);
v___y_620_ = v_base_600_;
goto v___jp_619_;
}
}
v___jp_619_:
{
lean_object* v___x_621_; uint8_t v___x_622_; 
v___x_621_ = lean_int_neg(v_v0_557_);
v___x_622_ = lean_int_dec_le(v___x_621_, v___x_618_);
lean_dec(v___x_621_);
if (v___x_622_ == 0)
{
lean_dec(v___x_618_);
v___y_611_ = v___y_620_;
goto v___jp_610_;
}
else
{
lean_object* v___x_623_; uint8_t v___x_624_; 
v___x_623_ = lean_int_neg(v_v1_558_);
v___x_624_ = lean_int_dec_le(v___x_623_, v___x_618_);
lean_dec(v___x_618_);
lean_dec(v___x_623_);
if (v___x_624_ == 0)
{
v___y_611_ = v___y_620_;
goto v___jp_610_;
}
else
{
lean_object* v___x_625_; lean_object* v___x_626_; lean_object* v___x_627_; 
v___x_625_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3);
v___x_626_ = lean_int_mul(v___x_625_, v_h_555_);
v___x_627_ = lean_int_add(v_base_600_, v___x_626_);
lean_dec(v___x_626_);
v___y_602_ = v___y_620_;
v___y_603_ = v___x_627_;
goto v___jp_601_;
}
}
}
v___jp_628_:
{
lean_object* v___x_629_; lean_object* v___x_630_; 
v___x_629_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0);
v___x_630_ = lean_int_add(v_base_600_, v___x_629_);
v___y_620_ = v___x_630_;
goto v___jp_619_;
}
}
default: 
{
lean_object* v___x_633_; lean_object* v___x_634_; lean_object* v___x_635_; lean_object* v___x_636_; lean_object* v___x_637_; lean_object* v___x_638_; lean_object* v___x_639_; 
v___x_633_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0);
v___x_634_ = lean_int_add(v_base_600_, v___x_633_);
v___x_635_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3);
v___x_636_ = lean_int_mul(v___x_635_, v_h_555_);
v___x_637_ = lean_int_add(v_base_600_, v___x_636_);
lean_dec(v___x_636_);
lean_dec(v_base_600_);
v___x_638_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_638_, 0, v___x_634_);
lean_ctor_set(v___x_638_, 1, v___x_637_);
lean_inc_ref(v___x_638_);
v___x_639_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_639_, 0, v___x_638_);
lean_ctor_set(v___x_639_, 1, v___x_638_);
return v___x_639_;
}
}
v___jp_561_:
{
lean_object* v___x_568_; lean_object* v___x_569_; lean_object* v___x_570_; lean_object* v___x_571_; lean_object* v___x_572_; lean_object* v___x_573_; lean_object* v___x_574_; lean_object* v___x_575_; lean_object* v___x_576_; lean_object* v___x_577_; lean_object* v___x_578_; lean_object* v___x_579_; lean_object* v___x_580_; 
v___x_568_ = lean_int_mul(v___y_567_, v___y_564_);
v___x_569_ = lean_int_add(v___x_568_, v___y_562_);
lean_dec(v___y_562_);
v___x_570_ = lean_int_ediv(v___x_569_, v___y_566_);
lean_dec(v___x_569_);
v___x_571_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_571_, 0, v___y_563_);
lean_ctor_set(v___x_571_, 1, v___x_570_);
v___x_572_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__0);
v___x_573_ = lean_int_sub(v___y_565_, v___x_572_);
lean_dec(v___y_565_);
v___x_574_ = lean_int_neg(v___x_573_);
lean_dec(v___x_573_);
v___x_575_ = lean_int_ediv(v___x_574_, v___y_566_);
lean_dec(v___x_574_);
v___x_576_ = lean_int_neg(v___x_575_);
lean_dec(v___x_575_);
v___x_577_ = lean_int_add(v___x_568_, v___x_572_);
lean_dec(v___x_568_);
v___x_578_ = lean_int_ediv(v___x_577_, v___y_566_);
lean_dec(v___x_577_);
v___x_579_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_579_, 0, v___x_576_);
lean_ctor_set(v___x_579_, 1, v___x_578_);
v___x_580_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_580_, 0, v___x_571_);
lean_ctor_set(v___x_580_, 1, v___x_579_);
return v___x_580_;
}
v___jp_581_:
{
lean_object* v___x_585_; lean_object* v___x_586_; lean_object* v___x_587_; lean_object* v___x_588_; lean_object* v___x_589_; uint8_t v___x_590_; 
v___x_585_ = lean_int_sub(v___y_583_, v___y_584_);
v___x_586_ = lean_int_neg(v___x_585_);
lean_dec(v___x_585_);
v___x_587_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__1);
v___x_588_ = lean_int_ediv(v___x_586_, v___x_587_);
lean_dec(v___x_586_);
v___x_589_ = lean_int_neg(v___x_588_);
lean_dec(v___x_588_);
v___x_590_ = lean_int_dec_le(v_v0_557_, v_v1_558_);
if (v___x_590_ == 0)
{
v___y_562_ = v___y_584_;
v___y_563_ = v___x_589_;
v___y_564_ = v___y_582_;
v___y_565_ = v___y_583_;
v___y_566_ = v___x_587_;
v___y_567_ = v_v1_558_;
goto v___jp_561_;
}
else
{
v___y_562_ = v___y_584_;
v___y_563_ = v___x_589_;
v___y_564_ = v___y_582_;
v___y_565_ = v___y_583_;
v___y_566_ = v___x_587_;
v___y_567_ = v_v0_557_;
goto v___jp_561_;
}
}
v___jp_591_:
{
lean_object* v___x_593_; lean_object* v___x_594_; lean_object* v___x_595_; lean_object* v___x_596_; lean_object* v___x_597_; uint8_t v___x_598_; 
v___x_593_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__2);
v___x_594_ = lean_int_mul(v___y_592_, v___x_593_);
v___x_595_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__0, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__0);
v___x_596_ = lean_int_ediv(v_s0_559_, v___x_595_);
v___x_597_ = lean_int_ediv(v_s1_560_, v___x_595_);
v___x_598_ = lean_int_dec_le(v___x_596_, v___x_597_);
if (v___x_598_ == 0)
{
lean_dec(v___x_596_);
v___y_582_ = v___x_593_;
v___y_583_ = v___x_594_;
v___y_584_ = v___x_597_;
goto v___jp_581_;
}
else
{
lean_dec(v___x_597_);
v___y_582_ = v___x_593_;
v___y_583_ = v___x_594_;
v___y_584_ = v___x_596_;
goto v___jp_581_;
}
}
v___jp_601_:
{
lean_object* v___x_604_; lean_object* v___x_605_; lean_object* v___x_606_; lean_object* v___x_607_; lean_object* v___x_608_; lean_object* v___x_609_; 
v___x_604_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_604_, 0, v___y_602_);
lean_ctor_set(v___x_604_, 1, v___y_603_);
v___x_605_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3);
v___x_606_ = lean_int_mul(v___x_605_, v_h_555_);
v___x_607_ = lean_int_add(v_base_600_, v___x_606_);
lean_dec(v___x_606_);
v___x_608_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_608_, 0, v_base_600_);
lean_ctor_set(v___x_608_, 1, v___x_607_);
v___x_609_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_609_, 0, v___x_604_);
lean_ctor_set(v___x_609_, 1, v___x_608_);
return v___x_609_;
}
v___jp_610_:
{
lean_object* v___x_612_; lean_object* v___x_613_; lean_object* v___x_614_; lean_object* v___x_615_; lean_object* v___x_616_; 
v___x_612_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3);
v___x_613_ = lean_int_mul(v___x_612_, v_h_555_);
v___x_614_ = lean_int_add(v_base_600_, v___x_613_);
lean_dec(v___x_613_);
v___x_615_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_words___closed__0);
v___x_616_ = lean_int_sub(v___x_614_, v___x_615_);
lean_dec(v___x_614_);
v___y_602_ = v___y_611_;
v___y_603_ = v___x_616_;
goto v___jp_601_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_heights___boxed(lean_object* v_A_640_, lean_object* v_h_641_, lean_object* v_m1_642_, lean_object* v_v0_643_, lean_object* v_v1_644_, lean_object* v_s0_645_, lean_object* v_s1_646_){
_start:
{
lean_object* v_res_647_; 
v_res_647_ = lp_SqPack_SqPack_O1_Tangent_Axis_heights(v_A_640_, v_h_641_, v_m1_642_, v_v0_643_, v_v1_644_, v_s0_645_, v_s1_646_);
lean_dec(v_s1_646_);
lean_dec(v_s0_645_);
lean_dec(v_v1_644_);
lean_dec(v_v0_643_);
lean_dec(v_m1_642_);
lean_dec(v_h_641_);
return v_res_647_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0(void){
_start:
{
lean_object* v___x_648_; lean_object* v___x_649_; 
v___x_648_ = lean_unsigned_to_nat(134217728u);
v___x_649_ = lean_nat_to_int(v___x_648_);
return v___x_649_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__1(void){
_start:
{
lean_object* v___x_650_; lean_object* v___x_651_; 
v___x_650_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0);
v___x_651_ = lean_int_neg(v___x_650_);
return v___x_651_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__2(void){
_start:
{
lean_object* v___x_652_; lean_object* v___x_653_; 
v___x_652_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__2, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__2);
v___x_653_ = lean_int_neg(v___x_652_);
return v___x_653_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_near2(lean_object* v_A_654_, lean_object* v_v0_655_, lean_object* v_v1_656_){
_start:
{
uint8_t v_kind_657_; lean_object* v_base_658_; lean_object* v___x_659_; uint8_t v___x_660_; 
v_kind_657_ = lean_ctor_get_uint8(v_A_654_, sizeof(void*)*1);
v_base_658_ = lean_ctor_get(v_A_654_, 0);
v___x_659_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__4, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__4);
v___x_660_ = lean_int_dec_le(v___x_659_, v_base_658_);
if (v___x_660_ == 0)
{
return v___x_660_;
}
else
{
lean_object* v___x_661_; uint8_t v___x_662_; 
v___x_661_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_rowW___closed__0);
v___x_662_ = lean_int_dec_le(v_base_658_, v___x_661_);
if (v___x_662_ == 0)
{
return v___x_662_;
}
else
{
if (v_kind_657_ == 0)
{
lean_object* v___x_663_; lean_object* v___x_664_; uint8_t v___x_665_; 
v___x_663_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__0);
v___x_664_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__1);
v___x_665_ = lean_int_dec_le(v___x_664_, v_v0_655_);
if (v___x_665_ == 0)
{
return v___x_665_;
}
else
{
uint8_t v___x_666_; 
v___x_666_ = lean_int_dec_le(v_v0_655_, v___x_663_);
if (v___x_666_ == 0)
{
return v___x_666_;
}
else
{
uint8_t v___x_667_; 
v___x_667_ = lean_int_dec_le(v___x_664_, v_v1_656_);
if (v___x_667_ == 0)
{
return v___x_667_;
}
else
{
uint8_t v___x_668_; 
v___x_668_ = lean_int_dec_le(v_v1_656_, v___x_663_);
return v___x_668_;
}
}
}
}
else
{
lean_object* v___x_669_; lean_object* v___x_670_; uint8_t v___x_671_; 
v___x_669_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__2, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__2);
v___x_670_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_near2___closed__2);
v___x_671_ = lean_int_dec_le(v___x_670_, v_v0_655_);
if (v___x_671_ == 0)
{
return v___x_671_;
}
else
{
uint8_t v___x_672_; 
v___x_672_ = lean_int_dec_le(v_v0_655_, v___x_669_);
if (v___x_672_ == 0)
{
return v___x_672_;
}
else
{
uint8_t v___x_673_; 
v___x_673_ = lean_int_dec_le(v___x_670_, v_v1_656_);
if (v___x_673_ == 0)
{
return v___x_673_;
}
else
{
uint8_t v___x_674_; 
v___x_674_ = lean_int_dec_le(v_v1_656_, v___x_669_);
return v___x_674_;
}
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_near2___boxed(lean_object* v_A_675_, lean_object* v_v0_676_, lean_object* v_v1_677_){
_start:
{
uint8_t v_res_678_; lean_object* v_r_679_; 
v_res_678_ = lp_SqPack_SqPack_O1_Tangent_Axis_near2(v_A_675_, v_v0_676_, v_v1_677_);
lean_dec(v_v1_677_);
lean_dec(v_v0_676_);
lean_dec_ref(v_A_675_);
v_r_679_ = lean_box(v_res_678_);
return v_r_679_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0(void){
_start:
{
lean_object* v___x_680_; lean_object* v___x_681_; 
v___x_680_ = lean_cstr_to_nat("137438953472");
v___x_681_ = lean_nat_to_int(v___x_680_);
return v___x_681_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__1(void){
_start:
{
lean_object* v___x_682_; lean_object* v___x_683_; 
v___x_682_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0, &lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0);
v___x_683_ = lean_int_neg(v___x_682_);
return v___x_683_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_famW___lam__0(lean_object* v_x_684_){
_start:
{
lean_object* v___x_685_; lean_object* v___x_686_; uint8_t v___x_687_; 
v___x_685_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0, &lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__0);
v___x_686_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__1, &lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_famW___lam__0___closed__1);
v___x_687_ = lean_int_dec_le(v___x_686_, v_x_684_);
if (v___x_687_ == 0)
{
return v___x_687_;
}
else
{
uint8_t v___x_688_; 
v___x_688_ = lean_int_dec_le(v_x_684_, v___x_685_);
return v___x_688_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_famW___lam__0___boxed(lean_object* v_x_689_){
_start:
{
uint8_t v_res_690_; lean_object* v_r_691_; 
v_res_690_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_x_689_);
lean_dec(v_x_689_);
v_r_691_ = lean_box(v_res_690_);
return v_r_691_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_famW(lean_object* v_h_692_, lean_object* v_t_693_, lean_object* v_t0_694_, lean_object* v_t1_695_, lean_object* v_s0_696_, lean_object* v_s1_697_, lean_object* v_W_698_, lean_object* v_ticks_699_, lean_object* v_A_700_, lean_object* v_v0_701_, lean_object* v_v1_702_, lean_object* v_D_703_, lean_object* v_y0_704_, lean_object* v_y1_705_, uint64_t v_side_706_){
_start:
{
uint8_t v_kind_707_; lean_object* v_base_708_; lean_object* v_m0_709_; lean_object* v_m1_710_; uint64_t v_half_711_; lean_object* v___x_712_; uint64_t v_mid_713_; uint64_t v_a0_714_; uint64_t v_a1_715_; lean_object* v___x_716_; lean_object* v___x_717_; lean_object* v_l00_718_; lean_object* v___x_719_; lean_object* v_l01_720_; lean_object* v___x_721_; lean_object* v_l10_722_; lean_object* v___x_723_; lean_object* v_l11_724_; lean_object* v___x_725_; lean_object* v___x_726_; lean_object* v___x_727_; lean_object* v_g00_728_; lean_object* v___x_729_; lean_object* v___x_730_; lean_object* v___x_731_; lean_object* v_g01_732_; lean_object* v___x_733_; lean_object* v___x_734_; lean_object* v___x_735_; lean_object* v_g10_736_; lean_object* v___x_737_; lean_object* v___x_738_; lean_object* v___x_739_; lean_object* v_g11_740_; lean_object* v_z_741_; uint64_t v_L00_742_; uint64_t v_L01_743_; uint64_t v_L10_744_; uint64_t v_L11_745_; uint64_t v_G00_746_; uint64_t v_G01_747_; uint64_t v_G10_748_; uint64_t v_G11_749_; lean_object* v___x_750_; lean_object* v___x_751_; lean_object* v___x_752_; lean_object* v___x_753_; uint64_t v___x_754_; lean_object* v___x_755_; lean_object* v___x_756_; lean_object* v___x_757_; lean_object* v___x_758_; uint64_t v___y_760_; uint64_t v___y_761_; uint64_t v___y_762_; uint64_t v___y_763_; uint64_t v___y_810_; uint64_t v___y_811_; uint64_t v___y_812_; uint64_t v___y_815_; uint64_t v___y_816_; uint64_t v___y_819_; uint8_t v___x_821_; 
v_kind_707_ = lean_ctor_get_uint8(v_A_700_, sizeof(void*)*1);
v_base_708_ = lean_ctor_get(v_A_700_, 0);
v_m0_709_ = lean_ctor_get(v_t_693_, 0);
v_m1_710_ = lean_ctor_get(v_t_693_, 1);
v_half_711_ = lean_int64_of_int(v_h_692_);
v___x_712_ = lean_int_add(v_base_708_, v_h_692_);
v_mid_713_ = lean_int64_of_int(v___x_712_);
lean_dec(v___x_712_);
v_a0_714_ = lean_int64_of_int(v_v0_701_);
v_a1_715_ = lean_int64_of_int(v_v1_702_);
v___x_716_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_703_, v_h_692_, v_m0_709_, v_y0_704_);
v___x_717_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__0, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__0);
v_l00_718_ = lean_int_ediv(v___x_716_, v___x_717_);
lean_dec(v___x_716_);
v___x_719_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_703_, v_h_692_, v_m0_709_, v_y1_705_);
v_l01_720_ = lean_int_ediv(v___x_719_, v___x_717_);
lean_dec(v___x_719_);
v___x_721_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_703_, v_h_692_, v_m1_710_, v_y0_704_);
v_l10_722_ = lean_int_ediv(v___x_721_, v___x_717_);
lean_dec(v___x_721_);
v___x_723_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_703_, v_h_692_, v_m1_710_, v_y1_705_);
v_l11_724_ = lean_int_ediv(v___x_723_, v___x_717_);
lean_dec(v___x_723_);
v___x_725_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_D_703_, v_h_692_, v_m0_709_, v_y0_704_);
v___x_726_ = lean_int_neg(v___x_725_);
lean_dec(v___x_725_);
v___x_727_ = lean_int_ediv(v___x_726_, v___x_717_);
lean_dec(v___x_726_);
v_g00_728_ = lean_int_neg(v___x_727_);
lean_dec(v___x_727_);
v___x_729_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_D_703_, v_h_692_, v_m0_709_, v_y1_705_);
v___x_730_ = lean_int_neg(v___x_729_);
lean_dec(v___x_729_);
v___x_731_ = lean_int_ediv(v___x_730_, v___x_717_);
lean_dec(v___x_730_);
v_g01_732_ = lean_int_neg(v___x_731_);
lean_dec(v___x_731_);
v___x_733_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_D_703_, v_h_692_, v_m1_710_, v_y0_704_);
v___x_734_ = lean_int_neg(v___x_733_);
lean_dec(v___x_733_);
v___x_735_ = lean_int_ediv(v___x_734_, v___x_717_);
lean_dec(v___x_734_);
v_g10_736_ = lean_int_neg(v___x_735_);
lean_dec(v___x_735_);
v___x_737_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_D_703_, v_h_692_, v_m1_710_, v_y1_705_);
v___x_738_ = lean_int_neg(v___x_737_);
lean_dec(v___x_737_);
v___x_739_ = lean_int_ediv(v___x_738_, v___x_717_);
lean_dec(v___x_738_);
v_g11_740_ = lean_int_neg(v___x_739_);
lean_dec(v___x_739_);
lean_inc_ref(v_A_700_);
v_z_741_ = lp_SqPack_SqPack_O1_Tangent_Axis_heights(v_A_700_, v_h_692_, v_m1_710_, v_v0_701_, v_v1_702_, v_s0_696_, v_s1_697_);
v_L00_742_ = lean_int64_of_int(v_l00_718_);
v_L01_743_ = lean_int64_of_int(v_l01_720_);
v_L10_744_ = lean_int64_of_int(v_l10_722_);
v_L11_745_ = lean_int64_of_int(v_l11_724_);
v_G00_746_ = lean_int64_of_int(v_g00_728_);
v_G01_747_ = lean_int64_of_int(v_g01_732_);
v_G10_748_ = lean_int64_of_int(v_g10_736_);
v_G11_749_ = lean_int64_of_int(v_g11_740_);
v___x_750_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_707_, v_half_711_, v_mid_713_, v_t0_694_, v_side_706_, v_a0_714_);
v___x_751_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_707_, v_half_711_, v_mid_713_, v_t0_694_, v_side_706_, v_a1_715_);
v___x_752_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_707_, v_half_711_, v_mid_713_, v_t1_695_, v_side_706_, v_a0_714_);
v___x_753_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_707_, v_half_711_, v_mid_713_, v_t1_695_, v_side_706_, v_a1_715_);
v___x_754_ = lean_int64_neg(v_side_706_);
v___x_755_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_707_, v_half_711_, v_mid_713_, v_t0_694_, v___x_754_, v_a0_714_);
v___x_756_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_707_, v_half_711_, v_mid_713_, v_t0_694_, v___x_754_, v_a1_715_);
v___x_757_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_707_, v_half_711_, v_mid_713_, v_t1_695_, v___x_754_, v_a0_714_);
v___x_758_ = lp_SqPack_SqPack_O1_Tangent_endW(v_kind_707_, v_half_711_, v_mid_713_, v_t1_695_, v___x_754_, v_a1_715_);
v___x_821_ = lean_int64_dec_le(v_L00_742_, v_L01_743_);
if (v___x_821_ == 0)
{
v___y_819_ = v_L01_743_;
goto v___jp_818_;
}
else
{
v___y_819_ = v_L00_742_;
goto v___jp_818_;
}
v___jp_759_:
{
lean_object* v_fst_764_; lean_object* v_snd_765_; lean_object* v_fst_766_; lean_object* v_snd_767_; lean_object* v_fst_768_; lean_object* v_snd_769_; uint64_t v_ks_770_; uint64_t v_k_771_; uint64_t v___x_772_; uint64_t v___x_773_; uint64_t v___x_774_; uint64_t v___x_775_; uint64_t v___x_776_; uint64_t v___x_777_; uint64_t v___x_778_; uint64_t v___x_779_; uint8_t v___x_780_; 
v_fst_764_ = lean_ctor_get(v_z_741_, 0);
lean_inc(v_fst_764_);
v_snd_765_ = lean_ctor_get(v_z_741_, 1);
lean_inc(v_snd_765_);
lean_dec_ref(v_z_741_);
v_fst_766_ = lean_ctor_get(v_fst_764_, 0);
lean_inc(v_fst_766_);
v_snd_767_ = lean_ctor_get(v_fst_764_, 1);
lean_inc(v_snd_767_);
lean_dec(v_fst_764_);
v_fst_768_ = lean_ctor_get(v_snd_765_, 0);
lean_inc(v_fst_768_);
v_snd_769_ = lean_ctor_get(v_snd_765_, 1);
lean_inc(v_snd_769_);
lean_dec(v_snd_765_);
v_ks_770_ = lean_ctor_get_uint64(v_W_698_, sizeof(void*)*4);
v_k_771_ = lean_ctor_get_uint64(v_W_698_, sizeof(void*)*4 + 8);
v___x_772_ = lean_int64_add(v_L00_742_, v_L01_743_);
v___x_773_ = lean_int64_add(v_L10_744_, v_L11_745_);
v___x_774_ = lean_int64_add(v___x_772_, v___x_773_);
v___x_775_ = lean_int64_of_nat(v_ticks_699_);
v___x_776_ = lean_int64_of_int(v_fst_766_);
v___x_777_ = lean_int64_of_int(v_snd_767_);
v___x_778_ = lean_int64_of_int(v_fst_768_);
v___x_779_ = lean_int64_of_int(v_snd_769_);
v___x_780_ = lp_SqPack_SqPack_O1_Tangent_Axis_near2(v_A_700_, v_v0_701_, v_v1_702_);
lean_dec_ref(v_A_700_);
if (v___x_780_ == 0)
{
lean_object* v___x_781_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
lean_dec(v_g11_740_);
lean_dec(v_g10_736_);
lean_dec(v_g01_732_);
lean_dec(v_g00_728_);
lean_dec(v_l11_724_);
lean_dec(v_l10_722_);
lean_dec(v_l01_720_);
lean_dec(v_l00_718_);
v___x_781_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_781_, 0, v_t0_694_);
lean_ctor_set(v___x_781_, 1, v_t1_695_);
lean_ctor_set(v___x_781_, 2, v___x_750_);
lean_ctor_set(v___x_781_, 3, v___x_751_);
lean_ctor_set(v___x_781_, 4, v___x_752_);
lean_ctor_set(v___x_781_, 5, v___x_753_);
lean_ctor_set(v___x_781_, 6, v___x_755_);
lean_ctor_set(v___x_781_, 7, v___x_756_);
lean_ctor_set(v___x_781_, 8, v___x_757_);
lean_ctor_set(v___x_781_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_781_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_781_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_781_, sizeof(void*)*10 + 177, v___x_780_);
return v___x_781_;
}
else
{
uint8_t v___x_782_; 
v___x_782_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_l00_718_);
lean_dec(v_l00_718_);
if (v___x_782_ == 0)
{
lean_object* v___x_783_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
lean_dec(v_g11_740_);
lean_dec(v_g10_736_);
lean_dec(v_g01_732_);
lean_dec(v_g00_728_);
lean_dec(v_l11_724_);
lean_dec(v_l10_722_);
lean_dec(v_l01_720_);
v___x_783_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_783_, 0, v_t0_694_);
lean_ctor_set(v___x_783_, 1, v_t1_695_);
lean_ctor_set(v___x_783_, 2, v___x_750_);
lean_ctor_set(v___x_783_, 3, v___x_751_);
lean_ctor_set(v___x_783_, 4, v___x_752_);
lean_ctor_set(v___x_783_, 5, v___x_753_);
lean_ctor_set(v___x_783_, 6, v___x_755_);
lean_ctor_set(v___x_783_, 7, v___x_756_);
lean_ctor_set(v___x_783_, 8, v___x_757_);
lean_ctor_set(v___x_783_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_783_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_783_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_783_, sizeof(void*)*10 + 177, v___x_782_);
return v___x_783_;
}
else
{
uint8_t v___x_784_; 
v___x_784_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_l01_720_);
lean_dec(v_l01_720_);
if (v___x_784_ == 0)
{
lean_object* v___x_785_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
lean_dec(v_g11_740_);
lean_dec(v_g10_736_);
lean_dec(v_g01_732_);
lean_dec(v_g00_728_);
lean_dec(v_l11_724_);
lean_dec(v_l10_722_);
v___x_785_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_785_, 0, v_t0_694_);
lean_ctor_set(v___x_785_, 1, v_t1_695_);
lean_ctor_set(v___x_785_, 2, v___x_750_);
lean_ctor_set(v___x_785_, 3, v___x_751_);
lean_ctor_set(v___x_785_, 4, v___x_752_);
lean_ctor_set(v___x_785_, 5, v___x_753_);
lean_ctor_set(v___x_785_, 6, v___x_755_);
lean_ctor_set(v___x_785_, 7, v___x_756_);
lean_ctor_set(v___x_785_, 8, v___x_757_);
lean_ctor_set(v___x_785_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_785_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_785_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_785_, sizeof(void*)*10 + 177, v___x_784_);
return v___x_785_;
}
else
{
uint8_t v___x_786_; 
v___x_786_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_l10_722_);
lean_dec(v_l10_722_);
if (v___x_786_ == 0)
{
lean_object* v___x_787_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
lean_dec(v_g11_740_);
lean_dec(v_g10_736_);
lean_dec(v_g01_732_);
lean_dec(v_g00_728_);
lean_dec(v_l11_724_);
v___x_787_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_787_, 0, v_t0_694_);
lean_ctor_set(v___x_787_, 1, v_t1_695_);
lean_ctor_set(v___x_787_, 2, v___x_750_);
lean_ctor_set(v___x_787_, 3, v___x_751_);
lean_ctor_set(v___x_787_, 4, v___x_752_);
lean_ctor_set(v___x_787_, 5, v___x_753_);
lean_ctor_set(v___x_787_, 6, v___x_755_);
lean_ctor_set(v___x_787_, 7, v___x_756_);
lean_ctor_set(v___x_787_, 8, v___x_757_);
lean_ctor_set(v___x_787_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_787_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_787_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_787_, sizeof(void*)*10 + 177, v___x_786_);
return v___x_787_;
}
else
{
uint8_t v___x_788_; 
v___x_788_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_l11_724_);
lean_dec(v_l11_724_);
if (v___x_788_ == 0)
{
lean_object* v___x_789_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
lean_dec(v_g11_740_);
lean_dec(v_g10_736_);
lean_dec(v_g01_732_);
lean_dec(v_g00_728_);
v___x_789_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_789_, 0, v_t0_694_);
lean_ctor_set(v___x_789_, 1, v_t1_695_);
lean_ctor_set(v___x_789_, 2, v___x_750_);
lean_ctor_set(v___x_789_, 3, v___x_751_);
lean_ctor_set(v___x_789_, 4, v___x_752_);
lean_ctor_set(v___x_789_, 5, v___x_753_);
lean_ctor_set(v___x_789_, 6, v___x_755_);
lean_ctor_set(v___x_789_, 7, v___x_756_);
lean_ctor_set(v___x_789_, 8, v___x_757_);
lean_ctor_set(v___x_789_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_789_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_789_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_789_, sizeof(void*)*10 + 177, v___x_788_);
return v___x_789_;
}
else
{
uint8_t v___x_790_; 
v___x_790_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_g00_728_);
lean_dec(v_g00_728_);
if (v___x_790_ == 0)
{
lean_object* v___x_791_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
lean_dec(v_g11_740_);
lean_dec(v_g10_736_);
lean_dec(v_g01_732_);
v___x_791_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_791_, 0, v_t0_694_);
lean_ctor_set(v___x_791_, 1, v_t1_695_);
lean_ctor_set(v___x_791_, 2, v___x_750_);
lean_ctor_set(v___x_791_, 3, v___x_751_);
lean_ctor_set(v___x_791_, 4, v___x_752_);
lean_ctor_set(v___x_791_, 5, v___x_753_);
lean_ctor_set(v___x_791_, 6, v___x_755_);
lean_ctor_set(v___x_791_, 7, v___x_756_);
lean_ctor_set(v___x_791_, 8, v___x_757_);
lean_ctor_set(v___x_791_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_791_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_791_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_791_, sizeof(void*)*10 + 177, v___x_790_);
return v___x_791_;
}
else
{
uint8_t v___x_792_; 
v___x_792_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_g01_732_);
lean_dec(v_g01_732_);
if (v___x_792_ == 0)
{
lean_object* v___x_793_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
lean_dec(v_g11_740_);
lean_dec(v_g10_736_);
v___x_793_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_793_, 0, v_t0_694_);
lean_ctor_set(v___x_793_, 1, v_t1_695_);
lean_ctor_set(v___x_793_, 2, v___x_750_);
lean_ctor_set(v___x_793_, 3, v___x_751_);
lean_ctor_set(v___x_793_, 4, v___x_752_);
lean_ctor_set(v___x_793_, 5, v___x_753_);
lean_ctor_set(v___x_793_, 6, v___x_755_);
lean_ctor_set(v___x_793_, 7, v___x_756_);
lean_ctor_set(v___x_793_, 8, v___x_757_);
lean_ctor_set(v___x_793_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_793_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_793_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_793_, sizeof(void*)*10 + 177, v___x_792_);
return v___x_793_;
}
else
{
uint8_t v___x_794_; 
v___x_794_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_g10_736_);
lean_dec(v_g10_736_);
if (v___x_794_ == 0)
{
lean_object* v___x_795_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
lean_dec(v_g11_740_);
v___x_795_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_795_, 0, v_t0_694_);
lean_ctor_set(v___x_795_, 1, v_t1_695_);
lean_ctor_set(v___x_795_, 2, v___x_750_);
lean_ctor_set(v___x_795_, 3, v___x_751_);
lean_ctor_set(v___x_795_, 4, v___x_752_);
lean_ctor_set(v___x_795_, 5, v___x_753_);
lean_ctor_set(v___x_795_, 6, v___x_755_);
lean_ctor_set(v___x_795_, 7, v___x_756_);
lean_ctor_set(v___x_795_, 8, v___x_757_);
lean_ctor_set(v___x_795_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_795_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_795_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_795_, sizeof(void*)*10 + 177, v___x_794_);
return v___x_795_;
}
else
{
uint8_t v___x_796_; 
v___x_796_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_g11_740_);
lean_dec(v_g11_740_);
if (v___x_796_ == 0)
{
lean_object* v___x_797_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
lean_dec(v_fst_766_);
v___x_797_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_797_, 0, v_t0_694_);
lean_ctor_set(v___x_797_, 1, v_t1_695_);
lean_ctor_set(v___x_797_, 2, v___x_750_);
lean_ctor_set(v___x_797_, 3, v___x_751_);
lean_ctor_set(v___x_797_, 4, v___x_752_);
lean_ctor_set(v___x_797_, 5, v___x_753_);
lean_ctor_set(v___x_797_, 6, v___x_755_);
lean_ctor_set(v___x_797_, 7, v___x_756_);
lean_ctor_set(v___x_797_, 8, v___x_757_);
lean_ctor_set(v___x_797_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_797_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_797_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_797_, sizeof(void*)*10 + 177, v___x_796_);
return v___x_797_;
}
else
{
uint8_t v___x_798_; 
v___x_798_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_fst_766_);
lean_dec(v_fst_766_);
if (v___x_798_ == 0)
{
lean_object* v___x_799_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
lean_dec(v_snd_767_);
v___x_799_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_799_, 0, v_t0_694_);
lean_ctor_set(v___x_799_, 1, v_t1_695_);
lean_ctor_set(v___x_799_, 2, v___x_750_);
lean_ctor_set(v___x_799_, 3, v___x_751_);
lean_ctor_set(v___x_799_, 4, v___x_752_);
lean_ctor_set(v___x_799_, 5, v___x_753_);
lean_ctor_set(v___x_799_, 6, v___x_755_);
lean_ctor_set(v___x_799_, 7, v___x_756_);
lean_ctor_set(v___x_799_, 8, v___x_757_);
lean_ctor_set(v___x_799_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_799_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_799_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_799_, sizeof(void*)*10 + 177, v___x_798_);
return v___x_799_;
}
else
{
uint8_t v___x_800_; 
v___x_800_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_snd_767_);
lean_dec(v_snd_767_);
if (v___x_800_ == 0)
{
lean_object* v___x_801_; 
lean_dec(v_snd_769_);
lean_dec(v_fst_768_);
v___x_801_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_801_, 0, v_t0_694_);
lean_ctor_set(v___x_801_, 1, v_t1_695_);
lean_ctor_set(v___x_801_, 2, v___x_750_);
lean_ctor_set(v___x_801_, 3, v___x_751_);
lean_ctor_set(v___x_801_, 4, v___x_752_);
lean_ctor_set(v___x_801_, 5, v___x_753_);
lean_ctor_set(v___x_801_, 6, v___x_755_);
lean_ctor_set(v___x_801_, 7, v___x_756_);
lean_ctor_set(v___x_801_, 8, v___x_757_);
lean_ctor_set(v___x_801_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_801_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_801_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_801_, sizeof(void*)*10 + 177, v___x_800_);
return v___x_801_;
}
else
{
uint8_t v___x_802_; 
v___x_802_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_fst_768_);
lean_dec(v_fst_768_);
if (v___x_802_ == 0)
{
lean_object* v___x_803_; 
lean_dec(v_snd_769_);
v___x_803_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_803_, 0, v_t0_694_);
lean_ctor_set(v___x_803_, 1, v_t1_695_);
lean_ctor_set(v___x_803_, 2, v___x_750_);
lean_ctor_set(v___x_803_, 3, v___x_751_);
lean_ctor_set(v___x_803_, 4, v___x_752_);
lean_ctor_set(v___x_803_, 5, v___x_753_);
lean_ctor_set(v___x_803_, 6, v___x_755_);
lean_ctor_set(v___x_803_, 7, v___x_756_);
lean_ctor_set(v___x_803_, 8, v___x_757_);
lean_ctor_set(v___x_803_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_803_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_803_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_803_, sizeof(void*)*10 + 177, v___x_802_);
return v___x_803_;
}
else
{
uint8_t v___x_804_; 
v___x_804_ = lp_SqPack_SqPack_O1_Tangent_famW___lam__0(v_snd_769_);
lean_dec(v_snd_769_);
if (v___x_804_ == 0)
{
lean_object* v___x_805_; 
v___x_805_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_805_, 0, v_t0_694_);
lean_ctor_set(v___x_805_, 1, v_t1_695_);
lean_ctor_set(v___x_805_, 2, v___x_750_);
lean_ctor_set(v___x_805_, 3, v___x_751_);
lean_ctor_set(v___x_805_, 4, v___x_752_);
lean_ctor_set(v___x_805_, 5, v___x_753_);
lean_ctor_set(v___x_805_, 6, v___x_755_);
lean_ctor_set(v___x_805_, 7, v___x_756_);
lean_ctor_set(v___x_805_, 8, v___x_757_);
lean_ctor_set(v___x_805_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_805_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_805_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_805_, sizeof(void*)*10 + 177, v___x_804_);
return v___x_805_;
}
else
{
lean_object* v___x_806_; uint8_t v___x_807_; lean_object* v___x_808_; 
v___x_806_ = lean_unsigned_to_nat(1023u);
v___x_807_ = lean_nat_dec_le(v_ticks_699_, v___x_806_);
v___x_808_ = lean_alloc_ctor(0, 10, 178);
lean_ctor_set(v___x_808_, 0, v_t0_694_);
lean_ctor_set(v___x_808_, 1, v_t1_695_);
lean_ctor_set(v___x_808_, 2, v___x_750_);
lean_ctor_set(v___x_808_, 3, v___x_751_);
lean_ctor_set(v___x_808_, 4, v___x_752_);
lean_ctor_set(v___x_808_, 5, v___x_753_);
lean_ctor_set(v___x_808_, 6, v___x_755_);
lean_ctor_set(v___x_808_, 7, v___x_756_);
lean_ctor_set(v___x_808_, 8, v___x_757_);
lean_ctor_set(v___x_808_, 9, v___x_758_);
lean_ctor_set_uint8(v___x_808_, sizeof(void*)*10 + 176, v_kind_707_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10, v_side_706_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 8, v___x_754_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 16, v_L00_742_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 24, v_L01_743_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 32, v_L10_744_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 40, v_L11_745_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 48, v_G00_746_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 56, v_G01_747_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 64, v_G10_748_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 72, v_G11_749_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 80, v___y_760_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 88, v___y_762_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 96, v___y_761_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 104, v___y_763_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 112, v___x_774_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 120, v___x_775_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 128, v___x_776_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 136, v___x_777_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 144, v___x_778_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 152, v___x_779_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 160, v_ks_770_);
lean_ctor_set_uint64(v___x_808_, sizeof(void*)*10 + 168, v_k_771_);
lean_ctor_set_uint8(v___x_808_, sizeof(void*)*10 + 177, v___x_807_);
return v___x_808_;
}
}
}
}
}
}
}
}
}
}
}
}
}
}
v___jp_809_:
{
uint8_t v___x_813_; 
v___x_813_ = lean_int64_dec_le(v_G10_748_, v_G11_749_);
if (v___x_813_ == 0)
{
v___y_760_ = v___y_810_;
v___y_761_ = v___y_812_;
v___y_762_ = v___y_811_;
v___y_763_ = v_G10_748_;
goto v___jp_759_;
}
else
{
v___y_760_ = v___y_810_;
v___y_761_ = v___y_812_;
v___y_762_ = v___y_811_;
v___y_763_ = v_G11_749_;
goto v___jp_759_;
}
}
v___jp_814_:
{
uint8_t v___x_817_; 
v___x_817_ = lean_int64_dec_le(v_G00_746_, v_G01_747_);
if (v___x_817_ == 0)
{
v___y_810_ = v___y_815_;
v___y_811_ = v___y_816_;
v___y_812_ = v_G00_746_;
goto v___jp_809_;
}
else
{
v___y_810_ = v___y_815_;
v___y_811_ = v___y_816_;
v___y_812_ = v_G01_747_;
goto v___jp_809_;
}
}
v___jp_818_:
{
uint8_t v___x_820_; 
v___x_820_ = lean_int64_dec_le(v_L10_744_, v_L11_745_);
if (v___x_820_ == 0)
{
v___y_815_ = v___y_819_;
v___y_816_ = v_L11_745_;
goto v___jp_814_;
}
else
{
v___y_815_ = v___y_819_;
v___y_816_ = v_L10_744_;
goto v___jp_814_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_famW___boxed(lean_object* v_h_822_, lean_object* v_t_823_, lean_object* v_t0_824_, lean_object* v_t1_825_, lean_object* v_s0_826_, lean_object* v_s1_827_, lean_object* v_W_828_, lean_object* v_ticks_829_, lean_object* v_A_830_, lean_object* v_v0_831_, lean_object* v_v1_832_, lean_object* v_D_833_, lean_object* v_y0_834_, lean_object* v_y1_835_, lean_object* v_side_836_){
_start:
{
uint64_t v_side_boxed_837_; lean_object* v_res_838_; 
v_side_boxed_837_ = lean_unbox_uint64(v_side_836_);
lean_dec_ref(v_side_836_);
v_res_838_ = lp_SqPack_SqPack_O1_Tangent_famW(v_h_822_, v_t_823_, v_t0_824_, v_t1_825_, v_s0_826_, v_s1_827_, v_W_828_, v_ticks_829_, v_A_830_, v_v0_831_, v_v1_832_, v_D_833_, v_y0_834_, v_y1_835_, v_side_boxed_837_);
lean_dec(v_y1_835_);
lean_dec(v_y0_834_);
lean_dec_ref(v_D_833_);
lean_dec(v_v1_832_);
lean_dec(v_v0_831_);
lean_dec(v_ticks_829_);
lean_dec_ref(v_W_828_);
lean_dec(v_s1_827_);
lean_dec(v_s0_826_);
lean_dec_ref(v_t_823_);
lean_dec(v_h_822_);
return v_res_838_;
}
}
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_TurnW_steep(lean_object* v_t_839_, uint64_t v_d_840_){
_start:
{
uint64_t v___x_841_; uint8_t v___x_842_; 
v___x_841_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_842_ = lean_int64_dec_le(v_d_840_, v___x_841_);
if (v___x_842_ == 0)
{
uint64_t v_up_843_; uint64_t v_s_844_; uint64_t v___x_845_; uint64_t v___x_846_; 
v_up_843_ = lean_ctor_get_uint64(v_t_839_, 32);
v_s_844_ = lean_ctor_get_uint64(v_t_839_, 40);
v___x_845_ = lean_int64_mul(v_d_840_, v_up_843_);
v___x_846_ = lean_int64_shift_right(v___x_845_, v_s_844_);
return v___x_846_;
}
else
{
uint64_t v_dn_847_; uint64_t v_s_848_; uint64_t v___x_849_; uint64_t v___x_850_; 
v_dn_847_ = lean_ctor_get_uint64(v_t_839_, 24);
v_s_848_ = lean_ctor_get_uint64(v_t_839_, 40);
v___x_849_ = lean_int64_mul(v_d_840_, v_dn_847_);
v___x_850_ = lean_int64_shift_right(v___x_849_, v_s_848_);
return v___x_850_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_TurnW_steep___boxed(lean_object* v_t_851_, lean_object* v_d_852_){
_start:
{
uint64_t v_d_boxed_853_; uint64_t v_res_854_; lean_object* v_r_855_; 
v_d_boxed_853_ = lean_unbox_uint64(v_d_852_);
lean_dec_ref(v_d_852_);
v_res_854_ = lp_SqPack_SqPack_O1_Tangent_TurnW_steep(v_t_851_, v_d_boxed_853_);
lean_dec_ref(v_t_851_);
v_r_855_ = lean_box_uint64(v_res_854_);
return v_r_855_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0(void){
_start:
{
lean_object* v___x_856_; uint64_t v___x_857_; 
v___x_856_ = lean_unsigned_to_nat(28u);
v___x_857_ = lean_int64_of_nat(v___x_856_);
return v___x_857_;
}
}
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_shiftW(uint8_t v_kind_858_, lean_object* v_t_859_, lean_object* v_e_860_, uint64_t v_s_861_, uint64_t v_n_862_, uint64_t v_A1_863_, uint64_t v_F0_864_, uint64_t v_B0_865_, uint64_t v_Q1_866_){
_start:
{
switch(v_kind_858_)
{
case 0:
{
uint64_t v_K0_867_; uint64_t v_K1_868_; uint64_t v_Kd_869_; uint64_t v_m_870_; uint64_t v_S_871_; uint64_t v_dn_872_; uint64_t v_up_873_; uint64_t v_s_874_; uint64_t v___x_875_; uint64_t v___x_876_; uint64_t v___x_877_; uint64_t v___x_878_; uint64_t v___x_879_; uint64_t v___x_880_; uint64_t v___x_881_; uint64_t v___x_882_; uint64_t v___y_884_; uint64_t v___x_889_; uint64_t v___x_890_; uint64_t v___x_891_; uint8_t v___x_892_; 
v_K0_867_ = lean_ctor_get_uint64(v_e_860_, 0);
v_K1_868_ = lean_ctor_get_uint64(v_e_860_, 8);
v_Kd_869_ = lean_ctor_get_uint64(v_e_860_, 16);
v_m_870_ = lean_ctor_get_uint64(v_t_859_, 0);
v_S_871_ = lean_ctor_get_uint64(v_t_859_, 16);
v_dn_872_ = lean_ctor_get_uint64(v_t_859_, 24);
v_up_873_ = lean_ctor_get_uint64(v_t_859_, 32);
v_s_874_ = lean_ctor_get_uint64(v_t_859_, 40);
v___x_875_ = lean_int64_mul(v_s_861_, v_F0_864_);
v___x_876_ = lean_int64_add(v_K0_867_, v___x_875_);
v___x_877_ = lean_int64_mul(v_s_861_, v_A1_863_);
v___x_878_ = lean_int64_add(v___x_877_, v_K1_868_);
v___x_879_ = lean_int64_mul(v___x_878_, v_m_870_);
v___x_880_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_881_ = lean_int64_shift_right(v___x_879_, v___x_880_);
v___x_882_ = lean_int64_add(v___x_876_, v___x_881_);
v___x_889_ = lean_int64_mul(v_s_861_, v_B0_865_);
v___x_890_ = lean_int64_sub(v_Kd_869_, v___x_889_);
v___x_891_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_892_ = lean_int64_dec_le(v___x_890_, v___x_891_);
if (v___x_892_ == 0)
{
uint64_t v___x_893_; uint64_t v___x_894_; 
v___x_893_ = lean_int64_mul(v___x_890_, v_up_873_);
v___x_894_ = lean_int64_shift_right(v___x_893_, v_s_874_);
v___y_884_ = v___x_894_;
goto v___jp_883_;
}
else
{
uint64_t v___x_895_; uint64_t v___x_896_; 
v___x_895_ = lean_int64_mul(v___x_890_, v_dn_872_);
v___x_896_ = lean_int64_shift_right(v___x_895_, v_s_874_);
v___y_884_ = v___x_896_;
goto v___jp_883_;
}
v___jp_883_:
{
uint64_t v___x_885_; uint64_t v___x_886_; uint64_t v___x_887_; uint8_t v___x_888_; 
v___x_885_ = lean_int64_add(v_S_871_, v___y_884_);
v___x_886_ = lean_int64_mul(v_s_861_, v_Q1_866_);
v___x_887_ = lean_int64_sub(v___x_885_, v___x_886_);
v___x_888_ = lean_int64_dec_le(v___x_882_, v___x_887_);
if (v___x_888_ == 0)
{
return v___x_887_;
}
else
{
return v___x_882_;
}
}
}
case 1:
{
uint64_t v_K0_897_; uint64_t v_K1_898_; uint64_t v_N0_899_; uint64_t v_star_900_; uint8_t v___x_901_; 
v_K0_897_ = lean_ctor_get_uint64(v_e_860_, 0);
v_K1_898_ = lean_ctor_get_uint64(v_e_860_, 8);
v_N0_899_ = lean_ctor_get_uint64(v_e_860_, 24);
v_star_900_ = lean_ctor_get_uint64(v_e_860_, 32);
v___x_901_ = lean_int64_dec_eq(v_n_862_, v_star_900_);
if (v___x_901_ == 0)
{
uint64_t v_m_902_; uint64_t v___x_903_; uint64_t v___x_904_; uint64_t v___x_905_; uint64_t v___x_906_; uint64_t v___x_907_; uint64_t v___x_908_; uint64_t v___x_909_; uint64_t v___x_910_; 
v_m_902_ = lean_ctor_get_uint64(v_t_859_, 0);
v___x_903_ = lean_int64_mul(v_s_861_, v_F0_864_);
v___x_904_ = lean_int64_add(v_K0_897_, v___x_903_);
v___x_905_ = lean_int64_mul(v_s_861_, v_A1_863_);
v___x_906_ = lean_int64_add(v___x_905_, v_K1_898_);
v___x_907_ = lean_int64_mul(v___x_906_, v_m_902_);
v___x_908_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_909_ = lean_int64_shift_right(v___x_907_, v___x_908_);
v___x_910_ = lean_int64_add(v___x_904_, v___x_909_);
return v___x_910_;
}
else
{
uint64_t v_m_911_; uint64_t v___x_912_; uint64_t v___x_913_; uint64_t v___x_914_; uint64_t v___x_915_; uint64_t v___x_916_; uint64_t v___x_917_; uint64_t v___x_918_; uint64_t v___x_919_; uint64_t v___x_920_; uint64_t v___x_921_; uint8_t v___x_922_; 
v_m_911_ = lean_ctor_get_uint64(v_t_859_, 0);
v___x_912_ = lean_int64_mul(v_s_861_, v_F0_864_);
v___x_913_ = lean_int64_add(v_K0_897_, v___x_912_);
v___x_914_ = lean_int64_mul(v_s_861_, v_A1_863_);
v___x_915_ = lean_int64_add(v___x_914_, v_K1_898_);
v___x_916_ = lean_int64_mul(v___x_915_, v_m_911_);
v___x_917_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_918_ = lean_int64_shift_right(v___x_916_, v___x_917_);
v___x_919_ = lean_int64_add(v___x_913_, v___x_918_);
v___x_920_ = lean_int64_mul(v_s_861_, v_Q1_866_);
v___x_921_ = lean_int64_sub(v_N0_899_, v___x_920_);
v___x_922_ = lean_int64_dec_le(v___x_919_, v___x_921_);
if (v___x_922_ == 0)
{
return v___x_921_;
}
else
{
return v___x_919_;
}
}
}
default: 
{
uint64_t v_K0_923_; uint64_t v_K1_924_; uint64_t v_m_925_; uint64_t v___x_926_; uint64_t v___x_927_; uint64_t v___x_928_; uint64_t v___x_929_; uint64_t v___x_930_; uint64_t v___x_931_; uint64_t v___x_932_; uint64_t v___x_933_; 
v_K0_923_ = lean_ctor_get_uint64(v_e_860_, 0);
v_K1_924_ = lean_ctor_get_uint64(v_e_860_, 8);
v_m_925_ = lean_ctor_get_uint64(v_t_859_, 0);
v___x_926_ = lean_int64_mul(v_s_861_, v_F0_864_);
v___x_927_ = lean_int64_add(v_K0_923_, v___x_926_);
v___x_928_ = lean_int64_mul(v_s_861_, v_A1_863_);
v___x_929_ = lean_int64_add(v___x_928_, v_K1_924_);
v___x_930_ = lean_int64_mul(v___x_929_, v_m_925_);
v___x_931_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_932_ = lean_int64_shift_right(v___x_930_, v___x_931_);
v___x_933_ = lean_int64_add(v___x_927_, v___x_932_);
return v___x_933_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shiftW___boxed(lean_object* v_kind_934_, lean_object* v_t_935_, lean_object* v_e_936_, lean_object* v_s_937_, lean_object* v_n_938_, lean_object* v_A1_939_, lean_object* v_F0_940_, lean_object* v_B0_941_, lean_object* v_Q1_942_){
_start:
{
uint8_t v_kind_boxed_943_; uint64_t v_s_boxed_944_; uint64_t v_n_boxed_945_; uint64_t v_A1_boxed_946_; uint64_t v_F0_boxed_947_; uint64_t v_B0_boxed_948_; uint64_t v_Q1_boxed_949_; uint64_t v_res_950_; lean_object* v_r_951_; 
v_kind_boxed_943_ = lean_unbox(v_kind_934_);
v_s_boxed_944_ = lean_unbox_uint64(v_s_937_);
lean_dec_ref(v_s_937_);
v_n_boxed_945_ = lean_unbox_uint64(v_n_938_);
lean_dec_ref(v_n_938_);
v_A1_boxed_946_ = lean_unbox_uint64(v_A1_939_);
lean_dec_ref(v_A1_939_);
v_F0_boxed_947_ = lean_unbox_uint64(v_F0_940_);
lean_dec_ref(v_F0_940_);
v_B0_boxed_948_ = lean_unbox_uint64(v_B0_941_);
lean_dec_ref(v_B0_941_);
v_Q1_boxed_949_ = lean_unbox_uint64(v_Q1_942_);
lean_dec_ref(v_Q1_942_);
v_res_950_ = lp_SqPack_SqPack_O1_Tangent_shiftW(v_kind_boxed_943_, v_t_935_, v_e_936_, v_s_boxed_944_, v_n_boxed_945_, v_A1_boxed_946_, v_F0_boxed_947_, v_B0_boxed_948_, v_Q1_boxed_949_);
lean_dec_ref(v_e_936_);
lean_dec_ref(v_t_935_);
v_r_951_ = lean_box_uint64(v_res_950_);
return v_r_951_;
}
}
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_reachW(uint8_t v_kind_952_, lean_object* v_t_953_, lean_object* v_e_954_, uint64_t v_ks_955_, uint64_t v_k_956_, uint64_t v_s_957_, lean_object* v_r_958_){
_start:
{
uint64_t v___y_960_; uint64_t v___y_961_; uint64_t v___y_964_; uint64_t v___y_965_; uint64_t v___y_966_; uint64_t v___y_969_; uint64_t v___y_970_; uint64_t v___y_971_; uint64_t v___y_972_; uint64_t v___y_973_; uint64_t v___y_974_; uint64_t v___y_975_; uint64_t v___y_976_; uint64_t v___y_987_; uint64_t v___y_988_; uint64_t v___y_989_; uint64_t v___y_990_; uint8_t v___y_991_; uint64_t v___y_992_; uint64_t v___y_993_; uint64_t v___y_994_; uint64_t v___y_995_; uint64_t v___y_996_; uint64_t v___y_1007_; uint64_t v___y_1008_; uint64_t v___y_1009_; uint64_t v___y_1010_; uint8_t v___y_1011_; uint64_t v___y_1012_; uint64_t v___y_1013_; uint64_t v___y_1014_; uint64_t v___y_1015_; uint64_t v___y_1016_; uint64_t v___y_1017_; uint64_t v___y_1020_; uint64_t v___y_1021_; uint64_t v___y_1022_; uint64_t v___y_1023_; uint8_t v___y_1024_; uint64_t v___y_1025_; uint64_t v___y_1026_; uint64_t v___y_1027_; uint64_t v___y_1028_; uint64_t v___y_1029_; uint64_t v___y_1030_; uint64_t v___y_1031_; uint64_t v_n_1033_; uint64_t v_A1_1034_; uint64_t v_F0_1035_; uint64_t v_B0_1036_; uint64_t v_Q1_1037_; uint64_t v_Ex_1038_; uint64_t v_Ey_1039_; uint64_t v_Gx_1040_; uint64_t v_Gy_1041_; uint64_t v_Jx_1042_; uint64_t v_Jy_1043_; uint8_t v_bent_1044_; uint64_t v___y_1046_; 
v_n_1033_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1);
v_A1_1034_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 8);
v_F0_1035_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 16);
v_B0_1036_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 24);
v_Q1_1037_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 32);
v_Ex_1038_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 40);
v_Ey_1039_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 48);
v_Gx_1040_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 56);
v_Gy_1041_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 64);
v_Jx_1042_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 72);
v_Jy_1043_ = lean_ctor_get_uint64(v_r_958_, sizeof(void*)*1 + 80);
v_bent_1044_ = lean_ctor_get_uint8(v_r_958_, sizeof(void*)*1 + 88);
switch(v_kind_952_)
{
case 0:
{
uint64_t v_K0_1060_; uint64_t v_K1_1061_; uint64_t v_Kd_1062_; uint64_t v_m_1063_; uint64_t v_S_1064_; uint64_t v_dn_1065_; uint64_t v_up_1066_; uint64_t v_s_1067_; uint64_t v___x_1068_; uint64_t v___x_1069_; uint64_t v___x_1070_; uint64_t v___x_1071_; uint64_t v___x_1072_; uint64_t v___x_1073_; uint64_t v___x_1074_; uint64_t v___x_1075_; uint64_t v___y_1077_; uint64_t v___x_1082_; uint64_t v___x_1083_; uint64_t v___x_1084_; uint8_t v___x_1085_; 
v_K0_1060_ = lean_ctor_get_uint64(v_e_954_, 0);
v_K1_1061_ = lean_ctor_get_uint64(v_e_954_, 8);
v_Kd_1062_ = lean_ctor_get_uint64(v_e_954_, 16);
v_m_1063_ = lean_ctor_get_uint64(v_t_953_, 0);
v_S_1064_ = lean_ctor_get_uint64(v_t_953_, 16);
v_dn_1065_ = lean_ctor_get_uint64(v_t_953_, 24);
v_up_1066_ = lean_ctor_get_uint64(v_t_953_, 32);
v_s_1067_ = lean_ctor_get_uint64(v_t_953_, 40);
v___x_1068_ = lean_int64_mul(v_s_957_, v_F0_1035_);
v___x_1069_ = lean_int64_add(v_K0_1060_, v___x_1068_);
v___x_1070_ = lean_int64_mul(v_s_957_, v_A1_1034_);
v___x_1071_ = lean_int64_add(v___x_1070_, v_K1_1061_);
v___x_1072_ = lean_int64_mul(v___x_1071_, v_m_1063_);
v___x_1073_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1074_ = lean_int64_shift_right(v___x_1072_, v___x_1073_);
v___x_1075_ = lean_int64_add(v___x_1069_, v___x_1074_);
v___x_1082_ = lean_int64_mul(v_s_957_, v_B0_1036_);
v___x_1083_ = lean_int64_sub(v_Kd_1062_, v___x_1082_);
v___x_1084_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_1085_ = lean_int64_dec_le(v___x_1083_, v___x_1084_);
if (v___x_1085_ == 0)
{
uint64_t v___x_1086_; uint64_t v___x_1087_; 
v___x_1086_ = lean_int64_mul(v___x_1083_, v_up_1066_);
v___x_1087_ = lean_int64_shift_right(v___x_1086_, v_s_1067_);
v___y_1077_ = v___x_1087_;
goto v___jp_1076_;
}
else
{
uint64_t v___x_1088_; uint64_t v___x_1089_; 
v___x_1088_ = lean_int64_mul(v___x_1083_, v_dn_1065_);
v___x_1089_ = lean_int64_shift_right(v___x_1088_, v_s_1067_);
v___y_1077_ = v___x_1089_;
goto v___jp_1076_;
}
v___jp_1076_:
{
uint64_t v___x_1078_; uint64_t v___x_1079_; uint64_t v___x_1080_; uint8_t v___x_1081_; 
v___x_1078_ = lean_int64_add(v_S_1064_, v___y_1077_);
v___x_1079_ = lean_int64_mul(v_s_957_, v_Q1_1037_);
v___x_1080_ = lean_int64_sub(v___x_1078_, v___x_1079_);
v___x_1081_ = lean_int64_dec_le(v___x_1075_, v___x_1080_);
if (v___x_1081_ == 0)
{
v___y_1046_ = v___x_1080_;
goto v___jp_1045_;
}
else
{
v___y_1046_ = v___x_1075_;
goto v___jp_1045_;
}
}
}
case 1:
{
uint64_t v_K0_1090_; uint64_t v_K1_1091_; uint64_t v_N0_1092_; uint64_t v_star_1093_; uint8_t v___x_1094_; 
v_K0_1090_ = lean_ctor_get_uint64(v_e_954_, 0);
v_K1_1091_ = lean_ctor_get_uint64(v_e_954_, 8);
v_N0_1092_ = lean_ctor_get_uint64(v_e_954_, 24);
v_star_1093_ = lean_ctor_get_uint64(v_e_954_, 32);
v___x_1094_ = lean_int64_dec_eq(v_n_1033_, v_star_1093_);
if (v___x_1094_ == 0)
{
uint64_t v_m_1095_; uint64_t v___x_1096_; uint64_t v___x_1097_; uint64_t v___x_1098_; uint64_t v___x_1099_; uint64_t v___x_1100_; uint64_t v___x_1101_; uint64_t v___x_1102_; uint64_t v___x_1103_; 
v_m_1095_ = lean_ctor_get_uint64(v_t_953_, 0);
v___x_1096_ = lean_int64_mul(v_s_957_, v_F0_1035_);
v___x_1097_ = lean_int64_add(v_K0_1090_, v___x_1096_);
v___x_1098_ = lean_int64_mul(v_s_957_, v_A1_1034_);
v___x_1099_ = lean_int64_add(v___x_1098_, v_K1_1091_);
v___x_1100_ = lean_int64_mul(v___x_1099_, v_m_1095_);
v___x_1101_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1102_ = lean_int64_shift_right(v___x_1100_, v___x_1101_);
v___x_1103_ = lean_int64_add(v___x_1097_, v___x_1102_);
v___y_1046_ = v___x_1103_;
goto v___jp_1045_;
}
else
{
uint64_t v_m_1104_; uint64_t v___x_1105_; uint64_t v___x_1106_; uint64_t v___x_1107_; uint64_t v___x_1108_; uint64_t v___x_1109_; uint64_t v___x_1110_; uint64_t v___x_1111_; uint64_t v___x_1112_; uint64_t v___x_1113_; uint64_t v___x_1114_; uint8_t v___x_1115_; 
v_m_1104_ = lean_ctor_get_uint64(v_t_953_, 0);
v___x_1105_ = lean_int64_mul(v_s_957_, v_F0_1035_);
v___x_1106_ = lean_int64_add(v_K0_1090_, v___x_1105_);
v___x_1107_ = lean_int64_mul(v_s_957_, v_A1_1034_);
v___x_1108_ = lean_int64_add(v___x_1107_, v_K1_1091_);
v___x_1109_ = lean_int64_mul(v___x_1108_, v_m_1104_);
v___x_1110_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1111_ = lean_int64_shift_right(v___x_1109_, v___x_1110_);
v___x_1112_ = lean_int64_add(v___x_1106_, v___x_1111_);
v___x_1113_ = lean_int64_mul(v_s_957_, v_Q1_1037_);
v___x_1114_ = lean_int64_sub(v_N0_1092_, v___x_1113_);
v___x_1115_ = lean_int64_dec_le(v___x_1112_, v___x_1114_);
if (v___x_1115_ == 0)
{
v___y_1046_ = v___x_1114_;
goto v___jp_1045_;
}
else
{
v___y_1046_ = v___x_1112_;
goto v___jp_1045_;
}
}
}
default: 
{
uint64_t v_K0_1116_; uint64_t v_K1_1117_; uint64_t v_m_1118_; uint64_t v___x_1119_; uint64_t v___x_1120_; uint64_t v___x_1121_; uint64_t v___x_1122_; uint64_t v___x_1123_; uint64_t v___x_1124_; uint64_t v___x_1125_; uint64_t v___x_1126_; 
v_K0_1116_ = lean_ctor_get_uint64(v_e_954_, 0);
v_K1_1117_ = lean_ctor_get_uint64(v_e_954_, 8);
v_m_1118_ = lean_ctor_get_uint64(v_t_953_, 0);
v___x_1119_ = lean_int64_mul(v_s_957_, v_F0_1035_);
v___x_1120_ = lean_int64_add(v_K0_1116_, v___x_1119_);
v___x_1121_ = lean_int64_mul(v_s_957_, v_A1_1034_);
v___x_1122_ = lean_int64_add(v___x_1121_, v_K1_1117_);
v___x_1123_ = lean_int64_mul(v___x_1122_, v_m_1118_);
v___x_1124_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1125_ = lean_int64_shift_right(v___x_1123_, v___x_1124_);
v___x_1126_ = lean_int64_add(v___x_1120_, v___x_1125_);
v___y_1046_ = v___x_1126_;
goto v___jp_1045_;
}
}
v___jp_959_:
{
uint8_t v___x_962_; 
v___x_962_ = lean_int64_dec_le(v___y_960_, v___y_961_);
if (v___x_962_ == 0)
{
return v___y_961_;
}
else
{
return v___y_960_;
}
}
v___jp_963_:
{
uint8_t v___x_967_; 
v___x_967_ = lean_int64_dec_le(v___y_965_, v___y_966_);
if (v___x_967_ == 0)
{
v___y_960_ = v___y_964_;
v___y_961_ = v___y_966_;
goto v___jp_959_;
}
else
{
v___y_960_ = v___y_964_;
v___y_961_ = v___y_965_;
goto v___jp_959_;
}
}
v___jp_968_:
{
uint64_t v___x_977_; uint64_t v___x_978_; uint64_t v___x_979_; uint64_t v___x_980_; uint64_t v___x_981_; uint64_t v___x_982_; uint64_t v___x_983_; uint64_t v___x_984_; uint8_t v___x_985_; 
v___x_977_ = lean_int64_mul(v_k_956_, v___y_974_);
v___x_978_ = lean_int64_add(v___y_969_, v___x_977_);
v___x_979_ = lean_int64_mul(v_s_957_, v___y_975_);
v___x_980_ = lean_int64_add(v___x_978_, v___x_979_);
v___x_981_ = lean_int64_mul(v_k_956_, v___y_971_);
v___x_982_ = lean_int64_sub(v___y_972_, v___x_981_);
v___x_983_ = lean_int64_mul(v_s_957_, v___y_973_);
v___x_984_ = lean_int64_sub(v___x_982_, v___x_983_);
v___x_985_ = lean_int64_dec_le(v___x_980_, v___x_984_);
if (v___x_985_ == 0)
{
v___y_964_ = v___y_970_;
v___y_965_ = v___y_976_;
v___y_966_ = v___x_984_;
goto v___jp_963_;
}
else
{
v___y_964_ = v___y_970_;
v___y_965_ = v___y_976_;
v___y_966_ = v___x_980_;
goto v___jp_963_;
}
}
v___jp_986_:
{
if (v___y_991_ == 0)
{
return v___y_996_;
}
else
{
uint64_t v___x_997_; uint64_t v___x_998_; uint64_t v___x_999_; uint64_t v___x_1000_; uint64_t v___x_1001_; uint64_t v___x_1002_; uint64_t v___x_1003_; uint64_t v___x_1004_; uint8_t v___x_1005_; 
v___x_997_ = lean_int64_add(v___y_990_, v___y_993_);
v___x_998_ = lean_int64_mul(v_s_957_, v___y_988_);
v___x_999_ = lean_int64_add(v___x_997_, v___x_998_);
v___x_1000_ = lean_int64_shift_right(v___x_999_, v_ks_955_);
v___x_1001_ = lean_int64_sub(v___y_987_, v___y_989_);
v___x_1002_ = lean_int64_mul(v_s_957_, v___y_995_);
v___x_1003_ = lean_int64_sub(v___x_1001_, v___x_1002_);
v___x_1004_ = lean_int64_shift_right(v___x_1003_, v_ks_955_);
v___x_1005_ = lean_int64_dec_le(v___x_1000_, v___x_1004_);
if (v___x_1005_ == 0)
{
v___y_969_ = v___y_987_;
v___y_970_ = v___y_996_;
v___y_971_ = v___y_989_;
v___y_972_ = v___y_990_;
v___y_973_ = v___y_992_;
v___y_974_ = v___y_993_;
v___y_975_ = v___y_994_;
v___y_976_ = v___x_1004_;
goto v___jp_968_;
}
else
{
v___y_969_ = v___y_987_;
v___y_970_ = v___y_996_;
v___y_971_ = v___y_989_;
v___y_972_ = v___y_990_;
v___y_973_ = v___y_992_;
v___y_974_ = v___y_993_;
v___y_975_ = v___y_994_;
v___y_976_ = v___x_1000_;
goto v___jp_968_;
}
}
}
v___jp_1006_:
{
uint8_t v___x_1018_; 
v___x_1018_ = lean_int64_dec_le(v___y_1012_, v___y_1017_);
if (v___x_1018_ == 0)
{
v___y_987_ = v___y_1007_;
v___y_988_ = v___y_1008_;
v___y_989_ = v___y_1009_;
v___y_990_ = v___y_1010_;
v___y_991_ = v___y_1011_;
v___y_992_ = v___y_1013_;
v___y_993_ = v___y_1014_;
v___y_994_ = v___y_1015_;
v___y_995_ = v___y_1016_;
v___y_996_ = v___y_1017_;
goto v___jp_986_;
}
else
{
v___y_987_ = v___y_1007_;
v___y_988_ = v___y_1008_;
v___y_989_ = v___y_1009_;
v___y_990_ = v___y_1010_;
v___y_991_ = v___y_1011_;
v___y_992_ = v___y_1013_;
v___y_993_ = v___y_1014_;
v___y_994_ = v___y_1015_;
v___y_995_ = v___y_1016_;
v___y_996_ = v___y_1012_;
goto v___jp_986_;
}
}
v___jp_1019_:
{
uint8_t v___x_1032_; 
v___x_1032_ = lean_int64_dec_le(v___y_1026_, v___y_1031_);
if (v___x_1032_ == 0)
{
v___y_1007_ = v___y_1020_;
v___y_1008_ = v___y_1021_;
v___y_1009_ = v___y_1022_;
v___y_1010_ = v___y_1023_;
v___y_1011_ = v___y_1024_;
v___y_1012_ = v___y_1025_;
v___y_1013_ = v___y_1027_;
v___y_1014_ = v___y_1028_;
v___y_1015_ = v___y_1029_;
v___y_1016_ = v___y_1030_;
v___y_1017_ = v___y_1031_;
goto v___jp_1006_;
}
else
{
v___y_1007_ = v___y_1020_;
v___y_1008_ = v___y_1021_;
v___y_1009_ = v___y_1022_;
v___y_1010_ = v___y_1023_;
v___y_1011_ = v___y_1024_;
v___y_1012_ = v___y_1025_;
v___y_1013_ = v___y_1027_;
v___y_1014_ = v___y_1028_;
v___y_1015_ = v___y_1029_;
v___y_1016_ = v___y_1030_;
v___y_1017_ = v___y_1026_;
goto v___jp_1006_;
}
}
v___jp_1045_:
{
uint64_t v_side_1047_; uint64_t v_diag_1048_; uint64_t v_out_1049_; uint64_t v_inn_1050_; uint64_t v_L0_1051_; uint64_t v_H0_1052_; uint64_t v___x_1053_; uint64_t v___x_1054_; uint64_t v___x_1055_; uint64_t v___x_1056_; uint64_t v___x_1057_; uint64_t v___x_1058_; uint8_t v___x_1059_; 
v_side_1047_ = lean_ctor_get_uint64(v_t_953_, 72);
v_diag_1048_ = lean_ctor_get_uint64(v_t_953_, 80);
v_out_1049_ = lean_ctor_get_uint64(v_t_953_, 88);
v_inn_1050_ = lean_ctor_get_uint64(v_t_953_, 96);
v_L0_1051_ = lean_ctor_get_uint64(v_e_954_, 40);
v_H0_1052_ = lean_ctor_get_uint64(v_e_954_, 48);
v___x_1053_ = lean_int64_add(v_diag_1048_, v_L0_1051_);
v___x_1054_ = lean_int64_mul(v_s_957_, v_Ex_1038_);
v___x_1055_ = lean_int64_add(v___x_1053_, v___x_1054_);
v___x_1056_ = lean_int64_sub(v_diag_1048_, v_H0_1052_);
v___x_1057_ = lean_int64_mul(v_s_957_, v_Ey_1039_);
v___x_1058_ = lean_int64_sub(v___x_1056_, v___x_1057_);
v___x_1059_ = lean_int64_dec_le(v___x_1055_, v___x_1058_);
if (v___x_1059_ == 0)
{
v___y_1020_ = v_inn_1050_;
v___y_1021_ = v_Gx_1040_;
v___y_1022_ = v_H0_1052_;
v___y_1023_ = v_out_1049_;
v___y_1024_ = v_bent_1044_;
v___y_1025_ = v___y_1046_;
v___y_1026_ = v_side_1047_;
v___y_1027_ = v_Jy_1043_;
v___y_1028_ = v_L0_1051_;
v___y_1029_ = v_Jx_1042_;
v___y_1030_ = v_Gy_1041_;
v___y_1031_ = v___x_1058_;
goto v___jp_1019_;
}
else
{
v___y_1020_ = v_inn_1050_;
v___y_1021_ = v_Gx_1040_;
v___y_1022_ = v_H0_1052_;
v___y_1023_ = v_out_1049_;
v___y_1024_ = v_bent_1044_;
v___y_1025_ = v___y_1046_;
v___y_1026_ = v_side_1047_;
v___y_1027_ = v_Jy_1043_;
v___y_1028_ = v_L0_1051_;
v___y_1029_ = v_Jx_1042_;
v___y_1030_ = v_Gy_1041_;
v___y_1031_ = v___x_1055_;
goto v___jp_1019_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_reachW___boxed(lean_object* v_kind_1127_, lean_object* v_t_1128_, lean_object* v_e_1129_, lean_object* v_ks_1130_, lean_object* v_k_1131_, lean_object* v_s_1132_, lean_object* v_r_1133_){
_start:
{
uint8_t v_kind_boxed_1134_; uint64_t v_ks_boxed_1135_; uint64_t v_k_boxed_1136_; uint64_t v_s_boxed_1137_; uint64_t v_res_1138_; lean_object* v_r_1139_; 
v_kind_boxed_1134_ = lean_unbox(v_kind_1127_);
v_ks_boxed_1135_ = lean_unbox_uint64(v_ks_1130_);
lean_dec_ref(v_ks_1130_);
v_k_boxed_1136_ = lean_unbox_uint64(v_k_1131_);
lean_dec_ref(v_k_1131_);
v_s_boxed_1137_ = lean_unbox_uint64(v_s_1132_);
lean_dec_ref(v_s_1132_);
v_res_1138_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_boxed_1134_, v_t_1128_, v_e_1129_, v_ks_boxed_1135_, v_k_boxed_1136_, v_s_boxed_1137_, v_r_1133_);
lean_dec_ref(v_r_1133_);
lean_dec_ref(v_e_1129_);
lean_dec_ref(v_t_1128_);
v_r_1139_ = lean_box_uint64(v_res_1138_);
return v_r_1139_;
}
}
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_reachL(uint8_t v_kind_1140_, lean_object* v_t_1141_, lean_object* v_e_1142_, uint64_t v_s_1143_, uint64_t v_n_1144_){
_start:
{
uint64_t v___x_1145_; uint64_t v___x_1146_; uint64_t v___x_1147_; 
v___x_1145_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__2, &lp_SqPack_SqPack_O1_Tangent_endW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__2);
v___x_1146_ = lean_int64_mul(v_n_1144_, v___x_1145_);
v___x_1147_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
switch(v_kind_1140_)
{
case 0:
{
uint64_t v_K0_1148_; uint64_t v_K1_1149_; uint64_t v_Kd_1150_; uint64_t v_m_1151_; uint64_t v_S_1152_; uint64_t v_dn_1153_; uint64_t v_up_1154_; uint64_t v_s_1155_; uint64_t v___x_1156_; uint64_t v___x_1157_; uint64_t v___x_1158_; uint64_t v___x_1159_; uint64_t v___x_1160_; uint64_t v___x_1161_; uint64_t v___x_1162_; uint64_t v___x_1163_; uint64_t v___y_1165_; uint64_t v___x_1169_; uint8_t v___x_1170_; 
v_K0_1148_ = lean_ctor_get_uint64(v_e_1142_, 0);
v_K1_1149_ = lean_ctor_get_uint64(v_e_1142_, 8);
v_Kd_1150_ = lean_ctor_get_uint64(v_e_1142_, 16);
v_m_1151_ = lean_ctor_get_uint64(v_t_1141_, 0);
v_S_1152_ = lean_ctor_get_uint64(v_t_1141_, 16);
v_dn_1153_ = lean_ctor_get_uint64(v_t_1141_, 24);
v_up_1154_ = lean_ctor_get_uint64(v_t_1141_, 32);
v_s_1155_ = lean_ctor_get_uint64(v_t_1141_, 40);
v___x_1156_ = lean_int64_mul(v_s_1143_, v___x_1147_);
v___x_1157_ = lean_int64_add(v_K0_1148_, v___x_1156_);
v___x_1158_ = lean_int64_mul(v_s_1143_, v___x_1146_);
v___x_1159_ = lean_int64_add(v___x_1158_, v_K1_1149_);
v___x_1160_ = lean_int64_mul(v___x_1159_, v_m_1151_);
v___x_1161_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1162_ = lean_int64_shift_right(v___x_1160_, v___x_1161_);
v___x_1163_ = lean_int64_add(v___x_1157_, v___x_1162_);
v___x_1169_ = lean_int64_sub(v_Kd_1150_, v___x_1158_);
v___x_1170_ = lean_int64_dec_le(v___x_1169_, v___x_1147_);
if (v___x_1170_ == 0)
{
uint64_t v___x_1171_; uint64_t v___x_1172_; 
v___x_1171_ = lean_int64_mul(v___x_1169_, v_up_1154_);
v___x_1172_ = lean_int64_shift_right(v___x_1171_, v_s_1155_);
v___y_1165_ = v___x_1172_;
goto v___jp_1164_;
}
else
{
uint64_t v___x_1173_; uint64_t v___x_1174_; 
v___x_1173_ = lean_int64_mul(v___x_1169_, v_dn_1153_);
v___x_1174_ = lean_int64_shift_right(v___x_1173_, v_s_1155_);
v___y_1165_ = v___x_1174_;
goto v___jp_1164_;
}
v___jp_1164_:
{
uint64_t v___x_1166_; uint64_t v___x_1167_; uint8_t v___x_1168_; 
v___x_1166_ = lean_int64_add(v_S_1152_, v___y_1165_);
v___x_1167_ = lean_int64_sub(v___x_1166_, v___x_1156_);
v___x_1168_ = lean_int64_dec_le(v___x_1163_, v___x_1167_);
if (v___x_1168_ == 0)
{
return v___x_1167_;
}
else
{
return v___x_1163_;
}
}
}
case 1:
{
uint64_t v_K0_1175_; uint64_t v_K1_1176_; uint64_t v_N0_1177_; uint64_t v_star_1178_; uint8_t v___x_1179_; 
v_K0_1175_ = lean_ctor_get_uint64(v_e_1142_, 0);
v_K1_1176_ = lean_ctor_get_uint64(v_e_1142_, 8);
v_N0_1177_ = lean_ctor_get_uint64(v_e_1142_, 24);
v_star_1178_ = lean_ctor_get_uint64(v_e_1142_, 32);
v___x_1179_ = lean_int64_dec_eq(v_n_1144_, v_star_1178_);
if (v___x_1179_ == 0)
{
uint64_t v_m_1180_; uint64_t v___x_1181_; uint64_t v___x_1182_; uint64_t v___x_1183_; uint64_t v___x_1184_; uint64_t v___x_1185_; uint64_t v___x_1186_; uint64_t v___x_1187_; uint64_t v___x_1188_; 
v_m_1180_ = lean_ctor_get_uint64(v_t_1141_, 0);
v___x_1181_ = lean_int64_mul(v_s_1143_, v___x_1147_);
v___x_1182_ = lean_int64_add(v_K0_1175_, v___x_1181_);
v___x_1183_ = lean_int64_mul(v_s_1143_, v___x_1146_);
v___x_1184_ = lean_int64_add(v___x_1183_, v_K1_1176_);
v___x_1185_ = lean_int64_mul(v___x_1184_, v_m_1180_);
v___x_1186_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1187_ = lean_int64_shift_right(v___x_1185_, v___x_1186_);
v___x_1188_ = lean_int64_add(v___x_1182_, v___x_1187_);
return v___x_1188_;
}
else
{
uint64_t v_m_1189_; uint64_t v___x_1190_; uint64_t v___x_1191_; uint64_t v___x_1192_; uint64_t v___x_1193_; uint64_t v___x_1194_; uint64_t v___x_1195_; uint64_t v___x_1196_; uint64_t v___x_1197_; uint64_t v___x_1198_; uint8_t v___x_1199_; 
v_m_1189_ = lean_ctor_get_uint64(v_t_1141_, 0);
v___x_1190_ = lean_int64_mul(v_s_1143_, v___x_1147_);
v___x_1191_ = lean_int64_add(v_K0_1175_, v___x_1190_);
v___x_1192_ = lean_int64_mul(v_s_1143_, v___x_1146_);
v___x_1193_ = lean_int64_add(v___x_1192_, v_K1_1176_);
v___x_1194_ = lean_int64_mul(v___x_1193_, v_m_1189_);
v___x_1195_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1196_ = lean_int64_shift_right(v___x_1194_, v___x_1195_);
v___x_1197_ = lean_int64_add(v___x_1191_, v___x_1196_);
v___x_1198_ = lean_int64_sub(v_N0_1177_, v___x_1190_);
v___x_1199_ = lean_int64_dec_le(v___x_1197_, v___x_1198_);
if (v___x_1199_ == 0)
{
return v___x_1198_;
}
else
{
return v___x_1197_;
}
}
}
default: 
{
uint64_t v_K0_1200_; uint64_t v_K1_1201_; uint64_t v_m_1202_; uint64_t v___x_1203_; uint64_t v___x_1204_; uint64_t v___x_1205_; uint64_t v___x_1206_; uint64_t v___x_1207_; uint64_t v___x_1208_; uint64_t v___x_1209_; uint64_t v___x_1210_; 
v_K0_1200_ = lean_ctor_get_uint64(v_e_1142_, 0);
v_K1_1201_ = lean_ctor_get_uint64(v_e_1142_, 8);
v_m_1202_ = lean_ctor_get_uint64(v_t_1141_, 0);
v___x_1203_ = lean_int64_mul(v_s_1143_, v___x_1147_);
v___x_1204_ = lean_int64_add(v_K0_1200_, v___x_1203_);
v___x_1205_ = lean_int64_mul(v_s_1143_, v___x_1146_);
v___x_1206_ = lean_int64_add(v___x_1205_, v_K1_1201_);
v___x_1207_ = lean_int64_mul(v___x_1206_, v_m_1202_);
v___x_1208_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1209_ = lean_int64_shift_right(v___x_1207_, v___x_1208_);
v___x_1210_ = lean_int64_add(v___x_1204_, v___x_1209_);
return v___x_1210_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_reachL___boxed(lean_object* v_kind_1211_, lean_object* v_t_1212_, lean_object* v_e_1213_, lean_object* v_s_1214_, lean_object* v_n_1215_){
_start:
{
uint8_t v_kind_boxed_1216_; uint64_t v_s_boxed_1217_; uint64_t v_n_boxed_1218_; uint64_t v_res_1219_; lean_object* v_r_1220_; 
v_kind_boxed_1216_ = lean_unbox(v_kind_1211_);
v_s_boxed_1217_ = lean_unbox_uint64(v_s_1214_);
lean_dec_ref(v_s_1214_);
v_n_boxed_1218_ = lean_unbox_uint64(v_n_1215_);
lean_dec_ref(v_n_1215_);
v_res_1219_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_boxed_1216_, v_t_1212_, v_e_1213_, v_s_boxed_1217_, v_n_boxed_1218_);
lean_dec_ref(v_e_1213_);
lean_dec_ref(v_t_1212_);
v_r_1220_ = lean_box_uint64(v_res_1219_);
return v_r_1220_;
}
}
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_clampW(uint64_t v_a_1221_, uint64_t v_b_1222_, uint64_t v_x_1223_){
_start:
{
uint8_t v___x_1224_; 
v___x_1224_ = lean_int64_dec_le(v_x_1223_, v_a_1221_);
if (v___x_1224_ == 0)
{
uint8_t v___x_1225_; 
v___x_1225_ = lean_int64_dec_le(v_b_1222_, v_x_1223_);
if (v___x_1225_ == 0)
{
return v_x_1223_;
}
else
{
return v_b_1222_;
}
}
else
{
return v_a_1221_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_clampW___boxed(lean_object* v_a_1226_, lean_object* v_b_1227_, lean_object* v_x_1228_){
_start:
{
uint64_t v_a_boxed_1229_; uint64_t v_b_boxed_1230_; uint64_t v_x_boxed_1231_; uint64_t v_res_1232_; lean_object* v_r_1233_; 
v_a_boxed_1229_ = lean_unbox_uint64(v_a_1226_);
lean_dec_ref(v_a_1226_);
v_b_boxed_1230_ = lean_unbox_uint64(v_b_1227_);
lean_dec_ref(v_b_1227_);
v_x_boxed_1231_ = lean_unbox_uint64(v_x_1228_);
lean_dec_ref(v_x_1228_);
v_res_1232_ = lp_SqPack_SqPack_O1_Tangent_clampW(v_a_boxed_1229_, v_b_boxed_1230_, v_x_boxed_1231_);
v_r_1233_ = lean_box_uint64(v_res_1232_);
return v_r_1233_;
}
}
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_readW(lean_object* v_s_1234_, lean_object* v_o_1235_, uint64_t v_x_1236_){
_start:
{
lean_object* v___x_1237_; lean_object* v___x_1238_; lean_object* v___x_1239_; uint8_t v___x_1240_; 
v___x_1237_ = lean_uint64_to_nat(v_x_1236_);
v___x_1238_ = lean_nat_add(v_o_1235_, v___x_1237_);
lean_dec(v___x_1237_);
v___x_1239_ = lean_array_get_size(v_s_1234_);
v___x_1240_ = lean_nat_dec_lt(v___x_1238_, v___x_1239_);
if (v___x_1240_ == 0)
{
uint64_t v___x_1241_; 
lean_dec(v___x_1238_);
v___x_1241_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
return v___x_1241_;
}
else
{
lean_object* v___x_1242_; uint64_t v___x_1243_; 
v___x_1242_ = lean_array_fget_borrowed(v_s_1234_, v___x_1238_);
lean_dec(v___x_1238_);
v___x_1243_ = lean_int64_of_nat(v___x_1242_);
return v___x_1243_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_readW___boxed(lean_object* v_s_1244_, lean_object* v_o_1245_, lean_object* v_x_1246_){
_start:
{
uint64_t v_x_boxed_1247_; uint64_t v_res_1248_; lean_object* v_r_1249_; 
v_x_boxed_1247_ = lean_unbox_uint64(v_x_1246_);
lean_dec_ref(v_x_1246_);
v_res_1248_ = lp_SqPack_SqPack_O1_Tangent_readW(v_s_1244_, v_o_1245_, v_x_boxed_1247_);
lean_dec(v_o_1245_);
lean_dec_ref(v_s_1244_);
v_r_1249_ = lean_box_uint64(v_res_1248_);
return v_r_1249_;
}
}
LEAN_EXPORT uint64_t lp_SqPack_SqPack_O1_Tangent_payW(lean_object* v_s0_1250_, lean_object* v_s1_1251_, lean_object* v_o_1252_, uint64_t v_a_1253_, uint64_t v_b_1254_, uint64_t v_a0_1255_, uint64_t v_b0_1256_, uint64_t v_c1_1257_, uint64_t v_up_1258_, uint64_t v_dn_1259_){
_start:
{
uint64_t v___y_1261_; uint64_t v___y_1262_; uint64_t v___y_1267_; uint64_t v___y_1268_; uint64_t v___y_1269_; uint64_t v___y_1270_; uint64_t v___y_1286_; uint64_t v___y_1287_; uint64_t v___y_1288_; uint64_t v___y_1298_; uint64_t v___y_1299_; uint64_t v___y_1300_; uint64_t v___y_1309_; uint64_t v___y_1310_; uint64_t v___x_1318_; uint64_t v___y_1320_; uint64_t v___x_1326_; uint8_t v___x_1327_; 
v___x_1318_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__4, &lp_SqPack_SqPack_O1_Tangent_endW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__4);
v___x_1326_ = lean_int64_shift_right(v_up_1258_, v___x_1318_);
v___x_1327_ = lean_int64_dec_le(v___x_1326_, v_a_1253_);
if (v___x_1327_ == 0)
{
uint8_t v___x_1328_; 
v___x_1328_ = lean_int64_dec_le(v_b_1254_, v___x_1326_);
if (v___x_1328_ == 0)
{
v___y_1320_ = v___x_1326_;
goto v___jp_1319_;
}
else
{
v___y_1320_ = v_b_1254_;
goto v___jp_1319_;
}
}
else
{
v___y_1320_ = v_a_1253_;
goto v___jp_1319_;
}
v___jp_1260_:
{
uint64_t v___x_1263_; uint64_t v___x_1264_; uint64_t v___x_1265_; 
v___x_1263_ = lean_int64_sub(v___y_1262_, v_a0_1255_);
v___x_1264_ = lean_int64_mul(v_dn_1259_, v___x_1263_);
v___x_1265_ = lean_int64_sub(v___y_1261_, v___x_1264_);
return v___x_1265_;
}
v___jp_1266_:
{
uint64_t v___x_1271_; uint64_t v___x_1272_; uint64_t v___x_1273_; uint64_t v___x_1274_; uint64_t v___x_1275_; uint64_t v___x_1276_; uint64_t v___x_1277_; lean_object* v___x_1278_; lean_object* v___x_1279_; lean_object* v___x_1280_; uint8_t v___x_1281_; 
v___x_1271_ = lean_int64_add(v___y_1267_, v___y_1270_);
v___x_1272_ = lean_int64_sub(v___x_1271_, v_c1_1257_);
v___x_1273_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__2, &lp_SqPack_SqPack_O1_Tangent_endW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__2);
v___x_1274_ = lean_int64_mul(v___x_1272_, v___x_1273_);
v___x_1275_ = lean_int64_sub(v_b0_1256_, v___y_1268_);
v___x_1276_ = lean_int64_mul(v_up_1258_, v___x_1275_);
v___x_1277_ = lean_int64_add(v___x_1274_, v___x_1276_);
v___x_1278_ = lean_uint64_to_nat(v___y_1269_);
v___x_1279_ = lean_nat_add(v_o_1252_, v___x_1278_);
lean_dec(v___x_1278_);
v___x_1280_ = lean_array_get_size(v_s0_1250_);
v___x_1281_ = lean_nat_dec_lt(v___x_1279_, v___x_1280_);
if (v___x_1281_ == 0)
{
uint64_t v___x_1282_; 
lean_dec(v___x_1279_);
v___x_1282_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___y_1261_ = v___x_1277_;
v___y_1262_ = v___x_1282_;
goto v___jp_1260_;
}
else
{
lean_object* v___x_1283_; uint64_t v___x_1284_; 
v___x_1283_ = lean_array_fget_borrowed(v_s0_1250_, v___x_1279_);
lean_dec(v___x_1279_);
v___x_1284_ = lean_int64_of_nat(v___x_1283_);
v___y_1261_ = v___x_1277_;
v___y_1262_ = v___x_1284_;
goto v___jp_1260_;
}
}
v___jp_1285_:
{
uint64_t v___x_1289_; lean_object* v___x_1290_; lean_object* v___x_1291_; lean_object* v___x_1292_; uint8_t v___x_1293_; 
v___x_1289_ = lean_int64_add(v___y_1288_, v___y_1286_);
v___x_1290_ = lean_uint64_to_nat(v___y_1287_);
v___x_1291_ = lean_nat_add(v_o_1252_, v___x_1290_);
lean_dec(v___x_1290_);
v___x_1292_ = lean_array_get_size(v_s1_1251_);
v___x_1293_ = lean_nat_dec_lt(v___x_1291_, v___x_1292_);
if (v___x_1293_ == 0)
{
uint64_t v___x_1294_; 
lean_dec(v___x_1291_);
v___x_1294_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___y_1267_ = v___x_1289_;
v___y_1268_ = v___y_1286_;
v___y_1269_ = v___y_1287_;
v___y_1270_ = v___x_1294_;
goto v___jp_1266_;
}
else
{
lean_object* v___x_1295_; uint64_t v___x_1296_; 
v___x_1295_ = lean_array_fget_borrowed(v_s1_1251_, v___x_1291_);
lean_dec(v___x_1291_);
v___x_1296_ = lean_int64_of_nat(v___x_1295_);
v___y_1267_ = v___x_1289_;
v___y_1268_ = v___y_1286_;
v___y_1269_ = v___y_1287_;
v___y_1270_ = v___x_1296_;
goto v___jp_1266_;
}
}
v___jp_1297_:
{
lean_object* v___x_1301_; lean_object* v___x_1302_; lean_object* v___x_1303_; uint8_t v___x_1304_; 
v___x_1301_ = lean_uint64_to_nat(v___y_1298_);
v___x_1302_ = lean_nat_add(v_o_1252_, v___x_1301_);
lean_dec(v___x_1301_);
v___x_1303_ = lean_array_get_size(v_s1_1251_);
v___x_1304_ = lean_nat_dec_lt(v___x_1302_, v___x_1303_);
if (v___x_1304_ == 0)
{
uint64_t v___x_1305_; 
lean_dec(v___x_1302_);
v___x_1305_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___y_1286_ = v___y_1300_;
v___y_1287_ = v___y_1299_;
v___y_1288_ = v___x_1305_;
goto v___jp_1285_;
}
else
{
lean_object* v___x_1306_; uint64_t v___x_1307_; 
v___x_1306_ = lean_array_fget_borrowed(v_s1_1251_, v___x_1302_);
lean_dec(v___x_1302_);
v___x_1307_ = lean_int64_of_nat(v___x_1306_);
v___y_1286_ = v___y_1300_;
v___y_1287_ = v___y_1299_;
v___y_1288_ = v___x_1307_;
goto v___jp_1285_;
}
}
v___jp_1308_:
{
lean_object* v___x_1311_; lean_object* v___x_1312_; lean_object* v___x_1313_; uint8_t v___x_1314_; 
v___x_1311_ = lean_uint64_to_nat(v___y_1309_);
v___x_1312_ = lean_nat_add(v_o_1252_, v___x_1311_);
lean_dec(v___x_1311_);
v___x_1313_ = lean_array_get_size(v_s0_1250_);
v___x_1314_ = lean_nat_dec_lt(v___x_1312_, v___x_1313_);
if (v___x_1314_ == 0)
{
uint64_t v___x_1315_; 
lean_dec(v___x_1312_);
v___x_1315_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___y_1298_ = v___y_1309_;
v___y_1299_ = v___y_1310_;
v___y_1300_ = v___x_1315_;
goto v___jp_1297_;
}
else
{
lean_object* v___x_1316_; uint64_t v___x_1317_; 
v___x_1316_ = lean_array_fget_borrowed(v_s0_1250_, v___x_1312_);
lean_dec(v___x_1312_);
v___x_1317_ = lean_int64_of_nat(v___x_1316_);
v___y_1298_ = v___y_1309_;
v___y_1299_ = v___y_1310_;
v___y_1300_ = v___x_1317_;
goto v___jp_1297_;
}
}
v___jp_1319_:
{
uint64_t v___x_1321_; uint64_t v___x_1322_; uint64_t v___x_1323_; uint8_t v___x_1324_; 
v___x_1321_ = lean_int64_neg(v_dn_1259_);
v___x_1322_ = lean_int64_shift_right(v___x_1321_, v___x_1318_);
v___x_1323_ = lean_int64_neg(v___x_1322_);
v___x_1324_ = lean_int64_dec_le(v___x_1323_, v_a_1253_);
if (v___x_1324_ == 0)
{
uint8_t v___x_1325_; 
v___x_1325_ = lean_int64_dec_le(v_b_1254_, v___x_1323_);
if (v___x_1325_ == 0)
{
v___y_1309_ = v___y_1320_;
v___y_1310_ = v___x_1323_;
goto v___jp_1308_;
}
else
{
v___y_1309_ = v___y_1320_;
v___y_1310_ = v_b_1254_;
goto v___jp_1308_;
}
}
else
{
v___y_1309_ = v___y_1320_;
v___y_1310_ = v_a_1253_;
goto v___jp_1308_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_payW___boxed(lean_object* v_s0_1329_, lean_object* v_s1_1330_, lean_object* v_o_1331_, lean_object* v_a_1332_, lean_object* v_b_1333_, lean_object* v_a0_1334_, lean_object* v_b0_1335_, lean_object* v_c1_1336_, lean_object* v_up_1337_, lean_object* v_dn_1338_){
_start:
{
uint64_t v_a_boxed_1339_; uint64_t v_b_boxed_1340_; uint64_t v_a0_boxed_1341_; uint64_t v_b0_boxed_1342_; uint64_t v_c1_boxed_1343_; uint64_t v_up_boxed_1344_; uint64_t v_dn_boxed_1345_; uint64_t v_res_1346_; lean_object* v_r_1347_; 
v_a_boxed_1339_ = lean_unbox_uint64(v_a_1332_);
lean_dec_ref(v_a_1332_);
v_b_boxed_1340_ = lean_unbox_uint64(v_b_1333_);
lean_dec_ref(v_b_1333_);
v_a0_boxed_1341_ = lean_unbox_uint64(v_a0_1334_);
lean_dec_ref(v_a0_1334_);
v_b0_boxed_1342_ = lean_unbox_uint64(v_b0_1335_);
lean_dec_ref(v_b0_1335_);
v_c1_boxed_1343_ = lean_unbox_uint64(v_c1_1336_);
lean_dec_ref(v_c1_1336_);
v_up_boxed_1344_ = lean_unbox_uint64(v_up_1337_);
lean_dec_ref(v_up_1337_);
v_dn_boxed_1345_ = lean_unbox_uint64(v_dn_1338_);
lean_dec_ref(v_dn_1338_);
v_res_1346_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1329_, v_s1_1330_, v_o_1331_, v_a_boxed_1339_, v_b_boxed_1340_, v_a0_boxed_1341_, v_b0_boxed_1342_, v_c1_boxed_1343_, v_up_boxed_1344_, v_dn_boxed_1345_);
lean_dec(v_o_1331_);
lean_dec_ref(v_s1_1330_);
lean_dec_ref(v_s0_1329_);
v_r_1347_ = lean_box_uint64(v_res_1346_);
return v_r_1347_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_Acc_add___closed__0(void){
_start:
{
lean_object* v___x_1348_; uint64_t v___x_1349_; 
v___x_1348_ = lean_unsigned_to_nat(2u);
v___x_1349_ = lean_int64_of_nat(v___x_1348_);
return v___x_1349_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Acc_add(lean_object* v_c_1350_, lean_object* v_F_1351_, lean_object* v_s0_1352_, lean_object* v_s1_1353_, lean_object* v_o_1354_, uint64_t v_u00_1355_, uint64_t v_u01_1356_, uint64_t v_u10_1357_, uint64_t v_u11_1358_, uint64_t v_d00_1359_, uint64_t v_d01_1360_, uint64_t v_d10_1361_, uint64_t v_d11_1362_){
_start:
{
uint64_t v___y_1364_; uint64_t v___y_1365_; lean_object* v___y_1366_; uint64_t v___y_1367_; uint64_t v___y_1368_; uint64_t v___y_1369_; uint64_t v___y_1370_; lean_object* v___y_1371_; uint64_t v___y_1372_; uint64_t v___y_1373_; lean_object* v___y_1374_; lean_object* v___y_1379_; uint64_t v___y_1380_; uint64_t v___y_1381_; lean_object* v___y_1382_; uint64_t v___y_1383_; uint64_t v___y_1384_; uint64_t v___y_1385_; uint64_t v___y_1386_; uint64_t v___y_1387_; uint64_t v___y_1388_; uint64_t v___y_1389_; lean_object* v___y_1390_; uint64_t v___y_1397_; uint64_t v___y_1398_; uint64_t v___y_1399_; uint64_t v___y_1400_; uint64_t v___y_1401_; lean_object* v___y_1402_; uint64_t v___y_1403_; uint64_t v___y_1404_; uint64_t v___y_1405_; uint64_t v___y_1406_; uint64_t v___y_1407_; uint64_t v___y_1408_; uint64_t v___y_1409_; uint64_t v___y_1410_; uint64_t v___y_1411_; uint64_t v___y_1460_; uint64_t v___y_1461_; uint64_t v___y_1462_; uint64_t v___y_1463_; lean_object* v___y_1464_; uint64_t v___y_1465_; uint64_t v___y_1466_; uint64_t v___y_1467_; uint64_t v___y_1468_; uint64_t v___y_1469_; uint64_t v___y_1470_; uint64_t v___y_1471_; uint64_t v___y_1472_; uint64_t v___y_1473_; uint64_t v___y_1474_; uint64_t v___y_1483_; uint64_t v___y_1484_; uint64_t v___y_1485_; uint64_t v___y_1486_; lean_object* v___y_1487_; uint64_t v___y_1488_; uint64_t v___y_1489_; uint64_t v___y_1490_; uint64_t v___y_1491_; uint64_t v___y_1492_; uint64_t v___y_1493_; uint64_t v___y_1494_; uint64_t v___y_1495_; uint64_t v___y_1496_; lean_object* v___y_1504_; uint64_t v___y_1505_; uint64_t v___y_1506_; uint64_t v___y_1507_; uint64_t v___y_1508_; uint64_t v___y_1509_; uint64_t v___y_1510_; uint64_t v___y_1511_; uint64_t v___y_1512_; uint64_t v___y_1513_; uint64_t v___y_1514_; uint64_t v___y_1515_; uint64_t v___y_1516_; uint64_t v_l00_1523_; uint64_t v_l01_1524_; uint64_t v_l10_1525_; uint64_t v_l11_1526_; uint64_t v_g00_1527_; uint64_t v_g01_1528_; uint64_t v_g10_1529_; uint64_t v_g11_1530_; uint64_t v_lm0_1531_; uint64_t v_lm1_1532_; uint64_t v_gm0_1533_; uint64_t v_gm1_1534_; uint64_t v_zt_1535_; uint64_t v_ticks_1536_; uint64_t v___x_1537_; uint64_t v___x_1538_; uint64_t v_su_1539_; uint64_t v___x_1540_; uint64_t v___x_1541_; uint64_t v_sd_1542_; lean_object* v___y_1544_; uint64_t v___y_1545_; uint64_t v___y_1546_; uint64_t v___y_1547_; uint64_t v___y_1548_; uint64_t v___y_1549_; uint64_t v___y_1550_; uint64_t v___y_1551_; uint64_t v___y_1552_; uint64_t v___y_1553_; uint64_t v___y_1554_; uint64_t v___y_1555_; lean_object* v___y_1566_; uint64_t v___y_1567_; uint64_t v___y_1568_; uint64_t v___y_1569_; uint64_t v___y_1570_; uint64_t v___y_1571_; uint64_t v___y_1572_; uint64_t v___y_1573_; uint64_t v___y_1574_; uint64_t v___y_1575_; uint64_t v___y_1576_; uint64_t v___y_1577_; uint64_t v___y_1578_; uint64_t v___y_1581_; uint64_t v___y_1582_; uint64_t v___y_1583_; uint64_t v___y_1584_; uint64_t v___y_1585_; uint64_t v___y_1586_; lean_object* v___y_1587_; uint64_t v___y_1588_; uint64_t v___y_1589_; uint64_t v___y_1590_; uint64_t v___y_1591_; uint64_t v___y_1592_; uint64_t v___y_1593_; uint64_t v___y_1594_; uint64_t v___y_1595_; uint64_t v___y_1596_; uint64_t v___y_1597_; uint64_t v___y_1606_; uint64_t v___y_1607_; uint64_t v___y_1608_; uint64_t v___y_1609_; uint64_t v___y_1610_; uint64_t v___y_1611_; lean_object* v___y_1612_; uint64_t v___y_1613_; uint64_t v___y_1614_; uint64_t v___y_1615_; uint64_t v___y_1616_; uint64_t v___y_1617_; uint64_t v___y_1618_; uint64_t v___y_1619_; uint64_t v___y_1620_; uint64_t v___y_1621_; uint64_t v___y_1622_; uint64_t v___y_1625_; uint64_t v___y_1626_; uint64_t v___y_1640_; uint64_t v___y_1641_; uint64_t v___y_1642_; uint64_t v___y_1643_; uint64_t v___y_1647_; uint64_t v___y_1648_; uint64_t v___y_1649_; uint64_t v___y_1650_; uint64_t v___y_1654_; uint64_t v___y_1657_; uint64_t v___y_1658_; uint64_t v___y_1662_; uint8_t v___x_1665_; 
v_l00_1523_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 16);
v_l01_1524_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 24);
v_l10_1525_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 32);
v_l11_1526_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 40);
v_g00_1527_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 48);
v_g01_1528_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 56);
v_g10_1529_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 64);
v_g11_1530_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 72);
v_lm0_1531_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 80);
v_lm1_1532_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 88);
v_gm0_1533_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 96);
v_gm1_1534_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 104);
v_zt_1535_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 112);
v_ticks_1536_ = lean_ctor_get_uint64(v_F_1351_, sizeof(void*)*10 + 120);
v___x_1537_ = lean_int64_add(v_u00_1355_, v_u01_1356_);
v___x_1538_ = lean_int64_add(v_u10_1357_, v_u11_1358_);
v_su_1539_ = lean_int64_add(v___x_1537_, v___x_1538_);
v___x_1540_ = lean_int64_add(v_d00_1359_, v_d01_1360_);
v___x_1541_ = lean_int64_add(v_d10_1361_, v_d11_1362_);
v_sd_1542_ = lean_int64_add(v___x_1540_, v___x_1541_);
v___x_1665_ = lean_int64_dec_le(v_u00_1355_, v_u01_1356_);
if (v___x_1665_ == 0)
{
v___y_1662_ = v_u01_1356_;
goto v___jp_1661_;
}
else
{
v___y_1662_ = v_u00_1355_;
goto v___jp_1661_;
}
v___jp_1363_:
{
lean_object* v___x_1375_; lean_object* v___x_1376_; lean_object* v___x_1377_; 
v___x_1375_ = lean_nat_sub(v___y_1371_, v___y_1374_);
v___x_1376_ = lean_nat_add(v___y_1366_, v___x_1375_);
lean_dec(v___x_1375_);
v___x_1377_ = lean_alloc_ctor(0, 1, 64);
lean_ctor_set(v___x_1377_, 0, v___x_1376_);
lean_ctor_set_uint64(v___x_1377_, sizeof(void*)*1, v___y_1373_);
lean_ctor_set_uint64(v___x_1377_, sizeof(void*)*1 + 8, v___y_1364_);
lean_ctor_set_uint64(v___x_1377_, sizeof(void*)*1 + 16, v___y_1370_);
lean_ctor_set_uint64(v___x_1377_, sizeof(void*)*1 + 24, v___y_1367_);
lean_ctor_set_uint64(v___x_1377_, sizeof(void*)*1 + 32, v___y_1372_);
lean_ctor_set_uint64(v___x_1377_, sizeof(void*)*1 + 40, v___y_1369_);
lean_ctor_set_uint64(v___x_1377_, sizeof(void*)*1 + 48, v___y_1368_);
lean_ctor_set_uint64(v___x_1377_, sizeof(void*)*1 + 56, v___y_1365_);
return v___x_1377_;
}
v___jp_1378_:
{
lean_object* v___x_1391_; lean_object* v___x_1392_; lean_object* v___x_1393_; uint8_t v___x_1394_; 
v___x_1391_ = lean_uint64_to_nat(v___y_1387_);
v___x_1392_ = lean_nat_add(v_o_1354_, v___x_1391_);
lean_dec(v___x_1391_);
v___x_1393_ = lean_array_get_size(v_s0_1352_);
v___x_1394_ = lean_nat_dec_lt(v___x_1392_, v___x_1393_);
if (v___x_1394_ == 0)
{
lean_dec(v___x_1392_);
v___y_1364_ = v___y_1380_;
v___y_1365_ = v___y_1381_;
v___y_1366_ = v___y_1382_;
v___y_1367_ = v___y_1383_;
v___y_1368_ = v___y_1384_;
v___y_1369_ = v___y_1386_;
v___y_1370_ = v___y_1385_;
v___y_1371_ = v___y_1390_;
v___y_1372_ = v___y_1389_;
v___y_1373_ = v___y_1388_;
v___y_1374_ = v___y_1379_;
goto v___jp_1363_;
}
else
{
lean_object* v___x_1395_; 
v___x_1395_ = lean_array_fget_borrowed(v_s0_1352_, v___x_1392_);
lean_dec(v___x_1392_);
v___y_1364_ = v___y_1380_;
v___y_1365_ = v___y_1381_;
v___y_1366_ = v___y_1382_;
v___y_1367_ = v___y_1383_;
v___y_1368_ = v___y_1384_;
v___y_1369_ = v___y_1386_;
v___y_1370_ = v___y_1385_;
v___y_1371_ = v___y_1390_;
v___y_1372_ = v___y_1389_;
v___y_1373_ = v___y_1388_;
v___y_1374_ = v___x_1395_;
goto v___jp_1363_;
}
}
v___jp_1396_:
{
uint64_t v_p000_1412_; uint64_t v_p001_1413_; uint64_t v_p010_1414_; uint64_t v_p011_1415_; uint64_t v_p100_1416_; uint64_t v_p101_1417_; uint64_t v_p110_1418_; uint64_t v_p111_1419_; lean_object* v_mass_1420_; uint64_t v_c1_1421_; uint64_t v___x_1422_; uint64_t v___x_1423_; uint64_t v___x_1424_; uint64_t v___x_1425_; uint64_t v___x_1426_; uint64_t v___x_1427_; uint64_t v___x_1428_; uint64_t v___x_1429_; uint64_t v___x_1430_; uint64_t v___x_1431_; uint64_t v___x_1432_; uint64_t v___x_1433_; uint64_t v___x_1434_; uint64_t v___x_1435_; uint64_t v___x_1436_; uint64_t v___x_1437_; uint64_t v___x_1438_; uint64_t v___x_1439_; uint64_t v___x_1440_; uint64_t v___x_1441_; uint64_t v___x_1442_; uint64_t v___x_1443_; uint64_t v___x_1444_; uint64_t v___x_1445_; uint64_t v___x_1446_; uint64_t v___x_1447_; uint64_t v___x_1448_; uint64_t v___x_1449_; uint64_t v___x_1450_; uint64_t v___x_1451_; uint64_t v___x_1452_; uint64_t v___x_1453_; lean_object* v___x_1454_; lean_object* v___x_1455_; lean_object* v___x_1456_; uint8_t v___x_1457_; 
v_p000_1412_ = lean_ctor_get_uint64(v_c_1350_, sizeof(void*)*1);
v_p001_1413_ = lean_ctor_get_uint64(v_c_1350_, sizeof(void*)*1 + 8);
v_p010_1414_ = lean_ctor_get_uint64(v_c_1350_, sizeof(void*)*1 + 16);
v_p011_1415_ = lean_ctor_get_uint64(v_c_1350_, sizeof(void*)*1 + 24);
v_p100_1416_ = lean_ctor_get_uint64(v_c_1350_, sizeof(void*)*1 + 32);
v_p101_1417_ = lean_ctor_get_uint64(v_c_1350_, sizeof(void*)*1 + 40);
v_p110_1418_ = lean_ctor_get_uint64(v_c_1350_, sizeof(void*)*1 + 48);
v_p111_1419_ = lean_ctor_get_uint64(v_c_1350_, sizeof(void*)*1 + 56);
v_mass_1420_ = lean_ctor_get(v_c_1350_, 0);
v_c1_1421_ = lean_int64_add(v___y_1397_, v___y_1411_);
v___x_1422_ = lean_int64_add(v___y_1409_, v_u00_1355_);
v___x_1423_ = lean_int64_sub(v___y_1408_, v_d00_1359_);
v___x_1424_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1352_, v_s1_1353_, v_o_1354_, v___y_1410_, v___y_1398_, v___y_1405_, v___y_1404_, v_c1_1421_, v___x_1422_, v___x_1423_);
v___x_1425_ = lean_int64_add(v_p000_1412_, v___x_1424_);
v___x_1426_ = lean_int64_add(v___y_1400_, v_u00_1355_);
v___x_1427_ = lean_int64_sub(v___y_1403_, v_d00_1359_);
v___x_1428_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1352_, v_s1_1353_, v_o_1354_, v___y_1410_, v___y_1398_, v___y_1405_, v___y_1404_, v_c1_1421_, v___x_1426_, v___x_1427_);
v___x_1429_ = lean_int64_add(v_p001_1413_, v___x_1428_);
v___x_1430_ = lean_int64_add(v___y_1409_, v_u01_1356_);
v___x_1431_ = lean_int64_sub(v___y_1408_, v_d01_1360_);
v___x_1432_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1352_, v_s1_1353_, v_o_1354_, v___y_1410_, v___y_1398_, v___y_1405_, v___y_1404_, v_c1_1421_, v___x_1430_, v___x_1431_);
v___x_1433_ = lean_int64_add(v_p010_1414_, v___x_1432_);
v___x_1434_ = lean_int64_add(v___y_1400_, v_u01_1356_);
v___x_1435_ = lean_int64_sub(v___y_1403_, v_d01_1360_);
v___x_1436_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1352_, v_s1_1353_, v_o_1354_, v___y_1410_, v___y_1398_, v___y_1405_, v___y_1404_, v_c1_1421_, v___x_1434_, v___x_1435_);
v___x_1437_ = lean_int64_add(v_p011_1415_, v___x_1436_);
v___x_1438_ = lean_int64_add(v___y_1401_, v_u10_1357_);
v___x_1439_ = lean_int64_sub(v___y_1399_, v_d10_1361_);
v___x_1440_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1352_, v_s1_1353_, v_o_1354_, v___y_1410_, v___y_1398_, v___y_1405_, v___y_1404_, v_c1_1421_, v___x_1438_, v___x_1439_);
v___x_1441_ = lean_int64_add(v_p100_1416_, v___x_1440_);
v___x_1442_ = lean_int64_add(v___y_1406_, v_u10_1357_);
v___x_1443_ = lean_int64_sub(v___y_1407_, v_d10_1361_);
v___x_1444_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1352_, v_s1_1353_, v_o_1354_, v___y_1410_, v___y_1398_, v___y_1405_, v___y_1404_, v_c1_1421_, v___x_1442_, v___x_1443_);
v___x_1445_ = lean_int64_add(v_p101_1417_, v___x_1444_);
v___x_1446_ = lean_int64_add(v___y_1401_, v_u11_1358_);
v___x_1447_ = lean_int64_sub(v___y_1399_, v_d11_1362_);
v___x_1448_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1352_, v_s1_1353_, v_o_1354_, v___y_1410_, v___y_1398_, v___y_1405_, v___y_1404_, v_c1_1421_, v___x_1446_, v___x_1447_);
v___x_1449_ = lean_int64_add(v_p110_1418_, v___x_1448_);
v___x_1450_ = lean_int64_add(v___y_1406_, v_u11_1358_);
v___x_1451_ = lean_int64_sub(v___y_1407_, v_d11_1362_);
v___x_1452_ = lp_SqPack_SqPack_O1_Tangent_payW(v_s0_1352_, v_s1_1353_, v_o_1354_, v___y_1410_, v___y_1398_, v___y_1405_, v___y_1404_, v_c1_1421_, v___x_1450_, v___x_1451_);
v___x_1453_ = lean_int64_add(v_p111_1419_, v___x_1452_);
v___x_1454_ = lean_uint64_to_nat(v___y_1398_);
v___x_1455_ = lean_nat_add(v_o_1354_, v___x_1454_);
lean_dec(v___x_1454_);
v___x_1456_ = lean_array_get_size(v_s0_1352_);
v___x_1457_ = lean_nat_dec_lt(v___x_1455_, v___x_1456_);
if (v___x_1457_ == 0)
{
lean_dec(v___x_1455_);
v___y_1379_ = v___y_1402_;
v___y_1380_ = v___x_1429_;
v___y_1381_ = v___x_1453_;
v___y_1382_ = v_mass_1420_;
v___y_1383_ = v___x_1437_;
v___y_1384_ = v___x_1449_;
v___y_1385_ = v___x_1433_;
v___y_1386_ = v___x_1445_;
v___y_1387_ = v___y_1410_;
v___y_1388_ = v___x_1425_;
v___y_1389_ = v___x_1441_;
v___y_1390_ = v___y_1402_;
goto v___jp_1378_;
}
else
{
lean_object* v___x_1458_; 
v___x_1458_ = lean_array_fget_borrowed(v_s0_1352_, v___x_1455_);
lean_dec(v___x_1455_);
v___y_1379_ = v___y_1402_;
v___y_1380_ = v___x_1429_;
v___y_1381_ = v___x_1453_;
v___y_1382_ = v_mass_1420_;
v___y_1383_ = v___x_1437_;
v___y_1384_ = v___x_1449_;
v___y_1385_ = v___x_1433_;
v___y_1386_ = v___x_1445_;
v___y_1387_ = v___y_1410_;
v___y_1388_ = v___x_1425_;
v___y_1389_ = v___x_1441_;
v___y_1390_ = v___x_1458_;
goto v___jp_1378_;
}
}
v___jp_1459_:
{
uint64_t v___x_1475_; lean_object* v___x_1476_; lean_object* v___x_1477_; lean_object* v___x_1478_; uint8_t v___x_1479_; 
v___x_1475_ = lean_int64_add(v___y_1474_, v___y_1467_);
v___x_1476_ = lean_uint64_to_nat(v___y_1460_);
v___x_1477_ = lean_nat_add(v_o_1354_, v___x_1476_);
lean_dec(v___x_1476_);
v___x_1478_ = lean_array_get_size(v_s1_1353_);
v___x_1479_ = lean_nat_dec_lt(v___x_1477_, v___x_1478_);
if (v___x_1479_ == 0)
{
lean_dec(v___x_1477_);
v___y_1397_ = v___x_1475_;
v___y_1398_ = v___y_1460_;
v___y_1399_ = v___y_1461_;
v___y_1400_ = v___y_1462_;
v___y_1401_ = v___y_1463_;
v___y_1402_ = v___y_1464_;
v___y_1403_ = v___y_1465_;
v___y_1404_ = v___y_1466_;
v___y_1405_ = v___y_1467_;
v___y_1406_ = v___y_1468_;
v___y_1407_ = v___y_1470_;
v___y_1408_ = v___y_1471_;
v___y_1409_ = v___y_1472_;
v___y_1410_ = v___y_1473_;
v___y_1411_ = v___y_1469_;
goto v___jp_1396_;
}
else
{
lean_object* v___x_1480_; uint64_t v___x_1481_; 
v___x_1480_ = lean_array_fget_borrowed(v_s1_1353_, v___x_1477_);
lean_dec(v___x_1477_);
v___x_1481_ = lean_int64_of_nat(v___x_1480_);
v___y_1397_ = v___x_1475_;
v___y_1398_ = v___y_1460_;
v___y_1399_ = v___y_1461_;
v___y_1400_ = v___y_1462_;
v___y_1401_ = v___y_1463_;
v___y_1402_ = v___y_1464_;
v___y_1403_ = v___y_1465_;
v___y_1404_ = v___y_1466_;
v___y_1405_ = v___y_1467_;
v___y_1406_ = v___y_1468_;
v___y_1407_ = v___y_1470_;
v___y_1408_ = v___y_1471_;
v___y_1409_ = v___y_1472_;
v___y_1410_ = v___y_1473_;
v___y_1411_ = v___x_1481_;
goto v___jp_1396_;
}
}
v___jp_1482_:
{
lean_object* v___x_1497_; lean_object* v___x_1498_; lean_object* v___x_1499_; uint8_t v___x_1500_; 
v___x_1497_ = lean_uint64_to_nat(v___y_1495_);
v___x_1498_ = lean_nat_add(v_o_1354_, v___x_1497_);
lean_dec(v___x_1497_);
v___x_1499_ = lean_array_get_size(v_s1_1353_);
v___x_1500_ = lean_nat_dec_lt(v___x_1498_, v___x_1499_);
if (v___x_1500_ == 0)
{
lean_dec(v___x_1498_);
v___y_1460_ = v___y_1483_;
v___y_1461_ = v___y_1484_;
v___y_1462_ = v___y_1485_;
v___y_1463_ = v___y_1486_;
v___y_1464_ = v___y_1487_;
v___y_1465_ = v___y_1488_;
v___y_1466_ = v___y_1496_;
v___y_1467_ = v___y_1489_;
v___y_1468_ = v___y_1490_;
v___y_1469_ = v___y_1491_;
v___y_1470_ = v___y_1492_;
v___y_1471_ = v___y_1493_;
v___y_1472_ = v___y_1494_;
v___y_1473_ = v___y_1495_;
v___y_1474_ = v___y_1491_;
goto v___jp_1459_;
}
else
{
lean_object* v___x_1501_; uint64_t v___x_1502_; 
v___x_1501_ = lean_array_fget_borrowed(v_s1_1353_, v___x_1498_);
lean_dec(v___x_1498_);
v___x_1502_ = lean_int64_of_nat(v___x_1501_);
v___y_1460_ = v___y_1483_;
v___y_1461_ = v___y_1484_;
v___y_1462_ = v___y_1485_;
v___y_1463_ = v___y_1486_;
v___y_1464_ = v___y_1487_;
v___y_1465_ = v___y_1488_;
v___y_1466_ = v___y_1496_;
v___y_1467_ = v___y_1489_;
v___y_1468_ = v___y_1490_;
v___y_1469_ = v___y_1491_;
v___y_1470_ = v___y_1492_;
v___y_1471_ = v___y_1493_;
v___y_1472_ = v___y_1494_;
v___y_1473_ = v___y_1495_;
v___y_1474_ = v___x_1502_;
goto v___jp_1459_;
}
}
v___jp_1503_:
{
lean_object* v___x_1517_; lean_object* v___x_1518_; lean_object* v___x_1519_; uint8_t v___x_1520_; 
v___x_1517_ = lean_uint64_to_nat(v___y_1510_);
v___x_1518_ = lean_nat_add(v_o_1354_, v___x_1517_);
lean_dec(v___x_1517_);
v___x_1519_ = lean_array_get_size(v_s0_1352_);
v___x_1520_ = lean_nat_dec_lt(v___x_1518_, v___x_1519_);
if (v___x_1520_ == 0)
{
lean_dec(v___x_1518_);
v___y_1483_ = v___y_1510_;
v___y_1484_ = v___y_1512_;
v___y_1485_ = v___y_1513_;
v___y_1486_ = v___y_1515_;
v___y_1487_ = v___y_1504_;
v___y_1488_ = v___y_1505_;
v___y_1489_ = v___y_1516_;
v___y_1490_ = v___y_1506_;
v___y_1491_ = v___y_1508_;
v___y_1492_ = v___y_1507_;
v___y_1493_ = v___y_1509_;
v___y_1494_ = v___y_1511_;
v___y_1495_ = v___y_1514_;
v___y_1496_ = v___y_1508_;
goto v___jp_1482_;
}
else
{
lean_object* v___x_1521_; uint64_t v___x_1522_; 
v___x_1521_ = lean_array_fget_borrowed(v_s0_1352_, v___x_1518_);
lean_dec(v___x_1518_);
v___x_1522_ = lean_int64_of_nat(v___x_1521_);
v___y_1483_ = v___y_1510_;
v___y_1484_ = v___y_1512_;
v___y_1485_ = v___y_1513_;
v___y_1486_ = v___y_1515_;
v___y_1487_ = v___y_1504_;
v___y_1488_ = v___y_1505_;
v___y_1489_ = v___y_1516_;
v___y_1490_ = v___y_1506_;
v___y_1491_ = v___y_1508_;
v___y_1492_ = v___y_1507_;
v___y_1493_ = v___y_1509_;
v___y_1494_ = v___y_1511_;
v___y_1495_ = v___y_1514_;
v___y_1496_ = v___x_1522_;
goto v___jp_1482_;
}
}
v___jp_1543_:
{
uint64_t v___x_1556_; uint8_t v___x_1557_; 
v___x_1556_ = lean_int64_add(v_su_1539_, v_sd_1542_);
v___x_1557_ = lean_int64_dec_lt(v___y_1547_, v___x_1556_);
if (v___x_1557_ == 0)
{
lean_inc_ref(v_c_1350_);
return v_c_1350_;
}
else
{
uint8_t v___x_1558_; 
v___x_1558_ = lean_int64_dec_lt(v___y_1554_, v___y_1555_);
if (v___x_1558_ == 0)
{
lean_inc_ref(v_c_1350_);
return v_c_1350_;
}
else
{
lean_object* v___x_1559_; lean_object* v___x_1560_; lean_object* v___x_1561_; uint8_t v___x_1562_; 
v___x_1559_ = lean_uint64_to_nat(v___y_1554_);
v___x_1560_ = lean_nat_add(v_o_1354_, v___x_1559_);
lean_dec(v___x_1559_);
v___x_1561_ = lean_array_get_size(v_s0_1352_);
v___x_1562_ = lean_nat_dec_lt(v___x_1560_, v___x_1561_);
if (v___x_1562_ == 0)
{
lean_dec(v___x_1560_);
v___y_1504_ = v___y_1544_;
v___y_1505_ = v___y_1545_;
v___y_1506_ = v___y_1546_;
v___y_1507_ = v___y_1548_;
v___y_1508_ = v___y_1547_;
v___y_1509_ = v___y_1549_;
v___y_1510_ = v___y_1555_;
v___y_1511_ = v___y_1551_;
v___y_1512_ = v___y_1550_;
v___y_1513_ = v___y_1552_;
v___y_1514_ = v___y_1554_;
v___y_1515_ = v___y_1553_;
v___y_1516_ = v___y_1547_;
goto v___jp_1503_;
}
else
{
lean_object* v___x_1563_; uint64_t v___x_1564_; 
v___x_1563_ = lean_array_fget_borrowed(v_s0_1352_, v___x_1560_);
lean_dec(v___x_1560_);
v___x_1564_ = lean_int64_of_nat(v___x_1563_);
v___y_1504_ = v___y_1544_;
v___y_1505_ = v___y_1545_;
v___y_1506_ = v___y_1546_;
v___y_1507_ = v___y_1548_;
v___y_1508_ = v___y_1547_;
v___y_1509_ = v___y_1549_;
v___y_1510_ = v___y_1555_;
v___y_1511_ = v___y_1551_;
v___y_1512_ = v___y_1550_;
v___y_1513_ = v___y_1552_;
v___y_1514_ = v___y_1554_;
v___y_1515_ = v___y_1553_;
v___y_1516_ = v___x_1564_;
goto v___jp_1503_;
}
}
}
}
v___jp_1565_:
{
uint8_t v___x_1579_; 
v___x_1579_ = lean_int64_dec_le(v___y_1572_, v___y_1578_);
if (v___x_1579_ == 0)
{
v___y_1544_ = v___y_1566_;
v___y_1545_ = v___y_1567_;
v___y_1546_ = v___y_1568_;
v___y_1547_ = v___y_1570_;
v___y_1548_ = v___y_1569_;
v___y_1549_ = v___y_1571_;
v___y_1550_ = v___y_1574_;
v___y_1551_ = v___y_1573_;
v___y_1552_ = v___y_1575_;
v___y_1553_ = v___y_1577_;
v___y_1554_ = v___y_1576_;
v___y_1555_ = v___y_1578_;
goto v___jp_1543_;
}
else
{
v___y_1544_ = v___y_1566_;
v___y_1545_ = v___y_1567_;
v___y_1546_ = v___y_1568_;
v___y_1547_ = v___y_1570_;
v___y_1548_ = v___y_1569_;
v___y_1549_ = v___y_1571_;
v___y_1550_ = v___y_1574_;
v___y_1551_ = v___y_1573_;
v___y_1552_ = v___y_1575_;
v___y_1553_ = v___y_1577_;
v___y_1554_ = v___y_1576_;
v___y_1555_ = v___y_1572_;
goto v___jp_1543_;
}
}
v___jp_1580_:
{
uint64_t v___x_1598_; uint64_t v___x_1599_; uint64_t v___x_1600_; uint64_t v___x_1601_; uint64_t v___x_1602_; uint64_t v___x_1603_; uint8_t v___x_1604_; 
v___x_1598_ = lean_int64_add(v___y_1582_, v_su_1539_);
v___x_1599_ = lean_int64_neg(v___x_1598_);
v___x_1600_ = lean_int64_shift_right(v___x_1599_, v___y_1581_);
v___x_1601_ = lean_int64_neg(v___x_1600_);
v___x_1602_ = lean_int64_shift_right(v___y_1594_, v___y_1583_);
v___x_1603_ = lean_int64_add(v___x_1602_, v___y_1590_);
v___x_1604_ = lean_int64_dec_le(v___x_1601_, v___x_1603_);
if (v___x_1604_ == 0)
{
v___y_1566_ = v___y_1587_;
v___y_1567_ = v___y_1588_;
v___y_1568_ = v___y_1589_;
v___y_1569_ = v___y_1592_;
v___y_1570_ = v___y_1591_;
v___y_1571_ = v___y_1593_;
v___y_1572_ = v___y_1595_;
v___y_1573_ = v___y_1596_;
v___y_1574_ = v___y_1584_;
v___y_1575_ = v___y_1585_;
v___y_1576_ = v___y_1597_;
v___y_1577_ = v___y_1586_;
v___y_1578_ = v___x_1603_;
goto v___jp_1565_;
}
else
{
v___y_1566_ = v___y_1587_;
v___y_1567_ = v___y_1588_;
v___y_1568_ = v___y_1589_;
v___y_1569_ = v___y_1592_;
v___y_1570_ = v___y_1591_;
v___y_1571_ = v___y_1593_;
v___y_1572_ = v___y_1595_;
v___y_1573_ = v___y_1596_;
v___y_1574_ = v___y_1584_;
v___y_1575_ = v___y_1585_;
v___y_1576_ = v___y_1597_;
v___y_1577_ = v___y_1586_;
v___y_1578_ = v___x_1601_;
goto v___jp_1565_;
}
}
v___jp_1605_:
{
uint8_t v___x_1623_; 
v___x_1623_ = lean_int64_dec_le(v___y_1615_, v___y_1622_);
if (v___x_1623_ == 0)
{
v___y_1581_ = v___y_1606_;
v___y_1582_ = v___y_1607_;
v___y_1583_ = v___y_1608_;
v___y_1584_ = v___y_1609_;
v___y_1585_ = v___y_1610_;
v___y_1586_ = v___y_1611_;
v___y_1587_ = v___y_1612_;
v___y_1588_ = v___y_1613_;
v___y_1589_ = v___y_1614_;
v___y_1590_ = v___y_1616_;
v___y_1591_ = v___y_1615_;
v___y_1592_ = v___y_1617_;
v___y_1593_ = v___y_1618_;
v___y_1594_ = v___y_1619_;
v___y_1595_ = v___y_1620_;
v___y_1596_ = v___y_1621_;
v___y_1597_ = v___y_1615_;
goto v___jp_1580_;
}
else
{
v___y_1581_ = v___y_1606_;
v___y_1582_ = v___y_1607_;
v___y_1583_ = v___y_1608_;
v___y_1584_ = v___y_1609_;
v___y_1585_ = v___y_1610_;
v___y_1586_ = v___y_1611_;
v___y_1587_ = v___y_1612_;
v___y_1588_ = v___y_1613_;
v___y_1589_ = v___y_1614_;
v___y_1590_ = v___y_1616_;
v___y_1591_ = v___y_1615_;
v___y_1592_ = v___y_1617_;
v___y_1593_ = v___y_1618_;
v___y_1594_ = v___y_1619_;
v___y_1595_ = v___y_1620_;
v___y_1596_ = v___y_1621_;
v___y_1597_ = v___y_1622_;
goto v___jp_1580_;
}
}
v___jp_1624_:
{
lean_object* v___x_1627_; uint64_t v___x_1628_; uint64_t v___x_1629_; uint64_t v___x_1630_; uint64_t v___x_1631_; uint64_t v___x_1632_; uint64_t v___x_1633_; uint64_t v___x_1634_; uint64_t v___x_1635_; uint64_t v___x_1636_; uint64_t v___x_1637_; uint8_t v___x_1638_; 
v___x_1627_ = lean_unsigned_to_nat(0u);
v___x_1628_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_1629_ = lean_int64_sub(v_zt_1535_, v_sd_1542_);
v___x_1630_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0, &lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shiftW___closed__0);
v___x_1631_ = lean_int64_shift_right(v___x_1629_, v___x_1630_);
v___x_1632_ = lean_int64_neg(v___y_1626_);
v___x_1633_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__4, &lp_SqPack_SqPack_O1_Tangent_endW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__4);
v___x_1634_ = lean_int64_shift_right(v___x_1632_, v___x_1633_);
v___x_1635_ = lean_int64_neg(v___x_1634_);
v___x_1636_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_Acc_add___closed__0, &lp_SqPack_SqPack_O1_Tangent_Acc_add___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Acc_add___closed__0);
v___x_1637_ = lean_int64_sub(v___x_1635_, v___x_1636_);
v___x_1638_ = lean_int64_dec_le(v___x_1631_, v___x_1637_);
if (v___x_1638_ == 0)
{
v___y_1606_ = v___x_1630_;
v___y_1607_ = v_zt_1535_;
v___y_1608_ = v___x_1633_;
v___y_1609_ = v_g10_1529_;
v___y_1610_ = v_l01_1524_;
v___y_1611_ = v_l10_1525_;
v___y_1612_ = v___x_1627_;
v___y_1613_ = v_g01_1528_;
v___y_1614_ = v_l11_1526_;
v___y_1615_ = v___x_1628_;
v___y_1616_ = v___x_1636_;
v___y_1617_ = v_g11_1530_;
v___y_1618_ = v_g00_1527_;
v___y_1619_ = v___y_1625_;
v___y_1620_ = v_ticks_1536_;
v___y_1621_ = v_l00_1523_;
v___y_1622_ = v___x_1631_;
goto v___jp_1605_;
}
else
{
v___y_1606_ = v___x_1630_;
v___y_1607_ = v_zt_1535_;
v___y_1608_ = v___x_1633_;
v___y_1609_ = v_g10_1529_;
v___y_1610_ = v_l01_1524_;
v___y_1611_ = v_l10_1525_;
v___y_1612_ = v___x_1627_;
v___y_1613_ = v_g01_1528_;
v___y_1614_ = v_l11_1526_;
v___y_1615_ = v___x_1628_;
v___y_1616_ = v___x_1636_;
v___y_1617_ = v_g11_1530_;
v___y_1618_ = v_g00_1527_;
v___y_1619_ = v___y_1625_;
v___y_1620_ = v_ticks_1536_;
v___y_1621_ = v_l00_1523_;
v___y_1622_ = v___x_1637_;
goto v___jp_1605_;
}
}
v___jp_1639_:
{
uint64_t v___x_1644_; uint8_t v___x_1645_; 
v___x_1644_ = lean_int64_sub(v___y_1641_, v___y_1643_);
v___x_1645_ = lean_int64_dec_le(v___y_1640_, v___x_1644_);
if (v___x_1645_ == 0)
{
v___y_1625_ = v___y_1642_;
v___y_1626_ = v___y_1640_;
goto v___jp_1624_;
}
else
{
v___y_1625_ = v___y_1642_;
v___y_1626_ = v___x_1644_;
goto v___jp_1624_;
}
}
v___jp_1646_:
{
uint64_t v___x_1651_; uint8_t v___x_1652_; 
v___x_1651_ = lean_int64_sub(v___y_1649_, v___y_1650_);
v___x_1652_ = lean_int64_dec_le(v_d10_1361_, v_d11_1362_);
if (v___x_1652_ == 0)
{
v___y_1640_ = v___x_1651_;
v___y_1641_ = v___y_1647_;
v___y_1642_ = v___y_1648_;
v___y_1643_ = v_d11_1362_;
goto v___jp_1639_;
}
else
{
v___y_1640_ = v___x_1651_;
v___y_1641_ = v___y_1647_;
v___y_1642_ = v___y_1648_;
v___y_1643_ = v_d10_1361_;
goto v___jp_1639_;
}
}
v___jp_1653_:
{
uint8_t v___x_1655_; 
v___x_1655_ = lean_int64_dec_le(v_d00_1359_, v_d01_1360_);
if (v___x_1655_ == 0)
{
v___y_1647_ = v_gm1_1534_;
v___y_1648_ = v___y_1654_;
v___y_1649_ = v_gm0_1533_;
v___y_1650_ = v_d01_1360_;
goto v___jp_1646_;
}
else
{
v___y_1647_ = v_gm1_1534_;
v___y_1648_ = v___y_1654_;
v___y_1649_ = v_gm0_1533_;
v___y_1650_ = v_d00_1359_;
goto v___jp_1646_;
}
}
v___jp_1656_:
{
uint64_t v___x_1659_; uint8_t v___x_1660_; 
v___x_1659_ = lean_int64_add(v_lm1_1532_, v___y_1658_);
v___x_1660_ = lean_int64_dec_le(v___y_1657_, v___x_1659_);
if (v___x_1660_ == 0)
{
v___y_1654_ = v___x_1659_;
goto v___jp_1653_;
}
else
{
v___y_1654_ = v___y_1657_;
goto v___jp_1653_;
}
}
v___jp_1661_:
{
uint64_t v___x_1663_; uint8_t v___x_1664_; 
v___x_1663_ = lean_int64_add(v_lm0_1531_, v___y_1662_);
v___x_1664_ = lean_int64_dec_le(v_u10_1357_, v_u11_1358_);
if (v___x_1664_ == 0)
{
v___y_1657_ = v___x_1663_;
v___y_1658_ = v_u11_1358_;
goto v___jp_1656_;
}
else
{
v___y_1657_ = v___x_1663_;
v___y_1658_ = v_u10_1357_;
goto v___jp_1656_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Acc_add___boxed(lean_object* v_c_1666_, lean_object* v_F_1667_, lean_object* v_s0_1668_, lean_object* v_s1_1669_, lean_object* v_o_1670_, lean_object* v_u00_1671_, lean_object* v_u01_1672_, lean_object* v_u10_1673_, lean_object* v_u11_1674_, lean_object* v_d00_1675_, lean_object* v_d01_1676_, lean_object* v_d10_1677_, lean_object* v_d11_1678_){
_start:
{
uint64_t v_u00_boxed_1679_; uint64_t v_u01_boxed_1680_; uint64_t v_u10_boxed_1681_; uint64_t v_u11_boxed_1682_; uint64_t v_d00_boxed_1683_; uint64_t v_d01_boxed_1684_; uint64_t v_d10_boxed_1685_; uint64_t v_d11_boxed_1686_; lean_object* v_res_1687_; 
v_u00_boxed_1679_ = lean_unbox_uint64(v_u00_1671_);
lean_dec_ref(v_u00_1671_);
v_u01_boxed_1680_ = lean_unbox_uint64(v_u01_1672_);
lean_dec_ref(v_u01_1672_);
v_u10_boxed_1681_ = lean_unbox_uint64(v_u10_1673_);
lean_dec_ref(v_u10_1673_);
v_u11_boxed_1682_ = lean_unbox_uint64(v_u11_1674_);
lean_dec_ref(v_u11_1674_);
v_d00_boxed_1683_ = lean_unbox_uint64(v_d00_1675_);
lean_dec_ref(v_d00_1675_);
v_d01_boxed_1684_ = lean_unbox_uint64(v_d01_1676_);
lean_dec_ref(v_d01_1676_);
v_d10_boxed_1685_ = lean_unbox_uint64(v_d10_1677_);
lean_dec_ref(v_d10_1677_);
v_d11_boxed_1686_ = lean_unbox_uint64(v_d11_1678_);
lean_dec_ref(v_d11_1678_);
v_res_1687_ = lp_SqPack_SqPack_O1_Tangent_Acc_add(v_c_1666_, v_F_1667_, v_s0_1668_, v_s1_1669_, v_o_1670_, v_u00_boxed_1679_, v_u01_boxed_1680_, v_u10_boxed_1681_, v_u11_boxed_1682_, v_d00_boxed_1683_, v_d01_boxed_1684_, v_d10_boxed_1685_, v_d11_boxed_1686_);
lean_dec(v_o_1670_);
lean_dec_ref(v_s1_1669_);
lean_dec_ref(v_s0_1668_);
lean_dec_ref(v_F_1667_);
lean_dec_ref(v_c_1666_);
return v_res_1687_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_line(lean_object* v_F_1688_, lean_object* v_L_1689_, lean_object* v_n_1690_, lean_object* v_c_1691_){
_start:
{
uint8_t v_kind_1692_; lean_object* v_t0_1693_; lean_object* v_t1_1694_; lean_object* v_u00_1695_; lean_object* v_u01_1696_; lean_object* v_u10_1697_; lean_object* v_u11_1698_; lean_object* v_d00_1699_; lean_object* v_d01_1700_; lean_object* v_d10_1701_; lean_object* v_d11_1702_; uint64_t v_su_1703_; uint64_t v_sd_1704_; uint64_t v_lo_x27_1705_; uint64_t v_hi_x27_1706_; uint64_t v_z_1707_; uint8_t v___x_1708_; 
v_kind_1692_ = lean_ctor_get_uint8(v_F_1688_, sizeof(void*)*10 + 176);
v_t0_1693_ = lean_ctor_get(v_F_1688_, 0);
v_t1_1694_ = lean_ctor_get(v_F_1688_, 1);
v_u00_1695_ = lean_ctor_get(v_F_1688_, 2);
v_u01_1696_ = lean_ctor_get(v_F_1688_, 3);
v_u10_1697_ = lean_ctor_get(v_F_1688_, 4);
v_u11_1698_ = lean_ctor_get(v_F_1688_, 5);
v_d00_1699_ = lean_ctor_get(v_F_1688_, 6);
v_d01_1700_ = lean_ctor_get(v_F_1688_, 7);
v_d10_1701_ = lean_ctor_get(v_F_1688_, 8);
v_d11_1702_ = lean_ctor_get(v_F_1688_, 9);
v_su_1703_ = lean_ctor_get_uint64(v_F_1688_, sizeof(void*)*10);
v_sd_1704_ = lean_ctor_get_uint64(v_F_1688_, sizeof(void*)*10 + 8);
v_lo_x27_1705_ = lean_ctor_get_uint64(v_F_1688_, sizeof(void*)*10 + 144);
v_hi_x27_1706_ = lean_ctor_get_uint64(v_F_1688_, sizeof(void*)*10 + 152);
v_z_1707_ = lean_int64_of_nat(v_n_1690_);
v___x_1708_ = lean_int64_dec_le(v_lo_x27_1705_, v_z_1707_);
if (v___x_1708_ == 0)
{
lean_inc_ref(v_c_1691_);
return v_c_1691_;
}
else
{
uint8_t v___x_1709_; 
v___x_1709_ = lean_int64_dec_le(v_z_1707_, v_hi_x27_1706_);
if (v___x_1709_ == 0)
{
lean_inc_ref(v_c_1691_);
return v_c_1691_;
}
else
{
lean_object* v_count_1710_; lean_object* v_ticks_1711_; lean_object* v_s0_1712_; lean_object* v_s1_1713_; uint8_t v___x_1714_; 
v_count_1710_ = lean_ctor_get(v_L_1689_, 0);
v_ticks_1711_ = lean_ctor_get(v_L_1689_, 1);
v_s0_1712_ = lean_ctor_get(v_L_1689_, 2);
v_s1_1713_ = lean_ctor_get(v_L_1689_, 3);
v___x_1714_ = lean_nat_dec_lt(v_n_1690_, v_count_1710_);
if (v___x_1714_ == 0)
{
lean_inc_ref(v_c_1691_);
return v_c_1691_;
}
else
{
lean_object* v___x_1715_; lean_object* v___x_1716_; lean_object* v___x_1717_; uint64_t v___x_1718_; uint64_t v___x_1719_; uint64_t v___x_1720_; uint64_t v___x_1721_; uint64_t v___x_1722_; uint64_t v___x_1723_; uint64_t v___x_1724_; uint64_t v___x_1725_; lean_object* v___x_1726_; 
v___x_1715_ = lean_unsigned_to_nat(1u);
v___x_1716_ = lean_nat_add(v_ticks_1711_, v___x_1715_);
v___x_1717_ = lean_nat_mul(v_n_1690_, v___x_1716_);
lean_dec(v___x_1716_);
v___x_1718_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_1692_, v_t0_1693_, v_u00_1695_, v_su_1703_, v_z_1707_);
v___x_1719_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_1692_, v_t0_1693_, v_u01_1696_, v_su_1703_, v_z_1707_);
v___x_1720_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_1692_, v_t1_1694_, v_u10_1697_, v_su_1703_, v_z_1707_);
v___x_1721_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_1692_, v_t1_1694_, v_u11_1698_, v_su_1703_, v_z_1707_);
v___x_1722_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_1692_, v_t0_1693_, v_d00_1699_, v_sd_1704_, v_z_1707_);
v___x_1723_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_1692_, v_t0_1693_, v_d01_1700_, v_sd_1704_, v_z_1707_);
v___x_1724_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_1692_, v_t1_1694_, v_d10_1701_, v_sd_1704_, v_z_1707_);
v___x_1725_ = lp_SqPack_SqPack_O1_Tangent_reachL(v_kind_1692_, v_t1_1694_, v_d11_1702_, v_sd_1704_, v_z_1707_);
v___x_1726_ = lp_SqPack_SqPack_O1_Tangent_Acc_add(v_c_1691_, v_F_1688_, v_s0_1712_, v_s1_1713_, v___x_1717_, v___x_1718_, v___x_1719_, v___x_1720_, v___x_1721_, v___x_1722_, v___x_1723_, v___x_1724_, v___x_1725_);
lean_dec(v___x_1717_);
return v___x_1726_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_line___boxed(lean_object* v_F_1727_, lean_object* v_L_1728_, lean_object* v_n_1729_, lean_object* v_c_1730_){
_start:
{
lean_object* v_res_1731_; 
v_res_1731_ = lp_SqPack_SqPack_O1_Tangent_FamW_line(v_F_1727_, v_L_1728_, v_n_1729_, v_c_1730_);
lean_dec_ref(v_c_1730_);
lean_dec(v_n_1729_);
lean_dec_ref(v_L_1728_);
lean_dec_ref(v_F_1727_);
return v_res_1731_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_row(lean_object* v_F_1732_, lean_object* v_L_1733_, lean_object* v_r_1734_, lean_object* v_c_1735_){
_start:
{
uint8_t v_kind_1736_; lean_object* v_t0_1737_; lean_object* v_t1_1738_; lean_object* v_u00_1739_; lean_object* v_u01_1740_; lean_object* v_u10_1741_; lean_object* v_u11_1742_; lean_object* v_d00_1743_; lean_object* v_d01_1744_; lean_object* v_d10_1745_; lean_object* v_d11_1746_; uint64_t v_su_1747_; uint64_t v_sd_1748_; uint64_t v_lo_1749_; uint64_t v_hi_1750_; uint64_t v_ks_1751_; uint64_t v_k_1752_; uint64_t v_n_1753_; uint8_t v_good_1754_; lean_object* v_start_1755_; uint8_t v___x_1756_; 
v_kind_1736_ = lean_ctor_get_uint8(v_F_1732_, sizeof(void*)*10 + 176);
v_t0_1737_ = lean_ctor_get(v_F_1732_, 0);
v_t1_1738_ = lean_ctor_get(v_F_1732_, 1);
v_u00_1739_ = lean_ctor_get(v_F_1732_, 2);
v_u01_1740_ = lean_ctor_get(v_F_1732_, 3);
v_u10_1741_ = lean_ctor_get(v_F_1732_, 4);
v_u11_1742_ = lean_ctor_get(v_F_1732_, 5);
v_d00_1743_ = lean_ctor_get(v_F_1732_, 6);
v_d01_1744_ = lean_ctor_get(v_F_1732_, 7);
v_d10_1745_ = lean_ctor_get(v_F_1732_, 8);
v_d11_1746_ = lean_ctor_get(v_F_1732_, 9);
v_su_1747_ = lean_ctor_get_uint64(v_F_1732_, sizeof(void*)*10);
v_sd_1748_ = lean_ctor_get_uint64(v_F_1732_, sizeof(void*)*10 + 8);
v_lo_1749_ = lean_ctor_get_uint64(v_F_1732_, sizeof(void*)*10 + 128);
v_hi_1750_ = lean_ctor_get_uint64(v_F_1732_, sizeof(void*)*10 + 136);
v_ks_1751_ = lean_ctor_get_uint64(v_F_1732_, sizeof(void*)*10 + 160);
v_k_1752_ = lean_ctor_get_uint64(v_F_1732_, sizeof(void*)*10 + 168);
v_n_1753_ = lean_ctor_get_uint64(v_r_1734_, sizeof(void*)*1);
v_good_1754_ = lean_ctor_get_uint8(v_r_1734_, sizeof(void*)*1 + 89);
v_start_1755_ = lean_ctor_get(v_r_1734_, 0);
v___x_1756_ = lean_int64_dec_le(v_lo_1749_, v_n_1753_);
if (v___x_1756_ == 0)
{
lean_inc_ref(v_c_1735_);
return v_c_1735_;
}
else
{
uint8_t v___x_1757_; 
v___x_1757_ = lean_int64_dec_le(v_n_1753_, v_hi_1750_);
if (v___x_1757_ == 0)
{
lean_inc_ref(v_c_1735_);
return v_c_1735_;
}
else
{
if (v_good_1754_ == 0)
{
lean_inc_ref(v_c_1735_);
return v_c_1735_;
}
else
{
lean_object* v_s0_1758_; lean_object* v_s1_1759_; uint64_t v___x_1760_; uint64_t v___x_1761_; uint64_t v___x_1762_; uint64_t v___x_1763_; uint64_t v___x_1764_; uint64_t v___x_1765_; uint64_t v___x_1766_; uint64_t v___x_1767_; lean_object* v___x_1768_; 
v_s0_1758_ = lean_ctor_get(v_L_1733_, 2);
v_s1_1759_ = lean_ctor_get(v_L_1733_, 3);
v___x_1760_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_1736_, v_t0_1737_, v_u00_1739_, v_ks_1751_, v_k_1752_, v_su_1747_, v_r_1734_);
v___x_1761_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_1736_, v_t0_1737_, v_u01_1740_, v_ks_1751_, v_k_1752_, v_su_1747_, v_r_1734_);
v___x_1762_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_1736_, v_t1_1738_, v_u10_1741_, v_ks_1751_, v_k_1752_, v_su_1747_, v_r_1734_);
v___x_1763_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_1736_, v_t1_1738_, v_u11_1742_, v_ks_1751_, v_k_1752_, v_su_1747_, v_r_1734_);
v___x_1764_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_1736_, v_t0_1737_, v_d00_1743_, v_ks_1751_, v_k_1752_, v_sd_1748_, v_r_1734_);
v___x_1765_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_1736_, v_t0_1737_, v_d01_1744_, v_ks_1751_, v_k_1752_, v_sd_1748_, v_r_1734_);
v___x_1766_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_1736_, v_t1_1738_, v_d10_1745_, v_ks_1751_, v_k_1752_, v_sd_1748_, v_r_1734_);
v___x_1767_ = lp_SqPack_SqPack_O1_Tangent_reachW(v_kind_1736_, v_t1_1738_, v_d11_1746_, v_ks_1751_, v_k_1752_, v_sd_1748_, v_r_1734_);
v___x_1768_ = lp_SqPack_SqPack_O1_Tangent_Acc_add(v_c_1735_, v_F_1732_, v_s0_1758_, v_s1_1759_, v_start_1755_, v___x_1760_, v___x_1761_, v___x_1762_, v___x_1763_, v___x_1764_, v___x_1765_, v___x_1766_, v___x_1767_);
return v___x_1768_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_row___boxed(lean_object* v_F_1769_, lean_object* v_L_1770_, lean_object* v_r_1771_, lean_object* v_c_1772_){
_start:
{
lean_object* v_res_1773_; 
v_res_1773_ = lp_SqPack_SqPack_O1_Tangent_FamW_row(v_F_1769_, v_L_1770_, v_r_1771_, v_c_1772_);
lean_dec_ref(v_c_1772_);
lean_dec_ref(v_r_1771_);
lean_dec_ref(v_L_1770_);
lean_dec_ref(v_F_1769_);
return v_res_1773_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_lines(lean_object* v_F_1774_, lean_object* v_L_1775_, lean_object* v_x_1776_, lean_object* v_x_1777_, lean_object* v_x_1778_){
_start:
{
lean_object* v_zero_1779_; uint8_t v_isZero_1780_; 
v_zero_1779_ = lean_unsigned_to_nat(0u);
v_isZero_1780_ = lean_nat_dec_eq(v_x_1776_, v_zero_1779_);
if (v_isZero_1780_ == 1)
{
lean_dec(v_x_1777_);
lean_dec(v_x_1776_);
return v_x_1778_;
}
else
{
lean_object* v_one_1781_; lean_object* v_n_1782_; lean_object* v___x_1783_; lean_object* v___x_1784_; 
v_one_1781_ = lean_unsigned_to_nat(1u);
v_n_1782_ = lean_nat_sub(v_x_1776_, v_one_1781_);
lean_dec(v_x_1776_);
v___x_1783_ = lean_nat_add(v_x_1777_, v_one_1781_);
v___x_1784_ = lp_SqPack_SqPack_O1_Tangent_FamW_line(v_F_1774_, v_L_1775_, v_x_1777_, v_x_1778_);
lean_dec_ref(v_x_1778_);
lean_dec(v_x_1777_);
v_x_1776_ = v_n_1782_;
v_x_1777_ = v___x_1783_;
v_x_1778_ = v___x_1784_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_lines___boxed(lean_object* v_F_1786_, lean_object* v_L_1787_, lean_object* v_x_1788_, lean_object* v_x_1789_, lean_object* v_x_1790_){
_start:
{
lean_object* v_res_1791_; 
v_res_1791_ = lp_SqPack_SqPack_O1_Tangent_FamW_lines(v_F_1786_, v_L_1787_, v_x_1788_, v_x_1789_, v_x_1790_);
lean_dec_ref(v_L_1787_);
lean_dec_ref(v_F_1786_);
return v_res_1791_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_rows(lean_object* v_F_1792_, lean_object* v_L_1793_, lean_object* v_tab_1794_, lean_object* v_x_1795_, lean_object* v_x_1796_, lean_object* v_x_1797_){
_start:
{
lean_object* v_zero_1798_; uint8_t v_isZero_1799_; 
v_zero_1798_ = lean_unsigned_to_nat(0u);
v_isZero_1799_ = lean_nat_dec_eq(v_x_1795_, v_zero_1798_);
if (v_isZero_1799_ == 1)
{
lean_dec(v_x_1796_);
lean_dec(v_x_1795_);
return v_x_1797_;
}
else
{
lean_object* v_one_1800_; lean_object* v_n_1801_; lean_object* v___x_1802_; lean_object* v___y_1804_; lean_object* v___x_1807_; uint8_t v___x_1808_; 
v_one_1800_ = lean_unsigned_to_nat(1u);
v_n_1801_ = lean_nat_sub(v_x_1795_, v_one_1800_);
lean_dec(v_x_1795_);
v___x_1802_ = lean_nat_add(v_x_1796_, v_one_1800_);
v___x_1807_ = lean_array_get_size(v_tab_1794_);
v___x_1808_ = lean_nat_dec_lt(v_x_1796_, v___x_1807_);
if (v___x_1808_ == 0)
{
lean_object* v___x_1809_; 
lean_dec(v_x_1796_);
v___x_1809_ = lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default;
v___y_1804_ = v___x_1809_;
goto v___jp_1803_;
}
else
{
lean_object* v___x_1810_; 
v___x_1810_ = lean_array_fget_borrowed(v_tab_1794_, v_x_1796_);
lean_dec(v_x_1796_);
v___y_1804_ = v___x_1810_;
goto v___jp_1803_;
}
v___jp_1803_:
{
lean_object* v___x_1805_; 
v___x_1805_ = lp_SqPack_SqPack_O1_Tangent_FamW_row(v_F_1792_, v_L_1793_, v___y_1804_, v_x_1797_);
lean_dec_ref(v_x_1797_);
v_x_1795_ = v_n_1801_;
v_x_1796_ = v___x_1802_;
v_x_1797_ = v___x_1805_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_FamW_rows___boxed(lean_object* v_F_1811_, lean_object* v_L_1812_, lean_object* v_tab_1813_, lean_object* v_x_1814_, lean_object* v_x_1815_, lean_object* v_x_1816_){
_start:
{
lean_object* v_res_1817_; 
v_res_1817_ = lp_SqPack_SqPack_O1_Tangent_FamW_rows(v_F_1811_, v_L_1812_, v_tab_1813_, v_x_1814_, v_x_1815_, v_x_1816_);
lean_dec_ref(v_tab_1813_);
lean_dec_ref(v_L_1812_);
lean_dec_ref(v_F_1811_);
return v_res_1817_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Acc_swap(lean_object* v_c_1818_){
_start:
{
uint64_t v_p000_1819_; uint64_t v_p001_1820_; uint64_t v_p010_1821_; uint64_t v_p011_1822_; uint64_t v_p100_1823_; uint64_t v_p101_1824_; uint64_t v_p110_1825_; uint64_t v_p111_1826_; lean_object* v_mass_1827_; lean_object* v___x_1829_; uint8_t v_isShared_1830_; uint8_t v_isSharedCheck_1834_; 
v_p000_1819_ = lean_ctor_get_uint64(v_c_1818_, sizeof(void*)*1);
v_p001_1820_ = lean_ctor_get_uint64(v_c_1818_, sizeof(void*)*1 + 8);
v_p010_1821_ = lean_ctor_get_uint64(v_c_1818_, sizeof(void*)*1 + 16);
v_p011_1822_ = lean_ctor_get_uint64(v_c_1818_, sizeof(void*)*1 + 24);
v_p100_1823_ = lean_ctor_get_uint64(v_c_1818_, sizeof(void*)*1 + 32);
v_p101_1824_ = lean_ctor_get_uint64(v_c_1818_, sizeof(void*)*1 + 40);
v_p110_1825_ = lean_ctor_get_uint64(v_c_1818_, sizeof(void*)*1 + 48);
v_p111_1826_ = lean_ctor_get_uint64(v_c_1818_, sizeof(void*)*1 + 56);
v_mass_1827_ = lean_ctor_get(v_c_1818_, 0);
v_isSharedCheck_1834_ = !lean_is_exclusive(v_c_1818_);
if (v_isSharedCheck_1834_ == 0)
{
v___x_1829_ = v_c_1818_;
v_isShared_1830_ = v_isSharedCheck_1834_;
goto v_resetjp_1828_;
}
else
{
lean_inc(v_mass_1827_);
lean_dec(v_c_1818_);
v___x_1829_ = lean_box(0);
v_isShared_1830_ = v_isSharedCheck_1834_;
goto v_resetjp_1828_;
}
v_resetjp_1828_:
{
lean_object* v___x_1832_; 
if (v_isShared_1830_ == 0)
{
v___x_1832_ = v___x_1829_;
goto v_reusejp_1831_;
}
else
{
lean_object* v_reuseFailAlloc_1833_; 
v_reuseFailAlloc_1833_ = lean_alloc_ctor(0, 1, 64);
lean_ctor_set(v_reuseFailAlloc_1833_, 0, v_mass_1827_);
lean_ctor_set_uint64(v_reuseFailAlloc_1833_, sizeof(void*)*1, v_p000_1819_);
lean_ctor_set_uint64(v_reuseFailAlloc_1833_, sizeof(void*)*1 + 24, v_p011_1822_);
lean_ctor_set_uint64(v_reuseFailAlloc_1833_, sizeof(void*)*1 + 32, v_p100_1823_);
lean_ctor_set_uint64(v_reuseFailAlloc_1833_, sizeof(void*)*1 + 56, v_p111_1826_);
v___x_1832_ = v_reuseFailAlloc_1833_;
goto v_reusejp_1831_;
}
v_reusejp_1831_:
{
lean_ctor_set_uint64(v___x_1832_, sizeof(void*)*1 + 8, v_p010_1821_);
lean_ctor_set_uint64(v___x_1832_, sizeof(void*)*1 + 16, v_p001_1820_);
lean_ctor_set_uint64(v___x_1832_, sizeof(void*)*1 + 40, v_p110_1825_);
lean_ctor_set_uint64(v___x_1832_, sizeof(void*)*1 + 48, v_p101_1824_);
return v___x_1832_;
}
}
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Acc_paid(lean_object* v_c_1835_, uint64_t v_need_1836_){
_start:
{
uint64_t v_p000_1837_; uint64_t v_p001_1838_; uint64_t v_p010_1839_; uint64_t v_p011_1840_; uint64_t v_p100_1841_; uint64_t v_p101_1842_; uint64_t v_p110_1843_; uint64_t v_p111_1844_; lean_object* v_mass_1845_; lean_object* v___x_1846_; uint8_t v___x_1847_; 
v_p000_1837_ = lean_ctor_get_uint64(v_c_1835_, sizeof(void*)*1);
v_p001_1838_ = lean_ctor_get_uint64(v_c_1835_, sizeof(void*)*1 + 8);
v_p010_1839_ = lean_ctor_get_uint64(v_c_1835_, sizeof(void*)*1 + 16);
v_p011_1840_ = lean_ctor_get_uint64(v_c_1835_, sizeof(void*)*1 + 24);
v_p100_1841_ = lean_ctor_get_uint64(v_c_1835_, sizeof(void*)*1 + 32);
v_p101_1842_ = lean_ctor_get_uint64(v_c_1835_, sizeof(void*)*1 + 40);
v_p110_1843_ = lean_ctor_get_uint64(v_c_1835_, sizeof(void*)*1 + 48);
v_p111_1844_ = lean_ctor_get_uint64(v_c_1835_, sizeof(void*)*1 + 56);
v_mass_1845_ = lean_ctor_get(v_c_1835_, 0);
v___x_1846_ = lean_cstr_to_nat("34359738368");
v___x_1847_ = lean_nat_dec_lt(v_mass_1845_, v___x_1846_);
if (v___x_1847_ == 0)
{
return v___x_1847_;
}
else
{
uint8_t v___x_1848_; 
v___x_1848_ = lean_int64_dec_le(v_need_1836_, v_p000_1837_);
if (v___x_1848_ == 0)
{
return v___x_1848_;
}
else
{
uint8_t v___x_1849_; 
v___x_1849_ = lean_int64_dec_le(v_need_1836_, v_p001_1838_);
if (v___x_1849_ == 0)
{
return v___x_1849_;
}
else
{
uint8_t v___x_1850_; 
v___x_1850_ = lean_int64_dec_le(v_need_1836_, v_p010_1839_);
if (v___x_1850_ == 0)
{
return v___x_1850_;
}
else
{
uint8_t v___x_1851_; 
v___x_1851_ = lean_int64_dec_le(v_need_1836_, v_p011_1840_);
if (v___x_1851_ == 0)
{
return v___x_1851_;
}
else
{
uint8_t v___x_1852_; 
v___x_1852_ = lean_int64_dec_le(v_need_1836_, v_p100_1841_);
if (v___x_1852_ == 0)
{
return v___x_1852_;
}
else
{
uint8_t v___x_1853_; 
v___x_1853_ = lean_int64_dec_le(v_need_1836_, v_p101_1842_);
if (v___x_1853_ == 0)
{
return v___x_1853_;
}
else
{
uint8_t v___x_1854_; 
v___x_1854_ = lean_int64_dec_le(v_need_1836_, v_p110_1843_);
if (v___x_1854_ == 0)
{
return v___x_1854_;
}
else
{
uint8_t v___x_1855_; 
v___x_1855_ = lean_int64_dec_le(v_need_1836_, v_p111_1844_);
return v___x_1855_;
}
}
}
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Acc_paid___boxed(lean_object* v_c_1856_, lean_object* v_need_1857_){
_start:
{
uint64_t v_need_boxed_1858_; uint8_t v_res_1859_; lean_object* v_r_1860_; 
v_need_boxed_1858_ = lean_unbox_uint64(v_need_1857_);
lean_dec_ref(v_need_1857_);
v_res_1859_ = lp_SqPack_SqPack_O1_Tangent_Acc_paid(v_c_1856_, v_need_boxed_1858_);
lean_dec_ref(v_c_1856_);
v_r_1860_ = lean_box(v_res_1859_);
return v_r_1860_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0(void){
_start:
{
lean_object* v___x_1861_; uint64_t v___x_1862_; 
v___x_1861_ = lean_unsigned_to_nat(1u);
v___x_1862_ = lean_int64_of_nat(v___x_1861_);
return v___x_1862_;
}
}
static uint64_t _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__1(void){
_start:
{
uint64_t v___x_1863_; uint64_t v___x_1864_; 
v___x_1863_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0);
v___x_1864_ = lean_int64_neg(v___x_1863_);
return v___x_1864_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__2(void){
_start:
{
lean_object* v___x_1865_; uint64_t v___x_1866_; lean_object* v___x_1867_; 
v___x_1865_ = lean_unsigned_to_nat(0u);
v___x_1866_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_endW___closed__1, &lp_SqPack_SqPack_O1_Tangent_endW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_endW___closed__1);
v___x_1867_ = lean_alloc_ctor(0, 1, 64);
lean_ctor_set(v___x_1867_, 0, v___x_1865_);
lean_ctor_set_uint64(v___x_1867_, sizeof(void*)*1, v___x_1866_);
lean_ctor_set_uint64(v___x_1867_, sizeof(void*)*1 + 8, v___x_1866_);
lean_ctor_set_uint64(v___x_1867_, sizeof(void*)*1 + 16, v___x_1866_);
lean_ctor_set_uint64(v___x_1867_, sizeof(void*)*1 + 24, v___x_1866_);
lean_ctor_set_uint64(v___x_1867_, sizeof(void*)*1 + 32, v___x_1866_);
lean_ctor_set_uint64(v___x_1867_, sizeof(void*)*1 + 40, v___x_1866_);
lean_ctor_set_uint64(v___x_1867_, sizeof(void*)*1 + 48, v___x_1866_);
lean_ctor_set_uint64(v___x_1867_, sizeof(void*)*1 + 56, v___x_1866_);
return v___x_1867_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__3(void){
_start:
{
lean_object* v___x_1868_; lean_object* v___x_1869_; 
v___x_1868_ = lean_unsigned_to_nat(1048576u);
v___x_1869_ = lean_nat_to_int(v___x_1868_);
return v___x_1869_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW(lean_object* v_T_1870_, lean_object* v_W_1871_, lean_object* v_t_1872_, lean_object* v_c_1873_, lean_object* v_A_1874_, lean_object* v_D_1875_, lean_object* v_x0_1876_, lean_object* v_x1_1877_, lean_object* v_y0_1878_, lean_object* v_y1_1879_){
_start:
{
lean_object* v_S_1880_; lean_object* v_ray_1881_; lean_object* v_b_1882_; lean_object* v_R_1883_; lean_object* v_m0_1884_; lean_object* v_m1_1885_; lean_object* v_h_1886_; uint8_t v_low_1887_; lean_object* v___x_1888_; lean_object* v_w0_1889_; lean_object* v_side_1890_; lean_object* v_w1_1891_; lean_object* v_side_1892_; lean_object* v_P_1893_; lean_object* v_w_1894_; lean_object* v_one_1895_; lean_object* v_V_1896_; lean_object* v_H_1897_; uint8_t v___x_1898_; 
v_S_1880_ = lean_ctor_get(v_T_1870_, 0);
lean_inc_ref(v_S_1880_);
v_ray_1881_ = lean_ctor_get(v_T_1870_, 1);
v_b_1882_ = lean_ctor_get(v_S_1880_, 0);
v_R_1883_ = lean_ctor_get(v_S_1880_, 1);
lean_inc_ref(v_R_1883_);
v_m0_1884_ = lean_ctor_get(v_t_1872_, 0);
v_m1_1885_ = lean_ctor_get(v_t_1872_, 1);
v_h_1886_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_1882_);
lean_inc_ref(v_T_1870_);
v_low_1887_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_low(v_T_1870_, v_t_1872_);
lean_inc(v_ray_1881_);
v___x_1888_ = lean_nat_to_int(v_ray_1881_);
v_w0_1889_ = lp_SqPack_SqPack_O1_Tangent_shadeOf(v_h_1886_, v_c_1873_, v___x_1888_, v_low_1887_, v_m0_1884_);
v_side_1890_ = lean_ctor_get(v_w0_1889_, 0);
lean_inc(v_side_1890_);
v_w1_1891_ = lp_SqPack_SqPack_O1_Tangent_shadeOf(v_h_1886_, v_c_1873_, v___x_1888_, v_low_1887_, v_m1_1885_);
lean_dec(v___x_1888_);
v_side_1892_ = lean_ctor_get(v_w1_1891_, 0);
lean_inc(v_side_1892_);
v_P_1893_ = lean_ctor_get(v_b_1882_, 0);
v_w_1894_ = lean_ctor_get(v_b_1882_, 1);
v_one_1895_ = lean_ctor_get(v_b_1882_, 3);
lean_inc(v_one_1895_);
v_V_1896_ = lean_ctor_get(v_b_1882_, 4);
lean_inc_ref(v_V_1896_);
v_H_1897_ = lean_ctor_get(v_b_1882_, 5);
lean_inc_ref(v_H_1897_);
v___x_1898_ = lp_SqPack_SqPack_O1_Tangent_Turn_ok(v_t_1872_);
if (v___x_1898_ == 0)
{
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_side_1892_);
lean_dec_ref(v_w1_1891_);
lean_dec(v_side_1890_);
lean_dec_ref(v_w0_1889_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
lean_dec_ref(v_T_1870_);
return v___x_1898_;
}
else
{
lean_object* v___x_1899_; lean_object* v___x_1900_; uint8_t v___x_1901_; 
v___x_1899_ = lean_unsigned_to_nat(0u);
v___x_1900_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_turnW___closed__4, &lp_SqPack_SqPack_O1_Tangent_turnW___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_turnW___closed__4);
v___x_1901_ = lean_int_dec_le(v___x_1900_, v_c_1873_);
if (v___x_1901_ == 0)
{
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_side_1892_);
lean_dec_ref(v_w1_1891_);
lean_dec(v_side_1890_);
lean_dec_ref(v_w0_1889_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
lean_dec_ref(v_T_1870_);
return v___x_1901_;
}
else
{
uint8_t v_kind_1902_; lean_object* v_t0_1903_; lean_object* v_t1_1904_; lean_object* v___x_1905_; uint64_t v___x_1906_; lean_object* v_V_1907_; uint64_t v___x_1908_; lean_object* v_H_1909_; lean_object* v___y_1911_; lean_object* v___y_1912_; lean_object* v___y_1913_; lean_object* v___y_1914_; lean_object* v___y_1915_; lean_object* v___y_1926_; lean_object* v___y_1927_; lean_object* v___y_1928_; lean_object* v___y_1929_; lean_object* v___y_1930_; lean_object* v___y_1931_; lean_object* v___y_1932_; lean_object* v___x_1965_; lean_object* v___x_1966_; uint8_t v___x_1967_; 
v_kind_1902_ = lean_ctor_get_uint8(v_A_1874_, sizeof(void*)*1);
v_t0_1903_ = lp_SqPack_SqPack_O1_Tangent_turnW(v_h_1886_, v_t_1872_, v_m0_1884_, v_m1_1885_, v_w0_1889_);
lean_dec_ref(v_w0_1889_);
v_t1_1904_ = lp_SqPack_SqPack_O1_Tangent_turnW(v_h_1886_, v_t_1872_, v_m1_1885_, v_m0_1884_, v_w1_1891_);
lean_dec_ref(v_w1_1891_);
v___x_1905_ = lean_nat_mul(v_P_1893_, v_w_1894_);
v___x_1906_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__0);
lean_inc_ref(v_A_1874_);
lean_inc_ref_n(v_t1_1904_, 2);
lean_inc_ref_n(v_t0_1903_, 2);
v_V_1907_ = lp_SqPack_SqPack_O1_Tangent_famW(v_h_1886_, v_t_1872_, v_t0_1903_, v_t1_1904_, v_side_1890_, v_side_1892_, v_W_1871_, v___x_1905_, v_A_1874_, v_x0_1876_, v_x1_1877_, v_D_1875_, v_y0_1878_, v_y1_1879_, v___x_1906_);
v___x_1908_ = lean_uint64_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__1, &lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__1);
lean_inc_ref(v_D_1875_);
v_H_1909_ = lp_SqPack_SqPack_O1_Tangent_famW(v_h_1886_, v_t_1872_, v_t0_1903_, v_t1_1904_, v_side_1890_, v_side_1892_, v_W_1871_, v___x_1905_, v_D_1875_, v_y0_1878_, v_y1_1879_, v_A_1874_, v_x0_1876_, v_x1_1877_, v___x_1908_);
lean_dec(v___x_1905_);
lean_dec(v_side_1892_);
lean_dec(v_side_1890_);
v___x_1965_ = lean_box(v_kind_1902_);
v___x_1966_ = lean_obj_tag_nat(v___x_1965_);
lean_dec(v___x_1965_);
v___x_1967_ = lean_nat_dec_eq(v___x_1966_, v___x_1899_);
if (v___x_1967_ == 0)
{
uint8_t v_kind_1968_; lean_object* v___x_1969_; lean_object* v___x_1970_; uint8_t v___x_1971_; 
v_kind_1968_ = lean_ctor_get_uint8(v_D_1875_, sizeof(void*)*1);
v___x_1969_ = lean_box(v_kind_1968_);
v___x_1970_ = lean_obj_tag_nat(v___x_1969_);
lean_dec(v___x_1969_);
v___x_1971_ = lean_nat_dec_eq(v___x_1970_, v___x_1899_);
if (v___x_1971_ == 0)
{
goto v___jp_1940_;
}
else
{
goto v___jp_1962_;
}
}
else
{
goto v___jp_1962_;
}
v___jp_1910_:
{
lean_object* v_fst_1916_; lean_object* v_snd_1917_; lean_object* v___x_1918_; lean_object* v___x_1919_; lean_object* v___x_1920_; lean_object* v___x_1921_; lean_object* v___x_1922_; uint64_t v___x_1923_; uint8_t v___x_1924_; 
v_fst_1916_ = lean_ctor_get(v___y_1912_, 0);
lean_inc(v_fst_1916_);
v_snd_1917_ = lean_ctor_get(v___y_1912_, 1);
lean_inc(v_snd_1917_);
lean_dec_ref(v___y_1912_);
v___x_1918_ = lp_SqPack_SqPack_O1_Tangent_Acc_swap(v___y_1914_);
v___x_1919_ = lp_SqPack_SqPack_O1_Tangent_FamW_lines(v_H_1909_, v_H_1897_, v___y_1913_, v___y_1911_, v___x_1918_);
lean_dec_ref(v_H_1897_);
v___x_1920_ = lp_SqPack_SqPack_O1_Tangent_FamW_rows(v_H_1909_, v_R_1883_, v___y_1915_, v_snd_1917_, v_fst_1916_, v___x_1919_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_H_1909_);
v___x_1921_ = lean_unsigned_to_nat(67108864u);
v___x_1922_ = lean_nat_mul(v_one_1895_, v___x_1921_);
lean_dec(v_one_1895_);
v___x_1923_ = lean_int64_of_nat(v___x_1922_);
lean_dec(v___x_1922_);
v___x_1924_ = lp_SqPack_SqPack_O1_Tangent_Acc_paid(v___x_1920_, v___x_1923_);
lean_dec_ref(v___x_1920_);
return v___x_1924_;
}
v___jp_1925_:
{
lean_object* v_fst_1933_; lean_object* v_snd_1934_; lean_object* v___x_1935_; lean_object* v___x_1936_; lean_object* v_p_1937_; 
v_fst_1933_ = lean_ctor_get(v___y_1931_, 0);
lean_inc(v_fst_1933_);
v_snd_1934_ = lean_ctor_get(v___y_1931_, 1);
lean_inc(v_snd_1934_);
lean_dec_ref(v___y_1931_);
v___x_1935_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__2, &lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__2);
v___x_1936_ = lp_SqPack_SqPack_O1_Tangent_FamW_lines(v_V_1907_, v_V_1896_, v___y_1929_, v___y_1930_, v___x_1935_);
lean_dec_ref(v_V_1896_);
v_p_1937_ = lp_SqPack_SqPack_O1_Tangent_FamW_rows(v_V_1907_, v_R_1883_, v___y_1932_, v_snd_1934_, v_fst_1933_, v___x_1936_);
lean_dec_ref(v_V_1907_);
if (v_low_1887_ == 0)
{
lean_object* v_rowHigh_1938_; 
v_rowHigh_1938_ = lean_ctor_get(v_W_1871_, 3);
v___y_1911_ = v___y_1926_;
v___y_1912_ = v___y_1927_;
v___y_1913_ = v___y_1928_;
v___y_1914_ = v_p_1937_;
v___y_1915_ = v_rowHigh_1938_;
goto v___jp_1910_;
}
else
{
lean_object* v_rowLow_1939_; 
v_rowLow_1939_ = lean_ctor_get(v_W_1871_, 2);
v___y_1911_ = v___y_1926_;
v___y_1912_ = v___y_1927_;
v___y_1913_ = v___y_1928_;
v___y_1914_ = v_p_1937_;
v___y_1915_ = v_rowLow_1939_;
goto v___jp_1910_;
}
}
v___jp_1940_:
{
uint8_t v___x_1941_; 
v___x_1941_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_zone(v_T_1870_, v_t_1872_, v_A_1874_, v_D_1875_);
if (v___x_1941_ == 0)
{
lean_dec_ref(v_H_1909_);
lean_dec_ref(v_V_1907_);
lean_dec_ref(v_t1_1904_);
lean_dec_ref(v_t0_1903_);
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
return v___x_1941_;
}
else
{
uint8_t v_ok_1942_; 
v_ok_1942_ = lean_ctor_get_uint8(v_t0_1903_, 104);
lean_dec_ref(v_t0_1903_);
if (v_ok_1942_ == 0)
{
lean_dec_ref(v_H_1909_);
lean_dec_ref(v_V_1907_);
lean_dec_ref(v_t1_1904_);
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
return v_ok_1942_;
}
else
{
uint8_t v_ok_1943_; 
v_ok_1943_ = lean_ctor_get_uint8(v_t1_1904_, 104);
lean_dec_ref(v_t1_1904_);
if (v_ok_1943_ == 0)
{
lean_dec_ref(v_H_1909_);
lean_dec_ref(v_V_1907_);
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
return v_ok_1943_;
}
else
{
uint8_t v_ok_1944_; 
v_ok_1944_ = lean_ctor_get_uint8(v_V_1907_, sizeof(void*)*10 + 177);
if (v_ok_1944_ == 0)
{
lean_dec_ref(v_H_1909_);
lean_dec_ref(v_V_1907_);
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
return v_ok_1944_;
}
else
{
uint8_t v_ok_1945_; 
v_ok_1945_ = lean_ctor_get_uint8(v_H_1909_, sizeof(void*)*10 + 177);
if (v_ok_1945_ == 0)
{
lean_dec_ref(v_H_1909_);
lean_dec_ref(v_V_1907_);
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
return v_ok_1945_;
}
else
{
lean_object* v_sv_1946_; lean_object* v_fst_1947_; lean_object* v_snd_1948_; lean_object* v_count_1949_; lean_object* v___x_1950_; uint8_t v___x_1951_; 
lean_inc_ref(v_V_1896_);
v_sv_1946_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_A_1874_, v_V_1896_, v_h_1886_, v_x0_1876_, v_x1_1877_);
v_fst_1947_ = lean_ctor_get(v_sv_1946_, 0);
lean_inc(v_fst_1947_);
v_snd_1948_ = lean_ctor_get(v_sv_1946_, 1);
lean_inc(v_snd_1948_);
lean_dec_ref(v_sv_1946_);
v_count_1949_ = lean_ctor_get(v_V_1896_, 0);
v___x_1950_ = lean_nat_add(v_fst_1947_, v_snd_1948_);
v___x_1951_ = lean_nat_dec_le(v___x_1950_, v_count_1949_);
lean_dec(v___x_1950_);
if (v___x_1951_ == 0)
{
lean_dec(v_snd_1948_);
lean_dec(v_fst_1947_);
lean_dec_ref(v_H_1909_);
lean_dec_ref(v_V_1907_);
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
return v___x_1951_;
}
else
{
lean_object* v_sh_1952_; lean_object* v_fst_1953_; lean_object* v_snd_1954_; lean_object* v_count_1955_; lean_object* v___x_1956_; uint8_t v___x_1957_; 
lean_inc_ref(v_H_1897_);
v_sh_1952_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_D_1875_, v_H_1897_, v_h_1886_, v_y0_1878_, v_y1_1879_);
lean_dec(v_h_1886_);
v_fst_1953_ = lean_ctor_get(v_sh_1952_, 0);
lean_inc(v_fst_1953_);
v_snd_1954_ = lean_ctor_get(v_sh_1952_, 1);
lean_inc(v_snd_1954_);
lean_dec_ref(v_sh_1952_);
v_count_1955_ = lean_ctor_get(v_H_1897_, 0);
v___x_1956_ = lean_nat_add(v_fst_1953_, v_snd_1954_);
v___x_1957_ = lean_nat_dec_le(v___x_1956_, v_count_1955_);
lean_dec(v___x_1956_);
if (v___x_1957_ == 0)
{
lean_dec(v_snd_1954_);
lean_dec(v_fst_1953_);
lean_dec(v_snd_1948_);
lean_dec(v_fst_1947_);
lean_dec_ref(v_H_1909_);
lean_dec_ref(v_V_1907_);
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
return v___x_1957_;
}
else
{
lean_object* v_rv_1958_; lean_object* v_rh_1959_; 
lean_inc_ref(v_S_1880_);
v_rv_1958_ = lp_SqPack_SqPack_O1_Tangent_Shelf_span(v_S_1880_, v_A_1874_, v_x0_1876_, v_x1_1877_);
lean_dec_ref(v_A_1874_);
v_rh_1959_ = lp_SqPack_SqPack_O1_Tangent_Shelf_span(v_S_1880_, v_D_1875_, v_y0_1878_, v_y1_1879_);
lean_dec_ref(v_D_1875_);
if (v_low_1887_ == 0)
{
lean_object* v_colHigh_1960_; 
v_colHigh_1960_ = lean_ctor_get(v_W_1871_, 1);
v___y_1926_ = v_fst_1953_;
v___y_1927_ = v_rh_1959_;
v___y_1928_ = v_snd_1954_;
v___y_1929_ = v_snd_1948_;
v___y_1930_ = v_fst_1947_;
v___y_1931_ = v_rv_1958_;
v___y_1932_ = v_colHigh_1960_;
goto v___jp_1925_;
}
else
{
lean_object* v_colLow_1961_; 
v_colLow_1961_ = lean_ctor_get(v_W_1871_, 0);
v___y_1926_ = v_fst_1953_;
v___y_1927_ = v_rh_1959_;
v___y_1928_ = v_snd_1954_;
v___y_1929_ = v_snd_1948_;
v___y_1930_ = v_fst_1947_;
v___y_1931_ = v_rv_1958_;
v___y_1932_ = v_colLow_1961_;
goto v___jp_1925_;
}
}
}
}
}
}
}
}
}
v___jp_1962_:
{
lean_object* v___x_1963_; uint8_t v___x_1964_; 
v___x_1963_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__3, &lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___closed__3);
v___x_1964_ = lean_int_dec_le(v___x_1963_, v_m0_1884_);
if (v___x_1964_ == 0)
{
lean_dec_ref(v_H_1909_);
lean_dec_ref(v_V_1907_);
lean_dec_ref(v_t1_1904_);
lean_dec_ref(v_t0_1903_);
lean_dec_ref(v_H_1897_);
lean_dec_ref(v_V_1896_);
lean_dec(v_one_1895_);
lean_dec(v_h_1886_);
lean_dec_ref(v_R_1883_);
lean_dec_ref(v_S_1880_);
lean_dec_ref(v_D_1875_);
lean_dec_ref(v_A_1874_);
lean_dec_ref(v_T_1870_);
return v___x_1964_;
}
else
{
goto v___jp_1940_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW___boxed(lean_object* v_T_1972_, lean_object* v_W_1973_, lean_object* v_t_1974_, lean_object* v_c_1975_, lean_object* v_A_1976_, lean_object* v_D_1977_, lean_object* v_x0_1978_, lean_object* v_x1_1979_, lean_object* v_y0_1980_, lean_object* v_y1_1981_){
_start:
{
uint8_t v_res_1982_; lean_object* v_r_1983_; 
v_res_1982_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW(v_T_1972_, v_W_1973_, v_t_1974_, v_c_1975_, v_A_1976_, v_D_1977_, v_x0_1978_, v_x1_1979_, v_y0_1980_, v_y1_1981_);
lean_dec(v_y1_1981_);
lean_dec(v_y0_1980_);
lean_dec(v_x1_1979_);
lean_dec(v_x0_1978_);
lean_dec(v_c_1975_);
lean_dec_ref(v_t_1974_);
lean_dec_ref(v_W_1973_);
v_r_1983_ = lean_box(v_res_1982_);
return v_r_1983_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW(lean_object* v_T_1984_, lean_object* v_W_1985_, lean_object* v_edge_1986_, lean_object* v_A_1987_, lean_object* v_D_1988_, lean_object* v_x_1989_, lean_object* v_x_1990_, lean_object* v_x_1991_, lean_object* v_x_1992_, lean_object* v_x_1993_){
_start:
{
lean_object* v_zero_1994_; uint8_t v_isZero_1995_; 
v_zero_1994_ = lean_unsigned_to_nat(0u);
v_isZero_1995_ = lean_nat_dec_eq(v_x_1989_, v_zero_1994_);
if (v_isZero_1995_ == 1)
{
uint8_t v___x_1996_; 
lean_dec_ref(v_x_1993_);
lean_dec_ref(v_x_1992_);
lean_dec(v_x_1991_);
lean_dec(v_x_1990_);
lean_dec(v_x_1989_);
lean_dec_ref(v_D_1988_);
lean_dec_ref(v_A_1987_);
lean_dec_ref(v_T_1984_);
v___x_1996_ = 0;
return v___x_1996_;
}
else
{
lean_object* v_S_1997_; lean_object* v_b_1998_; lean_object* v_P_1999_; lean_object* v_w_2000_; lean_object* v___x_2001_; lean_object* v___x_2002_; lean_object* v___x_2003_; lean_object* v_u_2004_; lean_object* v_fst_2005_; lean_object* v_snd_2006_; uint8_t v___x_2007_; 
v_S_1997_ = lean_ctor_get(v_T_1984_, 0);
v_b_1998_ = lean_ctor_get(v_S_1997_, 0);
v_P_1999_ = lean_ctor_get(v_b_1998_, 0);
v_w_2000_ = lean_ctor_get(v_b_1998_, 1);
v___x_2001_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_1998_);
v___x_2002_ = lean_nat_mul(v_P_1999_, v_w_2000_);
v___x_2003_ = lean_nat_to_int(v___x_2002_);
v_u_2004_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_A_1987_, v___x_2001_, v_edge_1986_, v___x_2003_, v_x_1990_, v_x_1991_, v_x_1992_);
v_fst_2005_ = lean_ctor_get(v_u_2004_, 0);
v_snd_2006_ = lean_ctor_get(v_u_2004_, 1);
v___x_2007_ = lean_int_dec_lt(v_snd_2006_, v_fst_2005_);
if (v___x_2007_ == 0)
{
lean_object* v_v_2008_; lean_object* v_fst_2009_; lean_object* v_snd_2010_; uint8_t v___x_2011_; 
v_v_2008_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_D_1988_, v___x_2001_, v_edge_1986_, v___x_2003_, v_x_1990_, v_x_1991_, v_x_1993_);
lean_dec(v___x_2003_);
lean_dec(v___x_2001_);
v_fst_2009_ = lean_ctor_get(v_v_2008_, 0);
v_snd_2010_ = lean_ctor_get(v_v_2008_, 1);
v___x_2011_ = lean_int_dec_lt(v_snd_2010_, v_fst_2009_);
if (v___x_2011_ == 0)
{
lean_object* v___x_2012_; lean_object* v___x_2013_; uint8_t v___x_2014_; 
lean_inc(v_x_1991_);
lean_inc(v_x_1990_);
v___x_2012_ = lp_SqPack_SqPack_O1_Tangent_turnOf(v_x_1990_, v_x_1991_);
v___x_2013_ = lp_SqPack_SqPack_O1_Tangent_midC(v_x_1990_, v_x_1991_);
lean_inc_ref(v_D_1988_);
lean_inc_ref(v_A_1987_);
lean_inc_ref(v_T_1984_);
v___x_2014_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_boundW(v_T_1984_, v_W_1985_, v___x_2012_, v___x_2013_, v_A_1987_, v_D_1988_, v_fst_2005_, v_snd_2006_, v_fst_2009_, v_snd_2010_);
lean_dec(v___x_2013_);
lean_dec_ref(v___x_2012_);
if (v___x_2014_ == 0)
{
lean_object* v_one_2015_; lean_object* v_n_2016_; lean_object* v___x_2017_; lean_object* v___x_2018_; uint8_t v___x_2019_; 
v_one_2015_ = lean_unsigned_to_nat(1u);
v_n_2016_ = lean_nat_sub(v_x_1989_, v_one_2015_);
lean_dec(v_x_1989_);
lean_inc(v_P_1999_);
v___x_2017_ = lean_nat_to_int(v_P_1999_);
v___x_2018_ = lp_SqPack_SqPack_O1_Tangent_pick(v___x_2017_, v_A_1987_, v_D_1988_, v_x_1990_, v_x_1991_, v_u_2004_, v_v_2008_);
lean_dec(v___x_2017_);
v___x_2019_ = lean_nat_dec_eq(v___x_2018_, v_zero_1994_);
if (v___x_2019_ == 0)
{
uint8_t v___x_2020_; 
v___x_2020_ = lean_nat_dec_eq(v___x_2018_, v_one_2015_);
if (v___x_2020_ == 0)
{
lean_object* v___x_2022_; uint8_t v_isShared_2023_; uint8_t v_isSharedCheck_2035_; 
lean_inc(v_snd_2010_);
lean_inc(v_fst_2009_);
v_isSharedCheck_2035_ = !lean_is_exclusive(v_v_2008_);
if (v_isSharedCheck_2035_ == 0)
{
lean_object* v_unused_2036_; lean_object* v_unused_2037_; 
v_unused_2036_ = lean_ctor_get(v_v_2008_, 1);
lean_dec(v_unused_2036_);
v_unused_2037_ = lean_ctor_get(v_v_2008_, 0);
lean_dec(v_unused_2037_);
v___x_2022_ = v_v_2008_;
v_isShared_2023_ = v_isSharedCheck_2035_;
goto v_resetjp_2021_;
}
else
{
lean_dec(v_v_2008_);
v___x_2022_ = lean_box(0);
v_isShared_2023_ = v_isSharedCheck_2035_;
goto v_resetjp_2021_;
}
v_resetjp_2021_:
{
lean_object* v___x_2024_; uint8_t v___x_2025_; 
v___x_2024_ = lean_unsigned_to_nat(2u);
v___x_2025_ = lean_nat_dec_eq(v___x_2018_, v___x_2024_);
lean_dec(v___x_2018_);
if (v___x_2025_ == 0)
{
lean_del_object(v___x_2022_);
lean_dec(v_n_2016_);
lean_dec(v_snd_2010_);
lean_dec(v_fst_2009_);
lean_dec_ref(v_u_2004_);
lean_dec(v_x_1991_);
lean_dec(v_x_1990_);
lean_dec_ref(v_D_1988_);
lean_dec_ref(v_A_1987_);
lean_dec_ref(v_T_1984_);
return v___x_2014_;
}
else
{
lean_object* v___x_2026_; lean_object* v___x_2027_; lean_object* v___x_2028_; lean_object* v___x_2030_; 
v___x_2026_ = lean_int_add(v_fst_2009_, v_snd_2010_);
v___x_2027_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3);
v___x_2028_ = lean_int_ediv(v___x_2026_, v___x_2027_);
lean_dec(v___x_2026_);
lean_inc(v___x_2028_);
if (v_isShared_2023_ == 0)
{
lean_ctor_set(v___x_2022_, 1, v___x_2028_);
v___x_2030_ = v___x_2022_;
goto v_reusejp_2029_;
}
else
{
lean_object* v_reuseFailAlloc_2034_; 
v_reuseFailAlloc_2034_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2034_, 0, v_fst_2009_);
lean_ctor_set(v_reuseFailAlloc_2034_, 1, v___x_2028_);
v___x_2030_ = v_reuseFailAlloc_2034_;
goto v_reusejp_2029_;
}
v_reusejp_2029_:
{
uint8_t v___x_2031_; 
lean_inc_ref(v_u_2004_);
lean_inc(v_x_1991_);
lean_inc(v_x_1990_);
lean_inc(v_n_2016_);
lean_inc_ref(v_D_1988_);
lean_inc_ref(v_A_1987_);
lean_inc_ref(v_T_1984_);
v___x_2031_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW(v_T_1984_, v_W_1985_, v_edge_1986_, v_A_1987_, v_D_1988_, v_n_2016_, v_x_1990_, v_x_1991_, v_u_2004_, v___x_2030_);
if (v___x_2031_ == 0)
{
lean_dec(v___x_2028_);
lean_dec(v_n_2016_);
lean_dec(v_snd_2010_);
lean_dec_ref(v_u_2004_);
lean_dec(v_x_1991_);
lean_dec(v_x_1990_);
lean_dec_ref(v_D_1988_);
lean_dec_ref(v_A_1987_);
lean_dec_ref(v_T_1984_);
return v___x_2014_;
}
else
{
lean_object* v___x_2032_; 
v___x_2032_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_2032_, 0, v___x_2028_);
lean_ctor_set(v___x_2032_, 1, v_snd_2010_);
v_x_1989_ = v_n_2016_;
v_x_1992_ = v_u_2004_;
v_x_1993_ = v___x_2032_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_2039_; uint8_t v_isShared_2040_; uint8_t v_isSharedCheck_2050_; 
lean_inc(v_snd_2006_);
lean_inc(v_fst_2005_);
lean_dec(v___x_2018_);
v_isSharedCheck_2050_ = !lean_is_exclusive(v_u_2004_);
if (v_isSharedCheck_2050_ == 0)
{
lean_object* v_unused_2051_; lean_object* v_unused_2052_; 
v_unused_2051_ = lean_ctor_get(v_u_2004_, 1);
lean_dec(v_unused_2051_);
v_unused_2052_ = lean_ctor_get(v_u_2004_, 0);
lean_dec(v_unused_2052_);
v___x_2039_ = v_u_2004_;
v_isShared_2040_ = v_isSharedCheck_2050_;
goto v_resetjp_2038_;
}
else
{
lean_dec(v_u_2004_);
v___x_2039_ = lean_box(0);
v_isShared_2040_ = v_isSharedCheck_2050_;
goto v_resetjp_2038_;
}
v_resetjp_2038_:
{
lean_object* v___x_2041_; lean_object* v___x_2042_; lean_object* v___x_2043_; lean_object* v___x_2045_; 
v___x_2041_ = lean_int_add(v_fst_2005_, v_snd_2006_);
v___x_2042_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3);
v___x_2043_ = lean_int_ediv(v___x_2041_, v___x_2042_);
lean_dec(v___x_2041_);
lean_inc(v___x_2043_);
if (v_isShared_2040_ == 0)
{
lean_ctor_set(v___x_2039_, 1, v___x_2043_);
v___x_2045_ = v___x_2039_;
goto v_reusejp_2044_;
}
else
{
lean_object* v_reuseFailAlloc_2049_; 
v_reuseFailAlloc_2049_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2049_, 0, v_fst_2005_);
lean_ctor_set(v_reuseFailAlloc_2049_, 1, v___x_2043_);
v___x_2045_ = v_reuseFailAlloc_2049_;
goto v_reusejp_2044_;
}
v_reusejp_2044_:
{
uint8_t v___x_2046_; 
lean_inc_ref(v_v_2008_);
lean_inc(v_x_1991_);
lean_inc(v_x_1990_);
lean_inc(v_n_2016_);
lean_inc_ref(v_D_1988_);
lean_inc_ref(v_A_1987_);
lean_inc_ref(v_T_1984_);
v___x_2046_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW(v_T_1984_, v_W_1985_, v_edge_1986_, v_A_1987_, v_D_1988_, v_n_2016_, v_x_1990_, v_x_1991_, v___x_2045_, v_v_2008_);
if (v___x_2046_ == 0)
{
lean_dec(v___x_2043_);
lean_dec(v_n_2016_);
lean_dec_ref(v_v_2008_);
lean_dec(v_snd_2006_);
lean_dec(v_x_1991_);
lean_dec(v_x_1990_);
lean_dec_ref(v_D_1988_);
lean_dec_ref(v_A_1987_);
lean_dec_ref(v_T_1984_);
return v___x_2014_;
}
else
{
lean_object* v___x_2047_; 
v___x_2047_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_2047_, 0, v___x_2043_);
lean_ctor_set(v___x_2047_, 1, v_snd_2006_);
v_x_1989_ = v_n_2016_;
v_x_1992_ = v___x_2047_;
v_x_1993_ = v_v_2008_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_2053_; lean_object* v___x_2054_; lean_object* v___x_2055_; uint8_t v___x_2056_; 
lean_dec(v___x_2018_);
v___x_2053_ = lean_int_add(v_x_1990_, v_x_1991_);
v___x_2054_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3, &lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_heights___closed__3);
v___x_2055_ = lean_int_ediv(v___x_2053_, v___x_2054_);
lean_dec(v___x_2053_);
lean_inc_ref(v_v_2008_);
lean_inc_ref(v_u_2004_);
lean_inc(v___x_2055_);
lean_inc(v_n_2016_);
lean_inc_ref(v_D_1988_);
lean_inc_ref(v_A_1987_);
lean_inc_ref(v_T_1984_);
v___x_2056_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW(v_T_1984_, v_W_1985_, v_edge_1986_, v_A_1987_, v_D_1988_, v_n_2016_, v_x_1990_, v___x_2055_, v_u_2004_, v_v_2008_);
if (v___x_2056_ == 0)
{
lean_dec(v___x_2055_);
lean_dec(v_n_2016_);
lean_dec_ref(v_v_2008_);
lean_dec_ref(v_u_2004_);
lean_dec(v_x_1991_);
lean_dec_ref(v_D_1988_);
lean_dec_ref(v_A_1987_);
lean_dec_ref(v_T_1984_);
return v___x_2014_;
}
else
{
v_x_1989_ = v_n_2016_;
v_x_1990_ = v___x_2055_;
v_x_1992_ = v_u_2004_;
v_x_1993_ = v_v_2008_;
goto _start;
}
}
}
else
{
lean_dec_ref(v_v_2008_);
lean_dec_ref(v_u_2004_);
lean_dec(v_x_1991_);
lean_dec(v_x_1990_);
lean_dec(v_x_1989_);
lean_dec_ref(v_D_1988_);
lean_dec_ref(v_A_1987_);
lean_dec_ref(v_T_1984_);
return v___x_2014_;
}
}
else
{
lean_dec_ref(v_v_2008_);
lean_dec_ref(v_u_2004_);
lean_dec(v_x_1991_);
lean_dec(v_x_1990_);
lean_dec(v_x_1989_);
lean_dec_ref(v_D_1988_);
lean_dec_ref(v_A_1987_);
lean_dec_ref(v_T_1984_);
return v___x_2011_;
}
}
else
{
lean_dec_ref(v_u_2004_);
lean_dec(v___x_2003_);
lean_dec(v___x_2001_);
lean_dec_ref(v_x_1993_);
lean_dec(v_x_1991_);
lean_dec(v_x_1990_);
lean_dec(v_x_1989_);
lean_dec_ref(v_D_1988_);
lean_dec_ref(v_A_1987_);
lean_dec_ref(v_T_1984_);
return v___x_2007_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW___boxed(lean_object* v_T_2058_, lean_object* v_W_2059_, lean_object* v_edge_2060_, lean_object* v_A_2061_, lean_object* v_D_2062_, lean_object* v_x_2063_, lean_object* v_x_2064_, lean_object* v_x_2065_, lean_object* v_x_2066_, lean_object* v_x_2067_){
_start:
{
uint8_t v_res_2068_; lean_object* v_r_2069_; 
v_res_2068_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW(v_T_2058_, v_W_2059_, v_edge_2060_, v_A_2061_, v_D_2062_, v_x_2063_, v_x_2064_, v_x_2065_, v_x_2066_, v_x_2067_);
lean_dec(v_edge_2060_);
lean_dec_ref(v_W_2059_);
v_r_2069_ = lean_box(v_res_2068_);
return v_r_2069_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_singleW(lean_object* v_T_2070_, lean_object* v_W_2071_, lean_object* v_p_2072_, lean_object* v_k_2073_, lean_object* v_i_2074_, lean_object* v_j_2075_){
_start:
{
lean_object* v_S_2076_; lean_object* v___x_2077_; lean_object* v___x_2078_; 
v_S_2076_ = lean_ctor_get(v_T_2070_, 0);
v___x_2077_ = lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(v_S_2076_, v_p_2072_, v_k_2073_);
v___x_2078_ = l_List_get_x3fInternal___redArg(v___x_2077_, v_i_2074_);
if (lean_obj_tag(v___x_2078_) == 0)
{
uint8_t v___x_2079_; 
lean_dec(v___x_2077_);
lean_dec(v_j_2075_);
lean_dec_ref(v_p_2072_);
lean_dec_ref(v_T_2070_);
v___x_2079_ = 1;
return v___x_2079_;
}
else
{
lean_object* v_val_2080_; lean_object* v___x_2081_; 
v_val_2080_ = lean_ctor_get(v___x_2078_, 0);
lean_inc(v_val_2080_);
lean_dec_ref_known(v___x_2078_, 1);
v___x_2081_ = l_List_get_x3fInternal___redArg(v___x_2077_, v_j_2075_);
lean_dec(v___x_2077_);
if (lean_obj_tag(v___x_2081_) == 0)
{
uint8_t v___x_2082_; 
lean_dec(v_val_2080_);
lean_dec_ref(v_p_2072_);
lean_dec_ref(v_T_2070_);
v___x_2082_ = 1;
return v___x_2082_;
}
else
{
lean_object* v_val_2083_; lean_object* v_edge_2084_; lean_object* v_fuel_2085_; lean_object* v___x_2086_; lean_object* v___x_2087_; lean_object* v___x_2088_; lean_object* v___x_2089_; lean_object* v___x_2090_; lean_object* v___x_2091_; lean_object* v___x_2092_; lean_object* v___x_2093_; lean_object* v___x_2094_; uint8_t v___x_2095_; 
v_val_2083_ = lean_ctor_get(v___x_2081_, 0);
lean_inc(v_val_2083_);
lean_dec_ref_known(v___x_2081_, 1);
v_edge_2084_ = lean_ctor_get(v_p_2072_, 0);
lean_inc_n(v_edge_2084_, 3);
v_fuel_2085_ = lean_ctor_get(v_p_2072_, 2);
lean_inc(v_fuel_2085_);
lean_dec_ref(v_p_2072_);
v___x_2086_ = lean_unsigned_to_nat(1048576u);
v___x_2087_ = lean_nat_mul(v_k_2073_, v___x_2086_);
v___x_2088_ = lean_nat_to_int(v___x_2087_);
v___x_2089_ = lean_unsigned_to_nat(1u);
v___x_2090_ = lean_nat_add(v_k_2073_, v___x_2089_);
v___x_2091_ = lean_nat_mul(v___x_2090_, v___x_2086_);
lean_dec(v___x_2090_);
v___x_2092_ = lean_nat_to_int(v___x_2091_);
v___x_2093_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_2080_, v_edge_2084_);
v___x_2094_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_2083_, v_edge_2084_);
v___x_2095_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_solveW(v_T_2070_, v_W_2071_, v_edge_2084_, v_val_2080_, v_val_2083_, v_fuel_2085_, v___x_2088_, v___x_2092_, v___x_2093_, v___x_2094_);
lean_dec(v_edge_2084_);
return v___x_2095_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_singleW___boxed(lean_object* v_T_2096_, lean_object* v_W_2097_, lean_object* v_p_2098_, lean_object* v_k_2099_, lean_object* v_i_2100_, lean_object* v_j_2101_){
_start:
{
uint8_t v_res_2102_; lean_object* v_r_2103_; 
v_res_2102_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_singleW(v_T_2096_, v_W_2097_, v_p_2098_, v_k_2099_, v_i_2100_, v_j_2101_);
lean_dec(v_k_2099_);
lean_dec_ref(v_W_2097_);
v_r_2103_ = lean_box(v_res_2102_);
return v_r_2103_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf3_sweepW_spec__0(lean_object* v_R_2104_, lean_object* v_r_2105_, lean_object* v___x_2106_, lean_object* v_T_2107_, lean_object* v_W_2108_, lean_object* v_p_2109_, lean_object* v_x_2110_){
_start:
{
if (lean_obj_tag(v_x_2110_) == 0)
{
uint8_t v___x_2111_; 
lean_dec_ref(v_p_2109_);
lean_dec_ref(v_T_2107_);
v___x_2111_ = 1;
return v___x_2111_;
}
else
{
lean_object* v_head_2112_; lean_object* v_tail_2113_; lean_object* v___x_2114_; lean_object* v___x_2115_; lean_object* v___x_2116_; lean_object* v___x_2117_; lean_object* v___x_2118_; uint8_t v___x_2119_; 
v_head_2112_ = lean_ctor_get(v_x_2110_, 0);
v_tail_2113_ = lean_ctor_get(v_x_2110_, 1);
v___x_2114_ = lean_unsigned_to_nat(256u);
v___x_2115_ = lean_nat_mul(v_head_2112_, v_R_2104_);
v___x_2116_ = lean_nat_add(v___x_2115_, v_r_2105_);
lean_dec(v___x_2115_);
v___x_2117_ = lean_nat_div(v___x_2116_, v___x_2106_);
v___x_2118_ = lean_nat_div(v___x_2117_, v___x_2106_);
v___x_2119_ = lean_nat_dec_le(v___x_2114_, v___x_2118_);
if (v___x_2119_ == 0)
{
lean_object* v___x_2120_; lean_object* v___x_2121_; uint8_t v___x_2122_; 
v___x_2120_ = lean_nat_mod(v___x_2117_, v___x_2106_);
lean_dec(v___x_2117_);
v___x_2121_ = lean_nat_mod(v___x_2116_, v___x_2106_);
lean_dec(v___x_2116_);
lean_inc_ref(v_p_2109_);
lean_inc_ref(v_T_2107_);
v___x_2122_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_singleW(v_T_2107_, v_W_2108_, v_p_2109_, v___x_2118_, v___x_2120_, v___x_2121_);
lean_dec(v___x_2118_);
if (v___x_2122_ == 0)
{
lean_dec_ref(v_p_2109_);
lean_dec_ref(v_T_2107_);
return v___x_2122_;
}
else
{
v_x_2110_ = v_tail_2113_;
goto _start;
}
}
else
{
lean_dec(v___x_2118_);
lean_dec(v___x_2117_);
lean_dec(v___x_2116_);
v_x_2110_ = v_tail_2113_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf3_sweepW_spec__0___boxed(lean_object* v_R_2125_, lean_object* v_r_2126_, lean_object* v___x_2127_, lean_object* v_T_2128_, lean_object* v_W_2129_, lean_object* v_p_2130_, lean_object* v_x_2131_){
_start:
{
uint8_t v_res_2132_; lean_object* v_r_2133_; 
v_res_2132_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf3_sweepW_spec__0(v_R_2125_, v_r_2126_, v___x_2127_, v_T_2128_, v_W_2129_, v_p_2130_, v_x_2131_);
lean_dec(v_x_2131_);
lean_dec_ref(v_W_2129_);
lean_dec(v___x_2127_);
lean_dec(v_r_2126_);
lean_dec(v_R_2125_);
v_r_2133_ = lean_box(v_res_2132_);
return v_r_2133_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_sweepW(lean_object* v_T_2134_, lean_object* v_W_2135_, lean_object* v_p_2136_, lean_object* v_R_2137_, lean_object* v_r_2138_){
_start:
{
uint8_t v_good_2139_; 
v_good_2139_ = lean_ctor_get_uint8(v_W_2135_, sizeof(void*)*4 + 16);
if (v_good_2139_ == 0)
{
lean_dec_ref(v_p_2136_);
lean_dec_ref(v_T_2134_);
return v_good_2139_;
}
else
{
lean_object* v_S_2140_; lean_object* v_b_2141_; lean_object* v_P_2142_; lean_object* v_w_2143_; lean_object* v___x_2144_; lean_object* v___x_2145_; lean_object* v___x_2146_; lean_object* v___x_2147_; lean_object* v___x_2148_; lean_object* v___x_2149_; lean_object* v___x_2150_; lean_object* v___x_2151_; lean_object* v___x_2152_; uint8_t v___x_2153_; 
v_S_2140_ = lean_ctor_get(v_T_2134_, 0);
v_b_2141_ = lean_ctor_get(v_S_2140_, 0);
v_P_2142_ = lean_ctor_get(v_b_2141_, 0);
v_w_2143_ = lean_ctor_get(v_b_2141_, 1);
v___x_2144_ = lean_unsigned_to_nat(256u);
v___x_2145_ = lean_nat_mul(v_P_2142_, v_w_2143_);
v___x_2146_ = lean_unsigned_to_nat(1u);
v___x_2147_ = lean_nat_add(v___x_2145_, v___x_2146_);
lean_dec(v___x_2145_);
v___x_2148_ = lean_nat_mul(v___x_2147_, v___x_2147_);
v___x_2149_ = lean_nat_mul(v___x_2144_, v___x_2148_);
lean_dec(v___x_2148_);
v___x_2150_ = lean_nat_div(v___x_2149_, v_R_2137_);
lean_dec(v___x_2149_);
v___x_2151_ = lean_nat_add(v___x_2150_, v___x_2146_);
lean_dec(v___x_2150_);
v___x_2152_ = l_List_range(v___x_2151_);
v___x_2153_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf3_sweepW_spec__0(v_R_2137_, v_r_2138_, v___x_2147_, v_T_2134_, v_W_2135_, v_p_2136_, v___x_2152_);
lean_dec(v___x_2152_);
lean_dec(v___x_2147_);
return v___x_2153_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_sweepW___boxed(lean_object* v_T_2154_, lean_object* v_W_2155_, lean_object* v_p_2156_, lean_object* v_R_2157_, lean_object* v_r_2158_){
_start:
{
uint8_t v_res_2159_; lean_object* v_r_2160_; 
v_res_2159_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_sweepW(v_T_2154_, v_W_2155_, v_p_2156_, v_R_2157_, v_r_2158_);
lean_dec(v_r_2158_);
lean_dec(v_R_2157_);
lean_dec_ref(v_W_2155_);
v_r_2160_ = lean_box(v_res_2159_);
return v_r_2160_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf3_partW(lean_object* v_T_2161_, lean_object* v_p_2162_, lean_object* v_R_2163_, lean_object* v_r_2164_){
_start:
{
lean_object* v___x_2165_; uint8_t v___x_2166_; 
lean_inc_ref(v_T_2161_);
v___x_2165_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_words(v_T_2161_);
v___x_2166_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_sweepW(v_T_2161_, v___x_2165_, v_p_2162_, v_R_2163_, v_r_2164_);
lean_dec_ref(v___x_2165_);
return v___x_2166_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf3_partW___boxed(lean_object* v_T_2167_, lean_object* v_p_2168_, lean_object* v_R_2169_, lean_object* v_r_2170_){
_start:
{
uint8_t v_res_2171_; lean_object* v_r_2172_; 
v_res_2171_ = lp_SqPack_SqPack_O1_Tangent_Shelf3_partW(v_T_2167_, v_p_2168_, v_R_2169_, v_r_2170_);
lean_dec(v_r_2170_);
lean_dec(v_R_2169_);
v_r_2172_ = lean_box(v_res_2171_);
return v_r_2172_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_SqPack_SqPack_O1_SelectorTwoFastCore(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_SqPack_SqPack_O1_SelectorWordCore(uint8_t builtin) {
lean_object * res;
if (_G_initialized) return lean_io_result_mk_ok(lean_box(0));
_G_initialized = true;
lean_initialize_runtime_module();
res = initialize_Init(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Init(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_SqPack_SqPack_O1_SelectorTwoFastCore(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default = _init_lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default();
lean_mark_persistent(lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW_default);
lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW = _init_lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW();
lean_mark_persistent(lp_SqPack_SqPack_O1_Tangent_instInhabitedRowW);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
