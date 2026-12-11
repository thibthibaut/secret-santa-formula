from common import *
from fractions import Fraction


def circle_positions(k: int, radius: float, center: np.ndarray, start: float = np.pi / 2) -> list[np.ndarray]:
    return [center + radius * np.array([np.cos(start - 2 * np.pi * i / k), np.sin(start - 2 * np.pi * i / k), 0])
            for i in range(k)]


def draw_prob(tau: Sequence[int], n: int) -> Fraction:
    """P(X = tau) for a failing draw tau of [n-1] (Lemma 4 of the paper, computed directly)."""
    bag, p = set(range(1, n + 1)), Fraction(1)
    for i, t in enumerate(tau, start=1):
        p /= len(bag - {i})
        bag.remove(t)
    return p


# the nine derangements of {1,2,3,4}: six 4-cycles, then the three double swaps
NINE = [(2, 3, 4, 1), (2, 4, 1, 3), (3, 1, 4, 2), (3, 4, 2, 1), (4, 1, 2, 3), (4, 3, 1, 2),
        (2, 1, 4, 3), (3, 4, 1, 2), (4, 3, 2, 1)]
SWAPS = {(2, 1, 4, 3), (3, 4, 1, 2), (4, 3, 2, 1)}


def square_diagram(tau: Sequence[int], n: int, side: float = 1.25, scale: float = 0.42,
                   extra: dict[int, int] | None = None) -> m.VGroup:
    """People 1..4 on the corners of a square (clockwise from top left) with arrows i -> tau(i)."""
    corners = {1: np.array([-side / 2, side / 2, 0]), 2: np.array([side / 2, side / 2, 0]),
               3: np.array([side / 2, -side / 2, 0]), 4: np.array([-side / 2, -side / 2, 0])}
    people = m.VGroup(*[Bean(i, pcolor(i, n), scale=scale).move_to(corners[i]) for i in range(1, 5)])
    tmap = {i: t for i, t in enumerate(tau, start=1)}
    arr = perm_arrows(tmap, corners, stroke=3, shrink=0.36 * scale / 0.42 + 0.04, tip=0.13)
    g = m.VGroup(people, arr)
    g.people, g.arrows, g.corners = people, arr, corners
    return g


class Ch03Derangements(Chapter):
    chapter = 3

    def construct(self) -> None:
        self.chapter_card("Chapter 2", "Failures are derangements")
        n = 6

        # -- line 0: fails <=> slip n never drawn
        hat = hat_box([Slip("n", GOLD, w=0.8, h=0.5, size=28)], label="hat, at the very end").move_to([0, 1.0, 0])
        eq = M(r"\text{fail} \iff \text{slip } n \text{ is never drawn}", 46).next_to(hat, m.DOWN, buff=0.8)
        self.line(0,
                  ("The draw fails exactly when", m.FadeIn(eq, shift=0.2 * m.UP)),
                  ("still in the hat at the very end", m.FadeIn(hat)))
        self.play(m.FadeOut(m.VGroup(hat, eq)), run_time=0.6)

        # -- line 1: persons 1..5 pass their slips among themselves (n = 6)
        center = np.array([-2.7, -0.35, 0])
        pos = circle_positions(5, 2.15, center)
        ppl = [Bean(i + 1, pcolor(i + 1, n), scale=0.7).move_to(pos[i]) for i in range(5)]
        last = Bean(6, GOLD, scale=0.7).move_to([5.6, -0.1, 0])
        last_slip = Slip(6, GOLD).next_to(last, m.DOWN, buff=0.25)

        def outward(i: int) -> np.ndarray:
            u = (pos[i] - center) / np.linalg.norm(pos[i] - center)
            return pos[i] + 0.95 * u
        own = [Slip(i + 1, pcolor(i + 1, n), w=0.5, h=0.36, size=20).move_to(outward(i)) for i in range(5)]
        tau = {1: 2, 2: 1, 3: 4, 4: 5, 5: 3}  # person -> slip drawn
        lab = M(r"n = 6", 36, DIM).to_corner(m.UL)
        self.line(1,
                  ("persons one through n minus one", m.AnimationGroup(m.FadeIn(lab), *[m.FadeIn(p) for p in ppl], m.FadeIn(last), m.FadeIn(last_slip))),
                  ("only ever drew slips one through n minus one", m.LaggedStart(*[m.FadeIn(s) for s in own], lag_ratio=0.1)),
                  ("passed their slips among themselves", m.AnimationGroup(*[own[tau[i + 1] - 1].animate(path_arc=1.2).move_to(outward(i)) for i in range(5)])))

        # -- line 2: arrows person -> owner of the slip drawn (no self-loop, 2-cycles drawn apart)
        centers = {i + 1: pos[i] for i in range(5)}

        def arrows_for(t: dict[int, int]) -> m.VGroup:
            return perm_arrows(t, centers, shrink=0.5, bend=-0.45, tip=0.2)
        arrows = arrows_for(tau)
        self.line(2,
                  ("Draw an arrow", m.LaggedStart(*[m.Create(a) for a in arrows], lag_ratio=0.2)),
                  ("every arrow goes to someone else", m.Indicate(arrows, color=GOLD, scale_factor=1.03)))
        defn = m.VGroup(
            T("derangement", 40, GOLD),
            T("a shuffle in which nobody\nends up with their own slip", 26, FG),
        ).arrange(m.DOWN, buff=0.2).move_to([3.9, 2.55, 0])
        self.line(3,
                  ("shuffle n minus one slips", m.Indicate(m.VGroup(*own), color=GOLD, scale_factor=1.1)),
                  ("Mathematicians call that a derangement", m.FadeIn(defn, shift=0.2 * m.DOWN)))

        # -- line 4: several derangements of {1..5}
        def row_for(t: dict[int, int]) -> m.VGroup:
            return two_line([t[i] for i in range(1, 6)], size=30, n=n).move_to([3.4, -2.75, 0])
        cap = T("one derangement of {1, …, 5}", 26, DIM).move_to([3.4, -1.85, 0])
        cap2 = T("another one", 26, DIM).move_to(cap)
        cap3 = T("and another", 26, DIM).move_to(cap)
        row = row_for(tau)
        tau2 = {1: 2, 2: 3, 3: 4, 4: 5, 5: 1}   # one 5-cycle, around the circle
        tau3 = {1: 4, 4: 1, 2: 5, 5: 3, 3: 2}   # (1 4)(2 5 3)
        inv = lambda t: {v: k for k, v in t.items()}

        def regroup(t: dict[int, int]) -> list[m.Animation]:
            iv = inv(t)
            return [own[k - 1].animate(path_arc=1.0).move_to(outward(iv[k] - 1)) for k in range(1, 6)]
        a2 = cycle_arrows(pos, 2.15, center, clockwise=True, gap=0.3)  # a visible circle
        a3 = arrows_for(tau3)
        r2, r3 = row_for(tau2), row_for(tau3)
        self.line(4,
                  ("This is one example", m.AnimationGroup(m.FadeIn(cap), m.FadeIn(row))),
                  ("And this is another", m.AnimationGroup(*regroup(tau2), m.ReplacementTransform(arrows, a2),
                                                          m.ReplacementTransform(row, r2), m.ReplacementTransform(cap, cap2))),
                  ("And here is another one", m.AnimationGroup(*regroup(tau3), m.ReplacementTransform(a2, a3),
                                                              m.ReplacementTransform(r2, r3), m.ReplacementTransform(cap2, cap3))))
        self.clear_all()

        # -- line 5: n = 4, the two derangements of {1,2,3}
        n = 4
        cA, cB = np.array([-3.4, 0.7, 0]), np.array([3.4, 0.7, 0])

        def tri(c: np.ndarray, clockwise: bool) -> m.VGroup:
            ps = circle_positions(3, 1.3, c)
            bs = m.VGroup(*[Bean(i + 1, pcolor(i + 1, n), scale=0.6).move_to(ps[i]) for i in range(3)])
            order = [0, 1, 2] if clockwise else [0, 2, 1]
            arr = cycle_arrows([ps[k] for k in order], 1.3, c, clockwise=clockwise, gap=0.36)
            return m.VGroup(bs, arr)
        A, B = tri(cA, True), tri(cB, False)
        rowA = two_line([2, 3, 1], size=30, n=n).next_to(A, m.DOWN, buff=0.4)
        rowB = two_line([3, 1, 2], size=30, n=n).next_to(B, m.DOWN, buff=0.4)
        leftA = m.VGroup(Slip(4, GOLD, w=0.5, h=0.36, size=20), check_mark(False, 34)).arrange(m.RIGHT, buff=0.15).next_to(rowA, m.RIGHT, buff=0.5)
        leftB = leftA.copy().next_to(rowB, m.RIGHT, buff=0.5)
        title = M(r"n = 4:\ \text{derangements of } \{1,2,3\}", 40).to_edge(m.UP, buff=0.4)
        self.line(5,
                  ("For four people", m.FadeIn(title)),
                  ("one takes two, two takes three, and three takes one", m.AnimationGroup(m.FadeIn(A[0]), m.Create(A[1], run_time=2), m.FadeIn(rowA), m.FadeIn(leftA))),
                  ("the other way around", m.AnimationGroup(m.FadeIn(B[0]), m.Create(B[1], run_time=2), m.FadeIn(rowB), m.FadeIn(leftB))))

        # -- line 6: n = 5, the nine derangements of {1,2,3,4}
        n = 5
        both = T("with 3 people, both are cycles", 28, DIM).to_edge(m.DOWN, buff=0.5)
        cells = m.VGroup()
        for t in NINE:
            d = square_diagram(t, n)
            r = two_line(list(t), size=24, n=n).next_to(d, m.RIGHT, buff=0.35)
            cells.add(m.VGroup(d, r))
        for k, c in enumerate(cells):
            rr, cc = divmod(k, 3)
            c.move_to([-4.4 + 4.4 * cc, 2.05 - 2.15 * rr, 0])
        title5 = M(r"n = 5:\ \text{the 9 derangements of } \{1,2,3,4\}", 34).to_edge(m.UP, buff=0.12)
        cycles_lab = T("one big cycle", 24, FG)
        swap_frames = m.VGroup(*[m.SurroundingRectangle(cells[k], buff=0.12, corner_radius=0.12, color=TEAL, stroke_width=3) for k in (6, 7, 8)])
        swaps_lab = T("two swaps", 24, TEAL).next_to(swap_frames, m.DOWN, buff=0.08)
        cyc_frames = m.VGroup(*[m.SurroundingRectangle(cells[k], buff=0.12, corner_radius=0.12, color=DIM, stroke_width=2) for k in range(6)])
        self.line(6,
                  ("both happen to be cycles", m.FadeIn(both)),
                  ("With five people", m.AnimationGroup(m.FadeOut(m.VGroup(A, B, rowA, rowB, leftA, leftB, both)),
                                                        m.ReplacementTransform(title, title5))),
                  ("nine derangements", m.LaggedStart(*[m.FadeIn(c) for c in cells], lag_ratio=0.12, run_time=2.4)),
                  ("six big cycles", m.LaggedStart(*[m.Create(f) for f in cyc_frames], lag_ratio=0.1)),
                  ("two separate swaps", m.AnimationGroup(m.Create(swap_frames), m.FadeIn(swaps_lab))))
        self.clear_all()

        # -- lines 7-9: the equivalence, both ways, and why a successful draw is not one
        tau = (2, 1, 4, 3)
        nodes = m.VGroup(*[draw_node(i, tau[i - 1], n, scale=0.42) for i in range(1, 5)]).arrange(m.DOWN, buff=0.22, aligned_edge=m.LEFT)
        nodes.move_to([-4.4, 0.35, 0])
        left_hat = hat_box([Slip(5, GOLD, w=0.5, h=0.36, size=20)], label="left in the hat").next_to(nodes, m.DOWN, buff=0.35)
        fail_x = check_mark(False, 34).next_to(left_hat, m.RIGHT, buff=0.25)
        head_l = T("a failing draw", 30, FG).next_to(nodes, m.UP, buff=0.4)
        diag = square_diagram(tau, n, side=2.2, scale=0.55).move_to([3.6, 0.2, 0])
        head_r = T("a derangement of {1, …, 4}", 30, FG).move_to([3.6, head_l.get_y(), 0])
        imp = M(r"\Longrightarrow", 70, GREEN).move_to([-0.3, 0.75, 0])
        back = M(r"\Longleftarrow", 70, GREEN).move_to([-0.3, -0.35, 0])
        self.line(7,
                  ("the precise claim", m.AnimationGroup(m.FadeIn(head_l), m.FadeIn(nodes), m.FadeIn(left_hat), m.FadeIn(fail_x))),
                  ("Every failing draw is a derangement", m.AnimationGroup(m.FadeIn(head_r), m.FadeIn(diag), m.GrowFromEdge(imp, m.LEFT))))
        self.line(8,
                  ("And conversely", m.GrowFromEdge(back, m.RIGHT)),
                  ("at each step", m.LaggedStart(*[m.Indicate(nd.slip, color=GOLD, scale_factor=1.3) for nd in nodes], lag_ratio=0.45, run_time=3.0)),
                  ("isn't the drawer's own", m.LaggedStart(*[m.Circumscribe(nd, color=GREEN, run_time=0.8) for nd in nodes], lag_ratio=0.2)))
        # a successful draw: 1 -> 2, 2 -> 1, 3 -> 5, 4 -> 3; person 5 gets slip 4
        ok_nodes = m.VGroup(*[draw_node(i, s, n, scale=0.42) for i, s in ((1, 2), (2, 1), (3, 5), (4, 3))])
        ok_nodes.arrange(m.DOWN, buff=0.22, aligned_edge=m.LEFT).move_to(nodes)
        ok_hat = hat_box([Slip(4, pcolor(4, n), w=0.5, h=0.36, size=20)], label="left in the hat").move_to(left_hat)
        ok_mark = check_mark(True, 34).move_to(fail_x)
        head_ok = T("a successful draw", 30, FG).move_to(head_l)
        p5 = Bean(5, GOLD, scale=0.55).move_to(diag.get_center() + np.array([2.75, -1.1, 0]))
        cs = dict(diag.corners)
        cs = {k: diag.people[k - 1].get_center() for k in range(1, 5)}
        cs[5] = p5.get_center()
        ok_arrows = perm_arrows({1: 2, 2: 1, 3: 5, 4: 3}, cs, stroke=3, shrink=0.55, tip=0.15)
        not_der = T("not a derangement of {1, …, 4}", 28, RED).next_to(diag, m.DOWN, buff=0.35)
        self.line(9,
                  ("A successful draw is never one of them", m.AnimationGroup(
                      m.FadeOut(m.VGroup(imp, back)), m.ReplacementTransform(head_l, head_ok), m.ReplacementTransform(nodes, ok_nodes),
                      m.ReplacementTransform(left_hat, ok_hat), m.ReplacementTransform(fail_x, ok_mark), m.FadeOut(head_r))),
                  ("someone among the first n minus one", m.AnimationGroup(m.FadeIn(p5), m.ReplacementTransform(diag.arrows, ok_arrows), m.Circumscribe(ok_nodes[2], color=GOLD))),
                  ("took slip n", m.FadeIn(not_der)))
        self.clear_all()

        # -- line 10: recap chain and the sum
        boxes = m.VGroup(T("the draw\nfails", 30, FG), T("the last slip\nis slip n", 30, FG),
                         T("persons 1 … n−1\nform a derangement", 30, FG))
        iffs = m.VGroup(M(r"\iff", 50, GOLD), M(r"\iff", 50, GOLD))
        chain = m.VGroup(boxes[0], iffs[0], boxes[1], iffs[1], boxes[2]).arrange(m.RIGHT, buff=0.45).move_to([0, 1.6, 0])
        total = M(r"p_n = \sum_{\text{derangements of } 1, \dots, n-1} \mathbb{P}(\text{draw})", 46, GOLD).move_to([0, -0.9, 0])
        tbox = m.SurroundingRectangle(total, buff=0.3, corner_radius=0.15, color=GOLD, stroke_width=3)
        self.line(10,
                  ("The draw fails", m.FadeIn(boxes[0])),
                  ("exactly when the last slip", m.AnimationGroup(m.FadeIn(iffs[0]), m.FadeIn(boxes[1]))),
                  ("exactly when persons one", m.AnimationGroup(m.FadeIn(iffs[1]), m.FadeIn(boxes[2]))),
                  ("So p sub n is the sum", m.AnimationGroup(m.Write(total), m.Create(tbox))),
                  ("Let's start a whiteboard", self.wb_add(1, source=m.VGroup(chain, total), hold=1.6)))

        # -- line 11: not equally likely (n = 5)
        probs = [draw_prob(t, 5) for t in NINE]
        assert sum(probs) == Fraction(19, 144)
        base_y, scale_h = -3.0, 3.2 / float(max(probs))
        bars, labels = m.VGroup(), m.VGroup()
        for k, (t, pr) in enumerate(zip(NINE, probs)):
            x = -5.6 + 1.4 * k
            h = float(pr) * scale_h
            bar = m.Rectangle(width=0.7, height=h, fill_color=TEAL if t in SWAPS else BLUE, fill_opacity=0.85, stroke_width=0)
            bar.move_to([x, base_y + h / 2 + 0.05, 0])
            bars.add(bar)
            labels.add(two_line(list(t), size=21, n=5).next_to([x, base_y, 0], m.DOWN, buff=0.12))
        seps = m.VGroup(*[m.DashedLine([-4.9 + 1.4 * k, base_y - 0.05, 0], [-4.9 + 1.4 * k, labels.get_bottom()[1] - 0.05, 0],
                                       color=DIM, stroke_width=1.5, dash_length=0.06) for k in range(8)])
        hi, lo = max(range(9), key=lambda k: probs[k]), min(range(9), key=lambda k: probs[k])
        hi_lab = M(r"\tfrac{1}{48}", 30, GOLD).next_to(bars[hi], m.UP, buff=0.1)
        lo_lab = M(r"\tfrac{1}{96}", 30, GOLD).next_to(bars[lo], m.UP, buff=0.1)
        lo_y = bars[lo].get_top()[1]
        ref = m.DashedLine([bars[lo].get_left()[0], lo_y, 0], [bars[hi].get_right()[0] + 0.15, lo_y, 0], color=GOLD, stroke_width=2)
        half_brace = m.DoubleArrow([bars[hi].get_right()[0] + 0.25, lo_y, 0], [bars[hi].get_right()[0] + 0.25, bars[hi].get_top()[1], 0],
                                   buff=0, color=GOLD, stroke_width=2, tip_length=0.12)
        twice = m.VGroup(half_brace, M(r"\times 2", 36, GOLD).next_to(half_brace, m.RIGHT, buff=0.1))
        sum_lab = M(r"\text{total} = \tfrac{19}{144} = p_5", 30, DIM).to_corner(m.UR, buff=0.4).shift(1.5 * m.DOWN)
        recap = m.VGroup(chain, iffs)
        easy = T("easy?", 34, GOLD).move_to([0, 1.75, 0])
        unsure = T("not so sure…", 34, RED).move_to(easy)
        self.line(11,
                  ("list those derangements", m.AnimationGroup(m.FadeOut(recap), m.VGroup(total, tbox).animate.scale(0.75).to_edge(m.UP, buff=0.3))),
                  ("add up their probabilities", m.Indicate(total, color=GOLD, scale_factor=1.05)),
                  ("Easy?", m.FadeIn(easy, shift=0.2 * m.UP)),
                  ("Not so sure", m.ReplacementTransform(easy, unsure)),
                  ("not equally likely", m.AnimationGroup(m.FadeIn(labels), m.FadeIn(seps),
                                                          m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in bars], lag_ratio=0.1),
                                                          m.FadeIn(sum_lab))),
                  ("the most likely one", m.AnimationGroup(m.Indicate(bars[hi], color=GOLD), m.FadeIn(hi_lab))),
                  ("the least likely", m.AnimationGroup(m.Indicate(bars[lo], color=GOLD), m.FadeIn(lo_lab), m.Create(ref), m.FadeIn(twice))))
        self.wait(0.8)
        self.clear_all()
