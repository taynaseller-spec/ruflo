"""Overlay v3 — 'neon story text' style from Referência nova: pale-cyan condensed text,
dark outline, cyan outer glow, twinkling sparkle stars wandering over the text."""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
FONT = sys.argv[2] if len(sys.argv) > 2 else "fonts/BarlowSCB.ttf"
PREVIEW = sys.argv[3:]

FILL = (255, 255, 255)
GOLD = (255, 214, 110)
EDGE = (4, 14, 40)
GLOW = (18, 60, 170)


def block(lines, size):
    f = ImageFont.truetype(FONT, size)
    lh = int(size * 1.08)
    h = lh * len(lines) + 160
    txt = Image.new("RGBA", (W, h))
    d = ImageDraw.Draw(txt)
    for i, ln in enumerate(lines):
        segs = ln if isinstance(ln, list) else [(ln, FILL)]
        x = W / 2 - sum(f.getlength(t) for t, _ in segs) / 2
        for t, col in segs:
            d.text((x, 80 + i * lh), t, font=f, anchor="la", fill=col, stroke_width=5, stroke_fill=EDGE)
            x += f.getlength(t)
    a = txt.split()[3]
    glow = Image.new("RGBA", (W, h), GLOW + (0,))
    glow.putalpha(a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.6))))
    out = Image.alpha_composite(glow, txt)
    l, t, r, b = a.getbbox()
    return out.crop((0, t - 40, W, b + 40)), (l, 40, r, b - t + 40)


def star(r):
    """4-point sparkle with soft glow, size 2r."""
    s = int(r * 2 + 40)
    im = Image.new("RGBA", (s, s))
    c = s / 2
    pts = []
    for k in range(8):
        ang = k * math.pi / 4 - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.12
        pts.append((c + rr * math.cos(ang), c + rr * math.sin(ang)))
    m = Image.new("L", (s, s))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    halo = Image.new("L", (s, s))
    ImageDraw.Draw(halo).ellipse([c - r * 0.35, c - r * 0.35, c + r * 0.35, c + r * 0.35], fill=255)
    halo = halo.filter(ImageFilter.GaussianBlur(r * 0.22))
    gl = Image.new("RGBA", (s, s), (255, 230, 150, 0)); gl.putalpha(halo)
    core = Image.new("RGBA", (s, s), (255, 250, 225, 0)); core.putalpha(m.filter(ImageFilter.GaussianBlur(0.8)))
    return Image.alpha_composite(gl, core)


STAR = None


def house_icon(sz=120, st=9):
    s = sz + 80
    m = Image.new("L", (s, s)); d = ImageDraw.Draw(m)
    o = 40; x0, x1 = o + sz * 0.16, o + sz * 0.84; yr, yb = o + sz * 0.46, o + sz * 0.95
    d.line([(o + sz * 0.02, yr + 6), (o + sz / 2, o + sz * 0.06), (o + sz * 0.98, yr + 6)], fill=255, width=st, joint="curve")
    d.line([(x0, yr - 4), (x0, yb), (x1, yb), (x1, yr - 4)], fill=255, width=st, joint="curve")
    d.rounded_rectangle([o + sz * 0.41, o + sz * 0.64, o + sz * 0.59, yb], radius=4, outline=255, width=st - 2)
    edge = m.filter(ImageFilter.MaxFilter(11))
    out = Image.new("RGBA", (s, s), GLOW + (0,))
    out.putalpha(edge.filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, int(v * 1.6))))
    e = Image.new("RGBA", (s, s), EDGE + (0,)); e.putalpha(edge)
    out = Image.alpha_composite(out, e)
    f = Image.new("RGBA", (s, s), FILL + (0,)); f.putalpha(m)
    return Image.alpha_composite(out, f)


HOUSE = house_icon(104, 8)

# ---- content / timing -----------------------------------------------------
CUT = 11.1  # scene change in the tour -> switch to CTA (like the reference)
B1 = block(["Imagine construir um", "patrimônio de R$ 1 milhão"], 80)
B2 = block(["comprometendo", "inicialmente apenas 15%", "da sua renda familiar"], 80)
CT = block([[("Comente ", FILL), ("CASA", GOLD), (" que eu", FILL)], "simulo o seu caso", "no direct"], 84)
ITEMS = [  # image, bbox-in-image, top y, t_in, t_out
    (B1, 400, 0.25, CUT),
    (B2, 720, 2.3, CUT),
    (CT, 800, CUT + 0.15, 99),
]


def fade(im, a):
    if a >= 1:
        return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    return im


def sparkle(c, bbox, y0, t, seed):
    """One sparkle hopping between points of the text, twinkling (grow+rotate+shrink)."""
    period = 0.9
    k = int(t / period)
    p = (t % period) / period
    rnd = random.Random(seed * 1000 + k)
    l, tp, r, b = bbox
    x = rnd.uniform(l + 30, r - 30)
    y = y0 + rnd.uniform(tp + 10, b - 10)
    sc = math.sin(math.pi * p) ** 1.5
    if sc < 0.05:
        return
    im = STAR.rotate(p * 45, resample=Image.BICUBIC)
    n = max(2, int(im.width * (0.35 + 0.65 * sc)))
    im = fade(im.resize((n, n), Image.BICUBIC), sc)
    c.alpha_composite(im, (int(x - n / 2), int(y - n / 2)))


def frame(t):
    c = Image.new("RGBA", (W, H))
    for i, ((im, bbox), y0, t0, t1) in enumerate(ITEMS):
        if not (t0 <= t < t1):
            continue
        a = min(1.0, (t - t0) / 0.25) * min(1.0, max(0.0, (t1 - t) / 0.2))
        c.alpha_composite(fade(im, a), (0, y0))
        if i != 1:  # house icon above the first block of each phase
            bob = 8 * math.sin(2 * math.pi * (t - t0) / 2.4)
            pop = min(1.0, (t - t0) / 0.35)
            sc = 0.7 + 0.3 * (1 - (1 - pop) ** 3)
            hi = HOUSE.resize((int(HOUSE.width * sc), int(HOUSE.height * sc)), Image.BICUBIC)
            c.alpha_composite(fade(hi, a), (int(W / 2 - hi.width / 2), int(y0 - 92 - hi.height / 2 + bob)))
    return c


if PREVIEW:
    for ts in PREVIEW:
        frame(float(ts)).save(f"ov3_{ts}.png")
    sys.exit()

out = sys.stdout.buffer
for i in range(int(round(DUR * FPS))):
    out.write(frame(i / FPS).tobytes())
