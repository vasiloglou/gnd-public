import Lean
open Lean

/-!
Run as `lean --run Audit.lean MODULE THEOREM STATEMENT ARGUMENT...`.
Compiled modules are loaded as data. Nothing here is elaborated in their presence, so a
notation or instance in a proof file cannot change what is compared.
The last argument is the candidate.
-/

/-- Every constant reachable from `todo` through types, values and constructors. -/
partial def reach (env : Environment) : List Name → NameSet → NameSet
  | [], seen => seen
  | n :: rest, seen =>
    if seen.contains n then reach env rest seen else
    let next := match env.find? n with
      | none => []
      | some info =>
        let value := ((info.value? (allowOpaque := true)).map (·.getUsedConstants.toList)).getD []
        let constructors := match info with
          | .inductInfo i => i.ctors
          | _ => []
        info.type.getUsedConstants.toList ++ value ++ constructors
    reach env (next ++ rest) (seen.insert n)

def moduleOf (env : Environment) (n : Name) : Name :=
  match env.getModuleIdxFor? n with
  | some i => env.header.moduleNames[i.toNat]!
  | none => .anonymous

/--
Constants that read a field of a generated structure by position. `getUsedConstants` reports
only the structure's name for these, which would hide the relation being read.
-/
def readsRawField (env : Environment) (n : Name) : Bool :=
  let generated := fun s => moduleOf env s == `Definitions
  let raw := fun (e : Expr) => (e.find? fun | .proj s _ _ => generated s | _ => false).isSome
  !generated n && match env.find? n with
    | some info => raw info.type || ((info.value? (allowOpaque := true)).map raw).getD false
    | none => false

/--
What the candidate's own terms mention. The walk above also adds every constructor of a type
it meets, so it cannot tell a constructor that is used from one that merely exists. Terms of
the generated definitions are skipped: naming one is judged, not what it is made of.
-/
def mentioned (env : Environment) (reached : List Name) : NameSet :=
  reached.foldl (init := {}) fun seen n =>
    if moduleOf env n == `Definitions then seen else
    match env.find? n with
    | some info =>
      let value := ((info.value? (allowOpaque := true)).map (·.getUsedConstants)).getD #[]
      (info.type.getUsedConstants ++ value).foldl (·.insert ·) seen
    | none => seen

def names (xs : List Name) : Json := toJson ((xs.map toString).toArray.qsort (· < ·))

unsafe def main (args : List String) : IO UInt32 := do
  initSearchPath (← findSysroot) [← IO.currentDir]
  let root :: thm :: statement :: arguments := args.map String.toName | return 64
  let some candidate := arguments.getLast? | return 64
  let env ← importModules #[{ module := root }, { module := `Statement }] {} (trustLevel := 0)
  let some found := env.find? thm | IO.println "{\"found\":false}"; return 0
  let some body := (env.find? statement).bind (·.value?) | return 65
  let constants := (arguments.map mkConst).toArray
  let unfolded := body.beta constants
  let used := (reach env [thm] {}).toList
  let reached := (reach env [candidate] {}).toList
  let context : Core.Context := { fileName := "<audit>", fileMap := default }
  let (shown, _) ← (Meta.MetaM.run' (Meta.ppExpr unfolded)).toIO context { env }
  IO.println <| Json.compress <| Json.mkObj [
    ("found", true),
    ("theorem", toJson (found matches .thmInfo _)),
    ("exact", toJson (found.type == unfolded || found.type == mkAppN (mkConst statement) constants)),
    ("statement", toJson (shown.pretty 1000)),
    ("statement_module", toJson (toString (moduleOf env statement))),
    ("argument_modules", toJson (arguments.map fun n => toString (moduleOf env n))),
    ("axioms", names (used.filter fun n => (env.find? n) matches some (.axiomInfo _))),
    ("unresolved", names ((used ++ reached).filter fun n => (env.find? n).isNone)),
    ("modules", names env.header.moduleNames.toList),
    ("mentioned", toJson ((candidate :: (mentioned env reached).toList).map fun n =>
      (toString (moduleOf env n), toString n))),
    ("raw_fields", names (reached.filter (readsRawField env))),
    ("simplified", names (env.header.moduleNames.toList.zipIdx.filterMap fun (name, i) =>
      if (Compiler.CSimp.ext.ext.getModuleEntries env i).isEmpty then none else some name)),
    ("replaced", names (reached.filter fun n =>
      (Compiler.getImplementedBy? env n).isSome || isExtern env n))]
  return 0
