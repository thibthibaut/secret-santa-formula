from common import *
from fractions import Fraction
from itertools import permutations
from math import factorial


# Round 12: the epilogue replaces "Other ways to draw". The redraw rule is not fair: given
# success, the final assignment (who gives to whom) is not uniform. Each outcome's price is
# the same rule as Ch 4, for a whole successful draw: 1/n! times a bonus 1 + 1/(n - c) for
# every backward arrow into c (the last turn has one slip and costs nothing). Checked
# against the exact draw tree (Crane and Dye, Lemma 3.1; paper Section "Other ways").

def price(sig: Sequence[int], n: int) -> Fraction:
    inv = {s: i for i, s in enumerate(sig, start=1)}
    p = Fraction(1, factorial(n))
    for c in range(1, n):
        if inv[c] > c:
            p *= 1 + Fraction(1, n - c)
    return p


def tree(n: int) -> dict[tuple, Fraction]:
    """The exact distribution of the successful draws, by running the redraw rule."""
    out: dict[tuple, Fraction] = {}

    def rec(i: int, bag: frozenset, path: list[int], p: Fraction) -> None:
        if i > n:
            out[tuple(path)] = p
            return
        opts = sorted(bag - {i})
        for s_ in opts:
            rec(i + 1, bag - {s_}, path + [s_], p / len(opts))
    rec(1, frozenset(range(1, n + 1)), [], Fraction(1))
    return out


def bonuses(sig: Sequence[int], n: int) -> list[Fraction]:
    inv = {s: i for i, s in enumerate(sig, start=1)}
    return [1 + Fraction(1, n - c) for c in range(1, n) if inv[c] > c]


def ftex(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else rf"\tfrac{{{x.numerator}}}{{{x.denominator}}}"


def triangle(sig: Sequence[int], center: np.ndarray, radius: float = 0.95, scale: float = 0.55) -> m.VGroup:
    """Three people on a circle with arrows giver -> receiver."""
    ang = [np.pi / 2 - 2 * np.pi * k / 3 for k in range(3)]
    pos = {i + 1: center + radius * np.array([np.cos(a), np.sin(a), 0]) for i, a in enumerate(ang)}
    ppl = m.VGroup(*[Bean(i, pcolor(i, 3), scale=scale).move_to(pos[i]) for i in (1, 2, 3)])
    arr = perm_arrows({i: s_ for i, s_ in enumerate(sig, start=1)}, pos, stroke=4, shrink=0.42, bend=-0.5, tip=0.18)
    return m.VGroup(ppl, arr)


class Ch10Favorites(Chapter):
    chapter = 10

    def construct(self) -> None:
        self.chapter_card("Epilogue", "Does the hat play favorites?")

        # the exact numbers, checked against the draw tree
        for n_ in (3, 4, 5):
            t_ = tree(n_)
            assert all(p == price(s_, n_) for s_, p in t_.items())
        t3 = tree(3)
        ok3 = sum(t3.values())
        A, B = (2, 3, 1), (3, 1, 2)
        assert set(t3) == {A, B} and ok3 == Fraction(3, 4)
        cA, cB = t3[A] / ok3, t3[B] / ok3
        assert (cA, cB) == (Fraction(1, 3), Fraction(2, 3))

        # ---------------------------------------------------------------- line 0: the question
        q1 = T("Suppose the draw succeeds.", 40, FG)
        q2 = T("Is every outcome, who gives to whom, equally likely?", 36, FG)
        no = T("No: the redraw rule plays favorites.", 40, RED)
        qs = m.VGroup(q1, q2, no).arrange(m.DOWN, buff=0.5).move_to([0, 0.4, 0])
        self.line(0,
                  ("Suppose the draw succeeds", m.FadeIn(q1)),
                  ("Is every possible outcome", m.FadeIn(q2)),
                  ("It is not", m.FadeIn(no, shift=0.2 * m.UP)),
                  ("plays favorites", m.Indicate(no, color=RED, scale_factor=1.05)))
        self.clear_all()

        # ---------------------------------------------------------------- line 1: n = 3, 1/3 vs 2/3
        LX, RX_ = -3.5, 3.5
        triA = triangle(A, np.array([LX, 1.75, 0]))
        triB = triangle(B, np.array([RX_, 1.75, 0]))
        rowA = two_line(A, 30, n=3).move_to([LX, 0.1, 0])
        rowB = two_line(B, 30, n=3).move_to([RX_, 0.1, 0])
        UNIT = 6.0  # bar length for probability 1
        BAR_Y = -1.25

        def hbar(p: Fraction, x0: float, color: str) -> m.Rectangle:
            w = float(p) * UNIT
            return m.Rectangle(width=w, height=0.5, fill_color=color, fill_opacity=0.85, stroke_width=0).move_to([x0 + w / 2, BAR_Y, 0])
        x0A, x0B = LX - 2.0, RX_ - 2.0
        barA, barB = hbar(cA, x0A, BLUE), hbar(cB, x0B, ORANGE)
        labA = M(r"\tfrac13", 40, BLUE).next_to(barA, m.RIGHT, buff=0.2)
        labB = M(r"\tfrac23", 40, ORANGE).next_to(barB, m.RIGHT, buff=0.2)
        fair = m.VGroup()
        for x0 in (x0A, x0B):
            xf = x0 + 0.5 * UNIT
            fair.add(m.DashedLine([xf, BAR_Y + 0.5, 0], [xf, BAR_Y - 0.5, 0], color=DIM, stroke_width=3))
            fair.add(T("fair: ½", 22, DIM).move_to([xf, BAR_Y + 0.7, 0]))
        axes = m.VGroup(*[m.Line([x0, BAR_Y + 0.4, 0], [x0, BAR_Y - 0.4, 0], color=DIM, stroke_width=3) for x0 in (x0A, x0B)])
        given = T("among successful draws", 24, DIM).move_to([0, BAR_Y - 0.85, 0])
        self.line(1,
                  ("one gives to two, two to three, and three to one", m.AnimationGroup(m.FadeIn(triA[0]), m.Create(triA[1], run_time=1.5), m.FadeIn(rowA))),
                  ("the other way around", m.AnimationGroup(m.FadeIn(triB[0]), m.Create(triB[1], run_time=1.5), m.FadeIn(rowB))),
                  ("You'd expect fifty-fifty", m.AnimationGroup(m.FadeIn(axes), m.FadeIn(fair))),
                  ("among successful draws", m.FadeIn(given)),
                  ("one time in three", m.AnimationGroup(m.GrowFromEdge(barA, m.LEFT), m.FadeIn(labA))),
                  ("two times in three", m.AnimationGroup(m.GrowFromEdge(barB, m.LEFT), m.FadeIn(labB))))

        # ---------------------------------------------------------------- line 2: the bonuses explain it
        tlA = pick_timeline(A, 3, LX, 1.75, 3.2, 0.5)
        tlB = pick_timeline(B, 3, RX_, 1.75, 3.2, 0.5)
        assert [ftex(b) for b in bonuses(A, 3)] == [r"\tfrac{3}{2}"] and [ftex(b) for b in bonuses(B, 3)] == [r"\tfrac{3}{2}", "2"]
        priceA = m.VGroup(M(r"\tfrac{1}{3!} \times", 36), M(r"\tfrac32", 36, BONUS), M(r"= \tfrac14", 36)).arrange(m.RIGHT, buff=0.12).move_to([LX, -2.85, 0])
        priceB = m.VGroup(M(r"\tfrac{1}{3!} \times", 36), M(r"\tfrac32", 36, BONUS), M(r"\times", 36), M("2", 36, BONUS),
                          M(r"= \tfrac12", 36)).arrange(m.RIGHT, buff=0.12).move_to([RX_, -2.85, 0])
        assert t3[A] == Fraction(1, 4) and t3[B] == Fraction(1, 2)
        rule = T("price = 1/n! × one bonus per backward arrow", 26, BONUS).move_to([0, 3.55, 0])
        extra = m.SurroundingRectangle(priceB[3], color=BONUS, buff=0.08, corner_radius=0.06, stroke_width=3)
        self.line(2,
                  ("Our bonuses explain it", m.AnimationGroup(m.FadeOut(m.VGroup(triA[1], triB[1], triA[0], triB[0])),
                                                             m.FadeIn(tlA.ppl), m.FadeIn(tlB.ppl))),
                  ("The price of a draw works for a successful draw too", m.AnimationGroup(m.Create(tlA.fwd), m.Create(tlB.fwd))),
                  ("one over n factorial, times one bonus for every arrow that points back", m.AnimationGroup(m.FadeIn(rule), m.Create(tlA.back), m.Create(tlB.back))),
                  ("The first outcome has one backward arrow", m.AnimationGroup(m.Indicate(tlA.back, color=BONUS, scale_factor=1.1), m.FadeIn(priceA))),
                  ("the second has two", m.AnimationGroup(m.Indicate(tlB.back, color=BONUS, scale_factor=1.1), m.FadeIn(priceB))),
                  ("an extra bonus of two", m.Create(extra)))
        self.wait(0.4)
        self.clear_all()

        # ---------------------------------------------------------------- line 3: n = 4, nine outcomes
        t4 = tree(4)
        ok4 = sum(t4.values())
        assert ok4 == Fraction(31, 36) and len(t4) == 9
        cond = {s_: p / ok4 for s_, p in t4.items()}
        order = sorted(t4, key=lambda s_: (cond[s_], s_))
        vals = [cond[s_] for s_ in order]
        assert vals == [Fraction(k, 31) for k in (2, 3, 3, 3, 3, 3, 4, 4, 6)]
        assert max(vals) / min(vals) == 3
        c5 = {s_: p / sum(tree(5).values()) for s_, p in tree(5).items()}
        assert max(c5.values()) / min(c5.values()) == 4

        base_y, H1 = -0.75, 3.3 / float(max(vals))
        xs = [-5.6 + 1.375 * k for k in range(9)]
        bars, toplab, labs, blabs = m.VGroup(), m.VGroup(), m.VGroup(), m.VGroup()
        shades = {1: "#7A86A8", 2: BLUE, 3: GOLD}
        for k, (s_, v) in enumerate(zip(order, vals)):
            h = float(v) * H1
            bs = bonuses(s_, 4)
            bar = m.Rectangle(width=0.95, height=h, fill_color=shades[len(bs)], fill_opacity=0.9, stroke_width=0)
            bar.move_to([xs[k], base_y + h / 2, 0])
            bars.add(bar)
            toplab.add(M(ftex(v), 30, INK).move_to(bar.get_top() + 0.42 * m.DOWN).set_z_index(3))
            tl = two_line(list(s_), size=24, n=4)
            tl.top.arrange(m.RIGHT, buff=0.1)          # tighter, so neighbouring outcomes don't run together
            tl.bot.next_to(tl.top, m.DOWN, buff=0.12)
            for a, b in zip(tl.top, tl.bot):
                b.set_x(a.get_x())
            labs.add(tl.next_to([xs[k], base_y, 0], m.DOWN, buff=0.18))
            blabs.add(M(r"\cdot".join(ftex(b) for b in bs), 28, BONUS).next_to(labs[-1], m.DOWN, buff=0.3))
        fair_y = base_y + float(Fraction(1, 9)) * H1
        fair4 = m.DashedLine([xs[0] - 0.6, fair_y, 0], [xs[-1] + 0.6, fair_y, 0], color=FG, stroke_width=3)
        fair4_lab = T("fair: 1/9 each", 24, FG).move_to([xs[0] - 0.55, fair_y + 0.25, 0], aligned_edge=m.LEFT)
        head4 = T("four people: the 9 successful outcomes", 32, FG).to_edge(m.UP, buff=0.3)
        blab_head = T("bonuses", 22, BONUS).next_to(blabs, m.LEFT, buff=0.25)
        hi, lo = bars[-1], bars[0]
        ref = m.DashedLine([hi.get_left()[0] - 0.15, lo.get_top()[1], 0], [hi.get_right()[0] + 0.2, lo.get_top()[1], 0], color=GOLD, stroke_width=3).set_z_index(4)
        dbl = m.DoubleArrow([hi.get_right()[0] + 0.25, lo.get_top()[1], 0], [hi.get_right()[0] + 0.25, hi.get_top()[1], 0],
                            buff=0, color=GOLD, stroke_width=3, tip_length=0.14)
        x3 = M(r"\times 3", 34, GOLD).next_to(dbl, m.RIGHT, buff=0.06)
        five = T("five people: × 4", 28, GOLD).next_to(head4, m.DOWN, buff=0.25).shift(2.2 * m.LEFT)
        self.line(3,
                  ("With four people, nine outcomes succeed", m.AnimationGroup(m.FadeIn(head4), m.FadeIn(labs))),
                  ("one ninth", m.AnimationGroup(m.Create(fair4), m.FadeIn(fair4_lab))),
                  ("Instead", m.AnimationGroup(m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in bars], lag_ratio=0.08), m.FadeIn(toplab))),
                  ("the more bonuses an outcome collects", m.AnimationGroup(m.FadeIn(blabs), m.FadeIn(blab_head))),
                  ("three times as often", m.AnimationGroup(m.Create(ref), m.GrowFromCenter(dbl), m.FadeIn(x3))),
                  ("With five people, four times as often", m.FadeIn(five)))
        self.wait(0.6)
        self.clear_all()

        # ---------------------------------------------------------------- line 4: so what
        hat = Hat(0.9).move_to([0, -0.9, 0])
        gold = Slip("n", GOLD, w=0.7, h=0.4).move_to(hat.opening + 0.3 * m.UP)
        fav = T("the hat has favorites", 34, BONUS).move_to([0, 2.4, 0])
        know = M(r"\text{but it fails with probability exactly } p_n", 36, GOLD).move_to([0, 1.5, 0])
        self.line(4,
                  ("So the hat has favorites", m.AnimationGroup(m.FadeIn(hat), m.FadeIn(fav))),
                  ("we now know exactly how often it fails", m.AnimationGroup(m.Write(know), m.FadeIn(gold, shift=0.3 * m.UP))))
        self.wait(1.0)
        self.clear_all()
