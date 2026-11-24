/-
Shared definitions for the Secret Santa formalization.
DO NOT EDIT without coordinating: every other file builds against these.

Conventions (paper notation in brackets):
* `m` is the number of non-last drawers, `n = m + 1` people in total.
* `i : Fin m` stands for person / paper `i.val + 1` of `[m]`.
-/
import Mathlib

open Finset

namespace SecretSanta

/-- Derangements of `Fin m`, as a `Finset`. [Der(m)] -/
def der (m : ℕ) : Finset (Equiv.Perm (Fin m)) :=
  univ.filter fun σ => ∀ i, σ i ≠ i

/-- `eps τ i = 1` iff person `i`'s own paper is still in the bag at their turn,
i.e. `τ⁻¹ i > i`. [ε_i(τ)] -/
def eps {m : ℕ} (τ : Equiv.Perm (Fin m)) (i : Fin m) : ℚ :=
  if i < τ.symm i then 1 else 0

/-- Lemma 4's sum. Person `i` (paper index `i.val + 1`) faces `n - (i.val+1) + 1 = m + 1 - i.val`
papers, minus one if their own paper is still in the bag. [Σ_τ ∏_i 1/(n-i+1-ε_i(τ))] -/
def derSum (m : ℕ) : ℚ :=
  ∑ τ ∈ der m, ∏ i : Fin m, 1 / ((m : ℚ) + 1 - i.val - eps τ i)

/-- The multiset `(1, 1/2, ..., 1/m)`. [h_m] -/
def hvec (m : ℕ) : Multiset ℚ :=
  (range m).val.map fun j : ℕ => 1 / ((j : ℚ) + 1)

/-- Form (4): Σ_{r=0}^m (-1)^r r! (m-r)! / n! · e_r(h_m). -/
def esymmForm (m : ℕ) : ℚ :=
  ∑ r ∈ range (m + 1),
    (-1) ^ r * ((r.factorial * (m - r).factorial : ℕ) : ℚ) / ((m + 1).factorial : ℚ)
      * (hvec m).esymm r

/-- Form (5): ∫_0^1 ∏_{j=1}^m (1 - (j+1)x/j) dx (with j shifted to j+1). -/
noncomputable def integralForm (m : ℕ) : ℝ :=
  ∫ x in (0 : ℝ)..1, ∏ j ∈ range m, (1 - ((j : ℝ) + 2) / ((j : ℝ) + 1) * x)

/-- Form (6): (1/n!) Σ_{r=0}^m (-1)^r [n, r+1] / C(m, r). -/
def stirlingForm (m : ℕ) : ℚ :=
  1 / ((m + 1).factorial : ℚ) *
    ∑ r ∈ range (m + 1),
      (-1) ^ r * (Nat.stirlingFirst (m + 1) (r + 1) : ℚ) / (m.choose r : ℚ)

/-- Integer form: Σ_{r=0}^m (-1)^r [n, r+1] r! (m-r)!  (equals n!·m!·p_n). -/
def intForm (m : ℕ) : ℤ :=
  ∑ r ∈ range (m + 1),
    (-1) ^ r * (Nat.stirlingFirst (m + 1) (r + 1) * r.factorial * (m - r).factorial : ℕ)

/-- The matrix `A` of Prop 6. Rows are drawers, columns papers. Paper `c` has index
`c.val + 1`, so `n - c = m - c.val`. -/
def A (m : ℕ) : Matrix (Fin m) (Fin m) ℚ := fun r c =>
  if r = c then 0 else if r < c then 1 else 1 + 1 / ((m : ℚ) - c.val)

/-- The perturbation `E = A - J`. -/
def E (m : ℕ) : Matrix (Fin m) (Fin m) ℚ := fun i c =>
  if i = c then -1 else if i < c then 0 else 1 / ((m : ℚ) - c.val)

/-- Partial permutations (non-attacking rook placements) on `Fin m × Fin m`. -/
def partialPerms (m : ℕ) : Finset (Finset (Fin m × Fin m)) :=
  univ.filter fun R => (R.image Prod.fst).card = R.card ∧ (R.image Prod.snd).card = R.card

/-- Weighted rook sum with `r` rooks. [W_r, but over all of `Fin m × Fin m`;
for `E m` the entries off the staircase vanish, so this agrees with the paper's W_r.] -/
def rookSum {R : Type*} [CommRing R] {m : ℕ} (M : Matrix (Fin m) (Fin m) R) (r : ℕ) : R :=
  ∑ P ∈ (partialPerms m).filter (fun P => P.card = r), ∏ p ∈ P, M p.1 p.2

end SecretSanta
