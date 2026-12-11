from common import *


class Ch00ColdOpen(Chapter):
    chapter = 0

    def construct(self) -> None:
        self.channel_intro()
        # -- the table and the five friends
        table = m.RoundedRectangle(width=11, height=0.35, corner_radius=0.15, fill_color="#3B2F2A",
                                   fill_opacity=1, stroke_width=0).move_to([0, -0.95, 0])
        ppl = arrange_people(5, width=9.6, y=0.75, scale=0.95, names=NAMES)
        hat = Hat(0.75).move_to([0, -2.3, 0])
        date = T("December", 30, DIM).to_corner(m.UL)
        self.play(m.FadeIn(date), run_time=0.8)
        self.line(0,
                  ("Five friends", m.FadeIn(table, shift=0.2 * m.UP)),
                  ("Ana", m.FadeIn(ppl[0], shift=0.3 * m.UP)),
                  ("Ben", m.FadeIn(ppl[1], shift=0.3 * m.UP)),
                  ("Chloé", m.FadeIn(ppl[2], shift=0.3 * m.UP)),
                  ("Dev", m.FadeIn(ppl[3], shift=0.3 * m.UP)),
                  ("Eli", m.FadeIn(ppl[4], shift=0.3 * m.UP)))

        # -- slips: written, folded, dropped in the hat
        named = [Slip(NAMES[i], pcolor(i + 1, 5), w=0.95, h=0.42, size=22).next_to(ppl[i], m.UP, buff=0.2)
                 for i in range(5)]
        folded = [FoldedSlip().move_to(s) for s in named]
        drop = [f.copy().move_to(hat.opening).scale(0.6) for f in folded]
        self.line(1,
                  ("writes their name", m.LaggedStart(*[m.FadeIn(s, shift=0.2 * m.DOWN) for s in named], lag_ratio=0.15)),
                  ("folds it", m.LaggedStart(*[m.ReplacementTransform(a, b) for a, b in zip(named, folded)], lag_ratio=0.1)),
                  ("drops it into a hat", m.AnimationGroup(
                      m.FadeIn(hat, shift=0.3 * m.UP),
                      m.LaggedStart(*[m.Transform(a, b, path_arc=-0.6) for a, b in zip(folded, drop)], lag_ratio=0.12),
                  )))
        self.play(*[m.FadeOut(f, run_time=0.3) for f in folded])

        # -- the rules
        r1 = T("Take turns drawing a slip: you buy a gift for that person.", 30)
        r2 = T("Your own name? Put it back and draw again.", 30, GOLD)
        rules = m.VGroup(r1, r2).arrange(m.DOWN, buff=0.22).to_edge(m.UP, buff=0.35)
        self.play(m.FadeOut(date), run_time=0.3)
        self.line(2, ("You take turns", m.FadeIn(r1, shift=0.2 * m.DOWN)))
        self.line(3, ("put it back", m.FadeIn(r2, shift=0.2 * m.DOWN)))

        # -- the draw
        def fly(i: int) -> tuple[FoldedSlip, m.Animation]:
            s = FoldedSlip().scale(0.8).move_to(hat.opening)
            target = ppl[i].body.get_right() + np.array([0.3, 0.1, 0])
            return s, m.Succession(m.FadeIn(s, run_time=0.2), s.animate(run_time=0.7).move_to(target))

        a_s, a_fly = fly(0)
        b_s, b_fly = fly(1)
        b_open = Slip("Ben", pcolor(2, 5), w=0.95, h=0.42, size=22).move_to(b_s.get_center() + 0.0 * m.UP)
        b_open.move_to(ppl[1].body.get_right() + np.array([0.3, 0.1, 0]) + 0.75 * m.UP)
        b2_s, b2_fly = fly(1)
        c_s, c_fly = fly(2)
        d_s, d_fly = fly(3)
        frown = ppl[1].sad_mouth()
        smile = ppl[1].mouth.copy()
        b_back = b_open.copy().scale(0.5).move_to(hat.opening).set_opacity(0)
        self.line(4,
                  ("Ana draws", a_fly),
                  ("Ben draws", b_fly),
                  ("frowns", m.AnimationGroup(m.ReplacementTransform(b_s, b_open), m.Transform(ppl[1].mouth, frown))),
                  ("puts the slip back", m.Transform(b_open, b_back, path_arc=0.8)),
                  ("draws again", m.AnimationGroup(b2_fly, m.Transform(ppl[1].mouth, smile))),
                  ("Chloé draws", c_fly),
                  ("Dev draws", d_fly))
        self.remove(b_open)

        e_s, e_fly = fly(4)
        e_open = Slip("Eli", GOLD, w=1.6, h=0.7, size=38).move_to([3.0, -1.6, 0])
        eli_frown = ppl[4].sad_mouth()
        e_red = e_open.paper.copy().set_fill(opacity=0).set_stroke(RED, width=5)
        self.line(5,
                  ("Eli reaches", e_fly),
                  ("exactly one slip left", m.Indicate(e_s, color=GOLD)),
                  ("It says", m.ReplacementTransform(e_s, e_open)),
                  ("Eli.", m.AnimationGroup(m.Flash(e_open, color=RED, line_length=0.4, num_lines=12),
                                            m.Create(e_red),
                                            m.Transform(ppl[4].mouth, eli_frown))))

        held = [a_s, b2_s, c_s, d_s]
        frowns = [m.Transform(ppl[i].mouth, ppl[i].sad_mouth()) for i in range(4)]
        back = [s.animate.move_to(hat.opening).scale(0.5).set_opacity(0) for s in held]
        self.line(6,
                  ("Groans", m.AnimationGroup(*frowns)),
                  ("throws their slips back", m.AnimationGroup(
                      *back, e_open.animate.move_to(hat.opening).scale(0.3).set_opacity(0),
                      e_red.animate.move_to(hat.opening).scale(0.3).set_stroke(opacity=0))),
                  ("starts over", m.Wiggle(hat)))
        self.clear_all()

        # -- one time in eight
        draws = m.VGroup(*[Hat(0.32) for _ in range(8)]).arrange(m.RIGHT, buff=0.55).move_to([0, 0.3, 0])
        marks = m.VGroup(*[
            (T("✗", 44, RED) if k == 5 else T("✓", 40, GREEN)).next_to(draws[k], m.DOWN, buff=0.25)
            for k in range(8)])
        caption = M(r"n = 5:\quad \text{about 1 draw in 8 fails}", 46).to_edge(m.UP, buff=1.0)
        self.line(7,
                  ("organized one of these draws", m.LaggedStart(*[m.FadeIn(d, shift=0.2 * m.UP) for d in draws], lag_ratio=0.08)),
                  ("happens more often", m.LaggedStart(*[m.FadeIn(x, scale=1.5) for x in marks], lag_ratio=0.12)),
                  ("about one time in eight", m.AnimationGroup(m.Write(caption), m.Indicate(marks[5], color=RED, scale_factor=1.6))))
        self.clear_all()

        # -- the question
        q = T("With n people, what is the probability\nthat the last person draws their own name?", 40)
        q.to_edge(m.UP, buff=1.2)
        pn = M(r"p_n = \; ?", 96, GOLD).next_to(q, m.DOWN, buff=0.9)
        self.line(8, ("with n people", m.FadeIn(q, shift=0.2 * m.UP)), ("left holding", m.Write(pn)))

        # -- napkin
        napkin = m.Square(side_length=3.6, fill_color=PAPER, fill_opacity=1, stroke_width=0).rotate(0.06)
        napkin.move_to([-3.6, -1.3, 0])
        scrib = m.VGroup(*[M(s, 44, INK) for s in (r"p_3 = \tfrac14", r"p_4 = \tfrac{5}{36}", r"p_5 = \tfrac{19}{144}", r"p_6 = \;?")])
        scrib.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to(napkin).rotate(0.06)
        tbl = m.VGroup(*[M(rf"p_{{{n}}} = {v}", 42, "#9AA0B0") for n, v in
                         ((6, r"\tfrac{203}{1800}"), (7, r"\tfrac{4343}{43200}"), (8, r"\tfrac{63853}{705600}"))])
        tbl.arrange(m.DOWN, buff=0.3).move_to([3.4, -1.4, 0])
        self.play(pn.animate.scale(0.6).next_to(q, m.DOWN, buff=0.35), run_time=0.6)
        self.line(9,
                  ("back of a napkin", m.AnimationGroup(m.FadeIn(napkin), m.Write(scrib))),
                  ("recursions and with brute force", m.LaggedStart(*[m.FadeIn(t, shift=0.2 * m.LEFT) for t in tbl], lag_ratio=0.3)))
        self.play(m.FadeOut(m.VGroup(napkin, scrib, tbl)), run_time=0.6)

        # -- teaser: three icons for the journey
        # derangement arrows
        pts = [np.array([np.cos(a), np.sin(a), 0]) * 0.75 for a in (np.pi / 2, np.pi / 2 - 2 * np.pi / 3, np.pi / 2 - 4 * np.pi / 3)]
        dots = m.VGroup(*[m.Dot(p, radius=0.17, color=pcolor(i + 1, 4)) for i, p in enumerate(pts)])
        arrows = cycle_arrows(pts, 0.75, np.zeros(3), clockwise=True, stroke=3)
        icon1 = m.VGroup(dots, arrows)
        ent = lambda r, c: ("0", RED) if r == c else (("1", FG) if r < c else ((r"\tfrac43" if c == 1 else r"\tfrac32"), BONUS))
        icon2 = m.VGroup(M(r"\operatorname{perm}", 34), Board(3, cell=0.42, entries=ent, entry_size=24)).arrange(m.RIGHT, buff=0.15)
        cells = []
        for c in range(4):
            for r in range(c, 4):
                sq = m.Square(side_length=0.42, stroke_color=FAINT, stroke_width=2,
                              fill_color=(RED if r == c else BONUS), fill_opacity=0.45)
                sq.move_to([c * 0.42, -r * 0.42, 0])
                cells.append(sq)
        stair = m.VGroup(*cells)
        rk = m.VGroup(rook(0.36).move_to(cells[-1]), rook(0.36).move_to(cells[2]))
        icon3 = m.VGroup(stair, rk)
        icons = m.VGroup(icon1, icon2, icon3).arrange(m.RIGHT, buff=1.4).move_to([0, -1.5, 0])
        labels = m.VGroup(*[T(s, 24, DIM).next_to(ic, m.DOWN, buff=0.25) for s, ic in
                            zip(("derangements", "permanents", "rooks on a staircase"), icons)])
        self.line(10,
                  ("through derangements", m.AnimationGroup(m.FadeIn(icon1), m.FadeIn(labels[0]))),
                  ("strange cousin of the determinant", m.AnimationGroup(m.FadeIn(icon2), m.FadeIn(labels[1]))),
                  ("chessboard shaped like a staircase", m.AnimationGroup(m.FadeIn(icon3), m.FadeIn(labels[2]))))
        ans = M(r"p_n \;\text{is just below}\; \frac{1}{n}", 64, GOLD).next_to(q, m.DOWN, buff=0.8)
        self.line(11,
                  ("just a hair below one over n", m.AnimationGroup(
                      m.FadeOut(m.VGroup(icons, labels), shift=0.3 * m.DOWN), m.ReplacementTransform(pn, ans))),
                  ("Let's find it", m.Indicate(ans, color=GOLD)))
        self.clear_all()

        title = T("The Last Name in the Hat", 72, FG)
        sub = T("a Secret Santa probability", 32, DIM).next_to(title, m.DOWN, buff=0.35)
        hat2 = Hat(0.55).next_to(title, m.UP, buff=0.5)
        gold = Slip("n", GOLD, w=0.7, h=0.4).move_to(hat2.opening + 0.25 * m.UP)
        self.play(m.Write(title), m.FadeIn(sub, shift=0.2 * m.UP), m.FadeIn(hat2), run_time=1.6)
        self.play(m.FadeIn(gold, shift=0.4 * m.UP), run_time=0.8)
        self.wait(1.6)
        self.clear_all(0.8)

    def channel_intro(self) -> None:
        """Channel ident: the big banana and the channel name, written out."""
        logo = m.ImageMobject(str(ASSETS / "logo_banana.png"))
        logo.scale_to_fit_height(4.6).move_to([0, 0.75, 0])
        name = m.Text("3yellow1green", font_size=78,
                      t2c={"3": GOLD, "yellow": GOLD, "1": "#7BD32A", "green": "#7BD32A"})
        name.next_to(logo, m.DOWN, buff=0.35)
        self.play(m.FadeIn(logo, scale=0.6, shift=0.3 * m.UP), run_time=1.2, rate_func=m.ease_out_back)
        self.play(m.Write(name), m.Wiggle(logo, scale_value=1.04, rotation_angle=0.03 * m.TAU), run_time=1.8)
        self.wait(1.2)
        self.play(_FadeOut_all(logo, name), run_time=0.8)
        self.wait(0.3)


def _FadeOut_all(*mobs: m.Mobject) -> m.AnimationGroup:
    return m.AnimationGroup(*[m.FadeOut(x) for x in mobs])

