// SUPERSEDED: main.tex is now the master source of the paper. This Typst version is
// kept for reference only and is no longer updated. To render it without overwriting
// the LaTeX PDF:  typst compile main.typ main-typst.pdf

#let paper-title = [The probability that the last Secret Santa drawer \ is left with their own name]
#let short-title = [The last Secret Santa drawer]

#set document(
  title: "The probability that the last Secret Santa drawer is left with their own name",
  author: ("Robin Godino", "Thibault Scoquart", "Thibaut Vercueil"),
  keywords: ("derangements", "Secret Santa", "permanents", "rook polynomials",
             "elementary symmetric polynomials", "Stirling numbers"),
)
#set page(
  paper: "a4",
  margin: (x: 2.6cm, y: 2.8cm),
  numbering: "1",
  header: context {
    if counter(page).get().first() > 1 [
      #set text(size: 8.5pt)
      #smallcaps(short-title) #h(1fr) #counter(page).display()
    ]
  },
  footer: [],
)
#set text(font: "New Computer Modern", size: 10.5pt, lang: "en")
#show math.equation: set text(font: "New Computer Modern Math")
#set par(justify: true, leading: 0.62em, first-line-indent: 1.2em, spacing: 0.62em)
#set heading(numbering: "1.1")
#show heading: it => {
  set par(first-line-indent: 0em)
  v(0.9em, weak: true)
  block(text(size: if it.level == 1 { 11.5pt } else { 10.5pt }, weight: "bold", it))
  v(0.5em, weak: true)
}
#set math.equation(numbering: "(1)")
#show math.equation: it => {
  if it.block and it.numbering != none and not it.has("label") [
    #counter(math.equation).update(v => v - 1)
    #math.equation(it.body, block: true, numbering: none)#label("unnumbered")
  ] else { it }
}
#show ref: it => {
  let el = it.element
  if el != none and el.func() == math.equation {
    link(el.location(), numbering("(1)", ..counter(math.equation).at(el.location())))
  } else { it }
}
#set enum(numbering: "(a)")
#show link: set text(fill: rgb("#1a4c8b"))

// ---------- theorem-like environments ----------
// One shared counter for all environments; header "Kind N (name)."
#let thm-kind(supp, italic: true) = (body, name: none) => figure(
  kind: "thm", supplement: supp, numbering: "1", outlined: false,
  { metadata((italic: italic, name: name)); body },
)
#show figure.where(kind: "thm"): set block(breakable: true)
#show figure.where(kind: "thm"): it => {
  let meta = it.body.children.find(c => c.func() == metadata).value
  set par(first-line-indent: 0em)
  v(0.5em)
  block(width: 100%, align(left, {
    [*#it.supplement #it.counter.display(it.numbering)*]
    if meta.name != none [ (#meta.name)]
    [*.* ]
    if meta.italic { emph(it.body) } else { it.body }
  }))
  v(0.5em)
}

#let theorem = thm-kind([Theorem])
#let lemma = thm-kind([Lemma])
#let proposition = thm-kind([Proposition])
#let corollary = thm-kind([Corollary])
#let conjecture = thm-kind([Conjecture])
#let definition = thm-kind([Definition], italic: false)
#let remark = thm-kind([Remark], italic: false)
#let proof(body, title: [Proof]) = block(width: 100%, {
  set par(first-line-indent: 0em)
  [_#title._ ] + body + h(1fr) + $square$
})

// ---------- notation ----------
#let st(n, k) = $vec(#n, #k, delim: "[")$
#let perm = math.op("perm")
#let Der = math.op("Der")
#let hvec = $bold(h)_m$

// ================= title block =================
#align(center)[
  #v(1.2em)
  #text(size: 16pt, weight: "bold", paper-title)
  #v(1.4em)
  #text(size: 11pt)[
    #box[Robin Godino] #h(2em) #box[Thibault Scoquart] #h(2em) #box[Thibaut Vercueil]
  ]
  #v(0.5em)
  #text(size: 9pt)[November 2026]
]

#v(1em)
#pad(x: 2.2em)[
  #set par(first-line-indent: 0em)
  #set text(size: 9.5pt)
  #set math.equation(numbering: none)
  *Abstract.* In a Secret Santa draw, $n$ people take turns drawing names from a bag
  and anyone who draws their own name puts it back and draws again. The draw fails
  when the last person is left with only their own name. We prove that the failure
  probability is
  $ p_n = integral_0^1 product_(j=1)^(n-1) (1 - (j+1)/j x) dif x
        = 1/n! sum_(r=0)^(n-1) (-1)^r st(n, r+1) / binom(n-1, r), $
  where $st(n, k)$ are the unsigned Stirling numbers of the first kind, and equivalently
  $p_n = sum_r (-1)^r r!(n-1-r)! thin e_r (1, 1 slash 2, dots, 1 slash (n-1)) slash n!$.
  The sequence $p_n$ is OEIS A102262. Previously only recursive computations were
  known, together with a formula equivalent to the last one that had been inferred from
  a pattern. Following an observation of Crane and Dye, the proof writes
  $n! thin p_n$ as the permanent of an explicit matrix. It then splits that matrix as the
  all-ones matrix plus a lower-triangular perturbation, and evaluates the resulting
  rook sum on a staircase board, where the weight of each column depends only on how
  many rooks were already placed. From the integral form we prove
  $p_n = 1 slash (n - 1 + H_(n-1)) + O(n^(-2))$, hence
  $p_n = 1/n - (ln n) slash n^2 + O(n^(-2))$. A heuristic second-order refinement
  accounts for the empirical fit $p_n approx 1 slash (n + ln n + gamma)$ recorded in
  the OEIS. All identities are checked in exact arithmetic for $n <= 60$ and against
  brute-force enumeration of the process for $n <= 9$. A Monte Carlo simulation of the
  physical draw agrees with the formula up to $n = 10^5$.

  #v(0.4em)
  *Keywords:* derangements, Secret Santa, permanents, rook theory, elementary symmetric
  polynomials, Stirling numbers of the first kind.
  #h(1em) *MSC 2020:* 05A05, 05A15, 05A16, 05A19, 15A15, 60C05.
]
#v(0.8em)

= Introduction

A common way to run a Secret Santa gift exchange is as follows. Each of $n$ friends
writes their name on a paper and puts it in a bag. The friends then draw one at a time,
in a fixed order $1, 2, dots, n$. A person who draws their own name puts it back and
draws again. Every person $i < n$ has at least two papers in front of them, so they
eventually succeed. The last person, however, faces a single paper, and if that paper
carries their own name the draw has failed and must be restarted. Let $p_n$ be the
probability of this failure.

The numbers $p_n$ have been computed many times, by enumeration and by recursions
@oeisA102262 @oeisA136300 @parsonnet @wiekvoet2012 @possiblywrong2011. The first values are
$p_1 = 1$ (one person alone with their own paper), $p_2 = 0$, $p_3 = 1 slash 4$,
$p_4 = 5 slash 36$ and $p_5 = 19 slash 144$; see @tab:values. In a 2005 forum thread,
S. Anderson derived a recursion from an exchangeability argument @anderson2005. From a
pattern in its iterates, he inferred an explicit alternating sum equivalent to one of
our closed forms and checked it against $p_3$ and $p_4$. Crane and Dye @cranedye2017,
continuing work of White @white2006, gave the probability of a single successful outcome
as a product (their Lemma 3.1, the analogue of our @lem:outcome). They also observed that
these probabilities are products of entries of an explicit matrix, which makes the
success probability a permanent (their Section 4). We are not aware of a published
closed form for $p_n$ with a complete proof.

Our main result, @thm:main, gives three equivalent closed forms: an alternating sum
of elementary symmetric polynomials of $1, 1 slash 2, dots, 1 slash (n-1)$; a
one-dimensional integral of a product of linear factors; and an alternating sum of
Stirling numbers of the first kind. The proof has four steps.

+ Failing outcomes are in bijection with the derangements of ${1, dots, n-1}$, and each
  outcome has an explicit product probability (@sec:reduction).
+ After factoring out $1 slash n!$, the sum over derangements becomes the permanent of
  an $(n-1) times (n-1)$ matrix $A$ that vanishes on the diagonal (@sec:permanent).
+ Writing $A = J + E$, where $J$ is the all-ones matrix and $E$ is lower triangular,
  turns $perm A$ into a weighted rook sum on a staircase board. On that board the
  weights of the free cells in a column add up to a value that depends only on how many
  rooks have already been placed, so the rook sum factorizes (@lem:rook).
+ A Beta integral and Vieta's formula give the integral form, and the generating
  function of the Stirling numbers gives the Stirling form (@sec:forms).

The integral form is well suited to asymptotic analysis. In @sec:asymptotics we prove
$p_n = 1 slash (n - 1 + H_(n-1)) + O(n^(-2))$, where $H_k$ is the $k$-th harmonic number.
This determines $p_n$ up to $O(n^(-2))$, which is too coarse to see the constant term
of the empirical formula $1 slash (n + ln n + gamma)$ recorded in OEIS A102262
@oeisA102262. A second-order heuristic, supported by high-precision computation,
refines it to $p_n approx 1 slash (n + H_(n-1))$, and since
$H_(n-1) = ln n + gamma + O(1 slash n)$ this accounts for that formula.

= The model and the main result <sec:model>

Throughout, $n >= 1$, $m := n - 1$, and $[m] := {1, dots, m}$. The unsigned Stirling
number of the first kind $st(n, k)$ counts the permutations of $[n]$ with exactly $k$
cycles @stanleyEC1. Equivalently,
$ x(x+1) dots.c (x+n-1) = sum_(k=0)^n st(n, k) x^k. $ <eq:stirling-gf>
For $y_1, dots, y_m$ in a commutative ring, $e_r (y_1, dots, y_m)$ is the $r$-th
elementary symmetric polynomial, with $e_0 = 1$. We write
$ hvec := (1, 1/2, 1/3, dots, 1/m), $
and $Der(m)$ for the set of derangements (fixed-point-free permutations) of $[m]$.
By convention $Der(0)$ contains only the empty permutation.

#definition[
  The _Secret Santa process_ on $n$ people is the random sequence
  $X_1, dots, X_(n-1)$ defined by $B_1 = [n]$ and, for $i = 1, dots, n-1$,
  $ X_i tilde "Uniform"(B_i without {i}), quad B_(i+1) = B_i without {X_i}. $
  The draw _fails_ if $B_n = {n}$, and $p_n$ is the probability of failure.
]

The definition matches the informal rule. If person $i$'s own paper is in the bag,
drawing repeatedly until a different paper comes up is rejection sampling, so the
accepted paper is uniform on $B_i without {i}$. If the own paper is not in the bag, the
first draw is accepted and is uniform on $B_i = B_i without {i}$. Since
$abs(B_i) = n - i + 1 >= 2$ for $i <= n - 1$, the set $B_i without {i}$ is never empty.
Only person $n$ can get stuck, and this happens exactly when $B_n = {n}$. For $n = 1$
the process is empty and $p_1 = 1$.

#theorem(name: [Main theorem])[
  For every $n >= 1$, with $m = n - 1$,
  $ p_n &= sum_(r=0)^m (-1)^r (r! thin (m-r)!)/n! thin e_r (hvec) $ <eq:esym-form>
  $ &= integral_0^1 product_(j=1)^m (1 - (j+1)/j x) dif x $ <eq:integral-form>
  $ &= 1/n! sum_(r=0)^m (-1)^r st(n, r+1) / binom(m, r). $ <eq:stirling-form>
  Equivalently, in integers,
  $n! thin (n-1)! thin p_n = sum_(r=0)^(n-1) (-1)^r st(n, r+1) r! (n-1-r)!$.
] <thm:main>

#figure(
  table(
    columns: 4,
    align: (center, right, right, right),
    stroke: none,
    inset: (x: 9pt, y: 3.5pt),
    table.hline(),
    [$n$], [$p_n$], [$approx$], [$n! (n-1)! thin p_n$],
    table.hline(stroke: 0.5pt),
    [1], [$1$], [1.0000], [1],
    [2], [$0$], [0.0000], [0],
    [3], [$1 slash 4$], [0.2500], [3],
    [4], [$5 slash 36$], [0.1389], [20],
    [5], [$19 slash 144$], [0.1319], [380],
    [6], [$203 slash 1800$], [0.1128], [9744],
    [7], [$4343 slash 43200$], [0.1005], [364812],
    [8], [$63853 slash 705600$], [0.0905], [18389664],
    [9], [$58129 slash 705600$], [0.0824], [1205362944],
    [10], [$160127 slash 2116800$], [0.0756], [99611804160],
    table.hline(),
  ),
  caption: [The failure probability $p_n$ for $n <= 10$ (reduced fractions).],
  placement: top,
) <tab:values>

For example, when $n = 3$ we have $hvec = (1, 1 slash 2)$, so $e_0 = 1$,
$e_1 = 3 slash 2$ and $e_2 = 1 slash 2$. Then @eq:esym-form gives
$(2 - 3 slash 2 + 2 dot 1 slash 2) slash 6 = 1 slash 4$. The integral is
$integral_0^1 (1 - 2x)(1 - 3x slash 2) dif x = 1 slash 4$.

= Reduction to a sum over derangements <sec:reduction>

#lemma(name: [failing outcomes])[
  The draw fails if and only if $(X_1, dots, X_m) = (tau(1), dots, tau(m))$ for some
  $tau in Der(m)$. Every $tau in Der(m)$ occurs with positive probability.
] <lem:failing>

#proof[
  The papers $X_1, dots, X_m$ are distinct, and $B_n$ is the single paper among $[n]$
  not drawn. Hence $B_n = {n}$ if and only if ${X_1, dots, X_m} = [m]$, that is, if and
  only if $i |-> X_i$ is a permutation $tau$ of $[m]$. Because $X_i != i$ always holds,
  $tau$ is a derangement. Conversely, for $tau in Der(m)$, the paper $tau(i)$ is still
  in $B_i$ (by injectivity it was not drawn before step $i$) and differs from $i$, so
  every step has positive probability.
]

For $tau in Der(m)$ and $i in [m]$ put
$ epsilon_i (tau) := bb(1)[tau^(-1)(i) > i], $
the indicator that person $i$'s own paper is still in the bag at their turn.

#lemma(name: [probability of one outcome; cf. @cranedye2017[Lemma 3.1]])[
  For $tau in Der(m)$,
  $ PP(X = tau) = product_(i=1)^m 1/(n - i + 1 - epsilon_i (tau)), quad
    "hence" quad p_n = sum_(tau in Der(m)) product_(i=1)^m 1/(n - i + 1 - epsilon_i (tau)). $ <eq:outcome>
] <lem:outcome>

#proof[
  Condition on $X_1 = tau(1), dots, X_(i-1) = tau(i-1)$. Then
  $abs(B_i) = n - i + 1$, and $i in B_i$ if and only if $i in.not {tau(1), dots, tau(i-1)}$,
  that is, $tau^(-1)(i) >= i$. Since $tau(i) != i$, this means $tau^(-1)(i) > i$.
  So $abs(B_i without {i}) = n - i + 1 - epsilon_i (tau)$, and by @lem:failing the
  paper $tau(i)$ is one of the admissible papers. Multiply the conditional
  probabilities. The formula for $p_n$ follows from @lem:failing.
]

#lemma[
  For $tau in Der(m)$,
  $ PP(X = tau) = 1/n! product_(c in [m] \ tau^(-1)(c) > c) (1 + 1/(n - c)). $ <eq:pulled>
] <lem:pulled>

#proof[
  We have $product_(i=1)^m (n - i + 1) = n (n-1) dots.c 2 = n!$. When
  $epsilon_i = 1$, write $a = n - i + 1 >= 2$ and use
  $1 slash (a - 1) = (1 slash a)(1 + 1 slash (a - 1))$ with $a - 1 = n - i$. Then rename
  $i$ to $c$.
]

= A permanent and a rook evaluation <sec:permanent>

Crane and Dye @cranedye2017[Section 4] already wrote the probability of each
successful outcome as a product of entries of an explicit $n times n$ matrix, so that
the success probability $1 - p_n$ is a permanent, and they suggested permanents as a
route to a formula. @prop:perm below is the corresponding statement for failures. Our
new step is the evaluation of this permanent in @lem:JE and @lem:rook.

The permanent of an $m times m$ matrix $M$ is
$perm M = sum_(sigma in S_m) product_(r=1)^m M[r, sigma(r)]$ @minc1978. Let $A$ be the
$m times m$ matrix whose rows are drawers and whose columns are papers:
$ A[r, c] = cases(
    0 & "if" r = c,
    1 & "if" r < c,
    1 + 1 slash (n - c) quad & "if" r > c.
  ) $

#proposition[
  $p_n = perm(A) slash n!$.
] <prop:perm>

#proof[
  The product $product_r A[r, sigma(r)]$ vanishes unless $sigma$ has no fixed point.
  For $sigma in Der(m)$, a factor different from $1$ comes from each row $r$ with
  $sigma(r) = c < r$, that is, from each column $c$ with $sigma^(-1)(c) > c$, and it
  equals $1 + 1 slash (n - c)$. By @eq:pulled the product is therefore
  $n! thin PP(X = sigma)$. Sum over $sigma$ and apply @lem:outcome.
]

A _partial permutation_ (a placement of non-attacking rooks) of $[m]$ is a set
$R subset.eq [m] times [m]$ with no two cells in the same row or the same column.

#lemma(name: [perturbation of the all-ones matrix])[
  Let $J$ be the $m times m$ all-ones matrix and $E$ any $m times m$ matrix over a
  commutative ring. Then
  $ perm(J + E) = sum_R (m - abs(R))! product_((i, c) in R) E[i, c], $ <eq:JE>
  where the sum runs over all partial permutations $R$ of $[m]$.
] <lem:JE>

#proof[
  For each $sigma in S_m$, expand
  $product_r (1 + E[r, sigma(r)]) = sum_(S subset.eq [m]) product_(r in S) E[r, sigma(r)]$.
  The pair $(sigma, S)$ determines the partial permutation
  $R = {(r, sigma(r)) : r in S}$, and the summand depends only on $R$. Conversely, a
  given $R$ arises from exactly those $sigma$ that extend $R$. These $sigma$ are the
  bijections between the $m - abs(R)$ rows and the $m - abs(R)$ columns not used by
  $R$, and there are $(m - abs(R))!$ of them.
]

We apply @lem:JE to $E := A - J$, whose entries are
$ E[i, c] = cases(
    -1 & "if" i = c,
    0 & "if" i < c,
    1 slash (n - c) quad & "if" i > c.
  ) $
Only partial permutations inside the _staircase board_ $Sigma := {(i, c) : i >= c}$
contribute. For $0 <= r <= m$ define the rook sum
$ W_r := sum_(R subset.eq Sigma, abs(R) = r) product_((i, c) in R) E[i, c]. $

#lemma(name: [staircase rook lemma])[
  For $0 <= r <= m$, $W_r = (-1)^r r! thin e_r (hvec)$.
] <lem:rook>

#proof[
  A partial permutation $R subset.eq Sigma$ with $r$ rooks is determined by its set of
  columns $C = {c_1 > c_2 > dots.c > c_r}$, listed from right to left, together with an
  injective choice of rows $rho(c_t) >= c_t$. We fix $C$ and sum over $rho(c_1)$, then
  $rho(c_2)$, and so on.

  When we reach column $c_t$, the rows $rho(c_1), dots, rho(c_(t-1))$ are already
  taken. Each satisfies $rho(c_s) >= c_s > c_t$, so these $t - 1$ distinct rows lie
  strictly below the diagonal cell $(c_t, c_t)$ and never block it. Column $c_t$ of
  $Sigma$ consists of the diagonal cell, of weight $-1$, and the $n - 1 - c_t$ cells
  below it, each of weight $1 slash (n - c_t)$. Exactly $t - 1$ of the lower cells are
  blocked, so the total weight of the free cells is
  $ (n - 1 - c_t - (t - 1))/(n - c_t) - 1 = - t/(n - c_t). $
  This value does not depend on which rows are blocked. (The count of free lower cells
  is nonnegative because $c_t <= n - t$.) The iterated sum therefore factorizes. With
  $b_t := n - c_t$, which satisfy $1 <= b_1 < b_2 < dots.c < b_r <= m$, we get
  $ sum_(rho) product_((i,c) in R) E[i, c]
    = product_(t=1)^r (-t/b_t) = (-1)^r r! product_(t=1)^r 1/b_t. $
  As $C$ ranges over the $r$-subsets of $[m]$, the set ${b_1, dots, b_r}$ ranges over
  the $r$-subsets of $[m]$, and summing $product_t 1 slash b_t$ over them gives
  $e_r (hvec)$.
]

#proof(title: [Proof of @eq:esym-form])[
  By @prop:perm, @lem:JE and the vanishing of $E$ off $Sigma$, we have
  $n! thin p_n = sum_(r=0)^m (m - r)! thin W_r$. Insert @lem:rook.
]

#remark[
  The column weight in @lem:rook is the key property. On a Ferrers board, if rooks
  are placed column by column starting from the shortest column, each rook already
  placed blocks exactly one cell of the current column. This is the mechanism behind
  the factorization theorem of Goldman, Joichi and White for rook polynomials of
  Ferrers boards @gjw1975. The staircase $Sigma$ is a Ferrers board, and @lem:rook is a
  weighted analogue of that theorem. The weights are such that the weight of the
  blocked cells is also predictable: a blocking rook always removes a cell of weight
  $1 slash (n - c)$ and never the diagonal cell of weight $-1$.
] <rem:ferrers>

= The integral and Stirling forms <sec:forms>

#proof(title: [Proof of @eq:integral-form])[
  By the Beta integral, $r! (m - r)! slash n! = integral_0^1 x^r (1 - x)^(m - r) dif x$
  for $0 <= r <= m$. Hence by @eq:esym-form,
  $ p_n = integral_0^1 sum_(r=0)^m e_r (hvec) (-x)^r (1 - x)^(m - r) dif x
        = integral_0^1 product_(b=1)^m ((1 - x) - x/b) dif x. $
  The second equality is the homogeneous form of Vieta's formula,
  $sum_r e_r (y_1, dots, y_m) u^r v^(m - r) = product_b (v + u y_b)$, with $u = -x$ and
  $v = 1 - x$. Finally, $(1 - x) - x slash b = 1 - (b+1) x slash b$.
]

#proof(title: [Proof of @eq:stirling-form])[
  On the one hand, $product_(b=1)^m (1 + y slash b) = sum_r e_r (hvec) y^r$. On the other
  hand, $product_(b=1)^m (1 + y slash b) = (y + 1)(y + 2) dots.c (y + m) slash m!$, and
  by @eq:stirling-gf with $n = m + 1$,
  $(y + 1) dots.c (y + m) = sum_(k >= 1) st(n, k) y^(k - 1)$. Comparing coefficients of
  $y^r$ gives
  $ e_r (hvec) = st(n, r+1) / m!. $ <eq:e-stirling>
  Substituting into @eq:esym-form and using $r! (m - r)! slash m! = 1 slash binom(m, r)$
  gives @eq:stirling-form. Multiplying @eq:stirling-form by $n! thin m!$ gives the
  integer form stated in @thm:main.
]

#remark[
  By the symmetry $e_r (1, dots, 1 slash m) = e_(m-r)(1, dots, m) slash m!$,
  the substitution $k = m - r$ turns @eq:esym-form into
  $ p_n = 1/n! sum_(k=0)^m (-1)^(m - k) e_k (1, 2, dots, m) / binom(m, k), $
  which is exactly the formula Anderson inferred @anderson2005. @thm:main proves it.
] <rem:anderson>

= Asymptotics <sec:asymptotics>

Write $a_j := 1 + 1 slash j in (1, 2]$ and $f_n (x) := product_(j=1)^m (1 - a_j x)$, so
that $p_n = integral_0^1 f_n$. The mass of $f_n$ sits near $x = 0$, where
$f_n (x) approx e^(-S x)$ with
$ S := sum_(j=1)^m a_j = m + H_m = n - 1 + H_(n-1). $

#proposition[
  For every $n >= 2$, with $m = n - 1$,
  $ abs(p_n - 1/(n - 1 + H_(n-1))) <= 8/m^2 + e^(-m slash 4)/m + (3/4)^m. $
  Consequently $p_n = 1/n - (ln n) slash n^2 + O(n^(-2))$, and $p_n < 1 slash n$ for
  every $n >= 4630$.
] <prop:asym>

#proof[
  Split $[0, 1] = [0, 1 slash 4] union [1 slash 4, 1]$.

  _Near zero._ For $x in [0, 1 slash 4]$ we have $u_j := a_j x in [0, 1 slash 2]$. On
  that interval, $-u - u^2 <= ln(1 - u) <= -u$. With $Q := sum_j a_j^2 <= 4 m$, this
  gives $e^(-S x - Q x^2) <= f_n (x) <= e^(-S x)$. The upper bound integrates to at
  most $1 slash S$. For the lower bound, use $e^(-Q x^2) >= 1 - Q x^2$:
  $ integral_0^(1 slash 4) f_n
      >= integral_0^(1 slash 4) e^(-S x) dif x - Q integral_0^infinity x^2 e^(-S x) dif x
      = (1 - e^(-S slash 4))/S - (2 Q)/S^3. $
  Since $S >= m$ and $Q <= 4 m$,
  $abs(integral_0^(1 slash 4) f_n - 1 slash S) <= e^(-m slash 4) slash m + 8 slash m^2$.

  _Away from zero._ For $x in [1 slash 4, 1]$, each factor satisfies
  $1 - a_j x in [1 - a_j, 1 - a_j slash 4] = [-1 slash j, 3 slash 4 - 1 slash (4 j)]$.
  So $abs(1 - a_j x) <= 1$ for $j = 1$ and $abs(1 - a_j x) <= 3 slash 4$ for $j >= 2$.
  Hence $abs(f_n) <= (3 slash 4)^(m-1)$ on an interval of length $3 slash 4$, and
  $abs(integral_(1 slash 4)^1 f_n) <= (3 slash 4)^m$.

  For the asymptotic consequence, set $c_n := H_(n-1) - 1 = ln n + O(1)$. Then
  $1 slash (n + c_n) = 1 slash n - c_n slash n^2 + O(c_n^2 slash n^3)$.

  For the threshold, note that $1 slash (m+1) - 1 slash (m + H_m) = (H_m - 1) slash ((m+1)(m+H_m))$.
  Hence $p_n < 1 slash n$ whenever
  $g(m) := (H_m - 1) m^2 slash ((m+1)(m + H_m))$ exceeds
  $8 + m e^(-m slash 4) + m^2 (3 slash 4)^m$. For $m >= 2$ each factor of $g$ is
  positive and increasing; for $m/(m+H_m)$ this is because $H_m slash m$ decreases. The
  right side decreases for $m >= 7$. An exact rational computation at $m = 4629$,
  using $e^(-1 slash 4) < 4 slash 5$, shows that the inequality holds there, and
  therefore for all $m >= 4629$.
]

#remark(name: [a sharper approximation])[
  Keeping the second-order term $ln(1 - u) approx -u - u^2 slash 2$ gives
  $integral f_n approx 1 slash S - Q slash S^3$ with $Q = n + O(ln n)$. To this order
  that equals $1 slash (S + 1) = 1 slash (n + H_(n-1))$. Exact computation supports the
  refined statement
  $ p_n = 1/(n + H_(n-1)) + O((ln n) slash n^3). $
  The scaled error $n^3 (p_n - 1 slash (n + H_(n-1))) slash ln n$ equals $-1.18$,
  $-1.29$, $-1.31$, $-1.29$, $-1.26$, $-1.24$ and $-1.22$ for
  $n = 30, 100, 400, 1000, 4000, 10^4, 2 dot 10^4$. Values for $n > 300$ come from
  quadrature of the integral form, as described in @sec:verification. Carrying the same
  expansion one order further predicts a leading coefficient of $-1$, approached with
  corrections of relative order $1 slash ln n$. The slow drift of the values is
  consistent with this. Also $n^2 (p_n - 1 slash (n - 1 + H_(n-1)))$ equals $-0.889$,
  $-0.960$, $-0.972$ and $-0.990$ for $n = 10, 60, 100, 400$, which suggests that the
  error term in @prop:asym is $-(1 + o(1)) slash n^2$.

  Since $H_(n-1) = ln n + gamma + O(1 slash n)$, the refined statement would imply the
  empirical fit $p_n approx 1 slash (n + ln n + gamma)$ recorded by J. E. Schoenfield in
  OEIS A102262 @oeisA102262. The proved @prop:asym alone does not: it only gives
  $1 slash (n + ln n + gamma - 1)$ up to an error of the same order as the difference.
  The fit's relative error is $1.4 dot 10^(-3)$ at $n = 60$,
  $5.8 dot 10^(-4)$ at $n = 100$ and $8.5 dot 10^(-6)$ at $n = 1000$. For example,
  $p_100 approx 0.0095018$ and $p_1000 approx 0.00099256$. Laplace's method
  @debruijn1958 should turn this heuristic into a proof, but we have not carried
  that out.
] <rem:sharp>

#conjecture[
  For all $n >= 2$, $p_n < 1 slash n$, and $(p_n)_(n >= 3)$ is strictly decreasing.
] <conj:mono>

Both statements hold in exact arithmetic for $n <= 60$. Evaluating the explicit bound
of @prop:asym shows that it implies $p_n < 1 slash n$ for all $n >= 4630$, so the first
statement is reduced to a finite check of the range $61 <= n <= 4629$. We evaluated the
integral form @eq:integral-form in double precision by Gauss–Legendre quadrature. Where
compared, it agrees with the exact values to a relative error below $10^(-15)$. The
quadrature confirms both statements for all $n <= 4700$. The relative margins are at
least $1.9 dot 10^(-3)$ for $p_n < 1 slash n$ and at least $2.1 dot 10^(-4)$ for
monotonicity, far above the numerical error. This is evidence, not proof: a rigorous
interval evaluation over the remaining range would settle the first statement.

= Computational verification <sec:verification>

The scripts below are distributed with the paper. Every exact claim, including the
threshold in @prop:asym, is checked in rational arithmetic by `verify.py`. That script
uses only the Python standard library and runs in about 15 seconds. The floating-point
evidence for @rem:sharp and @conj:mono is produced by `conjecture_check.py`, and the
simulation of @fig:sim by the Rust program in `sim/` together with `plot_sim.py`.

- *The process itself.* We enumerate all draw sequences of the process in the
  Definition, with exact probabilities, for $2 <= n <= 9$. The result equals the
  derangement sum @eq:outcome, the permanent of @prop:perm computed by brute force, and
  @eq:esym-form.
- *The rook lemma.* We check @lem:rook by enumerating every partial permutation of
  $Sigma$, for $2 <= n <= 7$ and all $r$.
- *The closed forms.* Formulas @eq:esym-form, @eq:integral-form (integrated
  exactly as a polynomial) and @eq:stirling-form agree for $1 <= n <= 60$.
- *An independent recursion.* We also compare with a Markov chain on the number $D$ of
  "dead" papers, those whose owner has already drawn, among the $k$ papers left in the
  bag. From $(k, D)$ the chain moves to $D + 1$ with probability
  $(k - D)(k - D - 1) slash (k (k - 1))$, to $D - 1$ with probability $D^2 slash k^2$,
  and otherwise stays at $D$. Failure is $D = 0$ at $k = 1$. A recursion of this kind
  appears in @possiblywrong2011. The chain rests on a
  symmetry argument that we do not need and do not prove here. Its values agree with
  @thm:main for $1 <= n <= 60$, which makes it a useful independent check.
- *Simulation of the physical process.* A Rust program simulates the draw literally.
  Each person repeatedly draws a uniformly random paper from the bag and puts it back if
  it is their own, and the program records whether the last person is left with their
  own paper. The random number generator is xoshiro256++ with unbiased bounded sampling,
  and the seed is fixed. We used $10^7$ independent draws for each of 41 values
  $2 <= n <= 10^4$, and $4 dot 10^6$ draws for each of 5 values up to $n = 10^5$.
  @fig:sim compares the empirical failure frequencies with @thm:main. For
  $n > 300$ the exact values are obtained by quadrature of @eq:integral-form, which we
  checked against the exact rationals at $n = 60, 100, 300, 1000$ (relative error at
  most $10^(-15)$). In total $4.3 dot 10^8$ draws were simulated. At $n = 2$ no
  failure occurs, as it must. For the other 45 values of $n$, the $z$-scores give
  $chi^2 = 54.9$ on 45 degrees of freedom ($p approx 0.15$), and the largest
  $abs(z)$ is $2.60$. This is consistent with pure sampling noise.
- *No short recurrence.* No linear recurrence with polynomial coefficients of order at
  most $4$ and degree at most $6$ is satisfied by $p_1, dots, p_60$. The corresponding
  linear systems over $QQ$ have trivial kernel. This suggests that the integral form,
  rather than a short holonomic recurrence, is the natural closed form, but it proves
  nothing beyond the stated range.

#figure(
  image("fig-simulation.svg", width: 100%),
  caption: [Monte Carlo simulation of the Secret Santa draw against @thm:main. Top:
    $n p_n$ (blue, exact; consecutive values joined) and the empirical frequency times
    $n$ (orange, with 95% binomial intervals); the dashed line $n p_n = 1$ corresponds
    to $p_n = 1 slash n$. Bottom: $z$-score of each simulated frequency under the exact
    value; the shaded band is $abs(z) <= 2$. At $n = 2$ the exact value is $0$ and no
    failure was observed.],
  placement: top,
) <fig:sim>

= Related work <sec:related>

The numerators of $p_n$ in lowest terms form OEIS A102262, contributed by Jerrold
Grossman in 2005 @oeisA102262. The denominators are A102263. In the same entry,
J. E. Schoenfield gave a two-index recurrence (2006) and, from the values up to
$n = 1000$, the empirical asymptotic $1 slash (n + ln n + gamma)$ (2021). OEIS A136300
and the note of Brian Parsonnet @oeisA136300 @parsonnet compute the same values, with
numerators over $((n-1)!)^2$, from recursions on frequency tables. The blog post
@wiekvoet2012 enumerates the values for $n <= 9$. The blog post @possiblywrong2011
gives a recursion on the number of remaining "dead" papers, close to the chain of
@sec:verification. In the forum thread @anderson2005, Anderson derived a recursion by
an exchangeability argument and inferred the formula of @rem:anderson from a pattern,
checking it for $n = 3, 4$. White @white2006 and Crane and Dye @cranedye2017 study
the Secret Santa process with redraws. Crane and Dye state the per-outcome product
for successful outcomes, which is analogous to @lem:outcome, and express the success
probability through a permanent. The connection between permanents of $0$–$1$ matrices
with forbidden positions and rook polynomials is classical
@kaplanskyriordan1946 @minc1978 @stanleyEC1 @gjw1975. Penrice @penrice1991 connected
derangements and permanents to gift exchanges.

A series of notes in the Mathematical Gazette studies other Secret Santa questions,
mostly for different models of the draw
@mcguire1999 @pinkham2001 @boydridley2001 @ward2005. To our knowledge none of them gives
a closed form for $p_n$, although we have not been able to consult all of them in full.
The exact question of this paper also appears in public discussions such as
@mse2013, where only Monte Carlo estimates are given.

Our contribution is a complete proof of a closed form, and of its integral and Stirling
equivalents. The key step is the weighted staircase evaluation of @lem:rook. We also
prove a rigorous asymptotic estimate with explicit constants.

= Concluding remarks <sec:conclusion>

The proof is elementary and lends itself to machine-checked formalization. A natural
plan in Lean 4 with Mathlib has five layers: the rational identity
@eq:outcome $=$ @eq:esym-form; @lem:JE for `Matrix.permanent`; @lem:rook by induction
over columns; @eq:integral-form via Vieta's formula and the polynomial Beta integral;
and a probability-monad model of the process that proves @lem:outcome. We have not yet
completed this formalization.

Some questions remain open:
+ Prove @conj:mono, and prove the refined asymptotic of @rem:sharp.
+ Give a combinatorial or probabilistic reason why
  $n! (n-1)! thin p_n = sum_r (-1)^r st(n, r+1) r! (n-1-r)!$ is a nonnegative integer.
  Is there a sign-reversing involution?
+ Find similar closed forms for variants: drawing in a random order, forbidding
  additional pairs such as couples, or computing the probability that the final
  assignment is a single cycle.

#v(1em)
#block[
  #set par(first-line-indent: 0em)
  *Use of generative AI.* This work made substantial use of generative AI. The
  proofs, the computations, the verification and simulation code, and the draft of
  this manuscript were produced by the large language model Claude Opus 5.5
  (Anthropic), used through the agentic coding tool Claude Code, under the direction
  of the authors. Independent AI-agent reviews were used to check the proofs and the
  references. Thibaut Vercueil posed the problem and directed the work. All authors
  reviewed the manuscript and take full responsibility for its contents.
]

#v(0.5em)
#set par(first-line-indent: 0em)
#bibliography("refs.bib", title: "References", style: "ieee")
