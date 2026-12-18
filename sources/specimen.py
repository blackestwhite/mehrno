"""Set the repository specimens with the actual shipping fonts (Pillow + Raqm)."""

from PIL import Image, ImageDraw, ImageFont, features
from pathlib import Path
from math import sin, cos, pi

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
PAPER = "#faf6eb"
FOREST = "#103f37"
RED = "#ab3a21"
LINE = "#c9beaa"
INK = "#1c322f"
MINT = "#d7e8d8"
MUTED = "#6b6458"
W = 1640
S = 2


def pen(height, paper=PAPER):
    global im, d
    im = Image.new("RGB", (W * S, height * S), paper)
    d = ImageDraw.Draw(im)


def rect(x, y, r, b, fill):
    d.rectangle(tuple(round(i * S) for i in [x, y, r, b]), fill=fill)


def line(x, y, r, b, fill=LINE):
    rect(x, y, r, b, fill)


def text(x, y, s, size=48, weight=400, color=INK, anchor="rs", rtl=True, fit=None):
    f = ImageFont.truetype(
        str(ROOT / "fonts/variable/Mehrno-Variable.ttf"), round(size * S)
    )
    f.set_variation_by_axes([weight])
    p = dict(
        anchor=anchor, direction="rtl" if rtl else "ltr", language="fa" if rtl else "en"
    )
    if fit:
        box = d.textbbox((0, 0), s, font=f, **p)
        if box[2] - box[0] > fit * S:
            return text(
                x,
                y,
                s,
                size * fit * S / (box[2] - box[0]) * 0.99,
                weight,
                color,
                anchor,
                rtl,
            )
    d.text((x * S, y * S), s, font=f, fill=color, **p)


def en(x, y, s, size=28, weight=500, color=RED, anchor="ls"):
    text(x, y, s, size, weight, color, anchor, False)


def ornament(x, y, r, fill):
    for i in range(8):
        t = i * pi / 4

        def rot(a, b):
            return (
                (x + r * (a * cos(t) - b * sin(t))) * S,
                (y + r * (a * sin(t) + b * cos(t))) * S,
            )

        d.polygon(
            [rot(0.18, 0), rot(0.58, -0.18), rot(1, 0), rot(0.58, 0.18)], fill=fill
        )


def save(name):
    im.resize((im.width // S, im.height // S), Image.Resampling.LANCZOS).save(
        OUT / name, optimize=True
    )


def header(title, number):
    ornament(110, 84, 31, RED)
    en(165, 96, "M E H R N O", 30, 650, FOREST)
    en(436, 96, "/   " + number, 26, 450, MUTED)
    text(1555, 99, title, 45, 500, FOREST)
    line(80, 145, 1560, 145)


def cover():
    pen(922)
    header("قلم آزاد فارسی", "0.2.0")
    text(1554, 497, "مِهرنو", 404, 570, FOREST, fit=795)
    text(715, 305, "برای خواندن،", 79, 520, INK)
    text(715, 426, "برای نوشتن.", 79, 520, INK)
    text(715, 540, "چهار وزن و نسخهٔ متغیر", 46, 420, RED)
    rect(0, 661, W, 922, FOREST)
    text(1543, 772, "هر نوشته از یک نقطه آغاز می‌شود.", 68, 430, PAPER, fit=1020)
    text(1543, 854, "پژوهش، نامه‌نگاری و صفحه‌آرایی فارسی", 38, 400, MINT)
    text(490, 773, "۰۱۲۳۴۵۶۷۸۹", 58, 500, PAPER)
    en(490, 851, "TTF   /   WOFF2   /   OFL", 25, 500, MINT, "rs")
    save("mehrno.png")


def reading():
    pen(1080)
    header("نمونهٔ متن و وزن‌ها", "02")
    line(723, 196, 723, 988)
    text(1552, 303, "گزارش سالانهٔ کتابخانه", 77, 650, FOREST, fit=780)
    text(1552, 388, "۲۷ آذر ۱۴۰۵   /   شمارهٔ ۱۲۸", 38, 470, RED)
    for i, t in enumerate(
        [
            "صبح پنج‌شنبه، نخستین گروه دانش‌آموزان",
            "از کتابخانهٔ تازهٔ محله دیدن کردند. آن‌ها",
            "کنار پنجره نشستند و هر کدام یک صفحه",
            "از کتاب دلخواهشان را برای جمع خواندند.",
            "تا پایان روز، ۲۴۵ جلد کتاب به امانت رفت.",
        ]
    ):
        text(1552, 515 + i * 86, t, 46, 405, INK, fit=760)
    line(783, 932, 1556, 932)
    text(1552, 992, "متن نمونه برای سنجش خوانایی", 33, 450, MUTED)
    for i, (w, n) in enumerate(
        [(400, "معمولی"), (500, "متوسط"), (600, "نیمه‌ضخیم"), (700, "ضخیم")]
    ):
        y = 248 + i * 205
        en(84, y, str(w), 30, 500, RED)
        text(650, y, n, 37, 500, RED)
        text(650, y + 111, "رنگِ روشنِ کاغذ", 71, w, FOREST, fit=560)
        if i < 3:
            line(84, y + 165, 652, y + 165)
    save("reading.png")


if __name__ == "__main__":
    assert features.check("raqm")
    OUT.mkdir(exist_ok=True)
    cover()
    reading()
