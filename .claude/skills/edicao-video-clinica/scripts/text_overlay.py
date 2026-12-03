"""Clean text overlay (v2): white condensed text, thin outline, soft fades only."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
FONT = sys.argv[2] if len(sys.argv) > 2 else "fonts/Anton.ttf"
PREVIEW = sys.argv[3:]
NAVY = (12, 24, 44)

MAIN = ["Imagine construir um", "patrimônio de R$ 1 milhão", "comprometendo inicialmente",
        "apenas 15% da sua", "renda familiar."]
CTA = [[("Comente ", "white"), ("CASA", (246, 205, 96)), (" que eu simulo", "white")], "o seu caso no direct"]


def block(lines, size, stroke, lead):
    f = ImageFont.truetype(FONT, size)
    asc, desc = f.getmetrics()
    lh = int(size * lead)
    w, h = W, lh * len(lines) + 120
    txt = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(txt)
    for i, ln in enumerate(lines):
        segs = ln if isinstance(ln, list) else [(ln, "white")]
        x = W / 2 - sum(f.getlength(t) for t, _ in segs) / 2
        for t, col in segs:
            d.text((x, 60 + i * lh), t, font=f, anchor="la", fill=col,
                   stroke_width=stroke, stroke_fill=NAVY)
            x += f.getlength(t)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh.putalpha(txt.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55)))
    out = Image.alpha_composite(sh, txt)
    return out.crop(txt.getbbox() and (0, txt.getbbox()[1] - 30, W, txt.getbbox()[3] + 30))


main = block(MAIN, 78, 5, 1.14)
cta = block(CTA, 58, 4, 1.14)
MAIN_Y, MAIN_T = 520, 0.3
CTA_Y, CTA_T = MAIN_Y + main.height + 70, 3.0


def fade(im, a):
    if a >= 1:
        return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    return im


def frame(t):
    c = Image.new("RGBA", (W, H))
    for im, y0, t0 in ((main, MAIN_Y, MAIN_T), (cta, CTA_Y, CTA_T)):
        if t < t0:
            continue
        p = min(1.0, (t - t0) / 0.6)
        e = 1 - (1 - p) ** 3
        c.alpha_composite(fade(im, e), (0, int(y0 + 18 * (1 - e))))
    return c


if PREVIEW:
    for ts in PREVIEW:
        frame(float(ts)).save(f"ov2_{ts}.png")
    print(MAIN_Y, CTA_Y, CTA_Y + cta.height)
    sys.exit()

out = sys.stdout.buffer
static = None
for i in range(int(round(DUR * FPS))):
    t = i / FPS
    if t > CTA_T + 0.7:
        static = static or frame(t).tobytes()
        out.write(static)
    else:
        out.write(frame(t).tobytes())
