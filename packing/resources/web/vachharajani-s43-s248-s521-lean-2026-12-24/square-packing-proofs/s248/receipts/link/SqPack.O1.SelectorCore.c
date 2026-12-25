// Lean compiler output
// Module: SqPack.O1.SelectorCore
// Imports: public import Init public meta import Init public import SqPack.O1.TanCore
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
lean_object* lean_int_mul(lean_object*, lean_object*);
lean_object* lean_int_sub(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_flatZ(lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t lean_int_dec_le(lean_object*, lean_object*);
lean_object* lean_int_add(lean_object*, lean_object*);
lean_object* lean_int_ediv(lean_object*, lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* lean_int_neg(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_bendZ(lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_mass(lean_object*, lean_object*, lean_object*);
lean_object* lean_nat_mul(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_total(lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* l_List_reverse___redArg(lean_object*);
lean_object* lean_array_get_size(lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Board_half(lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_sees(lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_gapZ(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_cut(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t lean_int_dec_lt(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_turnOf(lean_object*, lean_object*);
lean_object* l_Int_toNat(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_root(lean_object*);
lean_object* lean_nat_div(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Turn_ok(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* l_List_range_x27TR_go(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_pickOf___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_picksOf(lean_object*, lean_object*);
uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_highZ(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_lineSum(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_pick(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start(lean_object*, lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Board_shape(lean_object*);
uint8_t lp_SqPack_SqPack_O1_Tangent_Lines_good(lean_object*);
lean_object* l_List_range(lean_object*);
lean_object* lean_nat_shiftr(lean_object*, lean_object*);
lean_object* lp_SqPack_SqPack_O1_Tangent_axes(uint8_t, lean_object*, lean_object*);
lean_object* l_List_get_x3fInternal___redArg(lean_object*, lean_object*);
lean_object* lean_nat_mod(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_invZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_invZ___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_invZ___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_invZ___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_invZ___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_invZ___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_invZ___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_invZ___closed__3;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_invZ___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_invZ___closed__4;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_invZ___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_invZ___closed__5;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_invZ(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_invZ___boxed(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_sideZ(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_sideZ___boxed(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_diagZ(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_diagZ___boxed(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_steepZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_steepZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_farZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_farZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_metZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_metZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_height(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_height___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_shift(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_shift___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_shape(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_shape___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_span(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_span___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_use(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_use___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf_list_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf_list_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_list(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_list___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__0(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__0___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__1(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__1___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__4(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__4___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__2(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__2___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__10(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__10___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__3(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__3___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__7(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__7___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__5(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__5___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__14(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__14___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__6(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__6___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__0 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__0_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__1___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__1 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__1_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__4___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__2 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__2_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__2___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__3 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__3_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__10___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__4 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__4_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__3___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__5 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__5_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__7___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__6 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__6_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__7_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__5___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__7 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__7_value;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_bound(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_midC(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_midC___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_solve(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_solve___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_task(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_task___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_part_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_part_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_part(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_part___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__2___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3_spec__4(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3_spec__4___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1_spec__1(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1_spec__1___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_even(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_even___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__1(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__2(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__2___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__3(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__4(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__4___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__5(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__5___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__6(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__6___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__7(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__7___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_light(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___boxed(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__1;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_fits(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_fits___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_ready(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_ready___boxed(lean_object*, lean_object*, lean_object*);
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__0(void){
_start:
{
lean_object* v___x_1_; 
v___x_1_ = lean_cstr_to_nat("237684487542793012780631851008");
return v___x_1_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__1(void){
_start:
{
lean_object* v___x_2_; lean_object* v___x_3_; 
v___x_2_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_invZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_invZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__0);
v___x_3_ = lean_nat_to_int(v___x_2_);
return v___x_3_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__2(void){
_start:
{
lean_object* v___x_4_; lean_object* v___x_5_; 
v___x_4_ = lean_cstr_to_nat("72057594037927936");
v___x_5_ = lean_nat_to_int(v___x_4_);
return v___x_5_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__3(void){
_start:
{
lean_object* v___x_6_; 
v___x_6_ = lean_cstr_to_nat("73786976294838206464");
return v___x_6_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__4(void){
_start:
{
lean_object* v___x_7_; lean_object* v___x_8_; 
v___x_7_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_invZ___closed__3, &lp_SqPack_SqPack_O1_Tangent_invZ___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__3);
v___x_8_ = lean_nat_to_int(v___x_7_);
return v___x_8_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__5(void){
_start:
{
lean_object* v___x_9_; lean_object* v___x_10_; 
v___x_9_ = lean_unsigned_to_nat(2097152u);
v___x_10_ = lean_nat_to_int(v___x_9_);
return v___x_10_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_invZ(lean_object* v_c_11_, lean_object* v_m_12_){
_start:
{
lean_object* v___x_13_; lean_object* v___x_14_; lean_object* v___x_15_; lean_object* v___x_16_; lean_object* v___x_17_; lean_object* v___x_18_; lean_object* v___x_19_; lean_object* v___x_20_; lean_object* v___x_21_; lean_object* v___x_22_; lean_object* v___x_23_; lean_object* v___x_24_; 
v___x_13_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_invZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_invZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__1);
v___x_14_ = lean_int_mul(v_c_11_, v_c_11_);
v___x_15_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_invZ___closed__2, &lp_SqPack_SqPack_O1_Tangent_invZ___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__2);
v___x_16_ = lean_int_mul(v_m_12_, v_m_12_);
v___x_17_ = lean_int_add(v___x_15_, v___x_16_);
lean_dec(v___x_16_);
v___x_18_ = lean_int_mul(v___x_14_, v___x_17_);
lean_dec(v___x_17_);
lean_dec(v___x_14_);
v___x_19_ = lean_int_sub(v___x_13_, v___x_18_);
lean_dec(v___x_18_);
v___x_20_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_invZ___closed__4, &lp_SqPack_SqPack_O1_Tangent_invZ___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__4);
v___x_21_ = lean_int_ediv(v___x_19_, v___x_20_);
lean_dec(v___x_19_);
v___x_22_ = lean_int_mul(v_c_11_, v___x_21_);
lean_dec(v___x_21_);
v___x_23_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_invZ___closed__5, &lp_SqPack_SqPack_O1_Tangent_invZ___closed__5_once, _init_lp_SqPack_SqPack_O1_Tangent_invZ___closed__5);
v___x_24_ = lean_int_ediv(v___x_22_, v___x_23_);
lean_dec(v___x_22_);
return v___x_24_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_invZ___boxed(lean_object* v_c_25_, lean_object* v_m_26_){
_start:
{
lean_object* v_res_27_; 
v_res_27_ = lp_SqPack_SqPack_O1_Tangent_invZ(v_c_25_, v_m_26_);
lean_dec(v_m_26_);
lean_dec(v_c_25_);
return v_res_27_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0(void){
_start:
{
lean_object* v___x_28_; lean_object* v___x_29_; 
v___x_28_ = lean_unsigned_to_nat(268435456u);
v___x_29_ = lean_nat_to_int(v___x_28_);
return v___x_29_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_sideZ(lean_object* v_h_30_, lean_object* v_c_31_, lean_object* v_m_32_){
_start:
{
lean_object* v___x_33_; lean_object* v___x_34_; lean_object* v___x_35_; lean_object* v___x_36_; lean_object* v___x_37_; lean_object* v___x_38_; 
v___x_33_ = lp_SqPack_SqPack_O1_Tangent_invZ(v_c_31_, v_m_32_);
v___x_34_ = lean_int_mul(v_h_30_, v___x_33_);
lean_dec(v___x_33_);
v___x_35_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0);
v___x_36_ = lean_int_add(v___x_35_, v_m_32_);
v___x_37_ = lean_int_mul(v___x_34_, v___x_36_);
lean_dec(v___x_36_);
lean_dec(v___x_34_);
v___x_38_ = lean_int_ediv(v___x_37_, v___x_35_);
lean_dec(v___x_37_);
return v___x_38_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_sideZ___boxed(lean_object* v_h_39_, lean_object* v_c_40_, lean_object* v_m_41_){
_start:
{
lean_object* v_res_42_; 
v_res_42_ = lp_SqPack_SqPack_O1_Tangent_sideZ(v_h_39_, v_c_40_, v_m_41_);
lean_dec(v_m_41_);
lean_dec(v_c_40_);
lean_dec(v_h_39_);
return v_res_42_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0(void){
_start:
{
lean_object* v___x_43_; lean_object* v___x_44_; 
v___x_43_ = lean_unsigned_to_nat(2u);
v___x_44_ = lean_nat_to_int(v___x_43_);
return v___x_44_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_diagZ(lean_object* v_h_45_, lean_object* v_c_46_, lean_object* v_m_47_){
_start:
{
lean_object* v___x_48_; lean_object* v___x_49_; lean_object* v___x_50_; lean_object* v___x_51_; 
v___x_48_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0);
v___x_49_ = lean_int_mul(v___x_48_, v_h_45_);
v___x_50_ = lp_SqPack_SqPack_O1_Tangent_invZ(v_c_46_, v_m_47_);
v___x_51_ = lean_int_mul(v___x_49_, v___x_50_);
lean_dec(v___x_50_);
lean_dec(v___x_49_);
return v___x_51_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_diagZ___boxed(lean_object* v_h_52_, lean_object* v_c_53_, lean_object* v_m_54_){
_start:
{
lean_object* v_res_55_; 
v_res_55_ = lp_SqPack_SqPack_O1_Tangent_diagZ(v_h_52_, v_c_53_, v_m_54_);
lean_dec(v_m_54_);
lean_dec(v_c_53_);
lean_dec(v_h_52_);
return v_res_55_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0(void){
_start:
{
lean_object* v___x_56_; lean_object* v___x_57_; 
v___x_56_ = lean_unsigned_to_nat(0u);
v___x_57_ = lean_nat_to_int(v___x_56_);
return v___x_57_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1(void){
_start:
{
lean_object* v___x_58_; lean_object* v___x_59_; 
v___x_58_ = lean_unsigned_to_nat(1073741824u);
v___x_59_ = lean_nat_to_int(v___x_58_);
return v___x_59_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_steepZ(lean_object* v_h_60_, lean_object* v_t_61_, lean_object* v_m_62_, lean_object* v_m_x27_63_, lean_object* v_o_64_){
_start:
{
lean_object* v_C_65_; lean_object* v_S_66_; lean_object* v___x_67_; lean_object* v_d_68_; lean_object* v___x_69_; lean_object* v___x_70_; uint8_t v___x_71_; 
v_C_65_ = lean_ctor_get(v_t_61_, 2);
v_S_66_ = lean_ctor_get(v_t_61_, 3);
v___x_67_ = lean_int_mul(v_h_60_, v_C_65_);
v_d_68_ = lean_int_sub(v___x_67_, v_o_64_);
lean_dec(v___x_67_);
v___x_69_ = lean_int_mul(v_h_60_, v_S_66_);
v___x_70_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0);
v___x_71_ = lean_int_dec_le(v_d_68_, v___x_70_);
if (v___x_71_ == 0)
{
lean_object* v___x_72_; lean_object* v___x_73_; lean_object* v___x_74_; lean_object* v___x_75_; lean_object* v___x_76_; lean_object* v___x_77_; lean_object* v___x_78_; 
v___x_72_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_73_ = lean_int_mul(v_d_68_, v___x_72_);
lean_dec(v_d_68_);
v___x_74_ = lean_int_mul(v___x_73_, v_m_x27_63_);
lean_dec(v___x_73_);
v___x_75_ = lean_int_add(v_m_62_, v_m_x27_63_);
v___x_76_ = lean_int_mul(v___x_75_, v___x_75_);
lean_dec(v___x_75_);
v___x_77_ = lean_int_ediv(v___x_74_, v___x_76_);
lean_dec(v___x_76_);
lean_dec(v___x_74_);
v___x_78_ = lean_int_add(v___x_69_, v___x_77_);
lean_dec(v___x_77_);
lean_dec(v___x_69_);
return v___x_78_;
}
else
{
lean_object* v___x_79_; lean_object* v___x_80_; lean_object* v___x_81_; lean_object* v___x_82_; 
v___x_79_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0);
v___x_80_ = lean_int_mul(v_d_68_, v___x_79_);
lean_dec(v_d_68_);
v___x_81_ = lean_int_ediv(v___x_80_, v_m_62_);
lean_dec(v___x_80_);
v___x_82_ = lean_int_add(v___x_69_, v___x_81_);
lean_dec(v___x_81_);
lean_dec(v___x_69_);
return v___x_82_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_steepZ___boxed(lean_object* v_h_83_, lean_object* v_t_84_, lean_object* v_m_85_, lean_object* v_m_x27_86_, lean_object* v_o_87_){
_start:
{
lean_object* v_res_88_; 
v_res_88_ = lp_SqPack_SqPack_O1_Tangent_steepZ(v_h_83_, v_t_84_, v_m_85_, v_m_x27_86_, v_o_87_);
lean_dec(v_o_87_);
lean_dec(v_m_x27_86_);
lean_dec(v_m_85_);
lean_dec_ref(v_t_84_);
lean_dec(v_h_83_);
return v_res_88_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0(void){
_start:
{
lean_object* v___x_89_; lean_object* v___x_90_; 
v___x_89_ = lean_unsigned_to_nat(16384u);
v___x_90_ = lean_nat_to_int(v___x_89_);
return v___x_90_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ(lean_object* v_A_91_, lean_object* v_h_92_, lean_object* v_t_93_, lean_object* v_m_94_, lean_object* v_m_x27_95_, lean_object* v_n_96_, lean_object* v_side_97_, lean_object* v_v_98_, lean_object* v_e_99_){
_start:
{
uint8_t v_kind_100_; 
v_kind_100_ = lean_ctor_get_uint8(v_A_91_, sizeof(void*)*1);
switch(v_kind_100_)
{
case 0:
{
lean_object* v___x_101_; lean_object* v___x_102_; lean_object* v___x_103_; lean_object* v___x_104_; lean_object* v___x_105_; lean_object* v___x_106_; lean_object* v___x_107_; lean_object* v___x_108_; lean_object* v___x_109_; lean_object* v___x_110_; uint8_t v___x_111_; 
v___x_101_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_102_ = lean_int_mul(v_n_96_, v___x_101_);
v___x_103_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0);
v___x_104_ = lean_int_mul(v_v_98_, v___x_103_);
v___x_105_ = lean_int_sub(v___x_102_, v___x_104_);
lean_dec(v___x_104_);
lean_dec(v___x_102_);
v___x_106_ = lean_int_mul(v_side_97_, v___x_105_);
lean_dec(v___x_105_);
v___x_107_ = lean_int_sub(v___x_106_, v_e_99_);
v___x_108_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_92_, v_t_93_, v_m_94_, v___x_107_);
lean_dec(v___x_107_);
v___x_109_ = lp_SqPack_SqPack_O1_Tangent_steepZ(v_h_92_, v_t_93_, v_m_94_, v_m_x27_95_, v___x_106_);
lean_dec(v___x_106_);
v___x_110_ = lean_int_add(v___x_109_, v_e_99_);
lean_dec(v___x_109_);
v___x_111_ = lean_int_dec_le(v___x_108_, v___x_110_);
if (v___x_111_ == 0)
{
lean_dec(v___x_108_);
return v___x_110_;
}
else
{
lean_dec(v___x_110_);
return v___x_108_;
}
}
case 1:
{
lean_object* v_base_112_; lean_object* v___x_113_; lean_object* v___x_114_; lean_object* v___x_115_; uint8_t v___x_116_; 
v_base_112_ = lean_ctor_get(v_A_91_, 0);
v___x_113_ = lean_int_sub(v_n_96_, v_base_112_);
v___x_114_ = lean_int_sub(v___x_113_, v_h_92_);
lean_dec(v___x_113_);
v___x_115_ = lean_int_mul(v_side_97_, v___x_114_);
lean_dec(v___x_114_);
v___x_116_ = lean_int_dec_eq(v___x_115_, v_h_92_);
if (v___x_116_ == 0)
{
lean_object* v___x_117_; lean_object* v___x_118_; lean_object* v___x_119_; lean_object* v___x_120_; lean_object* v___x_121_; lean_object* v___x_122_; lean_object* v___x_123_; lean_object* v___x_124_; 
v___x_117_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_118_ = lean_int_mul(v___x_115_, v___x_117_);
lean_dec(v___x_115_);
v___x_119_ = lean_int_sub(v___x_118_, v_e_99_);
lean_dec(v___x_118_);
v___x_120_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_92_, v_t_93_, v_m_94_, v___x_119_);
lean_dec(v___x_119_);
v___x_121_ = lean_int_neg(v_side_97_);
v___x_122_ = lean_int_mul(v___x_121_, v_v_98_);
lean_dec(v___x_121_);
v___x_123_ = lp_SqPack_SqPack_O1_Tangent_bendZ(v_m_94_, v_m_x27_95_, v___x_122_);
lean_dec(v___x_122_);
v___x_124_ = lean_int_add(v___x_120_, v___x_123_);
lean_dec(v___x_123_);
lean_dec(v___x_120_);
return v___x_124_;
}
else
{
lean_object* v_lam_125_; lean_object* v___x_126_; lean_object* v___x_127_; lean_object* v___x_128_; lean_object* v___x_129_; lean_object* v___x_130_; lean_object* v___x_131_; lean_object* v___x_132_; lean_object* v___x_133_; lean_object* v___x_134_; lean_object* v___x_135_; lean_object* v___x_136_; lean_object* v___x_137_; lean_object* v___x_138_; lean_object* v___x_139_; lean_object* v___x_140_; lean_object* v___x_141_; uint8_t v___x_142_; 
v_lam_125_ = lean_ctor_get(v_t_93_, 4);
v___x_126_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_127_ = lean_int_mul(v___x_115_, v___x_126_);
lean_dec(v___x_115_);
v___x_128_ = lean_int_sub(v___x_127_, v_e_99_);
lean_dec(v___x_127_);
v___x_129_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_92_, v_t_93_, v_m_94_, v___x_128_);
lean_dec(v___x_128_);
v___x_130_ = lean_int_neg(v_side_97_);
v___x_131_ = lean_int_mul(v___x_130_, v_v_98_);
lean_dec(v___x_130_);
v___x_132_ = lp_SqPack_SqPack_O1_Tangent_bendZ(v_m_94_, v_m_x27_95_, v___x_131_);
v___x_133_ = lean_int_add(v___x_129_, v___x_132_);
lean_dec(v___x_132_);
lean_dec(v___x_129_);
v___x_134_ = lean_int_mul(v_h_92_, v_lam_125_);
v___x_135_ = lean_int_mul(v___x_134_, v_m_94_);
lean_dec(v___x_134_);
v___x_136_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_sideZ___closed__0);
v___x_137_ = lean_int_ediv(v___x_135_, v___x_136_);
lean_dec(v___x_135_);
v___x_138_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0);
v___x_139_ = lean_int_mul(v___x_131_, v___x_138_);
lean_dec(v___x_131_);
v___x_140_ = lean_int_sub(v___x_137_, v___x_139_);
lean_dec(v___x_139_);
lean_dec(v___x_137_);
v___x_141_ = lean_int_add(v___x_140_, v_e_99_);
lean_dec(v___x_140_);
v___x_142_ = lean_int_dec_le(v___x_133_, v___x_141_);
if (v___x_142_ == 0)
{
lean_dec(v___x_133_);
return v___x_141_;
}
else
{
lean_dec(v___x_141_);
return v___x_133_;
}
}
}
default: 
{
lean_object* v_base_143_; lean_object* v___x_144_; lean_object* v___x_145_; lean_object* v___x_146_; lean_object* v___x_147_; lean_object* v___x_148_; lean_object* v___x_149_; lean_object* v___x_150_; lean_object* v___x_151_; lean_object* v___x_152_; lean_object* v___x_153_; 
v_base_143_ = lean_ctor_get(v_A_91_, 0);
v___x_144_ = lean_int_sub(v_n_96_, v_base_143_);
v___x_145_ = lean_int_sub(v___x_144_, v_h_92_);
lean_dec(v___x_144_);
v___x_146_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_147_ = lean_int_mul(v___x_145_, v___x_146_);
lean_dec(v___x_145_);
v___x_148_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0);
v___x_149_ = lean_int_mul(v_v_98_, v___x_148_);
v___x_150_ = lean_int_sub(v___x_147_, v___x_149_);
lean_dec(v___x_149_);
lean_dec(v___x_147_);
v___x_151_ = lean_int_mul(v_side_97_, v___x_150_);
lean_dec(v___x_150_);
v___x_152_ = lean_int_sub(v___x_151_, v_e_99_);
lean_dec(v___x_151_);
v___x_153_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_92_, v_t_93_, v_m_94_, v___x_152_);
lean_dec(v___x_152_);
return v___x_153_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___boxed(lean_object* v_A_154_, lean_object* v_h_155_, lean_object* v_t_156_, lean_object* v_m_157_, lean_object* v_m_x27_158_, lean_object* v_n_159_, lean_object* v_side_160_, lean_object* v_v_161_, lean_object* v_e_162_){
_start:
{
lean_object* v_res_163_; 
v_res_163_ = lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ(v_A_154_, v_h_155_, v_t_156_, v_m_157_, v_m_x27_158_, v_n_159_, v_side_160_, v_v_161_, v_e_162_);
lean_dec(v_e_162_);
lean_dec(v_v_161_);
lean_dec(v_side_160_);
lean_dec(v_n_159_);
lean_dec(v_m_x27_158_);
lean_dec(v_m_157_);
lean_dec_ref(v_t_156_);
lean_dec(v_h_155_);
lean_dec_ref(v_A_154_);
return v_res_163_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_farZ(lean_object* v_A_164_, lean_object* v_h_165_, lean_object* v_m_166_, lean_object* v_n_167_, lean_object* v_side_168_, lean_object* v_v_169_, lean_object* v_e_170_){
_start:
{
uint8_t v_kind_171_; 
v_kind_171_ = lean_ctor_get_uint8(v_A_164_, sizeof(void*)*1);
switch(v_kind_171_)
{
case 0:
{
lean_object* v___x_172_; lean_object* v___x_173_; lean_object* v___x_174_; lean_object* v___x_175_; lean_object* v___x_176_; lean_object* v___x_177_; lean_object* v___x_178_; lean_object* v___x_179_; uint8_t v___x_180_; 
v___x_172_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_173_ = lean_int_mul(v_n_167_, v___x_172_);
v___x_174_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0);
v___x_175_ = lean_int_mul(v_v_169_, v___x_174_);
v___x_176_ = lean_int_sub(v___x_173_, v___x_175_);
lean_dec(v___x_175_);
lean_dec(v___x_173_);
v___x_177_ = lean_int_mul(v_side_168_, v___x_176_);
lean_dec(v___x_176_);
v___x_178_ = lean_int_sub(v___x_177_, v_e_170_);
lean_dec(v___x_177_);
v___x_179_ = lean_int_neg(v___x_178_);
v___x_180_ = lean_int_dec_le(v___x_178_, v___x_179_);
if (v___x_180_ == 0)
{
lean_dec(v___x_179_);
return v___x_178_;
}
else
{
lean_dec(v___x_178_);
return v___x_179_;
}
}
case 1:
{
lean_object* v_base_181_; lean_object* v___x_182_; lean_object* v___x_183_; lean_object* v___x_184_; lean_object* v___x_185_; lean_object* v___x_186_; lean_object* v___x_187_; lean_object* v___x_188_; lean_object* v___x_189_; lean_object* v___x_190_; lean_object* v___x_191_; lean_object* v___x_192_; lean_object* v___x_193_; lean_object* v___x_194_; lean_object* v___x_195_; lean_object* v___x_196_; lean_object* v___x_197_; uint8_t v___x_198_; 
v_base_181_ = lean_ctor_get(v_A_164_, 0);
v___x_182_ = lean_int_sub(v_n_167_, v_base_181_);
v___x_183_ = lean_int_sub(v___x_182_, v_h_165_);
lean_dec(v___x_182_);
v___x_184_ = lean_int_mul(v_side_168_, v___x_183_);
lean_dec(v___x_183_);
v___x_185_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_186_ = lean_int_mul(v___x_184_, v___x_185_);
lean_dec(v___x_184_);
v___x_187_ = lean_int_sub(v___x_186_, v_e_170_);
lean_dec(v___x_186_);
v___x_188_ = lean_int_neg(v_side_168_);
v___x_189_ = lean_int_mul(v___x_188_, v_v_169_);
lean_dec(v___x_188_);
v___x_190_ = lean_int_mul(v___x_189_, v_m_166_);
lean_dec(v___x_189_);
v___x_191_ = lean_int_neg(v___x_190_);
v___x_192_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0);
v___x_193_ = lean_int_ediv(v___x_191_, v___x_192_);
lean_dec(v___x_191_);
v___x_194_ = lean_int_sub(v___x_187_, v___x_193_);
lean_dec(v___x_193_);
v___x_195_ = lean_int_ediv(v___x_190_, v___x_192_);
lean_dec(v___x_190_);
v___x_196_ = lean_int_add(v___x_187_, v___x_195_);
lean_dec(v___x_195_);
lean_dec(v___x_187_);
v___x_197_ = lean_int_neg(v___x_196_);
lean_dec(v___x_196_);
v___x_198_ = lean_int_dec_le(v___x_194_, v___x_197_);
if (v___x_198_ == 0)
{
lean_dec(v___x_197_);
return v___x_194_;
}
else
{
lean_dec(v___x_194_);
return v___x_197_;
}
}
default: 
{
lean_object* v_base_199_; lean_object* v___x_200_; lean_object* v___x_201_; lean_object* v___x_202_; lean_object* v___x_203_; lean_object* v___x_204_; lean_object* v___x_205_; lean_object* v___x_206_; lean_object* v___x_207_; lean_object* v___x_208_; lean_object* v___x_209_; uint8_t v___x_210_; 
v_base_199_ = lean_ctor_get(v_A_164_, 0);
v___x_200_ = lean_int_sub(v_n_167_, v_base_199_);
v___x_201_ = lean_int_sub(v___x_200_, v_h_165_);
lean_dec(v___x_200_);
v___x_202_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_203_ = lean_int_mul(v___x_201_, v___x_202_);
lean_dec(v___x_201_);
v___x_204_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0);
v___x_205_ = lean_int_mul(v_v_169_, v___x_204_);
v___x_206_ = lean_int_sub(v___x_203_, v___x_205_);
lean_dec(v___x_205_);
lean_dec(v___x_203_);
v___x_207_ = lean_int_mul(v_side_168_, v___x_206_);
lean_dec(v___x_206_);
v___x_208_ = lean_int_sub(v___x_207_, v_e_170_);
lean_dec(v___x_207_);
v___x_209_ = lean_int_neg(v___x_208_);
v___x_210_ = lean_int_dec_le(v___x_208_, v___x_209_);
if (v___x_210_ == 0)
{
lean_dec(v___x_209_);
return v___x_208_;
}
else
{
lean_dec(v___x_208_);
return v___x_209_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_farZ___boxed(lean_object* v_A_211_, lean_object* v_h_212_, lean_object* v_m_213_, lean_object* v_n_214_, lean_object* v_side_215_, lean_object* v_v_216_, lean_object* v_e_217_){
_start:
{
lean_object* v_res_218_; 
v_res_218_ = lp_SqPack_SqPack_O1_Tangent_Axis_farZ(v_A_211_, v_h_212_, v_m_213_, v_n_214_, v_side_215_, v_v_216_, v_e_217_);
lean_dec(v_e_217_);
lean_dec(v_v_216_);
lean_dec(v_side_215_);
lean_dec(v_n_214_);
lean_dec(v_m_213_);
lean_dec(v_h_212_);
lean_dec_ref(v_A_211_);
return v_res_218_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(lean_object* v_A_219_, lean_object* v_h_220_, lean_object* v_t_221_, lean_object* v_c_222_, lean_object* v_m_223_, lean_object* v_m_x27_224_, lean_object* v_n_225_, lean_object* v_side_226_, lean_object* v_v_227_, lean_object* v_e_228_){
_start:
{
lean_object* v___x_229_; lean_object* v___y_231_; lean_object* v___x_233_; lean_object* v___x_234_; lean_object* v___x_235_; lean_object* v___x_236_; uint8_t v___x_237_; 
v___x_229_ = lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ(v_A_219_, v_h_220_, v_t_221_, v_m_223_, v_m_x27_224_, v_n_225_, v_side_226_, v_v_227_, v_e_228_);
v___x_233_ = lp_SqPack_SqPack_O1_Tangent_sideZ(v_h_220_, v_c_222_, v_m_223_);
v___x_234_ = lp_SqPack_SqPack_O1_Tangent_diagZ(v_h_220_, v_c_222_, v_m_223_);
v___x_235_ = lp_SqPack_SqPack_O1_Tangent_Axis_farZ(v_A_219_, v_h_220_, v_m_223_, v_n_225_, v_side_226_, v_v_227_, v_e_228_);
v___x_236_ = lean_int_sub(v___x_234_, v___x_235_);
lean_dec(v___x_235_);
lean_dec(v___x_234_);
v___x_237_ = lean_int_dec_le(v___x_233_, v___x_236_);
if (v___x_237_ == 0)
{
lean_dec(v___x_233_);
v___y_231_ = v___x_236_;
goto v___jp_230_;
}
else
{
lean_dec(v___x_236_);
v___y_231_ = v___x_233_;
goto v___jp_230_;
}
v___jp_230_:
{
uint8_t v___x_232_; 
v___x_232_ = lean_int_dec_le(v___x_229_, v___y_231_);
if (v___x_232_ == 0)
{
lean_dec(v___x_229_);
return v___y_231_;
}
else
{
lean_dec(v___y_231_);
return v___x_229_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_rowZ___boxed(lean_object* v_A_238_, lean_object* v_h_239_, lean_object* v_t_240_, lean_object* v_c_241_, lean_object* v_m_242_, lean_object* v_m_x27_243_, lean_object* v_n_244_, lean_object* v_side_245_, lean_object* v_v_246_, lean_object* v_e_247_){
_start:
{
lean_object* v_res_248_; 
v_res_248_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_238_, v_h_239_, v_t_240_, v_c_241_, v_m_242_, v_m_x27_243_, v_n_244_, v_side_245_, v_v_246_, v_e_247_);
lean_dec(v_e_247_);
lean_dec(v_v_246_);
lean_dec(v_side_245_);
lean_dec(v_n_244_);
lean_dec(v_m_x27_243_);
lean_dec(v_m_242_);
lean_dec(v_c_241_);
lean_dec_ref(v_t_240_);
lean_dec(v_h_239_);
lean_dec_ref(v_A_238_);
return v_res_248_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_metZ(lean_object* v_A_249_, lean_object* v_h_250_, lean_object* v_c_251_, lean_object* v_m1_252_, lean_object* v_n_253_, lean_object* v_side_254_, lean_object* v_m_255_, lean_object* v_v_256_){
_start:
{
lean_object* v___y_258_; uint8_t v_kind_261_; 
v_kind_261_ = lean_ctor_get_uint8(v_A_249_, sizeof(void*)*1);
switch(v_kind_261_)
{
case 0:
{
lean_object* v___x_262_; lean_object* v___x_263_; lean_object* v___x_264_; lean_object* v___x_265_; lean_object* v___x_266_; lean_object* v___x_267_; lean_object* v___x_268_; uint8_t v___x_269_; 
v___x_262_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_263_ = lean_int_mul(v_n_253_, v___x_262_);
v___x_264_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0);
v___x_265_ = lean_int_mul(v_v_256_, v___x_264_);
v___x_266_ = lean_int_sub(v___x_263_, v___x_265_);
lean_dec(v___x_265_);
lean_dec(v___x_263_);
v___x_267_ = lean_int_mul(v_side_254_, v___x_266_);
lean_dec(v___x_266_);
v___x_268_ = lean_int_neg(v___x_267_);
v___x_269_ = lean_int_dec_le(v___x_267_, v___x_268_);
if (v___x_269_ == 0)
{
lean_dec(v___x_268_);
v___y_258_ = v___x_267_;
goto v___jp_257_;
}
else
{
lean_dec(v___x_267_);
v___y_258_ = v___x_268_;
goto v___jp_257_;
}
}
case 1:
{
lean_object* v_base_270_; lean_object* v___x_271_; lean_object* v___x_272_; lean_object* v___x_273_; uint8_t v___y_275_; uint8_t v___x_281_; 
v_base_270_ = lean_ctor_get(v_A_249_, 0);
v___x_271_ = lean_int_sub(v_n_253_, v_base_270_);
v___x_272_ = lean_int_sub(v___x_271_, v_h_250_);
lean_dec(v___x_271_);
v___x_273_ = lean_int_mul(v_side_254_, v___x_272_);
lean_dec(v___x_272_);
v___x_281_ = lean_int_dec_eq(v___x_273_, v_h_250_);
if (v___x_281_ == 0)
{
uint8_t v___x_282_; 
v___x_282_ = 1;
v___y_275_ = v___x_282_;
goto v___jp_274_;
}
else
{
lean_object* v___x_283_; lean_object* v___x_284_; lean_object* v___x_285_; uint8_t v___x_286_; 
v___x_283_ = lean_int_neg(v_side_254_);
v___x_284_ = lean_int_mul(v___x_283_, v_v_256_);
lean_dec(v___x_283_);
v___x_285_ = lp_SqPack_SqPack_O1_Tangent_gapZ(v_h_250_, v_m1_252_);
v___x_286_ = lean_int_dec_le(v___x_284_, v___x_285_);
lean_dec(v___x_285_);
lean_dec(v___x_284_);
if (v___x_286_ == 0)
{
lean_dec(v___x_273_);
return v___x_286_;
}
else
{
v___y_275_ = v___x_286_;
goto v___jp_274_;
}
}
v___jp_274_:
{
lean_object* v___x_276_; uint8_t v___x_277_; 
v___x_276_ = lean_int_neg(v_h_250_);
v___x_277_ = lean_int_dec_eq(v___x_273_, v___x_276_);
lean_dec(v___x_276_);
lean_dec(v___x_273_);
if (v___x_277_ == 0)
{
return v___y_275_;
}
else
{
lean_object* v___x_278_; lean_object* v___x_279_; uint8_t v___x_280_; 
v___x_278_ = lean_int_mul(v_side_254_, v_v_256_);
v___x_279_ = lp_SqPack_SqPack_O1_Tangent_gapZ(v_h_250_, v_m1_252_);
v___x_280_ = lean_int_dec_le(v___x_278_, v___x_279_);
lean_dec(v___x_279_);
lean_dec(v___x_278_);
return v___x_280_;
}
}
}
default: 
{
uint8_t v___x_287_; 
v___x_287_ = 1;
return v___x_287_;
}
}
v___jp_257_:
{
lean_object* v___x_259_; uint8_t v___x_260_; 
v___x_259_ = lp_SqPack_SqPack_O1_Tangent_sideZ(v_h_250_, v_c_251_, v_m_255_);
v___x_260_ = lean_int_dec_le(v___y_258_, v___x_259_);
lean_dec(v___x_259_);
lean_dec(v___y_258_);
return v___x_260_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_metZ___boxed(lean_object* v_A_288_, lean_object* v_h_289_, lean_object* v_c_290_, lean_object* v_m1_291_, lean_object* v_n_292_, lean_object* v_side_293_, lean_object* v_m_294_, lean_object* v_v_295_){
_start:
{
uint8_t v_res_296_; lean_object* v_r_297_; 
v_res_296_ = lp_SqPack_SqPack_O1_Tangent_Axis_metZ(v_A_288_, v_h_289_, v_c_290_, v_m1_291_, v_n_292_, v_side_293_, v_m_294_, v_v_295_);
lean_dec(v_v_295_);
lean_dec(v_m_294_);
lean_dec(v_side_293_);
lean_dec(v_n_292_);
lean_dec(v_m1_291_);
lean_dec(v_c_290_);
lean_dec(v_h_289_);
lean_dec_ref(v_A_288_);
v_r_297_ = lean_box(v_res_296_);
return v_r_297_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_height(lean_object* v_S_298_, lean_object* v_i_299_){
_start:
{
lean_object* v_hts_300_; lean_object* v___x_301_; uint8_t v___x_302_; 
v_hts_300_ = lean_ctor_get(v_S_298_, 4);
v___x_301_ = lean_array_get_size(v_hts_300_);
v___x_302_ = lean_nat_dec_lt(v_i_299_, v___x_301_);
if (v___x_302_ == 0)
{
lean_object* v___x_303_; 
v___x_303_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0);
return v___x_303_;
}
else
{
lean_object* v___x_304_; 
v___x_304_ = lean_array_fget_borrowed(v_hts_300_, v_i_299_);
lean_inc(v___x_304_);
return v___x_304_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_height___boxed(lean_object* v_S_305_, lean_object* v_i_306_){
_start:
{
lean_object* v_res_307_; 
v_res_307_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_305_, v_i_306_);
lean_dec(v_i_306_);
lean_dec_ref(v_S_305_);
return v_res_307_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_shift(lean_object* v_S_308_, lean_object* v_i_309_){
_start:
{
lean_object* v_shs_310_; lean_object* v___x_311_; uint8_t v___x_312_; 
v_shs_310_ = lean_ctor_get(v_S_308_, 5);
v___x_311_ = lean_array_get_size(v_shs_310_);
v___x_312_ = lean_nat_dec_lt(v_i_309_, v___x_311_);
if (v___x_312_ == 0)
{
lean_object* v___x_313_; 
v___x_313_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0);
return v___x_313_;
}
else
{
lean_object* v___x_314_; 
v___x_314_ = lean_array_fget_borrowed(v_shs_310_, v_i_309_);
lean_inc(v___x_314_);
return v___x_314_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_shift___boxed(lean_object* v_S_315_, lean_object* v_i_316_){
_start:
{
lean_object* v_res_317_; 
v_res_317_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_315_, v_i_316_);
lean_dec(v_i_316_);
lean_dec_ref(v_S_315_);
return v_res_317_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_shape(lean_object* v_S_318_){
_start:
{
lean_object* v_b_319_; lean_object* v_R_320_; lean_object* v_M_321_; uint8_t v___x_322_; 
v_b_319_ = lean_ctor_get(v_S_318_, 0);
lean_inc_ref_n(v_b_319_, 2);
v_R_320_ = lean_ctor_get(v_S_318_, 1);
lean_inc_ref(v_R_320_);
v_M_321_ = lean_ctor_get(v_S_318_, 3);
lean_inc(v_M_321_);
lean_dec_ref(v_S_318_);
v___x_322_ = lp_SqPack_SqPack_O1_Tangent_Board_shape(v_b_319_);
if (v___x_322_ == 0)
{
lean_dec(v_M_321_);
lean_dec_ref(v_R_320_);
lean_dec_ref(v_b_319_);
return v___x_322_;
}
else
{
uint8_t v___x_323_; 
lean_inc_ref(v_R_320_);
v___x_323_ = lp_SqPack_SqPack_O1_Tangent_Lines_good(v_R_320_);
if (v___x_323_ == 0)
{
lean_dec(v_M_321_);
lean_dec_ref(v_R_320_);
lean_dec_ref(v_b_319_);
return v___x_323_;
}
else
{
lean_object* v_ticks_324_; lean_object* v_P_325_; lean_object* v_w_326_; lean_object* v_B_327_; lean_object* v___x_328_; uint8_t v___x_329_; 
v_ticks_324_ = lean_ctor_get(v_R_320_, 1);
lean_inc(v_ticks_324_);
lean_dec_ref(v_R_320_);
v_P_325_ = lean_ctor_get(v_b_319_, 0);
lean_inc(v_P_325_);
v_w_326_ = lean_ctor_get(v_b_319_, 1);
lean_inc(v_w_326_);
v_B_327_ = lean_ctor_get(v_b_319_, 2);
lean_inc(v_B_327_);
lean_dec_ref(v_b_319_);
v___x_328_ = lean_nat_mul(v_P_325_, v_B_327_);
lean_dec(v_B_327_);
v___x_329_ = lean_nat_dec_eq(v_ticks_324_, v___x_328_);
lean_dec(v___x_328_);
if (v___x_329_ == 0)
{
lean_dec(v_w_326_);
lean_dec(v_P_325_);
lean_dec(v_ticks_324_);
lean_dec(v_M_321_);
return v___x_329_;
}
else
{
lean_object* v___x_330_; uint8_t v___x_331_; 
v___x_330_ = lean_nat_mul(v_P_325_, v_w_326_);
lean_dec(v_w_326_);
lean_dec(v_P_325_);
v___x_331_ = lean_nat_dec_eq(v_ticks_324_, v___x_330_);
lean_dec(v___x_330_);
lean_dec(v_ticks_324_);
if (v___x_331_ == 0)
{
lean_dec(v_M_321_);
return v___x_331_;
}
else
{
lean_object* v___x_332_; uint8_t v___x_333_; 
v___x_332_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0);
v___x_333_ = lean_int_dec_le(v___x_332_, v_M_321_);
lean_dec(v_M_321_);
return v___x_333_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_shape___boxed(lean_object* v_S_334_){
_start:
{
uint8_t v_res_335_; lean_object* v_r_336_; 
v_res_335_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shape(v_S_334_);
v_r_336_ = lean_box(v_res_335_);
return v_r_336_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_span(lean_object* v_S_337_, lean_object* v_A_338_, lean_object* v_v0_339_, lean_object* v_v1_340_){
_start:
{
lean_object* v_b_341_; lean_object* v_J_342_; lean_object* v_P_343_; lean_object* v_V_344_; lean_object* v___x_345_; lean_object* v_p_346_; lean_object* v_fst_347_; lean_object* v_snd_348_; lean_object* v___x_350_; uint8_t v_isShared_351_; uint8_t v_isSharedCheck_365_; 
v_b_341_ = lean_ctor_get(v_S_337_, 0);
lean_inc_ref(v_b_341_);
v_J_342_ = lean_ctor_get(v_S_337_, 2);
lean_inc(v_J_342_);
lean_dec_ref(v_S_337_);
v_P_343_ = lean_ctor_get(v_b_341_, 0);
lean_inc(v_P_343_);
v_V_344_ = lean_ctor_get(v_b_341_, 4);
lean_inc_ref(v_V_344_);
v___x_345_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_341_);
lean_dec_ref(v_b_341_);
v_p_346_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_A_338_, v_V_344_, v___x_345_, v_v0_339_, v_v1_340_);
lean_dec(v___x_345_);
v_fst_347_ = lean_ctor_get(v_p_346_, 0);
v_snd_348_ = lean_ctor_get(v_p_346_, 1);
v_isSharedCheck_365_ = !lean_is_exclusive(v_p_346_);
if (v_isSharedCheck_365_ == 0)
{
v___x_350_ = v_p_346_;
v_isShared_351_ = v_isSharedCheck_365_;
goto v_resetjp_349_;
}
else
{
lean_inc(v_snd_348_);
lean_inc(v_fst_347_);
lean_dec(v_p_346_);
v___x_350_ = lean_box(0);
v_isShared_351_ = v_isSharedCheck_365_;
goto v_resetjp_349_;
}
v_resetjp_349_:
{
lean_object* v_u_352_; lean_object* v___x_353_; lean_object* v___x_354_; lean_object* v___x_355_; lean_object* v___x_356_; lean_object* v___x_357_; lean_object* v___x_358_; lean_object* v___x_359_; lean_object* v___x_360_; lean_object* v___x_361_; lean_object* v___x_363_; 
v_u_352_ = lean_nat_div(v_fst_347_, v_P_343_);
v___x_353_ = lean_unsigned_to_nat(1u);
v___x_354_ = lean_nat_sub(v_u_352_, v___x_353_);
v___x_355_ = lean_nat_mul(v_J_342_, v___x_354_);
lean_dec(v___x_354_);
v___x_356_ = lean_nat_add(v_fst_347_, v_snd_348_);
lean_dec(v_snd_348_);
lean_dec(v_fst_347_);
v___x_357_ = lean_nat_div(v___x_356_, v_P_343_);
lean_dec(v_P_343_);
lean_dec(v___x_356_);
v___x_358_ = lean_unsigned_to_nat(2u);
v___x_359_ = lean_nat_add(v___x_357_, v___x_358_);
lean_dec(v___x_357_);
v___x_360_ = lean_nat_sub(v___x_359_, v_u_352_);
lean_dec(v_u_352_);
lean_dec(v___x_359_);
v___x_361_ = lean_nat_mul(v_J_342_, v___x_360_);
lean_dec(v___x_360_);
lean_dec(v_J_342_);
if (v_isShared_351_ == 0)
{
lean_ctor_set(v___x_350_, 1, v___x_361_);
lean_ctor_set(v___x_350_, 0, v___x_355_);
v___x_363_ = v___x_350_;
goto v_reusejp_362_;
}
else
{
lean_object* v_reuseFailAlloc_364_; 
v_reuseFailAlloc_364_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_364_, 0, v___x_355_);
lean_ctor_set(v_reuseFailAlloc_364_, 1, v___x_361_);
v___x_363_ = v_reuseFailAlloc_364_;
goto v_reusejp_362_;
}
v_reusejp_362_:
{
return v___x_363_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_span___boxed(lean_object* v_S_366_, lean_object* v_A_367_, lean_object* v_v0_368_, lean_object* v_v1_369_){
_start:
{
lean_object* v_res_370_; 
v_res_370_ = lp_SqPack_SqPack_O1_Tangent_Shelf_span(v_S_366_, v_A_367_, v_v0_368_, v_v1_369_);
lean_dec(v_v1_369_);
lean_dec(v_v0_368_);
lean_dec_ref(v_A_367_);
return v_res_370_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0(void){
_start:
{
lean_object* v___x_371_; lean_object* v___x_372_; 
v___x_371_ = lean_unsigned_to_nat(1u);
v___x_372_ = lean_nat_to_int(v___x_371_);
return v___x_372_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_use(lean_object* v_S_373_, lean_object* v_t_374_, lean_object* v_c_375_, lean_object* v_A_376_, lean_object* v_v0_377_, lean_object* v_v1_378_, lean_object* v_i_379_){
_start:
{
lean_object* v_R_380_; lean_object* v_b_381_; lean_object* v_M_382_; lean_object* v_count_383_; uint8_t v___x_384_; 
v_R_380_ = lean_ctor_get(v_S_373_, 1);
v_b_381_ = lean_ctor_get(v_S_373_, 0);
v_M_382_ = lean_ctor_get(v_S_373_, 3);
v_count_383_ = lean_ctor_get(v_R_380_, 0);
v___x_384_ = lean_nat_dec_lt(v_i_379_, v_count_383_);
if (v___x_384_ == 0)
{
return v___x_384_;
}
else
{
lean_object* v___x_385_; lean_object* v___x_386_; uint8_t v___x_387_; 
v___x_385_ = lean_int_neg(v_M_382_);
v___x_386_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_373_, v_i_379_);
v___x_387_ = lean_int_dec_le(v___x_385_, v___x_386_);
lean_dec(v___x_385_);
if (v___x_387_ == 0)
{
lean_dec(v___x_386_);
return v___x_387_;
}
else
{
uint8_t v___x_388_; 
v___x_388_ = lean_int_dec_le(v___x_386_, v_M_382_);
lean_dec(v___x_386_);
if (v___x_388_ == 0)
{
return v___x_388_;
}
else
{
lean_object* v___x_389_; lean_object* v___x_390_; uint8_t v___x_391_; 
v___x_389_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_381_);
v___x_390_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_373_, v_i_379_);
v___x_391_ = lp_SqPack_SqPack_O1_Tangent_Axis_sees(v_A_376_, v___x_389_, v___x_390_);
if (v___x_391_ == 0)
{
lean_dec(v___x_390_);
lean_dec(v___x_389_);
return v___x_391_;
}
else
{
lean_object* v_m0_392_; lean_object* v_m1_393_; lean_object* v___x_394_; uint8_t v___x_395_; 
v_m0_392_ = lean_ctor_get(v_t_374_, 0);
v_m1_393_ = lean_ctor_get(v_t_374_, 1);
v___x_394_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0);
v___x_395_ = lp_SqPack_SqPack_O1_Tangent_Axis_metZ(v_A_376_, v___x_389_, v_c_375_, v_m1_393_, v___x_390_, v___x_394_, v_m0_392_, v_v0_377_);
if (v___x_395_ == 0)
{
lean_dec(v___x_390_);
lean_dec(v___x_389_);
return v___x_395_;
}
else
{
uint8_t v___x_396_; 
v___x_396_ = lp_SqPack_SqPack_O1_Tangent_Axis_metZ(v_A_376_, v___x_389_, v_c_375_, v_m1_393_, v___x_390_, v___x_394_, v_m0_392_, v_v1_378_);
if (v___x_396_ == 0)
{
lean_dec(v___x_390_);
lean_dec(v___x_389_);
return v___x_396_;
}
else
{
uint8_t v___x_397_; 
v___x_397_ = lp_SqPack_SqPack_O1_Tangent_Axis_metZ(v_A_376_, v___x_389_, v_c_375_, v_m1_393_, v___x_390_, v___x_394_, v_m1_393_, v_v0_377_);
if (v___x_397_ == 0)
{
lean_dec(v___x_390_);
lean_dec(v___x_389_);
return v___x_397_;
}
else
{
uint8_t v___x_398_; 
v___x_398_ = lp_SqPack_SqPack_O1_Tangent_Axis_metZ(v_A_376_, v___x_389_, v_c_375_, v_m1_393_, v___x_390_, v___x_394_, v_m1_393_, v_v1_378_);
lean_dec(v___x_390_);
lean_dec(v___x_389_);
return v___x_398_;
}
}
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_use___boxed(lean_object* v_S_399_, lean_object* v_t_400_, lean_object* v_c_401_, lean_object* v_A_402_, lean_object* v_v0_403_, lean_object* v_v1_404_, lean_object* v_i_405_){
_start:
{
uint8_t v_res_406_; lean_object* v_r_407_; 
v_res_406_ = lp_SqPack_SqPack_O1_Tangent_Shelf_use(v_S_399_, v_t_400_, v_c_401_, v_A_402_, v_v0_403_, v_v1_404_, v_i_405_);
lean_dec(v_i_405_);
lean_dec(v_v1_404_);
lean_dec(v_v0_403_);
lean_dec_ref(v_A_402_);
lean_dec(v_c_401_);
lean_dec_ref(v_t_400_);
lean_dec_ref(v_S_399_);
v_r_407_ = lean_box(v_res_406_);
return v_r_407_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf_list_spec__0(lean_object* v_S_408_, lean_object* v_t_409_, lean_object* v_c_410_, lean_object* v_A_411_, lean_object* v_v0_412_, lean_object* v_v1_413_, lean_object* v_a_414_, lean_object* v_a_415_){
_start:
{
if (lean_obj_tag(v_a_414_) == 0)
{
lean_object* v___x_416_; 
v___x_416_ = l_List_reverse___redArg(v_a_415_);
return v___x_416_;
}
else
{
lean_object* v_head_417_; lean_object* v_tail_418_; lean_object* v___x_420_; uint8_t v_isShared_421_; uint8_t v_isSharedCheck_428_; 
v_head_417_ = lean_ctor_get(v_a_414_, 0);
v_tail_418_ = lean_ctor_get(v_a_414_, 1);
v_isSharedCheck_428_ = !lean_is_exclusive(v_a_414_);
if (v_isSharedCheck_428_ == 0)
{
v___x_420_ = v_a_414_;
v_isShared_421_ = v_isSharedCheck_428_;
goto v_resetjp_419_;
}
else
{
lean_inc(v_tail_418_);
lean_inc(v_head_417_);
lean_dec(v_a_414_);
v___x_420_ = lean_box(0);
v_isShared_421_ = v_isSharedCheck_428_;
goto v_resetjp_419_;
}
v_resetjp_419_:
{
uint8_t v___x_422_; 
v___x_422_ = lp_SqPack_SqPack_O1_Tangent_Shelf_use(v_S_408_, v_t_409_, v_c_410_, v_A_411_, v_v0_412_, v_v1_413_, v_head_417_);
if (v___x_422_ == 0)
{
lean_del_object(v___x_420_);
lean_dec(v_head_417_);
v_a_414_ = v_tail_418_;
goto _start;
}
else
{
lean_object* v___x_425_; 
if (v_isShared_421_ == 0)
{
lean_ctor_set(v___x_420_, 1, v_a_415_);
v___x_425_ = v___x_420_;
goto v_reusejp_424_;
}
else
{
lean_object* v_reuseFailAlloc_427_; 
v_reuseFailAlloc_427_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_427_, 0, v_head_417_);
lean_ctor_set(v_reuseFailAlloc_427_, 1, v_a_415_);
v___x_425_ = v_reuseFailAlloc_427_;
goto v_reusejp_424_;
}
v_reusejp_424_:
{
v_a_414_ = v_tail_418_;
v_a_415_ = v___x_425_;
goto _start;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf_list_spec__0___boxed(lean_object* v_S_429_, lean_object* v_t_430_, lean_object* v_c_431_, lean_object* v_A_432_, lean_object* v_v0_433_, lean_object* v_v1_434_, lean_object* v_a_435_, lean_object* v_a_436_){
_start:
{
lean_object* v_res_437_; 
v_res_437_ = lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf_list_spec__0(v_S_429_, v_t_430_, v_c_431_, v_A_432_, v_v0_433_, v_v1_434_, v_a_435_, v_a_436_);
lean_dec(v_v1_434_);
lean_dec(v_v0_433_);
lean_dec_ref(v_A_432_);
lean_dec(v_c_431_);
lean_dec_ref(v_t_430_);
lean_dec_ref(v_S_429_);
return v_res_437_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_list(lean_object* v_S_438_, lean_object* v_t_439_, lean_object* v_c_440_, lean_object* v_A_441_, lean_object* v_v0_442_, lean_object* v_v1_443_){
_start:
{
lean_object* v___x_444_; lean_object* v_fst_445_; lean_object* v_snd_446_; lean_object* v___x_447_; lean_object* v___x_448_; lean_object* v___x_449_; lean_object* v___x_450_; lean_object* v___x_451_; 
lean_inc_ref(v_S_438_);
v___x_444_ = lp_SqPack_SqPack_O1_Tangent_Shelf_span(v_S_438_, v_A_441_, v_v0_442_, v_v1_443_);
v_fst_445_ = lean_ctor_get(v___x_444_, 0);
lean_inc(v_fst_445_);
v_snd_446_ = lean_ctor_get(v___x_444_, 1);
lean_inc(v_snd_446_);
lean_dec_ref(v___x_444_);
v___x_447_ = lean_unsigned_to_nat(1u);
v___x_448_ = lean_nat_add(v_fst_445_, v_snd_446_);
lean_dec(v_fst_445_);
v___x_449_ = lean_box(0);
v___x_450_ = l_List_range_x27TR_go(v___x_447_, v_snd_446_, v___x_448_, v___x_449_);
v___x_451_ = lp_SqPack_List_filterTR_loop___at___00SqPack_O1_Tangent_Shelf_list_spec__0(v_S_438_, v_t_439_, v_c_440_, v_A_441_, v_v0_442_, v_v1_443_, v___x_450_, v___x_449_);
lean_dec_ref(v_S_438_);
return v___x_451_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_list___boxed(lean_object* v_S_452_, lean_object* v_t_453_, lean_object* v_c_454_, lean_object* v_A_455_, lean_object* v_v0_456_, lean_object* v_v1_457_){
_start:
{
lean_object* v_res_458_; 
v_res_458_ = lp_SqPack_SqPack_O1_Tangent_Shelf_list(v_S_452_, v_t_453_, v_c_454_, v_A_455_, v_v0_456_, v_v1_457_);
lean_dec(v_v1_457_);
lean_dec(v_v0_456_);
lean_dec_ref(v_A_455_);
lean_dec(v_c_454_);
lean_dec_ref(v_t_453_);
return v_res_458_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick___closed__0(void){
_start:
{
lean_object* v___x_459_; lean_object* v___x_460_; 
v___x_459_ = lean_cstr_to_nat("4294967296");
v___x_460_ = lean_nat_to_int(v___x_459_);
return v___x_460_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick(lean_object* v_S_461_, lean_object* v_t_462_, lean_object* v_c_463_, lean_object* v_A_464_, lean_object* v_v0_465_, lean_object* v_v1_466_, lean_object* v_z_467_, lean_object* v_side_468_, lean_object* v_i_469_){
_start:
{
lean_object* v_R_470_; lean_object* v_b_471_; lean_object* v_m0_472_; lean_object* v_m1_473_; lean_object* v_ticks_474_; lean_object* v___x_475_; lean_object* v___x_476_; lean_object* v___x_477_; lean_object* v___x_478_; lean_object* v___x_479_; lean_object* v_u00_480_; lean_object* v_u01_481_; lean_object* v_u10_482_; lean_object* v_u11_483_; lean_object* v___x_484_; lean_object* v_d00_485_; lean_object* v_d01_486_; lean_object* v_d10_487_; lean_object* v_d11_488_; lean_object* v___x_489_; lean_object* v___x_490_; lean_object* v_u_491_; lean_object* v___x_492_; lean_object* v___x_493_; lean_object* v_d_494_; lean_object* v___x_495_; lean_object* v___x_496_; lean_object* v___x_497_; lean_object* v_a_498_; lean_object* v___y_500_; lean_object* v___x_509_; lean_object* v___x_510_; lean_object* v___x_511_; lean_object* v___x_512_; lean_object* v___x_513_; uint8_t v___x_514_; 
v_R_470_ = lean_ctor_get(v_S_461_, 1);
v_b_471_ = lean_ctor_get(v_S_461_, 0);
v_m0_472_ = lean_ctor_get(v_t_462_, 0);
v_m1_473_ = lean_ctor_get(v_t_462_, 1);
v_ticks_474_ = lean_ctor_get(v_R_470_, 1);
lean_inc(v_ticks_474_);
v___x_475_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_471_);
v___x_476_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_461_, v_i_469_);
v___x_477_ = lean_int_neg(v_side_468_);
v___x_478_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_461_, v_i_469_);
lean_dec_ref(v_S_461_);
v___x_479_ = lean_int_mul(v___x_477_, v___x_478_);
v_u00_480_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_464_, v___x_475_, v_t_462_, v_c_463_, v_m0_472_, v_m1_473_, v___x_476_, v_side_468_, v_v0_465_, v___x_479_);
v_u01_481_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_464_, v___x_475_, v_t_462_, v_c_463_, v_m0_472_, v_m1_473_, v___x_476_, v_side_468_, v_v1_466_, v___x_479_);
v_u10_482_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_464_, v___x_475_, v_t_462_, v_c_463_, v_m1_473_, v_m0_472_, v___x_476_, v_side_468_, v_v0_465_, v___x_479_);
v_u11_483_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_464_, v___x_475_, v_t_462_, v_c_463_, v_m1_473_, v_m0_472_, v___x_476_, v_side_468_, v_v1_466_, v___x_479_);
lean_dec(v___x_479_);
v___x_484_ = lean_int_mul(v_side_468_, v___x_478_);
lean_dec(v___x_478_);
v_d00_485_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_464_, v___x_475_, v_t_462_, v_c_463_, v_m0_472_, v_m1_473_, v___x_476_, v___x_477_, v_v0_465_, v___x_484_);
v_d01_486_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_464_, v___x_475_, v_t_462_, v_c_463_, v_m0_472_, v_m1_473_, v___x_476_, v___x_477_, v_v1_466_, v___x_484_);
v_d10_487_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_464_, v___x_475_, v_t_462_, v_c_463_, v_m1_473_, v_m0_472_, v___x_476_, v___x_477_, v_v0_465_, v___x_484_);
v_d11_488_ = lp_SqPack_SqPack_O1_Tangent_Axis_rowZ(v_A_464_, v___x_475_, v_t_462_, v_c_463_, v_m1_473_, v_m0_472_, v___x_476_, v___x_477_, v_v1_466_, v___x_484_);
lean_dec(v___x_484_);
lean_dec(v___x_477_);
lean_dec(v___x_476_);
lean_dec(v___x_475_);
v___x_489_ = lean_int_add(v_u00_480_, v_u01_481_);
v___x_490_ = lean_int_add(v___x_489_, v_u10_482_);
lean_dec(v___x_489_);
v_u_491_ = lean_int_add(v___x_490_, v_u11_483_);
lean_dec(v___x_490_);
v___x_492_ = lean_int_add(v_d00_485_, v_d01_486_);
v___x_493_ = lean_int_add(v___x_492_, v_d10_487_);
lean_dec(v___x_492_);
v_d_494_ = lean_int_add(v___x_493_, v_d11_488_);
lean_dec(v___x_493_);
v___x_495_ = lean_int_sub(v_z_467_, v_d_494_);
v___x_496_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick___closed__0);
v___x_497_ = lean_int_ediv(v___x_495_, v___x_496_);
lean_dec(v___x_495_);
v_a_498_ = l_Int_toNat(v___x_497_);
lean_dec(v___x_497_);
v___x_509_ = lean_int_add(v_z_467_, v_u_491_);
v___x_510_ = lean_int_neg(v___x_509_);
lean_dec(v___x_509_);
v___x_511_ = lean_int_ediv(v___x_510_, v___x_496_);
lean_dec(v___x_510_);
v___x_512_ = lean_int_neg(v___x_511_);
lean_dec(v___x_511_);
v___x_513_ = l_Int_toNat(v___x_512_);
lean_dec(v___x_512_);
v___x_514_ = lean_nat_dec_le(v_ticks_474_, v___x_513_);
if (v___x_514_ == 0)
{
lean_dec(v_ticks_474_);
v___y_500_ = v___x_513_;
goto v___jp_499_;
}
else
{
lean_dec(v___x_513_);
v___y_500_ = v_ticks_474_;
goto v___jp_499_;
}
v___jp_499_:
{
lean_object* v___x_501_; lean_object* v___x_502_; lean_object* v___x_503_; uint8_t v___x_504_; 
v___x_501_ = lean_unsigned_to_nat(0u);
v___x_502_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0);
v___x_503_ = lean_int_add(v_u_491_, v_d_494_);
lean_dec(v_d_494_);
lean_dec(v_u_491_);
v___x_504_ = lean_int_dec_lt(v___x_502_, v___x_503_);
lean_dec(v___x_503_);
if (v___x_504_ == 0)
{
lean_object* v___x_505_; 
lean_dec(v___y_500_);
lean_dec(v_a_498_);
v___x_505_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_505_, 0, v_i_469_);
lean_ctor_set(v___x_505_, 1, v___x_501_);
lean_ctor_set(v___x_505_, 2, v___x_501_);
lean_ctor_set(v___x_505_, 3, v_u00_480_);
lean_ctor_set(v___x_505_, 4, v_u01_481_);
lean_ctor_set(v___x_505_, 5, v_u10_482_);
lean_ctor_set(v___x_505_, 6, v_u11_483_);
lean_ctor_set(v___x_505_, 7, v_d00_485_);
lean_ctor_set(v___x_505_, 8, v_d01_486_);
lean_ctor_set(v___x_505_, 9, v_d10_487_);
lean_ctor_set(v___x_505_, 10, v_d11_488_);
return v___x_505_;
}
else
{
uint8_t v___x_506_; 
v___x_506_ = lean_nat_dec_lt(v_a_498_, v___y_500_);
if (v___x_506_ == 0)
{
lean_object* v___x_507_; 
lean_dec(v___y_500_);
lean_dec(v_a_498_);
v___x_507_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_507_, 0, v_i_469_);
lean_ctor_set(v___x_507_, 1, v___x_501_);
lean_ctor_set(v___x_507_, 2, v___x_501_);
lean_ctor_set(v___x_507_, 3, v_u00_480_);
lean_ctor_set(v___x_507_, 4, v_u01_481_);
lean_ctor_set(v___x_507_, 5, v_u10_482_);
lean_ctor_set(v___x_507_, 6, v_u11_483_);
lean_ctor_set(v___x_507_, 7, v_d00_485_);
lean_ctor_set(v___x_507_, 8, v_d01_486_);
lean_ctor_set(v___x_507_, 9, v_d10_487_);
lean_ctor_set(v___x_507_, 10, v_d11_488_);
return v___x_507_;
}
else
{
lean_object* v___x_508_; 
v___x_508_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_508_, 0, v_i_469_);
lean_ctor_set(v___x_508_, 1, v_a_498_);
lean_ctor_set(v___x_508_, 2, v___y_500_);
lean_ctor_set(v___x_508_, 3, v_u00_480_);
lean_ctor_set(v___x_508_, 4, v_u01_481_);
lean_ctor_set(v___x_508_, 5, v_u10_482_);
lean_ctor_set(v___x_508_, 6, v_u11_483_);
lean_ctor_set(v___x_508_, 7, v_d00_485_);
lean_ctor_set(v___x_508_, 8, v_d01_486_);
lean_ctor_set(v___x_508_, 9, v_d10_487_);
lean_ctor_set(v___x_508_, 10, v_d11_488_);
return v___x_508_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick___boxed(lean_object* v_S_515_, lean_object* v_t_516_, lean_object* v_c_517_, lean_object* v_A_518_, lean_object* v_v0_519_, lean_object* v_v1_520_, lean_object* v_z_521_, lean_object* v_side_522_, lean_object* v_i_523_){
_start:
{
lean_object* v_res_524_; 
v_res_524_ = lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick(v_S_515_, v_t_516_, v_c_517_, v_A_518_, v_v0_519_, v_v1_520_, v_z_521_, v_side_522_, v_i_523_);
lean_dec(v_side_522_);
lean_dec(v_z_521_);
lean_dec(v_v1_520_);
lean_dec(v_v0_519_);
lean_dec_ref(v_A_518_);
lean_dec(v_c_517_);
lean_dec_ref(v_t_516_);
return v_res_524_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__0(lean_object* v_self_525_){
_start:
{
lean_object* v_u00_526_; 
v_u00_526_ = lean_ctor_get(v_self_525_, 3);
lean_inc(v_u00_526_);
return v_u00_526_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__0___boxed(lean_object* v_self_527_){
_start:
{
lean_object* v_res_528_; 
v_res_528_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__0(v_self_527_);
lean_dec_ref(v_self_527_);
return v_res_528_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__1(lean_object* v_self_529_){
_start:
{
lean_object* v_d00_530_; 
v_d00_530_ = lean_ctor_get(v_self_529_, 7);
lean_inc(v_d00_530_);
return v_d00_530_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__1___boxed(lean_object* v_self_531_){
_start:
{
lean_object* v_res_532_; 
v_res_532_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__1(v_self_531_);
lean_dec_ref(v_self_531_);
return v_res_532_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__4(lean_object* v_self_533_){
_start:
{
lean_object* v_u01_534_; 
v_u01_534_ = lean_ctor_get(v_self_533_, 4);
lean_inc(v_u01_534_);
return v_u01_534_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__4___boxed(lean_object* v_self_535_){
_start:
{
lean_object* v_res_536_; 
v_res_536_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__4(v_self_535_);
lean_dec_ref(v_self_535_);
return v_res_536_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__2(lean_object* v_self_537_){
_start:
{
lean_object* v_d01_538_; 
v_d01_538_ = lean_ctor_get(v_self_537_, 8);
lean_inc(v_d01_538_);
return v_d01_538_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__2___boxed(lean_object* v_self_539_){
_start:
{
lean_object* v_res_540_; 
v_res_540_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__2(v_self_539_);
lean_dec_ref(v_self_539_);
return v_res_540_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__10(lean_object* v_self_541_){
_start:
{
lean_object* v_u10_542_; 
v_u10_542_ = lean_ctor_get(v_self_541_, 5);
lean_inc(v_u10_542_);
return v_u10_542_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__10___boxed(lean_object* v_self_543_){
_start:
{
lean_object* v_res_544_; 
v_res_544_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__10(v_self_543_);
lean_dec_ref(v_self_543_);
return v_res_544_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__3(lean_object* v_self_545_){
_start:
{
lean_object* v_d10_546_; 
v_d10_546_ = lean_ctor_get(v_self_545_, 9);
lean_inc(v_d10_546_);
return v_d10_546_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__3___boxed(lean_object* v_self_547_){
_start:
{
lean_object* v_res_548_; 
v_res_548_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__3(v_self_547_);
lean_dec_ref(v_self_547_);
return v_res_548_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__7(lean_object* v_self_549_){
_start:
{
lean_object* v_u11_550_; 
v_u11_550_ = lean_ctor_get(v_self_549_, 6);
lean_inc(v_u11_550_);
return v_u11_550_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__7___boxed(lean_object* v_self_551_){
_start:
{
lean_object* v_res_552_; 
v_res_552_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__7(v_self_551_);
lean_dec_ref(v_self_551_);
return v_res_552_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__5(lean_object* v_self_553_){
_start:
{
lean_object* v_d11_554_; 
v_d11_554_ = lean_ctor_get(v_self_553_, 10);
lean_inc(v_d11_554_);
return v_d11_554_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__5___boxed(lean_object* v_self_555_){
_start:
{
lean_object* v_res_556_; 
v_res_556_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__5(v_self_555_);
lean_dec_ref(v_self_555_);
return v_res_556_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__14(lean_object* v_u_557_, lean_object* v_z0_558_, lean_object* v_q_559_){
_start:
{
lean_object* v___x_560_; lean_object* v___x_561_; 
v___x_560_ = lean_apply_1(v_u_557_, v_q_559_);
v___x_561_ = lean_int_add(v_z0_558_, v___x_560_);
lean_dec(v___x_560_);
return v___x_561_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__14___boxed(lean_object* v_u_562_, lean_object* v_z0_563_, lean_object* v_q_564_){
_start:
{
lean_object* v_res_565_; 
v_res_565_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__14(v_u_562_, v_z0_563_, v_q_564_);
lean_dec(v_z0_563_);
return v_res_565_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__6(lean_object* v_d_566_, lean_object* v_z1_567_, lean_object* v_q_568_){
_start:
{
lean_object* v___x_569_; lean_object* v___x_570_; 
v___x_569_ = lean_apply_1(v_d_566_, v_q_568_);
v___x_570_ = lean_int_sub(v_z1_567_, v___x_569_);
lean_dec(v___x_569_);
return v___x_570_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__6___boxed(lean_object* v_d_571_, lean_object* v_z1_572_, lean_object* v_q_573_){
_start:
{
lean_object* v_res_574_; 
v_res_574_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__6(v_d_571_, v_z1_572_, v_q_573_);
lean_dec(v_z1_572_);
return v_res_574_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(lean_object* v_D_575_, lean_object* v_h_576_, lean_object* v_V_577_, lean_object* v_pv_578_, lean_object* v_R_579_, lean_object* v_qv_580_, lean_object* v_y_581_, lean_object* v_m_582_, lean_object* v_u_583_, lean_object* v_d_584_){
_start:
{
lean_object* v_z0_585_; lean_object* v___f_586_; lean_object* v_z1_587_; lean_object* v___f_588_; lean_object* v___x_589_; lean_object* v___x_590_; lean_object* v___x_591_; 
v_z0_585_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_575_, v_h_576_, v_m_582_, v_y_581_);
v___f_586_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__14___boxed), 3, 2);
lean_closure_set(v___f_586_, 0, v_u_583_);
lean_closure_set(v___f_586_, 1, v_z0_585_);
v_z1_587_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_D_575_, v_h_576_, v_m_582_, v_y_581_);
v___f_588_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__6___boxed), 3, 2);
lean_closure_set(v___f_588_, 0, v_d_584_);
lean_closure_set(v___f_588_, 1, v_z1_587_);
lean_inc_ref(v___f_588_);
lean_inc_ref(v___f_586_);
v___x_589_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_V_577_, v___f_586_, v___f_588_, v_pv_578_);
v___x_590_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_R_579_, v___f_586_, v___f_588_, v_qv_580_);
v___x_591_ = lean_int_add(v___x_589_, v___x_590_);
lean_dec(v___x_590_);
lean_dec(v___x_589_);
return v___x_591_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8___boxed(lean_object* v_D_592_, lean_object* v_h_593_, lean_object* v_V_594_, lean_object* v_pv_595_, lean_object* v_R_596_, lean_object* v_qv_597_, lean_object* v_y_598_, lean_object* v_m_599_, lean_object* v_u_600_, lean_object* v_d_601_){
_start:
{
lean_object* v_res_602_; 
v_res_602_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_592_, v_h_593_, v_V_594_, v_pv_595_, v_R_596_, v_qv_597_, v_y_598_, v_m_599_, v_u_600_, v_d_601_);
lean_dec(v_m_599_);
lean_dec(v_y_598_);
lean_dec_ref(v_R_596_);
lean_dec_ref(v_V_594_);
lean_dec(v_h_593_);
lean_dec_ref(v_D_592_);
return v_res_602_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(lean_object* v_A_603_, lean_object* v_h_604_, lean_object* v_H_605_, lean_object* v_ph_606_, lean_object* v_R_607_, lean_object* v_qh_608_, lean_object* v_x_609_, lean_object* v_m_610_, lean_object* v_u_611_, lean_object* v_d_612_){
_start:
{
lean_object* v_z0_613_; lean_object* v___f_614_; lean_object* v_z1_615_; lean_object* v___f_616_; lean_object* v___x_617_; lean_object* v___x_618_; lean_object* v___x_619_; 
v_z0_613_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_603_, v_h_604_, v_m_610_, v_x_609_);
v___f_614_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__14___boxed), 3, 2);
lean_closure_set(v___f_614_, 0, v_u_611_);
lean_closure_set(v___f_614_, 1, v_z0_613_);
v_z1_615_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_A_603_, v_h_604_, v_m_610_, v_x_609_);
v___f_616_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__6___boxed), 3, 2);
lean_closure_set(v___f_616_, 0, v_d_612_);
lean_closure_set(v___f_616_, 1, v_z1_615_);
lean_inc_ref(v___f_616_);
lean_inc_ref(v___f_614_);
v___x_617_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_H_605_, v___f_614_, v___f_616_, v_ph_606_);
v___x_618_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_R_607_, v___f_614_, v___f_616_, v_qh_608_);
v___x_619_ = lean_int_add(v___x_617_, v___x_618_);
lean_dec(v___x_618_);
lean_dec(v___x_617_);
return v___x_619_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12___boxed(lean_object* v_A_620_, lean_object* v_h_621_, lean_object* v_H_622_, lean_object* v_ph_623_, lean_object* v_R_624_, lean_object* v_qh_625_, lean_object* v_x_626_, lean_object* v_m_627_, lean_object* v_u_628_, lean_object* v_d_629_){
_start:
{
lean_object* v_res_630_; 
v_res_630_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_620_, v_h_621_, v_H_622_, v_ph_623_, v_R_624_, v_qh_625_, v_x_626_, v_m_627_, v_u_628_, v_d_629_);
lean_dec(v_m_627_);
lean_dec(v_x_626_);
lean_dec_ref(v_R_624_);
lean_dec_ref(v_H_622_);
lean_dec(v_h_621_);
lean_dec_ref(v_A_620_);
return v_res_630_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__0(lean_object* v_S_631_, lean_object* v_t_632_, lean_object* v_c_633_, lean_object* v_A_634_, lean_object* v_x0_635_, lean_object* v_x1_636_, lean_object* v_zy_637_, lean_object* v_a_638_, lean_object* v_a_639_){
_start:
{
if (lean_obj_tag(v_a_638_) == 0)
{
lean_object* v___x_640_; 
lean_dec_ref(v_S_631_);
v___x_640_ = l_List_reverse___redArg(v_a_639_);
return v___x_640_;
}
else
{
lean_object* v_head_641_; lean_object* v_tail_642_; lean_object* v___x_644_; uint8_t v_isShared_645_; uint8_t v_isSharedCheck_652_; 
v_head_641_ = lean_ctor_get(v_a_638_, 0);
v_tail_642_ = lean_ctor_get(v_a_638_, 1);
v_isSharedCheck_652_ = !lean_is_exclusive(v_a_638_);
if (v_isSharedCheck_652_ == 0)
{
v___x_644_ = v_a_638_;
v_isShared_645_ = v_isSharedCheck_652_;
goto v_resetjp_643_;
}
else
{
lean_inc(v_tail_642_);
lean_inc(v_head_641_);
lean_dec(v_a_638_);
v___x_644_ = lean_box(0);
v_isShared_645_ = v_isSharedCheck_652_;
goto v_resetjp_643_;
}
v_resetjp_643_:
{
lean_object* v___x_646_; lean_object* v___x_647_; lean_object* v___x_649_; 
v___x_646_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0);
lean_inc_ref(v_S_631_);
v___x_647_ = lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick(v_S_631_, v_t_632_, v_c_633_, v_A_634_, v_x0_635_, v_x1_636_, v_zy_637_, v___x_646_, v_head_641_);
if (v_isShared_645_ == 0)
{
lean_ctor_set(v___x_644_, 1, v_a_639_);
lean_ctor_set(v___x_644_, 0, v___x_647_);
v___x_649_ = v___x_644_;
goto v_reusejp_648_;
}
else
{
lean_object* v_reuseFailAlloc_651_; 
v_reuseFailAlloc_651_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_651_, 0, v___x_647_);
lean_ctor_set(v_reuseFailAlloc_651_, 1, v_a_639_);
v___x_649_ = v_reuseFailAlloc_651_;
goto v_reusejp_648_;
}
v_reusejp_648_:
{
v_a_638_ = v_tail_642_;
v_a_639_ = v___x_649_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__0___boxed(lean_object* v_S_653_, lean_object* v_t_654_, lean_object* v_c_655_, lean_object* v_A_656_, lean_object* v_x0_657_, lean_object* v_x1_658_, lean_object* v_zy_659_, lean_object* v_a_660_, lean_object* v_a_661_){
_start:
{
lean_object* v_res_662_; 
v_res_662_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__0(v_S_653_, v_t_654_, v_c_655_, v_A_656_, v_x0_657_, v_x1_658_, v_zy_659_, v_a_660_, v_a_661_);
lean_dec(v_zy_659_);
lean_dec(v_x1_658_);
lean_dec(v_x0_657_);
lean_dec_ref(v_A_656_);
lean_dec(v_c_655_);
lean_dec_ref(v_t_654_);
return v_res_662_;
}
}
static lean_object* _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0(void){
_start:
{
lean_object* v___x_663_; lean_object* v___x_664_; 
v___x_663_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0);
v___x_664_ = lean_int_neg(v___x_663_);
return v___x_664_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1(lean_object* v_S_665_, lean_object* v_t_666_, lean_object* v_c_667_, lean_object* v_D_668_, lean_object* v_y0_669_, lean_object* v_y1_670_, lean_object* v_zx_671_, lean_object* v_a_672_, lean_object* v_a_673_){
_start:
{
if (lean_obj_tag(v_a_672_) == 0)
{
lean_object* v___x_674_; 
lean_dec_ref(v_S_665_);
v___x_674_ = l_List_reverse___redArg(v_a_673_);
return v___x_674_;
}
else
{
lean_object* v_head_675_; lean_object* v_tail_676_; lean_object* v___x_678_; uint8_t v_isShared_679_; uint8_t v_isSharedCheck_686_; 
v_head_675_ = lean_ctor_get(v_a_672_, 0);
v_tail_676_ = lean_ctor_get(v_a_672_, 1);
v_isSharedCheck_686_ = !lean_is_exclusive(v_a_672_);
if (v_isSharedCheck_686_ == 0)
{
v___x_678_ = v_a_672_;
v_isShared_679_ = v_isSharedCheck_686_;
goto v_resetjp_677_;
}
else
{
lean_inc(v_tail_676_);
lean_inc(v_head_675_);
lean_dec(v_a_672_);
v___x_678_ = lean_box(0);
v_isShared_679_ = v_isSharedCheck_686_;
goto v_resetjp_677_;
}
v_resetjp_677_:
{
lean_object* v___x_680_; lean_object* v___x_681_; lean_object* v___x_683_; 
v___x_680_ = lean_obj_once(&lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0, &lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0_once, _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0);
lean_inc_ref(v_S_665_);
v___x_681_ = lp_SqPack_SqPack_O1_Tangent_Shelf_rowPick(v_S_665_, v_t_666_, v_c_667_, v_D_668_, v_y0_669_, v_y1_670_, v_zx_671_, v___x_680_, v_head_675_);
if (v_isShared_679_ == 0)
{
lean_ctor_set(v___x_678_, 1, v_a_673_);
lean_ctor_set(v___x_678_, 0, v___x_681_);
v___x_683_ = v___x_678_;
goto v_reusejp_682_;
}
else
{
lean_object* v_reuseFailAlloc_685_; 
v_reuseFailAlloc_685_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_685_, 0, v___x_681_);
lean_ctor_set(v_reuseFailAlloc_685_, 1, v_a_673_);
v___x_683_ = v_reuseFailAlloc_685_;
goto v_reusejp_682_;
}
v_reusejp_682_:
{
v_a_672_ = v_tail_676_;
v_a_673_ = v___x_683_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___boxed(lean_object* v_S_687_, lean_object* v_t_688_, lean_object* v_c_689_, lean_object* v_D_690_, lean_object* v_y0_691_, lean_object* v_y1_692_, lean_object* v_zx_693_, lean_object* v_a_694_, lean_object* v_a_695_){
_start:
{
lean_object* v_res_696_; 
v_res_696_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1(v_S_687_, v_t_688_, v_c_689_, v_D_690_, v_y0_691_, v_y1_692_, v_zx_693_, v_a_694_, v_a_695_);
lean_dec(v_zx_693_);
lean_dec(v_y1_692_);
lean_dec(v_y0_691_);
lean_dec_ref(v_D_690_);
lean_dec(v_c_689_);
lean_dec_ref(v_t_688_);
return v_res_696_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_bound(lean_object* v_S_705_, lean_object* v_t_706_, lean_object* v_c_707_, lean_object* v_A_708_, lean_object* v_D_709_, lean_object* v_x0_710_, lean_object* v_x1_711_, lean_object* v_y0_712_, lean_object* v_y1_713_){
_start:
{
lean_object* v_b_714_; lean_object* v_R_715_; lean_object* v_m0_716_; lean_object* v_m1_717_; lean_object* v_one_718_; lean_object* v_V_719_; lean_object* v_H_720_; uint8_t v___x_721_; 
v_b_714_ = lean_ctor_get(v_S_705_, 0);
v_R_715_ = lean_ctor_get(v_S_705_, 1);
lean_inc_ref(v_R_715_);
v_m0_716_ = lean_ctor_get(v_t_706_, 0);
lean_inc(v_m0_716_);
v_m1_717_ = lean_ctor_get(v_t_706_, 1);
lean_inc(v_m1_717_);
v_one_718_ = lean_ctor_get(v_b_714_, 3);
lean_inc(v_one_718_);
v_V_719_ = lean_ctor_get(v_b_714_, 4);
lean_inc_ref(v_V_719_);
v_H_720_ = lean_ctor_get(v_b_714_, 5);
lean_inc_ref(v_H_720_);
v___x_721_ = lp_SqPack_SqPack_O1_Tangent_Turn_ok(v_t_706_);
if (v___x_721_ == 0)
{
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_one_718_);
lean_dec(v_m1_717_);
lean_dec(v_m0_716_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
lean_dec_ref(v_t_706_);
lean_dec_ref(v_S_705_);
return v___x_721_;
}
else
{
lean_object* v___x_722_; lean_object* v___x_723_; uint8_t v___x_724_; 
v___x_722_ = lean_unsigned_to_nat(0u);
v___x_723_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0);
v___x_724_ = lean_int_dec_le(v___x_723_, v_c_707_);
if (v___x_724_ == 0)
{
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_one_718_);
lean_dec(v_m1_717_);
lean_dec(v_m0_716_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
lean_dec_ref(v_t_706_);
lean_dec_ref(v_S_705_);
return v___x_724_;
}
else
{
lean_object* v_h_725_; lean_object* v___x_726_; lean_object* v___x_727_; lean_object* v___x_728_; lean_object* v___x_729_; lean_object* v___x_730_; lean_object* v___x_731_; lean_object* v_zy_732_; lean_object* v___x_733_; lean_object* v___x_734_; lean_object* v___x_735_; lean_object* v___x_736_; lean_object* v___x_737_; lean_object* v___x_738_; lean_object* v_zx_739_; lean_object* v___x_740_; lean_object* v___x_741_; lean_object* v___x_742_; lean_object* v___x_743_; lean_object* v___x_744_; lean_object* v___x_745_; lean_object* v___x_746_; lean_object* v___x_747_; lean_object* v_qv_748_; uint8_t v_kind_749_; lean_object* v___x_750_; lean_object* v___f_751_; lean_object* v___f_752_; lean_object* v___f_753_; lean_object* v___f_754_; lean_object* v___f_755_; lean_object* v___f_756_; lean_object* v___f_757_; lean_object* v___f_758_; lean_object* v_pv_759_; lean_object* v_ph_760_; lean_object* v_qh_761_; lean_object* v___x_762_; lean_object* v___x_763_; lean_object* v_need_764_; lean_object* v___x_802_; lean_object* v___x_803_; uint8_t v___x_804_; 
v_h_725_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_714_);
v___x_726_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_709_, v_h_725_, v_m0_716_, v_y0_712_);
v___x_727_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_709_, v_h_725_, v_m0_716_, v_y1_713_);
v___x_728_ = lean_int_add(v___x_726_, v___x_727_);
lean_dec(v___x_727_);
lean_dec(v___x_726_);
v___x_729_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_709_, v_h_725_, v_m1_717_, v_y0_712_);
v___x_730_ = lean_int_add(v___x_728_, v___x_729_);
lean_dec(v___x_729_);
lean_dec(v___x_728_);
v___x_731_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_709_, v_h_725_, v_m1_717_, v_y1_713_);
v_zy_732_ = lean_int_add(v___x_730_, v___x_731_);
lean_dec(v___x_731_);
lean_dec(v___x_730_);
v___x_733_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_708_, v_h_725_, v_m0_716_, v_x0_710_);
v___x_734_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_708_, v_h_725_, v_m0_716_, v_x1_711_);
v___x_735_ = lean_int_add(v___x_733_, v___x_734_);
lean_dec(v___x_734_);
lean_dec(v___x_733_);
v___x_736_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_708_, v_h_725_, v_m1_717_, v_x0_710_);
v___x_737_ = lean_int_add(v___x_735_, v___x_736_);
lean_dec(v___x_736_);
lean_dec(v___x_735_);
v___x_738_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_708_, v_h_725_, v_m1_717_, v_x1_711_);
v_zx_739_ = lean_int_add(v___x_737_, v___x_738_);
lean_dec(v___x_738_);
lean_dec(v___x_737_);
lean_inc_ref_n(v_V_719_, 2);
v___x_740_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_A_708_, v_V_719_, v_h_725_, v_x0_710_, v_x1_711_);
v___x_741_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf_use___closed__0);
lean_inc_ref_n(v_H_720_, 2);
v___x_742_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_D_709_, v_H_720_, v_h_725_, v_y0_712_, v_y1_713_);
v___x_743_ = lean_obj_once(&lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0, &lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0_once, _init_lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1___closed__0);
lean_inc_ref_n(v_S_705_, 3);
v___x_744_ = lp_SqPack_SqPack_O1_Tangent_Shelf_list(v_S_705_, v_t_706_, v_c_707_, v_A_708_, v_x0_710_, v_x1_711_);
lean_inc(v_zy_732_);
lean_inc(v_x1_711_);
lean_inc(v_x0_710_);
lean_inc_ref(v_A_708_);
lean_inc_ref_n(v_t_706_, 2);
lean_inc_n(v_h_725_, 2);
v___x_745_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_pickOf___boxed), 9, 8);
lean_closure_set(v___x_745_, 0, v_V_719_);
lean_closure_set(v___x_745_, 1, v_h_725_);
lean_closure_set(v___x_745_, 2, v_t_706_);
lean_closure_set(v___x_745_, 3, v_A_708_);
lean_closure_set(v___x_745_, 4, v_x0_710_);
lean_closure_set(v___x_745_, 5, v_x1_711_);
lean_closure_set(v___x_745_, 6, v_zy_732_);
lean_closure_set(v___x_745_, 7, v___x_741_);
lean_inc(v_zx_739_);
lean_inc(v_y1_713_);
lean_inc(v_y0_712_);
lean_inc_ref(v_D_709_);
v___x_746_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_pickOf___boxed), 9, 8);
lean_closure_set(v___x_746_, 0, v_H_720_);
lean_closure_set(v___x_746_, 1, v_h_725_);
lean_closure_set(v___x_746_, 2, v_t_706_);
lean_closure_set(v___x_746_, 3, v_D_709_);
lean_closure_set(v___x_746_, 4, v_y0_712_);
lean_closure_set(v___x_746_, 5, v_y1_713_);
lean_closure_set(v___x_746_, 6, v_zx_739_);
lean_closure_set(v___x_746_, 7, v___x_743_);
v___x_747_ = lean_box(0);
v_qv_748_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__0(v_S_705_, v_t_706_, v_c_707_, v_A_708_, v_x0_710_, v_x1_711_, v_zy_732_, v___x_744_, v___x_747_);
lean_dec(v_zy_732_);
v_kind_749_ = lean_ctor_get_uint8(v_A_708_, sizeof(void*)*1);
v___x_750_ = lp_SqPack_SqPack_O1_Tangent_Shelf_list(v_S_705_, v_t_706_, v_c_707_, v_D_709_, v_y0_712_, v_y1_713_);
v___f_751_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__0));
v___f_752_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__1));
v___f_753_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__2));
v___f_754_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__3));
v___f_755_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__4));
v___f_756_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__5));
v___f_757_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__6));
v___f_758_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Shelf_bound___closed__7));
v_pv_759_ = lp_SqPack_SqPack_O1_Tangent_picksOf(v___x_740_, v___x_745_);
v_ph_760_ = lp_SqPack_SqPack_O1_Tangent_picksOf(v___x_742_, v___x_746_);
v_qh_761_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_Shelf_bound_spec__1(v_S_705_, v_t_706_, v_c_707_, v_D_709_, v_y0_712_, v_y1_713_, v_zx_739_, v___x_750_, v___x_747_);
lean_dec(v_zx_739_);
lean_dec_ref(v_t_706_);
v___x_762_ = lean_nat_to_int(v_one_718_);
v___x_763_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v_need_764_ = lean_int_mul(v___x_762_, v___x_763_);
lean_dec(v___x_762_);
v___x_802_ = lean_box(v_kind_749_);
v___x_803_ = lean_obj_tag_nat(v___x_802_);
lean_dec(v___x_802_);
v___x_804_ = lean_nat_dec_eq(v___x_803_, v___x_722_);
if (v___x_804_ == 0)
{
uint8_t v_kind_805_; lean_object* v___x_806_; lean_object* v___x_807_; uint8_t v___x_808_; 
v_kind_805_ = lean_ctor_get_uint8(v_D_709_, sizeof(void*)*1);
v___x_806_ = lean_box(v_kind_805_);
v___x_807_ = lean_obj_tag_nat(v___x_806_);
lean_dec(v___x_806_);
v___x_808_ = lean_nat_dec_eq(v___x_807_, v___x_722_);
if (v___x_808_ == 0)
{
goto v___jp_765_;
}
else
{
goto v___jp_800_;
}
}
else
{
goto v___jp_800_;
}
v___jp_765_:
{
uint8_t v___x_766_; 
lean_inc(v_pv_759_);
v___x_766_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_V_719_, v_A_708_, v_h_725_, v_pv_759_);
if (v___x_766_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec(v_m0_716_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_766_;
}
else
{
uint8_t v___x_767_; 
lean_inc(v_ph_760_);
v___x_767_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_H_720_, v_D_709_, v_h_725_, v_ph_760_);
if (v___x_767_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec(v_m0_716_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_767_;
}
else
{
lean_object* v___x_768_; lean_object* v___x_769_; lean_object* v___x_770_; uint8_t v___x_771_; 
lean_inc(v_qv_748_);
lean_inc(v_pv_759_);
v___x_768_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_709_, v_h_725_, v_V_719_, v_pv_759_, v_R_715_, v_qv_748_, v_y0_712_, v_m0_716_, v___f_751_, v___f_752_);
lean_inc(v_qh_761_);
lean_inc(v_ph_760_);
v___x_769_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_708_, v_h_725_, v_H_720_, v_ph_760_, v_R_715_, v_qh_761_, v_x0_710_, v_m0_716_, v___f_751_, v___f_752_);
v___x_770_ = lean_int_add(v___x_768_, v___x_769_);
lean_dec(v___x_769_);
lean_dec(v___x_768_);
v___x_771_ = lean_int_dec_le(v_need_764_, v___x_770_);
lean_dec(v___x_770_);
if (v___x_771_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec(v_m0_716_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_771_;
}
else
{
lean_object* v___x_772_; lean_object* v___x_773_; lean_object* v___x_774_; uint8_t v___x_775_; 
lean_inc(v_qv_748_);
lean_inc(v_pv_759_);
v___x_772_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_709_, v_h_725_, v_V_719_, v_pv_759_, v_R_715_, v_qv_748_, v_y1_713_, v_m0_716_, v___f_751_, v___f_752_);
lean_inc(v_qh_761_);
lean_inc(v_ph_760_);
v___x_773_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_708_, v_h_725_, v_H_720_, v_ph_760_, v_R_715_, v_qh_761_, v_x0_710_, v_m0_716_, v___f_753_, v___f_754_);
v___x_774_ = lean_int_add(v___x_772_, v___x_773_);
lean_dec(v___x_773_);
lean_dec(v___x_772_);
v___x_775_ = lean_int_dec_le(v_need_764_, v___x_774_);
lean_dec(v___x_774_);
if (v___x_775_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec(v_m0_716_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_775_;
}
else
{
lean_object* v___x_776_; lean_object* v___x_777_; lean_object* v___x_778_; uint8_t v___x_779_; 
lean_inc(v_qv_748_);
lean_inc(v_pv_759_);
v___x_776_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_709_, v_h_725_, v_V_719_, v_pv_759_, v_R_715_, v_qv_748_, v_y0_712_, v_m0_716_, v___f_753_, v___f_754_);
lean_inc(v_qh_761_);
lean_inc(v_ph_760_);
v___x_777_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_708_, v_h_725_, v_H_720_, v_ph_760_, v_R_715_, v_qh_761_, v_x1_711_, v_m0_716_, v___f_751_, v___f_752_);
v___x_778_ = lean_int_add(v___x_776_, v___x_777_);
lean_dec(v___x_777_);
lean_dec(v___x_776_);
v___x_779_ = lean_int_dec_le(v_need_764_, v___x_778_);
lean_dec(v___x_778_);
if (v___x_779_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec(v_m0_716_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_779_;
}
else
{
lean_object* v___x_780_; lean_object* v___x_781_; lean_object* v___x_782_; uint8_t v___x_783_; 
lean_inc(v_qv_748_);
lean_inc(v_pv_759_);
v___x_780_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_709_, v_h_725_, v_V_719_, v_pv_759_, v_R_715_, v_qv_748_, v_y1_713_, v_m0_716_, v___f_753_, v___f_754_);
lean_inc(v_qh_761_);
lean_inc(v_ph_760_);
v___x_781_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_708_, v_h_725_, v_H_720_, v_ph_760_, v_R_715_, v_qh_761_, v_x1_711_, v_m0_716_, v___f_753_, v___f_754_);
lean_dec(v_m0_716_);
v___x_782_ = lean_int_add(v___x_780_, v___x_781_);
lean_dec(v___x_781_);
lean_dec(v___x_780_);
v___x_783_ = lean_int_dec_le(v_need_764_, v___x_782_);
lean_dec(v___x_782_);
if (v___x_783_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_783_;
}
else
{
lean_object* v___x_784_; lean_object* v___x_785_; lean_object* v___x_786_; uint8_t v___x_787_; 
lean_inc(v_qv_748_);
lean_inc(v_pv_759_);
v___x_784_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_709_, v_h_725_, v_V_719_, v_pv_759_, v_R_715_, v_qv_748_, v_y0_712_, v_m1_717_, v___f_755_, v___f_756_);
lean_inc(v_qh_761_);
lean_inc(v_ph_760_);
v___x_785_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_708_, v_h_725_, v_H_720_, v_ph_760_, v_R_715_, v_qh_761_, v_x0_710_, v_m1_717_, v___f_755_, v___f_756_);
v___x_786_ = lean_int_add(v___x_784_, v___x_785_);
lean_dec(v___x_785_);
lean_dec(v___x_784_);
v___x_787_ = lean_int_dec_le(v_need_764_, v___x_786_);
lean_dec(v___x_786_);
if (v___x_787_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_787_;
}
else
{
lean_object* v___x_788_; lean_object* v___x_789_; lean_object* v___x_790_; uint8_t v___x_791_; 
lean_inc(v_qv_748_);
lean_inc(v_pv_759_);
v___x_788_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_709_, v_h_725_, v_V_719_, v_pv_759_, v_R_715_, v_qv_748_, v_y1_713_, v_m1_717_, v___f_755_, v___f_756_);
lean_inc(v_qh_761_);
lean_inc(v_ph_760_);
v___x_789_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_708_, v_h_725_, v_H_720_, v_ph_760_, v_R_715_, v_qh_761_, v_x0_710_, v_m1_717_, v___f_757_, v___f_758_);
lean_dec(v_x0_710_);
v___x_790_ = lean_int_add(v___x_788_, v___x_789_);
lean_dec(v___x_789_);
lean_dec(v___x_788_);
v___x_791_ = lean_int_dec_le(v_need_764_, v___x_790_);
lean_dec(v___x_790_);
if (v___x_791_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_791_;
}
else
{
lean_object* v___x_792_; lean_object* v___x_793_; lean_object* v___x_794_; uint8_t v___x_795_; 
lean_inc(v_qv_748_);
lean_inc(v_pv_759_);
v___x_792_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_709_, v_h_725_, v_V_719_, v_pv_759_, v_R_715_, v_qv_748_, v_y0_712_, v_m1_717_, v___f_757_, v___f_758_);
lean_dec(v_y0_712_);
lean_inc(v_qh_761_);
lean_inc(v_ph_760_);
v___x_793_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_708_, v_h_725_, v_H_720_, v_ph_760_, v_R_715_, v_qh_761_, v_x1_711_, v_m1_717_, v___f_755_, v___f_756_);
v___x_794_ = lean_int_add(v___x_792_, v___x_793_);
lean_dec(v___x_793_);
lean_dec(v___x_792_);
v___x_795_ = lean_int_dec_le(v_need_764_, v___x_794_);
lean_dec(v___x_794_);
if (v___x_795_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_x1_711_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_795_;
}
else
{
lean_object* v___x_796_; lean_object* v___x_797_; lean_object* v___x_798_; uint8_t v___x_799_; 
v___x_796_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__8(v_D_709_, v_h_725_, v_V_719_, v_pv_759_, v_R_715_, v_qv_748_, v_y1_713_, v_m1_717_, v___f_757_, v___f_758_);
lean_dec(v_y1_713_);
lean_dec_ref(v_V_719_);
lean_dec_ref(v_D_709_);
v___x_797_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound___lam__12(v_A_708_, v_h_725_, v_H_720_, v_ph_760_, v_R_715_, v_qh_761_, v_x1_711_, v_m1_717_, v___f_757_, v___f_758_);
lean_dec(v_m1_717_);
lean_dec(v_x1_711_);
lean_dec_ref(v_R_715_);
lean_dec_ref(v_H_720_);
lean_dec(v_h_725_);
lean_dec_ref(v_A_708_);
v___x_798_ = lean_int_add(v___x_796_, v___x_797_);
lean_dec(v___x_797_);
lean_dec(v___x_796_);
v___x_799_ = lean_int_dec_le(v_need_764_, v___x_798_);
lean_dec(v___x_798_);
lean_dec(v_need_764_);
return v___x_799_;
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
v___jp_800_:
{
uint8_t v___x_801_; 
v___x_801_ = lean_int_dec_lt(v___x_723_, v_m0_716_);
if (v___x_801_ == 0)
{
lean_dec(v_need_764_);
lean_dec(v_qh_761_);
lean_dec(v_ph_760_);
lean_dec(v_pv_759_);
lean_dec(v_qv_748_);
lean_dec(v_h_725_);
lean_dec_ref(v_H_720_);
lean_dec_ref(v_V_719_);
lean_dec(v_m1_717_);
lean_dec(v_m0_716_);
lean_dec_ref(v_R_715_);
lean_dec(v_y1_713_);
lean_dec(v_y0_712_);
lean_dec(v_x1_711_);
lean_dec(v_x0_710_);
lean_dec_ref(v_D_709_);
lean_dec_ref(v_A_708_);
return v___x_801_;
}
else
{
goto v___jp_765_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_bound___boxed(lean_object* v_S_809_, lean_object* v_t_810_, lean_object* v_c_811_, lean_object* v_A_812_, lean_object* v_D_813_, lean_object* v_x0_814_, lean_object* v_x1_815_, lean_object* v_y0_816_, lean_object* v_y1_817_){
_start:
{
uint8_t v_res_818_; lean_object* v_r_819_; 
v_res_818_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound(v_S_809_, v_t_810_, v_c_811_, v_A_812_, v_D_813_, v_x0_814_, v_x1_815_, v_y0_816_, v_y1_817_);
lean_dec(v_c_811_);
v_r_819_ = lean_box(v_res_818_);
return v_r_819_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_midC(lean_object* v_m0_820_, lean_object* v_m1_821_){
_start:
{
lean_object* v___x_822_; lean_object* v___x_823_; lean_object* v___x_824_; lean_object* v___x_825_; lean_object* v___x_826_; lean_object* v___x_827_; lean_object* v___x_828_; lean_object* v___x_829_; lean_object* v___x_830_; lean_object* v___x_831_; lean_object* v___x_832_; 
v___x_822_ = lean_cstr_to_nat("562949953421312");
v___x_823_ = lean_cstr_to_nat("288230376151711744");
v___x_824_ = lean_int_add(v_m0_820_, v_m1_821_);
v___x_825_ = l_Int_toNat(v___x_824_);
lean_dec(v___x_824_);
v___x_826_ = lean_nat_mul(v___x_825_, v___x_825_);
lean_dec(v___x_825_);
v___x_827_ = lean_nat_add(v___x_823_, v___x_826_);
lean_dec(v___x_826_);
v___x_828_ = lp_SqPack_SqPack_O1_Tangent_root(v___x_827_);
lean_dec(v___x_827_);
v___x_829_ = lean_unsigned_to_nat(1u);
v___x_830_ = lean_nat_add(v___x_828_, v___x_829_);
lean_dec(v___x_828_);
v___x_831_ = lean_nat_div(v___x_822_, v___x_830_);
lean_dec(v___x_830_);
v___x_832_ = lean_nat_to_int(v___x_831_);
return v___x_832_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_midC___boxed(lean_object* v_m0_833_, lean_object* v_m1_834_){
_start:
{
lean_object* v_res_835_; 
v_res_835_ = lp_SqPack_SqPack_O1_Tangent_midC(v_m0_833_, v_m1_834_);
lean_dec(v_m1_834_);
lean_dec(v_m0_833_);
return v_res_835_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_solve(lean_object* v_S_836_, lean_object* v_edge_837_, lean_object* v_A_838_, lean_object* v_D_839_, lean_object* v_x_840_, lean_object* v_x_841_, lean_object* v_x_842_, lean_object* v_x_843_, lean_object* v_x_844_){
_start:
{
lean_object* v_zero_845_; uint8_t v_isZero_846_; 
v_zero_845_ = lean_unsigned_to_nat(0u);
v_isZero_846_ = lean_nat_dec_eq(v_x_840_, v_zero_845_);
if (v_isZero_846_ == 1)
{
uint8_t v___x_847_; 
lean_dec_ref(v_x_844_);
lean_dec_ref(v_x_843_);
lean_dec(v_x_842_);
lean_dec(v_x_841_);
lean_dec(v_x_840_);
lean_dec_ref(v_D_839_);
lean_dec_ref(v_A_838_);
lean_dec_ref(v_S_836_);
v___x_847_ = 0;
return v___x_847_;
}
else
{
lean_object* v_b_848_; lean_object* v_P_849_; lean_object* v_w_850_; lean_object* v___x_851_; lean_object* v___x_852_; lean_object* v___x_853_; lean_object* v_u_854_; lean_object* v_fst_855_; lean_object* v_snd_856_; uint8_t v___x_857_; 
v_b_848_ = lean_ctor_get(v_S_836_, 0);
v_P_849_ = lean_ctor_get(v_b_848_, 0);
v_w_850_ = lean_ctor_get(v_b_848_, 1);
v___x_851_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_848_);
v___x_852_ = lean_nat_mul(v_P_849_, v_w_850_);
v___x_853_ = lean_nat_to_int(v___x_852_);
v_u_854_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_A_838_, v___x_851_, v_edge_837_, v___x_853_, v_x_841_, v_x_842_, v_x_843_);
v_fst_855_ = lean_ctor_get(v_u_854_, 0);
v_snd_856_ = lean_ctor_get(v_u_854_, 1);
v___x_857_ = lean_int_dec_lt(v_snd_856_, v_fst_855_);
if (v___x_857_ == 0)
{
lean_object* v_v_858_; lean_object* v_fst_859_; lean_object* v_snd_860_; uint8_t v___x_861_; 
v_v_858_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_D_839_, v___x_851_, v_edge_837_, v___x_853_, v_x_841_, v_x_842_, v_x_844_);
lean_dec(v___x_853_);
lean_dec(v___x_851_);
v_fst_859_ = lean_ctor_get(v_v_858_, 0);
v_snd_860_ = lean_ctor_get(v_v_858_, 1);
v___x_861_ = lean_int_dec_lt(v_snd_860_, v_fst_859_);
if (v___x_861_ == 0)
{
lean_object* v___x_862_; lean_object* v___x_863_; uint8_t v___x_864_; 
lean_inc(v_x_842_);
lean_inc(v_x_841_);
v___x_862_ = lp_SqPack_SqPack_O1_Tangent_turnOf(v_x_841_, v_x_842_);
v___x_863_ = lp_SqPack_SqPack_O1_Tangent_midC(v_x_841_, v_x_842_);
lean_inc(v_snd_860_);
lean_inc(v_fst_859_);
lean_inc(v_snd_856_);
lean_inc(v_fst_855_);
lean_inc_ref(v_D_839_);
lean_inc_ref(v_A_838_);
lean_inc_ref(v_S_836_);
v___x_864_ = lp_SqPack_SqPack_O1_Tangent_Shelf_bound(v_S_836_, v___x_862_, v___x_863_, v_A_838_, v_D_839_, v_fst_855_, v_snd_856_, v_fst_859_, v_snd_860_);
lean_dec(v___x_863_);
if (v___x_864_ == 0)
{
lean_object* v_one_865_; lean_object* v_n_866_; lean_object* v___x_867_; lean_object* v___x_868_; uint8_t v___x_869_; 
v_one_865_ = lean_unsigned_to_nat(1u);
v_n_866_ = lean_nat_sub(v_x_840_, v_one_865_);
lean_dec(v_x_840_);
lean_inc(v_P_849_);
v___x_867_ = lean_nat_to_int(v_P_849_);
v___x_868_ = lp_SqPack_SqPack_O1_Tangent_pick(v___x_867_, v_A_838_, v_D_839_, v_x_841_, v_x_842_, v_u_854_, v_v_858_);
lean_dec(v___x_867_);
v___x_869_ = lean_nat_dec_eq(v___x_868_, v_zero_845_);
if (v___x_869_ == 0)
{
uint8_t v___x_870_; 
v___x_870_ = lean_nat_dec_eq(v___x_868_, v_one_865_);
if (v___x_870_ == 0)
{
lean_object* v___x_872_; uint8_t v_isShared_873_; uint8_t v_isSharedCheck_885_; 
lean_inc(v_snd_860_);
lean_inc(v_fst_859_);
v_isSharedCheck_885_ = !lean_is_exclusive(v_v_858_);
if (v_isSharedCheck_885_ == 0)
{
lean_object* v_unused_886_; lean_object* v_unused_887_; 
v_unused_886_ = lean_ctor_get(v_v_858_, 1);
lean_dec(v_unused_886_);
v_unused_887_ = lean_ctor_get(v_v_858_, 0);
lean_dec(v_unused_887_);
v___x_872_ = v_v_858_;
v_isShared_873_ = v_isSharedCheck_885_;
goto v_resetjp_871_;
}
else
{
lean_dec(v_v_858_);
v___x_872_ = lean_box(0);
v_isShared_873_ = v_isSharedCheck_885_;
goto v_resetjp_871_;
}
v_resetjp_871_:
{
lean_object* v___x_874_; uint8_t v___x_875_; 
v___x_874_ = lean_unsigned_to_nat(2u);
v___x_875_ = lean_nat_dec_eq(v___x_868_, v___x_874_);
lean_dec(v___x_868_);
if (v___x_875_ == 0)
{
lean_del_object(v___x_872_);
lean_dec(v_n_866_);
lean_dec(v_snd_860_);
lean_dec(v_fst_859_);
lean_dec_ref(v_u_854_);
lean_dec(v_x_842_);
lean_dec(v_x_841_);
lean_dec_ref(v_D_839_);
lean_dec_ref(v_A_838_);
lean_dec_ref(v_S_836_);
return v___x_864_;
}
else
{
lean_object* v___x_876_; lean_object* v___x_877_; lean_object* v___x_878_; lean_object* v___x_880_; 
v___x_876_ = lean_int_add(v_fst_859_, v_snd_860_);
v___x_877_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0);
v___x_878_ = lean_int_ediv(v___x_876_, v___x_877_);
lean_dec(v___x_876_);
lean_inc(v___x_878_);
if (v_isShared_873_ == 0)
{
lean_ctor_set(v___x_872_, 1, v___x_878_);
v___x_880_ = v___x_872_;
goto v_reusejp_879_;
}
else
{
lean_object* v_reuseFailAlloc_884_; 
v_reuseFailAlloc_884_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_884_, 0, v_fst_859_);
lean_ctor_set(v_reuseFailAlloc_884_, 1, v___x_878_);
v___x_880_ = v_reuseFailAlloc_884_;
goto v_reusejp_879_;
}
v_reusejp_879_:
{
uint8_t v___x_881_; 
lean_inc_ref(v_u_854_);
lean_inc(v_x_842_);
lean_inc(v_x_841_);
lean_inc(v_n_866_);
lean_inc_ref(v_D_839_);
lean_inc_ref(v_A_838_);
lean_inc_ref(v_S_836_);
v___x_881_ = lp_SqPack_SqPack_O1_Tangent_Shelf_solve(v_S_836_, v_edge_837_, v_A_838_, v_D_839_, v_n_866_, v_x_841_, v_x_842_, v_u_854_, v___x_880_);
if (v___x_881_ == 0)
{
lean_dec(v___x_878_);
lean_dec(v_n_866_);
lean_dec(v_snd_860_);
lean_dec_ref(v_u_854_);
lean_dec(v_x_842_);
lean_dec(v_x_841_);
lean_dec_ref(v_D_839_);
lean_dec_ref(v_A_838_);
lean_dec_ref(v_S_836_);
return v___x_864_;
}
else
{
lean_object* v___x_882_; 
v___x_882_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_882_, 0, v___x_878_);
lean_ctor_set(v___x_882_, 1, v_snd_860_);
v_x_840_ = v_n_866_;
v_x_843_ = v_u_854_;
v_x_844_ = v___x_882_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_889_; uint8_t v_isShared_890_; uint8_t v_isSharedCheck_900_; 
lean_inc(v_snd_856_);
lean_inc(v_fst_855_);
lean_dec(v___x_868_);
v_isSharedCheck_900_ = !lean_is_exclusive(v_u_854_);
if (v_isSharedCheck_900_ == 0)
{
lean_object* v_unused_901_; lean_object* v_unused_902_; 
v_unused_901_ = lean_ctor_get(v_u_854_, 1);
lean_dec(v_unused_901_);
v_unused_902_ = lean_ctor_get(v_u_854_, 0);
lean_dec(v_unused_902_);
v___x_889_ = v_u_854_;
v_isShared_890_ = v_isSharedCheck_900_;
goto v_resetjp_888_;
}
else
{
lean_dec(v_u_854_);
v___x_889_ = lean_box(0);
v_isShared_890_ = v_isSharedCheck_900_;
goto v_resetjp_888_;
}
v_resetjp_888_:
{
lean_object* v___x_891_; lean_object* v___x_892_; lean_object* v___x_893_; lean_object* v___x_895_; 
v___x_891_ = lean_int_add(v_fst_855_, v_snd_856_);
v___x_892_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0);
v___x_893_ = lean_int_ediv(v___x_891_, v___x_892_);
lean_dec(v___x_891_);
lean_inc(v___x_893_);
if (v_isShared_890_ == 0)
{
lean_ctor_set(v___x_889_, 1, v___x_893_);
v___x_895_ = v___x_889_;
goto v_reusejp_894_;
}
else
{
lean_object* v_reuseFailAlloc_899_; 
v_reuseFailAlloc_899_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_899_, 0, v_fst_855_);
lean_ctor_set(v_reuseFailAlloc_899_, 1, v___x_893_);
v___x_895_ = v_reuseFailAlloc_899_;
goto v_reusejp_894_;
}
v_reusejp_894_:
{
uint8_t v___x_896_; 
lean_inc_ref(v_v_858_);
lean_inc(v_x_842_);
lean_inc(v_x_841_);
lean_inc(v_n_866_);
lean_inc_ref(v_D_839_);
lean_inc_ref(v_A_838_);
lean_inc_ref(v_S_836_);
v___x_896_ = lp_SqPack_SqPack_O1_Tangent_Shelf_solve(v_S_836_, v_edge_837_, v_A_838_, v_D_839_, v_n_866_, v_x_841_, v_x_842_, v___x_895_, v_v_858_);
if (v___x_896_ == 0)
{
lean_dec(v___x_893_);
lean_dec(v_n_866_);
lean_dec_ref(v_v_858_);
lean_dec(v_snd_856_);
lean_dec(v_x_842_);
lean_dec(v_x_841_);
lean_dec_ref(v_D_839_);
lean_dec_ref(v_A_838_);
lean_dec_ref(v_S_836_);
return v___x_864_;
}
else
{
lean_object* v___x_897_; 
v___x_897_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_897_, 0, v___x_893_);
lean_ctor_set(v___x_897_, 1, v_snd_856_);
v_x_840_ = v_n_866_;
v_x_843_ = v___x_897_;
v_x_844_ = v_v_858_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_903_; lean_object* v___x_904_; lean_object* v___x_905_; uint8_t v___x_906_; 
lean_dec(v___x_868_);
v___x_903_ = lean_int_add(v_x_841_, v_x_842_);
v___x_904_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_diagZ___closed__0);
v___x_905_ = lean_int_ediv(v___x_903_, v___x_904_);
lean_dec(v___x_903_);
lean_inc_ref(v_v_858_);
lean_inc_ref(v_u_854_);
lean_inc(v___x_905_);
lean_inc(v_n_866_);
lean_inc_ref(v_D_839_);
lean_inc_ref(v_A_838_);
lean_inc_ref(v_S_836_);
v___x_906_ = lp_SqPack_SqPack_O1_Tangent_Shelf_solve(v_S_836_, v_edge_837_, v_A_838_, v_D_839_, v_n_866_, v_x_841_, v___x_905_, v_u_854_, v_v_858_);
if (v___x_906_ == 0)
{
lean_dec(v___x_905_);
lean_dec(v_n_866_);
lean_dec_ref(v_v_858_);
lean_dec_ref(v_u_854_);
lean_dec(v_x_842_);
lean_dec_ref(v_D_839_);
lean_dec_ref(v_A_838_);
lean_dec_ref(v_S_836_);
return v___x_864_;
}
else
{
v_x_840_ = v_n_866_;
v_x_841_ = v___x_905_;
v_x_843_ = v_u_854_;
v_x_844_ = v_v_858_;
goto _start;
}
}
}
else
{
lean_dec_ref(v_v_858_);
lean_dec_ref(v_u_854_);
lean_dec(v_x_842_);
lean_dec(v_x_841_);
lean_dec(v_x_840_);
lean_dec_ref(v_D_839_);
lean_dec_ref(v_A_838_);
lean_dec_ref(v_S_836_);
return v___x_864_;
}
}
else
{
lean_dec_ref(v_v_858_);
lean_dec_ref(v_u_854_);
lean_dec(v_x_842_);
lean_dec(v_x_841_);
lean_dec(v_x_840_);
lean_dec_ref(v_D_839_);
lean_dec_ref(v_A_838_);
lean_dec_ref(v_S_836_);
return v___x_861_;
}
}
else
{
lean_dec_ref(v_u_854_);
lean_dec(v___x_853_);
lean_dec(v___x_851_);
lean_dec_ref(v_x_844_);
lean_dec(v_x_842_);
lean_dec(v_x_841_);
lean_dec(v_x_840_);
lean_dec_ref(v_D_839_);
lean_dec_ref(v_A_838_);
lean_dec_ref(v_S_836_);
return v___x_857_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_solve___boxed(lean_object* v_S_908_, lean_object* v_edge_909_, lean_object* v_A_910_, lean_object* v_D_911_, lean_object* v_x_912_, lean_object* v_x_913_, lean_object* v_x_914_, lean_object* v_x_915_, lean_object* v_x_916_){
_start:
{
uint8_t v_res_917_; lean_object* v_r_918_; 
v_res_917_ = lp_SqPack_SqPack_O1_Tangent_Shelf_solve(v_S_908_, v_edge_909_, v_A_910_, v_D_911_, v_x_912_, v_x_913_, v_x_914_, v_x_915_, v_x_916_);
lean_dec(v_edge_909_);
v_r_918_ = lean_box(v_res_917_);
return v_r_918_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(lean_object* v_S_919_, lean_object* v_p_920_, lean_object* v_k_921_){
_start:
{
lean_object* v_b_922_; lean_object* v_scaled_923_; lean_object* v_P_924_; lean_object* v_w_925_; uint8_t v___x_926_; lean_object* v___x_927_; lean_object* v___x_928_; lean_object* v___x_929_; lean_object* v___x_930_; lean_object* v___x_931_; 
v_b_922_ = lean_ctor_get(v_S_919_, 0);
v_scaled_923_ = lean_ctor_get(v_p_920_, 1);
v_P_924_ = lean_ctor_get(v_b_922_, 0);
v_w_925_ = lean_ctor_get(v_b_922_, 1);
v___x_926_ = lean_nat_dec_lt(v_k_921_, v_scaled_923_);
v___x_927_ = lean_unsigned_to_nat(1u);
v___x_928_ = lean_nat_shiftr(v_P_924_, v___x_927_);
v___x_929_ = lean_nat_mul(v___x_928_, v_w_925_);
v___x_930_ = lean_nat_sub(v___x_929_, v___x_928_);
lean_dec(v___x_928_);
v___x_931_ = lp_SqPack_SqPack_O1_Tangent_axes(v___x_926_, v___x_929_, v___x_930_);
return v___x_931_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes___boxed(lean_object* v_S_932_, lean_object* v_p_933_, lean_object* v_k_934_){
_start:
{
lean_object* v_res_935_; 
v_res_935_ = lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(v_S_932_, v_p_933_, v_k_934_);
lean_dec(v_k_934_);
lean_dec_ref(v_p_933_);
lean_dec_ref(v_S_932_);
return v_res_935_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0_spec__0(lean_object* v_p_936_, lean_object* v_k_937_, lean_object* v_val_938_, lean_object* v_S_939_, lean_object* v_x_940_){
_start:
{
if (lean_obj_tag(v_x_940_) == 0)
{
uint8_t v___x_941_; 
lean_dec_ref(v_S_939_);
lean_dec_ref(v_val_938_);
lean_dec_ref(v_p_936_);
v___x_941_ = 1;
return v___x_941_;
}
else
{
lean_object* v_head_942_; lean_object* v_tail_943_; lean_object* v_edge_944_; lean_object* v_fuel_945_; lean_object* v___x_946_; lean_object* v___x_947_; lean_object* v___x_948_; lean_object* v___x_949_; lean_object* v___x_950_; lean_object* v___x_951_; lean_object* v___x_952_; lean_object* v___x_953_; lean_object* v___x_954_; uint8_t v___x_955_; 
v_head_942_ = lean_ctor_get(v_x_940_, 0);
lean_inc(v_head_942_);
v_tail_943_ = lean_ctor_get(v_x_940_, 1);
lean_inc(v_tail_943_);
lean_dec_ref_known(v_x_940_, 2);
v_edge_944_ = lean_ctor_get(v_p_936_, 0);
v_fuel_945_ = lean_ctor_get(v_p_936_, 2);
v___x_946_ = lean_unsigned_to_nat(1048576u);
v___x_947_ = lean_nat_mul(v_k_937_, v___x_946_);
v___x_948_ = lean_nat_to_int(v___x_947_);
v___x_949_ = lean_unsigned_to_nat(1u);
v___x_950_ = lean_nat_add(v_k_937_, v___x_949_);
v___x_951_ = lean_nat_mul(v___x_950_, v___x_946_);
lean_dec(v___x_950_);
v___x_952_ = lean_nat_to_int(v___x_951_);
lean_inc_n(v_edge_944_, 2);
v___x_953_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_938_, v_edge_944_);
v___x_954_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_head_942_, v_edge_944_);
lean_inc(v_fuel_945_);
lean_inc_ref(v_val_938_);
lean_inc_ref(v_S_939_);
v___x_955_ = lp_SqPack_SqPack_O1_Tangent_Shelf_solve(v_S_939_, v_edge_944_, v_val_938_, v_head_942_, v_fuel_945_, v___x_948_, v___x_952_, v___x_953_, v___x_954_);
if (v___x_955_ == 0)
{
lean_dec(v_tail_943_);
lean_dec_ref(v_S_939_);
lean_dec_ref(v_val_938_);
lean_dec_ref(v_p_936_);
return v___x_955_;
}
else
{
v_x_940_ = v_tail_943_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0_spec__0___boxed(lean_object* v_p_957_, lean_object* v_k_958_, lean_object* v_val_959_, lean_object* v_S_960_, lean_object* v_x_961_){
_start:
{
uint8_t v_res_962_; lean_object* v_r_963_; 
v_res_962_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0_spec__0(v_p_957_, v_k_958_, v_val_959_, v_S_960_, v_x_961_);
lean_dec(v_k_958_);
v_r_963_ = lean_box(v_res_962_);
return v_r_963_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0(lean_object* v_p_964_, lean_object* v_k_965_, lean_object* v_val_966_, lean_object* v_S_967_, lean_object* v_x_968_){
_start:
{
if (lean_obj_tag(v_x_968_) == 0)
{
uint8_t v___x_969_; 
lean_dec_ref(v_S_967_);
lean_dec_ref(v_val_966_);
lean_dec_ref(v_p_964_);
v___x_969_ = 1;
return v___x_969_;
}
else
{
lean_object* v_head_970_; lean_object* v_tail_971_; lean_object* v_edge_972_; lean_object* v_fuel_973_; lean_object* v___x_974_; lean_object* v___x_975_; lean_object* v___x_976_; lean_object* v___x_977_; lean_object* v___x_978_; lean_object* v___x_979_; lean_object* v___x_980_; lean_object* v___x_981_; lean_object* v___x_982_; uint8_t v___x_983_; 
v_head_970_ = lean_ctor_get(v_x_968_, 0);
lean_inc(v_head_970_);
v_tail_971_ = lean_ctor_get(v_x_968_, 1);
lean_inc(v_tail_971_);
lean_dec_ref_known(v_x_968_, 2);
v_edge_972_ = lean_ctor_get(v_p_964_, 0);
v_fuel_973_ = lean_ctor_get(v_p_964_, 2);
v___x_974_ = lean_unsigned_to_nat(1048576u);
v___x_975_ = lean_nat_mul(v_k_965_, v___x_974_);
v___x_976_ = lean_nat_to_int(v___x_975_);
v___x_977_ = lean_unsigned_to_nat(1u);
v___x_978_ = lean_nat_add(v_k_965_, v___x_977_);
v___x_979_ = lean_nat_mul(v___x_978_, v___x_974_);
lean_dec(v___x_978_);
v___x_980_ = lean_nat_to_int(v___x_979_);
lean_inc_n(v_edge_972_, 2);
v___x_981_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_966_, v_edge_972_);
v___x_982_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_head_970_, v_edge_972_);
lean_inc(v_fuel_973_);
lean_inc_ref(v_val_966_);
lean_inc_ref(v_S_967_);
v___x_983_ = lp_SqPack_SqPack_O1_Tangent_Shelf_solve(v_S_967_, v_edge_972_, v_val_966_, v_head_970_, v_fuel_973_, v___x_976_, v___x_980_, v___x_981_, v___x_982_);
if (v___x_983_ == 0)
{
lean_dec(v_tail_971_);
lean_dec_ref(v_S_967_);
lean_dec_ref(v_val_966_);
lean_dec_ref(v_p_964_);
return v___x_983_;
}
else
{
uint8_t v___x_984_; 
v___x_984_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0_spec__0(v_p_964_, v_k_965_, v_val_966_, v_S_967_, v_tail_971_);
return v___x_984_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0___boxed(lean_object* v_p_985_, lean_object* v_k_986_, lean_object* v_val_987_, lean_object* v_S_988_, lean_object* v_x_989_){
_start:
{
uint8_t v_res_990_; lean_object* v_r_991_; 
v_res_990_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0(v_p_985_, v_k_986_, v_val_987_, v_S_988_, v_x_989_);
lean_dec(v_k_986_);
v_r_991_ = lean_box(v_res_990_);
return v_r_991_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_task(lean_object* v_S_992_, lean_object* v_p_993_, lean_object* v_k_994_, lean_object* v_i_995_){
_start:
{
lean_object* v___x_996_; lean_object* v___x_997_; 
v___x_996_ = lp_SqPack_SqPack_O1_Tangent_Shelf_halfAxes(v_S_992_, v_p_993_, v_k_994_);
v___x_997_ = l_List_get_x3fInternal___redArg(v___x_996_, v_i_995_);
if (lean_obj_tag(v___x_997_) == 0)
{
uint8_t v___x_998_; 
lean_dec(v___x_996_);
lean_dec_ref(v_p_993_);
lean_dec_ref(v_S_992_);
v___x_998_ = 1;
return v___x_998_;
}
else
{
lean_object* v_val_999_; uint8_t v___x_1000_; 
v_val_999_ = lean_ctor_get(v___x_997_, 0);
lean_inc(v_val_999_);
lean_dec_ref_known(v___x_997_, 1);
v___x_1000_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_task_spec__0(v_p_993_, v_k_994_, v_val_999_, v_S_992_, v___x_996_);
return v___x_1000_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_task___boxed(lean_object* v_S_1001_, lean_object* v_p_1002_, lean_object* v_k_1003_, lean_object* v_i_1004_){
_start:
{
uint8_t v_res_1005_; lean_object* v_r_1006_; 
v_res_1005_ = lp_SqPack_SqPack_O1_Tangent_Shelf_task(v_S_1001_, v_p_1002_, v_k_1003_, v_i_1004_);
lean_dec(v_k_1003_);
v_r_1006_ = lean_box(v_res_1005_);
return v_r_1006_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_part_spec__0(lean_object* v_R_1007_, lean_object* v_r_1008_, lean_object* v___x_1009_, lean_object* v_S_1010_, lean_object* v_p_1011_, lean_object* v_x_1012_){
_start:
{
if (lean_obj_tag(v_x_1012_) == 0)
{
uint8_t v___x_1013_; 
lean_dec_ref(v_p_1011_);
lean_dec_ref(v_S_1010_);
v___x_1013_ = 1;
return v___x_1013_;
}
else
{
lean_object* v_head_1014_; lean_object* v_tail_1015_; lean_object* v___x_1016_; lean_object* v___x_1017_; lean_object* v___x_1018_; lean_object* v___x_1019_; uint8_t v___x_1020_; 
v_head_1014_ = lean_ctor_get(v_x_1012_, 0);
v_tail_1015_ = lean_ctor_get(v_x_1012_, 1);
v___x_1016_ = lean_unsigned_to_nat(256u);
v___x_1017_ = lean_nat_mul(v_head_1014_, v_R_1007_);
v___x_1018_ = lean_nat_add(v___x_1017_, v_r_1008_);
lean_dec(v___x_1017_);
v___x_1019_ = lean_nat_div(v___x_1018_, v___x_1009_);
v___x_1020_ = lean_nat_dec_le(v___x_1016_, v___x_1019_);
if (v___x_1020_ == 0)
{
lean_object* v___x_1021_; uint8_t v___x_1022_; 
v___x_1021_ = lean_nat_mod(v___x_1018_, v___x_1009_);
lean_dec(v___x_1018_);
lean_inc_ref(v_p_1011_);
lean_inc_ref(v_S_1010_);
v___x_1022_ = lp_SqPack_SqPack_O1_Tangent_Shelf_task(v_S_1010_, v_p_1011_, v___x_1019_, v___x_1021_);
lean_dec(v___x_1019_);
if (v___x_1022_ == 0)
{
lean_dec_ref(v_p_1011_);
lean_dec_ref(v_S_1010_);
return v___x_1022_;
}
else
{
v_x_1012_ = v_tail_1015_;
goto _start;
}
}
else
{
lean_dec(v___x_1019_);
lean_dec(v___x_1018_);
v_x_1012_ = v_tail_1015_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_part_spec__0___boxed(lean_object* v_R_1025_, lean_object* v_r_1026_, lean_object* v___x_1027_, lean_object* v_S_1028_, lean_object* v_p_1029_, lean_object* v_x_1030_){
_start:
{
uint8_t v_res_1031_; lean_object* v_r_1032_; 
v_res_1031_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_part_spec__0(v_R_1025_, v_r_1026_, v___x_1027_, v_S_1028_, v_p_1029_, v_x_1030_);
lean_dec(v_x_1030_);
lean_dec(v___x_1027_);
lean_dec(v_r_1026_);
lean_dec(v_R_1025_);
v_r_1032_ = lean_box(v_res_1031_);
return v_r_1032_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_part(lean_object* v_S_1033_, lean_object* v_p_1034_, lean_object* v_R_1035_, lean_object* v_r_1036_){
_start:
{
lean_object* v_b_1037_; lean_object* v_P_1038_; lean_object* v_w_1039_; lean_object* v___x_1040_; lean_object* v___x_1041_; lean_object* v___x_1042_; lean_object* v___x_1043_; lean_object* v___x_1044_; lean_object* v___x_1045_; lean_object* v___x_1046_; lean_object* v___x_1047_; uint8_t v___x_1048_; 
v_b_1037_ = lean_ctor_get(v_S_1033_, 0);
v_P_1038_ = lean_ctor_get(v_b_1037_, 0);
v_w_1039_ = lean_ctor_get(v_b_1037_, 1);
v___x_1040_ = lean_unsigned_to_nat(256u);
v___x_1041_ = lean_nat_mul(v_P_1038_, v_w_1039_);
v___x_1042_ = lean_unsigned_to_nat(1u);
v___x_1043_ = lean_nat_add(v___x_1041_, v___x_1042_);
lean_dec(v___x_1041_);
v___x_1044_ = lean_nat_mul(v___x_1040_, v___x_1043_);
v___x_1045_ = lean_nat_div(v___x_1044_, v_R_1035_);
lean_dec(v___x_1044_);
v___x_1046_ = lean_nat_add(v___x_1045_, v___x_1042_);
lean_dec(v___x_1045_);
v___x_1047_ = l_List_range(v___x_1046_);
v___x_1048_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_part_spec__0(v_R_1035_, v_r_1036_, v___x_1043_, v_S_1033_, v_p_1034_, v___x_1047_);
lean_dec(v___x_1047_);
lean_dec(v___x_1043_);
return v___x_1048_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_part___boxed(lean_object* v_S_1049_, lean_object* v_p_1050_, lean_object* v_R_1051_, lean_object* v_r_1052_){
_start:
{
uint8_t v_res_1053_; lean_object* v_r_1054_; 
v_res_1053_ = lp_SqPack_SqPack_O1_Tangent_Shelf_part(v_S_1049_, v_p_1050_, v_R_1051_, v_r_1052_);
lean_dec(v_r_1052_);
lean_dec(v_R_1051_);
v_r_1054_ = lean_box(v_res_1053_);
return v_r_1054_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__2(lean_object* v___x_1055_, lean_object* v_i_1056_, lean_object* v___x_1057_, lean_object* v___x_1058_, lean_object* v_x_1059_){
_start:
{
if (lean_obj_tag(v_x_1059_) == 0)
{
uint8_t v___x_1060_; 
v___x_1060_ = 1;
return v___x_1060_;
}
else
{
lean_object* v_head_1061_; lean_object* v_tail_1062_; lean_object* v___x_1063_; lean_object* v___x_1064_; lean_object* v___x_1065_; lean_object* v___x_1066_; lean_object* v___x_1067_; uint8_t v___x_1068_; 
v_head_1061_ = lean_ctor_get(v_x_1059_, 0);
v_tail_1062_ = lean_ctor_get(v_x_1059_, 1);
v___x_1063_ = lean_unsigned_to_nat(1u);
v___x_1064_ = lean_nat_sub(v___x_1055_, v___x_1063_);
v___x_1065_ = lean_nat_sub(v___x_1064_, v_i_1056_);
lean_dec(v___x_1064_);
v___x_1066_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v___x_1057_, v___x_1065_, v_head_1061_);
lean_dec(v___x_1065_);
v___x_1067_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v___x_1057_, v_i_1056_, v_head_1061_);
v___x_1068_ = lean_nat_dec_eq(v___x_1066_, v___x_1067_);
lean_dec(v___x_1066_);
if (v___x_1068_ == 0)
{
lean_dec(v___x_1067_);
return v___x_1068_;
}
else
{
lean_object* v___x_1069_; lean_object* v___x_1070_; lean_object* v___x_1071_; uint8_t v___x_1072_; 
v___x_1069_ = lean_nat_sub(v___x_1058_, v___x_1063_);
v___x_1070_ = lean_nat_sub(v___x_1069_, v_head_1061_);
lean_dec(v___x_1069_);
v___x_1071_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v___x_1057_, v_i_1056_, v___x_1070_);
lean_dec(v___x_1070_);
v___x_1072_ = lean_nat_dec_eq(v___x_1071_, v___x_1067_);
lean_dec(v___x_1067_);
lean_dec(v___x_1071_);
if (v___x_1072_ == 0)
{
return v___x_1072_;
}
else
{
v_x_1059_ = v_tail_1062_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__2___boxed(lean_object* v___x_1074_, lean_object* v_i_1075_, lean_object* v___x_1076_, lean_object* v___x_1077_, lean_object* v_x_1078_){
_start:
{
uint8_t v_res_1079_; lean_object* v_r_1080_; 
v_res_1079_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__2(v___x_1074_, v_i_1075_, v___x_1076_, v___x_1077_, v_x_1078_);
lean_dec(v_x_1078_);
lean_dec(v___x_1077_);
lean_dec_ref(v___x_1076_);
lean_dec(v_i_1075_);
lean_dec(v___x_1074_);
v_r_1080_ = lean_box(v_res_1079_);
return v_r_1080_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3_spec__4(lean_object* v___x_1081_, lean_object* v_S_1082_, lean_object* v___x_1083_, lean_object* v_x_1084_){
_start:
{
if (lean_obj_tag(v_x_1084_) == 0)
{
uint8_t v___x_1085_; 
v___x_1085_ = 1;
return v___x_1085_;
}
else
{
lean_object* v_b_1086_; lean_object* v_head_1087_; lean_object* v_tail_1088_; lean_object* v_P_1089_; lean_object* v_w_1090_; lean_object* v___x_1091_; lean_object* v___x_1092_; lean_object* v___x_1093_; lean_object* v___x_1094_; lean_object* v___x_1095_; lean_object* v___x_1096_; lean_object* v___x_1097_; lean_object* v___x_1098_; uint8_t v___x_1099_; 
v_b_1086_ = lean_ctor_get(v_S_1082_, 0);
v_head_1087_ = lean_ctor_get(v_x_1084_, 0);
v_tail_1088_ = lean_ctor_get(v_x_1084_, 1);
v_P_1089_ = lean_ctor_get(v_b_1086_, 0);
v_w_1090_ = lean_ctor_get(v_b_1086_, 1);
v___x_1091_ = lean_unsigned_to_nat(1u);
v___x_1092_ = lean_nat_sub(v___x_1081_, v___x_1091_);
v___x_1093_ = lean_nat_sub(v___x_1092_, v_head_1087_);
lean_dec(v___x_1092_);
v___x_1094_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_1082_, v___x_1093_);
v___x_1095_ = lean_nat_mul(v_P_1089_, v_w_1090_);
lean_inc(v___x_1095_);
v___x_1096_ = lean_nat_to_int(v___x_1095_);
v___x_1097_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_1082_, v_head_1087_);
v___x_1098_ = lean_int_sub(v___x_1096_, v___x_1097_);
lean_dec(v___x_1097_);
lean_dec(v___x_1096_);
v___x_1099_ = lean_int_dec_eq(v___x_1094_, v___x_1098_);
lean_dec(v___x_1098_);
lean_dec(v___x_1094_);
if (v___x_1099_ == 0)
{
lean_dec(v___x_1095_);
lean_dec(v___x_1093_);
return v___x_1099_;
}
else
{
lean_object* v___x_1100_; lean_object* v___x_1101_; lean_object* v___x_1102_; uint8_t v___x_1103_; 
v___x_1100_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_1082_, v___x_1093_);
lean_dec(v___x_1093_);
v___x_1101_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_1082_, v_head_1087_);
v___x_1102_ = lean_int_neg(v___x_1101_);
lean_dec(v___x_1101_);
v___x_1103_ = lean_int_dec_eq(v___x_1100_, v___x_1102_);
lean_dec(v___x_1102_);
lean_dec(v___x_1100_);
if (v___x_1103_ == 0)
{
lean_dec(v___x_1095_);
return v___x_1103_;
}
else
{
lean_object* v___x_1104_; uint8_t v___x_1105_; 
lean_inc(v___x_1095_);
v___x_1104_ = l_List_range(v___x_1095_);
v___x_1105_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__2(v___x_1081_, v_head_1087_, v___x_1083_, v___x_1095_, v___x_1104_);
lean_dec(v___x_1104_);
lean_dec(v___x_1095_);
if (v___x_1105_ == 0)
{
return v___x_1105_;
}
else
{
v_x_1084_ = v_tail_1088_;
goto _start;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3_spec__4___boxed(lean_object* v___x_1107_, lean_object* v_S_1108_, lean_object* v___x_1109_, lean_object* v_x_1110_){
_start:
{
uint8_t v_res_1111_; lean_object* v_r_1112_; 
v_res_1111_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3_spec__4(v___x_1107_, v_S_1108_, v___x_1109_, v_x_1110_);
lean_dec(v_x_1110_);
lean_dec_ref(v___x_1109_);
lean_dec_ref(v_S_1108_);
lean_dec(v___x_1107_);
v_r_1112_ = lean_box(v_res_1111_);
return v_r_1112_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3(lean_object* v___x_1113_, lean_object* v_S_1114_, lean_object* v___x_1115_, lean_object* v_x_1116_){
_start:
{
if (lean_obj_tag(v_x_1116_) == 0)
{
uint8_t v___x_1117_; 
v___x_1117_ = 1;
return v___x_1117_;
}
else
{
lean_object* v_b_1118_; lean_object* v_head_1119_; lean_object* v_tail_1120_; lean_object* v_P_1121_; lean_object* v_w_1122_; lean_object* v___x_1123_; lean_object* v___x_1124_; lean_object* v___x_1125_; lean_object* v___x_1126_; lean_object* v___x_1127_; lean_object* v___x_1128_; lean_object* v___x_1129_; lean_object* v___x_1130_; uint8_t v___x_1131_; 
v_b_1118_ = lean_ctor_get(v_S_1114_, 0);
v_head_1119_ = lean_ctor_get(v_x_1116_, 0);
v_tail_1120_ = lean_ctor_get(v_x_1116_, 1);
v_P_1121_ = lean_ctor_get(v_b_1118_, 0);
v_w_1122_ = lean_ctor_get(v_b_1118_, 1);
v___x_1123_ = lean_unsigned_to_nat(1u);
v___x_1124_ = lean_nat_sub(v___x_1113_, v___x_1123_);
v___x_1125_ = lean_nat_sub(v___x_1124_, v_head_1119_);
lean_dec(v___x_1124_);
v___x_1126_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_1114_, v___x_1125_);
v___x_1127_ = lean_nat_mul(v_P_1121_, v_w_1122_);
lean_inc(v___x_1127_);
v___x_1128_ = lean_nat_to_int(v___x_1127_);
v___x_1129_ = lp_SqPack_SqPack_O1_Tangent_Shelf_height(v_S_1114_, v_head_1119_);
v___x_1130_ = lean_int_sub(v___x_1128_, v___x_1129_);
lean_dec(v___x_1129_);
lean_dec(v___x_1128_);
v___x_1131_ = lean_int_dec_eq(v___x_1126_, v___x_1130_);
lean_dec(v___x_1130_);
lean_dec(v___x_1126_);
if (v___x_1131_ == 0)
{
lean_dec(v___x_1127_);
lean_dec(v___x_1125_);
return v___x_1131_;
}
else
{
lean_object* v___x_1132_; lean_object* v___x_1133_; lean_object* v___x_1134_; uint8_t v___x_1135_; 
v___x_1132_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_1114_, v___x_1125_);
lean_dec(v___x_1125_);
v___x_1133_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shift(v_S_1114_, v_head_1119_);
v___x_1134_ = lean_int_neg(v___x_1133_);
lean_dec(v___x_1133_);
v___x_1135_ = lean_int_dec_eq(v___x_1132_, v___x_1134_);
lean_dec(v___x_1134_);
lean_dec(v___x_1132_);
if (v___x_1135_ == 0)
{
lean_dec(v___x_1127_);
return v___x_1135_;
}
else
{
lean_object* v___x_1136_; uint8_t v___x_1137_; 
lean_inc(v___x_1127_);
v___x_1136_ = l_List_range(v___x_1127_);
v___x_1137_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__2(v___x_1113_, v_head_1119_, v___x_1115_, v___x_1127_, v___x_1136_);
lean_dec(v___x_1136_);
lean_dec(v___x_1127_);
if (v___x_1137_ == 0)
{
return v___x_1137_;
}
else
{
uint8_t v___x_1138_; 
v___x_1138_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3_spec__4(v___x_1113_, v_S_1114_, v___x_1115_, v_tail_1120_);
return v___x_1138_;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3___boxed(lean_object* v___x_1139_, lean_object* v_S_1140_, lean_object* v___x_1141_, lean_object* v_x_1142_){
_start:
{
uint8_t v_res_1143_; lean_object* v_r_1144_; 
v_res_1143_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3(v___x_1139_, v_S_1140_, v___x_1141_, v_x_1142_);
lean_dec(v_x_1142_);
lean_dec_ref(v___x_1141_);
lean_dec_ref(v_S_1140_);
lean_dec(v___x_1139_);
v_r_1144_ = lean_box(v_res_1143_);
return v_r_1144_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__0(lean_object* v___x_1145_, lean_object* v_i_1146_, lean_object* v___x_1147_, lean_object* v_x_1148_){
_start:
{
if (lean_obj_tag(v_x_1148_) == 0)
{
uint8_t v___x_1149_; 
v___x_1149_ = 1;
return v___x_1149_;
}
else
{
lean_object* v_head_1150_; lean_object* v_tail_1151_; lean_object* v_V_1152_; lean_object* v_H_1153_; lean_object* v___x_1154_; lean_object* v___x_1155_; uint8_t v___x_1156_; 
v_head_1150_ = lean_ctor_get(v_x_1148_, 0);
v_tail_1151_ = lean_ctor_get(v_x_1148_, 1);
v_V_1152_ = lean_ctor_get(v___x_1145_, 4);
v_H_1153_ = lean_ctor_get(v___x_1145_, 5);
v___x_1154_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_V_1152_, v_i_1146_, v_head_1150_);
v___x_1155_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_H_1153_, v_i_1146_, v_head_1150_);
v___x_1156_ = lean_nat_dec_eq(v___x_1154_, v___x_1155_);
lean_dec(v___x_1154_);
if (v___x_1156_ == 0)
{
lean_dec(v___x_1155_);
return v___x_1156_;
}
else
{
lean_object* v___x_1157_; lean_object* v___x_1158_; uint8_t v___x_1159_; 
v___x_1157_ = lean_nat_sub(v___x_1147_, v_i_1146_);
v___x_1158_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_H_1153_, v___x_1157_, v_head_1150_);
lean_dec(v___x_1157_);
v___x_1159_ = lean_nat_dec_eq(v___x_1158_, v___x_1155_);
lean_dec(v___x_1158_);
if (v___x_1159_ == 0)
{
lean_dec(v___x_1155_);
return v___x_1159_;
}
else
{
lean_object* v___x_1160_; lean_object* v___x_1161_; lean_object* v___x_1162_; lean_object* v___x_1163_; uint8_t v___x_1164_; 
v___x_1160_ = lean_unsigned_to_nat(1u);
v___x_1161_ = lean_nat_sub(v___x_1147_, v___x_1160_);
v___x_1162_ = lean_nat_sub(v___x_1161_, v_head_1150_);
lean_dec(v___x_1161_);
v___x_1163_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_H_1153_, v_i_1146_, v___x_1162_);
lean_dec(v___x_1162_);
v___x_1164_ = lean_nat_dec_eq(v___x_1163_, v___x_1155_);
lean_dec(v___x_1155_);
lean_dec(v___x_1163_);
if (v___x_1164_ == 0)
{
return v___x_1164_;
}
else
{
v_x_1148_ = v_tail_1151_;
goto _start;
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__0___boxed(lean_object* v___x_1166_, lean_object* v_i_1167_, lean_object* v___x_1168_, lean_object* v_x_1169_){
_start:
{
uint8_t v_res_1170_; lean_object* v_r_1171_; 
v_res_1170_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__0(v___x_1166_, v_i_1167_, v___x_1168_, v_x_1169_);
lean_dec(v_x_1169_);
lean_dec(v___x_1168_);
lean_dec(v_i_1167_);
lean_dec_ref(v___x_1166_);
v_r_1171_ = lean_box(v_res_1170_);
return v_r_1171_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1_spec__1(lean_object* v___x_1172_, lean_object* v___x_1173_, lean_object* v_x_1174_){
_start:
{
if (lean_obj_tag(v_x_1174_) == 0)
{
uint8_t v___x_1175_; 
lean_dec(v___x_1172_);
v___x_1175_ = 1;
return v___x_1175_;
}
else
{
lean_object* v_head_1176_; lean_object* v_tail_1177_; lean_object* v___x_1178_; uint8_t v___x_1179_; 
v_head_1176_ = lean_ctor_get(v_x_1174_, 0);
v_tail_1177_ = lean_ctor_get(v_x_1174_, 1);
lean_inc(v___x_1172_);
v___x_1178_ = l_List_range(v___x_1172_);
v___x_1179_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__0(v___x_1173_, v_head_1176_, v___x_1172_, v___x_1178_);
lean_dec(v___x_1178_);
if (v___x_1179_ == 0)
{
lean_dec(v___x_1172_);
return v___x_1179_;
}
else
{
v_x_1174_ = v_tail_1177_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1_spec__1___boxed(lean_object* v___x_1181_, lean_object* v___x_1182_, lean_object* v_x_1183_){
_start:
{
uint8_t v_res_1184_; lean_object* v_r_1185_; 
v_res_1184_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1_spec__1(v___x_1181_, v___x_1182_, v_x_1183_);
lean_dec(v_x_1183_);
lean_dec_ref(v___x_1182_);
v_r_1185_ = lean_box(v_res_1184_);
return v_r_1185_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1(lean_object* v___x_1186_, lean_object* v___x_1187_, lean_object* v_x_1188_){
_start:
{
if (lean_obj_tag(v_x_1188_) == 0)
{
uint8_t v___x_1189_; 
lean_dec(v___x_1187_);
v___x_1189_ = 1;
return v___x_1189_;
}
else
{
lean_object* v_head_1190_; lean_object* v_tail_1191_; lean_object* v___x_1192_; uint8_t v___x_1193_; 
v_head_1190_ = lean_ctor_get(v_x_1188_, 0);
v_tail_1191_ = lean_ctor_get(v_x_1188_, 1);
lean_inc(v___x_1187_);
v___x_1192_ = l_List_range(v___x_1187_);
v___x_1193_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__0(v___x_1186_, v_head_1190_, v___x_1187_, v___x_1192_);
lean_dec(v___x_1192_);
if (v___x_1193_ == 0)
{
lean_dec(v___x_1187_);
return v___x_1193_;
}
else
{
uint8_t v___x_1194_; 
v___x_1194_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1_spec__1(v___x_1187_, v___x_1186_, v_tail_1191_);
return v___x_1194_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1___boxed(lean_object* v___x_1195_, lean_object* v___x_1196_, lean_object* v_x_1197_){
_start:
{
uint8_t v_res_1198_; lean_object* v_r_1199_; 
v_res_1198_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1(v___x_1195_, v___x_1196_, v_x_1197_);
lean_dec(v_x_1197_);
lean_dec_ref(v___x_1195_);
v_r_1199_ = lean_box(v_res_1198_);
return v_r_1199_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_even(lean_object* v_S_1200_){
_start:
{
lean_object* v_b_1201_; lean_object* v_R_1202_; lean_object* v_P_1203_; lean_object* v_w_1204_; lean_object* v_B_1205_; uint8_t v___x_1206_; 
v_b_1201_ = lean_ctor_get(v_S_1200_, 0);
v_R_1202_ = lean_ctor_get(v_S_1200_, 1);
lean_inc_ref(v_R_1202_);
v_P_1203_ = lean_ctor_get(v_b_1201_, 0);
v_w_1204_ = lean_ctor_get(v_b_1201_, 1);
v_B_1205_ = lean_ctor_get(v_b_1201_, 2);
v___x_1206_ = lean_nat_dec_eq(v_w_1204_, v_B_1205_);
if (v___x_1206_ == 0)
{
lean_dec_ref(v_R_1202_);
lean_dec_ref(v_S_1200_);
return v___x_1206_;
}
else
{
lean_object* v___x_1207_; lean_object* v___x_1208_; lean_object* v___x_1209_; lean_object* v___x_1210_; uint8_t v___x_1211_; 
v___x_1207_ = lean_nat_mul(v_P_1203_, v_w_1204_);
v___x_1208_ = lean_unsigned_to_nat(1u);
v___x_1209_ = lean_nat_add(v___x_1207_, v___x_1208_);
v___x_1210_ = l_List_range(v___x_1209_);
v___x_1211_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__1(v_b_1201_, v___x_1207_, v___x_1210_);
lean_dec(v___x_1210_);
if (v___x_1211_ == 0)
{
lean_dec_ref(v_R_1202_);
lean_dec_ref(v_S_1200_);
return v___x_1211_;
}
else
{
lean_object* v_count_1212_; lean_object* v___x_1213_; uint8_t v___x_1214_; 
v_count_1212_ = lean_ctor_get(v_R_1202_, 0);
lean_inc_n(v_count_1212_, 2);
v___x_1213_ = l_List_range(v_count_1212_);
v___x_1214_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Shelf_even_spec__3(v_count_1212_, v_S_1200_, v_R_1202_, v___x_1213_);
lean_dec(v___x_1213_);
lean_dec_ref(v_R_1202_);
lean_dec_ref(v_S_1200_);
lean_dec(v_count_1212_);
return v___x_1214_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_even___boxed(lean_object* v_S_1215_){
_start:
{
uint8_t v_res_1216_; lean_object* v_r_1217_; 
v_res_1216_ = lp_SqPack_SqPack_O1_Tangent_Shelf_even(v_S_1215_);
v_r_1217_ = lean_box(v_res_1216_);
return v_r_1217_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__0(lean_object* v_V_1218_, lean_object* v_i_1219_, lean_object* v_t_1220_){
_start:
{
lean_object* v___x_1221_; 
v___x_1221_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_V_1218_, v_i_1219_, v_t_1220_);
return v___x_1221_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__0___boxed(lean_object* v_V_1222_, lean_object* v_i_1223_, lean_object* v_t_1224_){
_start:
{
lean_object* v_res_1225_; 
v_res_1225_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__0(v_V_1222_, v_i_1223_, v_t_1224_);
lean_dec(v_t_1224_);
lean_dec(v_i_1223_);
lean_dec_ref(v_V_1222_);
return v_res_1225_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__1(lean_object* v_V_1226_, lean_object* v_P_1227_, lean_object* v_B_1228_, lean_object* v_i_1229_){
_start:
{
lean_object* v___f_1230_; lean_object* v___x_1231_; lean_object* v___x_1232_; 
v___f_1230_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__0___boxed), 3, 2);
lean_closure_set(v___f_1230_, 0, v_V_1226_);
lean_closure_set(v___f_1230_, 1, v_i_1229_);
v___x_1231_ = lean_nat_mul(v_P_1227_, v_B_1228_);
v___x_1232_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1230_, v___x_1231_);
lean_dec(v___x_1231_);
return v___x_1232_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__1___boxed(lean_object* v_V_1233_, lean_object* v_P_1234_, lean_object* v_B_1235_, lean_object* v_i_1236_){
_start:
{
lean_object* v_res_1237_; 
v_res_1237_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__1(v_V_1233_, v_P_1234_, v_B_1235_, v_i_1236_);
lean_dec(v_B_1235_);
lean_dec(v_P_1234_);
return v_res_1237_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__2(lean_object* v_R_1238_, lean_object* v_i_1239_, lean_object* v_t_1240_){
_start:
{
lean_object* v___x_1241_; 
v___x_1241_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_R_1238_, v_i_1239_, v_t_1240_);
return v___x_1241_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__2___boxed(lean_object* v_R_1242_, lean_object* v_i_1243_, lean_object* v_t_1244_){
_start:
{
lean_object* v_res_1245_; 
v_res_1245_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__2(v_R_1242_, v_i_1243_, v_t_1244_);
lean_dec(v_t_1244_);
lean_dec(v_i_1243_);
lean_dec_ref(v_R_1242_);
return v_res_1245_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__3(lean_object* v_R_1246_, lean_object* v_P_1247_, lean_object* v_B_1248_, lean_object* v_i_1249_){
_start:
{
lean_object* v___f_1250_; lean_object* v___x_1251_; lean_object* v___x_1252_; 
v___f_1250_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__2___boxed), 3, 2);
lean_closure_set(v___f_1250_, 0, v_R_1246_);
lean_closure_set(v___f_1250_, 1, v_i_1249_);
v___x_1251_ = lean_nat_mul(v_P_1247_, v_B_1248_);
v___x_1252_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1250_, v___x_1251_);
lean_dec(v___x_1251_);
return v___x_1252_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__3___boxed(lean_object* v_R_1253_, lean_object* v_P_1254_, lean_object* v_B_1255_, lean_object* v_i_1256_){
_start:
{
lean_object* v_res_1257_; 
v_res_1257_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__3(v_R_1253_, v_P_1254_, v_B_1255_, v_i_1256_);
lean_dec(v_B_1255_);
lean_dec(v_P_1254_);
return v_res_1257_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__4(lean_object* v_H_1258_, lean_object* v_j_1259_, lean_object* v_t_1260_){
_start:
{
lean_object* v___x_1261_; 
v___x_1261_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_H_1258_, v_j_1259_, v_t_1260_);
return v___x_1261_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__4___boxed(lean_object* v_H_1262_, lean_object* v_j_1263_, lean_object* v_t_1264_){
_start:
{
lean_object* v_res_1265_; 
v_res_1265_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__4(v_H_1262_, v_j_1263_, v_t_1264_);
lean_dec(v_t_1264_);
lean_dec(v_j_1263_);
lean_dec_ref(v_H_1262_);
return v_res_1265_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__5(lean_object* v_H_1266_, lean_object* v_P_1267_, lean_object* v_w_1268_, lean_object* v_j_1269_){
_start:
{
lean_object* v___f_1270_; lean_object* v___x_1271_; lean_object* v___x_1272_; 
v___f_1270_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__4___boxed), 3, 2);
lean_closure_set(v___f_1270_, 0, v_H_1266_);
lean_closure_set(v___f_1270_, 1, v_j_1269_);
v___x_1271_ = lean_nat_mul(v_P_1267_, v_w_1268_);
v___x_1272_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1270_, v___x_1271_);
lean_dec(v___x_1271_);
return v___x_1272_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__5___boxed(lean_object* v_H_1273_, lean_object* v_P_1274_, lean_object* v_w_1275_, lean_object* v_j_1276_){
_start:
{
lean_object* v_res_1277_; 
v_res_1277_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__5(v_H_1273_, v_P_1274_, v_w_1275_, v_j_1276_);
lean_dec(v_w_1275_);
lean_dec(v_P_1274_);
return v_res_1277_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__6(lean_object* v_R_1278_, lean_object* v_j_1279_, lean_object* v_t_1280_){
_start:
{
lean_object* v___x_1281_; 
v___x_1281_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_R_1278_, v_j_1279_, v_t_1280_);
return v___x_1281_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__6___boxed(lean_object* v_R_1282_, lean_object* v_j_1283_, lean_object* v_t_1284_){
_start:
{
lean_object* v_res_1285_; 
v_res_1285_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__6(v_R_1282_, v_j_1283_, v_t_1284_);
lean_dec(v_t_1284_);
lean_dec(v_j_1283_);
lean_dec_ref(v_R_1282_);
return v_res_1285_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__7(lean_object* v_R_1286_, lean_object* v_P_1287_, lean_object* v_w_1288_, lean_object* v_j_1289_){
_start:
{
lean_object* v___f_1290_; lean_object* v___x_1291_; lean_object* v___x_1292_; 
v___f_1290_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__6___boxed), 3, 2);
lean_closure_set(v___f_1290_, 0, v_R_1286_);
lean_closure_set(v___f_1290_, 1, v_j_1289_);
v___x_1291_ = lean_nat_mul(v_P_1287_, v_w_1288_);
v___x_1292_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1290_, v___x_1291_);
lean_dec(v___x_1291_);
return v___x_1292_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__7___boxed(lean_object* v_R_1293_, lean_object* v_P_1294_, lean_object* v_w_1295_, lean_object* v_j_1296_){
_start:
{
lean_object* v_res_1297_; 
v_res_1297_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__7(v_R_1293_, v_P_1294_, v_w_1295_, v_j_1296_);
lean_dec(v_w_1295_);
lean_dec(v_P_1294_);
return v_res_1297_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_light(lean_object* v_S_1298_, lean_object* v_d_1299_){
_start:
{
lean_object* v_b_1300_; lean_object* v_V_1301_; lean_object* v_R_1302_; lean_object* v_H_1303_; lean_object* v_P_1304_; lean_object* v_w_1305_; lean_object* v_B_1306_; lean_object* v_one_1307_; lean_object* v_count_1308_; lean_object* v_count_1309_; lean_object* v_count_1310_; lean_object* v___f_1311_; lean_object* v___f_1312_; lean_object* v___f_1313_; lean_object* v___f_1314_; lean_object* v___x_1315_; lean_object* v___x_1316_; lean_object* v___x_1317_; lean_object* v___x_1318_; lean_object* v___x_1319_; lean_object* v___x_1320_; lean_object* v___x_1321_; lean_object* v___x_1322_; lean_object* v___x_1323_; lean_object* v___x_1324_; uint8_t v___x_1325_; 
v_b_1300_ = lean_ctor_get(v_S_1298_, 0);
lean_inc_ref(v_b_1300_);
v_V_1301_ = lean_ctor_get(v_b_1300_, 4);
lean_inc_ref(v_V_1301_);
v_R_1302_ = lean_ctor_get(v_S_1298_, 1);
lean_inc_ref_n(v_R_1302_, 2);
lean_dec_ref(v_S_1298_);
v_H_1303_ = lean_ctor_get(v_b_1300_, 5);
lean_inc_ref(v_H_1303_);
v_P_1304_ = lean_ctor_get(v_b_1300_, 0);
lean_inc_n(v_P_1304_, 4);
v_w_1305_ = lean_ctor_get(v_b_1300_, 1);
lean_inc_n(v_w_1305_, 3);
v_B_1306_ = lean_ctor_get(v_b_1300_, 2);
lean_inc_n(v_B_1306_, 2);
v_one_1307_ = lean_ctor_get(v_b_1300_, 3);
lean_inc(v_one_1307_);
lean_dec_ref(v_b_1300_);
v_count_1308_ = lean_ctor_get(v_V_1301_, 0);
lean_inc(v_count_1308_);
v_count_1309_ = lean_ctor_get(v_R_1302_, 0);
lean_inc(v_count_1309_);
v_count_1310_ = lean_ctor_get(v_H_1303_, 0);
lean_inc(v_count_1310_);
v___f_1311_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__1___boxed), 4, 3);
lean_closure_set(v___f_1311_, 0, v_V_1301_);
lean_closure_set(v___f_1311_, 1, v_P_1304_);
lean_closure_set(v___f_1311_, 2, v_B_1306_);
v___f_1312_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__3___boxed), 4, 3);
lean_closure_set(v___f_1312_, 0, v_R_1302_);
lean_closure_set(v___f_1312_, 1, v_P_1304_);
lean_closure_set(v___f_1312_, 2, v_B_1306_);
v___f_1313_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__5___boxed), 4, 3);
lean_closure_set(v___f_1313_, 0, v_H_1303_);
lean_closure_set(v___f_1313_, 1, v_P_1304_);
lean_closure_set(v___f_1313_, 2, v_w_1305_);
v___f_1314_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Shelf_light___lam__7___boxed), 4, 3);
lean_closure_set(v___f_1314_, 0, v_R_1302_);
lean_closure_set(v___f_1314_, 1, v_P_1304_);
lean_closure_set(v___f_1314_, 2, v_w_1305_);
v___x_1315_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1311_, v_count_1308_);
lean_dec(v_count_1308_);
v___x_1316_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1312_, v_count_1309_);
v___x_1317_ = lean_nat_add(v___x_1315_, v___x_1316_);
lean_dec(v___x_1316_);
lean_dec(v___x_1315_);
v___x_1318_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1313_, v_count_1310_);
lean_dec(v_count_1310_);
v___x_1319_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1314_, v_count_1309_);
lean_dec(v_count_1309_);
v___x_1320_ = lean_nat_add(v___x_1318_, v___x_1319_);
lean_dec(v___x_1319_);
lean_dec(v___x_1318_);
v___x_1321_ = lean_nat_add(v___x_1317_, v___x_1320_);
lean_dec(v___x_1320_);
lean_dec(v___x_1317_);
v___x_1322_ = lean_nat_mul(v_w_1305_, v_w_1305_);
lean_dec(v_w_1305_);
v___x_1323_ = lean_nat_sub(v___x_1322_, v_d_1299_);
lean_dec(v___x_1322_);
v___x_1324_ = lean_nat_mul(v___x_1323_, v_one_1307_);
lean_dec(v_one_1307_);
lean_dec(v___x_1323_);
v___x_1325_ = lean_nat_dec_lt(v___x_1321_, v___x_1324_);
lean_dec(v___x_1324_);
lean_dec(v___x_1321_);
return v___x_1325_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_light___boxed(lean_object* v_S_1326_, lean_object* v_d_1327_){
_start:
{
uint8_t v_res_1328_; lean_object* v_r_1329_; 
v_res_1328_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light(v_S_1326_, v_d_1327_);
lean_dec(v_d_1327_);
v_r_1329_ = lean_box(v_res_1328_);
return v_r_1329_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__0(void){
_start:
{
lean_object* v___x_1330_; lean_object* v___x_1331_; 
v___x_1330_ = lean_unsigned_to_nat(4194304u);
v___x_1331_ = lean_nat_to_int(v___x_1330_);
return v___x_1331_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__1(void){
_start:
{
lean_object* v___x_1332_; lean_object* v___x_1333_; 
v___x_1332_ = lean_cstr_to_nat("274877906944");
v___x_1333_ = lean_nat_to_int(v___x_1332_);
return v___x_1333_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_fits(lean_object* v_S_1334_, lean_object* v_p_1335_){
_start:
{
lean_object* v_edge_1336_; lean_object* v_scaled_1337_; lean_object* v___x_1338_; uint8_t v___x_1339_; 
v_edge_1336_ = lean_ctor_get(v_p_1335_, 0);
lean_inc(v_edge_1336_);
v_scaled_1337_ = lean_ctor_get(v_p_1335_, 1);
lean_inc(v_scaled_1337_);
lean_dec_ref(v_p_1335_);
v___x_1338_ = lean_unsigned_to_nat(1u);
v___x_1339_ = lean_nat_dec_le(v___x_1338_, v_scaled_1337_);
if (v___x_1339_ == 0)
{
lean_dec(v_scaled_1337_);
lean_dec(v_edge_1336_);
return v___x_1339_;
}
else
{
lean_object* v___x_1340_; uint8_t v___x_1341_; 
v___x_1340_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__0);
v___x_1341_ = lean_int_dec_le(v___x_1340_, v_edge_1336_);
if (v___x_1341_ == 0)
{
lean_dec(v_scaled_1337_);
lean_dec(v_edge_1336_);
return v___x_1341_;
}
else
{
lean_object* v_b_1342_; lean_object* v_M_1343_; lean_object* v___x_1344_; lean_object* v___x_1345_; lean_object* v___x_1346_; lean_object* v___x_1347_; lean_object* v___x_1348_; lean_object* v___x_1349_; lean_object* v___x_1350_; lean_object* v___x_1351_; lean_object* v___x_1352_; lean_object* v___x_1353_; lean_object* v___x_1354_; uint8_t v___x_1355_; 
v_b_1342_ = lean_ctor_get(v_S_1334_, 0);
v_M_1343_ = lean_ctor_get(v_S_1334_, 3);
v___x_1344_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_1342_);
v___x_1345_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_steepZ___closed__1);
v___x_1346_ = lean_int_mul(v___x_1344_, v___x_1345_);
v___x_1347_ = lean_nat_to_int(v_scaled_1337_);
v___x_1348_ = lean_int_mul(v___x_1344_, v___x_1347_);
lean_dec(v___x_1344_);
v___x_1349_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__0, &lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__0);
v___x_1350_ = lean_int_mul(v___x_1348_, v___x_1349_);
lean_dec(v___x_1348_);
v___x_1351_ = lean_int_add(v___x_1346_, v___x_1350_);
lean_dec(v___x_1350_);
lean_dec(v___x_1346_);
v___x_1352_ = lean_int_add(v___x_1351_, v_M_1343_);
lean_dec(v___x_1351_);
v___x_1353_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_shiftZ___closed__0);
v___x_1354_ = lean_int_mul(v_edge_1336_, v___x_1353_);
lean_dec(v_edge_1336_);
v___x_1355_ = lean_int_dec_le(v___x_1352_, v___x_1354_);
if (v___x_1355_ == 0)
{
lean_dec(v___x_1354_);
lean_dec(v___x_1352_);
lean_dec(v___x_1347_);
return v___x_1355_;
}
else
{
lean_object* v___x_1356_; lean_object* v___x_1357_; lean_object* v___x_1358_; uint8_t v___x_1359_; 
v___x_1356_ = lean_int_add(v___x_1354_, v___x_1352_);
lean_dec(v___x_1352_);
lean_dec(v___x_1354_);
v___x_1357_ = lean_int_mul(v___x_1347_, v___x_1356_);
lean_dec(v___x_1356_);
lean_dec(v___x_1347_);
v___x_1358_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__1, &lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Shelf_fits___closed__1);
v___x_1359_ = lean_int_dec_le(v___x_1357_, v___x_1358_);
lean_dec(v___x_1357_);
return v___x_1359_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_fits___boxed(lean_object* v_S_1360_, lean_object* v_p_1361_){
_start:
{
uint8_t v_res_1362_; lean_object* v_r_1363_; 
v_res_1362_ = lp_SqPack_SqPack_O1_Tangent_Shelf_fits(v_S_1360_, v_p_1361_);
lean_dec_ref(v_S_1360_);
v_r_1363_ = lean_box(v_res_1362_);
return v_r_1363_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Shelf_ready(lean_object* v_S_1364_, lean_object* v_p_1365_, lean_object* v_d_1366_){
_start:
{
uint8_t v___x_1367_; 
lean_inc_ref(v_S_1364_);
v___x_1367_ = lp_SqPack_SqPack_O1_Tangent_Shelf_shape(v_S_1364_);
if (v___x_1367_ == 0)
{
lean_dec_ref(v_p_1365_);
lean_dec_ref(v_S_1364_);
return v___x_1367_;
}
else
{
uint8_t v___x_1368_; 
lean_inc_ref(v_S_1364_);
v___x_1368_ = lp_SqPack_SqPack_O1_Tangent_Shelf_even(v_S_1364_);
if (v___x_1368_ == 0)
{
lean_dec_ref(v_p_1365_);
lean_dec_ref(v_S_1364_);
return v___x_1368_;
}
else
{
uint8_t v___x_1369_; 
lean_inc_ref(v_S_1364_);
v___x_1369_ = lp_SqPack_SqPack_O1_Tangent_Shelf_light(v_S_1364_, v_d_1366_);
if (v___x_1369_ == 0)
{
lean_dec_ref(v_p_1365_);
lean_dec_ref(v_S_1364_);
return v___x_1369_;
}
else
{
uint8_t v___x_1370_; 
v___x_1370_ = lp_SqPack_SqPack_O1_Tangent_Shelf_fits(v_S_1364_, v_p_1365_);
lean_dec_ref(v_S_1364_);
return v___x_1370_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Shelf_ready___boxed(lean_object* v_S_1371_, lean_object* v_p_1372_, lean_object* v_d_1373_){
_start:
{
uint8_t v_res_1374_; lean_object* v_r_1375_; 
v_res_1374_ = lp_SqPack_SqPack_O1_Tangent_Shelf_ready(v_S_1371_, v_p_1372_, v_d_1373_);
lean_dec(v_d_1373_);
v_r_1375_ = lean_box(v_res_1374_);
return v_r_1375_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_SqPack_SqPack_O1_TanCore(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_SqPack_SqPack_O1_SelectorCore(uint8_t builtin) {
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
res = initialize_SqPack_SqPack_O1_TanCore(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
