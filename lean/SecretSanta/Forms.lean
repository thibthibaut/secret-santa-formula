import SecretSanta.Defs

/-!
# The integral and Stirling forms of Theorem 2

* `esymmForm_eq_integralForm`: form (4) equals form (5);
* `esymmForm_eq_stirlingForm`: form (4) equals form (6);
* `intForm_eq`: the integer form equals `n! (n-1)! p_n`.
-/

open Finset

namespace SecretSanta

/-! ### The Beta integral for naturals -/

/-- `∫_0^1 x^a (1-x)^b dx = a! b! / (a+b+1)!`. -/
theorem beta_nat (a b : ℕ) :
    ∫ x in (0 : ℝ)..1, x ^ a * (1 - x) ^ b =
      ((a.factorial : ℝ) * (b.factorial : ℝ)) / ((a + b + 1).factorial : ℝ) := by
  induction b generalizing a with
  | zero =>
    simp only [pow_zero, mul_one, integral_pow, one_pow, ne_eq, Nat.add_eq_zero_iff,
      one_ne_zero, and_false, not_false_eq_true, zero_pow, sub_zero, Nat.factorial_zero,
      Nat.cast_one, add_zero, Nat.factorial_succ, Nat.cast_mul]
    have : (a.factorial : ℝ) ≠ 0 := by positivity
    field_simp
    push_cast
    ring
  | succ b ih =>
    have hfun : (fun x : ℝ => x ^ a * (1 - x) ^ (b + 1)) =
        fun x => x ^ a * (1 - x) ^ b - x ^ (a + 1) * (1 - x) ^ b := by
      funext x; ring
    rw [hfun, intervalIntegral.integral_sub (Continuous.intervalIntegrable (by fun_prop) _ _)
      (Continuous.intervalIntegrable (by fun_prop) _ _), ih, ih]
    have e1 : a + 1 + b + 1 = (a + b + 1) + 1 := by ring
    have e2 : a + (b + 1) + 1 = (a + b + 1) + 1 := by ring
    rw [e1, e2]
    simp only [Nat.factorial_succ, Nat.cast_mul]
    have : ((a + b).factorial : ℝ) ≠ 0 := by positivity
    have : (a.factorial : ℝ) ≠ 0 := by positivity
    field_simp
    push_cast
    ring

/-! ### Homogeneous Vieta -/

theorem prod_mul_add_eq_sum {R : Type*} [CommRing R] (s : Finset ℕ) (f : ℕ → R) (u v : R) :
    ∏ j ∈ s, (u * f j + v) =
      ∑ r ∈ range (#s + 1), (∑ t ∈ powersetCard r s, ∏ j ∈ t, f j) * u ^ r * v ^ (#s - r) := by
  rw [prod_add, ← sum_fiberwise_of_maps_to (t := range (#s + 1)) (g := card)
    (fun t ht => mem_range.2 (Nat.lt_succ_of_le (card_le_card (mem_powerset.1 ht))))]
  refine sum_congr rfl fun r _ => ?_
  rw [← powersetCard_eq_filter]
  rw [sum_mul, sum_mul]
  refine sum_congr rfl fun t ht => ?_
  rw [mem_powersetCard] at ht
  rw [prod_mul_distrib, prod_const, prod_const, card_sdiff_of_subset ht.1, ht.2]
  ring

theorem hvec_eq (m : ℕ) : hvec m = (range m).val.map (fun j : ℕ => 1 / ((j : ℚ) + 1)) := by
  unfold hvec
  simp [Multiset.map_map]

theorem esymm_hvec_real (m r : ℕ) :
    (((hvec m).esymm r : ℚ) : ℝ) =
      ∑ t ∈ powersetCard r (range m), ∏ j ∈ t, (1 / ((j : ℝ) + 1)) := by
  rw [hvec_eq, Finset.esymm_map_val]
  push_cast
  rfl

theorem esymmForm_eq_integralForm (m : ℕ) : ((esymmForm m : ℚ) : ℝ) = integralForm m := by
  unfold integralForm
  have hfun : (fun x : ℝ => ∏ j ∈ range m, (1 - ((j : ℝ) + 2) / ((j : ℝ) + 1) * x)) =
      fun x => ∑ r ∈ range (m + 1),
        (((hvec m).esymm r : ℚ) : ℝ) * (-1) ^ r * (x ^ r * (1 - x) ^ (m - r)) := by
    funext x
    have : ∀ j ∈ range m, (1 - ((j : ℝ) + 2) / ((j : ℝ) + 1) * x) =
        (-x) * (1 / ((j : ℝ) + 1)) + (1 - x) := by
      intro j _
      have : (j : ℝ) + 1 ≠ 0 := by positivity
      field_simp
      ring
    rw [prod_congr rfl this, prod_mul_add_eq_sum, card_range]
    refine sum_congr rfl fun r _ => ?_
    rw [esymm_hvec_real, neg_pow]
    ring
  rw [hfun, intervalIntegral.integral_finsetSum
    (fun r _ => Continuous.intervalIntegrable (by fun_prop) _ _)]
  unfold esymmForm
  push_cast
  refine sum_congr rfl fun r hr => ?_
  rw [intervalIntegral.integral_const_mul, beta_nat]
  have : r + (m - r) = m := by
    have := mem_range.1 hr
    omega
  rw [this]
  ring

/-! ### Stirling form -/

theorem esymm_cons_succ {R : Type*} [CommSemiring R] (a : R) (s : Multiset R) (k : ℕ) :
    (a ::ₘ s).esymm (k + 1) = s.esymm (k + 1) + a * s.esymm k := by
  simp only [Multiset.esymm, Multiset.powersetCard_cons, Multiset.map_add, Multiset.sum_add,
    Multiset.map_map, Function.comp_def, Multiset.prod_cons, Multiset.sum_map_mul_left]

theorem hvec_succ (m : ℕ) : hvec (m + 1) = (1 / ((m : ℚ) + 1)) ::ₘ hvec m := by
  rw [hvec_eq, hvec_eq, range_val, range_val, Multiset.range_succ, Multiset.map_cons]

/-- `e_r(1, 1/2, ..., 1/m) = [m+1, r+1] / m!`. -/
theorem esymm_hvec (m r : ℕ) :
    (hvec m).esymm r = (Nat.stirlingFirst (m + 1) (r + 1) : ℚ) / (m.factorial : ℚ) := by
  induction m generalizing r with
  | zero =>
    cases r with
    | zero => simp [Nat.stirlingFirst_one_right]
    | succ r =>
      rw [Multiset.esymm_of_card_lt (by simp [hvec]),
        Nat.stirlingFirst_eq_zero_of_lt (by omega)]
      simp
  | succ m ih =>
    cases r with
    | zero =>
      rw [Multiset.esymm_zero, Nat.stirlingFirst_one_right]
      have : ((m + 1).factorial : ℚ) ≠ 0 := by positivity
      field_simp
    | succ r =>
      rw [hvec_succ, esymm_cons_succ, ih, ih, Nat.stirlingFirst_succ_succ (m + 1) (r + 1),
        Nat.factorial_succ]
      push_cast
      have : (m.factorial : ℚ) ≠ 0 := by positivity
      field_simp

theorem esymmForm_eq_stirlingForm (m : ℕ) : esymmForm m = stirlingForm m := by
  unfold esymmForm stirlingForm
  rw [mul_sum]
  refine sum_congr rfl fun r hr => ?_
  have hrm : r ≤ m := by have := mem_range.1 hr; omega
  rw [esymm_hvec]
  have h := Nat.choose_mul_factorial_mul_factorial hrm
  have hc : (m.choose r : ℚ) * r.factorial * (m - r).factorial = m.factorial := by
    exact_mod_cast h
  have : (m.choose r : ℚ) ≠ 0 := by exact_mod_cast (Nat.choose_pos hrm).ne'
  have : (m.factorial : ℚ) ≠ 0 := by positivity
  have : ((m + 1).factorial : ℚ) ≠ 0 := by positivity
  rw [← hc]
  push_cast
  field_simp

theorem intForm_eq (m : ℕ) :
    ((intForm m : ℤ) : ℚ) = ((m + 1).factorial : ℚ) * (m.factorial : ℚ) * esymmForm m := by
  unfold intForm esymmForm
  rw [mul_sum]
  push_cast
  refine sum_congr rfl fun r _ => ?_
  rw [esymm_hvec]
  have : (m.factorial : ℚ) ≠ 0 := by positivity
  have : ((m + 1).factorial : ℚ) ≠ 0 := by positivity
  field_simp

end SecretSanta

#print axioms SecretSanta.esymmForm_eq_integralForm
#print axioms SecretSanta.esymmForm_eq_stirlingForm
#print axioms SecretSanta.intForm_eq
