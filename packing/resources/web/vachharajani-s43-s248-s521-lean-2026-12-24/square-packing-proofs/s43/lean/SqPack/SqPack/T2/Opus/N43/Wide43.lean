import SqPack.T2.Opus.N43.Search43

/-! ## 10. A whole class in one evaluation, its open states side by side.

The states that a search leaves open at a depth have nothing to do with one another. `runWide a b D [E1, E2, ..]` searches from the root down to depth `D`, then every
state left open on to depth `E1`, every state left open there on to `E2`, and so on; it answers `true` only if no state is left at the end. Every step goes through the
`search` of `Search43.lean`, so nothing new is claimed about a state here. The states of one step are handed to `Task.spawn`: for the kernel `(Task.spawn f).get` IS
`f ()` (`spawn_get`, by `rfl`), so the theorems below speak of the plain recursion, and the value does not depend on the number of threads. -/

namespace SqPack.T2.Opus.N43.Prog43

theorem spawn_get {α : Type} (f : Unit → α) : (Task.spawn f).get = f () := rfl

/-- The same state, built anew. A state that is handed to a task is marked as shared, and every later count of references to it would be an atomic step; the copy belongs to
its thread alone. -/
def fresh (s : State) : State := s.map fun t => t.map fun p => p.map fun z => (z.1, z.2)

theorem fresh_eq (s : State) : fresh s = s := by simp [fresh]

/-- What the search from a state at depth `D` to depth `E` leaves open (nothing at all if it gives up), and its counters. -/
def onward (a b D E : Nat) (s0 : State) : Option (List State) × Cnt :=
  let s := fresh s0
  match search a b (mkTab a b) depthM limitN E D s (Array.ofFn (n := 45) fun i => mkInfo (get s i.val)) {} with
  | (none, c) => (none, c)
  | (some l, c) => (some l.rest, c)

def Cnt.add (c d : Cnt) : Cnt := ⟨c.nodes + d.nodes, c.ends + d.ends, c.srcs + d.srcs, c.pairs + d.pairs, c.corners + d.corners⟩

/-- The answers of a list of tasks: all states left open, in order; nothing if one search gave up. -/
def gather : List (Task (Option (List State) × Cnt)) → Cnt → Option (List State) × Cnt
  | [], c => (some [], c)
  | t :: ts, c =>
    match t.get with
    | (none, c1) => (none, c.add c1)
    | (some l, c1) =>
      match gather ts (c.add c1) with
      | (none, c2) => (none, c2)
      | (some r, c2) => (some (l ++ r), c2)

/-- Every state of the list from depth `D` to depth `E`, side by side. -/
def onwardAll (a b D E : Nat) (l : List State) (c : Cnt) : Option (List State) × Cnt :=
  gather (l.map fun s => Task.spawn fun _ => onward a b D E s) c

/-- Step by step through the depths `Es`; `true` if nothing is left at the end. The list of numbers says how many states each step has left open. -/
def wide (a b : Nat) : Nat → List Nat → List State → Cnt → List Nat → Bool × Cnt × List Nat
  | _, [], l, c, h => (l.isEmpty, c, h)
  | D, E :: Es, l, c, h =>
    match onwardAll a b D E l c with
    | (none, c) => (false, c, h)
    | (some r, c) => wide a b E Es r c (r.length :: h)

/-- The same with counters, for the program outside Lean. -/
def wideC (a b D : Nat) (Es : List Nat) : Bool × Cnt × List Nat :=
  match solve a b depthM limitN D (rootOf a b) with
  | (none, c) => (false, c, [])
  | (some l, c) => wide a b D Es l.rest c [l.rest.length]

/-- **The program for one class**, all of it in one evaluation. -/
def runWide (a b D : Nat) (Es : List Nat) : Bool := (wideC a b D Es).1

theorem onward_ref {a b D E : Nat} {s : State} {l : List State} (h : (onward a b D E s).1 = some l) (hl : ∀ t, t ∈ l → Ref a b t) : Ref a b s := by
  unfold onward at h
  dsimp only at h
  split at h
  · cases h
  · rename_i l' c e
    have e2 : l'.rest = l := Option.some.inj h
    have k : Ref a b (fresh s) := l'.ok fun t m => hl t (e2 ▸ m)
    rwa [fresh_eq] at k

theorem gather_ref {a b D E : Nat} : ∀ (l : List State) (c : Cnt) (r : List State),
    (gather (l.map fun s => Task.spawn fun _ => onward a b D E s) c).1 = some r → (∀ t, t ∈ r → Ref a b t) → ∀ s, s ∈ l → Ref a b s
  | [], _, _, _, _, s, m => by cases m
  | x :: xs, c, r, h, hr, s, m => by
      rw [List.map_cons] at h
      unfold gather at h
      rw [spawn_get] at h
      split at h
      · cases h
      · rename_i l1 c1 e1
        split at h
        · cases h
        · rename_i r2 c2 e2
          have e3 : l1 ++ r2 = r := Option.some.inj h
          rcases List.mem_cons.mp m with q | q
          · rw [q]
            exact onward_ref (l := l1) (by rw [e1]) fun t ht => hr t (e3 ▸ List.mem_append.mpr (Or.inl ht))
          · exact gather_ref xs (c.add c1) r2 (by rw [e2]) (fun t ht => hr t (e3 ▸ List.mem_append.mpr (Or.inr ht))) s q

theorem wide_ref {a b : Nat} : ∀ (Es : List Nat) (D : Nat) (l : List State) (c : Cnt) (h : List Nat), (wide a b D Es l c h).1 = true → ∀ s, s ∈ l → Ref a b s
  | [], _, l, _, _, w, s, m => by
      have w' : l.isEmpty = true := w
      rw [List.isEmpty_iff.mp w'] at m
      cases m
  | E :: Es, D, l, c, h, w, s, m => by
      unfold wide at w
      split at w
      · cases w
      · rename_i r c' e
        exact gather_ref l c r (by show (onwardAll a b D E l c).1 = some r; rw [e]) (wide_ref Es E r c' _ w) s m

/-- **A class from one evaluation.** -/
theorem ref_of_wide {a b D : Nat} {Es : List Nat} (h : runWide a b D Es = true) : Ref a b (rootOf a b) := by
  unfold runWide wideC at h
  split at h
  · cases h
  · rename_i l c e
    exact l.ok fun s m => wide_ref Es D l.rest c _ h s m

end SqPack.T2.Opus.N43.Prog43
