"""Build a Lean proof of the entire solution set from a checked factor identity."""

from .factor_identity import grade


def render_solution_set(row, certificate, x_min, y_min, pairs):
    """Return a fixed theorem and proof for mtai.lean_verifier.verify_proof.

    Only validated integers enter the Lean template. The equality in the
    theorem uses the original coefficients. Enumeration is checked inside
    Lean, including the possibility of a missing or extra solution.
    """
    if any(type(z) is not int or not 1 <= z <= 999 for z in (x_min, y_min)):
        raise ValueError("Expected positive lower bounds from 1 to 999")
    if type(certificate) is not str or not grade(row, certificate, eos=True)["valid"]:
        raise ValueError("Expected a correct identity in the original variables")
    a, b, c, d, n = map(int, certificate.split()[1:])
    p, q, r, s = (row[key] for key in "pqrs")
    if (p, q, r, s) != (a*c, a*d, b*c, n-b*d):
        raise ValueError("The identity does not expand to the supplied equation")
    if type(pairs) not in (list, tuple) or len(pairs) > n:
        raise ValueError("Expected a list of coordinate pairs")
    parsed = []
    for pair in pairs:
        if (type(pair) not in (tuple, list) or len(pair) != 2
                or any(type(z) is not int or not 1 <= z <= n for z in pair)):
            raise ValueError("Expected two bounded positive integer coordinates")
        parsed.append(tuple(pair))
    if len(set(parsed)) != len(parsed):
        raise ValueError("Duplicate solution")
    pairs = "[" + ", ".join(f"({x},{y})" for x, y in sorted(parsed)) + "]"
    statement = (f"∀ x y : Nat, ({x_min} ≤ x ∧ {y_min} ≤ y ∧ "
                 f"{p}*x*y = {s} + {q}*x + {r}*y) ↔ "
                 f"(x,y) ∈ ({pairs} : List (Nat × Nat))")
    proof = f"""by
let candidateFor (a b c d n loX loY u : Nat) : Option (Nat × Nat) :=
  let x := (u + b) / a
  let y := (n / u + d) / c
  if a*x-b = u ∧ loX ≤ x ∧ loY ≤ y ∧ (a*x-b)*(c*y-d) = n
    then some (x,y) else none

let solutions (a b c d n loX loY : Nat) : List (Nat × Nat) :=
  (List.range (n + 1)).filterMap (candidateFor a b c d n loX loY)

have exhaustive (a b c d n loX loY : Nat)
    (ha : 0 < a) (hc : 0 < c) (hn : 0 < n) (x y : Nat) :
    (loX ≤ x ∧ loY ≤ y ∧ (a*x-b)*(c*y-d) = n) ↔
    (x,y) ∈ solutions a b c d n loX loY := by
  unfold solutions
  rw [List.mem_filterMap]
  constructor
  · rintro ⟨hx, hy, h⟩
    have hp : 0 < (a*x-b)*(c*y-d) := h.symm ▸ hn
    have hu := Nat.pos_of_mul_pos_right hp
    have hv := Nat.pos_of_mul_pos_left hp
    have hbound : a*x-b ≤ n := Nat.le_of_dvd hn ⟨c*y-d, h.symm⟩
    have fx : (a*x-b + b) / a = x := by
      rw [Nat.sub_add_cancel (show b ≤ a*x by omega), Nat.mul_div_cancel_left x ha]
    have fy : (n / (a*x-b) + d) / c = y := by
      rw [Nat.div_eq_of_eq_mul_right hu h.symm,
        Nat.sub_add_cancel (show d ≤ c*y by omega), Nat.mul_div_cancel_left y hc]
    exact ⟨a*x-b, List.mem_range.mpr (Nat.lt_succ_of_le hbound),
      by simp [candidateFor, fx, fy, hx, hy, h]⟩
  · rintro ⟨u, _, hin⟩
    unfold candidateFor at hin
    dsimp only at hin
    split at hin
    · rename_i pass
      cases hin
      exact pass.2
    · contradiction

have expand (a b c d s x y : Nat)
    (hb : b < a) (hd : d < c) (hx : 0 < x) (hy : 0 < y) :
    a*c*x*y = s + a*d*x + b*c*y ↔ (a*x-b)*(c*y-d) = s+b*d := by
  have balance (u v : Nat) :
      (u+b)*(v+d) + b*d = u*v + (u+b)*d + b*(v+d) := by
    simp only [Nat.add_mul, Nat.mul_add]
    ac_rfl
  have equation := balance (a*x-b) (c*y-d)
  rw [Nat.sub_add_cancel (Nat.le_trans (Nat.le_of_lt hb) (Nat.le_mul_of_pos_right a hx)),
      Nat.sub_add_cancel (Nat.le_trans (Nat.le_of_lt hd) (Nat.le_mul_of_pos_right c hy)),
      show a*x*(c*y) = a*c*x*y by ac_rfl,
      show a*x*d = a*d*x by ac_rfl,
      show b*(c*y) = b*c*y by ac_rfl] at equation
  omega
have enumeration : solutions {a} {b} {c} {d} {n} {x_min} {y_min} = {pairs} := by
  decide +kernel
unfold MTAI.statement
intro x y
rw [← enumeration, ← exhaustive {a} {b} {c} {d} {n} {x_min} {y_min}
  (by decide) (by decide) (by decide)]
constructor
· rintro ⟨hx, hy, h⟩
  exact ⟨hx, hy, (expand {a} {b} {c} {d} {s} x y (by decide) (by decide)
    (by omega) (by omega)).mp h⟩
· rintro ⟨hx, hy, h⟩
  exact ⟨hx, hy, (expand {a} {b} {c} {d} {s} x y (by decide) (by decide)
    (by omega) (by omega)).mpr h⟩"""
    return statement, proof
