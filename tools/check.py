"""Validate the distributed fonts, Unicode coverage and OpenType behavior."""

import argparse
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree

import ots
import uharfbuzz as hb
from build import FONT, ROOT, VARS, VERSION, read_base
from fontTools.ttLib import TTFont


def check(path, base):
    ots.sanitize(str(path), capture_output=True, check=True)
    font = TTFont(path)
    cmap = font.getBestCmap()
    assert font["name"].getDebugName(5) == "Version " + VERSION
    for field in (1, 2, 6):
        assert font["name"].getDebugName(field) == base["name"].getDebugName(field)
    for code, name in base.getBestCmap().items():
        assert cmap[code] == name
        assert font["hmtx"][name] == base["hmtx"][name]
    for code in range(0xE001, 0xE010):
        assert font["glyf"][cmap[code]].numberOfContours
    for plain, math in zip("γθχΦ", "𝛾𝜃𝜒𝛷"):
        assert cmap[ord(plain)] == cmap[ord(math)]

    # Shape the decoded sfnt so these checks also cover the web font.
    data = BytesIO()
    font.flavor = None
    font.save(data)
    face = hb.Font(hb.Face(data.getvalue()))

    def shape(text, **settings):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(face, buf, settings)
        names = [font.getGlyphName(info.codepoint) for info in buf.glyph_infos]
        assert ".notdef" not in names
        return names

    for i, sequence in enumerate(("X̄", "x̄", "θ̂", "p̂"), 1):
        assert shape(sequence) == [cmap[0xE000 + i]]
    assert shape("ƶ") == shape("z") == [cmap[0xE005]]
    assert shape("zoo")[0] == "z"
    assert shape("pizza")[2].split(".")[0] == "z"
    assert shape("aaa", calt=False) == ["a"] * 3
    assert shape("a a")[2] == "a.ss01"
    assert len(set(shape("a" * (VARS + 1)))) == VARS + 1
    for i in range(1, VARS + 1):
        tag = f"ss{i:02}"
        assert shape("aa", calt=False, **{tag: True}) == ["a." + tag] * 2
        for char in "θγΦχƶ√∫┌┬┐│─┼├┤└┴┘":
            assert font["glyf"][cmap[ord(char)] + "." + tag].numberOfContours
    for suffix in [""] + [f".ss{i:02}" for i in range(1, VARS + 1)]:
        # A crossbar on ∫ makes it hard to distinguish from the adjacent f.
        points = font["glyf"][cmap[ord("∫")] + suffix].coordinates
        middle = [x for x, y in points if 130 < y < 360]
        assert max(middle) - min(middle) < 160
    print(
        f"{path.name} passed ({len(cmap)} code points, {len(font.getGlyphOrder())} glyphs)"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, help="Local copy of Harshal Hand 1.200")
    master = read_base(parser.parse_args().base)
    check(ROOT / FONT, master)
    check((ROOT / FONT).with_suffix(".woff2"), master)
    strokes = list((ROOT / "strokes").glob("*.svg"))
    assert len(strokes) == 9
    for file in [ROOT / "math-and-pens.svg", *strokes]:
        assert (
            ElementTree.parse(file).getroot().tag == "{http://www.w3.org/2000/svg}svg"
        )
    print("Specimen and strokes passed")
