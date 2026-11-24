/-
Theorem 2 (glue). Depends on the parallel files; compiled once they are done.
-/
import SecretSanta.JE
import SecretSanta.Rook
import SecretSanta.Perm
import SecretSanta.Forms
import SecretSanta.Process

open Finset

namespace SecretSanta

/-- Form (4): the derangement sum of Lemma 4 equals the e_r sum. -/
theorem derSum_eq_esymmForm (m : ℕ) : derSum m = esymmForm m := by
  rw [derSum_eq_permanent, A_eq_one_add_E, permanent_one_add, esymmForm, Finset.sum_div]
  refine Finset.sum_congr rfl fun r hr => ?_
  rw [rookSum_E]
  have hr' : r ≤ m := Nat.lt_succ_iff.mp (Finset.mem_range.mp hr)
  push_cast
  ring

/-- **Theorem 2.** For the Secret Santa draw with redraws on `n = m + 1` people (any turn kernel
satisfying the redraw equation), the failure probability equals forms (4), (5) and (6). -/
theorem main_theorem (m : ℕ) (turn : Finset (Fin (m + 1)) → Fin (m + 1) → PMF (Fin (m + 1)))
    (hturn : ∀ B i, 2 ≤ B.card → IsRedraw B i (turn B i)) :
    failProb m turn = ENNReal.ofReal (esymmForm m : ℝ) ∧
    failProb m turn = ENNReal.ofReal (integralForm m) ∧
    failProb m turn = ENNReal.ofReal (stirlingForm m : ℝ) := by
  have h := failProb_eq m turn hturn
  rw [derSum_eq_esymmForm] at h
  refine ⟨h, ?_, ?_⟩
  · rw [h, esymmForm_eq_integralForm]
  · rw [h, esymmForm_eq_stirlingForm]

/-- Integer form: `n! (n-1)! p_n = Σ_r (-1)^r [n, r+1] r! (n-1-r)!`. -/
theorem main_theorem_int (m : ℕ) (turn : Finset (Fin (m + 1)) → Fin (m + 1) → PMF (Fin (m + 1)))
    (hturn : ∀ B i, 2 ≤ B.card → IsRedraw B i (turn B i)) :
    failProb m turn = ENNReal.ofReal
      ((intForm m : ℝ) / (((m + 1).factorial : ℝ) * (m.factorial : ℝ))) := by
  rw [(main_theorem m turn hturn).1]
  congr 1
  have h := intForm_eq m
  have hq : esymmForm m = (intForm m : ℚ) / (((m + 1).factorial : ℚ) * (m.factorial : ℚ)) := by
    rw [h]; field_simp
  rw [hq]; push_cast; rfl

end SecretSanta
