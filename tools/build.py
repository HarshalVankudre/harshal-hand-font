"""Build the installable Harshal Hand font, its web copy and vector strokes."""

import argparse
import subprocess
import unicodedata
from copy import deepcopy
from datetime import date
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from random import Random

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.maxContextCalc import maxCtxFont
from fontTools.ttLib import TTFont
from lettering import VARS, add_symbols, hook, pen_form
from specimen import specimen

from strokes import BOXES, box_glyph, write_assets

ROOT = Path(__file__).resolve().parents[1]
FONT = "HarshalHand-Regular.ttf"
BASE = "8f8a717b1ea9346aedabda353608bba1becff6fb"
DIGEST = "6a5b3b937eb7e3dd069a238a3f0a4cd9cbdd302783bb65c63f76e689c7591c61"
VERSION = "1.300"


def read_base(path):
    # Reuse the published master without putting a second installable version
    # in the package. --base supports shallow clones and source archives.
    if path:
        data = path.read_bytes()
    else:
        data = subprocess.check_output(["git", "show", f"{BASE}:{FONT}"], cwd=ROOT)
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Expected the original Harshal Hand 1.200 font")
    return TTFont(BytesIO(data), recalcTimestamp=False)


def install(font, name, glyph, advance):
    glyph.recalcBounds(font["glyf"])
    font["glyf"][name] = glyph
    font["hmtx"][name] = (advance, glyph.xMin)


def extend(font):
    add_symbols(font)
    # First codepoint for a given outline wins. Preserve the order and seed
    # of the original pen forms, including the draws for combining marks.
    cmap = font.getBestCmap()
    master = {}
    for code, name in sorted(cmap.items()):
        g = font["glyf"][name]
        if g.numberOfContours:
            master.setdefault(name, chr(code))
    radical = cmap[ord("√")]
    install(font, "uniE006", hook(font["glyf"][radical]), 558)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[0x01B6] = "uniE005"
            table.cmap[0xE006] = "uniE006"
            # A pasted equation can use 𝛾 instead of γ. Follow the master's
            # convention for mathematical Latin letters and reuse the artwork.
            if table.format == 12:
                for code in range(0x1D6A8, 0x1D7CC):
                    plain = unicodedata.normalize("NFKC", chr(code))
                    if len(plain) == 1 and ord(plain) in cmap:
                        table.cmap.setdefault(code, cmap[ord(plain)])

    marks = font["GDEF"].table.GlyphClassDef.classDefs
    bases = [n for n in master if marks.get(n) != 3] + ["uniE006"]
    for version in range(1, VARS + 1):
        rng = Random(631095 + version)
        for name, c in master.items():
            width = font["hmtx"][name][0]
            if name == radical:
                # Match the hook's geometry to √ while leaving the standard
                # radical complete when used as a single character.
                state = rng.getstate()
                g, advance = pen_form(font["glyf"]["uniE006"], c, 558, rng)
                install(font, f"uniE006.ss{version:02}", g, advance)
                rng.setstate(state)
            g, advance = pen_form(font["glyf"][name], c, width, rng)
            if marks.get(name) == 3:
                continue
            if c in BOXES:
                g = box_glyph(c, version)
            install(font, f"{name}.ss{version:02}", g, advance)
    return bases


def substitutions(font, bases):
    # Keep one set of nominal characters in the cmap. The four combinations
    # can also be typed directly, preserving searchable Unicode text.
    rules = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "languagesystem grek dflt;",
        "feature ccmp {",
        "sub X [uni0304 uni0305] by uniE001;",
        "sub x [uni0304 uni0305] by uniE002;",
        "sub uni03B8 uni0302 by uniE003;",
        "sub p uni0302 by uniE004;",
        "} ccmp;",
    ]
    letters = sorted(
        {n for k, n in font.getBestCmap().items() if chr(k).isalpha() and n in bases}
    )
    rules += [
        "@letters = [" + " ".join(letters) + "];",
        "@base = [" + " ".join(bases) + "];",
    ]
    for i in range(1, VARS + 1):
        tag = f"ss{i:02}"
        rules += [
            f"@pen{i} = [" + " ".join(n + "." + tag for n in bases) + "];",
            f"lookup draw{i} {{ sub @base by @pen{i}; }} draw{i};",
            f'feature {tag} {{ featureNames {{ name "Pen {i:02}"; }}; lookup draw{i}; }} {tag};',
        ]
    # Math z keeps its crossbar in isolation. Leave z in words untouched.
    rules += [
        "feature calt {",
        "lookup mathZ {",
        "lookupflag IgnoreMarks;",
        "ignore sub @letters z', z' @letters;",
        "sub z' by uniE005;",
        "} mathZ;",
        "lookup alternate {",
        "lookupflag IgnoreMarks;",
    ]
    # Every substitution records the current pen in the output glyph.
    # A two-position lookback lets the pattern continue over a single space.
    for i in range(VARS + 1):
        prev = f"@pen{i}" if i else "@base"
        next_pen = i % VARS + 1
        rules += [
            f"sub {prev} @base' lookup draw{next_pen};",
            f"sub {prev} space @base' lookup draw{next_pen};",
        ]
    rules += ["} alternate;", "} calt;"]
    addOpenTypeFeaturesFromString(font, "\n".join(rules), tables={"GSUB", "name"})


def extend_anchors(font, bases):
    # Retain the original mark positioning exactly. Add an equivalent, sized
    # to the new contours, for other combinations such as γ̂ or B̄.
    gpos = font["GPOS"].table
    scripts = gpos.ScriptList
    greek = deepcopy(scripts.ScriptRecord[0])
    greek.ScriptTag = "grek"
    scripts.ScriptRecord.append(greek)
    scripts.ScriptRecord.sort(key=lambda rec: rec.ScriptTag)
    scripts.ScriptCount = len(scripts.ScriptRecord)
    lookup = gpos.LookupList.Lookup[0]
    original = lookup.SubTable[0]
    covered = set(original.BaseCoverage.glyphs)
    for i in range(VARS + 1):
        group = (
            [n + f".ss{i:02}" for n in bases]
            if i
            else [n for n in bases if n not in covered]
        )
        sub = deepcopy(original)
        sub.BaseCoverage.glyphs = sorted(group, key=font.getGlyphID)
        records = []
        for name in sub.BaseCoverage.glyphs:
            glyph = font["glyf"][name]
            center = round((glyph.xMin + glyph.xMax) / 2)
            record = deepcopy(original.BaseArray.BaseRecord[0])
            top, bottom = record.BaseAnchor
            top.XCoordinate = bottom.XCoordinate = center
            top.YCoordinate = glyph.yMax + 85
            bottom.YCoordinate = min(0, glyph.yMin)
            records.append(record)
        sub.BaseArray.BaseRecord = records
        sub.BaseArray.BaseCount = len(records)
        lookup.SubTable.append(sub)
    lookup.SubTableCount = len(lookup.SubTable)


def build(path):
    font = read_base(path)
    bases = extend(font)
    write_assets(ROOT / "strokes", font)
    font.getReverseGlyphMap(rebuild=True)
    substitutions(font, bases)
    extend_anchors(font, bases)
    for record in font["name"].names:
        if record.nameID in (3, 5):
            text = (
                VERSION + ";HarshalHand-Regular"
                if record.nameID == 3
                else "Version " + VERSION
            )
            record.string = text.encode(record.getEncoding())
    font["head"].fontRevision = float(VERSION)
    font["head"].modified = int((date(2026, 12, 18) - date(1904, 1, 1)).days * 86400)
    os2 = font["OS/2"]
    os2.recalcUnicodeRanges(font)
    os2.usMaxContext = maxCtxFont(font)
    os2.usWinAscent = max(getattr(g, "yMax", 0) for g in font["glyf"].glyphs.values())
    os2.usWinDescent = -min(getattr(g, "yMin", 0) for g in font["glyf"].glyphs.values())
    font.save(ROOT / FONT)
    specimen(font, ROOT / FONT)
    font.flavor = "woff2"
    font.save((ROOT / FONT).with_suffix(".woff2"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, help="Local copy of Harshal Hand 1.200")
    build(parser.parse_args().base)
