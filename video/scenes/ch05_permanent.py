from common import *
from fractions import Fraction
from itertools import permutations


def a_val(n: int, r: int, c: int) -> Fraction:
    if r == c:
        return Fraction(0)
    if r < c:
        return Fraction(1)
    return 1 + Fraction(1, n - c)


def a_tex(n: int, r: int, c: int) -> tuple[str, str]:
    if r == c:
        return ("0", RED)
    if r < c:
        return ("1", FG)
    return (rf"\tfrac{{{n - c + 1}}}{{{n - c}}}", BONUS)


def ftex(x: Fraction) -> str:
    if x.denominator == 1:
        return str(x.numerator)
    return rf"\tfrac{{{x.numerator}}}{{{x.denominator}}}"


class Ch05Permanent(Chapter):
    chapter = 5

    def construct(self) -> None:
        self.chapter_card("Chapter 4", "A permanent")
        n, mm = 4, 3
        RX = 3.9  # center of the right-hand panel

        board = Board(mm, cell=1.2, entries=lambda r, c: a_tex(n, r, c), entry_size=42).move_to([-2.9, -0.5, 0])
        rows = m.VGroup(*[Bean(r, pcolor(r, n), scale=0.48).next_to(board.cell(r, 1), m.LEFT, buff=0.3) for r in range(1, mm + 1)])
        cols = m.VGroup(*[Slip(c, pcolor(c, n)).next_to(board.cell(1, c), m.UP, buff=0.22) for c in range(1, mm + 1)])
        rl = T("drawers", 22, DIM).next_to(rows, m.LEFT, buff=0.15)
        cl = T("slips", 22, DIM).next_to(cols, m.UP, buff=0.12)
        slip4 = Slip(4, pcolor(4, n)).next_to(cols, m.RIGHT, buff=0.5).set_opacity(0.35)
        s4x = T("no column", 20, DIM).next_to(slip4, m.UP, buff=0.08)
        E = lambda r, c: board.entry(r, c)
        diag = m.VGroup(*[E(i, i) for i in range(1, mm + 1)])
        upper = m.VGroup(*[E(r, c) for r in range(1, mm + 1) for c in range(1, mm + 1) if r < c])
        lower = m.VGroup(*[E(r, c) for r in range(1, mm + 1) for c in range(1, mm + 1) if r > c])

        self.line(0,
                  ("We can now price any failing draw", self.wb_peek(2, [1, 2], hold=2.2)),
                  ("let's put a failing draw in a table", m.Create(board.squares)),
                  ("rows are the first three drawers", m.AnimationGroup(m.FadeIn(rows), m.FadeIn(rl))),
                  ("columns are their slips", m.AnimationGroup(m.FadeIn(cols), m.FadeIn(cl))),
                  ("Slip four never moves", m.AnimationGroup(m.FadeIn(slip4), m.FadeIn(s4x))))

        def mark(r: int, c: int, color: str = GOLD, B: Board = board, rad: float = 0.4) -> m.Circle:
            return m.Circle(radius=rad, color=color, stroke_width=6).move_to(B.cell(r, c)).set_z_index(5)
        rule0 = T("mark (i, c): person i takes slip c", 26, FG).move_to([RX, 2.7, 0])
        self.line(1,
                  ("A draw puts a mark in a cell", m.FadeIn(rule0)),
                  ("On the diagonal", m.LaggedStart(*[m.Indicate(board.cell(i, i), color=RED) for i in range(1, mm + 1)], lag_ratio=0.2)),
                  ("those cells get a zero", m.LaggedStart(*[m.Write(d) for d in diag], lag_ratio=0.3)))

        def band_row(r: int) -> m.Rectangle:
            g = m.VGroup(*[board.cell(r, c) for c in range(1, mm + 1)])
            return m.Rectangle(width=g.width, height=g.height * 0.9, fill_color=FAINT, fill_opacity=0.75, stroke_width=0).move_to(g)

        def band_col(c: int) -> m.Rectangle:
            g = m.VGroup(*[board.cell(r, c) for r in range(1, mm + 1)])
            return m.Rectangle(width=g.width * 0.9, height=g.height, fill_color=FAINT, fill_opacity=0.75, stroke_width=0).move_to(g)

        tau = (3, 1, 2)
        draw = [(1, 3), (2, 1), (3, 2)]
        marks = [mark(r, c) for r, c in draw]
        hdr = two_line(tau, 32, n=n).move_to([RX, 1.5, 0])
        b1, b2, b3, b4 = band_row(1), band_col(3), band_row(2), band_col(1)
        self.line(2,
                  ("Let's walk through a draw", m.FadeIn(hdr)),
                  ("Person one takes slip three", m.AnimationGroup(m.Create(marks[0]), m.Indicate(rows[0], color=GOLD))),
                  ("we cross out their row", m.FadeIn(b1)),
                  ("we cross out its column", m.AnimationGroup(m.FadeIn(b2), cols[2].animate.set_opacity(0.3))))
        self.line(3,
                  ("what's still open in their row", m.Indicate(m.VGroup(board.cell(2, 1), board.cell(2, 2)), color=pcolor(2, n))),
                  ("Their own cell is a zero", m.Indicate(E(2, 2), color=RED, scale_factor=1.4)),
                  ("they take slip one", m.Create(marks[1])),
                  ("Cross out that row and that column", m.AnimationGroup(m.FadeIn(b3), m.FadeIn(b4), cols[0].animate.set_opacity(0.3))),
                  ("one open cell: slip two", m.AnimationGroup(m.Create(marks[2]), m.Indicate(board.cell(3, 2), color=GOLD))))

        pick_def = T("a pick: one cell in every row\nand every column", 28, GOLD).move_to([RX, 0.0, 0])
        self.line(4,
                  ("One mark in every row", m.AnimationGroup(*[m.FadeOut(x) for x in (b1, b2, b3, b4)], *[c_.animate.set_opacity(1) for c_ in cols])),
                  ("we'll call a pick", m.FadeIn(pick_def)))

        both = m.VGroup(M(r"\text{failing draw} \;\Longleftrightarrow\; \text{pick}", 34, GOLD), T("off the zeros", 26, RED)).arrange(m.DOWN, buff=0.15).move_to([RX, -1.6, 0])
        self.line(5,
                  ("Every failing draw is a pick", m.FadeIn(both[0])),
                  ("as long as it stays off the zeros", m.AnimationGroup(m.FadeIn(both[1]), m.Indicate(diag, color=RED))))
        self.play(m.FadeOut(m.VGroup(both, rule0, pick_def)), hdr.animate.move_to([RX, 2.7, 0]), run_time=0.6)

        # ---------------------------------------------------------------- the same draw three ways
        TL_Y = 0.75
        tl = pick_timeline(tau, n, RX, TL_Y, 4.2, 0.42)
        three = T("three views of one draw", 24, DIM).move_to([RX, 3.55, 0])
        fwd_cell = m.SurroundingRectangle(board.cell(1, 3), color=FG, buff=-0.05, stroke_width=5)
        back_cells = m.VGroup(*[m.SurroundingRectangle(board.cell(r, c), color=BONUS, buff=-0.05, stroke_width=5) for r, c in ((2, 1), (3, 2))])
        self.line(6,
                  ("Here's the same draw three ways", m.FadeIn(three)),
                  ("As arrows in time", m.AnimationGroup(m.FadeIn(tl.ppl), m.Create(tl.fwd), m.Create(tl.back))),
                  ("As two rows", m.Indicate(hdr, color=GOLD)),
                  ("And as a pick in the table", m.Indicate(m.VGroup(*marks), color=GOLD)),
                  ("An arrow pointing forward lands above the diagonal", m.AnimationGroup(m.Indicate(tl.fwd, color=FG), m.Create(fwd_cell))),
                  ("An arrow pointing back lands below it", m.AnimationGroup(m.Indicate(tl.back, color=BONUS), m.Create(back_cells))))

        r_up = M(r"\text{forward } (i < c):\;\; 1", 32, FG)
        r_lo = m.VGroup(M(r"\text{back } (i > c):", 32, BONUS), M(r"1 + \frac{1}{n-c}", 32, BONUS)).arrange(m.RIGHT, buff=0.25)
        rules = m.VGroup(r_up, r_lo).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.25).move_to([RX, -1.35, 0])
        a_lab = M("A", 60, GOLD).move_to(board.cell(1, 1).get_center() + np.array([-1.35, 1.3, 0]))
        self.line(7,
                  ("Above the diagonal", m.AnimationGroup(m.FadeIn(r_up), m.FadeOut(fwd_cell))),
                  ("Put a one", m.LaggedStart(*[m.Write(u) for u in upper], lag_ratio=0.3)))
        # round 12: the bonus is result 2 of the whiteboard; it comes down from there
        self.line(8,
                  ("Below the diagonal", m.AnimationGroup(m.FadeIn(r_lo[0]), m.FadeOut(back_cells))),
                  ("That's the result we just showed", self.wb_peek(2, [2], take={(2, 1): r_lo[1]})))
        self.line(9,
                  ("Put that bonus in every cell below the diagonal", m.LaggedStart(*[m.Write(l_) for l_ in lower], lag_ratio=0.3)),
                  ("let's call this table A", m.FadeIn(a_lab, scale=1.3)))

        f1 = m.VGroup(M(r"\mathbb{P}(\text{draw}) =", 38), M(r"\frac{1}{n!}", 38, GOLD), M(r"\times \text{bonuses}", 38, BONUS)).arrange(m.RIGHT, buff=0.15).move_to([RX, -2.95, 0])
        f2 = m.VGroup(M(r"n!", 38, GOLD), M(r"\,\mathbb{P}(\text{draw}) =", 38), M(r"\text{bonuses}", 38, BONUS)).arrange(m.RIGHT, buff=0.12).move_to([RX, -2.95, 0])
        f2_box = m.SurroundingRectangle(f2, buff=0.15, corner_radius=0.1, color=GOLD, stroke_width=3)
        self.line(10,
                  ("We just saw that", m.Write(f1)),
                  ("Move the one over n factorial to the other side", m.AnimationGroup(
                      m.Transform(f1[1], f2[0], path_arc=-2.2), m.Transform(f1[0], f2[1]), m.Transform(f1[2], f2[2]))),
                  ("simply the product of the bonuses", m.Create(f2_box)))

        p2 = M(r"1 \cdot \tfrac43 \cdot \tfrac32 = 2 \;\Rightarrow\; \tfrac{2}{24} = \tfrac{1}{12}", 36, GOLD).move_to([RX, -1.35, 0])
        self.line(11,
                  ("the numbers in the marked cells", m.AnimationGroup(m.FadeOut(rules), m.Indicate(m.VGroup(*[E(r, c) for r, c in draw]), color=GOLD))),
                  ("Our draw gives", m.FadeIn(p2)),
                  ("one twelfth", m.Circumscribe(p2, color=GOLD)))
        self.play(m.FadeOut(m.VGroup(p2, f1, f2_box, three)), *[m.FadeOut(x) for x in marks], run_time=0.5)

        # ---------------------------------------------------------------- live: every pick, n = 4
        prod_y, tot_y = -1.45, -2.65
        tot_lab = T("running total", 22, DIM).move_to([RX - 1.6, tot_y + 0.55, 0])
        total_m = M("0", 44, GOLD).move_to([RX, tot_y, 0])
        arrows = pick_arrows(tau, tl.ppl)
        self.remove(tl.fwd, tl.back)
        self.add(arrows)
        live_marks = m.VGroup(*[mark(r, c) for r, c in draw])
        self.add(live_marks)
        self.remove(*marks)
        prod_m = M(r"0 \cdot 0 \cdot 0 = 0", 36, RED).move_to([RX, prod_y, 0]).set_opacity(0)
        running = Fraction(0)
        anims = []
        for pm in permutations(range(1, mm + 1)):
            cells = [(r, pm[r - 1]) for r in range(1, mm + 1)]
            v = Fraction(1)
            for r, c in cells:
                v *= a_val(n, r, c)
            running += v
            ptex = r" \cdot ".join(a_tex(n, r, c)[0] for r, c in cells) + " = " + ftex(v)
            anims.append(m.AnimationGroup(
                m.Transform(live_marks, m.VGroup(*[mark(r, c, RED if r == c else GOLD) for r, c in cells])),
                m.Transform(arrows, pick_arrows(pm, tl.ppl)),
                m.Transform(hdr, two_line(pm, 32, n=n).move_to([RX, 2.7, 0])),
                m.Transform(prod_m, M(ptex, 36, GOLD if v else RED).move_to([RX, prod_y, 0])),
                m.Transform(total_m, M(ftex(running), 44, GOLD).move_to([RX, tot_y, 0])), run_time=0.9))
            anims.append(m.Wait(0.9 if v else 0.5))
        assert running == Fraction(10, 3)
        self.line(12,
                  ("run through every pick, and keep a running total", m.AnimationGroup(m.FadeIn(tot_lab), m.FadeIn(total_m), m.FadeIn(prod_m))),
                  ("Each pick lights up its cells", m.Succession(*anims)),
                  ("The total is ten thirds", m.Circumscribe(total_m, color=GOLD)))
        self.clear_all()

        # ---------------------------------------------------------------- live: n = 5, fast
        n5, m5 = 5, 4
        B5 = Board(m5, cell=0.95, entries=lambda r, c: a_tex(n5, r, c), entry_size=34).move_to([-2.6, -0.3, 0])
        rows5 = m.VGroup(*[Bean(r, pcolor(r, n5), scale=0.36).next_to(B5.cell(r, 1), m.LEFT, buff=0.2) for r in range(1, m5 + 1)])
        cols5 = m.VGroup(*[Slip(c, pcolor(c, n5), w=0.5, h=0.34, size=20).next_to(B5.cell(1, c), m.UP, buff=0.15) for c in range(1, m5 + 1)])
        cap5 = T("five people: 24 picks", 28, DIM).move_to([RX, 2.9, 0])
        ppl5 = m.VGroup(*[Bean(i, pcolor(i, n5), scale=0.36) for i in range(1, m5 + 1)]).arrange(m.RIGHT, buff=0.8).move_to([RX, 0.9, 0])
        arr5 = pick_arrows((1, 2, 3, 4), ppl5, stroke=3)
        hdr5 = two_line((1, 2, 3, 4), 30, n=n5).move_to([RX, 2.1, 0])
        cnt = T("off the zeros: 0", 24, DIM).move_to([RX, -0.6, 0])
        tot5_lab = T("running total", 22, DIM).move_to([RX - 1.6, -1.15, 0])
        tot5 = M("0", 44, GOLD).move_to([RX, -1.7, 0])
        mk5 = m.VGroup(*[mark(r, r, RED, B=B5, rad=0.32) for r in range(1, m5 + 1)])
        run5, nz, anims5 = Fraction(0), 0, []
        for pm in permutations(range(1, m5 + 1)):
            cells = [(r, pm[r - 1]) for r in range(1, m5 + 1)]
            v = Fraction(1)
            for r, c in cells:
                v *= a_val(n5, r, c)
            run5 += v
            nz += v != 0
            anims5.append(m.AnimationGroup(
                m.Transform(mk5, m.VGroup(*[mark(r, c, RED if r == c else GOLD, B=B5, rad=0.32) for r, c in cells])),
                m.Transform(arr5, pick_arrows(pm, ppl5, stroke=3)),
                m.Transform(hdr5, two_line(pm, 30, n=n5).move_to([RX, 2.1, 0])),
                m.Transform(cnt, T(f"off the zeros: {nz}", 24, GOLD if v else DIM).move_to([RX, -0.6, 0])),
                m.Transform(tot5, M(ftex(run5), 44, GOLD).move_to([RX, -1.7, 0])), run_time=0.34))
        assert run5 == Fraction(95, 6) and nz == 9
        div = M(r"\frac{95/6}{5!} = \frac{19}{144} = p_5", 44, GOLD).move_to([RX, -3.0, 0])
        self.line(13,
                  ("With five people", m.AnimationGroup(m.FadeIn(B5), m.FadeIn(rows5), m.FadeIn(cols5), m.FadeIn(cap5), m.FadeIn(ppl5),
                                                        m.FadeIn(arr5), m.FadeIn(mk5), m.FadeIn(hdr5), m.FadeIn(cnt), m.FadeIn(tot5_lab), m.FadeIn(tot5))),
                  ("twenty-four picks", m.Succession(*anims5)),
                  ("Divide by five factorial", m.Write(div)))
        self.clear_all()

        # ---------------------------------------------------------------- the permanent
        perm = M(r"\operatorname{perm} M = \sum_{\text{picks}} \; \prod_{\text{picked cells}} M", 52).move_to([0, 1.6, 0])
        det = m.MathTex(r"\det M = \sum_{\text{picks}}", r"\pm", r"\prod_{\text{picked cells}} M", font_size=44, color=DIM).next_to(perm, m.DOWN, buff=0.7)
        sgn_x = m.Cross(det[1], stroke_color=RED, stroke_width=5)
        self.line(14,
                  ("the permanent of the table", m.Write(perm)),
                  ("the determinant's sign-less sibling", m.FadeIn(det, shift=0.2 * m.UP)),
                  ("without the pluses and minuses", m.Create(sgn_x)))
        res = M(r"p_n = \frac{\operatorname{perm} A}{n!}", 64, GOLD).move_to([0, -1.6, 0])
        exq = M(r"n = 4:\quad \operatorname{perm} A = \tfrac43 + 2 = \tfrac{10}{3}, \qquad \frac{10/3}{24} = \frac{5}{36}\;\checkmark", 40).to_edge(m.DOWN, buff=0.4)
        self.line(15,
                  ("So p sub n is the permanent", m.AnimationGroup(m.FadeOut(m.VGroup(det, sgn_x)), m.Write(res))),
                  ("For four people", m.FadeIn(exq, shift=0.2 * m.UP)),
                  ("That goes on the whiteboard", self.wb_add(3, source=res)))
        res_box = m.SurroundingRectangle(res, buff=0.25, corner_radius=0.12, color=GOLD, stroke_width=3)
        stop_q = T("can we stop here?", 34, FG).next_to(res_box, m.RIGHT, buff=0.5)
        self.line(16,
                  ("That's an exact formula for every n", m.AnimationGroup(m.FadeOut(m.VGroup(perm, exq)), m.Create(res_box))),
                  ("can we stop here", m.FadeIn(stop_q)))
        self.play(m.FadeOut(stop_q), m.VGroup(res, res_box).animate.to_edge(m.UP, buff=0.5), run_time=0.7)
        bad = m.VGroup(T("the catch", 36, RED), T("permanents are hard:\n#P-hard in general\n(Valiant, 1979)", 30, FG)).arrange(m.DOWN, buff=0.25).move_to([0, 0.2, 0])
        self.line(17,
                  ("The catch", m.FadeIn(bad, shift=0.2 * m.UP)),
                  ("all break", m.Indicate(bad[1], color=RED)))
        shape = Board(4, cell=0.8, entries=lambda r, c: ("0", RED) if r == c else (("1", FG) if r < c else (r"\star", BONUS)), entry_size=40)
        shape.move_to([0, -1.6, 0])
        self.line(18, ("special shape", m.AnimationGroup(m.FadeOut(bad), m.FadeIn(shape, scale=0.8))))
        self.wait(0.6)
        self.clear_all()
