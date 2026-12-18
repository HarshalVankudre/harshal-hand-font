"""Render the README example with the same OpenType substitutions as typed text."""

from random import Random

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen

from strokes import marker, polygon, stroke


def specimen(font, path):
    shaper = hb.Font(hb.Face(path.read_bytes()))
    glyphs = font.getGlyphSet()
    pen = Random(413)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="242" viewBox="0 0 880 242">',
        "<title>Harshal Hand math symbols and fourteen pen styles</title>",
        '<rect width="880" height="242" fill="#fcf8ee"/>',
    ]

    def text(x, y, string, size, color="#412c21", features=None):
        buf = hb.Buffer()
        buf.add_str(string)
        buf.guess_segment_properties()
        hb.shape(shaper, buf, features)
        scale = size / shaper.face.upem
        svg.append(
            f'<g transform="translate({x} {y}) scale({scale} -{scale})" fill="{color}">'
        )
        pos = 0
        for info, adv in zip(buf.glyph_infos, buf.glyph_positions):
            assert info.codepoint
            outline = SVGPathPen(glyphs)
            glyphs[font.getGlyphName(info.codepoint)].draw(outline)
            if data := outline.getCommands():
                svg.append(
                    f'<path transform="translate({pos + adv.x_offset} {adv.y_offset})" d="{data}"/>'
                )
            pos += adv.x_advance
        svg.append("</g>")

    for x, w, heading in [(38, 101, "Math"), (406, 242, "14 pen styles")]:
        svg.extend(polygon(*layer) for layer in marker(pen, x, 45, w, 21))
        text(x + 4, 52, heading, 34, "#163e7a")
    svg.append(polygon(stroke(pen, 366, 24, 366, 219, 1.5, 1.35), "#896856"))
    for y in (134, 206):
        svg.append(polygon(stroke(pen, 35, y, 845, y, 1.15, 1.4), "#d9cdb9"))
    text(41, 116, "θ  γ  χ  Φ", 56)
    text(41, 191, "X̄ x̄ θ̂ p̂ ƶ 2", 46)
    text(409, 117, "hello hello hello", 45)
    for i in range(1, 15):
        text(
            407 + 31 * (i - 1),
            196,
            "a",
            42,
            "#163e7a",
            {f"ss{i:02}": True, "calt": False},
        )
    svg.append("</svg>")
    path.with_name("math-and-pens.svg").write_text(
        "\n".join(svg) + "\n", encoding="utf-8", newline="\n"
    )
