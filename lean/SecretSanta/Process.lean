import SecretSanta.Defs

/-!
# The Secret Santa process (Definition 1, Lemmas 3 and 4)

* `IsRedraw B i D`: `D` is the law of one turn of person `i` facing bag `B` under the real
  rule "draw uniformly from the whole bag; if it is your own name, put it back and redraw",
  encoded by the fixed-point equation `D = unif B >>= fun x => if x = i then D else pure x`.
* `isRedraw_iff`: for `|B| ≥ 2` this equation has exactly one solution, the uniform law on
  `B \ {i}` (`B.erase i`). This is the rejection-sampling paragraph after Definition 1.
* `draws turn k`: the papers drawn by persons `0, …, k-1` (most recent first), where person
  `k` draws from the current bag with the kernel `turn bag k`.
* `failProb m turn`: the probability that the bag left after the `m` non-last persons drew is
  `{Fin.last m}`.
* `failProb_eq`: for every kernel satisfying the redraw equation whenever `|B| ≥ 2`,
  `failProb m turn = ENNReal.ofReal (derSum m)` (the rational `derSum m` cast to `ℝ`).
-/

open Finset
open scoped ENNReal

namespace SecretSanta

/-! ## One turn: the redraw fixed point -/

section Redraw

variable {α : Type*} [DecidableEq α]

/-- The uniform distribution on a nonempty finset `s`. -/
noncomputable def unif (s : Finset α) (hs : s.Nonempty) : PMF α :=
  PMF.ofFinset (fun a => if a ∈ s then (#s : ℝ≥0∞)⁻¹ else 0) s
    (by
      rw [Finset.sum_ite_of_true (fun _ h => h), Finset.sum_const, nsmul_eq_mul]
      exact ENNReal.mul_inv_cancel (by simpa using hs.ne_empty) (by simp))
    (fun _ ha => by simp [ha])

theorem unif_apply (s : Finset α) (hs : s.Nonempty) (a : α) :
    unif s hs a = if a ∈ s then (#s : ℝ≥0∞)⁻¹ else 0 := rfl

/-- `D` is the law of one turn of person `i` facing the bag `B`: draw uniformly from `B`;
if the paper is `i`'s own, start the turn over, otherwise keep it. -/
def IsRedraw (B : Finset α) (i : α) (D : PMF α) : Prop :=
  ∃ hB : B.Nonempty, D = (unif B hB).bind fun x => if x = i then D else PMF.pure x

/-- The right-hand side of the redraw equation, evaluated at `y`. -/
theorem redraw_rhs_apply (B : Finset α) (hB : B.Nonempty) (i : α) (D : PMF α) (y : α) :
    ((unif B hB).bind fun x => if x = i then D else PMF.pure x) y =
      (#B : ℝ≥0∞)⁻¹ * ((if i ∈ B then D y else 0) + if y ∈ B ∧ y ≠ i then 1 else 0) := by
  rw [PMF.bind_apply, tsum_eq_sum (s := B) (fun x hx => by simp [unif_apply, hx])]
  rw [Finset.sum_congr rfl (g := fun x => (#B : ℝ≥0∞)⁻¹ *
      ((if x = i then D y else 0) + if y = x ∧ x ≠ i then 1 else 0)) (fun x hx => by
    by_cases hxi : x = i
    · subst hxi; simp [unif_apply, hx]
    · simp [unif_apply, hx, hxi, PMF.pure_apply])]
  simp only [ite_and]
  rw [← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_ite_eq', Finset.sum_ite_eq]

theorem erase_nonempty {B : Finset α} {i : α} (hB2 : 2 ≤ #B) : (B.erase i).Nonempty := by
  rw [← Finset.card_pos]
  have := Finset.pred_card_le_card_erase (s := B) (a := i)
  omega

/-- **Redraw lemma.** For a bag with at least two papers, the redraw equation has exactly one
solution: the uniform distribution on `B \ {i}`. (If `i ∉ B`, then `B.erase i = B`.) -/
theorem isRedraw_iff {B : Finset α} {i : α} (hB2 : 2 ≤ #B) (D : PMF α) :
    IsRedraw B i D ↔ D = unif (B.erase i) (erase_nonempty hB2) := by
  have hB : B.Nonempty := Finset.card_pos.mp (by omega)
  constructor
  · rintro ⟨hB, hD⟩
    ext y
    have e := congrArg (fun P : PMF α => P y) hD
    simp only [redraw_rhs_apply] at e
    rw [unif_apply]
    by_cases hi : i ∈ B
    · have hk := Finset.card_erase_add_one hi
      set k := #(B.erase i)
      have hk0 : (k : ℝ≥0∞) ≠ 0 := by simp; omega
      have hN : (#B : ℝ≥0∞) ≠ 0 := by simp; omega
      have e' := congrArg ((#B : ℝ≥0∞) * ·) e
      simp only [← mul_assoc, ENNReal.mul_inv_cancel hN (ENNReal.natCast_ne_top _), one_mul] at e'
      rw [← hk, Nat.cast_add, Nat.cast_one, add_mul, one_mul] at e'
      have hfin := PMF.apply_ne_top D y
      by_cases hy : y ∈ B.erase i
      · rw [Finset.mem_erase] at hy
        simp only [hi, hy, ite_true, ne_eq, not_false_eq_true, and_self] at e'
        rw [add_comm (D y) 1, ENNReal.add_left_inj hfin] at e'
        rw [ite_eq_left (Finset.mem_erase.mpr hy)]
        exact ENNReal.eq_inv_of_mul_eq_one_left (by rw [mul_comm]; exact e')
      · have hy' : ¬ (y ∈ B ∧ y ≠ i) := fun h => hy (Finset.mem_erase.mpr ⟨h.2, h.1⟩)
        simp only [hi, ite_true, hy', ite_false, add_zero] at e'
        replace e' : (k : ℝ≥0∞) * D y + D y = 0 + D y := by rw [zero_add]; exact e'
        rw [ENNReal.add_left_inj hfin, mul_eq_zero] at e'
        simp only [hy, ite_false]
        exact e'.resolve_left hk0
    · rw [Finset.erase_eq_of_notMem hi]
      by_cases hy : y ∈ B
      · have hyi : y ≠ i := fun h => hi (h ▸ hy)
        simpa [hi, hy, hyi] using e
      · simpa [hi, hy] using e
  · rintro rfl
    refine ⟨hB, ?_⟩
    ext y
    rw [redraw_rhs_apply, unif_apply]
    by_cases hi : i ∈ B
    · have hk := Finset.card_erase_add_one hi
      set k := #(B.erase i)
      have hk0 : (k : ℝ≥0∞) ≠ 0 := by simp; omega
      rw [← hk, Nat.cast_add, Nat.cast_one]
      by_cases hy : y ∈ B.erase i
      · have hy' := Finset.mem_erase.mp hy
        simp only [hy, hi, hy'.1, hy'.2, ite_true, ne_eq, not_false_eq_true, and_self]
        have : (k : ℝ≥0∞)⁻¹ + 1 = (k : ℝ≥0∞)⁻¹ * (k + 1) := by
          rw [mul_add, ENNReal.inv_mul_cancel hk0 (ENNReal.natCast_ne_top _), mul_one, add_comm]
        rw [this, mul_left_comm, ENNReal.inv_mul_cancel (by simp) (by simp), mul_one]
      · have hy' : ¬ (y ∈ B ∧ y ≠ i) := fun h => hy (Finset.mem_erase.mpr ⟨h.2, h.1⟩)
        simp [hy, hy', hi]
    · rw [Finset.erase_eq_of_notMem hi]
      by_cases hy : y ∈ B
      · have hyi : y ≠ i := fun h => hi (h ▸ hy)
        simp [hi, hy, hyi]
      · simp [hi, hy]

/-- If `i ∉ B`, the redraw equation forces `D` to be uniform on the whole bag `B`. -/
theorem isRedraw_iff_of_notMem {B : Finset α} {i : α} (hB : B.Nonempty) (hi : i ∉ B)
    (D : PMF α) : IsRedraw B i D ↔ D = unif B hB := by
  constructor
  · rintro ⟨hB', hD⟩
    ext y
    have e := congrArg (fun P : PMF α => P y) hD
    simp only [redraw_rhs_apply] at e
    rw [e, unif_apply]
    by_cases hy : y ∈ B
    · have hyi : y ≠ i := fun h => hi (h ▸ hy)
      simp [hi, hy, hyi]
    · simp [hi, hy]
  · rintro rfl
    refine ⟨hB, ?_⟩
    ext y
    rw [redraw_rhs_apply, unif_apply]
    by_cases hy : y ∈ B
    · have hyi : y ≠ i := fun h => hi (h ▸ hy)
      simp [hi, hy, hyi]
    · simp [hi, hy]

/-- A concrete kernel: uniform on `B \ {i}` (junk value `pure i` when that set is empty). -/
noncomputable def redrawUnif (B : Finset α) (i : α) : PMF α :=
  if h : (B.erase i).Nonempty then unif (B.erase i) h else PMF.pure i

/-- Existence: `redrawUnif` satisfies the redraw equation whenever `|B| ≥ 2`. -/
theorem isRedraw_redrawUnif {B : Finset α} (i : α) (hB2 : 2 ≤ #B) :
    IsRedraw B i (redrawUnif B i) := by
  rw [isRedraw_iff hB2, redrawUnif]
  simp only [erase_nonempty hB2, dite_true]

end Redraw

/-! ## The process -/

variable {m : ℕ}

/-- The bag once the papers in `l` have been drawn. -/
def bag (l : List (Fin (m + 1))) : Finset (Fin (m + 1)) := univ \ l.toFinset

/-- `draws turn k` is the law of the papers drawn by persons `0, …, k-1`, most recent first:
`[X_{k-1}, …, X_0]`. Person `k` is the owner of paper `k`, and draws `X_k` from the current bag
`B_k = bag [X_{k-1}, …, X_0]` with law `turn B_k k`. -/
noncomputable def draws (turn : Finset (Fin (m + 1)) → Fin (m + 1) → PMF (Fin (m + 1))) :
    ℕ → PMF (List (Fin (m + 1)))
  | 0 => PMF.pure []
  | k + 1 => (draws turn k).bind fun l => (turn (bag l) (Fin.ofNat (m + 1) k)).map (· :: l)

/-- The failure probability: after the `m` persons `0, …, m-1` drew, the bag is the last paper
alone. -/
noncomputable def failProb (m : ℕ)
    (turn : Finset (Fin (m + 1)) → Fin (m + 1) → PMF (Fin (m + 1))) : ℝ≥0∞ :=
  (draws turn m).map bag {Fin.last m}

/-! ## Basic facts about the process -/

section Process

variable (turn : Finset (Fin (m + 1)) → Fin (m + 1) → PMF (Fin (m + 1)))

theorem mem_bag {l : List (Fin (m + 1))} {x : Fin (m + 1)} : x ∈ bag l ↔ x ∉ l := by
  simp [bag]

theorem card_bag {l : List (Fin (m + 1))} (hl : l.Nodup) : #(bag l) = m + 1 - l.length := by
  rw [bag, Finset.card_sdiff_of_subset (Finset.subset_univ _), Finset.card_univ,
    Fintype.card_fin, List.toFinset_card_of_nodup hl]

theorem draws_succ_cons (k : ℕ) (x : Fin (m + 1)) (l : List (Fin (m + 1))) :
    draws turn (k + 1) (x :: l) = draws turn k l * turn (bag l) (Fin.ofNat (m + 1) k) x := by
  rw [draws, PMF.bind_apply, tsum_eq_single l]
  · rw [PMF.map_apply, tsum_eq_single x]
    · simp
    · intro b hb; simp [Ne.symm hb]
  · intro l' hl'
    rw [PMF.map_apply]
    simp [Ne.symm hl']

theorem draws_succ_nil (k : ℕ) : draws turn (k + 1) [] = 0 := by
  simp [draws, PMF.bind_apply, PMF.map_apply]

variable {turn}

/-- Under the redraw hypothesis, a turn with at least two papers in the bag is uniform on
`B \ {i}`. -/
theorem turn_apply (hturn : ∀ B i, 2 ≤ #B → IsRedraw B i (turn B i)) {B : Finset (Fin (m + 1))}
    (hB : 2 ≤ #B) (i x : Fin (m + 1)) :
    turn B i x = if x ∈ B.erase i then (#(B.erase i) : ℝ≥0∞)⁻¹ else 0 := by
  rw [(isRedraw_iff hB _).mp (hturn B i hB), unif_apply]

/-- Every possible draw sequence of length `k ≤ m` lists distinct papers, and nobody drew their
own paper. (Recall that the list is most recent first: `l[j]` was drawn by person
`l.length - 1 - j`.) -/
theorem draws_support (hturn : ∀ B i, 2 ≤ #B → IsRedraw B i (turn B i)) :
    ∀ k ≤ m, ∀ l, draws turn k l ≠ 0 →
      l.length = k ∧ l.Nodup ∧ ∀ j (h : j < l.length), l[j] ≠ Fin.ofNat (m + 1) (l.length - 1 - j)
  | 0, _, l, hl => by
    have : l = [] := by
      by_contra h; exact hl (by simp [draws, PMF.pure_apply, h])
    subst this; simp
  | k + 1, hk, l, hl => by
    cases l with
    | nil => exact absurd (draws_succ_nil turn k) hl
    | cons x l =>
      rw [draws_succ_cons, mul_ne_zero_iff] at hl
      obtain ⟨hlen, hnd, hP⟩ := draws_support hturn k (by omega) l hl.1
      have hcard : 2 ≤ #(bag l) := by rw [card_bag hnd]; omega
      have hx := hl.2
      rw [turn_apply hturn hcard] at hx
      have hx' : x ∈ (bag l).erase (Fin.ofNat (m + 1) k) := by
        by_contra h; exact hx (by simp only [h, ite_false])
      rw [Finset.mem_erase, mem_bag] at hx'
      refine ⟨by simp [hlen], List.nodup_cons.mpr ⟨hx'.2, hnd⟩, ?_⟩
      intro j hj
      cases j with
      | zero => simpa [hlen] using hx'.1
      | succ j =>
        simp only [List.getElem_cons_succ, List.length_cons]
        have := hP j (by simpa using hj)
        convert this using 2
        simp at hj; omega

end Process

/-! ## Draw sequences given by a permutation -/

section Perm

/-- The paper drawn by person `j` when persons `0, …, m-1` draw `τ 0, …, τ (m-1)`;
`τ j : Fin m` is seen as a paper in `Fin (m+1)` by `Fin.castSucc`. (Junk value for `j ≥ m`.) -/
def tf (τ : Equiv.Perm (Fin m)) (j : ℕ) : Fin (m + 1) :=
  if h : j < m then (τ ⟨j, h⟩).castSucc else Fin.last m

/-- The draw list of the first `k` persons following `τ`, most recent first:
`[τ (k-1), …, τ 0]`. -/
def pre (τ : Equiv.Perm (Fin m)) : ℕ → List (Fin (m + 1))
  | 0 => []
  | k + 1 => tf τ k :: pre τ k

variable (τ : Equiv.Perm (Fin m))

theorem length_pre (k : ℕ) : (pre τ k).length = k := by
  induction k <;> simp [pre, *]

theorem mem_pre {k : ℕ} {x : Fin (m + 1)} : x ∈ pre τ k ↔ ∃ j < k, tf τ j = x := by
  induction k with
  | zero => simp [pre]
  | succ k ih =>
    simp only [pre, List.mem_cons, ih]
    constructor
    · rintro (h | ⟨j, hj, h⟩)
      · exact ⟨k, by omega, h.symm⟩
      · exact ⟨j, by omega, h⟩
    · rintro ⟨j, hj, h⟩
      rcases Nat.lt_succ_iff_lt_or_eq.mp hj with hj | rfl
      · exact Or.inr ⟨j, hj, h⟩
      · exact Or.inl h.symm

theorem getElem_pre {k j : ℕ} (h : j < (pre τ k).length) : (pre τ k)[j] = tf τ (k - 1 - j) := by
  induction k generalizing j with
  | zero => simp [pre] at h
  | succ k ih =>
    cases j with
    | zero => simp [pre]
    | succ j =>
      simp only [pre, List.getElem_cons_succ]
      rw [ih]
      congr 1
      simp [length_pre] at h
      omega

theorem tf_of_lt {j : ℕ} (h : j < m) : tf τ j = (τ ⟨j, h⟩).castSucc := by
  simp [tf, h]

theorem tf_inj {j j' : ℕ} (hj : j < m) (hj' : j' < m) (h : tf τ j = tf τ j') : j = j' := by
  rw [tf_of_lt τ hj, tf_of_lt τ hj', Fin.castSucc_inj, τ.apply_eq_iff_eq] at h
  exact congrArg Fin.val h

theorem nodup_pre {k : ℕ} (hk : k ≤ m) : (pre τ k).Nodup := by
  induction k with
  | zero => simp [pre]
  | succ k ih =>
    refine List.nodup_cons.mpr ⟨?_, ih (by omega)⟩
    rw [mem_pre]
    rintro ⟨j, hj, h⟩
    have := tf_inj τ (by omega) (by omega) h
    omega

theorem ofNat_eq_castSucc {j : ℕ} (h : j < m) :
    Fin.ofNat (m + 1) j = (⟨j, h⟩ : Fin m).castSucc := by
  ext; simp [Nat.mod_eq_of_lt (by omega : j < m + 1)]

variable {τ}

theorem tf_ne (hτ : τ ∈ der m) {j : ℕ} (h : j < m) : tf τ j ≠ Fin.ofNat (m + 1) j := by
  rw [tf_of_lt τ h, ofNat_eq_castSucc h, Ne, Fin.castSucc_inj]
  exact (Finset.mem_filter.mp hτ).2 _

/-- Person `i`'s own paper is still in the bag at their turn iff `i < τ⁻¹ i`, i.e. `eps τ i = 1`. -/
theorem ofNat_mem_bag_pre (hτ : τ ∈ der m) (i : Fin m) :
    Fin.ofNat (m + 1) i ∈ bag (pre τ i) ↔ i < τ.symm i := by
  have hder := (Finset.mem_filter.mp hτ).2
  rw [mem_bag, mem_pre, ofNat_eq_castSucc i.isLt]
  constructor
  · intro h
    by_contra hlt
    have hne : τ.symm i ≠ i := fun e => hder i (by simpa using congrArg τ e.symm)
    have hlt' : (τ.symm i).val < i.val := by
      have := lt_of_le_of_ne (not_lt.mp hlt) hne; exact this
    exact h ⟨(τ.symm i).val, hlt', by simp [tf_of_lt τ (τ.symm i).isLt]⟩
  · rintro h ⟨j, hj, e⟩
    rw [tf_of_lt τ (by omega), Fin.castSucc_inj] at e
    have : τ.symm i = ⟨j, by omega⟩ := by rw [Equiv.symm_apply_eq, e]
    rw [this] at h
    exact absurd hj (not_lt.mpr (le_of_lt h))

theorem card_bag_pre (τ : Equiv.Perm (Fin m)) {k : ℕ} (hk : k ≤ m) :
    #(bag (pre τ k)) = m + 1 - k := by
  rw [card_bag (nodup_pre τ hk), length_pre]

theorem bag_pre (τ : Equiv.Perm (Fin m)) : bag (pre τ m) = {Fin.last m} := by
  ext x
  rw [mem_bag, mem_pre, Finset.mem_singleton]
  constructor
  · intro h
    by_contra hx
    refine h ⟨(τ.symm (x.castPred hx)).val, (τ.symm _).isLt, ?_⟩
    rw [tf_of_lt τ (τ.symm _).isLt]
    simp
  · rintro rfl ⟨j, hj, h⟩
    rw [tf_of_lt τ hj] at h
    exact Fin.castSucc_ne_last _ h

theorem pre_injective {τ σ : Equiv.Perm (Fin m)} (h : pre τ m = pre σ m) : τ = σ := by
  ext ⟨j, hj⟩
  have hlt : m - 1 - j < (pre τ m).length := by rw [length_pre]; omega
  have e := List.getElem_of_eq h hlt
  rw [getElem_pre, getElem_pre, show m - 1 - (m - 1 - j) = j by omega, tf_of_lt τ hj,
    tf_of_lt σ hj, Fin.castSucc_inj] at e
  rw [e]

end Perm

/-! ## Lemmas 3 and 4, and the failure probability -/

section Main

variable {turn : Finset (Fin (m + 1)) → Fin (m + 1) → PMF (Fin (m + 1))}
  {τ : Equiv.Perm (Fin m)}

theorem draws_pre (hturn : ∀ B i, 2 ≤ #B → IsRedraw B i (turn B i)) (hτ : τ ∈ der m) :
    ∀ k ≤ m, draws turn k (pre τ k) =
      ∏ j ∈ range k, (#((bag (pre τ j)).erase (Fin.ofNat (m + 1) j)) : ℝ≥0∞)⁻¹
  | 0, _ => by simp [draws, pre]
  | k + 1, hk => by
    have hmem : tf τ k ∈ (bag (pre τ k)).erase (Fin.ofNat (m + 1) k) := by
      rw [Finset.mem_erase, mem_bag, mem_pre]
      refine ⟨tf_ne hτ (by omega), ?_⟩
      rintro ⟨j, hj, h⟩
      have := tf_inj τ (by omega) (by omega) h
      omega
    rw [pre, draws_succ_cons, draws_pre hturn hτ k (by omega), prod_range_succ,
      turn_apply hturn (by rw [card_bag_pre τ (by omega)]; omega)]
    simp only [hmem, ite_true]

/-- The number of admissible papers for person `i`, as a real number. -/
theorem card_factor (hτ : τ ∈ der m) (i : Fin m) :
    ((#((bag (pre τ i)).erase (Fin.ofNat (m + 1) i)) : ℕ) : ℝ) =
      (m : ℝ) + 1 - (i : ℕ) - ((eps τ i : ℚ) : ℝ) ∧
    0 < #((bag (pre τ i)).erase (Fin.ofNat (m + 1) i)) := by
  have hi := i.isLt
  by_cases h : i < τ.symm i
  · rw [Finset.card_erase_of_mem ((ofNat_mem_bag_pre hτ i).mpr h), card_bag_pre τ hi.le,
      show m + 1 - (i : ℕ) - 1 = m - i by omega, Nat.cast_sub hi.le]
    simp only [eps, h, ite_true, Rat.cast_one]
    exact ⟨by ring, by omega⟩
  · rw [Finset.erase_eq_of_notMem (mt (ofNat_mem_bag_pre hτ i).mp h), card_bag_pre τ hi.le,
      Nat.cast_sub (by omega : (i : ℕ) ≤ m + 1)]
    simp only [eps, h, ite_false, Rat.cast_zero]
    exact ⟨by push_cast; ring, by omega⟩

/-- **Lemma 4.** The probability that the persons `0, …, m-1` draw `τ 0, …, τ (m-1)`. -/
theorem prob_draws_eq (hturn : ∀ B i, 2 ≤ #B → IsRedraw B i (turn B i)) (hτ : τ ∈ der m) :
    draws turn m (pre τ m) =
      ENNReal.ofReal (↑(∏ i : Fin m, 1 / ((m : ℚ) + 1 - i.val - eps τ i)) : ℝ) := by
  rw [draws_pre hturn hτ m le_rfl, ← Fin.prod_univ_eq_prod_range
    (fun j => (#((bag (pre τ j)).erase (Fin.ofNat (m + 1) j)) : ℝ≥0∞)⁻¹) m,
    Rat.cast_prod, ENNReal.ofReal_prod_of_nonneg]
  · refine Finset.prod_congr rfl fun i _ => ?_
    obtain ⟨hc, hpos⟩ := card_factor hτ i
    push_cast
    rw [← hc, one_div, ENNReal.ofReal_inv_of_pos (by exact_mod_cast hpos), ENNReal.ofReal_natCast]
  · intro i _
    obtain ⟨hc, hpos⟩ := card_factor hτ i
    push_cast
    rw [← hc]
    positivity

/-- **Lemma 3.** A possible draw sequence fails (the last bag is the last paper alone) iff it is
`τ 0, …, τ (m-1)` for a derangement `τ` of `Fin m`. (By Lemma 4, each such sequence has positive
probability.) -/
theorem fails_iff (hturn : ∀ B i, 2 ≤ #B → IsRedraw B i (turn B i)) {l : List (Fin (m + 1))}
    (hl : draws turn m l ≠ 0) : bag l = {Fin.last m} ↔ ∃ τ ∈ der m, l = pre τ m := by
  constructor
  · intro hbag
    obtain ⟨hlen, hnd, hP⟩ := draws_support hturn m le_rfl l hl
    have hlast : Fin.last m ∉ l := mem_bag.mp (by rw [hbag]; exact Finset.mem_singleton_self _)
    have hne : ∀ (i : Fin m), l[m - 1 - (i : ℕ)]'(by omega) ≠ Fin.last m := fun i h =>
      hlast (h ▸ List.getElem_mem _)
    let g : Fin m → Fin m := fun i => (l[m - 1 - (i : ℕ)]'(by omega)).castPred (hne i)
    have hg : Function.Injective g := by
      intro a b hab
      simp only [g, Fin.castPred_inj] at hab
      rw [hnd.getElem_inj_iff] at hab
      ext; omega
    let τ := Equiv.ofBijective g (Finite.injective_iff_bijective.mp hg)
    have hτ : ∀ i, (τ i).castSucc = l[m - 1 - (i : ℕ)]'(by omega) := fun i => by
      simp [τ, g]
    refine ⟨τ, Finset.mem_filter.mpr ⟨Finset.mem_univ _, fun i hi => ?_⟩, ?_⟩
    · have := hP (m - 1 - i) (by omega)
      have e2 : Fin.ofNat (m + 1) (l.length - 1 - (m - 1 - i)) = i.castSucc := by
        ext; simp [hlen, Nat.mod_eq_of_lt (by omega : m - 1 - (m - 1 - (i : ℕ)) < m + 1)]; omega
      exact this (by rw [e2, ← hτ i, hi])
    · refine List.ext_getElem (by rw [hlen, length_pre]) fun j h1 h2 => ?_
      rw [getElem_pre, tf_of_lt τ (by omega), hτ]
      congr 1
      simp only
      omega
  · rintro ⟨τ, -, rfl⟩
    exact bag_pre τ

/-- The failure probability is the sum over derangements of the probabilities of Lemma 4. -/
theorem failProb_eq_sum (hturn : ∀ B i, 2 ≤ #B → IsRedraw B i (turn B i)) :
    failProb m turn = ∑ τ ∈ der m, draws turn m (pre τ m) := by
  rw [failProb, PMF.map_apply, tsum_eq_sum (s := (der m).image (pre · m))]
  · rw [Finset.sum_image (fun τ _ σ _ h => pre_injective h)]
    refine Finset.sum_congr rfl fun τ _ => ?_
    simp [bag_pre]
  · intro l hl
    by_cases h0 : draws turn m l = 0
    · simp [h0]
    · have : ¬ ({Fin.last m} = bag l) := fun h =>
        hl (by
          obtain ⟨τ, hτ, rfl⟩ := (fails_iff hturn h0).mp h.symm
          exact Finset.mem_image_of_mem _ hτ)
      simp [this]

/-- **Main theorem of this file** (Definition 1 with redraws + Lemmas 3 and 4). For every
family of turn kernels satisfying the redraw equation whenever the bag has at least two papers,
the failure probability equals `derSum m` (a rational, cast to `ℝ` and then to `ℝ≥0∞`). -/
theorem failProb_eq (m : ℕ) (turn : Finset (Fin (m + 1)) → Fin (m + 1) → PMF (Fin (m + 1)))
    (hturn : ∀ B i, 2 ≤ #B → IsRedraw B i (turn B i)) :
    failProb m turn = ENNReal.ofReal (derSum m) := by
  rw [failProb_eq_sum hturn, derSum, Rat.cast_sum, ENNReal.ofReal_sum_of_nonneg]
  · exact Finset.sum_congr rfl fun τ hτ => prob_draws_eq hturn hτ
  · intro τ _
    rw [Rat.cast_nonneg]
    refine Finset.prod_nonneg fun i _ => ?_
    have : (eps τ i) ≤ 1 := by unfold eps; split_ifs <;> norm_num
    have := i.isLt
    have : ((i : ℕ) : ℚ) + 1 ≤ m := by exact_mod_cast this
    apply div_nonneg zero_le_one
    linarith

/-- The hypothesis of `failProb_eq` is satisfiable. -/
theorem failProb_redrawUnif (m : ℕ) : failProb m redrawUnif = ENNReal.ofReal (derSum m) :=
  failProb_eq m redrawUnif fun _ i hB => isRedraw_redrawUnif i hB

end Main

/-! ## Sanity check: a computable mirror of `draws` over `ℚ` -/

/-- `ℚ`-valued mirror of `draws` with the kernel "uniform on `B \ {i}`": the list of possible
draw sequences after `k` turns, with their probabilities. -/
def qDraws (m : ℕ) : ℕ → List (List (Fin (m + 1)) × ℚ)
  | 0 => [([], 1)]
  | k + 1 => (qDraws m k).flatMap fun lp =>
      let C := (List.finRange (m + 1)).filter fun x => x ∉ lp.1 ∧ x ≠ Fin.ofNat (m + 1) k
      C.map fun x => (x :: lp.1, lp.2 / C.length)

/-- `ℚ`-valued mirror of `failProb`. -/
def qFailProb (m : ℕ) : ℚ :=
  (((qDraws m m).filter fun lp => bag lp.1 = {Fin.last m}).map Prod.snd).sum

/-- info: [1, 0, 1 / 4, 5 / 36, 19 / 144] -/
#guard_msgs in
#eval (List.range 5).map qFailProb

/-- info: [1, 0, 1 / 4, 5 / 36, 19 / 144] -/
#guard_msgs in
#eval (List.range 5).map derSum

theorem qFailProb_table : (List.range 5).map qFailProb = [1, 0, 1/4, 5/36, 19/144] := by decide +kernel

end SecretSanta

#print axioms SecretSanta.isRedraw_iff
#print axioms SecretSanta.isRedraw_iff_of_notMem
#print axioms SecretSanta.fails_iff
#print axioms SecretSanta.prob_draws_eq
#print axioms SecretSanta.failProb_eq
#print axioms SecretSanta.failProb_redrawUnif
#print axioms SecretSanta.qFailProb_table
