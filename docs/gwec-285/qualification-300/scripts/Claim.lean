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
