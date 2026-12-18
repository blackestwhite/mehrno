"""Supply complementary characters from the matching Noto Serif and Math.

The Naskh source ships with a subset of Noto Serif. The wider Latin
repertoire uses the same metrics. Only the extra glyphs are imported.
The mathematical symbols use fixed single-weight outlines.
"""

from pathlib import Path
import hashlib
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
from fontTools.ttLib.tables.TupleVariation import TupleVariation

HERE = Path(__file__).resolve().parent
SOURCES = {
    "serif.ttf": "4d8e6761424656867019081a1a01336f3cb086982682698714054fc33f782713",
    "math.ttf": "3f495fe933c06786e4d5f6d86b8ee70b6753a68ee3b9d87528726de0f6e2c47d",
}


def load(file):
    path = HERE / file
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCES[file]:
        raise ValueError(f"Unexpected font {file}")
    return TTFont(path, recalcTimestamp=False)


def shapes(source, codes):
    gs = source.getGlyphSet()
    cmap = source.getBestCmap()
    result = {}
    for code in codes:
        nm = cmap[code]
        pen = DecomposingRecordingPen(gs)
        gs[nm].draw(pen)
        target = TTGlyphPen(None)
        pen.replay(target)
        glyph = target.glyph()
        glyph.recalcBounds(source["glyf"])
        result[code] = (glyph, source["hmtx"][nm][0])
    return result


def extend(font):
    baseline = HERE.parent / "tests/vazirmatn-coverage.txt"
    requested = {int(n, 16) for n in baseline.read_text().split()}
    requested.update(map(ord, "←↑→↓↔↕↖↗↘↙⇐⇒⇔∈∉∅√∇∧∨∩∪≈≡⊂⊃⊆⊇⊕⊗⋅⋯∘∠∝∴∼∀∃"))
    requested.difference_update(font.getBestCmap())
    serif = load("serif.ttf")
    math = load("math.ttf")
    serif_set = requested & set(serif.getBestCmap())
    math_set = requested - serif_set
    assert not math_set - set(math.getBestCmap())
    static = shapes(math, math_set)
    samples = []
    for weight in (400, 700):
        src = instantiateVariableFont(
            serif,
            {"wght": weight, "wdth": 100},
            overlap=OverlapMode.KEEP_AND_DONT_SET_FLAGS,
        )
        samples.append({**static, **shapes(src, serif_set)})
    hvar = font["HVAR"].table
    data = hvar.VarStore.VarData[0]
    assert data.VarRegionIndex == [0]
    lookup = {value[0]: i for i, value in enumerate(data.Item)}
    glyph_order = list(font.getGlyphOrder())
    glyf = font["glyf"]
    for cp in sorted(requested):
        name = f"mehrno{cp:04X}"
        glyph_order.append(name)
        (light, aw), (heavy, bw) = [sample[cp] for sample in samples]
        assert light.endPtsOfContours == heavy.endPtsOfContours
        assert light.flags == heavy.flags
        glyf[name] = light
        font["hmtx"][name] = (aw, light.xMin)
        diffs = list(heavy.coordinates - light.coordinates) + [
            (0, 0),
            (bw - aw, 0),
            (0, 0),
            (0, 0),
        ]
        font["gvar"].variations[name] = (
            [TupleVariation({"wght": (0, 1, 1)}, diffs)]
            if any(x or y for x, y in diffs)
            else []
        )
        if bw - aw not in lookup:
            lookup[bw - aw] = len(data.Item)
            data.Item.append([bw - aw])
        hvar.AdvWidthMap.mapping[name] = lookup[bw - aw]
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[cp] = name
    data.ItemCount = len(data.Item)
    data.calculateNumShorts()
    font.setGlyphOrder(glyph_order)
