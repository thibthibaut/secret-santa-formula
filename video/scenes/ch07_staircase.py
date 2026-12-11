from common import *
from fractions import Fraction
from itertools import combinations

from ch06_rooks import MM, N4, corr, ftex, mini

N = N4  # four people: a 3 x 3 staircase, as at the end of Ch 6


def staircase_groups() -> list[list[tuple]]:
    stair = [(r, c) for r in range(1, MM + 1) for c in range(1, r + 1)]
    groups: list[list[tuple]] = [[] for _ in range(MM + 1)]
    for k in range(MM + 1):
        for S in combinations(stair, k):
            if len({a for a, _ in S}) == k and len({b for _, b in S}) == k:
                groups[k].append(S)
    return groups


def value(S) -> Fraction:
    v = Fraction(1)
    for rc in S:
        v *= corr(*rc)
    return v


def cols_of(S) -> tuple[int, ...]:
    return tuple(sorted(c for _, c in S))


class Ch07Staircase(Chapter):
    chapter = 7

    def construct(self) -> None:
        self.chapter_card("Chapter 6", "The staircase")
        groups = staircase_groups()

        # ================================================================ the groups, as at the end of Ch 6
        ys = [2.75, 1.05, -0.65, -2.35]
        rows_g, by_S = [], {}
        for k, grp in enumerate(groups):
            bs = m.VGroup()
            for S in grp:
                mb = mini(list(S), stair=True, cell=0.34)
                v = value(S)
                g = m.VGroup(mb, M(ftex(v), 30, GOLD if v > 0 else RED).next_to(mb, m.DOWN, buff=0.06))
                by_S[S] = g
                bs.add(g)
            bs.arrange(m.RIGHT, buff=0.32).move_to([0, ys[k], 0]).to_edge(m.LEFT, buff=1.5)
            tag = T(f"{k} rook" + ("s" if k != 1 else ""), 22, DIM).next_to(bs, m.LEFT, buff=0.25)
            rows_g.append(m.VGroup(tag, bs))
        W = [sum((value(S) for S in g), Fraction(0)) for g in groups]
        assert W == [1, Fraction(-11, 6), 2, -1]
        sums = [M(rf"{ftex(w)} \times {MM - k}!", 34, FG).move_to([4.6, ys[k], 0], aligned_edge=m.LEFT) for k, w in enumerate(W)]
        self.line(0,
                  ("we added up each group of placements by hand", m.AnimationGroup(m.LaggedStart(*[m.FadeIn(g_) for g_ in rows_g], lag_ratio=0.2),
                                                                                   m.FadeIn(m.VGroup(*sums)))),
                  ("Can we find a group's total", m.Indicate(m.VGroup(*sums), color=GOLD)))

        # ================================================================ piles: same group, same columns
        piles = [(2, 3), (1, 3), (1, 2)]
        pile_y = [1.75, 0.0, -1.85]
        moves, pile_labels, pile_tot = [], m.VGroup(), m.VGroup()
        for p_i, cols in enumerate(piles):
            members = [S for S in groups[2] if cols_of(S) == cols]
            for j, S in enumerate(members):
                moves.append(by_S[S].animate.scale(1.2).move_to([-2.6 + 1.6 * j, pile_y[p_i], 0]))
            pile_labels.add(T(f"columns {cols[0]}, {cols[1]}", 28, FG).move_to([-5.4, pile_y[p_i], 0]))
            tot = sum((value(S) for S in members), Fraction(0))
            pile_tot.add(M(rf"\text{{total}} = {ftex(tot)}", 38, GOLD).move_to([4.4, pile_y[p_i], 0]))
        assert [sum((value(S) for S in groups[2] if cols_of(S) == c), Fraction(0)) for c in piles] == [1, Fraction(2, 3), Fraction(1, 3)]
        pile_def = T("pile: the placements of one group whose rooks use the same columns", 26, GOLD).to_edge(m.UP, buff=0.3)
        others = m.VGroup(rows_g[0], rows_g[1], rows_g[3], rows_g[2][0], m.VGroup(*sums))
        self.line(1,
                  ("Take the group with two rooks", m.Indicate(rows_g[2], color=GOLD, scale_factor=1.03)),
                  ("sort them by the columns their rooks use", m.AnimationGroup(m.FadeOut(others), *moves, m.FadeIn(pile_labels), run_time=1.6)),
                  ("Each stack is a pile", m.FadeIn(pile_def)))
        self.line(2,
                  ("Columns two and three", m.FadeIn(pile_tot[0])),
                  ("Columns one and three", m.FadeIn(pile_tot[1])),
                  ("Columns one and two", m.FadeIn(pile_tot[2])))
        self.clear_all()

        # ================================================================ one pile is a product: the 2 x 2 table
        CELL = 1.1
        O = np.array([-5.6, 1.25, 0])

        def at(r: int, c: int) -> np.ndarray:
            return O + np.array([(c - 1) * CELL, -(r - 1) * CELL, 0])
        cells, wts = {}, {}
        for c in range(1, MM + 1):
            for r in range(c, MM + 1):
                cells[(r, c)] = m.Square(side_length=CELL, stroke_color=FAINT, stroke_width=2, fill_color=RED if r == c else BONUS,
                                         fill_opacity=0.22).move_to(at(r, c))
                wts[(r, c)] = M("-1" if r == c else ftex(corr(r, c)), 38, RED if r == c else BONUS).move_to(at(r, c))
        stair = m.VGroup(*cells.values(), *wts.values())
        col_lab = m.VGroup(*[T(f"col {c}", 22, DIM).next_to(cells[(c, c)], m.UP, buff=0.1) for c in range(1, MM + 1)])
        col3 = m.VGroup(cells[(3, 3)], wts[(3, 3)], col_lab[2])
        tag = T("the pile: columns 1 and 2", 28, GOLD).move_to([-4.5, 3.55, 0])
        rk2 = rook(0.75).move_to(at(3, 2)).set_z_index(10)
        rk1 = rook(0.75).move_to(at(2, 1)).set_z_index(10)
        self.line(3,
                  ("every pile's total is a product", m.AnimationGroup(m.FadeIn(stair), m.FadeIn(col_lab))),
                  ("Take the last pile", m.AnimationGroup(m.FadeIn(tag), col3.animate.set_opacity(0.25))),
                  ("one rook in column two and one rook in column one", m.AnimationGroup(m.FadeIn(rk2, shift=0.3 * m.DOWN), m.FadeIn(rk1, shift=0.3 * m.DOWN))),
                  ("those two cells, multiplied", m.Indicate(m.VGroup(rk1, rk2), color=GOLD)))

        # the table: rows = where column 2's rook sits, columns = where column 1's rook sits
        XE, YE = [1.55, 4.95], [1.25, -1.25]
        hd = lambda txt, v: m.VGroup(T(txt, 26, FG), M(v, 30, FG)).arrange(m.RIGHT, buff=0.15)
        chead = m.VGroup(hd("col 1 rook on", r"-1"), hd("col 1 rook on", r"\tfrac13"))
        for h, x in zip(chead, XE):
            h.move_to([x, 2.85, 0])
        rhead = m.VGroup(hd("col 2 rook on", r"-1"), hd("col 2 rook on", r"\tfrac12"))
        for h, y in zip(rhead, YE):
            h.move_to([-0.05, y, 0], aligned_edge=m.RIGHT)
        combos = [[((2, 2), (1, 1)), ((2, 2), (3, 1))], [((3, 2), (1, 1)), ((3, 2), (2, 1))]]
        prods = [[r"(-1)\cdot(-1) = 1", r"(-1)\cdot\tfrac13 = -\tfrac13"], [r"\tfrac12\cdot(-1) = -\tfrac12", r"\tfrac12\cdot\tfrac13 = \tfrac16"]]
        entries = m.VGroup()
        for i in range(2):
            for j in range(2):
                S = combos[i][j]
                mb = mini(list(S), stair=True, cell=0.4)
                pr = M(prods[i][j], 32, FG).next_to(mb, m.DOWN, buff=0.12)
                entries.add(m.VGroup(mb, pr).move_to([XE[j], YE[i], 0]))
        assert sorted(value(c) for row in combos for c in row) == sorted([Fraction(1), Fraction(-1, 3), Fraction(-1, 2), Fraction(1, 6)])
        self.line(4,
                  ("Column two's rook has two spots", m.Indicate(m.VGroup(cells[(2, 2)], cells[(3, 2)]), color=GOLD, scale_factor=1.05)),
                  ("its red minus one", m.AnimationGroup(rk2.animate.move_to(at(2, 2)), rk1.animate.move_to(at(3, 1)), m.FadeIn(rhead[0]))),
                  ("or the half below it", m.AnimationGroup(rk2.animate.move_to(at(3, 2)), rk1.animate.move_to(at(2, 1)), m.FadeIn(rhead[1]))),
                  ("Column one's rook also has two spots", m.Indicate(m.VGroup(cells[(1, 1)], cells[(2, 1)], cells[(3, 1)]), color=GOLD, scale_factor=1.04)),
                  ("its red minus one", m.AnimationGroup(rk1.animate.move_to(at(1, 1)), m.FadeIn(chead[0]))),
                  ("or a third", m.AnimationGroup(rk1.animate.move_to(at(2, 1)), m.FadeIn(chead[1]))),
                  ("Two spots times two spots", m.LaggedStart(*[m.FadeIn(e) for e in entries], lag_ratio=0.25)),
                  ("exactly the four placements of the pile", m.Indicate(entries, color=GOLD, scale_factor=1.03)))
        br1 = M(r"\Bigl(-1 + \tfrac12\Bigr) \times \Bigl(-1 + \tfrac13\Bigr)", 40, FG)
        br2 = M(r"= \Bigl(-\tfrac12\Bigr) \times \Bigl(-\tfrac23\Bigr) = \tfrac13 \;\checkmark", 40, GOLD)
        brs = m.VGroup(br1, br2).arrange(m.RIGHT, buff=0.2).move_to([1.9, -3.35, 0])
        if brs.width > 9.6:
            brs.scale_to_fit_width(9.6)
        self.line(5,
                  ("expanding brackets, backwards", m.Write(br1)),
                  ("minus a half, times minus two thirds", m.Write(br2)),
                  ("the pile's total", m.Circumscribe(br2, color=GOLD)))

        # ================================================================ the catch: rows are shared
        RX = 2.4
        self.play(m.FadeOut(m.VGroup(entries, chead, rhead, brs, rk1)), run_time=0.6)

        def block(r: int, c: int) -> m.VGroup:
            sq = m.Square(side_length=CELL, stroke_width=0, fill_color="#2A2E3A", fill_opacity=0.92).move_to(at(r, c))
            return m.VGroup(sq, T("✗", 34, DIM).move_to(at(r, c))).set_z_index(6)
        bl3, bl2 = block(3, 1), block(2, 1)
        dash3 = m.DashedLine(at(3, 2) + 0.4 * m.LEFT, at(3, 1) + 0.42 * m.RIGHT, color=DIM).set_z_index(7)
        dash2 = m.DashedLine(at(2, 2) + 0.4 * m.LEFT, at(2, 1) + 0.42 * m.RIGHT, color=DIM).set_z_index(7)
        free1 = M(r"\text{col 1, free cells: } -1 + \tfrac13 = -\tfrac23", 38, FG).move_to([RX, 2.4, 0])
        self.line(6,
                  ("Two rooks can't share a row", m.Indicate(m.VGroup(cells[(3, 1)], cells[(3, 2)]), color=GOLD, scale_factor=1.04)),
                  ("column one's third is not always the same cell", m.Indicate(m.VGroup(wts[(2, 1)], wts[(3, 1)]), color=BONUS, scale_factor=1.4)),
                  ("When column two's rook sits at the bottom", m.Indicate(rk2, color=GOLD)),
                  ("it blocks column one's bottom cell", m.AnimationGroup(m.Create(dash3), m.FadeIn(bl3))),
                  ("When it sits higher", m.AnimationGroup(rk2.animate.move_to(at(2, 2)), m.ReplacementTransform(dash3, dash2))),
                  ("it blocks the middle one", m.ReplacementTransform(bl3, bl2)),
                  ("Either way", m.Write(free1)))

        rtl = m.Arrow([-2.6, 3.05, 0], [-5.9, 3.05, 0], buff=0, color=GOLD, stroke_width=4, tip_length=0.2)
        rtl_l = T("right to left", 22, GOLD).next_to(rtl, m.UP, buff=0.05)
        why = m.VGroup(T("• a rook from the right sits below the red cell:\n   it never blocks the −1", 26, FG),
                       T("• all lower cells of a column are worth the same", 26, FG),
                       T("only how many are blocked matters, not which", 28, GOLD)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3).move_to([RX, 0.4, 0])
        self.line(7,
                  ("we go from right to left", m.AnimationGroup(m.FadeOut(tag), m.GrowArrow(rtl), m.FadeIn(rtl_l))),
                  ("A rook coming from the right", m.AnimationGroup(m.FadeIn(why[0]), m.Indicate(wts[(1, 1)], color=RED, scale_factor=1.4))),
                  ("all the lower cells of a column are worth the same", m.AnimationGroup(m.FadeIn(why[1]), m.Indicate(m.VGroup(wts[(2, 1)], wts[(3, 1)]), color=BONUS, scale_factor=1.3))),
                  ("only how many cells are blocked matters", m.FadeIn(why[2])))

        # left to right does not work: a rook in column 1 can block column 2's red cell
        ltr = T("left to right?", 28, RED).move_to([RX, 2.4, 0])
        rkL = rook(0.75).move_to(at(2, 1)).set_z_index(10)
        redx = m.VGroup(m.Square(side_length=CELL, stroke_width=0, fill_color="#2A2E3A", fill_opacity=0.92).move_to(at(2, 2)),
                        T("✗", 34, RED).move_to(at(2, 2))).set_z_index(6)
        lowx = m.VGroup(m.Square(side_length=CELL, stroke_width=0, fill_color="#2A2E3A", fill_opacity=0.92).move_to(at(3, 2)),
                        T("✗", 34, DIM).move_to(at(3, 2))).set_z_index(6)
        res = m.VGroup(M(r"\text{col 1 rook in row 1:}\quad \text{col 2} = -1 + \tfrac12 = -\tfrac12", 32),
                       M(r"\text{col 1 rook in row 2:}\quad \text{col 2} = \tfrac12", 32, RED),
                       M(r"\text{col 1 rook in row 3:}\quad \text{col 2} = -1", 32)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.35).move_to([RX, 0.2, 0])
        self.line(8,
                  ("Left to right would not work", m.AnimationGroup(m.FadeOut(m.VGroup(why, free1, rk2, bl2, dash2, rtl, rtl_l)), m.FadeIn(ltr))),
                  ("a rook in column one could sit on column two's red cell", m.AnimationGroup(m.FadeIn(rkL, shift=0.3 * m.DOWN), m.FadeIn(redx), m.FadeIn(res[1]))),
                  ("column two's total would change", m.Succession(
                      m.AnimationGroup(rkL.animate.move_to(at(1, 1)), m.FadeOut(redx), m.FadeIn(res[0]), run_time=0.8),
                      m.AnimationGroup(rkL.animate.move_to(at(3, 1)), m.FadeIn(lowx), m.FadeIn(res[2]), run_time=0.8))))
        self.play(m.FadeOut(m.VGroup(ltr, res, rkL, lowx)), run_time=0.6)

        # ================================================================ column totals, the general rule
        rk2b = rook(0.75).move_to(at(3, 2)).set_z_index(10)
        bl3b = block(3, 1)
        t1 = T("rook 1", 22, GOLD).next_to(col_lab[1], m.UP, buff=0.08)
        t2 = T("rook 2", 22, GOLD).next_to(col_lab[0], m.UP, buff=0.08)
        ct_def = T("column total: the sum of a column's free cells", 28, GOLD).move_to([RX, 3.2, 0])
        c2r = M(r"\text{col 2, rook 1:}\quad -1 + \tfrac12 = -\tfrac12 = -\frac{1}{4-2}", 34).move_to([RX, 2.25, 0])
        c1r = M(r"\text{col 1, rook 2:}\quad -1 + \tfrac13 = -\tfrac23 = -\frac{2}{4-1}", 34).move_to([RX, 1.2, 0])
        self.line(9,
                  ("its column total", m.AnimationGroup(m.FadeIn(ct_def), m.FadeIn(rk2b), m.FadeIn(bl3b))),
                  ("Column two received the first rook", m.AnimationGroup(m.FadeIn(t1), m.Write(c2r))),
                  ("Column one received the second rook", m.AnimationGroup(m.FadeIn(t2), m.Write(c1r))))
        gen1 = M(r"\text{column } c \text{, rook number } t:\quad t-1 \text{ lower cells blocked}", 32, FG).move_to([RX, 0.05, 0])
        gen2 = M(r"-1 + (n-c-t)\cdot\frac{1}{n-c} = -\frac{t}{n-c}", 40, GOLD).move_to([RX, -0.95, 0])
        self.line(10,
                  ("when column c receives rook number t", m.Write(gen1)),
                  ("its total is minus t, over n minus c", m.Write(gen2)))
        # round 11: the sign gets its own beat, in plain words, before (-1)^r is written
        signs = m.VGroup(M(r"2 \text{ rooks:}\quad (-)\times(-) = +", 32, FG),
                         M(r"3 \text{ rooks:}\quad (-)\times(-)\times(-) = -", 32, FG),
                         M(r"\text{sign} = (-1)^r:\;\; + \text{ if } r \text{ is even},\; - \text{ if } r \text{ is odd}", 32, GOLD)
                         ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.28).move_to([RX, -2.55, 0])
        if signs.width > 9.0:
            signs.scale_to_fit_width(9.0)
        self.line(11,
                  ("every column total is negative", m.Indicate(gen2, color=RED, scale_factor=1.05)),
                  ("Multiply down a pile", m.Indicate(m.VGroup(c2r, c1r), color=GOLD, scale_factor=1.03)),
                  ("minus times minus gives plus", m.FadeIn(signs[0])),
                  ("it's minus again", m.FadeIn(signs[1])),
                  ("plus for an even number of rooks", m.Indicate(m.VGroup(signs[0], signs[1]), color=GOLD, scale_factor=1.03)),
                  ("minus one to the r", m.Write(signs[2])))
        self.play(m.FadeOut(signs), run_time=0.5)
        pile_f = M(r"\text{pile total} = (-1)^r \times r! \times \prod_{\text{columns used}} \frac{1}{n-c}", 36, FG).move_to([RX, -2.25, 0])
        if pile_f.width > 8.8:
            pile_f.scale_to_fit_width(8.8)
        our = M(r"\text{our pile: } (+) \times 2! \times \tfrac12 \times \tfrac13 = \tfrac13 \;\checkmark", 36, GOLD).move_to([RX, -3.4, 0])
        self.line(12,
                  ("The t's multiply to r factorial", m.Write(pile_f)),
                  ("each column the pile uses", m.Indicate(pile_f, color=GOLD, scale_factor=1.02)),
                  ("For our pile", m.Write(our)))
        self.clear_all()

        # ================================================================ the three piles, as products
        mini_p, lab_p = m.VGroup(), m.VGroup()
        for p_i, cols in enumerate(piles):
            members = [S for S in groups[2] if cols_of(S) == cols]
            row = m.VGroup(*[mini(list(S), stair=True, cell=0.3) for S in members]).arrange(m.RIGHT, buff=0.25)
            row.move_to([-4.3, 2.2 - 1.45 * p_i, 0], aligned_edge=m.LEFT)
            mini_p.add(row)
            lab_p.add(T(f"columns {cols[0]}, {cols[1]}", 24, FG).move_to([-5.75, 2.2 - 1.45 * p_i, 0]))
        ptex = [r"1 = 2! \times \tfrac12 \times 1", r"\tfrac23 = 2! \times \tfrac13 \times 1", r"\tfrac13 = 2! \times \tfrac13 \times \tfrac12"]
        prow = m.VGroup(*[M(t, 38, FG).move_to([2.6, 2.2 - 1.45 * k, 0], aligned_edge=m.LEFT) for k, t in enumerate(ptex)])
        gsum = M(r"\text{group total} = 2! \times \Bigl(\tfrac12 + \tfrac13 + \tfrac16\Bigr) = 2 \;\checkmark", 44, GOLD).move_to([0, -2.5, 0])
        self.line(13,
                  ("The other two piles work the same way", m.AnimationGroup(m.FadeIn(mini_p), m.FadeIn(lab_p), m.FadeIn(prow[2]))),
                  ("two factorial times a half", m.FadeIn(prow[0])),
                  ("two factorial times a third", m.FadeIn(prow[1])),
                  ("Add the three piles", m.Indicate(prow, color=GOLD, scale_factor=1.03)),
                  ("That's two", m.Write(gsum)),
                  ("without listing a single placement", m.Circumscribe(gsum, color=GOLD)))
        self.clear_all()

        # ================================================================ S_r (a plain sum of products), and every group checked
        g3 = M(r"\text{total of the group with } r \text{ rooks} = (-1)^r\, r! \times \sum_{\text{choose } r \text{ columns}} \; \prod \frac{1}{n-c}", 38, FG).move_to([0, 3.0, 0])
        g4 = wb_formula(5, 38).move_to([0, 1.7, 0])
        if g4.width > 13.2:
            g4.scale_to_fit_width(13.2)
        name = M(r"n = 4:\quad \text{the numbers } \tfrac{1}{n-c} \text{ are } \tfrac13,\ \tfrac12,\ 1", 30, DIM).next_to(g4, m.DOWN, buff=0.25)
        self.line(14,
                  ("a group's total is the sign, times r factorial", m.Write(g3)),
                  ("add over every choice", m.Indicate(g3, color=GOLD, scale_factor=1.02)),
                  ("Let's call that sum S sub r", m.Write(g4)),
                  ("It only uses the numbers one, one half", m.FadeIn(name)))
        E = [Fraction(1), Fraction(11, 6), Fraction(1), Fraction(1, 6)]
        heads = [M("r", 32, DIM), M("S_r", 32, DIM), M(r"(-1)^r\, r!\, S_r", 32, DIM), T("by hand", 24, DIM)]
        XS = [-4.2, -2.2, 0.6, 3.6]
        hrow = m.VGroup(*[h.move_to([x, 0.15, 0]) for h, x in zip(heads, XS)])
        tab = []
        for r_ in range(4):
            y = -0.6 - 0.75 * r_
            tot = (-1) ** r_ * Fraction(1 if r_ < 2 else (2 if r_ == 2 else 6)) * E[r_]
            assert tot == W[r_]
            tab.append(m.VGroup(M(str(r_), 34).move_to([XS[0], y, 0]), M(ftex(E[r_]), 34).move_to([XS[1], y, 0]),
                                M(ftex(tot), 34, GOLD).move_to([XS[2], y, 0]),
                                M(ftex(W[r_]) + r"\;\checkmark", 34, GREEN).move_to([XS[3], y, 0])))
        rule_l = m.Line([-5.0, -0.2, 0], [4.6, -0.2, 0], color=FAINT, stroke_width=2)
        self.line(15,
                  ("Check it on all four groups", m.AnimationGroup(m.FadeIn(hrow), m.Create(rule_l), m.FadeIn(m.VGroup(*[t[0] for t in tab])))),
                  ("S sub r is one, eleven sixths, one, and one sixth", m.LaggedStart(*[m.FadeIn(t[1]) for t in tab], lag_ratio=0.25)),
                  ("so the totals are one, minus eleven sixths, two, and minus one", m.LaggedStart(*[m.FadeIn(t[2]) for t in tab], lag_ratio=0.25)),
                  ("exactly what we added by hand", m.LaggedStart(*[m.FadeIn(t[3]) for t in tab], lag_ratio=0.15)),
                  ("That goes on the whiteboard", self.wb_add(5, source=g4)))
        self.clear_all()

        # ================================================================ the whiteboard, put together
        s3 = wb_formula(3, 34).move_to([0, 3.2, 0])
        s4 = wb_formula(4, 34).move_to([0, 2.15, 0])
        s5 = wb_formula(5, 34).move_to([0, 1.15, 0])
        for s_ in (s4, s5):
            if s_.width > 13.4:
                s_.scale_to_fit_width(13.4)
        self.line(16,
                  # round 12: the board stays up while results 3 and 4 are read out (longer hold)
                  ("put the whiteboard together", self.wb_peek(5, [3, 4, 5], take={3: s3, 4: s4, 5: s5})),
                  ("we now know every group's total", m.Indicate(s5, color=GOLD, scale_factor=1.02)))
        thm = M(r"p_n = \sum_{r=0}^{m} (-1)^r \, \frac{r!\,(m-r)!}{n!}\; S_r", 56, GOLD).move_to([0, -0.85, 0])
        tbox = m.SurroundingRectangle(thm, color=GOLD, buff=0.25, corner_radius=0.12)
        self.line(17, ("So p sub n is the sum over r", m.AnimationGroup(m.Write(thm, run_time=4), m.Create(tbox))))
        chk = M(r"n = 4:\quad \frac{6 - \tfrac{11}{3} + 2 - 1}{24} = \frac{5}{36} \;\checkmark", 46, GREEN).move_to([0, -2.95, 0])
        assert (6 - Fraction(11, 3) + 2 - 1) / 24 == Fraction(5, 36)
        self.line(18,
                  ("For four people", m.Write(chk)),
                  ("Five thirty-sixths", m.Circumscribe(chk, color=GREEN)),
                  ("the last line on our whiteboard", self.wb_add(6, source=thm, hold=1.6)))
        self.wait(0.6)
        self.clear_all()
