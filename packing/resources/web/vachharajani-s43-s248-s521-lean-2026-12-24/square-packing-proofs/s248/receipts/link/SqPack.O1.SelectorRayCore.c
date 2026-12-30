// Lean compiler output
// Module: SqPack.O1.SelectorRayCore
// Imports: public import Init public meta import Init public import SqPack.O1.SelectorData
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
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_shape(lean_object*);
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
lean_object* lean_int_sub(lean_object*, lean_object*);
lean_object* lean_nat_to_int(lean_object*);
lean_object* lean_int_mul(lean_object*, lean_object*);
lean_object* lean_int_add(lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_shift(lean_object*, lean_object*);
lean_object* lean_array_get_size(lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
lean_object* lean_int_neg(lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* lean_int_ediv(lean_object*, lean_object*);
uint8_t lean_int_dec_le(lean_object*, lean_object*);
lean_object* l_List_reverse___redArg(lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_use(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(lean_object*, lean_object*, lean_object*);
lean_object* l_List_get_x3fInternal___redArg(lean_object*, lean_object*);
lean_object* lean_nat_mul(lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Board_half(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_cut(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t lean_int_dec_lt(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_turnOf(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_midC(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Turn_ok(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_span(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_List_range_x27TR_go(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_pickOf___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_height(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_invZ(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_flatZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_steepZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_bendZ(lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_sideZ(lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_diagZ(lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_farZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_Int_toNat(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_picksOf(lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_highZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_lineSum(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_pick(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t lean_usize_dec_lt(size_t, size_t);
lean_object* lean_array_uget_borrowed(lean_object*, size_t);
lean_object* lean_array_uset(lean_object*, size_t, lean_object*);
size_t lean_usize_add(size_t, size_t);
size_t lean_array_size(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_ofRaw(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_List_range(lean_object*);
lean_object* lean_nat_mod(lean_object*, lean_object*);
lean_object* lean_array_mk(lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_even(lean_object*);
lean_object* lean_nat_div(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_light(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_fits(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_times(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_times___boxed(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_far(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_far___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_high(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_high___boxed(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F0(lean_object*, uint8_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F0___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F1(lean_object*, uint8_t, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F1___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q0(lean_object*, uint8_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q0___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q1(lean_object*, uint8_t, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q1___boxed(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shadeZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shadeZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offLowZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offLowZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offHighZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offHighZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rayZ(lean_object*, lean_object*, lean_object*, lean_object*, uint8_t, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rayZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, uint8_t, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bend___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_shape(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_shape___boxed(lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_low(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_low___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_zone(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_zone___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_use(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_use___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_list_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_list_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_list(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_list___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__0(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__0___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__1(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__1___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__4(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__4___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__2(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__2___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__10(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__10___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__3(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__3___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__7(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__7___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__5(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__5___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__14(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__14___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__6(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__6___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__0 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__0_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__1___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__1 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__1_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__4___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__2 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__2_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__2___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__3 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__3_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__10___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__4 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__4_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__3___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__5 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__5_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__7___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__6 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__6_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__7_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__5___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__7 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__7_value;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_bound(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_task(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_task___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_part_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_part_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_part(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_part___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_single(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_single___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partQ_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partQ_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_partQ(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_partQ___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_even_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_even_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_even(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_even___boxed(lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_ready(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_ready___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Array_Basic_0__Array_mapMUnsafe_map___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__0(size_t, size_t, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Array_Basic_0__Array_mapMUnsafe_map___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__2(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__2___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__1(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_ofRaw(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_ofRaw___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_times(lean_object* v_x_1_, lean_object* v_k_2_){
_start:
{
lean_object* v_e_3_; lean_object* v_f_4_; lean_object* v_q_5_; lean_object* v___x_7_; uint8_t v_isShared_8_; uint8_t v_isSharedCheck_15_; 
v_e_3_ = lean_ctor_get(v_x_1_, 0);
v_f_4_ = lean_ctor_get(v_x_1_, 1);
v_q_5_ = lean_ctor_get(v_x_1_, 2);
v_isSharedCheck_15_ = !lean_is_exclusive(v_x_1_);
if (v_isSharedCheck_15_ == 0)
{
v___x_7_ = v_x_1_;
v_isShared_8_ = v_isSharedCheck_15_;
goto v_resetjp_6_;
}
else
{
lean_inc(v_q_5_);
lean_inc(v_f_4_);
lean_inc(v_e_3_);
lean_dec(v_x_1_);
v___x_7_ = lean_box(0);
v_isShared_8_ = v_isSharedCheck_15_;
goto v_resetjp_6_;
}
v_resetjp_6_:
{
lean_object* v___x_9_; lean_object* v___x_10_; lean_object* v___x_11_; lean_object* v___x_13_; 
v___x_9_ = lean_int_mul(v_k_2_, v_e_3_);
lean_dec(v_e_3_);
v___x_10_ = lean_int_mul(v_k_2_, v_f_4_);
lean_dec(v_f_4_);
v___x_11_ = lean_int_mul(v_k_2_, v_q_5_);
lean_dec(v_q_5_);
if (v_isShared_8_ == 0)
{
lean_ctor_set(v___x_7_, 2, v___x_11_);
lean_ctor_set(v___x_7_, 1, v___x_10_);
lean_ctor_set(v___x_7_, 0, v___x_9_);
v___x_13_ = v___x_7_;
goto v_reusejp_12_;
}
else
{
lean_object* v_reuseFailAlloc_14_; 
v_reuseFailAlloc_14_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v_reuseFailAlloc_14_, 0, v___x_9_);
lean_ctor_set(v_reuseFailAlloc_14_, 1, v___x_10_);
lean_ctor_set(v_reuseFailAlloc_14_, 2, v___x_11_);
v___x_13_ = v_reuseFailAlloc_14_;
goto v_reusejp_12_;
}
v_reusejp_12_:
{
return v___x_13_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_times___boxed(lean_object* v_x_16_, lean_object* v_k_17_){
_start:
{
lean_object* v_res_18_; 
v_res_18_ = lp_SqPack_SqPack_O1_Tangent_Bend_times(v_x_16_, v_k_17_);
lean_dec(v_k_17_);
return v_res_18_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0(void){
_start:
{
lean_object* v___x_19_; lean_object* v___x_20_; 
v___x_19_ = lean_unsigned_to_nat(1u);
v___x_20_ = lean_nat_to_int(v___x_19_);
return v___x_20_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_far(lean_object* v_x_21_, lean_object* v_m_22_){
_start:
{
lean_object* v_e_23_; lean_object* v_f_24_; lean_object* v___x_25_; lean_object* v___x_26_; lean_object* v___x_27_; lean_object* v___x_28_; 
v_e_23_ = lean_ctor_get(v_x_21_, 0);
v_f_24_ = lean_ctor_get(v_x_21_, 1);
v___x_25_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
v___x_26_ = lean_int_sub(v_m_22_, v___x_25_);
v___x_27_ = lean_int_mul(v___x_26_, v_f_24_);
lean_dec(v___x_26_);
v___x_28_ = lean_int_add(v_e_23_, v___x_27_);
lean_dec(v___x_27_);
return v___x_28_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_far___boxed(lean_object* v_x_29_, lean_object* v_m_30_){
_start:
{
lean_object* v_res_31_; 
v_res_31_ = lp_SqPack_SqPack_O1_Tangent_Bend_far(v_x_29_, v_m_30_);
lean_dec(v_m_30_);
lean_dec_ref(v_x_29_);
return v_res_31_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_high(lean_object* v_x_32_, lean_object* v_m_33_){
_start:
{
lean_object* v_e_34_; lean_object* v_q_35_; lean_object* v___x_36_; lean_object* v___x_37_; lean_object* v___x_38_; lean_object* v___x_39_; 
v_e_34_ = lean_ctor_get(v_x_32_, 0);
v_q_35_ = lean_ctor_get(v_x_32_, 2);
v___x_36_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
v___x_37_ = lean_int_sub(v_m_33_, v___x_36_);
v___x_38_ = lean_int_mul(v___x_37_, v_q_35_);
lean_dec(v___x_37_);
v___x_39_ = lean_int_add(v_e_34_, v___x_38_);
lean_dec(v___x_38_);
return v___x_39_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_high___boxed(lean_object* v_x_40_, lean_object* v_m_41_){
_start:
{
lean_object* v_res_42_; 
v_res_42_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v_x_40_, v_m_41_);
lean_dec(v_m_41_);
lean_dec_ref(v_x_40_);
return v_res_42_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0(void){
_start:
{
lean_object* v___x_43_; lean_object* v___x_44_; 
v___x_43_ = lean_unsigned_to_nat(0u);
v___x_44_ = lean_nat_to_int(v___x_43_);
return v___x_44_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F0(lean_object* v_x_45_, uint8_t v_low_46_){
_start:
{
if (v_low_46_ == 0)
{
lean_object* v_f_47_; 
v_f_47_ = lean_ctor_get(v_x_45_, 1);
lean_inc(v_f_47_);
return v_f_47_;
}
else
{
lean_object* v___x_48_; 
v___x_48_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0);
return v___x_48_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F0___boxed(lean_object* v_x_49_, lean_object* v_low_50_){
_start:
{
uint8_t v_low_boxed_51_; lean_object* v_res_52_; 
v_low_boxed_51_ = lean_unbox(v_low_50_);
v_res_52_ = lp_SqPack_SqPack_O1_Tangent_Bend_F0(v_x_49_, v_low_boxed_51_);
lean_dec_ref(v_x_49_);
return v_res_52_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F1(lean_object* v_x_53_, uint8_t v_low_54_, lean_object* v_m_55_){
_start:
{
if (v_low_54_ == 0)
{
lean_object* v_e_56_; lean_object* v_f_57_; lean_object* v___x_58_; 
v_e_56_ = lean_ctor_get(v_x_53_, 0);
v_f_57_ = lean_ctor_get(v_x_53_, 1);
v___x_58_ = lean_int_sub(v_e_56_, v_f_57_);
return v___x_58_;
}
else
{
lean_object* v___x_59_; 
v___x_59_ = lp_SqPack_SqPack_O1_Tangent_Bend_far(v_x_53_, v_m_55_);
return v___x_59_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_F1___boxed(lean_object* v_x_60_, lean_object* v_low_61_, lean_object* v_m_62_){
_start:
{
uint8_t v_low_boxed_63_; lean_object* v_res_64_; 
v_low_boxed_63_ = lean_unbox(v_low_61_);
v_res_64_ = lp_SqPack_SqPack_O1_Tangent_Bend_F1(v_x_60_, v_low_boxed_63_, v_m_62_);
lean_dec(v_m_62_);
lean_dec_ref(v_x_60_);
return v_res_64_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q0(lean_object* v_x_65_, uint8_t v_low_66_){
_start:
{
if (v_low_66_ == 0)
{
lean_object* v_q_67_; 
v_q_67_ = lean_ctor_get(v_x_65_, 2);
lean_inc(v_q_67_);
return v_q_67_;
}
else
{
lean_object* v___x_68_; 
v___x_68_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0);
return v___x_68_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q0___boxed(lean_object* v_x_69_, lean_object* v_low_70_){
_start:
{
uint8_t v_low_boxed_71_; lean_object* v_res_72_; 
v_low_boxed_71_ = lean_unbox(v_low_70_);
v_res_72_ = lp_SqPack_SqPack_O1_Tangent_Bend_Q0(v_x_69_, v_low_boxed_71_);
lean_dec_ref(v_x_69_);
return v_res_72_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q1(lean_object* v_x_73_, uint8_t v_low_74_, lean_object* v_m_75_){
_start:
{
if (v_low_74_ == 0)
{
lean_object* v_e_76_; lean_object* v_q_77_; lean_object* v___x_78_; 
v_e_76_ = lean_ctor_get(v_x_73_, 0);
v_q_77_ = lean_ctor_get(v_x_73_, 2);
v___x_78_ = lean_int_sub(v_e_76_, v_q_77_);
return v___x_78_;
}
else
{
lean_object* v___x_79_; 
v___x_79_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v_x_73_, v_m_75_);
return v___x_79_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Bend_Q1___boxed(lean_object* v_x_80_, lean_object* v_low_81_, lean_object* v_m_82_){
_start:
{
uint8_t v_low_boxed_83_; lean_object* v_res_84_; 
v_low_boxed_83_ = lean_unbox(v_low_81_);
v_res_84_ = lp_SqPack_SqPack_O1_Tangent_Bend_Q1(v_x_80_, v_low_boxed_83_, v_m_82_);
lean_dec(v_m_82_);
lean_dec_ref(v_x_80_);
return v_res_84_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0(void){
_start:
{
lean_object* v___x_85_; lean_object* v___x_86_; 
v___x_85_ = lean_unsigned_to_nat(268435456u);
v___x_86_ = lean_nat_to_int(v___x_85_);
return v___x_86_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shadeZ(lean_object* v_h_87_, lean_object* v_c_88_, lean_object* v_a_89_, lean_object* v_b_90_, lean_object* v_m_91_){
_start:
{
lean_object* v___x_92_; lean_object* v___x_93_; lean_object* v___x_94_; lean_object* v___x_95_; lean_object* v___x_96_; lean_object* v___x_97_; lean_object* v___x_98_; lean_object* v___x_99_; 
v___x_92_ = lp_SqPack_SqPack_O1_Tangent_invZ(v_c_88_, v_m_91_);
v___x_93_ = lean_int_mul(v_h_87_, v___x_92_);
lean_dec(v___x_92_);
v___x_94_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0);
v___x_95_ = lean_int_mul(v_a_89_, v___x_94_);
v___x_96_ = lean_int_mul(v_b_90_, v_m_91_);
v___x_97_ = lean_int_add(v___x_95_, v___x_96_);
lean_dec(v___x_96_);
lean_dec(v___x_95_);
v___x_98_ = lean_int_mul(v___x_93_, v___x_97_);
lean_dec(v___x_97_);
lean_dec(v___x_93_);
v___x_99_ = lean_int_ediv(v___x_98_, v___x_94_);
lean_dec(v___x_98_);
return v___x_99_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_shadeZ___boxed(lean_object* v_h_100_, lean_object* v_c_101_, lean_object* v_a_102_, lean_object* v_b_103_, lean_object* v_m_104_){
_start:
{
lean_object* v_res_105_; 
v_res_105_ = lp_SqPack_SqPack_O1_Tangent_shadeZ(v_h_100_, v_c_101_, v_a_102_, v_b_103_, v_m_104_);
lean_dec(v_m_104_);
lean_dec(v_b_103_);
lean_dec(v_a_102_);
lean_dec(v_c_101_);
lean_dec(v_h_100_);
return v_res_105_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0(void){
_start:
{
lean_object* v___x_106_; lean_object* v___x_107_; 
v___x_106_ = lean_unsigned_to_nat(1073741824u);
v___x_107_ = lean_nat_to_int(v___x_106_);
return v___x_107_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1(void){
_start:
{
lean_object* v___x_108_; lean_object* v___x_109_; 
v___x_108_ = lean_unsigned_to_nat(16384u);
v___x_109_ = lean_nat_to_int(v___x_108_);
return v___x_109_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2(lean_object* v_A_110_, lean_object* v_h_111_, lean_object* v_t_112_, lean_object* v_m_113_, lean_object* v_m_x27_114_, lean_object* v_n_115_, lean_object* v_side_116_, lean_object* v_v_117_, lean_object* v_F0_118_, lean_object* v_F1_119_, lean_object* v_Q0_120_, lean_object* v_Q1_121_){
_start:
{
uint8_t v_kind_122_; 
v_kind_122_ = lean_ctor_get_uint8(v_A_110_, sizeof(void*)*1);
switch(v_kind_122_)
{
case 0:
{
lean_object* v___x_123_; lean_object* v___x_124_; lean_object* v___x_125_; lean_object* v___x_126_; lean_object* v___x_127_; lean_object* v___x_128_; lean_object* v___x_129_; lean_object* v___x_130_; lean_object* v___x_131_; lean_object* v___x_132_; lean_object* v___x_133_; lean_object* v___x_134_; uint8_t v___x_135_; 
v___x_123_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_124_ = lean_int_mul(v_n_115_, v___x_123_);
v___x_125_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_126_ = lean_int_mul(v_v_117_, v___x_125_);
v___x_127_ = lean_int_sub(v___x_124_, v___x_126_);
lean_dec(v___x_126_);
lean_dec(v___x_124_);
v___x_128_ = lean_int_mul(v_side_116_, v___x_127_);
lean_dec(v___x_127_);
v___x_129_ = lean_int_sub(v___x_128_, v_F1_119_);
v___x_130_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_111_, v_t_112_, v_m_113_, v___x_129_);
lean_dec(v___x_129_);
v___x_131_ = lean_int_sub(v___x_130_, v_F0_118_);
lean_dec(v___x_130_);
v___x_132_ = lean_int_sub(v___x_128_, v_Q0_120_);
lean_dec(v___x_128_);
v___x_133_ = lp_SqPack_SqPack_O1_Tangent_steepZ(v_h_111_, v_t_112_, v_m_113_, v_m_x27_114_, v___x_132_);
lean_dec(v___x_132_);
v___x_134_ = lean_int_add(v___x_133_, v_Q1_121_);
lean_dec(v___x_133_);
v___x_135_ = lean_int_dec_le(v___x_131_, v___x_134_);
if (v___x_135_ == 0)
{
lean_dec(v___x_131_);
return v___x_134_;
}
else
{
lean_dec(v___x_134_);
return v___x_131_;
}
}
case 1:
{
lean_object* v_base_136_; lean_object* v___x_137_; lean_object* v___x_138_; lean_object* v___x_139_; uint8_t v___x_140_; 
v_base_136_ = lean_ctor_get(v_A_110_, 0);
v___x_137_ = lean_int_sub(v_n_115_, v_base_136_);
v___x_138_ = lean_int_sub(v___x_137_, v_h_111_);
lean_dec(v___x_137_);
v___x_139_ = lean_int_mul(v_side_116_, v___x_138_);
lean_dec(v___x_138_);
v___x_140_ = lean_int_dec_eq(v___x_139_, v_h_111_);
if (v___x_140_ == 0)
{
lean_object* v___x_141_; lean_object* v___x_142_; lean_object* v___x_143_; lean_object* v___x_144_; lean_object* v___x_145_; lean_object* v___x_146_; lean_object* v___x_147_; lean_object* v___x_148_; 
v___x_141_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_142_ = lean_int_mul(v___x_139_, v___x_141_);
lean_dec(v___x_139_);
v___x_143_ = lean_int_sub(v___x_142_, v_F1_119_);
lean_dec(v___x_142_);
v___x_144_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_111_, v_t_112_, v_m_113_, v___x_143_);
lean_dec(v___x_143_);
v___x_145_ = lean_int_neg(v_side_116_);
v___x_146_ = lean_int_mul(v___x_145_, v_v_117_);
lean_dec(v___x_145_);
v___x_147_ = lp_SqPack_SqPack_O1_Tangent_bendZ(v_m_113_, v_m_x27_114_, v___x_146_);
lean_dec(v___x_146_);
v___x_148_ = lean_int_add(v___x_144_, v___x_147_);
lean_dec(v___x_147_);
lean_dec(v___x_144_);
return v___x_148_;
}
else
{
lean_object* v_lam_149_; lean_object* v___x_150_; lean_object* v___x_151_; lean_object* v___x_152_; lean_object* v___x_153_; lean_object* v___x_154_; lean_object* v___x_155_; lean_object* v___x_156_; lean_object* v___x_157_; lean_object* v___x_158_; lean_object* v___x_159_; lean_object* v___x_160_; lean_object* v___x_161_; lean_object* v___x_162_; lean_object* v___x_163_; lean_object* v___x_164_; lean_object* v___x_165_; uint8_t v___x_166_; 
v_lam_149_ = lean_ctor_get(v_t_112_, 4);
v___x_150_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_151_ = lean_int_mul(v___x_139_, v___x_150_);
lean_dec(v___x_139_);
v___x_152_ = lean_int_sub(v___x_151_, v_F1_119_);
lean_dec(v___x_151_);
v___x_153_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_111_, v_t_112_, v_m_113_, v___x_152_);
lean_dec(v___x_152_);
v___x_154_ = lean_int_neg(v_side_116_);
v___x_155_ = lean_int_mul(v___x_154_, v_v_117_);
lean_dec(v___x_154_);
v___x_156_ = lp_SqPack_SqPack_O1_Tangent_bendZ(v_m_113_, v_m_x27_114_, v___x_155_);
v___x_157_ = lean_int_add(v___x_153_, v___x_156_);
lean_dec(v___x_156_);
lean_dec(v___x_153_);
v___x_158_ = lean_int_mul(v_h_111_, v_lam_149_);
v___x_159_ = lean_int_mul(v___x_158_, v_m_113_);
lean_dec(v___x_158_);
v___x_160_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0);
v___x_161_ = lean_int_ediv(v___x_159_, v___x_160_);
lean_dec(v___x_159_);
v___x_162_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_163_ = lean_int_mul(v___x_155_, v___x_162_);
lean_dec(v___x_155_);
v___x_164_ = lean_int_sub(v___x_161_, v___x_163_);
lean_dec(v___x_163_);
lean_dec(v___x_161_);
v___x_165_ = lean_int_add(v___x_164_, v_Q1_121_);
lean_dec(v___x_164_);
v___x_166_ = lean_int_dec_le(v___x_157_, v___x_165_);
if (v___x_166_ == 0)
{
lean_dec(v___x_157_);
return v___x_165_;
}
else
{
lean_dec(v___x_165_);
return v___x_157_;
}
}
}
default: 
{
lean_object* v_base_167_; lean_object* v___x_168_; lean_object* v___x_169_; lean_object* v___x_170_; lean_object* v___x_171_; lean_object* v___x_172_; lean_object* v___x_173_; lean_object* v___x_174_; lean_object* v___x_175_; lean_object* v___x_176_; lean_object* v___x_177_; 
v_base_167_ = lean_ctor_get(v_A_110_, 0);
v___x_168_ = lean_int_sub(v_n_115_, v_base_167_);
v___x_169_ = lean_int_sub(v___x_168_, v_h_111_);
lean_dec(v___x_168_);
v___x_170_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_171_ = lean_int_mul(v___x_169_, v___x_170_);
lean_dec(v___x_169_);
v___x_172_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_173_ = lean_int_mul(v_v_117_, v___x_172_);
v___x_174_ = lean_int_sub(v___x_171_, v___x_173_);
lean_dec(v___x_173_);
lean_dec(v___x_171_);
v___x_175_ = lean_int_mul(v_side_116_, v___x_174_);
lean_dec(v___x_174_);
v___x_176_ = lean_int_sub(v___x_175_, v_F1_119_);
lean_dec(v___x_175_);
v___x_177_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_111_, v_t_112_, v_m_113_, v___x_176_);
lean_dec(v___x_176_);
return v___x_177_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___boxed(lean_object* v_A_178_, lean_object* v_h_179_, lean_object* v_t_180_, lean_object* v_m_181_, lean_object* v_m_x27_182_, lean_object* v_n_183_, lean_object* v_side_184_, lean_object* v_v_185_, lean_object* v_F0_186_, lean_object* v_F1_187_, lean_object* v_Q0_188_, lean_object* v_Q1_189_){
_start:
{
lean_object* v_res_190_; 
v_res_190_ = lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2(v_A_178_, v_h_179_, v_t_180_, v_m_181_, v_m_x27_182_, v_n_183_, v_side_184_, v_v_185_, v_F0_186_, v_F1_187_, v_Q0_188_, v_Q1_189_);
lean_dec(v_Q1_189_);
lean_dec(v_Q0_188_);
lean_dec(v_F1_187_);
lean_dec(v_F0_186_);
lean_dec(v_v_185_);
lean_dec(v_side_184_);
lean_dec(v_n_183_);
lean_dec(v_m_x27_182_);
lean_dec(v_m_181_);
lean_dec_ref(v_t_180_);
lean_dec(v_h_179_);
lean_dec_ref(v_A_178_);
return v_res_190_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offLowZ(lean_object* v_A_191_, lean_object* v_h_192_, lean_object* v_m_193_, lean_object* v_n_194_, lean_object* v_side_195_, lean_object* v_v_196_){
_start:
{
uint8_t v_kind_197_; 
v_kind_197_ = lean_ctor_get_uint8(v_A_191_, sizeof(void*)*1);
switch(v_kind_197_)
{
case 0:
{
lean_object* v___x_198_; lean_object* v___x_199_; lean_object* v___x_200_; lean_object* v___x_201_; lean_object* v___x_202_; lean_object* v___x_203_; 
v___x_198_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_199_ = lean_int_mul(v_n_194_, v___x_198_);
v___x_200_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_201_ = lean_int_mul(v_v_196_, v___x_200_);
v___x_202_ = lean_int_sub(v___x_199_, v___x_201_);
lean_dec(v___x_201_);
lean_dec(v___x_199_);
v___x_203_ = lean_int_mul(v_side_195_, v___x_202_);
lean_dec(v___x_202_);
return v___x_203_;
}
case 1:
{
lean_object* v_base_204_; lean_object* v___x_205_; lean_object* v___x_206_; lean_object* v___x_207_; lean_object* v___x_208_; lean_object* v___x_209_; lean_object* v___x_210_; lean_object* v___x_211_; lean_object* v___x_212_; lean_object* v___x_213_; lean_object* v___x_214_; lean_object* v___x_215_; 
v_base_204_ = lean_ctor_get(v_A_191_, 0);
v___x_205_ = lean_int_sub(v_n_194_, v_base_204_);
v___x_206_ = lean_int_sub(v___x_205_, v_h_192_);
lean_dec(v___x_205_);
v___x_207_ = lean_int_mul(v_side_195_, v___x_206_);
lean_dec(v___x_206_);
v___x_208_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_209_ = lean_int_mul(v___x_207_, v___x_208_);
lean_dec(v___x_207_);
v___x_210_ = lean_int_neg(v_side_195_);
v___x_211_ = lean_int_mul(v___x_210_, v_v_196_);
lean_dec(v___x_210_);
v___x_212_ = lean_int_mul(v___x_211_, v_m_193_);
lean_dec(v___x_211_);
v___x_213_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_214_ = lean_int_ediv(v___x_212_, v___x_213_);
lean_dec(v___x_212_);
v___x_215_ = lean_int_add(v___x_209_, v___x_214_);
lean_dec(v___x_214_);
lean_dec(v___x_209_);
return v___x_215_;
}
default: 
{
lean_object* v_base_216_; lean_object* v___x_217_; lean_object* v___x_218_; lean_object* v___x_219_; lean_object* v___x_220_; lean_object* v___x_221_; lean_object* v___x_222_; lean_object* v___x_223_; lean_object* v___x_224_; 
v_base_216_ = lean_ctor_get(v_A_191_, 0);
v___x_217_ = lean_int_sub(v_n_194_, v_base_216_);
v___x_218_ = lean_int_sub(v___x_217_, v_h_192_);
lean_dec(v___x_217_);
v___x_219_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_220_ = lean_int_mul(v___x_218_, v___x_219_);
lean_dec(v___x_218_);
v___x_221_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_222_ = lean_int_mul(v_v_196_, v___x_221_);
v___x_223_ = lean_int_sub(v___x_220_, v___x_222_);
lean_dec(v___x_222_);
lean_dec(v___x_220_);
v___x_224_ = lean_int_mul(v_side_195_, v___x_223_);
lean_dec(v___x_223_);
return v___x_224_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offLowZ___boxed(lean_object* v_A_225_, lean_object* v_h_226_, lean_object* v_m_227_, lean_object* v_n_228_, lean_object* v_side_229_, lean_object* v_v_230_){
_start:
{
lean_object* v_res_231_; 
v_res_231_ = lp_SqPack_SqPack_O1_Tangent_Axis_offLowZ(v_A_225_, v_h_226_, v_m_227_, v_n_228_, v_side_229_, v_v_230_);
lean_dec(v_v_230_);
lean_dec(v_side_229_);
lean_dec(v_n_228_);
lean_dec(v_m_227_);
lean_dec(v_h_226_);
lean_dec_ref(v_A_225_);
return v_res_231_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offHighZ(lean_object* v_A_232_, lean_object* v_h_233_, lean_object* v_m_234_, lean_object* v_n_235_, lean_object* v_side_236_, lean_object* v_v_237_){
_start:
{
uint8_t v_kind_238_; 
v_kind_238_ = lean_ctor_get_uint8(v_A_232_, sizeof(void*)*1);
switch(v_kind_238_)
{
case 0:
{
lean_object* v___x_239_; lean_object* v___x_240_; lean_object* v___x_241_; lean_object* v___x_242_; lean_object* v___x_243_; lean_object* v___x_244_; 
v___x_239_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_240_ = lean_int_mul(v_n_235_, v___x_239_);
v___x_241_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_242_ = lean_int_mul(v_v_237_, v___x_241_);
v___x_243_ = lean_int_sub(v___x_240_, v___x_242_);
lean_dec(v___x_242_);
lean_dec(v___x_240_);
v___x_244_ = lean_int_mul(v_side_236_, v___x_243_);
lean_dec(v___x_243_);
return v___x_244_;
}
case 1:
{
lean_object* v_base_245_; lean_object* v___x_246_; lean_object* v___x_247_; lean_object* v___x_248_; lean_object* v___x_249_; lean_object* v___x_250_; lean_object* v___x_251_; lean_object* v___x_252_; lean_object* v___x_253_; lean_object* v___x_254_; lean_object* v___x_255_; lean_object* v___x_256_; lean_object* v___x_257_; 
v_base_245_ = lean_ctor_get(v_A_232_, 0);
v___x_246_ = lean_int_sub(v_n_235_, v_base_245_);
v___x_247_ = lean_int_sub(v___x_246_, v_h_233_);
lean_dec(v___x_246_);
v___x_248_ = lean_int_mul(v_side_236_, v___x_247_);
lean_dec(v___x_247_);
v___x_249_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_250_ = lean_int_mul(v___x_248_, v___x_249_);
lean_dec(v___x_248_);
v___x_251_ = lean_int_neg(v_side_236_);
v___x_252_ = lean_int_mul(v___x_251_, v_v_237_);
lean_dec(v___x_251_);
v___x_253_ = lean_int_mul(v___x_252_, v_m_234_);
lean_dec(v___x_252_);
v___x_254_ = lean_int_neg(v___x_253_);
lean_dec(v___x_253_);
v___x_255_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_256_ = lean_int_ediv(v___x_254_, v___x_255_);
lean_dec(v___x_254_);
v___x_257_ = lean_int_sub(v___x_250_, v___x_256_);
lean_dec(v___x_256_);
lean_dec(v___x_250_);
return v___x_257_;
}
default: 
{
lean_object* v_base_258_; lean_object* v___x_259_; lean_object* v___x_260_; lean_object* v___x_261_; lean_object* v___x_262_; lean_object* v___x_263_; lean_object* v___x_264_; lean_object* v___x_265_; lean_object* v___x_266_; 
v_base_258_ = lean_ctor_get(v_A_232_, 0);
v___x_259_ = lean_int_sub(v_n_235_, v_base_258_);
v___x_260_ = lean_int_sub(v___x_259_, v_h_233_);
lean_dec(v___x_259_);
v___x_261_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v___x_262_ = lean_int_mul(v___x_260_, v___x_261_);
lean_dec(v___x_260_);
v___x_263_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__1);
v___x_264_ = lean_int_mul(v_v_237_, v___x_263_);
v___x_265_ = lean_int_sub(v___x_262_, v___x_264_);
lean_dec(v___x_264_);
lean_dec(v___x_262_);
v___x_266_ = lean_int_mul(v_side_236_, v___x_265_);
lean_dec(v___x_265_);
return v___x_266_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_offHighZ___boxed(lean_object* v_A_267_, lean_object* v_h_268_, lean_object* v_m_269_, lean_object* v_n_270_, lean_object* v_side_271_, lean_object* v_v_272_){
_start:
{
lean_object* v_res_273_; 
v_res_273_ = lp_SqPack_SqPack_O1_Tangent_Axis_offHighZ(v_A_267_, v_h_268_, v_m_269_, v_n_270_, v_side_271_, v_v_272_);
lean_dec(v_v_272_);
lean_dec(v_side_271_);
lean_dec(v_n_270_);
lean_dec(v_m_269_);
lean_dec(v_h_268_);
lean_dec_ref(v_A_267_);
return v_res_273_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rayZ(lean_object* v_A_274_, lean_object* v_h_275_, lean_object* v_c_276_, lean_object* v_k_277_, uint8_t v_low_278_, lean_object* v_m_279_, lean_object* v_n_280_, lean_object* v_side_281_, lean_object* v_v_282_, lean_object* v_x_283_){
_start:
{
lean_object* v___y_285_; lean_object* v___y_286_; lean_object* v___y_289_; lean_object* v___y_290_; lean_object* v___y_291_; lean_object* v___y_292_; lean_object* v___y_293_; lean_object* v___y_303_; lean_object* v___y_304_; lean_object* v___y_321_; 
if (v_low_278_ == 0)
{
lean_object* v___x_326_; lean_object* v___x_327_; 
v___x_326_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
v___x_327_ = lean_int_sub(v_k_277_, v___x_326_);
v___y_321_ = v___x_327_;
goto v___jp_320_;
}
else
{
lean_object* v___x_328_; lean_object* v___x_329_; 
v___x_328_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
v___x_329_ = lean_int_add(v_k_277_, v___x_328_);
v___y_321_ = v___x_329_;
goto v___jp_320_;
}
v___jp_284_:
{
uint8_t v___x_287_; 
v___x_287_ = lean_int_dec_le(v___y_285_, v___y_286_);
if (v___x_287_ == 0)
{
lean_dec(v___y_285_);
return v___y_286_;
}
else
{
lean_dec(v___y_286_);
return v___y_285_;
}
}
v___jp_288_:
{
lean_object* v___x_294_; lean_object* v___x_295_; lean_object* v___x_296_; lean_object* v___x_297_; lean_object* v___x_298_; lean_object* v___x_299_; lean_object* v___x_300_; uint8_t v___x_301_; 
v___x_294_ = lean_int_mul(v_k_277_, v___y_291_);
lean_dec(v___y_291_);
v___x_295_ = lean_int_add(v___y_290_, v___x_294_);
lean_dec(v___x_294_);
lean_dec(v___y_290_);
v___x_296_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v_x_283_, v_k_277_);
v___x_297_ = lean_int_sub(v___x_295_, v___x_296_);
lean_dec(v___x_295_);
v___x_298_ = lean_int_mul(v_k_277_, v___y_289_);
lean_dec(v___y_289_);
v___x_299_ = lean_int_sub(v___y_292_, v___x_298_);
lean_dec(v___x_298_);
lean_dec(v___y_292_);
v___x_300_ = lean_int_add(v___x_299_, v___x_296_);
lean_dec(v___x_296_);
lean_dec(v___x_299_);
v___x_301_ = lean_int_dec_le(v___x_297_, v___x_300_);
if (v___x_301_ == 0)
{
lean_dec(v___x_297_);
v___y_285_ = v___y_293_;
v___y_286_ = v___x_300_;
goto v___jp_284_;
}
else
{
lean_dec(v___x_300_);
v___y_285_ = v___y_293_;
v___y_286_ = v___x_297_;
goto v___jp_284_;
}
}
v___jp_302_:
{
lean_object* v_out_305_; lean_object* v___x_306_; lean_object* v___x_307_; lean_object* v___x_308_; lean_object* v_inn_309_; lean_object* v___x_310_; lean_object* v___x_311_; lean_object* v___x_312_; lean_object* v___x_313_; lean_object* v___x_314_; lean_object* v___x_315_; lean_object* v___x_316_; lean_object* v___x_317_; lean_object* v___x_318_; uint8_t v___x_319_; 
v_out_305_ = lp_SqPack_SqPack_O1_Tangent_shadeZ(v_h_275_, v_c_276_, v___y_303_, v___y_304_, v_m_279_);
lean_dec(v___y_304_);
lean_dec(v___y_303_);
v___x_306_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
v___x_307_ = lean_int_add(v_k_277_, v___x_306_);
v___x_308_ = lean_int_sub(v_k_277_, v___x_306_);
v_inn_309_ = lp_SqPack_SqPack_O1_Tangent_shadeZ(v_h_275_, v_c_276_, v___x_307_, v___x_308_, v_m_279_);
lean_dec(v___x_308_);
lean_dec(v___x_307_);
v___x_310_ = lp_SqPack_SqPack_O1_Tangent_Axis_offLowZ(v_A_274_, v_h_275_, v_m_279_, v_n_280_, v_side_281_, v_v_282_);
v___x_311_ = lp_SqPack_SqPack_O1_Tangent_Bend_far(v_x_283_, v_k_277_);
v___x_312_ = lean_int_sub(v___x_310_, v___x_311_);
v___x_313_ = lean_int_add(v_out_305_, v___x_312_);
lean_dec(v___x_312_);
v___x_314_ = lean_int_ediv(v___x_313_, v_k_277_);
lean_dec(v___x_313_);
v___x_315_ = lp_SqPack_SqPack_O1_Tangent_Axis_offHighZ(v_A_274_, v_h_275_, v_m_279_, v_n_280_, v_side_281_, v_v_282_);
v___x_316_ = lean_int_sub(v___x_315_, v___x_311_);
lean_dec(v___x_311_);
v___x_317_ = lean_int_sub(v_inn_309_, v___x_316_);
lean_dec(v___x_316_);
v___x_318_ = lean_int_ediv(v___x_317_, v_k_277_);
lean_dec(v___x_317_);
v___x_319_ = lean_int_dec_le(v___x_314_, v___x_318_);
if (v___x_319_ == 0)
{
lean_dec(v___x_314_);
v___y_289_ = v___x_315_;
v___y_290_ = v_inn_309_;
v___y_291_ = v___x_310_;
v___y_292_ = v_out_305_;
v___y_293_ = v___x_318_;
goto v___jp_288_;
}
else
{
lean_dec(v___x_318_);
v___y_289_ = v___x_315_;
v___y_290_ = v_inn_309_;
v___y_291_ = v___x_310_;
v___y_292_ = v_out_305_;
v___y_293_ = v___x_314_;
goto v___jp_288_;
}
}
v___jp_320_:
{
if (v_low_278_ == 0)
{
lean_object* v___x_322_; lean_object* v___x_323_; 
v___x_322_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
v___x_323_ = lean_int_add(v_k_277_, v___x_322_);
v___y_303_ = v___y_321_;
v___y_304_ = v___x_323_;
goto v___jp_302_;
}
else
{
lean_object* v___x_324_; lean_object* v___x_325_; 
v___x_324_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
v___x_325_ = lean_int_sub(v___x_324_, v_k_277_);
v___y_303_ = v___y_321_;
v___y_304_ = v___x_325_;
goto v___jp_302_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rayZ___boxed(lean_object* v_A_330_, lean_object* v_h_331_, lean_object* v_c_332_, lean_object* v_k_333_, lean_object* v_low_334_, lean_object* v_m_335_, lean_object* v_n_336_, lean_object* v_side_337_, lean_object* v_v_338_, lean_object* v_x_339_){
_start:
{
uint8_t v_low_boxed_340_; lean_object* v_res_341_; 
v_low_boxed_340_ = lean_unbox(v_low_334_);
v_res_341_ = lp_SqPack_SqPack_O1_Tangent_Axis_rayZ(v_A_330_, v_h_331_, v_c_332_, v_k_333_, v_low_boxed_340_, v_m_335_, v_n_336_, v_side_337_, v_v_338_, v_x_339_);
lean_dec_ref(v_x_339_);
lean_dec(v_v_338_);
lean_dec(v_side_337_);
lean_dec(v_n_336_);
lean_dec(v_m_335_);
lean_dec(v_k_333_);
lean_dec(v_c_332_);
lean_dec(v_h_331_);
lean_dec_ref(v_A_330_);
return v_res_341_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(lean_object* v_A_342_, lean_object* v_h_343_, lean_object* v_t_344_, lean_object* v_c_345_, lean_object* v_k_346_, uint8_t v_low_347_, lean_object* v_m_348_, lean_object* v_m_x27_349_, lean_object* v_n_350_, lean_object* v_side_351_, lean_object* v_v_352_, lean_object* v_x_353_){
_start:
{
lean_object* v___y_355_; lean_object* v___y_356_; lean_object* v___y_359_; lean_object* v___y_360_; lean_object* v_e_363_; lean_object* v_f_364_; lean_object* v_q_365_; lean_object* v___x_377_; uint8_t v___x_378_; 
v_e_363_ = lean_ctor_get(v_x_353_, 0);
v_f_364_ = lean_ctor_get(v_x_353_, 1);
v_q_365_ = lean_ctor_get(v_x_353_, 2);
v___x_377_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0);
v___x_378_ = lean_int_dec_eq(v_f_364_, v___x_377_);
if (v___x_378_ == 0)
{
goto v___jp_366_;
}
else
{
uint8_t v___x_379_; 
v___x_379_ = lean_int_dec_eq(v_q_365_, v___x_377_);
if (v___x_379_ == 0)
{
goto v___jp_366_;
}
else
{
lean_object* v___x_380_; 
v___x_380_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_342_, v_h_343_, v_t_344_, v_c_345_, v_m_348_, v_m_x27_349_, v_n_350_, v_side_351_, v_v_352_, v_e_363_);
return v___x_380_;
}
}
v___jp_354_:
{
uint8_t v___x_357_; 
v___x_357_ = lean_int_dec_le(v___y_355_, v___y_356_);
if (v___x_357_ == 0)
{
lean_dec(v___y_355_);
return v___y_356_;
}
else
{
lean_dec(v___y_356_);
return v___y_355_;
}
}
v___jp_358_:
{
lean_object* v___x_361_; uint8_t v___x_362_; 
v___x_361_ = lp_SqPack_SqPack_O1_Tangent_Axis_rayZ(v_A_342_, v_h_343_, v_c_345_, v_k_346_, v_low_347_, v_m_348_, v_n_350_, v_side_351_, v_v_352_, v_x_353_);
v___x_362_ = lean_int_dec_le(v___y_360_, v___x_361_);
if (v___x_362_ == 0)
{
lean_dec(v___y_360_);
v___y_355_ = v___y_359_;
v___y_356_ = v___x_361_;
goto v___jp_354_;
}
else
{
lean_dec(v___x_361_);
v___y_355_ = v___y_359_;
v___y_356_ = v___y_360_;
goto v___jp_354_;
}
}
v___jp_366_:
{
lean_object* v___x_367_; lean_object* v___x_368_; lean_object* v___x_369_; lean_object* v___x_370_; lean_object* v___x_371_; lean_object* v___x_372_; lean_object* v___x_373_; lean_object* v___x_374_; lean_object* v___x_375_; uint8_t v___x_376_; 
v___x_367_ = lp_SqPack_SqPack_O1_Tangent_Bend_F0(v_x_353_, v_low_347_);
v___x_368_ = lp_SqPack_SqPack_O1_Tangent_Bend_F1(v_x_353_, v_low_347_, v_k_346_);
v___x_369_ = lp_SqPack_SqPack_O1_Tangent_Bend_Q0(v_x_353_, v_low_347_);
v___x_370_ = lp_SqPack_SqPack_O1_Tangent_Bend_Q1(v_x_353_, v_low_347_, v_k_346_);
v___x_371_ = lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2(v_A_342_, v_h_343_, v_t_344_, v_m_348_, v_m_x27_349_, v_n_350_, v_side_351_, v_v_352_, v___x_367_, v___x_368_, v___x_369_, v___x_370_);
lean_dec(v___x_370_);
lean_dec(v___x_369_);
lean_dec(v___x_368_);
lean_dec(v___x_367_);
v___x_372_ = lp_SqPack_SqPack_O1_Tangent_sideZ(v_h_343_, v_c_345_, v_m_348_);
v___x_373_ = lp_SqPack_SqPack_O1_Tangent_diagZ(v_h_343_, v_c_345_, v_m_348_);
v___x_374_ = lp_SqPack_SqPack_O1_Tangent_Axis_farZ(v_A_342_, v_h_343_, v_m_348_, v_n_350_, v_side_351_, v_v_352_, v_e_363_);
v___x_375_ = lean_int_sub(v___x_373_, v___x_374_);
lean_dec(v___x_374_);
lean_dec(v___x_373_);
v___x_376_ = lean_int_dec_le(v___x_372_, v___x_375_);
if (v___x_376_ == 0)
{
lean_dec(v___x_372_);
v___y_359_ = v___x_371_;
v___y_360_ = v___x_375_;
goto v___jp_358_;
}
else
{
lean_dec(v___x_375_);
v___y_359_ = v___x_371_;
v___y_360_ = v___x_372_;
goto v___jp_358_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2___boxed(lean_object* v_A_381_, lean_object* v_h_382_, lean_object* v_t_383_, lean_object* v_c_384_, lean_object* v_k_385_, lean_object* v_low_386_, lean_object* v_m_387_, lean_object* v_m_x27_388_, lean_object* v_n_389_, lean_object* v_side_390_, lean_object* v_v_391_, lean_object* v_x_392_){
_start:
{
uint8_t v_low_boxed_393_; lean_object* v_res_394_; 
v_low_boxed_393_ = lean_unbox(v_low_386_);
v_res_394_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_381_, v_h_382_, v_t_383_, v_c_384_, v_k_385_, v_low_boxed_393_, v_m_387_, v_m_x27_388_, v_n_389_, v_side_390_, v_v_391_, v_x_392_);
lean_dec_ref(v_x_392_);
lean_dec(v_v_391_);
lean_dec(v_side_390_);
lean_dec(v_n_389_);
lean_dec(v_m_x27_388_);
lean_dec(v_m_387_);
lean_dec(v_k_385_);
lean_dec(v_c_384_);
lean_dec_ref(v_t_383_);
lean_dec(v_h_382_);
lean_dec_ref(v_A_381_);
return v_res_394_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(lean_object* v_T_395_, lean_object* v_i_396_){
_start:
{
lean_object* v_S_397_; lean_object* v_fs_398_; lean_object* v_qs_399_; lean_object* v___x_400_; lean_object* v___x_401_; lean_object* v___y_403_; lean_object* v___x_409_; uint8_t v___x_410_; 
v_S_397_ = lean_ctor_get(v_T_395_, 0);
v_fs_398_ = lean_ctor_get(v_T_395_, 2);
v_qs_399_ = lean_ctor_get(v_T_395_, 3);
v___x_400_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_397_, v_i_396_);
v___x_401_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0);
v___x_409_ = lean_array_get_size(v_fs_398_);
v___x_410_ = lean_nat_dec_lt(v_i_396_, v___x_409_);
if (v___x_410_ == 0)
{
v___y_403_ = v___x_401_;
goto v___jp_402_;
}
else
{
lean_object* v___x_411_; 
v___x_411_ = lean_array_fget_borrowed(v_fs_398_, v_i_396_);
lean_inc(v___x_411_);
v___y_403_ = v___x_411_;
goto v___jp_402_;
}
v___jp_402_:
{
lean_object* v___x_404_; uint8_t v___x_405_; 
v___x_404_ = lean_array_get_size(v_qs_399_);
v___x_405_ = lean_nat_dec_lt(v_i_396_, v___x_404_);
if (v___x_405_ == 0)
{
lean_object* v___x_406_; 
v___x_406_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_406_, 0, v___x_400_);
lean_ctor_set(v___x_406_, 1, v___y_403_);
lean_ctor_set(v___x_406_, 2, v___x_401_);
return v___x_406_;
}
else
{
lean_object* v___x_407_; lean_object* v___x_408_; 
v___x_407_ = lean_array_fget_borrowed(v_qs_399_, v_i_396_);
lean_inc(v___x_407_);
v___x_408_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_408_, 0, v___x_400_);
lean_ctor_set(v___x_408_, 1, v___y_403_);
lean_ctor_set(v___x_408_, 2, v___x_407_);
return v___x_408_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bend___boxed(lean_object* v_T_412_, lean_object* v_i_413_){
_start:
{
lean_object* v_res_414_; 
v_res_414_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(v_T_412_, v_i_413_);
lean_dec(v_i_413_);
lean_dec_ref(v_T_412_);
return v_res_414_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_shape(lean_object* v_T_415_){
_start:
{
lean_object* v_S_416_; lean_object* v_ray_417_; uint8_t v___x_418_; 
v_S_416_ = lean_ctor_get(v_T_415_, 0);
lean_inc_ref(v_S_416_);
v_ray_417_ = lean_ctor_get(v_T_415_, 1);
lean_inc(v_ray_417_);
lean_dec_ref(v_T_415_);
v___x_418_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shape(v_S_416_);
if (v___x_418_ == 0)
{
lean_dec(v_ray_417_);
return v___x_418_;
}
else
{
lean_object* v___x_419_; uint8_t v___x_420_; 
v___x_419_ = lean_unsigned_to_nat(2u);
v___x_420_ = lean_nat_dec_le(v___x_419_, v_ray_417_);
lean_dec(v_ray_417_);
return v___x_420_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_shape___boxed(lean_object* v_T_421_){
_start:
{
uint8_t v_res_422_; lean_object* v_r_423_; 
v_res_422_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_shape(v_T_421_);
v_r_423_ = lean_box(v_res_422_);
return v_r_423_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_low(lean_object* v_T_424_, lean_object* v_t_425_){
_start:
{
lean_object* v_ray_426_; lean_object* v_m1_427_; lean_object* v___x_428_; lean_object* v___x_429_; lean_object* v___x_430_; uint8_t v___x_431_; 
v_ray_426_ = lean_ctor_get(v_T_424_, 1);
lean_inc(v_ray_426_);
lean_dec_ref(v_T_424_);
v_m1_427_ = lean_ctor_get(v_t_425_, 1);
v___x_428_ = lean_nat_to_int(v_ray_426_);
v___x_429_ = lean_int_mul(v___x_428_, v_m1_427_);
lean_dec(v___x_428_);
v___x_430_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0);
v___x_431_ = lean_int_dec_le(v___x_429_, v___x_430_);
lean_dec(v___x_429_);
return v___x_431_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_low___boxed(lean_object* v_T_432_, lean_object* v_t_433_){
_start:
{
uint8_t v_res_434_; lean_object* v_r_435_; 
v_res_434_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_low(v_T_432_, v_t_433_);
lean_dec_ref(v_t_433_);
v_r_435_ = lean_box(v_res_434_);
return v_r_435_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_zone(lean_object* v_T_436_, lean_object* v_t_437_, lean_object* v_A_438_, lean_object* v_D_439_){
_start:
{
uint8_t v___x_440_; 
lean_inc_ref(v_T_436_);
v___x_440_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_low(v_T_436_, v_t_437_);
if (v___x_440_ == 0)
{
lean_object* v_ray_441_; lean_object* v_m0_442_; lean_object* v___x_443_; lean_object* v___x_444_; lean_object* v___x_445_; uint8_t v___x_446_; 
v_ray_441_ = lean_ctor_get(v_T_436_, 1);
lean_inc(v_ray_441_);
lean_dec_ref(v_T_436_);
v_m0_442_ = lean_ctor_get(v_t_437_, 0);
v___x_443_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_shadeZ___closed__0);
v___x_444_ = lean_nat_to_int(v_ray_441_);
v___x_445_ = lean_int_mul(v___x_444_, v_m0_442_);
lean_dec(v___x_444_);
v___x_446_ = lean_int_dec_le(v___x_443_, v___x_445_);
lean_dec(v___x_445_);
if (v___x_446_ == 0)
{
return v___x_446_;
}
else
{
uint8_t v_kind_447_; lean_object* v___x_448_; lean_object* v___x_449_; lean_object* v___x_450_; uint8_t v___x_451_; 
v_kind_447_ = lean_ctor_get_uint8(v_A_438_, sizeof(void*)*1);
v___x_448_ = lean_box(v_kind_447_);
v___x_449_ = lean_obj_tag_nat(v___x_448_);
lean_dec(v___x_448_);
v___x_450_ = lean_unsigned_to_nat(0u);
v___x_451_ = lean_nat_dec_eq(v___x_449_, v___x_450_);
if (v___x_451_ == 0)
{
return v___x_451_;
}
else
{
uint8_t v_kind_452_; lean_object* v___x_453_; lean_object* v___x_454_; uint8_t v___x_455_; 
v_kind_452_ = lean_ctor_get_uint8(v_D_439_, sizeof(void*)*1);
v___x_453_ = lean_box(v_kind_452_);
v___x_454_ = lean_obj_tag_nat(v___x_453_);
lean_dec(v___x_453_);
v___x_455_ = lean_nat_dec_eq(v___x_454_, v___x_450_);
return v___x_455_;
}
}
}
else
{
lean_dec_ref(v_T_436_);
return v___x_440_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_zone___boxed(lean_object* v_T_456_, lean_object* v_t_457_, lean_object* v_A_458_, lean_object* v_D_459_){
_start:
{
uint8_t v_res_460_; lean_object* v_r_461_; 
v_res_460_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_zone(v_T_456_, v_t_457_, v_A_458_, v_D_459_);
lean_dec_ref(v_D_459_);
lean_dec_ref(v_A_458_);
lean_dec_ref(v_t_457_);
v_r_461_ = lean_box(v_res_460_);
return v_r_461_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_use(lean_object* v_T_462_, lean_object* v_t_463_, lean_object* v_c_464_, lean_object* v_A_465_, lean_object* v_v0_466_, lean_object* v_v1_467_, lean_object* v_i_468_){
_start:
{
lean_object* v_S_469_; lean_object* v_ray_470_; uint8_t v___x_471_; 
v_S_469_ = lean_ctor_get(v_T_462_, 0);
v_ray_470_ = lean_ctor_get(v_T_462_, 1);
lean_inc(v_ray_470_);
v___x_471_ = lp_SqPack_SqPack_O1_Tangent_Shelf_use(v_S_469_, v_t_463_, v_c_464_, v_A_465_, v_v0_466_, v_v1_467_, v_i_468_);
if (v___x_471_ == 0)
{
lean_dec(v_ray_470_);
lean_dec_ref(v_T_462_);
return v___x_471_;
}
else
{
lean_object* v_M_472_; lean_object* v___x_473_; lean_object* v___x_474_; lean_object* v___x_475_; lean_object* v___x_476_; uint8_t v___x_477_; 
v_M_472_ = lean_ctor_get(v_S_469_, 3);
lean_inc(v_M_472_);
v___x_473_ = lean_int_neg(v_M_472_);
v___x_474_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(v_T_462_, v_i_468_);
lean_dec_ref(v_T_462_);
v___x_475_ = lean_nat_to_int(v_ray_470_);
v___x_476_ = lp_SqPack_SqPack_O1_Tangent_Bend_far(v___x_474_, v___x_475_);
v___x_477_ = lean_int_dec_le(v___x_473_, v___x_476_);
if (v___x_477_ == 0)
{
lean_dec(v___x_476_);
lean_dec(v___x_475_);
lean_dec_ref(v___x_474_);
lean_dec(v___x_473_);
lean_dec(v_M_472_);
return v___x_477_;
}
else
{
uint8_t v___x_478_; 
v___x_478_ = lean_int_dec_le(v___x_476_, v_M_472_);
lean_dec(v___x_476_);
if (v___x_478_ == 0)
{
lean_dec(v___x_475_);
lean_dec_ref(v___x_474_);
lean_dec(v___x_473_);
lean_dec(v_M_472_);
return v___x_478_;
}
else
{
lean_object* v___x_479_; uint8_t v___x_480_; 
v___x_479_ = lp_SqPack_SqPack_O1_Tangent_Bend_high(v___x_474_, v___x_475_);
lean_dec(v___x_475_);
lean_dec_ref(v___x_474_);
v___x_480_ = lean_int_dec_le(v___x_473_, v___x_479_);
lean_dec(v___x_473_);
if (v___x_480_ == 0)
{
lean_dec(v___x_479_);
lean_dec(v_M_472_);
return v___x_480_;
}
else
{
uint8_t v___x_481_; 
v___x_481_ = lean_int_dec_le(v___x_479_, v_M_472_);
lean_dec(v_M_472_);
lean_dec(v___x_479_);
return v___x_481_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_use___boxed(lean_object* v_T_482_, lean_object* v_t_483_, lean_object* v_c_484_, lean_object* v_A_485_, lean_object* v_v0_486_, lean_object* v_v1_487_, lean_object* v_i_488_){
_start:
{
uint8_t v_res_489_; lean_object* v_r_490_; 
v_res_489_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_use(v_T_482_, v_t_483_, v_c_484_, v_A_485_, v_v0_486_, v_v1_487_, v_i_488_);
lean_dec(v_i_488_);
lean_dec(v_v1_487_);
lean_dec(v_v0_486_);
lean_dec_ref(v_A_485_);
lean_dec(v_c_484_);
lean_dec_ref(v_t_483_);
v_r_490_ = lean_box(v_res_489_);
return v_r_490_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_list_spec__0(lean_object* v_T_491_, lean_object* v_t_492_, lean_object* v_c_493_, lean_object* v_A_494_, lean_object* v_v0_495_, lean_object* v_v1_496_, lean_object* v_a_497_, lean_object* v_a_498_){
_start:
{
if (lean_obj_tag(v_a_497_) == 0)
{
lean_object* v___x_499_; 
lean_dec_ref(v_T_491_);
v___x_499_ = l_List_reverse___redArg(v_a_498_);
return v___x_499_;
}
else
{
lean_object* v_head_500_; lean_object* v_tail_501_; lean_object* v___x_503_; uint8_t v_isShared_504_; uint8_t v_isSharedCheck_511_; 
v_head_500_ = lean_ctor_get(v_a_497_, 0);
v_tail_501_ = lean_ctor_get(v_a_497_, 1);
v_isSharedCheck_511_ = !lean_is_exclusive(v_a_497_);
if (v_isSharedCheck_511_ == 0)
{
v___x_503_ = v_a_497_;
v_isShared_504_ = v_isSharedCheck_511_;
goto v_resetjp_502_;
}
else
{
lean_inc(v_tail_501_);
lean_inc(v_head_500_);
lean_dec(v_a_497_);
v___x_503_ = lean_box(0);
v_isShared_504_ = v_isSharedCheck_511_;
goto v_resetjp_502_;
}
v_resetjp_502_:
{
uint8_t v___x_505_; 
lean_inc_ref(v_T_491_);
v___x_505_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_use(v_T_491_, v_t_492_, v_c_493_, v_A_494_, v_v0_495_, v_v1_496_, v_head_500_);
if (v___x_505_ == 0)
{
lean_del_object(v___x_503_);
lean_dec(v_head_500_);
v_a_497_ = v_tail_501_;
goto _start;
}
else
{
lean_object* v___x_508_; 
if (v_isShared_504_ == 0)
{
lean_ctor_set(v___x_503_, 1, v_a_498_);
v___x_508_ = v___x_503_;
goto v_reusejp_507_;
}
else
{
lean_object* v_reuseFailAlloc_510_; 
v_reuseFailAlloc_510_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_510_, 0, v_head_500_);
lean_ctor_set(v_reuseFailAlloc_510_, 1, v_a_498_);
v___x_508_ = v_reuseFailAlloc_510_;
goto v_reusejp_507_;
}
v_reusejp_507_:
{
v_a_497_ = v_tail_501_;
v_a_498_ = v___x_508_;
goto _start;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_list_spec__0___boxed(lean_object* v_T_512_, lean_object* v_t_513_, lean_object* v_c_514_, lean_object* v_A_515_, lean_object* v_v0_516_, lean_object* v_v1_517_, lean_object* v_a_518_, lean_object* v_a_519_){
_start:
{
lean_object* v_res_520_; 
v_res_520_ = lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_list_spec__0(v_T_512_, v_t_513_, v_c_514_, v_A_515_, v_v0_516_, v_v1_517_, v_a_518_, v_a_519_);
lean_dec(v_v1_517_);
lean_dec(v_v0_516_);
lean_dec_ref(v_A_515_);
lean_dec(v_c_514_);
lean_dec_ref(v_t_513_);
return v_res_520_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_list(lean_object* v_T_521_, lean_object* v_t_522_, lean_object* v_c_523_, lean_object* v_A_524_, lean_object* v_v0_525_, lean_object* v_v1_526_){
_start:
{
lean_object* v_S_527_; lean_object* v___x_528_; lean_object* v_fst_529_; lean_object* v_snd_530_; lean_object* v___x_531_; lean_object* v___x_532_; lean_object* v___x_533_; lean_object* v___x_534_; lean_object* v___x_535_; 
v_S_527_ = lean_ctor_get(v_T_521_, 0);
lean_inc_ref(v_S_527_);
v___x_528_ = lp_SqPack_SqPack_O1_Tangent_Shelf_span(v_S_527_, v_A_524_, v_v0_525_, v_v1_526_);
v_fst_529_ = lean_ctor_get(v___x_528_, 0);
lean_inc(v_fst_529_);
v_snd_530_ = lean_ctor_get(v___x_528_, 1);
lean_inc(v_snd_530_);
lean_dec_ref(v___x_528_);
v___x_531_ = lean_unsigned_to_nat(1u);
v___x_532_ = lean_nat_add(v_fst_529_, v_snd_530_);
lean_dec(v_fst_529_);
v___x_533_ = lean_box(0);
v___x_534_ = l_List_range_x27TR_go(v___x_531_, v_snd_530_, v___x_532_, v___x_533_);
v___x_535_ = lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf2_list_spec__0(v_T_521_, v_t_522_, v_c_523_, v_A_524_, v_v0_525_, v_v1_526_, v___x_534_, v___x_533_);
return v___x_535_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_list___boxed(lean_object* v_T_536_, lean_object* v_t_537_, lean_object* v_c_538_, lean_object* v_A_539_, lean_object* v_v0_540_, lean_object* v_v1_541_){
_start:
{
lean_object* v_res_542_; 
v_res_542_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_list(v_T_536_, v_t_537_, v_c_538_, v_A_539_, v_v0_540_, v_v1_541_);
lean_dec(v_v1_541_);
lean_dec(v_v0_540_);
lean_dec_ref(v_A_539_);
lean_dec(v_c_538_);
lean_dec_ref(v_t_537_);
return v_res_542_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick___closed__0(void){
_start:
{
lean_object* v___x_543_; lean_object* v___x_544_; 
v___x_543_ = lean_cstr_to_nat("4294967296");
v___x_544_ = lean_nat_to_int(v___x_543_);
return v___x_544_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick(lean_object* v_T_545_, lean_object* v_t_546_, lean_object* v_c_547_, lean_object* v_A_548_, lean_object* v_v0_549_, lean_object* v_v1_550_, lean_object* v_z_551_, lean_object* v_side_552_, lean_object* v_i_553_){
_start:
{
lean_object* v_S_554_; lean_object* v_ray_555_; lean_object* v_b_556_; lean_object* v_R_557_; lean_object* v_m0_558_; lean_object* v_m1_559_; lean_object* v___x_560_; lean_object* v___x_561_; uint8_t v___x_562_; lean_object* v___x_563_; lean_object* v___x_564_; lean_object* v___x_565_; lean_object* v___x_566_; lean_object* v_u00_567_; lean_object* v_u01_568_; lean_object* v_u10_569_; lean_object* v_u11_570_; lean_object* v___x_571_; lean_object* v_d00_572_; lean_object* v_d01_573_; lean_object* v_ticks_574_; lean_object* v_d10_575_; lean_object* v_d11_576_; lean_object* v___x_577_; lean_object* v___x_578_; lean_object* v_u_579_; lean_object* v___x_580_; lean_object* v___x_581_; lean_object* v_d_582_; lean_object* v___x_583_; lean_object* v___x_584_; lean_object* v___x_585_; lean_object* v_a_586_; lean_object* v___y_588_; lean_object* v___x_597_; lean_object* v___x_598_; lean_object* v___x_599_; lean_object* v___x_600_; lean_object* v___x_601_; uint8_t v___x_602_; 
v_S_554_ = lean_ctor_get(v_T_545_, 0);
v_ray_555_ = lean_ctor_get(v_T_545_, 1);
v_b_556_ = lean_ctor_get(v_S_554_, 0);
v_R_557_ = lean_ctor_get(v_S_554_, 1);
lean_inc_ref(v_R_557_);
v_m0_558_ = lean_ctor_get(v_t_546_, 0);
v_m1_559_ = lean_ctor_get(v_t_546_, 1);
v___x_560_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_556_);
lean_inc(v_ray_555_);
v___x_561_ = lean_nat_to_int(v_ray_555_);
lean_inc_ref(v_T_545_);
v___x_562_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_low(v_T_545_, v_t_546_);
v___x_563_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_554_, v_i_553_);
v___x_564_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(v_T_545_, v_i_553_);
lean_dec_ref(v_T_545_);
v___x_565_ = lean_int_neg(v_side_552_);
lean_inc_ref(v___x_564_);
v___x_566_ = lp_SqPack_SqPack_O1_Tangent_Bend_times(v___x_564_, v___x_565_);
v_u00_567_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_548_, v___x_560_, v_t_546_, v_c_547_, v___x_561_, v___x_562_, v_m0_558_, v_m1_559_, v___x_563_, v_side_552_, v_v0_549_, v___x_566_);
v_u01_568_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_548_, v___x_560_, v_t_546_, v_c_547_, v___x_561_, v___x_562_, v_m0_558_, v_m1_559_, v___x_563_, v_side_552_, v_v1_550_, v___x_566_);
v_u10_569_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_548_, v___x_560_, v_t_546_, v_c_547_, v___x_561_, v___x_562_, v_m1_559_, v_m0_558_, v___x_563_, v_side_552_, v_v0_549_, v___x_566_);
v_u11_570_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_548_, v___x_560_, v_t_546_, v_c_547_, v___x_561_, v___x_562_, v_m1_559_, v_m0_558_, v___x_563_, v_side_552_, v_v1_550_, v___x_566_);
lean_dec_ref(v___x_566_);
v___x_571_ = lp_SqPack_SqPack_O1_Tangent_Bend_times(v___x_564_, v_side_552_);
v_d00_572_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_548_, v___x_560_, v_t_546_, v_c_547_, v___x_561_, v___x_562_, v_m0_558_, v_m1_559_, v___x_563_, v___x_565_, v_v0_549_, v___x_571_);
v_d01_573_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_548_, v___x_560_, v_t_546_, v_c_547_, v___x_561_, v___x_562_, v_m0_558_, v_m1_559_, v___x_563_, v___x_565_, v_v1_550_, v___x_571_);
v_ticks_574_ = lean_ctor_get(v_R_557_, 1);
lean_inc(v_ticks_574_);
lean_dec_ref(v_R_557_);
v_d10_575_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_548_, v___x_560_, v_t_546_, v_c_547_, v___x_561_, v___x_562_, v_m1_559_, v_m0_558_, v___x_563_, v___x_565_, v_v0_549_, v___x_571_);
v_d11_576_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ2(v_A_548_, v___x_560_, v_t_546_, v_c_547_, v___x_561_, v___x_562_, v_m1_559_, v_m0_558_, v___x_563_, v___x_565_, v_v1_550_, v___x_571_);
lean_dec_ref(v___x_571_);
lean_dec(v___x_565_);
lean_dec(v___x_563_);
lean_dec(v___x_561_);
lean_dec(v___x_560_);
v___x_577_ = lean_int_add(v_u00_567_, v_u01_568_);
v___x_578_ = lean_int_add(v___x_577_, v_u10_569_);
lean_dec(v___x_577_);
v_u_579_ = lean_int_add(v___x_578_, v_u11_570_);
lean_dec(v___x_578_);
v___x_580_ = lean_int_add(v_d00_572_, v_d01_573_);
v___x_581_ = lean_int_add(v___x_580_, v_d10_575_);
lean_dec(v___x_580_);
v_d_582_ = lean_int_add(v___x_581_, v_d11_576_);
lean_dec(v___x_581_);
v___x_583_ = lean_int_sub(v_z_551_, v_d_582_);
v___x_584_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick___closed__0);
v___x_585_ = lean_int_ediv(v___x_583_, v___x_584_);
lean_dec(v___x_583_);
v_a_586_ = l_Int_toNat(v___x_585_);
lean_dec(v___x_585_);
v___x_597_ = lean_int_add(v_z_551_, v_u_579_);
v___x_598_ = lean_int_neg(v___x_597_);
lean_dec(v___x_597_);
v___x_599_ = lean_int_ediv(v___x_598_, v___x_584_);
lean_dec(v___x_598_);
v___x_600_ = lean_int_neg(v___x_599_);
lean_dec(v___x_599_);
v___x_601_ = l_Int_toNat(v___x_600_);
lean_dec(v___x_600_);
v___x_602_ = lean_nat_dec_le(v_ticks_574_, v___x_601_);
if (v___x_602_ == 0)
{
lean_dec(v_ticks_574_);
v___y_588_ = v___x_601_;
goto v___jp_587_;
}
else
{
lean_dec(v___x_601_);
v___y_588_ = v_ticks_574_;
goto v___jp_587_;
}
v___jp_587_:
{
lean_object* v___x_589_; lean_object* v___x_590_; lean_object* v___x_591_; uint8_t v___x_592_; 
v___x_589_ = lean_unsigned_to_nat(0u);
v___x_590_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0);
v___x_591_ = lean_int_add(v_u_579_, v_d_582_);
lean_dec(v_d_582_);
lean_dec(v_u_579_);
v___x_592_ = lean_int_dec_lt(v___x_590_, v___x_591_);
lean_dec(v___x_591_);
if (v___x_592_ == 0)
{
lean_object* v___x_593_; 
lean_dec(v___y_588_);
lean_dec(v_a_586_);
v___x_593_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_593_, 0, v_i_553_);
lean_ctor_set(v___x_593_, 1, v___x_589_);
lean_ctor_set(v___x_593_, 2, v___x_589_);
lean_ctor_set(v___x_593_, 3, v_u00_567_);
lean_ctor_set(v___x_593_, 4, v_u01_568_);
lean_ctor_set(v___x_593_, 5, v_u10_569_);
lean_ctor_set(v___x_593_, 6, v_u11_570_);
lean_ctor_set(v___x_593_, 7, v_d00_572_);
lean_ctor_set(v___x_593_, 8, v_d01_573_);
lean_ctor_set(v___x_593_, 9, v_d10_575_);
lean_ctor_set(v___x_593_, 10, v_d11_576_);
return v___x_593_;
}
else
{
uint8_t v___x_594_; 
v___x_594_ = lean_nat_dec_lt(v_a_586_, v___y_588_);
if (v___x_594_ == 0)
{
lean_object* v___x_595_; 
lean_dec(v___y_588_);
lean_dec(v_a_586_);
v___x_595_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_595_, 0, v_i_553_);
lean_ctor_set(v___x_595_, 1, v___x_589_);
lean_ctor_set(v___x_595_, 2, v___x_589_);
lean_ctor_set(v___x_595_, 3, v_u00_567_);
lean_ctor_set(v___x_595_, 4, v_u01_568_);
lean_ctor_set(v___x_595_, 5, v_u10_569_);
lean_ctor_set(v___x_595_, 6, v_u11_570_);
lean_ctor_set(v___x_595_, 7, v_d00_572_);
lean_ctor_set(v___x_595_, 8, v_d01_573_);
lean_ctor_set(v___x_595_, 9, v_d10_575_);
lean_ctor_set(v___x_595_, 10, v_d11_576_);
return v___x_595_;
}
else
{
lean_object* v___x_596_; 
v___x_596_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_596_, 0, v_i_553_);
lean_ctor_set(v___x_596_, 1, v_a_586_);
lean_ctor_set(v___x_596_, 2, v___y_588_);
lean_ctor_set(v___x_596_, 3, v_u00_567_);
lean_ctor_set(v___x_596_, 4, v_u01_568_);
lean_ctor_set(v___x_596_, 5, v_u10_569_);
lean_ctor_set(v___x_596_, 6, v_u11_570_);
lean_ctor_set(v___x_596_, 7, v_d00_572_);
lean_ctor_set(v___x_596_, 8, v_d01_573_);
lean_ctor_set(v___x_596_, 9, v_d10_575_);
lean_ctor_set(v___x_596_, 10, v_d11_576_);
return v___x_596_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick___boxed(lean_object* v_T_603_, lean_object* v_t_604_, lean_object* v_c_605_, lean_object* v_A_606_, lean_object* v_v0_607_, lean_object* v_v1_608_, lean_object* v_z_609_, lean_object* v_side_610_, lean_object* v_i_611_){
_start:
{
lean_object* v_res_612_; 
v_res_612_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick(v_T_603_, v_t_604_, v_c_605_, v_A_606_, v_v0_607_, v_v1_608_, v_z_609_, v_side_610_, v_i_611_);
lean_dec(v_side_610_);
lean_dec(v_z_609_);
lean_dec(v_v1_608_);
lean_dec(v_v0_607_);
lean_dec_ref(v_A_606_);
lean_dec(v_c_605_);
lean_dec_ref(v_t_604_);
return v_res_612_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__0(lean_object* v_self_613_){
_start:
{
lean_object* v_u00_614_; 
v_u00_614_ = lean_ctor_get(v_self_613_, 3);
lean_inc(v_u00_614_);
return v_u00_614_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__0___boxed(lean_object* v_self_615_){
_start:
{
lean_object* v_res_616_; 
v_res_616_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__0(v_self_615_);
lean_dec_ref(v_self_615_);
return v_res_616_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__1(lean_object* v_self_617_){
_start:
{
lean_object* v_d00_618_; 
v_d00_618_ = lean_ctor_get(v_self_617_, 7);
lean_inc(v_d00_618_);
return v_d00_618_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__1___boxed(lean_object* v_self_619_){
_start:
{
lean_object* v_res_620_; 
v_res_620_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__1(v_self_619_);
lean_dec_ref(v_self_619_);
return v_res_620_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__4(lean_object* v_self_621_){
_start:
{
lean_object* v_u01_622_; 
v_u01_622_ = lean_ctor_get(v_self_621_, 4);
lean_inc(v_u01_622_);
return v_u01_622_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__4___boxed(lean_object* v_self_623_){
_start:
{
lean_object* v_res_624_; 
v_res_624_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__4(v_self_623_);
lean_dec_ref(v_self_623_);
return v_res_624_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__2(lean_object* v_self_625_){
_start:
{
lean_object* v_d01_626_; 
v_d01_626_ = lean_ctor_get(v_self_625_, 8);
lean_inc(v_d01_626_);
return v_d01_626_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__2___boxed(lean_object* v_self_627_){
_start:
{
lean_object* v_res_628_; 
v_res_628_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__2(v_self_627_);
lean_dec_ref(v_self_627_);
return v_res_628_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__10(lean_object* v_self_629_){
_start:
{
lean_object* v_u10_630_; 
v_u10_630_ = lean_ctor_get(v_self_629_, 5);
lean_inc(v_u10_630_);
return v_u10_630_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__10___boxed(lean_object* v_self_631_){
_start:
{
lean_object* v_res_632_; 
v_res_632_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__10(v_self_631_);
lean_dec_ref(v_self_631_);
return v_res_632_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__3(lean_object* v_self_633_){
_start:
{
lean_object* v_d10_634_; 
v_d10_634_ = lean_ctor_get(v_self_633_, 9);
lean_inc(v_d10_634_);
return v_d10_634_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__3___boxed(lean_object* v_self_635_){
_start:
{
lean_object* v_res_636_; 
v_res_636_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__3(v_self_635_);
lean_dec_ref(v_self_635_);
return v_res_636_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__7(lean_object* v_self_637_){
_start:
{
lean_object* v_u11_638_; 
v_u11_638_ = lean_ctor_get(v_self_637_, 6);
lean_inc(v_u11_638_);
return v_u11_638_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__7___boxed(lean_object* v_self_639_){
_start:
{
lean_object* v_res_640_; 
v_res_640_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__7(v_self_639_);
lean_dec_ref(v_self_639_);
return v_res_640_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__5(lean_object* v_self_641_){
_start:
{
lean_object* v_d11_642_; 
v_d11_642_ = lean_ctor_get(v_self_641_, 10);
lean_inc(v_d11_642_);
return v_d11_642_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__5___boxed(lean_object* v_self_643_){
_start:
{
lean_object* v_res_644_; 
v_res_644_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__5(v_self_643_);
lean_dec_ref(v_self_643_);
return v_res_644_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__14(lean_object* v_u_645_, lean_object* v_z0_646_, lean_object* v_q_647_){
_start:
{
lean_object* v___x_648_; lean_object* v___x_649_; 
v___x_648_ = lean_apply_1(v_u_645_, v_q_647_);
v___x_649_ = lean_int_add(v_z0_646_, v___x_648_);
lean_dec(v___x_648_);
return v___x_649_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__14___boxed(lean_object* v_u_650_, lean_object* v_z0_651_, lean_object* v_q_652_){
_start:
{
lean_object* v_res_653_; 
v_res_653_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__14(v_u_650_, v_z0_651_, v_q_652_);
lean_dec(v_z0_651_);
return v_res_653_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__6(lean_object* v_d_654_, lean_object* v_z1_655_, lean_object* v_q_656_){
_start:
{
lean_object* v___x_657_; lean_object* v___x_658_; 
v___x_657_ = lean_apply_1(v_d_654_, v_q_656_);
v___x_658_ = lean_int_sub(v_z1_655_, v___x_657_);
lean_dec(v___x_657_);
return v___x_658_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__6___boxed(lean_object* v_d_659_, lean_object* v_z1_660_, lean_object* v_q_661_){
_start:
{
lean_object* v_res_662_; 
v_res_662_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__6(v_d_659_, v_z1_660_, v_q_661_);
lean_dec(v_z1_660_);
return v_res_662_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(lean_object* v_D_663_, lean_object* v_h_664_, lean_object* v_V_665_, lean_object* v_pv_666_, lean_object* v_R_667_, lean_object* v_qv_668_, lean_object* v_y_669_, lean_object* v_m_670_, lean_object* v_u_671_, lean_object* v_d_672_){
_start:
{
lean_object* v_z0_673_; lean_object* v___f_674_; lean_object* v_z1_675_; lean_object* v___f_676_; lean_object* v___x_677_; lean_object* v___x_678_; lean_object* v___x_679_; 
v_z0_673_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_663_, v_h_664_, v_m_670_, v_y_669_);
v___f_674_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__14___boxed), 3, 2);
lean_closure_set(v___f_674_, 0, v_u_671_);
lean_closure_set(v___f_674_, 1, v_z0_673_);
v_z1_675_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_D_663_, v_h_664_, v_m_670_, v_y_669_);
v___f_676_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__6___boxed), 3, 2);
lean_closure_set(v___f_676_, 0, v_d_672_);
lean_closure_set(v___f_676_, 1, v_z1_675_);
lean_inc_ref(v___f_676_);
lean_inc_ref(v___f_674_);
v___x_677_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_V_665_, v___f_674_, v___f_676_, v_pv_666_);
v___x_678_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_R_667_, v___f_674_, v___f_676_, v_qv_668_);
v___x_679_ = lean_int_add(v___x_677_, v___x_678_);
lean_dec(v___x_678_);
lean_dec(v___x_677_);
return v___x_679_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8___boxed(lean_object* v_D_680_, lean_object* v_h_681_, lean_object* v_V_682_, lean_object* v_pv_683_, lean_object* v_R_684_, lean_object* v_qv_685_, lean_object* v_y_686_, lean_object* v_m_687_, lean_object* v_u_688_, lean_object* v_d_689_){
_start:
{
lean_object* v_res_690_; 
v_res_690_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_680_, v_h_681_, v_V_682_, v_pv_683_, v_R_684_, v_qv_685_, v_y_686_, v_m_687_, v_u_688_, v_d_689_);
lean_dec(v_m_687_);
lean_dec(v_y_686_);
lean_dec_ref(v_R_684_);
lean_dec_ref(v_V_682_);
lean_dec(v_h_681_);
lean_dec_ref(v_D_680_);
return v_res_690_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(lean_object* v_A_691_, lean_object* v_h_692_, lean_object* v_H_693_, lean_object* v_ph_694_, lean_object* v_R_695_, lean_object* v_qh_696_, lean_object* v_x_697_, lean_object* v_m_698_, lean_object* v_u_699_, lean_object* v_d_700_){
_start:
{
lean_object* v_z0_701_; lean_object* v___f_702_; lean_object* v_z1_703_; lean_object* v___f_704_; lean_object* v___x_705_; lean_object* v___x_706_; lean_object* v___x_707_; 
v_z0_701_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_691_, v_h_692_, v_m_698_, v_x_697_);
v___f_702_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__14___boxed), 3, 2);
lean_closure_set(v___f_702_, 0, v_u_699_);
lean_closure_set(v___f_702_, 1, v_z0_701_);
v_z1_703_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_A_691_, v_h_692_, v_m_698_, v_x_697_);
v___f_704_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__6___boxed), 3, 2);
lean_closure_set(v___f_704_, 0, v_d_700_);
lean_closure_set(v___f_704_, 1, v_z1_703_);
lean_inc_ref(v___f_704_);
lean_inc_ref(v___f_702_);
v___x_705_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_H_693_, v___f_702_, v___f_704_, v_ph_694_);
v___x_706_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_R_695_, v___f_702_, v___f_704_, v_qh_696_);
v___x_707_ = lean_int_add(v___x_705_, v___x_706_);
lean_dec(v___x_706_);
lean_dec(v___x_705_);
return v___x_707_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12___boxed(lean_object* v_A_708_, lean_object* v_h_709_, lean_object* v_H_710_, lean_object* v_ph_711_, lean_object* v_R_712_, lean_object* v_qh_713_, lean_object* v_x_714_, lean_object* v_m_715_, lean_object* v_u_716_, lean_object* v_d_717_){
_start:
{
lean_object* v_res_718_; 
v_res_718_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_708_, v_h_709_, v_H_710_, v_ph_711_, v_R_712_, v_qh_713_, v_x_714_, v_m_715_, v_u_716_, v_d_717_);
lean_dec(v_m_715_);
lean_dec(v_x_714_);
lean_dec_ref(v_R_712_);
lean_dec_ref(v_H_710_);
lean_dec(v_h_709_);
lean_dec_ref(v_A_708_);
return v_res_718_;
}
}
static lean_object* _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0(void){
_start:
{
lean_object* v___x_719_; lean_object* v___x_720_; 
v___x_719_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
v___x_720_ = lean_int_neg(v___x_719_);
return v___x_720_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1(lean_object* v_T_721_, lean_object* v_t_722_, lean_object* v_c_723_, lean_object* v_D_724_, lean_object* v_y0_725_, lean_object* v_y1_726_, lean_object* v_zx_727_, lean_object* v_a_728_, lean_object* v_a_729_){
_start:
{
if (lean_obj_tag(v_a_728_) == 0)
{
lean_object* v___x_730_; 
lean_dec_ref(v_T_721_);
v___x_730_ = l_List_reverse___redArg(v_a_729_);
return v___x_730_;
}
else
{
lean_object* v_head_731_; lean_object* v_tail_732_; lean_object* v___x_734_; uint8_t v_isShared_735_; uint8_t v_isSharedCheck_742_; 
v_head_731_ = lean_ctor_get(v_a_728_, 0);
v_tail_732_ = lean_ctor_get(v_a_728_, 1);
v_isSharedCheck_742_ = !lean_is_exclusive(v_a_728_);
if (v_isSharedCheck_742_ == 0)
{
v___x_734_ = v_a_728_;
v_isShared_735_ = v_isSharedCheck_742_;
goto v_resetjp_733_;
}
else
{
lean_inc(v_tail_732_);
lean_inc(v_head_731_);
lean_dec(v_a_728_);
v___x_734_ = lean_box(0);
v_isShared_735_ = v_isSharedCheck_742_;
goto v_resetjp_733_;
}
v_resetjp_733_:
{
lean_object* v___x_736_; lean_object* v___x_737_; lean_object* v___x_739_; 
v___x_736_ = lean_obj_once(&lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0, &lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0_once, _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0);
lean_inc_ref(v_T_721_);
v___x_737_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick(v_T_721_, v_t_722_, v_c_723_, v_D_724_, v_y0_725_, v_y1_726_, v_zx_727_, v___x_736_, v_head_731_);
if (v_isShared_735_ == 0)
{
lean_ctor_set(v___x_734_, 1, v_a_729_);
lean_ctor_set(v___x_734_, 0, v___x_737_);
v___x_739_ = v___x_734_;
goto v_reusejp_738_;
}
else
{
lean_object* v_reuseFailAlloc_741_; 
v_reuseFailAlloc_741_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_741_, 0, v___x_737_);
lean_ctor_set(v_reuseFailAlloc_741_, 1, v_a_729_);
v___x_739_ = v_reuseFailAlloc_741_;
goto v_reusejp_738_;
}
v_reusejp_738_:
{
v_a_728_ = v_tail_732_;
v_a_729_ = v___x_739_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___boxed(lean_object* v_T_743_, lean_object* v_t_744_, lean_object* v_c_745_, lean_object* v_D_746_, lean_object* v_y0_747_, lean_object* v_y1_748_, lean_object* v_zx_749_, lean_object* v_a_750_, lean_object* v_a_751_){
_start:
{
lean_object* v_res_752_; 
v_res_752_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1(v_T_743_, v_t_744_, v_c_745_, v_D_746_, v_y0_747_, v_y1_748_, v_zx_749_, v_a_750_, v_a_751_);
lean_dec(v_zx_749_);
lean_dec(v_y1_748_);
lean_dec(v_y0_747_);
lean_dec_ref(v_D_746_);
lean_dec(v_c_745_);
lean_dec_ref(v_t_744_);
return v_res_752_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__0(lean_object* v_T_753_, lean_object* v_t_754_, lean_object* v_c_755_, lean_object* v_A_756_, lean_object* v_x0_757_, lean_object* v_x1_758_, lean_object* v_zy_759_, lean_object* v_a_760_, lean_object* v_a_761_){
_start:
{
if (lean_obj_tag(v_a_760_) == 0)
{
lean_object* v___x_762_; 
lean_dec_ref(v_T_753_);
v___x_762_ = l_List_reverse___redArg(v_a_761_);
return v___x_762_;
}
else
{
lean_object* v_head_763_; lean_object* v_tail_764_; lean_object* v___x_766_; uint8_t v_isShared_767_; uint8_t v_isSharedCheck_774_; 
v_head_763_ = lean_ctor_get(v_a_760_, 0);
v_tail_764_ = lean_ctor_get(v_a_760_, 1);
v_isSharedCheck_774_ = !lean_is_exclusive(v_a_760_);
if (v_isSharedCheck_774_ == 0)
{
v___x_766_ = v_a_760_;
v_isShared_767_ = v_isSharedCheck_774_;
goto v_resetjp_765_;
}
else
{
lean_inc(v_tail_764_);
lean_inc(v_head_763_);
lean_dec(v_a_760_);
v___x_766_ = lean_box(0);
v_isShared_767_ = v_isSharedCheck_774_;
goto v_resetjp_765_;
}
v_resetjp_765_:
{
lean_object* v___x_768_; lean_object* v___x_769_; lean_object* v___x_771_; 
v___x_768_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
lean_inc_ref(v_T_753_);
v___x_769_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_rowPick(v_T_753_, v_t_754_, v_c_755_, v_A_756_, v_x0_757_, v_x1_758_, v_zy_759_, v___x_768_, v_head_763_);
if (v_isShared_767_ == 0)
{
lean_ctor_set(v___x_766_, 1, v_a_761_);
lean_ctor_set(v___x_766_, 0, v___x_769_);
v___x_771_ = v___x_766_;
goto v_reusejp_770_;
}
else
{
lean_object* v_reuseFailAlloc_773_; 
v_reuseFailAlloc_773_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_773_, 0, v___x_769_);
lean_ctor_set(v_reuseFailAlloc_773_, 1, v_a_761_);
v___x_771_ = v_reuseFailAlloc_773_;
goto v_reusejp_770_;
}
v_reusejp_770_:
{
v_a_760_ = v_tail_764_;
v_a_761_ = v___x_771_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__0___boxed(lean_object* v_T_775_, lean_object* v_t_776_, lean_object* v_c_777_, lean_object* v_A_778_, lean_object* v_x0_779_, lean_object* v_x1_780_, lean_object* v_zy_781_, lean_object* v_a_782_, lean_object* v_a_783_){
_start:
{
lean_object* v_res_784_; 
v_res_784_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__0(v_T_775_, v_t_776_, v_c_777_, v_A_778_, v_x0_779_, v_x1_780_, v_zy_781_, v_a_782_, v_a_783_);
lean_dec(v_zy_781_);
lean_dec(v_x1_780_);
lean_dec(v_x0_779_);
lean_dec_ref(v_A_778_);
lean_dec(v_c_777_);
lean_dec_ref(v_t_776_);
return v_res_784_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_bound(lean_object* v_T_793_, lean_object* v_t_794_, lean_object* v_c_795_, lean_object* v_A_796_, lean_object* v_D_797_, lean_object* v_x0_798_, lean_object* v_x1_799_, lean_object* v_y0_800_, lean_object* v_y1_801_){
_start:
{
lean_object* v_S_802_; lean_object* v_b_803_; lean_object* v_R_804_; lean_object* v_m0_805_; lean_object* v_m1_806_; lean_object* v_one_807_; lean_object* v_V_808_; lean_object* v_H_809_; uint8_t v___x_810_; 
v_S_802_ = lean_ctor_get(v_T_793_, 0);
v_b_803_ = lean_ctor_get(v_S_802_, 0);
v_R_804_ = lean_ctor_get(v_S_802_, 1);
lean_inc_ref(v_R_804_);
v_m0_805_ = lean_ctor_get(v_t_794_, 0);
lean_inc(v_m0_805_);
v_m1_806_ = lean_ctor_get(v_t_794_, 1);
lean_inc(v_m1_806_);
v_one_807_ = lean_ctor_get(v_b_803_, 3);
v_V_808_ = lean_ctor_get(v_b_803_, 4);
lean_inc_ref(v_V_808_);
v_H_809_ = lean_ctor_get(v_b_803_, 5);
lean_inc_ref(v_H_809_);
v___x_810_ = lp_SqPack_SqPack_O1_Tangent_Turn_ok(v_t_794_);
if (v___x_810_ == 0)
{
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
lean_dec_ref(v_t_794_);
lean_dec_ref(v_T_793_);
return v___x_810_;
}
else
{
lean_object* v___x_811_; lean_object* v___x_812_; uint8_t v___x_813_; 
v___x_811_ = lean_unsigned_to_nat(0u);
v___x_812_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0);
v___x_813_ = lean_int_dec_le(v___x_812_, v_c_795_);
if (v___x_813_ == 0)
{
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
lean_dec_ref(v_t_794_);
lean_dec_ref(v_T_793_);
return v___x_813_;
}
else
{
lean_object* v_h_814_; lean_object* v___x_815_; lean_object* v___x_816_; lean_object* v___x_817_; lean_object* v___x_818_; lean_object* v___x_819_; lean_object* v___x_820_; lean_object* v_zy_821_; lean_object* v___x_822_; lean_object* v___x_823_; lean_object* v___x_824_; lean_object* v___x_825_; lean_object* v___x_826_; lean_object* v___x_827_; lean_object* v_zx_828_; lean_object* v___x_829_; lean_object* v___x_830_; lean_object* v___x_831_; lean_object* v___x_832_; lean_object* v___x_833_; lean_object* v___x_834_; lean_object* v___x_835_; lean_object* v___x_836_; lean_object* v_qv_837_; uint8_t v_kind_838_; lean_object* v___x_839_; lean_object* v___f_840_; lean_object* v___f_841_; lean_object* v___f_842_; lean_object* v___f_843_; lean_object* v___f_844_; lean_object* v___f_845_; lean_object* v___f_846_; lean_object* v___f_847_; lean_object* v_pv_848_; lean_object* v_ph_849_; lean_object* v_qh_850_; lean_object* v___x_851_; lean_object* v___x_852_; lean_object* v_need_853_; lean_object* v___x_892_; lean_object* v___x_893_; uint8_t v___x_894_; 
v_h_814_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_803_);
v___x_815_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_797_, v_h_814_, v_m0_805_, v_y0_800_);
v___x_816_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_797_, v_h_814_, v_m0_805_, v_y1_801_);
v___x_817_ = lean_int_add(v___x_815_, v___x_816_);
lean_dec(v___x_816_);
lean_dec(v___x_815_);
v___x_818_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_797_, v_h_814_, v_m1_806_, v_y0_800_);
v___x_819_ = lean_int_add(v___x_817_, v___x_818_);
lean_dec(v___x_818_);
lean_dec(v___x_817_);
v___x_820_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_797_, v_h_814_, v_m1_806_, v_y1_801_);
v_zy_821_ = lean_int_add(v___x_819_, v___x_820_);
lean_dec(v___x_820_);
lean_dec(v___x_819_);
v___x_822_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_796_, v_h_814_, v_m0_805_, v_x0_798_);
v___x_823_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_796_, v_h_814_, v_m0_805_, v_x1_799_);
v___x_824_ = lean_int_add(v___x_822_, v___x_823_);
lean_dec(v___x_823_);
lean_dec(v___x_822_);
v___x_825_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_796_, v_h_814_, v_m1_806_, v_x0_798_);
v___x_826_ = lean_int_add(v___x_824_, v___x_825_);
lean_dec(v___x_825_);
lean_dec(v___x_824_);
v___x_827_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_796_, v_h_814_, v_m1_806_, v_x1_799_);
v_zx_828_ = lean_int_add(v___x_826_, v___x_827_);
lean_dec(v___x_827_);
lean_dec(v___x_826_);
lean_inc_ref_n(v_V_808_, 2);
v___x_829_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_A_796_, v_V_808_, v_h_814_, v_x0_798_, v_x1_799_);
v___x_830_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_far___closed__0);
lean_inc_ref_n(v_H_809_, 2);
v___x_831_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_D_797_, v_H_809_, v_h_814_, v_y0_800_, v_y1_801_);
v___x_832_ = lean_obj_once(&lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0, &lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0_once, _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1___closed__0);
lean_inc_ref_n(v_T_793_, 4);
v___x_833_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_list(v_T_793_, v_t_794_, v_c_795_, v_A_796_, v_x0_798_, v_x1_799_);
lean_inc(v_zy_821_);
lean_inc(v_x1_799_);
lean_inc(v_x0_798_);
lean_inc_ref(v_A_796_);
lean_inc_ref_n(v_t_794_, 2);
lean_inc_n(v_h_814_, 2);
v___x_834_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_pickOf___boxed), 9, 8);
lean_closure_set(v___x_834_, 0, v_V_808_);
lean_closure_set(v___x_834_, 1, v_h_814_);
lean_closure_set(v___x_834_, 2, v_t_794_);
lean_closure_set(v___x_834_, 3, v_A_796_);
lean_closure_set(v___x_834_, 4, v_x0_798_);
lean_closure_set(v___x_834_, 5, v_x1_799_);
lean_closure_set(v___x_834_, 6, v_zy_821_);
lean_closure_set(v___x_834_, 7, v___x_830_);
lean_inc(v_zx_828_);
lean_inc(v_y1_801_);
lean_inc(v_y0_800_);
lean_inc_ref(v_D_797_);
v___x_835_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_pickOf___boxed), 9, 8);
lean_closure_set(v___x_835_, 0, v_H_809_);
lean_closure_set(v___x_835_, 1, v_h_814_);
lean_closure_set(v___x_835_, 2, v_t_794_);
lean_closure_set(v___x_835_, 3, v_D_797_);
lean_closure_set(v___x_835_, 4, v_y0_800_);
lean_closure_set(v___x_835_, 5, v_y1_801_);
lean_closure_set(v___x_835_, 6, v_zx_828_);
lean_closure_set(v___x_835_, 7, v___x_832_);
v___x_836_ = lean_box(0);
v_qv_837_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__0(v_T_793_, v_t_794_, v_c_795_, v_A_796_, v_x0_798_, v_x1_799_, v_zy_821_, v___x_833_, v___x_836_);
lean_dec(v_zy_821_);
v_kind_838_ = lean_ctor_get_uint8(v_A_796_, sizeof(void*)*1);
v___x_839_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_list(v_T_793_, v_t_794_, v_c_795_, v_D_797_, v_y0_800_, v_y1_801_);
v___f_840_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__0));
v___f_841_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__1));
v___f_842_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__2));
v___f_843_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__3));
v___f_844_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__4));
v___f_845_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__5));
v___f_846_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__6));
v___f_847_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___closed__7));
v_pv_848_ = lp_SqPack_SqPack_O1_Tangent_picksOf(v___x_829_, v___x_834_);
v_ph_849_ = lp_SqPack_SqPack_O1_Tangent_picksOf(v___x_831_, v___x_835_);
v_qh_850_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_bound_spec__1(v_T_793_, v_t_794_, v_c_795_, v_D_797_, v_y0_800_, v_y1_801_, v_zx_828_, v___x_839_, v___x_836_);
lean_dec(v_zx_828_);
lean_inc(v_one_807_);
v___x_851_ = lean_nat_to_int(v_one_807_);
v___x_852_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ2___closed__0);
v_need_853_ = lean_int_mul(v___x_851_, v___x_852_);
lean_dec(v___x_851_);
v___x_892_ = lean_box(v_kind_838_);
v___x_893_ = lean_obj_tag_nat(v___x_892_);
lean_dec(v___x_892_);
v___x_894_ = lean_nat_dec_eq(v___x_893_, v___x_811_);
if (v___x_894_ == 0)
{
uint8_t v_kind_895_; lean_object* v___x_896_; lean_object* v___x_897_; uint8_t v___x_898_; 
v_kind_895_ = lean_ctor_get_uint8(v_D_797_, sizeof(void*)*1);
v___x_896_ = lean_box(v_kind_895_);
v___x_897_ = lean_obj_tag_nat(v___x_896_);
lean_dec(v___x_896_);
v___x_898_ = lean_nat_dec_eq(v___x_897_, v___x_811_);
if (v___x_898_ == 0)
{
goto v___jp_854_;
}
else
{
goto v___jp_890_;
}
}
else
{
goto v___jp_890_;
}
v___jp_854_:
{
uint8_t v___x_855_; 
v___x_855_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_zone(v_T_793_, v_t_794_, v_A_796_, v_D_797_);
lean_dec_ref(v_t_794_);
if (v___x_855_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_855_;
}
else
{
uint8_t v___x_856_; 
lean_inc(v_pv_848_);
v___x_856_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_V_808_, v_A_796_, v_h_814_, v_pv_848_);
if (v___x_856_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_856_;
}
else
{
uint8_t v___x_857_; 
lean_inc(v_ph_849_);
v___x_857_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_H_809_, v_D_797_, v_h_814_, v_ph_849_);
if (v___x_857_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_857_;
}
else
{
lean_object* v___x_858_; lean_object* v___x_859_; lean_object* v___x_860_; uint8_t v___x_861_; 
lean_inc(v_qv_837_);
lean_inc(v_pv_848_);
v___x_858_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_797_, v_h_814_, v_V_808_, v_pv_848_, v_R_804_, v_qv_837_, v_y0_800_, v_m0_805_, v___f_840_, v___f_841_);
lean_inc(v_qh_850_);
lean_inc(v_ph_849_);
v___x_859_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_796_, v_h_814_, v_H_809_, v_ph_849_, v_R_804_, v_qh_850_, v_x0_798_, v_m0_805_, v___f_840_, v___f_841_);
v___x_860_ = lean_int_add(v___x_858_, v___x_859_);
lean_dec(v___x_859_);
lean_dec(v___x_858_);
v___x_861_ = lean_int_dec_le(v_need_853_, v___x_860_);
lean_dec(v___x_860_);
if (v___x_861_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_861_;
}
else
{
lean_object* v___x_862_; lean_object* v___x_863_; lean_object* v___x_864_; uint8_t v___x_865_; 
lean_inc(v_qv_837_);
lean_inc(v_pv_848_);
v___x_862_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_797_, v_h_814_, v_V_808_, v_pv_848_, v_R_804_, v_qv_837_, v_y1_801_, v_m0_805_, v___f_840_, v___f_841_);
lean_inc(v_qh_850_);
lean_inc(v_ph_849_);
v___x_863_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_796_, v_h_814_, v_H_809_, v_ph_849_, v_R_804_, v_qh_850_, v_x0_798_, v_m0_805_, v___f_842_, v___f_843_);
v___x_864_ = lean_int_add(v___x_862_, v___x_863_);
lean_dec(v___x_863_);
lean_dec(v___x_862_);
v___x_865_ = lean_int_dec_le(v_need_853_, v___x_864_);
lean_dec(v___x_864_);
if (v___x_865_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_865_;
}
else
{
lean_object* v___x_866_; lean_object* v___x_867_; lean_object* v___x_868_; uint8_t v___x_869_; 
lean_inc(v_qv_837_);
lean_inc(v_pv_848_);
v___x_866_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_797_, v_h_814_, v_V_808_, v_pv_848_, v_R_804_, v_qv_837_, v_y0_800_, v_m0_805_, v___f_842_, v___f_843_);
lean_inc(v_qh_850_);
lean_inc(v_ph_849_);
v___x_867_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_796_, v_h_814_, v_H_809_, v_ph_849_, v_R_804_, v_qh_850_, v_x1_799_, v_m0_805_, v___f_840_, v___f_841_);
v___x_868_ = lean_int_add(v___x_866_, v___x_867_);
lean_dec(v___x_867_);
lean_dec(v___x_866_);
v___x_869_ = lean_int_dec_le(v_need_853_, v___x_868_);
lean_dec(v___x_868_);
if (v___x_869_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_869_;
}
else
{
lean_object* v___x_870_; lean_object* v___x_871_; lean_object* v___x_872_; uint8_t v___x_873_; 
lean_inc(v_qv_837_);
lean_inc(v_pv_848_);
v___x_870_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_797_, v_h_814_, v_V_808_, v_pv_848_, v_R_804_, v_qv_837_, v_y1_801_, v_m0_805_, v___f_842_, v___f_843_);
lean_inc(v_qh_850_);
lean_inc(v_ph_849_);
v___x_871_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_796_, v_h_814_, v_H_809_, v_ph_849_, v_R_804_, v_qh_850_, v_x1_799_, v_m0_805_, v___f_842_, v___f_843_);
lean_dec(v_m0_805_);
v___x_872_ = lean_int_add(v___x_870_, v___x_871_);
lean_dec(v___x_871_);
lean_dec(v___x_870_);
v___x_873_ = lean_int_dec_le(v_need_853_, v___x_872_);
lean_dec(v___x_872_);
if (v___x_873_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_873_;
}
else
{
lean_object* v___x_874_; lean_object* v___x_875_; lean_object* v___x_876_; uint8_t v___x_877_; 
lean_inc(v_qv_837_);
lean_inc(v_pv_848_);
v___x_874_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_797_, v_h_814_, v_V_808_, v_pv_848_, v_R_804_, v_qv_837_, v_y0_800_, v_m1_806_, v___f_844_, v___f_845_);
lean_inc(v_qh_850_);
lean_inc(v_ph_849_);
v___x_875_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_796_, v_h_814_, v_H_809_, v_ph_849_, v_R_804_, v_qh_850_, v_x0_798_, v_m1_806_, v___f_844_, v___f_845_);
v___x_876_ = lean_int_add(v___x_874_, v___x_875_);
lean_dec(v___x_875_);
lean_dec(v___x_874_);
v___x_877_ = lean_int_dec_le(v_need_853_, v___x_876_);
lean_dec(v___x_876_);
if (v___x_877_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_877_;
}
else
{
lean_object* v___x_878_; lean_object* v___x_879_; lean_object* v___x_880_; uint8_t v___x_881_; 
lean_inc(v_qv_837_);
lean_inc(v_pv_848_);
v___x_878_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_797_, v_h_814_, v_V_808_, v_pv_848_, v_R_804_, v_qv_837_, v_y1_801_, v_m1_806_, v___f_844_, v___f_845_);
lean_inc(v_qh_850_);
lean_inc(v_ph_849_);
v___x_879_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_796_, v_h_814_, v_H_809_, v_ph_849_, v_R_804_, v_qh_850_, v_x0_798_, v_m1_806_, v___f_846_, v___f_847_);
lean_dec(v_x0_798_);
v___x_880_ = lean_int_add(v___x_878_, v___x_879_);
lean_dec(v___x_879_);
lean_dec(v___x_878_);
v___x_881_ = lean_int_dec_le(v_need_853_, v___x_880_);
lean_dec(v___x_880_);
if (v___x_881_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_881_;
}
else
{
lean_object* v___x_882_; lean_object* v___x_883_; lean_object* v___x_884_; uint8_t v___x_885_; 
lean_inc(v_qv_837_);
lean_inc(v_pv_848_);
v___x_882_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_797_, v_h_814_, v_V_808_, v_pv_848_, v_R_804_, v_qv_837_, v_y0_800_, v_m1_806_, v___f_846_, v___f_847_);
lean_dec(v_y0_800_);
lean_inc(v_qh_850_);
lean_inc(v_ph_849_);
v___x_883_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_796_, v_h_814_, v_H_809_, v_ph_849_, v_R_804_, v_qh_850_, v_x1_799_, v_m1_806_, v___f_844_, v___f_845_);
v___x_884_ = lean_int_add(v___x_882_, v___x_883_);
lean_dec(v___x_883_);
lean_dec(v___x_882_);
v___x_885_ = lean_int_dec_le(v_need_853_, v___x_884_);
lean_dec(v___x_884_);
if (v___x_885_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_x1_799_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
return v___x_885_;
}
else
{
lean_object* v___x_886_; lean_object* v___x_887_; lean_object* v___x_888_; uint8_t v___x_889_; 
v___x_886_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__8(v_D_797_, v_h_814_, v_V_808_, v_pv_848_, v_R_804_, v_qv_837_, v_y1_801_, v_m1_806_, v___f_846_, v___f_847_);
lean_dec(v_y1_801_);
lean_dec_ref(v_V_808_);
lean_dec_ref(v_D_797_);
v___x_887_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___lam__12(v_A_796_, v_h_814_, v_H_809_, v_ph_849_, v_R_804_, v_qh_850_, v_x1_799_, v_m1_806_, v___f_846_, v___f_847_);
lean_dec(v_m1_806_);
lean_dec(v_x1_799_);
lean_dec_ref(v_R_804_);
lean_dec_ref(v_H_809_);
lean_dec(v_h_814_);
lean_dec_ref(v_A_796_);
v___x_888_ = lean_int_add(v___x_886_, v___x_887_);
lean_dec(v___x_887_);
lean_dec(v___x_886_);
v___x_889_ = lean_int_dec_le(v_need_853_, v___x_888_);
lean_dec(v___x_888_);
lean_dec(v_need_853_);
return v___x_889_;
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
v___jp_890_:
{
uint8_t v___x_891_; 
v___x_891_ = lean_int_dec_lt(v___x_812_, v_m0_805_);
if (v___x_891_ == 0)
{
lean_dec(v_need_853_);
lean_dec(v_qh_850_);
lean_dec(v_ph_849_);
lean_dec(v_pv_848_);
lean_dec(v_qv_837_);
lean_dec(v_h_814_);
lean_dec_ref(v_H_809_);
lean_dec_ref(v_V_808_);
lean_dec(v_m1_806_);
lean_dec(v_m0_805_);
lean_dec_ref(v_R_804_);
lean_dec(v_y1_801_);
lean_dec(v_y0_800_);
lean_dec(v_x1_799_);
lean_dec(v_x0_798_);
lean_dec_ref(v_D_797_);
lean_dec_ref(v_A_796_);
lean_dec_ref(v_t_794_);
lean_dec_ref(v_T_793_);
return v___x_891_;
}
else
{
goto v___jp_854_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_bound___boxed(lean_object* v_T_899_, lean_object* v_t_900_, lean_object* v_c_901_, lean_object* v_A_902_, lean_object* v_D_903_, lean_object* v_x0_904_, lean_object* v_x1_905_, lean_object* v_y0_906_, lean_object* v_y1_907_){
_start:
{
uint8_t v_res_908_; lean_object* v_r_909_; 
v_res_908_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound(v_T_899_, v_t_900_, v_c_901_, v_A_902_, v_D_903_, v_x0_904_, v_x1_905_, v_y0_906_, v_y1_907_);
lean_dec(v_c_901_);
v_r_909_ = lean_box(v_res_908_);
return v_r_909_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0(void){
_start:
{
lean_object* v___x_910_; lean_object* v___x_911_; 
v___x_910_ = lean_unsigned_to_nat(2u);
v___x_911_ = lean_nat_to_int(v___x_910_);
return v___x_911_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(lean_object* v_T_912_, lean_object* v_edge_913_, lean_object* v_A_914_, lean_object* v_D_915_, lean_object* v_x_916_, lean_object* v_x_917_, lean_object* v_x_918_, lean_object* v_x_919_, lean_object* v_x_920_){
_start:
{
lean_object* v_zero_921_; uint8_t v_isZero_922_; 
v_zero_921_ = lean_unsigned_to_nat(0u);
v_isZero_922_ = lean_nat_dec_eq(v_x_916_, v_zero_921_);
if (v_isZero_922_ == 1)
{
uint8_t v___x_923_; 
lean_dec_ref(v_x_920_);
lean_dec_ref(v_x_919_);
lean_dec(v_x_918_);
lean_dec(v_x_917_);
lean_dec(v_x_916_);
lean_dec_ref(v_D_915_);
lean_dec_ref(v_A_914_);
lean_dec_ref(v_T_912_);
v___x_923_ = 0;
return v___x_923_;
}
else
{
lean_object* v_S_924_; lean_object* v_b_925_; lean_object* v_P_926_; lean_object* v_w_927_; lean_object* v___x_928_; lean_object* v___x_929_; lean_object* v___x_930_; lean_object* v_u_931_; lean_object* v_fst_932_; lean_object* v_snd_933_; uint8_t v___x_934_; 
v_S_924_ = lean_ctor_get(v_T_912_, 0);
v_b_925_ = lean_ctor_get(v_S_924_, 0);
v_P_926_ = lean_ctor_get(v_b_925_, 0);
v_w_927_ = lean_ctor_get(v_b_925_, 1);
v___x_928_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_925_);
v___x_929_ = lean_nat_mul(v_P_926_, v_w_927_);
v___x_930_ = lean_nat_to_int(v___x_929_);
v_u_931_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_A_914_, v___x_928_, v_edge_913_, v___x_930_, v_x_917_, v_x_918_, v_x_919_);
v_fst_932_ = lean_ctor_get(v_u_931_, 0);
v_snd_933_ = lean_ctor_get(v_u_931_, 1);
v___x_934_ = lean_int_dec_lt(v_snd_933_, v_fst_932_);
if (v___x_934_ == 0)
{
lean_object* v_v_935_; lean_object* v_fst_936_; lean_object* v_snd_937_; uint8_t v___x_938_; 
v_v_935_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_D_915_, v___x_928_, v_edge_913_, v___x_930_, v_x_917_, v_x_918_, v_x_920_);
lean_dec(v___x_930_);
lean_dec(v___x_928_);
v_fst_936_ = lean_ctor_get(v_v_935_, 0);
v_snd_937_ = lean_ctor_get(v_v_935_, 1);
v___x_938_ = lean_int_dec_lt(v_snd_937_, v_fst_936_);
if (v___x_938_ == 0)
{
lean_object* v___x_939_; lean_object* v___x_940_; uint8_t v___x_941_; 
lean_inc(v_x_918_);
lean_inc(v_x_917_);
v___x_939_ = lp_SqPack_SqPack_O1_Tangent_turnOf(v_x_917_, v_x_918_);
v___x_940_ = lp_SqPack_SqPack_O1_Tangent_midC(v_x_917_, v_x_918_);
lean_inc(v_snd_937_);
lean_inc(v_fst_936_);
lean_inc(v_snd_933_);
lean_inc(v_fst_932_);
lean_inc_ref(v_D_915_);
lean_inc_ref(v_A_914_);
lean_inc_ref(v_T_912_);
v___x_941_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bound(v_T_912_, v___x_939_, v___x_940_, v_A_914_, v_D_915_, v_fst_932_, v_snd_933_, v_fst_936_, v_snd_937_);
lean_dec(v___x_940_);
if (v___x_941_ == 0)
{
lean_object* v_one_942_; lean_object* v_n_943_; lean_object* v___x_944_; lean_object* v___x_945_; uint8_t v___x_946_; 
v_one_942_ = lean_unsigned_to_nat(1u);
v_n_943_ = lean_nat_sub(v_x_916_, v_one_942_);
lean_dec(v_x_916_);
lean_inc(v_P_926_);
v___x_944_ = lean_nat_to_int(v_P_926_);
v___x_945_ = lp_SqPack_SqPack_O1_Tangent_pick(v___x_944_, v_A_914_, v_D_915_, v_x_917_, v_x_918_, v_u_931_, v_v_935_);
lean_dec(v___x_944_);
v___x_946_ = lean_nat_dec_eq(v___x_945_, v_zero_921_);
if (v___x_946_ == 0)
{
uint8_t v___x_947_; 
v___x_947_ = lean_nat_dec_eq(v___x_945_, v_one_942_);
if (v___x_947_ == 0)
{
lean_object* v___x_949_; uint8_t v_isShared_950_; uint8_t v_isSharedCheck_962_; 
lean_inc(v_snd_937_);
lean_inc(v_fst_936_);
v_isSharedCheck_962_ = !lean_is_exclusive(v_v_935_);
if (v_isSharedCheck_962_ == 0)
{
lean_object* v_unused_963_; lean_object* v_unused_964_; 
v_unused_963_ = lean_ctor_get(v_v_935_, 1);
lean_dec(v_unused_963_);
v_unused_964_ = lean_ctor_get(v_v_935_, 0);
lean_dec(v_unused_964_);
v___x_949_ = v_v_935_;
v_isShared_950_ = v_isSharedCheck_962_;
goto v_resetjp_948_;
}
else
{
lean_dec(v_v_935_);
v___x_949_ = lean_box(0);
v_isShared_950_ = v_isSharedCheck_962_;
goto v_resetjp_948_;
}
v_resetjp_948_:
{
lean_object* v___x_951_; uint8_t v___x_952_; 
v___x_951_ = lean_unsigned_to_nat(2u);
v___x_952_ = lean_nat_dec_eq(v___x_945_, v___x_951_);
lean_dec(v___x_945_);
if (v___x_952_ == 0)
{
lean_del_object(v___x_949_);
lean_dec(v_n_943_);
lean_dec(v_snd_937_);
lean_dec(v_fst_936_);
lean_dec_ref(v_u_931_);
lean_dec(v_x_918_);
lean_dec(v_x_917_);
lean_dec_ref(v_D_915_);
lean_dec_ref(v_A_914_);
lean_dec_ref(v_T_912_);
return v___x_941_;
}
else
{
lean_object* v___x_953_; lean_object* v___x_954_; lean_object* v___x_955_; lean_object* v___x_957_; 
v___x_953_ = lean_int_add(v_fst_936_, v_snd_937_);
v___x_954_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0);
v___x_955_ = lean_int_ediv(v___x_953_, v___x_954_);
lean_dec(v___x_953_);
lean_inc(v___x_955_);
if (v_isShared_950_ == 0)
{
lean_ctor_set(v___x_949_, 1, v___x_955_);
v___x_957_ = v___x_949_;
goto v_reusejp_956_;
}
else
{
lean_object* v_reuseFailAlloc_961_; 
v_reuseFailAlloc_961_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_961_, 0, v_fst_936_);
lean_ctor_set(v_reuseFailAlloc_961_, 1, v___x_955_);
v___x_957_ = v_reuseFailAlloc_961_;
goto v_reusejp_956_;
}
v_reusejp_956_:
{
uint8_t v___x_958_; 
lean_inc_ref(v_u_931_);
lean_inc(v_x_918_);
lean_inc(v_x_917_);
lean_inc(v_n_943_);
lean_inc_ref(v_D_915_);
lean_inc_ref(v_A_914_);
lean_inc_ref(v_T_912_);
v___x_958_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(v_T_912_, v_edge_913_, v_A_914_, v_D_915_, v_n_943_, v_x_917_, v_x_918_, v_u_931_, v___x_957_);
if (v___x_958_ == 0)
{
lean_dec(v___x_955_);
lean_dec(v_n_943_);
lean_dec(v_snd_937_);
lean_dec_ref(v_u_931_);
lean_dec(v_x_918_);
lean_dec(v_x_917_);
lean_dec_ref(v_D_915_);
lean_dec_ref(v_A_914_);
lean_dec_ref(v_T_912_);
return v___x_941_;
}
else
{
lean_object* v___x_959_; 
v___x_959_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_959_, 0, v___x_955_);
lean_ctor_set(v___x_959_, 1, v_snd_937_);
v_x_916_ = v_n_943_;
v_x_919_ = v_u_931_;
v_x_920_ = v___x_959_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_966_; uint8_t v_isShared_967_; uint8_t v_isSharedCheck_977_; 
lean_inc(v_snd_933_);
lean_inc(v_fst_932_);
lean_dec(v___x_945_);
v_isSharedCheck_977_ = !lean_is_exclusive(v_u_931_);
if (v_isSharedCheck_977_ == 0)
{
lean_object* v_unused_978_; lean_object* v_unused_979_; 
v_unused_978_ = lean_ctor_get(v_u_931_, 1);
lean_dec(v_unused_978_);
v_unused_979_ = lean_ctor_get(v_u_931_, 0);
lean_dec(v_unused_979_);
v___x_966_ = v_u_931_;
v_isShared_967_ = v_isSharedCheck_977_;
goto v_resetjp_965_;
}
else
{
lean_dec(v_u_931_);
v___x_966_ = lean_box(0);
v_isShared_967_ = v_isSharedCheck_977_;
goto v_resetjp_965_;
}
v_resetjp_965_:
{
lean_object* v___x_968_; lean_object* v___x_969_; lean_object* v___x_970_; lean_object* v___x_972_; 
v___x_968_ = lean_int_add(v_fst_932_, v_snd_933_);
v___x_969_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0);
v___x_970_ = lean_int_ediv(v___x_968_, v___x_969_);
lean_dec(v___x_968_);
lean_inc(v___x_970_);
if (v_isShared_967_ == 0)
{
lean_ctor_set(v___x_966_, 1, v___x_970_);
v___x_972_ = v___x_966_;
goto v_reusejp_971_;
}
else
{
lean_object* v_reuseFailAlloc_976_; 
v_reuseFailAlloc_976_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_976_, 0, v_fst_932_);
lean_ctor_set(v_reuseFailAlloc_976_, 1, v___x_970_);
v___x_972_ = v_reuseFailAlloc_976_;
goto v_reusejp_971_;
}
v_reusejp_971_:
{
uint8_t v___x_973_; 
lean_inc_ref(v_v_935_);
lean_inc(v_x_918_);
lean_inc(v_x_917_);
lean_inc(v_n_943_);
lean_inc_ref(v_D_915_);
lean_inc_ref(v_A_914_);
lean_inc_ref(v_T_912_);
v___x_973_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(v_T_912_, v_edge_913_, v_A_914_, v_D_915_, v_n_943_, v_x_917_, v_x_918_, v___x_972_, v_v_935_);
if (v___x_973_ == 0)
{
lean_dec(v___x_970_);
lean_dec(v_n_943_);
lean_dec_ref(v_v_935_);
lean_dec(v_snd_933_);
lean_dec(v_x_918_);
lean_dec(v_x_917_);
lean_dec_ref(v_D_915_);
lean_dec_ref(v_A_914_);
lean_dec_ref(v_T_912_);
return v___x_941_;
}
else
{
lean_object* v___x_974_; 
v___x_974_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_974_, 0, v___x_970_);
lean_ctor_set(v___x_974_, 1, v_snd_933_);
v_x_916_ = v_n_943_;
v_x_919_ = v___x_974_;
v_x_920_ = v_v_935_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_980_; lean_object* v___x_981_; lean_object* v___x_982_; uint8_t v___x_983_; 
lean_dec(v___x_945_);
v___x_980_ = lean_int_add(v_x_917_, v_x_918_);
v___x_981_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___closed__0);
v___x_982_ = lean_int_ediv(v___x_980_, v___x_981_);
lean_dec(v___x_980_);
lean_inc_ref(v_v_935_);
lean_inc_ref(v_u_931_);
lean_inc(v___x_982_);
lean_inc(v_n_943_);
lean_inc_ref(v_D_915_);
lean_inc_ref(v_A_914_);
lean_inc_ref(v_T_912_);
v___x_983_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(v_T_912_, v_edge_913_, v_A_914_, v_D_915_, v_n_943_, v_x_917_, v___x_982_, v_u_931_, v_v_935_);
if (v___x_983_ == 0)
{
lean_dec(v___x_982_);
lean_dec(v_n_943_);
lean_dec_ref(v_v_935_);
lean_dec_ref(v_u_931_);
lean_dec(v_x_918_);
lean_dec_ref(v_D_915_);
lean_dec_ref(v_A_914_);
lean_dec_ref(v_T_912_);
return v___x_941_;
}
else
{
v_x_916_ = v_n_943_;
v_x_917_ = v___x_982_;
v_x_919_ = v_u_931_;
v_x_920_ = v_v_935_;
goto _start;
}
}
}
else
{
lean_dec_ref(v_v_935_);
lean_dec_ref(v_u_931_);
lean_dec(v_x_918_);
lean_dec(v_x_917_);
lean_dec(v_x_916_);
lean_dec_ref(v_D_915_);
lean_dec_ref(v_A_914_);
lean_dec_ref(v_T_912_);
return v___x_941_;
}
}
else
{
lean_dec_ref(v_v_935_);
lean_dec_ref(v_u_931_);
lean_dec(v_x_918_);
lean_dec(v_x_917_);
lean_dec(v_x_916_);
lean_dec_ref(v_D_915_);
lean_dec_ref(v_A_914_);
lean_dec_ref(v_T_912_);
return v___x_938_;
}
}
else
{
lean_dec_ref(v_u_931_);
lean_dec(v___x_930_);
lean_dec(v___x_928_);
lean_dec_ref(v_x_920_);
lean_dec(v_x_918_);
lean_dec(v_x_917_);
lean_dec(v_x_916_);
lean_dec_ref(v_D_915_);
lean_dec_ref(v_A_914_);
lean_dec_ref(v_T_912_);
return v___x_934_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_solve___boxed(lean_object* v_T_985_, lean_object* v_edge_986_, lean_object* v_A_987_, lean_object* v_D_988_, lean_object* v_x_989_, lean_object* v_x_990_, lean_object* v_x_991_, lean_object* v_x_992_, lean_object* v_x_993_){
_start:
{
uint8_t v_res_994_; lean_object* v_r_995_; 
v_res_994_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(v_T_985_, v_edge_986_, v_A_987_, v_D_988_, v_x_989_, v_x_990_, v_x_991_, v_x_992_, v_x_993_);
lean_dec(v_edge_986_);
v_r_995_ = lean_box(v_res_994_);
return v_r_995_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0_spec__0(lean_object* v_p_996_, lean_object* v_k_997_, lean_object* v_val_998_, lean_object* v_T_999_, lean_object* v_x_1000_){
_start:
{
if (lean_obj_tag(v_x_1000_) == 0)
{
uint8_t v___x_1001_; 
lean_dec_ref(v_T_999_);
lean_dec_ref(v_val_998_);
lean_dec_ref(v_p_996_);
v___x_1001_ = 1;
return v___x_1001_;
}
else
{
lean_object* v_head_1002_; lean_object* v_tail_1003_; lean_object* v_edge_1004_; lean_object* v_fuel_1005_; lean_object* v___x_1006_; lean_object* v___x_1007_; lean_object* v___x_1008_; lean_object* v___x_1009_; lean_object* v___x_1010_; lean_object* v___x_1011_; lean_object* v___x_1012_; lean_object* v___x_1013_; lean_object* v___x_1014_; uint8_t v___x_1015_; 
v_head_1002_ = lean_ctor_get(v_x_1000_, 0);
lean_inc(v_head_1002_);
v_tail_1003_ = lean_ctor_get(v_x_1000_, 1);
lean_inc(v_tail_1003_);
lean_dec_ref_known(v_x_1000_, 2);
v_edge_1004_ = lean_ctor_get(v_p_996_, 0);
v_fuel_1005_ = lean_ctor_get(v_p_996_, 2);
v___x_1006_ = lean_unsigned_to_nat(1048576u);
v___x_1007_ = lean_nat_mul(v_k_997_, v___x_1006_);
v___x_1008_ = lean_nat_to_int(v___x_1007_);
v___x_1009_ = lean_unsigned_to_nat(1u);
v___x_1010_ = lean_nat_add(v_k_997_, v___x_1009_);
v___x_1011_ = lean_nat_mul(v___x_1010_, v___x_1006_);
lean_dec(v___x_1010_);
v___x_1012_ = lean_nat_to_int(v___x_1011_);
lean_inc_n(v_edge_1004_, 2);
v___x_1013_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_998_, v_edge_1004_);
v___x_1014_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_head_1002_, v_edge_1004_);
lean_inc(v_fuel_1005_);
lean_inc_ref(v_val_998_);
lean_inc_ref(v_T_999_);
v___x_1015_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(v_T_999_, v_edge_1004_, v_val_998_, v_head_1002_, v_fuel_1005_, v___x_1008_, v___x_1012_, v___x_1013_, v___x_1014_);
if (v___x_1015_ == 0)
{
lean_dec(v_tail_1003_);
lean_dec_ref(v_T_999_);
lean_dec_ref(v_val_998_);
lean_dec_ref(v_p_996_);
return v___x_1015_;
}
else
{
v_x_1000_ = v_tail_1003_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0_spec__0___boxed(lean_object* v_p_1017_, lean_object* v_k_1018_, lean_object* v_val_1019_, lean_object* v_T_1020_, lean_object* v_x_1021_){
_start:
{
uint8_t v_res_1022_; lean_object* v_r_1023_; 
v_res_1022_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0_spec__0(v_p_1017_, v_k_1018_, v_val_1019_, v_T_1020_, v_x_1021_);
lean_dec(v_k_1018_);
v_r_1023_ = lean_box(v_res_1022_);
return v_r_1023_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0(lean_object* v_p_1024_, lean_object* v_k_1025_, lean_object* v_val_1026_, lean_object* v_T_1027_, lean_object* v_x_1028_){
_start:
{
if (lean_obj_tag(v_x_1028_) == 0)
{
uint8_t v___x_1029_; 
lean_dec_ref(v_T_1027_);
lean_dec_ref(v_val_1026_);
lean_dec_ref(v_p_1024_);
v___x_1029_ = 1;
return v___x_1029_;
}
else
{
lean_object* v_head_1030_; lean_object* v_tail_1031_; lean_object* v_edge_1032_; lean_object* v_fuel_1033_; lean_object* v___x_1034_; lean_object* v___x_1035_; lean_object* v___x_1036_; lean_object* v___x_1037_; lean_object* v___x_1038_; lean_object* v___x_1039_; lean_object* v___x_1040_; lean_object* v___x_1041_; lean_object* v___x_1042_; uint8_t v___x_1043_; 
v_head_1030_ = lean_ctor_get(v_x_1028_, 0);
lean_inc(v_head_1030_);
v_tail_1031_ = lean_ctor_get(v_x_1028_, 1);
lean_inc(v_tail_1031_);
lean_dec_ref_known(v_x_1028_, 2);
v_edge_1032_ = lean_ctor_get(v_p_1024_, 0);
v_fuel_1033_ = lean_ctor_get(v_p_1024_, 2);
v___x_1034_ = lean_unsigned_to_nat(1048576u);
v___x_1035_ = lean_nat_mul(v_k_1025_, v___x_1034_);
v___x_1036_ = lean_nat_to_int(v___x_1035_);
v___x_1037_ = lean_unsigned_to_nat(1u);
v___x_1038_ = lean_nat_add(v_k_1025_, v___x_1037_);
v___x_1039_ = lean_nat_mul(v___x_1038_, v___x_1034_);
lean_dec(v___x_1038_);
v___x_1040_ = lean_nat_to_int(v___x_1039_);
lean_inc_n(v_edge_1032_, 2);
v___x_1041_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_1026_, v_edge_1032_);
v___x_1042_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_head_1030_, v_edge_1032_);
lean_inc(v_fuel_1033_);
lean_inc_ref(v_val_1026_);
lean_inc_ref(v_T_1027_);
v___x_1043_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(v_T_1027_, v_edge_1032_, v_val_1026_, v_head_1030_, v_fuel_1033_, v___x_1036_, v___x_1040_, v___x_1041_, v___x_1042_);
if (v___x_1043_ == 0)
{
lean_dec(v_tail_1031_);
lean_dec_ref(v_T_1027_);
lean_dec_ref(v_val_1026_);
lean_dec_ref(v_p_1024_);
return v___x_1043_;
}
else
{
uint8_t v___x_1044_; 
v___x_1044_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0_spec__0(v_p_1024_, v_k_1025_, v_val_1026_, v_T_1027_, v_tail_1031_);
return v___x_1044_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0___boxed(lean_object* v_p_1045_, lean_object* v_k_1046_, lean_object* v_val_1047_, lean_object* v_T_1048_, lean_object* v_x_1049_){
_start:
{
uint8_t v_res_1050_; lean_object* v_r_1051_; 
v_res_1050_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0(v_p_1045_, v_k_1046_, v_val_1047_, v_T_1048_, v_x_1049_);
lean_dec(v_k_1046_);
v_r_1051_ = lean_box(v_res_1050_);
return v_r_1051_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_task(lean_object* v_T_1052_, lean_object* v_p_1053_, lean_object* v_k_1054_, lean_object* v_i_1055_){
_start:
{
lean_object* v_S_1056_; lean_object* v___x_1057_; lean_object* v___x_1058_; 
v_S_1056_ = lean_ctor_get(v_T_1052_, 0);
v___x_1057_ = lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(v_S_1056_, v_p_1053_, v_k_1054_);
v___x_1058_ = l_List_get_x3fInternal___redArg(v___x_1057_, v_i_1055_);
if (lean_obj_tag(v___x_1058_) == 0)
{
uint8_t v___x_1059_; 
lean_dec(v___x_1057_);
lean_dec_ref(v_p_1053_);
lean_dec_ref(v_T_1052_);
v___x_1059_ = 1;
return v___x_1059_;
}
else
{
lean_object* v_val_1060_; uint8_t v___x_1061_; 
v_val_1060_ = lean_ctor_get(v___x_1058_, 0);
lean_inc(v_val_1060_);
lean_dec_ref_known(v___x_1058_, 1);
v___x_1061_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_task_spec__0(v_p_1053_, v_k_1054_, v_val_1060_, v_T_1052_, v___x_1057_);
return v___x_1061_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_task___boxed(lean_object* v_T_1062_, lean_object* v_p_1063_, lean_object* v_k_1064_, lean_object* v_i_1065_){
_start:
{
uint8_t v_res_1066_; lean_object* v_r_1067_; 
v_res_1066_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_task(v_T_1062_, v_p_1063_, v_k_1064_, v_i_1065_);
lean_dec(v_k_1064_);
v_r_1067_ = lean_box(v_res_1066_);
return v_r_1067_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_part_spec__0(lean_object* v_R_1068_, lean_object* v_r_1069_, lean_object* v___x_1070_, lean_object* v_T_1071_, lean_object* v_p_1072_, lean_object* v_x_1073_){
_start:
{
if (lean_obj_tag(v_x_1073_) == 0)
{
uint8_t v___x_1074_; 
lean_dec_ref(v_p_1072_);
lean_dec_ref(v_T_1071_);
v___x_1074_ = 1;
return v___x_1074_;
}
else
{
lean_object* v_head_1075_; lean_object* v_tail_1076_; lean_object* v___x_1077_; lean_object* v___x_1078_; lean_object* v___x_1079_; lean_object* v___x_1080_; uint8_t v___x_1081_; 
v_head_1075_ = lean_ctor_get(v_x_1073_, 0);
v_tail_1076_ = lean_ctor_get(v_x_1073_, 1);
v___x_1077_ = lean_unsigned_to_nat(256u);
v___x_1078_ = lean_nat_mul(v_head_1075_, v_R_1068_);
v___x_1079_ = lean_nat_add(v___x_1078_, v_r_1069_);
lean_dec(v___x_1078_);
v___x_1080_ = lean_nat_div(v___x_1079_, v___x_1070_);
v___x_1081_ = lean_nat_dec_le(v___x_1077_, v___x_1080_);
if (v___x_1081_ == 0)
{
lean_object* v___x_1082_; uint8_t v___x_1083_; 
v___x_1082_ = lean_nat_mod(v___x_1079_, v___x_1070_);
lean_dec(v___x_1079_);
lean_inc_ref(v_p_1072_);
lean_inc_ref(v_T_1071_);
v___x_1083_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_task(v_T_1071_, v_p_1072_, v___x_1080_, v___x_1082_);
lean_dec(v___x_1080_);
if (v___x_1083_ == 0)
{
lean_dec_ref(v_p_1072_);
lean_dec_ref(v_T_1071_);
return v___x_1083_;
}
else
{
v_x_1073_ = v_tail_1076_;
goto _start;
}
}
else
{
lean_dec(v___x_1080_);
lean_dec(v___x_1079_);
v_x_1073_ = v_tail_1076_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_part_spec__0___boxed(lean_object* v_R_1086_, lean_object* v_r_1087_, lean_object* v___x_1088_, lean_object* v_T_1089_, lean_object* v_p_1090_, lean_object* v_x_1091_){
_start:
{
uint8_t v_res_1092_; lean_object* v_r_1093_; 
v_res_1092_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_part_spec__0(v_R_1086_, v_r_1087_, v___x_1088_, v_T_1089_, v_p_1090_, v_x_1091_);
lean_dec(v_x_1091_);
lean_dec(v___x_1088_);
lean_dec(v_r_1087_);
lean_dec(v_R_1086_);
v_r_1093_ = lean_box(v_res_1092_);
return v_r_1093_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_part(lean_object* v_T_1094_, lean_object* v_p_1095_, lean_object* v_R_1096_, lean_object* v_r_1097_){
_start:
{
lean_object* v_S_1098_; lean_object* v_b_1099_; lean_object* v_P_1100_; lean_object* v_w_1101_; lean_object* v___x_1102_; lean_object* v___x_1103_; lean_object* v___x_1104_; lean_object* v___x_1105_; lean_object* v___x_1106_; lean_object* v___x_1107_; lean_object* v___x_1108_; lean_object* v___x_1109_; uint8_t v___x_1110_; 
v_S_1098_ = lean_ctor_get(v_T_1094_, 0);
v_b_1099_ = lean_ctor_get(v_S_1098_, 0);
v_P_1100_ = lean_ctor_get(v_b_1099_, 0);
v_w_1101_ = lean_ctor_get(v_b_1099_, 1);
v___x_1102_ = lean_unsigned_to_nat(256u);
v___x_1103_ = lean_nat_mul(v_P_1100_, v_w_1101_);
v___x_1104_ = lean_unsigned_to_nat(1u);
v___x_1105_ = lean_nat_add(v___x_1103_, v___x_1104_);
lean_dec(v___x_1103_);
v___x_1106_ = lean_nat_mul(v___x_1102_, v___x_1105_);
v___x_1107_ = lean_nat_div(v___x_1106_, v_R_1096_);
lean_dec(v___x_1106_);
v___x_1108_ = lean_nat_add(v___x_1107_, v___x_1104_);
lean_dec(v___x_1107_);
v___x_1109_ = l_List_range(v___x_1108_);
v___x_1110_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_part_spec__0(v_R_1096_, v_r_1097_, v___x_1105_, v_T_1094_, v_p_1095_, v___x_1109_);
lean_dec(v___x_1109_);
lean_dec(v___x_1105_);
return v___x_1110_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_part___boxed(lean_object* v_T_1111_, lean_object* v_p_1112_, lean_object* v_R_1113_, lean_object* v_r_1114_){
_start:
{
uint8_t v_res_1115_; lean_object* v_r_1116_; 
v_res_1115_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_part(v_T_1111_, v_p_1112_, v_R_1113_, v_r_1114_);
lean_dec(v_r_1114_);
lean_dec(v_R_1113_);
v_r_1116_ = lean_box(v_res_1115_);
return v_r_1116_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_single(lean_object* v_T_1117_, lean_object* v_p_1118_, lean_object* v_k_1119_, lean_object* v_i_1120_, lean_object* v_j_1121_){
_start:
{
lean_object* v_S_1122_; lean_object* v___x_1123_; lean_object* v___x_1124_; 
v_S_1122_ = lean_ctor_get(v_T_1117_, 0);
v___x_1123_ = lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(v_S_1122_, v_p_1118_, v_k_1119_);
v___x_1124_ = l_List_get_x3fInternal___redArg(v___x_1123_, v_i_1120_);
if (lean_obj_tag(v___x_1124_) == 0)
{
uint8_t v___x_1125_; 
lean_dec(v___x_1123_);
lean_dec(v_j_1121_);
lean_dec_ref(v_p_1118_);
lean_dec_ref(v_T_1117_);
v___x_1125_ = 1;
return v___x_1125_;
}
else
{
lean_object* v_val_1126_; lean_object* v___x_1127_; 
v_val_1126_ = lean_ctor_get(v___x_1124_, 0);
lean_inc(v_val_1126_);
lean_dec_ref_known(v___x_1124_, 1);
v___x_1127_ = l_List_get_x3fInternal___redArg(v___x_1123_, v_j_1121_);
lean_dec(v___x_1123_);
if (lean_obj_tag(v___x_1127_) == 0)
{
uint8_t v___x_1128_; 
lean_dec(v_val_1126_);
lean_dec_ref(v_p_1118_);
lean_dec_ref(v_T_1117_);
v___x_1128_ = 1;
return v___x_1128_;
}
else
{
lean_object* v_val_1129_; lean_object* v_edge_1130_; lean_object* v_fuel_1131_; lean_object* v___x_1132_; lean_object* v___x_1133_; lean_object* v___x_1134_; lean_object* v___x_1135_; lean_object* v___x_1136_; lean_object* v___x_1137_; lean_object* v___x_1138_; lean_object* v___x_1139_; lean_object* v___x_1140_; uint8_t v___x_1141_; 
v_val_1129_ = lean_ctor_get(v___x_1127_, 0);
lean_inc(v_val_1129_);
lean_dec_ref_known(v___x_1127_, 1);
v_edge_1130_ = lean_ctor_get(v_p_1118_, 0);
lean_inc_n(v_edge_1130_, 3);
v_fuel_1131_ = lean_ctor_get(v_p_1118_, 2);
lean_inc(v_fuel_1131_);
lean_dec_ref(v_p_1118_);
v___x_1132_ = lean_unsigned_to_nat(1048576u);
v___x_1133_ = lean_nat_mul(v_k_1119_, v___x_1132_);
v___x_1134_ = lean_nat_to_int(v___x_1133_);
v___x_1135_ = lean_unsigned_to_nat(1u);
v___x_1136_ = lean_nat_add(v_k_1119_, v___x_1135_);
v___x_1137_ = lean_nat_mul(v___x_1136_, v___x_1132_);
lean_dec(v___x_1136_);
v___x_1138_ = lean_nat_to_int(v___x_1137_);
v___x_1139_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_1126_, v_edge_1130_);
v___x_1140_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_1129_, v_edge_1130_);
v___x_1141_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_solve(v_T_1117_, v_edge_1130_, v_val_1126_, v_val_1129_, v_fuel_1131_, v___x_1134_, v___x_1138_, v___x_1139_, v___x_1140_);
lean_dec(v_edge_1130_);
return v___x_1141_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_single___boxed(lean_object* v_T_1142_, lean_object* v_p_1143_, lean_object* v_k_1144_, lean_object* v_i_1145_, lean_object* v_j_1146_){
_start:
{
uint8_t v_res_1147_; lean_object* v_r_1148_; 
v_res_1147_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_single(v_T_1142_, v_p_1143_, v_k_1144_, v_i_1145_, v_j_1146_);
lean_dec(v_k_1144_);
v_r_1148_ = lean_box(v_res_1147_);
return v_r_1148_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partQ_spec__0(lean_object* v_R_1149_, lean_object* v_r_1150_, lean_object* v___x_1151_, lean_object* v_T_1152_, lean_object* v_p_1153_, lean_object* v_x_1154_){
_start:
{
if (lean_obj_tag(v_x_1154_) == 0)
{
uint8_t v___x_1155_; 
lean_dec_ref(v_p_1153_);
lean_dec_ref(v_T_1152_);
v___x_1155_ = 1;
return v___x_1155_;
}
else
{
lean_object* v_head_1156_; lean_object* v_tail_1157_; lean_object* v___x_1158_; lean_object* v___x_1159_; lean_object* v___x_1160_; lean_object* v___x_1161_; lean_object* v___x_1162_; uint8_t v___x_1163_; 
v_head_1156_ = lean_ctor_get(v_x_1154_, 0);
v_tail_1157_ = lean_ctor_get(v_x_1154_, 1);
v___x_1158_ = lean_unsigned_to_nat(256u);
v___x_1159_ = lean_nat_mul(v_head_1156_, v_R_1149_);
v___x_1160_ = lean_nat_add(v___x_1159_, v_r_1150_);
lean_dec(v___x_1159_);
v___x_1161_ = lean_nat_div(v___x_1160_, v___x_1151_);
v___x_1162_ = lean_nat_div(v___x_1161_, v___x_1151_);
v___x_1163_ = lean_nat_dec_le(v___x_1158_, v___x_1162_);
if (v___x_1163_ == 0)
{
lean_object* v___x_1164_; lean_object* v___x_1165_; uint8_t v___x_1166_; 
v___x_1164_ = lean_nat_mod(v___x_1161_, v___x_1151_);
lean_dec(v___x_1161_);
v___x_1165_ = lean_nat_mod(v___x_1160_, v___x_1151_);
lean_dec(v___x_1160_);
lean_inc_ref(v_p_1153_);
lean_inc_ref(v_T_1152_);
v___x_1166_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_single(v_T_1152_, v_p_1153_, v___x_1162_, v___x_1164_, v___x_1165_);
lean_dec(v___x_1162_);
if (v___x_1166_ == 0)
{
lean_dec_ref(v_p_1153_);
lean_dec_ref(v_T_1152_);
return v___x_1166_;
}
else
{
v_x_1154_ = v_tail_1157_;
goto _start;
}
}
else
{
lean_dec(v___x_1162_);
lean_dec(v___x_1161_);
lean_dec(v___x_1160_);
v_x_1154_ = v_tail_1157_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partQ_spec__0___boxed(lean_object* v_R_1169_, lean_object* v_r_1170_, lean_object* v___x_1171_, lean_object* v_T_1172_, lean_object* v_p_1173_, lean_object* v_x_1174_){
_start:
{
uint8_t v_res_1175_; lean_object* v_r_1176_; 
v_res_1175_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partQ_spec__0(v_R_1169_, v_r_1170_, v___x_1171_, v_T_1172_, v_p_1173_, v_x_1174_);
lean_dec(v_x_1174_);
lean_dec(v___x_1171_);
lean_dec(v_r_1170_);
lean_dec(v_R_1169_);
v_r_1176_ = lean_box(v_res_1175_);
return v_r_1176_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_partQ(lean_object* v_T_1177_, lean_object* v_p_1178_, lean_object* v_R_1179_, lean_object* v_r_1180_){
_start:
{
lean_object* v_S_1181_; lean_object* v_b_1182_; lean_object* v_P_1183_; lean_object* v_w_1184_; lean_object* v___x_1185_; lean_object* v___x_1186_; lean_object* v___x_1187_; lean_object* v___x_1188_; lean_object* v___x_1189_; lean_object* v___x_1190_; lean_object* v___x_1191_; lean_object* v___x_1192_; lean_object* v___x_1193_; uint8_t v___x_1194_; 
v_S_1181_ = lean_ctor_get(v_T_1177_, 0);
v_b_1182_ = lean_ctor_get(v_S_1181_, 0);
v_P_1183_ = lean_ctor_get(v_b_1182_, 0);
v_w_1184_ = lean_ctor_get(v_b_1182_, 1);
v___x_1185_ = lean_unsigned_to_nat(256u);
v___x_1186_ = lean_nat_mul(v_P_1183_, v_w_1184_);
v___x_1187_ = lean_unsigned_to_nat(1u);
v___x_1188_ = lean_nat_add(v___x_1186_, v___x_1187_);
lean_dec(v___x_1186_);
v___x_1189_ = lean_nat_mul(v___x_1188_, v___x_1188_);
v___x_1190_ = lean_nat_mul(v___x_1185_, v___x_1189_);
lean_dec(v___x_1189_);
v___x_1191_ = lean_nat_div(v___x_1190_, v_R_1179_);
lean_dec(v___x_1190_);
v___x_1192_ = lean_nat_add(v___x_1191_, v___x_1187_);
lean_dec(v___x_1191_);
v___x_1193_ = l_List_range(v___x_1192_);
v___x_1194_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_partQ_spec__0(v_R_1179_, v_r_1180_, v___x_1188_, v_T_1177_, v_p_1178_, v___x_1193_);
lean_dec(v___x_1193_);
lean_dec(v___x_1188_);
return v___x_1194_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_partQ___boxed(lean_object* v_T_1195_, lean_object* v_p_1196_, lean_object* v_R_1197_, lean_object* v_r_1198_){
_start:
{
uint8_t v_res_1199_; lean_object* v_r_1200_; 
v_res_1199_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_partQ(v_T_1195_, v_p_1196_, v_R_1197_, v_r_1198_);
lean_dec(v_r_1198_);
lean_dec(v_R_1197_);
v_r_1200_ = lean_box(v_res_1199_);
return v_r_1200_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_even_spec__0(lean_object* v___x_1201_, lean_object* v_T_1202_, lean_object* v_x_1203_){
_start:
{
if (lean_obj_tag(v_x_1203_) == 0)
{
uint8_t v___x_1204_; 
v___x_1204_ = 1;
return v___x_1204_;
}
else
{
lean_object* v_head_1205_; lean_object* v_tail_1206_; lean_object* v___x_1207_; lean_object* v___x_1208_; lean_object* v___x_1209_; lean_object* v___x_1210_; lean_object* v_f_1211_; lean_object* v_q_1212_; lean_object* v___x_1213_; lean_object* v_f_1214_; lean_object* v_q_1215_; lean_object* v___x_1216_; uint8_t v___x_1217_; 
v_head_1205_ = lean_ctor_get(v_x_1203_, 0);
v_tail_1206_ = lean_ctor_get(v_x_1203_, 1);
v___x_1207_ = lean_unsigned_to_nat(1u);
v___x_1208_ = lean_nat_sub(v___x_1201_, v___x_1207_);
v___x_1209_ = lean_nat_sub(v___x_1208_, v_head_1205_);
lean_dec(v___x_1208_);
v___x_1210_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(v_T_1202_, v___x_1209_);
lean_dec(v___x_1209_);
v_f_1211_ = lean_ctor_get(v___x_1210_, 1);
lean_inc(v_f_1211_);
v_q_1212_ = lean_ctor_get(v___x_1210_, 2);
lean_inc(v_q_1212_);
lean_dec_ref(v___x_1210_);
v___x_1213_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_bend(v_T_1202_, v_head_1205_);
v_f_1214_ = lean_ctor_get(v___x_1213_, 1);
lean_inc(v_f_1214_);
v_q_1215_ = lean_ctor_get(v___x_1213_, 2);
lean_inc(v_q_1215_);
lean_dec_ref(v___x_1213_);
v___x_1216_ = lean_int_neg(v_f_1214_);
lean_dec(v_f_1214_);
v___x_1217_ = lean_int_dec_eq(v_f_1211_, v___x_1216_);
lean_dec(v___x_1216_);
lean_dec(v_f_1211_);
if (v___x_1217_ == 0)
{
lean_dec(v_q_1215_);
lean_dec(v_q_1212_);
return v___x_1217_;
}
else
{
lean_object* v___x_1218_; uint8_t v___x_1219_; 
v___x_1218_ = lean_int_neg(v_q_1215_);
lean_dec(v_q_1215_);
v___x_1219_ = lean_int_dec_eq(v_q_1212_, v___x_1218_);
lean_dec(v___x_1218_);
lean_dec(v_q_1212_);
if (v___x_1219_ == 0)
{
return v___x_1219_;
}
else
{
v_x_1203_ = v_tail_1206_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_even_spec__0___boxed(lean_object* v___x_1221_, lean_object* v_T_1222_, lean_object* v_x_1223_){
_start:
{
uint8_t v_res_1224_; lean_object* v_r_1225_; 
v_res_1224_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_even_spec__0(v___x_1221_, v_T_1222_, v_x_1223_);
lean_dec(v_x_1223_);
lean_dec_ref(v_T_1222_);
lean_dec(v___x_1221_);
v_r_1225_ = lean_box(v_res_1224_);
return v_r_1225_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_even(lean_object* v_T_1226_){
_start:
{
lean_object* v_S_1227_; uint8_t v___x_1228_; 
v_S_1227_ = lean_ctor_get(v_T_1226_, 0);
lean_inc_ref(v_S_1227_);
v___x_1228_ = lp_SqPack_SqPack_O1_Tangent_Shelf_even(v_S_1227_);
if (v___x_1228_ == 0)
{
lean_dec_ref(v_T_1226_);
return v___x_1228_;
}
else
{
lean_object* v_R_1229_; lean_object* v_count_1230_; lean_object* v___x_1231_; uint8_t v___x_1232_; 
v_R_1229_ = lean_ctor_get(v_S_1227_, 1);
v_count_1230_ = lean_ctor_get(v_R_1229_, 0);
lean_inc_n(v_count_1230_, 2);
v___x_1231_ = l_List_range(v_count_1230_);
v___x_1232_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf2_even_spec__0(v_count_1230_, v_T_1226_, v___x_1231_);
lean_dec(v___x_1231_);
lean_dec_ref(v_T_1226_);
lean_dec(v_count_1230_);
return v___x_1232_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_even___boxed(lean_object* v_T_1233_){
_start:
{
uint8_t v_res_1234_; lean_object* v_r_1235_; 
v_res_1234_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_even(v_T_1233_);
v_r_1235_ = lean_box(v_res_1234_);
return v_r_1235_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf2_ready(lean_object* v_T_1236_, lean_object* v_p_1237_, lean_object* v_d_1238_){
_start:
{
uint8_t v___x_1239_; 
lean_inc_ref(v_T_1236_);
v___x_1239_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_shape(v_T_1236_);
if (v___x_1239_ == 0)
{
lean_dec_ref(v_p_1237_);
lean_dec_ref(v_T_1236_);
return v___x_1239_;
}
else
{
uint8_t v___x_1240_; 
lean_inc_ref(v_T_1236_);
v___x_1240_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_even(v_T_1236_);
if (v___x_1240_ == 0)
{
lean_dec_ref(v_p_1237_);
lean_dec_ref(v_T_1236_);
return v___x_1240_;
}
else
{
lean_object* v_S_1241_; uint8_t v___x_1242_; 
v_S_1241_ = lean_ctor_get(v_T_1236_, 0);
lean_inc_ref_n(v_S_1241_, 2);
lean_dec_ref(v_T_1236_);
v___x_1242_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light(v_S_1241_, v_d_1238_);
if (v___x_1242_ == 0)
{
lean_dec_ref(v_S_1241_);
lean_dec_ref(v_p_1237_);
return v___x_1242_;
}
else
{
uint8_t v___x_1243_; 
v___x_1243_ = lp_SqPack_SqPack_O1_Tangent_Shelf_fits(v_S_1241_, v_p_1237_);
lean_dec_ref(v_S_1241_);
return v___x_1243_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_ready___boxed(lean_object* v_T_1244_, lean_object* v_p_1245_, lean_object* v_d_1246_){
_start:
{
uint8_t v_res_1247_; lean_object* v_r_1248_; 
v_res_1247_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_ready(v_T_1244_, v_p_1245_, v_d_1246_);
lean_dec(v_d_1246_);
v_r_1248_ = lean_box(v_res_1247_);
return v_r_1248_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Array_Basic_0__Array_mapMUnsafe_map___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__0(size_t v_sz_1249_, size_t v_i_1250_, lean_object* v_bs_1251_){
_start:
{
uint8_t v___x_1252_; 
v___x_1252_ = lean_usize_dec_lt(v_i_1250_, v_sz_1249_);
if (v___x_1252_ == 0)
{
return v_bs_1251_;
}
else
{
lean_object* v_v_1253_; lean_object* v_fst_1254_; lean_object* v___x_1255_; lean_object* v_bs_x27_1256_; size_t v___x_1257_; size_t v___x_1258_; lean_object* v___x_1259_; 
v_v_1253_ = lean_array_uget_borrowed(v_bs_1251_, v_i_1250_);
v_fst_1254_ = lean_ctor_get(v_v_1253_, 0);
lean_inc(v_fst_1254_);
v___x_1255_ = lean_unsigned_to_nat(0u);
v_bs_x27_1256_ = lean_array_uset(v_bs_1251_, v_i_1250_, v___x_1255_);
v___x_1257_ = ((size_t)1ULL);
v___x_1258_ = lean_usize_add(v_i_1250_, v___x_1257_);
v___x_1259_ = lean_array_uset(v_bs_x27_1256_, v_i_1250_, v_fst_1254_);
v_i_1250_ = v___x_1258_;
v_bs_1251_ = v___x_1259_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Array_Basic_0__Array_mapMUnsafe_map___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__0___boxed(lean_object* v_sz_1261_, lean_object* v_i_1262_, lean_object* v_bs_1263_){
_start:
{
size_t v_sz_boxed_1264_; size_t v_i_boxed_1265_; lean_object* v_res_1266_; 
v_sz_boxed_1264_ = lean_unbox_usize(v_sz_1261_);
lean_dec(v_sz_1261_);
v_i_boxed_1265_ = lean_unbox_usize(v_i_1262_);
lean_dec(v_i_1262_);
v_res_1266_ = lp_SqPack___private_Init_Data_Array_Basic_0__Array_mapMUnsafe_map___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__0(v_sz_boxed_1264_, v_i_boxed_1265_, v_bs_1263_);
return v_res_1266_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__2(lean_object* v_J_1267_, lean_object* v_steps_1268_, lean_object* v_a_1269_, lean_object* v_a_1270_){
_start:
{
if (lean_obj_tag(v_a_1269_) == 0)
{
lean_object* v___x_1271_; 
v___x_1271_ = l_List_reverse___redArg(v_a_1270_);
return v___x_1271_;
}
else
{
lean_object* v_head_1272_; lean_object* v_tail_1273_; lean_object* v___x_1275_; uint8_t v_isShared_1276_; uint8_t v_isSharedCheck_1290_; 
v_head_1272_ = lean_ctor_get(v_a_1269_, 0);
v_tail_1273_ = lean_ctor_get(v_a_1269_, 1);
v_isSharedCheck_1290_ = !lean_is_exclusive(v_a_1269_);
if (v_isSharedCheck_1290_ == 0)
{
v___x_1275_ = v_a_1269_;
v_isShared_1276_ = v_isSharedCheck_1290_;
goto v_resetjp_1274_;
}
else
{
lean_inc(v_tail_1273_);
lean_inc(v_head_1272_);
lean_dec(v_a_1269_);
v___x_1275_ = lean_box(0);
v_isShared_1276_ = v_isSharedCheck_1290_;
goto v_resetjp_1274_;
}
v_resetjp_1274_:
{
lean_object* v_snd_1278_; lean_object* v___x_1283_; lean_object* v___x_1284_; uint8_t v___x_1285_; 
v___x_1283_ = lean_nat_mod(v_head_1272_, v_J_1267_);
lean_dec(v_head_1272_);
v___x_1284_ = lean_array_get_size(v_steps_1268_);
v___x_1285_ = lean_nat_dec_lt(v___x_1283_, v___x_1284_);
if (v___x_1285_ == 0)
{
lean_object* v___x_1286_; 
lean_dec(v___x_1283_);
v___x_1286_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0);
v_snd_1278_ = v___x_1286_;
goto v___jp_1277_;
}
else
{
lean_object* v___x_1287_; lean_object* v_snd_1288_; lean_object* v_snd_1289_; 
v___x_1287_ = lean_array_fget_borrowed(v_steps_1268_, v___x_1283_);
lean_dec(v___x_1283_);
v_snd_1288_ = lean_ctor_get(v___x_1287_, 1);
v_snd_1289_ = lean_ctor_get(v_snd_1288_, 1);
lean_inc(v_snd_1289_);
v_snd_1278_ = v_snd_1289_;
goto v___jp_1277_;
}
v___jp_1277_:
{
lean_object* v___x_1280_; 
if (v_isShared_1276_ == 0)
{
lean_ctor_set(v___x_1275_, 1, v_a_1270_);
lean_ctor_set(v___x_1275_, 0, v_snd_1278_);
v___x_1280_ = v___x_1275_;
goto v_reusejp_1279_;
}
else
{
lean_object* v_reuseFailAlloc_1282_; 
v_reuseFailAlloc_1282_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1282_, 0, v_snd_1278_);
lean_ctor_set(v_reuseFailAlloc_1282_, 1, v_a_1270_);
v___x_1280_ = v_reuseFailAlloc_1282_;
goto v_reusejp_1279_;
}
v_reusejp_1279_:
{
v_a_1269_ = v_tail_1273_;
v_a_1270_ = v___x_1280_;
goto _start;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__2___boxed(lean_object* v_J_1291_, lean_object* v_steps_1292_, lean_object* v_a_1293_, lean_object* v_a_1294_){
_start:
{
lean_object* v_res_1295_; 
v_res_1295_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__2(v_J_1291_, v_steps_1292_, v_a_1293_, v_a_1294_);
lean_dec_ref(v_steps_1292_);
lean_dec(v_J_1291_);
return v_res_1295_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__1(lean_object* v_J_1296_, lean_object* v_steps_1297_, lean_object* v_a_1298_, lean_object* v_a_1299_){
_start:
{
if (lean_obj_tag(v_a_1298_) == 0)
{
lean_object* v___x_1300_; 
v___x_1300_ = l_List_reverse___redArg(v_a_1299_);
return v___x_1300_;
}
else
{
lean_object* v_head_1301_; lean_object* v_tail_1302_; lean_object* v___x_1304_; uint8_t v_isShared_1305_; uint8_t v_isSharedCheck_1319_; 
v_head_1301_ = lean_ctor_get(v_a_1298_, 0);
v_tail_1302_ = lean_ctor_get(v_a_1298_, 1);
v_isSharedCheck_1319_ = !lean_is_exclusive(v_a_1298_);
if (v_isSharedCheck_1319_ == 0)
{
v___x_1304_ = v_a_1298_;
v_isShared_1305_ = v_isSharedCheck_1319_;
goto v_resetjp_1303_;
}
else
{
lean_inc(v_tail_1302_);
lean_inc(v_head_1301_);
lean_dec(v_a_1298_);
v___x_1304_ = lean_box(0);
v_isShared_1305_ = v_isSharedCheck_1319_;
goto v_resetjp_1303_;
}
v_resetjp_1303_:
{
lean_object* v_fst_1307_; lean_object* v___x_1312_; lean_object* v___x_1313_; uint8_t v___x_1314_; 
v___x_1312_ = lean_nat_mod(v_head_1301_, v_J_1296_);
lean_dec(v_head_1301_);
v___x_1313_ = lean_array_get_size(v_steps_1297_);
v___x_1314_ = lean_nat_dec_lt(v___x_1312_, v___x_1313_);
if (v___x_1314_ == 0)
{
lean_object* v___x_1315_; 
lean_dec(v___x_1312_);
v___x_1315_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0, &lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Bend_F0___closed__0);
v_fst_1307_ = v___x_1315_;
goto v___jp_1306_;
}
else
{
lean_object* v___x_1316_; lean_object* v_snd_1317_; lean_object* v_fst_1318_; 
v___x_1316_ = lean_array_fget_borrowed(v_steps_1297_, v___x_1312_);
lean_dec(v___x_1312_);
v_snd_1317_ = lean_ctor_get(v___x_1316_, 1);
v_fst_1318_ = lean_ctor_get(v_snd_1317_, 0);
lean_inc(v_fst_1318_);
v_fst_1307_ = v_fst_1318_;
goto v___jp_1306_;
}
v___jp_1306_:
{
lean_object* v___x_1309_; 
if (v_isShared_1305_ == 0)
{
lean_ctor_set(v___x_1304_, 1, v_a_1299_);
lean_ctor_set(v___x_1304_, 0, v_fst_1307_);
v___x_1309_ = v___x_1304_;
goto v_reusejp_1308_;
}
else
{
lean_object* v_reuseFailAlloc_1311_; 
v_reuseFailAlloc_1311_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1311_, 0, v_fst_1307_);
lean_ctor_set(v_reuseFailAlloc_1311_, 1, v_a_1299_);
v___x_1309_ = v_reuseFailAlloc_1311_;
goto v_reusejp_1308_;
}
v_reusejp_1308_:
{
v_a_1298_ = v_tail_1302_;
v_a_1299_ = v___x_1309_;
goto _start;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__1___boxed(lean_object* v_J_1320_, lean_object* v_steps_1321_, lean_object* v_a_1322_, lean_object* v_a_1323_){
_start:
{
lean_object* v_res_1324_; 
v_res_1324_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__1(v_J_1320_, v_steps_1321_, v_a_1322_, v_a_1323_);
lean_dec_ref(v_steps_1321_);
lean_dec(v_J_1320_);
return v_res_1324_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_ofRaw(lean_object* v_P_1325_, lean_object* v_w_1326_, lean_object* v_one_1327_, lean_object* v_ray_1328_, lean_object* v_M_1329_, lean_object* v_steps_1330_, lean_object* v_raw_1331_){
_start:
{
lean_object* v_J_1332_; lean_object* v___x_1333_; lean_object* v___x_1334_; lean_object* v_n_1335_; size_t v_sz_1336_; size_t v___x_1337_; lean_object* v___x_1338_; lean_object* v___x_1339_; lean_object* v___x_1340_; lean_object* v___x_1341_; lean_object* v___x_1342_; lean_object* v___x_1343_; lean_object* v___x_1344_; lean_object* v___x_1345_; lean_object* v___x_1346_; 
v_J_1332_ = lean_array_get_size(v_steps_1330_);
v___x_1333_ = lean_unsigned_to_nat(1u);
v___x_1334_ = lean_nat_sub(v_w_1326_, v___x_1333_);
v_n_1335_ = lean_nat_mul(v_J_1332_, v___x_1334_);
lean_dec(v___x_1334_);
v_sz_1336_ = lean_array_size(v_steps_1330_);
v___x_1337_ = ((size_t)0ULL);
lean_inc_ref(v_steps_1330_);
v___x_1338_ = lp_SqPack___private_Init_Data_Array_Basic_0__Array_mapMUnsafe_map___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__0(v_sz_1336_, v___x_1337_, v_steps_1330_);
v___x_1339_ = lp_SqPack_SqPack_O1_Tangent_Shelf_ofRaw(v_P_1325_, v_w_1326_, v_one_1327_, v_M_1329_, v___x_1338_, v_raw_1331_);
lean_dec_ref(v___x_1338_);
v___x_1340_ = l_List_range(v_n_1335_);
v___x_1341_ = lean_box(0);
lean_inc(v___x_1340_);
v___x_1342_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__1(v_J_1332_, v_steps_1330_, v___x_1340_, v___x_1341_);
v___x_1343_ = lean_array_mk(v___x_1342_);
v___x_1344_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf2_ofRaw_spec__2(v_J_1332_, v_steps_1330_, v___x_1340_, v___x_1341_);
lean_dec_ref(v_steps_1330_);
v___x_1345_ = lean_array_mk(v___x_1344_);
v___x_1346_ = lean_alloc_ctor(0, 4, 0);
lean_ctor_set(v___x_1346_, 0, v___x_1339_);
lean_ctor_set(v___x_1346_, 1, v_ray_1328_);
lean_ctor_set(v___x_1346_, 2, v___x_1343_);
lean_ctor_set(v___x_1346_, 3, v___x_1345_);
return v___x_1346_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf2_ofRaw___boxed(lean_object* v_P_1347_, lean_object* v_w_1348_, lean_object* v_one_1349_, lean_object* v_ray_1350_, lean_object* v_M_1351_, lean_object* v_steps_1352_, lean_object* v_raw_1353_){
_start:
{
lean_object* v_res_1354_; 
v_res_1354_ = lp_SqPack_SqPack_O1_Tangent_Shelf2_ofRaw(v_P_1347_, v_w_1348_, v_one_1349_, v_ray_1350_, v_M_1351_, v_steps_1352_, v_raw_1353_);
lean_dec(v_raw_1353_);
return v_res_1354_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_SqPack_SqPack_O1_SelectorData(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_SqPack_SqPack_O1_SelectorRayCore(uint8_t builtin) {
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
res = initialize_SqPack_SqPack_O1_SelectorData(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
