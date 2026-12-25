// Lean compiler output
// Module: SqPack.O1.TanCore
// Imports: public import Init public meta import Init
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
lean_object* l_List_reverse___redArg(lean_object*);
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
uint8_t lean_int_dec_le(lean_object*, lean_object*);
uint8_t lean_int_dec_lt(lean_object*, lean_object*);
lean_object* lean_int_mul(lean_object*, lean_object*);
lean_object* lean_int_add(lean_object*, lean_object*);
lean_object* lean_int_sub(lean_object*, lean_object*);
uint8_t lean_int_dec_eq(lean_object*, lean_object*);
lean_object* lean_int_ediv(lean_object*, lean_object*);
lean_object* lean_int_neg(lean_object*);
lean_object* l_Int_toNat(lean_object*);
lean_object* lean_nat_mul(lean_object*, lean_object*);
lean_object* lean_nat_add(lean_object*, lean_object*);
lean_object* lean_nat_log2(lean_object*);
lean_object* lean_nat_shiftr(lean_object*, lean_object*);
lean_object* lean_nat_pow(lean_object*, lean_object*);
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lean_nat_div(lean_object*, lean_object*);
uint8_t lean_nat_dec_lt(lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
lean_object* lean_array_get_size(lean_object*);
lean_object* lean_array_fget_borrowed(lean_object*, lean_object*);
lean_object* l_List_range(lean_object*);
uint8_t lean_nat_dec_le(lean_object*, lean_object*);
lean_object* lean_array_push(lean_object*, lean_object*);
lean_object* lean_mk_empty_array_with_capacity(lean_object*);
lean_object* lean_nat_mod(lean_object*, lean_object*);
lean_object* l_List_appendTR___redArg(lean_object*, lean_object*);
lean_object* l_List_get_x3fInternal___redArg(lean_object*, lean_object*);
lean_object* l_List_range_x27TR_go(lean_object*, lean_object*, lean_object*, lean_object*);
lean_object* lean_obj_tag_nat(lean_object*);
lean_object* l_Repr_addAppParen(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorIdx___impl(uint8_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorIdx___impl___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim___redArg(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim(lean_object*, lean_object*, uint8_t, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim___redArg(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim(lean_object*, uint8_t, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_near_elim___redArg(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_near_elim___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_near_elim(lean_object*, uint8_t, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_near_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim___redArg(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim___redArg___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim(lean_object*, uint8_t, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Kind_ofNat(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ofNat___boxed(lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_instDecidableEqKind(uint8_t, uint8_t);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_instDecidableEqKind___boxed(lean_object*, lean_object*);
static const lean_string_object lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = 0, .m_other = 0, .m_tag = 249}, .m_size = 29, .m_capacity = 29, .m_length = 28, .m_data = "SqPack.O1.Tangent.Kind.plain"};
static const lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__0 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__0_value;
static const lean_ctor_object lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 3}, .m_objs = {((lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__0_value)}};
static const lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__1 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__1_value;
static const lean_string_object lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = 0, .m_other = 0, .m_tag = 249}, .m_size = 28, .m_capacity = 28, .m_length = 27, .m_data = "SqPack.O1.Tangent.Kind.near"};
static const lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__2 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__2_value;
static const lean_ctor_object lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 3}, .m_objs = {((lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__2_value)}};
static const lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__3 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__3_value;
static const lean_string_object lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = 0, .m_other = 0, .m_tag = 249}, .m_size = 31, .m_capacity = 31, .m_length = 30, .m_data = "SqPack.O1.Tangent.Kind.regular"};
static const lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__4 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__4_value;
static const lean_ctor_object lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*1 + 0, .m_other = 1, .m_tag = 3}, .m_objs = {((lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__4_value)}};
static const lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__5 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__5_value;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr(uint8_t, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___boxed(lean_object*, lean_object*);
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_instReprKind___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___boxed, .m_arity = 2, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind___closed__0 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind___closed__0_value;
LEAN_EXPORT const lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_instReprKind___closed__0_value;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__4;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__6_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__6;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__7_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__7;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Turn_ok(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___boxed(lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_sees(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_sees___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_flatZ(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_flatZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_plainZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_plainZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_bendZ___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_bendZ___closed__1;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_bendZ(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_bendZ___boxed(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_nearZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_nearZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_lowZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_highZ(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_highZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_reachZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_at0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_at0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_at1(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_at1___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_mass(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_mass___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__1(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__1___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Lines_good(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_good___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_payZ(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_payZ___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_half(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_half___boxed(lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_shape(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_shape___boxed(lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_pickOf___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_pickOf___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_pickOf(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_pickOf___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_picksOf_spec__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_picksOf(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_picksOk_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_picksOk_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_picksOk(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_picksOk___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_lineSum(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_lineSum___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__0(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__0___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__1(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__1___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__4(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__4___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__2(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__2___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__10(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__10___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__3(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__3___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__7(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__7___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__5(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__5___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__14(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__14___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__6(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__6___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__0___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__0 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__0_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__1_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__1___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__1 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__1_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__2_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__4___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__2 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__2_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__3_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__2___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__3 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__3_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__4_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__10___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__4 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__4_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__5_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__3___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__5 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__5_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__6_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__7___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__6 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__6_value;
static const lean_closure_object lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__7_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_closure_object) + sizeof(void*)*0, .m_other = 0, .m_tag = 245}, .m_fun = (void*)lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__5___boxed, .m_arity = 1, .m_num_fixed = 0, .m_objs = {} };
static const lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__7 = (const lean_object*)&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__7_value;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_bound(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_rootStep(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_rootStep___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_root(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_root___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_turnOf(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_wallZ(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_wallZ___boxed(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_gapZ___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_gapZ___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_gapZ(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_gapZ___boxed(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_cut(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_cut___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_pick___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_pick___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_pick___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_pick___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_pick___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_pick___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_pick___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_pick___closed__3;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_pick___closed__4_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_pick___closed__4;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_pick(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_pick___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_solve(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_solve___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__2_spec__4(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__2(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__0_spec__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__0(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__1_spec__2(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__1(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_axes(uint8_t, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_axes___boxed(lean_object*, lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Axis_start___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start___closed__0;
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Board_task_spec__0_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Board_task_spec__0_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_task_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_task_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_task(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_task___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_part_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_part_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_part(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_part___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_total(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_total___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__2___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__3(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__1(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_mirrored(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_mirrored___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__0(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__0___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__1(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__2(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__2___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__3(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__3___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_light(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___boxed(lean_object*, lean_object*);
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__0_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__0;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__1_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__1;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__2_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__2;
static lean_once_cell_t lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__3_once = LEAN_ONCE_CELL_INITIALIZER;
static lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__3;
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Plan_fits(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_fits___boxed(lean_object*, lean_object*);
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_ready(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_ready___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
static const lean_ctor_object lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = sizeof(lean_ctor_object) + sizeof(void*)*2 + 0, .m_other = 2, .m_tag = 0}, .m_objs = {((lean_object*)(((size_t)(0) << 1) | 1)),((lean_object*)(((size_t)(0) << 1) | 1))}};
static const lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg___closed__0 = (const lean_object*)&lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg___closed__0_value;
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___redArg(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___redArg___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_ofRaw(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_ofRaw___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___boxed(lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_ofRaw(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_ofRaw___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_of(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_of___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorIdx___impl(uint8_t v_x_1_){
_start:
{
lean_object* v___x_2_; lean_object* v___x_3_; 
v___x_2_ = lean_box(v_x_1_);
v___x_3_ = lean_obj_tag_nat(v___x_2_);
lean_dec(v___x_2_);
return v___x_3_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorIdx___impl___boxed(lean_object* v_x_4_){
_start:
{
uint8_t v_x_4__boxed_5_; lean_object* v_res_6_; 
v_x_4__boxed_5_ = lean_unbox(v_x_4_);
v_res_6_ = lp_SqPack_SqPack_O1_Tangent_Kind_ctorIdx___impl(v_x_4__boxed_5_);
return v_res_6_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim___redArg(lean_object* v_k_7_){
_start:
{
lean_inc(v_k_7_);
return v_k_7_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim___redArg___boxed(lean_object* v_k_8_){
_start:
{
lean_object* v_res_9_; 
v_res_9_ = lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim___redArg(v_k_8_);
lean_dec(v_k_8_);
return v_res_9_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim(lean_object* v_motive_10_, lean_object* v_ctorIdx_11_, uint8_t v_t_12_, lean_object* v_h_13_, lean_object* v_k_14_){
_start:
{
lean_inc(v_k_14_);
return v_k_14_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim___boxed(lean_object* v_motive_15_, lean_object* v_ctorIdx_16_, lean_object* v_t_17_, lean_object* v_h_18_, lean_object* v_k_19_){
_start:
{
uint8_t v_t_boxed_20_; lean_object* v_res_21_; 
v_t_boxed_20_ = lean_unbox(v_t_17_);
v_res_21_ = lp_SqPack_SqPack_O1_Tangent_Kind_ctorElim(v_motive_15_, v_ctorIdx_16_, v_t_boxed_20_, v_h_18_, v_k_19_);
lean_dec(v_k_19_);
lean_dec(v_ctorIdx_16_);
return v_res_21_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim___redArg(lean_object* v_plain_22_){
_start:
{
lean_inc(v_plain_22_);
return v_plain_22_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim___redArg___boxed(lean_object* v_plain_23_){
_start:
{
lean_object* v_res_24_; 
v_res_24_ = lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim___redArg(v_plain_23_);
lean_dec(v_plain_23_);
return v_res_24_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim(lean_object* v_motive_25_, uint8_t v_t_26_, lean_object* v_h_27_, lean_object* v_plain_28_){
_start:
{
lean_inc(v_plain_28_);
return v_plain_28_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim___boxed(lean_object* v_motive_29_, lean_object* v_t_30_, lean_object* v_h_31_, lean_object* v_plain_32_){
_start:
{
uint8_t v_t_boxed_33_; lean_object* v_res_34_; 
v_t_boxed_33_ = lean_unbox(v_t_30_);
v_res_34_ = lp_SqPack_SqPack_O1_Tangent_Kind_plain_elim(v_motive_29_, v_t_boxed_33_, v_h_31_, v_plain_32_);
lean_dec(v_plain_32_);
return v_res_34_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_near_elim___redArg(lean_object* v_near_35_){
_start:
{
lean_inc(v_near_35_);
return v_near_35_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_near_elim___redArg___boxed(lean_object* v_near_36_){
_start:
{
lean_object* v_res_37_; 
v_res_37_ = lp_SqPack_SqPack_O1_Tangent_Kind_near_elim___redArg(v_near_36_);
lean_dec(v_near_36_);
return v_res_37_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_near_elim(lean_object* v_motive_38_, uint8_t v_t_39_, lean_object* v_h_40_, lean_object* v_near_41_){
_start:
{
lean_inc(v_near_41_);
return v_near_41_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_near_elim___boxed(lean_object* v_motive_42_, lean_object* v_t_43_, lean_object* v_h_44_, lean_object* v_near_45_){
_start:
{
uint8_t v_t_boxed_46_; lean_object* v_res_47_; 
v_t_boxed_46_ = lean_unbox(v_t_43_);
v_res_47_ = lp_SqPack_SqPack_O1_Tangent_Kind_near_elim(v_motive_42_, v_t_boxed_46_, v_h_44_, v_near_45_);
lean_dec(v_near_45_);
return v_res_47_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim___redArg(lean_object* v_regular_48_){
_start:
{
lean_inc(v_regular_48_);
return v_regular_48_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim___redArg___boxed(lean_object* v_regular_49_){
_start:
{
lean_object* v_res_50_; 
v_res_50_ = lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim___redArg(v_regular_49_);
lean_dec(v_regular_49_);
return v_res_50_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim(lean_object* v_motive_51_, uint8_t v_t_52_, lean_object* v_h_53_, lean_object* v_regular_54_){
_start:
{
lean_inc(v_regular_54_);
return v_regular_54_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim___boxed(lean_object* v_motive_55_, lean_object* v_t_56_, lean_object* v_h_57_, lean_object* v_regular_58_){
_start:
{
uint8_t v_t_boxed_59_; lean_object* v_res_60_; 
v_t_boxed_59_ = lean_unbox(v_t_56_);
v_res_60_ = lp_SqPack_SqPack_O1_Tangent_Kind_regular_elim(v_motive_55_, v_t_boxed_59_, v_h_57_, v_regular_58_);
lean_dec(v_regular_58_);
return v_res_60_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Kind_ofNat(lean_object* v_n_61_){
_start:
{
lean_object* v___x_62_; uint8_t v___x_63_; 
v___x_62_ = lean_unsigned_to_nat(0u);
v___x_63_ = lean_nat_dec_le(v_n_61_, v___x_62_);
if (v___x_63_ == 0)
{
lean_object* v___x_64_; uint8_t v___x_65_; 
v___x_64_ = lean_unsigned_to_nat(1u);
v___x_65_ = lean_nat_dec_le(v_n_61_, v___x_64_);
if (v___x_65_ == 0)
{
uint8_t v___x_66_; 
v___x_66_ = 2;
return v___x_66_;
}
else
{
uint8_t v___x_67_; 
v___x_67_ = 1;
return v___x_67_;
}
}
else
{
uint8_t v___x_68_; 
v___x_68_ = 0;
return v___x_68_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Kind_ofNat___boxed(lean_object* v_n_69_){
_start:
{
uint8_t v_res_70_; lean_object* v_r_71_; 
v_res_70_ = lp_SqPack_SqPack_O1_Tangent_Kind_ofNat(v_n_69_);
lean_dec(v_n_69_);
v_r_71_ = lean_box(v_res_70_);
return v_r_71_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_instDecidableEqKind(uint8_t v_x_72_, uint8_t v_y_73_){
_start:
{
lean_object* v___x_74_; lean_object* v___x_75_; lean_object* v___x_76_; lean_object* v___x_77_; uint8_t v___x_78_; 
v___x_74_ = lean_box(v_x_72_);
v___x_75_ = lean_obj_tag_nat(v___x_74_);
lean_dec(v___x_74_);
v___x_76_ = lean_box(v_y_73_);
v___x_77_ = lean_obj_tag_nat(v___x_76_);
lean_dec(v___x_76_);
v___x_78_ = lean_nat_dec_eq(v___x_75_, v___x_77_);
return v___x_78_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_instDecidableEqKind___boxed(lean_object* v_x_79_, lean_object* v_y_80_){
_start:
{
uint8_t v_x_23__boxed_81_; uint8_t v_y_24__boxed_82_; uint8_t v_res_83_; lean_object* v_r_84_; 
v_x_23__boxed_81_ = lean_unbox(v_x_79_);
v_y_24__boxed_82_ = lean_unbox(v_y_80_);
v_res_83_ = lp_SqPack_SqPack_O1_Tangent_instDecidableEqKind(v_x_23__boxed_81_, v_y_24__boxed_82_);
v_r_84_ = lean_box(v_res_83_);
return v_r_84_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6(void){
_start:
{
lean_object* v___x_94_; lean_object* v___x_95_; 
v___x_94_ = lean_unsigned_to_nat(2u);
v___x_95_ = lean_nat_to_int(v___x_94_);
return v___x_95_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7(void){
_start:
{
lean_object* v___x_96_; lean_object* v___x_97_; 
v___x_96_ = lean_unsigned_to_nat(1u);
v___x_97_ = lean_nat_to_int(v___x_96_);
return v___x_97_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr(uint8_t v_x_98_, lean_object* v_prec_99_){
_start:
{
lean_object* v___y_101_; lean_object* v___y_108_; lean_object* v___y_115_; 
switch(v_x_98_)
{
case 0:
{
lean_object* v___x_121_; uint8_t v___x_122_; 
v___x_121_ = lean_unsigned_to_nat(1024u);
v___x_122_ = lean_nat_dec_le(v___x_121_, v_prec_99_);
if (v___x_122_ == 0)
{
lean_object* v___x_123_; 
v___x_123_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___y_101_ = v___x_123_;
goto v___jp_100_;
}
else
{
lean_object* v___x_124_; 
v___x_124_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___y_101_ = v___x_124_;
goto v___jp_100_;
}
}
case 1:
{
lean_object* v___x_125_; uint8_t v___x_126_; 
v___x_125_ = lean_unsigned_to_nat(1024u);
v___x_126_ = lean_nat_dec_le(v___x_125_, v_prec_99_);
if (v___x_126_ == 0)
{
lean_object* v___x_127_; 
v___x_127_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___y_108_ = v___x_127_;
goto v___jp_107_;
}
else
{
lean_object* v___x_128_; 
v___x_128_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___y_108_ = v___x_128_;
goto v___jp_107_;
}
}
default: 
{
lean_object* v___x_129_; uint8_t v___x_130_; 
v___x_129_ = lean_unsigned_to_nat(1024u);
v___x_130_ = lean_nat_dec_le(v___x_129_, v_prec_99_);
if (v___x_130_ == 0)
{
lean_object* v___x_131_; 
v___x_131_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___y_115_ = v___x_131_;
goto v___jp_114_;
}
else
{
lean_object* v___x_132_; 
v___x_132_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___y_115_ = v___x_132_;
goto v___jp_114_;
}
}
}
v___jp_100_:
{
lean_object* v___x_102_; lean_object* v___x_103_; uint8_t v___x_104_; lean_object* v___x_105_; lean_object* v___x_106_; 
v___x_102_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__1));
lean_inc(v___y_101_);
v___x_103_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_103_, 0, v___y_101_);
lean_ctor_set(v___x_103_, 1, v___x_102_);
v___x_104_ = 0;
v___x_105_ = lean_alloc_ctor(6, 1, 1);
lean_ctor_set(v___x_105_, 0, v___x_103_);
lean_ctor_set_uint8(v___x_105_, sizeof(void*)*1, v___x_104_);
v___x_106_ = l_Repr_addAppParen(v___x_105_, v_prec_99_);
return v___x_106_;
}
v___jp_107_:
{
lean_object* v___x_109_; lean_object* v___x_110_; uint8_t v___x_111_; lean_object* v___x_112_; lean_object* v___x_113_; 
v___x_109_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__3));
lean_inc(v___y_108_);
v___x_110_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_110_, 0, v___y_108_);
lean_ctor_set(v___x_110_, 1, v___x_109_);
v___x_111_ = 0;
v___x_112_ = lean_alloc_ctor(6, 1, 1);
lean_ctor_set(v___x_112_, 0, v___x_110_);
lean_ctor_set_uint8(v___x_112_, sizeof(void*)*1, v___x_111_);
v___x_113_ = l_Repr_addAppParen(v___x_112_, v_prec_99_);
return v___x_113_;
}
v___jp_114_:
{
lean_object* v___x_116_; lean_object* v___x_117_; uint8_t v___x_118_; lean_object* v___x_119_; lean_object* v___x_120_; 
v___x_116_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__5));
lean_inc(v___y_115_);
v___x_117_ = lean_alloc_ctor(4, 2, 0);
lean_ctor_set(v___x_117_, 0, v___y_115_);
lean_ctor_set(v___x_117_, 1, v___x_116_);
v___x_118_ = 0;
v___x_119_ = lean_alloc_ctor(6, 1, 1);
lean_ctor_set(v___x_119_, 0, v___x_117_);
lean_ctor_set_uint8(v___x_119_, sizeof(void*)*1, v___x_118_);
v___x_120_ = l_Repr_addAppParen(v___x_119_, v_prec_99_);
return v___x_120_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___boxed(lean_object* v_x_133_, lean_object* v_prec_134_){
_start:
{
uint8_t v_x_171__boxed_135_; lean_object* v_res_136_; 
v_x_171__boxed_135_ = lean_unbox(v_x_133_);
v_res_136_ = lp_SqPack_SqPack_O1_Tangent_instReprKind_repr(v_x_171__boxed_135_, v_prec_134_);
lean_dec(v_prec_134_);
return v_res_136_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0(void){
_start:
{
lean_object* v___x_139_; lean_object* v___x_140_; 
v___x_139_ = lean_unsigned_to_nat(0u);
v___x_140_ = lean_nat_to_int(v___x_139_);
return v___x_140_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1(void){
_start:
{
lean_object* v___x_141_; lean_object* v___x_142_; 
v___x_141_ = lean_unsigned_to_nat(268435456u);
v___x_142_ = lean_nat_to_int(v___x_141_);
return v___x_142_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2(void){
_start:
{
lean_object* v___x_143_; lean_object* v___x_144_; 
v___x_143_ = lean_unsigned_to_nat(1073741824u);
v___x_144_ = lean_nat_to_int(v___x_143_);
return v___x_144_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3(void){
_start:
{
lean_object* v___x_145_; lean_object* v___x_146_; 
v___x_145_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_146_ = lean_int_mul(v___x_145_, v___x_145_);
return v___x_146_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__4(void){
_start:
{
lean_object* v___x_147_; lean_object* v___x_148_; lean_object* v___x_149_; 
v___x_147_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_148_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_149_ = lean_int_mul(v___x_148_, v___x_147_);
return v___x_149_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5(void){
_start:
{
lean_object* v___x_150_; lean_object* v___x_151_; 
v___x_150_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_151_ = lean_int_mul(v___x_150_, v___x_150_);
return v___x_151_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__6(void){
_start:
{
lean_object* v___x_152_; lean_object* v___x_153_; lean_object* v___x_154_; 
v___x_152_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5);
v___x_153_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__4, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__4);
v___x_154_ = lean_int_mul(v___x_153_, v___x_152_);
return v___x_154_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__7(void){
_start:
{
lean_object* v___x_155_; lean_object* v___x_156_; lean_object* v___x_157_; 
v___x_155_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__5);
v___x_156_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3);
v___x_157_ = lean_int_mul(v___x_156_, v___x_155_);
return v___x_157_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Turn_ok(lean_object* v_t_158_){
_start:
{
lean_object* v_m0_159_; lean_object* v_m1_160_; lean_object* v_C_161_; lean_object* v_S_162_; lean_object* v_lam_163_; lean_object* v___x_164_; uint8_t v___x_165_; 
v_m0_159_ = lean_ctor_get(v_t_158_, 0);
v_m1_160_ = lean_ctor_get(v_t_158_, 1);
v_C_161_ = lean_ctor_get(v_t_158_, 2);
v_S_162_ = lean_ctor_get(v_t_158_, 3);
v_lam_163_ = lean_ctor_get(v_t_158_, 4);
v___x_164_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_165_ = lean_int_dec_le(v___x_164_, v_m0_159_);
if (v___x_165_ == 0)
{
return v___x_165_;
}
else
{
uint8_t v___x_166_; 
v___x_166_ = lean_int_dec_le(v_m0_159_, v_m1_160_);
if (v___x_166_ == 0)
{
return v___x_166_;
}
else
{
uint8_t v___x_167_; 
v___x_167_ = lean_int_dec_lt(v___x_164_, v_m1_160_);
if (v___x_167_ == 0)
{
return v___x_167_;
}
else
{
lean_object* v___x_168_; uint8_t v___x_169_; 
v___x_168_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_169_ = lean_int_dec_le(v_m1_160_, v___x_168_);
if (v___x_169_ == 0)
{
return v___x_169_;
}
else
{
lean_object* v___x_170_; lean_object* v___x_171_; lean_object* v___x_172_; lean_object* v___x_173_; uint8_t v___x_174_; 
v___x_170_ = lean_int_mul(v_C_161_, v_C_161_);
v___x_171_ = lean_int_mul(v_S_162_, v_S_162_);
v___x_172_ = lean_int_add(v___x_170_, v___x_171_);
lean_dec(v___x_171_);
lean_dec(v___x_170_);
v___x_173_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__3);
v___x_174_ = lean_int_dec_le(v___x_172_, v___x_173_);
lean_dec(v___x_172_);
if (v___x_174_ == 0)
{
return v___x_174_;
}
else
{
lean_object* v___x_175_; lean_object* v___x_176_; lean_object* v___x_177_; lean_object* v___x_178_; lean_object* v___x_179_; lean_object* v___x_180_; lean_object* v___x_181_; uint8_t v___x_182_; 
v___x_175_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__6, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__6);
v___x_176_ = lean_int_mul(v___x_175_, v_lam_163_);
v___x_177_ = lean_int_mul(v_lam_163_, v_lam_163_);
v___x_178_ = lean_int_mul(v_m1_160_, v_m1_160_);
v___x_179_ = lean_int_mul(v___x_177_, v___x_178_);
lean_dec(v___x_178_);
lean_dec(v___x_177_);
v___x_180_ = lean_int_add(v___x_176_, v___x_179_);
lean_dec(v___x_179_);
lean_dec(v___x_176_);
v___x_181_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__7, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__7);
v___x_182_ = lean_int_dec_le(v___x_180_, v___x_181_);
lean_dec(v___x_180_);
return v___x_182_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Turn_ok___boxed(lean_object* v_t_183_){
_start:
{
uint8_t v_res_184_; lean_object* v_r_185_; 
v_res_184_ = lp_SqPack_SqPack_O1_Tangent_Turn_ok(v_t_183_);
lean_dec_ref(v_t_183_);
v_r_185_ = lean_box(v_res_184_);
return v_r_185_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Axis_sees(lean_object* v_A_186_, lean_object* v_h_187_, lean_object* v_n_188_){
_start:
{
uint8_t v_kind_189_; 
v_kind_189_ = lean_ctor_get_uint8(v_A_186_, sizeof(void*)*1);
switch(v_kind_189_)
{
case 0:
{
uint8_t v___x_190_; 
v___x_190_ = 1;
return v___x_190_;
}
case 1:
{
lean_object* v_base_191_; uint8_t v___x_192_; 
v_base_191_ = lean_ctor_get(v_A_186_, 0);
v___x_192_ = lean_int_dec_le(v_base_191_, v_n_188_);
if (v___x_192_ == 0)
{
return v___x_192_;
}
else
{
lean_object* v___x_193_; lean_object* v___x_194_; lean_object* v___x_195_; uint8_t v___x_196_; 
v___x_193_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_194_ = lean_int_mul(v___x_193_, v_h_187_);
v___x_195_ = lean_int_add(v_base_191_, v___x_194_);
lean_dec(v___x_194_);
v___x_196_ = lean_int_dec_le(v_n_188_, v___x_195_);
lean_dec(v___x_195_);
return v___x_196_;
}
}
default: 
{
lean_object* v_base_197_; lean_object* v___x_198_; lean_object* v___x_199_; uint8_t v___x_200_; 
v_base_197_ = lean_ctor_get(v_A_186_, 0);
v___x_198_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_199_ = lean_int_add(v_base_197_, v___x_198_);
v___x_200_ = lean_int_dec_le(v___x_199_, v_n_188_);
lean_dec(v___x_199_);
if (v___x_200_ == 0)
{
return v___x_200_;
}
else
{
lean_object* v___x_201_; lean_object* v___x_202_; lean_object* v___x_203_; uint8_t v___x_204_; 
v___x_201_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_202_ = lean_int_mul(v___x_201_, v_h_187_);
v___x_203_ = lean_int_add(v_base_197_, v___x_202_);
lean_dec(v___x_202_);
v___x_204_ = lean_int_dec_le(v_n_188_, v___x_203_);
lean_dec(v___x_203_);
return v___x_204_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_sees___boxed(lean_object* v_A_205_, lean_object* v_h_206_, lean_object* v_n_207_){
_start:
{
uint8_t v_res_208_; lean_object* v_r_209_; 
v_res_208_ = lp_SqPack_SqPack_O1_Tangent_Axis_sees(v_A_205_, v_h_206_, v_n_207_);
lean_dec(v_n_207_);
lean_dec(v_h_206_);
lean_dec_ref(v_A_205_);
v_r_209_ = lean_box(v_res_208_);
return v_r_209_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_flatZ(lean_object* v_h_210_, lean_object* v_t_211_, lean_object* v_m_212_, lean_object* v_o_213_){
_start:
{
lean_object* v_C_214_; lean_object* v_S_215_; lean_object* v___x_216_; lean_object* v___x_217_; lean_object* v___x_218_; lean_object* v___x_219_; lean_object* v___x_220_; lean_object* v___x_221_; lean_object* v___x_222_; 
v_C_214_ = lean_ctor_get(v_t_211_, 2);
v_S_215_ = lean_ctor_get(v_t_211_, 3);
v___x_216_ = lean_int_mul(v_h_210_, v_C_214_);
v___x_217_ = lean_int_mul(v_h_210_, v_S_215_);
v___x_218_ = lean_int_add(v___x_217_, v_o_213_);
lean_dec(v___x_217_);
v___x_219_ = lean_int_mul(v___x_218_, v_m_212_);
lean_dec(v___x_218_);
v___x_220_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_221_ = lean_int_ediv(v___x_219_, v___x_220_);
lean_dec(v___x_219_);
v___x_222_ = lean_int_add(v___x_216_, v___x_221_);
lean_dec(v___x_221_);
lean_dec(v___x_216_);
return v___x_222_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_flatZ___boxed(lean_object* v_h_223_, lean_object* v_t_224_, lean_object* v_m_225_, lean_object* v_o_226_){
_start:
{
lean_object* v_res_227_; 
v_res_227_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_223_, v_t_224_, v_m_225_, v_o_226_);
lean_dec(v_o_226_);
lean_dec(v_m_225_);
lean_dec_ref(v_t_224_);
lean_dec(v_h_223_);
return v_res_227_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_plainZ(lean_object* v_h_228_, lean_object* v_t_229_, lean_object* v_m_230_, lean_object* v_m_x27_231_, lean_object* v_o_232_){
_start:
{
lean_object* v_C_233_; lean_object* v_S_234_; lean_object* v___x_235_; lean_object* v_d_236_; lean_object* v___x_237_; lean_object* v___x_238_; lean_object* v___y_240_; lean_object* v___x_243_; uint8_t v___x_244_; 
v_C_233_ = lean_ctor_get(v_t_229_, 2);
v_S_234_ = lean_ctor_get(v_t_229_, 3);
v___x_235_ = lean_int_mul(v_h_228_, v_C_233_);
v_d_236_ = lean_int_sub(v___x_235_, v_o_232_);
lean_dec(v___x_235_);
v___x_237_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_228_, v_t_229_, v_m_230_, v_o_232_);
v___x_238_ = lean_int_mul(v_h_228_, v_S_234_);
v___x_243_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_244_ = lean_int_dec_le(v_d_236_, v___x_243_);
if (v___x_244_ == 0)
{
lean_object* v___x_245_; lean_object* v___x_246_; lean_object* v___x_247_; lean_object* v___x_248_; lean_object* v___x_249_; lean_object* v___x_250_; 
v___x_245_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_246_ = lean_int_mul(v_d_236_, v___x_245_);
lean_dec(v_d_236_);
v___x_247_ = lean_int_mul(v___x_246_, v_m_x27_231_);
lean_dec(v___x_246_);
v___x_248_ = lean_int_add(v_m_230_, v_m_x27_231_);
v___x_249_ = lean_int_mul(v___x_248_, v___x_248_);
lean_dec(v___x_248_);
v___x_250_ = lean_int_ediv(v___x_247_, v___x_249_);
lean_dec(v___x_249_);
lean_dec(v___x_247_);
v___y_240_ = v___x_250_;
goto v___jp_239_;
}
else
{
lean_object* v___x_251_; lean_object* v___x_252_; lean_object* v___x_253_; 
v___x_251_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_252_ = lean_int_mul(v_d_236_, v___x_251_);
lean_dec(v_d_236_);
v___x_253_ = lean_int_ediv(v___x_252_, v_m_230_);
lean_dec(v___x_252_);
v___y_240_ = v___x_253_;
goto v___jp_239_;
}
v___jp_239_:
{
lean_object* v___x_241_; uint8_t v___x_242_; 
v___x_241_ = lean_int_add(v___x_238_, v___y_240_);
lean_dec(v___y_240_);
lean_dec(v___x_238_);
v___x_242_ = lean_int_dec_le(v___x_237_, v___x_241_);
if (v___x_242_ == 0)
{
lean_dec(v___x_237_);
return v___x_241_;
}
else
{
lean_dec(v___x_241_);
return v___x_237_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_plainZ___boxed(lean_object* v_h_254_, lean_object* v_t_255_, lean_object* v_m_256_, lean_object* v_m_x27_257_, lean_object* v_o_258_){
_start:
{
lean_object* v_res_259_; 
v_res_259_ = lp_SqPack_SqPack_O1_Tangent_plainZ(v_h_254_, v_t_255_, v_m_256_, v_m_x27_257_, v_o_258_);
lean_dec(v_o_258_);
lean_dec(v_m_x27_257_);
lean_dec(v_m_256_);
lean_dec_ref(v_t_255_);
lean_dec(v_h_254_);
return v_res_259_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0(void){
_start:
{
lean_object* v___x_260_; lean_object* v___x_261_; 
v___x_260_ = lean_unsigned_to_nat(4u);
v___x_261_ = lean_nat_to_int(v___x_260_);
return v___x_261_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__1(void){
_start:
{
lean_object* v___x_262_; lean_object* v___x_263_; 
v___x_262_ = lean_cstr_to_nat("17592186044416");
v___x_263_ = lean_nat_to_int(v___x_262_);
return v___x_263_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_bendZ(lean_object* v_m_264_, lean_object* v_m_x27_265_, lean_object* v_psi_266_){
_start:
{
lean_object* v___x_267_; lean_object* v___x_268_; lean_object* v___x_269_; lean_object* v___x_270_; lean_object* v___y_272_; lean_object* v___x_276_; uint8_t v___x_277_; 
v___x_267_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0);
v___x_268_ = lean_int_mul(v___x_267_, v_psi_266_);
v___x_269_ = lean_int_mul(v_m_264_, v_m_264_);
v___x_270_ = lean_int_mul(v___x_268_, v___x_269_);
lean_dec(v___x_269_);
lean_dec(v___x_268_);
v___x_276_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_277_ = lean_int_dec_lt(v___x_276_, v_psi_266_);
if (v___x_277_ == 0)
{
v___y_272_ = v___x_276_;
goto v___jp_271_;
}
else
{
lean_object* v___x_278_; lean_object* v___x_279_; lean_object* v___x_280_; 
v___x_278_ = lean_int_sub(v_m_264_, v_m_x27_265_);
v___x_279_ = lean_int_mul(v___x_278_, v___x_278_);
lean_dec(v___x_278_);
v___x_280_ = lean_int_mul(v_psi_266_, v___x_279_);
lean_dec(v___x_279_);
v___y_272_ = v___x_280_;
goto v___jp_271_;
}
v___jp_271_:
{
lean_object* v___x_273_; lean_object* v___x_274_; lean_object* v___x_275_; 
v___x_273_ = lean_int_sub(v___x_270_, v___y_272_);
lean_dec(v___y_272_);
lean_dec(v___x_270_);
v___x_274_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__1, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__1);
v___x_275_ = lean_int_ediv(v___x_273_, v___x_274_);
lean_dec(v___x_273_);
return v___x_275_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_bendZ___boxed(lean_object* v_m_281_, lean_object* v_m_x27_282_, lean_object* v_psi_283_){
_start:
{
lean_object* v_res_284_; 
v_res_284_ = lp_SqPack_SqPack_O1_Tangent_bendZ(v_m_281_, v_m_x27_282_, v_psi_283_);
lean_dec(v_psi_283_);
lean_dec(v_m_x27_282_);
lean_dec(v_m_281_);
return v_res_284_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0(void){
_start:
{
lean_object* v___x_285_; lean_object* v___x_286_; 
v___x_285_ = lean_unsigned_to_nat(16384u);
v___x_286_ = lean_nat_to_int(v___x_285_);
return v___x_286_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_nearZ(lean_object* v_h_287_, lean_object* v_t_288_, lean_object* v_m_289_, lean_object* v_m_x27_290_, lean_object* v_q_291_, lean_object* v_psi_292_){
_start:
{
lean_object* v___x_293_; lean_object* v___x_294_; lean_object* v___x_295_; lean_object* v___x_296_; lean_object* v_f_297_; uint8_t v___x_298_; 
v___x_293_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_294_ = lean_int_mul(v_q_291_, v___x_293_);
v___x_295_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_287_, v_t_288_, v_m_289_, v___x_294_);
lean_dec(v___x_294_);
v___x_296_ = lp_SqPack_SqPack_O1_Tangent_bendZ(v_m_289_, v_m_x27_290_, v_psi_292_);
v_f_297_ = lean_int_add(v___x_295_, v___x_296_);
lean_dec(v___x_296_);
lean_dec(v___x_295_);
v___x_298_ = lean_int_dec_eq(v_q_291_, v_h_287_);
if (v___x_298_ == 0)
{
return v_f_297_;
}
else
{
lean_object* v_lam_299_; lean_object* v___x_300_; lean_object* v___x_301_; lean_object* v___x_302_; lean_object* v___x_303_; lean_object* v___x_304_; lean_object* v___x_305_; lean_object* v___x_306_; uint8_t v___x_307_; 
v_lam_299_ = lean_ctor_get(v_t_288_, 4);
v___x_300_ = lean_int_mul(v_h_287_, v_lam_299_);
v___x_301_ = lean_int_mul(v___x_300_, v_m_289_);
lean_dec(v___x_300_);
v___x_302_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_303_ = lean_int_ediv(v___x_301_, v___x_302_);
lean_dec(v___x_301_);
v___x_304_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_305_ = lean_int_mul(v_psi_292_, v___x_304_);
v___x_306_ = lean_int_sub(v___x_303_, v___x_305_);
lean_dec(v___x_305_);
lean_dec(v___x_303_);
v___x_307_ = lean_int_dec_le(v_f_297_, v___x_306_);
if (v___x_307_ == 0)
{
lean_dec(v_f_297_);
return v___x_306_;
}
else
{
lean_dec(v___x_306_);
return v_f_297_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_nearZ___boxed(lean_object* v_h_308_, lean_object* v_t_309_, lean_object* v_m_310_, lean_object* v_m_x27_311_, lean_object* v_q_312_, lean_object* v_psi_313_){
_start:
{
lean_object* v_res_314_; 
v_res_314_ = lp_SqPack_SqPack_O1_Tangent_nearZ(v_h_308_, v_t_309_, v_m_310_, v_m_x27_311_, v_q_312_, v_psi_313_);
lean_dec(v_psi_313_);
lean_dec(v_q_312_);
lean_dec(v_m_x27_311_);
lean_dec(v_m_310_);
lean_dec_ref(v_t_309_);
lean_dec(v_h_308_);
return v_res_314_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(lean_object* v_A_315_, lean_object* v_h_316_, lean_object* v_m_317_, lean_object* v_v_318_){
_start:
{
uint8_t v_kind_319_; 
v_kind_319_ = lean_ctor_get_uint8(v_A_315_, sizeof(void*)*1);
switch(v_kind_319_)
{
case 0:
{
lean_object* v___x_320_; lean_object* v___x_321_; 
v___x_320_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_321_ = lean_int_mul(v_v_318_, v___x_320_);
return v___x_321_;
}
case 1:
{
lean_object* v_base_322_; lean_object* v___x_323_; lean_object* v___x_324_; lean_object* v___x_325_; lean_object* v___x_326_; lean_object* v___x_327_; lean_object* v___x_328_; lean_object* v___x_329_; 
v_base_322_ = lean_ctor_get(v_A_315_, 0);
v___x_323_ = lean_int_add(v_base_322_, v_h_316_);
v___x_324_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_325_ = lean_int_mul(v___x_323_, v___x_324_);
lean_dec(v___x_323_);
v___x_326_ = lean_int_mul(v_v_318_, v_m_317_);
v___x_327_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_328_ = lean_int_ediv(v___x_326_, v___x_327_);
lean_dec(v___x_326_);
v___x_329_ = lean_int_add(v___x_325_, v___x_328_);
lean_dec(v___x_328_);
lean_dec(v___x_325_);
return v___x_329_;
}
default: 
{
lean_object* v_base_330_; lean_object* v___x_331_; lean_object* v___x_332_; lean_object* v___x_333_; lean_object* v___x_334_; lean_object* v___x_335_; lean_object* v___x_336_; 
v_base_330_ = lean_ctor_get(v_A_315_, 0);
v___x_331_ = lean_int_add(v_base_330_, v_h_316_);
v___x_332_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_333_ = lean_int_mul(v___x_331_, v___x_332_);
lean_dec(v___x_331_);
v___x_334_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_335_ = lean_int_mul(v_v_318_, v___x_334_);
v___x_336_ = lean_int_add(v___x_333_, v___x_335_);
lean_dec(v___x_335_);
lean_dec(v___x_333_);
return v___x_336_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_lowZ___boxed(lean_object* v_A_337_, lean_object* v_h_338_, lean_object* v_m_339_, lean_object* v_v_340_){
_start:
{
lean_object* v_res_341_; 
v_res_341_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_337_, v_h_338_, v_m_339_, v_v_340_);
lean_dec(v_v_340_);
lean_dec(v_m_339_);
lean_dec(v_h_338_);
lean_dec_ref(v_A_337_);
return v_res_341_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_highZ(lean_object* v_A_342_, lean_object* v_h_343_, lean_object* v_m_344_, lean_object* v_v_345_){
_start:
{
uint8_t v_kind_346_; 
v_kind_346_ = lean_ctor_get_uint8(v_A_342_, sizeof(void*)*1);
switch(v_kind_346_)
{
case 0:
{
lean_object* v___x_347_; lean_object* v___x_348_; 
v___x_347_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_348_ = lean_int_mul(v_v_345_, v___x_347_);
return v___x_348_;
}
case 1:
{
lean_object* v_base_349_; lean_object* v___x_350_; lean_object* v___x_351_; lean_object* v___x_352_; lean_object* v___x_353_; lean_object* v___x_354_; lean_object* v___x_355_; lean_object* v___x_356_; lean_object* v___x_357_; 
v_base_349_ = lean_ctor_get(v_A_342_, 0);
v___x_350_ = lean_int_add(v_base_349_, v_h_343_);
v___x_351_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_352_ = lean_int_mul(v___x_350_, v___x_351_);
lean_dec(v___x_350_);
v___x_353_ = lean_int_mul(v_v_345_, v_m_344_);
v___x_354_ = lean_int_neg(v___x_353_);
lean_dec(v___x_353_);
v___x_355_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_356_ = lean_int_ediv(v___x_354_, v___x_355_);
lean_dec(v___x_354_);
v___x_357_ = lean_int_sub(v___x_352_, v___x_356_);
lean_dec(v___x_356_);
lean_dec(v___x_352_);
return v___x_357_;
}
default: 
{
lean_object* v_base_358_; lean_object* v___x_359_; lean_object* v___x_360_; lean_object* v___x_361_; lean_object* v___x_362_; lean_object* v___x_363_; lean_object* v___x_364_; 
v_base_358_ = lean_ctor_get(v_A_342_, 0);
v___x_359_ = lean_int_add(v_base_358_, v_h_343_);
v___x_360_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_361_ = lean_int_mul(v___x_359_, v___x_360_);
lean_dec(v___x_359_);
v___x_362_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_363_ = lean_int_mul(v_v_345_, v___x_362_);
v___x_364_ = lean_int_add(v___x_361_, v___x_363_);
lean_dec(v___x_363_);
lean_dec(v___x_361_);
return v___x_364_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_highZ___boxed(lean_object* v_A_365_, lean_object* v_h_366_, lean_object* v_m_367_, lean_object* v_v_368_){
_start:
{
lean_object* v_res_369_; 
v_res_369_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_A_365_, v_h_366_, v_m_367_, v_v_368_);
lean_dec(v_v_368_);
lean_dec(v_m_367_);
lean_dec(v_h_366_);
lean_dec_ref(v_A_365_);
return v_res_369_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(lean_object* v_A_370_, lean_object* v_h_371_, lean_object* v_t_372_, lean_object* v_m_373_, lean_object* v_m_x27_374_, lean_object* v_n_375_, lean_object* v_side_376_, lean_object* v_v_377_){
_start:
{
uint8_t v_kind_378_; 
v_kind_378_ = lean_ctor_get_uint8(v_A_370_, sizeof(void*)*1);
switch(v_kind_378_)
{
case 0:
{
lean_object* v___x_379_; lean_object* v___x_380_; lean_object* v___x_381_; lean_object* v___x_382_; lean_object* v___x_383_; lean_object* v___x_384_; lean_object* v___x_385_; 
v___x_379_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_380_ = lean_int_mul(v_n_375_, v___x_379_);
v___x_381_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_382_ = lean_int_mul(v_v_377_, v___x_381_);
v___x_383_ = lean_int_sub(v___x_380_, v___x_382_);
lean_dec(v___x_382_);
lean_dec(v___x_380_);
v___x_384_ = lean_int_mul(v_side_376_, v___x_383_);
lean_dec(v___x_383_);
v___x_385_ = lp_SqPack_SqPack_O1_Tangent_plainZ(v_h_371_, v_t_372_, v_m_373_, v_m_x27_374_, v___x_384_);
lean_dec(v___x_384_);
return v___x_385_;
}
case 1:
{
lean_object* v_base_386_; lean_object* v___x_387_; lean_object* v___x_388_; lean_object* v___x_389_; lean_object* v___x_390_; lean_object* v___x_391_; lean_object* v___x_392_; 
v_base_386_ = lean_ctor_get(v_A_370_, 0);
v___x_387_ = lean_int_sub(v_n_375_, v_base_386_);
v___x_388_ = lean_int_sub(v___x_387_, v_h_371_);
lean_dec(v___x_387_);
v___x_389_ = lean_int_mul(v_side_376_, v___x_388_);
lean_dec(v___x_388_);
v___x_390_ = lean_int_neg(v_side_376_);
v___x_391_ = lean_int_mul(v___x_390_, v_v_377_);
lean_dec(v___x_390_);
v___x_392_ = lp_SqPack_SqPack_O1_Tangent_nearZ(v_h_371_, v_t_372_, v_m_373_, v_m_x27_374_, v___x_389_, v___x_391_);
lean_dec(v___x_391_);
lean_dec(v___x_389_);
return v___x_392_;
}
default: 
{
lean_object* v_base_393_; lean_object* v___x_394_; lean_object* v___x_395_; lean_object* v___x_396_; lean_object* v___x_397_; lean_object* v___x_398_; lean_object* v___x_399_; lean_object* v___x_400_; lean_object* v___x_401_; lean_object* v___x_402_; 
v_base_393_ = lean_ctor_get(v_A_370_, 0);
v___x_394_ = lean_int_sub(v_n_375_, v_base_393_);
v___x_395_ = lean_int_sub(v___x_394_, v_h_371_);
lean_dec(v___x_394_);
v___x_396_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_397_ = lean_int_mul(v___x_395_, v___x_396_);
lean_dec(v___x_395_);
v___x_398_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_nearZ___closed__0);
v___x_399_ = lean_int_mul(v_v_377_, v___x_398_);
v___x_400_ = lean_int_sub(v___x_397_, v___x_399_);
lean_dec(v___x_399_);
lean_dec(v___x_397_);
v___x_401_ = lean_int_mul(v_side_376_, v___x_400_);
lean_dec(v___x_400_);
v___x_402_ = lp_SqPack_SqPack_O1_Tangent_flatZ(v_h_371_, v_t_372_, v_m_373_, v___x_401_);
lean_dec(v___x_401_);
return v___x_402_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_reachZ___boxed(lean_object* v_A_403_, lean_object* v_h_404_, lean_object* v_t_405_, lean_object* v_m_406_, lean_object* v_m_x27_407_, lean_object* v_n_408_, lean_object* v_side_409_, lean_object* v_v_410_){
_start:
{
lean_object* v_res_411_; 
v_res_411_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_403_, v_h_404_, v_t_405_, v_m_406_, v_m_x27_407_, v_n_408_, v_side_409_, v_v_410_);
lean_dec(v_v_410_);
lean_dec(v_side_409_);
lean_dec(v_n_408_);
lean_dec(v_m_x27_407_);
lean_dec(v_m_406_);
lean_dec_ref(v_t_405_);
lean_dec(v_h_404_);
lean_dec_ref(v_A_403_);
return v_res_411_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_at0(lean_object* v_L_412_, lean_object* v_n_413_, lean_object* v_k_414_){
_start:
{
lean_object* v_ticks_415_; lean_object* v_s0_416_; lean_object* v___x_417_; lean_object* v___x_418_; lean_object* v___x_419_; lean_object* v___x_420_; lean_object* v___x_421_; uint8_t v___x_422_; 
v_ticks_415_ = lean_ctor_get(v_L_412_, 1);
v_s0_416_ = lean_ctor_get(v_L_412_, 2);
v___x_417_ = lean_unsigned_to_nat(1u);
v___x_418_ = lean_nat_add(v_ticks_415_, v___x_417_);
v___x_419_ = lean_nat_mul(v_n_413_, v___x_418_);
lean_dec(v___x_418_);
v___x_420_ = lean_nat_add(v___x_419_, v_k_414_);
lean_dec(v___x_419_);
v___x_421_ = lean_array_get_size(v_s0_416_);
v___x_422_ = lean_nat_dec_lt(v___x_420_, v___x_421_);
if (v___x_422_ == 0)
{
lean_object* v___x_423_; 
lean_dec(v___x_420_);
v___x_423_ = lean_unsigned_to_nat(0u);
return v___x_423_;
}
else
{
lean_object* v___x_424_; 
v___x_424_ = lean_array_fget_borrowed(v_s0_416_, v___x_420_);
lean_dec(v___x_420_);
lean_inc(v___x_424_);
return v___x_424_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_at0___boxed(lean_object* v_L_425_, lean_object* v_n_426_, lean_object* v_k_427_){
_start:
{
lean_object* v_res_428_; 
v_res_428_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_425_, v_n_426_, v_k_427_);
lean_dec(v_k_427_);
lean_dec(v_n_426_);
lean_dec_ref(v_L_425_);
return v_res_428_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_at1(lean_object* v_L_429_, lean_object* v_n_430_, lean_object* v_k_431_){
_start:
{
lean_object* v_ticks_432_; lean_object* v_s1_433_; lean_object* v___x_434_; lean_object* v___x_435_; lean_object* v___x_436_; lean_object* v___x_437_; lean_object* v___x_438_; uint8_t v___x_439_; 
v_ticks_432_ = lean_ctor_get(v_L_429_, 1);
v_s1_433_ = lean_ctor_get(v_L_429_, 3);
v___x_434_ = lean_unsigned_to_nat(1u);
v___x_435_ = lean_nat_add(v_ticks_432_, v___x_434_);
v___x_436_ = lean_nat_mul(v_n_430_, v___x_435_);
lean_dec(v___x_435_);
v___x_437_ = lean_nat_add(v___x_436_, v_k_431_);
lean_dec(v___x_436_);
v___x_438_ = lean_array_get_size(v_s1_433_);
v___x_439_ = lean_nat_dec_lt(v___x_437_, v___x_438_);
if (v___x_439_ == 0)
{
lean_object* v___x_440_; 
lean_dec(v___x_437_);
v___x_440_ = lean_unsigned_to_nat(0u);
return v___x_440_;
}
else
{
lean_object* v___x_441_; 
v___x_441_ = lean_array_fget_borrowed(v_s1_433_, v___x_437_);
lean_dec(v___x_437_);
lean_inc(v___x_441_);
return v___x_441_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_at1___boxed(lean_object* v_L_442_, lean_object* v_n_443_, lean_object* v_k_444_){
_start:
{
lean_object* v_res_445_; 
v_res_445_ = lp_SqPack_SqPack_O1_Tangent_Lines_at1(v_L_442_, v_n_443_, v_k_444_);
lean_dec(v_k_444_);
lean_dec(v_n_443_);
lean_dec_ref(v_L_442_);
return v_res_445_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_mass(lean_object* v_L_446_, lean_object* v_n_447_, lean_object* v_k_448_){
_start:
{
lean_object* v___x_449_; lean_object* v___x_450_; lean_object* v___x_451_; lean_object* v___x_452_; lean_object* v___x_453_; 
v___x_449_ = lean_unsigned_to_nat(1u);
v___x_450_ = lean_nat_add(v_k_448_, v___x_449_);
v___x_451_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_446_, v_n_447_, v___x_450_);
lean_dec(v___x_450_);
v___x_452_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_446_, v_n_447_, v_k_448_);
v___x_453_ = lean_nat_sub(v___x_451_, v___x_452_);
lean_dec(v___x_452_);
lean_dec(v___x_451_);
return v___x_453_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_mass___boxed(lean_object* v_L_454_, lean_object* v_n_455_, lean_object* v_k_456_){
_start:
{
lean_object* v_res_457_; 
v_res_457_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_L_454_, v_n_455_, v_k_456_);
lean_dec(v_k_456_);
lean_dec(v_n_455_);
lean_dec_ref(v_L_454_);
return v_res_457_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__0(lean_object* v_L_458_, lean_object* v_n_459_, lean_object* v_x_460_){
_start:
{
if (lean_obj_tag(v_x_460_) == 0)
{
uint8_t v___x_461_; 
v___x_461_ = 1;
return v___x_461_;
}
else
{
lean_object* v_head_462_; lean_object* v_tail_463_; lean_object* v___x_464_; lean_object* v___x_465_; lean_object* v___x_466_; lean_object* v___x_467_; uint8_t v___x_468_; 
v_head_462_ = lean_ctor_get(v_x_460_, 0);
v_tail_463_ = lean_ctor_get(v_x_460_, 1);
v___x_464_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_458_, v_n_459_, v_head_462_);
v___x_465_ = lean_unsigned_to_nat(1u);
v___x_466_ = lean_nat_add(v_head_462_, v___x_465_);
v___x_467_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_458_, v_n_459_, v___x_466_);
v___x_468_ = lean_nat_dec_le(v___x_464_, v___x_467_);
lean_dec(v___x_467_);
lean_dec(v___x_464_);
if (v___x_468_ == 0)
{
lean_dec(v___x_466_);
return v___x_468_;
}
else
{
lean_object* v___x_469_; lean_object* v___x_470_; lean_object* v___x_471_; lean_object* v___x_472_; lean_object* v___x_473_; uint8_t v___x_474_; 
v___x_469_ = lp_SqPack_SqPack_O1_Tangent_Lines_at1(v_L_458_, v_n_459_, v___x_466_);
lean_dec(v___x_466_);
v___x_470_ = lp_SqPack_SqPack_O1_Tangent_Lines_at1(v_L_458_, v_n_459_, v_head_462_);
v___x_471_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_L_458_, v_n_459_, v_head_462_);
v___x_472_ = lean_nat_mul(v_head_462_, v___x_471_);
lean_dec(v___x_471_);
v___x_473_ = lean_nat_add(v___x_470_, v___x_472_);
lean_dec(v___x_472_);
lean_dec(v___x_470_);
v___x_474_ = lean_nat_dec_eq(v___x_469_, v___x_473_);
lean_dec(v___x_473_);
lean_dec(v___x_469_);
if (v___x_474_ == 0)
{
return v___x_474_;
}
else
{
v_x_460_ = v_tail_463_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__0___boxed(lean_object* v_L_476_, lean_object* v_n_477_, lean_object* v_x_478_){
_start:
{
uint8_t v_res_479_; lean_object* v_r_480_; 
v_res_479_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__0(v_L_476_, v_n_477_, v_x_478_);
lean_dec(v_x_478_);
lean_dec(v_n_477_);
lean_dec_ref(v_L_476_);
v_r_480_ = lean_box(v_res_479_);
return v_r_480_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__1(lean_object* v_L_481_, lean_object* v_x_482_){
_start:
{
if (lean_obj_tag(v_x_482_) == 0)
{
uint8_t v___x_483_; 
lean_dec_ref(v_L_481_);
v___x_483_ = 1;
return v___x_483_;
}
else
{
lean_object* v_head_484_; lean_object* v_tail_485_; lean_object* v_ticks_486_; lean_object* v___x_487_; uint8_t v___x_488_; 
v_head_484_ = lean_ctor_get(v_x_482_, 0);
v_tail_485_ = lean_ctor_get(v_x_482_, 1);
v_ticks_486_ = lean_ctor_get(v_L_481_, 1);
lean_inc(v_ticks_486_);
v___x_487_ = l_List_range(v_ticks_486_);
v___x_488_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__0(v_L_481_, v_head_484_, v___x_487_);
lean_dec(v___x_487_);
if (v___x_488_ == 0)
{
lean_dec_ref(v_L_481_);
return v___x_488_;
}
else
{
v_x_482_ = v_tail_485_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__1___boxed(lean_object* v_L_490_, lean_object* v_x_491_){
_start:
{
uint8_t v_res_492_; lean_object* v_r_493_; 
v_res_492_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__1(v_L_490_, v_x_491_);
lean_dec(v_x_491_);
v_r_493_ = lean_box(v_res_492_);
return v_r_493_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Lines_good(lean_object* v_L_494_){
_start:
{
lean_object* v_count_495_; lean_object* v___x_496_; uint8_t v___x_497_; 
v_count_495_ = lean_ctor_get(v_L_494_, 0);
lean_inc(v_count_495_);
v___x_496_ = l_List_range(v_count_495_);
v___x_497_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Lines_good_spec__1(v_L_494_, v___x_496_);
lean_dec(v___x_496_);
return v___x_497_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_good___boxed(lean_object* v_L_498_){
_start:
{
uint8_t v_res_499_; lean_object* v_r_500_; 
v_res_499_ = lp_SqPack_SqPack_O1_Tangent_Lines_good(v_L_498_);
v_r_500_ = lean_box(v_res_499_);
return v_r_500_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_payZ(lean_object* v_L_501_, lean_object* v_n_502_, lean_object* v_a_503_, lean_object* v_b_504_, lean_object* v_up_505_, lean_object* v_dn_506_){
_start:
{
lean_object* v___x_507_; lean_object* v___x_508_; lean_object* v___x_509_; lean_object* v___y_511_; lean_object* v___y_512_; lean_object* v___y_541_; lean_object* v___y_542_; lean_object* v___y_545_; lean_object* v___y_552_; lean_object* v___x_554_; uint8_t v___x_555_; 
lean_inc(v_a_503_);
v___x_507_ = lean_nat_to_int(v_a_503_);
lean_inc(v_b_504_);
v___x_508_ = lean_nat_to_int(v_b_504_);
v___x_509_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v___x_554_ = lean_int_ediv(v_up_505_, v___x_509_);
v___x_555_ = lean_int_dec_le(v___x_508_, v___x_554_);
if (v___x_555_ == 0)
{
v___y_552_ = v___x_554_;
goto v___jp_551_;
}
else
{
lean_dec(v___x_554_);
lean_inc(v___x_508_);
v___y_552_ = v___x_508_;
goto v___jp_551_;
}
v___jp_510_:
{
lean_object* v_q_513_; lean_object* v_ar_514_; lean_object* v_aa_515_; lean_object* v___x_516_; lean_object* v___x_517_; lean_object* v___x_518_; lean_object* v___x_519_; lean_object* v___x_520_; lean_object* v___x_521_; lean_object* v___x_522_; lean_object* v___x_523_; lean_object* v___x_524_; lean_object* v___x_525_; lean_object* v___x_526_; lean_object* v___x_527_; lean_object* v___x_528_; lean_object* v___x_529_; lean_object* v___x_530_; lean_object* v___x_531_; lean_object* v___x_532_; lean_object* v___x_533_; lean_object* v___x_534_; lean_object* v___x_535_; lean_object* v___x_536_; lean_object* v___x_537_; lean_object* v___x_538_; lean_object* v___x_539_; 
v_q_513_ = l_Int_toNat(v___y_512_);
lean_dec(v___y_512_);
v_ar_514_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_501_, v_n_502_, v___y_511_);
v_aa_515_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_501_, v_n_502_, v_a_503_);
v___x_516_ = lp_SqPack_SqPack_O1_Tangent_Lines_at1(v_L_501_, v_n_502_, v___y_511_);
lean_dec(v___y_511_);
v___x_517_ = lean_nat_add(v___x_516_, v_ar_514_);
lean_dec(v___x_516_);
v___x_518_ = lp_SqPack_SqPack_O1_Tangent_Lines_at1(v_L_501_, v_n_502_, v_q_513_);
v___x_519_ = lean_nat_add(v___x_517_, v___x_518_);
lean_dec(v___x_518_);
lean_dec(v___x_517_);
v___x_520_ = lean_nat_to_int(v___x_519_);
v___x_521_ = lp_SqPack_SqPack_O1_Tangent_Lines_at1(v_L_501_, v_n_502_, v_a_503_);
lean_dec(v_a_503_);
v___x_522_ = lean_nat_add(v___x_521_, v_aa_515_);
lean_dec(v___x_521_);
v___x_523_ = lp_SqPack_SqPack_O1_Tangent_Lines_at1(v_L_501_, v_n_502_, v_b_504_);
v___x_524_ = lean_nat_add(v___x_522_, v___x_523_);
lean_dec(v___x_523_);
lean_dec(v___x_522_);
v___x_525_ = lean_nat_to_int(v___x_524_);
v___x_526_ = lean_int_sub(v___x_520_, v___x_525_);
lean_dec(v___x_525_);
lean_dec(v___x_520_);
v___x_527_ = lean_int_mul(v___x_526_, v___x_509_);
lean_dec(v___x_526_);
v___x_528_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_501_, v_n_502_, v_b_504_);
lean_dec(v_b_504_);
v___x_529_ = lean_nat_to_int(v___x_528_);
v___x_530_ = lean_nat_to_int(v_ar_514_);
v___x_531_ = lean_int_sub(v___x_529_, v___x_530_);
lean_dec(v___x_530_);
lean_dec(v___x_529_);
v___x_532_ = lean_int_mul(v_up_505_, v___x_531_);
lean_dec(v___x_531_);
v___x_533_ = lean_int_add(v___x_527_, v___x_532_);
lean_dec(v___x_532_);
lean_dec(v___x_527_);
v___x_534_ = lp_SqPack_SqPack_O1_Tangent_Lines_at0(v_L_501_, v_n_502_, v_q_513_);
lean_dec(v_q_513_);
v___x_535_ = lean_nat_to_int(v___x_534_);
v___x_536_ = lean_nat_to_int(v_aa_515_);
v___x_537_ = lean_int_sub(v___x_535_, v___x_536_);
lean_dec(v___x_536_);
lean_dec(v___x_535_);
v___x_538_ = lean_int_mul(v_dn_506_, v___x_537_);
lean_dec(v___x_537_);
v___x_539_ = lean_int_sub(v___x_533_, v___x_538_);
lean_dec(v___x_538_);
lean_dec(v___x_533_);
return v___x_539_;
}
v___jp_540_:
{
uint8_t v___x_543_; 
v___x_543_ = lean_int_dec_le(v___x_507_, v___y_542_);
if (v___x_543_ == 0)
{
lean_dec(v___y_542_);
v___y_511_ = v___y_541_;
v___y_512_ = v___x_507_;
goto v___jp_510_;
}
else
{
lean_dec(v___x_507_);
v___y_511_ = v___y_541_;
v___y_512_ = v___y_542_;
goto v___jp_510_;
}
}
v___jp_544_:
{
lean_object* v_r_546_; lean_object* v___x_547_; lean_object* v___x_548_; lean_object* v___x_549_; uint8_t v___x_550_; 
v_r_546_ = l_Int_toNat(v___y_545_);
lean_dec(v___y_545_);
v___x_547_ = lean_int_neg(v_dn_506_);
v___x_548_ = lean_int_ediv(v___x_547_, v___x_509_);
lean_dec(v___x_547_);
v___x_549_ = lean_int_neg(v___x_548_);
lean_dec(v___x_548_);
v___x_550_ = lean_int_dec_le(v___x_508_, v___x_549_);
if (v___x_550_ == 0)
{
lean_dec(v___x_508_);
v___y_541_ = v_r_546_;
v___y_542_ = v___x_549_;
goto v___jp_540_;
}
else
{
lean_dec(v___x_549_);
v___y_541_ = v_r_546_;
v___y_542_ = v___x_508_;
goto v___jp_540_;
}
}
v___jp_551_:
{
uint8_t v___x_553_; 
v___x_553_ = lean_int_dec_le(v___x_507_, v___y_552_);
if (v___x_553_ == 0)
{
lean_dec(v___y_552_);
lean_inc(v___x_507_);
v___y_545_ = v___x_507_;
goto v___jp_544_;
}
else
{
v___y_545_ = v___y_552_;
goto v___jp_544_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_payZ___boxed(lean_object* v_L_556_, lean_object* v_n_557_, lean_object* v_a_558_, lean_object* v_b_559_, lean_object* v_up_560_, lean_object* v_dn_561_){
_start:
{
lean_object* v_res_562_; 
v_res_562_ = lp_SqPack_SqPack_O1_Tangent_Lines_payZ(v_L_556_, v_n_557_, v_a_558_, v_b_559_, v_up_560_, v_dn_561_);
lean_dec(v_dn_561_);
lean_dec(v_up_560_);
lean_dec(v_n_557_);
lean_dec_ref(v_L_556_);
return v_res_562_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_half(lean_object* v_b_563_){
_start:
{
lean_object* v_P_564_; lean_object* v___x_565_; lean_object* v___x_566_; lean_object* v___x_567_; 
v_P_564_ = lean_ctor_get(v_b_563_, 0);
v___x_565_ = lean_unsigned_to_nat(1u);
v___x_566_ = lean_nat_shiftr(v_P_564_, v___x_565_);
v___x_567_ = lean_nat_to_int(v___x_566_);
return v___x_567_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_half___boxed(lean_object* v_b_568_){
_start:
{
lean_object* v_res_569_; 
v_res_569_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_568_);
lean_dec_ref(v_b_568_);
return v_res_569_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_shape(lean_object* v_b_570_){
_start:
{
lean_object* v_P_571_; lean_object* v_w_572_; lean_object* v_B_573_; lean_object* v_one_574_; lean_object* v_V_575_; lean_object* v_H_576_; lean_object* v___x_577_; lean_object* v___x_578_; lean_object* v___x_579_; lean_object* v___x_580_; uint8_t v___x_581_; 
v_P_571_ = lean_ctor_get(v_b_570_, 0);
lean_inc(v_P_571_);
v_w_572_ = lean_ctor_get(v_b_570_, 1);
lean_inc(v_w_572_);
v_B_573_ = lean_ctor_get(v_b_570_, 2);
lean_inc(v_B_573_);
v_one_574_ = lean_ctor_get(v_b_570_, 3);
lean_inc(v_one_574_);
v_V_575_ = lean_ctor_get(v_b_570_, 4);
lean_inc_ref(v_V_575_);
v_H_576_ = lean_ctor_get(v_b_570_, 5);
lean_inc_ref(v_H_576_);
lean_dec_ref(v_b_570_);
v___x_577_ = lean_unsigned_to_nat(2u);
v___x_578_ = lean_unsigned_to_nat(1u);
v___x_579_ = lean_nat_shiftr(v_P_571_, v___x_578_);
v___x_580_ = lean_nat_mul(v___x_577_, v___x_579_);
v___x_581_ = lean_nat_dec_eq(v_P_571_, v___x_580_);
lean_dec(v___x_580_);
if (v___x_581_ == 0)
{
lean_dec(v___x_579_);
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
lean_dec(v_one_574_);
lean_dec(v_B_573_);
lean_dec(v_w_572_);
lean_dec(v_P_571_);
return v___x_581_;
}
else
{
uint8_t v___x_582_; 
v___x_582_ = lean_nat_dec_le(v___x_578_, v___x_579_);
lean_dec(v___x_579_);
if (v___x_582_ == 0)
{
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
lean_dec(v_one_574_);
lean_dec(v_B_573_);
lean_dec(v_w_572_);
lean_dec(v_P_571_);
return v___x_582_;
}
else
{
uint8_t v___x_583_; 
v___x_583_ = lean_nat_dec_le(v___x_577_, v_w_572_);
if (v___x_583_ == 0)
{
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
lean_dec(v_one_574_);
lean_dec(v_B_573_);
lean_dec(v_w_572_);
lean_dec(v_P_571_);
return v___x_583_;
}
else
{
uint8_t v___x_584_; 
v___x_584_ = lean_nat_dec_le(v___x_577_, v_B_573_);
if (v___x_584_ == 0)
{
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
lean_dec(v_one_574_);
lean_dec(v_B_573_);
lean_dec(v_w_572_);
lean_dec(v_P_571_);
return v___x_584_;
}
else
{
lean_object* v___x_585_; uint8_t v___x_586_; 
v___x_585_ = lean_unsigned_to_nat(0u);
v___x_586_ = lean_nat_dec_lt(v___x_585_, v_one_574_);
lean_dec(v_one_574_);
if (v___x_586_ == 0)
{
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
lean_dec(v_B_573_);
lean_dec(v_w_572_);
lean_dec(v_P_571_);
return v___x_586_;
}
else
{
lean_object* v_count_587_; lean_object* v_ticks_588_; lean_object* v___x_589_; lean_object* v___x_590_; uint8_t v___x_591_; 
v_count_587_ = lean_ctor_get(v_V_575_, 0);
v_ticks_588_ = lean_ctor_get(v_V_575_, 1);
v___x_589_ = lean_nat_mul(v_P_571_, v_w_572_);
lean_dec(v_w_572_);
v___x_590_ = lean_nat_add(v___x_589_, v___x_578_);
v___x_591_ = lean_nat_dec_eq(v_count_587_, v___x_590_);
lean_dec(v___x_590_);
if (v___x_591_ == 0)
{
lean_dec(v___x_589_);
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
lean_dec(v_B_573_);
lean_dec(v_P_571_);
return v___x_591_;
}
else
{
lean_object* v___x_592_; uint8_t v___x_593_; 
v___x_592_ = lean_nat_mul(v_P_571_, v_B_573_);
lean_dec(v_B_573_);
lean_dec(v_P_571_);
v___x_593_ = lean_nat_dec_eq(v_ticks_588_, v___x_592_);
if (v___x_593_ == 0)
{
lean_dec(v___x_592_);
lean_dec(v___x_589_);
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
return v___x_593_;
}
else
{
lean_object* v_count_594_; lean_object* v_ticks_595_; lean_object* v___x_596_; uint8_t v___x_597_; 
v_count_594_ = lean_ctor_get(v_H_576_, 0);
v_ticks_595_ = lean_ctor_get(v_H_576_, 1);
v___x_596_ = lean_nat_add(v___x_592_, v___x_578_);
lean_dec(v___x_592_);
v___x_597_ = lean_nat_dec_eq(v_count_594_, v___x_596_);
lean_dec(v___x_596_);
if (v___x_597_ == 0)
{
lean_dec(v___x_589_);
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
return v___x_597_;
}
else
{
uint8_t v___x_598_; 
v___x_598_ = lean_nat_dec_eq(v_ticks_595_, v___x_589_);
lean_dec(v___x_589_);
if (v___x_598_ == 0)
{
lean_dec_ref(v_H_576_);
lean_dec_ref(v_V_575_);
return v___x_598_;
}
else
{
uint8_t v___x_599_; 
v___x_599_ = lp_SqPack_SqPack_O1_Tangent_Lines_good(v_V_575_);
if (v___x_599_ == 0)
{
lean_dec_ref(v_H_576_);
return v___x_599_;
}
else
{
uint8_t v___x_600_; 
v___x_600_ = lp_SqPack_SqPack_O1_Tangent_Lines_good(v_H_576_);
return v___x_600_;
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
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_shape___boxed(lean_object* v_b_601_){
_start:
{
uint8_t v_res_602_; lean_object* v_r_603_; 
v_res_602_ = lp_SqPack_SqPack_O1_Tangent_Board_shape(v_b_601_);
v_r_603_ = lean_box(v_res_602_);
return v_r_603_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0(void){
_start:
{
lean_object* v___x_604_; lean_object* v___x_605_; 
v___x_604_ = lean_unsigned_to_nat(131072u);
v___x_605_ = lean_nat_to_int(v___x_604_);
return v___x_605_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__1(void){
_start:
{
lean_object* v___x_606_; lean_object* v___x_607_; 
v___x_606_ = lean_unsigned_to_nat(92682u);
v___x_607_ = lean_nat_to_int(v___x_606_);
return v___x_607_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2(void){
_start:
{
lean_object* v___x_608_; lean_object* v___x_609_; 
v___x_608_ = lean_unsigned_to_nat(65536u);
v___x_609_ = lean_nat_to_int(v___x_608_);
return v___x_609_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span(lean_object* v_A_610_, lean_object* v_L_611_, lean_object* v_h_612_, lean_object* v_v0_613_, lean_object* v_v1_614_){
_start:
{
uint8_t v_kind_615_; 
v_kind_615_ = lean_ctor_get_uint8(v_A_610_, sizeof(void*)*1);
switch(v_kind_615_)
{
case 0:
{
lean_object* v_count_616_; lean_object* v___x_617_; lean_object* v___x_618_; lean_object* v_c_619_; lean_object* v___x_620_; lean_object* v___x_621_; lean_object* v___x_622_; lean_object* v_r_623_; lean_object* v___x_624_; lean_object* v_lo_625_; lean_object* v___y_627_; lean_object* v___x_630_; lean_object* v___x_631_; lean_object* v___x_632_; lean_object* v___x_633_; uint8_t v___x_634_; 
v_count_616_ = lean_ctor_get(v_L_611_, 0);
lean_inc(v_count_616_);
lean_dec_ref(v_L_611_);
v___x_617_ = lean_int_add(v_v0_613_, v_v1_614_);
v___x_618_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0);
v_c_619_ = lean_int_ediv(v___x_617_, v___x_618_);
lean_dec(v___x_617_);
v___x_620_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__1, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__1);
v___x_621_ = lean_int_mul(v_h_612_, v___x_620_);
v___x_622_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2);
v_r_623_ = lean_int_ediv(v___x_621_, v___x_622_);
lean_dec(v___x_621_);
v___x_624_ = lean_int_sub(v_c_619_, v_r_623_);
v_lo_625_ = l_Int_toNat(v___x_624_);
lean_dec(v___x_624_);
v___x_630_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_631_ = lean_int_add(v_c_619_, v___x_630_);
lean_dec(v_c_619_);
v___x_632_ = lean_int_add(v___x_631_, v_r_623_);
lean_dec(v_r_623_);
lean_dec(v___x_631_);
v___x_633_ = l_Int_toNat(v___x_632_);
lean_dec(v___x_632_);
v___x_634_ = lean_nat_dec_le(v_count_616_, v___x_633_);
if (v___x_634_ == 0)
{
lean_dec(v_count_616_);
v___y_627_ = v___x_633_;
goto v___jp_626_;
}
else
{
lean_dec(v___x_633_);
v___y_627_ = v_count_616_;
goto v___jp_626_;
}
v___jp_626_:
{
lean_object* v___x_628_; lean_object* v___x_629_; 
v___x_628_ = lean_nat_sub(v___y_627_, v_lo_625_);
lean_dec(v___y_627_);
v___x_629_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_629_, 0, v_lo_625_);
lean_ctor_set(v___x_629_, 1, v___x_628_);
return v___x_629_;
}
}
case 1:
{
lean_object* v_base_635_; lean_object* v___x_636_; lean_object* v___x_637_; lean_object* v___x_638_; lean_object* v___x_639_; lean_object* v___x_640_; lean_object* v___x_641_; lean_object* v___x_642_; 
lean_dec_ref(v_L_611_);
v_base_635_ = lean_ctor_get(v_A_610_, 0);
v___x_636_ = l_Int_toNat(v_base_635_);
v___x_637_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_638_ = lean_int_mul(v___x_637_, v_h_612_);
v___x_639_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_640_ = lean_int_add(v___x_638_, v___x_639_);
lean_dec(v___x_638_);
v___x_641_ = l_Int_toNat(v___x_640_);
lean_dec(v___x_640_);
v___x_642_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_642_, 0, v___x_636_);
lean_ctor_set(v___x_642_, 1, v___x_641_);
return v___x_642_;
}
default: 
{
lean_object* v_base_643_; lean_object* v___x_644_; lean_object* v___x_645_; lean_object* v___x_646_; lean_object* v___x_647_; lean_object* v___x_648_; lean_object* v___x_649_; lean_object* v___x_650_; 
lean_dec_ref(v_L_611_);
v_base_643_ = lean_ctor_get(v_A_610_, 0);
v___x_644_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_645_ = lean_int_add(v_base_643_, v___x_644_);
v___x_646_ = l_Int_toNat(v___x_645_);
lean_dec(v___x_645_);
v___x_647_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_648_ = lean_int_mul(v___x_647_, v_h_612_);
v___x_649_ = l_Int_toNat(v___x_648_);
lean_dec(v___x_648_);
v___x_650_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_650_, 0, v___x_646_);
lean_ctor_set(v___x_650_, 1, v___x_649_);
return v___x_650_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_span___boxed(lean_object* v_A_651_, lean_object* v_L_652_, lean_object* v_h_653_, lean_object* v_v0_654_, lean_object* v_v1_655_){
_start:
{
lean_object* v_res_656_; 
v_res_656_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_A_651_, v_L_652_, v_h_653_, v_v0_654_, v_v1_655_);
lean_dec(v_v1_655_);
lean_dec(v_v0_654_);
lean_dec(v_h_653_);
lean_dec_ref(v_A_651_);
return v_res_656_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_pickOf___closed__0(void){
_start:
{
lean_object* v___x_657_; lean_object* v___x_658_; 
v___x_657_ = lean_cstr_to_nat("4294967296");
v___x_658_ = lean_nat_to_int(v___x_657_);
return v___x_658_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_pickOf(lean_object* v_L_659_, lean_object* v_h_660_, lean_object* v_t_661_, lean_object* v_A_662_, lean_object* v_v0_663_, lean_object* v_v1_664_, lean_object* v_z_665_, lean_object* v_side_666_, lean_object* v_n_667_){
_start:
{
lean_object* v_m0_668_; lean_object* v_m1_669_; lean_object* v_ticks_670_; lean_object* v___x_671_; lean_object* v_u00_672_; lean_object* v_u01_673_; lean_object* v_u10_674_; lean_object* v_u11_675_; lean_object* v___x_676_; lean_object* v_d00_677_; lean_object* v_d01_678_; lean_object* v_d10_679_; lean_object* v_d11_680_; lean_object* v___x_681_; lean_object* v___x_682_; lean_object* v_u_683_; lean_object* v___x_684_; lean_object* v___x_685_; lean_object* v_d_686_; lean_object* v___x_687_; lean_object* v___x_688_; lean_object* v___x_689_; lean_object* v_a_690_; lean_object* v___y_692_; lean_object* v___x_701_; lean_object* v___x_702_; lean_object* v___x_703_; lean_object* v___x_704_; lean_object* v___x_705_; uint8_t v___x_706_; 
v_m0_668_ = lean_ctor_get(v_t_661_, 0);
v_m1_669_ = lean_ctor_get(v_t_661_, 1);
v_ticks_670_ = lean_ctor_get(v_L_659_, 1);
lean_inc(v_ticks_670_);
lean_dec_ref(v_L_659_);
lean_inc(v_n_667_);
v___x_671_ = lean_nat_to_int(v_n_667_);
v_u00_672_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_662_, v_h_660_, v_t_661_, v_m0_668_, v_m1_669_, v___x_671_, v_side_666_, v_v0_663_);
v_u01_673_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_662_, v_h_660_, v_t_661_, v_m0_668_, v_m1_669_, v___x_671_, v_side_666_, v_v1_664_);
v_u10_674_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_662_, v_h_660_, v_t_661_, v_m1_669_, v_m0_668_, v___x_671_, v_side_666_, v_v0_663_);
v_u11_675_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_662_, v_h_660_, v_t_661_, v_m1_669_, v_m0_668_, v___x_671_, v_side_666_, v_v1_664_);
v___x_676_ = lean_int_neg(v_side_666_);
v_d00_677_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_662_, v_h_660_, v_t_661_, v_m0_668_, v_m1_669_, v___x_671_, v___x_676_, v_v0_663_);
v_d01_678_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_662_, v_h_660_, v_t_661_, v_m0_668_, v_m1_669_, v___x_671_, v___x_676_, v_v1_664_);
v_d10_679_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_662_, v_h_660_, v_t_661_, v_m1_669_, v_m0_668_, v___x_671_, v___x_676_, v_v0_663_);
v_d11_680_ = lp_SqPack_SqPack_O1_Tangent_Axis_reachZ(v_A_662_, v_h_660_, v_t_661_, v_m1_669_, v_m0_668_, v___x_671_, v___x_676_, v_v1_664_);
lean_dec(v___x_676_);
lean_dec(v___x_671_);
v___x_681_ = lean_int_add(v_u00_672_, v_u01_673_);
v___x_682_ = lean_int_add(v___x_681_, v_u10_674_);
lean_dec(v___x_681_);
v_u_683_ = lean_int_add(v___x_682_, v_u11_675_);
lean_dec(v___x_682_);
v___x_684_ = lean_int_add(v_d00_677_, v_d01_678_);
v___x_685_ = lean_int_add(v___x_684_, v_d10_679_);
lean_dec(v___x_684_);
v_d_686_ = lean_int_add(v___x_685_, v_d11_680_);
lean_dec(v___x_685_);
v___x_687_ = lean_int_sub(v_z_665_, v_d_686_);
v___x_688_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pickOf___closed__0, &lp_SqPack_SqPack_O1_Tangent_pickOf___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_pickOf___closed__0);
v___x_689_ = lean_int_ediv(v___x_687_, v___x_688_);
lean_dec(v___x_687_);
v_a_690_ = l_Int_toNat(v___x_689_);
lean_dec(v___x_689_);
v___x_701_ = lean_int_add(v_z_665_, v_u_683_);
v___x_702_ = lean_int_neg(v___x_701_);
lean_dec(v___x_701_);
v___x_703_ = lean_int_ediv(v___x_702_, v___x_688_);
lean_dec(v___x_702_);
v___x_704_ = lean_int_neg(v___x_703_);
lean_dec(v___x_703_);
v___x_705_ = l_Int_toNat(v___x_704_);
lean_dec(v___x_704_);
v___x_706_ = lean_nat_dec_le(v_ticks_670_, v___x_705_);
if (v___x_706_ == 0)
{
lean_dec(v_ticks_670_);
v___y_692_ = v___x_705_;
goto v___jp_691_;
}
else
{
lean_dec(v___x_705_);
v___y_692_ = v_ticks_670_;
goto v___jp_691_;
}
v___jp_691_:
{
lean_object* v___x_693_; lean_object* v___x_694_; lean_object* v___x_695_; uint8_t v___x_696_; 
v___x_693_ = lean_unsigned_to_nat(0u);
v___x_694_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_695_ = lean_int_add(v_u_683_, v_d_686_);
lean_dec(v_d_686_);
lean_dec(v_u_683_);
v___x_696_ = lean_int_dec_lt(v___x_694_, v___x_695_);
lean_dec(v___x_695_);
if (v___x_696_ == 0)
{
lean_object* v___x_697_; 
lean_dec(v___y_692_);
lean_dec(v_a_690_);
v___x_697_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_697_, 0, v_n_667_);
lean_ctor_set(v___x_697_, 1, v___x_693_);
lean_ctor_set(v___x_697_, 2, v___x_693_);
lean_ctor_set(v___x_697_, 3, v_u00_672_);
lean_ctor_set(v___x_697_, 4, v_u01_673_);
lean_ctor_set(v___x_697_, 5, v_u10_674_);
lean_ctor_set(v___x_697_, 6, v_u11_675_);
lean_ctor_set(v___x_697_, 7, v_d00_677_);
lean_ctor_set(v___x_697_, 8, v_d01_678_);
lean_ctor_set(v___x_697_, 9, v_d10_679_);
lean_ctor_set(v___x_697_, 10, v_d11_680_);
return v___x_697_;
}
else
{
uint8_t v___x_698_; 
v___x_698_ = lean_nat_dec_lt(v_a_690_, v___y_692_);
if (v___x_698_ == 0)
{
lean_object* v___x_699_; 
lean_dec(v___y_692_);
lean_dec(v_a_690_);
v___x_699_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_699_, 0, v_n_667_);
lean_ctor_set(v___x_699_, 1, v___x_693_);
lean_ctor_set(v___x_699_, 2, v___x_693_);
lean_ctor_set(v___x_699_, 3, v_u00_672_);
lean_ctor_set(v___x_699_, 4, v_u01_673_);
lean_ctor_set(v___x_699_, 5, v_u10_674_);
lean_ctor_set(v___x_699_, 6, v_u11_675_);
lean_ctor_set(v___x_699_, 7, v_d00_677_);
lean_ctor_set(v___x_699_, 8, v_d01_678_);
lean_ctor_set(v___x_699_, 9, v_d10_679_);
lean_ctor_set(v___x_699_, 10, v_d11_680_);
return v___x_699_;
}
else
{
lean_object* v___x_700_; 
v___x_700_ = lean_alloc_ctor(0, 11, 0);
lean_ctor_set(v___x_700_, 0, v_n_667_);
lean_ctor_set(v___x_700_, 1, v_a_690_);
lean_ctor_set(v___x_700_, 2, v___y_692_);
lean_ctor_set(v___x_700_, 3, v_u00_672_);
lean_ctor_set(v___x_700_, 4, v_u01_673_);
lean_ctor_set(v___x_700_, 5, v_u10_674_);
lean_ctor_set(v___x_700_, 6, v_u11_675_);
lean_ctor_set(v___x_700_, 7, v_d00_677_);
lean_ctor_set(v___x_700_, 8, v_d01_678_);
lean_ctor_set(v___x_700_, 9, v_d10_679_);
lean_ctor_set(v___x_700_, 10, v_d11_680_);
return v___x_700_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_pickOf___boxed(lean_object* v_L_707_, lean_object* v_h_708_, lean_object* v_t_709_, lean_object* v_A_710_, lean_object* v_v0_711_, lean_object* v_v1_712_, lean_object* v_z_713_, lean_object* v_side_714_, lean_object* v_n_715_){
_start:
{
lean_object* v_res_716_; 
v_res_716_ = lp_SqPack_SqPack_O1_Tangent_pickOf(v_L_707_, v_h_708_, v_t_709_, v_A_710_, v_v0_711_, v_v1_712_, v_z_713_, v_side_714_, v_n_715_);
lean_dec(v_side_714_);
lean_dec(v_z_713_);
lean_dec(v_v1_712_);
lean_dec(v_v0_711_);
lean_dec_ref(v_A_710_);
lean_dec_ref(v_t_709_);
lean_dec(v_h_708_);
return v_res_716_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_picksOf_spec__0(lean_object* v_f_717_, lean_object* v_a_718_, lean_object* v_a_719_){
_start:
{
if (lean_obj_tag(v_a_718_) == 0)
{
lean_object* v___x_720_; 
lean_dec_ref(v_f_717_);
v___x_720_ = l_List_reverse___redArg(v_a_719_);
return v___x_720_;
}
else
{
lean_object* v_head_721_; lean_object* v_tail_722_; lean_object* v___x_724_; uint8_t v_isShared_725_; uint8_t v_isSharedCheck_731_; 
v_head_721_ = lean_ctor_get(v_a_718_, 0);
v_tail_722_ = lean_ctor_get(v_a_718_, 1);
v_isSharedCheck_731_ = !lean_is_exclusive(v_a_718_);
if (v_isSharedCheck_731_ == 0)
{
v___x_724_ = v_a_718_;
v_isShared_725_ = v_isSharedCheck_731_;
goto v_resetjp_723_;
}
else
{
lean_inc(v_tail_722_);
lean_inc(v_head_721_);
lean_dec(v_a_718_);
v___x_724_ = lean_box(0);
v_isShared_725_ = v_isSharedCheck_731_;
goto v_resetjp_723_;
}
v_resetjp_723_:
{
lean_object* v___x_726_; lean_object* v___x_728_; 
lean_inc_ref(v_f_717_);
v___x_726_ = lean_apply_1(v_f_717_, v_head_721_);
if (v_isShared_725_ == 0)
{
lean_ctor_set(v___x_724_, 1, v_a_719_);
lean_ctor_set(v___x_724_, 0, v___x_726_);
v___x_728_ = v___x_724_;
goto v_reusejp_727_;
}
else
{
lean_object* v_reuseFailAlloc_730_; 
v_reuseFailAlloc_730_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_730_, 0, v___x_726_);
lean_ctor_set(v_reuseFailAlloc_730_, 1, v_a_719_);
v___x_728_ = v_reuseFailAlloc_730_;
goto v_reusejp_727_;
}
v_reusejp_727_:
{
v_a_718_ = v_tail_722_;
v_a_719_ = v___x_728_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_picksOf(lean_object* v_s_732_, lean_object* v_f_733_){
_start:
{
lean_object* v_fst_734_; lean_object* v_snd_735_; lean_object* v___x_736_; lean_object* v___x_737_; lean_object* v___x_738_; lean_object* v___x_739_; lean_object* v___x_740_; 
v_fst_734_ = lean_ctor_get(v_s_732_, 0);
lean_inc(v_fst_734_);
v_snd_735_ = lean_ctor_get(v_s_732_, 1);
lean_inc(v_snd_735_);
lean_dec_ref(v_s_732_);
v___x_736_ = lean_unsigned_to_nat(1u);
v___x_737_ = lean_nat_add(v_fst_734_, v_snd_735_);
lean_dec(v_fst_734_);
v___x_738_ = lean_box(0);
v___x_739_ = l_List_range_x27TR_go(v___x_736_, v_snd_735_, v___x_737_, v___x_738_);
v___x_740_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_picksOf_spec__0(v_f_733_, v___x_739_, v___x_738_);
return v___x_740_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_picksOk_spec__0_spec__0(lean_object* v_L_741_, lean_object* v_A_742_, lean_object* v_h_743_, lean_object* v_x_744_){
_start:
{
if (lean_obj_tag(v_x_744_) == 0)
{
uint8_t v___x_745_; 
v___x_745_ = 1;
return v___x_745_;
}
else
{
lean_object* v_head_746_; lean_object* v_tail_747_; lean_object* v_n_748_; lean_object* v_a_749_; lean_object* v_b_750_; lean_object* v_count_751_; lean_object* v_ticks_752_; uint8_t v___x_753_; 
v_head_746_ = lean_ctor_get(v_x_744_, 0);
lean_inc(v_head_746_);
v_tail_747_ = lean_ctor_get(v_x_744_, 1);
lean_inc(v_tail_747_);
lean_dec_ref_known(v_x_744_, 2);
v_n_748_ = lean_ctor_get(v_head_746_, 0);
lean_inc(v_n_748_);
v_a_749_ = lean_ctor_get(v_head_746_, 1);
lean_inc(v_a_749_);
v_b_750_ = lean_ctor_get(v_head_746_, 2);
lean_inc(v_b_750_);
lean_dec(v_head_746_);
v_count_751_ = lean_ctor_get(v_L_741_, 0);
v_ticks_752_ = lean_ctor_get(v_L_741_, 1);
v___x_753_ = lean_nat_dec_lt(v_n_748_, v_count_751_);
if (v___x_753_ == 0)
{
lean_dec(v_b_750_);
lean_dec(v_a_749_);
lean_dec(v_n_748_);
lean_dec(v_tail_747_);
return v___x_753_;
}
else
{
uint8_t v___x_754_; 
v___x_754_ = lean_nat_dec_le(v_a_749_, v_b_750_);
lean_dec(v_a_749_);
if (v___x_754_ == 0)
{
lean_dec(v_b_750_);
lean_dec(v_n_748_);
lean_dec(v_tail_747_);
return v___x_754_;
}
else
{
uint8_t v___x_755_; 
v___x_755_ = lean_nat_dec_le(v_b_750_, v_ticks_752_);
lean_dec(v_b_750_);
if (v___x_755_ == 0)
{
lean_dec(v_n_748_);
lean_dec(v_tail_747_);
return v___x_755_;
}
else
{
lean_object* v___x_756_; uint8_t v___x_757_; 
v___x_756_ = lean_nat_to_int(v_n_748_);
v___x_757_ = lp_SqPack_SqPack_O1_Tangent_Axis_sees(v_A_742_, v_h_743_, v___x_756_);
lean_dec(v___x_756_);
if (v___x_757_ == 0)
{
lean_dec(v_tail_747_);
return v___x_757_;
}
else
{
v_x_744_ = v_tail_747_;
goto _start;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_picksOk_spec__0_spec__0___boxed(lean_object* v_L_759_, lean_object* v_A_760_, lean_object* v_h_761_, lean_object* v_x_762_){
_start:
{
uint8_t v_res_763_; lean_object* v_r_764_; 
v_res_763_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_picksOk_spec__0_spec__0(v_L_759_, v_A_760_, v_h_761_, v_x_762_);
lean_dec(v_h_761_);
lean_dec_ref(v_A_760_);
lean_dec_ref(v_L_759_);
v_r_764_ = lean_box(v_res_763_);
return v_r_764_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(lean_object* v_L_765_, lean_object* v_A_766_, lean_object* v_h_767_, lean_object* v_x_768_){
_start:
{
if (lean_obj_tag(v_x_768_) == 0)
{
uint8_t v___x_769_; 
v___x_769_ = 1;
return v___x_769_;
}
else
{
lean_object* v_head_770_; lean_object* v_tail_771_; lean_object* v_n_772_; lean_object* v_a_773_; lean_object* v_b_774_; lean_object* v_count_775_; lean_object* v_ticks_776_; uint8_t v___x_777_; 
v_head_770_ = lean_ctor_get(v_x_768_, 0);
lean_inc(v_head_770_);
v_tail_771_ = lean_ctor_get(v_x_768_, 1);
lean_inc(v_tail_771_);
lean_dec_ref_known(v_x_768_, 2);
v_n_772_ = lean_ctor_get(v_head_770_, 0);
lean_inc(v_n_772_);
v_a_773_ = lean_ctor_get(v_head_770_, 1);
lean_inc(v_a_773_);
v_b_774_ = lean_ctor_get(v_head_770_, 2);
lean_inc(v_b_774_);
lean_dec(v_head_770_);
v_count_775_ = lean_ctor_get(v_L_765_, 0);
v_ticks_776_ = lean_ctor_get(v_L_765_, 1);
v___x_777_ = lean_nat_dec_lt(v_n_772_, v_count_775_);
if (v___x_777_ == 0)
{
lean_dec(v_b_774_);
lean_dec(v_a_773_);
lean_dec(v_n_772_);
lean_dec(v_tail_771_);
return v___x_777_;
}
else
{
uint8_t v___x_778_; 
v___x_778_ = lean_nat_dec_le(v_a_773_, v_b_774_);
lean_dec(v_a_773_);
if (v___x_778_ == 0)
{
lean_dec(v_b_774_);
lean_dec(v_n_772_);
lean_dec(v_tail_771_);
return v___x_778_;
}
else
{
uint8_t v___x_779_; 
v___x_779_ = lean_nat_dec_le(v_b_774_, v_ticks_776_);
lean_dec(v_b_774_);
if (v___x_779_ == 0)
{
lean_dec(v_n_772_);
lean_dec(v_tail_771_);
return v___x_779_;
}
else
{
lean_object* v___x_780_; uint8_t v___x_781_; 
v___x_780_ = lean_nat_to_int(v_n_772_);
v___x_781_ = lp_SqPack_SqPack_O1_Tangent_Axis_sees(v_A_766_, v_h_767_, v___x_780_);
lean_dec(v___x_780_);
if (v___x_781_ == 0)
{
lean_dec(v_tail_771_);
return v___x_781_;
}
else
{
uint8_t v___x_782_; 
v___x_782_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_picksOk_spec__0_spec__0(v_L_765_, v_A_766_, v_h_767_, v_tail_771_);
return v___x_782_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0___boxed(lean_object* v_L_783_, lean_object* v_A_784_, lean_object* v_h_785_, lean_object* v_x_786_){
_start:
{
uint8_t v_res_787_; lean_object* v_r_788_; 
v_res_787_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_L_783_, v_A_784_, v_h_785_, v_x_786_);
lean_dec(v_h_785_);
lean_dec_ref(v_A_784_);
lean_dec_ref(v_L_783_);
v_r_788_ = lean_box(v_res_787_);
return v_r_788_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_picksOk(lean_object* v_L_789_, lean_object* v_A_790_, lean_object* v_h_791_, lean_object* v_p_792_){
_start:
{
uint8_t v___x_793_; 
v___x_793_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_L_789_, v_A_790_, v_h_791_, v_p_792_);
return v___x_793_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_picksOk___boxed(lean_object* v_L_794_, lean_object* v_A_795_, lean_object* v_h_796_, lean_object* v_p_797_){
_start:
{
uint8_t v_res_798_; lean_object* v_r_799_; 
v_res_798_ = lp_SqPack_SqPack_O1_Tangent_picksOk(v_L_794_, v_A_795_, v_h_796_, v_p_797_);
lean_dec(v_h_796_);
lean_dec_ref(v_A_795_);
lean_dec_ref(v_L_794_);
v_r_799_ = lean_box(v_res_798_);
return v_r_799_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_lineSum(lean_object* v_L_800_, lean_object* v_f_801_, lean_object* v_g_802_, lean_object* v_x_803_){
_start:
{
if (lean_obj_tag(v_x_803_) == 0)
{
lean_object* v___x_804_; 
lean_dec_ref(v_g_802_);
lean_dec_ref(v_f_801_);
v___x_804_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
return v___x_804_;
}
else
{
lean_object* v_head_805_; lean_object* v_tail_806_; lean_object* v_n_807_; lean_object* v_a_808_; lean_object* v_b_809_; lean_object* v___x_810_; lean_object* v___x_811_; lean_object* v___x_812_; lean_object* v___x_813_; lean_object* v___x_814_; 
v_head_805_ = lean_ctor_get(v_x_803_, 0);
lean_inc_n(v_head_805_, 2);
v_tail_806_ = lean_ctor_get(v_x_803_, 1);
lean_inc(v_tail_806_);
lean_dec_ref_known(v_x_803_, 2);
v_n_807_ = lean_ctor_get(v_head_805_, 0);
lean_inc(v_n_807_);
v_a_808_ = lean_ctor_get(v_head_805_, 1);
lean_inc(v_a_808_);
v_b_809_ = lean_ctor_get(v_head_805_, 2);
lean_inc(v_b_809_);
lean_inc_ref(v_f_801_);
v___x_810_ = lean_apply_1(v_f_801_, v_head_805_);
lean_inc_ref(v_g_802_);
v___x_811_ = lean_apply_1(v_g_802_, v_head_805_);
v___x_812_ = lp_SqPack_SqPack_O1_Tangent_Lines_payZ(v_L_800_, v_n_807_, v_a_808_, v_b_809_, v___x_810_, v___x_811_);
lean_dec(v___x_811_);
lean_dec(v___x_810_);
lean_dec(v_n_807_);
v___x_813_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_L_800_, v_f_801_, v_g_802_, v_tail_806_);
v___x_814_ = lean_int_add(v___x_812_, v___x_813_);
lean_dec(v___x_813_);
lean_dec(v___x_812_);
return v___x_814_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_lineSum___boxed(lean_object* v_L_815_, lean_object* v_f_816_, lean_object* v_g_817_, lean_object* v_x_818_){
_start:
{
lean_object* v_res_819_; 
v_res_819_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_L_815_, v_f_816_, v_g_817_, v_x_818_);
lean_dec_ref(v_L_815_);
return v_res_819_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__0(lean_object* v_self_820_){
_start:
{
lean_object* v_u00_821_; 
v_u00_821_ = lean_ctor_get(v_self_820_, 3);
lean_inc(v_u00_821_);
return v_u00_821_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__0___boxed(lean_object* v_self_822_){
_start:
{
lean_object* v_res_823_; 
v_res_823_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__0(v_self_822_);
lean_dec_ref(v_self_822_);
return v_res_823_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__1(lean_object* v_self_824_){
_start:
{
lean_object* v_d00_825_; 
v_d00_825_ = lean_ctor_get(v_self_824_, 7);
lean_inc(v_d00_825_);
return v_d00_825_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__1___boxed(lean_object* v_self_826_){
_start:
{
lean_object* v_res_827_; 
v_res_827_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__1(v_self_826_);
lean_dec_ref(v_self_826_);
return v_res_827_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__4(lean_object* v_self_828_){
_start:
{
lean_object* v_u01_829_; 
v_u01_829_ = lean_ctor_get(v_self_828_, 4);
lean_inc(v_u01_829_);
return v_u01_829_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__4___boxed(lean_object* v_self_830_){
_start:
{
lean_object* v_res_831_; 
v_res_831_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__4(v_self_830_);
lean_dec_ref(v_self_830_);
return v_res_831_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__2(lean_object* v_self_832_){
_start:
{
lean_object* v_d01_833_; 
v_d01_833_ = lean_ctor_get(v_self_832_, 8);
lean_inc(v_d01_833_);
return v_d01_833_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__2___boxed(lean_object* v_self_834_){
_start:
{
lean_object* v_res_835_; 
v_res_835_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__2(v_self_834_);
lean_dec_ref(v_self_834_);
return v_res_835_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__10(lean_object* v_self_836_){
_start:
{
lean_object* v_u10_837_; 
v_u10_837_ = lean_ctor_get(v_self_836_, 5);
lean_inc(v_u10_837_);
return v_u10_837_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__10___boxed(lean_object* v_self_838_){
_start:
{
lean_object* v_res_839_; 
v_res_839_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__10(v_self_838_);
lean_dec_ref(v_self_838_);
return v_res_839_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__3(lean_object* v_self_840_){
_start:
{
lean_object* v_d10_841_; 
v_d10_841_ = lean_ctor_get(v_self_840_, 9);
lean_inc(v_d10_841_);
return v_d10_841_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__3___boxed(lean_object* v_self_842_){
_start:
{
lean_object* v_res_843_; 
v_res_843_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__3(v_self_842_);
lean_dec_ref(v_self_842_);
return v_res_843_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__7(lean_object* v_self_844_){
_start:
{
lean_object* v_u11_845_; 
v_u11_845_ = lean_ctor_get(v_self_844_, 6);
lean_inc(v_u11_845_);
return v_u11_845_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__7___boxed(lean_object* v_self_846_){
_start:
{
lean_object* v_res_847_; 
v_res_847_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__7(v_self_846_);
lean_dec_ref(v_self_846_);
return v_res_847_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__5(lean_object* v_self_848_){
_start:
{
lean_object* v_d11_849_; 
v_d11_849_ = lean_ctor_get(v_self_848_, 10);
lean_inc(v_d11_849_);
return v_d11_849_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__5___boxed(lean_object* v_self_850_){
_start:
{
lean_object* v_res_851_; 
v_res_851_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__5(v_self_850_);
lean_dec_ref(v_self_850_);
return v_res_851_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__14(lean_object* v_u_852_, lean_object* v_z0_853_, lean_object* v_q_854_){
_start:
{
lean_object* v___x_855_; lean_object* v___x_856_; 
v___x_855_ = lean_apply_1(v_u_852_, v_q_854_);
v___x_856_ = lean_int_add(v_z0_853_, v___x_855_);
lean_dec(v___x_855_);
return v___x_856_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__14___boxed(lean_object* v_u_857_, lean_object* v_z0_858_, lean_object* v_q_859_){
_start:
{
lean_object* v_res_860_; 
v_res_860_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__14(v_u_857_, v_z0_858_, v_q_859_);
lean_dec(v_z0_858_);
return v_res_860_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__6(lean_object* v_d_861_, lean_object* v_z1_862_, lean_object* v_q_863_){
_start:
{
lean_object* v___x_864_; lean_object* v___x_865_; 
v___x_864_ = lean_apply_1(v_d_861_, v_q_863_);
v___x_865_ = lean_int_sub(v_z1_862_, v___x_864_);
lean_dec(v___x_864_);
return v___x_865_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__6___boxed(lean_object* v_d_866_, lean_object* v_z1_867_, lean_object* v_q_868_){
_start:
{
lean_object* v_res_869_; 
v_res_869_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__6(v_d_866_, v_z1_867_, v_q_868_);
lean_dec(v_z1_867_);
return v_res_869_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(lean_object* v_D_870_, lean_object* v_h_871_, lean_object* v_V_872_, lean_object* v_pv_873_, lean_object* v_y_874_, lean_object* v_m_875_, lean_object* v_u_876_, lean_object* v_d_877_){
_start:
{
lean_object* v_z0_878_; lean_object* v___f_879_; lean_object* v_z1_880_; lean_object* v___f_881_; lean_object* v___x_882_; 
v_z0_878_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_870_, v_h_871_, v_m_875_, v_y_874_);
v___f_879_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__14___boxed), 3, 2);
lean_closure_set(v___f_879_, 0, v_u_876_);
lean_closure_set(v___f_879_, 1, v_z0_878_);
v_z1_880_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_D_870_, v_h_871_, v_m_875_, v_y_874_);
v___f_881_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__6___boxed), 3, 2);
lean_closure_set(v___f_881_, 0, v_d_877_);
lean_closure_set(v___f_881_, 1, v_z1_880_);
v___x_882_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_V_872_, v___f_879_, v___f_881_, v_pv_873_);
return v___x_882_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8___boxed(lean_object* v_D_883_, lean_object* v_h_884_, lean_object* v_V_885_, lean_object* v_pv_886_, lean_object* v_y_887_, lean_object* v_m_888_, lean_object* v_u_889_, lean_object* v_d_890_){
_start:
{
lean_object* v_res_891_; 
v_res_891_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_883_, v_h_884_, v_V_885_, v_pv_886_, v_y_887_, v_m_888_, v_u_889_, v_d_890_);
lean_dec(v_m_888_);
lean_dec(v_y_887_);
lean_dec_ref(v_V_885_);
lean_dec(v_h_884_);
lean_dec_ref(v_D_883_);
return v_res_891_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(lean_object* v_A_892_, lean_object* v_h_893_, lean_object* v_H_894_, lean_object* v_ph_895_, lean_object* v_x_896_, lean_object* v_m_897_, lean_object* v_u_898_, lean_object* v_d_899_){
_start:
{
lean_object* v_z0_900_; lean_object* v___f_901_; lean_object* v_z1_902_; lean_object* v___f_903_; lean_object* v___x_904_; 
v_z0_900_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_892_, v_h_893_, v_m_897_, v_x_896_);
v___f_901_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__14___boxed), 3, 2);
lean_closure_set(v___f_901_, 0, v_u_898_);
lean_closure_set(v___f_901_, 1, v_z0_900_);
v_z1_902_ = lp_SqPack_SqPack_O1_Tangent_Axis_highZ(v_A_892_, v_h_893_, v_m_897_, v_x_896_);
v___f_903_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__6___boxed), 3, 2);
lean_closure_set(v___f_903_, 0, v_d_899_);
lean_closure_set(v___f_903_, 1, v_z1_902_);
v___x_904_ = lp_SqPack_SqPack_O1_Tangent_lineSum(v_H_894_, v___f_901_, v___f_903_, v_ph_895_);
return v___x_904_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12___boxed(lean_object* v_A_905_, lean_object* v_h_906_, lean_object* v_H_907_, lean_object* v_ph_908_, lean_object* v_x_909_, lean_object* v_m_910_, lean_object* v_u_911_, lean_object* v_d_912_){
_start:
{
lean_object* v_res_913_; 
v_res_913_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_905_, v_h_906_, v_H_907_, v_ph_908_, v_x_909_, v_m_910_, v_u_911_, v_d_912_);
lean_dec(v_m_910_);
lean_dec(v_x_909_);
lean_dec_ref(v_H_907_);
lean_dec(v_h_906_);
lean_dec_ref(v_A_905_);
return v_res_913_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8(void){
_start:
{
lean_object* v___x_922_; lean_object* v___x_923_; 
v___x_922_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_923_ = lean_int_neg(v___x_922_);
return v___x_923_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_bound(lean_object* v_b_924_, lean_object* v_t_925_, lean_object* v_A_926_, lean_object* v_D_927_, lean_object* v_x0_928_, lean_object* v_x1_929_, lean_object* v_y0_930_, lean_object* v_y1_931_){
_start:
{
lean_object* v_one_932_; lean_object* v_V_933_; lean_object* v_H_934_; uint8_t v___x_935_; 
v_one_932_ = lean_ctor_get(v_b_924_, 3);
lean_inc(v_one_932_);
v_V_933_ = lean_ctor_get(v_b_924_, 4);
lean_inc_ref(v_V_933_);
v_H_934_ = lean_ctor_get(v_b_924_, 5);
lean_inc_ref(v_H_934_);
v___x_935_ = lp_SqPack_SqPack_O1_Tangent_Turn_ok(v_t_925_);
if (v___x_935_ == 0)
{
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_one_932_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
lean_dec_ref(v_t_925_);
lean_dec_ref(v_b_924_);
return v___x_935_;
}
else
{
lean_object* v_m0_936_; lean_object* v_m1_937_; uint8_t v_kind_938_; lean_object* v_h_939_; lean_object* v___x_940_; lean_object* v___x_941_; lean_object* v___f_942_; lean_object* v___f_943_; lean_object* v___f_944_; lean_object* v___f_945_; lean_object* v___f_946_; lean_object* v___f_947_; lean_object* v___f_948_; lean_object* v___f_949_; lean_object* v___x_950_; lean_object* v___x_951_; lean_object* v___x_952_; lean_object* v___x_953_; lean_object* v___x_954_; lean_object* v___x_955_; lean_object* v___x_956_; lean_object* v___x_957_; lean_object* v___x_958_; lean_object* v_pv_959_; lean_object* v___x_960_; lean_object* v___x_961_; lean_object* v___x_962_; lean_object* v___x_963_; lean_object* v___x_964_; lean_object* v___x_965_; lean_object* v___x_966_; lean_object* v___x_967_; lean_object* v___x_968_; lean_object* v_ph_969_; lean_object* v___x_970_; lean_object* v___x_971_; lean_object* v_need_972_; lean_object* v___x_1011_; lean_object* v___x_1012_; lean_object* v___x_1013_; uint8_t v___x_1014_; 
v_m0_936_ = lean_ctor_get(v_t_925_, 0);
lean_inc(v_m0_936_);
v_m1_937_ = lean_ctor_get(v_t_925_, 1);
lean_inc(v_m1_937_);
v_kind_938_ = lean_ctor_get_uint8(v_A_926_, sizeof(void*)*1);
v_h_939_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_924_);
lean_dec_ref(v_b_924_);
lean_inc_ref_n(v_V_933_, 2);
v___x_940_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_A_926_, v_V_933_, v_h_939_, v_x0_928_, v_x1_929_);
lean_inc_ref_n(v_H_934_, 2);
v___x_941_ = lp_SqPack_SqPack_O1_Tangent_Axis_span(v_D_927_, v_H_934_, v_h_939_, v_y0_930_, v_y1_931_);
v___f_942_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__0));
v___f_943_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__1));
v___f_944_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__2));
v___f_945_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__3));
v___f_946_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__4));
v___f_947_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__5));
v___f_948_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__6));
v___f_949_ = ((lean_object*)(lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__7));
v___x_950_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_927_, v_h_939_, v_m0_936_, v_y0_930_);
v___x_951_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_927_, v_h_939_, v_m0_936_, v_y1_931_);
v___x_952_ = lean_int_add(v___x_950_, v___x_951_);
lean_dec(v___x_951_);
lean_dec(v___x_950_);
v___x_953_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_927_, v_h_939_, v_m1_937_, v_y0_930_);
v___x_954_ = lean_int_add(v___x_952_, v___x_953_);
lean_dec(v___x_953_);
lean_dec(v___x_952_);
v___x_955_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_D_927_, v_h_939_, v_m1_937_, v_y1_931_);
v___x_956_ = lean_int_add(v___x_954_, v___x_955_);
lean_dec(v___x_955_);
lean_dec(v___x_954_);
v___x_957_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
lean_inc(v_x1_929_);
lean_inc(v_x0_928_);
lean_inc_ref(v_A_926_);
lean_inc_ref(v_t_925_);
lean_inc_n(v_h_939_, 2);
v___x_958_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_pickOf___boxed), 9, 8);
lean_closure_set(v___x_958_, 0, v_V_933_);
lean_closure_set(v___x_958_, 1, v_h_939_);
lean_closure_set(v___x_958_, 2, v_t_925_);
lean_closure_set(v___x_958_, 3, v_A_926_);
lean_closure_set(v___x_958_, 4, v_x0_928_);
lean_closure_set(v___x_958_, 5, v_x1_929_);
lean_closure_set(v___x_958_, 6, v___x_956_);
lean_closure_set(v___x_958_, 7, v___x_957_);
v_pv_959_ = lp_SqPack_SqPack_O1_Tangent_picksOf(v___x_940_, v___x_958_);
v___x_960_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_926_, v_h_939_, v_m0_936_, v_x0_928_);
v___x_961_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_926_, v_h_939_, v_m0_936_, v_x1_929_);
v___x_962_ = lean_int_add(v___x_960_, v___x_961_);
lean_dec(v___x_961_);
lean_dec(v___x_960_);
v___x_963_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_926_, v_h_939_, v_m1_937_, v_x0_928_);
v___x_964_ = lean_int_add(v___x_962_, v___x_963_);
lean_dec(v___x_963_);
lean_dec(v___x_962_);
v___x_965_ = lp_SqPack_SqPack_O1_Tangent_Axis_lowZ(v_A_926_, v_h_939_, v_m1_937_, v_x1_929_);
v___x_966_ = lean_int_add(v___x_964_, v___x_965_);
lean_dec(v___x_965_);
lean_dec(v___x_964_);
v___x_967_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8, &lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once, _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8);
lean_inc(v_y1_931_);
lean_inc(v_y0_930_);
lean_inc_ref(v_D_927_);
v___x_968_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_pickOf___boxed), 9, 8);
lean_closure_set(v___x_968_, 0, v_H_934_);
lean_closure_set(v___x_968_, 1, v_h_939_);
lean_closure_set(v___x_968_, 2, v_t_925_);
lean_closure_set(v___x_968_, 3, v_D_927_);
lean_closure_set(v___x_968_, 4, v_y0_930_);
lean_closure_set(v___x_968_, 5, v_y1_931_);
lean_closure_set(v___x_968_, 6, v___x_966_);
lean_closure_set(v___x_968_, 7, v___x_967_);
v_ph_969_ = lp_SqPack_SqPack_O1_Tangent_picksOf(v___x_941_, v___x_968_);
v___x_970_ = lean_nat_to_int(v_one_932_);
v___x_971_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__2);
v_need_972_ = lean_int_mul(v___x_970_, v___x_971_);
lean_dec(v___x_970_);
v___x_1011_ = lean_box(v_kind_938_);
v___x_1012_ = lean_obj_tag_nat(v___x_1011_);
lean_dec(v___x_1011_);
v___x_1013_ = lean_unsigned_to_nat(0u);
v___x_1014_ = lean_nat_dec_eq(v___x_1012_, v___x_1013_);
if (v___x_1014_ == 0)
{
uint8_t v_kind_1015_; lean_object* v___x_1016_; lean_object* v___x_1017_; uint8_t v___x_1018_; 
v_kind_1015_ = lean_ctor_get_uint8(v_D_927_, sizeof(void*)*1);
v___x_1016_ = lean_box(v_kind_1015_);
v___x_1017_ = lean_obj_tag_nat(v___x_1016_);
lean_dec(v___x_1016_);
v___x_1018_ = lean_nat_dec_eq(v___x_1017_, v___x_1013_);
if (v___x_1018_ == 0)
{
goto v___jp_973_;
}
else
{
goto v___jp_1008_;
}
}
else
{
goto v___jp_1008_;
}
v___jp_973_:
{
uint8_t v___x_974_; 
lean_inc(v_pv_959_);
v___x_974_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_V_933_, v_A_926_, v_h_939_, v_pv_959_);
if (v___x_974_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec(v_m0_936_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_974_;
}
else
{
uint8_t v___x_975_; 
lean_inc(v_ph_969_);
v___x_975_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_picksOk_spec__0(v_H_934_, v_D_927_, v_h_939_, v_ph_969_);
if (v___x_975_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec(v_m0_936_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_975_;
}
else
{
lean_object* v___x_976_; lean_object* v___x_977_; lean_object* v___x_978_; uint8_t v___x_979_; 
lean_inc(v_pv_959_);
v___x_976_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_927_, v_h_939_, v_V_933_, v_pv_959_, v_y0_930_, v_m0_936_, v___f_942_, v___f_943_);
lean_inc(v_ph_969_);
v___x_977_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_926_, v_h_939_, v_H_934_, v_ph_969_, v_x0_928_, v_m0_936_, v___f_942_, v___f_943_);
v___x_978_ = lean_int_add(v___x_976_, v___x_977_);
lean_dec(v___x_977_);
lean_dec(v___x_976_);
v___x_979_ = lean_int_dec_le(v_need_972_, v___x_978_);
lean_dec(v___x_978_);
if (v___x_979_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec(v_m0_936_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_979_;
}
else
{
lean_object* v___x_980_; lean_object* v___x_981_; lean_object* v___x_982_; uint8_t v___x_983_; 
lean_inc(v_pv_959_);
v___x_980_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_927_, v_h_939_, v_V_933_, v_pv_959_, v_y1_931_, v_m0_936_, v___f_942_, v___f_943_);
lean_inc(v_ph_969_);
v___x_981_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_926_, v_h_939_, v_H_934_, v_ph_969_, v_x0_928_, v_m0_936_, v___f_944_, v___f_945_);
v___x_982_ = lean_int_add(v___x_980_, v___x_981_);
lean_dec(v___x_981_);
lean_dec(v___x_980_);
v___x_983_ = lean_int_dec_le(v_need_972_, v___x_982_);
lean_dec(v___x_982_);
if (v___x_983_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec(v_m0_936_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_983_;
}
else
{
lean_object* v___x_984_; lean_object* v___x_985_; lean_object* v___x_986_; uint8_t v___x_987_; 
lean_inc(v_pv_959_);
v___x_984_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_927_, v_h_939_, v_V_933_, v_pv_959_, v_y0_930_, v_m0_936_, v___f_944_, v___f_945_);
lean_inc(v_ph_969_);
v___x_985_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_926_, v_h_939_, v_H_934_, v_ph_969_, v_x1_929_, v_m0_936_, v___f_942_, v___f_943_);
v___x_986_ = lean_int_add(v___x_984_, v___x_985_);
lean_dec(v___x_985_);
lean_dec(v___x_984_);
v___x_987_ = lean_int_dec_le(v_need_972_, v___x_986_);
lean_dec(v___x_986_);
if (v___x_987_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec(v_m0_936_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_987_;
}
else
{
lean_object* v___x_988_; lean_object* v___x_989_; lean_object* v___x_990_; uint8_t v___x_991_; 
lean_inc(v_pv_959_);
v___x_988_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_927_, v_h_939_, v_V_933_, v_pv_959_, v_y1_931_, v_m0_936_, v___f_944_, v___f_945_);
lean_inc(v_ph_969_);
v___x_989_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_926_, v_h_939_, v_H_934_, v_ph_969_, v_x1_929_, v_m0_936_, v___f_944_, v___f_945_);
lean_dec(v_m0_936_);
v___x_990_ = lean_int_add(v___x_988_, v___x_989_);
lean_dec(v___x_989_);
lean_dec(v___x_988_);
v___x_991_ = lean_int_dec_le(v_need_972_, v___x_990_);
lean_dec(v___x_990_);
if (v___x_991_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_991_;
}
else
{
lean_object* v___x_992_; lean_object* v___x_993_; lean_object* v___x_994_; uint8_t v___x_995_; 
lean_inc(v_pv_959_);
v___x_992_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_927_, v_h_939_, v_V_933_, v_pv_959_, v_y0_930_, v_m1_937_, v___f_946_, v___f_947_);
lean_inc(v_ph_969_);
v___x_993_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_926_, v_h_939_, v_H_934_, v_ph_969_, v_x0_928_, v_m1_937_, v___f_946_, v___f_947_);
v___x_994_ = lean_int_add(v___x_992_, v___x_993_);
lean_dec(v___x_993_);
lean_dec(v___x_992_);
v___x_995_ = lean_int_dec_le(v_need_972_, v___x_994_);
lean_dec(v___x_994_);
if (v___x_995_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_995_;
}
else
{
lean_object* v___x_996_; lean_object* v___x_997_; lean_object* v___x_998_; uint8_t v___x_999_; 
lean_inc(v_pv_959_);
v___x_996_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_927_, v_h_939_, v_V_933_, v_pv_959_, v_y1_931_, v_m1_937_, v___f_946_, v___f_947_);
lean_inc(v_ph_969_);
v___x_997_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_926_, v_h_939_, v_H_934_, v_ph_969_, v_x0_928_, v_m1_937_, v___f_948_, v___f_949_);
lean_dec(v_x0_928_);
v___x_998_ = lean_int_add(v___x_996_, v___x_997_);
lean_dec(v___x_997_);
lean_dec(v___x_996_);
v___x_999_ = lean_int_dec_le(v_need_972_, v___x_998_);
lean_dec(v___x_998_);
if (v___x_999_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_999_;
}
else
{
lean_object* v___x_1000_; lean_object* v___x_1001_; lean_object* v___x_1002_; uint8_t v___x_1003_; 
lean_inc(v_pv_959_);
v___x_1000_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_927_, v_h_939_, v_V_933_, v_pv_959_, v_y0_930_, v_m1_937_, v___f_948_, v___f_949_);
lean_dec(v_y0_930_);
lean_inc(v_ph_969_);
v___x_1001_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_926_, v_h_939_, v_H_934_, v_ph_969_, v_x1_929_, v_m1_937_, v___f_946_, v___f_947_);
v___x_1002_ = lean_int_add(v___x_1000_, v___x_1001_);
lean_dec(v___x_1001_);
lean_dec(v___x_1000_);
v___x_1003_ = lean_int_dec_le(v_need_972_, v___x_1002_);
lean_dec(v___x_1002_);
if (v___x_1003_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_x1_929_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_1003_;
}
else
{
lean_object* v___x_1004_; lean_object* v___x_1005_; lean_object* v___x_1006_; uint8_t v___x_1007_; 
v___x_1004_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__8(v_D_927_, v_h_939_, v_V_933_, v_pv_959_, v_y1_931_, v_m1_937_, v___f_948_, v___f_949_);
lean_dec(v_y1_931_);
lean_dec_ref(v_V_933_);
lean_dec_ref(v_D_927_);
v___x_1005_ = lp_SqPack_SqPack_O1_Tangent_Board_bound___lam__12(v_A_926_, v_h_939_, v_H_934_, v_ph_969_, v_x1_929_, v_m1_937_, v___f_948_, v___f_949_);
lean_dec(v_m1_937_);
lean_dec(v_x1_929_);
lean_dec_ref(v_H_934_);
lean_dec(v_h_939_);
lean_dec_ref(v_A_926_);
v___x_1006_ = lean_int_add(v___x_1004_, v___x_1005_);
lean_dec(v___x_1005_);
lean_dec(v___x_1004_);
v___x_1007_ = lean_int_dec_le(v_need_972_, v___x_1006_);
lean_dec(v___x_1006_);
lean_dec(v_need_972_);
return v___x_1007_;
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
v___jp_1008_:
{
lean_object* v___x_1009_; uint8_t v___x_1010_; 
v___x_1009_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_1010_ = lean_int_dec_lt(v___x_1009_, v_m0_936_);
if (v___x_1010_ == 0)
{
lean_dec(v_need_972_);
lean_dec(v_ph_969_);
lean_dec(v_pv_959_);
lean_dec(v_h_939_);
lean_dec(v_m1_937_);
lean_dec(v_m0_936_);
lean_dec_ref(v_H_934_);
lean_dec_ref(v_V_933_);
lean_dec(v_y1_931_);
lean_dec(v_y0_930_);
lean_dec(v_x1_929_);
lean_dec(v_x0_928_);
lean_dec_ref(v_D_927_);
lean_dec_ref(v_A_926_);
return v___x_1010_;
}
else
{
goto v___jp_973_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_bound___boxed(lean_object* v_b_1019_, lean_object* v_t_1020_, lean_object* v_A_1021_, lean_object* v_D_1022_, lean_object* v_x0_1023_, lean_object* v_x1_1024_, lean_object* v_y0_1025_, lean_object* v_y1_1026_){
_start:
{
uint8_t v_res_1027_; lean_object* v_r_1028_; 
v_res_1027_ = lp_SqPack_SqPack_O1_Tangent_Board_bound(v_b_1019_, v_t_1020_, v_A_1021_, v_D_1022_, v_x0_1023_, v_x1_1024_, v_y0_1025_, v_y1_1026_);
v_r_1028_ = lean_box(v_res_1027_);
return v_r_1028_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_rootStep(lean_object* v_x_1029_, lean_object* v_x_1030_, lean_object* v_x_1031_){
_start:
{
lean_object* v_zero_1032_; uint8_t v_isZero_1033_; 
v_zero_1032_ = lean_unsigned_to_nat(0u);
v_isZero_1033_ = lean_nat_dec_eq(v_x_1029_, v_zero_1032_);
if (v_isZero_1033_ == 1)
{
lean_dec(v_x_1029_);
return v_x_1031_;
}
else
{
lean_object* v___x_1034_; lean_object* v___x_1035_; lean_object* v___x_1036_; lean_object* v_next_1037_; uint8_t v___x_1038_; 
v___x_1034_ = lean_nat_div(v_x_1030_, v_x_1031_);
v___x_1035_ = lean_nat_add(v_x_1031_, v___x_1034_);
lean_dec(v___x_1034_);
v___x_1036_ = lean_unsigned_to_nat(1u);
v_next_1037_ = lean_nat_shiftr(v___x_1035_, v___x_1036_);
lean_dec(v___x_1035_);
v___x_1038_ = lean_nat_dec_lt(v_next_1037_, v_x_1031_);
if (v___x_1038_ == 0)
{
lean_dec(v_next_1037_);
lean_dec(v_x_1029_);
return v_x_1031_;
}
else
{
lean_object* v_n_1039_; 
lean_dec(v_x_1031_);
v_n_1039_ = lean_nat_sub(v_x_1029_, v___x_1036_);
lean_dec(v_x_1029_);
v_x_1029_ = v_n_1039_;
v_x_1031_ = v_next_1037_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_rootStep___boxed(lean_object* v_x_1041_, lean_object* v_x_1042_, lean_object* v_x_1043_){
_start:
{
lean_object* v_res_1044_; 
v_res_1044_ = lp_SqPack_SqPack_O1_Tangent_rootStep(v_x_1041_, v_x_1042_, v_x_1043_);
lean_dec(v_x_1042_);
return v_res_1044_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_root(lean_object* v_n_1045_){
_start:
{
lean_object* v___x_1046_; lean_object* v___x_1047_; lean_object* v___x_1048_; lean_object* v___x_1049_; lean_object* v___x_1050_; lean_object* v___x_1051_; lean_object* v___x_1052_; lean_object* v___x_1053_; 
v___x_1046_ = lean_unsigned_to_nat(100u);
v___x_1047_ = lean_unsigned_to_nat(2u);
v___x_1048_ = lean_nat_log2(v_n_1045_);
v___x_1049_ = lean_unsigned_to_nat(1u);
v___x_1050_ = lean_nat_shiftr(v___x_1048_, v___x_1049_);
lean_dec(v___x_1048_);
v___x_1051_ = lean_nat_add(v___x_1050_, v___x_1049_);
lean_dec(v___x_1050_);
v___x_1052_ = lean_nat_pow(v___x_1047_, v___x_1051_);
lean_dec(v___x_1051_);
v___x_1053_ = lp_SqPack_SqPack_O1_Tangent_rootStep(v___x_1046_, v_n_1045_, v___x_1052_);
return v___x_1053_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_root___boxed(lean_object* v_n_1054_){
_start:
{
lean_object* v_res_1055_; 
v_res_1055_ = lp_SqPack_SqPack_O1_Tangent_root(v_n_1054_);
lean_dec(v_n_1054_);
return v_res_1055_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_turnOf(lean_object* v_m0_1056_, lean_object* v_m1_1057_){
_start:
{
lean_object* v___x_1058_; lean_object* v_s_1059_; lean_object* v___x_1060_; lean_object* v___x_1061_; lean_object* v___x_1062_; lean_object* v___x_1063_; lean_object* v___x_1064_; lean_object* v_k_1065_; lean_object* v___x_1066_; lean_object* v___x_1067_; lean_object* v___x_1068_; lean_object* v___x_1069_; lean_object* v___x_1070_; lean_object* v_k1_1071_; lean_object* v___x_1072_; lean_object* v___x_1073_; lean_object* v___x_1074_; lean_object* v___x_1075_; lean_object* v___x_1076_; lean_object* v___x_1077_; lean_object* v___x_1078_; lean_object* v___x_1079_; lean_object* v___x_1080_; lean_object* v___x_1081_; lean_object* v___x_1082_; lean_object* v___x_1083_; 
v___x_1058_ = lean_int_add(v_m0_1056_, v_m1_1057_);
v_s_1059_ = l_Int_toNat(v___x_1058_);
lean_dec(v___x_1058_);
v___x_1060_ = lean_cstr_to_nat("288230376151711744");
v___x_1061_ = lean_nat_mul(v_s_1059_, v_s_1059_);
v___x_1062_ = lean_nat_add(v___x_1060_, v___x_1061_);
lean_dec(v___x_1061_);
v___x_1063_ = lp_SqPack_SqPack_O1_Tangent_root(v___x_1062_);
lean_dec(v___x_1062_);
v___x_1064_ = lean_unsigned_to_nat(1u);
v_k_1065_ = lean_nat_add(v___x_1063_, v___x_1064_);
lean_dec(v___x_1063_);
v___x_1066_ = lean_cstr_to_nat("72057594037927936");
v___x_1067_ = l_Int_toNat(v_m1_1057_);
v___x_1068_ = lean_nat_mul(v___x_1067_, v___x_1067_);
lean_dec(v___x_1067_);
v___x_1069_ = lean_nat_add(v___x_1066_, v___x_1068_);
lean_dec(v___x_1068_);
v___x_1070_ = lp_SqPack_SqPack_O1_Tangent_root(v___x_1069_);
lean_dec(v___x_1069_);
v_k1_1071_ = lean_nat_add(v___x_1070_, v___x_1064_);
lean_dec(v___x_1070_);
v___x_1072_ = lean_cstr_to_nat("576460752303423488");
v___x_1073_ = lean_nat_div(v___x_1072_, v_k_1065_);
v___x_1074_ = lean_nat_to_int(v___x_1073_);
v___x_1075_ = lean_unsigned_to_nat(1073741824u);
v___x_1076_ = lean_nat_mul(v_s_1059_, v___x_1075_);
lean_dec(v_s_1059_);
v___x_1077_ = lean_nat_div(v___x_1076_, v_k_1065_);
lean_dec(v_k_1065_);
lean_dec(v___x_1076_);
v___x_1078_ = lean_nat_to_int(v___x_1077_);
v___x_1079_ = lean_unsigned_to_nat(268435456u);
v___x_1080_ = lean_nat_add(v_k1_1071_, v___x_1079_);
lean_dec(v_k1_1071_);
v___x_1081_ = lean_nat_div(v___x_1060_, v___x_1080_);
lean_dec(v___x_1080_);
v___x_1082_ = lean_nat_to_int(v___x_1081_);
v___x_1083_ = lean_alloc_ctor(0, 5, 0);
lean_ctor_set(v___x_1083_, 0, v_m0_1056_);
lean_ctor_set(v___x_1083_, 1, v_m1_1057_);
lean_ctor_set(v___x_1083_, 2, v___x_1074_);
lean_ctor_set(v___x_1083_, 3, v___x_1078_);
lean_ctor_set(v___x_1083_, 4, v___x_1082_);
return v___x_1083_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0(void){
_start:
{
lean_object* v___x_1084_; lean_object* v___x_1085_; 
v___x_1084_ = lean_cstr_to_nat("72057594037927936");
v___x_1085_ = lean_nat_to_int(v___x_1084_);
return v___x_1085_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_wallZ(lean_object* v_h_1086_, lean_object* v_m_1087_){
_start:
{
lean_object* v___x_1088_; lean_object* v___x_1089_; lean_object* v___x_1090_; lean_object* v___x_1091_; lean_object* v_q_1092_; lean_object* v___x_1093_; lean_object* v___x_1094_; lean_object* v___x_1095_; lean_object* v___x_1096_; lean_object* v___x_1097_; lean_object* v___x_1098_; lean_object* v___x_1099_; lean_object* v___x_1100_; lean_object* v_f_1101_; lean_object* v___x_1102_; uint8_t v___x_1103_; 
v___x_1088_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2);
v___x_1089_ = lean_int_mul(v_h_1086_, v___x_1088_);
v___x_1090_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1091_ = lean_int_add(v___x_1090_, v_m_1087_);
v_q_1092_ = lean_int_mul(v___x_1089_, v___x_1091_);
lean_dec(v___x_1091_);
lean_dec(v___x_1089_);
v___x_1093_ = lean_cstr_to_nat("72057594037927936");
v___x_1094_ = l_Int_toNat(v_m_1087_);
v___x_1095_ = lean_nat_mul(v___x_1094_, v___x_1094_);
lean_dec(v___x_1094_);
v___x_1096_ = lean_nat_add(v___x_1093_, v___x_1095_);
lean_dec(v___x_1095_);
v___x_1097_ = lp_SqPack_SqPack_O1_Tangent_root(v___x_1096_);
lean_dec(v___x_1096_);
v___x_1098_ = lean_unsigned_to_nat(1u);
v___x_1099_ = lean_nat_add(v___x_1097_, v___x_1098_);
lean_dec(v___x_1097_);
v___x_1100_ = lean_nat_to_int(v___x_1099_);
v_f_1101_ = lean_int_ediv(v_q_1092_, v___x_1100_);
lean_dec(v___x_1100_);
v___x_1102_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_1103_ = lean_int_dec_le(v___x_1102_, v_f_1101_);
if (v___x_1103_ == 0)
{
lean_dec(v_f_1101_);
lean_dec(v_q_1092_);
return v___x_1102_;
}
else
{
lean_object* v___x_1104_; lean_object* v___x_1105_; lean_object* v___x_1106_; lean_object* v___x_1107_; lean_object* v___x_1108_; lean_object* v___x_1109_; uint8_t v___x_1110_; 
v___x_1104_ = lean_int_mul(v_f_1101_, v_f_1101_);
v___x_1105_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0);
v___x_1106_ = lean_int_mul(v_m_1087_, v_m_1087_);
v___x_1107_ = lean_int_add(v___x_1105_, v___x_1106_);
lean_dec(v___x_1106_);
v___x_1108_ = lean_int_mul(v___x_1104_, v___x_1107_);
lean_dec(v___x_1107_);
lean_dec(v___x_1104_);
v___x_1109_ = lean_int_mul(v_q_1092_, v_q_1092_);
lean_dec(v_q_1092_);
v___x_1110_ = lean_int_dec_le(v___x_1108_, v___x_1109_);
lean_dec(v___x_1109_);
lean_dec(v___x_1108_);
if (v___x_1110_ == 0)
{
lean_dec(v_f_1101_);
return v___x_1102_;
}
else
{
return v_f_1101_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_wallZ___boxed(lean_object* v_h_1111_, lean_object* v_m_1112_){
_start:
{
lean_object* v_res_1113_; 
v_res_1113_ = lp_SqPack_SqPack_O1_Tangent_wallZ(v_h_1111_, v_m_1112_);
lean_dec(v_m_1112_);
lean_dec(v_h_1111_);
return v_res_1113_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_gapZ___closed__0(void){
_start:
{
lean_object* v___x_1114_; lean_object* v___x_1115_; 
v___x_1114_ = lean_cstr_to_nat("144115188075855872");
v___x_1115_ = lean_nat_to_int(v___x_1114_);
return v___x_1115_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_gapZ(lean_object* v_h_1116_, lean_object* v_m_1117_){
_start:
{
lean_object* v___x_1118_; lean_object* v___x_1119_; lean_object* v___x_1120_; lean_object* v___x_1121_; lean_object* v___x_1122_; lean_object* v___x_1123_; lean_object* v___x_1124_; lean_object* v___x_1125_; lean_object* v___x_1126_; lean_object* v___x_1127_; 
v___x_1118_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2);
v___x_1119_ = lean_int_mul(v_h_1116_, v___x_1118_);
v___x_1120_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_gapZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_gapZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_gapZ___closed__0);
v___x_1121_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1122_ = lean_int_mul(v___x_1121_, v_m_1117_);
v___x_1123_ = lean_int_sub(v___x_1120_, v___x_1122_);
lean_dec(v___x_1122_);
v___x_1124_ = lean_int_mul(v_m_1117_, v_m_1117_);
v___x_1125_ = lean_int_sub(v___x_1123_, v___x_1124_);
lean_dec(v___x_1124_);
lean_dec(v___x_1123_);
v___x_1126_ = lean_int_mul(v___x_1119_, v___x_1125_);
lean_dec(v___x_1125_);
lean_dec(v___x_1119_);
v___x_1127_ = lean_int_ediv(v___x_1126_, v___x_1120_);
lean_dec(v___x_1126_);
return v___x_1127_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_gapZ___boxed(lean_object* v_h_1128_, lean_object* v_m_1129_){
_start:
{
lean_object* v_res_1130_; 
v_res_1130_ = lp_SqPack_SqPack_O1_Tangent_gapZ(v_h_1128_, v_m_1129_);
lean_dec(v_m_1129_);
lean_dec(v_h_1128_);
return v_res_1130_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_cut(lean_object* v_A_1131_, lean_object* v_h_1132_, lean_object* v_edge_1133_, lean_object* v_size_1134_, lean_object* v_m0_1135_, lean_object* v_m1_1136_, lean_object* v_v_1137_){
_start:
{
uint8_t v_kind_1138_; lean_object* v_base_1139_; lean_object* v___y_1141_; 
v_kind_1138_ = lean_ctor_get_uint8(v_A_1131_, sizeof(void*)*1);
v_base_1139_ = lean_ctor_get(v_A_1131_, 0);
switch(v_kind_1138_)
{
case 0:
{
lean_object* v_fst_1170_; lean_object* v_snd_1171_; lean_object* v___x_1173_; uint8_t v_isShared_1174_; uint8_t v_isSharedCheck_1189_; 
v_fst_1170_ = lean_ctor_get(v_v_1137_, 0);
v_snd_1171_ = lean_ctor_get(v_v_1137_, 1);
v_isSharedCheck_1189_ = !lean_is_exclusive(v_v_1137_);
if (v_isSharedCheck_1189_ == 0)
{
v___x_1173_ = v_v_1137_;
v_isShared_1174_ = v_isSharedCheck_1189_;
goto v_resetjp_1172_;
}
else
{
lean_inc(v_snd_1171_);
lean_inc(v_fst_1170_);
lean_dec(v_v_1137_);
v___x_1173_ = lean_box(0);
v_isShared_1174_ = v_isSharedCheck_1189_;
goto v_resetjp_1172_;
}
v_resetjp_1172_:
{
lean_object* v_f_1175_; lean_object* v___y_1177_; uint8_t v___x_1188_; 
v_f_1175_ = lp_SqPack_SqPack_O1_Tangent_wallZ(v_h_1132_, v_m0_1135_);
v___x_1188_ = lean_int_dec_le(v_fst_1170_, v_f_1175_);
if (v___x_1188_ == 0)
{
v___y_1177_ = v_fst_1170_;
goto v___jp_1176_;
}
else
{
lean_dec(v_fst_1170_);
lean_inc(v_f_1175_);
v___y_1177_ = v_f_1175_;
goto v___jp_1176_;
}
v___jp_1176_:
{
lean_object* v___x_1178_; lean_object* v___x_1179_; lean_object* v___x_1180_; uint8_t v___x_1181_; 
v___x_1178_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2);
v___x_1179_ = lean_int_mul(v_size_1134_, v___x_1178_);
v___x_1180_ = lean_int_sub(v___x_1179_, v_f_1175_);
lean_dec(v_f_1175_);
lean_dec(v___x_1179_);
v___x_1181_ = lean_int_dec_le(v_snd_1171_, v___x_1180_);
if (v___x_1181_ == 0)
{
lean_object* v___x_1183_; 
lean_dec(v_snd_1171_);
if (v_isShared_1174_ == 0)
{
lean_ctor_set(v___x_1173_, 1, v___x_1180_);
lean_ctor_set(v___x_1173_, 0, v___y_1177_);
v___x_1183_ = v___x_1173_;
goto v_reusejp_1182_;
}
else
{
lean_object* v_reuseFailAlloc_1184_; 
v_reuseFailAlloc_1184_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1184_, 0, v___y_1177_);
lean_ctor_set(v_reuseFailAlloc_1184_, 1, v___x_1180_);
v___x_1183_ = v_reuseFailAlloc_1184_;
goto v_reusejp_1182_;
}
v_reusejp_1182_:
{
return v___x_1183_;
}
}
else
{
lean_object* v___x_1186_; 
lean_dec(v___x_1180_);
if (v_isShared_1174_ == 0)
{
lean_ctor_set(v___x_1173_, 0, v___y_1177_);
v___x_1186_ = v___x_1173_;
goto v_reusejp_1185_;
}
else
{
lean_object* v_reuseFailAlloc_1187_; 
v_reuseFailAlloc_1187_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1187_, 0, v___y_1177_);
lean_ctor_set(v_reuseFailAlloc_1187_, 1, v_snd_1171_);
v___x_1186_ = v_reuseFailAlloc_1187_;
goto v_reusejp_1185_;
}
v_reusejp_1185_:
{
return v___x_1186_;
}
}
}
}
}
case 1:
{
lean_object* v___x_1190_; uint8_t v___x_1191_; 
v___x_1190_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_1191_ = lean_int_dec_eq(v_base_1139_, v___x_1190_);
if (v___x_1191_ == 0)
{
lean_object* v_fst_1192_; 
v_fst_1192_ = lean_ctor_get(v_v_1137_, 0);
lean_inc(v_fst_1192_);
v___y_1141_ = v_fst_1192_;
goto v___jp_1140_;
}
else
{
lean_object* v_fst_1193_; lean_object* v___x_1194_; uint8_t v___x_1195_; 
v_fst_1193_ = lean_ctor_get(v_v_1137_, 0);
v___x_1194_ = lp_SqPack_SqPack_O1_Tangent_gapZ(v_h_1132_, v_m1_1136_);
v___x_1195_ = lean_int_dec_le(v_fst_1193_, v___x_1194_);
if (v___x_1195_ == 0)
{
lean_dec(v___x_1194_);
lean_inc(v_fst_1193_);
v___y_1141_ = v_fst_1193_;
goto v___jp_1140_;
}
else
{
v___y_1141_ = v___x_1194_;
goto v___jp_1140_;
}
}
}
default: 
{
lean_object* v_fst_1196_; lean_object* v_snd_1197_; lean_object* v___x_1199_; uint8_t v_isShared_1200_; uint8_t v_isSharedCheck_1216_; 
v_fst_1196_ = lean_ctor_get(v_v_1137_, 0);
v_snd_1197_ = lean_ctor_get(v_v_1137_, 1);
v_isSharedCheck_1216_ = !lean_is_exclusive(v_v_1137_);
if (v_isSharedCheck_1216_ == 0)
{
v___x_1199_ = v_v_1137_;
v_isShared_1200_ = v_isSharedCheck_1216_;
goto v_resetjp_1198_;
}
else
{
lean_inc(v_snd_1197_);
lean_inc(v_fst_1196_);
lean_dec(v_v_1137_);
v___x_1199_ = lean_box(0);
v_isShared_1200_ = v_isSharedCheck_1216_;
goto v_resetjp_1198_;
}
v_resetjp_1198_:
{
lean_object* v___x_1201_; lean_object* v___x_1202_; lean_object* v_f_1203_; lean_object* v___y_1205_; uint8_t v___x_1215_; 
v___x_1201_ = lean_int_mul(v_edge_1133_, v_m0_1135_);
v___x_1202_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v_f_1203_ = lean_int_ediv(v___x_1201_, v___x_1202_);
lean_dec(v___x_1201_);
v___x_1215_ = lean_int_dec_le(v_fst_1196_, v_f_1203_);
if (v___x_1215_ == 0)
{
v___y_1205_ = v_fst_1196_;
goto v___jp_1204_;
}
else
{
lean_dec(v_fst_1196_);
lean_inc(v_f_1203_);
v___y_1205_ = v_f_1203_;
goto v___jp_1204_;
}
v___jp_1204_:
{
lean_object* v___x_1206_; lean_object* v___x_1207_; uint8_t v___x_1208_; 
v___x_1206_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2);
v___x_1207_ = lean_int_sub(v___x_1206_, v_f_1203_);
lean_dec(v_f_1203_);
v___x_1208_ = lean_int_dec_le(v_snd_1197_, v___x_1207_);
if (v___x_1208_ == 0)
{
lean_object* v___x_1210_; 
lean_dec(v_snd_1197_);
if (v_isShared_1200_ == 0)
{
lean_ctor_set(v___x_1199_, 1, v___x_1207_);
lean_ctor_set(v___x_1199_, 0, v___y_1205_);
v___x_1210_ = v___x_1199_;
goto v_reusejp_1209_;
}
else
{
lean_object* v_reuseFailAlloc_1211_; 
v_reuseFailAlloc_1211_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1211_, 0, v___y_1205_);
lean_ctor_set(v_reuseFailAlloc_1211_, 1, v___x_1207_);
v___x_1210_ = v_reuseFailAlloc_1211_;
goto v_reusejp_1209_;
}
v_reusejp_1209_:
{
return v___x_1210_;
}
}
else
{
lean_object* v___x_1213_; 
lean_dec(v___x_1207_);
if (v_isShared_1200_ == 0)
{
lean_ctor_set(v___x_1199_, 0, v___y_1205_);
v___x_1213_ = v___x_1199_;
goto v_reusejp_1212_;
}
else
{
lean_object* v_reuseFailAlloc_1214_; 
v_reuseFailAlloc_1214_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1214_, 0, v___y_1205_);
lean_ctor_set(v_reuseFailAlloc_1214_, 1, v_snd_1197_);
v___x_1213_ = v_reuseFailAlloc_1214_;
goto v_reusejp_1212_;
}
v_reusejp_1212_:
{
return v___x_1213_;
}
}
}
}
}
}
v___jp_1140_:
{
lean_object* v___x_1142_; lean_object* v___x_1143_; lean_object* v___x_1144_; uint8_t v___x_1145_; 
v___x_1142_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_1143_ = lean_int_mul(v___x_1142_, v_h_1132_);
v___x_1144_ = lean_int_sub(v_size_1134_, v___x_1143_);
lean_dec(v___x_1143_);
v___x_1145_ = lean_int_dec_eq(v_base_1139_, v___x_1144_);
lean_dec(v___x_1144_);
if (v___x_1145_ == 0)
{
lean_object* v_snd_1146_; lean_object* v___x_1148_; uint8_t v_isShared_1149_; uint8_t v_isSharedCheck_1153_; 
v_snd_1146_ = lean_ctor_get(v_v_1137_, 1);
v_isSharedCheck_1153_ = !lean_is_exclusive(v_v_1137_);
if (v_isSharedCheck_1153_ == 0)
{
lean_object* v_unused_1154_; 
v_unused_1154_ = lean_ctor_get(v_v_1137_, 0);
lean_dec(v_unused_1154_);
v___x_1148_ = v_v_1137_;
v_isShared_1149_ = v_isSharedCheck_1153_;
goto v_resetjp_1147_;
}
else
{
lean_inc(v_snd_1146_);
lean_dec(v_v_1137_);
v___x_1148_ = lean_box(0);
v_isShared_1149_ = v_isSharedCheck_1153_;
goto v_resetjp_1147_;
}
v_resetjp_1147_:
{
lean_object* v___x_1151_; 
if (v_isShared_1149_ == 0)
{
lean_ctor_set(v___x_1148_, 0, v___y_1141_);
v___x_1151_ = v___x_1148_;
goto v_reusejp_1150_;
}
else
{
lean_object* v_reuseFailAlloc_1152_; 
v_reuseFailAlloc_1152_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1152_, 0, v___y_1141_);
lean_ctor_set(v_reuseFailAlloc_1152_, 1, v_snd_1146_);
v___x_1151_ = v_reuseFailAlloc_1152_;
goto v_reusejp_1150_;
}
v_reusejp_1150_:
{
return v___x_1151_;
}
}
}
else
{
lean_object* v_snd_1155_; lean_object* v___x_1157_; uint8_t v_isShared_1158_; uint8_t v_isSharedCheck_1168_; 
v_snd_1155_ = lean_ctor_get(v_v_1137_, 1);
v_isSharedCheck_1168_ = !lean_is_exclusive(v_v_1137_);
if (v_isSharedCheck_1168_ == 0)
{
lean_object* v_unused_1169_; 
v_unused_1169_ = lean_ctor_get(v_v_1137_, 0);
lean_dec(v_unused_1169_);
v___x_1157_ = v_v_1137_;
v_isShared_1158_ = v_isSharedCheck_1168_;
goto v_resetjp_1156_;
}
else
{
lean_inc(v_snd_1155_);
lean_dec(v_v_1137_);
v___x_1157_ = lean_box(0);
v_isShared_1158_ = v_isSharedCheck_1168_;
goto v_resetjp_1156_;
}
v_resetjp_1156_:
{
lean_object* v___x_1159_; lean_object* v___x_1160_; uint8_t v___x_1161_; 
v___x_1159_ = lp_SqPack_SqPack_O1_Tangent_gapZ(v_h_1132_, v_m1_1136_);
v___x_1160_ = lean_int_neg(v___x_1159_);
lean_dec(v___x_1159_);
v___x_1161_ = lean_int_dec_le(v_snd_1155_, v___x_1160_);
if (v___x_1161_ == 0)
{
lean_object* v___x_1163_; 
lean_dec(v_snd_1155_);
if (v_isShared_1158_ == 0)
{
lean_ctor_set(v___x_1157_, 1, v___x_1160_);
lean_ctor_set(v___x_1157_, 0, v___y_1141_);
v___x_1163_ = v___x_1157_;
goto v_reusejp_1162_;
}
else
{
lean_object* v_reuseFailAlloc_1164_; 
v_reuseFailAlloc_1164_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1164_, 0, v___y_1141_);
lean_ctor_set(v_reuseFailAlloc_1164_, 1, v___x_1160_);
v___x_1163_ = v_reuseFailAlloc_1164_;
goto v_reusejp_1162_;
}
v_reusejp_1162_:
{
return v___x_1163_;
}
}
else
{
lean_object* v___x_1166_; 
lean_dec(v___x_1160_);
if (v_isShared_1158_ == 0)
{
lean_ctor_set(v___x_1157_, 0, v___y_1141_);
v___x_1166_ = v___x_1157_;
goto v_reusejp_1165_;
}
else
{
lean_object* v_reuseFailAlloc_1167_; 
v_reuseFailAlloc_1167_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1167_, 0, v___y_1141_);
lean_ctor_set(v_reuseFailAlloc_1167_, 1, v_snd_1155_);
v___x_1166_ = v_reuseFailAlloc_1167_;
goto v_reusejp_1165_;
}
v_reusejp_1165_:
{
return v___x_1166_;
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_cut___boxed(lean_object* v_A_1217_, lean_object* v_h_1218_, lean_object* v_edge_1219_, lean_object* v_size_1220_, lean_object* v_m0_1221_, lean_object* v_m1_1222_, lean_object* v_v_1223_){
_start:
{
lean_object* v_res_1224_; 
v_res_1224_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_A_1217_, v_h_1218_, v_edge_1219_, v_size_1220_, v_m0_1221_, v_m1_1222_, v_v_1223_);
lean_dec(v_m1_1222_);
lean_dec(v_m0_1221_);
lean_dec(v_size_1220_);
lean_dec(v_edge_1219_);
lean_dec(v_h_1218_);
lean_dec_ref(v_A_1217_);
return v_res_1224_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__0(void){
_start:
{
lean_object* v___x_1225_; 
v___x_1225_ = lean_cstr_to_nat("2361183241434822606848");
return v___x_1225_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__1(void){
_start:
{
lean_object* v___x_1226_; lean_object* v___x_1227_; 
v___x_1226_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__0, &lp_SqPack_SqPack_O1_Tangent_pick___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__0);
v___x_1227_ = lean_nat_to_int(v___x_1226_);
return v___x_1227_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__2(void){
_start:
{
lean_object* v___x_1228_; 
v___x_1228_ = lean_cstr_to_nat("38685626227668133590597632");
return v___x_1228_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__3(void){
_start:
{
lean_object* v___x_1229_; lean_object* v___x_1230_; 
v___x_1229_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__2, &lp_SqPack_SqPack_O1_Tangent_pick___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__2);
v___x_1230_ = lean_nat_to_int(v___x_1229_);
return v___x_1230_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__4(void){
_start:
{
lean_object* v___x_1231_; lean_object* v___x_1232_; 
v___x_1231_ = lean_unsigned_to_nat(3u);
v___x_1232_ = lean_nat_to_int(v___x_1231_);
return v___x_1232_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_pick(lean_object* v_P_1233_, lean_object* v_A_1234_, lean_object* v_D_1235_, lean_object* v_m0_1236_, lean_object* v_m1_1237_, lean_object* v_x_1238_, lean_object* v_y_1239_){
_start:
{
uint8_t v_kind_1240_; lean_object* v_fst_1241_; lean_object* v_snd_1242_; lean_object* v_fst_1243_; lean_object* v_snd_1244_; lean_object* v___x_1245_; lean_object* v___x_1246_; lean_object* v_q_1247_; lean_object* v___x_1248_; lean_object* v___x_1249_; lean_object* v___x_1250_; lean_object* v___x_1251_; lean_object* v___x_1252_; lean_object* v___y_1254_; lean_object* v___y_1255_; lean_object* v___x_1258_; uint8_t v___x_1259_; lean_object* v___x_1260_; uint8_t v___x_1261_; lean_object* v___y_1263_; lean_object* v___y_1282_; lean_object* v___y_1283_; lean_object* v___y_1284_; lean_object* v___y_1285_; uint8_t v___x_1287_; lean_object* v___y_1289_; lean_object* v___y_1290_; lean_object* v___y_1291_; lean_object* v___y_1312_; lean_object* v___y_1313_; lean_object* v___y_1314_; lean_object* v___y_1334_; lean_object* v___y_1335_; lean_object* v___y_1356_; lean_object* v___y_1357_; lean_object* v___y_1358_; lean_object* v___y_1363_; lean_object* v___y_1364_; lean_object* v___y_1365_; lean_object* v___y_1388_; 
v_kind_1240_ = lean_ctor_get_uint8(v_A_1234_, sizeof(void*)*1);
v_fst_1241_ = lean_ctor_get(v_x_1238_, 0);
v_snd_1242_ = lean_ctor_get(v_x_1238_, 1);
v_fst_1243_ = lean_ctor_get(v_y_1239_, 0);
v_snd_1244_ = lean_ctor_get(v_y_1239_, 1);
v___x_1245_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_wallZ___closed__0);
v___x_1246_ = lean_int_mul(v_m0_1236_, v_m0_1236_);
v_q_1247_ = lean_int_add(v___x_1245_, v___x_1246_);
v___x_1248_ = lean_int_sub(v_m1_1237_, v_m0_1236_);
v___x_1249_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__1, &lp_SqPack_SqPack_O1_Tangent_pick___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__1);
v___x_1250_ = lean_int_mul(v___x_1248_, v___x_1249_);
v___x_1251_ = lean_int_sub(v_snd_1242_, v_fst_1241_);
v___x_1252_ = lean_unsigned_to_nat(2u);
v___x_1258_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_1259_ = lean_int_dec_lt(v___x_1251_, v___x_1258_);
v___x_1260_ = lean_int_sub(v_snd_1244_, v_fst_1243_);
v___x_1261_ = lean_int_dec_lt(v___x_1260_, v___x_1258_);
v___x_1287_ = lean_int_dec_lt(v___x_1248_, v___x_1258_);
if (v___x_1259_ == 0)
{
switch(v_kind_1240_)
{
case 0:
{
lean_object* v___x_1409_; lean_object* v___x_1410_; lean_object* v___x_1411_; lean_object* v___x_1412_; lean_object* v___x_1413_; 
v___x_1409_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0);
v___x_1410_ = lean_int_mul(v___x_1409_, v_P_1233_);
v___x_1411_ = lean_int_mul(v___x_1410_, v___x_1251_);
lean_dec(v___x_1251_);
lean_dec(v___x_1410_);
v___x_1412_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1413_ = lean_int_mul(v___x_1411_, v___x_1412_);
lean_dec(v___x_1411_);
v___y_1388_ = v___x_1413_;
goto v___jp_1387_;
}
case 1:
{
lean_object* v___x_1414_; lean_object* v___x_1415_; lean_object* v___x_1416_; lean_object* v___x_1417_; lean_object* v___x_1418_; lean_object* v___x_1419_; 
v___x_1414_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1415_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_1416_ = lean_int_add(v_P_1233_, v___x_1415_);
v___x_1417_ = lean_int_mul(v___x_1416_, v_m1_1237_);
lean_dec(v___x_1416_);
v___x_1418_ = lean_int_add(v___x_1414_, v___x_1417_);
lean_dec(v___x_1417_);
v___x_1419_ = lean_int_mul(v___x_1251_, v___x_1418_);
lean_dec(v___x_1418_);
lean_dec(v___x_1251_);
v___y_1388_ = v___x_1419_;
goto v___jp_1387_;
}
default: 
{
lean_object* v___x_1420_; lean_object* v___x_1421_; lean_object* v___x_1422_; lean_object* v___x_1423_; 
v___x_1420_ = lean_int_mul(v___x_1258_, v_P_1233_);
v___x_1421_ = lean_int_mul(v___x_1420_, v___x_1251_);
lean_dec(v___x_1251_);
lean_dec(v___x_1420_);
v___x_1422_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1423_ = lean_int_mul(v___x_1421_, v___x_1422_);
lean_dec(v___x_1421_);
v___y_1388_ = v___x_1423_;
goto v___jp_1387_;
}
}
}
else
{
lean_object* v___x_1424_; 
lean_dec(v___x_1251_);
v___x_1424_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8, &lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once, _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8);
v___y_1388_ = v___x_1424_;
goto v___jp_1387_;
}
v___jp_1253_:
{
uint8_t v___x_1256_; 
v___x_1256_ = lean_int_dec_le(v___y_1255_, v___y_1254_);
lean_dec(v___y_1254_);
lean_dec(v___y_1255_);
if (v___x_1256_ == 0)
{
return v___x_1252_;
}
else
{
lean_object* v___x_1257_; 
v___x_1257_ = lean_unsigned_to_nat(1u);
return v___x_1257_;
}
}
v___jp_1262_:
{
if (v___x_1261_ == 0)
{
uint8_t v_kind_1264_; 
v_kind_1264_ = lean_ctor_get_uint8(v_D_1235_, sizeof(void*)*1);
switch(v_kind_1264_)
{
case 0:
{
lean_object* v___x_1265_; lean_object* v___x_1266_; lean_object* v___x_1267_; lean_object* v___x_1268_; lean_object* v___x_1269_; 
v___x_1265_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0);
v___x_1266_ = lean_int_mul(v___x_1265_, v_P_1233_);
v___x_1267_ = lean_int_mul(v___x_1266_, v___x_1260_);
lean_dec(v___x_1260_);
lean_dec(v___x_1266_);
v___x_1268_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1269_ = lean_int_mul(v___x_1267_, v___x_1268_);
lean_dec(v___x_1267_);
v___y_1254_ = v___y_1263_;
v___y_1255_ = v___x_1269_;
goto v___jp_1253_;
}
case 1:
{
lean_object* v___x_1270_; lean_object* v___x_1271_; lean_object* v___x_1272_; lean_object* v___x_1273_; lean_object* v___x_1274_; lean_object* v___x_1275_; 
v___x_1270_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1271_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_1272_ = lean_int_add(v_P_1233_, v___x_1271_);
v___x_1273_ = lean_int_mul(v___x_1272_, v_m1_1237_);
lean_dec(v___x_1272_);
v___x_1274_ = lean_int_add(v___x_1270_, v___x_1273_);
lean_dec(v___x_1273_);
v___x_1275_ = lean_int_mul(v___x_1260_, v___x_1274_);
lean_dec(v___x_1274_);
lean_dec(v___x_1260_);
v___y_1254_ = v___y_1263_;
v___y_1255_ = v___x_1275_;
goto v___jp_1253_;
}
default: 
{
lean_object* v___x_1276_; lean_object* v___x_1277_; lean_object* v___x_1278_; lean_object* v___x_1279_; 
v___x_1276_ = lean_int_mul(v___x_1258_, v_P_1233_);
v___x_1277_ = lean_int_mul(v___x_1276_, v___x_1260_);
lean_dec(v___x_1260_);
lean_dec(v___x_1276_);
v___x_1278_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1279_ = lean_int_mul(v___x_1277_, v___x_1278_);
lean_dec(v___x_1277_);
v___y_1254_ = v___y_1263_;
v___y_1255_ = v___x_1279_;
goto v___jp_1253_;
}
}
}
else
{
lean_object* v___x_1280_; 
lean_dec(v___x_1260_);
v___x_1280_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8, &lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once, _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8);
v___y_1254_ = v___y_1263_;
v___y_1255_ = v___x_1280_;
goto v___jp_1253_;
}
}
v___jp_1281_:
{
uint8_t v___x_1286_; 
v___x_1286_ = lean_int_dec_le(v___y_1283_, v___y_1285_);
lean_dec(v___y_1285_);
lean_dec(v___y_1283_);
if (v___x_1286_ == 0)
{
lean_dec(v___y_1282_);
v___y_1263_ = v___y_1284_;
goto v___jp_1262_;
}
else
{
lean_dec(v___y_1284_);
lean_dec(v___x_1260_);
return v___y_1282_;
}
}
v___jp_1288_:
{
if (v___x_1287_ == 0)
{
if (v_kind_1240_ == 0)
{
lean_object* v___x_1292_; lean_object* v___x_1293_; lean_object* v___x_1294_; lean_object* v___x_1295_; lean_object* v___x_1296_; lean_object* v___x_1297_; lean_object* v___x_1298_; lean_object* v___x_1299_; lean_object* v___x_1300_; lean_object* v___x_1301_; lean_object* v___x_1302_; lean_object* v___x_1303_; lean_object* v___x_1304_; 
v___x_1292_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0);
v___x_1293_ = lean_int_mul(v___x_1292_, v_P_1233_);
v___x_1294_ = lean_int_mul(v___x_1293_, v_P_1233_);
lean_dec(v___x_1293_);
v___x_1295_ = lean_int_ediv(v___x_1250_, v_q_1247_);
lean_dec(v___x_1250_);
v___x_1296_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__3, &lp_SqPack_SqPack_O1_Tangent_pick___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__3);
v___x_1297_ = lean_int_mul(v___x_1248_, v___x_1296_);
lean_dec(v___x_1248_);
v___x_1298_ = lean_int_mul(v___x_1295_, v___x_1297_);
lean_dec(v___x_1297_);
v___x_1299_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_1300_ = lean_int_add(v___x_1246_, v___x_1299_);
lean_dec(v___x_1246_);
v___x_1301_ = lean_int_mul(v_q_1247_, v___x_1300_);
lean_dec(v___x_1300_);
lean_dec(v_q_1247_);
v___x_1302_ = lean_int_ediv(v___x_1298_, v___x_1301_);
lean_dec(v___x_1301_);
lean_dec(v___x_1298_);
v___x_1303_ = lean_int_add(v___x_1295_, v___x_1302_);
lean_dec(v___x_1302_);
lean_dec(v___x_1295_);
v___x_1304_ = lean_int_mul(v___x_1294_, v___x_1303_);
lean_dec(v___x_1303_);
lean_dec(v___x_1294_);
v___y_1282_ = v___y_1289_;
v___y_1283_ = v___y_1291_;
v___y_1284_ = v___y_1290_;
v___y_1285_ = v___x_1304_;
goto v___jp_1281_;
}
else
{
lean_object* v___x_1305_; lean_object* v___x_1306_; lean_object* v___x_1307_; lean_object* v___x_1308_; lean_object* v___x_1309_; 
lean_dec(v___x_1248_);
lean_dec(v___x_1246_);
v___x_1305_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__4, &lp_SqPack_SqPack_O1_Tangent_pick___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__4);
v___x_1306_ = lean_int_mul(v___x_1305_, v_P_1233_);
v___x_1307_ = lean_int_mul(v___x_1306_, v_P_1233_);
lean_dec(v___x_1306_);
v___x_1308_ = lean_int_ediv(v___x_1250_, v_q_1247_);
lean_dec(v_q_1247_);
lean_dec(v___x_1250_);
v___x_1309_ = lean_int_mul(v___x_1307_, v___x_1308_);
lean_dec(v___x_1308_);
lean_dec(v___x_1307_);
v___y_1282_ = v___y_1289_;
v___y_1283_ = v___y_1291_;
v___y_1284_ = v___y_1290_;
v___y_1285_ = v___x_1309_;
goto v___jp_1281_;
}
}
else
{
lean_object* v___x_1310_; 
lean_dec(v___x_1250_);
lean_dec(v___x_1248_);
lean_dec(v_q_1247_);
lean_dec(v___x_1246_);
v___x_1310_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8, &lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once, _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8);
v___y_1282_ = v___y_1289_;
v___y_1283_ = v___y_1291_;
v___y_1284_ = v___y_1290_;
v___y_1285_ = v___x_1310_;
goto v___jp_1281_;
}
}
v___jp_1311_:
{
uint8_t v___x_1315_; 
v___x_1315_ = lean_int_dec_le(v___y_1313_, v___y_1314_);
lean_dec(v___y_1314_);
if (v___x_1315_ == 0)
{
lean_dec(v___y_1312_);
lean_dec(v___x_1250_);
lean_dec(v___x_1248_);
lean_dec(v_q_1247_);
lean_dec(v___x_1246_);
v___y_1263_ = v___y_1313_;
goto v___jp_1262_;
}
else
{
if (v___x_1261_ == 0)
{
uint8_t v_kind_1316_; 
v_kind_1316_ = lean_ctor_get_uint8(v_D_1235_, sizeof(void*)*1);
switch(v_kind_1316_)
{
case 0:
{
lean_object* v___x_1317_; lean_object* v___x_1318_; lean_object* v___x_1319_; lean_object* v___x_1320_; lean_object* v___x_1321_; 
v___x_1317_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0);
v___x_1318_ = lean_int_mul(v___x_1317_, v_P_1233_);
v___x_1319_ = lean_int_mul(v___x_1318_, v___x_1260_);
lean_dec(v___x_1318_);
v___x_1320_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1321_ = lean_int_mul(v___x_1319_, v___x_1320_);
lean_dec(v___x_1319_);
v___y_1289_ = v___y_1312_;
v___y_1290_ = v___y_1313_;
v___y_1291_ = v___x_1321_;
goto v___jp_1288_;
}
case 1:
{
lean_object* v___x_1322_; lean_object* v___x_1323_; lean_object* v___x_1324_; lean_object* v___x_1325_; lean_object* v___x_1326_; lean_object* v___x_1327_; 
v___x_1322_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1323_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_1324_ = lean_int_add(v_P_1233_, v___x_1323_);
v___x_1325_ = lean_int_mul(v___x_1324_, v_m1_1237_);
lean_dec(v___x_1324_);
v___x_1326_ = lean_int_add(v___x_1322_, v___x_1325_);
lean_dec(v___x_1325_);
v___x_1327_ = lean_int_mul(v___x_1260_, v___x_1326_);
lean_dec(v___x_1326_);
v___y_1289_ = v___y_1312_;
v___y_1290_ = v___y_1313_;
v___y_1291_ = v___x_1327_;
goto v___jp_1288_;
}
default: 
{
lean_object* v___x_1328_; lean_object* v___x_1329_; lean_object* v___x_1330_; lean_object* v___x_1331_; 
v___x_1328_ = lean_int_mul(v___x_1258_, v_P_1233_);
v___x_1329_ = lean_int_mul(v___x_1328_, v___x_1260_);
lean_dec(v___x_1328_);
v___x_1330_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1331_ = lean_int_mul(v___x_1329_, v___x_1330_);
lean_dec(v___x_1329_);
v___y_1289_ = v___y_1312_;
v___y_1290_ = v___y_1313_;
v___y_1291_ = v___x_1331_;
goto v___jp_1288_;
}
}
}
else
{
lean_object* v___x_1332_; 
v___x_1332_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8, &lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once, _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8);
v___y_1289_ = v___y_1312_;
v___y_1290_ = v___y_1313_;
v___y_1291_ = v___x_1332_;
goto v___jp_1288_;
}
}
}
v___jp_1333_:
{
if (v___x_1287_ == 0)
{
if (v_kind_1240_ == 0)
{
lean_object* v___x_1336_; lean_object* v___x_1337_; lean_object* v___x_1338_; lean_object* v___x_1339_; lean_object* v___x_1340_; lean_object* v___x_1341_; lean_object* v___x_1342_; lean_object* v___x_1343_; lean_object* v___x_1344_; lean_object* v___x_1345_; lean_object* v___x_1346_; lean_object* v___x_1347_; lean_object* v___x_1348_; 
v___x_1336_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0);
v___x_1337_ = lean_int_mul(v___x_1336_, v_P_1233_);
v___x_1338_ = lean_int_mul(v___x_1337_, v_P_1233_);
lean_dec(v___x_1337_);
v___x_1339_ = lean_int_ediv(v___x_1250_, v_q_1247_);
v___x_1340_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__3, &lp_SqPack_SqPack_O1_Tangent_pick___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__3);
v___x_1341_ = lean_int_mul(v___x_1248_, v___x_1340_);
v___x_1342_ = lean_int_mul(v___x_1339_, v___x_1341_);
lean_dec(v___x_1341_);
v___x_1343_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_1344_ = lean_int_add(v___x_1246_, v___x_1343_);
v___x_1345_ = lean_int_mul(v_q_1247_, v___x_1344_);
lean_dec(v___x_1344_);
v___x_1346_ = lean_int_ediv(v___x_1342_, v___x_1345_);
lean_dec(v___x_1345_);
lean_dec(v___x_1342_);
v___x_1347_ = lean_int_add(v___x_1339_, v___x_1346_);
lean_dec(v___x_1346_);
lean_dec(v___x_1339_);
v___x_1348_ = lean_int_mul(v___x_1338_, v___x_1347_);
lean_dec(v___x_1347_);
lean_dec(v___x_1338_);
v___y_1312_ = v___y_1334_;
v___y_1313_ = v___y_1335_;
v___y_1314_ = v___x_1348_;
goto v___jp_1311_;
}
else
{
lean_object* v___x_1349_; lean_object* v___x_1350_; lean_object* v___x_1351_; lean_object* v___x_1352_; lean_object* v___x_1353_; 
v___x_1349_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__4, &lp_SqPack_SqPack_O1_Tangent_pick___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__4);
v___x_1350_ = lean_int_mul(v___x_1349_, v_P_1233_);
v___x_1351_ = lean_int_mul(v___x_1350_, v_P_1233_);
lean_dec(v___x_1350_);
v___x_1352_ = lean_int_ediv(v___x_1250_, v_q_1247_);
v___x_1353_ = lean_int_mul(v___x_1351_, v___x_1352_);
lean_dec(v___x_1352_);
lean_dec(v___x_1351_);
v___y_1312_ = v___y_1334_;
v___y_1313_ = v___y_1335_;
v___y_1314_ = v___x_1353_;
goto v___jp_1311_;
}
}
else
{
lean_object* v___x_1354_; 
v___x_1354_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8, &lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once, _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8);
v___y_1312_ = v___y_1334_;
v___y_1313_ = v___y_1335_;
v___y_1314_ = v___x_1354_;
goto v___jp_1311_;
}
}
v___jp_1355_:
{
lean_object* v___x_1359_; uint8_t v___x_1360_; 
lean_inc(v___y_1356_);
v___x_1359_ = lean_nat_to_int(v___y_1356_);
v___x_1360_ = lean_int_dec_lt(v___y_1358_, v___x_1359_);
lean_dec(v___x_1359_);
lean_dec(v___y_1358_);
if (v___x_1360_ == 0)
{
v___y_1334_ = v___y_1356_;
v___y_1335_ = v___y_1357_;
goto v___jp_1333_;
}
else
{
lean_object* v___x_1361_; 
lean_dec(v___y_1357_);
lean_dec(v___y_1356_);
lean_dec(v___x_1260_);
lean_dec(v___x_1250_);
lean_dec(v___x_1248_);
lean_dec(v_q_1247_);
lean_dec(v___x_1246_);
v___x_1361_ = lean_unsigned_to_nat(3u);
return v___x_1361_;
}
}
v___jp_1362_:
{
lean_object* v___x_1366_; uint8_t v___x_1367_; 
lean_inc(v___y_1363_);
v___x_1366_ = lean_nat_to_int(v___y_1363_);
v___x_1367_ = lean_int_dec_lt(v___y_1365_, v___x_1366_);
lean_dec(v___x_1366_);
lean_dec(v___y_1365_);
if (v___x_1367_ == 0)
{
v___y_1334_ = v___y_1363_;
v___y_1335_ = v___y_1364_;
goto v___jp_1333_;
}
else
{
if (v___x_1287_ == 0)
{
if (v_kind_1240_ == 0)
{
lean_object* v___x_1368_; lean_object* v___x_1369_; lean_object* v___x_1370_; lean_object* v___x_1371_; lean_object* v___x_1372_; lean_object* v___x_1373_; lean_object* v___x_1374_; lean_object* v___x_1375_; lean_object* v___x_1376_; lean_object* v___x_1377_; lean_object* v___x_1378_; lean_object* v___x_1379_; lean_object* v___x_1380_; 
v___x_1368_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0);
v___x_1369_ = lean_int_mul(v___x_1368_, v_P_1233_);
v___x_1370_ = lean_int_mul(v___x_1369_, v_P_1233_);
lean_dec(v___x_1369_);
v___x_1371_ = lean_int_ediv(v___x_1250_, v_q_1247_);
v___x_1372_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__3, &lp_SqPack_SqPack_O1_Tangent_pick___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__3);
v___x_1373_ = lean_int_mul(v___x_1248_, v___x_1372_);
v___x_1374_ = lean_int_mul(v___x_1371_, v___x_1373_);
lean_dec(v___x_1373_);
v___x_1375_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_1376_ = lean_int_add(v___x_1246_, v___x_1375_);
v___x_1377_ = lean_int_mul(v_q_1247_, v___x_1376_);
lean_dec(v___x_1376_);
v___x_1378_ = lean_int_ediv(v___x_1374_, v___x_1377_);
lean_dec(v___x_1377_);
lean_dec(v___x_1374_);
v___x_1379_ = lean_int_add(v___x_1371_, v___x_1378_);
lean_dec(v___x_1378_);
lean_dec(v___x_1371_);
v___x_1380_ = lean_int_mul(v___x_1370_, v___x_1379_);
lean_dec(v___x_1379_);
lean_dec(v___x_1370_);
v___y_1356_ = v___y_1363_;
v___y_1357_ = v___y_1364_;
v___y_1358_ = v___x_1380_;
goto v___jp_1355_;
}
else
{
lean_object* v___x_1381_; lean_object* v___x_1382_; lean_object* v___x_1383_; lean_object* v___x_1384_; lean_object* v___x_1385_; 
v___x_1381_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_pick___closed__4, &lp_SqPack_SqPack_O1_Tangent_pick___closed__4_once, _init_lp_SqPack_SqPack_O1_Tangent_pick___closed__4);
v___x_1382_ = lean_int_mul(v___x_1381_, v_P_1233_);
v___x_1383_ = lean_int_mul(v___x_1382_, v_P_1233_);
lean_dec(v___x_1382_);
v___x_1384_ = lean_int_ediv(v___x_1250_, v_q_1247_);
v___x_1385_ = lean_int_mul(v___x_1383_, v___x_1384_);
lean_dec(v___x_1384_);
lean_dec(v___x_1383_);
v___y_1356_ = v___y_1363_;
v___y_1357_ = v___y_1364_;
v___y_1358_ = v___x_1385_;
goto v___jp_1355_;
}
}
else
{
lean_object* v___x_1386_; 
v___x_1386_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8, &lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once, _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8);
v___y_1356_ = v___y_1363_;
v___y_1357_ = v___y_1364_;
v___y_1358_ = v___x_1386_;
goto v___jp_1355_;
}
}
}
v___jp_1387_:
{
lean_object* v___x_1389_; lean_object* v___x_1390_; uint8_t v___x_1391_; 
v___x_1389_ = lean_unsigned_to_nat(0u);
v___x_1390_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_1391_ = lean_int_dec_lt(v___y_1388_, v___x_1390_);
if (v___x_1391_ == 0)
{
v___y_1334_ = v___x_1389_;
v___y_1335_ = v___y_1388_;
goto v___jp_1333_;
}
else
{
if (v___x_1261_ == 0)
{
uint8_t v_kind_1392_; 
v_kind_1392_ = lean_ctor_get_uint8(v_D_1235_, sizeof(void*)*1);
switch(v_kind_1392_)
{
case 0:
{
lean_object* v___x_1393_; lean_object* v___x_1394_; lean_object* v___x_1395_; lean_object* v___x_1396_; lean_object* v___x_1397_; 
v___x_1393_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0, &lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_bendZ___closed__0);
v___x_1394_ = lean_int_mul(v___x_1393_, v_P_1233_);
v___x_1395_ = lean_int_mul(v___x_1394_, v___x_1260_);
lean_dec(v___x_1394_);
v___x_1396_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1397_ = lean_int_mul(v___x_1395_, v___x_1396_);
lean_dec(v___x_1395_);
v___y_1363_ = v___x_1389_;
v___y_1364_ = v___y_1388_;
v___y_1365_ = v___x_1397_;
goto v___jp_1362_;
}
case 1:
{
lean_object* v___x_1398_; lean_object* v___x_1399_; lean_object* v___x_1400_; lean_object* v___x_1401_; lean_object* v___x_1402_; lean_object* v___x_1403_; 
v___x_1398_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1399_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__7);
v___x_1400_ = lean_int_add(v_P_1233_, v___x_1399_);
v___x_1401_ = lean_int_mul(v___x_1400_, v_m1_1237_);
lean_dec(v___x_1400_);
v___x_1402_ = lean_int_add(v___x_1398_, v___x_1401_);
lean_dec(v___x_1401_);
v___x_1403_ = lean_int_mul(v___x_1260_, v___x_1402_);
lean_dec(v___x_1402_);
v___y_1363_ = v___x_1389_;
v___y_1364_ = v___y_1388_;
v___y_1365_ = v___x_1403_;
goto v___jp_1362_;
}
default: 
{
lean_object* v___x_1404_; lean_object* v___x_1405_; lean_object* v___x_1406_; lean_object* v___x_1407_; 
v___x_1404_ = lean_int_mul(v___x_1258_, v_P_1233_);
v___x_1405_ = lean_int_mul(v___x_1404_, v___x_1260_);
lean_dec(v___x_1404_);
v___x_1406_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__1);
v___x_1407_ = lean_int_mul(v___x_1405_, v___x_1406_);
lean_dec(v___x_1405_);
v___y_1363_ = v___x_1389_;
v___y_1364_ = v___y_1388_;
v___y_1365_ = v___x_1407_;
goto v___jp_1362_;
}
}
}
else
{
lean_object* v___x_1408_; 
v___x_1408_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8, &lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8_once, _init_lp_SqPack_SqPack_O1_Tangent_Board_bound___closed__8);
v___y_1363_ = v___x_1389_;
v___y_1364_ = v___y_1388_;
v___y_1365_ = v___x_1408_;
goto v___jp_1362_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_pick___boxed(lean_object* v_P_1425_, lean_object* v_A_1426_, lean_object* v_D_1427_, lean_object* v_m0_1428_, lean_object* v_m1_1429_, lean_object* v_x_1430_, lean_object* v_y_1431_){
_start:
{
lean_object* v_res_1432_; 
v_res_1432_ = lp_SqPack_SqPack_O1_Tangent_pick(v_P_1425_, v_A_1426_, v_D_1427_, v_m0_1428_, v_m1_1429_, v_x_1430_, v_y_1431_);
lean_dec_ref(v_y_1431_);
lean_dec_ref(v_x_1430_);
lean_dec(v_m1_1429_);
lean_dec(v_m0_1428_);
lean_dec_ref(v_D_1427_);
lean_dec_ref(v_A_1426_);
lean_dec(v_P_1425_);
return v_res_1432_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_solve(lean_object* v_b_1433_, lean_object* v_edge_1434_, lean_object* v_A_1435_, lean_object* v_D_1436_, lean_object* v_x_1437_, lean_object* v_x_1438_, lean_object* v_x_1439_, lean_object* v_x_1440_, lean_object* v_x_1441_){
_start:
{
lean_object* v_zero_1442_; uint8_t v_isZero_1443_; 
v_zero_1442_ = lean_unsigned_to_nat(0u);
v_isZero_1443_ = lean_nat_dec_eq(v_x_1437_, v_zero_1442_);
if (v_isZero_1443_ == 1)
{
uint8_t v___x_1444_; 
lean_dec_ref(v_x_1441_);
lean_dec_ref(v_x_1440_);
lean_dec(v_x_1439_);
lean_dec(v_x_1438_);
lean_dec(v_x_1437_);
lean_dec_ref(v_D_1436_);
lean_dec_ref(v_A_1435_);
lean_dec_ref(v_b_1433_);
v___x_1444_ = 0;
return v___x_1444_;
}
else
{
lean_object* v_P_1445_; lean_object* v_w_1446_; lean_object* v_B_1447_; lean_object* v___x_1448_; lean_object* v___x_1449_; lean_object* v___x_1450_; lean_object* v_u_1451_; lean_object* v_fst_1452_; lean_object* v_snd_1453_; uint8_t v___x_1454_; 
v_P_1445_ = lean_ctor_get(v_b_1433_, 0);
v_w_1446_ = lean_ctor_get(v_b_1433_, 1);
v_B_1447_ = lean_ctor_get(v_b_1433_, 2);
v___x_1448_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_1433_);
v___x_1449_ = lean_nat_mul(v_P_1445_, v_w_1446_);
v___x_1450_ = lean_nat_to_int(v___x_1449_);
v_u_1451_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_A_1435_, v___x_1448_, v_edge_1434_, v___x_1450_, v_x_1438_, v_x_1439_, v_x_1440_);
lean_dec(v___x_1450_);
v_fst_1452_ = lean_ctor_get(v_u_1451_, 0);
v_snd_1453_ = lean_ctor_get(v_u_1451_, 1);
v___x_1454_ = lean_int_dec_lt(v_snd_1453_, v_fst_1452_);
if (v___x_1454_ == 0)
{
lean_object* v___x_1455_; lean_object* v___x_1456_; lean_object* v_v_1457_; lean_object* v_fst_1458_; lean_object* v_snd_1459_; uint8_t v___x_1460_; 
v___x_1455_ = lean_nat_mul(v_P_1445_, v_B_1447_);
v___x_1456_ = lean_nat_to_int(v___x_1455_);
v_v_1457_ = lp_SqPack_SqPack_O1_Tangent_Axis_cut(v_D_1436_, v___x_1448_, v_edge_1434_, v___x_1456_, v_x_1438_, v_x_1439_, v_x_1441_);
lean_dec(v___x_1456_);
lean_dec(v___x_1448_);
v_fst_1458_ = lean_ctor_get(v_v_1457_, 0);
v_snd_1459_ = lean_ctor_get(v_v_1457_, 1);
v___x_1460_ = lean_int_dec_lt(v_snd_1459_, v_fst_1458_);
if (v___x_1460_ == 0)
{
lean_object* v___x_1461_; uint8_t v___x_1462_; 
lean_inc(v_x_1439_);
lean_inc(v_x_1438_);
v___x_1461_ = lp_SqPack_SqPack_O1_Tangent_turnOf(v_x_1438_, v_x_1439_);
lean_inc(v_snd_1459_);
lean_inc(v_fst_1458_);
lean_inc(v_snd_1453_);
lean_inc(v_fst_1452_);
lean_inc_ref(v_D_1436_);
lean_inc_ref(v_A_1435_);
lean_inc_ref(v_b_1433_);
v___x_1462_ = lp_SqPack_SqPack_O1_Tangent_Board_bound(v_b_1433_, v___x_1461_, v_A_1435_, v_D_1436_, v_fst_1452_, v_snd_1453_, v_fst_1458_, v_snd_1459_);
if (v___x_1462_ == 0)
{
lean_object* v_one_1463_; lean_object* v_n_1464_; lean_object* v___x_1465_; lean_object* v___x_1466_; uint8_t v___x_1467_; 
v_one_1463_ = lean_unsigned_to_nat(1u);
v_n_1464_ = lean_nat_sub(v_x_1437_, v_one_1463_);
lean_dec(v_x_1437_);
lean_inc(v_P_1445_);
v___x_1465_ = lean_nat_to_int(v_P_1445_);
v___x_1466_ = lp_SqPack_SqPack_O1_Tangent_pick(v___x_1465_, v_A_1435_, v_D_1436_, v_x_1438_, v_x_1439_, v_u_1451_, v_v_1457_);
lean_dec(v___x_1465_);
v___x_1467_ = lean_nat_dec_eq(v___x_1466_, v_zero_1442_);
if (v___x_1467_ == 0)
{
uint8_t v___x_1468_; 
v___x_1468_ = lean_nat_dec_eq(v___x_1466_, v_one_1463_);
if (v___x_1468_ == 0)
{
lean_object* v___x_1470_; uint8_t v_isShared_1471_; uint8_t v_isSharedCheck_1483_; 
lean_inc(v_snd_1459_);
lean_inc(v_fst_1458_);
v_isSharedCheck_1483_ = !lean_is_exclusive(v_v_1457_);
if (v_isSharedCheck_1483_ == 0)
{
lean_object* v_unused_1484_; lean_object* v_unused_1485_; 
v_unused_1484_ = lean_ctor_get(v_v_1457_, 1);
lean_dec(v_unused_1484_);
v_unused_1485_ = lean_ctor_get(v_v_1457_, 0);
lean_dec(v_unused_1485_);
v___x_1470_ = v_v_1457_;
v_isShared_1471_ = v_isSharedCheck_1483_;
goto v_resetjp_1469_;
}
else
{
lean_dec(v_v_1457_);
v___x_1470_ = lean_box(0);
v_isShared_1471_ = v_isSharedCheck_1483_;
goto v_resetjp_1469_;
}
v_resetjp_1469_:
{
lean_object* v___x_1472_; uint8_t v___x_1473_; 
v___x_1472_ = lean_unsigned_to_nat(2u);
v___x_1473_ = lean_nat_dec_eq(v___x_1466_, v___x_1472_);
lean_dec(v___x_1466_);
if (v___x_1473_ == 0)
{
lean_del_object(v___x_1470_);
lean_dec(v_n_1464_);
lean_dec(v_snd_1459_);
lean_dec(v_fst_1458_);
lean_dec_ref(v_u_1451_);
lean_dec(v_x_1439_);
lean_dec(v_x_1438_);
lean_dec_ref(v_D_1436_);
lean_dec_ref(v_A_1435_);
lean_dec_ref(v_b_1433_);
return v___x_1462_;
}
else
{
lean_object* v___x_1474_; lean_object* v___x_1475_; lean_object* v___x_1476_; lean_object* v___x_1478_; 
v___x_1474_ = lean_int_add(v_fst_1458_, v_snd_1459_);
v___x_1475_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_1476_ = lean_int_ediv(v___x_1474_, v___x_1475_);
lean_dec(v___x_1474_);
lean_inc(v___x_1476_);
if (v_isShared_1471_ == 0)
{
lean_ctor_set(v___x_1470_, 1, v___x_1476_);
v___x_1478_ = v___x_1470_;
goto v_reusejp_1477_;
}
else
{
lean_object* v_reuseFailAlloc_1482_; 
v_reuseFailAlloc_1482_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1482_, 0, v_fst_1458_);
lean_ctor_set(v_reuseFailAlloc_1482_, 1, v___x_1476_);
v___x_1478_ = v_reuseFailAlloc_1482_;
goto v_reusejp_1477_;
}
v_reusejp_1477_:
{
uint8_t v___x_1479_; 
lean_inc_ref(v_u_1451_);
lean_inc(v_x_1439_);
lean_inc(v_x_1438_);
lean_inc(v_n_1464_);
lean_inc_ref(v_D_1436_);
lean_inc_ref(v_A_1435_);
lean_inc_ref(v_b_1433_);
v___x_1479_ = lp_SqPack_SqPack_O1_Tangent_Board_solve(v_b_1433_, v_edge_1434_, v_A_1435_, v_D_1436_, v_n_1464_, v_x_1438_, v_x_1439_, v_u_1451_, v___x_1478_);
if (v___x_1479_ == 0)
{
lean_dec(v___x_1476_);
lean_dec(v_n_1464_);
lean_dec(v_snd_1459_);
lean_dec_ref(v_u_1451_);
lean_dec(v_x_1439_);
lean_dec(v_x_1438_);
lean_dec_ref(v_D_1436_);
lean_dec_ref(v_A_1435_);
lean_dec_ref(v_b_1433_);
return v___x_1462_;
}
else
{
lean_object* v___x_1480_; 
v___x_1480_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_1480_, 0, v___x_1476_);
lean_ctor_set(v___x_1480_, 1, v_snd_1459_);
v_x_1437_ = v_n_1464_;
v_x_1440_ = v_u_1451_;
v_x_1441_ = v___x_1480_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_1487_; uint8_t v_isShared_1488_; uint8_t v_isSharedCheck_1498_; 
lean_inc(v_snd_1453_);
lean_inc(v_fst_1452_);
lean_dec(v___x_1466_);
v_isSharedCheck_1498_ = !lean_is_exclusive(v_u_1451_);
if (v_isSharedCheck_1498_ == 0)
{
lean_object* v_unused_1499_; lean_object* v_unused_1500_; 
v_unused_1499_ = lean_ctor_get(v_u_1451_, 1);
lean_dec(v_unused_1499_);
v_unused_1500_ = lean_ctor_get(v_u_1451_, 0);
lean_dec(v_unused_1500_);
v___x_1487_ = v_u_1451_;
v_isShared_1488_ = v_isSharedCheck_1498_;
goto v_resetjp_1486_;
}
else
{
lean_dec(v_u_1451_);
v___x_1487_ = lean_box(0);
v_isShared_1488_ = v_isSharedCheck_1498_;
goto v_resetjp_1486_;
}
v_resetjp_1486_:
{
lean_object* v___x_1489_; lean_object* v___x_1490_; lean_object* v___x_1491_; lean_object* v___x_1493_; 
v___x_1489_ = lean_int_add(v_fst_1452_, v_snd_1453_);
v___x_1490_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_1491_ = lean_int_ediv(v___x_1489_, v___x_1490_);
lean_dec(v___x_1489_);
lean_inc(v___x_1491_);
if (v_isShared_1488_ == 0)
{
lean_ctor_set(v___x_1487_, 1, v___x_1491_);
v___x_1493_ = v___x_1487_;
goto v_reusejp_1492_;
}
else
{
lean_object* v_reuseFailAlloc_1497_; 
v_reuseFailAlloc_1497_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1497_, 0, v_fst_1452_);
lean_ctor_set(v_reuseFailAlloc_1497_, 1, v___x_1491_);
v___x_1493_ = v_reuseFailAlloc_1497_;
goto v_reusejp_1492_;
}
v_reusejp_1492_:
{
uint8_t v___x_1494_; 
lean_inc_ref(v_v_1457_);
lean_inc(v_x_1439_);
lean_inc(v_x_1438_);
lean_inc(v_n_1464_);
lean_inc_ref(v_D_1436_);
lean_inc_ref(v_A_1435_);
lean_inc_ref(v_b_1433_);
v___x_1494_ = lp_SqPack_SqPack_O1_Tangent_Board_solve(v_b_1433_, v_edge_1434_, v_A_1435_, v_D_1436_, v_n_1464_, v_x_1438_, v_x_1439_, v___x_1493_, v_v_1457_);
if (v___x_1494_ == 0)
{
lean_dec(v___x_1491_);
lean_dec(v_n_1464_);
lean_dec_ref(v_v_1457_);
lean_dec(v_snd_1453_);
lean_dec(v_x_1439_);
lean_dec(v_x_1438_);
lean_dec_ref(v_D_1436_);
lean_dec_ref(v_A_1435_);
lean_dec_ref(v_b_1433_);
return v___x_1462_;
}
else
{
lean_object* v___x_1495_; 
v___x_1495_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_1495_, 0, v___x_1491_);
lean_ctor_set(v___x_1495_, 1, v_snd_1453_);
v_x_1437_ = v_n_1464_;
v_x_1440_ = v___x_1495_;
v_x_1441_ = v_v_1457_;
goto _start;
}
}
}
}
}
else
{
lean_object* v___x_1501_; lean_object* v___x_1502_; lean_object* v___x_1503_; uint8_t v___x_1504_; 
lean_dec(v___x_1466_);
v___x_1501_ = lean_int_add(v_x_1438_, v_x_1439_);
v___x_1502_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_1503_ = lean_int_ediv(v___x_1501_, v___x_1502_);
lean_dec(v___x_1501_);
lean_inc_ref(v_v_1457_);
lean_inc_ref(v_u_1451_);
lean_inc(v___x_1503_);
lean_inc(v_n_1464_);
lean_inc_ref(v_D_1436_);
lean_inc_ref(v_A_1435_);
lean_inc_ref(v_b_1433_);
v___x_1504_ = lp_SqPack_SqPack_O1_Tangent_Board_solve(v_b_1433_, v_edge_1434_, v_A_1435_, v_D_1436_, v_n_1464_, v_x_1438_, v___x_1503_, v_u_1451_, v_v_1457_);
if (v___x_1504_ == 0)
{
lean_dec(v___x_1503_);
lean_dec(v_n_1464_);
lean_dec_ref(v_v_1457_);
lean_dec_ref(v_u_1451_);
lean_dec(v_x_1439_);
lean_dec_ref(v_D_1436_);
lean_dec_ref(v_A_1435_);
lean_dec_ref(v_b_1433_);
return v___x_1462_;
}
else
{
v_x_1437_ = v_n_1464_;
v_x_1438_ = v___x_1503_;
v_x_1440_ = v_u_1451_;
v_x_1441_ = v_v_1457_;
goto _start;
}
}
}
else
{
lean_dec_ref(v_v_1457_);
lean_dec_ref(v_u_1451_);
lean_dec(v_x_1439_);
lean_dec(v_x_1438_);
lean_dec(v_x_1437_);
lean_dec_ref(v_D_1436_);
lean_dec_ref(v_A_1435_);
lean_dec_ref(v_b_1433_);
return v___x_1462_;
}
}
else
{
lean_dec_ref(v_v_1457_);
lean_dec_ref(v_u_1451_);
lean_dec(v_x_1439_);
lean_dec(v_x_1438_);
lean_dec(v_x_1437_);
lean_dec_ref(v_D_1436_);
lean_dec_ref(v_A_1435_);
lean_dec_ref(v_b_1433_);
return v___x_1460_;
}
}
else
{
lean_dec_ref(v_u_1451_);
lean_dec(v___x_1448_);
lean_dec_ref(v_x_1441_);
lean_dec(v_x_1439_);
lean_dec(v_x_1438_);
lean_dec(v_x_1437_);
lean_dec_ref(v_D_1436_);
lean_dec_ref(v_A_1435_);
lean_dec_ref(v_b_1433_);
return v___x_1454_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_solve___boxed(lean_object* v_b_1506_, lean_object* v_edge_1507_, lean_object* v_A_1508_, lean_object* v_D_1509_, lean_object* v_x_1510_, lean_object* v_x_1511_, lean_object* v_x_1512_, lean_object* v_x_1513_, lean_object* v_x_1514_){
_start:
{
uint8_t v_res_1515_; lean_object* v_r_1516_; 
v_res_1515_ = lp_SqPack_SqPack_O1_Tangent_Board_solve(v_b_1506_, v_edge_1507_, v_A_1508_, v_D_1509_, v_x_1510_, v_x_1511_, v_x_1512_, v_x_1513_, v_x_1514_);
lean_dec(v_edge_1507_);
v_r_1516_ = lean_box(v_res_1515_);
return v_r_1516_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__2_spec__4(lean_object* v_a_1517_, lean_object* v_a_1518_){
_start:
{
if (lean_obj_tag(v_a_1517_) == 0)
{
lean_object* v___x_1519_; 
v___x_1519_ = l_List_reverse___redArg(v_a_1518_);
return v___x_1519_;
}
else
{
lean_object* v_head_1520_; lean_object* v_tail_1521_; lean_object* v___x_1523_; uint8_t v_isShared_1524_; uint8_t v_isSharedCheck_1532_; 
v_head_1520_ = lean_ctor_get(v_a_1517_, 0);
v_tail_1521_ = lean_ctor_get(v_a_1517_, 1);
v_isSharedCheck_1532_ = !lean_is_exclusive(v_a_1517_);
if (v_isSharedCheck_1532_ == 0)
{
v___x_1523_ = v_a_1517_;
v_isShared_1524_ = v_isSharedCheck_1532_;
goto v_resetjp_1522_;
}
else
{
lean_inc(v_tail_1521_);
lean_inc(v_head_1520_);
lean_dec(v_a_1517_);
v___x_1523_ = lean_box(0);
v_isShared_1524_ = v_isSharedCheck_1532_;
goto v_resetjp_1522_;
}
v_resetjp_1522_:
{
uint8_t v___x_1525_; lean_object* v___x_1526_; lean_object* v___x_1527_; lean_object* v___x_1529_; 
v___x_1525_ = 2;
v___x_1526_ = lean_nat_to_int(v_head_1520_);
v___x_1527_ = lean_alloc_ctor(0, 1, 1);
lean_ctor_set(v___x_1527_, 0, v___x_1526_);
lean_ctor_set_uint8(v___x_1527_, sizeof(void*)*1, v___x_1525_);
if (v_isShared_1524_ == 0)
{
lean_ctor_set(v___x_1523_, 1, v_a_1518_);
lean_ctor_set(v___x_1523_, 0, v___x_1527_);
v___x_1529_ = v___x_1523_;
goto v_reusejp_1528_;
}
else
{
lean_object* v_reuseFailAlloc_1531_; 
v_reuseFailAlloc_1531_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1531_, 0, v___x_1527_);
lean_ctor_set(v_reuseFailAlloc_1531_, 1, v_a_1518_);
v___x_1529_ = v_reuseFailAlloc_1531_;
goto v_reusejp_1528_;
}
v_reusejp_1528_:
{
v_a_1517_ = v_tail_1521_;
v_a_1518_ = v___x_1529_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__2(lean_object* v_a_1533_, lean_object* v_a_1534_){
_start:
{
if (lean_obj_tag(v_a_1533_) == 0)
{
lean_object* v___x_1535_; 
v___x_1535_ = l_List_reverse___redArg(v_a_1534_);
return v___x_1535_;
}
else
{
lean_object* v_head_1536_; lean_object* v_tail_1537_; lean_object* v___x_1539_; uint8_t v_isShared_1540_; uint8_t v_isSharedCheck_1548_; 
v_head_1536_ = lean_ctor_get(v_a_1533_, 0);
v_tail_1537_ = lean_ctor_get(v_a_1533_, 1);
v_isSharedCheck_1548_ = !lean_is_exclusive(v_a_1533_);
if (v_isSharedCheck_1548_ == 0)
{
v___x_1539_ = v_a_1533_;
v_isShared_1540_ = v_isSharedCheck_1548_;
goto v_resetjp_1538_;
}
else
{
lean_inc(v_tail_1537_);
lean_inc(v_head_1536_);
lean_dec(v_a_1533_);
v___x_1539_ = lean_box(0);
v_isShared_1540_ = v_isSharedCheck_1548_;
goto v_resetjp_1538_;
}
v_resetjp_1538_:
{
uint8_t v___x_1541_; lean_object* v___x_1542_; lean_object* v___x_1543_; lean_object* v___x_1545_; 
v___x_1541_ = 2;
v___x_1542_ = lean_nat_to_int(v_head_1536_);
v___x_1543_ = lean_alloc_ctor(0, 1, 1);
lean_ctor_set(v___x_1543_, 0, v___x_1542_);
lean_ctor_set_uint8(v___x_1543_, sizeof(void*)*1, v___x_1541_);
if (v_isShared_1540_ == 0)
{
lean_ctor_set(v___x_1539_, 1, v_a_1534_);
lean_ctor_set(v___x_1539_, 0, v___x_1543_);
v___x_1545_ = v___x_1539_;
goto v_reusejp_1544_;
}
else
{
lean_object* v_reuseFailAlloc_1547_; 
v_reuseFailAlloc_1547_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1547_, 0, v___x_1543_);
lean_ctor_set(v_reuseFailAlloc_1547_, 1, v_a_1534_);
v___x_1545_ = v_reuseFailAlloc_1547_;
goto v_reusejp_1544_;
}
v_reusejp_1544_:
{
lean_object* v___x_1546_; 
v___x_1546_ = lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__2_spec__4(v_tail_1537_, v___x_1545_);
return v___x_1546_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__0_spec__0(lean_object* v_a_1549_, lean_object* v_a_1550_){
_start:
{
if (lean_obj_tag(v_a_1549_) == 0)
{
lean_object* v___x_1551_; 
v___x_1551_ = l_List_reverse___redArg(v_a_1550_);
return v___x_1551_;
}
else
{
lean_object* v_head_1552_; lean_object* v_tail_1553_; lean_object* v___x_1555_; uint8_t v_isShared_1556_; uint8_t v_isSharedCheck_1564_; 
v_head_1552_ = lean_ctor_get(v_a_1549_, 0);
v_tail_1553_ = lean_ctor_get(v_a_1549_, 1);
v_isSharedCheck_1564_ = !lean_is_exclusive(v_a_1549_);
if (v_isSharedCheck_1564_ == 0)
{
v___x_1555_ = v_a_1549_;
v_isShared_1556_ = v_isSharedCheck_1564_;
goto v_resetjp_1554_;
}
else
{
lean_inc(v_tail_1553_);
lean_inc(v_head_1552_);
lean_dec(v_a_1549_);
v___x_1555_ = lean_box(0);
v_isShared_1556_ = v_isSharedCheck_1564_;
goto v_resetjp_1554_;
}
v_resetjp_1554_:
{
uint8_t v___x_1557_; lean_object* v___x_1558_; lean_object* v___x_1559_; lean_object* v___x_1561_; 
v___x_1557_ = 0;
v___x_1558_ = lean_nat_to_int(v_head_1552_);
v___x_1559_ = lean_alloc_ctor(0, 1, 1);
lean_ctor_set(v___x_1559_, 0, v___x_1558_);
lean_ctor_set_uint8(v___x_1559_, sizeof(void*)*1, v___x_1557_);
if (v_isShared_1556_ == 0)
{
lean_ctor_set(v___x_1555_, 1, v_a_1550_);
lean_ctor_set(v___x_1555_, 0, v___x_1559_);
v___x_1561_ = v___x_1555_;
goto v_reusejp_1560_;
}
else
{
lean_object* v_reuseFailAlloc_1563_; 
v_reuseFailAlloc_1563_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1563_, 0, v___x_1559_);
lean_ctor_set(v_reuseFailAlloc_1563_, 1, v_a_1550_);
v___x_1561_ = v_reuseFailAlloc_1563_;
goto v_reusejp_1560_;
}
v_reusejp_1560_:
{
v_a_1549_ = v_tail_1553_;
v_a_1550_ = v___x_1561_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__0(lean_object* v_a_1565_, lean_object* v_a_1566_){
_start:
{
if (lean_obj_tag(v_a_1565_) == 0)
{
lean_object* v___x_1567_; 
v___x_1567_ = l_List_reverse___redArg(v_a_1566_);
return v___x_1567_;
}
else
{
lean_object* v_head_1568_; lean_object* v_tail_1569_; lean_object* v___x_1571_; uint8_t v_isShared_1572_; uint8_t v_isSharedCheck_1580_; 
v_head_1568_ = lean_ctor_get(v_a_1565_, 0);
v_tail_1569_ = lean_ctor_get(v_a_1565_, 1);
v_isSharedCheck_1580_ = !lean_is_exclusive(v_a_1565_);
if (v_isSharedCheck_1580_ == 0)
{
v___x_1571_ = v_a_1565_;
v_isShared_1572_ = v_isSharedCheck_1580_;
goto v_resetjp_1570_;
}
else
{
lean_inc(v_tail_1569_);
lean_inc(v_head_1568_);
lean_dec(v_a_1565_);
v___x_1571_ = lean_box(0);
v_isShared_1572_ = v_isSharedCheck_1580_;
goto v_resetjp_1570_;
}
v_resetjp_1570_:
{
uint8_t v___x_1573_; lean_object* v___x_1574_; lean_object* v___x_1575_; lean_object* v___x_1577_; 
v___x_1573_ = 0;
v___x_1574_ = lean_nat_to_int(v_head_1568_);
v___x_1575_ = lean_alloc_ctor(0, 1, 1);
lean_ctor_set(v___x_1575_, 0, v___x_1574_);
lean_ctor_set_uint8(v___x_1575_, sizeof(void*)*1, v___x_1573_);
if (v_isShared_1572_ == 0)
{
lean_ctor_set(v___x_1571_, 1, v_a_1566_);
lean_ctor_set(v___x_1571_, 0, v___x_1575_);
v___x_1577_ = v___x_1571_;
goto v_reusejp_1576_;
}
else
{
lean_object* v_reuseFailAlloc_1579_; 
v_reuseFailAlloc_1579_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1579_, 0, v___x_1575_);
lean_ctor_set(v_reuseFailAlloc_1579_, 1, v_a_1566_);
v___x_1577_ = v_reuseFailAlloc_1579_;
goto v_reusejp_1576_;
}
v_reusejp_1576_:
{
lean_object* v___x_1578_; 
v___x_1578_ = lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__0_spec__0(v_tail_1569_, v___x_1577_);
return v___x_1578_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__1_spec__2(lean_object* v_a_1581_, lean_object* v_a_1582_){
_start:
{
if (lean_obj_tag(v_a_1581_) == 0)
{
lean_object* v___x_1583_; 
v___x_1583_ = l_List_reverse___redArg(v_a_1582_);
return v___x_1583_;
}
else
{
lean_object* v_head_1584_; lean_object* v_tail_1585_; lean_object* v___x_1587_; uint8_t v_isShared_1588_; uint8_t v_isSharedCheck_1596_; 
v_head_1584_ = lean_ctor_get(v_a_1581_, 0);
v_tail_1585_ = lean_ctor_get(v_a_1581_, 1);
v_isSharedCheck_1596_ = !lean_is_exclusive(v_a_1581_);
if (v_isSharedCheck_1596_ == 0)
{
v___x_1587_ = v_a_1581_;
v_isShared_1588_ = v_isSharedCheck_1596_;
goto v_resetjp_1586_;
}
else
{
lean_inc(v_tail_1585_);
lean_inc(v_head_1584_);
lean_dec(v_a_1581_);
v___x_1587_ = lean_box(0);
v_isShared_1588_ = v_isSharedCheck_1596_;
goto v_resetjp_1586_;
}
v_resetjp_1586_:
{
uint8_t v___x_1589_; lean_object* v___x_1590_; lean_object* v___x_1591_; lean_object* v___x_1593_; 
v___x_1589_ = 1;
v___x_1590_ = lean_nat_to_int(v_head_1584_);
v___x_1591_ = lean_alloc_ctor(0, 1, 1);
lean_ctor_set(v___x_1591_, 0, v___x_1590_);
lean_ctor_set_uint8(v___x_1591_, sizeof(void*)*1, v___x_1589_);
if (v_isShared_1588_ == 0)
{
lean_ctor_set(v___x_1587_, 1, v_a_1582_);
lean_ctor_set(v___x_1587_, 0, v___x_1591_);
v___x_1593_ = v___x_1587_;
goto v_reusejp_1592_;
}
else
{
lean_object* v_reuseFailAlloc_1595_; 
v_reuseFailAlloc_1595_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1595_, 0, v___x_1591_);
lean_ctor_set(v_reuseFailAlloc_1595_, 1, v_a_1582_);
v___x_1593_ = v_reuseFailAlloc_1595_;
goto v_reusejp_1592_;
}
v_reusejp_1592_:
{
v_a_1581_ = v_tail_1585_;
v_a_1582_ = v___x_1593_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__1(lean_object* v_a_1597_, lean_object* v_a_1598_){
_start:
{
if (lean_obj_tag(v_a_1597_) == 0)
{
lean_object* v___x_1599_; 
v___x_1599_ = l_List_reverse___redArg(v_a_1598_);
return v___x_1599_;
}
else
{
lean_object* v_head_1600_; lean_object* v_tail_1601_; lean_object* v___x_1603_; uint8_t v_isShared_1604_; uint8_t v_isSharedCheck_1612_; 
v_head_1600_ = lean_ctor_get(v_a_1597_, 0);
v_tail_1601_ = lean_ctor_get(v_a_1597_, 1);
v_isSharedCheck_1612_ = !lean_is_exclusive(v_a_1597_);
if (v_isSharedCheck_1612_ == 0)
{
v___x_1603_ = v_a_1597_;
v_isShared_1604_ = v_isSharedCheck_1612_;
goto v_resetjp_1602_;
}
else
{
lean_inc(v_tail_1601_);
lean_inc(v_head_1600_);
lean_dec(v_a_1597_);
v___x_1603_ = lean_box(0);
v_isShared_1604_ = v_isSharedCheck_1612_;
goto v_resetjp_1602_;
}
v_resetjp_1602_:
{
uint8_t v___x_1605_; lean_object* v___x_1606_; lean_object* v___x_1607_; lean_object* v___x_1609_; 
v___x_1605_ = 1;
v___x_1606_ = lean_nat_to_int(v_head_1600_);
v___x_1607_ = lean_alloc_ctor(0, 1, 1);
lean_ctor_set(v___x_1607_, 0, v___x_1606_);
lean_ctor_set_uint8(v___x_1607_, sizeof(void*)*1, v___x_1605_);
if (v_isShared_1604_ == 0)
{
lean_ctor_set(v___x_1603_, 1, v_a_1598_);
lean_ctor_set(v___x_1603_, 0, v___x_1607_);
v___x_1609_ = v___x_1603_;
goto v_reusejp_1608_;
}
else
{
lean_object* v_reuseFailAlloc_1611_; 
v_reuseFailAlloc_1611_ = lean_alloc_ctor(1, 2, 0);
lean_ctor_set(v_reuseFailAlloc_1611_, 0, v___x_1607_);
lean_ctor_set(v_reuseFailAlloc_1611_, 1, v_a_1598_);
v___x_1609_ = v_reuseFailAlloc_1611_;
goto v_reusejp_1608_;
}
v_reusejp_1608_:
{
lean_object* v___x_1610_; 
v___x_1610_ = lp_SqPack_List_mapTR_loop___at___00List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__1_spec__2(v_tail_1601_, v___x_1609_);
return v___x_1610_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_axes(uint8_t v_scaled_1613_, lean_object* v_cells_1614_, lean_object* v_last_1615_){
_start:
{
if (v_scaled_1613_ == 0)
{
lean_object* v___x_1616_; lean_object* v___x_1617_; lean_object* v___x_1618_; 
lean_dec(v_last_1615_);
v___x_1616_ = l_List_range(v_cells_1614_);
v___x_1617_ = lean_box(0);
v___x_1618_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__0(v___x_1616_, v___x_1617_);
return v___x_1618_;
}
else
{
lean_object* v___x_1619_; lean_object* v___x_1620_; lean_object* v___x_1621_; lean_object* v___x_1622_; lean_object* v___x_1623_; lean_object* v___x_1624_; lean_object* v___x_1625_; lean_object* v___x_1626_; 
lean_dec(v_cells_1614_);
v___x_1619_ = lean_unsigned_to_nat(1u);
v___x_1620_ = lean_nat_add(v_last_1615_, v___x_1619_);
v___x_1621_ = l_List_range(v___x_1620_);
v___x_1622_ = lean_box(0);
v___x_1623_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__1(v___x_1621_, v___x_1622_);
v___x_1624_ = l_List_range(v_last_1615_);
v___x_1625_ = lp_SqPack_List_mapTR_loop___at___00SqPack_O1_Tangent_axes_spec__2(v___x_1624_, v___x_1622_);
v___x_1626_ = l_List_appendTR___redArg(v___x_1623_, v___x_1625_);
return v___x_1626_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_axes___boxed(lean_object* v_scaled_1627_, lean_object* v_cells_1628_, lean_object* v_last_1629_){
_start:
{
uint8_t v_scaled_boxed_1630_; lean_object* v_res_1631_; 
v_scaled_boxed_1630_ = lean_unbox(v_scaled_1627_);
v_res_1631_ = lp_SqPack_SqPack_O1_Tangent_axes(v_scaled_boxed_1630_, v_cells_1628_, v_last_1629_);
return v_res_1631_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Axis_start___closed__0(void){
_start:
{
lean_object* v___x_1632_; lean_object* v___x_1633_; lean_object* v___x_1634_; 
v___x_1632_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2);
v___x_1633_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0, &lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Turn_ok___closed__0);
v___x_1634_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_1634_, 0, v___x_1633_);
lean_ctor_set(v___x_1634_, 1, v___x_1632_);
return v___x_1634_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start(lean_object* v_A_1635_, lean_object* v_edge_1636_){
_start:
{
uint8_t v_kind_1637_; 
v_kind_1637_ = lean_ctor_get_uint8(v_A_1635_, sizeof(void*)*1);
switch(v_kind_1637_)
{
case 0:
{
lean_object* v_base_1638_; lean_object* v___x_1639_; lean_object* v___x_1640_; lean_object* v___x_1641_; lean_object* v___x_1642_; 
lean_dec(v_edge_1636_);
v_base_1638_ = lean_ctor_get(v_A_1635_, 0);
v___x_1639_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__2);
v___x_1640_ = lean_int_mul(v_base_1638_, v___x_1639_);
v___x_1641_ = lean_int_add(v___x_1640_, v___x_1639_);
v___x_1642_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_1642_, 0, v___x_1640_);
lean_ctor_set(v___x_1642_, 1, v___x_1641_);
return v___x_1642_;
}
case 1:
{
lean_object* v___x_1643_; lean_object* v___x_1644_; 
v___x_1643_ = lean_int_neg(v_edge_1636_);
v___x_1644_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_1644_, 0, v___x_1643_);
lean_ctor_set(v___x_1644_, 1, v_edge_1636_);
return v___x_1644_;
}
default: 
{
lean_object* v___x_1645_; 
lean_dec(v_edge_1636_);
v___x_1645_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_start___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_start___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_start___closed__0);
return v___x_1645_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Axis_start___boxed(lean_object* v_A_1646_, lean_object* v_edge_1647_){
_start:
{
lean_object* v_res_1648_; 
v_res_1648_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_A_1646_, v_edge_1647_);
lean_dec_ref(v_A_1646_);
return v_res_1648_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Board_task_spec__0_spec__0(lean_object* v_p_1649_, lean_object* v_k_1650_, lean_object* v_val_1651_, lean_object* v_b_1652_, lean_object* v_x_1653_){
_start:
{
if (lean_obj_tag(v_x_1653_) == 0)
{
uint8_t v___x_1654_; 
lean_dec_ref(v_b_1652_);
lean_dec_ref(v_val_1651_);
lean_dec_ref(v_p_1649_);
v___x_1654_ = 1;
return v___x_1654_;
}
else
{
lean_object* v_head_1655_; lean_object* v_tail_1656_; lean_object* v_edge_1657_; lean_object* v_fuel_1658_; lean_object* v___x_1659_; lean_object* v___x_1660_; lean_object* v___x_1661_; lean_object* v___x_1662_; lean_object* v___x_1663_; lean_object* v___x_1664_; lean_object* v___x_1665_; lean_object* v___x_1666_; lean_object* v___x_1667_; uint8_t v___x_1668_; 
v_head_1655_ = lean_ctor_get(v_x_1653_, 0);
lean_inc(v_head_1655_);
v_tail_1656_ = lean_ctor_get(v_x_1653_, 1);
lean_inc(v_tail_1656_);
lean_dec_ref_known(v_x_1653_, 2);
v_edge_1657_ = lean_ctor_get(v_p_1649_, 0);
v_fuel_1658_ = lean_ctor_get(v_p_1649_, 2);
v___x_1659_ = lean_unsigned_to_nat(1048576u);
v___x_1660_ = lean_nat_mul(v_k_1650_, v___x_1659_);
v___x_1661_ = lean_nat_to_int(v___x_1660_);
v___x_1662_ = lean_unsigned_to_nat(1u);
v___x_1663_ = lean_nat_add(v_k_1650_, v___x_1662_);
v___x_1664_ = lean_nat_mul(v___x_1663_, v___x_1659_);
lean_dec(v___x_1663_);
v___x_1665_ = lean_nat_to_int(v___x_1664_);
lean_inc_n(v_edge_1657_, 2);
v___x_1666_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_1651_, v_edge_1657_);
v___x_1667_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_head_1655_, v_edge_1657_);
lean_inc(v_fuel_1658_);
lean_inc_ref(v_val_1651_);
lean_inc_ref(v_b_1652_);
v___x_1668_ = lp_SqPack_SqPack_O1_Tangent_Board_solve(v_b_1652_, v_edge_1657_, v_val_1651_, v_head_1655_, v_fuel_1658_, v___x_1661_, v___x_1665_, v___x_1666_, v___x_1667_);
if (v___x_1668_ == 0)
{
lean_dec(v_tail_1656_);
lean_dec_ref(v_b_1652_);
lean_dec_ref(v_val_1651_);
lean_dec_ref(v_p_1649_);
return v___x_1668_;
}
else
{
v_x_1653_ = v_tail_1656_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Board_task_spec__0_spec__0___boxed(lean_object* v_p_1670_, lean_object* v_k_1671_, lean_object* v_val_1672_, lean_object* v_b_1673_, lean_object* v_x_1674_){
_start:
{
uint8_t v_res_1675_; lean_object* v_r_1676_; 
v_res_1675_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Board_task_spec__0_spec__0(v_p_1670_, v_k_1671_, v_val_1672_, v_b_1673_, v_x_1674_);
lean_dec(v_k_1671_);
v_r_1676_ = lean_box(v_res_1675_);
return v_r_1676_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_task_spec__0(lean_object* v_p_1677_, lean_object* v_k_1678_, lean_object* v_val_1679_, lean_object* v_b_1680_, lean_object* v_x_1681_){
_start:
{
if (lean_obj_tag(v_x_1681_) == 0)
{
uint8_t v___x_1682_; 
lean_dec_ref(v_b_1680_);
lean_dec_ref(v_val_1679_);
lean_dec_ref(v_p_1677_);
v___x_1682_ = 1;
return v___x_1682_;
}
else
{
lean_object* v_head_1683_; lean_object* v_tail_1684_; lean_object* v_edge_1685_; lean_object* v_fuel_1686_; lean_object* v___x_1687_; lean_object* v___x_1688_; lean_object* v___x_1689_; lean_object* v___x_1690_; lean_object* v___x_1691_; lean_object* v___x_1692_; lean_object* v___x_1693_; lean_object* v___x_1694_; lean_object* v___x_1695_; uint8_t v___x_1696_; 
v_head_1683_ = lean_ctor_get(v_x_1681_, 0);
lean_inc(v_head_1683_);
v_tail_1684_ = lean_ctor_get(v_x_1681_, 1);
lean_inc(v_tail_1684_);
lean_dec_ref_known(v_x_1681_, 2);
v_edge_1685_ = lean_ctor_get(v_p_1677_, 0);
v_fuel_1686_ = lean_ctor_get(v_p_1677_, 2);
v___x_1687_ = lean_unsigned_to_nat(1048576u);
v___x_1688_ = lean_nat_mul(v_k_1678_, v___x_1687_);
v___x_1689_ = lean_nat_to_int(v___x_1688_);
v___x_1690_ = lean_unsigned_to_nat(1u);
v___x_1691_ = lean_nat_add(v_k_1678_, v___x_1690_);
v___x_1692_ = lean_nat_mul(v___x_1691_, v___x_1687_);
lean_dec(v___x_1691_);
v___x_1693_ = lean_nat_to_int(v___x_1692_);
lean_inc_n(v_edge_1685_, 2);
v___x_1694_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_val_1679_, v_edge_1685_);
v___x_1695_ = lp_SqPack_SqPack_O1_Tangent_Axis_start(v_head_1683_, v_edge_1685_);
lean_inc(v_fuel_1686_);
lean_inc_ref(v_val_1679_);
lean_inc_ref(v_b_1680_);
v___x_1696_ = lp_SqPack_SqPack_O1_Tangent_Board_solve(v_b_1680_, v_edge_1685_, v_val_1679_, v_head_1683_, v_fuel_1686_, v___x_1689_, v___x_1693_, v___x_1694_, v___x_1695_);
if (v___x_1696_ == 0)
{
lean_dec(v_tail_1684_);
lean_dec_ref(v_b_1680_);
lean_dec_ref(v_val_1679_);
lean_dec_ref(v_p_1677_);
return v___x_1696_;
}
else
{
uint8_t v___x_1697_; 
v___x_1697_ = lp_SqPack_List_all___at___00List_all___at___00SqPack_O1_Tangent_Board_task_spec__0_spec__0(v_p_1677_, v_k_1678_, v_val_1679_, v_b_1680_, v_tail_1684_);
return v___x_1697_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_task_spec__0___boxed(lean_object* v_p_1698_, lean_object* v_k_1699_, lean_object* v_val_1700_, lean_object* v_b_1701_, lean_object* v_x_1702_){
_start:
{
uint8_t v_res_1703_; lean_object* v_r_1704_; 
v_res_1703_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_task_spec__0(v_p_1698_, v_k_1699_, v_val_1700_, v_b_1701_, v_x_1702_);
lean_dec(v_k_1699_);
v_r_1704_ = lean_box(v_res_1703_);
return v_r_1704_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_task(lean_object* v_b_1705_, lean_object* v_p_1706_, lean_object* v_k_1707_, lean_object* v_i_1708_){
_start:
{
lean_object* v_scaled_1709_; lean_object* v_P_1710_; lean_object* v_w_1711_; lean_object* v_B_1712_; uint8_t v___x_1713_; lean_object* v___x_1714_; lean_object* v___x_1715_; lean_object* v___x_1716_; lean_object* v___x_1717_; lean_object* v___x_1718_; lean_object* v___x_1719_; 
v_scaled_1709_ = lean_ctor_get(v_p_1706_, 1);
v_P_1710_ = lean_ctor_get(v_b_1705_, 0);
v_w_1711_ = lean_ctor_get(v_b_1705_, 1);
v_B_1712_ = lean_ctor_get(v_b_1705_, 2);
v___x_1713_ = lean_nat_dec_lt(v_k_1707_, v_scaled_1709_);
v___x_1714_ = lean_unsigned_to_nat(1u);
v___x_1715_ = lean_nat_shiftr(v_P_1710_, v___x_1714_);
v___x_1716_ = lean_nat_mul(v___x_1715_, v_w_1711_);
v___x_1717_ = lean_nat_sub(v___x_1716_, v___x_1715_);
lean_dec(v___x_1715_);
v___x_1718_ = lp_SqPack_SqPack_O1_Tangent_axes(v___x_1713_, v___x_1716_, v___x_1717_);
v___x_1719_ = l_List_get_x3fInternal___redArg(v___x_1718_, v_i_1708_);
lean_dec(v___x_1718_);
if (lean_obj_tag(v___x_1719_) == 0)
{
uint8_t v___x_1720_; 
lean_dec_ref(v_p_1706_);
lean_dec_ref(v_b_1705_);
v___x_1720_ = 1;
return v___x_1720_;
}
else
{
lean_object* v_val_1721_; lean_object* v___x_1722_; lean_object* v___x_1723_; lean_object* v___x_1724_; uint8_t v___x_1725_; 
v_val_1721_ = lean_ctor_get(v___x_1719_, 0);
lean_inc(v_val_1721_);
lean_dec_ref_known(v___x_1719_, 1);
v___x_1722_ = lean_nat_mul(v_P_1710_, v_B_1712_);
v___x_1723_ = lean_nat_sub(v___x_1722_, v_P_1710_);
v___x_1724_ = lp_SqPack_SqPack_O1_Tangent_axes(v___x_1713_, v___x_1722_, v___x_1723_);
v___x_1725_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_task_spec__0(v_p_1706_, v_k_1707_, v_val_1721_, v_b_1705_, v___x_1724_);
return v___x_1725_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_task___boxed(lean_object* v_b_1726_, lean_object* v_p_1727_, lean_object* v_k_1728_, lean_object* v_i_1729_){
_start:
{
uint8_t v_res_1730_; lean_object* v_r_1731_; 
v_res_1730_ = lp_SqPack_SqPack_O1_Tangent_Board_task(v_b_1726_, v_p_1727_, v_k_1728_, v_i_1729_);
lean_dec(v_k_1728_);
v_r_1731_ = lean_box(v_res_1730_);
return v_r_1731_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_part_spec__0(lean_object* v_R_1732_, lean_object* v_r_1733_, lean_object* v___x_1734_, lean_object* v_b_1735_, lean_object* v_p_1736_, lean_object* v_x_1737_){
_start:
{
if (lean_obj_tag(v_x_1737_) == 0)
{
uint8_t v___x_1738_; 
lean_dec_ref(v_p_1736_);
lean_dec_ref(v_b_1735_);
v___x_1738_ = 1;
return v___x_1738_;
}
else
{
lean_object* v_head_1739_; lean_object* v_tail_1740_; lean_object* v___x_1741_; lean_object* v___x_1742_; lean_object* v___x_1743_; lean_object* v___x_1744_; uint8_t v___x_1745_; 
v_head_1739_ = lean_ctor_get(v_x_1737_, 0);
v_tail_1740_ = lean_ctor_get(v_x_1737_, 1);
v___x_1741_ = lean_unsigned_to_nat(256u);
v___x_1742_ = lean_nat_mul(v_head_1739_, v_R_1732_);
v___x_1743_ = lean_nat_add(v___x_1742_, v_r_1733_);
lean_dec(v___x_1742_);
v___x_1744_ = lean_nat_div(v___x_1743_, v___x_1734_);
v___x_1745_ = lean_nat_dec_le(v___x_1741_, v___x_1744_);
if (v___x_1745_ == 0)
{
lean_object* v___x_1746_; uint8_t v___x_1747_; 
v___x_1746_ = lean_nat_mod(v___x_1743_, v___x_1734_);
lean_dec(v___x_1743_);
lean_inc_ref(v_p_1736_);
lean_inc_ref(v_b_1735_);
v___x_1747_ = lp_SqPack_SqPack_O1_Tangent_Board_task(v_b_1735_, v_p_1736_, v___x_1744_, v___x_1746_);
lean_dec(v___x_1744_);
if (v___x_1747_ == 0)
{
lean_dec_ref(v_p_1736_);
lean_dec_ref(v_b_1735_);
return v___x_1747_;
}
else
{
v_x_1737_ = v_tail_1740_;
goto _start;
}
}
else
{
lean_dec(v___x_1744_);
lean_dec(v___x_1743_);
v_x_1737_ = v_tail_1740_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_part_spec__0___boxed(lean_object* v_R_1750_, lean_object* v_r_1751_, lean_object* v___x_1752_, lean_object* v_b_1753_, lean_object* v_p_1754_, lean_object* v_x_1755_){
_start:
{
uint8_t v_res_1756_; lean_object* v_r_1757_; 
v_res_1756_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_part_spec__0(v_R_1750_, v_r_1751_, v___x_1752_, v_b_1753_, v_p_1754_, v_x_1755_);
lean_dec(v_x_1755_);
lean_dec(v___x_1752_);
lean_dec(v_r_1751_);
lean_dec(v_R_1750_);
v_r_1757_ = lean_box(v_res_1756_);
return v_r_1757_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_part(lean_object* v_b_1758_, lean_object* v_p_1759_, lean_object* v_R_1760_, lean_object* v_r_1761_){
_start:
{
lean_object* v_P_1762_; lean_object* v_w_1763_; lean_object* v___x_1764_; lean_object* v___x_1765_; lean_object* v___x_1766_; lean_object* v___x_1767_; lean_object* v___x_1768_; lean_object* v___x_1769_; lean_object* v___x_1770_; lean_object* v___x_1771_; uint8_t v___x_1772_; 
v_P_1762_ = lean_ctor_get(v_b_1758_, 0);
v_w_1763_ = lean_ctor_get(v_b_1758_, 1);
v___x_1764_ = lean_unsigned_to_nat(256u);
v___x_1765_ = lean_nat_mul(v_P_1762_, v_w_1763_);
v___x_1766_ = lean_unsigned_to_nat(1u);
v___x_1767_ = lean_nat_add(v___x_1765_, v___x_1766_);
lean_dec(v___x_1765_);
v___x_1768_ = lean_nat_mul(v___x_1764_, v___x_1767_);
v___x_1769_ = lean_nat_div(v___x_1768_, v_R_1760_);
lean_dec(v___x_1768_);
v___x_1770_ = lean_nat_add(v___x_1769_, v___x_1766_);
lean_dec(v___x_1769_);
v___x_1771_ = l_List_range(v___x_1770_);
v___x_1772_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_part_spec__0(v_R_1760_, v_r_1761_, v___x_1767_, v_b_1758_, v_p_1759_, v___x_1771_);
lean_dec(v___x_1771_);
lean_dec(v___x_1767_);
return v___x_1772_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_part___boxed(lean_object* v_b_1773_, lean_object* v_p_1774_, lean_object* v_R_1775_, lean_object* v_r_1776_){
_start:
{
uint8_t v_res_1777_; lean_object* v_r_1778_; 
v_res_1777_ = lp_SqPack_SqPack_O1_Tangent_Board_part(v_b_1773_, v_p_1774_, v_R_1775_, v_r_1776_);
lean_dec(v_r_1776_);
lean_dec(v_R_1775_);
v_r_1778_ = lean_box(v_res_1777_);
return v_r_1778_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_total(lean_object* v_f_1779_, lean_object* v_x_1780_){
_start:
{
lean_object* v_zero_1781_; uint8_t v_isZero_1782_; 
v_zero_1781_ = lean_unsigned_to_nat(0u);
v_isZero_1782_ = lean_nat_dec_eq(v_x_1780_, v_zero_1781_);
if (v_isZero_1782_ == 1)
{
lean_dec_ref(v_f_1779_);
return v_zero_1781_;
}
else
{
lean_object* v_one_1783_; lean_object* v_n_1784_; lean_object* v___x_1785_; lean_object* v___x_1786_; lean_object* v___x_1787_; 
v_one_1783_ = lean_unsigned_to_nat(1u);
v_n_1784_ = lean_nat_sub(v_x_1780_, v_one_1783_);
lean_inc_ref(v_f_1779_);
v___x_1785_ = lp_SqPack_SqPack_O1_Tangent_total(v_f_1779_, v_n_1784_);
v___x_1786_ = lean_apply_1(v_f_1779_, v_n_1784_);
v___x_1787_ = lean_nat_add(v___x_1785_, v___x_1786_);
lean_dec(v___x_1786_);
lean_dec(v___x_1785_);
return v___x_1787_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_total___boxed(lean_object* v_f_1788_, lean_object* v_x_1789_){
_start:
{
lean_object* v_res_1790_; 
v_res_1790_ = lp_SqPack_SqPack_O1_Tangent_total(v_f_1788_, v_x_1789_);
lean_dec(v_x_1789_);
return v_res_1790_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__2(lean_object* v_b_1791_, lean_object* v___x_1792_, lean_object* v_j_1793_, lean_object* v___x_1794_, lean_object* v_x_1795_){
_start:
{
if (lean_obj_tag(v_x_1795_) == 0)
{
uint8_t v___x_1796_; 
v___x_1796_ = 1;
return v___x_1796_;
}
else
{
lean_object* v_head_1797_; lean_object* v_tail_1798_; lean_object* v_H_1799_; lean_object* v___x_1800_; lean_object* v___x_1801_; lean_object* v___x_1802_; lean_object* v___x_1803_; lean_object* v___x_1804_; uint8_t v___x_1805_; 
v_head_1797_ = lean_ctor_get(v_x_1795_, 0);
v_tail_1798_ = lean_ctor_get(v_x_1795_, 1);
v_H_1799_ = lean_ctor_get(v_b_1791_, 5);
v___x_1800_ = lean_unsigned_to_nat(1u);
v___x_1801_ = lean_nat_sub(v___x_1792_, v___x_1800_);
v___x_1802_ = lean_nat_sub(v___x_1801_, v_head_1797_);
lean_dec(v___x_1801_);
v___x_1803_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_H_1799_, v_j_1793_, v___x_1802_);
lean_dec(v___x_1802_);
v___x_1804_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_H_1799_, v_j_1793_, v_head_1797_);
v___x_1805_ = lean_nat_dec_eq(v___x_1803_, v___x_1804_);
lean_dec(v___x_1803_);
if (v___x_1805_ == 0)
{
lean_dec(v___x_1804_);
return v___x_1805_;
}
else
{
lean_object* v___x_1806_; lean_object* v___x_1807_; uint8_t v___x_1808_; 
v___x_1806_ = lean_nat_sub(v___x_1794_, v_j_1793_);
v___x_1807_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_H_1799_, v___x_1806_, v_head_1797_);
lean_dec(v___x_1806_);
v___x_1808_ = lean_nat_dec_eq(v___x_1807_, v___x_1804_);
lean_dec(v___x_1804_);
lean_dec(v___x_1807_);
if (v___x_1808_ == 0)
{
return v___x_1808_;
}
else
{
v_x_1795_ = v_tail_1798_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__2___boxed(lean_object* v_b_1810_, lean_object* v___x_1811_, lean_object* v_j_1812_, lean_object* v___x_1813_, lean_object* v_x_1814_){
_start:
{
uint8_t v_res_1815_; lean_object* v_r_1816_; 
v_res_1815_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__2(v_b_1810_, v___x_1811_, v_j_1812_, v___x_1813_, v_x_1814_);
lean_dec(v_x_1814_);
lean_dec(v___x_1813_);
lean_dec(v_j_1812_);
lean_dec(v___x_1811_);
lean_dec_ref(v_b_1810_);
v_r_1816_ = lean_box(v_res_1815_);
return v_r_1816_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__3(lean_object* v_b_1817_, lean_object* v___x_1818_, lean_object* v___x_1819_, lean_object* v_x_1820_){
_start:
{
if (lean_obj_tag(v_x_1820_) == 0)
{
uint8_t v___x_1821_; 
v___x_1821_ = 1;
return v___x_1821_;
}
else
{
lean_object* v_head_1822_; lean_object* v_tail_1823_; lean_object* v_w_1824_; lean_object* v___x_1825_; lean_object* v___x_1826_; uint8_t v___x_1827_; 
v_head_1822_ = lean_ctor_get(v_x_1820_, 0);
v_tail_1823_ = lean_ctor_get(v_x_1820_, 1);
v_w_1824_ = lean_ctor_get(v_b_1817_, 1);
v___x_1825_ = lean_nat_mul(v___x_1818_, v_w_1824_);
lean_inc(v___x_1825_);
v___x_1826_ = l_List_range(v___x_1825_);
v___x_1827_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__2(v_b_1817_, v___x_1825_, v_head_1822_, v___x_1819_, v___x_1826_);
lean_dec(v___x_1826_);
lean_dec(v___x_1825_);
if (v___x_1827_ == 0)
{
return v___x_1827_;
}
else
{
v_x_1820_ = v_tail_1823_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__3___boxed(lean_object* v_b_1829_, lean_object* v___x_1830_, lean_object* v___x_1831_, lean_object* v_x_1832_){
_start:
{
uint8_t v_res_1833_; lean_object* v_r_1834_; 
v_res_1833_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__3(v_b_1829_, v___x_1830_, v___x_1831_, v_x_1832_);
lean_dec(v_x_1832_);
lean_dec(v___x_1831_);
lean_dec(v___x_1830_);
lean_dec_ref(v_b_1829_);
v_r_1834_ = lean_box(v_res_1833_);
return v_r_1834_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__0(lean_object* v_b_1835_, lean_object* v___x_1836_, lean_object* v_i_1837_, lean_object* v___x_1838_, lean_object* v_x_1839_){
_start:
{
if (lean_obj_tag(v_x_1839_) == 0)
{
uint8_t v___x_1840_; 
v___x_1840_ = 1;
return v___x_1840_;
}
else
{
lean_object* v_head_1841_; lean_object* v_tail_1842_; lean_object* v_V_1843_; lean_object* v___x_1844_; lean_object* v___x_1845_; lean_object* v___x_1846_; uint8_t v___x_1847_; 
v_head_1841_ = lean_ctor_get(v_x_1839_, 0);
v_tail_1842_ = lean_ctor_get(v_x_1839_, 1);
v_V_1843_ = lean_ctor_get(v_b_1835_, 4);
v___x_1844_ = lean_nat_sub(v___x_1836_, v_i_1837_);
v___x_1845_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_V_1843_, v___x_1844_, v_head_1841_);
lean_dec(v___x_1844_);
v___x_1846_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_V_1843_, v_i_1837_, v_head_1841_);
v___x_1847_ = lean_nat_dec_eq(v___x_1845_, v___x_1846_);
lean_dec(v___x_1845_);
if (v___x_1847_ == 0)
{
lean_dec(v___x_1846_);
return v___x_1847_;
}
else
{
lean_object* v___x_1848_; lean_object* v___x_1849_; lean_object* v___x_1850_; lean_object* v___x_1851_; uint8_t v___x_1852_; 
v___x_1848_ = lean_unsigned_to_nat(1u);
v___x_1849_ = lean_nat_sub(v___x_1838_, v___x_1848_);
v___x_1850_ = lean_nat_sub(v___x_1849_, v_head_1841_);
lean_dec(v___x_1849_);
v___x_1851_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_V_1843_, v_i_1837_, v___x_1850_);
lean_dec(v___x_1850_);
v___x_1852_ = lean_nat_dec_eq(v___x_1851_, v___x_1846_);
lean_dec(v___x_1846_);
lean_dec(v___x_1851_);
if (v___x_1852_ == 0)
{
return v___x_1852_;
}
else
{
v_x_1839_ = v_tail_1842_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__0___boxed(lean_object* v_b_1854_, lean_object* v___x_1855_, lean_object* v_i_1856_, lean_object* v___x_1857_, lean_object* v_x_1858_){
_start:
{
uint8_t v_res_1859_; lean_object* v_r_1860_; 
v_res_1859_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__0(v_b_1854_, v___x_1855_, v_i_1856_, v___x_1857_, v_x_1858_);
lean_dec(v_x_1858_);
lean_dec(v___x_1857_);
lean_dec(v_i_1856_);
lean_dec(v___x_1855_);
lean_dec_ref(v_b_1854_);
v_r_1860_ = lean_box(v_res_1859_);
return v_r_1860_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__1(lean_object* v_b_1861_, lean_object* v___x_1862_, lean_object* v___x_1863_, lean_object* v_x_1864_){
_start:
{
if (lean_obj_tag(v_x_1864_) == 0)
{
uint8_t v___x_1865_; 
v___x_1865_ = 1;
return v___x_1865_;
}
else
{
lean_object* v_head_1866_; lean_object* v_tail_1867_; lean_object* v_B_1868_; lean_object* v___x_1869_; lean_object* v___x_1870_; uint8_t v___x_1871_; 
v_head_1866_ = lean_ctor_get(v_x_1864_, 0);
v_tail_1867_ = lean_ctor_get(v_x_1864_, 1);
v_B_1868_ = lean_ctor_get(v_b_1861_, 2);
v___x_1869_ = lean_nat_mul(v___x_1862_, v_B_1868_);
lean_inc(v___x_1869_);
v___x_1870_ = l_List_range(v___x_1869_);
v___x_1871_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__0(v_b_1861_, v___x_1863_, v_head_1866_, v___x_1869_, v___x_1870_);
lean_dec(v___x_1870_);
lean_dec(v___x_1869_);
if (v___x_1871_ == 0)
{
return v___x_1871_;
}
else
{
v_x_1864_ = v_tail_1867_;
goto _start;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__1___boxed(lean_object* v_b_1873_, lean_object* v___x_1874_, lean_object* v___x_1875_, lean_object* v_x_1876_){
_start:
{
uint8_t v_res_1877_; lean_object* v_r_1878_; 
v_res_1877_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__1(v_b_1873_, v___x_1874_, v___x_1875_, v_x_1876_);
lean_dec(v_x_1876_);
lean_dec(v___x_1875_);
lean_dec(v___x_1874_);
lean_dec_ref(v_b_1873_);
v_r_1878_ = lean_box(v_res_1877_);
return v_r_1878_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_mirrored(lean_object* v_b_1879_){
_start:
{
lean_object* v_P_1880_; lean_object* v_w_1881_; lean_object* v_B_1882_; lean_object* v___x_1883_; lean_object* v___x_1884_; lean_object* v___x_1885_; lean_object* v___x_1886_; uint8_t v___x_1887_; 
v_P_1880_ = lean_ctor_get(v_b_1879_, 0);
v_w_1881_ = lean_ctor_get(v_b_1879_, 1);
v_B_1882_ = lean_ctor_get(v_b_1879_, 2);
v___x_1883_ = lean_nat_mul(v_P_1880_, v_w_1881_);
v___x_1884_ = lean_unsigned_to_nat(1u);
v___x_1885_ = lean_nat_add(v___x_1883_, v___x_1884_);
v___x_1886_ = l_List_range(v___x_1885_);
v___x_1887_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__1(v_b_1879_, v_P_1880_, v___x_1883_, v___x_1886_);
lean_dec(v___x_1886_);
lean_dec(v___x_1883_);
if (v___x_1887_ == 0)
{
return v___x_1887_;
}
else
{
lean_object* v___x_1888_; lean_object* v___x_1889_; lean_object* v___x_1890_; uint8_t v___x_1891_; 
v___x_1888_ = lean_nat_mul(v_P_1880_, v_B_1882_);
v___x_1889_ = lean_nat_add(v___x_1888_, v___x_1884_);
v___x_1890_ = l_List_range(v___x_1889_);
v___x_1891_ = lp_SqPack_List_all___at___00SqPack_O1_Tangent_Board_mirrored_spec__3(v_b_1879_, v_P_1880_, v___x_1888_, v___x_1890_);
lean_dec(v___x_1890_);
lean_dec(v___x_1888_);
return v___x_1891_;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_mirrored___boxed(lean_object* v_b_1892_){
_start:
{
uint8_t v_res_1893_; lean_object* v_r_1894_; 
v_res_1893_ = lp_SqPack_SqPack_O1_Tangent_Board_mirrored(v_b_1892_);
lean_dec_ref(v_b_1892_);
v_r_1894_ = lean_box(v_res_1893_);
return v_r_1894_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__0(lean_object* v_V_1895_, lean_object* v_i_1896_, lean_object* v_k_1897_){
_start:
{
lean_object* v___x_1898_; 
v___x_1898_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_V_1895_, v_i_1896_, v_k_1897_);
return v___x_1898_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__0___boxed(lean_object* v_V_1899_, lean_object* v_i_1900_, lean_object* v_k_1901_){
_start:
{
lean_object* v_res_1902_; 
v_res_1902_ = lp_SqPack_SqPack_O1_Tangent_Board_light___lam__0(v_V_1899_, v_i_1900_, v_k_1901_);
lean_dec(v_k_1901_);
lean_dec(v_i_1900_);
lean_dec_ref(v_V_1899_);
return v_res_1902_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__1(lean_object* v_V_1903_, lean_object* v_P_1904_, lean_object* v_B_1905_, lean_object* v_i_1906_){
_start:
{
lean_object* v___f_1907_; lean_object* v___x_1908_; lean_object* v___x_1909_; 
v___f_1907_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Board_light___lam__0___boxed), 3, 2);
lean_closure_set(v___f_1907_, 0, v_V_1903_);
lean_closure_set(v___f_1907_, 1, v_i_1906_);
v___x_1908_ = lean_nat_mul(v_P_1904_, v_B_1905_);
v___x_1909_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1907_, v___x_1908_);
lean_dec(v___x_1908_);
return v___x_1909_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__1___boxed(lean_object* v_V_1910_, lean_object* v_P_1911_, lean_object* v_B_1912_, lean_object* v_i_1913_){
_start:
{
lean_object* v_res_1914_; 
v_res_1914_ = lp_SqPack_SqPack_O1_Tangent_Board_light___lam__1(v_V_1910_, v_P_1911_, v_B_1912_, v_i_1913_);
lean_dec(v_B_1912_);
lean_dec(v_P_1911_);
return v_res_1914_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__2(lean_object* v_H_1915_, lean_object* v_j_1916_, lean_object* v_k_1917_){
_start:
{
lean_object* v___x_1918_; 
v___x_1918_ = lp_SqPack_SqPack_O1_Tangent_Lines_mass(v_H_1915_, v_j_1916_, v_k_1917_);
return v___x_1918_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__2___boxed(lean_object* v_H_1919_, lean_object* v_j_1920_, lean_object* v_k_1921_){
_start:
{
lean_object* v_res_1922_; 
v_res_1922_ = lp_SqPack_SqPack_O1_Tangent_Board_light___lam__2(v_H_1919_, v_j_1920_, v_k_1921_);
lean_dec(v_k_1921_);
lean_dec(v_j_1920_);
lean_dec_ref(v_H_1919_);
return v_res_1922_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__3(lean_object* v_H_1923_, lean_object* v___x_1924_, lean_object* v_j_1925_){
_start:
{
lean_object* v___f_1926_; lean_object* v___x_1927_; 
v___f_1926_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Board_light___lam__2___boxed), 3, 2);
lean_closure_set(v___f_1926_, 0, v_H_1923_);
lean_closure_set(v___f_1926_, 1, v_j_1925_);
v___x_1927_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1926_, v___x_1924_);
return v___x_1927_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___lam__3___boxed(lean_object* v_H_1928_, lean_object* v___x_1929_, lean_object* v_j_1930_){
_start:
{
lean_object* v_res_1931_; 
v_res_1931_ = lp_SqPack_SqPack_O1_Tangent_Board_light___lam__3(v_H_1928_, v___x_1929_, v_j_1930_);
lean_dec(v___x_1929_);
return v_res_1931_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_light(lean_object* v_b_1932_, lean_object* v_d_1933_){
_start:
{
lean_object* v_P_1934_; lean_object* v_w_1935_; lean_object* v_B_1936_; lean_object* v_one_1937_; lean_object* v_V_1938_; lean_object* v_H_1939_; lean_object* v___f_1940_; lean_object* v___x_1941_; lean_object* v___f_1942_; lean_object* v___x_1943_; lean_object* v___x_1944_; lean_object* v___x_1945_; lean_object* v___x_1946_; lean_object* v___x_1947_; lean_object* v___x_1948_; lean_object* v___x_1949_; lean_object* v___x_1950_; lean_object* v___x_1951_; lean_object* v___x_1952_; uint8_t v___x_1953_; 
v_P_1934_ = lean_ctor_get(v_b_1932_, 0);
lean_inc_n(v_P_1934_, 2);
v_w_1935_ = lean_ctor_get(v_b_1932_, 1);
lean_inc(v_w_1935_);
v_B_1936_ = lean_ctor_get(v_b_1932_, 2);
lean_inc_n(v_B_1936_, 2);
v_one_1937_ = lean_ctor_get(v_b_1932_, 3);
lean_inc(v_one_1937_);
v_V_1938_ = lean_ctor_get(v_b_1932_, 4);
lean_inc_ref(v_V_1938_);
v_H_1939_ = lean_ctor_get(v_b_1932_, 5);
lean_inc_ref(v_H_1939_);
lean_dec_ref(v_b_1932_);
v___f_1940_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Board_light___lam__1___boxed), 4, 3);
lean_closure_set(v___f_1940_, 0, v_V_1938_);
lean_closure_set(v___f_1940_, 1, v_P_1934_);
lean_closure_set(v___f_1940_, 2, v_B_1936_);
v___x_1941_ = lean_nat_mul(v_P_1934_, v_w_1935_);
lean_inc(v___x_1941_);
v___f_1942_ = lean_alloc_closure((void*)(lp_SqPack_SqPack_O1_Tangent_Board_light___lam__3___boxed), 3, 2);
lean_closure_set(v___f_1942_, 0, v_H_1939_);
lean_closure_set(v___f_1942_, 1, v___x_1941_);
v___x_1943_ = lean_unsigned_to_nat(1u);
v___x_1944_ = lean_nat_add(v___x_1941_, v___x_1943_);
lean_dec(v___x_1941_);
v___x_1945_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1940_, v___x_1944_);
lean_dec(v___x_1944_);
v___x_1946_ = lean_nat_mul(v_P_1934_, v_B_1936_);
lean_dec(v_P_1934_);
v___x_1947_ = lean_nat_add(v___x_1946_, v___x_1943_);
lean_dec(v___x_1946_);
v___x_1948_ = lp_SqPack_SqPack_O1_Tangent_total(v___f_1942_, v___x_1947_);
lean_dec(v___x_1947_);
v___x_1949_ = lean_nat_add(v___x_1945_, v___x_1948_);
lean_dec(v___x_1948_);
lean_dec(v___x_1945_);
v___x_1950_ = lean_nat_mul(v_w_1935_, v_B_1936_);
lean_dec(v_B_1936_);
lean_dec(v_w_1935_);
v___x_1951_ = lean_nat_sub(v___x_1950_, v_d_1933_);
lean_dec(v___x_1950_);
v___x_1952_ = lean_nat_mul(v___x_1951_, v_one_1937_);
lean_dec(v_one_1937_);
lean_dec(v___x_1951_);
v___x_1953_ = lean_nat_dec_lt(v___x_1949_, v___x_1952_);
lean_dec(v___x_1952_);
lean_dec(v___x_1949_);
return v___x_1953_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_light___boxed(lean_object* v_b_1954_, lean_object* v_d_1955_){
_start:
{
uint8_t v_res_1956_; lean_object* v_r_1957_; 
v_res_1956_ = lp_SqPack_SqPack_O1_Tangent_Board_light(v_b_1954_, v_d_1955_);
lean_dec(v_d_1955_);
v_r_1957_ = lean_box(v_res_1956_);
return v_r_1957_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__0(void){
_start:
{
lean_object* v___x_1958_; lean_object* v___x_1959_; 
v___x_1958_ = lean_unsigned_to_nat(128u);
v___x_1959_ = lean_nat_to_int(v___x_1958_);
return v___x_1959_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__1(void){
_start:
{
lean_object* v___x_1960_; lean_object* v___x_1961_; 
v___x_1960_ = lean_unsigned_to_nat(512u);
v___x_1961_ = lean_nat_to_int(v___x_1960_);
return v___x_1961_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__2(void){
_start:
{
lean_object* v___x_1962_; lean_object* v___x_1963_; 
v___x_1962_ = lean_unsigned_to_nat(256u);
v___x_1963_ = lean_nat_to_int(v___x_1962_);
return v___x_1963_;
}
}
static lean_object* _init_lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__3(void){
_start:
{
lean_object* v___x_1964_; lean_object* v___x_1965_; 
v___x_1964_ = lean_unsigned_to_nat(33554432u);
v___x_1965_ = lean_nat_to_int(v___x_1964_);
return v___x_1965_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Plan_fits(lean_object* v_p_1966_, lean_object* v_h_1967_){
_start:
{
lean_object* v_edge_1968_; lean_object* v_scaled_1969_; lean_object* v___x_1970_; uint8_t v___x_1971_; 
v_edge_1968_ = lean_ctor_get(v_p_1966_, 0);
lean_inc(v_edge_1968_);
v_scaled_1969_ = lean_ctor_get(v_p_1966_, 1);
lean_inc(v_scaled_1969_);
lean_dec_ref(v_p_1966_);
v___x_1970_ = lean_unsigned_to_nat(1u);
v___x_1971_ = lean_nat_dec_le(v___x_1970_, v_scaled_1969_);
if (v___x_1971_ == 0)
{
lean_dec(v_scaled_1969_);
lean_dec(v_edge_1968_);
return v___x_1971_;
}
else
{
lean_object* v___x_1972_; lean_object* v___x_1973_; lean_object* v___x_1974_; lean_object* v___x_1975_; lean_object* v___x_1976_; lean_object* v___x_1977_; uint8_t v___x_1978_; 
v___x_1972_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__0, &lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__0);
v___x_1973_ = lean_int_mul(v___x_1972_, v_h_1967_);
v___x_1974_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__1, &lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__1_once, _init_lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__1);
v___x_1975_ = lean_nat_to_int(v_scaled_1969_);
v___x_1976_ = lean_int_add(v___x_1974_, v___x_1975_);
v___x_1977_ = lean_int_mul(v___x_1973_, v___x_1976_);
lean_dec(v___x_1976_);
lean_dec(v___x_1973_);
v___x_1978_ = lean_int_dec_le(v___x_1977_, v_edge_1968_);
lean_dec(v___x_1977_);
if (v___x_1978_ == 0)
{
lean_dec(v___x_1975_);
lean_dec(v_edge_1968_);
return v___x_1978_;
}
else
{
lean_object* v___x_1979_; lean_object* v___x_1980_; lean_object* v___x_1981_; lean_object* v___x_1982_; lean_object* v___x_1983_; lean_object* v___x_1984_; lean_object* v___x_1985_; lean_object* v___x_1986_; lean_object* v___x_1987_; lean_object* v___x_1988_; lean_object* v___x_1989_; lean_object* v___x_1990_; lean_object* v___x_1991_; uint8_t v___x_1992_; 
v___x_1979_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6, &lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6_once, _init_lp_SqPack_SqPack_O1_Tangent_instReprKind_repr___closed__6);
v___x_1980_ = lean_int_mul(v___x_1979_, v_edge_1968_);
lean_dec(v_edge_1968_);
v___x_1981_ = lean_int_mul(v___x_1980_, v___x_1975_);
lean_dec(v___x_1980_);
v___x_1982_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0, &lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0_once, _init_lp_SqPack_SqPack_O1_Tangent_Axis_span___closed__0);
v___x_1983_ = lean_int_mul(v___x_1982_, v_h_1967_);
v___x_1984_ = lean_int_mul(v___x_1983_, v___x_1975_);
lean_dec(v___x_1983_);
v___x_1985_ = lean_int_add(v___x_1981_, v___x_1984_);
lean_dec(v___x_1984_);
lean_dec(v___x_1981_);
v___x_1986_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__2, &lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__2_once, _init_lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__2);
v___x_1987_ = lean_int_mul(v___x_1986_, v_h_1967_);
v___x_1988_ = lean_int_mul(v___x_1975_, v___x_1975_);
lean_dec(v___x_1975_);
v___x_1989_ = lean_int_mul(v___x_1987_, v___x_1988_);
lean_dec(v___x_1988_);
lean_dec(v___x_1987_);
v___x_1990_ = lean_int_add(v___x_1985_, v___x_1989_);
lean_dec(v___x_1989_);
lean_dec(v___x_1985_);
v___x_1991_ = lean_obj_once(&lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__3, &lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__3_once, _init_lp_SqPack_SqPack_O1_Tangent_Plan_fits___closed__3);
v___x_1992_ = lean_int_dec_le(v___x_1990_, v___x_1991_);
lean_dec(v___x_1990_);
return v___x_1992_;
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_fits___boxed(lean_object* v_p_1993_, lean_object* v_h_1994_){
_start:
{
uint8_t v_res_1995_; lean_object* v_r_1996_; 
v_res_1995_ = lp_SqPack_SqPack_O1_Tangent_Plan_fits(v_p_1993_, v_h_1994_);
lean_dec(v_h_1994_);
v_r_1996_ = lean_box(v_res_1995_);
return v_r_1996_;
}
}
LEAN_EXPORT uint8_t lp_SqPack_SqPack_O1_Tangent_Board_ready(lean_object* v_b_1997_, lean_object* v_p_1998_, lean_object* v_d_1999_){
_start:
{
uint8_t v___x_2000_; 
lean_inc_ref(v_b_1997_);
v___x_2000_ = lp_SqPack_SqPack_O1_Tangent_Board_shape(v_b_1997_);
if (v___x_2000_ == 0)
{
lean_dec_ref(v_p_1998_);
lean_dec_ref(v_b_1997_);
return v___x_2000_;
}
else
{
uint8_t v___x_2001_; 
v___x_2001_ = lp_SqPack_SqPack_O1_Tangent_Board_mirrored(v_b_1997_);
if (v___x_2001_ == 0)
{
lean_dec_ref(v_p_1998_);
lean_dec_ref(v_b_1997_);
return v___x_2001_;
}
else
{
uint8_t v___x_2002_; 
lean_inc_ref(v_b_1997_);
v___x_2002_ = lp_SqPack_SqPack_O1_Tangent_Board_light(v_b_1997_, v_d_1999_);
if (v___x_2002_ == 0)
{
lean_dec_ref(v_p_1998_);
lean_dec_ref(v_b_1997_);
return v___x_2002_;
}
else
{
lean_object* v___x_2003_; uint8_t v___x_2004_; 
v___x_2003_ = lp_SqPack_SqPack_O1_Tangent_Board_half(v_b_1997_);
lean_dec_ref(v_b_1997_);
v___x_2004_ = lp_SqPack_SqPack_O1_Tangent_Plan_fits(v_p_1998_, v___x_2003_);
lean_dec(v___x_2003_);
return v___x_2004_;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_ready___boxed(lean_object* v_b_2005_, lean_object* v_p_2006_, lean_object* v_d_2007_){
_start:
{
uint8_t v_res_2008_; lean_object* v_r_2009_; 
v_res_2008_ = lp_SqPack_SqPack_O1_Tangent_Board_ready(v_b_2005_, v_p_2006_, v_d_2007_);
lean_dec(v_d_2007_);
v_r_2009_ = lean_box(v_res_2008_);
return v_r_2009_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___redArg(lean_object* v___y_2010_, lean_object* v_half_2011_, lean_object* v___x_2012_, lean_object* v_ticks_2013_, lean_object* v_range_2014_, lean_object* v_b_2015_, lean_object* v_i_2016_){
_start:
{
lean_object* v_stop_2017_; lean_object* v_step_2018_; uint8_t v___x_2019_; 
v_stop_2017_ = lean_ctor_get(v_range_2014_, 1);
v_step_2018_ = lean_ctor_get(v_range_2014_, 2);
v___x_2019_ = lean_nat_dec_lt(v_i_2016_, v_stop_2017_);
if (v___x_2019_ == 0)
{
lean_dec(v_i_2016_);
return v_b_2015_;
}
else
{
lean_object* v_snd_2020_; lean_object* v_snd_2021_; lean_object* v_fst_2022_; lean_object* v___x_2024_; uint8_t v_isShared_2025_; uint8_t v_isSharedCheck_2068_; 
v_snd_2020_ = lean_ctor_get(v_b_2015_, 1);
lean_inc(v_snd_2020_);
v_snd_2021_ = lean_ctor_get(v_snd_2020_, 1);
lean_inc(v_snd_2021_);
v_fst_2022_ = lean_ctor_get(v_b_2015_, 0);
v_isSharedCheck_2068_ = !lean_is_exclusive(v_b_2015_);
if (v_isSharedCheck_2068_ == 0)
{
lean_object* v_unused_2069_; 
v_unused_2069_ = lean_ctor_get(v_b_2015_, 1);
lean_dec(v_unused_2069_);
v___x_2024_ = v_b_2015_;
v_isShared_2025_ = v_isSharedCheck_2068_;
goto v_resetjp_2023_;
}
else
{
lean_inc(v_fst_2022_);
lean_dec(v_b_2015_);
v___x_2024_ = lean_box(0);
v_isShared_2025_ = v_isSharedCheck_2068_;
goto v_resetjp_2023_;
}
v_resetjp_2023_:
{
lean_object* v_fst_2026_; lean_object* v___x_2028_; uint8_t v_isShared_2029_; uint8_t v_isSharedCheck_2066_; 
v_fst_2026_ = lean_ctor_get(v_snd_2020_, 0);
v_isSharedCheck_2066_ = !lean_is_exclusive(v_snd_2020_);
if (v_isSharedCheck_2066_ == 0)
{
lean_object* v_unused_2067_; 
v_unused_2067_ = lean_ctor_get(v_snd_2020_, 1);
lean_dec(v_unused_2067_);
v___x_2028_ = v_snd_2020_;
v_isShared_2029_ = v_isSharedCheck_2066_;
goto v_resetjp_2027_;
}
else
{
lean_inc(v_fst_2026_);
lean_dec(v_snd_2020_);
v___x_2028_ = lean_box(0);
v_isShared_2029_ = v_isSharedCheck_2066_;
goto v_resetjp_2027_;
}
v_resetjp_2027_:
{
lean_object* v_fst_2030_; lean_object* v_snd_2031_; lean_object* v___x_2033_; uint8_t v_isShared_2034_; uint8_t v_isSharedCheck_2065_; 
v_fst_2030_ = lean_ctor_get(v_snd_2021_, 0);
v_snd_2031_ = lean_ctor_get(v_snd_2021_, 1);
v_isSharedCheck_2065_ = !lean_is_exclusive(v_snd_2021_);
if (v_isSharedCheck_2065_ == 0)
{
v___x_2033_ = v_snd_2021_;
v_isShared_2034_ = v_isSharedCheck_2065_;
goto v_resetjp_2032_;
}
else
{
lean_inc(v_snd_2031_);
lean_inc(v_fst_2030_);
lean_dec(v_snd_2021_);
v___x_2033_ = lean_box(0);
v_isShared_2034_ = v_isSharedCheck_2065_;
goto v_resetjp_2032_;
}
v_resetjp_2032_:
{
lean_object* v___y_2036_; lean_object* v_a_2053_; lean_object* v___x_2054_; lean_object* v___x_2055_; lean_object* v___y_2057_; lean_object* v___x_2062_; lean_object* v___x_2063_; uint8_t v___x_2064_; 
v_a_2053_ = lean_unsigned_to_nat(0u);
v___x_2054_ = lean_unsigned_to_nat(1u);
v___x_2055_ = lean_nat_mul(v___y_2010_, v_half_2011_);
v___x_2062_ = lean_nat_sub(v_ticks_2013_, v___x_2054_);
v___x_2063_ = lean_nat_sub(v___x_2062_, v_i_2016_);
lean_dec(v___x_2062_);
v___x_2064_ = lean_nat_dec_le(v_i_2016_, v___x_2063_);
if (v___x_2064_ == 0)
{
v___y_2057_ = v___x_2063_;
goto v___jp_2056_;
}
else
{
lean_dec(v___x_2063_);
lean_inc(v_i_2016_);
v___y_2057_ = v_i_2016_;
goto v___jp_2056_;
}
v___jp_2035_:
{
lean_object* v___x_2037_; lean_object* v___x_2038_; lean_object* v___x_2039_; lean_object* v___x_2040_; lean_object* v___x_2041_; lean_object* v___x_2043_; 
v___x_2037_ = lean_nat_add(v_fst_2030_, v___y_2036_);
lean_dec(v_fst_2030_);
v___x_2038_ = lean_nat_mul(v_i_2016_, v___y_2036_);
v___x_2039_ = lean_nat_add(v_snd_2031_, v___x_2038_);
lean_dec(v___x_2038_);
lean_dec(v_snd_2031_);
lean_inc(v___x_2037_);
v___x_2040_ = lean_array_push(v_fst_2022_, v___x_2037_);
lean_inc(v___x_2039_);
v___x_2041_ = lean_array_push(v_fst_2026_, v___x_2039_);
if (v_isShared_2034_ == 0)
{
lean_ctor_set(v___x_2033_, 1, v___x_2039_);
lean_ctor_set(v___x_2033_, 0, v___x_2037_);
v___x_2043_ = v___x_2033_;
goto v_reusejp_2042_;
}
else
{
lean_object* v_reuseFailAlloc_2052_; 
v_reuseFailAlloc_2052_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2052_, 0, v___x_2037_);
lean_ctor_set(v_reuseFailAlloc_2052_, 1, v___x_2039_);
v___x_2043_ = v_reuseFailAlloc_2052_;
goto v_reusejp_2042_;
}
v_reusejp_2042_:
{
lean_object* v___x_2045_; 
if (v_isShared_2029_ == 0)
{
lean_ctor_set(v___x_2028_, 1, v___x_2043_);
lean_ctor_set(v___x_2028_, 0, v___x_2041_);
v___x_2045_ = v___x_2028_;
goto v_reusejp_2044_;
}
else
{
lean_object* v_reuseFailAlloc_2051_; 
v_reuseFailAlloc_2051_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2051_, 0, v___x_2041_);
lean_ctor_set(v_reuseFailAlloc_2051_, 1, v___x_2043_);
v___x_2045_ = v_reuseFailAlloc_2051_;
goto v_reusejp_2044_;
}
v_reusejp_2044_:
{
lean_object* v___x_2047_; 
if (v_isShared_2025_ == 0)
{
lean_ctor_set(v___x_2024_, 1, v___x_2045_);
lean_ctor_set(v___x_2024_, 0, v___x_2040_);
v___x_2047_ = v___x_2024_;
goto v_reusejp_2046_;
}
else
{
lean_object* v_reuseFailAlloc_2050_; 
v_reuseFailAlloc_2050_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2050_, 0, v___x_2040_);
lean_ctor_set(v_reuseFailAlloc_2050_, 1, v___x_2045_);
v___x_2047_ = v_reuseFailAlloc_2050_;
goto v_reusejp_2046_;
}
v_reusejp_2046_:
{
lean_object* v___x_2048_; 
v___x_2048_ = lean_nat_add(v_i_2016_, v_step_2018_);
lean_dec(v_i_2016_);
v_b_2015_ = v___x_2047_;
v_i_2016_ = v___x_2048_;
goto _start;
}
}
}
}
v___jp_2056_:
{
lean_object* v___x_2058_; lean_object* v___x_2059_; uint8_t v___x_2060_; 
v___x_2058_ = lean_nat_add(v___x_2055_, v___y_2057_);
lean_dec(v___y_2057_);
lean_dec(v___x_2055_);
v___x_2059_ = lean_array_get_size(v___x_2012_);
v___x_2060_ = lean_nat_dec_lt(v___x_2058_, v___x_2059_);
if (v___x_2060_ == 0)
{
lean_dec(v___x_2058_);
v___y_2036_ = v_a_2053_;
goto v___jp_2035_;
}
else
{
lean_object* v___x_2061_; 
v___x_2061_ = lean_array_fget_borrowed(v___x_2012_, v___x_2058_);
lean_dec(v___x_2058_);
v___y_2036_ = v___x_2061_;
goto v___jp_2035_;
}
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___redArg___boxed(lean_object* v___y_2070_, lean_object* v_half_2071_, lean_object* v___x_2072_, lean_object* v_ticks_2073_, lean_object* v_range_2074_, lean_object* v_b_2075_, lean_object* v_i_2076_){
_start:
{
lean_object* v_res_2077_; 
v_res_2077_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___redArg(v___y_2070_, v_half_2071_, v___x_2072_, v_ticks_2073_, v_range_2074_, v_b_2075_, v_i_2076_);
lean_dec_ref(v_range_2074_);
lean_dec(v_ticks_2073_);
lean_dec_ref(v___x_2072_);
lean_dec(v_half_2071_);
lean_dec(v___y_2070_);
return v_res_2077_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg(lean_object* v_ticks_2080_, lean_object* v_half_2081_, lean_object* v___x_2082_, lean_object* v_count_2083_, lean_object* v_range_2084_, lean_object* v_b_2085_, lean_object* v_i_2086_){
_start:
{
lean_object* v_stop_2087_; lean_object* v_step_2088_; uint8_t v___x_2089_; 
v_stop_2087_ = lean_ctor_get(v_range_2084_, 1);
v_step_2088_ = lean_ctor_get(v_range_2084_, 2);
v___x_2089_ = lean_nat_dec_lt(v_i_2086_, v_stop_2087_);
if (v___x_2089_ == 0)
{
lean_dec(v_i_2086_);
lean_dec(v_ticks_2080_);
return v_b_2085_;
}
else
{
lean_object* v_fst_2090_; lean_object* v_snd_2091_; lean_object* v___x_2093_; uint8_t v_isShared_2094_; uint8_t v_isSharedCheck_2124_; 
v_fst_2090_ = lean_ctor_get(v_b_2085_, 0);
v_snd_2091_ = lean_ctor_get(v_b_2085_, 1);
v_isSharedCheck_2124_ = !lean_is_exclusive(v_b_2085_);
if (v_isSharedCheck_2124_ == 0)
{
v___x_2093_ = v_b_2085_;
v_isShared_2094_ = v_isSharedCheck_2124_;
goto v_resetjp_2092_;
}
else
{
lean_inc(v_snd_2091_);
lean_inc(v_fst_2090_);
lean_dec(v_b_2085_);
v___x_2093_ = lean_box(0);
v_isShared_2094_ = v_isSharedCheck_2124_;
goto v_resetjp_2092_;
}
v_resetjp_2092_:
{
lean_object* v_a_2095_; lean_object* v___x_2096_; lean_object* v___y_2098_; lean_object* v___x_2121_; lean_object* v___x_2122_; uint8_t v___x_2123_; 
v_a_2095_ = lean_unsigned_to_nat(0u);
v___x_2096_ = lean_unsigned_to_nat(1u);
v___x_2121_ = lean_nat_sub(v_count_2083_, v___x_2096_);
v___x_2122_ = lean_nat_sub(v___x_2121_, v_i_2086_);
lean_dec(v___x_2121_);
v___x_2123_ = lean_nat_dec_le(v_i_2086_, v___x_2122_);
if (v___x_2123_ == 0)
{
v___y_2098_ = v___x_2122_;
goto v___jp_2097_;
}
else
{
lean_dec(v___x_2122_);
lean_inc(v_i_2086_);
v___y_2098_ = v_i_2086_;
goto v___jp_2097_;
}
v___jp_2097_:
{
lean_object* v___x_2099_; lean_object* v___x_2100_; lean_object* v___x_2101_; lean_object* v___x_2102_; lean_object* v___x_2104_; 
v___x_2099_ = lean_array_push(v_fst_2090_, v_a_2095_);
v___x_2100_ = lean_array_push(v_snd_2091_, v_a_2095_);
lean_inc(v_ticks_2080_);
v___x_2101_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_2101_, 0, v_a_2095_);
lean_ctor_set(v___x_2101_, 1, v_ticks_2080_);
lean_ctor_set(v___x_2101_, 2, v___x_2096_);
v___x_2102_ = ((lean_object*)(lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg___closed__0));
if (v_isShared_2094_ == 0)
{
lean_ctor_set(v___x_2093_, 1, v___x_2102_);
lean_ctor_set(v___x_2093_, 0, v___x_2100_);
v___x_2104_ = v___x_2093_;
goto v_reusejp_2103_;
}
else
{
lean_object* v_reuseFailAlloc_2120_; 
v_reuseFailAlloc_2120_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2120_, 0, v___x_2100_);
lean_ctor_set(v_reuseFailAlloc_2120_, 1, v___x_2102_);
v___x_2104_ = v_reuseFailAlloc_2120_;
goto v_reusejp_2103_;
}
v_reusejp_2103_:
{
lean_object* v___x_2105_; lean_object* v___x_2106_; lean_object* v_snd_2107_; lean_object* v_fst_2108_; lean_object* v_fst_2109_; lean_object* v___x_2111_; uint8_t v_isShared_2112_; uint8_t v_isSharedCheck_2118_; 
v___x_2105_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_2105_, 0, v___x_2099_);
lean_ctor_set(v___x_2105_, 1, v___x_2104_);
v___x_2106_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___redArg(v___y_2098_, v_half_2081_, v___x_2082_, v_ticks_2080_, v___x_2101_, v___x_2105_, v_a_2095_);
lean_dec_ref_known(v___x_2101_, 3);
lean_dec(v___y_2098_);
v_snd_2107_ = lean_ctor_get(v___x_2106_, 1);
lean_inc(v_snd_2107_);
v_fst_2108_ = lean_ctor_get(v___x_2106_, 0);
lean_inc(v_fst_2108_);
lean_dec_ref(v___x_2106_);
v_fst_2109_ = lean_ctor_get(v_snd_2107_, 0);
v_isSharedCheck_2118_ = !lean_is_exclusive(v_snd_2107_);
if (v_isSharedCheck_2118_ == 0)
{
lean_object* v_unused_2119_; 
v_unused_2119_ = lean_ctor_get(v_snd_2107_, 1);
lean_dec(v_unused_2119_);
v___x_2111_ = v_snd_2107_;
v_isShared_2112_ = v_isSharedCheck_2118_;
goto v_resetjp_2110_;
}
else
{
lean_inc(v_fst_2109_);
lean_dec(v_snd_2107_);
v___x_2111_ = lean_box(0);
v_isShared_2112_ = v_isSharedCheck_2118_;
goto v_resetjp_2110_;
}
v_resetjp_2110_:
{
lean_object* v___x_2114_; 
if (v_isShared_2112_ == 0)
{
lean_ctor_set(v___x_2111_, 1, v_fst_2109_);
lean_ctor_set(v___x_2111_, 0, v_fst_2108_);
v___x_2114_ = v___x_2111_;
goto v_reusejp_2113_;
}
else
{
lean_object* v_reuseFailAlloc_2117_; 
v_reuseFailAlloc_2117_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2117_, 0, v_fst_2108_);
lean_ctor_set(v_reuseFailAlloc_2117_, 1, v_fst_2109_);
v___x_2114_ = v_reuseFailAlloc_2117_;
goto v_reusejp_2113_;
}
v_reusejp_2113_:
{
lean_object* v___x_2115_; 
v___x_2115_ = lean_nat_add(v_i_2086_, v_step_2088_);
lean_dec(v_i_2086_);
v_b_2085_ = v___x_2114_;
v_i_2086_ = v___x_2115_;
goto _start;
}
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg___boxed(lean_object* v_ticks_2125_, lean_object* v_half_2126_, lean_object* v___x_2127_, lean_object* v_count_2128_, lean_object* v_range_2129_, lean_object* v_b_2130_, lean_object* v_i_2131_){
_start:
{
lean_object* v_res_2132_; 
v_res_2132_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg(v_ticks_2125_, v_half_2126_, v___x_2127_, v_count_2128_, v_range_2129_, v_b_2130_, v_i_2131_);
lean_dec_ref(v_range_2129_);
lean_dec(v_count_2128_);
lean_dec_ref(v___x_2127_);
lean_dec(v_half_2126_);
return v_res_2132_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___redArg(lean_object* v_half_2133_, lean_object* v___x_2134_, lean_object* v_ticks_2135_, lean_object* v_count_2136_, lean_object* v_range_2137_, lean_object* v_b_2138_, lean_object* v_i_2139_){
_start:
{
lean_object* v_stop_2140_; lean_object* v_step_2141_; uint8_t v___x_2142_; 
v_stop_2140_ = lean_ctor_get(v_range_2137_, 1);
v_step_2141_ = lean_ctor_get(v_range_2137_, 2);
v___x_2142_ = lean_nat_dec_lt(v_i_2139_, v_stop_2140_);
if (v___x_2142_ == 0)
{
lean_dec(v_i_2139_);
lean_dec(v_ticks_2135_);
return v_b_2138_;
}
else
{
lean_object* v_fst_2143_; lean_object* v_snd_2144_; lean_object* v___x_2146_; uint8_t v_isShared_2147_; uint8_t v_isSharedCheck_2177_; 
v_fst_2143_ = lean_ctor_get(v_b_2138_, 0);
v_snd_2144_ = lean_ctor_get(v_b_2138_, 1);
v_isSharedCheck_2177_ = !lean_is_exclusive(v_b_2138_);
if (v_isSharedCheck_2177_ == 0)
{
v___x_2146_ = v_b_2138_;
v_isShared_2147_ = v_isSharedCheck_2177_;
goto v_resetjp_2145_;
}
else
{
lean_inc(v_snd_2144_);
lean_inc(v_fst_2143_);
lean_dec(v_b_2138_);
v___x_2146_ = lean_box(0);
v_isShared_2147_ = v_isSharedCheck_2177_;
goto v_resetjp_2145_;
}
v_resetjp_2145_:
{
lean_object* v_a_2148_; lean_object* v___x_2149_; lean_object* v___y_2151_; lean_object* v___x_2174_; lean_object* v___x_2175_; uint8_t v___x_2176_; 
v_a_2148_ = lean_unsigned_to_nat(0u);
v___x_2149_ = lean_unsigned_to_nat(1u);
v___x_2174_ = lean_nat_sub(v_count_2136_, v___x_2149_);
v___x_2175_ = lean_nat_sub(v___x_2174_, v_i_2139_);
lean_dec(v___x_2174_);
v___x_2176_ = lean_nat_dec_le(v_i_2139_, v___x_2175_);
if (v___x_2176_ == 0)
{
v___y_2151_ = v___x_2175_;
goto v___jp_2150_;
}
else
{
lean_dec(v___x_2175_);
lean_inc(v_i_2139_);
v___y_2151_ = v_i_2139_;
goto v___jp_2150_;
}
v___jp_2150_:
{
lean_object* v___x_2152_; lean_object* v___x_2153_; lean_object* v___x_2154_; lean_object* v___x_2155_; lean_object* v___x_2157_; 
v___x_2152_ = lean_array_push(v_fst_2143_, v_a_2148_);
v___x_2153_ = lean_array_push(v_snd_2144_, v_a_2148_);
lean_inc(v_ticks_2135_);
v___x_2154_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_2154_, 0, v_a_2148_);
lean_ctor_set(v___x_2154_, 1, v_ticks_2135_);
lean_ctor_set(v___x_2154_, 2, v___x_2149_);
v___x_2155_ = ((lean_object*)(lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg___closed__0));
if (v_isShared_2147_ == 0)
{
lean_ctor_set(v___x_2146_, 1, v___x_2155_);
lean_ctor_set(v___x_2146_, 0, v___x_2153_);
v___x_2157_ = v___x_2146_;
goto v_reusejp_2156_;
}
else
{
lean_object* v_reuseFailAlloc_2173_; 
v_reuseFailAlloc_2173_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2173_, 0, v___x_2153_);
lean_ctor_set(v_reuseFailAlloc_2173_, 1, v___x_2155_);
v___x_2157_ = v_reuseFailAlloc_2173_;
goto v_reusejp_2156_;
}
v_reusejp_2156_:
{
lean_object* v___x_2158_; lean_object* v___x_2159_; lean_object* v_snd_2160_; lean_object* v_fst_2161_; lean_object* v_fst_2162_; lean_object* v___x_2164_; uint8_t v_isShared_2165_; uint8_t v_isSharedCheck_2171_; 
v___x_2158_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_2158_, 0, v___x_2152_);
lean_ctor_set(v___x_2158_, 1, v___x_2157_);
v___x_2159_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___redArg(v___y_2151_, v_half_2133_, v___x_2134_, v_ticks_2135_, v___x_2154_, v___x_2158_, v_a_2148_);
lean_dec_ref_known(v___x_2154_, 3);
lean_dec(v___y_2151_);
v_snd_2160_ = lean_ctor_get(v___x_2159_, 1);
lean_inc(v_snd_2160_);
v_fst_2161_ = lean_ctor_get(v___x_2159_, 0);
lean_inc(v_fst_2161_);
lean_dec_ref(v___x_2159_);
v_fst_2162_ = lean_ctor_get(v_snd_2160_, 0);
v_isSharedCheck_2171_ = !lean_is_exclusive(v_snd_2160_);
if (v_isSharedCheck_2171_ == 0)
{
lean_object* v_unused_2172_; 
v_unused_2172_ = lean_ctor_get(v_snd_2160_, 1);
lean_dec(v_unused_2172_);
v___x_2164_ = v_snd_2160_;
v_isShared_2165_ = v_isSharedCheck_2171_;
goto v_resetjp_2163_;
}
else
{
lean_inc(v_fst_2162_);
lean_dec(v_snd_2160_);
v___x_2164_ = lean_box(0);
v_isShared_2165_ = v_isSharedCheck_2171_;
goto v_resetjp_2163_;
}
v_resetjp_2163_:
{
lean_object* v___x_2167_; 
if (v_isShared_2165_ == 0)
{
lean_ctor_set(v___x_2164_, 1, v_fst_2162_);
lean_ctor_set(v___x_2164_, 0, v_fst_2161_);
v___x_2167_ = v___x_2164_;
goto v_reusejp_2166_;
}
else
{
lean_object* v_reuseFailAlloc_2170_; 
v_reuseFailAlloc_2170_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2170_, 0, v_fst_2161_);
lean_ctor_set(v_reuseFailAlloc_2170_, 1, v_fst_2162_);
v___x_2167_ = v_reuseFailAlloc_2170_;
goto v_reusejp_2166_;
}
v_reusejp_2166_:
{
lean_object* v___x_2168_; lean_object* v___x_2169_; 
v___x_2168_ = lean_nat_add(v_i_2139_, v_step_2141_);
lean_dec(v_i_2139_);
v___x_2169_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg(v_ticks_2135_, v_half_2133_, v___x_2134_, v_count_2136_, v_range_2137_, v___x_2167_, v___x_2168_);
return v___x_2169_;
}
}
}
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___redArg___boxed(lean_object* v_half_2178_, lean_object* v___x_2179_, lean_object* v_ticks_2180_, lean_object* v_count_2181_, lean_object* v_range_2182_, lean_object* v_b_2183_, lean_object* v_i_2184_){
_start:
{
lean_object* v_res_2185_; 
v_res_2185_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___redArg(v_half_2178_, v___x_2179_, v_ticks_2180_, v_count_2181_, v_range_2182_, v_b_2183_, v_i_2184_);
lean_dec_ref(v_range_2182_);
lean_dec(v_count_2181_);
lean_dec_ref(v___x_2179_);
lean_dec(v_half_2178_);
return v_res_2185_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___redArg(lean_object* v_range_2186_, lean_object* v_b_2187_, lean_object* v_i_2188_){
_start:
{
lean_object* v_stop_2189_; lean_object* v_step_2190_; uint8_t v___x_2191_; 
v_stop_2189_ = lean_ctor_get(v_range_2186_, 1);
v_step_2190_ = lean_ctor_get(v_range_2186_, 2);
v___x_2191_ = lean_nat_dec_lt(v_i_2188_, v_stop_2189_);
if (v___x_2191_ == 0)
{
lean_dec(v_i_2188_);
return v_b_2187_;
}
else
{
lean_object* v_fst_2192_; lean_object* v_snd_2193_; lean_object* v___x_2195_; uint8_t v_isShared_2196_; uint8_t v_isSharedCheck_2207_; 
v_fst_2192_ = lean_ctor_get(v_b_2187_, 0);
v_snd_2193_ = lean_ctor_get(v_b_2187_, 1);
v_isSharedCheck_2207_ = !lean_is_exclusive(v_b_2187_);
if (v_isSharedCheck_2207_ == 0)
{
v___x_2195_ = v_b_2187_;
v_isShared_2196_ = v_isSharedCheck_2207_;
goto v_resetjp_2194_;
}
else
{
lean_inc(v_snd_2193_);
lean_inc(v_fst_2192_);
lean_dec(v_b_2187_);
v___x_2195_ = lean_box(0);
v_isShared_2196_ = v_isSharedCheck_2207_;
goto v_resetjp_2194_;
}
v_resetjp_2194_:
{
lean_object* v___x_2197_; lean_object* v___x_2198_; lean_object* v___x_2199_; lean_object* v___x_2200_; lean_object* v___x_2201_; lean_object* v___x_2203_; 
v___x_2197_ = lean_unsigned_to_nat(32u);
v___x_2198_ = lean_cstr_to_nat("4294967296");
v___x_2199_ = lean_nat_mod(v_snd_2193_, v___x_2198_);
v___x_2200_ = lean_array_push(v_fst_2192_, v___x_2199_);
v___x_2201_ = lean_nat_shiftr(v_snd_2193_, v___x_2197_);
lean_dec(v_snd_2193_);
if (v_isShared_2196_ == 0)
{
lean_ctor_set(v___x_2195_, 1, v___x_2201_);
lean_ctor_set(v___x_2195_, 0, v___x_2200_);
v___x_2203_ = v___x_2195_;
goto v_reusejp_2202_;
}
else
{
lean_object* v_reuseFailAlloc_2206_; 
v_reuseFailAlloc_2206_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v_reuseFailAlloc_2206_, 0, v___x_2200_);
lean_ctor_set(v_reuseFailAlloc_2206_, 1, v___x_2201_);
v___x_2203_ = v_reuseFailAlloc_2206_;
goto v_reusejp_2202_;
}
v_reusejp_2202_:
{
lean_object* v___x_2204_; 
v___x_2204_ = lean_nat_add(v_i_2188_, v_step_2190_);
lean_dec(v_i_2188_);
v_b_2187_ = v___x_2203_;
v_i_2188_ = v___x_2204_;
goto _start;
}
}
}
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___redArg___boxed(lean_object* v_range_2208_, lean_object* v_b_2209_, lean_object* v_i_2210_){
_start:
{
lean_object* v_res_2211_; 
v_res_2211_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___redArg(v_range_2208_, v_b_2209_, v_i_2210_);
lean_dec_ref(v_range_2208_);
return v_res_2211_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___redArg(lean_object* v_half_2212_, lean_object* v_skip_2213_, lean_object* v_raw_2214_, lean_object* v_range_2215_, lean_object* v_b_2216_, lean_object* v_i_2217_){
_start:
{
lean_object* v_stop_2218_; lean_object* v_step_2219_; uint8_t v___x_2220_; 
v_stop_2218_ = lean_ctor_get(v_range_2215_, 1);
v_step_2219_ = lean_ctor_get(v_range_2215_, 2);
v___x_2220_ = lean_nat_dec_lt(v_i_2217_, v_stop_2218_);
if (v___x_2220_ == 0)
{
lean_dec(v_i_2217_);
lean_dec(v_half_2212_);
return v_b_2216_;
}
else
{
lean_object* v___x_2221_; lean_object* v_a_2222_; lean_object* v___x_2223_; lean_object* v___x_2224_; lean_object* v___x_2225_; lean_object* v___x_2226_; lean_object* v___x_2227_; lean_object* v___x_2228_; lean_object* v___x_2229_; lean_object* v___x_2230_; lean_object* v___x_2231_; lean_object* v___x_2232_; lean_object* v___x_2233_; lean_object* v___x_2234_; lean_object* v_fst_2235_; lean_object* v___x_2236_; 
v___x_2221_ = lean_unsigned_to_nat(2u);
v_a_2222_ = lean_unsigned_to_nat(0u);
v___x_2223_ = lean_unsigned_to_nat(1u);
v___x_2224_ = lean_unsigned_to_nat(32u);
v___x_2225_ = lean_nat_mul(v_i_2217_, v_half_2212_);
v___x_2226_ = lean_nat_add(v_skip_2213_, v___x_2225_);
lean_dec(v___x_2225_);
v___x_2227_ = lean_nat_mul(v___x_2224_, v___x_2226_);
lean_dec(v___x_2226_);
v___x_2228_ = lean_nat_shiftr(v_raw_2214_, v___x_2227_);
lean_dec(v___x_2227_);
v___x_2229_ = lean_nat_mul(v___x_2224_, v_half_2212_);
v___x_2230_ = lean_nat_pow(v___x_2221_, v___x_2229_);
lean_dec(v___x_2229_);
v___x_2231_ = lean_nat_mod(v___x_2228_, v___x_2230_);
lean_dec(v___x_2230_);
lean_dec(v___x_2228_);
lean_inc(v_half_2212_);
v___x_2232_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_2232_, 0, v_a_2222_);
lean_ctor_set(v___x_2232_, 1, v_half_2212_);
lean_ctor_set(v___x_2232_, 2, v___x_2223_);
v___x_2233_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_2233_, 0, v_b_2216_);
lean_ctor_set(v___x_2233_, 1, v___x_2231_);
v___x_2234_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___redArg(v___x_2232_, v___x_2233_, v_a_2222_);
lean_dec_ref_known(v___x_2232_, 3);
v_fst_2235_ = lean_ctor_get(v___x_2234_, 0);
lean_inc(v_fst_2235_);
lean_dec_ref(v___x_2234_);
v___x_2236_ = lean_nat_add(v_i_2217_, v_step_2219_);
lean_dec(v_i_2217_);
v_b_2216_ = v_fst_2235_;
v_i_2217_ = v___x_2236_;
goto _start;
}
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___redArg___boxed(lean_object* v_half_2238_, lean_object* v_skip_2239_, lean_object* v_raw_2240_, lean_object* v_range_2241_, lean_object* v_b_2242_, lean_object* v_i_2243_){
_start:
{
lean_object* v_res_2244_; 
v_res_2244_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___redArg(v_half_2238_, v_skip_2239_, v_raw_2240_, v_range_2241_, v_b_2242_, v_i_2243_);
lean_dec_ref(v_range_2241_);
lean_dec(v_raw_2240_);
lean_dec(v_skip_2239_);
return v_res_2244_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_ofRaw(lean_object* v_raw_2245_, lean_object* v_skip_2246_, lean_object* v_count_2247_, lean_object* v_ticks_2248_){
_start:
{
lean_object* v___x_2249_; lean_object* v___x_2250_; lean_object* v_half_2251_; lean_object* v___x_2252_; lean_object* v_rows_2253_; lean_object* v___x_2254_; lean_object* v_quarter_2255_; lean_object* v_a_2256_; lean_object* v___x_2257_; lean_object* v___x_2258_; lean_object* v___x_2259_; lean_object* v___x_2260_; lean_object* v___x_2261_; lean_object* v___x_2262_; lean_object* v___x_2263_; lean_object* v_fst_2264_; lean_object* v_snd_2265_; lean_object* v___x_2266_; 
v___x_2249_ = lean_unsigned_to_nat(1u);
v___x_2250_ = lean_nat_add(v_ticks_2248_, v___x_2249_);
v_half_2251_ = lean_nat_shiftr(v___x_2250_, v___x_2249_);
v___x_2252_ = lean_nat_add(v_count_2247_, v___x_2249_);
v_rows_2253_ = lean_nat_shiftr(v___x_2252_, v___x_2249_);
lean_dec(v___x_2252_);
v___x_2254_ = lean_nat_mul(v_rows_2253_, v_half_2251_);
v_quarter_2255_ = lean_mk_empty_array_with_capacity(v___x_2254_);
lean_dec(v___x_2254_);
v_a_2256_ = lean_unsigned_to_nat(0u);
v___x_2257_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_2257_, 0, v_a_2256_);
lean_ctor_set(v___x_2257_, 1, v_rows_2253_);
lean_ctor_set(v___x_2257_, 2, v___x_2249_);
lean_inc(v_half_2251_);
v___x_2258_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___redArg(v_half_2251_, v_skip_2246_, v_raw_2245_, v___x_2257_, v_quarter_2255_, v_a_2256_);
lean_dec_ref_known(v___x_2257_, 3);
v___x_2259_ = lean_nat_mul(v_count_2247_, v___x_2250_);
lean_dec(v___x_2250_);
v___x_2260_ = lean_mk_empty_array_with_capacity(v___x_2259_);
lean_dec(v___x_2259_);
lean_inc(v_count_2247_);
v___x_2261_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_2261_, 0, v_a_2256_);
lean_ctor_set(v___x_2261_, 1, v_count_2247_);
lean_ctor_set(v___x_2261_, 2, v___x_2249_);
lean_inc_ref(v___x_2260_);
v___x_2262_ = lean_alloc_ctor(0, 2, 0);
lean_ctor_set(v___x_2262_, 0, v___x_2260_);
lean_ctor_set(v___x_2262_, 1, v___x_2260_);
lean_inc(v_ticks_2248_);
v___x_2263_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___redArg(v_half_2251_, v___x_2258_, v_ticks_2248_, v_count_2247_, v___x_2261_, v___x_2262_, v_a_2256_);
lean_dec_ref_known(v___x_2261_, 3);
lean_dec_ref(v___x_2258_);
lean_dec(v_half_2251_);
v_fst_2264_ = lean_ctor_get(v___x_2263_, 0);
lean_inc(v_fst_2264_);
v_snd_2265_ = lean_ctor_get(v___x_2263_, 1);
lean_inc(v_snd_2265_);
lean_dec_ref(v___x_2263_);
v___x_2266_ = lean_alloc_ctor(0, 4, 0);
lean_ctor_set(v___x_2266_, 0, v_count_2247_);
lean_ctor_set(v___x_2266_, 1, v_ticks_2248_);
lean_ctor_set(v___x_2266_, 2, v_fst_2264_);
lean_ctor_set(v___x_2266_, 3, v_snd_2265_);
return v___x_2266_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Lines_ofRaw___boxed(lean_object* v_raw_2267_, lean_object* v_skip_2268_, lean_object* v_count_2269_, lean_object* v_ticks_2270_){
_start:
{
lean_object* v_res_2271_; 
v_res_2271_ = lp_SqPack_SqPack_O1_Tangent_Lines_ofRaw(v_raw_2267_, v_skip_2268_, v_count_2269_, v_ticks_2270_);
lean_dec(v_skip_2268_);
lean_dec(v_raw_2267_);
return v_res_2271_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0(lean_object* v_range_2272_, lean_object* v_b_2273_, lean_object* v_i_2274_, lean_object* v_hs_2275_, lean_object* v_hl_2276_){
_start:
{
lean_object* v___x_2277_; 
v___x_2277_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___redArg(v_range_2272_, v_b_2273_, v_i_2274_);
return v___x_2277_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0___boxed(lean_object* v_range_2278_, lean_object* v_b_2279_, lean_object* v_i_2280_, lean_object* v_hs_2281_, lean_object* v_hl_2282_){
_start:
{
lean_object* v_res_2283_; 
v_res_2283_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__0(v_range_2278_, v_b_2279_, v_i_2280_, v_hs_2281_, v_hl_2282_);
lean_dec_ref(v_range_2278_);
return v_res_2283_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1(lean_object* v_half_2284_, lean_object* v_skip_2285_, lean_object* v_raw_2286_, lean_object* v_range_2287_, lean_object* v_b_2288_, lean_object* v_i_2289_, lean_object* v_hs_2290_, lean_object* v_hl_2291_){
_start:
{
lean_object* v___x_2292_; 
v___x_2292_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___redArg(v_half_2284_, v_skip_2285_, v_raw_2286_, v_range_2287_, v_b_2288_, v_i_2289_);
return v___x_2292_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1___boxed(lean_object* v_half_2293_, lean_object* v_skip_2294_, lean_object* v_raw_2295_, lean_object* v_range_2296_, lean_object* v_b_2297_, lean_object* v_i_2298_, lean_object* v_hs_2299_, lean_object* v_hl_2300_){
_start:
{
lean_object* v_res_2301_; 
v_res_2301_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__1(v_half_2293_, v_skip_2294_, v_raw_2295_, v_range_2296_, v_b_2297_, v_i_2298_, v_hs_2299_, v_hl_2300_);
lean_dec_ref(v_range_2296_);
lean_dec(v_raw_2295_);
lean_dec(v_skip_2294_);
return v_res_2301_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2(lean_object* v___y_2302_, lean_object* v_half_2303_, lean_object* v___x_2304_, lean_object* v_ticks_2305_, lean_object* v_range_2306_, lean_object* v_b_2307_, lean_object* v_i_2308_, lean_object* v_hs_2309_, lean_object* v_hl_2310_){
_start:
{
lean_object* v___x_2311_; 
v___x_2311_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___redArg(v___y_2302_, v_half_2303_, v___x_2304_, v_ticks_2305_, v_range_2306_, v_b_2307_, v_i_2308_);
return v___x_2311_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2___boxed(lean_object* v___y_2312_, lean_object* v_half_2313_, lean_object* v___x_2314_, lean_object* v_ticks_2315_, lean_object* v_range_2316_, lean_object* v_b_2317_, lean_object* v_i_2318_, lean_object* v_hs_2319_, lean_object* v_hl_2320_){
_start:
{
lean_object* v_res_2321_; 
v_res_2321_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__2(v___y_2312_, v_half_2313_, v___x_2314_, v_ticks_2315_, v_range_2316_, v_b_2317_, v_i_2318_, v_hs_2319_, v_hl_2320_);
lean_dec_ref(v_range_2316_);
lean_dec(v_ticks_2315_);
lean_dec_ref(v___x_2314_);
lean_dec(v_half_2313_);
lean_dec(v___y_2312_);
return v_res_2321_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3(lean_object* v_half_2322_, lean_object* v___x_2323_, lean_object* v_ticks_2324_, lean_object* v_count_2325_, lean_object* v_range_2326_, lean_object* v_b_2327_, lean_object* v_i_2328_, lean_object* v_hs_2329_, lean_object* v_hl_2330_){
_start:
{
lean_object* v___x_2331_; 
v___x_2331_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___redArg(v_half_2322_, v___x_2323_, v_ticks_2324_, v_count_2325_, v_range_2326_, v_b_2327_, v_i_2328_);
return v___x_2331_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3___boxed(lean_object* v_half_2332_, lean_object* v___x_2333_, lean_object* v_ticks_2334_, lean_object* v_count_2335_, lean_object* v_range_2336_, lean_object* v_b_2337_, lean_object* v_i_2338_, lean_object* v_hs_2339_, lean_object* v_hl_2340_){
_start:
{
lean_object* v_res_2341_; 
v_res_2341_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3(v_half_2332_, v___x_2333_, v_ticks_2334_, v_count_2335_, v_range_2336_, v_b_2337_, v_i_2338_, v_hs_2339_, v_hl_2340_);
lean_dec_ref(v_range_2336_);
lean_dec(v_count_2335_);
lean_dec_ref(v___x_2333_);
lean_dec(v_half_2332_);
return v_res_2341_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3(lean_object* v_ticks_2342_, lean_object* v_half_2343_, lean_object* v___x_2344_, lean_object* v_count_2345_, lean_object* v_range_2346_, lean_object* v_b_2347_, lean_object* v_i_2348_, lean_object* v_hs_2349_, lean_object* v_hl_2350_){
_start:
{
lean_object* v___x_2351_; 
v___x_2351_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___redArg(v_ticks_2342_, v_half_2343_, v___x_2344_, v_count_2345_, v_range_2346_, v_b_2347_, v_i_2348_);
return v___x_2351_;
}
}
LEAN_EXPORT lean_object* lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3___boxed(lean_object* v_ticks_2352_, lean_object* v_half_2353_, lean_object* v___x_2354_, lean_object* v_count_2355_, lean_object* v_range_2356_, lean_object* v_b_2357_, lean_object* v_i_2358_, lean_object* v_hs_2359_, lean_object* v_hl_2360_){
_start:
{
lean_object* v_res_2361_; 
v_res_2361_ = lp_SqPack___private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00__private_Init_Data_Range_Basic_0__Std_Legacy_Range_forIn_x27_loop___at___00SqPack_O1_Tangent_Lines_ofRaw_spec__3_spec__3(v_ticks_2352_, v_half_2353_, v___x_2354_, v_count_2355_, v_range_2356_, v_b_2357_, v_i_2358_, v_hs_2359_, v_hl_2360_);
lean_dec_ref(v_range_2356_);
lean_dec(v_count_2355_);
lean_dec_ref(v___x_2354_);
lean_dec(v_half_2353_);
return v_res_2361_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_ofRaw(lean_object* v_P_2362_, lean_object* v_w_2363_, lean_object* v_B_2364_, lean_object* v_raw_2365_){
_start:
{
lean_object* v___x_2366_; lean_object* v___x_2367_; lean_object* v___x_2368_; lean_object* v___x_2369_; lean_object* v___x_2370_; lean_object* v___x_2371_; lean_object* v___x_2372_; lean_object* v___x_2373_; lean_object* v___x_2374_; lean_object* v___x_2375_; lean_object* v___x_2376_; lean_object* v___x_2377_; lean_object* v___x_2378_; lean_object* v___x_2379_; lean_object* v___x_2380_; lean_object* v___x_2381_; 
v___x_2366_ = lean_unsigned_to_nat(10000000u);
v___x_2367_ = lean_nat_mul(v_P_2362_, v___x_2366_);
v___x_2368_ = lean_unsigned_to_nat(0u);
v___x_2369_ = lean_nat_mul(v_P_2362_, v_w_2363_);
v___x_2370_ = lean_unsigned_to_nat(1u);
v___x_2371_ = lean_nat_add(v___x_2369_, v___x_2370_);
v___x_2372_ = lean_nat_mul(v_P_2362_, v_B_2364_);
lean_inc(v___x_2372_);
v___x_2373_ = lp_SqPack_SqPack_O1_Tangent_Lines_ofRaw(v_raw_2365_, v___x_2368_, v___x_2371_, v___x_2372_);
v___x_2374_ = lean_unsigned_to_nat(2u);
v___x_2375_ = lean_nat_add(v___x_2369_, v___x_2374_);
v___x_2376_ = lean_nat_shiftr(v___x_2375_, v___x_2370_);
lean_dec(v___x_2375_);
v___x_2377_ = lean_nat_add(v___x_2372_, v___x_2370_);
lean_dec(v___x_2372_);
v___x_2378_ = lean_nat_shiftr(v___x_2377_, v___x_2370_);
v___x_2379_ = lean_nat_mul(v___x_2376_, v___x_2378_);
lean_dec(v___x_2378_);
lean_dec(v___x_2376_);
v___x_2380_ = lp_SqPack_SqPack_O1_Tangent_Lines_ofRaw(v_raw_2365_, v___x_2379_, v___x_2377_, v___x_2369_);
lean_dec(v___x_2379_);
v___x_2381_ = lean_alloc_ctor(0, 6, 0);
lean_ctor_set(v___x_2381_, 0, v_P_2362_);
lean_ctor_set(v___x_2381_, 1, v_w_2363_);
lean_ctor_set(v___x_2381_, 2, v_B_2364_);
lean_ctor_set(v___x_2381_, 3, v___x_2367_);
lean_ctor_set(v___x_2381_, 4, v___x_2373_);
lean_ctor_set(v___x_2381_, 5, v___x_2380_);
return v___x_2381_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Board_ofRaw___boxed(lean_object* v_P_2382_, lean_object* v_w_2383_, lean_object* v_B_2384_, lean_object* v_raw_2385_){
_start:
{
lean_object* v_res_2386_; 
v_res_2386_ = lp_SqPack_SqPack_O1_Tangent_Board_ofRaw(v_P_2382_, v_w_2383_, v_B_2384_, v_raw_2385_);
lean_dec(v_raw_2385_);
return v_res_2386_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_of(lean_object* v_P_2387_, lean_object* v_scaled_2388_, lean_object* v_fuel_2389_){
_start:
{
lean_object* v___x_2390_; lean_object* v___x_2391_; lean_object* v___x_2392_; lean_object* v___x_2393_; lean_object* v___x_2394_; lean_object* v___x_2395_; lean_object* v___x_2396_; lean_object* v___x_2397_; lean_object* v___x_2398_; 
v___x_2390_ = lean_unsigned_to_nat(128u);
v___x_2391_ = lean_unsigned_to_nat(1u);
v___x_2392_ = lean_nat_shiftr(v_P_2387_, v___x_2391_);
v___x_2393_ = lean_nat_mul(v___x_2390_, v___x_2392_);
lean_dec(v___x_2392_);
v___x_2394_ = lean_unsigned_to_nat(512u);
v___x_2395_ = lean_nat_add(v___x_2394_, v_scaled_2388_);
v___x_2396_ = lean_nat_mul(v___x_2393_, v___x_2395_);
lean_dec(v___x_2395_);
lean_dec(v___x_2393_);
v___x_2397_ = lean_nat_to_int(v___x_2396_);
v___x_2398_ = lean_alloc_ctor(0, 3, 0);
lean_ctor_set(v___x_2398_, 0, v___x_2397_);
lean_ctor_set(v___x_2398_, 1, v_scaled_2388_);
lean_ctor_set(v___x_2398_, 2, v_fuel_2389_);
return v___x_2398_;
}
}
LEAN_EXPORT lean_object* lp_SqPack_SqPack_O1_Tangent_Plan_of___boxed(lean_object* v_P_2399_, lean_object* v_scaled_2400_, lean_object* v_fuel_2401_){
_start:
{
lean_object* v_res_2402_; 
v_res_2402_ = lp_SqPack_SqPack_O1_Tangent_Plan_of(v_P_2399_, v_scaled_2400_, v_fuel_2401_);
lean_dec(v_P_2399_);
return v_res_2402_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_SqPack_SqPack_O1_TanCore(uint8_t builtin) {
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
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
