from common import *


def turn_row(n: int, person: int, contents: list[int], drawn: int, x0: float, y: float,
             scale: float = 0.72) -> tuple[m.VGroup, m.Mobject, m.MathTex, int]:
    """A turn: the drawer, the hat (own slip crossed if present), the drawn slip ringed, the factor."""
    who = Bean(person, pcolor(person, n), scale=0.62)
    box = hat_box([Slip(k, pcolor(k, n)) for k in contents], label="")
    box.scale(scale)
    who.move_to([x0, y, 0])
    box.next_to(who, m.RIGHT, buff=0.3)
    extras = m.VGroup()
    choices = len(contents)
    if person in contents:
        k = contents.index(person)
        extras.add(m.Cross(box.row[k], stroke_color=RED, stroke_width=4).scale(0.85))
        choices -= 1
    ring = m.SurroundingRectangle(box.row[contents.index(drawn)], color=GOLD, buff=0.05, stroke_width=4, corner_radius=0.05)
    factor = M(rf"\tfrac{{1}}{{{choices}}}", 44, GOLD).next_to(box, m.RIGHT, buff=0.35)
    return m.VGroup(who, box), m.VGroup(extras, ring), factor, choices


class Ch04Price(Chapter):
    chapter = 4

    def construct(self) -> None:
        self.chapter_card("Chapter 3", "The price of one failing draw")
        n = 4

        # -- reminder: one path = product of its turns ("factors")
        nodes0 = [draw_node(1, 2, n, scale=0.5), draw_node(2, 3, n, scale=0.5), draw_node(3, 1, n, scale=0.5), draw_node(4, 4, n, scale=0.5)]
        hat0 = hat_box([Slip(k, pcolor(k, n), w=0.42, h=0.3, size=16) for k in (1, 2, 3, 4)], label="").scale(0.8)
        chain = m.VGroup(hat0, *nodes0).arrange(m.RIGHT, buff=0.8).move_to([0, 1.4, 0])
        bad0 = check_mark(False, 40).next_to(chain, m.RIGHT, buff=0.25)
        links = m.VGroup(*[m.Line(a.get_right() + 0.08 * m.RIGHT, b.get_left() + 0.08 * m.LEFT, color=RED, stroke_width=5)
                           for a, b in zip(chain[:-1], chain[1:])])
        qs = m.VGroup(*[M("?", 34, GOLD).next_to(l, m.UP, buff=0.12) for l in links[:3]])
        one0 = M("1", 30, DIM).next_to(links[3], m.UP, buff=0.12)
        prod0 = m.VGroup(M(r"\mathbb{P}(\text{path}) =", 48), M("?", 48, GOLD), M(r"\times", 48), M("?", 48, GOLD),
                         M(r"\times", 48), M("?", 48, GOLD)).arrange(m.RIGHT, buff=0.3).move_to([0, -0.6, 0])
        self.line(0,
                  ("Remember the four-person tree", m.AnimationGroup(m.FadeIn(chain), m.FadeIn(bad0))),
                  ("To get the probability of one path", m.Create(links)),
                  ("we multiply the probabilities of its turns", m.AnimationGroup(m.FadeIn(qs), m.FadeIn(one0), m.FadeIn(prod0[0]), *[m.TransformFromCopy(q, prod0[k]) for q, k in zip(qs, (1, 3, 5))], m.FadeIn(prod0[2]), m.FadeIn(prod0[4]))))
        self.wait(0.6)
        self.clear_all()

        # -- first cycle (left half)
        headA = two_line((2, 3, 1), 30, n=4).move_to([-3.6, 2.85, 0])
        rA = [turn_row(n, 1, [1, 2, 3, 4], 2, -6.4, 1.7),
              turn_row(n, 2, [1, 3, 4], 3, -6.4, 0.45),
              turn_row(n, 3, [1, 4], 1, -6.4, -0.8)]
        self.line(1, ("one takes two, two takes three, three takes one", m.FadeIn(headA, shift=0.2 * m.DOWN)))
        self.line(2,
                  ("Person one faces four slips", m.FadeIn(rA[0][0])),
                  ("minus their own", m.Create(rA[0][1][0])),
                  ("one third", m.AnimationGroup(m.Create(rA[0][1][1]), m.FadeIn(rA[0][2]))))
        self.line(3,
                  ("Person two faces slips one, three and four", m.FadeIn(rA[1][0])),
                  ("all three are allowed", m.Indicate(rA[1][0][1].row, color=GREEN, scale_factor=1.05)),
                  ("one third again", m.AnimationGroup(m.Create(rA[1][1][1]), m.FadeIn(rA[1][2]))))
        prodA = M(r"\tfrac13 \cdot \tfrac13 \cdot \tfrac12 = \tfrac{1}{18}", 46, GOLD).move_to([-3.6, -2.2, 0])
        self.line(4,
                  ("Person three faces slips one and four", m.FadeIn(rA[2][0])),
                  ("one half", m.AnimationGroup(m.Create(rA[2][1][1]), m.FadeIn(rA[2][2]))),
                  ("Multiply", m.AnimationGroup(*[m.TransformFromCopy(r[2], prodA) for r in rA])))

        # -- second cycle (right half)
        headB = two_line((3, 1, 2), 30, n=4).move_to([3.6, 2.85, 0])
        rB = [turn_row(n, 1, [1, 2, 3, 4], 3, 0.8, 1.7),
              turn_row(n, 2, [1, 2, 4], 1, 0.8, 0.45),
              turn_row(n, 3, [2, 4], 2, 0.8, -0.8)]
        div = m.Line([0.2, 3.2, 0], [0.2, -2.7, 0], color=FAINT, stroke_width=2)
        self.line(5,
                  ("the other cycle", m.AnimationGroup(m.Create(div), m.FadeIn(headB, shift=0.2 * m.DOWN))),
                  ("Person one: one third", m.AnimationGroup(m.FadeIn(rB[0][0]), m.Create(rB[0][1]), m.FadeIn(rB[0][2]))))
        prodB = M(r"\tfrac13 \cdot \tfrac12 \cdot \tfrac12 = \tfrac{1}{12}", 46, GOLD).move_to([3.6, -2.2, 0])
        self.line(6,
                  ("Person two faces slips one, two and four", m.FadeIn(rB[1][0])),
                  ("Their own slip is still there", m.Create(rB[1][1][0])),
                  ("one half", m.AnimationGroup(m.Create(rB[1][1][1]), m.FadeIn(rB[1][2]))),
                  ("Person three faces slips two and four", m.FadeIn(rB[2][0])),
                  ("one half", m.AnimationGroup(m.Create(rB[2][1]), m.FadeIn(rB[2][2]))),
                  ("one twelfth", m.AnimationGroup(*[m.TransformFromCopy(r[2], prodB) for r in rB])))
        total = M(r"\tfrac{1}{18} + \tfrac{1}{12} = \tfrac{5}{36} = p_4", 54, GOLD).to_edge(m.DOWN, buff=0.35)
        self.line(7,
                  ("One eighteenth plus one twelfth", m.AnimationGroup(m.Indicate(prodA, color=GOLD), m.Indicate(prodB, color=GOLD))),
                  ("five thirty-sixths", m.Write(total)))
        self.clear_all()

        # ================================================================ the ordinary hat
        ord_hat = Hat(scale=0.85).move_to([-5.6, 0.9, 0])
        ord_lab = m.VGroup(T("ordinary hat", 28, FG), T("no redraw rule", 24, DIM),
                           T("any slip,", 24, FG), T("even your own", 30, GOLD)).arrange(m.DOWN, buff=0.14)
        ord_lab.next_to(ord_hat, m.DOWN, buff=0.35)
        own_ul = m.Underline(ord_lab[3], color=GOLD, stroke_width=3)
        self.line(8,
                  ("Start with a simpler hat", m.FadeIn(ord_hat)),
                  ("an ordinary one", m.FadeIn(ord_lab[0])),
                  ("no redraw rule at all", m.FadeIn(ord_lab[1])),
                  ("You take any slip at random", m.FadeIn(ord_lab[2])),
                  ("even your own", m.AnimationGroup(m.FadeIn(ord_lab[3], scale=1.2), m.Create(own_ul))))

        rows_tex = [r"\text{turn } 1:", r"\text{turn } 2:", r"\text{turn } 3:", r"\vdots", r"\text{turn } i:"]
        cnt_tex = [r"n", r"n-1", r"n-2", r"", r"n-i+1"]
        fac_tex = [r"\tfrac{1}{n}", r"\tfrac{1}{n-1}", r"\tfrac{1}{n-2}", r"\vdots", r"\tfrac{1}{n-i+1}"]
        ys = [2.6, 1.6, 0.6, -0.25, -1.1]
        lefts = m.VGroup(*[M(t, 36, DIM) for t in rows_tex])
        for mob, y in zip(lefts, ys):
            mob.move_to([-2.4 - mob.width / 2, y, 0])
        cnts = m.VGroup(*[M(t if t else r"\,", 38, FG) for t in cnt_tex])
        for mob, y in zip(cnts, ys):
            mob.move_to([-2.1 + mob.width / 2, y, 0])
        cnt_head = T("slips in the hat", 24, DIM).move_to([-0.9, 3.4, 0])
        facs = m.VGroup(*[M(t, 40, GOLD).move_to([3.4, y, 0]) for t, y in zip(fac_tex, ys)])
        fac_head = T("each slip comes out with", 24, GOLD).move_to([3.4, 3.4, 0])
        self.line(9,
                  ("At turn i, the hat holds n minus i plus one slips", m.AnimationGroup(m.FadeIn(cnt_head), m.FadeIn(lefts[4]), m.FadeIn(cnts[4]))),
                  ("one over n minus i plus one", m.AnimationGroup(m.FadeIn(fac_head), m.FadeIn(facs[4]))))

        nfact = M(r"\frac{1}{n}\cdot\frac{1}{n-1}\cdots\frac{1}{2}\cdot\frac{1}{1} \;=\; \frac{1}{n!}", 42, FG).move_to([1.2, -2.6, 0])
        nf_box = m.SurroundingRectangle(nfact, buff=0.18, corner_radius=0.1, color=GOLD, stroke_width=3)
        every = T("every order of the slips", 24, DIM).next_to(nf_box, m.DOWN, buff=0.15)
        self.line(10,
                  ("Multiply the turns", m.LaggedStart(*[m.AnimationGroup(m.FadeIn(lefts[k]), m.FadeIn(cnts[k]), m.FadeIn(facs[k])) for k in range(4)], lag_ratio=0.25)),
                  ("one over n, times one over n minus one", m.Write(nfact)),
                  ("every order of the slips", m.FadeIn(every)),
                  ("one over n factorial", m.Create(nf_box)))
        self.clear_all()

        # ================================================================ the flowchart
        top = M(r"\text{turn } i:\;\; s = n-i+1 \text{ slips}", 38).move_to([0, 3.0, 0])
        top_box = m.SurroundingRectangle(top, buff=0.2, corner_radius=0.1, color=DIM, stroke_width=2)
        dia = m.Polygon([0, 2.05, 0], [3.3, 1.15, 0], [0, 0.25, 0], [-3.3, 1.15, 0], color=GOLD, stroke_width=4)
        q = T("Is my own slip\nstill in the hat?", 30, GOLD).move_to([0, 1.15, 0])
        down = m.Arrow(top_box.get_bottom(), dia.get_top(), buff=0.05, color=DIM, stroke_width=3, tip_length=0.16)
        self.line(11,
                  ("At every turn", m.AnimationGroup(m.FadeIn(top), m.Create(top_box))),
                  ("is my own slip still in the hat", m.AnimationGroup(m.GrowArrow(down), m.Create(dia), m.FadeIn(q))))

        no_ar = m.Arrow([-3.3, 1.15, 0], [-4.6, -0.5, 0], buff=0.05, color=FG, stroke_width=4, tip_length=0.2)
        no_lab = T("no", 30, FG).next_to(no_ar.get_center(), m.LEFT, buff=0.2)
        no_res = M(r"\frac{1}{s} = \frac{1}{n-i+1}", 40).move_to([-4.6, -1.15, 0])
        no_note = T("like the ordinary hat", 24, DIM).next_to(no_res, m.DOWN, buff=0.2)
        self.line(12,
                  ("If not", m.AnimationGroup(m.GrowArrow(no_ar), m.FadeIn(no_lab))),
                  ("exactly like in the ordinary hat", m.FadeIn(no_note)),
                  ("one over n minus i plus one", m.FadeIn(no_res)))

        yes_ar = m.Arrow([3.3, 1.15, 0], [4.6, -0.5, 0], buff=0.05, color=FG, stroke_width=4, tip_length=0.2)
        yes_lab = T("yes", 30, FG).next_to(yes_ar.get_center(), m.RIGHT, buff=0.2)
        yes_res = M(r"\frac{1}{s-1} = \frac{1}{n-i}", 40).move_to([4.6, -1.15, 0])
        own_s = Slip("i", PURPLE).set_opacity(0.3)
        own_x = T("✗", 30, RED).move_to(own_s)
        own = m.VGroup(own_s, own_x).next_to(yes_ar.get_center(), m.LEFT, buff=0.35)
        yes_note = T("one option fewer", 24, DIM).next_to(yes_res, m.DOWN, buff=0.2)
        self.line(13,
                  ("If it is", m.AnimationGroup(m.GrowArrow(yes_ar), m.FadeIn(yes_lab))),
                  ("you can't take it", m.FadeIn(own)),
                  ("one over n minus i", m.AnimationGroup(m.FadeIn(yes_res), m.FadeIn(yes_note))),
                  ("goes up a little", m.Indicate(yes_res, color=GOLD)))

        # rewrite the "yes" branch in place, on the right: 1/(A-1) = 1/A x A/(A-1) = 1/A x (1 + 1/(A-1))
        rw = m.VGroup(M(r"\frac{1}{s-1}", 42), M("=", 42), M(r"\frac{1}{s}", 42), M(r"\times", 42),
                      M(r"\Bigl(1 + \frac{1}{s-1}\Bigr)", 42, BONUS)).arrange(m.RIGHT, buff=0.15).move_to([0, -2.45, 0])
        rw.shift((6.85 - rw.get_right()[0]) * m.RIGHT)
        mid = M(r"\frac{s}{s-1}", 42, BONUS).move_to(rw[4], aligned_edge=m.LEFT)
        b_ord = m.Brace(rw[2], m.DOWN, color=DIM, buff=0.1)
        l_ord = T("ordinary hat", 22, DIM).next_to(b_ord, m.DOWN, buff=0.08)
        b_bon = m.Brace(rw[4], m.DOWN, color=BONUS, buff=0.1)
        l_bon = T("bonus", 24, BONUS).next_to(b_bon, m.DOWN, buff=0.08)
        chip = T("× bonus", 26, BONUS)
        chip_box = m.SurroundingRectangle(chip, buff=0.1, corner_radius=0.1, color=BONUS, stroke_width=2)
        chip_g = m.VGroup(chip_box, chip).next_to(yes_ar.get_center(), m.RIGHT, buff=0.9)
        self.line(14,
                  ("Call the number of slips s", m.AnimationGroup(m.Indicate(top, color=GOLD), m.FadeOut(yes_note))),
                  ("rewrite this branch", m.AnimationGroup(m.TransformFromCopy(yes_res, rw[0]), m.FadeIn(rw[1]))),
                  ("Pull out the ordinary hat's one over s", m.AnimationGroup(m.FadeIn(rw[2]), m.FadeIn(rw[3]), m.GrowFromCenter(b_ord), m.FadeIn(l_ord))),
                  ("What's left is s over s minus one", m.FadeIn(mid)),
                  ("one plus one over s minus one", m.ReplacementTransform(mid, rw[4])),
                  ("the ordinary hat, times a bonus", m.AnimationGroup(m.GrowFromCenter(b_bon), m.FadeIn(l_bon), m.FadeIn(chip_g, scale=1.3))))

        # round 12: say it again, alone on screen
        rw_g = m.VGroup(rw, b_ord, l_ord, b_bon, l_bon)
        flow = m.VGroup(top, top_box, down, dia, q, no_ar, no_lab, no_res, no_note, yes_ar, yes_lab, yes_res, own, chip_g)
        again1 = T("Your own slip is still in the hat?", 34, GOLD)
        again2 = T("Then your chance of getting any particular slip goes up a little,", 30, FG)
        again3 = T("by exactly this bonus.", 34, BONUS)
        again = m.VGroup(again1, again2, again3).arrange(m.DOWN, buff=0.3).move_to([0, 1.6, 0])
        self.line(15,
                  ("Let's say it again", m.AnimationGroup(m.FadeOut(flow), rw_g.animate.move_to([0, -1.6, 0]))),
                  ("When your own slip is still in the hat", m.FadeIn(again1)),
                  ("your chance of getting any particular slip goes up a little", m.FadeIn(again2)),
                  ("by exactly this bonus", m.AnimationGroup(m.FadeIn(again3), m.Indicate(rw[4], color=BONUS, scale_factor=1.15))))
        self.wait(0.6)
        self.clear_all()

        # ================================================================ the two draws, with their bonuses
        def bonus_row(parts: list[tuple[str, str]], y: float, size: float = 48) -> m.VGroup:
            g = m.VGroup(*[M(t, size, c) for t, c in parts]).arrange(m.RIGHT, buff=0.16)
            return g.move_to([0, y, 0])

        hA = two_line((2, 3, 1), 30, n=4).move_to([-5.2, 2.2, 0])
        rA = bonus_row([(r"\frac{1}{18} \;=\;", FG), (r"\frac14", FG), (r"\cdot", FG), (r"\frac13", FG), (r"\cdot", FG), (r"\frac12", FG),
                        (r"\;\times\;", FG), (r"\frac43", BONUS)], 2.2)
        ordA = m.Brace(rA[1:6], m.DOWN, color=DIM, buff=0.1)
        ordA_t = M(r"\tfrac{1}{24} = \tfrac{1}{4!}", 32, DIM).next_to(ordA, m.DOWN, buff=0.08)
        bA = m.SurroundingRectangle(rA[7], buff=0.08, corner_radius=0.08, color=BONUS, stroke_width=3)
        bA_t = T("person 1", 22, BONUS).next_to(bA, m.DOWN, buff=0.1)
        self.line(16,
                  ("Let's apply this to our two draws", m.FadeIn(hA)),
                  ("only person one still had their own slip", m.FadeIn(rA[0])),
                  ("the ordinary one quarter", m.AnimationGroup(m.FadeIn(rA[1:6]), m.GrowFromCenter(ordA), m.FadeIn(ordA_t))),
                  ("a single bonus of four thirds", m.AnimationGroup(m.FadeIn(rA[6:]), m.Create(bA), m.FadeIn(bA_t))))

        hB = two_line((3, 1, 2), 30, n=4).move_to([-5.2, -0.6, 0])
        rB = bonus_row([(r"\frac{1}{12} \;=\;", FG), (r"\frac14", FG), (r"\cdot", FG), (r"\frac13", FG), (r"\cdot", FG), (r"\frac12", FG),
                        (r"\;\times\;", FG), (r"\frac43", BONUS), (r"\times", FG), (r"\frac32", BONUS)], -0.6)
        bB = m.VGroup(m.SurroundingRectangle(rB[7], buff=0.08, corner_radius=0.08, color=BONUS, stroke_width=3),
                      m.SurroundingRectangle(rB[9], buff=0.08, corner_radius=0.08, color=BONUS, stroke_width=3))
        bB_t = m.VGroup(T("person 1", 22, BONUS).next_to(bB[0], m.DOWN, buff=0.1), T("person 2", 22, BONUS).next_to(bB[1], m.DOWN, buff=0.45))
        self.line(17,
                  ("In the second one", m.AnimationGroup(m.FadeIn(hB), m.FadeIn(rB[:6]))),
                  ("Two bonuses", m.AnimationGroup(m.FadeIn(rB[6:]), m.Create(bB), m.FadeIn(bB_t))),
                  ("That's why it is more likely", m.Indicate(rB[0], color=GOLD)))

        law = m.VGroup(M(r"\mathbb{P}(\text{failing draw}) \;=\; \frac{1}{n!}", 44), M(r"\times", 44),
                       T("one bonus per person whose own slip\nwas still in the hat at their turn", 28, BONUS)).arrange(m.RIGHT, buff=0.25).move_to([0, -2.8, 0])
        law_box = m.SurroundingRectangle(law, buff=0.2, corner_radius=0.12, color=GOLD, stroke_width=3)
        self.line(18,
                  ("the ordinary-hat probability, one over n factorial", m.FadeIn(law[0])),
                  ("multiplied by one bonus for each person", m.AnimationGroup(m.FadeIn(law[1]), m.FadeIn(law[2]))),
                  ("at their turn", m.Create(law_box)))
        self.clear_all()

        # ================================================================ time axis: who gets a bonus
        def timeline(tau: dict[int, int], n: int, cx: float, y: float, width: float, scale: float,
                     stroke: float = 4) -> m.VGroup:
            k = len(tau)
            xs = np.linspace(cx - width / 2, cx + width / 2, k)
            ppl = m.VGroup(*[Bean(i, pcolor(i, n), scale=scale).move_to([xs[i - 1], y, 0]) for i in range(1, k + 1)])
            fwd, back = m.VGroup(), m.VGroup()
            for i, j in tau.items():
                a, b = ppl[i - 1], ppl[j - 1]
                ang = -0.55 - 0.12 * abs(i - j)
                if j > i:
                    fwd.add(m.CurvedArrow(a.get_top() + 0.06 * m.UP + 0.15 * m.RIGHT, b.get_top() + 0.06 * m.UP + 0.15 * m.LEFT,
                                          angle=ang, color=FG, stroke_width=stroke, tip_length=0.16 + 0.04 * stroke / 4))
                else:
                    back.add(m.CurvedArrow(a.get_bottom() + 0.06 * m.DOWN + 0.15 * m.LEFT, b.get_bottom() + 0.06 * m.DOWN + 0.15 * m.RIGHT,
                                           angle=ang, color=BONUS, stroke_width=stroke + 1, tip_length=0.18 + 0.04 * stroke / 4))
            g = m.VGroup(ppl, fwd, back)
            g.ppl, g.fwd, g.back, g.xs = ppl, fwd, back, xs
            return g

        tl = timeline({1: 2, 2: 3, 3: 1}, 4, 0.0, 0.6, 7.0, 0.7)
        axis = m.Arrow([-5.2, -2.55, 0], [5.4, -2.55, 0], buff=0, color=DIM, stroke_width=3, tip_length=0.2)
        ax_l = T("time", 26, DIM).next_to(axis, m.DOWN, buff=0.12, aligned_edge=m.RIGHT)
        ticks = m.VGroup(*[T(f"turn {i}", 22, DIM).move_to([x, -2.95, 0]) for i, x in zip((1, 2, 3), tl.xs)])
        tick_marks = m.VGroup(*[m.Line([x, -2.45, 0], [x, -2.65, 0], color=DIM, stroke_width=3) for x in tl.xs])
        headT = two_line((2, 3, 1), 30, n=4).move_to([-5.2, -1.75, 0])
        self.line(19,
                  ("lay the turns out in time", m.AnimationGroup(m.GrowArrow(axis), m.FadeIn(ax_l), m.FadeIn(tick_marks), m.FadeIn(ticks), m.FadeIn(headT))),
                  ("from left to right", m.LaggedStart(*[m.FadeIn(p, shift=0.2 * m.UP) for p in tl.ppl], lag_ratio=0.25)),
                  ("draw an arrow from each drawer", m.AnimationGroup(m.Create(tl.fwd), m.Create(tl.back))))

        fwd_lab = T("forward: no bonus", 26, FG).move_to([0, 3.2, 0])
        nob = m.VGroup(*[T("no bonus", 20, DIM).next_to(tl.ppl[j - 1], m.RIGHT, buff=0.08).shift(0.35 * m.UP) for j in (2, 3)])
        self.line(20,
                  ("An arrow pointing forward", m.AnimationGroup(m.Indicate(tl.fwd, color=FG), m.FadeIn(fwd_lab))),
                  ("they get no bonus", m.FadeIn(nob)))

        back_lab = T("back: bonus for the earlier person", 26, BONUS).move_to([0, -1.75, 0])
        bchip = M(r"\times\Bigl(1+\tfrac13\Bigr)", 30, BONUS).next_to(tl.ppl[0], m.LEFT, buff=0.2)
        self.line(21,
                  ("An arrow pointing back", m.AnimationGroup(m.Indicate(tl.back, color=BONUS), m.FadeIn(back_lab))),
                  ("the bonus lands on them", m.FadeIn(bchip, scale=1.3)))

        # round 12: the two cases on two lines (they were one long line)
        once = T("each person receives exactly one arrow:", 26, FG)
        past = m.VGroup(T("from the past", 26, FG), T("→ no bonus", 26, DIM)).arrange(m.RIGHT, buff=0.15)
        future = m.VGroup(T("from the future", 26, BONUS), T("→ bonus", 26, BONUS)).arrange(m.RIGHT, buff=0.15)
        cases = m.VGroup(past, future).arrange(m.DOWN, buff=0.12, aligned_edge=m.LEFT)
        once_g = m.VGroup(once, cases).arrange(m.DOWN, buff=0.16).move_to([0, 2.95, 0])
        self.line(22,
                  ("every person receives exactly one arrow", m.Succession(m.FadeOut(fwd_lab, run_time=0.4), m.FadeIn(once, run_time=1.0))),
                  ("either from the past", m.FadeIn(past)),
                  ("or from the future", m.FadeIn(future)),
                  ("Bonuses come from the future", m.Indicate(tl.back, color=BONUS, scale_factor=1.1)))

        bonus_c = M(r"\times\Bigl(1+\tfrac{1}{n-c}\Bigr)", 30, BONUS).move_to(bchip, aligned_edge=m.RIGHT)
        only = m.VGroup(T("the bonus depends only on the turn c:", 30, BONUS),
                        T("how many slips are left. Nothing else.", 30, FG)).arrange(m.DOWN, buff=0.15).move_to([0, 2.95, 0])
        self.line(23,
                  ("Call the person who gets the bonus c", m.AnimationGroup(m.FadeOut(once_g), m.Indicate(tl.ppl[0], color=GOLD))),
                  ("their bonus is one plus one over n minus c", m.Transform(bchip, bonus_c)),
                  ("It depends only on when their turn comes", m.FadeIn(only[0])),
                  ("how many slips are left", m.FadeIn(only[1])),
                  ("Nothing else", m.Indicate(only, color=BONUS, scale_factor=1.05)))
        self.clear_all()

        # the formula, on a clear screen (round 12: it used to overlap the captions)
        lemma = wb_formula(2, 44)
        lemma_box = m.SurroundingRectangle(lemma, buff=0.22, corner_radius=0.12, color=GOLD, stroke_width=3)
        m.VGroup(lemma, lemma_box).move_to([0, 0.3, 0])
        self.line(24,
                  ("the probability of a failing draw", m.Write(lemma[0])),
                  ("times one bonus for every arrow that points back", m.AnimationGroup(m.Write(lemma[1]), m.Create(lemma_box))),
                  ("That goes on the whiteboard", self.wb_add(2, source=lemma)))
        self.clear_all()

        # ================================================================ the catch from Ch 3, explained (n = 5)
        lo = timeline({1: 2, 2: 3, 3: 4, 4: 1}, 5, -2.0, 1.55, 7.2, 0.6, stroke=4)
        hi = timeline({1: 4, 2: 1, 3: 2, 4: 3}, 5, -2.0, -1.95, 7.2, 0.6, stroke=4)
        lo_t = m.VGroup(T("least likely", 30, DIM), M(r"\tfrac{1}{120}\cdot\tfrac54 = \tfrac{1}{96}", 42)).arrange(m.DOWN, buff=0.15).move_to([4.9, 1.55, 0])
        hi_t = m.VGroup(T("most likely", 30, GOLD), M(r"\tfrac{1}{120}\cdot\tfrac54\cdot\tfrac43\cdot\tfrac32 = \tfrac{1}{48}", 38)).arrange(m.DOWN, buff=0.15).move_to([4.9, -1.95, 0])
        x2 = T("× 2", 44, GOLD).move_to([4.9, -0.2, 0])
        cap5 = T("n = 5", 28, DIM).to_corner(m.UL, buff=0.4)
        self.line(25,
                  ("the catch from before", m.FadeIn(cap5)),
                  ("the least likely derangement", m.AnimationGroup(m.FadeIn(lo.ppl), m.Create(lo.fwd))),
                  ("just one arrow pointing back", m.AnimationGroup(m.Create(lo.back), m.FadeIn(lo_t))),
                  ("The most likely one has three", m.AnimationGroup(m.FadeIn(hi.ppl), m.Create(hi.fwd), m.Create(hi.back))),
                  ("three bonuses", m.FadeIn(hi_t)),
                  ("twice as likely", m.FadeIn(x2, scale=1.4)))
        self.wait(0.8)
        self.clear_all()
