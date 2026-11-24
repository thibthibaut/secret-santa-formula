"""Floating-point evidence for Conjecture 13 and the constants in Remark 12.

Evaluates the integral form of Theorem 2 by graded Gauss-Legendre quadrature
(see plot_sim.py; checked there against exact rationals to ~1e-15 relative).
Needs numpy. Runtime: a few minutes.
"""
import math
from fractions import Fraction as F

import numpy as np

from plot_sim import integral_quad, stirling_exact

N = 4700
p = {n: integral_quad(n) for n in range(2, N + 2)}
for n in (60, 300):
    assert abs(p[n] - float(stirling_exact(n))) < 1e-13 * p[n]
margin = min(1 - n * p[n] for n in range(61, N + 1))
dec = min((p[n] - p[n + 1]) / p[n] for n in range(61, N + 1))
assert margin > 0 and dec > 0
print(f"p_n < 1/n and p_n > p_(n+1) for 61 <= n <= {N}")
print(f"  min relative margin 1 - n p_n = {margin:.2e}; min relative decrease = {dec:.2e}")

print("\n n      n^3 (p_n - 1/(n+H_{n-1})) / ln n")
for n in (400, 1000, 4000, 10000, 20000):
    pn = p[n] if n in p else integral_quad(n)
    H = math.fsum(1 / j for j in range(1, n))
    print(f"{n:6d}  {(pn - 1 / (n + H)) * n ** 3 / math.log(n):.3f}")
