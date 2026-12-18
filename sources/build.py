"""Rebuild the distribution locally from the pinned OFL font and drawings."""

import hashlib
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
from draw import draw
from repertoire import extend

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "sources/upstream.ttf"
SOURCE_SHA = "67b5a525a661b607971fbd3f96a81b89d3a768e74534fca84f18ac97e6fab72f"
WEIGHTS = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}
VERSION = "0.200"
URL = "https://github.com/blackestwhite/mehrno"
FONTS = ROOT / "fonts"


def name_family(font, weight=400, variable=False, family="Mehrno"):
    table = font["name"]
    style = WEIGHTS[weight]
    stem = family.replace(" ", "")
    psname = stem + "-" + style
    sub = weight in {500, 600}
    display = family if not sub else family + " " + style
    table.names = [n for n in table.names if n.nameID in (13, 14) or n.nameID >= 256]
    values = {
        0: "Copyright 2022 The Noto Project Authors (https://github.com/notofonts/arabic, https://github.com/notofonts/latin-greek-cyrillic, https://github.com/notofonts/math). Copyright 2022 Google LLC. All Rights Reserved. Copyright 2026 The Mehrno Project Authors.",
        1: display,
        2: ("Regular" if sub else style),
        3: f"{VERSION};MHRN;{psname}" + (";VF" if variable else ""),
        4: (family if variable else family + " " + style),
        5: "Version " + VERSION,
        6: psname,
        8: "The Mehrno Project Authors",
        9: "The Mehrno Project Authors, based on the work of the Noto Project Authors",
        10: "Persian text typeface based on Noto Naskh Arabic 2.021. Redrawn Persian forms and adapted proportions for contemporary reading.",
        11: URL,
        12: URL,
        16: family,
        17: style,
    }
    if variable:
        values[25] = stem
    for i, style_name in enumerate(WEIGHTS.values()):
        if variable or table.getName(261 + i * 2, 3, 1, 1033):
            values[261 + i * 2] = stem + "-" + style_name
    for name, value in values.items():
        table.setName(value, name, 3, 1, 1033)
    font["head"].fontRevision = float(VERSION)
    font["head"].macStyle = int(weight == 700)
    font["OS/2"].usWeightClass = weight
    font["OS/2"].achVendID = "MHRN"
    font["OS/2"].fsSelection = 128 + (
        32 if weight == 700 else 64 if weight == 400 else 0
    )
    # A stable timestamp makes identical builds byte-for-byte comparable.
    font.recalcTimestamp = False
    font["head"].modified = 3880396800


def install(master, glyphs):
    glyf = master["glyf"]
    metrics = master["hmtx"]
    for name, g in glyphs.items():
        glyf[name] = g
        g.recalcBounds(glyf)
        metrics[name] = (metrics[name][0], g.xMin)
    for name in master.getGlyphOrder():
        g = glyf[name]
        if g.isComposite():
            g.recalcBounds(glyf)
            metrics[name] = (metrics[name][0], g.xMin)
    metrics["space"] = (253, 0)


def font_master():
    if hashlib.sha256(UPSTREAM.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Unexpected upstream font. Check sources/upstream.ttf.")
    regular = TTFont(UPSTREAM, recalcTimestamp=False)
    bold = instantiateVariableFont(
        regular, {"wght": 700}, overlap=OverlapMode.KEEP_AND_DONT_SET_FLAGS
    )
    drawings = draw(regular, 0), draw(bold, 1)
    assert drawings[0].keys() == drawings[1].keys()
    for master, outlines in zip([regular, bold], drawings):
        install(master, outlines)
    for name, g in drawings[0].items():
        other = drawings[1][name]
        if (g.endPtsOfContours, g.flags) != (other.endPtsOfContours, other.flags):
            raise ValueError("Incompatible masters for " + name)
        base, target = [
            m["glyf"]._getCoordinatesAndControls(name, m["hmtx"].metrics)[0]
            for m in (regular, bold)
        ]
        regular["gvar"].variations[name] = [
            TupleVariation({"wght": (0, 1, 1)}, list(target - base))
        ]
    # The new open yeh bowl rises farther on its left. Give the
    # hamza 64 extra design units of clearance on both masters.
    for lookup in regular["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType != 4:
            continue
        for t in lookup.SubTable:
            marks = t.MarkCoverage.glyphs
            if "uni0654" not in marks:
                continue
            category = t.MarkArray.MarkRecord[marks.index("uni0654")].Class
            for glyph, record in zip(t.BaseCoverage.glyphs, t.BaseArray.BaseRecord):
                if glyph in ("uni0649", "uni0649.fina"):
                    record.BaseAnchor[category].YCoordinate += 64
    # Keep stacked vowels above the new kaf/gaf arm, and kasra below
    # the open descender of medial heh. Each lookup has one mark class.
    for lookup in regular["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType != 4:
            continue
        for t in lookup.SubTable:
            for mark, bases, delta in [
                ("uni0652", ("uni0643.init", "uni0643.medi"), 82),
                ("uni0650", ("uni0647.medi",), -38),
            ]:
                if mark not in t.MarkCoverage.glyphs:
                    continue
                k = t.MarkArray.MarkRecord[t.MarkCoverage.glyphs.index(mark)].Class
                for glyph, record in zip(t.BaseCoverage.glyphs, t.BaseArray.BaseRecord):
                    if glyph in bases and record.BaseAnchor[k]:
                        record.BaseAnchor[k].YCoordinate += delta
    extend(regular)
    regular["head"].unitsPerEm = 1080
    name_family(regular, variable=True)
    print(
        f"{len(drawings[0])} base drawings per master, {len(regular.getBestCmap())} encoded characters."
    )
    return regular


def write(font, path, web=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    font.flavor = None
    font.save(path)
    if web:
        font.flavor = "woff2"
        out = FONTS / "web" / (path.stem + ".woff2")
        out.parent.mkdir(parents=True, exist_ok=True)
        font.save(out)
        font.flavor = None


def persian_numbers(font):
    cmap = font.getBestCmap()
    for table in font["cmap"].tables:
        if not table.isUnicode():
            continue
        for start in [0x30, 0x660]:
            for n in range(10):
                if start + n in table.cmap:
                    table.cmap[start + n] = cmap[n + 0x6F0]


def main():
    vf = font_master()
    variable = FONTS / "variable/Mehrno-Variable.ttf"
    write(vf, variable, True)
    for weight, style in WEIGHTS.items():
        instance = instantiateVariableFont(
            TTFont(variable, recalcTimestamp=False), {"wght": weight}, inplace=True
        )
        name_family(instance, weight)
        write(instance, FONTS / "ttf" / f"Mehrno-{style}.ttf", True)
    fd = TTFont(variable, recalcTimestamp=False)
    persian_numbers(fd)
    name_family(fd, variable=True, family="Mehrno FD")
    write(fd, FONTS / "variable/MehrnoFD-Variable.ttf", True)


if __name__ == "__main__":
    main()
