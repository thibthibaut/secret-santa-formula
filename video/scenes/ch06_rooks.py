from common import *
from fractions import Fraction
from itertools import combinations, permutations
from math import factorial

N4, MM = 4, 3


def corr(r: int, c: int) -> Fraction:
    """The correction e in cell (r, c): A = 1 + e."""
    if r == c:
        return Fraction(-1)
    if r < c:
        return Fraction(0)
    return Fraction(1, N4 - c)


def corr_tex(r: int, c: int) -> tuple[str, str]:
    if r == c:
        return ("(-1)", RED)
    if r < c:
        return ("0", DIM)
    return (rf"\tfrac{{1}}{{{N4 - c}}}", BONUS)


def ecol(r: int, c: int) -> str:
    return RED if r == c else (DIM if r < c else BONUS)


def ftex(x: Fraction) -> str:
    if x.denominator == 1:
        return str(x.numerator)
    sign = "-" if x < 0 else ""
    return rf"{sign}\tfrac{{{abs(x.numerator)}}}{{{x.denominator}}}"


def a_tex(r: int, c: int) -> tuple[str, str]:
    if r == c:
        return ("0", RED)
    if r < c:
        return ("1", FG)
    return (rf"\tfrac{{{N4 - c + 1}}}{{{N4 - c}}}", BONUS)


def value(S) -> Fraction:
    v = Fraction(1)
    for rc in S:
        v *= corr(*rc)
    return v


def mini(rooks: Sequence[tuple[int, int]], pick: Sequence[tuple[int, int]] = (), stair: bool = False,
         cell: float = 0.32, size: int = MM) -> m.VGroup:
    """A small board (or only its staircase) with rooks, and the pick's cells circled in gold."""
    g, sq = m.VGroup(), {}
    for r in range(1, size + 1):
        for c in range(1, size + 1):
            if stair and c > r:
                continue
            fill = RED if r == c else (BONUS if r > c else FAINT)
            s_ = m.Square(side_length=cell, stroke_color=FAINT, stroke_width=1.5, fill_color=fill,
                          fill_opacity=0.25 if r >= c else 0.0).move_to([(c - 1) * cell, -(r - 1) * cell, 0])
            sq[(r, c)] = s_
            g.add(s_)
    for rc in pick:
        g.add(m.Circle(radius=cell * 0.42, color=GOLD, stroke_width=2.5).move_to(sq[rc]))
    for rc in rooks:
        g.add(rook(cell * (0.7 if pick else 0.85)).move_to(sq[rc]))
    return g


def cells_of(tau: Sequence[int]) -> list[tuple[int, int]]:
    """The pick of a permutation: row i takes column tau[i-1]."""
    return [(i + 1, c) for i, c in enumerate(tau)]


def placements(size: int) -> list[list[tuple]]:
    """All placements on a size x size board, grouped by their number of rooks."""
    cells = [(r, c) for r in range(1, size + 1) for c in range(1, size + 1)]
    out: list[list[tuple]] = [[] for _ in range(size + 1)]
    for k in range(size + 1):
        for S in combinations(cells, k):
            if len({a for a, _ in S}) == k and len({b for _, b in S}) == k:
                out[k].append(S)
    return out


class Ch06Rooks(Chapter):
    chapter = 6

    def construct(self) -> None:
        self.chapter_card("Chapter 5", "Ones, plus a correction")
        n = N4
        rng = range(1, MM + 1)

        # ================================================================ the rewrite: 1 + correction
        B = Board(MM, cell=1.45).move_to([-3.85, -0.4, 0])
        rows = m.VGroup(*[Bean(r, pcolor(r, n), scale=0.45).next_to(B.cell(r, 1), m.LEFT, buff=0.2) for r in rng])
        cols = m.VGroup(*[Slip(c, pcolor(c, n)).next_to(B.cell(1, c), m.UP, buff=0.2) for c in rng])
        a_ent = {(r, c): M(a_tex(r, c)[0], 40, a_tex(r, c)[1]).move_to(B.cell(r, c)) for r in rng for c in rng}
        one_e, one_name = {}, {}
        for (r, c) in a_ent:
            t_, col = corr_tex(r, c)
            one_e[(r, c)] = m.VGroup(M("1+", 30), M(t_, 30, col)).arrange(m.RIGHT, buff=0.05).move_to(B.cell(r, c))
            one_name[(r, c)] = m.VGroup(M("1+", 30), M(rf"e_{{{r}{c}}}", 32, ecol(r, c))).arrange(m.RIGHT, buff=0.05).move_to(B.cell(r, c))
        self.play(m.FadeIn(m.VGroup(B.squares, rows, cols, *a_ent.values())), run_time=0.6)
        rule = M(r"\text{every cell} = 1 + e", 36, GOLD).move_to([2.6, 2.9, 0])
        self.line(0,
                  ("We have p sub n as the permanent of table A", self.wb_peek(3, [3])),
                  ("write every cell as one, plus a correction", m.FadeIn(rule)))
        lo = [(r, c) for r in rng for c in rng if r > c]
        up = [(r, c) for r in rng for c in rng if r < c]
        dg = [(i, i) for i in rng]
        leg = m.VGroup(M(r"\text{below: } e = \tfrac{1}{n-c} \;\;\text{(bonus)}", 30, BONUS),
                       M(r"\text{above: } e = 0", 30, DIM), M(r"\text{diagonal: } e = -1", 30, RED)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.22).move_to([2.6, 1.3, 0])
        self.line(1,
                  ("The correction e can be three things", m.Indicate(rule, color=GOLD)),
                  ("Below the diagonal", m.AnimationGroup(*[m.ReplacementTransform(a_ent[k], one_e[k]) for k in lo], m.FadeIn(leg[0]))),
                  ("Above the diagonal", m.AnimationGroup(*[m.ReplacementTransform(a_ent[k], one_e[k]) for k in up], m.FadeIn(leg[1]))),
                  ("on the diagonal", m.AnimationGroup(*[m.ReplacementTransform(a_ent[k], one_e[k]) for k in dg], m.FadeIn(leg[2]))))

        # ---------------------------------------------------------------- name every correction after its cell
        names = m.VGroup(M(r"e_{21} = e_{31} = \tfrac13 \qquad e_{32} = \tfrac12", 30, BONUS),
                         M(r"e_{11} = e_{22} = e_{33} = -1", 30, RED),
                         M(r"e_{12} = e_{13} = e_{23} = 0", 30, DIM)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).move_to([2.6, 0.9, 0])
        self.line(2,
                  ("Every cell has its own correction", m.AnimationGroup(m.FadeOut(leg), *[m.ReplacementTransform(one_e[k], one_name[k]) for k in one_e])),
                  ("e two one sits in row two, column one", m.AnimationGroup(m.Indicate(one_name[(2, 1)], color=BONUS, scale_factor=1.3),
                                                                            m.Indicate(rows[1], scale_factor=1.15), m.Indicate(cols[0], scale_factor=1.15))),
                  ("For four people", m.FadeIn(names[0])),
                  ("the diagonal ones are minus one", m.FadeIn(names[1])),
                  ("the rest are zero", m.FadeIn(names[2])))
        self.play(rule.animate.scale(0.8).move_to([-3.85, 3.55, 0]),
                  names.animate.scale(0.8).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12).move_to([-3.85, -3.4, 0]), run_time=0.7)

        # ================================================================ one pick, expanded with named e's
        pick = [(1, 3), (2, 1), (3, 2)]

        def ring(r: int, c: int) -> m.Circle:
            return m.Circle(radius=0.64, color=GOLD, stroke_width=6).move_to(B.cell(r, c))
        rings = m.VGroup(*[ring(r, c) for r, c in pick])
        shape = M(r"(1+e_{13})\,(1+e_{21})\,(1+e_{32})", 40, FG).move_to([2.6, 2.9, 0])
        self.line(3,
                  ("person one takes slip three", m.Create(rings[0])),
                  ("person two takes slip one", m.Create(rings[1])),
                  ("person three takes slip two", m.Create(rings[2])),
                  ("Its pick multiplies three cells", m.Write(shape)))

        subsets = [(), (0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]
        en = [r"e_{13}", r"e_{21}", r"e_{32}"]
        tx = [-0.3, 1.65, 3.6, 5.55]
        ty = [1.75, -0.85]
        pos = [[tx[k % 4], ty[k // 4], 0] for k in range(8)]
        terms, simple, pluses = [], [], []
        for k, sub in enumerate(subsets):
            full = r"\cdot ".join(en[i] if i in sub else "1" for i in range(3))
            terms.append(M(full, 26, FG).move_to(pos[k]))
            short = "".join(en[i] for i in sub) or "1"
            simple.append(M(short, 34, FG).move_to(pos[k]))
            if k:
                x0 = tx[k % 4] - 0.975 if k % 4 else tx[0] - 0.975
                pluses.append(M("+", 30, DIM).move_to([x0, ty[k // 4], 0]))
        self.line(4,
                  ("Let's expand it", m.Indicate(shape, color=GOLD)),
                  ("either the one, or the e", m.AnimationGroup(m.FadeIn(terms[0]), m.FadeIn(pluses[0]), m.FadeIn(terms[1]))),
                  ("Two choices, three times", m.LaggedStart(*[m.AnimationGroup(m.FadeIn(pluses[k - 1]), m.FadeIn(terms[k])) for k in range(2, 8)], lag_ratio=0.2)),
                  ("eight terms", m.LaggedStart(*[m.Indicate(t_, color=GOLD) for t_ in terms], lag_ratio=0.08)))
        self.line(5,
                  ("let's simplify", m.AnimationGroup(*[m.ReplacementTransform(terms[k], simple[k]) for k in range(8)], run_time=0.8)),
                  ("a one", m.Indicate(simple[0], color=GOLD, scale_factor=1.3)),
                  ("three single e's", m.Indicate(m.VGroup(*simple[1:4]), color=GOLD, scale_factor=1.15)),
                  ("three pairs", m.Indicate(m.VGroup(*simple[4:7]), color=GOLD, scale_factor=1.15)),
                  ("one term with all three", m.Indicate(simple[7], color=GOLD, scale_factor=1.15)))

        # the minis' slots (filled in line 8), and the values below them
        minis, vals, labels = [], [], []
        for k, sub in enumerate(subsets):
            rk = [pick[i] for i in sub]
            v = value(rk)
            mb = mini(rk, pick, cell=0.34).next_to(simple[k], m.DOWN, buff=0.18).set_x(pos[k][0])
            lab = M(ftex(v), 32, (DIM if v == 0 else GOLD)).next_to(mb, m.DOWN, buff=0.1)
            minis.append(mb)
            vals.append(v)
            labels.append(lab)
        shape2 = M(r"(1+0)\,(1+\tfrac13)\,(1+\tfrac12)", 40, FG).move_to(shape)
        dead = [k for k, v in enumerate(vals) if v == 0]
        alive = [k for k, v in enumerate(vals) if v != 0]
        summ = M(r"1 + \tfrac13 + \tfrac12 + \tfrac16 = 2", 40, GOLD).move_to([2.6, -3.55, 0])
        self.line(6,
                  ("put in the numbers", m.Transform(shape, shape2)),
                  ("e one three is zero", m.AnimationGroup(m.Indicate(one_name[(1, 3)], color=RED, scale_factor=1.3), m.Indicate(names[2], color=RED))),
                  ("every term that contains it vanishes", m.AnimationGroup(*[m.FadeIn(labels[k]) for k in dead],
                                                                             *[simple[k].animate.set_opacity(0.25) for k in dead])),
                  ("The rest add up to", m.AnimationGroup(*[m.FadeIn(labels[k]) for k in alive])),
                  ("plus a sixth: two", m.Write(summ)),
                  ("Exactly the product of the pick", m.Circumscribe(summ, color=GOLD)))

        # ---------------------------------------------------------------- why rooks: a term is named by its cells
        big_rooks = m.VGroup(rook(0.8).move_to(B.cell(2, 1)), rook(0.8).move_to(B.cell(3, 2))).set_z_index(10)
        idea = T("a rook on each cell whose e the term uses", 26, GOLD).move_to([2.6, 3.4, 0])
        self.line(7,
                  ("let's give each term a picture", m.FadeOut(shape)),
                  ("each e belongs to one cell", m.AnimationGroup(*[m.Indicate(one_name[k], color=GOLD, scale_factor=1.2) for k in pick])),
                  ("put a rook on each cell whose e the term uses", m.FadeIn(idea)),
                  ("Take e two one times e three two", m.Indicate(simple[6], color=GOLD, scale_factor=1.3)),
                  ("it uses cells two one and three two", m.AnimationGroup(m.Indicate(one_name[(2, 1)], color=GOLD, scale_factor=1.3),
                                                                           m.Indicate(one_name[(3, 2)], color=GOLD, scale_factor=1.3))),
                  ("it gets a rook on each", m.AnimationGroup(m.FadeIn(big_rooks, shift=0.3 * m.DOWN),
                                                              one_name[(2, 1)].animate.set_opacity(0), one_name[(3, 2)].animate.set_opacity(0))),
                  ("That picture stands for exactly this term", m.TransformFromCopy(m.VGroup(B.squares, rings, big_rooks), minis[6])),
                  ("its value is the product of the corrections under its rooks", m.Indicate(labels[6], color=GOLD, scale_factor=1.4)))
        place_def = m.VGroup(T("placement: rooks, no two in the same row or column", 24, GOLD),
                             T("one placement = one term", 24, FG)).arrange(m.DOWN, buff=0.1).move_to([2.6, 3.3, 0])
        self.line(8,
                  ("Every term gets its picture", m.LaggedStart(*[m.FadeIn(minis[k]) for k in range(8) if k != 6], lag_ratio=0.12)),
                  ("The gold circles are the whole pick", m.Indicate(rings, color=GOLD, scale_factor=1.1)),
                  ("the rooks are only the cells where the term took the correction e", m.Indicate(big_rooks, color=GOLD, scale_factor=1.2)),
                  ("no two rooks ever share a row or a column", m.Indicate(m.VGroup(*minis), color=GOLD, scale_factor=1.04)),
                  ("we'll call a placement", m.AnimationGroup(m.FadeOut(idea), m.FadeIn(place_def[0]))),
                  ("One placement, one term", m.FadeIn(place_def[1])))
        self.clear_all()

        # ================================================================ all six picks, expanded: 48 terms
        taus = list(permutations(range(1, MM + 1)))
        picks = [cells_of(t) for t in taus]
        prods = []
        for P in picks:
            v = Fraction(1)
            for rc in P:
                v *= 1 + corr(*rc)
            prods.append(v)
        assert sum(prods) == Fraction(10, 3)
        ROW = [2.55 - 0.98 * i for i in range(6)]
        TX = [-3.55 + 1.02 * j for j in range(8)]
        head = M(r"\operatorname{perm} A = \text{the sum over the 6 picks}", 32, FG).move_to([0, 3.55, 0])
        pboards, plabels, arrows = m.VGroup(), m.VGroup(), m.VGroup()
        grid: list[list[m.VGroup]] = []
        for i, P in enumerate(picks):
            pb = mini([], P, cell=0.24).move_to([-6.35, ROW[i], 0])
            pboards.add(pb)
            plabels.add(M("=" + ftex(prods[i]), 28, GOLD if prods[i] else DIM).next_to(pb, m.RIGHT, buff=0.12))
            arrows.add(M(r"\to", 28, DIM).move_to([-4.3, ROW[i], 0]))
            row = []
            for j, sub in enumerate(subsets):
                S = tuple(sorted(P[a] for a in sub))
                tb = mini(list(S), P, cell=0.24).move_to([TX[j], ROW[i], 0])
                tb.S = S
                row.append(tb)
            grid.append(row)
        total = M(r"\operatorname{perm} A = \tfrac43 + 2 = \tfrac{10}{3}", 32, GOLD).move_to([5.3, -3.45, 0])
        zero_lbl = [plabels[i] for i in range(6) if prods[i] == 0]
        live_lbl = [plabels[i] for i in range(6) if prods[i] != 0]
        cnt48 = T("6 × 8 = 48 terms", 26, FG).move_to([5.6, 0.2, 0])
        self.line(9,
                  ("the permanent adds up all six picks", m.AnimationGroup(m.FadeIn(head), m.LaggedStart(*[m.FadeIn(p_) for p_ in pboards], lag_ratio=0.12))),
                  ("Four of them are zero", m.AnimationGroup(*[m.FadeIn(x) for x in zero_lbl])),
                  ("the other two give four thirds and two", m.AnimationGroup(*[m.FadeIn(x) for x in live_lbl])),
                  ("ten thirds", m.Write(total)),
                  ("Let's expand all six", m.LaggedStart(*[m.FadeIn(a_) for a_ in arrows], lag_ratio=0.1)),
                  ("draw every term as its placement", m.LaggedStart(*[m.LaggedStart(*[m.FadeIn(tb) for tb in row], lag_ratio=0.1) for row in grid], lag_ratio=0.3, run_time=2.4)),
                  ("forty-eight terms", m.FadeIn(cnt48)))

        def boxes(S: tuple, color: str) -> m.VGroup:
            return m.VGroup(*[m.SurroundingRectangle(tb, color=color, buff=0.05, stroke_width=4) for row in grid for tb in row if tb.S == S])
        box0 = boxes((), GOLD)
        box1 = boxes(((2, 1),), BLUE)
        box2 = boxes(((2, 1), (3, 2)), GREEN)
        assert (len(box0), len(box1), len(box2)) == (6, 2, 1)
        self.line(10,
                  ("the same placement shows up in several picks", m.FadeOut(cnt48)),
                  ("The empty board, the term one, is in all six", m.LaggedStart(*[m.Create(b) for b in box0], lag_ratio=0.15)),
                  ("This single rook, e two one, is in two picks", m.LaggedStart(*[m.Create(b) for b in box1], lag_ratio=0.3)),
                  ("This pair of rooks is in just one", m.Create(box2)))

        # ---------------------------------------------------------------- collect: each placement once, times its count
        allp = placements(MM)
        assert [len(g) for g in allp] == [1, 9, 18, 6]
        CX = [-6.2 + 0.95 * j for j in range(9)]
        CY = {0: [2.85], 1: [1.75], 2: [0.65, -0.45], 3: [-1.55]}
        target: dict[tuple, m.VGroup] = {}
        for k, grp in enumerate(allp):
            for idx, S in enumerate(grp):
                y = CY[k][idx // 9]
                target[S] = mini(list(S), cell=0.24).move_to([CX[idx % 9], y, 0])
        moves, dupes, seen = [], [], set()
        for row in grid:
            for tb in row:
                if tb.S not in seen:
                    seen.add(tb.S)
                    moves.append(m.ReplacementTransform(tb, target[tb.S]))
                else:
                    ghost = target[tb.S].copy().set_opacity(0)  # merges into the first copy
                    moves.append(m.ReplacementTransform(tb, ghost))
                    dupes.append(ghost)
        ctext = ["no rooks: in 6 picks", "1 rook: in 2 picks each", "2 rooks: in 1 pick each", "3 rooks: in 1 pick each"]
        counts = m.VGroup(*[T(ctext[k], 24, GOLD if k < 2 else FG).move_to([4.75, sum(CY[k]) / len(CY[k]), 0]) for k in range(4)])
        check48 = M(r"1 \times 6 \;+\; 9 \times 2 \;+\; 18 \times 1 \;+\; 6 \times 1 \;=\; 48", 30, DIM).move_to([-2.2, -2.6, 0])
        self.line(11,
                  ("add the same terms in a different order", m.AnimationGroup(m.FadeOut(m.VGroup(box0, box1, box2, arrows, head)),
                                                                             m.FadeOut(pboards), m.FadeOut(plabels))),
                  ("write each one once", m.AnimationGroup(*moves, run_time=2.2)),
                  ("No rooks: six picks", m.FadeIn(counts[0])),
                  ("One rook: two picks each", m.FadeIn(counts[1])),
                  ("Two or three rooks: one pick each", m.AnimationGroup(m.FadeIn(counts[2]), m.FadeIn(counts[3]), m.FadeIn(check48))))
        self.remove(*dupes)
        collected = m.VGroup(*target.values())
        self.play(m.FadeOut(m.VGroup(collected, counts, check48, total)), run_time=0.6)

        # ================================================================ five people: 24 picks, which contain a placement?
        M5 = 4
        B5 = Board(M5, cell=0.85, color_fn=lambda r, c: (RED, 0.25) if r == c else ((BONUS, 0.25) if r > c else (FAINT, 0.0))).move_to([-4.4, 0.0, 0])
        lab5 = T("5 people: a 4 × 4 table", 26, DIM).next_to(B5, m.UP, buff=0.3)
        taus5 = list(permutations(range(1, M5 + 1)))
        picks5 = [cells_of(t) for t in taus5]
        PG = m.VGroup()
        for i, P in enumerate(picks5):
            PG.add(mini([], P, cell=0.19, size=M5).move_to([0.55 + 1.08 * (i % 6), 2.0 - 1.08 * (i // 6), 0]))
        lab24 = T("all 24 picks", 26, DIM).next_to(PG, m.UP, buff=0.25)
        steps = [((2, 1),), ((2, 1), (4, 3)), ((2, 1), (4, 3), (3, 2))]
        brooks = [rook(0.62).move_to(B5.cell(*rc)).set_z_index(10) for rc in steps[-1]]

        def contains(P, S) -> bool:
            return set(S) <= set(P)

        def veil(pb: m.VGroup) -> m.Rectangle:
            return m.Rectangle(width=pb.width + 0.08, height=pb.height + 0.08, fill_color=BG, fill_opacity=0.82, stroke_width=0).move_to(pb).set_z_index(5)
        veils: dict[int, m.Mobject] = {}
        hi_boxes: dict[int, m.Mobject] = {}

        def highlight(S) -> list[m.Animation]:
            """Gold boxes on the picks that contain placement S, a veil over the others."""
            anims = []
            for i, P in enumerate(picks5):
                if contains(P, S):
                    if i in veils:
                        anims.append(m.FadeOut(veils.pop(i)))
                    if i not in hi_boxes:
                        hi_boxes[i] = m.SurroundingRectangle(PG[i], color=GOLD, buff=0.04, stroke_width=3)
                        anims.append(m.Create(hi_boxes[i]))
                else:
                    if i in hi_boxes:
                        anims.append(m.FadeOut(hi_boxes.pop(i)))
                    if i not in veils:
                        veils[i] = veil(PG[i])
                        anims.append(m.FadeIn(veils[i]))
            return anims
        nlab = [T(s, 30, GOLD).next_to(B5, m.DOWN, buff=0.35) for s in ("in 6 picks", "in 2 picks", "in 1 pick")]
        for i in (0, 1, 2):
            assert sum(contains(P, steps[i]) for P in picks5) == [6, 2, 1][i]
        self.line(12,
                  ("list every pick for five people", m.AnimationGroup(m.FadeIn(B5), m.FadeIn(lab5))),
                  ("there are twenty-four picks", m.AnimationGroup(m.FadeIn(lab24), m.LaggedStart(*[m.FadeIn(p_) for p_ in PG], lag_ratio=0.05, run_time=1.6))),
                  ("Place one rook", m.FadeIn(brooks[0], shift=0.3 * m.DOWN)),
                  ("six picks contain it", m.AnimationGroup(*highlight(steps[0]), m.FadeIn(nlab[0]))),
                  ("Two rooks", m.FadeIn(brooks[1], shift=0.3 * m.DOWN)),
                  ("two picks", m.AnimationGroup(*highlight(steps[1]), m.ReplacementTransform(nlab[0], nlab[1]))),
                  ("Three rooks", m.FadeIn(brooks[2], shift=0.3 * m.DOWN)),
                  ("just one", m.AnimationGroup(*highlight(steps[2]), m.ReplacementTransform(nlab[1], nlab[2]))))

        def grey_rc(rcs) -> m.VGroup:
            out, done = m.VGroup(), set()
            for r, c in rcs:
                for k in range(1, M5 + 1):
                    for rc in ((r, k), (k, c)):
                        if rc not in done:
                            done.add(rc)
                            out.add(B5.cell(*rc).copy().set_fill("#2A2E3A", 0.9).set_stroke(width=0).set_z_index(3))
            return out
        g3 = grey_rc(steps[2])
        g1 = grey_rc(steps[0])
        free1 = m.VGroup(*[B5.cell(r, c) for r in range(1, M5 + 1) for c in range(1, M5 + 1) if r != 2 and c != 1])
        gen = M(r"r \text{ rooks} \;\Rightarrow\; (m-r)! \text{ picks}", 36, FG).next_to(B5, m.DOWN, buff=0.35)
        six = M(r"(4-1)! = 3! = 6", 34, GOLD).next_to(gen, m.DOWN, buff=0.25)
        self.line(13,
                  ("uses up r rows and r columns", m.AnimationGroup(m.FadeOut(nlab[2]), m.FadeIn(g3))),
                  ("The other rows can take the other columns in any order", m.Indicate(B5.cell(1, 4), color=GOLD, scale_factor=1.15)),
                  ("m minus r factorial ways", m.Write(gen)),
                  ("Five people, one rook", m.AnimationGroup(m.FadeOut(brooks[1]), m.FadeOut(brooks[2]), m.FadeOut(g3), m.FadeIn(g1))),
                  ("three factorial, six", m.AnimationGroup(m.Indicate(free1, color=GOLD, scale_factor=1.04), m.FadeIn(six), *highlight(steps[0]))))
        self.clear_all()

        # ================================================================ the formula, then the staircase (back to four people)
        formula = M(r"\operatorname{perm} A = \sum_{\text{placements}} (m - r)! \times \prod_{\text{rooks}} \text{correction}", 36, GOLD).move_to([0, 0.3, 0])
        smart = T("same terms, added placement by placement", 26, DIM).next_to(formula, m.DOWN, buff=0.35)
        self.line(14,
                  ("So the permanent is a sum over placements", m.Write(formula)),
                  ("The same terms as before", m.FadeIn(smart)))
        self.play(m.FadeOut(smart), formula.animate.to_edge(m.DOWN, buff=0.35), run_time=0.6)

        counts2 = counts.copy()
        dead_S = [S for S in target if any(r < c for r, c in S)]
        live_S = [S for S in target if S not in dead_S]
        assert len(live_S) == 15
        self.line(15,
                  ("Back to four people", m.AnimationGroup(m.FadeIn(collected), m.FadeIn(counts2))),
                  ("A rook above the diagonal sits on a zero correction", m.Indicate(m.VGroup(*[target[S] for S in dead_S]), color=RED, scale_factor=1.06)),
                  ("so its whole placement is worth zero", m.AnimationGroup(*[target[S].animate.set_opacity(0.12) for S in dead_S])),
                  ("Only rooks on the diagonal or below survive", m.Indicate(m.VGroup(*[target[S] for S in live_S]), color=GOLD, scale_factor=1.08)),
                  ("The rooks live on a staircase", m.AnimationGroup(*[m.Circumscribe(target[S], color=GOLD, buff=0.04) for S in live_S])))

        # ---------------------------------------------------------------- all 15 placements on the staircase
        groups = [[S for S in grp if S in live_S] for grp in allp]
        assert [len(g_) for g_ in groups] == [1, 6, 7, 1]
        W = []
        rows_g = []
        ys = [2.75, 1.05, -0.65, -2.35]
        stair_board = {}
        for r_, grp in enumerate(groups):
            boards = m.VGroup()
            w = Fraction(0)
            for S in grp:
                v = value(S)
                w += v
                mb = mini(list(S), stair=True, cell=0.29)
                lab = M(ftex(v), 28, GOLD if v > 0 else RED).next_to(mb, m.DOWN, buff=0.06)
                stair_board[S] = (mb, lab)
                boards.add(m.VGroup(mb, lab))
            boards.arrange(m.RIGHT, buff=0.26).move_to([0, ys[r_], 0]).to_edge(m.LEFT, buff=1.45)
            W.append(w)
            tag = T(f"{r_} rook" + ("s" if r_ != 1 else ""), 22, DIM).next_to(boards, m.LEFT, buff=0.25)
            rows_g.append(m.VGroup(tag, boards))
        assert W == [1, Fraction(-11, 6), 2, -1]
        # round 12: each group's computation in words (total, in how many picks, result)
        picks_n = [6, 2, 1, 1]
        assert [factorial(MM - r_) for r_ in range(4)] == picks_n
        res = [w * k for w, k in zip(W, picks_n)]
        assert sum(res) == Fraction(10, 3)
        each_tex = [rf"\text{{each in }} {MM - r_}! = {k} \text{{ pick{'s' if k > 1 else ''}}} \;\Rightarrow\; {ftex(v)}"
                    for r_, (k, v) in enumerate(zip(picks_n, res))]
        each_tex[0] = rf"\text{{in }} 3! = 6 \text{{ picks}} \;\Rightarrow\; 6"
        sums = []
        for r_, w in enumerate(W):
            tot = M(rf"\text{{total }} {ftex(w)}", 30, GOLD if w > 0 else RED)
            ea = M(each_tex[r_], 27, FG)
            g_ = m.VGroup(tot, ea).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14).move_to([2.35, ys[r_], 0], aligned_edge=m.LEFT)
            sums.append(g_)
        sums_head = T("group total × number of picks", 24, DIM).move_to([4.4, 3.7, 0])
        total2 = M(r"6 - \tfrac{11}{3} + 2 - 1 = \tfrac{10}{3} = \operatorname{perm} A \;\checkmark", 38, GOLD).move_to([3.3, -3.55, 0])
        self.line(16,
                  ("Fifteen placements survive", m.AnimationGroup(m.FadeOut(m.VGroup(*[target[S] for S in dead_S])), m.FadeOut(counts2), m.FadeOut(formula),
                                                                *[m.ReplacementTransform(target[S], stair_board[S][0]) for S in live_S], run_time=1.4)),
                  ("sorted into groups by their number of rooks", m.AnimationGroup(*[m.FadeIn(g_[0]) for g_ in rows_g],
                                                                                   *[m.FadeIn(stair_board[S][1]) for S in live_S])),
                  ("add up each group", m.LaggedStart(*[m.Indicate(g_[1], color=GOLD, scale_factor=1.02) for g_ in rows_g], lag_ratio=0.2)))
        self.line(17,
                  ("Each placement counts once for every pick it appears in", m.FadeIn(sums_head)),
                  ("No rooks: a total of one", m.FadeIn(sums[0][0])),
                  ("in three factorial, six picks", m.FadeIn(sums[0][1])),
                  ("One rook: a total of minus eleven sixths", m.FadeIn(sums[1][0])),
                  ("each in two picks", m.FadeIn(sums[1][1])),
                  ("Two rooks: a total of two", m.FadeIn(sums[2][0])),
                  ("each in one pick", m.FadeIn(sums[2][1])),
                  ("Three rooks: minus one", m.AnimationGroup(m.FadeIn(sums[3][0]), m.FadeIn(sums[3][1]))),
                  ("ten thirds", m.Write(total2)))
        many = T("100 people: far too many placements", 26, RED).to_edge(m.UP, buff=0.12).to_edge(m.RIGHT, buff=0.4)
        self.line(18,
                  ("adding up each group by hand is easy", m.Indicate(m.VGroup(*sums), color=GOLD)),
                  ("it's hopeless", m.AnimationGroup(m.FadeOut(sums_head), m.FadeIn(many))),
                  ("goes on the whiteboard", self.wb_add(4, source=m.VGroup(*sums))))
        self.wait(0.5)
        self.play(m.FadeOut(m.VGroup(*rows_g, *[stair_board[S][0] for S in live_S], *sums, total2, many)), run_time=0.7)
        self.clear_all()
