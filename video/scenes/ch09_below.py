from common import *
import data
from ch08_integral import curve, area


class Ch09Below(Chapter):
    chapter = 9

    def construct(self) -> None:
        self.chapter_card("Chapter 9", "Just below one over n")
        q = M(r"p_n \;\; ? \;\; \frac1n", 90, GOLD)
        self.line(0, ("why one over n", m.Write(q)), ("why just below", m.Indicate(q, color=GOLD)))
        self.play(q.animate.scale(0.5).to_corner(m.UL, buff=0.4), run_time=0.6)

        # -- ordinary hat: slip n is last with probability 1/n
        n = 6
        slips = m.VGroup(*[Slip(k, pcolor(k, n)) for k in range(1, n + 1)]).arrange(m.RIGHT, buff=0.35).move_to([0, 1.3, 0])
        order = [3, 6, 1, 5, 2, 4]
        shuffled = m.VGroup(*[slips[k - 1].copy() for k in order]).arrange(m.RIGHT, buff=0.35).move_to([0, 1.3, 0])
        lastbox = m.SurroundingRectangle(shuffled[-1], color=FG, buff=0.12)
        lastlab = T("last", 24, FG).next_to(lastbox, m.UP, buff=0.1)
        fail_eq = M(r"\text{fail} \iff \text{slip } n \text{ is never drawn by persons } 1, \dots, n-1", 38).move_to([0.9, 2.9, 0])
        ordinary = M(r"\text{ordinary hat:}\quad \mathbb{P}(\text{slip } n \text{ is last}) = \frac1n", 44).move_to([0, -0.4, 0])
        self.line(1,
                  ("The draw fails exactly when", m.FadeIn(fail_eq)),
                  ("In an ordinary hat", m.FadeIn(slips)),
                  ("every slip is equally likely to be the last one", m.AnimationGroup(m.Transform(slips, shuffled, path_arc=0.8), m.Create(lastbox), m.FadeIn(lastlab))),
                  ("probability exactly one over n", m.Write(ordinary)))
        self.play(m.FadeOut(m.VGroup(slips, lastbox, lastlab, ordinary)), run_time=0.5)

        redraw = m.VGroup(
            M(r"\text{turn with } k \text{ slips in the hat:}\quad \mathbb{P}(\text{draw slip } n) = \frac{1}{k - \varepsilon} \;\ge\; \frac1k", 40),
            M(r"\mathbb{P}(\text{avoid slip } n) \;\le\; 1 - \frac1k", 44, GOLD),
            T("ε = 1 if the drawer's own slip is still in the hat (it is excluded), else 0", 24, DIM),
        ).arrange(m.DOWN, buff=0.35).move_to([0, 0.8, 0])
        self.line(2,
                  ("With the redraw rule", m.FadeIn(redraw[0])),
                  ("avoided with probability at most", m.FadeIn(redraw[1])),
                  ("the drawer's own slip may be excluded", m.FadeIn(redraw[2])))
        p1 = M(r"\text{person } 1:\quad \frac{n-2}{n-1} \quad\text{instead of}\quad \frac{n-1}{n}", 44).move_to([0, -1.4, 0])
        self.line(3, ("Person one, for instance", m.Write(p1)))
        self.play(m.FadeOut(m.VGroup(redraw, p1)), run_time=0.5)

        chain = m.MathTex(r"p_n \;\le\;", r"\frac{n-2}{n-1}", r"\cdot", r"\frac{n-2}{n-1}", r"\cdot", r"\frac{n-3}{n-2}", r"\cdot", r"\frac{n-4}{n-3}",
                          r"\cdots", r"\frac{1}{2}", font_size=54, color=FG).move_to([0, 1.0, 0])
        tele = m.VGroup(*chain[3:])
        brace = m.Brace(tele, m.DOWN, color=TEAL)
        blab = M(r"= \frac{1}{n-1}\quad\text{(telescopes)}", 40, TEAL).next_to(brace, m.DOWN, buff=0.15)
        res = M(r"p_n \;\le\; \frac{n-2}{(n-1)^2} \;<\; \frac{1}{n}", 64, GOLD).move_to([0, -2.3, 0])
        why = M(r"\text{since } n(n-2) = (n-1)^2 - 1", 32, DIM).next_to(res, m.DOWN, buff=0.3)
        self.line(4,
                  ("Chain these together", m.Write(chain, run_time=2.5)),
                  ("the product telescopes", m.AnimationGroup(m.GrowFromCenter(brace), m.FadeIn(blab))),
                  ("p sub n is at most n minus two over n minus one squared", m.Write(res)),
                  ("strictly less than one over n", m.FadeIn(why)))
        self.clear_all()

        # -- the redraw rule hunts down slip n: person 1's choice, n = 6
        q2 = M(r"p_n \;\lesssim\; \frac1n", 46, GOLD).to_corner(m.UL, buff=0.4)
        self.add(q2)
        base_y, scale_h = -2.3, 18.0
        def bars(probs: list[float], x0: float) -> m.VGroup:
            g = m.VGroup()
            for k, pr in enumerate(probs, start=1):
                h = max(pr * scale_h, 0.02)
                r = m.Rectangle(width=0.5, height=h, fill_color=pcolor(k, n), fill_opacity=0.85, stroke_width=0)
                r.move_to([x0 + (k - 1) * 0.62, base_y + h / 2, 0])
                g.add(r)
            return g
        ordb = bars([1 / 6] * 6, -6.0)
        redb = bars([0] + [1 / 5] * 5, 1.4)
        lab_o = T("ordinary hat", 28, FG).move_to([ordb.get_center()[0], 2.1, 0])
        lab_r = T("redraw rule (person 1)", 28, FG).move_to([redb.get_center()[0], 2.1, 0])
        xl_o = m.VGroup(*[T(str(k), 22, DIM).next_to([ordb[k - 1].get_center()[0], base_y, 0], m.DOWN, buff=0.15) for k in range(1, 7)])
        xl_r = m.VGroup(*[T(str(k), 22, DIM).next_to([redb[k - 1].get_center()[0], base_y, 0], m.DOWN, buff=0.15) for k in range(1, 7)])
        v_o = M(r"\tfrac16", 32, GOLD).next_to(ordb[-1], m.UP, buff=0.12)
        v_r = M(r"\tfrac15", 32, GOLD).next_to(redb[-1], m.UP, buff=0.12)
        own0 = T("own slip: 0", 22, RED).next_to(xl_r[0], m.DOWN, buff=0.15)
        self.line(5,
                  ("the redraw rule hunts down slip n", m.AnimationGroup(m.FadeIn(ordb), m.FadeIn(xl_o), m.FadeIn(lab_o), m.FadeIn(v_o))),
                  ("Everybody is forbidden their own slip", m.AnimationGroup(m.FadeIn(lab_r), m.FadeIn(xl_r), m.TransformFromCopy(ordb, redb), m.FadeIn(own0))),
                  ("including the last person's", m.AnimationGroup(m.FadeIn(v_r), m.Indicate(redb[-1], color=GOLD))))
        self.clear_all()

        # -- how far below: e^{-S x}
        approx = M(r"1 - a x \;\approx\; e^{-a x} \quad (x \text{ near } 0)", 44).to_edge(m.UP, buff=0.5)
        self.line(6, ("How far below one over n", m.FadeIn(q2)), ("behaves like e to the minus a x", m.Write(approx)))
        N20 = 20
        H = sum(1 / j for j in range(1, N20))
        S = N20 - 1 + H
        ax = m.Axes(x_range=[0, 0.3, 0.1], y_range=[0, 1, 0.5], x_length=6.5, y_length=3.6,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False}).move_to([-3.2, -1.3, 0])
        f20 = lambda x: data.f(N20, np.asarray(x, dtype=float))
        g = curve(ax, f20, 0, 0.3, ORANGE, samples=300)
        e = curve(ax, lambda x: np.exp(-S * np.asarray(x)), 0, 0.3, BLUE, samples=300, width=3)
        e.set_stroke(opacity=0.9)
        leg = m.VGroup(M(r"f_{20}(x)", 32, ORANGE), M(r"e^{-Sx}", 32, BLUE)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).next_to(ax, m.UP, buff=0.0).shift(2.0 * m.RIGHT + 0.9 * m.DOWN)
        sdef = M(r"S = \sum_{j=1}^{n-1} \frac{j+1}{j} = n - 1 + H_{n-1}", 40).move_to([3.7, 0.6, 0])
        sarea = M(r"\int_0^\infty e^{-Sx}\,dx = \frac1S", 40, BLUE).move_to([3.7, -0.9, 0])
        self.line(7,
                  ("the product is about e to the minus S x", m.AnimationGroup(m.Create(ax), m.Create(g), m.Create(e), m.FadeIn(leg))),
                  ("the sum of all the slopes", m.Write(sdef)),
                  ("The area under e to the minus S x", m.Write(sarea)))
        thm = M(r"p_n = \frac{1}{n - 1 + H_{n-1}} + O\Bigl(\frac{1}{n^2}\Bigr)", 42, GOLD).move_to([3.95, -2.6, 0])
        tbox = m.SurroundingRectangle(thm, color=GOLD, buff=0.2, corner_radius=0.1)
        tlab = T("theorem", 24, GOLD).next_to(tbox, m.UP, buff=0.08, aligned_edge=m.LEFT)
        self.line(8, ("That's a theorem", m.AnimationGroup(m.Write(thm), m.Create(tbox), m.FadeIn(tlab))))
        self.clear_all()

        fit = M(r"p_n \;\approx\; \frac{1}{n + \ln n + \gamma}", 80, GOLD).move_to([0, 0.9, 0])
        tag = T("empirical fit (OEIS A102262), explained by a heuristic and computation", 26, DIM).next_to(fit, m.DOWN, buff=0.45)
        gam = m.VGroup(M(r"\gamma = 0.5772\ldots", 44), T("Euler’s constant", 30, FG)).arrange(m.RIGHT, buff=0.4).next_to(tag, m.DOWN, buff=0.85)
        gamma_sym = fit[0][-1] if len(fit[0]) else fit
        hat = m.Polygon([-0.16, 0, 0], [0.16, 0, 0], [0, 0.42, 0], fill_color=PINK, fill_opacity=1, stroke_width=0)
        pom = m.Dot(radius=0.06, color=GOLD).move_to([0, 0.44, 0])
        party = m.VGroup(hat, pom)
        ex = M(r"n = 100:\quad p_{100} \approx 0.0095018", 34, DIM).to_edge(m.DOWN, buff=0.5)
        self.line(9,
                  ("A finer heuristic", m.FadeIn(tag)),
                  ("the empirical fit", m.Write(fit)),
                  ("Euler's constant", m.AnimationGroup(m.FadeIn(gam), m.FadeIn(ex))),
                  ("at a Secret Santa party", m.FadeIn(party.move_to(gam[0].get_corner(m.UL) + np.array([0.12, 0.28, 0])), shift=0.3 * m.DOWN)))
        self.wait(0.8)
        self.clear_all()
