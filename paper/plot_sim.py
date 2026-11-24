"""Figure: Monte Carlo simulation of the Secret Santa process vs. Theorem 2.

Inputs : sim/sim.csv  (n, runs, failures), produced by sim/run.sh
Outputs: fig-simulation.svg, fig-simulation.pdf, and a summary on stdout.
Needs  : numpy, matplotlib.

Ground truth: exact rationals (Stirling form) for n <= 300; for larger n, the
integral form evaluated by composite Gauss-Legendre quadrature, which is checked
against the exact values at n = 60, 100, 300 and 1000 before use.
"""
import csv
import math
import sys
from fractions import Fraction as F
from math import comb, factorial as fac

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Palette: categorical slots 1-2 of the reference palette (validated, light mode).
EXACT, SIM = "#2a78d6", "#eb6834"
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3de"


def stirling_exact(n):
    row = [1]
    for k in range(n):
        new = [0] * (len(row) + 1)
        for d, c in enumerate(row):
            new[d] += k * c
            new[d + 1] += c
        row = new
    return F(1, fac(n)) * sum(F((-1) ** r * row[r + 1], comb(n - 1, r))
                              for r in range(n))


_gx, _gw = np.polynomial.legendre.leggauss(40)


def integral_quad(n):
    """p_n = int_0^1 prod_{j<n} (1 - (1+1/j) x) dx, by graded Gauss-Legendre."""
    if n == 1:
        return 1.0
    a = 1.0 + 1.0 / np.arange(1, n)
    S = a.sum()
    # breakpoints 0, 1/(4S), 1/(2S), 1/S, 2/S, ... up to 1, then [.., 1]
    br = [0.0] + [min(1.0, 2.0 ** k / S) for k in range(-2, 64)]
    br = sorted(set(br))
    xs, ws = [], []
    for lo, hi in zip(br[:-1], br[1:]):
        xs.append(lo + (hi - lo) * (_gx + 1) / 2)
        ws.append((hi - lo) / 2 * _gw)
    x, w = np.concatenate(xs), np.concatenate(ws)
    total = 0.0
    for chunk in range(0, len(x), 256):
        xc = x[chunk:chunk + 256]
        fac_ = 1.0 - np.outer(xc, a)                      # (points, n-1)
        logabs = np.log(np.abs(fac_)).sum(axis=1)
        sign = np.where((fac_ < 0).sum(axis=1) % 2 == 1, -1.0, 1.0)
        total += float((w[chunk:chunk + 256] * sign * np.exp(logabs)).sum())
    return total


exact_cache = {}


def p_exact(n):
    if n not in exact_cache:
        exact_cache[n] = float(stirling_exact(n)) if n <= 300 else integral_quad(n)
    return exact_cache[n]


def main():
    # 1. validate the quadrature against exact rationals
    worst = 0.0
    for n in (60, 100, 300, 1000):
        ex = float(stirling_exact(n))
        worst = max(worst, abs(integral_quad(n) - ex) / ex)
    assert worst < 1e-10, worst
    print(f"quadrature vs exact (n = 60, 100, 300, 1000): max rel. error {worst:.1e}")

    # 2. simulation data
    rows = [tuple(map(int, r)) for r in csv.reader(open(sys.argv[1] if len(sys.argv) > 1 else "sim/sim.csv")) if r[0] != "n"]
    n_s = np.array([r[0] for r in rows])
    R = np.array([r[1] for r in rows], dtype=float)
    k = np.array([r[2] for r in rows], dtype=float)
    p_hat = k / R
    p_ex = np.array([p_exact(int(n)) for n in n_s])

    # 3. z-scores under the null "p = p_n" (n = 2 has p_n = 0: must see 0 failures)
    assert all(k[n_s == 2] == 0), "n = 2 produced a failure"
    mask = n_s >= 3
    sd = np.sqrt(p_ex * (1 - p_ex) / R)
    z = np.where(mask, (p_hat - p_ex) / np.where(sd > 0, sd, 1), 0.0)
    chi2, df = float((z[mask] ** 2).sum()), int(mask.sum())
    print(f"points: {len(n_s)} (n = {n_s.min()}..{n_s.max()}), total runs {R.sum():.3g}")
    print(f"chi^2 = {chi2:.1f} on {df} d.o.f.; max |z| = {abs(z[mask]).max():.2f}; "
          f"|z| > 2 at {int((abs(z[mask]) > 2).sum())} points")
    # Wilson-Hilferty approx. upper tail for chi^2
    wh = ((chi2 / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    print(f"approx. P(chi^2_{df} >= {chi2:.1f}) = {0.5 * math.erfc(wh / math.sqrt(2)):.2f}")

    # 4. figure
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm",
        "axes.formatter.use_mathtext": True, "font.size": 9,
        "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
        "ytick.color": MUTED, "axes.linewidth": 0.6, "svg.fonttype": "path", "pdf.fonttype": 42,
    })
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(6.2, 4.6), sharex=True,
        gridspec_kw={"height_ratios": [2.2, 1], "hspace": 0.08})

    n_line = np.unique(np.concatenate([np.arange(2, 101),
                                       np.round(np.logspace(2, 5, 160)).astype(int)]))
    y_line = n_line * np.array([p_exact(int(n)) for n in n_line])

    ax1.axhline(1.0, color=MUTED, lw=0.8, ls=(0, (4, 3)), zorder=1)
    ax1.text(2.15, 1.012, r"$1/n$", color=MUTED, fontsize=8, va="bottom")
    ax1.plot(n_line, y_line, color=EXACT, lw=1.4, zorder=2,
             label=r"exact $n\,p_n$ (Theorem 2)")
    ci = 1.96 * np.sqrt(p_hat * (1 - p_hat) / R)
    ax1.errorbar(n_s, n_s * p_hat, yerr=n_s * ci, fmt="o", ms=3.6, mfc=SIM,
                 mec="white", mew=0.6, ecolor=SIM, elinewidth=0.9, capsize=0,
                 zorder=3, label=r"simulation, 95% interval")
    ax1.set_xscale("log")
    ax1.set_ylim(-0.03, max(1.08, float((n_s * (p_hat + ci)).max()) * 1.02))
    ax1.set_ylabel(r"$n \cdot p_n$")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)

    ax2.axhspan(-2, 2, color=GRID, lw=0, zorder=0)
    ax2.axhline(0, color=MUTED, lw=0.6, zorder=1)
    ax2.plot(n_s[mask], z[mask], "o", ms=3.6, mfc=SIM, mec="white", mew=0.6, zorder=3)
    ax2.set_ylim(-4, 4)
    ax2.set_yticks([-2, 0, 2])
    ax2.set_ylabel(r"$z$-score")
    ax2.set_xlabel(r"number of participants $n$")
    ax2.set_xlim(1.7, 1.4e5)

    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color=GRID, lw=0.5)
        ax.set_axisbelow(True)
        ax.tick_params(length=2.5, width=0.6)

    out = sys.argv[2] if len(sys.argv) > 2 else "fig-simulation"
    fig.savefig(out + ".svg", bbox_inches="tight")
    fig.savefig(out + ".pdf", bbox_inches="tight")
    print("wrote fig-simulation.svg / .pdf")


if __name__ == "__main__":
    main()
