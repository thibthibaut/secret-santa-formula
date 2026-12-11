from common import *
import data

STIR = r"\left[ \begin{matrix} n \\ r+1 \end{matrix} \right]"


def curve(ax: m.Axes, fn, x0: float, x1: float, color: str, samples: int = 400, ylo: float = -9, yhi: float = 9,
          width: float = 4) -> m.VMobject:
    xs = np.linspace(x0, x1, samples)
    ys = np.clip(fn(xs), ylo, yhi)
    v = m.VMobject(stroke_color=color, stroke_width=width)
    v.set_points_smoothly([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return v


def area(ax: m.Axes, fn, x0: float, x1: float, positive: bool, color: str, samples: int = 400) -> m.VGroup:
    """Filled regions between the graph and the x-axis where fn has the given sign."""
    xs = np.linspace(x0, x1, samples)
    ys = fn(xs)
    out = m.VGroup()
    run: list[tuple[float, float]] = []
    def flush() -> None:
        if len(run) >= 2:
            pts = [ax.c2p(run[0][0], 0)] + [ax.c2p(x, y) for x, y in run] + [ax.c2p(run[-1][0], 0)]
            out.add(m.Polygon(*pts, fill_color=color, fill_opacity=0.45, stroke_width=0))
    for x, y in zip(xs, ys):
        if (y >= 0) == positive:
            run.append((x, y))
        else:
            flush()
            run = []
    flush()
    return out


class Ch08Integral(Chapter):
    """Round 11: a 30-second tour of the other forms (e_r, the integral, Stirling)."""
    chapter = 8

    def construct(self) -> None:
        # round 11: no card, this chapter continues the previous one
        thm = wb_formula(6, 44).to_edge(m.UP, buff=0.35)
        er = M(r"S_r = e_r\Bigl(1, \tfrac12, \dots, \tfrac{1}{n-1}\Bigr)\quad \text{(elementary symmetric polynomial)}", 32, FG).move_to([0, 2.0, 0])
        self.line(0, ("the same formula has other faces", self.wb_peek(6, [6], take={6: thm})))
        self.line(1, ("an elementary symmetric polynomial", m.Write(er)))

        integ = M(r"p_n = \int_0^1 \prod_{j=1}^{n-1} \Bigl(1 - \frac{j+1}{j}\,x\Bigr)\, dx", 44, GOLD).move_to([-3.3, 0.0, 0])
        ax5 = m.Axes(x_range=[0, 1, 0.5], y_range=[-0.2, 1.0, 0.5], x_length=4.8, y_length=2.7,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False}).move_to([3.7, -0.15, 0])
        f5 = lambda x: data.f(5, np.asarray(x, dtype=float))
        g5 = curve(ax5, f5, 0, 1, BLUE, samples=500)
        pos5 = area(ax5, f5, 0, 1, True, BLUE, samples=500)
        neg5 = area(ax5, f5, 0, 1, False, RED, samples=500)
        val = M(r"n = 5:\ \text{area} = \tfrac{19}{144}", 30, BLUE).next_to(ax5, m.DOWN, buff=0.2)
        self.line(2,
                  ("turns the factorials into an area", m.Write(integ)),
                  ("a product of straight lines", m.AnimationGroup(m.Create(ax5), m.Create(g5, run_time=1.6))),
                  ("For five people", m.AnimationGroup(m.FadeIn(pos5), m.FadeIn(neg5), m.FadeIn(val))))

        stir = m.VGroup(M(r"S_r = \frac{1}{(n-1)!}" + STIR, 34, FG),
                        M(r"p_n = \frac{1}{n!} \sum_{r=0}^{n-1} (-1)^r \, " + STIR + r"\Big/ \binom{n-1}{r}", 38, GOLD)
                        ).arrange(m.RIGHT, buff=0.9).move_to([0, -2.85, 0])
        self.line(3,
                  ("hides the Stirling numbers", m.FadeIn(stir[0])),
                  ("a third version, in whole numbers", m.Write(stir[1])))
        self.wait(0.6)
        self.clear_all()
