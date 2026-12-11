from common import *
import data

N_DRAWS = 2000
SEED = 3  # chosen so that one of the first five shown draws fails; the run itself is genuine


def run_sim(n: int = 5) -> tuple[list[list[int]], np.ndarray]:
    """Real draws with redraws; returns the first few assignments and the failure flags."""
    rng = np.random.default_rng(SEED)
    firsts, fails = [], []
    for k in range(N_DRAWS):
        bag = list(range(1, n + 1))
        got = []
        for i in range(1, n):
            while True:
                j = int(rng.integers(len(bag)))
                if bag[j] != i:
                    break
            got.append(bag.pop(j))
        got.append(bag[0])
        fails.append(got[-1] == n)
        if k < 6:
            firsts.append(got)
    return firsts, np.array(fails)


class Ch02Simulate(Chapter):
    chapter = 2

    def construct(self) -> None:
        # round 11: no card, this chapter continues the previous one
        n = 5
        firsts, fails = run_sim(n)
        cum = np.cumsum(fails)

        # -- people, and the first few draws as rows of slips
        ppl = m.VGroup(*[Bean(i, pcolor(i, n), scale=0.6) for i in range(1, n + 1)]).arrange(m.RIGHT, buff=0.32)
        ppl.move_to([-3.6, 3.0, 0])
        rows = m.VGroup()
        for k, got in enumerate(firsts[:5]):
            row = m.VGroup(*[Slip(s, pcolor(s, n), w=0.48, h=0.34, size=18) for s in got])
            for s, p in zip(row, ppl):
                s.move_to([p.get_center()[0], 2.1 - 0.48 * k, 0])
            mark = check_mark(got[-1] != n, 28).next_to(row, m.RIGHT, buff=0.25)
            rows.add(m.VGroup(row, mark))

        # tally grid: 50 x 40 cells, red = failure
        cols, size = 50, 0.118
        cells = m.VGroup()
        for k in range(N_DRAWS):
            r, c = divmod(k, cols)
            sq = m.Square(side_length=size * 0.82, stroke_width=0,
                          fill_color=(RED if fails[k] else "#2C3446"), fill_opacity=1)
            sq.move_to([-6.6 + c * size, 2.2 - r * size, 0])
            cells.add(sq)
        grid_lab = T("each square: one complete draw", 22, DIM).next_to(cells, m.UP, buff=0.12, aligned_edge=m.LEFT)

        # counters
        k_tr = m.ValueTracker(0)
        def counter_text() -> m.VGroup:
            k = int(round(k_tr.get_value()))
            f = int(cum[k - 1]) if k > 0 else 0
            rate = f / k if k else 0.0
            g = m.VGroup(
                M(rf"\text{{draws}} = {k}", 36),
                M(rf"\text{{failures}} = {f}", 36, RED),
                M(rf"\text{{rate}} = {rate:.4f}", 36, GOLD),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18)
            return g.move_to([3.6, 2.4, 0], aligned_edge=m.LEFT).shift(1.6 * m.LEFT)
        counters = m.always_redraw(counter_text)

        # running rate plot
        ax = m.Axes(x_range=[0, N_DRAWS, 500], y_range=[0, 0.3, 0.1], x_length=5.6, y_length=3.0,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False})
        ax.move_to([3.4, -1.2, 0])
        ylabs = m.VGroup(*[M(f"{v:.1f}", 24, DIM).next_to(ax.c2p(0, v), m.LEFT, buff=0.25) for v in (0.1, 0.2, 0.3)])
        xlab = T("draws", 22, DIM).next_to(ax.x_axis.get_right(), m.DOWN, buff=0.15)
        target = 19 / 144
        dash = m.DashedLine(ax.c2p(0, target), ax.c2p(N_DRAWS, target), color=GOLD, stroke_width=2)
        dash_lab = M(r"\tfrac{19}{144} \approx 0.132", 30, GOLD).next_to(ax.c2p(N_DRAWS, target), m.UP, buff=0.12).shift(0.4 * m.LEFT)
        ks = np.arange(1, N_DRAWS + 1)
        rates = cum / ks
        def curve() -> m.VMobject:
            k = max(2, int(round(k_tr.get_value())))
            pts = [ax.c2p(x, y) for x, y in zip(ks[:k:4], np.minimum(rates[:k:4], 0.3))]
            if len(pts) < 2:
                pts = [ax.c2p(0, 0), ax.c2p(1, 0)]
            v = m.VMobject(stroke_color=ORANGE, stroke_width=3)
            v.set_points_as_corners(pts)
            return v
        rate_curve = m.always_redraw(curve)

        self.line(0,
                  ("five people", m.FadeIn(ppl)),
                  ("over and over", m.LaggedStart(*[m.FadeIn(r[0], shift=0.15 * m.DOWN) for r in rows], lag_ratio=0.35)),
                  ("Every time the last person is stuck", m.LaggedStart(*[m.FadeIn(r[1], scale=1.4) for r in rows], lag_ratio=0.2)),
                  ("a red mark goes on the tally", m.AnimationGroup(
                      m.FadeOut(rows), m.FadeOut(ppl), m.FadeIn(grid_lab),
                      m.ShowIncreasingSubsets(cells[:60], rate_func=m.linear),
                      k_tr.animate(rate_func=m.linear).set_value(60))))
        self.add(counters)
        self.play(m.FadeIn(m.VGroup(ax, ylabs, xlab)), run_time=0.6)
        self.add(rate_curve, cells[:60])
        self.line(1,
                  ("After a few thousand draws", m.AnimationGroup(
                      m.ShowIncreasingSubsets(cells[60:], rate_func=m.linear, run_time=7),
                      k_tr.animate(rate_func=m.linear, run_time=7).set_value(N_DRAWS))),
                  ("The exact value", m.AnimationGroup(m.Create(dash), m.FadeIn(dash_lab))),
                  ("Roughly one draw in eight", m.Indicate(dash_lab, color=GOLD)))
        self.remove(counters, rate_curve)
        final_counters = counter_text()
        final_curve = curve()
        self.add(final_counters, final_curve)
        self.clear_all()

        # -- table of exact values
        vals = [("1", "1", "1.0000"), ("2", "0", "0.0000"), ("3", r"\tfrac{1}{4}", "0.2500"),
                ("4", r"\tfrac{5}{36}", "0.1389"), ("5", r"\tfrac{19}{144}", "0.1319"),
                ("6", r"\tfrac{203}{1800}", "0.1128"), ("7", r"\tfrac{4343}{43200}", "0.1005"),
                ("8", r"\tfrac{63853}{705600}", "0.0905"), ("9", r"\tfrac{58129}{705600}", "0.0824"),
                ("10", r"\tfrac{160127}{2116800}", "0.0756")]
        for (nn, fr, dec) in vals:  # numbers must match the paper's Table 1
            assert abs(float(data.exact(int(nn))) - float(dec)) < 5e-5
        def col(items) -> m.VGroup:
            g = m.VGroup()
            for nn, fr, dec in items:
                g.add(m.VGroup(M(rf"p_{{{nn}}}", 38, FG), M(rf"= {fr}", 38, FG), M(rf"\approx {dec}", 34, DIM)))
            for row in g:
                row[1].next_to(row[0], m.RIGHT, buff=0.2)
            g.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.24)
            x_dec = max(r[1].get_right()[0] for r in g) + 0.4
            for row in g:
                row[2].move_to([x_dec, row[1].get_center()[1], 0], aligned_edge=m.LEFT)
            return g
        left, right = col(vals[:5]), col(vals[5:])
        tbl = m.VGroup(left, right).arrange(m.RIGHT, buff=1.4, aligned_edge=m.UP).move_to([0, 0.1, 0])
        ten = right[-1]
        pct = T("with ten people, ≈ 7.6 % of draws fail", 30, GOLD).next_to(tbl, m.DOWN, buff=0.45)
        ten_box = m.SurroundingRectangle(ten, buff=0.14, corner_radius=0.1, color=GOLD, stroke_width=3)
        self.line(2,
                  ("one, zero, a quarter", m.LaggedStart(*[m.FadeIn(r, shift=0.2 * m.RIGHT) for r in left[:3]], lag_ratio=0.3)),
                  ("five thirty-sixths", m.FadeIn(left[3], shift=0.2 * m.RIGHT)),
                  ("nineteen over one hundred forty-four", m.FadeIn(left[4], shift=0.2 * m.RIGHT)),
                  ("the fractions get ugly fast", m.LaggedStart(*[m.FadeIn(r, shift=0.2 * m.RIGHT) for r in right], lag_ratio=0.12, run_time=1.6)),
                  ("With ten people", m.AnimationGroup(m.Create(ten_box), m.FadeIn(pct))))
        self.clear_all()

        # -- from p_n to n p_n, then the simulation and the exact curve (lines 3-8)
        ax_kw = dict(x_length=10.5, y_length=5.0,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False})
        ax_lin = m.Axes(x_range=[0, 10.5, 1], y_range=[0, 1.4, 0.2], **ax_kw).move_to([0.4, -0.35, 0])
        ax2 = m.Axes(x_range=[0, 5, 1], y_range=[0, 1.4, 0.2], **ax_kw).move_to([0.4, -0.35, 0])
        xt_lin = m.VGroup(*[M(str(k), 26, DIM).next_to(ax_lin.c2p(k, 0), m.DOWN, buff=0.15) for k in range(1, 11)])
        xt = m.VGroup(*[M(rf"10^{{{k}}}" if k > 1 else ("10" if k == 1 else "1"), 28, DIM).next_to(ax2.c2p(k, 0), m.DOWN, buff=0.15) for k in range(6)])
        yt = m.VGroup(*[M(f"{v:.1f}", 26, DIM).next_to(ax2.c2p(0, v), m.LEFT, buff=0.25) for v in (0.2, 0.4, 0.6, 0.8, 1.0, 1.2)])
        xl = M("n", 34, DIM).next_to(ax2.c2p(5, 0), m.RIGHT, buff=0.2)
        yl0 = M(r"p_n", 40, FG).next_to(ax2.c2p(0, 1.4), m.RIGHT, buff=0.2)
        yl = M(r"n \, p_n", 40, FG).next_to(ax2.c2p(0, 1.4), m.RIGHT, buff=0.2)
        ex10 = [(k, float(data.exact(k))) for k in range(1, 11)]
        tdots = m.VGroup(*[m.Dot(ax_lin.c2p(k, pk), radius=0.07, color=FG) for k, pk in ex10])
        floor_lab = M(r"p_n \to 0", 34, DIM).next_to(ax_lin.c2p(8.5, 0.12), m.UP, buff=0.3)
        self.line(3,
                  ("much bigger groups", m.AnimationGroup(m.Create(ax_lin), m.FadeIn(xt_lin), m.FadeIn(yt), m.FadeIn(yl0))),
                  ("p sub n heads to zero", m.LaggedStart(*[m.FadeIn(d, scale=0.5) for d in tdots], lag_ratio=0.1)),
                  ("hug the floor", m.FadeIn(floor_lab)))
        one_line = m.DashedLine(ax2.c2p(0, 1), ax2.c2p(5, 1), color=FG, stroke_width=2)
        one_lab = M(r"\text{if } p_n = 1/n", 30, FG).next_to(ax2.c2p(0.75, 1), m.UP, buff=0.15)
        lifted = [ax_lin.c2p(k, k * pk) for k, pk in ex10]
        logged = [ax2.c2p(np.log10(k), k * pk) for k, pk in ex10]
        hop = m.CurvedArrow(ax2.c2p(1, 0) + 0.65 * m.DOWN, ax2.c2p(2, 0) + 0.65 * m.DOWN, angle=0.9, color=GOLD,
                            stroke_width=3, tip_length=0.15)
        hop_lab = M(r"\times 10", 28, GOLD).next_to(hop, m.DOWN, buff=0.08)
        self.line(4,
                  ("plot n times p sub n", m.AnimationGroup(m.FadeOut(floor_lab), m.ReplacementTransform(yl0, yl),
                                                           *[d.animate.move_to(q) for d, q in zip(tdots, lifted)])),
                  ("the dashed line", m.AnimationGroup(m.Create(one_line), m.FadeIn(one_lab))),
                  ("logarithmic", m.AnimationGroup(m.ReplacementTransform(ax_lin, ax2), m.ReplacementTransform(xt_lin, xt),
                                                  m.FadeIn(xl), *[d.animate.move_to(q) for d, q in zip(tdots, logged)])),
                  ("ten times more people", m.AnimationGroup(m.Create(hop), m.FadeIn(hop_lab))))
        dots, bars = m.VGroup(), m.VGroup()
        for nn, runs, fl in data.sim():
            ph = fl / runs
            half = 1.96 * np.sqrt(max(ph * (1 - ph), 1e-12) / runs) * nn
            y = nn * ph
            dots.add(m.Dot(ax2.c2p(np.log10(nn), y), radius=0.05, color=ORANGE))
            cap = 0.06
            lo, hi = ax2.c2p(np.log10(nn), max(0, y - half)), ax2.c2p(np.log10(nn), min(1.4, y + half))
            bars.add(m.VGroup(m.Line(lo, hi, color=ORANGE, stroke_width=2),
                              m.Line(lo + cap * m.LEFT, lo + cap * m.RIGHT, color=ORANGE, stroke_width=2),
                              m.Line(hi + cap * m.LEFT, hi + cap * m.RIGHT, color=ORANGE, stroke_width=2)))
        leg_sim = m.VGroup(m.Dot(radius=0.06, color=ORANGE), T("simulation (millions of draws per n)", 24, ORANGE)).arrange(m.RIGHT, buff=0.15)
        leg_ex = m.VGroup(m.Line(m.ORIGIN, 0.5 * m.RIGHT, color=BLUE, stroke_width=4), T("exact (formula proved later)", 24, BLUE)).arrange(m.RIGHT, buff=0.15)
        leg = m.VGroup(leg_ex, leg_sim).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14)
        leg.move_to(ax2.c2p(3.05, 0.3))
        self.line(5,
                  ("Each orange dot is a simulation", m.AnimationGroup(m.FadeOut(m.VGroup(hop, hop_lab)), m.FadeIn(leg_sim),
                                                                     m.LaggedStart(*[m.FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.04, run_time=2.5))),
                  ("up to a hundred thousand people", m.Indicate(dots[-1], color=GOLD, scale_factor=2.0)))
        last_dot = dots[-1]
        callout = m.VGroup(T("n = 100,000:", 26, ORANGE), T("39 failures in 4,000,000 draws", 24, ORANGE)).arrange(m.DOWN, aligned_edge=m.RIGHT, buff=0.1)
        callout.move_to(ax2.c2p(3.75, 0.62))
        call_arrow = m.Arrow(callout.get_top() + 0.05 * m.UP, last_dot.get_center() + 0.35 * m.DOWN + 0.1 * m.LEFT, buff=0.05,
                             color=ORANGE, stroke_width=2, tip_length=0.15)
        self.line(6,
                  ("error bar", m.LaggedStart(*[m.GrowFromCenter(b) for b in bars], lag_ratio=0.03, run_time=2.0)),
                  ("The bars widen on the right", m.Indicate(bars[-6:], color=GOLD, scale_factor=1.05)),
                  ("only thirty-nine draws", m.AnimationGroup(m.FadeIn(callout), m.GrowArrow(call_arrow))))
        ns = sorted(set(list(range(2, 61)) + [int(round(10 ** e)) for e in np.linspace(np.log10(61), 5, 60)]))
        exact_curve = m.VMobject(stroke_color=BLUE, stroke_width=4)
        exact_curve.set_points_as_corners([ax2.c2p(np.log10(k), k * data.numeric(k)) for k in ns])
        tease = T("coming up", 22, GOLD).next_to(leg_ex, m.RIGHT, buff=0.25)
        self.line(7,
                  ("the blue curve", m.AnimationGroup(m.FadeOut(m.VGroup(callout, call_arrow)), m.Create(exact_curve, run_time=2.5), m.FadeIn(leg_ex))),
                  ("Consider it a teaser", m.FadeIn(tease, shift=0.1 * m.LEFT)))
        self.line(8,
                  ("creeps up toward one", m.Indicate(one_line, color=GOLD)),
                  ("stay just below", m.Indicate(exact_curve, color=BLUE, scale_factor=1.02)),
                  ("roughly one over n, but a little less", m.Circumscribe(one_lab, color=GOLD)))
        self.clear_all()

        # -- why brute force fails (lines 9-10)
        q2 = M(r"\text{The exact formula?}", 50, GOLD).to_edge(m.UP, buff=0.6)  # round 10: no "Why ~ 1/n?" (never proved)
        terms = [M(r"(n-1)", 38), M(r"\times", 38, DIM), M(r"(n-1 \text{ or } n-2)", 38), M(r"\times", 38, DIM),
                 M(r"(\text{one fewer})", 38), M(r"\times \cdots \times", 38, DIM), M(r"1", 38)]
        prod = m.VGroup(*terms).arrange(m.RIGHT, buff=0.2).move_to([0, 1.2, 0])
        who = m.VGroup(T("person 1", 22, pcolor(1, 9)).next_to(terms[0], m.UP, buff=0.15),
                       T("person 2", 22, pcolor(2, 9)).next_to(terms[2], m.UP, buff=0.15),
                       T("person 3", 22, pcolor(3, 9)).next_to(terms[4], m.UP, buff=0.15))
        head = T("possible draws", 28, DIM)
        rows = m.VGroup(*[m.VGroup(M(rf"n = {k}:", 38), (T(v, 31) if isinstance(v, str) and "," in v else M(v, 38))).arrange(m.RIGHT, buff=0.35)
                          for k, v in ((5, "53"), (10, "1,468,457"), (20, r"9.4 \times 10^{17}"), (30, r"1.0 \times 10^{32}"))])
        rows.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.25)
        table = m.VGroup(head, rows).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3).move_to([0, -1.7, 0])
        grows = M(r"\text{grows like } n!", 36, GOLD).next_to(prod, m.DOWN, buff=0.35)
        self.line(9,
                  ("what is the exact formula", m.FadeIn(q2, shift=0.2 * m.DOWN)),
                  ("Person one has n minus one", m.AnimationGroup(m.FadeIn(who[0]), m.FadeIn(terms[0]))),
                  ("person two about as many", m.AnimationGroup(m.FadeIn(who[1]), m.FadeIn(terms[1]), m.FadeIn(terms[2]))),
                  ("one fewer", m.AnimationGroup(m.FadeIn(who[2]), m.FadeIn(terms[3]), m.FadeIn(terms[4]), m.FadeIn(terms[5]), m.FadeIn(terms[6]))),
                  ("grows like n factorial", m.AnimationGroup(m.FadeIn(grows), m.FadeIn(head), m.FadeIn(rows[0]))),
                  ("one and a half million", m.FadeIn(rows[1], shift=0.2 * m.UP)),
                  ("a billion billion", m.LaggedStart(m.FadeIn(rows[2], shift=0.2 * m.UP), m.FadeIn(rows[3], shift=0.2 * m.UP), lag_ratio=0.5)))
        self.line(10,
                  ("Brute force runs out of steam", m.VGroup(prod, who, grows, table).animate.set_opacity(0.3)),
                  ("understand the structure", m.Circumscribe(q2, color=GOLD)))
        self.wait(0.5)
        self.clear_all()
