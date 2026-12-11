# arXiv submission metadata

Copy these fields into the arXiv submission form. Upload `arxiv-submission.tar.gz`, a TeX
source submission. It contains `main.tex`, `main.bbl` (arXiv uses an uploaded `.bbl`
whose name matches the main file, so the bibliography is fixed exactly as built here),
`fig-simulation.pdf`, and the code as ancillary files under `anc/`.

To rebuild the package after editing `main.tex` or `refs.bib`:
`latexmk -pdf main.tex`, copy the new `main.bbl` and the files into `arxiv/`, then
`tar czf arxiv-submission.tar.gz -C arxiv main.tex main.bbl fig-simulation.pdf anc`.
The current package (2026-12-11: humanity remark removed, Section 7 on the bias of the redraw
rule added) was rebuilt with Tectonic: 15 pages, no undefined references. It has not been
re-checked with plain `pdflatex` since; do that before submitting.

**Title**
The probability that the last Secret Santa drawer is left with their own name

**Authors**
Robin Godino, Thibault Scoquart, Thibaut Vercueil

**Primary category:** math.CO   **Cross-list:** math.PR

**MSC class:** 05A05, 05A15 (primary); 05A16, 05A19, 15A15, 60C05, 68V20 (secondary)

**Comments**
15 pages, 1 figure. Lean 4 formalization of the main theorem, verification and simulation code included as ancillary files. This work made substantial use of generative AI; see the statement at the end of the paper.

**Abstract** (plain text with TeX math, as the arXiv form expects)

In a Secret Santa draw, $n$ people take turns drawing names from a bag, and anyone who draws their own name puts it back and draws again. The draw fails when the last person is left with only their own name. We prove that the failure probability is $p_n = \int_0^1 \prod_{j=1}^{n-1} (1 - \frac{j+1}{j} x)\,dx = \frac{1}{n!} \sum_{r=0}^{n-1} (-1)^r {n \brack r+1} / \binom{n-1}{r}$, where ${n \brack k}$ are the unsigned Stirling numbers of the first kind; equivalently, $p_n$ is an alternating sum of elementary symmetric polynomials of $1, 1/2, \dots, 1/(n-1)$. The numerators and denominators of $p_n$ are OEIS A102262 and A102263. Previously, recursive computations, an upper bound of order $1/n$, and a formula equivalent to the last one, inferred from a pattern, were known. Following an observation of Crane and Dye, the proof writes $n!\,p_n$ as the permanent of an explicit matrix. It then splits that matrix as the all-ones matrix plus a lower-triangular perturbation, and evaluates the resulting rook sum on a staircase board, where the weight of each column depends only on how many rooks were already placed. We also show that $p_n < 1/n$ for all $n \ge 2$, and from the integral form we prove $p_n = 1/(n-1+H_{n-1}) + O(n^{-2})$, hence $p_n = 1/n - (\ln n)/n^2 + O(n^{-2})$. A heuristic second-order refinement accounts for the empirical fit $p_n \approx 1/(n+\ln n+\gamma)$ recorded in the OEIS. All identities are checked in exact arithmetic for $n \le 60$ and against brute-force enumeration of the process for $n \le 9$. A Monte Carlo simulation of the physical draw agrees with the formula up to $n = 10^5$. The main theorem, starting from a model of the draw with redraws, is formally verified in Lean 4 with Mathlib.

## Checklist against arXiv requirements

- [x] No AI system listed as an author. arXiv's moderation policy says: "generative AI language tools should not be listed as an author".
- [x] Significant use of generative AI reported in the paper ("Use of generative AI" statement).
- [ ] Every author has read the paper and accepts full responsibility for it. Per arXiv: each author must "individually take full responsibility for all its contents, irrespective of how the contents were generated". Only the authors themselves can tick this box.
- [x] Submitted as TeX source, arXiv's preferred format. arXiv compiles the PDF and also generates an HTML version.
- [ ] `main.bbl` included; re-run the plain `pdflatex` preflight on the 2026-12-11 package (the previous one passed with TeX Live 2023). After uploading, check the PDF that arXiv produces.
- [x] Figure is a vector PDF with embedded TrueType fonts (no Type 3).
- [x] Affiliations: independent researchers (Robin Godino: Voiron, France; Thibault Scoquart and Thibaut Vercueil: Paris, France), printed at the end by amsart. Contact email: Thibaut Vercueil.
- [ ] Endorsement: first-time submitters to math.CO may need an endorsement from an established author. arXiv tells you during submission.
- [ ] Licence: choose one in the form. CC BY 4.0 is common.
- [x] Code attached as arXiv ancillary files in `anc/`: `verify.py`, `conjecture_check.py`, `plot_sim.py`, `sim/`, and the Lean 4 project `lean/` (build with `lake exe cache get && lake build`).
