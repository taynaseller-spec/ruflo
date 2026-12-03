"""Render animated text overlay (RGBA raw frames to stdout) for the CASA reel."""
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
FONT = sys.argv[2] if len(sys.argv) > 2 else "fonts/Anton.ttf"
PREVIEW = sys.argv[3:]  # optional times -> write PNG previews instead of raw stream

WHITE = (255, 255, 255)
GOLD = (255, 205, 40)
NAVY = (10, 22, 48)
MAXW = 960


def font(sz):
    return ImageFont.truetype(FONT, sz)


def sprite(segments, size, stroke=9, pad=50):
    """segments: list of (text, color). Fit to MAXW. Returns RGBA image."""
    while True:
        f = font(size)
        widths = [f.getlength(t) for t, _ in segments]
        tw = sum(widths)
        if tw <= MAXW - 2 * stroke or size < 40:
            break
        size -= 2
    asc, desc = f.getmetrics()
    w, h = int(tw + 2 * pad), int(asc + desc + 2 * pad)
    txt = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(txt)
    x = pad
    for (t, col), tw_ in zip(segments, widths):
        d.text((x, pad), t, font=f, fill=col, stroke_width=stroke, stroke_fill=NAVY)
        x += tw_
    # dark glow behind
    a = txt.split()[3]
    glow = Image.new("RGBA", (w, h), (0, 8, 30, 0))
    glow.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, int(v * 1.6))))
    out = Image.alpha_composite(glow, txt)
    l, t, r, b = txt.getbbox()
    m = 18
    return out.crop((max(0, l - m), max(0, t - m), min(w, r + m), min(h, b + m)))


def pill(text, size):
    f = font(size)
    tw = f.getlength(text)
    asc, desc = f.getmetrics()
    padx, pady, m = 34, 10, 40
    bw, bh = int(tw + 2 * padx), int(asc + desc + 2 * pady)
    w, h = bw + 2 * m, bh + 2 * m
    im = Image.new("RGBA", (w, h))
    sh = Image.new("L", (w, h))
    ImageDraw.Draw(sh).rounded_rectangle([m, m + 6, m + bw, m + bh + 6], radius=bh // 3, fill=200)
    shadow = Image.new("RGBA", (w, h), (0, 8, 30, 0))
    shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(12)))
    im = Image.alpha_composite(im, shadow)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([m, m, m + bw, m + bh], radius=bh // 3, fill=GOLD, outline=NAVY, width=6)
    d.text((m + padx, m + pady - 4), text, font=f, fill=NAVY)
    return im


# ---- layout -------------------------------------------------------------
MAIN = [  # segments, size, start time
    ([("IMAGINE CONSTRUIR", WHITE)], 92, 0.25),
    ([("UM PATRIMÔNIO DE", WHITE)], 92, 0.65),
    ([("R$ 1 MILHÃO", GOLD)], 156, 1.10),
    ([("COMPROMETENDO INICIALMENTE", WHITE)], 92, 1.80),
    ([("APENAS ", WHITE), ("15%", GOLD)], 132, 2.25),
    ([("DA SUA RENDA FAMILIAR", WHITE)], 92, 2.75),
]
main_sprites = [(sprite(s, sz), t) for s, sz, t in MAIN]
GAP = -2  # sprites carry padding; overlap pads
y = 250
main_pos = []
for sp, t in main_sprites:
    main_pos.append(y)
    y += sp.height + GAP
main_bottom = y - GAP

CTA_T = 4.2
cta1 = sprite([("COMENTE", WHITE)], 90)
cta_pill = pill("CASA", 94)
cta2 = sprite([("QUE EU SIMULO O SEU CASO NO DIRECT", WHITE)], 60, stroke=7)
row_w = cta1.width - 40 + cta_pill.width
cta_y = main_bottom + 26
row_h = max(cta1.height, cta_pill.height)
cta2_y = cta_y + row_h - 30

# soft dark backdrop behind the text block for legibility
bd = Image.new("L", (W, H))
ImageDraw.Draw(bd).rounded_rectangle([40, 200, W - 40, cta2_y + cta2.height - 10], radius=120, fill=95)
backdrop_a = bd.filter(ImageFilter.GaussianBlur(90))


def ease_back(p):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def place(canvas, sp, cx, cy_top, t, t0, dur=0.38, scale_extra=1.0):
    """Pop-in with easeOutBack scale + alpha; cx = centre x, cy_top = resting top y."""
    if t < t0:
        return
    p = min(1.0, (t - t0) / dur)
    s = (0.55 + 0.45 * ease_back(p)) * scale_extra
    alpha = min(1.0, p * 2.2)
    im = sp
    if abs(s - 1.0) > 1e-3:
        im = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BICUBIC)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    x = int(cx - im.width / 2)
    y = int(cy_top + sp.height / 2 - im.height / 2)
    canvas.alpha_composite(im, (x, y)) if x >= 0 and y >= 0 else canvas.paste(im, (x, y), im)


def frame(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ba = min(1.0, t / 0.4)
    c.putalpha(backdrop_a.point(lambda v: int(v * ba)))
    c = Image.composite(Image.new("RGBA", (W, H), (0, 6, 24, 255)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), c.split()[3])
    for (sp, t0), yy in zip(main_sprites, main_pos):
        place(c, sp, W / 2, yy, t, t0)
    # CTA row
    left = W / 2 - row_w / 2
    place(c, cta1, left + cta1.width / 2, cta_y + (row_h - cta1.height) / 2, t, CTA_T)
    pulse = 1.0
    if t > CTA_T + 0.6:
        ph = ((t - CTA_T - 0.6) % 1.4) / 1.4
        pulse = 1.0 + 0.07 * math.sin(math.pi * min(1.0, ph / 0.35)) if ph < 0.35 else 1.0
    place(c, cta_pill, left + cta1.width - 40 + cta_pill.width / 2, cta_y + (row_h - cta_pill.height) / 2,
          t, CTA_T + 0.25, scale_extra=pulse)
    place(c, cta2, W / 2, cta2_y, t, CTA_T + 0.55)
    return c


if PREVIEW:
    for ts in PREVIEW:
        frame(float(ts)).save(f"ov_{ts}.png")
    sys.exit()

out = sys.stdout.buffer
n = int(round(DUR * FPS))
static = None
for i in range(n):
    t = i / FPS
    # after all animations settle, only the pulse changes; cache non-pulse frames
    if t > CTA_T + 1.0:
        ph = ((t - CTA_T - 0.6) % 1.4) / 1.4
        if ph >= 0.35:
            if static is None:
                static = frame(t).tobytes()
            out.write(static)
            continue
    out.write(frame(t).tobytes())
