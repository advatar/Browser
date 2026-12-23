-- Per-event model of Align receiver-attribution/2. Trusted inputs are abstract.
namespace Claim
def reconcile (owner : Option Nat) (attempt : Nat) (valid direct : Bool) :=
  match owner with
  | some n => some n
  | none => if valid && direct then some attempt else none

theorem no_direct (a : Nat) (v : Bool) : reconcile none a v false = none := by
  simp [reconcile]
theorem no_valid (a : Nat) (d : Bool) : reconcile none a false d = none := by
  simp [reconcile]
theorem immutable (a b : Nat) (v d : Bool) :
    reconcile (some a) b v d = some a := rfl
theorem unique_claim (a b : Nat) (v d : Bool) :
    reconcile (reconcile none a true true) b v d = some a := rfl
theorem delayed (a : Nat) :
    reconcile (reconcile none a true false) a true true = some a := rfl
#print axioms unique_claim
#print axioms delayed
end Claim

namespace Claim
-- One receiver event, serialized proposals. The two Booleans are supplied
-- by the verifier and the independent read. Restart contributes no claim.
def replay (owner : Option Nat) : List (Nat × Bool × Bool) → Option Nat
  | [] => owner
  | (attempt,valid,direct) :: tail =>
    replay (reconcile owner attempt valid direct) tail

theorem restart_stable (a : Nat) (tail : List (Nat × Bool × Bool)) :
    replay (some a) tail = some a := by
  induction tail with
  | nil => rfl
  | cons p tail ih =>
    rcases p with ⟨b,v,d⟩
    exact ih

theorem no_promotion (xs : List (Nat × Bool × Bool))
    (h : ∀ p ∈ xs, (p.2.1 && p.2.2) = false) : replay none xs = none := by
  induction xs with
  | nil => rfl
  | cons p tail ih =>
    rcases p with ⟨a,v,d⟩
    have absent : (v && d) = false := h (a,v,d) (by simp)
    simp only [replay, reconcile, absent, Bool.false_eq_true, ite_false]
    exact ih (fun p hp => h p (List.mem_cons_of_mem _ hp))

#print axioms restart_stable
#print axioms no_promotion
end Claim
