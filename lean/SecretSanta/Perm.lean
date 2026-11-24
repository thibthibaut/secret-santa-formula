import SecretSanta.Defs

/-!
# Lemma 5 and Proposition 6: the derangement sum as a permanent

`A m = J + E m`, and `derSum m = perm (A m) / (m+1)!`.
-/

open Finset

namespace SecretSanta

theorem A_eq_one_add_E (m : ℕ) : A m = Matrix.of (fun _ _ => (1 : ℚ)) + E m := by
  ext r c
  simp only [A, E, Matrix.add_apply, Matrix.of_apply]
  split_ifs <;> ring

/-- `∏_{j<m} (j + 2) = (m+1)!`. -/
lemma prod_range_add_two (m : ℕ) : ∏ j ∈ range m, ((j : ℚ) + 2) = ((m + 1).factorial : ℚ) := by
  induction m with
  | zero => simp
  | succ k ih =>
    rw [prod_range_succ, ih, Nat.factorial_succ (k + 1)]
    push_cast; ring

/-- `∏_{i : Fin m} (m + 1 - i) = (m+1)!`. -/
lemma prod_fin_sub (m : ℕ) :
    ∏ i : Fin m, ((m : ℚ) + 1 - i.val) = ((m + 1).factorial : ℚ) := by
  rw [Fin.prod_univ_eq_prod_range (fun i => (m : ℚ) + 1 - i) m,
    ← Finset.prod_range_reflect, ← prod_range_add_two]
  refine prod_congr rfl fun j hj => ?_
  have hj : j < m := mem_range.mp hj
  rw [Nat.cast_sub (by omega), Nat.cast_sub (by omega)]
  push_cast; ring

/-- Lemma 5, pointwise: each factor of a derangement term splits off `1/(m+1-i)`. -/
lemma factor_eq {m : ℕ} (τ : Equiv.Perm (Fin m)) (hτ : τ ∈ der m) (i : Fin m) :
    1 / ((m : ℚ) + 1 - i.val - eps τ i) = 1 / ((m : ℚ) + 1 - i.val) * A m (τ.symm i) i := by
  have hfix : τ.symm i ≠ i := by
    intro h
    have := (mem_filter.mp hτ).2 i
    apply this
    conv_lhs => rw [← h]
    simp
  have hi : (i.val : ℚ) < m := by exact_mod_cast i.isLt
  have h1 : (m : ℚ) - i.val ≠ 0 := by linarith
  have h2 : (m : ℚ) + 1 - i.val ≠ 0 := by linarith
  simp only [eps, A, hfix, ↓reduceIte]
  by_cases hlt : i < τ.symm i
  · have : ¬ τ.symm i < i := fun h => lt_asymm h hlt
    simp only [hlt, this, ↓reduceIte]
    rw [show (m : ℚ) + 1 - i.val - 1 = m - i.val by ring]
    field_simp
    ring
  · have : τ.symm i < i := lt_of_le_of_ne (not_lt.mp hlt) hfix
    simp only [hlt, this, ↓reduceIte]
    simp

lemma mem_der_inv {m : ℕ} (τ : Equiv.Perm (Fin m)) : τ⁻¹ ∈ der m ↔ τ ∈ der m := by
  simp only [der, mem_filter, mem_univ, true_and]
  constructor
  · intro h i hi
    apply h i
    rw [Equiv.Perm.inv_eq_iff_eq]; exact hi.symm
  · intro h i hi
    apply h i
    rw [Equiv.Perm.inv_eq_iff_eq] at hi; exact hi.symm

theorem derSum_eq_permanent (m : ℕ) :
    derSum m = (A m).permanent / ((m + 1).factorial : ℚ) := by
  have hfac : ((m + 1).factorial : ℚ) ≠ 0 := by positivity
  -- each derangement term
  have hterm : ∀ τ ∈ der m, ∏ i : Fin m, 1 / ((m : ℚ) + 1 - i.val - eps τ i)
      = (∏ i : Fin m, A m (τ⁻¹ i) i) / ((m + 1).factorial : ℚ) := by
    intro τ hτ
    rw [prod_congr rfl fun i _ => factor_eq τ hτ i, prod_mul_distrib, ← prod_fin_sub m]
    simp only [one_div, prod_inv_distrib, Equiv.Perm.inv_def]
    ring
  -- the permanent only sees derangements
  have hperm : (A m).permanent = ∑ τ ∈ der m, ∏ i : Fin m, A m (τ⁻¹ i) i := by
    rw [Matrix.permanent, ← Equiv.sum_comp (Equiv.inv (Equiv.Perm (Fin m)))]
    simp only [Equiv.inv_apply]
    rw [der, sum_filter]
    refine sum_congr rfl fun τ _ => ?_
    split_ifs with h
    · rfl
    · simp only [not_forall, not_not] at h
      obtain ⟨i, hi⟩ := h
      refine prod_eq_zero (mem_univ i) ?_
      have : τ⁻¹ i = i := by rw [Equiv.Perm.inv_eq_iff_eq]; exact hi.symm
      simp [A, this]
  rw [derSum, sum_congr rfl hterm, hperm, sum_div]

end SecretSanta

#print axioms SecretSanta.A_eq_one_add_E
#print axioms SecretSanta.derSum_eq_permanent
