# Compositor no estilo da referência: cards flutuantes, B-roll em tela cheia com bloom de luz,
# ilustração animada da pele (colágeno/elastina), legenda em 2 níveis, título, nome e CTA animados.
import numpy as np, cv2, subprocess, json, math, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# rode de dentro da pasta de trabalho (main.mov, words.json, img/, fonts/, prev/)
W, H, FPS = 1080, 1920, 30
END = 70.40
F = 'fonts/'
def font(name, size): return ImageFont.truetype(F + name, size)
SERIF_B = 'playfair-display-latin-800-italic.woff'; SERIF_M = 'playfair-display-latin-500-italic.woff'
SANS_M = 'montserrat-latin-600-normal.woff'; SANS_B = 'montserrat-latin-700-normal.woff'
GOLD_T, GOLD_B = (246, 205, 150), (214, 132, 72)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eo(p): p = clamp(p); return 1 - (1 - p) ** 3
def eob(p):
    p = clamp(p); c = 1.4; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def ss(p): p = clamp(p); return p * p * (3 - 2 * p)

# ---------------------------------------------------------------- imagens
casc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_alt2.xml')
IMG = {}
FOCUS = {'u6383': (0.5, 0.4), 'u6385': (0.5, 0.42), 'u6384': (0.45, 0.5), 'u6382': (0.45, 0.45), 'u6380': (0.5, 0.5), 'i12': (0.45, 0.35), 'i29': (0.5, 0.5), 'i7': (0.6, 0.45), 'i9': (0.55, 0.5), 'i30': (0.5, 0.45), 'i3': (0.55, 0.35)}
def photo(name):
    if name not in IMG:
        im = cv2.cvtColor(cv2.imread(f'img/{name}.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        if name in FOCUS: fx, fy = FOCUS[name]
        else:
            g = cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
            fs = casc.detectMultiScale(g, 1.1, 5, minSize=(im.shape[1] // 10,) * 2)
            if len(fs):
                x, y, w, h = max(fs, key=lambda r: r[2] * r[3]); fx, fy = (x + w / 2) / im.shape[1], (y + h / 2) / im.shape[0]
            else: fx, fy = 0.5, 0.45
        IMG[name] = (im, fx, fy)
    return IMG[name]

def cover(name, w, h, zoom=1.0, fy_bias=0.0):
    im, fx, fy = photo(name); ih, iw = im.shape[:2]
    s = max(w / iw, h / ih) * zoom
    cw, ch = w / s, h / s
    cx = clamp(fx * iw, cw / 2, iw - cw / 2); cy = clamp((fy + fy_bias) * ih, ch / 2, ih - ch / 2)
    M = np.float32([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]])
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------------------------------------------------------- ilustração da pele (original)
rng = np.random.default_rng(11)
FIB = [dict(y=rng.uniform(0.33, 0.76), a=rng.uniform(0.012, 0.03), f=rng.uniform(2.0, 4.5), ph=rng.uniform(0, 6.28),
            th=rng.uniform(0.6, 1.0), rank=rng.uniform(), sp=rng.uniform(0.15, 0.4), tilt=rng.uniform(-0.05, 0.05)) for _ in range(30)]
ELA = [dict(y=rng.uniform(0.34, 0.76), a=rng.uniform(0.02, 0.05), f=rng.uniform(4, 7), ph=rng.uniform(0, 6.28), rank=rng.uniform()) for _ in range(18)]
CELLS = [(rng.uniform(0.05, 0.95), rng.uniform(0.36, 0.74), rng.uniform(0, 6.28)) for _ in range(11)]
FAT = []
for r in range(5):
    for c in range(9):
        FAT.append(((c + (0.5 if r % 2 else 0)) / 8, 0.84 + r * 0.045, rng.uniform(0.85, 1.15)))
SPARK = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.5, 1.5)) for _ in range(40)]

def skin(t, w, h, k=1.0, glow=0.0, cream=0.0):
    img = np.zeros((h, w, 3), np.float32)
    yy = np.linspace(0, 1, h)[:, None, None]
    top = np.array([0.98, 0.95, 0.93]); mid = np.array([0.96, 0.80, 0.74]); bot = np.array([0.93, 0.72, 0.64])
    img[:] = np.where(yy < 0.22, top + (np.array([0.96, 0.89, 0.86]) - top) * (yy / 0.22),
                      mid + (bot - mid) * np.clip((yy - 0.29) / 0.5, 0, 1))
    u8 = (img * 255).astype(np.uint8)
    xs = np.linspace(-0.05, 1.05, 90)
    # superfície + epiderme
    surf = 0.215 + 0.006 * np.sin(xs * 23 + 0.3) + 0.004 * np.sin(xs * 51)
    poly = np.array([[x * w, s * h] for x, s in zip(xs, surf)] + [[1.05 * w, 0.29 * h], [-0.05 * w, 0.29 * h]], np.int32)
    cv2.fillPoly(u8, [poly], (236, 176, 156), cv2.LINE_AA)
    cv2.polylines(u8, [poly[:90]], False, (247, 214, 200), max(2, w // 270), cv2.LINE_AA)
    base = np.array([[x * w, (0.29 + 0.004 * math.sin(x * 30)) * h] for x in xs], np.int32)
    cv2.polylines(u8, [base], False, (214, 140, 122), max(2, w // 360), cv2.LINE_AA)
    # gordura
    for fx, fy, sc in FAT:
        r = int(0.062 * w * sc)
        cv2.circle(u8, (int(fx * w), int(fy * h)), r, (247, 214, 140), -1, cv2.LINE_AA)
        cv2.circle(u8, (int(fx * w), int(fy * h)), r, (226, 178, 100), max(2, w // 300), cv2.LINE_AA)
        cv2.circle(u8, (int(fx * w - r * .3), int(fy * h - r * .3)), int(r * .25), (253, 238, 196), -1, cv2.LINE_AA)
    # fibras de colágeno
    for fb in FIB:
        vis = clamp((k - fb['rank']) / 0.12 + 0.0)
        if vis <= 0: continue
        ph = fb['ph'] + t * fb['sp']
        ys = (fb['y'] + fb['tilt'] * (xs - 0.5) + fb['a'] * np.sin(xs * fb['f'] * 6.28 / 3 + ph)) * h
        pts = np.stack([xs * w, ys], 1).astype(np.int32)
        thick = max(2, int(w / 95 * fb['th'] * (0.55 + 0.45 * vis)))
        lay = u8.copy()
        n = len(pts); gaps = clamp(1 - k) * 0.75
        runs = []; cur = []
        for i in range(n):
            b = i // 7
            ok = (((b * 7919 + int(fb['rank'] * 9973)) % 97) / 97 > gaps) and not (i % 7 == 6 and gaps > 0.05)
            if ok: cur.append(pts[i])
            elif cur: runs.append(cur); cur = []
        if cur: runs.append(cur)
        runs = [np.array(r_, np.int32) for r_ in runs if len(r_) > 1]
        cv2.polylines(lay, runs, False, (200, 128, 112), thick + max(3, w // 260), cv2.LINE_AA)
        cv2.polylines(lay, runs, False, (252, 238, 226), thick, cv2.LINE_AA)
        cv2.polylines(lay, runs, False, (255, 250, 244), max(1, thick // 3), cv2.LINE_AA)
        u8 = cv2.addWeighted(lay, vis, u8, 1 - vis, 0) if vis < 1 else lay
    # elastina
    for el in ELA:
        vis = clamp((k - el['rank'] * 0.9) / 0.15)
        if vis <= 0: continue
        ys = (el['y'] + el['a'] * np.sin(xs * el['f'] * 6.28 / 3 + el['ph'] + t * 0.5)) * h
        pts = np.stack([xs * w, ys], 1).astype(np.int32)
        lay = u8.copy(); cv2.polylines(lay, [pts], False, (88, 196, 186), max(1, w // 400), cv2.LINE_AA)
        u8 = cv2.addWeighted(lay, vis * 0.9, u8, 1 - vis * 0.9, 0)
    img = u8.astype(np.float32) / 255
    # fibroblastos + brilho
    if glow > 0:
        halo = np.zeros((h, w), np.float32); core = np.zeros((h, w), np.float32)
        for cx, cy, p in CELLS:
            pul = 0.75 + 0.25 * math.sin(t * 5 + p)
            cv2.ellipse(halo, (int(cx * w), int(cy * h)), (int(w * .06), int(w * .03)), math.degrees(p) % 40 - 20, 0, 360, pul, -1, cv2.LINE_AA)
            cv2.ellipse(core, (int(cx * w), int(cy * h)), (int(w * .028), int(w * .011)), math.degrees(p) % 40 - 20, 0, 360, 1, -1, cv2.LINE_AA)
        for sx, sy, sp in SPARK:
            y = (0.8 - ((sy + t * 0.06 * sp) % 1) * 0.62)
            cv2.circle(halo, (int(sx * w), int(y * h)), max(2, w // 160), 0.9, -1, cv2.LINE_AA)
        halo = cv2.GaussianBlur(halo, (0, 0), w / 60)
        tc = np.array([0.55, 0.95, 0.9], np.float32)
        img = img + (halo[..., None] * glow * 0.8) * (tc - img * 0.4)
        img = img * (1 - core[..., None] * glow) + core[..., None] * glow * np.array([0.35, 0.78, 0.74])
    if cream > 0:   # gota de creme parada na superfície
        lay = np.zeros((h, w), np.float32)
        cv2.ellipse(lay, (w // 2, int(0.205 * h)), (int(w * .26), int(h * .05)), 0, 180, 360, 1, -1, cv2.LINE_AA)
        cv2.ellipse(lay, (w // 2, int(0.205 * h)), (int(w * .26), int(h * .012)), 0, 0, 360, 1, -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), 2) * cream
        img = img * (1 - lay[..., None]) + lay[..., None] * np.array([0.99, 0.98, 0.96])
        for j in range(7):   # poucas partículas, que param na epiderme
            px = 0.3 + j * 0.065; py = 0.235 + 0.03 * clamp(cream * 1.4 - j * 0.08) * (1 + 0.3 * math.sin(j))
            cv2.circle(img, (int(px * w), int(py * h)), max(3, w // 150), (1, 1, 0.97), -1, cv2.LINE_AA)
    return np.clip(img, 0, 1)

# ---------------------------------------------------------------- texto
TXT = {}
def text_rgba(s, fname, size, fill=(255, 255, 255), gold=False, shadow=0.55, track=0):
    key = (s, fname, size, fill, gold, shadow, track)
    if key in TXT: return TXT[key]
    f = font(fname, size)
    if track:
        widths = [f.getlength(c) + track for c in s]; tw = int(sum(widths))
    else: tw = int(f.getlength(s))
    asc, desc = f.getmetrics(); th = asc + desc
    pad = int(size * 0.5)
    m = Image.new('L', (tw + 2 * pad, th + 2 * pad), 0); d = ImageDraw.Draw(m)
    if track:
        x = pad
        for c, wdt in zip(s, widths): d.text((x, pad), c, font=f, fill=255); x += wdt
    else: d.text((pad, pad), s, font=f, fill=255)
    a = np.array(m, np.float32) / 255
    if gold:
        g = np.linspace(0, 1, a.shape[0])[:, None, None]
        col = np.array(GOLD_T) / 255 * (1 - g) + np.array(GOLD_B) / 255 * g
        col = np.broadcast_to(col, a.shape + (3,))
    else: col = np.broadcast_to(np.array(fill, np.float32) / 255, a.shape + (3,))
    if gold:
        st = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        st = cv2.GaussianBlur(st, (0, 0), 0.8)
        sa = st * 0.8; na = a + sa * (1 - a)
        col = (col * a[..., None] + np.array([0.40, 0.19, 0.09]) * (sa * (1 - a))[..., None]) / np.maximum(na, 1e-4)[..., None]
        a = na
    sh = cv2.GaussianBlur(a, (0, 0), size / 11) * shadow
    sh = np.roll(sh, (max(2, size // 22), max(1, size // 40)), (0, 1))
    alpha = a + sh * (1 - a)
    rgb = (col * a[..., None] + np.array([0.08, 0.05, 0.04]) * (sh * (1 - a))[..., None]) / np.maximum(alpha, 1e-4)[..., None]
    out = np.dstack([rgb, alpha]).astype(np.float32)
    TXT[key] = out; return out

def paste(fr, rgba, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.003: return
    if abs(scale - 1) > 0.003:
        rgba = cv2.resize(rgba, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    sub = rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    a = sub[..., 3:4] * alpha
    fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - a) + sub[..., :3] * a

def fit_size(s, fname, size, maxw):
    f = font(fname, size); w = f.getlength(s)
    return int(size * min(1, maxw / w))

# ---------------------------------------------------------------- cards
MASKS = {}
def rmask(w, h, r):
    k = (w, h, r)
    if k not in MASKS:
        m = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), r * 3, fill=255)
        MASKS[k] = np.array(m.resize((w, h), Image.LANCZOS), np.float32) / 255
    return MASKS[k]

def card_img(content, w, h, border=7, r=26):
    outer = rmask(w, h, r); inner = rmask(w - 2 * border, h - 2 * border, r - border)
    img = np.ones((h, w, 3), np.float32) * np.array([1, 0.985, 0.97])
    img[border:h - border, border:w - border] = img[border:h - border, border:w - border] * (1 - inner[..., None]) + content * inner[..., None]
    return img, outer

def draw_card(fr, content_fn, x, y, w, h, t, t0, t1, from_dir=(0, 1)):
    if t < t0 or t > t1: return
    pin, pout = (t - t0) / 0.42, (t1 - t) / 0.28
    e = eob(pin); a = min(clamp(pin / 0.5), clamp(pout))
    s = (0.82 + 0.18 * e) * (0.94 + 0.06 * eo(pout))
    dx, dy = from_dir[0] * (1 - eo(pin)) * 70, from_dir[1] * (1 - eo(pin)) * 70
    content = content_fn(t - t0, w - 14, h - 14)
    img, m = card_img(content, w, h)
    if s != 1:
        nw, nh = max(8, int(w * s)), max(8, int(h * s))
        img = cv2.resize(img, (nw, nh)); m = cv2.resize(m, (nw, nh))
    hh, ww = m.shape
    cx, cy = x + w / 2 + dx, y + h / 2 + dy
    # sombra
    pad = 40; shm = np.zeros((hh + 2 * pad, ww + 2 * pad), np.float32); shm[pad:pad + hh, pad:pad + ww] = m
    shm = cv2.GaussianBlur(shm, (0, 0), 14) * 0.38 * a
    sh_rgba = np.dstack([np.zeros(shm.shape + (3,), np.float32), shm[..., None]])
    paste(fr, sh_rgba, cx + 6, cy + 14)
    paste(fr, np.dstack([img, m[..., None]]), cx, cy, 1.0, a)

BLURBG = {}
def fit_blur(name, zoom=1.0):
    if name not in BLURBG:
        bg = cover(name, W // 6, H // 6, 1.3); bg = cv2.GaussianBlur(bg, (0, 0), 6)
        BLURBG[name] = cv2.resize(bg, (W, H)) * 0.85 + 0.15
    out = BLURBG[name].copy()
    sz = int(W * zoom); img = cover(name, sz, sz)
    y0 = (H - sz) // 2; x0 = (W - sz) // 2
    if x0 < 0: img = img[:, -x0:-x0 + W]; x0 = 0
    m = rmask(img.shape[1], img.shape[0], 0 if zoom >= 1 else 30)
    out[y0:y0 + sz, x0:x0 + img.shape[1]] = img
    return out

def ph(name, zoom0=1.0, zoom1=1.08, dur=5.0, fy_bias=0.0):
    return lambda tt, w, h: cover(name, w, h, zoom0 + (zoom1 - zoom0) * clamp(tt / dur), fy_bias)

def label_on(fn, s):
    def f(tt, w, h):
        img = fn(tt, w, h).copy(); lab = text_rgba(s, SANS_B, 30, (255, 255, 255), shadow=0.9, track=3)
        tmp = img; paste_local(tmp, lab, w / 2, h - 34); return tmp
    return f
def paste_local(img, rgba, cx, cy):
    h0, w0 = img.shape[:2]; h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(w0, x0 + w), min(h0, y0 + h)
    sub = rgba[ya - y0:yb - y0, xa - x0:xb - x0]; a = sub[..., 3:4]
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + sub[..., :3] * a

def progress_fn(tt, w, h):
    img = np.ones((h, w, 3), np.float32) * np.array([0.99, 0.97, 0.95])
    u = (img * 255).astype(np.uint8)
    labels = ['1º mês', '3º mês', '6º mês']; vals = [0.38, 0.68, 1.0]
    bw = int(w * 0.17); gap = (w - 3 * bw) // 4; base = int(h * 0.80); top = int(h * 0.16)
    pts = []
    for i, (lb, v) in enumerate(zip(labels, vals)):
        p = eo((tt - 0.5 - i * 0.55) / 0.7); x = gap + i * (bw + gap)
        bh = int((base - top) * v * p)
        cv2.rectangle(u, (x, base - bh), (x + bw, base), (226, 160, 104), -1, cv2.LINE_AA)
        cv2.rectangle(u, (x, base - bh), (x + bw, base - bh + 8), (246, 205, 150), -1)
        pts.append((x + bw // 2, base - bh))
    cv2.line(u, (gap // 2, base), (w - gap // 2, base), (190, 160, 140), 2, cv2.LINE_AA)
    img = u.astype(np.float32) / 255
    for i, lb in enumerate(labels if TEXTS else []):
        paste_local(img, text_rgba(lb, SANS_B, 28, (120, 80, 60), shadow=0), gap + i * (bw + gap) + bw / 2, base + 30)
    return img

# ---------------------------------------------------------------- linha do tempo
TL, BL, BR, BW = (40, 120, 330, 410), (70, 1515, 450, 340), (560, 1515, 450, 340), (100, 1500, 880, 370)
CARDS = [
    (ph('u6385', 1.0, 1.08, 6), (30, 545, 310, 250), 0.9, 6.35, (-1, 0)),
    (ph('u6383', 1.0, 1.08, 4), BL, 2.70, 6.35, (0, 1)),
    (ph('u6384', 1.0, 1.08, 4), BR, 3.30, 6.35, (0, 1)),
    # (fn, rect, t0, t1, from_dir)
    (ph('i0', 1.0, 1.08, 5), TL, 11.85, 16.55, (-1, 0)),
    (ph('i20', 1.0, 1.08, 3), BL, 13.95, 16.55, (0, 1)),
    (ph('i33', 1.0, 1.08, 3), BR, 14.25, 16.55, (0, 1)),
    (lambda tt, w, h: skin(16.8 + tt, w, h, k=0.55, cream=clamp(tt / 1.2)), BW, 16.85, 19.75, (0, 1)),
    (ph('u6380', 1.0, 1.08, 6), TL, 29.65, 35.85, (-1, 0)),
    (lambda tt, w, h: skin(33 + tt, w, h, k=0.5 + 0.3 * clamp(tt / 2.4), glow=clamp(tt / 1.0)), BW, 33.35, 35.85, (0, 1)),
    ((lambda tt, w, h: skin(41 + tt, w, h, k=0.42)), BL, 41.35, 45.0, (0, 1)),
    ((lambda tt, w, h: skin(41 + tt, w, h, k=1.08, glow=0.35)), BR, 41.95, 45.0, (0, 1)),
    (ph('n4', 1.0, 1.08, 5), TL, 50.55, 55.0, (-1, 0)),
    (progress_fn, BW, 50.75, 54.95, (0, 1)),
    (ph('i17', 1.0, 1.08, 6), TL, 64.35, 70.4, (-1, 0)),
]
# B-roll em tela cheia (bloom de luz na entrada e na saída)
FULLS = [
    (lambda tt: skin(9 + tt, W, H, k=1.0 - 0.6 * ss((tt - 0.5) / 2.0)), 8.95, 11.75),
    (lambda tt: cover('i2', W, H, 1.0 + 0.04 * tt / 1.4), 22.95, 24.32),
    (lambda tt: cover('i7', W, H, 1.0 + 0.04 * tt / 2.0), 24.32, 26.35),
    (lambda tt: skin(36 + tt, W, H, k=0.42 + 0.68 * ss((tt - 0.4) / 3.2), glow=ss((tt - 0.2) / 1.0)), 36.0, 40.45),
    (lambda tt: cover('i14', W, H, 1.0 + 0.04 * tt / 1.6), 47.05, 48.65),
    (lambda tt: cover('i34', W, H, 1.0 + 0.04 * tt / 1.8), 48.65, 50.42),
]
BIN, BOUT = 0.32, 0.30
CAPTIONS = False
TEXTS = False   # título, nome e botões do CTA

# ---------------------------------------------------------------- legendas
words = json.load(open('words.json'))
FIX = {97: 'em vez de', 182: 'Dra.', 183: 'Cíntia', 186: 'harmonização'}
KEEP = {183, 182}
def wtxt(i):
    s = FIX.get(i, words[i]['w']).strip(' ,.!?')
    return s if i in KEEP else s.lower()
CH = [(0,5,[]),(6,7,[6,7]),(8,9,[8,9]),(10,12,[11,12]),(13,18,[]),(19,21,[20,21]),(22,23,[]),(24,28,[]),
      (29,32,[32]),(33,34,[34]),(35,38,[]),(39,40,[40]),(41,44,[43,44]),(45,47,[47]),(48,50,[]),(51,56,[]),
      (57,59,[]),(60,63,[60,61]),(64,67,[]),(68,70,[]),(71,74,[74]),(75,77,[77]),(78,79,[78,79]),(80,84,[83,84]),
      (85,88,[]),(89,93,[]),(94,96,[94,95,96]),(97,100,[]),(101,102,[102]),(103,105,[]),(106,109,[107,108,109]),
      (110,113,[]),(114,116,[116]),(117,120,[119,120]),(121,122,[122]),(123,126,[126]),(127,128,[]),(129,132,[129,130,131,132]),
      (133,137,[]),(138,139,[138,139]),(140,142,[141,142]),(143,146,[]),(147,148,[147,148]),(149,150,[150]),
      (151,154,[154]),(155,157,[157]),(158,160,[160]),(161,163,[]),(164,165,[165]),(166,168,[]),(169,172,[172]),
      (173,174,[]),(175,178,[]),(179,183,[182,183]),(184,187,[]),(188,192,[]),(193,196,[196]),(197,200,[]),
      (201,204,[202,203,204]),(205,207,[]),(208,210,[])]
CAPS = []
for n, (a, b, keys) in enumerate(CH):
    t0 = words[a]['s']; nxt = words[CH[n + 1][0]]['s'] if n + 1 < len(CH) else END
    t1 = min(nxt, words[b]['e'] + 0.6)
    small = [(words[i]['s'], wtxt(i)) for i in range(a, b + 1) if i not in keys]
    big = ' '.join(wtxt(i) for i in keys); kt = words[keys[0]]['s'] if keys else None
    CAPS.append((t0, t1, small, big, kt))
NAME_T = (61.20, 64.35)
SMALL_Y, BIG_Y = 1322, 1420

def draw_caps(fr, t):
    if NAME_T[0] - 0.02 <= t < NAME_T[1]: return
    for t0, t1, small, big, kt in CAPS:
        if not (t0 <= t < t1): continue
        fade = clamp((t1 - t) / 0.12)
        if small:
            s = ' '.join(w for _, w in small)
            img = text_rgba(s, SANS_M, fit_size(s, SANS_M, 52, 940), shadow=1.0)
            # revelação palavra a palavra: mostra só o prefixo já falado
            shown = [w for st, w in small if st <= t + 0.04]
            if shown:
                pre = ' '.join(shown)
                fs = fit_size(s, SANS_M, 52, 940); f = font(SANS_M, fs)
                frac = (f.getlength(pre) + fs * 0.5) / (f.getlength(s) + fs)
                cut = img.copy(); cutx = int(cut.shape[1] * frac) + int(fs * 0.25)
                cut[:, cutx:, 3] = 0
                y = SMALL_Y if big else (SMALL_Y + BIG_Y) / 2 - 20
                paste(fr, cut, W / 2, y, 1.0, fade)
        if big and t >= kt:
            fs = fit_size(big, SERIF_B, 112, 960)
            img = text_rgba(big, SERIF_B, fs, gold=True, shadow=0.7)
            p = (t - kt) / 0.22
            paste(fr, img, W / 2, BIG_Y + (1 - eo(p)) * 18, 1.12 - 0.12 * eo(p), clamp(p * 1.6) * fade)

def draw_title(fr, t):
    if t > 5.75: return
    a = clamp(t / 0.35) * clamp((5.75 - t) / 0.3)
    l1 = text_rgba('Devolva a firmeza', SERIF_M, 66, shadow=0.8)
    l2 = text_rgba('ao seu rosto', SERIF_B, 128, gold=True, shadow=0.8)
    p = eo(t / 0.6)
    paste(fr, l1, W / 2, 105 - (1 - p) * 20, 1, a)
    p2 = eo((t - 0.15) / 0.6)
    paste(fr, l2, W / 2, 215, 1.1 - 0.1 * p2, a * clamp(p2 * 1.5))

def draw_name(fr, t):
    if not (NAME_T[0] <= t < NAME_T[1]): return
    a = clamp((t - NAME_T[0]) / 0.3) * clamp((NAME_T[1] - t) / 0.3)
    paste(fr, text_rgba('eu sou a', SANS_M, 46, shadow=0.75), W / 2, 1300, 1, a)
    p = eo((t - 61.45) / 0.4)
    paste(fr, text_rgba('Dra. Cíntia', SERIF_B, 136, gold=True, shadow=0.75), W / 2, 1405, 1.1 - 0.1 * p, a * clamp(p * 1.5))
    p2 = clamp((t - 62.0) / 0.4)
    paste(fr, text_rgba('ESPECIALISTA EM HARMONIZAÇÃO FACIAL', SANS_M, 30, shadow=0.8, track=5), W / 2, 1512 - (1 - eo(p2)) * 10, 1, a * p2)

def pill(w, h, fill, txt, txtcol, icon=None):
    img = np.ones((h, w, 3), np.float32) * np.array(fill, np.float32) / 255
    m = rmask(w, h, h // 2)
    lab = text_rgba(txt, SANS_B, 40, txtcol, shadow=0)
    x = w / 2 + (24 if icon else 0)
    paste_local(img, lab, x, h / 2)
    if icon == 'plane':
        u = (img * 255).astype(np.uint8); cx = int(x - lab.shape[1] / 2 + 10); cy = h // 2
        pts = np.array([[cx - 34, cy - 4], [cx + 2, cy - 22], [cx - 10, cy + 20], [cx - 18, cy + 4]], np.int32)
        cv2.fillPoly(u, [pts], tuple(int(c) for c in txtcol), cv2.LINE_AA); img = u.astype(np.float32) / 255
    return np.dstack([img, m[..., None]])

def draw_cta(fr, t):
    # "envia esse vídeo" — botão enviar
    a0, a1 = 64.45, 67.0
    if a0 <= t < a1:
        p = eob((t - a0) / 0.4); a = clamp((t - a0) / 0.2) * clamp((a1 - t) / 0.25)
        tap = 65.35
        sc = 1 - 0.06 * math.sin(math.pi * clamp((t - tap) / 0.22))
        btn = pill(560, 104, (255, 252, 248), 'Enviar para uma amiga', (190, 112, 60), 'plane')
        paste(fr, btn, W / 2, 1660 + (1 - p) * 60, (0.85 + 0.15 * p) * sc, a)
        if t > tap:   # toque
            q = (t - tap) / 0.5
            if q < 1:
                ring = np.zeros((220, 220, 4), np.float32); cv2.circle(ring, (110, 110), int(20 + 80 * eo(q)), (1, 1, 1, 1), 5, cv2.LINE_AA)
                paste(fr, ring, W / 2 + 150, 1665, 1, (1 - q) * 0.9)
    # "me segue aqui" — botão seguir
    b0, b1 = 67.75, 70.4
    if b0 <= t < b1:
        p = eob((t - b0) / 0.4); a = clamp((t - b0) / 0.2) * clamp((b1 - t) / 0.3)
        tap = 68.5; done = t >= tap + 0.12
        sc = 1 - 0.07 * math.sin(math.pi * clamp((t - tap) / 0.24))
        btn = pill(420, 104, (255, 252, 248) if done else (222, 150, 86), 'Seguindo' if done else 'Seguir', (190, 112, 60) if done else (255, 255, 255))
        paste(fr, btn, W / 2, 1660 + (1 - p) * 60, (0.85 + 0.15 * p) * sc, a)
        if t > tap:
            q = (t - tap) / 0.5
            if q < 1:
                ring = np.zeros((220, 220, 4), np.float32); cv2.circle(ring, (110, 110), int(20 + 80 * eo(q)), (1, 1, 1, 1), 5, cv2.LINE_AA)
                paste(fr, ring, W / 2 + 110, 1665, 1, (1 - q) * 0.9)

def bloom(img, w):
    if w <= 0.002: return img
    small = cv2.resize(img, (W // 4, H // 4)); bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6 + 10 * w), (W, H))
    out = img * (1 - w * 0.7) + bl * w * 0.7
    return out + (1 - out) * (w * 0.82)

# abertura em meia tela (igual às referências): imagem em cima, apresentadora embaixo, frase na divisa
SPLIT_END, SPLIT_OUT, SHIFT = 6.62, 0.30, 500
OPEN_IMGS = [('u6385', 0.0), ('u6383', 2.30), ('u6384', 4.30)]
HOOK = ['SUA PELE', 'PERDEU A LUZ?']
def draw_split(fr, t):
    if t >= SPLIT_END + SPLIT_OUT: return
    p = 1 - eo((t - SPLIT_END) / SPLIT_OUT) if t > SPLIT_END else 1.0   # 1 = meia tela
    sh = int(round(SHIFT * p))
    if sh > 0:
        moved = np.empty_like(fr); moved[sh:] = fr[:H - sh]; moved[:sh] = fr[0:1]
        fr[:] = moved
    panel = None
    for k, (nm, ts) in enumerate(OPEN_IMGS):
        if t >= ts:
            img = cover(nm, W, 960, 1.0 + 0.05 * clamp((t - ts) / 2.5))
            a = 1.0 if k == 0 else ss((t - ts) / 0.25)
            panel = img if panel is None else panel * (1 - a) + img * a
    yy = (np.arange(960, dtype=np.float32) / 960)[:, None, None]
    edge = np.clip((960 - np.arange(960, dtype=np.float32)) / 24, 0, 1)[:, None, None]
    a = edge * p
    fr[:960] = fr[:960] * (1 - a) + panel * a
    la = p if t > SPLIT_END else clamp(t / 0.2)
    for i, line in enumerate(HOOK):
        img = text_rgba(line, SANS_B, 72, shadow=1.0)
        paste(fr, img, W / 2, 925 + (i - 0.5) * 80, 1.0, la)

# título do começo: caixa branca com letras pretas em caixa alta (print enviado pela usuária)
HOOK_T = (0.0, 6.35)
def hook_box():
    if 'hook' not in TXT:
        f = font('montserrat-latin-800-normal.woff', 72)
        lines = ['SUA PELE PERDEU', 'A LUZ?']
        lw = [f.getlength(l) for l in lines]; lh = 86
        bw, bh = 940, int(len(lines) * lh + 70)
        im = Image.new('RGBA', (bw * 2, bh * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, bw * 2 - 1, bh * 2 - 1), 16, fill=(255, 255, 255, 255))
        f2 = font('montserrat-latin-800-normal.woff', 144)
        for i, l in enumerate(lines):
            d.text((bw - f2.getlength(l) / 2, 62 + i * lh * 2), l, font=f2, fill=(17, 17, 17, 255))
        im = im.resize((bw, bh), Image.LANCZOS)
        a = np.array(im, np.float32) / 255
        TXT['hook'] = a
    return TXT['hook']
def draw_hook(fr, t):
    if not (HOOK_T[0] <= t < HOOK_T[1]): return
    p = eob((t - HOOK_T[0]) / 0.35); a = clamp((t - HOOK_T[0]) / 0.15) * clamp((HOOK_T[1] - t) / 0.25)
    paste(fr, hook_box(), W / 2, 335, 0.9 + 0.1 * p, a)

def compose(fr, t):
    # tela cheia
    for fn, t0, t1 in FULLS:
        if t0 <= t < t1:
            prev_full = any(abs(t0 - b) < 0.01 for _, _, b in FULLS); next_full = any(abs(t1 - a) < 0.01 for _, a, _ in FULLS)
            br = fn(t - t0)
            pin = (t - t0) / BIN; pout = (t1 - t) / BOUT
            if prev_full: a = 1
            else: a = ss(pin)
            if next_full: b = 1
            else: b = ss(pout)
            mix = min(a, b)
            fr[:] = fr * (1 - mix) + br * mix
            wv = 0
            if not prev_full and pin < 1: wv = math.sin(math.pi * clamp(pin)) * 0.85
            if not next_full and pout < 1: wv = max(wv, math.sin(math.pi * clamp(pout)) * 0.8)
            if prev_full and pin < 1: wv = math.sin(math.pi * clamp(pin)) * 0.55
            fr[:] = bloom(fr, wv)
        elif t1 <= t < t1 + 0.001: pass
    for fn, (x, y, w, h), t0, t1, d in CARDS:
        draw_card(fr, fn, x, y, w, h, t, t0, t1, d)
    draw_hook(fr, t)
    if TEXTS:
        draw_title(fr, t); draw_name(fr, t); draw_cta(fr, t)
    if CAPTIONS: draw_caps(fr, t)
    return fr

def main():
    only = [float(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else None
    if only:   # quadros de prévia
        for tq in only:
            fr = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(tq), '-i', 'main.mov', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            img = np.frombuffer(fr, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
            out = compose(img, tq)
            cv2.imwrite(f'prev/p_{tq:05.2f}.jpg', cv2.cvtColor((np.clip(out, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        return
    n = int(round(END * FPS))
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'main.mov', '-t', str(END), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'video_only.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        out = compose(img, i / FPS)
        enc.stdin.write((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        if i % 150 == 0: print(i, n, flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()

if __name__ == '__main__': main()
