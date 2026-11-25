# Lean 4 proof of Theorem 2 (Secret Santa paper)

Machine-checked proof that, for the Secret Santa draw **with redraws** on `n = m + 1` people,
the probability that the last person is left with their own name equals the three closed
forms of Theorem 2 of the paper `main.tex` (and the integer form). Section 9 of the paper
describes this development.

Toolchain `leanprover/lean4:v4.37.0-rc1`, Mathlib `v4.37.0-rc1` (pinned in `lean-toolchain` /
`lake-manifest.json`). Build: `lake exe cache get && lake build`.

| Paper | Lean (namespace `SecretSanta`) | File |
|---|---|---|
| Definition 1 + redraw rule | `IsRedraw`, `draws`, `failProb`; `isRedraw_iff` (redraw = uniform on `B \ {i}`) | `Process.lean` |
| Lemmas 3–4 | `fails_iff`, `prob_draws_eq`, `failProb_eq` | `Process.lean` |
| Lemma 5, Prop 6 | `derSum_eq_permanent`, `A_eq_one_add_E` | `Perm.lean` |
| Lemma 7 | `permanent_one_add` | `JE.lean` |
| Lemma 8 | `rookSum_E` | `Rook.lean` |
| (2) | `derSum_eq_esymmForm` | `Main.lean` |
| (3), (4), integer form | `esymmForm_eq_integralForm`, `esymmForm_eq_stirlingForm`, `intForm_eq` | `Forms.lean` |
| **Theorem 2** | `main_theorem`, `main_theorem_int` | `Main.lean` |

What to check by eye: the definitions in `Defs.lean` and the first ~180 lines of
`Process.lean` (`unif`, `IsRedraw`, `bag`, `draws`, `failProb`). `Sanity.lean` evaluates the
definitions against Table 1 of the paper.

`#print axioms` (`SecretSanta/Axioms.lean`):

```
'SecretSanta.main_theorem' depends on axioms: [propext, Classical.choice, Quot.sound]
'SecretSanta.main_theorem_int' depends on axioms: [propext, Classical.choice, Quot.sound]
'SecretSanta.failProb_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'SecretSanta.isRedraw_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'SecretSanta.derSum_eq_esymmForm' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Not formalized: Proposition 11 (the bound p_n < 1/n) and Proposition 12 (asymptotics), both
planned for a later phase; Remark 13 (heuristic); Conjecture 14 (open).
