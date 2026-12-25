import Lean
import N43Join.Final

/-! # The audit of the join of n = 43 (lead of team 2, round 145; asked by the reviewer's R144)

`#print axioms` gives the NAMES of the axioms a theorem rests on. This module reads, in the environment that the join itself was checked in:

* the theorem: it is a theorem, and its type is, as an expression, the statement written below;
* each class theorem: its type is, as an expression, the proposition that its run box was sent (the text of `STATEMENTS.tsv`); it rests on the three standard axioms and
  on EXACTLY ONE more, an axiom below its own name, without universe parameters, of the type `@Eq Bool (@Decidable.decide P _) true` with `P` that very proposition
  (the form in which `native_decide` of this toolchain records a compiled evaluation: `Lean.Meta.nativeEqTrue`);
* the theorem's axioms: exactly the three standard ones and those leaves, name by name; the three standard ones are printed with their types;
* every module of the environment: the file that its name resolves to on the search path of this very process, with links followed (the digests are taken by `run.sh`).

A misfit is an error of this module: the build fails. Nothing here is a proof; it adds no declaration that the theorem uses (the theorem's module does not import it). -/

set_option linter.style.longLine false

open Lean Elab Command Meta

namespace SqPack.T2.N43Join.Audit

syntax auditLeaf := "(" ident " : " term ")"

elab "#audit43 " thm:ident " : " ty:term " with " ls:auditLeaf* : command => liftTermElabM do
  let env ← getEnv
  let std : Array Name := #[``propext, ``Classical.choice, ``Quot.sound]
  let pp (e : Expr) : MetaM String := do return (← ppExpr e).pretty 1000000
  let closedType (p : Syntax) : TermElabM Expr := do
    let e ← Term.elabType p
    Term.synthesizeSyntheticMVarsNoPostponing
    let e ← instantiateMVars e
    if e.hasMVar || e.hasFVar then throwError "AUDIT43 FAIL: the written statement is not closed:{indentExpr e}"
    return e
  -- a theorem's stored type has its `let`s turned into `have`s (a long list literal is elaborated with them): the same expression after that one step counts as the same
  let same (t e : Expr) : MetaM Bool := do return t == e || t == (← letToHave e)
  let mut want : Array Name := std
  let mut out : Array String := #[]
  for l in ls do
    match l with
    | `(auditLeaf| ($c:ident : $p:term)) =>
      let n := c.getId
      let some (.thmInfo tv) := env.find? n | throwError "AUDIT43 FAIL: {n} is not a theorem of the imported objects"
      let e ← closedType p
      unless (← same tv.type e) do throwError "AUDIT43 FAIL: {n} states{indentExpr tv.type}\nand not{indentExpr e}"
      unless tv.levelParams.isEmpty do throwError "AUDIT43 FAIL: {n} has universe parameters"
      let mine := (← collectAxioms n).filter fun a => !std.contains a
      unless mine.size == 1 do throwError "AUDIT43 FAIL: {n} rests on {mine}: one leaf wanted"
      let an := mine[0]!
      unless n.isPrefixOf an && an != n do throwError "AUDIT43 FAIL: the axiom {an} of {n} is not below its name"
      let some (.axiomInfo av) := env.find? an | throwError "AUDIT43 FAIL: {an} is not an axiom"
      let t := av.type
      let ok := av.levelParams.isEmpty && !av.isUnsafe && t.isAppOfArity ``Eq 3 && t.getArg! 0 == mkConst ``Bool && t.getArg! 2 == mkConst ``Bool.true
        && (t.getArg! 1).isAppOfArity ``Decidable.decide 2 && (t.getArg! 1).getArg! 0 == tv.type
      unless ok do throwError "AUDIT43 FAIL: the axiom {an} has the type{indentExpr t}"
      if want.contains an then throwError "AUDIT43 FAIL: the leaf {an} twice"
      want := want.push an
      out := out.push s!"LEAF {an} : {← pp t}"
    | _ => throwUnsupportedSyntax
  for a in std do
    let some (.axiomInfo av) := env.find? a | throwError "AUDIT43 FAIL: {a} is not an axiom"
    out := out.push s!"STD {a} : {← pp av.type}"
  let tn := thm.getId
  let some (.thmInfo tv) := env.find? tn | throwError "AUDIT43 FAIL: {tn} is not a theorem"
  let s ← closedType ty
  unless (← same tv.type s) do throwError "AUDIT43 FAIL: {tn} states{indentExpr tv.type}\nand not{indentExpr s}"
  unless tv.levelParams.isEmpty do throwError "AUDIT43 FAIL: {tn} has universe parameters"
  let axs ← collectAxioms tn
  let a := (axs.map (·.toString)).qsort (· < ·)
  let w := (want.map (·.toString)).qsort (· < ·)
  unless a == w do
    throwError "AUDIT43 FAIL: {tn} rests on {axs.size} axioms, {want.size} wanted; not wanted: {a.filter (!w.contains ·)}; missing: {w.filter (!a.contains ·)}"
  let mut imp : Array String := #[]
  for m in env.header.moduleNames do
    let p ← findOLean m
    let rp ← IO.FS.realPath p
    imp := imp.push s!"IMPORT {m} {rp}"
  let head := s!"AUDIT43 PASS {tn} : {← pp tv.type}\nAUDIT43 AXIOMS {axs.size} = 3 standard + {ls.size} leaves, each the axiom of ONE compiled evaluation of its own class, of the type decide (the proposition of its class) = true\nAUDIT43 IMPORTS {imp.size}\n"
  logInfo (MessageData.ofFormat (Format.text (head ++ "\n".intercalate (out ++ imp).toList)))

end SqPack.T2.N43Join.Audit

#audit43 SqPack.T2.N43Join.isOptimal_43 : SqPack.IsOptimal 43 7 with
  (SqPack.T2.Opus.N43.Run.c0_1 : SqPack.T2.Opus.N43.Prog43.runWide 0 1 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_2 : SqPack.T2.Opus.N43.Prog43.runWide 0 2 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_3 : SqPack.T2.Opus.N43.Prog43.runWide 0 3 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_4 : SqPack.T2.Opus.N43.Prog43.runWide 0 4 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_5 : SqPack.T2.Opus.N43.Prog43.runWide 0 5 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_6 : SqPack.T2.Opus.N43.Prog43.runWide 0 6 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_7 : SqPack.T2.Opus.N43.Prog43.runWide 0 7 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_8 : SqPack.T2.Opus.N43.Prog43.runWide 0 8 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_9 : SqPack.T2.Opus.N43.Prog43.runWide 0 9 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_10 : SqPack.T2.Opus.N43.Prog43.runWide 0 10 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_11 : SqPack.T2.Opus.N43.Prog43.runWide 0 11 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_12 : SqPack.T2.Opus.N43.Prog43.runWide 0 12 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_13 : SqPack.T2.Opus.N43.Prog43.runWide 0 13 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_14 : SqPack.T2.Opus.N43.Prog43.runWide 0 14 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_15 : SqPack.T2.Opus.N43.Prog43.runWide 0 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_16 : SqPack.T2.Opus.N43.Prog43.runWide 0 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_17 : SqPack.T2.Opus.N43.Prog43.runWide 0 17 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_18 : SqPack.T2.Opus.N43.Prog43.runWide 0 18 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_19 : SqPack.T2.Opus.N43.Prog43.runWide 0 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_20 : SqPack.T2.Opus.N43.Prog43.runWide 0 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_21 : SqPack.T2.Opus.N43.Prog43.runWide 0 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_22 : SqPack.T2.Opus.N43.Prog43.runWide 0 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_23 : SqPack.T2.Opus.N43.Prog43.runWide 0 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_24 : SqPack.T2.Opus.N43.Prog43.runWide 0 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_25 : SqPack.T2.Opus.N43.Prog43.runWide 0 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_26 : SqPack.T2.Opus.N43.Prog43.runWide 0 26 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_27 : SqPack.T2.Opus.N43.Prog43.runWide 0 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_28 : SqPack.T2.Opus.N43.Prog43.runWide 0 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_29 : SqPack.T2.Opus.N43.Prog43.runWide 0 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_30 : SqPack.T2.Opus.N43.Prog43.runWide 0 30 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_31 : SqPack.T2.Opus.N43.Prog43.runWide 0 31 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_32 : SqPack.T2.Opus.N43.Prog43.runWide 0 32 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_33 : SqPack.T2.Opus.N43.Prog43.runWide 0 33 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_34 : SqPack.T2.Opus.N43.Prog43.runWide 0 34 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_35 : SqPack.T2.Opus.N43.Prog43.runWide 0 35 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_36 : SqPack.T2.Opus.N43.Prog43.runWide 0 36 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_37 : SqPack.T2.Opus.N43.Prog43.runWide 0 37 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_38 : SqPack.T2.Opus.N43.Prog43.runWide 0 38 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_39 : SqPack.T2.Opus.N43.Prog43.runWide 0 39 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_40 : SqPack.T2.Opus.N43.Prog43.runWide 0 40 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_41 : SqPack.T2.Opus.N43.Prog43.runWide 0 41 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_42 : SqPack.T2.Opus.N43.Prog43.runWide 0 42 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_43 : SqPack.T2.Opus.N43.Prog43.runWide 0 43 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c0_44 : SqPack.T2.Opus.N43.Prog43.runWide 0 44 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_2 : SqPack.T2.Opus.N43.Prog43.runWide 1 2 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_3 : SqPack.T2.Opus.N43.Prog43.runWide 1 3 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_4 : SqPack.T2.Opus.N43.Prog43.runWide 1 4 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_6 : SqPack.T2.Opus.N43.Prog43.runWide 1 6 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_7 : SqPack.T2.Opus.N43.Prog43.runWide 1 7 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_8 : SqPack.T2.Opus.N43.Prog43.runWide 1 8 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_9 : SqPack.T2.Opus.N43.Prog43.runWide 1 9 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_10 : SqPack.T2.Opus.N43.Prog43.runWide 1 10 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_11 : SqPack.T2.Opus.N43.Prog43.runWide 1 11 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_12 : SqPack.T2.Opus.N43.Prog43.runWide 1 12 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_13 : SqPack.T2.Opus.N43.Prog43.runWide 1 13 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_14 : SqPack.T2.Opus.N43.Prog43.runWide 1 14 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_15 : SqPack.T2.Opus.N43.Prog43.runWide 1 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_16 : SqPack.T2.Opus.N43.Prog43.runWide 1 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_17 : SqPack.T2.Opus.N43.Prog43.runWide 1 17 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_18 : SqPack.T2.Opus.N43.Prog43.runWide 1 18 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_19 : SqPack.T2.Opus.N43.Prog43.runWide 1 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_20 : SqPack.T2.Opus.N43.Prog43.runWide 1 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_21 : SqPack.T2.Opus.N43.Prog43.runWide 1 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_22 : SqPack.T2.Opus.N43.Prog43.runWide 1 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_23 : SqPack.T2.Opus.N43.Prog43.runWide 1 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_24 : SqPack.T2.Opus.N43.Prog43.runWide 1 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_25 : SqPack.T2.Opus.N43.Prog43.runWide 1 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_26 : SqPack.T2.Opus.N43.Prog43.runWide 1 26 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_27 : SqPack.T2.Opus.N43.Prog43.runWide 1 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_28 : SqPack.T2.Opus.N43.Prog43.runWide 1 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_29 : SqPack.T2.Opus.N43.Prog43.runWide 1 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_30 : SqPack.T2.Opus.N43.Prog43.runWide 1 30 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_31 : SqPack.T2.Opus.N43.Prog43.runWide 1 31 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_32 : SqPack.T2.Opus.N43.Prog43.runWide 1 32 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_33 : SqPack.T2.Opus.N43.Prog43.runWide 1 33 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_34 : SqPack.T2.Opus.N43.Prog43.runWide 1 34 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_35 : SqPack.T2.Opus.N43.Prog43.runWide 1 35 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_36 : SqPack.T2.Opus.N43.Prog43.runWide 1 36 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_37 : SqPack.T2.Opus.N43.Prog43.runWide 1 37 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_38 : SqPack.T2.Opus.N43.Prog43.runWide 1 38 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_40 : SqPack.T2.Opus.N43.Prog43.runWide 1 40 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_41 : SqPack.T2.Opus.N43.Prog43.runWide 1 41 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_42 : SqPack.T2.Opus.N43.Prog43.runWide 1 42 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c1_43 : SqPack.T2.Opus.N43.Prog43.runWide 1 43 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_3 : SqPack.T2.Opus.N43.Prog43.runWide 2 3 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_6 : SqPack.T2.Opus.N43.Prog43.runWide 2 6 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_7 : SqPack.T2.Opus.N43.Prog43.runWide 2 7 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_8 : SqPack.T2.Opus.N43.Prog43.runWide 2 8 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_9 : SqPack.T2.Opus.N43.Prog43.runWide 2 9 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_10 : SqPack.T2.Opus.N43.Prog43.runWide 2 10 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_11 : SqPack.T2.Opus.N43.Prog43.runWide 2 11 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_12 : SqPack.T2.Opus.N43.Prog43.runWide 2 12 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_13 : SqPack.T2.Opus.N43.Prog43.runWide 2 13 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_14 : SqPack.T2.Opus.N43.Prog43.runWide 2 14 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_15 : SqPack.T2.Opus.N43.Prog43.runWide 2 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_16 : SqPack.T2.Opus.N43.Prog43.runWide 2 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_17 : SqPack.T2.Opus.N43.Prog43.runWide 2 17 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_18 : SqPack.T2.Opus.N43.Prog43.runWide 2 18 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_19 : SqPack.T2.Opus.N43.Prog43.runWide 2 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_20 : SqPack.T2.Opus.N43.Prog43.runWide 2 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_21 : SqPack.T2.Opus.N43.Prog43.runWide 2 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_22 : SqPack.T2.Opus.N43.Prog43.runWide 2 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_23 : SqPack.T2.Opus.N43.Prog43.runWide 2 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_24 : SqPack.T2.Opus.N43.Prog43.runWide 2 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_25 : SqPack.T2.Opus.N43.Prog43.runWide 2 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_26 : SqPack.T2.Opus.N43.Prog43.runWide 2 26 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_27 : SqPack.T2.Opus.N43.Prog43.runWide 2 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_28 : SqPack.T2.Opus.N43.Prog43.runWide 2 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_29 : SqPack.T2.Opus.N43.Prog43.runWide 2 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_30 : SqPack.T2.Opus.N43.Prog43.runWide 2 30 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_31 : SqPack.T2.Opus.N43.Prog43.runWide 2 31 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_32 : SqPack.T2.Opus.N43.Prog43.runWide 2 32 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_33 : SqPack.T2.Opus.N43.Prog43.runWide 2 33 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_34 : SqPack.T2.Opus.N43.Prog43.runWide 2 34 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_35 : SqPack.T2.Opus.N43.Prog43.runWide 2 35 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_36 : SqPack.T2.Opus.N43.Prog43.runWide 2 36 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_37 : SqPack.T2.Opus.N43.Prog43.runWide 2 37 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_38 : SqPack.T2.Opus.N43.Prog43.runWide 2 38 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_41 : SqPack.T2.Opus.N43.Prog43.runWide 2 41 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c2_42 : SqPack.T2.Opus.N43.Prog43.runWide 2 42 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_7 : SqPack.T2.Opus.N43.Prog43.runWide 6 7 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_8 : SqPack.T2.Opus.N43.Prog43.runWide 6 8 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_9 : SqPack.T2.Opus.N43.Prog43.runWide 6 9 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_10 : SqPack.T2.Opus.N43.Prog43.runWide 6 10 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_11 : SqPack.T2.Opus.N43.Prog43.runWide 6 11 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_12 : SqPack.T2.Opus.N43.Prog43.runWide 6 12 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_13 : SqPack.T2.Opus.N43.Prog43.runWide 6 13 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_14 : SqPack.T2.Opus.N43.Prog43.runWide 6 14 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_15 : SqPack.T2.Opus.N43.Prog43.runWide 6 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_16 : SqPack.T2.Opus.N43.Prog43.runWide 6 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_17 : SqPack.T2.Opus.N43.Prog43.runWide 6 17 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_18 : SqPack.T2.Opus.N43.Prog43.runWide 6 18 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_19 : SqPack.T2.Opus.N43.Prog43.runWide 6 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_20 : SqPack.T2.Opus.N43.Prog43.runWide 6 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_21 : SqPack.T2.Opus.N43.Prog43.runWide 6 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_22 : SqPack.T2.Opus.N43.Prog43.runWide 6 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_23 : SqPack.T2.Opus.N43.Prog43.runWide 6 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_24 : SqPack.T2.Opus.N43.Prog43.runWide 6 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_25 : SqPack.T2.Opus.N43.Prog43.Deep.runDeep 6 25 40 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 36, 44, 54, 70, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_26 : SqPack.T2.Opus.N43.Prog43.runWide 6 26 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_27 : SqPack.T2.Opus.N43.Prog43.runWide 6 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_28 : SqPack.T2.Opus.N43.Prog43.runWide 6 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_29 : SqPack.T2.Opus.N43.Prog43.runWide 6 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_30 : SqPack.T2.Opus.N43.Prog43.runWide 6 30 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_31 : SqPack.T2.Opus.N43.Prog43.runWide 6 31 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_32 : SqPack.T2.Opus.N43.Prog43.runWide 6 32 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_33 : SqPack.T2.Opus.N43.Prog43.runWide 6 33 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_34 : SqPack.T2.Opus.N43.Prog43.runWide 6 34 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_35 : SqPack.T2.Opus.N43.Prog43.runWide 6 35 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_36 : SqPack.T2.Opus.N43.Prog43.runWide 6 36 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_37 : SqPack.T2.Opus.N43.Prog43.runWide 6 37 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c6_38 : SqPack.T2.Opus.N43.Prog43.runWide 6 38 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_8 : SqPack.T2.Opus.N43.Prog43.runWide 7 8 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_9 : SqPack.T2.Opus.N43.Prog43.runWide 7 9 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_10 : SqPack.T2.Opus.N43.Prog43.runWide 7 10 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_11 : SqPack.T2.Opus.N43.Prog43.runWide 7 11 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_13 : SqPack.T2.Opus.N43.Prog43.runWide 7 13 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_14 : SqPack.T2.Opus.N43.Prog43.runWide 7 14 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_15 : SqPack.T2.Opus.N43.Prog43.runWide 7 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_16 : SqPack.T2.Opus.N43.Prog43.runWide 7 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_17 : SqPack.T2.Opus.N43.Prog43.runWide 7 17 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_18 : SqPack.T2.Opus.N43.Prog43.runWide 7 18 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_19 : SqPack.T2.Opus.N43.Prog43.runWide 7 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_20 : SqPack.T2.Opus.N43.Prog43.runWide 7 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_21 : SqPack.T2.Opus.N43.Prog43.runWide 7 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_22 : SqPack.T2.Opus.N43.Prog43.runWide 7 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_23 : SqPack.T2.Opus.N43.Prog43.runWide 7 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_24 : SqPack.T2.Opus.N43.Prog43.runWide 7 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_25 : SqPack.T2.Opus.N43.Prog43.runWide 7 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_26 : SqPack.T2.Opus.N43.Prog43.runWide 7 26 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_27 : SqPack.T2.Opus.N43.Prog43.runWide 7 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_28 : SqPack.T2.Opus.N43.Prog43.runWide 7 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_29 : SqPack.T2.Opus.N43.Prog43.runWide 7 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_30 : SqPack.T2.Opus.N43.Prog43.runWide 7 30 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_31 : SqPack.T2.Opus.N43.Prog43.runWide 7 31 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_33 : SqPack.T2.Opus.N43.Prog43.runWide 7 33 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_34 : SqPack.T2.Opus.N43.Prog43.runWide 7 34 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_35 : SqPack.T2.Opus.N43.Prog43.runWide 7 35 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_36 : SqPack.T2.Opus.N43.Prog43.runWide 7 36 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c7_37 : SqPack.T2.Opus.N43.Prog43.runWide 7 37 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_9 : SqPack.T2.Opus.N43.Prog43.runWide 8 9 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_10 : SqPack.T2.Opus.N43.Prog43.runWide 8 10 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_13 : SqPack.T2.Opus.N43.Prog43.runWide 8 13 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_14 : SqPack.T2.Opus.N43.Prog43.runWide 8 14 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_15 : SqPack.T2.Opus.N43.Prog43.runWide 8 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_16 : SqPack.T2.Opus.N43.Prog43.runWide 8 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_17 : SqPack.T2.Opus.N43.Prog43.runWide 8 17 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_18 : SqPack.T2.Opus.N43.Prog43.runWide 8 18 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_19 : SqPack.T2.Opus.N43.Prog43.runWide 8 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_20 : SqPack.T2.Opus.N43.Prog43.runWide 8 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_21 : SqPack.T2.Opus.N43.Prog43.runWide 8 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_22 : SqPack.T2.Opus.N43.Prog43.runWide 8 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_23 : SqPack.T2.Opus.N43.Prog43.runWide 8 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_24 : SqPack.T2.Opus.N43.Prog43.runWide 8 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_25 : SqPack.T2.Opus.N43.Prog43.runWide 8 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_26 : SqPack.T2.Opus.N43.Prog43.runWide 8 26 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_27 : SqPack.T2.Opus.N43.Prog43.runWide 8 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_28 : SqPack.T2.Opus.N43.Prog43.runWide 8 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_29 : SqPack.T2.Opus.N43.Prog43.runWide 8 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_30 : SqPack.T2.Opus.N43.Prog43.runWide 8 30 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_31 : SqPack.T2.Opus.N43.Prog43.runWide 8 31 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_34 : SqPack.T2.Opus.N43.Prog43.runWide 8 34 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_35 : SqPack.T2.Opus.N43.Prog43.runWide 8 35 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c8_36 : SqPack.T2.Opus.N43.Prog43.runWide 8 36 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_13 : SqPack.T2.Opus.N43.Prog43.runWide 9 13 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_14 : SqPack.T2.Opus.N43.Prog43.runWide 9 14 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_15 : SqPack.T2.Opus.N43.Prog43.runWide 9 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_19 : SqPack.T2.Opus.N43.Prog43.runWide 9 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_20 : SqPack.T2.Opus.N43.Prog43.runWide 9 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_21 : SqPack.T2.Opus.N43.Prog43.runWide 9 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_22 : SqPack.T2.Opus.N43.Prog43.runWide 9 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_26 : SqPack.T2.Opus.N43.Prog43.runWide 9 26 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_27 : SqPack.T2.Opus.N43.Prog43.runWide 9 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_28 : SqPack.T2.Opus.N43.Prog43.runWide 9 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c9_35 : SqPack.T2.Opus.N43.Prog43.runWide 9 35 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_14 : SqPack.T2.Opus.N43.Prog43.runWide 13 14 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_15 : SqPack.T2.Opus.N43.Prog43.runWide 13 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_16 : SqPack.T2.Opus.N43.Prog43.runWide 13 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_17 : SqPack.T2.Opus.N43.Prog43.runWide 13 17 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_18 : SqPack.T2.Opus.N43.Prog43.runWide 13 18 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_19 : SqPack.T2.Opus.N43.Prog43.runWide 13 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_20 : SqPack.T2.Opus.N43.Prog43.runWide 13 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_21 : SqPack.T2.Opus.N43.Prog43.runWide 13 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_22 : SqPack.T2.Opus.N43.Prog43.runWide 13 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_23 : SqPack.T2.Opus.N43.Prog43.runWide 13 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_24 : SqPack.T2.Opus.N43.Prog43.runWide 13 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_25 : SqPack.T2.Opus.N43.Prog43.runWide 13 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_26 : SqPack.T2.Opus.N43.Prog43.runWide 13 26 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_27 : SqPack.T2.Opus.N43.Prog43.runWide 13 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_28 : SqPack.T2.Opus.N43.Prog43.runWide 13 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_29 : SqPack.T2.Opus.N43.Prog43.runWide 13 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_30 : SqPack.T2.Opus.N43.Prog43.runWide 13 30 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c13_31 : SqPack.T2.Opus.N43.Prog43.runWide 13 31 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_15 : SqPack.T2.Opus.N43.Prog43.runWide 14 15 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_16 : SqPack.T2.Opus.N43.Prog43.runWide 14 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_17 : SqPack.T2.Opus.N43.Prog43.runWide 14 17 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_19 : SqPack.T2.Opus.N43.Prog43.runWide 14 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_20 : SqPack.T2.Opus.N43.Prog43.runWide 14 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_21 : SqPack.T2.Opus.N43.Prog43.runWide 14 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_22 : SqPack.T2.Opus.N43.Prog43.runWide 14 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_23 : SqPack.T2.Opus.N43.Prog43.runWide 14 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_24 : SqPack.T2.Opus.N43.Prog43.runWide 14 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_25 : SqPack.T2.Opus.N43.Prog43.runWide 14 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_27 : SqPack.T2.Opus.N43.Prog43.runWide 14 27 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_28 : SqPack.T2.Opus.N43.Prog43.runWide 14 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_29 : SqPack.T2.Opus.N43.Prog43.runWide 14 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c14_30 : SqPack.T2.Opus.N43.Prog43.runWide 14 30 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_16 : SqPack.T2.Opus.N43.Prog43.runWide 15 16 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_19 : SqPack.T2.Opus.N43.Prog43.runWide 15 19 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_20 : SqPack.T2.Opus.N43.Prog43.runWide 15 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_21 : SqPack.T2.Opus.N43.Prog43.runWide 15 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_22 : SqPack.T2.Opus.N43.Prog43.runWide 15 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_23 : SqPack.T2.Opus.N43.Prog43.runWide 15 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_24 : SqPack.T2.Opus.N43.Prog43.runWide 15 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_25 : SqPack.T2.Opus.N43.Prog43.runWide 15 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_28 : SqPack.T2.Opus.N43.Prog43.runWide 15 28 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c15_29 : SqPack.T2.Opus.N43.Prog43.runWide 15 29 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c19_20 : SqPack.T2.Opus.N43.Prog43.runWide 19 20 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c19_21 : SqPack.T2.Opus.N43.Prog43.runWide 19 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c19_22 : SqPack.T2.Opus.N43.Prog43.runWide 19 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c19_23 : SqPack.T2.Opus.N43.Prog43.runWide 19 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c19_24 : SqPack.T2.Opus.N43.Prog43.runWide 19 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c19_25 : SqPack.T2.Opus.N43.Prog43.runWide 19 25 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c20_21 : SqPack.T2.Opus.N43.Prog43.runWide 20 21 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c20_22 : SqPack.T2.Opus.N43.Prog43.runWide 20 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c20_23 : SqPack.T2.Opus.N43.Prog43.runWide 20 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c20_24 : SqPack.T2.Opus.N43.Prog43.runWide 20 24 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c21_22 : SqPack.T2.Opus.N43.Prog43.runWide 21 22 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
  (SqPack.T2.Opus.N43.Run.c21_23 : SqPack.T2.Opus.N43.Prog43.runWide 21 23 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)

