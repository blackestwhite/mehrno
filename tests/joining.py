from geometry import shape, TTFont, ROOT
import uharfbuzz as hb
from shapely import affinity

from functools import lru_cache

import itertools
from collections import defaultdict

abc = "آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیأإؤئكةيى"
both = "بپتثجچحخسشصضطظعغفقکگلمنهیئكيى"


def run(path, w):
    font = hb.Font(hb.Face(path.read_bytes()))
    font.set_variations({"wght": w})
    f = TTFont(path)
    gs = f.getGlyphSet(location={"wght": w} if "fvar" in f else None)

    @lru_cache(None)
    def silhouette(n):
        polys = sorted(shape(gs, n), key=lambda p: -p.area)
        result = None
        for p in polys:
            neg = p.exterior.is_ccw
            if not p.is_valid:
                p = p.buffer(0)
            if result is None:
                result = p
            elif neg:
                result = result.difference(p)
            else:
                result = result.union(p)
        return result

    seen = set()
    seeng = set()
    errors = defaultdict(list)
    for r, l in itertools.product(abc, repeat=2):
        for pre, post in [("", ""), ("ب", ""), ("", "ب"), ("ب", "ب")]:
            s = pre + r + l + post
            b = hb.Buffer()
            b.add_str(s)
            b.guess_segment_properties()
            b.language = "fa"
            hb.shape(font, b, {})
            names = defaultdict(list)
            x = 0
            for info, position in zip(b.glyph_infos, b.glyph_positions):
                name = font.get_glyph_name(info.codepoint)
                if info.cluster in (len(pre), len(pre) + 1):
                    names[info.cluster].append(
                        (
                            name,
                            x + position.x_offset,
                            position.y_offset,
                            position.x_advance,
                        )
                    )
                x += position.x_advance
            if len(names) != 2:
                continue
            left = names[len(pre) + 1]
            right = names[len(pre)]
            k = tuple(left + right)
            if k in seen:
                continue
            seen.add(k)
            a, b = max(left, key=lambda g: g[3]), max(right, key=lambda g: g[3])
            key = (a, b)
            if key not in seeng:
                seeng.add(key)
                g1 = affinity.translate(silhouette(a[0]), a[1], a[2])
                g2 = affinity.translate(silhouette(b[0]), b[1], b[2])
                if r in both:
                    if g1.disjoint(g2):
                        errors["break"].append((s, a[0], b[0], round(g1.distance(g2))))
                    elif g1.intersection(g2).area > 18000:
                        errors["over"].append(
                            (s, a[0], b[0], round(g1.intersection(g2).area))
                        )
                elif g1.intersects(g2):
                    errors["collision"].append(
                        (s, a[0], b[0], round(g1.intersection(g2).area))
                    )
            for i, a in enumerate(left + right):
                if a[3] or a[0] == "space":
                    continue
                g1 = affinity.translate(silhouette(a[0]), a[1], a[2])
                for j, b in enumerate(left + right):
                    if i == j or b[0] == "space":
                        continue
                    g2 = affinity.translate(silhouette(b[0]), b[1], b[2])
                    if g1.intersects(g2):
                        errors["mark"].append(
                            (s, a[0], b[0], round(g1.intersection(g2).area))
                        )
    assert not errors, dict(errors)
    print(w, len(seen), "positioned pairs,", len(seeng), "base pairs checked")

    seen = set()
    for r, mark in itertools.product(
        abc,
        ["َ", "ِ", "ُ", "ً", "ٌ", "ٍ", "ْ", "ّ", "َّ", "ُّ", "ًّ", "ِّ", "ٌّ", "ٍّ"],
    ):
        for pre, post in [("", ""), ("ب", ""), ("", "ب"), ("ب", "ب")]:
            s = pre + r + mark + post
            b = hb.Buffer()
            b.add_str(s)
            b.guess_segment_properties()
            b.language = "fa"
            hb.shape(font, b, {})
            names = []
            x = 0
            for info, position in zip(b.glyph_infos, b.glyph_positions):
                name = font.get_glyph_name(info.codepoint)
                names.append(
                    (name, x + position.x_offset, position.y_offset, position.x_advance)
                )
                x += position.x_advance
            for first, second in itertools.combinations(names, 2):
                if first[3] and second[3]:
                    continue
                k = first[0], second[0], first[1] - second[1], first[2] - second[2]
                if k in seen:
                    continue
                seen.add(k)
                g1 = silhouette(first[0])
                g2 = affinity.translate(silhouette(second[0]), -k[2], -k[3])
                if g1.intersects(g2):
                    errors[(first[0], second[0])].append(
                        (s, round(g1.intersection(g2).area))
                    )
    assert not errors, dict(errors)
    print(w, len(seen), "mark combinations checked")


if __name__ == "__main__":
    for w in (400, 500, 550, 600, 700):
        run(ROOT / "fonts/variable/Mehrno-Variable.ttf", w)
