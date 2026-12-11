"""Shared look and building blocks for every chapter scene."""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np

import manimgx as m

from narration import N
from voice_select import VOICE

# ---------------------------------------------------------------- look
BG = "#12141C"
FG = "#ECE8E1"
DIM = "#6B7080"
FAINT = "#3A3F4E"
PAPER = "#F4ECD8"
PAPER_EDGE = "#C9BFA6"
INK = "#23252F"
RED = "#FF6B6B"
TEAL = "#4FD1C5"
GOLD = "#F5C451"
GREEN = "#7BD88F"
BLUE = "#6FA8FF"
ORANGE = "#FFA45B"
PURPLE = "#C39BD3"
PINK = "#FF8FB1"
BONUS = "#F15BFF"  # the one color for bonuses (chips, backward arrows, below-diagonal cells)

# Participants are the banana racers (assets/racer_k.png, cut by make_racers.py).
# The last person (slip n) is always the yellow racer, so GOLD-ish; the others follow
# RACER_ORDER. A person's color (slips, bars, dots) is their racer's body color.
import json as _json
import pathlib as _pathlib

ASSETS = _pathlib.Path(__file__).resolve().parent.parent / "assets"
RACERS = {int(k): v for k, v in _json.loads((ASSETS / "racers.json").read_text()).items()}
LAST_RACER = 1
RACER_ORDER = [2, 6, 8, 5, 4, 7, 3]
PEOPLE = [RACERS[k]["color"] for k in RACER_ORDER]
GOLD = RACERS[LAST_RACER]["color"]
COLOR_TO_RACER = {RACERS[k]["color"]: k for k in RACERS}
NAMES = ["Ana", "Ben", "Chloé", "Dev", "Eli"]

m.config.background_color = BG


def pcolor(i: int, n: int) -> str:
    """Color of person i (1-based) among n; person n is the yellow racer."""
    return GOLD if i == n else PEOPLE[(i - 1) % len(PEOPLE)]


def T(s: str, size: float = 36, color: str = FG, **kw) -> m.Text:
    return m.Text(s, font_size=size, color=color, **kw)  # default: New Computer Modern (LaTeX)


def M(s: str, size: float = 44, color: str = FG, **kw) -> m.MathTex:
    return m.MathTex(s, font_size=size, color=color, **kw)


# ---------------------------------------------------------------- characters
class Racer(m.VGroup):
    """A banana racer (original art supplied for the video) with a blank number plate on
    which `label` is printed. Keeps the interface of the earlier figure: .body, .head,
    .eyes, .mouth, .badge, .sad_mouth()."""

    HEIGHT = 1.9

    def __init__(self, label: str | int = "", color: str = PEOPLE[0], scale: float = 1.0,
                 name: str | None = None) -> None:
        k = COLOR_TO_RACER.get(color, LAST_RACER if color == GOLD else RACER_ORDER[0])
        info = RACERS[k]
        img = m.ImageMobject(str(ASSETS / f"racer_{k}.png"))
        img.scale_to_fit_height(self.HEIGHT)
        W, H = img.width, img.height
        ul = img.get_center() + np.array([-W / 2, H / 2, 0])

        def at(fx: float, fy: float) -> np.ndarray:
            return ul + np.array([fx * W, -fy * H, 0])
        body = m.Rectangle(width=W * 0.8, height=H * 0.62, stroke_width=0, fill_opacity=0).move_to(at(0.5, 0.62))
        head = m.Rectangle(width=W * 0.75, height=H * 0.2, stroke_width=0, fill_opacity=0).move_to(at(*info["eyes"]))
        eyes = m.VGroup(m.Dot(at(*info["eyes"]), radius=0.01).set_opacity(0))
        mouth = m.Dot(at(info["eyes"][0], info["eyes"][1] + 0.1), radius=0.01).set_opacity(0)
        pw, ph = info["plate_size"]
        badge = T(str(label), 30, INK, weight=m.BOLD)
        badge.scale_to_fit_height(ph * H * 0.8)
        if badge.width > pw * W * 0.88:
            badge.scale_to_fit_width(pw * W * 0.88)
        badge.move_to(at(*info["plate"])).rotate(-0.08)
        super().__init__(img, body, head, eyes, mouth, badge)
        self.img, self.body, self.head, self.eyes, self.mouth, self.badge = img, body, head, eyes, mouth, badge
        self.color_ = info["color"]
        self.name = None
        if name:
            self.name = T(name, 26, info["color"]).next_to(img, m.DOWN, buff=0.1)
            self.add(self.name)
        self.scale(scale)

    def sad_mouth(self) -> m.VGroup:
        """A little rain cloud over the racer's head (the racers have no mouths)."""
        s = self.img.height / self.HEIGHT
        cloud = m.VGroup(*[m.Circle(radius=r * s, fill_color="#8A90A0", fill_opacity=1, stroke_width=0).shift(np.array([dx, dy, 0]) * s)
                           for r, dx, dy in ((0.12, -0.12, 0), (0.16, 0.04, 0.05), (0.11, 0.2, -0.01))])
        drops = m.VGroup(*[m.Line(np.array([dx, -0.14, 0]) * s, np.array([dx - 0.03, -0.27, 0]) * s, color="#6FA8FF", stroke_width=3)
                           for dx in (-0.1, 0.04, 0.18)])
        g = m.VGroup(cloud, drops)
        g.next_to(self.img, m.UP, buff=0.02).shift(0.15 * s * m.RIGHT)
        return g


Bean = Racer  # the chapters were written against this name


class Slip(m.VGroup):
    """A paper slip carrying a name or number in its owner's color."""

    def __init__(self, label: str | int, color: str, w: float = 0.62, h: float = 0.42,
                 size: float = 24) -> None:
        paper = m.RoundedRectangle(width=w, height=h, corner_radius=0.05, fill_color=PAPER,
                                   fill_opacity=1, stroke_color=PAPER_EDGE, stroke_width=1.5)
        band = m.Rectangle(width=0.1 * w / 0.62, height=h * 0.86, fill_color=color, fill_opacity=1,
                           stroke_width=0)
        band.move_to(paper.get_left() + np.array([0.09 * w / 0.62, 0, 0]))
        txt = T(str(label), size, INK, weight=m.BOLD).move_to(paper.get_center() + np.array([0.04 * w / 0.62, 0, 0]))
        super().__init__(paper, band, txt)
        self.paper, self.band, self.txt = paper, band, txt


class FoldedSlip(m.VGroup):
    def __init__(self, w: float = 0.5, h: float = 0.32) -> None:
        paper = m.RoundedRectangle(width=w, height=h, corner_radius=0.04, fill_color=PAPER,
                                   fill_opacity=1, stroke_color=PAPER_EDGE, stroke_width=1.5)
        fold = m.Line(paper.get_top(), paper.get_bottom(), color=PAPER_EDGE, stroke_width=1.5)
        super().__init__(paper, fold)


class Hat(m.VGroup):
    """A top hat lying upside down, opening up, like a bowl: the slips go in and come out
    through the opening where the head goes (round 12; it used to stand the right way up).
    Drawn bottom to top: the crown's flat top (now the bottom), the crown, the red band
    just under the brim, the brim seen in perspective, and the dark opening inside it."""

    def __init__(self, scale: float = 1.0) -> None:
        body_col, edge_col = "#2B2F3D", "#4A5066"
        crown = m.Polygon([-0.6, 0, 0], [0.6, 0, 0], [0.7, 1.3, 0], [-0.7, 1.3, 0],
                          fill_color=body_col, fill_opacity=1, stroke_color=edge_col, stroke_width=2)
        base = m.Ellipse(width=1.2, height=0.2, fill_color=body_col, fill_opacity=1,
                         stroke_color=edge_col, stroke_width=2).move_to([0, 0, 0])
        band = m.Polygon([-0.665, 0.85, 0], [0.665, 0.85, 0], [0.69, 1.12, 0], [-0.69, 1.12, 0],
                         fill_color="#B5403F", fill_opacity=1, stroke_width=0)
        brim = m.Ellipse(width=2.15, height=0.5, fill_color="#353A4B", fill_opacity=1,
                         stroke_color=edge_col, stroke_width=2).move_to([0, 1.3, 0])
        rim = m.Ellipse(width=1.36, height=0.28, fill_color="#0B0C10", fill_opacity=1,
                        stroke_color=edge_col, stroke_width=2).move_to([0, 1.32, 0])
        super().__init__(base, crown, band, brim, rim)
        self.rim = rim
        self.mouth_point = rim.get_center()
        self.scale(scale)

    @property
    def opening(self) -> np.ndarray:
        """The center of the opening (top): slips enter and leave here."""
        return self.rim.get_center()


def rook(size: float = 0.42, color: str = FG) -> m.VGroup:
    """An original flat rook (castle) glyph."""
    s = size
    pts = [(-0.38, -0.5), (0.38, -0.5), (0.38, -0.36), (0.26, -0.3), (0.2, 0.18),
           (0.32, 0.24), (0.32, 0.5), (0.18, 0.5), (0.18, 0.38), (0.06, 0.38), (0.06, 0.5),
           (-0.06, 0.5), (-0.06, 0.38), (-0.18, 0.38), (-0.18, 0.5), (-0.32, 0.5),
           (-0.32, 0.24), (-0.2, 0.18), (-0.26, -0.3), (-0.38, -0.36)]
    body = m.Polygon(*[[x * s, y * s, 0] for x, y in pts], fill_color=color, fill_opacity=1,
                     stroke_color=BG, stroke_width=1.5)
    return m.VGroup(body)


# ---------------------------------------------------------------- text animations
_FadeIn = m.FadeIn
_TEXTY = (m.Text, m.MathTex, m.Tex, m.SingleStringMathTex, m.Typst, m.MathTypst)


def _is_texty(mob: m.Mobject) -> bool:
    if isinstance(mob, _TEXTY):
        return True
    subs = getattr(mob, "submobjects", [])
    return type(mob) in (m.VGroup, m.Group) and bool(subs) and all(_is_texty(x) for x in subs)


def _fade_in_or_write(mob: m.Mobject, *args, **kwargs) -> m.Animation:
    """Text and formulas appear by being written, as in classic math explainers;
    everything else fades in."""
    if _is_texty(mob):
        kw = {k: v for k, v in kwargs.items() if k in ("run_time", "rate_func")}
        return m.Write(mob, **kw)
    return _FadeIn(mob, *args, **kwargs)


m.FadeIn = _fade_in_or_write


# ---------------------------------------------------------------- narration
def say(scene: m.Scene, line: str, *marks: tuple[str, m.Animation]) -> m.Speech:
    """Speak `line`, starting each animation at the first occurrence of its words (searched
    after the previous mark). The spoken text is exactly `line`."""
    out, at = [], 0
    for words, _ in marks:
        i = line.find(words, at)
        if i < 0:
            raise ValueError(f"{words!r} not found after {at} in {line!r}")
        out.append(line[at:i])
        out.append(f"[{words}]")
        at = i + len(words)
    out.append(line[at:])
    anims = _defer_early(scene, line, marks)
    return scene.say("".join(out), *anims)


STALE_LOG: list[str] = []


def _op(x) -> float:
    try:
        return float(np.max(x))
    except Exception:
        return 1.0


def _defer_early(scene: m.Scene, line: str, marks: Sequence[tuple[str, m.Animation]]) -> list[m.Animation]:
    """Round 12, the cause of the flashes Thibaut saw: when a line starts, ManimGX brings
    into the scene every mobject that a non-introducing animation of the line acts on
    (`.animate`, Indicate, a Transform's source, a TransformFromCopy's copy…), even when
    that animation's mark comes later (Scene._bring). This mirrors Scene._bring and, for
    each mark that would bring something early, first plays a FadeIn with a constant rate
    (an introducer that never changes the look; `m.Add` does not defer), so
    they join the scene at their mark instead of flashing at the start of the line."""
    from manimgx.animation.timeline import AnimationGroup, _held, _lacks
    from manimgx.animation.transform import Transform
    members = list(scene.get_mobject_family_members())
    promised: set[int] = set()

    def visit(anim: m.Animation, words: str, k: int, early: list) -> None:
        if isinstance(anim, AnimationGroup):
            for part in anim.animations:
                visit(part, words, k, early)
        elif anim.is_introducer():
            promised.update(id(x) for x in _held(anim.mobject))
        else:
            for mob in _held(anim.mobject):
                if id(mob) not in promised and _lacks(mob, members):
                    have = {id(x) for x in members}
                    shown = [x for x in mob.get_family() if x.has_points() and id(x) not in have
                             and (_op(x.get_fill_opacity()) > 0 or _op(x.get_stroke_opacity()) > 0)]
                    early.append(mob)
                    promised.add(id(mob))
                    if shown and (k > 0 or line.find(words) > 0):
                        msg = f"DEFERRED {type(scene).__name__} {line[:40]!r} mark {words!r}: {type(anim).__name__} on {type(mob).__name__}"
                        STALE_LOG.append(msg)
                        print(msg, flush=True)
            if isinstance(anim, Transform) and anim.replace_mobject_with_target_in_scene and anim.target_mobject is not None:
                promised.add(id(anim.target_mobject))
    out = []
    for k, (words, anim) in enumerate(marks):
        early: list = []
        visit(anim, words, k, early)
        if early:  # a zero-length FadeIn that never changes the look (rate 1): an introducer
            guard = m.AnimationGroup(*[_FadeIn(x, run_time=0.001, rate_func=_ONE) for x in early])
            anim = m.Succession(guard, anim)
        out.append(anim)
    return out


def _ONE(t: float) -> float:
    return 1.0


class Chapter(m.Scene):
    voice = VOICE
    chapter: int = 0
    title: str = ""

    pause_after_line: float = 0.3

    def line(self, k: int, *marks: tuple[str, m.Animation]) -> m.Speech:
        sp = say(self, N[self.chapter][k], *marks)
        if self.pause_after_line:
            self.wait(self.pause_after_line)
        return sp

    def chapter_card(self, number: str, title: str) -> None:
        num = T(number, 26, DIM)
        ttl = T(title, 52, FG)
        g = m.VGroup(num, ttl).arrange(m.DOWN, buff=0.25)
        bar = m.Line(m.LEFT * 1.2, m.RIGHT * 1.2, color=GOLD, stroke_width=3).next_to(g, m.DOWN, buff=0.3)
        self.play(m.FadeIn(num, shift=0.2 * m.UP), m.Write(ttl), m.Create(bar), run_time=1.4)
        self.wait(0.8)
        self.play(m.FadeOut(m.VGroup(num, ttl, bar)), run_time=0.6)

    def clear_all(self, run_time: float = 0.7) -> None:
        if self.mobjects:
            self.play(*[m.FadeOut(x) for x in self.mobjects], run_time=run_time)

    # -- the whiteboard of results (round 9): slides up over the scene, then away
    # Round 12: the board stays up long enough to be read (Thibaut: "shown too briefly"):
    # at least 3.5 s of stillness, plus a little more per result on it.
    @staticmethod
    def wb_hold(k: int, hold: float | None) -> float:
        base = 3.2 + 0.35 * k
        return base if hold is None else max(hold, base)

    def wb_add(self, k: int, source: m.Mobject | None = None, hold: float | None = None) -> m.Animation:
        """Show the whiteboard with results 1..k-1, write result k (morphing from a copy of
        `source`, if given, a mobject on screen), hold, slide away. The copy joins the scene
        only as the board is up (round 12: it used to show at the start of the line)."""
        wb = whiteboard(k)
        old = m.VGroup(wb.shade, wb.frame, *[wb.items[j] for j in range(1, k)])
        new = wb.items[k]
        ring = m.SurroundingRectangle(new, color=GOLD, buff=0.08, corner_radius=0.08, stroke_width=3).set_z_index(WB_Z + 2)
        if source is not None:
            cp = source.copy().set_z_index(WB_Z + 3)
            write = m.Succession(_FadeIn(cp, run_time=0.001, rate_func=_ONE), m.ReplacementTransform(cp, new.formula))
        else:
            write = m.Write(new.formula)
        return m.Succession(
            m.FadeIn(old, shift=0.4 * m.UP, run_time=0.8),
            m.AnimationGroup(m.FadeIn(new.head, run_time=0.6), write, m.Create(ring), run_time=1.4),
            m.Wait(self.wb_hold(k, hold)),
            m.AnimationGroup(*[m.FadeOut(x, shift=0.4 * m.DOWN) for x in (old, new.head, new.formula, ring)], run_time=0.7))

    def wb_peek(self, upto: int, ks: Sequence[int], take: dict | None = None,
                hold: float | None = None) -> m.Animation:
        """Show the whiteboard with results 1..upto, ring results `ks`, slide away. With
        `take` {k: target}, a copy of result k's formula flies to `target` (which stays);
        a key (k, j) takes only part j of result k's formula (round 12)."""
        wb = whiteboard(upto)
        rings = m.VGroup(*[m.SurroundingRectangle(wb.items[k], color=GOLD, buff=0.08, corner_radius=0.08, stroke_width=3)
                           for k in ks]).set_z_index(WB_Z + 2)
        out: list[m.Animation] = [m.FadeOut(wb, shift=0.4 * m.DOWN), m.FadeOut(rings, shift=0.4 * m.DOWN)]

        def part(key):
            return wb.items[key[0]].formula[key[1]] if isinstance(key, tuple) else wb.items[key].formula
        # the flying copies join the scene once the board is up, over their identical twin
        # on the board (a FadeIn at a constant rate is an introducer that changes no look)
        copies = {key: part(key).copy().set_z_index(WB_Z + 3) for key in (take or {})}
        for key, target in (take or {}).items():
            out.append(m.ReplacementTransform(copies[key], target))
        show = [_FadeIn(c, run_time=0.001, rate_func=_ONE) for c in copies.values()]
        return m.Succession(
            m.FadeIn(wb, shift=0.4 * m.UP, run_time=0.8),
            m.AnimationGroup(m.Create(rings), *show, run_time=0.6),
            m.Wait(self.wb_hold(upto, hold)),
            m.AnimationGroup(*out, run_time=0.9))


def ponder_card(text: str = "Pause and ponder") -> m.VGroup:
    glass = m.VGroup(
        m.Polygon([-0.16, 0.22, 0], [0.16, 0.22, 0], [0, 0, 0], fill_color=GOLD, fill_opacity=0.9, stroke_width=0),
        m.Polygon([-0.16, -0.22, 0], [0.16, -0.22, 0], [0, 0, 0], fill_color=GOLD, fill_opacity=0.5, stroke_width=0),
    )
    label = T(text, 28, GOLD)
    g = m.VGroup(glass, label).arrange(m.RIGHT, buff=0.2)
    box = m.SurroundingRectangle(g, buff=0.2, corner_radius=0.12, color=GOLD, stroke_width=2)
    return m.VGroup(box, g)


def fraction_tex(num: int, den: int) -> str:
    return rf"\frac{{{num}}}{{{den}}}"


def grid_cells(rows: int, cols: int, size: float = 0.9) -> list[list[m.Square]]:
    cells = []
    for r in range(rows):
        row = []
        for c in range(cols):
            sq = m.Square(side_length=size, stroke_color=FAINT, stroke_width=2)
            sq.move_to([c * size, -r * size, 0])
            row.append(sq)
        cells.append(row)
    return cells


def arrange_people(n: int, width: float = 9.0, y: float = 0.0, scale: float = 0.8,
                   names: Sequence[str] | None = None) -> list[Bean]:
    xs = np.linspace(-width / 2, width / 2, n) if n > 1 else [0.0]
    out = []
    for i in range(1, n + 1):
        b = Bean(i, pcolor(i, n), scale=scale, name=(names[i - 1] if names else None))
        b.move_to([xs[i - 1], y, 0])
        out.append(b)
    return out


def cycle_arrows(centers: Sequence[np.ndarray], radius: float, center: np.ndarray,
                 color: str = FG, gap: float = 0.32, clockwise: bool = False,
                 stroke: float = 4) -> m.VGroup:
    """Arcs along the circle through `centers` (around `center`), from each point to the
    next, with tips; leaves a gap of `gap` (in radians) at both ends."""
    out = m.VGroup()
    k = len(centers)
    for i in range(k):
        a = centers[i] - center
        b = centers[(i + 1) % k] - center
        a0 = np.arctan2(a[1], a[0])
        a1 = np.arctan2(b[1], b[0])
        d = (a1 - a0) % (2 * np.pi)
        if clockwise:
            d = d - 2 * np.pi
        sgn = 1 if d > 0 else -1
        arc = m.Arc(radius=radius, start_angle=a0 + sgn * gap, angle=d - 2 * sgn * gap,
                    arc_center=center, color=color, stroke_width=stroke)
        arc.add_tip(tip_length=0.2, tip_width=0.2)
        out.add(arc)
    return out


def hat_box(slips: Sequence[m.Mobject], label: str = "hat", buff: float = 0.18,
            color: str = DIM) -> m.VGroup:
    """A dashed container labelled 'hat' holding a row of slips (arranged in place)."""
    row = m.VGroup(*slips).arrange(m.RIGHT, buff=buff)
    box = m.DashedVMobject(m.RoundedRectangle(width=row.width + 0.5, height=row.height + 0.45,
                                              corner_radius=0.15, stroke_color=color, stroke_width=2),
                           num_dashes=40)
    box.move_to(row)
    lab = T(label, 20, color).next_to(box, m.UP, buff=0.06, aligned_edge=m.LEFT)
    g = m.VGroup(box, lab, row)
    g.box, g.label, g.row = box, lab, row
    return g


def draw_node(person: int, slip: int, n: int, scale: float = 0.62) -> m.VGroup:
    """'person -> slip' as a small figure, an arrow and a slip."""
    b = Bean(person, pcolor(person, n), scale=scale)
    s = Slip(slip, pcolor(slip, n), w=0.56, h=0.4, size=24)
    ar = m.Arrow(m.ORIGIN, 0.5 * m.RIGHT, buff=0, stroke_width=3, color=FG, tip_length=0.14)
    g = m.VGroup(b, ar, s).arrange(m.RIGHT, buff=0.1)
    g.bean, g.arrow, g.slip = b, ar, s
    return g


def check_mark(ok: bool, size: float = 40) -> m.Text:
    return T("✓", size, GREEN) if ok else T("✗", size + 4, RED)


class Board(m.VGroup):
    """An m x m grid of cells with optional TeX entries; cell(r, c) is 1-based."""

    def __init__(self, size: int, cell: float = 1.0, entries=None, entry_size: float = 36,
                 color_fn=None, stroke: str = FAINT) -> None:
        super().__init__()
        self.size, self.cell_len = size, cell
        self.cells: dict[tuple[int, int], m.Square] = {}
        self.entries: dict[tuple[int, int], m.Mobject] = {}
        sq_group, en_group = m.VGroup(), m.VGroup()
        for r in range(1, size + 1):
            for c in range(1, size + 1):
                sq = m.Square(side_length=cell, stroke_color=stroke, stroke_width=2)
                if color_fn is not None:
                    col, op = color_fn(r, c)
                    sq.set_fill(col, opacity=op)
                sq.move_to([(c - 1) * cell, -(r - 1) * cell, 0])
                self.cells[(r, c)] = sq
                sq_group.add(sq)
                if entries is not None:
                    e = entries(r, c)
                    if e is not None:
                        tex = M(e[0], entry_size, e[1]).move_to(sq)
                        self.entries[(r, c)] = tex
                        en_group.add(tex)
        self.squares, self.texts = sq_group, en_group
        self.add(sq_group, en_group)

    def cell(self, r: int, c: int) -> m.Square:
        return self.cells[(r, c)]

    def entry(self, r: int, c: int) -> m.Mobject:
        return self.entries[(r, c)]


# ---------------------------------------------------------------- pickable slips (round 2)
def pickable(slips: Sequence[m.Mobject], labels: Sequence[int | str], drawer: int | str,
             color: str, dim: float = 0.3) -> m.AnimationGroup:
    """Light the slips `drawer` can actually get (an outline glow in the drawer's color) and
    dim their own slip, with a small red cross under it. Returns one animation; the added
    marks are kept on the animation as `.marks` (a VGroup) for later fading."""
    glows, marks, anims = m.VGroup(), m.VGroup(), []
    for s, lab in zip(slips, labels):
        if str(lab) == str(drawer):
            x = T("✗", 30, RED).move_to(s)
            marks.add(x)
            anims += [s.animate.set_opacity(dim), m.FadeIn(x)]
        else:
            g = m.SurroundingRectangle(s, buff=0.06, corner_radius=0.08, color=color, stroke_width=4)
            glows.add(g)
    anims.append(m.LaggedStart(*[m.Create(g) for g in glows], lag_ratio=0.15))
    marks.add(glows)
    grp = m.AnimationGroup(*anims)
    grp.marks = marks
    return grp


def two_line(tau: Sequence[int], size: float = 26, color: str = FG, n: int | None = None) -> m.VGroup:
    """Two-line notation of a permutation: 1 2 ... k over tau(1) ... tau(k), colored by owner."""
    top, bot = m.VGroup(), m.VGroup()
    k = len(tau)
    for i, t in enumerate(tau, start=1):
        top.add(T(str(i), size, DIM))
        bot.add(T(str(t), size, pcolor(t, n) if n else color, weight=m.BOLD))
    for row in (top, bot):
        row.arrange(m.RIGHT, buff=0.22)
    bot.next_to(top, m.DOWN, buff=0.12)
    for a, b in zip(top, bot):
        b.set_x(a.get_x())
    g = m.VGroup(top, bot)
    g.top, g.bot = top, bot
    return g


def perm_arrows(tau: dict[int, int], centers: dict[int, np.ndarray], color: str = FG,
                stroke: float = 4, shrink: float = 0.45, bend: float = -0.5,
                tip: float = 0.18) -> m.VGroup:
    """Curved arrows i -> tau(i) between people at `centers`. A 2-cycle gets two arcs that
    bend apart (each bends to its own right), so they never overlap."""
    out = m.VGroup()
    for i, j in tau.items():
        a, b = centers[i], centers[j]
        d = (b - a) / np.linalg.norm(b - a)
        two_cycle = tau.get(j) == i
        ang = -0.9 if two_cycle else bend
        out.add(m.CurvedArrow(a + shrink * d, b - shrink * d, angle=ang, color=color,
                              stroke_width=stroke, tip_length=tip))
    return out


def pick_timeline(tau: Sequence[int], n: int, cx: float, y: float, width: float, scale: float,
                  stroke: float = 4) -> m.VGroup:
    """People 1..k on a time line, arrows drawer -> owner of the slip drawn: forward arrows (to a
    later person) above in FG, backward arrows below in BONUS, a red cross over anyone who
    takes their own slip (only in picks that touch the diagonal)."""
    k = len(tau)
    xs = np.linspace(cx - width / 2, cx + width / 2, k)
    ppl = m.VGroup(*[Bean(i, pcolor(i, n), scale=scale).move_to([xs[i - 1], y, 0]) for i in range(1, k + 1)])
    fwd, back, own = m.VGroup(), m.VGroup(), m.VGroup()
    for i, j in enumerate(tau, start=1):
        a, b = ppl[i - 1], ppl[j - 1]
        ang = -0.55 - 0.12 * abs(i - j)
        if j > i:
            fwd.add(m.CurvedArrow(a.get_top() + 0.06 * m.UP + 0.12 * m.RIGHT, b.get_top() + 0.06 * m.UP + 0.12 * m.LEFT,
                                  angle=ang, color=FG, stroke_width=stroke, tip_length=0.15))
        elif j < i:
            back.add(m.CurvedArrow(a.get_bottom() + 0.06 * m.DOWN + 0.12 * m.LEFT, b.get_bottom() + 0.06 * m.DOWN + 0.12 * m.RIGHT,
                                   angle=ang, color=BONUS, stroke_width=stroke + 1, tip_length=0.17))
        else:
            own.add(T("✗", 34, RED).next_to(a, m.UP, buff=0.05))
    g = m.VGroup(ppl, fwd, back, own)
    g.ppl, g.fwd, g.back, g.own, g.xs = ppl, fwd, back, own, xs
    return g


def pick_arrows(tau: Sequence[int], ppl: m.VGroup, stroke: float = 4) -> m.VGroup:
    """One curved arrow per person (same count for every pick, so loops can Transform them):
    forward above in FG, backward below in BONUS, and a small red loop over a person who
    takes their own slip."""
    out = m.VGroup()
    for i, j in enumerate(tau, start=1):
        a, b = ppl[i - 1], ppl[j - 1]
        ang = -0.55 - 0.12 * abs(i - j)
        if j > i:
            out.add(m.CurvedArrow(a.get_top() + 0.06 * m.UP + 0.12 * m.RIGHT, b.get_top() + 0.06 * m.UP + 0.12 * m.LEFT,
                                  angle=ang, color=FG, stroke_width=stroke, tip_length=0.15))
        elif j < i:
            out.add(m.CurvedArrow(a.get_bottom() + 0.06 * m.DOWN + 0.12 * m.LEFT, b.get_bottom() + 0.06 * m.DOWN + 0.12 * m.RIGHT,
                                  angle=ang, color=BONUS, stroke_width=stroke + 1, tip_length=0.17))
        else:
            out.add(m.CurvedArrow(a.get_top() + 0.05 * m.UP + 0.16 * m.LEFT, a.get_top() + 0.05 * m.UP + 0.16 * m.RIGHT,
                                  angle=-4.2, color=RED, stroke_width=stroke, tip_length=0.13))
    return out


# ---------------------------------------------------------------- the whiteboard (round 9)
# The results the video establishes, in order; each chapter writes its own with
# Chapter.wb_add and later chapters peek at them with Chapter.wb_peek.
WB_Z = 50
WB_GOAL = r"\text{goal: }\; p_n = \mathbb{P}(\text{the last slip is slip } n)"
WB_LABELS = {1: "failing draws", 2: "price of a draw", 3: "a permanent",
             4: "placements", 5: "group totals", 6: "the formula"}


def wb_formula(k: int, size: float = 30) -> m.VGroup:
    """Result k of the whiteboard, as a formula (also used on screen by the chapters)."""
    if k == 1:
        return m.VGroup(M(r"\text{fail} \iff \text{derangement of } 1, \dots, n-1", size),
                        M(r"p_n = \sum_{\text{derangements}} \mathbb{P}(\text{draw})", size)).arrange(m.RIGHT, buff=0.7)
    if k == 2:
        return m.VGroup(M(r"\mathbb{P}(\text{failing draw}) = \frac{1}{n!}", size),
                        M(r"\prod_{\text{backward arrows, into } c} \Bigl(1 + \frac{1}{n-c}\Bigr)", size, BONUS)).arrange(m.RIGHT, buff=0.12)
    if k == 3:
        return m.VGroup(M(r"p_n = \frac{\operatorname{perm} A}{n!}", size))
    if k == 4:
        return m.VGroup(M(r"\operatorname{perm} A = \sum_{r} (m-r)! \times \bigl(\text{total of the group with } r \text{ rooks}\bigr)", size),
                        M(r"m = n-1", size * 0.8, DIM)).arrange(m.RIGHT, buff=0.5)
    if k == 5:
        return m.VGroup(M(r"\text{total of the group with } r \text{ rooks} = (-1)^r \, r! \; S_r", size),
                        M(r"S_r = \sum_{\text{choose } r \text{ columns}} \; \prod \frac{1}{n-c}", size * 0.9, FG)).arrange(m.RIGHT, buff=0.5)
    if k == 6:
        return m.VGroup(M(r"p_n = \sum_{r=0}^{m} (-1)^r \, \frac{r!\,(m-r)!}{n!}\; S_r", size, GOLD))
    raise ValueError(k)


def whiteboard(upto: int) -> m.VGroup:
    """The whiteboard with results 1..upto: a dark panel over a shaded scene. `.items[k]` is
    (head, formula) for result k, with `.head` (number + label) and `.formula`."""
    shade = m.Rectangle(width=16, height=9.5, fill_color=BG, fill_opacity=0.82, stroke_width=0)
    panel = m.RoundedRectangle(width=13.5, height=7.5, corner_radius=0.2, fill_color="#1B1F2B", fill_opacity=1,
                               stroke_color=DIM, stroke_width=2).move_to([0, -0.15, 0])
    title = T("Whiteboard", 30, FG).move_to([-6.25, 3.18, 0], aligned_edge=m.LEFT)
    goal = M(WB_GOAL, 32, GOLD).next_to(title, m.RIGHT, buff=0.9)
    rule = m.Line([-6.4, 2.72, 0], [6.4, 2.72, 0], color=FAINT, stroke_width=2)
    frame = m.VGroup(panel, title, goal, rule)
    items: dict[int, m.VGroup] = {}
    for k in range(1, upto + 1):
        y = 2.05 - 0.98 * (k - 1)
        num = T(str(k), 24, GOLD)
        dot = m.Circle(radius=0.2, color=GOLD, stroke_width=2).move_to(num)
        head = m.VGroup(dot, num, T(WB_LABELS[k], 22, DIM)).arrange(m.RIGHT, buff=0.18)
        head[1].move_to(head[0])
        head.move_to([-6.3, y, 0], aligned_edge=m.LEFT)
        f = wb_formula(k)
        if f.height > 0.86:
            f.scale_to_fit_height(0.86)
        if f.width > 9.0:
            f.scale_to_fit_width(9.0)
        f.move_to([-2.95, y, 0], aligned_edge=m.LEFT)
        it = m.VGroup(head, f)
        it.head, it.formula = head, f
        items[k] = it
    g = m.VGroup(shade, frame, *items.values())
    g.set_z_index(WB_Z)
    for it in items.values():
        it.set_z_index(WB_Z + 1)
    g.shade, g.frame, g.items = shade, frame, items
    return g
