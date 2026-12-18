"""Harshal Hand symbol outlines and 14 repeatable pen variations, in font units."""

import math
from copy import deepcopy
from math import cos, pi, sin

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates


def shape_pen(pen, points):
    # Convert a sequence of cubic centre lines into a rounded, pressure-varied nib path.
    pts = []
    for a, b, c, d in zip(points[::3], points[1::3], points[2::3], points[3::3]):
        for n in range(10):
            t = n / 10
            pts.append(
                tuple(
                    (1 - t) ** 3 * u
                    + 3 * t * (1 - t) ** 2 * v
                    + 3 * t * t * (1 - t) * w
                    + t**3 * x
                    for u, v, w, x in zip(a, b, c, d)
                )
            )
    pts.append(points[-1])
    left = []
    right = []
    for i, (x, y, r) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(i + 1, len(pts) - 1)]
        angle = math.atan2(b[1] - a[1], b[0] - a[0])
        if i == 0:
            first = angle
        dx, dy = -sin(angle) * r, cos(angle) * r
        left.append((x + dx, y + dy))
        right.append((x - dx, y - dy))

    def cap(p, angle):
        x, y, r = p
        return [
            (
                x + cos(angle + pi / 2 - j * pi / 6) * r,
                y + sin(angle + pi / 2 - j * pi / 6) * r,
            )
            for j in range(1, 6)
        ]

    path = left + cap(pts[-1], angle) + right[::-1] + cap(pts[0], first + pi)
    pen.moveTo(path[0])
    for xy in path[1:]:
        pen.lineTo(xy)
    pen.closePath()


def add_symbols(f):
    gs = f.getGlyphSet()
    cm = f.getBestCmap()

    def comp(p, c, sx, sy, tx, ty, t=0):
        gs[cm[ord(c)]].draw(TransformPen(p, (sx, 0, t, sy, tx, ty)))

    def add(c, pen, w):
        k = f"uni{ord(c):04X}"
        g = pen.glyph()
        f["glyf"][k] = g
        g.recalcBounds(f["glyf"])
        f["hmtx"][k] = (w, g.xMin)
        for tab in f["cmap"].tables:
            if tab.isUnicode():
                tab.cmap[ord(c)] = k

    # Keep the width of the original integral but remove the f-like crossbar.
    p = TTGlyphPen(None)
    shape_pen(
        p,
        [
            (75, -184, 20),
            (118, -284, 28),
            (220, -311, 27),
            (240, -113, 25),
            (259, 75, 22),
            (235, 305, 29),
            (272, 501, 24),
            (304, 673, 25),
            (389, 689, 28),
            (445, 589, 18),
        ],
    )
    integral = p.glyph()
    integral.recalcBounds(f["glyf"])
    integral.coordinates.translate((f["hmtx"][cm[0x222B]][1] - integral.xMin, 0))
    integral.recalcBounds(f["glyf"])
    f["glyf"][cm[0x222B]] = integral

    # The loops, crossbars and vertical strokes are Harshal's o, minus and |.
    p = TTGlyphPen(None)
    comp(p, "o", 0.74, 1.56, 6, -6, 0.155)
    comp(p, "−", 0.63, 0.93, 76, 78, 0.035)
    add("θ", p, 600)
    p = TTGlyphPen(None)
    comp(p, "o", 1.09, 1.13, 0, 72, 0.015)
    comp(p, "|", 1.0, 0.90, 248, 81, 0.034)
    add("Φ", p, 765)
    p = TTGlyphPen(None)
    shape_pen(
        p,
        [
            (68, 401, 21),
            (159, 550, 34),
            (271, 262, 36),
            (331, 81, 28),
            (388, -97, 28),
            (363, -240, 30),
            (288, -243, 24),
            (179, -251, 27),
            (299, -7, 31),
            (368, 116, 29),
            (437, 239, 35),
            (517, 385, 29),
            (539, 461, 18),
        ],
    )
    add("γ", p, 609)
    p = TTGlyphPen(None)
    shape_pen(
        p,
        [
            (72, 427, 20),
            (164, 551, 37),
            (233, 323, 35),
            (291, 197, 31),
            (351, 62, 29),
            (410, -144, 36),
            (525, -101, 20),
        ],
    )
    shape_pen(p, [(86, -114, 21), (194, 34, 32), (391, 373, 32), (514, 491, 20)])
    add("χ", p, 586)
    # Keep the handwritten z. Give standalone mathematical z its own short
    # crossbar so that it remains distinct from 2 even at actual print size.
    p = TTGlyphPen(None)
    comp(p, "z", 1, 1, 0, 0)
    comp(p, "−", 0.592, 0.88, 66, -2)
    add("\ue005", p, f["hmtx"][cm[ord("z")]][0])
    # Adjust the accent bearings for the two means and the two estimators.
    for c, mark, x, y, sx, sy in [
        ("X", "\u0304", 294, 673, 1.24, 1),
        ("x", "\u0304", 247, 581, 1.12, 1),
        ("θ", "\u0302", 334, 774, 1.26, 1.03),
        ("p", "\u0302", 259, 576, 1.20, 1.02),
    ]:
        k = cm[ord(c)]
        p = TTGlyphPen(None)
        comp(p, c, 1, 1, 0, 0)
        comp(p, mark, sx, sy, x, y)
        add(
            {"X": "\ue001", "x": "\ue002", "θ": "\ue003", "p": "\ue004"}[c],
            p,
            f["hmtx"][k][0],
        )


def hook(radical):
    """The first three strokes of √, for a bar drawn across a longer expression."""
    g = deepcopy(radical)
    cutoff = g.endPtsOfContours[2] + 1
    g.endPtsOfContours = g.endPtsOfContours[:3]
    g.numberOfContours = 3
    g.coordinates = GlyphCoordinates(g.coordinates[:cutoff])
    g.flags = g.flags[:cutoff]
    return g


def proportions(c):
    if c in "X\ue001":
        return 1.11, 1.12
    if c in "x\ue002":
        return 1, 0.96
    if c in "₀₁₂ᵢ":
        return 1.15, 1.23
    if c == "²":
        return 1.16, 1.17
    if c in "0123456789":
        return 1, 1.10
    if c in "EHKMNZ":
        return 1, 1.10
    if c in "σ":
        return 0.93, 1.09
    if c in "()":
        return 0.77, 0.91
    if c in "[]":
        return 0.85, 1.01
    if c in "∑":
        return 1.04, 1.06
    if c in "i":
        return 0.94, 0.905
    if c == "g":
        return 1, 0.953
    if c == "Q":
        return 1, 0.85
    if c == "?":
        return 1, 0.807
    if c in "α":
        return 0.95, 1.1
    if c == "\ue005":
        return 1.05, 1.10
    if c in "√":
        return 1, 1
    if c in "=≠":
        return 1.13, 1.03
    return 1, 1


VARS = 14


def pen_form(glyph, c, width, rng):
    # The same transformation acts on adjacent contour points and counters.
    g = deepcopy(glyph)
    r = rng.uniform
    cx = width / 2
    sx, sy = proportions(c)
    ax, ay = r(0.956, 1.044), r(0.946, 1.054)
    skew = r(-0.061, 0.072)
    slope = r(-0.063, 0.063) * (0.4 if c == "√" else 1)
    phase = r(0, 6.28)
    ph2 = r(0, 6.28)
    ph3 = r(0, 6.28)
    a1 = r(4, 12)
    a2 = r(4, 12)

    def warp(x, y):
        dx = a1 * sin(y * 0.010 + phase) + 3.6 * sin(0.022 * x + 0.012 * y + ph3)
        dy = a2 * cos(x * 0.011 + ph2) + 3.6 * cos(0.020 * y - 0.014 * x + phase)
        if c == "√":
            dx *= 0.45
            dy *= 0.5
        return (
            round((cx + (x - cx) * ax + (y - 210) * (skew - slope) + dx) * sx),
            round((y * ay + dy + (x - cx) * slope) * sy),
        )

    g.coordinates = GlyphCoordinates([warp(x, y) for x, y in g.coordinates])
    return g, round(width * sx)
