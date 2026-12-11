from common import *


class Ch11Recap(Chapter):
    chapter = 11

    def construct(self) -> None:
        # round 11: no card, this chapter continues the previous one
        # thumbnails of the path
        party = m.VGroup(Hat(0.32), Slip("n", GOLD, w=0.5, h=0.32, size=18)).arrange(m.UP, buff=0.05)
        ps = [np.array([np.cos(a), np.sin(a), 0]) * 0.5 for a in (np.pi / 2, np.pi / 2 - 2 * np.pi / 3, np.pi / 2 - 4 * np.pi / 3)]
        der = m.VGroup(*[m.Dot(p, radius=0.11, color=pcolor(i + 1, 4)) for i, p in enumerate(ps)], cycle_arrows(ps, 0.5, np.zeros(3), clockwise=True, stroke=3))
        perm = M(r"\operatorname{perm} A", 40)
        cells = []
        for c in range(4):
            for r in range(c, 4):
                cells.append(m.Square(side_length=0.3, stroke_color=FAINT, stroke_width=1.5, fill_color=(RED if r == c else BONUS), fill_opacity=0.5).move_to([c * 0.3, -r * 0.3, 0]))
        stair = m.VGroup(*cells, rook(0.26).move_to([0.9, -0.9, 0]), rook(0.26).move_to([0.0, -0.6, 0]))
        thumbs = m.VGroup(party, der, perm, stair).arrange(m.RIGHT, buff=1.4).move_to([0, 1.6, 0])
        labels = ["the party", "derangements", "a permanent", "rooks on a staircase"]
        labs = m.VGroup(*[T(s, 20, DIM).next_to(t, m.DOWN, buff=0.3) for s, t in zip(labels, thumbs)])
        for l in labs:
            l.set_y(labs[0].get_y() - 0.0)
        labs.set_y(0.35)
        arrows = m.VGroup(*[m.Arrow(thumbs[i].get_right(), thumbs[i + 1].get_left(), buff=0.12, stroke_width=3, color=DIM, tip_length=0.15) for i in range(3)])
        self.line(0,
                  ("A party game", m.AnimationGroup(m.FadeIn(thumbs[0]), m.FadeIn(labs[0]))),
                  ("a sum over derangements", m.AnimationGroup(m.GrowArrow(arrows[0]), m.FadeIn(thumbs[1]), m.FadeIn(labs[1]))),
                  ("became a permanent", m.AnimationGroup(m.GrowArrow(arrows[1]), m.FadeIn(thumbs[2]), m.FadeIn(labs[2]))),
                  ("became rooks on a staircase", m.AnimationGroup(m.GrowArrow(arrows[2]), m.FadeIn(thumbs[3]), m.FadeIn(labs[3]))))
        key = M(r"\text{column total of column } c \text{, receiving rook number } t = -\frac{t}{n-c}", 38, FG).move_to([0, -0.9, 0])
        # round 11: the formula comes down from the whiteboard (result 6); the integral is only an aside now
        thm_sum = wb_formula(6, 44).move_to([0, -2.4, 0])
        self.line(1,
                  ("one small fact", m.FadeIn(key, shift=0.2 * m.UP)),
                  ("collapse into a formula", self.wb_peek(6, [6], take={6: thm_sum}, hold=0.5)))
        self.clear_all()

        ppl = arrange_people(5, width=8.4, y=0.6, scale=0.9, names=NAMES)
        hat = Hat(0.7).move_to([0, -1.9, 0])
        eli_slip = Slip("Eli", GOLD, w=1.0, h=0.44, size=22).next_to(ppl[4], m.RIGHT, buff=0.15)
        frown = ppl[4].sad_mouth()
        msg = M(r"\text{that had probability } p_5 = \tfrac{19}{144} \;<\; \tfrac15", 44, GOLD).to_edge(m.UP, buff=0.6)
        back = [FoldedSlip().scale(0.8).move_to(p.get_right() + np.array([0.3, 0.1, 0])) for p in ppl[:4]]
        self.play(m.FadeIn(m.VGroup(*ppl, hat, *back, eli_slip)), m.Transform(ppl[4].mouth, frown), run_time=0.8)
        self.line(2,
                  ("pulls out their own name", m.Indicate(eli_slip, color=RED)),
                  ("just under one over n", m.Write(msg)),
                  ("put the slips back in the hat", m.LaggedStart(*[s.animate.move_to(hat.opening).scale(0.4).set_opacity(0) for s in back + [eli_slip]], lag_ratio=0.15)))
        self.wait(1.2)
        self.clear_all()

        credits = m.VGroup(
            T("The Last Name in the Hat", 52, FG),
            T("Based on: R. Godino, T. Scoquart, T. Vercueil,", 26, DIM),
            T("“The probability that the last Secret Santa drawer is left with their own name” (2026)", 26, DIM),
            T("3yellow1green   ·   animation: ManimGX   ·   voice: Gemini TTS", 24, DIM),
        ).arrange(m.DOWN, buff=0.3)
        credits[1].shift(0.3 * m.DOWN)
        credits[2].shift(0.3 * m.DOWN)
        credits[3].shift(0.6 * m.DOWN)
        self.play(m.FadeIn(credits[0], shift=0.2 * m.UP), run_time=1.0)
        self.play(m.FadeIn(credits[1:]), run_time=1.0)
        self.wait(4.0)
        self.play(m.FadeOut(credits), run_time=1.0)
