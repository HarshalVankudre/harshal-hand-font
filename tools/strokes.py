"""Pen strokes shared by the box-drawing alternates and scalable SVGs."""

from math import cos, hypot, pi, sin
from random import Random

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

BOXES = dict(
    zip(
        "─│┌┐└┘├┤┬┴┼",
        ("LR", "UD", "RD", "LD", "RU", "LU", "URD", "ULD", "LRD", "LRU", "LRUD"),
    )
)


def stroke(rng, x, y, x2, y2, weight=0.55, rough=1, over=0.6, join=False):
    """Two pressure-varied edges of a pen line, sampled in its local frame."""
    r = rng.uniform
    dx, dy = x2 - x, y2 - y
    length = hypot(dx, dy)
    a, b = dx / length, dy / length
    l0 = r(-1, 0.38) * over
    l1 = length + r(-0.32, 1.0) * over
    n = max(5, int(length / r(0.96, 1.68)))
    drift, drift2 = r(-0.5, 0.5), r(-0.5, 0.5)
    bow = r(-0.7, 0.7)
    ph1, ph2, ph3 = r(0, 2 * pi), r(0, 2 * pi), r(0, 2 * pi)
    vibrato = r(0.09, 0.19)
    scale = min(1.0, 0.17 + length / 63) * rough
    left = []
    right = []
    for j in range(n + 1):
        t = j / n
        u = l0 + t * (l1 - l0)
        off = (
            drift * (1 - t)
            + drift2 * t
            + 4 * t * (1 - t) * bow
            + 0.207 * sin(vibrato * u + ph1)
            + 0.121 * cos(0.47 * u + ph2)
            + 0.081 * sin(0.87 * u + ph3)
            + r(-0.086, 0.086)
        ) * scale
        thick = (
            weight
            * (
                1
                + 0.099 * sin(0.15 * u + ph2)
                + 0.085 * cos(0.67 * u + ph1)
                + r(-0.09, 0.09)
            )
            * 0.5
        )
        if join:
            off *= sin(pi * t)
        elif j in (0, n):
            thick *= r(0.38, 0.84)
        px = x + a * u - b * off
        py = y + b * u + a * off
        left.append((px - b * thick, py + a * thick))
        right.append((px + b * thick, py - a * thick))
    return left + right[::-1]


def box_glyph(c, version):
    # 600-unit cells, aligned with the original 1,449-unit baseline spacing.
    # The outer ends meet across adjacent cells and overlap a little at corners.
    rng = Random(1700 * version + ord(c))
    pen = TTGlyphPen(None)
    joints = BOXES[c]
    segments = []
    if "L" in joints or "R" in joints:
        segments.append(
            (-12 if "L" in joints else 275, 343, 612 if "R" in joints else 325, 343)
        )
    if "U" in joints or "D" in joints:
        segments.append(
            (300, -388 if "D" in joints else 318, 300, 1075 if "U" in joints else 368)
        )
    for segment in segments:
        pts = [
            (x * 28, y * 28)
            for x, y in stroke(
                rng,
                *(a / 28 for a in segment),
                weight=1.95,
                rough=1.4,
                over=0,
                join=True,
            )
        ]
        pen.moveTo(pts[0])
        for pt in pts[1:]:
            pen.lineTo(pt)
        pen.closePath()
    return pen.glyph()


def marker(rng, x, y, w, h):
    r = rng.uniform
    n = max(4, round(w / 3.2))
    tilt = r(-1.0, 0.9)
    lower = []
    upper = []
    ph = r(0, 2 * pi)
    lift = r(-0.8, 0.8)
    for i in range(n + 1):
        xx = x + w * i / n
        yy = y + tilt * i / n + 0.26 * sin(i * 0.36 + ph) + lift * sin(pi * i / n)
        upper.append((xx + 1.15 + r(-0.34, 0.32), yy - h * 0.5 + r(-0.31, 0.27)))
        lower.append((xx - 0.78 + r(-0.23, 0.32), yy + h * 0.5 + r(-0.28, 0.27)))
    yield upper + lower[::-1], "#ffea84", 1
    yield (
        lower + [(xx - 0.16, yy + 0.95) for xx, yy in reversed(lower)],
        "#ffea84",
        0.40,
    )
    path = [(xx, yy + 0.75) for xx, yy in upper]
    yield path + [(xx + 0.12, yy + 0.44) for xx, yy in reversed(path)], "#ffffff", 0.27


def trace(rng, points, weight=0.65, noise=0.11):
    left = []
    right = []
    phase = rng.uniform(0, 2 * pi)
    for i, (x, y) in enumerate(points):
        x0, y0 = points[max(0, i - 1)]
        x1, y1 = points[min(len(points) - 1, i + 1)]
        norm = hypot(y1 - y0, x1 - x0) or 1
        dx = (y0 - y1) / norm
        dy = (x1 - x0) / norm
        amt = noise * (
            sin(0.44 * i + phase) + 0.41 * cos(0.71 * i) + rng.uniform(-0.46, 0.46)
        )
        thick = 0.5 * weight * (1 + 0.11 * sin(0.59 * i) + rng.uniform(-0.067, 0.067))
        if i == 0 or i == len(points) - 1:
            thick *= 0.48
        left.append((x + (amt + thick) * dx, y + (amt + thick) * dy))
        right.append((x - (thick - amt) * dx, y - (thick - amt) * dy))
    return left + right[::-1]


def polygon(points, fill="#111c29", opacity=1):
    pairs = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return f'<polygon fill="{fill}" opacity="{opacity}" points="{pairs}"/>'


def write_assets(folder, font):
    """Use the same geometry for the downloadable SVGs and font ornaments."""
    folder.mkdir(exist_ok=True)
    rng = Random(313721)
    glyphset = font.getGlyphSet()
    radical = glyphset["uniE006"]

    def save(code, name, w, h, lines, sx, sy, baseline):
        # Coordinates are in SVG points. Change direction to make clockwise
        # TrueType contours after flipping the y axis.
        pen = TTGlyphPen(None)
        drawing = []
        if name == "radical":
            svg_pen = SVGPathPen(glyphset)
            radical.draw(svg_pen)
            drawing.append(
                f'<path transform="translate(0 17) scale(.020 -.020)" fill="#111c29" d="{svg_pen.getCommands()}"/>'
            )
            radical.draw(
                TransformPen(pen, (0.02 * sx, 0, 0, 0.02 * sy, 0, baseline - 17 * sy))
            )
        for points, color, opacity in lines:
            drawing.append(polygon(points, color, opacity))
            if opacity < 1:
                continue  # The font uses only the solid silhouette of the marker.
            coords = [(sx * x, baseline - sy * y) for x, y in reversed(points)]
            pen.moveTo(coords[0])
            for point in coords[1:]:
                pen.lineTo(point)
            pen.closePath()
        key = f"uni{code:04X}"
        glyph = pen.glyph()
        glyph.recalcBounds(font["glyf"])
        font["glyf"][key] = glyph
        font["hmtx"][key] = (round(w * sx), glyph.xMin)
        for t in font["cmap"].tables:
            if t.isUnicode():
                t.cmap[code] = key
        body = "\n".join(drawing)
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="none">\n{body}\n</svg>\n'
        (folder / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")

    def line(*args):
        return stroke(rng, *args), "#111c29", 1

    save(0xE007, "rule", 180, 4, [line(1, 2, 179, 2, 0.63)], 14, 40, 360)
    save(0xE008, "vertical", 4, 90, [line(2, 1, 2, 89, 0.63)], 42, 12, 840)
    save(0xE009, "underline", 100, 4, [line(1, 2.1, 99, 1.85, 0.88, 1.05)], 17, 38, -60)
    save(
        0xE00A, "fraction-bar", 58, 3, [line(1, 1.5, 57, 1.4, 0.74, 0.72)], 22, 40, 330
    )
    save(0xE00B, "highlighter", 142, 15, marker(rng, 2, 7, 137, 10), 20, 42, 565)
    for code, name, xs, ys, scale in [
        (0xE00C, "box", [2, 146], [2, 34], 22),
        (0xE00D, "table", [2, 53, 97, 146], [2, 16, 30, 44, 58], 17),
    ]:
        save(
            code,
            name,
            148,
            ys[-1] + 2,
            [line(2, y, 146, y, 0.77 if y in ys[0:2] else 0.6) for y in ys]
            + [line(x, 2, x, ys[-1], 0.62) for x in xs],
            scale,
            scale,
            830,
        )
    wave = trace(rng, [(x, 10 + 7 * sin(x * pi / 49)) for x in range(1, 100)], 0.77)
    save(0xE00E, "curve", 100, 21, [(wave, "#111c29", 1)], 20, 29, 572)
    save(
        0xE00F,
        "radical",
        104,
        19,
        [line(9.74, 2.04, 103, 1.86, 0.94, 0.71)],
        31,
        46,
        782,
    )
