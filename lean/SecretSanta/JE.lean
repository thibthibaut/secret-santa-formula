import SecretSanta.Defs

/-!
# Lemma 7: perturbation of the all-ones matrix

`perm (J + M) = Σ_r (m - r)! · W_r(M)`, where `W_r` is the weighted rook sum with `r` rooks.

Mathlib's permanent is `Σ σ, ∏ i, N (σ i) i`, so a pair `(σ, S)` (with `S` a set of columns)
is sent to the partial permutation `{(σ i, i) : i ∈ S}`.
-/

open Finset

namespace SecretSanta

/-- A partial permutation `P` admits exactly `(m - |P|)!` permutations `σ` with
`σ p.2 = p.1` for all `p ∈ P`. -/
theorem card_perm_extending {m : ℕ} {P : Finset (Fin m × Fin m)} (hP : P ∈ partialPerms m) :
    #(univ.filter fun σ : Equiv.Perm (Fin m) => ∀ p ∈ P, σ p.2 = p.1) = (m - #P).factorial := by
  classical
  simp only [partialPerms, mem_filter, mem_univ, true_and] at hP
  obtain ⟨h1, h2⟩ := hP
  have inj1 : Set.InjOn Prod.fst (P : Set (Fin m × Fin m)) := card_image_iff.mp h1
  have inj2 : Set.InjOn Prod.snd (P : Set (Fin m × Fin m)) := card_image_iff.mp h2
  set S := P.image Prod.snd with hS
  -- a function realising `P` on `S`
  let F : Fin m → Fin m := fun i => if h : ∃ p ∈ P, p.2 = i then h.choose.1 else i
  have hF : ∀ p ∈ P, F p.2 = p.1 := by
    intro p hp
    have h : ∃ q ∈ P, q.2 = p.2 := ⟨p, hp, rfl⟩
    simp only [F, h, ↓reduceDIte]
    have := inj2 h.choose_spec.1 hp h.choose_spec.2
    rw [this]
  have hFinj : Set.InjOn F (S : Set (Fin m)) := by
    intro i hi j hj hij
    simp only [hS, coe_image, Set.mem_image, mem_coe] at hi hj
    obtain ⟨p, hp, rfl⟩ := hi
    obtain ⟨q, hq, rfl⟩ := hj
    rw [hF p hp, hF q hq] at hij
    rw [inj1 hp hq hij]
  obtain ⟨g, hg⟩ := Finset.exists_equiv_extend_of_card_eq (t := (univ : Finset (Fin m)))
    (by simp) (subset_univ _) hFinj
  let σ₀ : Equiv.Perm (Fin m) := g.trans (Equiv.subtypeUnivEquiv mem_univ)
  have hσ₀ : ∀ p ∈ P, σ₀ p.2 = p.1 := by
    intro p hp
    have := hg p.2 (mem_image_of_mem _ hp)
    simp only [σ₀, Equiv.trans_apply, Equiv.subtypeUnivEquiv_apply]
    rw [this, hF p hp]
  have key : ∀ σ : Equiv.Perm (Fin m), (∀ p ∈ P, σ p.2 = p.1) ↔ ∀ a ∈ S, σ a = σ₀ a := by
    intro σ
    constructor
    · intro h a ha
      obtain ⟨p, hp, rfl⟩ := mem_image.mp ha
      rw [h p hp, hσ₀ p hp]
    · intro h p hp
      rw [h p.2 (mem_image_of_mem _ hp), hσ₀ p hp]
  let e : {σ : Equiv.Perm (Fin m) // ∀ p ∈ P, σ p.2 = p.1} ≃
      {ρ : Equiv.Perm (Fin m) // ∀ a, ¬ (a ∉ S) → ρ a = a} :=
    { toFun := fun σ => ⟨σ₀⁻¹ * σ.1, fun a ha => by
        rw [not_not] at ha
        rw [Equiv.Perm.mul_apply, (key σ.1).mp σ.2 a ha]
        simp⟩
      invFun := fun ρ => ⟨σ₀ * ρ.1, by
        rw [key]
        intro a ha
        rw [Equiv.Perm.mul_apply, ρ.2 a (not_not.mpr ha)]⟩
      left_inv := fun σ => by ext; simp
      right_inv := fun ρ => by ext; simp }
  rw [← Fintype.card_subtype, Fintype.card_congr e,
    ← Fintype.card_congr (Equiv.Perm.subtypeEquivSubtypePerm _), Fintype.card_perm,
    Fintype.card_subtype_compl, Fintype.card_coe, Fintype.card_fin, hS, h2]

/-- Intermediate form: sum over all partial permutations. -/
theorem permanent_one_add_partialPerms (R : Type*) [CommRing R] (m : ℕ)
    (M : Matrix (Fin m) (Fin m) R) :
    (Matrix.of (fun _ _ => (1 : R)) + M).permanent
      = ∑ P ∈ partialPerms m, ((m - #P).factorial : R) * ∏ p ∈ P, M p.1 p.2 := by
  classical
  let φ : Equiv.Perm (Fin m) × Finset (Fin m) → Finset (Fin m × Fin m) :=
    fun x => x.2.image fun i => (x.1 i, i)
  have hφinj : ∀ x : Equiv.Perm (Fin m) × Finset (Fin m),
      Set.InjOn (fun i => (x.1 i, i)) (x.2 : Set (Fin m)) := by
    intro x i _ j _ h
    exact (Prod.ext_iff.mp h).2
  have hφ : ∀ x ∈ (univ : Finset (Equiv.Perm (Fin m))) ×ˢ (univ : Finset (Fin m)).powerset,
      φ x ∈ partialPerms m := by
    intro x _
    simp only [partialPerms, mem_filter, mem_univ, true_and, φ, image_image]
    rw [card_image_of_injOn (hφinj x)]
    refine ⟨?_, ?_⟩
    · exact card_image_of_injective _ x.1.injective
    · simp [Function.comp_def]
  calc (Matrix.of (fun _ _ => (1 : R)) + M).permanent
      = ∑ σ : Equiv.Perm (Fin m), ∑ S ∈ (univ : Finset (Fin m)).powerset,
          ∏ i ∈ S, M (σ i) i := by
        simp only [Matrix.permanent, Matrix.add_apply, Matrix.of_apply, prod_one_add]
    _ = ∑ x ∈ (univ : Finset (Equiv.Perm (Fin m))) ×ˢ (univ : Finset (Fin m)).powerset,
          ∏ i ∈ x.2, M (x.1 i) i := by
        rw [sum_product]
    _ = ∑ P ∈ partialPerms m,
          ∑ x ∈ ((univ : Finset (Equiv.Perm (Fin m))) ×ˢ (univ : Finset (Fin m)).powerset).filter
            (fun x => φ x = P), ∏ i ∈ x.2, M (x.1 i) i :=
        (sum_fiberwise_of_maps_to hφ _).symm
    _ = ∑ P ∈ partialPerms m, ((m - #P).factorial : R) * ∏ p ∈ P, M p.1 p.2 := by
        refine sum_congr rfl fun P hP => ?_
        have hterm : ∀ x ∈ ((univ : Finset (Equiv.Perm (Fin m))) ×ˢ
            (univ : Finset (Fin m)).powerset).filter (fun x => φ x = P),
            ∏ i ∈ x.2, M (x.1 i) i = ∏ p ∈ P, M p.1 p.2 := by
          intro x hx
          rw [(mem_filter.mp hx).2.symm, prod_image (hφinj x)]
        rw [sum_congr rfl hterm, sum_const, nsmul_eq_mul]
        congr 1
        rw [← card_perm_extending hP]
        congr 1
        refine card_bij' (fun x _ => x.1) (fun σ _ => (σ, P.image Prod.snd)) ?_ ?_ ?_ ?_
        · intro x hx
          obtain ⟨-, hx⟩ := mem_filter.mp hx
          simp only [mem_filter, mem_univ, true_and]
          intro p hp
          rw [← hx] at hp
          obtain ⟨i, -, rfl⟩ := mem_image.mp hp
          rfl
        · intro σ hσ
          simp only [mem_filter, mem_univ, true_and] at hσ
          simp only [mem_filter, mem_product, mem_univ, mem_powerset, subset_univ, and_self,
            true_and, φ]
          ext ⟨a, b⟩
          simp only [image_image, mem_image, Function.comp_def, Prod.mk.injEq]
          constructor
          · rintro ⟨p, hp, h1, h2⟩
            rw [← h1, ← h2, hσ p hp]
            exact hp
          · intro h
            exact ⟨(a, b), h, hσ _ h, rfl⟩
        · intro x hx
          obtain ⟨-, hx⟩ := mem_filter.mp hx
          rw [← hx]
          simp only [φ, image_image, Function.comp_def, image_id']
        · intro σ _
          rfl

theorem permanent_one_add (R : Type*) [CommRing R] (m : ℕ) (M : Matrix (Fin m) (Fin m) R) :
    (Matrix.of (fun _ _ => (1 : R)) + M).permanent
      = ∑ r ∈ Finset.range (m + 1), ((m - r).factorial : R) * rookSum M r := by
  classical
  rw [permanent_one_add_partialPerms]
  have hmaps : ∀ P ∈ partialPerms m, #P ∈ range (m + 1) := by
    intro P hP
    simp only [partialPerms, mem_filter, mem_univ, true_and] at hP
    rw [mem_range, Nat.lt_succ_iff, ← hP.1]
    exact (card_le_univ _).trans (by simp)
  rw [← sum_fiberwise_of_maps_to hmaps]
  refine sum_congr rfl fun r _ => ?_
  rw [rookSum, mul_sum]
  refine sum_congr rfl fun P hP => ?_
  rw [(mem_filter.mp hP).2]

end SecretSanta

#print axioms SecretSanta.permanent_one_add
