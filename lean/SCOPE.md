# Lean formalization of the Secret Santa paper: scope and plan

> **Status 2026-11-24:** steps 1–3 done. `lake build` succeeds, there is no `sorry`, and
> `main_theorem` uses only the standard axioms (see `README.md`). The process
> file is 526 lines and the whole project about 1,370. Remaining: CI's first run on GitHub, the paper text, then Proposition 11.

Agreed with Thibaut, 2026-11-24.

## Why

v1 of the paper (`paper/main.typ`) is published only once its main result is
machine-checked. Readers then trust the Lean kernel and Mathlib, not a human
review of AI-written proofs.

## Scope of v1

**In scope (v1 waits for all of it):**

1. **Theorem 2, all three forms, plus the integer form.** These are (4), the
   e_r sum; (5), the integral; and (6), the Stirling sum.
2. **From a model of the real draw, with redraws (Tier 1 + 3).** In the model, a
   person's turn is "draw uniformly from the whole bag; if it is your own name,
   start the turn over; otherwise keep it". This is stated as the equation

   `D = uniform(B) >>= fun x => if x = i then D else pure x`

   We prove that any PMF satisfying this equation, when `i ∈ B` and `|B| ≥ 2`,
   is uniform on `B \ {i}`. The paper's Definition 1 then becomes a theorem, not
   an assumption. The full draw is built from these turns, and failure means
   that the last bag is `{n}`.
3. **Lemmas 3–8 and Prop 6**, as the route to (4).

**Later phase (not in v1):** Proposition 11, the asymptotics with explicit
constants. The threshold `n ≥ 4630` relies on exact arithmetic with `H_4629`,
which is probably too heavy for the kernel, so that step will likely be reworked
using the log bounds on harmonic numbers.

**Out of reach:** Remark 12 (a heuristic) and Conjecture 13 (open). Nothing
depends on them.

**What a reader still trusts:**
- the Lean kernel and Mathlib;
- that the short definitions in `Defs.lean` and the process model mean what the
  paper says. Each one is checked by eye, and by `#eval` against Table 1 (see
  `Sanity.lean`).

## Mathlib v4.37.0-rc1: checked with `#check`

**Present:**
- `Matrix.permanent`: basic lemmas only, no row or column expansion.
- `derangements`.
- `Multiset.esymm` and `Multiset.prod_X_add_C_coeff` (Vieta).
- `Finset.prod_one_add`.
- `ascPochhammer*`, `Nat.ascFactorial*`.
- `Nat.stirlingFirst`: recurrences only (`_succ_succ` and others).
- `harmonic`, `harmonic_le_one_add_log`, `log_le_harmonic_floor`.
- `integral_pow`.
- `PMF.bind`, `PMF.ofFinset`, `PMF.uniformOfFintype`, and the
  `PMF.uniformOfFinset_apply` lemmas. `#check PMF.uniformOfFinset` itself
  failed; confirm the name.
- `Complex.betaIntegral`: complex-valued, via Gamma.

**Built by hand:**
- the `J + E` expansion (Lemma 7);
- the staircase rook lemma (Lemma 8);
- the link `∏(X + j) = Σ stirlingFirst · X^k`;
- the natural-number Beta integral, via `B(a, b+1) = B(a, b) − B(a+1, b)` and
  `integral_pow`, rather than `Complex.betaIntegral`;
- the redraw fixed point;
- the process PMF and Lemmas 3–5.

## Theorem statements (indices: `m = n − 1`, `i : Fin m` stands for person `i+1`)

All definitions are in `SecretSanta/Defs.lean`: `derSum`, `esymmForm`,
`integralForm`, `stirlingForm`, `intForm`, `A`, `E`, `partialPerms`, `rookSum`.

| Paper | Lean target (file) |
|---|---|
| Def 1 + Lemmas 3–5 + redraws | `failProb m = ENNReal.ofReal (derSum m)` (`Process.lean`) |
| Prop 6 | `derSum m = (A m).permanent / (m+1)!` and `A m = Matrix.of (fun _ _ => 1) + E m` (`Perm.lean`) |
| Lemma 7 | `(Matrix.of (fun _ _ => 1) + M).permanent = Σ r ∈ range (m+1), (m-r)! * rookSum M r`, for any comm ring (`JE.lean`) |
| Lemma 8 | `rookSum (E m) r = (-1)^r * r! * (hvec m).esymm r` (`Rook.lean`) |
| (4) | `derSum m = esymmForm m` (`Main.lean`) |
| (5) | `(esymmForm m : ℝ) = integralForm m` (`Forms.lean`) |
| (6), integer form | `esymmForm m = stirlingForm m`; `(intForm m : ℚ) = (m+1)! * m! * esymmForm m` (`Forms.lean`) |
| Theorem 2 | `failProb m` equals each form (`Main.lean`) |

## Proof route

The paper's route stays: permanent, then the `J + E` expansion, then the
staircase rook lemma.

We rejected induction on `n` via expansion along the last column, for two
reasons. Every entry of `A` changes with `n`, and expanding a permanent gives
minors that are not of the same shape. In reversed coordinates (`b = n − c`) the
matrix becomes a truncation of one fixed infinite matrix, but the minors still
don't match.

For Lemma 8, use the generalized induction from the informal notes:
- Remove the right-most column (the shortest one).
- Carry a set `T` of already-used rows, all strictly below the current
  diagonal. The free weight of column `c` is then `−(|T|+1)/(n−c)`, whichever
  rows `T` contains.

## Deliverables and packaging

- **Location.** Lean sources live in this repo under `lean/`, as a Lake project
  pinned to `leanprover/lean4:v4.37.0-rc1` and Mathlib `v4.37.0-rc1`. During
  development the project lives at `~/lean-secret-santa/lean`, which is mounted
  as `/work/lean` in the `lean-santa` container. Sources are then copied here,
  without `.lake`.
- **CI.** GitHub Actions with `leanprover/lean-action`. The build must contain
  no `sorry`, which a `grep` step enforces. The axioms check (next bullet) runs
  as part of the build.
- **Axioms.** An `Axioms.lean` file runs `#print axioms` on each Theorem 2
  statement. It must show only `propext`, `Classical.choice` and `Quot.sound`,
  and its output is pasted into the README.
- **Paper.** The concluding remarks replace "We have not yet completed this
  formalization" with:
  - the repo URL and a commit hash;
  - a table mapping each result to its Lean name;
  - the trust statement above.

  Optionally, the Lean sources also go on arXiv as ancillary files.

## Order of work and checkpoints

The rough sizes are estimates.

1. ✅ **Done.** `Defs.lean` builds, and `Sanity.lean` reproduces Table 1 for all
   forms, plus the permanent and the rook sums.
2. **In parallel, all against `Defs.lean`:**
   - `JE.lean`, about 150–300 lines;
   - `Rook.lean`, about 300–700 lines, the main risk;
   - `Forms.lean`, about 300–500 lines;
   - `Perm.lean`, about 150–300 lines;
   - `Process.lean`, about 500–900 lines.
3. `Main.lean`: glue Theorem 2 together, add `Axioms.lean`, copy the sources
   into the repo, set up CI.
4. Update the paper's text, then release v1.
5. Later phase: Proposition 11.

## Left to the builder

- Internal definitions and helper lemmas.
- The concrete encoding of the process: draw sequences as a list or a function,
  and how the redraw kernel enters the definition. The preferred form is a
  universally quantified statement, "for every kernel satisfying the redraw
  equation", rather than `Classical.choose`.
