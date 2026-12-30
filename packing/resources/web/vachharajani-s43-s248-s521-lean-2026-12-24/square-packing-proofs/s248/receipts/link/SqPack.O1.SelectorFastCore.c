// Lean compiler output
// Module: SqPack.O1.SelectorFastCore
// Imports: public import Init public meta import Init public import SqPack.O1.SelectorRayCore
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
lean_object* lean_nat_to_int(lean_object*);
lean_object* lean_int_sub(lean_object*, lean_object*);
lean_object* lean_int_add(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_highZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_lineSum(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Board_half(lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_low(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_sideZ(lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_diagZ(lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_shadeZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Turn_ok(lean_object*);
uint8_t lean_int_dec_le(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_int_neg(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_span(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
lean_object* l_List_range_x27TR_go(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_List_reverse___redArg(lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_shift(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_height(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_sees(lean_object*, lean_object*, lean_object*);
lean_object* lean_int_mul(lean_object*, lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_gapZ(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_far(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_high(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_pickOf___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_times(lean_object*, lean_object*);
lean_object* lean_int_ediv(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F0(lean_object*, uint8_t);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F1(lean_object*, uint8_t, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q0(lean_object*, uint8_t);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offLowZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offHighZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q1(lean_object*, uint8_t, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_farZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Int_toNat(lean_object*);
uint8_t lean_int_dec_lt(lean_object*, lean_object*);
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_picksOf(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_zone(lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(lean_object*, lean_object*, lean_object*);
lean_object* l_List_get_x3fInternal___redArg(lean_object*, lean_object*);
lean_object* lean_nat_mul(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_cut(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_turnOf(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_midC(lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_pick(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_nat_div(lean_object*, lean_object*);
lean_object* l_List_range(lean_object*);
lean_object* lean_nat_mod(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shadeOf(lean_object*, lean_object*, lean_object*, uint8_t, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shadeOf___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowF(lean_object*, lean_object*, lean_object*, lean_object*, uint8_t, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowF___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__1;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_metF(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_metF___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_useF(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_useF___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_listF_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_listF_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_listF(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_listF___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, uint8_t, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__0(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__0___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__1(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__1___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__4(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__4___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__2(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__2___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__10(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__10___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__3(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__3___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__7(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__7___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__5(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__5___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__14(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__14___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__6(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__6___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, uint8_t, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, uint8_t, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__0 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__0_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__1___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__1 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__1_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__4___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__2 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__2_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__2___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__3 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__3_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__10___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__4 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__4_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__3___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__5 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__5_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__7___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__6 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__6_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__7_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__5___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__7 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__7_value;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_singleF(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_singleF___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partF_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partF_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_partF(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_partF___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0(void){
_start:
{
lean_object* v___x_1_; lean_object* v___x_2_; 
v___x_1_ = lean_unsigned_to_nat(1u);
v___x_2_ = lean_nat_to_int(v___x_1_);
return v___x_2_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shadeOf(lean_object* v_h_3_, lean_object* v_c_4_, lean_object* v_k_5_, uint8_t v_low_6_, lean_object* v_m_7_){
_start:
{
lean_object* v___x_8_; lean_object* v___x_9_; lean_object* v___y_11_; lean_object* v___y_12_; lean_object* v___y_20_; 
v___x_8_ = lp_SqPack_SqPack_O1_Tangent_sideZ(v_h_3_, v_c_4_, v_m_7_);
v___x_9_ = lp_SqPack_SqPack_O1_Tangent_diagZ(v_h_3_, v_c_4_, v_m_7_);
if (v_low_6_ == 0)
{
lean_object* v___x_25_; lean_object* v___x_26_; 
v___x_25_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
v___x_26_ = lean_int_sub(v_k_5_, v___x_25_);
v___y_20_ = v___x_26_;
goto v___jp_19_;
}
else
{
lean_object* v___x_27_; lean_object* v___x_28_; 
v___x_27_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
v___x_28_ = lean_int_add(v_k_5_, v___x_27_);
v___y_20_ = v___x_28_;
goto v___jp_19_;
}
v___jp_10_:
{
lean_object* v___x_13_; lean_object* v___x_14_; lean_object* v___x_15_; lean_object* v___x_16_; lean_object* v___x_17_; lean_object* v___x_18_; 
v___x_13_ = lp_SqPack_SqPack_O1_Tangent_shadeZ(v_h_3_, v_c_4_, v___y_11_, v___y_12_, v_m_7_);
lean_dec(v___y_12_);
lean_dec(v___y_11_);
v___x_14_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
v___x_15_ = lean_int_add(v_k_5_, v___x_14_);
v___x_16_ = lean_int_sub(v_k_5_, v___x_14_);
v___x_17_ = lp_SqPack_SqPack_O1_Tangent_shadeZ(v_h_3_, v_c_4_, v___x_15_, v___x_16_, v_m_7_);
lean_dec(v___x_16_);
lean_dec(v___x_15_);
v___x_18_ = lean_alloc_ctor(0, 4, 0);
lean_ctor_set(v___x_18_, 0, v___x_8_);
lean_ctor_set(v___x_18_, 1, v___x_9_);
lean_ctor_set(v___x_18_, 2, v___x_13_);
lean_ctor_set(v___x_18_, 3, v___x_17_);
return v___x_18_;
}
v___jp_19_:
{
if (v_low_6_ == 0)
{
lean_object* v___x_21_; lean_object* v___x_22_; 
v___x_21_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
v___x_22_ = lean_int_add(v_k_5_, v___x_21_);
v___y_11_ = v___y_20_;
v___y_12_ = v___x_22_;
goto v___jp_10_;
}
else
{
lean_object* v___x_23_; lean_object* v___x_24_; 
v___x_23_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
v___x_24_ = lean_int_sub(v___x_23_, v_k_5_);
v___y_11_ = v___y_20_;
v___y_12_ = v___x_24_;
goto v___jp_10_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shadeOf___boxed(lean_object* v_h_29_, lean_object* v_c_30_, lean_object* v_k_31_, lean_object* v_low_32_, lean_object* v_m_33_){
_start:
{
uint8_t v_low_boxed_34_; lean_object* v_res_35_; 
v_low_boxed_34_ = lean_unbox(v_low_32_);
v_res_35_ = lp_SqPack_SqPack_O1_Tangent_shadeOf(v_h_29_, v_c_30_, v_k_31_, v_low_boxed_34_, v_m_33_);
lean_dec(v_m_33_);
lean_dec(v_k_31_);
lean_dec(v_c_30_);
lean_dec(v_h_29_);
return v_res_35_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0(void){
_start:
{
lean_object* v___x_36_; lean_object* v___x_37_; 
v___x_36_ = lean_unsigned_to_nat(0u);
v___x_37_ = lean_nat_to_int(v___x_36_);
return v___x_37_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowF(lean_object* v_A_38_, lean_object* v_h_39_, lean_object* v_t_40_, lean_object* v_k_41_, uint8_t v_low_42_, lean_object* v_w_43_, lean_object* v_m_44_, lean_object* v_m_x27_45_, lean_object* v_n_46_, lean_object* v_side_47_, lean_object* v_v_48_, lean_object* v_x_49_){
_start:
{
lean_object* v___y_51_; lean_object* v___y_52_; lean_object* v___y_55_; lean_object* v___y_56_; lean_object* v___y_57_; lean_object* v___y_60_; lean_object* v___y_61_; lean_object* v___y_62_; lean_object* v___y_63_; lean_object* v___y_66_; lean_object* v___y_67_; lean_object* v___y_68_; lean_object* v___y_69_; lean_object* v___y_70_; lean_object* v___y_71_; lean_object* v___y_72_; lean_object* v___y_82_; lean_object* v___y_83_; lean_object* v___y_84_; lean_object* v___y_85_; lean_object* v_e_96_; lean_object* v_f_97_; lean_object* v_q_98_; lean_object* v___x_112_; uint8_t v___x_113_; 
v_e_96_ = lean_ctor_get(v_x_49_, 0);
v_f_97_ = lean_ctor_get(v_x_49_, 1);
v_q_98_ = lean_ctor_get(v_x_49_, 2);
v___x_112_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0);
v___x_113_ = lean_int_dec_eq(v_f_97_, v___x_112_);
if (v___x_113_ == 0)
{
goto v___jp_99_;
}
else
{
uint8_t v___x_114_; 
v___x_114_ = lean_int_dec_eq(v_q_98_, v___x_112_);
if (v___x_114_ == 0)
{
goto v___jp_99_;
}
else
{
lean_object* v_side_115_; lean_object* v_diag_116_; lean_object* v___x_117_; lean_object* v___y_119_; lean_object* v___x_121_; lean_object* v___x_122_; uint8_t v___x_123_; 
v_side_115_ = lean_ctor_get(v_w_43_, 0);
lean_inc(v_side_115_);
v_diag_116_ = lean_ctor_get(v_w_43_, 1);
lean_inc(v_diag_116_);
lean_dec_ref(v_w_43_);
v___x_117_ = lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ(v_A_38_, v_h_39_, v_t_40_, v_m_44_, v_m_x27_45_, v_n_46_, v_side_47_, v_v_48_, v_e_96_);
v___x_121_ = lp_SqPack_SqPack_O1_Tangent_Axis_farZ(v_A_38_, v_h_39_, v_m_44_, v_n_46_, v_side_47_, v_v_48_, v_e_96_);
v___x_122_ = lean_int_sub(v_diag_116_, v___x_121_);
lean_dec(v___x_121_);
lean_dec(v_diag_116_);
v___x_123_ = lean_int_dec_le(v_side_115_, v___x_122_);
if (v___x_123_ == 0)
{
lean_dec(v_side_115_);
v___y_119_ = v___x_122_;
goto v___jp_118_;
}
else
{
lean_dec(v___x_122_);
v___y_119_ = v_side_115_;
goto v___jp_118_;
}
v___jp_118_:
{
uint8_t v___x_120_; 
v___x_120_ = lean_int_dec_le(v___x_117_, v___y_119_);
if (v___x_120_ == 0)
{
lean_dec(v___x_117_);
return v___y_119_;
}
else
{
lean_dec(v___y_119_);
return v___x_117_;
}
}
}
}
v___jp_50_:
{
uint8_t v___x_53_; 
v___x_53_ = lean_int_dec_le(v___y_51_, v___y_52_);
if (v___x_53_ == 0)
{
lean_dec(v___y_51_);
return v___y_52_;
}
else
{
lean_dec(v___y_52_);
return v___y_51_;
}
}
v___jp_54_:
{
uint8_t v___x_58_; 
v___x_58_ = lean_int_dec_le(v___y_55_, v___y_57_);
if (v___x_58_ == 0)
{
lean_dec(v___y_55_);
v___y_51_ = v___y_56_;
v___y_52_ = v___y_57_;
goto v___jp_50_;
}
else
{
lean_dec(v___y_57_);
v___y_51_ = v___y_56_;
v___y_52_ = v___y_55_;
goto v___jp_50_;
}
}
v___jp_59_:
{
uint8_t v___x_64_; 
v___x_64_ = lean_int_dec_le(v___y_60_, v___y_63_);
if (v___x_64_ == 0)
{
lean_dec(v___y_60_);
v___y_55_ = v___y_61_;
v___y_56_ = v___y_62_;
v___y_57_ = v___y_63_;
goto v___jp_54_;
}
else
{
lean_dec(v___y_63_);
v___y_55_ = v___y_61_;
v___y_56_ = v___y_62_;
v___y_57_ = v___y_60_;
goto v___jp_54_;
}
}
v___jp_65_:
{
lean_object* v___x_73_; lean_object* v___x_74_; lean_object* v___x_75_; lean_object* v___x_76_; lean_object* v___x_77_; lean_object* v___x_78_; lean_object* v___x_79_; uint8_t v___x_80_; 
v___x_73_ = lean_int_mul(v_k_41_, v___y_66_);
lean_dec(v___y_66_);
v___x_74_ = lean_int_add(v___y_71_, v___x_73_);
lean_dec(v___x_73_);
lean_dec(v___y_71_);
v___x_75_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v_x_49_, v_k_41_);
v___x_76_ = lean_int_sub(v___x_74_, v___x_75_);
lean_dec(v___x_74_);
v___x_77_ = lean_int_mul(v_k_41_, v___y_67_);
lean_dec(v___y_67_);
v___x_78_ = lean_int_sub(v___y_68_, v___x_77_);
lean_dec(v___x_77_);
lean_dec(v___y_68_);
v___x_79_ = lean_int_add(v___x_78_, v___x_75_);
lean_dec(v___x_75_);
lean_dec(v___x_78_);
v___x_80_ = lean_int_dec_le(v___x_76_, v___x_79_);
if (v___x_80_ == 0)
{
lean_dec(v___x_76_);
v___y_60_ = v___y_72_;
v___y_61_ = v___y_69_;
v___y_62_ = v___y_70_;
v___y_63_ = v___x_79_;
goto v___jp_59_;
}
else
{
lean_dec(v___x_79_);
v___y_60_ = v___y_72_;
v___y_61_ = v___y_69_;
v___y_62_ = v___y_70_;
v___y_63_ = v___x_76_;
goto v___jp_59_;
}
}
v___jp_81_:
{
lean_object* v_out_86_; lean_object* v_inn_87_; lean_object* v___x_88_; lean_object* v___x_89_; lean_object* v___x_90_; lean_object* v___x_91_; lean_object* v___x_92_; lean_object* v___x_93_; lean_object* v___x_94_; uint8_t v___x_95_; 
v_out_86_ = lean_ctor_get(v_w_43_, 2);
lean_inc(v_out_86_);
v_inn_87_ = lean_ctor_get(v_w_43_, 3);
lean_inc(v_inn_87_);
lean_dec_ref(v_w_43_);
v___x_88_ = lp_SqPack_SqPack_O1_Tangent_Bend_far(v_x_49_, v_k_41_);
v___x_89_ = lean_int_sub(v___y_82_, v___x_88_);
v___x_90_ = lean_int_add(v_out_86_, v___x_89_);
lean_dec(v___x_89_);
v___x_91_ = lean_int_ediv(v___x_90_, v_k_41_);
lean_dec(v___x_90_);
v___x_92_ = lean_int_sub(v___y_83_, v___x_88_);
lean_dec(v___x_88_);
v___x_93_ = lean_int_sub(v_inn_87_, v___x_92_);
lean_dec(v___x_92_);
v___x_94_ = lean_int_ediv(v___x_93_, v_k_41_);
lean_dec(v___x_93_);
v___x_95_ = lean_int_dec_le(v___x_91_, v___x_94_);
if (v___x_95_ == 0)
{
lean_dec(v___x_91_);
v___y_66_ = v___y_82_;
v___y_67_ = v___y_83_;
v___y_68_ = v_out_86_;
v___y_69_ = v___y_85_;
v___y_70_ = v___y_84_;
v___y_71_ = v_inn_87_;
v___y_72_ = v___x_94_;
goto v___jp_65_;
}
else
{
lean_dec(v___x_94_);
v___y_66_ = v___y_82_;
v___y_67_ = v___y_83_;
v___y_68_ = v_out_86_;
v___y_69_ = v___y_85_;
v___y_70_ = v___y_84_;
v___y_71_ = v_inn_87_;
v___y_72_ = v___x_91_;
goto v___jp_65_;
}
}
v___jp_99_:
{
lean_object* v___x_100_; lean_object* v_side_101_; lean_object* v_diag_102_; lean_object* v___x_103_; lean_object* v___x_104_; lean_object* v_lo_105_; lean_object* v_hi_106_; lean_object* v___x_107_; lean_object* v___x_108_; lean_object* v___x_109_; lean_object* v___x_110_; uint8_t v___x_111_; 
v___x_100_ = lp_SqPack_SqPack_O1_Tangent_Bend_F0(v_x_49_, v_low_42_);
v_side_101_ = lean_ctor_get(v_w_43_, 0);
v_diag_102_ = lean_ctor_get(v_w_43_, 1);
v___x_103_ = lp_SqPack_SqPack_O1_Tangent_Bend_F1(v_x_49_, v_low_42_, v_k_41_);
v___x_104_ = lp_SqPack_SqPack_O1_Tangent_Bend_Q0(v_x_49_, v_low_42_);
v_lo_105_ = lp_SqPack_SqPack_O1_Tangent_Axis_offLowZ(v_A_38_, v_h_39_, v_m_44_, v_n_46_, v_side_47_, v_v_48_);
v_hi_106_ = lp_SqPack_SqPack_O1_Tangent_Axis_offHighZ(v_A_38_, v_h_39_, v_m_44_, v_n_46_, v_side_47_, v_v_48_);
v___x_107_ = lp_SqPack_SqPack_O1_Tangent_Bend_Q1(v_x_49_, v_low_42_, v_k_41_);
v___x_108_ = lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2(v_A_38_, v_h_39_, v_t_40_, v_m_44_, v_m_x27_45_, v_n_46_, v_side_47_, v_v_48_, v___x_100_, v___x_103_, v___x_104_, v___x_107_);
lean_dec(v___x_107_);
lean_dec(v___x_104_);
lean_dec(v___x_103_);
lean_dec(v___x_100_);
v___x_109_ = lp_SqPack_SqPack_O1_Tangent_Axis_farZ(v_A_38_, v_h_39_, v_m_44_, v_n_46_, v_side_47_, v_v_48_, v_e_96_);
v___x_110_ = lean_int_sub(v_diag_102_, v___x_109_);
lean_dec(v___x_109_);
v___x_111_ = lean_int_dec_le(v_side_101_, v___x_110_);
if (v___x_111_ == 0)
{
v___y_82_ = v_lo_105_;
v___y_83_ = v_hi_106_;
v___y_84_ = v___x_108_;
v___y_85_ = v___x_110_;
goto v___jp_81_;
}
else
{
lean_dec(v___x_110_);
lean_inc(v_side_101_);
v___y_82_ = v_lo_105_;
v___y_83_ = v_hi_106_;
v___y_84_ = v___x_108_;
v___y_85_ = v_side_101_;
goto v___jp_81_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowF___boxed(lean_object* v_A_124_, lean_object* v_h_125_, lean_object* v_t_126_, lean_object* v_k_127_, lean_object* v_low_128_, lean_object* v_w_129_, lean_object* v_m_130_, lean_object* v_m_x27_131_, lean_object* v_n_132_, lean_object* v_side_133_, lean_object* v_v_134_, lean_object* v_x_135_){
_start:
{
uint8_t v_low_boxed_136_; lean_object* v_res_137_; 
v_low_boxed_136_ = lean_unbox(v_low_128_);
v_res_137_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_124_, v_h_125_, v_t_126_, v_k_127_, v_low_boxed_136_, v_w_129_, v_m_130_, v_m_x27_131_, v_n_132_, v_side_133_, v_v_134_, v_x_135_);
lean_dec_ref(v_x_135_);
lean_dec(v_v_134_);
lean_dec(v_side_133_);
lean_dec(v_n_132_);
lean_dec(v_m_x27_131_);
lean_dec(v_m_130_);
lean_dec(v_k_127_);
lean_dec_ref(v_t_126_);
lean_dec(v_h_125_);
lean_dec_ref(v_A_124_);
return v_res_137_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0(void){
_start:
{
lean_object* v___x_138_; lean_object* v___x_139_; 
v___x_138_ = lean_unsigned_to_nat(1073741824u);
v___x_139_ = lean_nat_to_int(v___x_138_);
return v___x_139_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__1(void){
_start:
{
lean_object* v___x_140_; lean_object* v___x_141_; 
v___x_140_ = lean_unsigned_to_nat(16384u);
v___x_141_ = lean_nat_to_int(v___x_140_);
return v___x_141_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_metF(lean_object* v_A_142_, lean_object* v_h_143_, lean_object* v_m1_144_, lean_object* v_n_145_, lean_object* v_side_146_, lean_object* v_v_147_, lean_object* v_s_148_){
_start:
{
uint8_t v_kind_149_; 
v_kind_149_ = lean_ctor_get_uint8(v_A_142_, sizeof(void*)*1);
switch(v_kind_149_)
{
case 0:
{
lean_object* v___x_150_; lean_object* v___x_151_; lean_object* v___x_152_; lean_object* v___x_153_; lean_object* v___x_154_; lean_object* v___x_155_; lean_object* v___x_156_; uint8_t v___x_157_; 
v___x_150_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0);
v___x_151_ = lean_int_mul(v_n_145_, v___x_150_);
v___x_152_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__1);
v___x_153_ = lean_int_mul(v_v_147_, v___x_152_);
v___x_154_ = lean_int_sub(v___x_151_, v___x_153_);
lean_dec(v___x_153_);
lean_dec(v___x_151_);
v___x_155_ = lean_int_mul(v_side_146_, v___x_154_);
lean_dec(v___x_154_);
v___x_156_ = lean_int_neg(v___x_155_);
v___x_157_ = lean_int_dec_le(v___x_155_, v___x_156_);
if (v___x_157_ == 0)
{
uint8_t v___x_158_; 
lean_dec(v___x_156_);
v___x_158_ = lean_int_dec_le(v___x_155_, v_s_148_);
lean_dec(v___x_155_);
return v___x_158_;
}
else
{
uint8_t v___x_159_; 
lean_dec(v___x_155_);
v___x_159_ = lean_int_dec_le(v___x_156_, v_s_148_);
lean_dec(v___x_156_);
return v___x_159_;
}
}
case 1:
{
lean_object* v_base_160_; lean_object* v___x_161_; lean_object* v___x_162_; lean_object* v___x_163_; uint8_t v___y_165_; uint8_t v___x_171_; 
v_base_160_ = lean_ctor_get(v_A_142_, 0);
v___x_161_ = lean_int_sub(v_n_145_, v_base_160_);
v___x_162_ = lean_int_sub(v___x_161_, v_h_143_);
lean_dec(v___x_161_);
v___x_163_ = lean_int_mul(v_side_146_, v___x_162_);
lean_dec(v___x_162_);
v___x_171_ = lean_int_dec_eq(v___x_163_, v_h_143_);
if (v___x_171_ == 0)
{
uint8_t v___x_172_; 
v___x_172_ = 1;
v___y_165_ = v___x_172_;
goto v___jp_164_;
}
else
{
lean_object* v___x_173_; lean_object* v___x_174_; lean_object* v___x_175_; uint8_t v___x_176_; 
v___x_173_ = lean_int_neg(v_side_146_);
v___x_174_ = lean_int_mul(v___x_173_, v_v_147_);
lean_dec(v___x_173_);
v___x_175_ = lp_SqPack_SqPack_O1_Tangent_gapZ(v_h_143_, v_m1_144_);
v___x_176_ = lean_int_dec_le(v___x_174_, v___x_175_);
lean_dec(v___x_175_);
lean_dec(v___x_174_);
if (v___x_176_ == 0)
{
lean_dec(v___x_163_);
return v___x_176_;
}
else
{
v___y_165_ = v___x_176_;
goto v___jp_164_;
}
}
v___jp_164_:
{
lean_object* v___x_166_; uint8_t v___x_167_; 
v___x_166_ = lean_int_neg(v_h_143_);
v___x_167_ = lean_int_dec_eq(v___x_163_, v___x_166_);
lean_dec(v___x_166_);
lean_dec(v___x_163_);
if (v___x_167_ == 0)
{
return v___y_165_;
}
else
{
lean_object* v___x_168_; lean_object* v___x_169_; uint8_t v___x_170_; 
v___x_168_ = lean_int_mul(v_side_146_, v_v_147_);
v___x_169_ = lp_SqPack_SqPack_O1_Tangent_gapZ(v_h_143_, v_m1_144_);
v___x_170_ = lean_int_dec_le(v___x_168_, v___x_169_);
lean_dec(v___x_169_);
lean_dec(v___x_168_);
return v___x_170_;
}
}
}
default: 
{
uint8_t v___x_177_; 
v___x_177_ = 1;
return v___x_177_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_metF___boxed(lean_object* v_A_178_, lean_object* v_h_179_, lean_object* v_m1_180_, lean_object* v_n_181_, lean_object* v_side_182_, lean_object* v_v_183_, lean_object* v_s_184_){
_start:
{
uint8_t v_res_185_; lean_object* v_r_186_; 
v_res_185_ = lp_SqPack_SqPack_O1_Tangent_Axis_metF(v_A_178_, v_h_179_, v_m1_180_, v_n_181_, v_side_182_, v_v_183_, v_s_184_);
lean_dec(v_s_184_);
lean_dec(v_v_183_);
lean_dec(v_side_182_);
lean_dec(v_n_181_);
lean_dec(v_m1_180_);
lean_dec(v_h_179_);
lean_dec_ref(v_A_178_);
v_r_186_ = lean_box(v_res_185_);
return v_r_186_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_useF(lean_object* v_T_187_, lean_object* v_t_188_, lean_object* v_A_189_, lean_object* v_v0_190_, lean_object* v_v1_191_, lean_object* v_s0_192_, lean_object* v_s1_193_, lean_object* v_i_194_){
_start:
{
lean_object* v_S_195_; lean_object* v_R_196_; lean_object* v_ray_197_; lean_object* v_b_198_; lean_object* v_M_199_; lean_object* v_count_200_; uint8_t v___x_201_; 
v_S_195_ = lean_ctor_get(v_T_187_, 0);
v_R_196_ = lean_ctor_get(v_S_195_, 1);
v_ray_197_ = lean_ctor_get(v_T_187_, 1);
lean_inc(v_ray_197_);
v_b_198_ = lean_ctor_get(v_S_195_, 0);
v_M_199_ = lean_ctor_get(v_S_195_, 3);
lean_inc(v_M_199_);
v_count_200_ = lean_ctor_get(v_R_196_, 0);
v___x_201_ = lean_nat_dec_lt(v_i_194_, v_count_200_);
if (v___x_201_ == 0)
{
lean_dec(v_M_199_);
lean_dec(v_ray_197_);
lean_dec_ref(v_T_187_);
return v___x_201_;
}
else
{
lean_object* v___x_202_; lean_object* v___x_203_; uint8_t v___x_204_; 
v___x_202_ = lean_int_neg(v_M_199_);
v___x_203_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_195_, v_i_194_);
v___x_204_ = lean_int_dec_le(v___x_202_, v___x_203_);
if (v___x_204_ == 0)
{
lean_dec(v___x_203_);
lean_dec(v___x_202_);
lean_dec(v_M_199_);
lean_dec(v_ray_197_);
lean_dec_ref(v_T_187_);
return v___x_204_;
}
else
{
uint8_t v___x_205_; 
v___x_205_ = lean_int_dec_le(v___x_203_, v_M_199_);
lean_dec(v___x_203_);
if (v___x_205_ == 0)
{
lean_dec(v___x_202_);
lean_dec(v_M_199_);
lean_dec(v_ray_197_);
lean_dec_ref(v_T_187_);
return v___x_205_;
}
else
{
lean_object* v___x_206_; lean_object* v___x_207_; uint8_t v___x_208_; 
v___x_206_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_198_);
v___x_207_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_195_, v_i_194_);
v___x_208_ = lp_SqPack_SqPack_O1_Tangent_Axis_sees(v_A_189_, v___x_206_, v___x_207_);
if (v___x_208_ == 0)
{
lean_dec(v___x_207_);
lean_dec(v___x_206_);
lean_dec(v___x_202_);
lean_dec(v_M_199_);
lean_dec(v_ray_197_);
lean_dec_ref(v_T_187_);
return v___x_208_;
}
else
{
lean_object* v_m1_209_; lean_object* v___x_210_; uint8_t v___x_211_; 
v_m1_209_ = lean_ctor_get(v_t_188_, 1);
v___x_210_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
v___x_211_ = lp_SqPack_SqPack_O1_Tangent_Axis_metF(v_A_189_, v___x_206_, v_m1_209_, v___x_207_, v___x_210_, v_v0_190_, v_s0_192_);
if (v___x_211_ == 0)
{
lean_dec(v___x_207_);
lean_dec(v___x_206_);
lean_dec(v___x_202_);
lean_dec(v_M_199_);
lean_dec(v_ray_197_);
lean_dec_ref(v_T_187_);
return v___x_211_;
}
else
{
uint8_t v___x_212_; 
v___x_212_ = lp_SqPack_SqPack_O1_Tangent_Axis_metF(v_A_189_, v___x_206_, v_m1_209_, v___x_207_, v___x_210_, v_v1_191_, v_s0_192_);
if (v___x_212_ == 0)
{
lean_dec(v___x_207_);
lean_dec(v___x_206_);
lean_dec(v___x_202_);
lean_dec(v_M_199_);
lean_dec(v_ray_197_);
lean_dec_ref(v_T_187_);
return v___x_212_;
}
else
{
uint8_t v___x_213_; 
v___x_213_ = lp_SqPack_SqPack_O1_Tangent_Axis_metF(v_A_189_, v___x_206_, v_m1_209_, v___x_207_, v___x_210_, v_v0_190_, v_s1_193_);
if (v___x_213_ == 0)
{
lean_dec(v___x_207_);
lean_dec(v___x_206_);
lean_dec(v___x_202_);
lean_dec(v_M_199_);
lean_dec(v_ray_197_);
lean_dec_ref(v_T_187_);
return v___x_213_;
}
else
{
uint8_t v___x_214_; 
v___x_214_ = lp_SqPack_SqPack_O1_Tangent_Axis_metF(v_A_189_, v___x_206_, v_m1_209_, v___x_207_, v___x_210_, v_v1_191_, v_s1_193_);
lean_dec(v___x_207_);
lean_dec(v___x_206_);
if (v___x_214_ == 0)
{
lean_dec(v___x_202_);
lean_dec(v_M_199_);
lean_dec(v_ray_197_);
lean_dec_ref(v_T_187_);
return v___x_214_;
}
else
{
lean_object* v___x_215_; lean_object* v___x_216_; lean_object* v___x_217_; uint8_t v___x_218_; 
v___x_215_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(v_T_187_, v_i_194_);
lean_dec_ref(v_T_187_);
v___x_216_ = lean_nat_to_int(v_ray_197_);
v___x_217_ = lp_SqPack_SqPack_O1_Tangent_Bend_far(v___x_215_, v___x_216_);
v___x_218_ = lean_int_dec_le(v___x_202_, v___x_217_);
if (v___x_218_ == 0)
{
lean_dec(v___x_217_);
lean_dec(v___x_216_);
lean_dec_ref(v___x_215_);
lean_dec(v___x_202_);
lean_dec(v_M_199_);
return v___x_218_;
}
else
{
uint8_t v___x_219_; 
v___x_219_ = lean_int_dec_le(v___x_217_, v_M_199_);
lean_dec(v___x_217_);
if (v___x_219_ == 0)
{
lean_dec(v___x_216_);
lean_dec_ref(v___x_215_);
lean_dec(v___x_202_);
lean_dec(v_M_199_);
return v___x_219_;
}
else
{
lean_object* v___x_220_; uint8_t v___x_221_; 
v___x_220_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v___x_215_, v___x_216_);
lean_dec(v___x_216_);
lean_dec_ref(v___x_215_);
v___x_221_ = lean_int_dec_le(v___x_202_, v___x_220_);
lean_dec(v___x_202_);
if (v___x_221_ == 0)
{
lean_dec(v___x_220_);
lean_dec(v_M_199_);
return v___x_221_;
}
else
{
uint8_t v___x_222_; 
v___x_222_ = lean_int_dec_le(v___x_220_, v_M_199_);
lean_dec(v_M_199_);
lean_dec(v___x_220_);
return v___x_222_;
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
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_useF___boxed(lean_object* v_T_223_, lean_object* v_t_224_, lean_object* v_A_225_, lean_object* v_v0_226_, lean_object* v_v1_227_, lean_object* v_s0_228_, lean_object* v_s1_229_, lean_object* v_i_230_){
_start:
{
uint8_t v_res_231_; lean_object* v_r_232_; 
v_res_231_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_useF(v_T_223_, v_t_224_, v_A_225_, v_v0_226_, v_v1_227_, v_s0_228_, v_s1_229_, v_i_230_);
lean_dec(v_i_230_);
lean_dec(v_s1_229_);
lean_dec(v_s0_228_);
lean_dec(v_v1_227_);
lean_dec(v_v0_226_);
lean_dec_ref(v_A_225_);
lean_dec_ref(v_t_224_);
v_r_232_ = lean_box(v_res_231_);
return v_r_232_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_listF_spec__0(lean_object* v_T_233_, lean_object* v_t_234_, lean_object* v_A_235_, lean_object* v_v0_236_, lean_object* v_v1_237_, lean_object* v_s0_238_, lean_object* v_s1_239_, lean_object* v_a_240_, lean_object* v_a_241_){
_start:
{
if (lean_obj_tag(v_a_240_) == 0)
{
lean_object* v___x_242_; 
lean_dec_ref(v_T_233_);
v___x_242_ = l_List_reverse___redArg(v_a_241_);
return v___x_242_;
}
else
{
lean_object* v_head_243_; lean_object* v_tail_244_; lean_object* v___x_246_; uint8_t v_isShared_247_; uint8_t v_isSharedCheck_254_; 
v_head_243_ = lean_ctor_get(v_a_240_, 0);
v_tail_244_ = lean_ctor_get(v_a_240_, 1);
v_isSharedCheck_254_ = !lean_is_exclusive(v_a_240_);
if (v_isSharedCheck_254_ == 0)
{
v___x_246_ = v_a_240_;
v_isShared_247_ = v_isSharedCheck_254_;
goto v_resetjp_245_;
}
else
{
lean_inc(v_tail_244_);
lean_inc(v_head_243_);
lean_dec(v_a_240_);
v___x_246_ = lean_box(0);
v_isShared_247_ = v_isSharedCheck_254_;
goto v_resetjp_245_;
}
v_resetjp_245_:
{
uint8_t v___x_248_; 
lean_inc_ref(v_T_233_);
v___x_248_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_useF(v_T_233_, v_t_234_, v_A_235_, v_v0_236_, v_v1_237_, v_s0_238_, v_s1_239_, v_head_243_);
if (v___x_248_ == 0)
{
lean_del_object(v___x_246_);
lean_dec(v_head_243_);
v_a_240_ = v_tail_244_;
goto _start;
}
else
{
lean_object* v___x_251_; 
if (v_isShared_247_ == 0)
{
lean_ctor_set(v___x_246_, 1, v_a_241_);
v___x_251_ = v___x_246_;
goto v_reusejp_250_;
}
else
{
lean_object* v_reuseFailAlloc_253_; 
v_reuseFailAlloc_253_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_253_, 0, v_head_243_);
lean_ctor_set(v_reuseFailAlloc_253_, 1, v_a_241_);
v___x_251_ = v_reuseFailAlloc_253_;
goto v_reusejp_250_;
}
v_reusejp_250_:
{
v_a_240_ = v_tail_244_;
v_a_241_ = v___x_251_;
goto _start;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_listF_spec__0___boxed(lean_object* v_T_255_, lean_object* v_t_256_, lean_object* v_A_257_, lean_object* v_v0_258_, lean_object* v_v1_259_, lean_object* v_s0_260_, lean_object* v_s1_261_, lean_object* v_a_262_, lean_object* v_a_263_){
_start:
{
lean_object* v_res_264_; 
v_res_264_ = lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_listF_spec__0(v_T_255_, v_t_256_, v_A_257_, v_v0_258_, v_v1_259_, v_s0_260_, v_s1_261_, v_a_262_, v_a_263_);
lean_dec(v_s1_261_);
lean_dec(v_s0_260_);
lean_dec(v_v1_259_);
lean_dec(v_v0_258_);
lean_dec_ref(v_A_257_);
lean_dec_ref(v_t_256_);
return v_res_264_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_listF(lean_object* v_T_265_, lean_object* v_t_266_, lean_object* v_A_267_, lean_object* v_v0_268_, lean_object* v_v1_269_, lean_object* v_s0_270_, lean_object* v_s1_271_){
_start:
{
lean_object* v_S_272_; lean_object* v___x_273_; lean_object* v_fst_274_; lean_object* v_snd_275_; lean_object* v___x_276_; lean_object* v___x_277_; lean_object* v___x_278_; lean_object* v___x_279_; lean_object* v___x_280_; 
v_S_272_ = lean_ctor_get(v_T_265_, 0);
lean_inc_ref(v_S_272_);
v___x_273_ = lp_SqPack_SqPack_O1_Tangent_Shelf_span(v_S_272_, v_A_267_, v_v0_268_, v_v1_269_);
v_fst_274_ = lean_ctor_get(v___x_273_, 0);
lean_inc(v_fst_274_);
v_snd_275_ = lean_ctor_get(v___x_273_, 1);
lean_inc(v_snd_275_);
lean_dec_ref(v___x_273_);
v___x_276_ = lean_unsigned_to_nat(1u);
v___x_277_ = lean_nat_add(v_fst_274_, v_snd_275_);
lean_dec(v_fst_274_);
v___x_278_ = lean_box(0);
v___x_279_ = l_List_range_x27TR_go(v___x_276_, v_snd_275_, v___x_277_, v___x_278_);
v___x_280_ = lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_listF_spec__0(v_T_265_, v_t_266_, v_A_267_, v_v0_268_, v_v1_269_, v_s0_270_, v_s1_271_, v___x_279_, v___x_278_);
return v___x_280_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_listF___boxed(lean_object* v_T_281_, lean_object* v_t_282_, lean_object* v_A_283_, lean_object* v_v0_284_, lean_object* v_v1_285_, lean_object* v_s0_286_, lean_object* v_s1_287_){
_start:
{
lean_object* v_res_288_; 
v_res_288_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_listF(v_T_281_, v_t_282_, v_A_283_, v_v0_284_, v_v1_285_, v_s0_286_, v_s1_287_);
lean_dec(v_s1_287_);
lean_dec(v_s0_286_);
lean_dec(v_v1_285_);
lean_dec(v_v0_284_);
lean_dec_ref(v_A_283_);
lean_dec_ref(v_t_282_);
return v_res_288_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF___closed__0(void){
_start:
{
lean_object* v___x_289_; lean_object* v___x_290_; 
v___x_289_ = lean_cstr_to_nat("4294967296");
v___x_290_ = lean_nat_to_int(v___x_289_);
return v___x_290_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF(lean_object* v_T_291_, lean_object* v_t_292_, lean_object* v_A_293_, lean_object* v_v0_294_, lean_object* v_v1_295_, lean_object* v_z_296_, lean_object* v_side_297_, uint8_t v_low_298_, lean_object* v_w0_299_, lean_object* v_w1_300_, lean_object* v_i_301_){
_start:
{
lean_object* v_S_302_; lean_object* v_ray_303_; lean_object* v_b_304_; lean_object* v_R_305_; lean_object* v_m0_306_; lean_object* v_m1_307_; lean_object* v___x_308_; lean_object* v___x_309_; lean_object* v_x_310_; lean_object* v_n_311_; lean_object* v_y_312_; lean_object* v___x_313_; lean_object* v___x_314_; lean_object* v_u00_315_; lean_object* v_u01_316_; lean_object* v_u10_317_; lean_object* v_u11_318_; lean_object* v_d00_319_; lean_object* v_d01_320_; lean_object* v_ticks_321_; lean_object* v_d10_322_; lean_object* v_d11_323_; lean_object* v___x_324_; lean_object* v___x_325_; lean_object* v_u_326_; lean_object* v___x_327_; lean_object* v___x_328_; lean_object* v_d_329_; lean_object* v___x_330_; lean_object* v___x_331_; lean_object* v___x_332_; lean_object* v_a_333_; lean_object* v___y_335_; lean_object* v___x_344_; lean_object* v___x_345_; lean_object* v___x_346_; lean_object* v___x_347_; lean_object* v___x_348_; uint8_t v___x_349_; 
v_S_302_ = lean_ctor_get(v_T_291_, 0);
lean_inc_ref(v_S_302_);
v_ray_303_ = lean_ctor_get(v_T_291_, 1);
lean_inc(v_ray_303_);
v_b_304_ = lean_ctor_get(v_S_302_, 0);
lean_inc_ref(v_b_304_);
v_R_305_ = lean_ctor_get(v_S_302_, 1);
lean_inc_ref(v_R_305_);
v_m0_306_ = lean_ctor_get(v_t_292_, 0);
v_m1_307_ = lean_ctor_get(v_t_292_, 1);
v___x_308_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(v_T_291_, v_i_301_);
lean_dec_ref(v_T_291_);
v___x_309_ = lean_int_neg(v_side_297_);
lean_inc_ref(v___x_308_);
v_x_310_ = lp_SqPack_SqPack_O1_Tangent_Bend_times(v___x_308_, v___x_309_);
v_n_311_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_302_, v_i_301_);
lean_dec_ref(v_S_302_);
v_y_312_ = lp_SqPack_SqPack_O1_Tangent_Bend_times(v___x_308_, v_side_297_);
v___x_313_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_304_);
lean_dec_ref(v_b_304_);
v___x_314_ = lean_nat_to_int(v_ray_303_);
lean_inc_ref_n(v_w0_299_, 3);
v_u00_315_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_293_, v___x_313_, v_t_292_, v___x_314_, v_low_298_, v_w0_299_, v_m0_306_, v_m1_307_, v_n_311_, v_side_297_, v_v0_294_, v_x_310_);
v_u01_316_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_293_, v___x_313_, v_t_292_, v___x_314_, v_low_298_, v_w0_299_, v_m0_306_, v_m1_307_, v_n_311_, v_side_297_, v_v1_295_, v_x_310_);
lean_inc_ref_n(v_w1_300_, 3);
v_u10_317_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_293_, v___x_313_, v_t_292_, v___x_314_, v_low_298_, v_w1_300_, v_m1_307_, v_m0_306_, v_n_311_, v_side_297_, v_v0_294_, v_x_310_);
v_u11_318_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_293_, v___x_313_, v_t_292_, v___x_314_, v_low_298_, v_w1_300_, v_m1_307_, v_m0_306_, v_n_311_, v_side_297_, v_v1_295_, v_x_310_);
lean_dec_ref(v_x_310_);
v_d00_319_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_293_, v___x_313_, v_t_292_, v___x_314_, v_low_298_, v_w0_299_, v_m0_306_, v_m1_307_, v_n_311_, v___x_309_, v_v0_294_, v_y_312_);
v_d01_320_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_293_, v___x_313_, v_t_292_, v___x_314_, v_low_298_, v_w0_299_, v_m0_306_, v_m1_307_, v_n_311_, v___x_309_, v_v1_295_, v_y_312_);
v_ticks_321_ = lean_ctor_get(v_R_305_, 1);
lean_inc(v_ticks_321_);
lean_dec_ref(v_R_305_);
v_d10_322_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_293_, v___x_313_, v_t_292_, v___x_314_, v_low_298_, v_w1_300_, v_m1_307_, v_m0_306_, v_n_311_, v___x_309_, v_v0_294_, v_y_312_);
v_d11_323_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowF(v_A_293_, v___x_313_, v_t_292_, v___x_314_, v_low_298_, v_w1_300_, v_m1_307_, v_m0_306_, v_n_311_, v___x_309_, v_v1_295_, v_y_312_);
lean_dec_ref(v_y_312_);
lean_dec(v___x_309_);
lean_dec(v_n_311_);
lean_dec(v___x_314_);
lean_dec(v___x_313_);
v___x_324_ = lean_int_add(v_u00_315_, v_u01_316_);
v___x_325_ = lean_int_add(v___x_324_, v_u10_317_);
lean_dec(v___x_324_);
v_u_326_ = lean_int_add(v___x_325_, v_u11_318_);
lean_dec(v___x_325_);
v___x_327_ = lean_int_add(v_d00_319_, v_d01_320_);
v___x_328_ = lean_int_add(v___x_327_, v_d10_322_);
lean_dec(v___x_327_);
v_d_329_ = lean_int_add(v___x_328_, v_d11_323_);
lean_dec(v___x_328_);
v___x_330_ = lean_int_sub(v_z_296_, v_d_329_);
v___x_331_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF___closed__0);
v___x_332_ = lean_int_ediv(v___x_330_, v___x_331_);
lean_dec(v___x_330_);
v_a_333_ = l_Int_toNat(v___x_332_);
lean_dec(v___x_332_);
v___x_344_ = lean_int_add(v_z_296_, v_u_326_);
v___x_345_ = lean_int_neg(v___x_344_);
lean_dec(v___x_344_);
v___x_346_ = lean_int_ediv(v___x_345_, v___x_331_);
lean_dec(v___x_345_);
v___x_347_ = lean_int_neg(v___x_346_);
lean_dec(v___x_346_);
v___x_348_ = l_Int_toNat(v___x_347_);
lean_dec(v___x_347_);
v___x_349_ = lean_nat_dec_le(v_ticks_321_, v___x_348_);
if (v___x_349_ == 0)
{
lean_dec(v_ticks_321_);
v___y_335_ = v___x_348_;
goto v___jp_334_;
}
else
{
lean_dec(v___x_348_);
v___y_335_ = v_ticks_321_;
goto v___jp_334_;
}
v___jp_334_:
{
lean_object* v___x_336_; lean_object* v___x_337_; lean_object* v___x_338_; uint8_t v___x_339_; 
v___x_336_ = lean_unsigned_to_nat(0u);
v___x_337_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0);
v___x_338_ = lean_int_add(v_u_326_, v_d_329_);
lean_dec(v_d_329_);
lean_dec(v_u_326_);
v___x_339_ = lean_int_dec_lt(v___x_337_, v___x_338_);
lean_dec(v___x_338_);
if (v___x_339_ == 0)
{
lean_object* v___x_340_; 
lean_dec(v___y_335_);
lean_dec(v_a_333_);
v___x_340_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_340_, 0, v_i_301_);
lean_ctor_set(v___x_340_, 1, v___x_336_);
lean_ctor_set(v___x_340_, 2, v___x_336_);
lean_ctor_set(v___x_340_, 3, v_u00_315_);
lean_ctor_set(v___x_340_, 4, v_u01_316_);
lean_ctor_set(v___x_340_, 5, v_u10_317_);
lean_ctor_set(v___x_340_, 6, v_u11_318_);
lean_ctor_set(v___x_340_, 7, v_d00_319_);
lean_ctor_set(v___x_340_, 8, v_d01_320_);
lean_ctor_set(v___x_340_, 9, v_d10_322_);
lean_ctor_set(v___x_340_, 10, v_d11_323_);
return v___x_340_;
}
else
{
uint8_t v___x_341_; 
v___x_341_ = lean_nat_dec_lt(v_a_333_, v___y_335_);
if (v___x_341_ == 0)
{
lean_object* v___x_342_; 
lean_dec(v___y_335_);
lean_dec(v_a_333_);
v___x_342_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_342_, 0, v_i_301_);
lean_ctor_set(v___x_342_, 1, v___x_336_);
lean_ctor_set(v___x_342_, 2, v___x_336_);
lean_ctor_set(v___x_342_, 3, v_u00_315_);
lean_ctor_set(v___x_342_, 4, v_u01_316_);
lean_ctor_set(v___x_342_, 5, v_u10_317_);
lean_ctor_set(v___x_342_, 6, v_u11_318_);
lean_ctor_set(v___x_342_, 7, v_d00_319_);
lean_ctor_set(v___x_342_, 8, v_d01_320_);
lean_ctor_set(v___x_342_, 9, v_d10_322_);
lean_ctor_set(v___x_342_, 10, v_d11_323_);
return v___x_342_;
}
else
{
lean_object* v___x_343_; 
v___x_343_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_343_, 0, v_i_301_);
lean_ctor_set(v___x_343_, 1, v_a_333_);
lean_ctor_set(v___x_343_, 2, v___y_335_);
lean_ctor_set(v___x_343_, 3, v_u00_315_);
lean_ctor_set(v___x_343_, 4, v_u01_316_);
lean_ctor_set(v___x_343_, 5, v_u10_317_);
lean_ctor_set(v___x_343_, 6, v_u11_318_);
lean_ctor_set(v___x_343_, 7, v_d00_319_);
lean_ctor_set(v___x_343_, 8, v_d01_320_);
lean_ctor_set(v___x_343_, 9, v_d10_322_);
lean_ctor_set(v___x_343_, 10, v_d11_323_);
return v___x_343_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF___boxed(lean_object* v_T_350_, lean_object* v_t_351_, lean_object* v_A_352_, lean_object* v_v0_353_, lean_object* v_v1_354_, lean_object* v_z_355_, lean_object* v_side_356_, lean_object* v_low_357_, lean_object* v_w0_358_, lean_object* v_w1_359_, lean_object* v_i_360_){
_start:
{
uint8_t v_low_boxed_361_; lean_object* v_res_362_; 
v_low_boxed_361_ = lean_unbox(v_low_357_);
v_res_362_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF(v_T_350_, v_t_351_, v_A_352_, v_v0_353_, v_v1_354_, v_z_355_, v_side_356_, v_low_boxed_361_, v_w0_358_, v_w1_359_, v_i_360_);
lean_dec(v_side_356_);
lean_dec(v_z_355_);
lean_dec(v_v1_354_);
lean_dec(v_v0_353_);
lean_dec_ref(v_A_352_);
lean_dec_ref(v_t_351_);
return v_res_362_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__0(lean_object* v_self_363_){
_start:
{
lean_object* v_u00_364_; 
v_u00_364_ = lean_ctor_get(v_self_363_, 3);
lean_inc(v_u00_364_);
return v_u00_364_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__0___boxed(lean_object* v_self_365_){
_start:
{
lean_object* v_res_366_; 
v_res_366_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__0(v_self_365_);
lean_dec_ref(v_self_365_);
return v_res_366_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__1(lean_object* v_self_367_){
_start:
{
lean_object* v_d00_368_; 
v_d00_368_ = lean_ctor_get(v_self_367_, 7);
lean_inc(v_d00_368_);
return v_d00_368_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__1___boxed(lean_object* v_self_369_){
_start:
{
lean_object* v_res_370_; 
v_res_370_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__1(v_self_369_);
lean_dec_ref(v_self_369_);
return v_res_370_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__4(lean_object* v_self_371_){
_start:
{
lean_object* v_u01_372_; 
v_u01_372_ = lean_ctor_get(v_self_371_, 4);
lean_inc(v_u01_372_);
return v_u01_372_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__4___boxed(lean_object* v_self_373_){
_start:
{
lean_object* v_res_374_; 
v_res_374_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__4(v_self_373_);
lean_dec_ref(v_self_373_);
return v_res_374_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__2(lean_object* v_self_375_){
_start:
{
lean_object* v_d01_376_; 
v_d01_376_ = lean_ctor_get(v_self_375_, 8);
lean_inc(v_d01_376_);
return v_d01_376_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__2___boxed(lean_object* v_self_377_){
_start:
{
lean_object* v_res_378_; 
v_res_378_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__2(v_self_377_);
lean_dec_ref(v_self_377_);
return v_res_378_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__10(lean_object* v_self_379_){
_start:
{
lean_object* v_u10_380_; 
v_u10_380_ = lean_ctor_get(v_self_379_, 5);
lean_inc(v_u10_380_);
return v_u10_380_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__10___boxed(lean_object* v_self_381_){
_start:
{
lean_object* v_res_382_; 
v_res_382_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__10(v_self_381_);
lean_dec_ref(v_self_381_);
return v_res_382_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__3(lean_object* v_self_383_){
_start:
{
lean_object* v_d10_384_; 
v_d10_384_ = lean_ctor_get(v_self_383_, 9);
lean_inc(v_d10_384_);
return v_d10_384_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__3___boxed(lean_object* v_self_385_){
_start:
{
lean_object* v_res_386_; 
v_res_386_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__3(v_self_385_);
lean_dec_ref(v_self_385_);
return v_res_386_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__7(lean_object* v_self_387_){
_start:
{
lean_object* v_u11_388_; 
v_u11_388_ = lean_ctor_get(v_self_387_, 6);
lean_inc(v_u11_388_);
return v_u11_388_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__7___boxed(lean_object* v_self_389_){
_start:
{
lean_object* v_res_390_; 
v_res_390_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__7(v_self_389_);
lean_dec_ref(v_self_389_);
return v_res_390_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__5(lean_object* v_self_391_){
_start:
{
lean_object* v_d11_392_; 
v_d11_392_ = lean_ctor_get(v_self_391_, 10);
lean_inc(v_d11_392_);
return v_d11_392_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__5___boxed(lean_object* v_self_393_){
_start:
{
lean_object* v_res_394_; 
v_res_394_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__5(v_self_393_);
lean_dec_ref(v_self_393_);
return v_res_394_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__14(lean_object* v_u_395_, lean_object* v_z0_396_, lean_object* v_q_397_){
_start:
{
lean_object* v___x_398_; lean_object* v___x_399_; 
v___x_398_ = lean_apply_1(v_u_395_, v_q_397_);
v___x_399_ = lean_int_add(v_z0_396_, v___x_398_);
lean_dec(v___x_398_);
return v___x_399_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__14___boxed(lean_object* v_u_400_, lean_object* v_z0_401_, lean_object* v_q_402_){
_start:
{
lean_object* v_res_403_; 
v_res_403_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__14(v_u_400_, v_z0_401_, v_q_402_);
lean_dec(v_z0_401_);
return v_res_403_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__6(lean_object* v_d_404_, lean_object* v_z1_405_, lean_object* v_q_406_){
_start:
{
lean_object* v___x_407_; lean_object* v___x_408_; 
v___x_407_ = lean_apply_1(v_d_404_, v_q_406_);
v___x_408_ = lean_int_sub(v_z1_405_, v___x_407_);
lean_dec(v___x_407_);
return v___x_408_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__6___boxed(lean_object* v_d_409_, lean_object* v_z1_410_, lean_object* v_q_411_){
_start:
{
lean_object* v_res_412_; 
v_res_412_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__6(v_d_409_, v_z1_410_, v_q_411_);
lean_dec(v_z1_410_);
return v_res_412_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(lean_object* v_D_413_, lean_object* v_h_414_, lean_object* v_V_415_, lean_object* v_pv_416_, lean_object* v_R_417_, lean_object* v_qv_418_, lean_object* v_y_419_, lean_object* v_m_420_, lean_object* v_u_421_, lean_object* v_d_422_){
_start:
{
lean_object* v_z0_423_; lean_object* v___f_424_; lean_object* v_z1_425_; lean_object* v___f_426_; lean_object* v___x_427_; lean_object* v___x_428_; lean_object* v___x_429_; 
v_z0_423_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_413_, v_h_414_, v_m_420_, v_y_419_);
v___f_424_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__14___boxed), 3, 2);
lean_closure_set(v___f_424_, 0, v_u_421_);
lean_closure_set(v___f_424_, 1, v_z0_423_);
v_z1_425_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_D_413_, v_h_414_, v_m_420_, v_y_419_);
v___f_426_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__6___boxed), 3, 2);
lean_closure_set(v___f_426_, 0, v_d_422_);
lean_closure_set(v___f_426_, 1, v_z1_425_);
lean_inc_ref(v___f_426_);
lean_inc_ref(v___f_424_);
v___x_427_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_V_415_, v___f_424_, v___f_426_, v_pv_416_);
v___x_428_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_R_417_, v___f_424_, v___f_426_, v_qv_418_);
v___x_429_ = lean_int_add(v___x_427_, v___x_428_);
lean_dec(v___x_428_);
lean_dec(v___x_427_);
return v___x_429_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8___boxed(lean_object* v_D_430_, lean_object* v_h_431_, lean_object* v_V_432_, lean_object* v_pv_433_, lean_object* v_R_434_, lean_object* v_qv_435_, lean_object* v_y_436_, lean_object* v_m_437_, lean_object* v_u_438_, lean_object* v_d_439_){
_start:
{
lean_object* v_res_440_; 
v_res_440_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_430_, v_h_431_, v_V_432_, v_pv_433_, v_R_434_, v_qv_435_, v_y_436_, v_m_437_, v_u_438_, v_d_439_);
lean_dec(v_m_437_);
lean_dec(v_y_436_);
lean_dec_ref(v_R_434_);
lean_dec_ref(v_V_432_);
lean_dec(v_h_431_);
lean_dec_ref(v_D_430_);
return v_res_440_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(lean_object* v_A_441_, lean_object* v_h_442_, lean_object* v_H_443_, lean_object* v_ph_444_, lean_object* v_R_445_, lean_object* v_qh_446_, lean_object* v_x_447_, lean_object* v_m_448_, lean_object* v_u_449_, lean_object* v_d_450_){
_start:
{
lean_object* v_z0_451_; lean_object* v___f_452_; lean_object* v_z1_453_; lean_object* v___f_454_; lean_object* v___x_455_; lean_object* v___x_456_; lean_object* v___x_457_; 
v_z0_451_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_441_, v_h_442_, v_m_448_, v_x_447_);
v___f_452_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__14___boxed), 3, 2);
lean_closure_set(v___f_452_, 0, v_u_449_);
lean_closure_set(v___f_452_, 1, v_z0_451_);
v_z1_453_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_A_441_, v_h_442_, v_m_448_, v_x_447_);
v___f_454_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__6___boxed), 3, 2);
lean_closure_set(v___f_454_, 0, v_d_450_);
lean_closure_set(v___f_454_, 1, v_z1_453_);
lean_inc_ref(v___f_454_);
lean_inc_ref(v___f_452_);
v___x_455_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_H_443_, v___f_452_, v___f_454_, v_ph_444_);
v___x_456_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_R_445_, v___f_452_, v___f_454_, v_qh_446_);
v___x_457_ = lean_int_add(v___x_455_, v___x_456_);
lean_dec(v___x_456_);
lean_dec(v___x_455_);
return v___x_457_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12___boxed(lean_object* v_A_458_, lean_object* v_h_459_, lean_object* v_H_460_, lean_object* v_ph_461_, lean_object* v_R_462_, lean_object* v_qh_463_, lean_object* v_x_464_, lean_object* v_m_465_, lean_object* v_u_466_, lean_object* v_d_467_){
_start:
{
lean_object* v_res_468_; 
v_res_468_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_458_, v_h_459_, v_H_460_, v_ph_461_, v_R_462_, v_qh_463_, v_x_464_, v_m_465_, v_u_466_, v_d_467_);
lean_dec(v_m_465_);
lean_dec(v_x_464_);
lean_dec_ref(v_R_462_);
lean_dec_ref(v_H_460_);
lean_dec(v_h_459_);
lean_dec_ref(v_A_458_);
return v_res_468_;
}
}
static lean_object* _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0(void){
_start:
{
lean_object* v___x_469_; lean_object* v___x_470_; 
v___x_469_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
v___x_470_ = lean_int_neg(v___x_469_);
return v___x_470_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1(lean_object* v_T_471_, lean_object* v_t_472_, lean_object* v_D_473_, lean_object* v_y0_474_, lean_object* v_y1_475_, lean_object* v_zx_476_, uint8_t v_low_477_, lean_object* v_w0_478_, lean_object* v_w1_479_, lean_object* v_a_480_, lean_object* v_a_481_){
_start:
{
if (lean_obj_tag(v_a_480_) == 0)
{
lean_object* v___x_482_; 
lean_dec_ref(v_w1_479_);
lean_dec_ref(v_w0_478_);
lean_dec_ref(v_T_471_);
v___x_482_ = l_List_reverse___redArg(v_a_481_);
return v___x_482_;
}
else
{
lean_object* v_head_483_; lean_object* v_tail_484_; lean_object* v___x_486_; uint8_t v_isShared_487_; uint8_t v_isSharedCheck_494_; 
v_head_483_ = lean_ctor_get(v_a_480_, 0);
v_tail_484_ = lean_ctor_get(v_a_480_, 1);
v_isSharedCheck_494_ = !lean_is_exclusive(v_a_480_);
if (v_isSharedCheck_494_ == 0)
{
v___x_486_ = v_a_480_;
v_isShared_487_ = v_isSharedCheck_494_;
goto v_resetjp_485_;
}
else
{
lean_inc(v_tail_484_);
lean_inc(v_head_483_);
lean_dec(v_a_480_);
v___x_486_ = lean_box(0);
v_isShared_487_ = v_isSharedCheck_494_;
goto v_resetjp_485_;
}
v_resetjp_485_:
{
lean_object* v___x_488_; lean_object* v___x_489_; lean_object* v___x_491_; 
v___x_488_ = lean_obj_once(&lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0, &lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0_once, _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0);
lean_inc_ref(v_w1_479_);
lean_inc_ref(v_w0_478_);
lean_inc_ref(v_T_471_);
v___x_489_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF(v_T_471_, v_t_472_, v_D_473_, v_y0_474_, v_y1_475_, v_zx_476_, v___x_488_, v_low_477_, v_w0_478_, v_w1_479_, v_head_483_);
if (v_isShared_487_ == 0)
{
lean_ctor_set(v___x_486_, 1, v_a_481_);
lean_ctor_set(v___x_486_, 0, v___x_489_);
v___x_491_ = v___x_486_;
goto v_reusejp_490_;
}
else
{
lean_object* v_reuseFailAlloc_493_; 
v_reuseFailAlloc_493_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_493_, 0, v___x_489_);
lean_ctor_set(v_reuseFailAlloc_493_, 1, v_a_481_);
v___x_491_ = v_reuseFailAlloc_493_;
goto v_reusejp_490_;
}
v_reusejp_490_:
{
v_a_480_ = v_tail_484_;
v_a_481_ = v___x_491_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___boxed(lean_object* v_T_495_, lean_object* v_t_496_, lean_object* v_D_497_, lean_object* v_y0_498_, lean_object* v_y1_499_, lean_object* v_zx_500_, lean_object* v_low_501_, lean_object* v_w0_502_, lean_object* v_w1_503_, lean_object* v_a_504_, lean_object* v_a_505_){
_start:
{
uint8_t v_low_boxed_506_; lean_object* v_res_507_; 
v_low_boxed_506_ = lean_unbox(v_low_501_);
v_res_507_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1(v_T_495_, v_t_496_, v_D_497_, v_y0_498_, v_y1_499_, v_zx_500_, v_low_boxed_506_, v_w0_502_, v_w1_503_, v_a_504_, v_a_505_);
lean_dec(v_zx_500_);
lean_dec(v_y1_499_);
lean_dec(v_y0_498_);
lean_dec_ref(v_D_497_);
lean_dec_ref(v_t_496_);
return v_res_507_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__0(lean_object* v_T_508_, lean_object* v_t_509_, lean_object* v_A_510_, lean_object* v_x0_511_, lean_object* v_x1_512_, lean_object* v_zy_513_, uint8_t v_low_514_, lean_object* v_w0_515_, lean_object* v_w1_516_, lean_object* v_a_517_, lean_object* v_a_518_){
_start:
{
if (lean_obj_tag(v_a_517_) == 0)
{
lean_object* v___x_519_; 
lean_dec_ref(v_w1_516_);
lean_dec_ref(v_w0_515_);
lean_dec_ref(v_T_508_);
v___x_519_ = l_List_reverse___redArg(v_a_518_);
return v___x_519_;
}
else
{
lean_object* v_head_520_; lean_object* v_tail_521_; lean_object* v___x_523_; uint8_t v_isShared_524_; uint8_t v_isSharedCheck_531_; 
v_head_520_ = lean_ctor_get(v_a_517_, 0);
v_tail_521_ = lean_ctor_get(v_a_517_, 1);
v_isSharedCheck_531_ = !lean_is_exclusive(v_a_517_);
if (v_isSharedCheck_531_ == 0)
{
v___x_523_ = v_a_517_;
v_isShared_524_ = v_isSharedCheck_531_;
goto v_resetjp_522_;
}
else
{
lean_inc(v_tail_521_);
lean_inc(v_head_520_);
lean_dec(v_a_517_);
v___x_523_ = lean_box(0);
v_isShared_524_ = v_isSharedCheck_531_;
goto v_resetjp_522_;
}
v_resetjp_522_:
{
lean_object* v___x_525_; lean_object* v___x_526_; lean_object* v___x_528_; 
v___x_525_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
lean_inc_ref(v_w1_516_);
lean_inc_ref(v_w0_515_);
lean_inc_ref(v_T_508_);
v___x_526_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPickF(v_T_508_, v_t_509_, v_A_510_, v_x0_511_, v_x1_512_, v_zy_513_, v___x_525_, v_low_514_, v_w0_515_, v_w1_516_, v_head_520_);
if (v_isShared_524_ == 0)
{
lean_ctor_set(v___x_523_, 1, v_a_518_);
lean_ctor_set(v___x_523_, 0, v___x_526_);
v___x_528_ = v___x_523_;
goto v_reusejp_527_;
}
else
{
lean_object* v_reuseFailAlloc_530_; 
v_reuseFailAlloc_530_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_530_, 0, v___x_526_);
lean_ctor_set(v_reuseFailAlloc_530_, 1, v_a_518_);
v___x_528_ = v_reuseFailAlloc_530_;
goto v_reusejp_527_;
}
v_reusejp_527_:
{
v_a_517_ = v_tail_521_;
v_a_518_ = v___x_528_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__0___boxed(lean_object* v_T_532_, lean_object* v_t_533_, lean_object* v_A_534_, lean_object* v_x0_535_, lean_object* v_x1_536_, lean_object* v_zy_537_, lean_object* v_low_538_, lean_object* v_w0_539_, lean_object* v_w1_540_, lean_object* v_a_541_, lean_object* v_a_542_){
_start:
{
uint8_t v_low_boxed_543_; lean_object* v_res_544_; 
v_low_boxed_543_ = lean_unbox(v_low_538_);
v_res_544_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__0(v_T_532_, v_t_533_, v_A_534_, v_x0_535_, v_x1_536_, v_zy_537_, v_low_boxed_543_, v_w0_539_, v_w1_540_, v_a_541_, v_a_542_);
lean_dec(v_zy_537_);
lean_dec(v_x1_536_);
lean_dec(v_x0_535_);
lean_dec_ref(v_A_534_);
lean_dec_ref(v_t_533_);
return v_res_544_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF(lean_object* v_T_553_, lean_object* v_t_554_, lean_object* v_c_555_, lean_object* v_A_556_, lean_object* v_D_557_, lean_object* v_x0_558_, lean_object* v_x1_559_, lean_object* v_y0_560_, lean_object* v_y1_561_){
_start:
{
lean_object* v_S_562_; lean_object* v_b_563_; lean_object* v_ray_564_; lean_object* v_R_565_; lean_object* v_m0_566_; lean_object* v_m1_567_; lean_object* v_one_568_; lean_object* v_V_569_; lean_object* v_H_570_; lean_object* v_h_571_; uint8_t v_low_572_; lean_object* v___x_573_; lean_object* v_w0_574_; lean_object* v_side_575_; lean_object* v_w1_576_; lean_object* v_side_577_; uint8_t v___x_578_; 
v_S_562_ = lean_ctor_get(v_T_553_, 0);
v_b_563_ = lean_ctor_get(v_S_562_, 0);
v_ray_564_ = lean_ctor_get(v_T_553_, 1);
v_R_565_ = lean_ctor_get(v_S_562_, 1);
lean_inc_ref(v_R_565_);
v_m0_566_ = lean_ctor_get(v_t_554_, 0);
lean_inc(v_m0_566_);
v_m1_567_ = lean_ctor_get(v_t_554_, 1);
lean_inc(v_m1_567_);
v_one_568_ = lean_ctor_get(v_b_563_, 3);
v_V_569_ = lean_ctor_get(v_b_563_, 4);
lean_inc_ref(v_V_569_);
v_H_570_ = lean_ctor_get(v_b_563_, 5);
lean_inc_ref(v_H_570_);
v_h_571_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_563_);
lean_inc_ref(v_T_553_);
v_low_572_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_low(v_T_553_, v_t_554_);
lean_inc(v_ray_564_);
v___x_573_ = lean_nat_to_int(v_ray_564_);
v_w0_574_ = lp_SqPack_SqPack_O1_Tangent_shadeOf(v_h_571_, v_c_555_, v___x_573_, v_low_572_, v_m0_566_);
v_side_575_ = lean_ctor_get(v_w0_574_, 0);
v_w1_576_ = lp_SqPack_SqPack_O1_Tangent_shadeOf(v_h_571_, v_c_555_, v___x_573_, v_low_572_, v_m1_567_);
lean_dec(v___x_573_);
v_side_577_ = lean_ctor_get(v_w1_576_, 0);
v___x_578_ = lp_SqPack_SqPack_O1_Tangent_Turn_ok(v_t_554_);
if (v___x_578_ == 0)
{
lean_dec_ref(v_w1_576_);
lean_dec_ref(v_w0_574_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
lean_dec_ref(v_t_554_);
lean_dec_ref(v_T_553_);
return v___x_578_;
}
else
{
lean_object* v___x_579_; lean_object* v___x_580_; uint8_t v___x_581_; 
v___x_579_ = lean_unsigned_to_nat(0u);
v___x_580_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_rowF___closed__0);
v___x_581_ = lean_int_dec_le(v___x_580_, v_c_555_);
if (v___x_581_ == 0)
{
lean_dec_ref(v_w1_576_);
lean_dec_ref(v_w0_574_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
lean_dec_ref(v_t_554_);
lean_dec_ref(v_T_553_);
return v___x_581_;
}
else
{
lean_object* v___x_582_; lean_object* v___x_583_; lean_object* v___x_584_; lean_object* v___x_585_; lean_object* v___x_586_; lean_object* v___x_587_; lean_object* v_zy_588_; lean_object* v___x_589_; lean_object* v___x_590_; lean_object* v___x_591_; lean_object* v___x_592_; lean_object* v___x_593_; lean_object* v___x_594_; lean_object* v_zx_595_; lean_object* v___x_596_; lean_object* v___x_597_; lean_object* v___x_598_; lean_object* v___x_599_; lean_object* v___x_600_; lean_object* v___x_601_; lean_object* v___x_602_; lean_object* v___x_603_; lean_object* v_qv_604_; uint8_t v_kind_605_; lean_object* v___x_606_; lean_object* v___f_607_; lean_object* v___f_608_; lean_object* v___f_609_; lean_object* v___f_610_; lean_object* v___f_611_; lean_object* v___f_612_; lean_object* v___f_613_; lean_object* v___f_614_; lean_object* v_pv_615_; lean_object* v_ph_616_; lean_object* v_qh_617_; lean_object* v___x_618_; lean_object* v___x_619_; lean_object* v_need_620_; lean_object* v___x_659_; lean_object* v___x_660_; uint8_t v___x_661_; 
v___x_582_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_557_, v_h_571_, v_m0_566_, v_y0_560_);
v___x_583_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_557_, v_h_571_, v_m0_566_, v_y1_561_);
v___x_584_ = lean_int_add(v___x_582_, v___x_583_);
lean_dec(v___x_583_);
lean_dec(v___x_582_);
v___x_585_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_557_, v_h_571_, v_m1_567_, v_y0_560_);
v___x_586_ = lean_int_add(v___x_584_, v___x_585_);
lean_dec(v___x_585_);
lean_dec(v___x_584_);
v___x_587_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_557_, v_h_571_, v_m1_567_, v_y1_561_);
v_zy_588_ = lean_int_add(v___x_586_, v___x_587_);
lean_dec(v___x_587_);
lean_dec(v___x_586_);
v___x_589_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_556_, v_h_571_, v_m0_566_, v_x0_558_);
v___x_590_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_556_, v_h_571_, v_m0_566_, v_x1_559_);
v___x_591_ = lean_int_add(v___x_589_, v___x_590_);
lean_dec(v___x_590_);
lean_dec(v___x_589_);
v___x_592_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_556_, v_h_571_, v_m1_567_, v_x0_558_);
v___x_593_ = lean_int_add(v___x_591_, v___x_592_);
lean_dec(v___x_592_);
lean_dec(v___x_591_);
v___x_594_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_556_, v_h_571_, v_m1_567_, v_x1_559_);
v_zx_595_ = lean_int_add(v___x_593_, v___x_594_);
lean_dec(v___x_594_);
lean_dec(v___x_593_);
lean_inc_ref_n(v_V_569_, 2);
v___x_596_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_A_556_, v_V_569_, v_h_571_, v_x0_558_, v_x1_559_);
v___x_597_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeOf___closed__0);
lean_inc_ref_n(v_H_570_, 2);
v___x_598_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_D_557_, v_H_570_, v_h_571_, v_y0_560_, v_y1_561_);
v___x_599_ = lean_obj_once(&lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0, &lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0_once, _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1___closed__0);
lean_inc_ref_n(v_T_553_, 4);
v___x_600_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_listF(v_T_553_, v_t_554_, v_A_556_, v_x0_558_, v_x1_559_, v_side_575_, v_side_577_);
lean_inc(v_zy_588_);
lean_inc(v_x1_559_);
lean_inc(v_x0_558_);
lean_inc_ref(v_A_556_);
lean_inc_ref_n(v_t_554_, 2);
lean_inc_n(v_h_571_, 2);
v___x_601_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_pickOf___boxed), 9, 8);
lean_closure_set(v___x_601_, 0, v_V_569_);
lean_closure_set(v___x_601_, 1, v_h_571_);
lean_closure_set(v___x_601_, 2, v_t_554_);
lean_closure_set(v___x_601_, 3, v_A_556_);
lean_closure_set(v___x_601_, 4, v_x0_558_);
lean_closure_set(v___x_601_, 5, v_x1_559_);
lean_closure_set(v___x_601_, 6, v_zy_588_);
lean_closure_set(v___x_601_, 7, v___x_597_);
lean_inc(v_zx_595_);
lean_inc(v_y1_561_);
lean_inc(v_y0_560_);
lean_inc_ref(v_D_557_);
v___x_602_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_pickOf___boxed), 9, 8);
lean_closure_set(v___x_602_, 0, v_H_570_);
lean_closure_set(v___x_602_, 1, v_h_571_);
lean_closure_set(v___x_602_, 2, v_t_554_);
lean_closure_set(v___x_602_, 3, v_D_557_);
lean_closure_set(v___x_602_, 4, v_y0_560_);
lean_closure_set(v___x_602_, 5, v_y1_561_);
lean_closure_set(v___x_602_, 6, v_zx_595_);
lean_closure_set(v___x_602_, 7, v___x_599_);
v___x_603_ = lean_box(0);
lean_inc_ref(v_w1_576_);
lean_inc_ref(v_w0_574_);
v_qv_604_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__0(v_T_553_, v_t_554_, v_A_556_, v_x0_558_, v_x1_559_, v_zy_588_, v_low_572_, v_w0_574_, v_w1_576_, v___x_600_, v___x_603_);
lean_dec(v_zy_588_);
v_kind_605_ = lean_ctor_get_uint8(v_A_556_, sizeof(void*)*1);
v___x_606_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_listF(v_T_553_, v_t_554_, v_D_557_, v_y0_560_, v_y1_561_, v_side_575_, v_side_577_);
v___f_607_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__0));
v___f_608_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__1));
v___f_609_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__2));
v___f_610_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__3));
v___f_611_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__4));
v___f_612_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__5));
v___f_613_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__6));
v___f_614_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___closed__7));
v_pv_615_ = lp_SqPack_SqPack_O1_Tangent_picksOf(v___x_596_, v___x_601_);
v_ph_616_ = lp_SqPack_SqPack_O1_Tangent_picksOf(v___x_598_, v___x_602_);
v_qh_617_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_boundF_spec__1(v_T_553_, v_t_554_, v_D_557_, v_y0_560_, v_y1_561_, v_zx_595_, v_low_572_, v_w0_574_, v_w1_576_, v___x_606_, v___x_603_);
lean_dec(v_zx_595_);
lean_inc(v_one_568_);
v___x_618_ = lean_nat_to_int(v_one_568_);
v___x_619_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_metF___closed__0);
v_need_620_ = lean_int_mul(v___x_618_, v___x_619_);
lean_dec(v___x_618_);
v___x_659_ = lean_box(v_kind_605_);
v___x_660_ = lean_obj_tag_nat(v___x_659_);
lean_dec(v___x_659_);
v___x_661_ = lean_nat_dec_eq(v___x_660_, v___x_579_);
if (v___x_661_ == 0)
{
uint8_t v_kind_662_; lean_object* v___x_663_; lean_object* v___x_664_; uint8_t v___x_665_; 
v_kind_662_ = lean_ctor_get_uint8(v_D_557_, sizeof(void*)*1);
v___x_663_ = lean_box(v_kind_662_);
v___x_664_ = lean_obj_tag_nat(v___x_663_);
lean_dec(v___x_663_);
v___x_665_ = lean_nat_dec_eq(v___x_664_, v___x_579_);
if (v___x_665_ == 0)
{
goto v___jp_621_;
}
else
{
goto v___jp_657_;
}
}
else
{
goto v___jp_657_;
}
v___jp_621_:
{
uint8_t v___x_622_; 
v___x_622_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_zone(v_T_553_, v_t_554_, v_A_556_, v_D_557_);
lean_dec_ref(v_t_554_);
if (v___x_622_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_622_;
}
else
{
uint8_t v___x_623_; 
lean_inc(v_pv_615_);
v___x_623_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_V_569_, v_A_556_, v_h_571_, v_pv_615_);
if (v___x_623_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_623_;
}
else
{
uint8_t v___x_624_; 
lean_inc(v_ph_616_);
v___x_624_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_H_570_, v_D_557_, v_h_571_, v_ph_616_);
if (v___x_624_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_624_;
}
else
{
lean_object* v___x_625_; lean_object* v___x_626_; lean_object* v___x_627_; uint8_t v___x_628_; 
lean_inc(v_qv_604_);
lean_inc(v_pv_615_);
v___x_625_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_557_, v_h_571_, v_V_569_, v_pv_615_, v_R_565_, v_qv_604_, v_y0_560_, v_m0_566_, v___f_607_, v___f_608_);
lean_inc(v_qh_617_);
lean_inc(v_ph_616_);
v___x_626_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_556_, v_h_571_, v_H_570_, v_ph_616_, v_R_565_, v_qh_617_, v_x0_558_, v_m0_566_, v___f_607_, v___f_608_);
v___x_627_ = lean_int_add(v___x_625_, v___x_626_);
lean_dec(v___x_626_);
lean_dec(v___x_625_);
v___x_628_ = lean_int_dec_le(v_need_620_, v___x_627_);
lean_dec(v___x_627_);
if (v___x_628_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_628_;
}
else
{
lean_object* v___x_629_; lean_object* v___x_630_; lean_object* v___x_631_; uint8_t v___x_632_; 
lean_inc(v_qv_604_);
lean_inc(v_pv_615_);
v___x_629_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_557_, v_h_571_, v_V_569_, v_pv_615_, v_R_565_, v_qv_604_, v_y1_561_, v_m0_566_, v___f_607_, v___f_608_);
lean_inc(v_qh_617_);
lean_inc(v_ph_616_);
v___x_630_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_556_, v_h_571_, v_H_570_, v_ph_616_, v_R_565_, v_qh_617_, v_x0_558_, v_m0_566_, v___f_609_, v___f_610_);
v___x_631_ = lean_int_add(v___x_629_, v___x_630_);
lean_dec(v___x_630_);
lean_dec(v___x_629_);
v___x_632_ = lean_int_dec_le(v_need_620_, v___x_631_);
lean_dec(v___x_631_);
if (v___x_632_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_632_;
}
else
{
lean_object* v___x_633_; lean_object* v___x_634_; lean_object* v___x_635_; uint8_t v___x_636_; 
lean_inc(v_qv_604_);
lean_inc(v_pv_615_);
v___x_633_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_557_, v_h_571_, v_V_569_, v_pv_615_, v_R_565_, v_qv_604_, v_y0_560_, v_m0_566_, v___f_609_, v___f_610_);
lean_inc(v_qh_617_);
lean_inc(v_ph_616_);
v___x_634_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_556_, v_h_571_, v_H_570_, v_ph_616_, v_R_565_, v_qh_617_, v_x1_559_, v_m0_566_, v___f_607_, v___f_608_);
v___x_635_ = lean_int_add(v___x_633_, v___x_634_);
lean_dec(v___x_634_);
lean_dec(v___x_633_);
v___x_636_ = lean_int_dec_le(v_need_620_, v___x_635_);
lean_dec(v___x_635_);
if (v___x_636_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_636_;
}
else
{
lean_object* v___x_637_; lean_object* v___x_638_; lean_object* v___x_639_; uint8_t v___x_640_; 
lean_inc(v_qv_604_);
lean_inc(v_pv_615_);
v___x_637_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_557_, v_h_571_, v_V_569_, v_pv_615_, v_R_565_, v_qv_604_, v_y1_561_, v_m0_566_, v___f_609_, v___f_610_);
lean_inc(v_qh_617_);
lean_inc(v_ph_616_);
v___x_638_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_556_, v_h_571_, v_H_570_, v_ph_616_, v_R_565_, v_qh_617_, v_x1_559_, v_m0_566_, v___f_609_, v___f_610_);
lean_dec(v_m0_566_);
v___x_639_ = lean_int_add(v___x_637_, v___x_638_);
lean_dec(v___x_638_);
lean_dec(v___x_637_);
v___x_640_ = lean_int_dec_le(v_need_620_, v___x_639_);
lean_dec(v___x_639_);
if (v___x_640_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_640_;
}
else
{
lean_object* v___x_641_; lean_object* v___x_642_; lean_object* v___x_643_; uint8_t v___x_644_; 
lean_inc(v_qv_604_);
lean_inc(v_pv_615_);
v___x_641_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_557_, v_h_571_, v_V_569_, v_pv_615_, v_R_565_, v_qv_604_, v_y0_560_, v_m1_567_, v___f_611_, v___f_612_);
lean_inc(v_qh_617_);
lean_inc(v_ph_616_);
v___x_642_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_556_, v_h_571_, v_H_570_, v_ph_616_, v_R_565_, v_qh_617_, v_x0_558_, v_m1_567_, v___f_611_, v___f_612_);
v___x_643_ = lean_int_add(v___x_641_, v___x_642_);
lean_dec(v___x_642_);
lean_dec(v___x_641_);
v___x_644_ = lean_int_dec_le(v_need_620_, v___x_643_);
lean_dec(v___x_643_);
if (v___x_644_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_644_;
}
else
{
lean_object* v___x_645_; lean_object* v___x_646_; lean_object* v___x_647_; uint8_t v___x_648_; 
lean_inc(v_qv_604_);
lean_inc(v_pv_615_);
v___x_645_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_557_, v_h_571_, v_V_569_, v_pv_615_, v_R_565_, v_qv_604_, v_y1_561_, v_m1_567_, v___f_611_, v___f_612_);
lean_inc(v_qh_617_);
lean_inc(v_ph_616_);
v___x_646_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_556_, v_h_571_, v_H_570_, v_ph_616_, v_R_565_, v_qh_617_, v_x0_558_, v_m1_567_, v___f_613_, v___f_614_);
lean_dec(v_x0_558_);
v___x_647_ = lean_int_add(v___x_645_, v___x_646_);
lean_dec(v___x_646_);
lean_dec(v___x_645_);
v___x_648_ = lean_int_dec_le(v_need_620_, v___x_647_);
lean_dec(v___x_647_);
if (v___x_648_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_648_;
}
else
{
lean_object* v___x_649_; lean_object* v___x_650_; lean_object* v___x_651_; uint8_t v___x_652_; 
lean_inc(v_qv_604_);
lean_inc(v_pv_615_);
v___x_649_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_557_, v_h_571_, v_V_569_, v_pv_615_, v_R_565_, v_qv_604_, v_y0_560_, v_m1_567_, v___f_613_, v___f_614_);
lean_dec(v_y0_560_);
lean_inc(v_qh_617_);
lean_inc(v_ph_616_);
v___x_650_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_556_, v_h_571_, v_H_570_, v_ph_616_, v_R_565_, v_qh_617_, v_x1_559_, v_m1_567_, v___f_611_, v___f_612_);
v___x_651_ = lean_int_add(v___x_649_, v___x_650_);
lean_dec(v___x_650_);
lean_dec(v___x_649_);
v___x_652_ = lean_int_dec_le(v_need_620_, v___x_651_);
lean_dec(v___x_651_);
if (v___x_652_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_x1_559_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
return v___x_652_;
}
else
{
lean_object* v___x_653_; lean_object* v___x_654_; lean_object* v___x_655_; uint8_t v___x_656_; 
v___x_653_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__8(v_D_557_, v_h_571_, v_V_569_, v_pv_615_, v_R_565_, v_qv_604_, v_y1_561_, v_m1_567_, v___f_613_, v___f_614_);
lean_dec(v_y1_561_);
lean_dec_ref(v_V_569_);
lean_dec_ref(v_D_557_);
v___x_654_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___lam__12(v_A_556_, v_h_571_, v_H_570_, v_ph_616_, v_R_565_, v_qh_617_, v_x1_559_, v_m1_567_, v___f_613_, v___f_614_);
lean_dec(v_m1_567_);
lean_dec(v_x1_559_);
lean_dec_ref(v_R_565_);
lean_dec_ref(v_H_570_);
lean_dec(v_h_571_);
lean_dec_ref(v_A_556_);
v___x_655_ = lean_int_add(v___x_653_, v___x_654_);
lean_dec(v___x_654_);
lean_dec(v___x_653_);
v___x_656_ = lean_int_dec_le(v_need_620_, v___x_655_);
lean_dec(v___x_655_);
lean_dec(v_need_620_);
return v___x_656_;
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
v___jp_657_:
{
uint8_t v___x_658_; 
v___x_658_ = lean_int_dec_lt(v___x_580_, v_m0_566_);
if (v___x_658_ == 0)
{
lean_dec(v_need_620_);
lean_dec(v_qh_617_);
lean_dec(v_ph_616_);
lean_dec(v_pv_615_);
lean_dec(v_qv_604_);
lean_dec(v_h_571_);
lean_dec_ref(v_H_570_);
lean_dec_ref(v_V_569_);
lean_dec(v_m1_567_);
lean_dec(v_m0_566_);
lean_dec_ref(v_R_565_);
lean_dec(v_y1_561_);
lean_dec(v_y0_560_);
lean_dec(v_x1_559_);
lean_dec(v_x0_558_);
lean_dec_ref(v_D_557_);
lean_dec_ref(v_A_556_);
lean_dec_ref(v_t_554_);
lean_dec_ref(v_T_553_);
return v___x_658_;
}
else
{
goto v___jp_621_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF___boxed(lean_object* v_T_666_, lean_object* v_t_667_, lean_object* v_c_668_, lean_object* v_A_669_, lean_object* v_D_670_, lean_object* v_x0_671_, lean_object* v_x1_672_, lean_object* v_y0_673_, lean_object* v_y1_674_){
_start:
{
uint8_t v_res_675_; lean_object* v_r_676_; 
v_res_675_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF(v_T_666_, v_t_667_, v_c_668_, v_A_669_, v_D_670_, v_x0_671_, v_x1_672_, v_y0_673_, v_y1_674_);
lean_dec(v_c_668_);
v_r_676_ = lean_box(v_res_675_);
return v_r_676_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0(void){
_start:
{
lean_object* v___x_677_; lean_object* v___x_678_; 
v___x_677_ = lean_unsigned_to_nat(2u);
v___x_678_ = lean_nat_to_int(v___x_677_);
return v___x_678_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF(lean_object* v_T_679_, lean_object* v_edge_680_, lean_object* v_A_681_, lean_object* v_D_682_, lean_object* v_x_683_, lean_object* v_x_684_, lean_object* v_x_685_, lean_object* v_x_686_, lean_object* v_x_687_){
_start:
{
lean_object* v_zero_688_; uint8_t v_isZero_689_; 
v_zero_688_ = lean_unsigned_to_nat(0u);
v_isZero_689_ = lean_nat_dec_eq(v_x_683_, v_zero_688_);
if (v_isZero_689_ == 1)
{
uint8_t v___x_690_; 
lean_dec_ref(v_x_687_);
lean_dec_ref(v_x_686_);
lean_dec(v_x_685_);
lean_dec(v_x_684_);
lean_dec(v_x_683_);
lean_dec_ref(v_D_682_);
lean_dec_ref(v_A_681_);
lean_dec_ref(v_T_679_);
v___x_690_ = 0;
return v___x_690_;
}
else
{
lean_object* v_S_691_; lean_object* v_b_692_; lean_object* v_P_693_; lean_object* v_w_694_; lean_object* v___x_695_; lean_object* v___x_696_; lean_object* v___x_697_; lean_object* v_u_698_; lean_object* v_fst_699_; lean_object* v_snd_700_; uint8_t v___x_701_; 
v_S_691_ = lean_ctor_get(v_T_679_, 0);
v_b_692_ = lean_ctor_get(v_S_691_, 0);
v_P_693_ = lean_ctor_get(v_b_692_, 0);
v_w_694_ = lean_ctor_get(v_b_692_, 1);
v___x_695_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_692_);
v___x_696_ = lean_nat_mul(v_P_693_, v_w_694_);
v___x_697_ = lean_nat_to_int(v___x_696_);
v_u_698_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_A_681_, v___x_695_, v_edge_680_, v___x_697_, v_x_684_, v_x_685_, v_x_686_);
v_fst_699_ = lean_ctor_get(v_u_698_, 0);
v_snd_700_ = lean_ctor_get(v_u_698_, 1);
v___x_701_ = lean_int_dec_lt(v_snd_700_, v_fst_699_);
if (v___x_701_ == 0)
{
lean_object* v_v_702_; lean_object* v_fst_703_; lean_object* v_snd_704_; uint8_t v___x_705_; 
v_v_702_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_D_682_, v___x_695_, v_edge_680_, v___x_697_, v_x_684_, v_x_685_, v_x_687_);
lean_dec(v___x_697_);
lean_dec(v___x_695_);
v_fst_703_ = lean_ctor_get(v_v_702_, 0);
v_snd_704_ = lean_ctor_get(v_v_702_, 1);
v___x_705_ = lean_int_dec_lt(v_snd_704_, v_fst_703_);
if (v___x_705_ == 0)
{
lean_object* v___x_706_; lean_object* v___x_707_; uint8_t v___x_708_; 
lean_inc(v_x_685_);
lean_inc(v_x_684_);
v___x_706_ = lp_SqPack_SqPack_O1_Tangent_turnOf(v_x_684_, v_x_685_);
v___x_707_ = lp_SqPack_SqPack_O1_Tangent_midC(v_x_684_, v_x_685_);
lean_inc(v_snd_704_);
lean_inc(v_fst_703_);
lean_inc(v_snd_700_);
lean_inc(v_fst_699_);
lean_inc_ref(v_D_682_);
lean_inc_ref(v_A_681_);
lean_inc_ref(v_T_679_);
v___x_708_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_boundF(v_T_679_, v___x_706_, v___x_707_, v_A_681_, v_D_682_, v_fst_699_, v_snd_700_, v_fst_703_, v_snd_704_);
lean_dec(v___x_707_);
if (v___x_708_ == 0)
{
lean_object* v_one_709_; lean_object* v_n_710_; lean_object* v___x_711_; lean_object* v___x_712_; uint8_t v___x_713_; 
v_one_709_ = lean_unsigned_to_nat(1u);
v_n_710_ = lean_nat_sub(v_x_683_, v_one_709_);
lean_dec(v_x_683_);
lean_inc(v_P_693_);
v___x_711_ = lean_nat_to_int(v_P_693_);
v___x_712_ = lp_SqPack_SqPack_O1_Tangent_pick(v___x_711_, v_A_681_, v_D_682_, v_x_684_, v_x_685_, v_u_698_, v_v_702_);
lean_dec(v___x_711_);
v___x_713_ = lean_nat_dec_eq(v___x_712_, v_zero_688_);
if (v___x_713_ == 0)
{
uint8_t v___x_714_; 
v___x_714_ = lean_nat_dec_eq(v___x_712_, v_one_709_);
if (v___x_714_ == 0)
{
lean_object* v___x_716_; uint8_t v_isShared_717_; uint8_t v_isSharedCheck_729_; 
lean_inc(v_snd_704_);
lean_inc(v_fst_703_);
v_isSharedCheck_729_ = !lean_is_exclusive(v_v_702_);
if (v_isSharedCheck_729_ == 0)
{
lean_object* v_unused_730_; lean_object* v_unused_731_; 
v_unused_730_ = lean_ctor_get(v_v_702_, 1);
lean_dec(v_unused_730_);
v_unused_731_ = lean_ctor_get(v_v_702_, 0);
lean_dec(v_unused_731_);
v___x_716_ = v_v_702_;
v_isShared_717_ = v_isSharedCheck_729_;
goto v_resetjp_715_;
}
else
{
lean_dec(v_v_702_);
v___x_716_ = lean_box(0);
v_isShared_717_ = v_isSharedCheck_729_;
goto v_resetjp_715_;
}
v_resetjp_715_:
{
lean_object* v___x_718_; uint8_t v___x_719_; 
v___x_718_ = lean_unsigned_to_nat(2u);
v___x_719_ = lean_nat_dec_eq(v___x_712_, v___x_718_);
lean_dec(v___x_712_);
if (v___x_719_ == 0)
{
lean_del_object(v___x_716_);
lean_dec(v_n_710_);
lean_dec(v_snd_704_);
lean_dec(v_fst_703_);
lean_dec_ref(v_u_698_);
lean_dec(v_x_685_);
lean_dec(v_x_684_);
lean_dec_ref(v_D_682_);
lean_dec_ref(v_A_681_);
lean_dec_ref(v_T_679_);
return v___x_708_;
}
else
{
lean_object* v___x_720_; lean_object* v___x_721_; lean_object* v___x_722_; lean_object* v___x_724_; 
v___x_720_ = lean_int_add(v_fst_703_, v_snd_704_);
v___x_721_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0);
v___x_722_ = lean_int_ediv(v___x_720_, v___x_721_);
lean_dec(v___x_720_);
lean_inc(v___x_722_);
if (v_isShared_717_ == 0)
{
lean_ctor_set(v___x_716_, 1, v___x_722_);
v___x_724_ = v___x_716_;
goto v_reusejp_723_;
}
else
{
lean_object* v_reuseFailAlloc_728_; 
v_reuseFailAlloc_728_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_728_, 0, v_fst_703_);
lean_ctor_set(v_reuseFailAlloc_728_, 1, v___x_722_);
v___x_724_ = v_reuseFailAlloc_728_;
goto v_reusejp_723_;
}
v_reusejp_723_:
{
uint8_t v___x_725_; 
lean_inc_ref(v_u_698_);
lean_inc(v_x_685_);
lean_inc(v_x_684_);
lean_inc(v_n_710_);
lean_inc_ref(v_D_682_);
lean_inc_ref(v_A_681_);
lean_inc_ref(v_T_679_);
v___x_725_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF(v_T_679_, v_edge_680_, v_A_681_, v_D_682_, v_n_710_, v_x_684_, v_x_685_, v_u_698_, v___x_724_);
if (v___x_725_ == 0)
{
lean_dec(v___x_722_);
lean_dec(v_n_710_);
lean_dec(v_snd_704_);
lean_dec_ref(v_u_698_);
lean_dec(v_x_685_);
lean_dec(v_x_684_);
lean_dec_ref(v_D_682_);
lean_dec_ref(v_A_681_);
lean_dec_ref(v_T_679_);
return v___x_708_;
}
else
{
lean_object* v___x_726_; 
v___x_726_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_726_, 0, v___x_722_);
lean_ctor_set(v___x_726_, 1, v_snd_704_);
v_x_683_ = v_n_710_;
v_x_686_ = v_u_698_;
v_x_687_ = v___x_726_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_733_; uint8_t v_isShared_734_; uint8_t v_isSharedCheck_744_; 
lean_inc(v_snd_700_);
lean_inc(v_fst_699_);
lean_dec(v___x_712_);
v_isSharedCheck_744_ = !lean_is_exclusive(v_u_698_);
if (v_isSharedCheck_744_ == 0)
{
lean_object* v_unused_745_; lean_object* v_unused_746_; 
v_unused_745_ = lean_ctor_get(v_u_698_, 1);
lean_dec(v_unused_745_);
v_unused_746_ = lean_ctor_get(v_u_698_, 0);
lean_dec(v_unused_746_);
v___x_733_ = v_u_698_;
v_isShared_734_ = v_isSharedCheck_744_;
goto v_resetjp_732_;
}
else
{
lean_dec(v_u_698_);
v___x_733_ = lean_box(0);
v_isShared_734_ = v_isSharedCheck_744_;
goto v_resetjp_732_;
}
v_resetjp_732_:
{
lean_object* v___x_735_; lean_object* v___x_736_; lean_object* v___x_737_; lean_object* v___x_739_; 
v___x_735_ = lean_int_add(v_fst_699_, v_snd_700_);
v___x_736_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0);
v___x_737_ = lean_int_ediv(v___x_735_, v___x_736_);
lean_dec(v___x_735_);
lean_inc(v___x_737_);
if (v_isShared_734_ == 0)
{
lean_ctor_set(v___x_733_, 1, v___x_737_);
v___x_739_ = v___x_733_;
goto v_reusejp_738_;
}
else
{
lean_object* v_reuseFailAlloc_743_; 
v_reuseFailAlloc_743_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_743_, 0, v_fst_699_);
lean_ctor_set(v_reuseFailAlloc_743_, 1, v___x_737_);
v___x_739_ = v_reuseFailAlloc_743_;
goto v_reusejp_738_;
}
v_reusejp_738_:
{
uint8_t v___x_740_; 
lean_inc_ref(v_v_702_);
lean_inc(v_x_685_);
lean_inc(v_x_684_);
lean_inc(v_n_710_);
lean_inc_ref(v_D_682_);
lean_inc_ref(v_A_681_);
lean_inc_ref(v_T_679_);
v___x_740_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF(v_T_679_, v_edge_680_, v_A_681_, v_D_682_, v_n_710_, v_x_684_, v_x_685_, v___x_739_, v_v_702_);
if (v___x_740_ == 0)
{
lean_dec(v___x_737_);
lean_dec(v_n_710_);
lean_dec_ref(v_v_702_);
lean_dec(v_snd_700_);
lean_dec(v_x_685_);
lean_dec(v_x_684_);
lean_dec_ref(v_D_682_);
lean_dec_ref(v_A_681_);
lean_dec_ref(v_T_679_);
return v___x_708_;
}
else
{
lean_object* v___x_741_; 
v___x_741_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_741_, 0, v___x_737_);
lean_ctor_set(v___x_741_, 1, v_snd_700_);
v_x_683_ = v_n_710_;
v_x_686_ = v___x_741_;
v_x_687_ = v_v_702_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_747_; lean_object* v___x_748_; lean_object* v___x_749_; uint8_t v___x_750_; 
lean_dec(v___x_712_);
v___x_747_ = lean_int_add(v_x_684_, v_x_685_);
v___x_748_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___closed__0);
v___x_749_ = lean_int_ediv(v___x_747_, v___x_748_);
lean_dec(v___x_747_);
lean_inc_ref(v_v_702_);
lean_inc_ref(v_u_698_);
lean_inc(v___x_749_);
lean_inc(v_n_710_);
lean_inc_ref(v_D_682_);
lean_inc_ref(v_A_681_);
lean_inc_ref(v_T_679_);
v___x_750_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF(v_T_679_, v_edge_680_, v_A_681_, v_D_682_, v_n_710_, v_x_684_, v___x_749_, v_u_698_, v_v_702_);
if (v___x_750_ == 0)
{
lean_dec(v___x_749_);
lean_dec(v_n_710_);
lean_dec_ref(v_v_702_);
lean_dec_ref(v_u_698_);
lean_dec(v_x_685_);
lean_dec_ref(v_D_682_);
lean_dec_ref(v_A_681_);
lean_dec_ref(v_T_679_);
return v___x_708_;
}
else
{
v_x_683_ = v_n_710_;
v_x_684_ = v___x_749_;
v_x_686_ = v_u_698_;
v_x_687_ = v_v_702_;
goto _start;
}
}
}
else
{
lean_dec_ref(v_v_702_);
lean_dec_ref(v_u_698_);
lean_dec(v_x_685_);
lean_dec(v_x_684_);
lean_dec(v_x_683_);
lean_dec_ref(v_D_682_);
lean_dec_ref(v_A_681_);
lean_dec_ref(v_T_679_);
return v___x_708_;
}
}
else
{
lean_dec_ref(v_v_702_);
lean_dec_ref(v_u_698_);
lean_dec(v_x_685_);
lean_dec(v_x_684_);
lean_dec(v_x_683_);
lean_dec_ref(v_D_682_);
lean_dec_ref(v_A_681_);
lean_dec_ref(v_T_679_);
return v___x_705_;
}
}
else
{
lean_dec_ref(v_u_698_);
lean_dec(v___x_697_);
lean_dec(v___x_695_);
lean_dec_ref(v_x_687_);
lean_dec(v_x_685_);
lean_dec(v_x_684_);
lean_dec(v_x_683_);
lean_dec_ref(v_D_682_);
lean_dec_ref(v_A_681_);
lean_dec_ref(v_T_679_);
return v___x_701_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF___boxed(lean_object* v_T_752_, lean_object* v_edge_753_, lean_object* v_A_754_, lean_object* v_D_755_, lean_object* v_x_756_, lean_object* v_x_757_, lean_object* v_x_758_, lean_object* v_x_759_, lean_object* v_x_760_){
_start:
{
uint8_t v_res_761_; lean_object* v_r_762_; 
v_res_761_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF(v_T_752_, v_edge_753_, v_A_754_, v_D_755_, v_x_756_, v_x_757_, v_x_758_, v_x_759_, v_x_760_);
lean_dec(v_edge_753_);
v_r_762_ = lean_box(v_res_761_);
return v_r_762_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_singleF(lean_object* v_T_763_, lean_object* v_p_764_, lean_object* v_k_765_, lean_object* v_i_766_, lean_object* v_j_767_){
_start:
{
lean_object* v_S_768_; lean_object* v___x_769_; lean_object* v___x_770_; 
v_S_768_ = lean_ctor_get(v_T_763_, 0);
v___x_769_ = lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(v_S_768_, v_p_764_, v_k_765_);
v___x_770_ = l_List_get_x3fInternal___redArg(v___x_769_, v_i_766_);
if (lean_obj_tag(v___x_770_) == 0)
{
uint8_t v___x_771_; 
lean_dec(v___x_769_);
lean_dec(v_j_767_);
lean_dec_ref(v_p_764_);
lean_dec_ref(v_T_763_);
v___x_771_ = 1;
return v___x_771_;
}
else
{
lean_object* v_val_772_; lean_object* v___x_773_; 
v_val_772_ = lean_ctor_get(v___x_770_, 0);
lean_inc(v_val_772_);
lean_dec_ref_known(v___x_770_, 1);
v___x_773_ = l_List_get_x3fInternal___redArg(v___x_769_, v_j_767_);
lean_dec(v___x_769_);
if (lean_obj_tag(v___x_773_) == 0)
{
uint8_t v___x_774_; 
lean_dec(v_val_772_);
lean_dec_ref(v_p_764_);
lean_dec_ref(v_T_763_);
v___x_774_ = 1;
return v___x_774_;
}
else
{
lean_object* v_val_775_; lean_object* v_edge_776_; lean_object* v_fuel_777_; lean_object* v___x_778_; lean_object* v___x_779_; lean_object* v___x_780_; lean_object* v___x_781_; lean_object* v___x_782_; lean_object* v___x_783_; lean_object* v___x_784_; lean_object* v___x_785_; lean_object* v___x_786_; uint8_t v___x_787_; 
v_val_775_ = lean_ctor_get(v___x_773_, 0);
lean_inc(v_val_775_);
lean_dec_ref_known(v___x_773_, 1);
v_edge_776_ = lean_ctor_get(v_p_764_, 0);
lean_inc_n(v_edge_776_, 3);
v_fuel_777_ = lean_ctor_get(v_p_764_, 2);
lean_inc(v_fuel_777_);
lean_dec_ref(v_p_764_);
v___x_778_ = lean_unsigned_to_nat(1048576u);
v___x_779_ = lean_nat_mul(v_k_765_, v___x_778_);
v___x_780_ = lean_nat_to_int(v___x_779_);
v___x_781_ = lean_unsigned_to_nat(1u);
v___x_782_ = lean_nat_add(v_k_765_, v___x_781_);
v___x_783_ = lean_nat_mul(v___x_782_, v___x_778_);
lean_dec(v___x_782_);
v___x_784_ = lean_nat_to_int(v___x_783_);
v___x_785_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_772_, v_edge_776_);
v___x_786_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_775_, v_edge_776_);
v___x_787_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solveF(v_T_763_, v_edge_776_, v_val_772_, v_val_775_, v_fuel_777_, v___x_780_, v___x_784_, v___x_785_, v___x_786_);
lean_dec(v_edge_776_);
return v___x_787_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_singleF___boxed(lean_object* v_T_788_, lean_object* v_p_789_, lean_object* v_k_790_, lean_object* v_i_791_, lean_object* v_j_792_){
_start:
{
uint8_t v_res_793_; lean_object* v_r_794_; 
v_res_793_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_singleF(v_T_788_, v_p_789_, v_k_790_, v_i_791_, v_j_792_);
lean_dec(v_k_790_);
v_r_794_ = lean_box(v_res_793_);
return v_r_794_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partF_spec__0(lean_object* v_R_795_, lean_object* v_r_796_, lean_object* v___x_797_, lean_object* v_T_798_, lean_object* v_p_799_, lean_object* v_x_800_){
_start:
{
if (lean_obj_tag(v_x_800_) == 0)
{
uint8_t v___x_801_; 
lean_dec_ref(v_p_799_);
lean_dec_ref(v_T_798_);
v___x_801_ = 1;
return v___x_801_;
}
else
{
lean_object* v_head_802_; lean_object* v_tail_803_; lean_object* v___x_804_; lean_object* v___x_805_; lean_object* v___x_806_; lean_object* v___x_807_; lean_object* v___x_808_; uint8_t v___x_809_; 
v_head_802_ = lean_ctor_get(v_x_800_, 0);
v_tail_803_ = lean_ctor_get(v_x_800_, 1);
v___x_804_ = lean_unsigned_to_nat(256u);
v___x_805_ = lean_nat_mul(v_head_802_, v_R_795_);
v___x_806_ = lean_nat_add(v___x_805_, v_r_796_);
lean_dec(v___x_805_);
v___x_807_ = lean_nat_div(v___x_806_, v___x_797_);
v___x_808_ = lean_nat_div(v___x_807_, v___x_797_);
v___x_809_ = lean_nat_dec_le(v___x_804_, v___x_808_);
if (v___x_809_ == 0)
{
lean_object* v___x_810_; lean_object* v___x_811_; uint8_t v___x_812_; 
v___x_810_ = lean_nat_mod(v___x_807_, v___x_797_);
lean_dec(v___x_807_);
v___x_811_ = lean_nat_mod(v___x_806_, v___x_797_);
lean_dec(v___x_806_);
lean_inc_ref(v_p_799_);
lean_inc_ref(v_T_798_);
v___x_812_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_singleF(v_T_798_, v_p_799_, v___x_808_, v___x_810_, v___x_811_);
lean_dec(v___x_808_);
if (v___x_812_ == 0)
{
lean_dec_ref(v_p_799_);
lean_dec_ref(v_T_798_);
return v___x_812_;
}
else
{
v_x_800_ = v_tail_803_;
goto _start;
}
}
else
{
lean_dec(v___x_808_);
lean_dec(v___x_807_);
lean_dec(v___x_806_);
v_x_800_ = v_tail_803_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partF_spec__0___boxed(lean_object* v_R_815_, lean_object* v_r_816_, lean_object* v___x_817_, lean_object* v_T_818_, lean_object* v_p_819_, lean_object* v_x_820_){
_start:
{
uint8_t v_res_821_; lean_object* v_r_822_; 
v_res_821_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partF_spec__0(v_R_815_, v_r_816_, v___x_817_, v_T_818_, v_p_819_, v_x_820_);
lean_dec(v_x_820_);
lean_dec(v___x_817_);
lean_dec(v_r_816_);
lean_dec(v_R_815_);
v_r_822_ = lean_box(v_res_821_);
return v_r_822_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_partF(lean_object* v_T_823_, lean_object* v_p_824_, lean_object* v_R_825_, lean_object* v_r_826_){
_start:
{
lean_object* v_S_827_; lean_object* v_b_828_; lean_object* v_P_829_; lean_object* v_w_830_; lean_object* v___x_831_; lean_object* v___x_832_; lean_object* v___x_833_; lean_object* v___x_834_; lean_object* v___x_835_; lean_object* v___x_836_; lean_object* v___x_837_; lean_object* v___x_838_; lean_object* v___x_839_; uint8_t v___x_840_; 
v_S_827_ = lean_ctor_get(v_T_823_, 0);
v_b_828_ = lean_ctor_get(v_S_827_, 0);
v_P_829_ = lean_ctor_get(v_b_828_, 0);
v_w_830_ = lean_ctor_get(v_b_828_, 1);
v___x_831_ = lean_unsigned_to_nat(256u);
v___x_832_ = lean_nat_mul(v_P_829_, v_w_830_);
v___x_833_ = lean_unsigned_to_nat(1u);
v___x_834_ = lean_nat_add(v___x_832_, v___x_833_);
lean_dec(v___x_832_);
v___x_835_ = lean_nat_mul(v___x_834_, v___x_834_);
v___x_836_ = lean_nat_mul(v___x_831_, v___x_835_);
lean_dec(v___x_835_);
v___x_837_ = lean_nat_div(v___x_836_, v_R_825_);
lean_dec(v___x_836_);
v___x_838_ = lean_nat_add(v___x_837_, v___x_833_);
lean_dec(v___x_837_);
v___x_839_ = l_List_range(v___x_838_);
v___x_840_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partF_spec__0(v_R_825_, v_r_826_, v___x_834_, v_T_823_, v_p_824_, v___x_839_);
lean_dec(v___x_839_);
lean_dec(v___x_834_);
return v___x_840_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_partF___boxed(lean_object* v_T_841_, lean_object* v_p_842_, lean_object* v_R_843_, lean_object* v_r_844_){
_start:
{
uint8_t v_res_845_; lean_object* v_r_846_; 
v_res_845_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_partF(v_T_841_, v_p_842_, v_R_843_, v_r_844_);
lean_dec(v_r_844_);
lean_dec(v_R_843_);
v_r_846_ = lean_box(v_res_845_);
return v_r_846_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_SqPack_SqPack_O1_SelectorRayCore(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_SqPack_SqPack_O1_SelectorFastCore(uint8_t builtin) {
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
res = initialize_SqPack_SqPack_O1_SelectorRayCore(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
