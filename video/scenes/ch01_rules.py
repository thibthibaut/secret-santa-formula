from common import *


class Ch01Rules(Chapter):
    chapter = 1

    def construct(self) -> None:
        self.chapter_card("Chapter 1", "The rules, and the smallest cases")

        # -- numbering people and slips
        n_show = ["1", "2", "3", "…", "n"]
        cols = [pcolor(1, 9), pcolor(2, 9), pcolor(3, 9), DIM, GOLD]
        ppl = m.VGroup()
        for lab, col in zip(n_show, cols):
            if lab == "…":
                ppl.add(T("…", 48, DIM))
            else:
                ppl.add(Bean(lab, col, scale=0.9))
        ppl.arrange(m.RIGHT, buff=1.0).move_to([0, 1.2, 0])
        slips = m.VGroup()
        for p, lab, col in zip(ppl, n_show, cols):
            if lab == "…":
                slips.add(T("…", 40, DIM).next_to(p, m.DOWN, buff=1.05))
            else:
                slips.add(Slip(lab, col).next_to(p, m.DOWN, buff=0.6))
        order = m.Arrow([-4.5, 2.9, 0], [4.5, 2.9, 0], color=DIM, stroke_width=3, buff=0)
        order_lab = T("drawing order", 24, DIM).next_to(order, m.UP, buff=0.1)
        own = T("person i's own slip is slip i", 28, FG).to_edge(m.DOWN, buff=1.0)
        self.line(0,
                  ("Number the people", m.LaggedStart(*[m.FadeIn(p, shift=0.2 * m.UP) for p in ppl], lag_ratio=0.15)),
                  ("in the order they draw", m.AnimationGroup(m.GrowArrow(order), m.FadeIn(order_lab))),
                  ("own slip is slip i", m.AnimationGroup(
                      m.LaggedStart(*[m.FadeIn(s, shift=0.3 * m.DOWN) for s in slips], lag_ratio=0.15),
                      m.FadeIn(own))))
        self.clear_all()

        # -- one turn: own slip present / absent (n = 7, person 3)
        n = 7
        def turn_panel(contents: list[int], y: float, own_here: bool) -> tuple[m.VGroup, m.VGroup]:
            who = Bean(3, pcolor(3, n), scale=0.75).move_to([-5.2, y, 0])
            box = hat_box([Slip(k, pcolor(k, n)) for k in contents]).move_to([-0.6, y, 0])
            probs = m.VGroup()
            k_ok = [k for k in contents if k != 3]
            for s, k in zip(box.row, contents):
                if k == 3:
                    continue
                probs.add(M(rf"\tfrac{{1}}{{{len(k_ok)}}}", 30, GOLD).next_to(s, m.DOWN, buff=0.35))
            return m.VGroup(who, box), probs

        top, top_p = turn_panel([1, 3, 5, 6, 7], 1.6, True)
        own_slip = top[1].row[1]
        pick_top = pickable(top[1].row, [1, 3, 5, 6, 7], 3, pcolor(3, n))
        note1 = T("own slip in the hat:\nuniform on the others", 26, FG).move_to([4.6, 1.6, 0])
        self.line(1,
                  ("person i's turn", m.FadeIn(top[0], shift=0.2 * m.RIGHT)),
                  ("some slips are left in the hat", m.FadeIn(top[1])),
                  ("If their own slip is among them", m.Indicate(own_slip, color=RED)),
                  ("drawing again until you get someone else", pick_top),
                  ("picking uniformly among the other slips", m.AnimationGroup(m.LaggedStart(*[m.FadeIn(p) for p in top_p], lag_ratio=0.1), m.FadeIn(note1))))
        bot, bot_p = turn_panel([1, 2, 5, 6, 7], -1.6, False)
        note2 = T("own slip gone:\nuniform on all", 26, FG).move_to([4.6, -1.6, 0])
        pick_bot = pickable(bot[1].row, [1, 2, 5, 6, 7], 3, pcolor(3, n))
        self.line(2,
                  ("already gone", m.AnimationGroup(m.FadeIn(bot), pick_bot)),
                  ("pick uniformly among whatever is there", m.AnimationGroup(m.LaggedStart(*[m.FadeIn(p) for p in bot_p], lag_ratio=0.1), m.FadeIn(note2))))
        self.clear_all()

        # -- nobody gets stuck, except the last person
        count = M(r"\text{turn } i:\;\; n - i + 1 \;\text{slips in the hat}", 40).move_to([0, 2.6, 0])
        ge2 = M(r"i \le n-1 \;\Rightarrow\; \text{at least } 2 \;\Rightarrow\; \text{never stuck}", 40, GREEN).next_to(count, m.DOWN, buff=0.4)
        last = Bean("n", GOLD, scale=1.0).move_to([-1.2, -1.4, 0])
        lone = Slip("n", GOLD, w=0.8, h=0.5, size=28).next_to(last, m.RIGHT, buff=0.6)
        fail = check_mark(False, 64).next_to(lone, m.RIGHT, buff=0.5)
        pdef = M(r"p_n = \mathbb{P}(\text{the last slip is slip } n)", 44, GOLD).to_edge(m.DOWN, buff=0.6)
        self.line(3,
                  ("Everyone before the last person", m.Write(count)),
                  ("Nobody gets stuck", m.FadeIn(ge2, shift=0.2 * m.UP)))
        self.line(4,
                  ("except the last person", m.FadeIn(last, shift=0.2 * m.UP)),
                  ("single slip", m.FadeIn(lone, shift=0.2 * m.LEFT)),
                  ("the draw fails", m.FadeIn(fail, scale=1.6)),
                  ("p sub n", m.Write(pdef)))
        goal_tag = T("what we are looking for", 30, GOLD)
        target_def = pdef.copy().scale(1.35).move_to([0, -0.2, 0])
        goal_box = m.SurroundingRectangle(target_def, buff=0.3, corner_radius=0.15, color=GOLD, stroke_width=4)
        goal_tag.next_to(goal_box, m.UP, buff=0.25)
        rest = m.VGroup(count, ge2, last, lone, fail)
        self.line(5,
                  ("Keep an eye on p sub n", m.AnimationGroup(rest.animate.set_opacity(0.12), pdef.animate.scale(1.35).move_to([0, -0.2, 0]), m.Create(goal_box))),
                  ("hunting for", m.Write(goal_tag)))
        badge_tex = M(r"p_n = \;?", 34, GOLD)
        badge_box = m.SurroundingRectangle(badge_tex, buff=0.15, corner_radius=0.1, color=GOLD, stroke_width=3)
        badge = m.VGroup(badge_box, badge_tex).to_corner(m.UL, buff=0.35)
        self.play(m.FadeOut(rest), m.FadeOut(goal_tag), m.ReplacementTransform(goal_box, badge_box),
                  m.ReplacementTransform(pdef, badge_tex), run_time=1.0)

        # -- n = 1 and n = 2
        one = Bean(1, GOLD, scale=0.8).move_to([-4.5, 0.8, 0])
        one_s = Slip(1, GOLD).next_to(one, m.RIGHT, buff=0.3)
        p1 = M(r"p_1 = 1", 48).next_to(m.VGroup(one, one_s), m.DOWN, buff=0.7)
        b1 = Bean(1, pcolor(1, 2), scale=0.8).move_to([2.2, 0.8, 0])
        b2 = Bean(2, GOLD, scale=0.8).move_to([4.6, 0.8, 0])
        s2 = Slip(2, GOLD).move_to([3.4, -0.6, 0])
        s1 = Slip(1, pcolor(1, 2)).move_to([3.4, -0.6, 0]).shift(0.0 * m.RIGHT)
        p2 = M(r"p_2 = 0", 48).move_to([3.4, -1.9, 0])
        self.line(6,
                  ("With one person", m.FadeIn(m.VGroup(one, one_s))),
                  ("p one is one", m.Write(p1)),
                  ("With two people", m.FadeIn(m.VGroup(b1, b2))),
                  ("person one must take slip two", m.AnimationGroup(m.FadeIn(s2, shift=0.1 * m.UP), s2.animate.next_to(b1, m.RIGHT, buff=0.25))),
                  ("person two gets slip one", m.AnimationGroup(m.FadeIn(s1), s1.animate.next_to(b2, m.RIGHT, buff=0.25))),
                  ("p two is zero", m.Write(p2)))
        self.clear_all()

        # -- n = 3: the probability tree
        n = 3
        root = hat_box([Slip(k, pcolor(k, n)) for k in (1, 2, 3)]).scale(0.85).move_to([-5.7, 0.2, 0])
        a12 = draw_node(1, 2, n).move_to([-2.5, 1.9, 0])
        a13 = draw_node(1, 3, n).move_to([-2.5, -1.7, 0])
        def edge(a: m.Mobject, b: m.Mobject, lab: str, up: bool = True) -> m.VGroup:
            p0, p1 = a.get_right() + 0.12 * m.RIGHT, b.get_left() + 0.12 * m.LEFT
            ln = m.Line(p0, p1, color=FAINT, stroke_width=3)
            d = (p1 - p0) / np.linalg.norm(p1 - p0)
            nrm = np.array([-d[1], d[0], 0])  # left normal
            if not up:
                nrm = -nrm
            if abs(d[1]) < 1e-6:
                nrm = m.UP if up else m.DOWN
            t = M(lab, 32, GOLD).move_to(ln.get_center() + 0.32 * nrm)
            return m.VGroup(ln, t)
        e12 = edge(root, a12, r"\tfrac12")
        e13 = edge(root, a13, r"\tfrac12", up=False)
        pick_root = pickable(root.row, [1, 2, 3], 1, pcolor(1, n))
        self.line(7,
                  ("Three people", m.FadeIn(root)),
                  ("can't take their own slip", pick_root),
                  ("slip two or slip three", m.AnimationGroup(m.Create(e12[0]), m.FadeIn(a12), m.Create(e13[0]), m.FadeIn(a13))),
                  ("one half", m.AnimationGroup(m.FadeIn(e12[1]), m.FadeIn(e13[1]))))

        b21 = draw_node(2, 1, n).move_to([1.0, -1.7, 0])
        b32 = draw_node(3, 2, n).move_to([4.3, -1.7, 0])
        ok1 = check_mark(True).next_to(b32, m.RIGHT, buff=0.3)
        hat12 = hat_box([Slip(k, pcolor(k, n), w=0.5, h=0.34, size=18) for k in (1, 2)], label="left").next_to(a13, m.DOWN, buff=0.45)
        eb = edge(a13, b21, "1", up=False)
        e32 = edge(b21, b32, "1", up=False)
        self.line(8,
                  ("Suppose it's slip three", m.Indicate(a13, color=GOLD)),
                  ("The hat now holds slips one and two", m.FadeIn(hat12)),
                  ("can't take their own", pickable(hat12.row, [1, 2], 2, pcolor(2, n))),
                  ("so they take slip one", m.AnimationGroup(m.Create(eb[0]), m.FadeIn(b21), m.FadeIn(eb[1]))),
                  ("person three gets slip two", m.AnimationGroup(m.Create(e32[0]), m.FadeIn(b32), m.FadeIn(e32[1]))),
                  ("Safe", m.FadeIn(ok1, scale=1.5)))

        c21 = draw_node(2, 1, n).move_to([1.0, 2.9, 0])
        c23 = draw_node(2, 3, n).move_to([1.0, 0.9, 0])
        hat13 = hat_box([Slip(k, pcolor(k, n), w=0.5, h=0.34, size=18) for k in (1, 3)], label="left").next_to(a12, m.UP, buff=0.3)
        e_c21 = edge(a12, c21, r"\tfrac12")
        e_c23 = edge(a12, c23, r"\tfrac12", up=False)
        self.line(9,
                  ("person one took slip two", m.Indicate(a12, color=GOLD)),
                  ("own slip is gone", m.AnimationGroup(m.FadeIn(hat13), pickable(hat13.row, [1, 3], 2, pcolor(2, n)))),
                  ("between slips one and three", m.AnimationGroup(
                      m.Create(e_c21[0]), m.FadeIn(c21), m.FadeIn(e_c21[1]),
                      m.Create(e_c23[0]), m.FadeIn(c23), m.FadeIn(e_c23[1]))))

        d33 = draw_node(3, 3, n).move_to([4.3, 2.9, 0])
        d31 = draw_node(3, 1, n).move_to([4.3, 0.9, 0])
        bad = check_mark(False).next_to(d33, m.RIGHT, buff=0.3)
        ok2 = check_mark(True).next_to(d31, m.RIGHT, buff=0.3)
        e_d33 = edge(c21, d33, "1")
        e_d31 = edge(c23, d31, "1", up=False)
        self.line(10,
                  ("they take slip one", m.Indicate(c21, color=GOLD)),
                  ("left with slip three", m.AnimationGroup(m.Create(e_d33[0]), m.FadeIn(d33), m.FadeIn(e_d33[1]))),
                  ("Failure", m.AnimationGroup(m.FadeIn(bad, scale=1.6), m.Create(e_d31[0]), m.FadeIn(d31), m.FadeIn(e_d31[1]), m.FadeIn(ok2))))

        path = m.VGroup(e12[0], e_c21[0], e_d33[0])
        eq_t = M(r"p_3 = \tfrac12 \cdot \tfrac12 = \tfrac14", 52, GOLD)
        eq = m.VGroup(eq_t, m.SurroundingRectangle(eq_t, buff=0.22, corner_radius=0.12, color=GOLD, stroke_width=3)).to_corner(m.DR, buff=0.4)
        others = m.VGroup(e13, a13, hat12, eb, b21, e32, b32, ok1, e_c23, c23, e_d31, d31, ok2)
        self.line(11,
                  ("one half times one half", m.AnimationGroup(path.animate.set_stroke(RED, width=6), others.animate.set_opacity(0.3))),
                  ("one quarter", m.AnimationGroup(m.Write(eq[0]), m.Create(eq[1]))),
                  ("A quarter of all three-person draws fail", m.Circumscribe(eq, color=GOLD)))
        self.clear_all()

        # -- n = 4: the whole tree (top-down); multiply along a path, add the failing paths
        n = 4
        paths = []

        def grow(i: int, hat: list[int], path: list[int]) -> None:
            if i == n:
                paths.append(path + hat)
                return
            for s_ in [k for k in hat if k != i]:
                grow(i + 1, [h for h in hat if h != s_], path + [s_])
        grow(1, [1, 2, 3, 4], [])
        xs = np.linspace(-4.6, 6.4, len(paths))
        ys = [2.55, 1.15, -0.25, -1.65, -3.05]          # root hat, then persons 1..4
        root4 = hat_box([Slip(k, pcolor(k, n), w=0.46, h=0.32, size=17) for k in (1, 2, 3, 4)], label="hat").scale(0.85).move_to([0.9, ys[0] + 0.15, 0])
        heads = m.VGroup(*[Bean(i, pcolor(i, n), scale=0.5).move_to([-6.4, ys[i], 0]) for i in range(1, 5)])
        draws = m.VGroup(*[T("draws", 20, DIM).next_to(heads[i - 1], m.RIGHT, buff=0.08) for i in range(1, 5)])
        nodes: dict[tuple, m.Mobject] = {}
        order = []
        for depth in range(1, 5):
            for pp in paths:
                pre = tuple(pp[:depth])
                if pre in nodes:
                    continue
                leaves = [k for k, q_ in enumerate(paths) if tuple(q_[:depth]) == pre]
                x = float(np.mean([xs[k] for k in leaves]))
                nodes[pre] = Slip(pre[-1], pcolor(pre[-1], n), w=0.5, h=0.34, size=18).move_to([x, ys[depth], 0])
                order.append(pre)
        edges: dict[tuple, m.Arrow] = {}
        for pre in order:
            parent = root4 if len(pre) == 1 else nodes[pre[:-1]]
            edges[pre] = m.Arrow(parent.get_bottom(), nodes[pre].get_top(), buff=0.06, color=DIM, stroke_width=2.5, tip_length=0.12)
        marks4 = m.VGroup(*[check_mark(pp[-1] != 4, 26).next_to(nodes[tuple(pp)], m.DOWN, buff=0.1) for pp in paths])
        fails = [pp for pp in paths if pp[-1] == 4]
        assert len(paths) == 11 and len(fails) == 2
        # round 12: the failing paths turn red through red copies drawn over the finished tree
        # (animating the grey arrows while they still grew froze the bottom ones as stubs)
        red_paths = []
        for pp in fails:
            keys = [tuple(pp[:d]) for d in range(1, 5)]
            red_paths.append(m.Succession(*[m.AnimationGroup(
                m.GrowArrow(m.Arrow(edges[k].get_start(), edges[k].get_end(), buff=0, color=RED, stroke_width=5, tip_length=0.14)),
                m.Create(m.SurroundingRectangle(nodes[k], buff=0.05, corner_radius=0.06, color=RED, stroke_width=3)),
                run_time=0.35) for k in keys]))
        rule1 = T("multiply along a path", 26, FG)
        rule2 = T("add the failing paths", 26, RED)
        rules = m.VGroup(rule1, rule2).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).to_corner(m.UL, buff=0.3)
        count4 = T("11 paths", 26, DIM).to_corner(m.UR, buff=0.3)
        count4b = T("2 fail", 26, RED).next_to(count4, m.DOWN, buff=0.15, aligned_edge=m.RIGHT)
        a4 = M(r"p_4 = \tfrac{5}{36}", 44, GOLD).move_to([5.75, 2.2, 0])
        a4_box = m.SurroundingRectangle(a4, buff=0.18, corner_radius=0.1, color=GOLD, stroke_width=3)
        by_depth = [m.AnimationGroup(*[m.GrowArrow(edges[k]) for k in order if len(k) == d],
                                     *[m.FadeIn(nodes[k]) for k in order if len(k) == d],
                                     m.FadeIn(heads[d - 1]), m.FadeIn(draws[d - 1]), run_time=1.0) for d in range(1, 5)]
        build = m.Succession(m.FadeIn(root4, run_time=0.6), *by_depth)  # 4.6 s, done before "two of them fail"
        self.line(12,
                  ("That's the rule for any tree", build),
                  ("multiply along a path", m.FadeIn(rule1)),
                  ("add the paths that fail", m.FadeIn(rule2)),
                  ("eleven paths", m.AnimationGroup(m.LaggedStart(*[m.FadeIn(x) for x in marks4], lag_ratio=0.08), m.FadeIn(count4))),
                  ("two of them fail", m.AnimationGroup(*red_paths, m.FadeIn(count4b))),
                  ("five thirty-sixths", m.AnimationGroup(m.Write(a4), m.Create(a4_box))))
        self.wait(1.5)
        self.clear_all()
