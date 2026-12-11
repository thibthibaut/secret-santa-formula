# The probability that the last Secret Santa drawer is left with their own name

In a Secret Santa draw, *n* people take turns drawing names from a hat, and anyone who draws
their own name puts it back and draws again. The draw fails when the last person is left with
only their own name. This repository proves an exact formula for that probability,

$$p_n = \int_0^1 \prod_{j=1}^{n-1} \Bigl(1 - \frac{j+1}{j}\,x\Bigr)\,dx,$$

and shows that the redraw rule is not fair: conditionally on success, the most likely
outcome is *n* − 1 times as likely as the least likely one.

- `paper/`: the paper (`main.tex`, `main.pdf`), the exact-arithmetic verification script
  `verify.py`, numerical checks and the Monte Carlo simulation (`sim/`).
- `lean/`: a Lean 4 + Mathlib formalization of the main theorem, starting from a model of
  the draw with redraws.
- `video/`: the sources of the explainer video (ManimGX scenes and narration script).

Authors: Robin Godino, Thibault Scoquart, Thibaut Vercueil.
