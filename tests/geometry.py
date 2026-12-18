from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sources"))
import draw
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon
from shapely.validation import explain_validity


class Flat(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.cs = []

    def _moveTo(self, p):
        self.cs.append([p])

    def _lineTo(self, p):
        self.cs[-1].append(p)

    def _qCurveToOne(self, c, end):
        p0 = self.cs[-1][-1]
        for i in range(1, 11):
            t = i / 10
            self.cs[-1].append(
                tuple(
                    (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
                    for a, b, c in zip(p0, c, end)
                )
            )

    def _closePath(self):
        pass


def shape(gs, name):
    p = Flat(gs)
    gs[name].draw(p)
    return [Polygon(c) for c in p.cs if len(c) > 2]


if __name__ == "__main__":
    f = TTFont(ROOT / "fonts/variable/Mehrno-Variable.ttf")
    names = set(draw.draw(f, 0))
    for w in range(400, 701, 50):
        m = instantiateVariableFont(f, {"wght": w})
        gs = m.getGlyphSet()
        errors = []
        for n in sorted(names):
            polys = shape(gs, n)
            for k, p in enumerate(polys):
                if not p.is_valid:
                    errors.append((n, k, explain_validity(p)))
                elif p.area < 10:
                    errors.append((n, k, "tiny"))
                if p.exterior.is_ccw != bool(k and "dot" not in n):
                    errors.append((n, k, "winding"))
                if (
                    k
                    and "dot" not in n
                    and polys[0].is_valid
                    and not polys[0].contains(p)
                ):
                    errors.append((n, k, "counter"))
                for j in range(k):
                    if p.boundary.intersects(polys[j].boundary):
                        errors.append((n, k, "cross " + str(j)))
        assert not errors, (w, errors)
        print(w, len(names), "outlines checked")
