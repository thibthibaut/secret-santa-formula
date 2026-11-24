import SecretSanta.Defs

/-!
# The staircase rook lemma (paper Lemma 8)

`rookSum (E m) r = (-1)^r r! e_r(1, 1/2, ..., 1/m)`.

Proof strategy (a column-by-column recursion, equivalent to the paper's argument):
let `W k r` be the weighted sum over rook placements of `r` rooks inside the staircase
`{(i, c) : c ≤ i}` that only use columns `c ≥ k`. Peeling off column `k`:
* if column `k` is unused, the placement lives in columns `≥ k+1`;
* if column `k` is used at row `i`, then `i = k` (weight `-1`) or `i > k` is one of the
  `m-k-1-(r-1)` rows strictly below the diagonal not used by the other rooks
  (weight `1/(m-k)` each).
Hence `W k r = W (k+1) r - r/(m-k) · W (k+1) (r-1)`, which is the recursion satisfied by
`(-1)^r r! e_r(1, ..., 1/(m-k))`.
-/

open Finset

namespace SecretSanta

namespace Rook

lemma mem_partialPerms {m : ℕ} (P : Finset (Fin m × Fin m)) :
    P ∈ partialPerms m ↔
      Set.InjOn Prod.fst (P : Set (Fin m × Fin m)) ∧ Set.InjOn Prod.snd (P : Set (Fin m × Fin m)) := by
  simp [partialPerms, Finset.card_image_iff]

/-- Staircase placements of `r` rooks using only columns `≥ k`. -/
def S (m k r : ℕ) : Finset (Finset (Fin m × Fin m)) :=
  ((partialPerms m).filter (fun P => P.card = r)).filter
    (fun P => ∀ p ∈ P, k ≤ p.2.val ∧ p.2 ≤ p.1)

/-- Weighted rook sum restricted to `S m k r`. -/
def W (m k r : ℕ) : ℚ := ∑ P ∈ S m k r, ∏ p ∈ P, E m p.1 p.2

/-- The target value `(-1)^r r! e_r(1, ..., 1/(m-k))`. -/
def G (m k r : ℕ) : ℚ := (-1 : ℚ) ^ r * (r.factorial : ℚ) * (hvec (m - k)).esymm r

lemma mem_S {m k r : ℕ} (P : Finset (Fin m × Fin m)) :
    P ∈ S m k r ↔ Set.InjOn Prod.fst (P : Set (Fin m × Fin m)) ∧
      Set.InjOn Prod.snd (P : Set (Fin m × Fin m)) ∧ P.card = r ∧
      ∀ p ∈ P, k ≤ p.2.val ∧ p.2 ≤ p.1 := by
  simp only [S, mem_filter, mem_partialPerms, and_assoc]

lemma rookSum_eq_W (m r : ℕ) : rookSum (E m) r = W m 0 r := by
  unfold rookSum W S
  rw [eq_comm, Finset.sum_filter_of_ne]
  intro P _ hP p hp
  rw [Finset.prod_ne_zero_iff] at hP
  refine ⟨Nat.zero_le _, ?_⟩
  by_contra h
  rw [not_le] at h
  apply hP p hp
  simp [E, h, h.ne]

lemma S_zero (m k : ℕ) : S m k 0 = {∅} := by
  ext P
  rw [mem_S, mem_singleton]
  constructor
  · rintro ⟨-, -, h, -⟩; exact card_eq_zero.mp h
  · rintro rfl; simp

lemma W_zero (m k : ℕ) : W m k 0 = 1 := by simp [W, S_zero]

lemma W_top_succ (m r : ℕ) : W m m (r + 1) = 0 := by
  unfold W
  convert Finset.sum_empty
  ext P
  simp only [mem_S, Finset.notMem_empty, iff_false]
  rintro ⟨-, -, hc, h⟩
  obtain ⟨p, hp⟩ : P.Nonempty := by rw [← card_pos, hc]; omega
  have := (h p hp).1
  have := p.2.isLt
  omega

lemma esymm_zero' (s : Multiset ℚ) : s.esymm 0 = 1 := by
  simp [Multiset.esymm, Multiset.powersetCard_zero_left]

lemma esymm_cons_succ (a : ℚ) (s : Multiset ℚ) (r : ℕ) :
    (a ::ₘ s).esymm (r + 1) = s.esymm (r + 1) + a * s.esymm r := by
  simp [Multiset.esymm, Multiset.powersetCard_cons, Multiset.map_map,
    Multiset.prod_cons, Multiset.sum_map_mul_left]

lemma hvec_succ (j : ℕ) : hvec (j + 1) = (1 / ((j : ℚ) + 1)) ::ₘ hvec j := by
  simp [hvec, Finset.range_val, Multiset.range_succ]

lemma G_zero (m k : ℕ) : G m k 0 = 1 := by simp [G]

lemma G_top_succ (m r : ℕ) : G m m (r + 1) = 0 := by
  simp [G, hvec, Multiset.esymm, Multiset.powersetCard_zero_right]

lemma G_succ (m k r : ℕ) (hk : k < m) :
    G m k (r + 1) = G m (k + 1) (r + 1) - ((r : ℚ) + 1) / ((m : ℚ) - k) * G m (k + 1) r := by
  obtain ⟨j, hj⟩ : ∃ j, m - k = j + 1 := ⟨m - k - 1, by omega⟩
  have h2 : m - (k + 1) = j := by omega
  have h3 : (m : ℚ) - k = j + 1 := by
    have : m = k + j + 1 := by omega
    rw [this]; push_cast; ring
  unfold G
  rw [hj, h2, hvec_succ, esymm_cons_succ, h3, Nat.factorial_succ]
  have : (j : ℚ) + 1 ≠ 0 := by positivity
  field_simp
  push_cast
  ring

/-- The free weight of column `k` given the set `R` of rows already used below the diagonal. -/
lemma col_sum (m k r : ℕ) (hk : k < m) (R : Finset (Fin m)) (hR : ∀ i ∈ R, k < i.val)
    (hc : R.card = r) :
    ∑ i ∈ Finset.Ici (⟨k, hk⟩ : Fin m) \ R, E m i ⟨k, hk⟩ = -(((r : ℚ) + 1) / ((m : ℚ) - k)) := by
  set kf : Fin m := ⟨k, hk⟩ with hkf
  have hsub : R ⊆ Ioi kf := fun i hi => by
    rw [mem_Ioi, Fin.lt_def]; exact hR i hi
  have hsub' : R ⊆ Ici kf := hsub.trans Ioi_subset_Ici_self
  have e1 := Finset.sum_sdiff hsub' (f := fun i => E m i kf)
  have hbelow : ∀ i ∈ Ioi kf, E m i kf = 1 / ((m : ℚ) - k) := by
    intro i hi
    rw [mem_Ioi] at hi
    simp [E, hi.ne', not_lt.mpr hi.le, kf]
  have hR' : ∑ i ∈ R, E m i kf = r * (1 / ((m : ℚ) - k)) := by
    rw [Finset.sum_congr rfl (g := fun _ => 1 / ((m : ℚ) - k)), sum_const, hc, nsmul_eq_mul]
    intro i hi
    exact hbelow i (hsub hi)
  have hI : ∑ i ∈ Ici kf, E m i kf = -1 + ((m - 1 - k : ℕ) : ℚ) * (1 / ((m : ℚ) - k)) := by
    rw [← insert_Ioi, sum_insert (by simp), Finset.sum_congr rfl hbelow, sum_const,
      Fin.card_Ioi, nsmul_eq_mul]
    simp [E, kf]
  obtain ⟨t, rfl⟩ : ∃ t, m = k + 1 + t := ⟨m - k - 1, by omega⟩
  have ht : k + 1 + t - 1 - k = t := by omega
  rw [ht] at hI
  have hmk : ((k + 1 + t : ℕ) : ℚ) - k = t + 1 := by push_cast; ring
  rw [hmk] at hI hR' ⊢
  have : (t : ℚ) + 1 ≠ 0 := by positivity
  have e2 : ∑ i ∈ Ici kf \ R, E (k + 1 + t) i kf = -1 + t * (1 / ((t : ℚ) + 1)) - r * (1 / ((t : ℚ) + 1)) := by
    rw [← hI, ← hR', ← e1]; ring
  rw [e2]
  field_simp
  ring

lemma W_succ (m k r : ℕ) (hk : k < m) :
    W m k (r + 1) = W m (k + 1) (r + 1) - ((r : ℚ) + 1) / ((m : ℚ) - k) * W m (k + 1) r := by
  set kf : Fin m := ⟨k, hk⟩ with hkf
  unfold W
  rw [← Finset.sum_filter_add_sum_filter_not (S m k (r + 1)) (fun P => ∃ p ∈ P, p.2 = kf)]
  have hnot : (S m k (r + 1)).filter (fun P => ¬ ∃ p ∈ P, p.2 = kf) = S m (k + 1) (r + 1) := by
    ext P
    simp only [mem_filter, mem_S]
    constructor
    · rintro ⟨⟨h1, h2, h3, h4⟩, h5⟩
      refine ⟨h1, h2, h3, fun p hp => ⟨?_, (h4 p hp).2⟩⟩
      have := (h4 p hp).1
      have : p.2 ≠ kf := fun h => h5 ⟨p, hp, h⟩
      have : p.2.val ≠ k := fun h => this (Fin.ext h)
      omega
    · rintro ⟨h1, h2, h3, h4⟩
      refine ⟨⟨h1, h2, h3, fun p hp => ⟨by have := (h4 p hp).1; omega, (h4 p hp).2⟩⟩, ?_⟩
      rintro ⟨p, hp, hpk⟩
      have := (h4 p hp).1
      rw [hpk] at this
      simp [kf] at this
  rw [hnot]
  -- rooks of a placement in `S m (k+1) _` never sit in column `k`
  have hnm : ∀ (Q : Finset (Fin m × Fin m)) (s : ℕ), Q ∈ S m (k + 1) s → ∀ j, (j, kf) ∉ Q := by
    intro Q s hQ j hj
    rw [mem_S] at hQ
    have := (hQ.2.2.2 _ hj).1
    simp [kf] at this
  let F : Finset (Fin m × Fin m) → Finset (Fin m) := fun Q => Finset.Ici kf \ Q.image Prod.fst
  have step1 : ∑ P ∈ (S m k (r + 1)).filter (fun P => ∃ p ∈ P, p.2 = kf), ∏ p ∈ P, E m p.1 p.2
      = ∑ x ∈ (S m (k + 1) r).sigma F, ∏ p ∈ insert (x.2, kf) x.1, E m p.1 p.2 := by
    symm
    apply Finset.sum_bij (fun x _ => insert (x.2, kf) x.1)
    · rintro ⟨Q, i⟩ hx
      rw [Finset.mem_sigma] at hx
      obtain ⟨hQ, hi⟩ := hx
      have hn := hnm Q r hQ i
      rw [mem_S] at hQ
      obtain ⟨h1, h2, h3, h4⟩ := hQ
      simp only [F, mem_sdiff, mem_Ici, mem_image, not_exists, not_and] at hi
      rw [mem_filter, mem_S]
      refine ⟨⟨?_, ?_, ?_, ?_⟩, ⟨(i, kf), mem_insert_self _ _, rfl⟩⟩
      · rw [coe_insert, Set.injOn_insert (by simpa using hn)]
        refine ⟨h1, ?_⟩
        rintro ⟨q, hq, hq'⟩
        exact hi.2 q hq hq'
      · rw [coe_insert, Set.injOn_insert (by simpa using hn)]
        refine ⟨h2, ?_⟩
        rintro ⟨q, hq, hq'⟩
        have := (h4 q hq).1
        simp only at hq'
        rw [hq'] at this; simp [kf] at this
      · rw [card_insert_of_notMem hn, h3]
      · intro p hp
        rw [mem_insert] at hp
        rcases hp with rfl | hp
        · exact ⟨le_rfl, hi.1⟩
        · exact ⟨by have := (h4 p hp).1; omega, (h4 p hp).2⟩
    · rintro ⟨Q, i⟩ hx ⟨Q', i'⟩ hx' heq
      simp only at heq
      rw [mem_sigma] at hx hx'
      have hn := hnm Q r hx.1
      have hn' := hnm Q' r hx'.1
      have hi : i = i' := by
        have : (i, kf) ∈ insert (i', kf) Q' := heq ▸ mem_insert_self _ _
        rw [mem_insert] at this
        rcases this with h | h
        · exact (Prod.ext_iff.mp h).1
        · exact absurd h (hn' i)
      subst hi
      have hQ : Q = Q' := by
        have := congrArg (fun s => s.erase (i, kf)) heq
        simpa [erase_insert (hn i), erase_insert (hn' i)] using this
      subst hQ; rfl
    · intro P hP
      rw [mem_filter, mem_S] at hP
      obtain ⟨⟨h1, h2, h3, h4⟩, ⟨p0, hp0, hp0k⟩⟩ := hP
      refine ⟨⟨P.erase p0, p0.1⟩, ?_, ?_⟩
      · rw [mem_sigma, mem_S]
        have hsub : ((P.erase p0 : Finset _) : Set (Fin m × Fin m)) ⊆ P := by
          simp only [coe_subset]; exact erase_subset _ _
        refine ⟨⟨h1.mono hsub, h2.mono hsub, by rw [card_erase_of_mem hp0, h3]; rfl, ?_⟩, ?_⟩
        · intro p hp
          rw [mem_erase] at hp
          obtain ⟨hne, hp⟩ := hp
          have hcol : p.2 ≠ kf := fun h => hne (h2 (by simpa using hp) (by simpa using hp0)
            (by rw [h, hp0k]))
          have hcol' : p.2.val ≠ k := fun h => hcol (Fin.ext h)
          exact ⟨by have := (h4 p hp).1; omega, (h4 p hp).2⟩
        · simp only [F, mem_sdiff, mem_Ici, mem_image, not_exists, not_and]
          refine ⟨hp0k ▸ (h4 p0 hp0).2, ?_⟩
          intro q hq hq1
          rw [mem_erase] at hq
          exact hq.1 (h1 (by simpa using hq.2) (by simpa using hp0) hq1)
      · show insert (p0.1, kf) (P.erase p0) = P
        rw [← hp0k, Prod.mk.eta]
        exact insert_erase hp0
    · intros; rfl
  have step2 : ∑ x ∈ (S m (k + 1) r).sigma F, ∏ p ∈ insert (x.2, kf) x.1, E m p.1 p.2
      = -(((r : ℚ) + 1) / ((m : ℚ) - k)) * ∑ Q ∈ S m (k + 1) r, ∏ p ∈ Q, E m p.1 p.2 := by
    rw [Finset.sum_sigma, Finset.mul_sum]
    refine Finset.sum_congr rfl fun Q hQ => ?_
    have hn := hnm Q r hQ
    simp_rw [Finset.prod_insert (hn _)]
    rw [← Finset.sum_mul]
    congr 1
    rw [mem_S] at hQ
    obtain ⟨h1, -, h3, h4⟩ := hQ
    apply col_sum m k r hk
    · intro i hi
      rw [mem_image] at hi
      obtain ⟨q, hq, rfl⟩ := hi
      have := (h4 q hq).1
      have := (h4 q hq).2
      rw [Fin.le_def] at this
      omega
    · rw [card_image_of_injOn h1, h3]
  rw [step1, step2]
  ring

lemma W_eq_G (m : ℕ) : ∀ j k, k + j = m → ∀ r, W m k r = G m k r := by
  intro j
  induction j with
  | zero =>
    intro k hk r
    have : k = m := by omega
    subst this
    cases r with
    | zero => rw [W_zero, G_zero]
    | succ r => rw [W_top_succ, G_top_succ]
  | succ j ih =>
    intro k hk r
    cases r with
    | zero => rw [W_zero, G_zero]
    | succ r =>
      rw [W_succ m k r (by omega), G_succ m k r (by omega), ih (k + 1) (by omega),
        ih (k + 1) (by omega)]

end Rook

/-- Lemma 8 (staircase rook lemma). -/
theorem rookSum_E (m r : ℕ) :
    rookSum (E m) r = (-1 : ℚ) ^ r * (r.factorial : ℚ) * (hvec m).esymm r := by
  rw [Rook.rookSum_eq_W, Rook.W_eq_G m m 0 (by simp)]
  simp [Rook.G]

end SecretSanta

#print axioms SecretSanta.rookSum_E
