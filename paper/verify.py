"""Exact verification of every numerical claim in the paper.

Run:  python3 verify.py        (pure Python 3, standard library only; ~10 s)

All arithmetic is exact (fractions.Fraction) unless marked "float".
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, exp, factorial as fac, log


# --- 1. The physical process, enumerated exactly ---------------------------
def process(n):
    """Person i draws uniformly from the bag minus their own paper."""
    @lru_cache(None)
    def go(i, bag):
        if i == n:
            return F(1) if bag == frozenset([n]) else F(0)
        opts = [x for x in bag if x != i]
        return sum(go(i + 1, bag - {x}) for x in opts) / len(opts)
    return go(1, frozenset(range(1, n + 1)))


# --- 2. Lemma 4 (one outcome): sum over derangements of [n-1] ----------------------------
def is_derangement(t):
    return all(t[i - 1] != i for i in range(1, len(t) + 1))


def derangement_sum(n):
    m, tot = n - 1, F(0)
    for t in permutations(range(1, m + 1)):
        if not is_derangement(t):
            continue
        inv = {t[i - 1]: i for i in range(1, m + 1)}
        P = F(1)
        for i in range(1, m + 1):
            P /= n - i + 1 - (1 if inv[i] > i else 0)
        tot += P
    return tot


# --- 3. Proposition 6: permanent of A, by brute force ----------------------
def permanent_form(n):
    m = n - 1
    def A(r, c):
        return F(0) if r == c else (F(1) if r < c else 1 + F(1, n - c))
    s = F(0)
    for sg in permutations(range(1, m + 1)):
        p = F(1)
        for r in range(1, m + 1):
            p *= A(r, sg[r - 1])
        s += p
    return s / fac(n)


# --- 4. Lemma 8 (staircase rook lemma): rook sums on the staircase, by brute force ----------------
def esym(xs):
    e = [F(1)]
    for x in xs:
        e = [(e[k] if k < len(e) else 0) + (x * e[k - 1] if k else 0)
             for k in range(len(e) + 1)]
    return e


def rook_sum(n, r):
    m = n - 1
    def E(i, c):
        return F(-1) if i == c else (F(1, n - c) if i > c else F(0))
    cells = [(i, c) for c in range(1, m + 1) for i in range(c, m + 1)]
    tot = F(0)
    for R in combinations(cells, r):
        if len({i for i, _ in R}) < r or len({c for _, c in R}) < r:
            continue
        p = F(1)
        for i, c in R:
            p *= E(i, c)
        tot += p
    return tot


# --- 5. The three closed forms ---------------------------------------------
def esym_form(n):
    e = esym([F(1, b) for b in range(1, n)])
    return sum((-1) ** r * F(fac(r) * fac(n - 1 - r), fac(n)) * e[r]
               for r in range(n))


def integral_form(n):
    poly = [F(1)]
    for j in range(1, n):
        a, new = F(j + 1, j), [F(0)] * (len(poly) + 1)
        for d, c in enumerate(poly):
            new[d] += c
            new[d + 1] -= a * c
        poly = new
    return sum(c / (d + 1) for d, c in enumerate(poly))


def stirling1_row(n):
    """Unsigned Stirling numbers [n, k], k = 0..n, from x(x+1)...(x+n-1)."""
    row = [1]
    for k in range(n):
        new = [0] * (len(row) + 1)
        for d, c in enumerate(row):
            new[d] += k * c
            new[d + 1] += c
        row = new
    return row


def stirling_form(n):
    s = stirling1_row(n)
    return F(1, fac(n)) * sum(F((-1) ** r * s[r + 1], comb(n - 1, r))
                              for r in range(n))


# --- 6. Auxiliary Markov-chain recursion (Section 8) ---------------------
def markov(n):
    dist = {0: F(1)}
    for k in range(n, 1, -1):
        nd = {}
        for D, pr in dist.items():
            up, dn = F((k - D) * (k - D - 1), k * (k - 1)), F(D * D, k * k)
            for d2, q in ((D + 1, up), (D - 1, dn), (D, 1 - up - dn)):
                if q:
                    nd[d2] = nd.get(d2, 0) + pr * q
        dist = nd
    return dist.get(0, F(0))


# --- 7. Absence of a short P-recurrence -------------------------------------
def nullity(rows, ncols):
    M, rank = [r[:] for r in rows], 0
    for c in range(ncols):
        piv = next((i for i in range(rank, len(M)) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        for i in range(len(M)):
            if i != rank and M[i][c] != 0:
                f = M[i][c] / M[rank][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[rank])]
        rank += 1
    return ncols - rank


def main():
    N = 60
    for n in range(2, 10):
        vals = {process(n), derangement_sum(n), permanent_form(n), esym_form(n)}
        assert len(vals) == 1, n
    print("[ok] process = Lemma 4 = perm(A)/n! = e_r form, n = 2..9")

    for n in range(2, 8):
        e = esym([F(1, b) for b in range(1, n)])
        for r in range(n):
            assert rook_sum(n, r) == (-1) ** r * fac(r) * e[r], (n, r)
    print("[ok] rook lemma by brute force, n = 2..7, all r")

    p = {n: esym_form(n) for n in range(1, N + 1)}
    for n in range(1, N + 1):
        assert p[n] == integral_form(n) == stirling_form(n) == markov(n), n
    print(f"[ok] e_r = integral = Stirling = Markov chain, n = 1..{N}")

    assert process(1) == 1 == p[1]
    print("\n n  p_n            approx    n!(n-1)! p_n")
    for n in range(1, 11):
        print(f"{n:2d}  {str(p[n]):14s} {float(p[n]):.4f}    {p[n] * fac(n) * fac(n - 1)}")
    assert (p[3], p[4], p[5]) == (F(1, 4), F(5, 36), F(19, 144))

    assert all(p[n] < F(1, n) for n in range(2, N + 1))
    assert all(p[n] > p[n + 1] for n in range(3, N))
    print(f"\n[ok] p_n < 1/n for 2 <= n <= {N}; p_n decreasing for 3 <= n <= {N}")

    for order in range(1, 5):
        for deg in range(7):
            rows = [[F(n) ** d * p[n + k] for k in range(order + 1)
                     for d in range(deg + 1)] for n in range(1, N + 1 - order)]
            assert nullity(rows, (order + 1) * (deg + 1)) == 0, (order, deg)
    print("[ok] no P-recurrence of order <= 4, degree <= 6 fits p_1..p_60")

    print("\n n     n^2 (p_n - 1/(n-1+H))   n^3 (p_n - 1/(n+H)) / ln n   (float)")
    for n in (10, 30, 60, 100, 200, 400):
        pn = p[n] if n <= N else stirling_form(n)
        H = sum(F(1, j) for j in range(1, n))
        d1, d2 = float(pn - 1 / (n - 1 + H)), float(pn - 1 / (n + H))
        m = n - 1
        bound = 8 / m ** 2 + exp(-m / 4) / m + 0.75 ** m
        assert abs(d1) <= bound
        print(f"{n:4d}   {d1 * n * n:10.4f}               {d2 * n ** 3 / log(n):10.4f}")
    print("[ok] Proposition 12 (asymptotics) bound holds at these n")

    # Proposition 11: p_n <= (n-2)/(n-1)^2 < 1/n, with equality at n = 3.
    assert p[3] == F(1, 4) == F(3 - 2, (3 - 1) ** 2)
    assert all(p[n] < F(n - 2, (n - 1) ** 2) < F(1, n) for n in range(4, N + 1))
    print(f"[ok] Proposition 11: p_n <= (n-2)/(n-1)^2 < 1/n for 3 <= n <= {N} (equality at n = 3)")

    # Equation (positive): n!(n-1)! p_n as a sum of positive integer products.
    def positive_form(n):
        m, tot = n - 1, 0
        for t in permutations(range(1, m + 1)):
            if not is_derangement(t):
                continue
            inv = {t[i - 1]: i for i in range(1, m + 1)}
            pr = 1
            for c in range(1, m + 1):
                pr *= (n - c + 1) if inv[c] > c else (n - c)
            tot += pr
        return tot
    assert all(positive_form(n) == p[n] * fac(n) * fac(n - 1) for n in range(2, 10))
    print("[ok] positive integer formula for n!(n-1)! p_n, n = 2..9")

    # Cross-check with Mendonca (2020), Section 4.2: measured failure rate 0.01453(12) at n = 64.
    p64 = esym_form(64)
    assert abs(float(p64) - 0.01453) < 0.00012 and abs(float(p64) - 0.014530) < 5e-7
    print(f"[ok] p_64 = {float(p64):.6f}, matching Mendonca's measured 0.01453(12)")

    # Section "Other ways to run the draw": exact distributions for small n.
    def outcome_dist(n):
        """Exact distribution of the redraw process: {tuple of gifts or 'fail': prob}."""
        dist = {}
        def go(i, bag, gifts, pr):
            if i == n:
                key = "fail" if bag == (n,) else gifts + bag
                dist[key] = dist.get(key, 0) + pr
                return
            opts = [x for x in bag if x != i]
            for x in opts:
                go(i + 1, tuple(y for y in bag if y != x), gifts + (x,), pr / len(opts))
        go(1, tuple(range(1, n + 1)), (), F(1))
        return dist
    d3 = outcome_dist(3)
    assert d3 == {(2, 3, 1): F(1, 4), (3, 1, 2): F(1, 2), "fail": F(1, 4)}
    for n in range(3, 8):  # rescue swap: always a derangement
        # enumerate failing outcomes explicitly and apply every swap
        def failing(i, bag, gifts):
            if i == n:
                if bag == (n,):
                    yield gifts
                return
            for x in bag:
                if x != i:
                    yield from failing(i + 1, tuple(y for y in bag if y != x), gifts + (x,))
        for gifts in failing(1, tuple(range(1, n + 1)), ()):
            for j in range(1, n):
                final = list(gifts) + [gifts[j - 1]]
                final[j - 1] = n
                assert sorted(final) == list(range(1, n + 1))
                assert all(final[i] != i + 1 for i in range(n))
    swap3 = {k: v for k, v in d3.items() if k != "fail"}
    fail3 = (2, 1)  # the only failing outcome for n = 3: 1 -> 2, 2 -> 1
    for j in (1, 2):
        final = list(fail3) + [fail3[j - 1]]
        final[j - 1] = 3
        swap3[tuple(final)] += d3["fail"] / 2
    assert swap3 == {(2, 3, 1): F(3, 8), (3, 1, 2): F(5, 8)}
    print("[ok] n = 3 bias (1/3 vs 2/3 given success); rescue swap always a derangement, n <= 7;"
          " swap gives 3/8 vs 5/8 at n = 3")
    for n, expect in ((5, 1.152), (10, 1.0818)):
        assert abs(float(1 / (1 - p[n])) - expect) < 1e-3
    der = lambda n: sum((-1) ** k * fac(n) // fac(k) for k in range(n + 1))
    assert abs(fac(10) / der(10) - 2.71828) < 1e-5
    print("[ok] expected numbers of complete draws (redraw rule, strict restart)")

    # Section "Not all successful draws are equally likely": Lemma (successful outcomes)
    # and Proposition (most likely / least likely = n - 1), against the brute-force process.
    for n in range(3, 8):
        d = outcome_dist(n)
        succ = {k: v for k, v in d.items() if k != "fail"}
        ders = [t for t in permutations(range(1, n + 1)) if all(t[i] != i + 1 for i in range(n))]
        assert sorted(succ) == sorted(ders)
        for t, pr in succ.items():
            inv = {t[i]: i + 1 for i in range(n)}
            w = F(1)
            for c in range(1, n):
                if inv[c] > c:
                    w *= 1 + F(1, n - c)
            assert pr == w / fac(n)
        lo, hi = min(succ.values()), max(succ.values())
        assert hi / lo == n - 1
        assert succ[tuple(list(range(2, n + 1)) + [1])] == lo
        assert succ[tuple([n] + list(range(1, n)))] == hi
    tot4 = sum(v for k, v in outcome_dist(4).items() if k != "fail")
    assert sorted(v / tot4 * 31 for k, v in outcome_dist(4).items() if k != "fail") == [2, 3, 3, 3, 3, 3, 4, 4, 6]
    print("[ok] successful outcomes: product formula, max/min = n - 1 for 3 <= n <= 7; n = 4: 2,3,3,3,3,3,4,4,6 /31")

    g = 0.5772156649015329
    for n in (60, 100, 1000):
        pn = float(p[n] if n <= N else stirling_form(n))
        print(f"n={n}: p_n = {pn:.6g}, rel. err. of 1/(n+ln n+gamma) = "
              f"{abs(pn - 1 / (n + log(n) + g)) / pn:.2e}")


if __name__ == "__main__":
    main()
