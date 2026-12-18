"""Check all distributed fonts, including packaged WOFF2 files."""

from pathlib import Path
from io import BytesIO
from fontTools.ttLib import TTFont
import uharfbuzz as hb
import ots

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = {
    int(n, 16) for n in (ROOT / "tests/vazirmatn-coverage.txt").read_text().split()
}
TESTS = [
    "پژوهشگاه زبان و ادبیات فارسی",
    "آب، مِهرنو، خانهٔ پدری و شیوه‌نامهٔ نگارش",
    "گزارش سالانهٔ هیئت‌مدیره و صورت‌جلسه",
    "بسم الله الرّحمن الرّحیم",
    "می‌نویسم. پچژگ ک ي ى ؤ ة أ إ ۀ ئ ی ء",
    "1234567890 ۱۲۳۴۵۶۷۸۹۰ ١٢٣٤٥٦٧٨٩٠ ۱۰٬۲۴۰٫۵۰ ﷼ ۳٫۲٪",
    "The quick brown fox visits Tehran. ±∞ ≤ ≥ → + × ≠",
]


def shaped(font, string, lang="fa", features=None):
    buf = hb.Buffer()
    buf.add_str(string)
    buf.guess_segment_properties()
    buf.language = lang
    hb.shape(font, buf, features or {})
    return [
        (g.codepoint, p.x_advance, p.x_offset, p.y_offset)
        for g, p in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def check(path):
    ots.sanitize(str(path), capture_output=True, check=True)
    f = TTFont(path)
    cmap = f.getBestCmap()
    assert REFERENCE <= cmap.keys()
    assert len(cmap) == 1730 and not any(g == ".notdef" for g in cmap.values())
    assert f["name"].getDebugName(6).startswith("Mehrno")
    assert all(t in f for t in ("GSUB", "GPOS", "GDEF"))
    assert f["name"].getDebugName(14).startswith("https://openfontlicense.org")
    assert len({f["hmtx"][cmap[i]][0] for i in range(0x6F0, 0x6FA)}) == 1
    assert (cmap[0x30] == cmap[0x6F0]) == ("FD" in path.name)
    if "Variable" in path.name:
        assert len(f["fvar"].instances) == 4
        axis = f["fvar"].axes[0]
        assert (axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue) == (
            "wght",
            400,
            400,
            700,
        )
    else:
        assert "fvar" not in f
    f.flavor = None
    data = BytesIO()
    f.save(data)
    font = hb.Font(hb.Face(data.getvalue()))
    for t in TESTS:
        assert all(g[0] for g in shaped(font, t)), (path, t)
    assert shaped(font, "بب") != shaped(font, "ب‌ ب".replace(" ", ""))[:2]
    assert len({a for _, a, _, _ in shaped(font, "۰۱۲۳۴۵۶۷۸۹")}) == 1
    assert (
        len({a for _, a, _, _ in shaped(font, "۰۱۲۳۴۵۶۷۸۹", features={"pnum": True})})
        > 1
    )
    assert shaped(font, "کی") != shaped(font, "كي")
    print(path.name, "ok")
    return font


if __name__ == "__main__":
    files = sorted(
        p for p in (ROOT / "fonts").glob("*/*") if p.suffix in {".ttf", ".woff2"}
    )
    assert len(files) == 12
    fonts = {p.name: check(p) for p in files}
    for ext in (".ttf", ".woff2"):
        vf = fonts["Mehrno-Variable" + ext]
        for w, style in [
            (400, "Regular"),
            (500, "Medium"),
            (600, "SemiBold"),
            (700, "Bold"),
        ]:
            vf.set_variations({"wght": w})
            static = fonts["Mehrno-" + style + ext]
            for t in TESTS:
                a, b = shaped(vf, t), shaped(static, t)
                assert [z[0] for z in a] == [z[0] for z in b], (style, t)
                assert (
                    max(abs(p - q) for x, y in zip(a, b) for p, q in zip(x, y)) <= 2
                ), (style, t)
