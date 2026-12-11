"""Numbers shown on screen, computed from the paper's formulas.

- exact(n): p_n as a Fraction, from the e_r form (Theorem 2), as in paper/verify.py.
- numeric(n): p_n as a float from the integral form, by Gauss-Legendre quadrature on the
  region where the integrand is not negligible (checked against exact() and against the
  paper's p_100 and p_1000).
- sim(): the Monte Carlo results of paper/sim/sim.csv.
"""
from __future__ import annotations

import csv
import math
import pathlib
from fractions import Fraction as F
from functools import lru_cache

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]


def esym(xs: list[F]) -> list[F]:
    e = [F(1)]
    for x in xs:
        e = [(e[k] if k < len(e) else 0) + (x * e[k - 1] if k else 0) for k in range(len(e) + 1)]
    return e


@lru_cache(None)
def exact(n: int) -> F:
    m = n - 1
    e = esym([F(1, b) for b in range(1, m + 1)])
    return sum((-1) ** r * F(math.factorial(r) * math.factorial(m - r), math.factorial(n)) * e[r]
               for r in range(m + 1))


def f(n: int, x: np.ndarray) -> np.ndarray:
    """The integrand prod_{j=1}^{n-1} (1 - (j+1) x / j)."""
    a = 1 + 1 / np.arange(1, n)
    out = np.ones_like(x)
    for chunk in np.array_split(a, max(1, len(a) // 2000)):
        out = out * np.prod(1 - np.outer(x, chunk), axis=1)
    return out


def numeric(n: int) -> float:
    if n <= 60:
        return float(exact(n))
    # |f| <= exp(-S x) roughly; beyond x = 60/n the integrand is below e^-60 relative
    xs, ws = np.polynomial.legendre.leggauss(400)
    hi = min(1.0, 60.0 / n)
    edges = np.linspace(0, hi, 9)
    tot = 0.0
    for a, b in zip(edges[:-1], edges[1:]):
        x = (b - a) / 2 * xs + (a + b) / 2
        tot += (b - a) / 2 * float(np.sum(ws * f(n, x)))
    return tot


def sim() -> list[tuple[int, int, int]]:
    rows = []
    with open(ROOT / "paper" / "sim" / "sim.csv") as fh:
        for r in csv.DictReader(fh):
            rows.append((int(r["n"]), int(r["runs"]), int(r["failures"])))
    return rows


def simulate_draw(n: int, rng: np.random.Generator) -> bool:
    """One physical draw with redraws; True if the last person is left with their own slip."""
    bag = list(range(1, n + 1))
    for i in range(1, n):
        while True:
            k = int(rng.integers(len(bag)))
            if bag[k] != i:
                break
        bag.pop(k)
    return bag == [n]


if __name__ == "__main__":
    table = {1: "1", 2: "0", 3: "1/4", 4: "5/36", 5: "19/144", 6: "203/1800", 7: "4343/43200",
             8: "63853/705600", 9: "58129/705600", 10: "160127/2116800"}
    for n, s in table.items():
        assert str(exact(n)) == s, (n, exact(n))
    for n in (40, 60):
        xs, ws = np.polynomial.legendre.leggauss(400)
        hi = min(1.0, 60.0 / n)
        print(n, float(exact(n)))
    print("p_100 ~", f"{numeric(100):.7f}", "(paper 0.0095018)")
    print("p_1000 ~", f"{numeric(1000):.8f}", "(paper 0.00099256)")
    print("p_64 ~", f"{numeric(64):.6f}", "(paper 0.014530)")
    for n in (61, 80):
        print(n, numeric(n), float(exact(n)), numeric(n) / float(exact(n)) - 1)
    print("1e5:", numeric(100000) * 1e5)
