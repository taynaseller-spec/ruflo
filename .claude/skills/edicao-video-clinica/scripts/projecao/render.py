"""Vídeo 'níveis de projeção do queixo' (1080x1920, 30 fps) — quadros via PIL -> ffmpeg."""
import sys, json, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, sys.argv[1] + '/src')
import warp as W

Q = sys.argv[1]
OUT = sys.argv[2]
FPS, CW, CH = 30, 1080, 1920
TOTAL = 40.0
ESP = (58, 42, 32)          # espresso
CREAM = (246, 239, 230)
F = Q + '/fonts/'
serif_i = lambda s: ImageFont.truetype(F + 'InstrumentSerif-Italic.ttf', s)
serif = lambda s: ImageFont.truetype(F + 'InstrumentSerif-Regular.ttf', s)
mono = lambda s: ImageFont.truetype(F + 'DMMono-Regular.ttf', s)
inter = lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', s)

SRC = cv2.imread(Q + '/face_bg.png')
SH, SW = SRC.shape[:2]
# campo de deslocamento linear: dx = D*FD + FB
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
FB = W.field(SH, SW, 0.0)
FD = W.field(SH, SW, 1.0) - FB
S, DX, DY = 0.72, -308, 235           # posição do perfil na tela
M = np.float32([[S, 0, DX], [0, S, DY]])
TH = (880, 1080, 560)                  # recorte da miniatura no original (x, y, lado)

LEVELS = [  # (início, mm, nome, frase 1, frase 2)
    (2.8, -12, 'MUITO RETRAÍDO', 'fica bem atrás do terço médio do rosto', 'e o queixo quase se funde com o pescoço'),
    (7.6, -8, 'MODERADAMENTE RETRAÍDO', 'puxa o lábio inferior para trás', 'e deixa a mandíbula mais curta e suave'),
    (12.1, -4, 'LEVEMENTE RETRAÍDO', 'fica só um pouquinho para trás', 'é onde o queixo começa a parecer retraído'),
    (17.0, 0, 'EQUILIBRADO', 'o queixo se alinha ao lábio inferior', 'e costuma ser avaliado como o mais atraente'),
    (21.0, 4, 'LEVEMENTE PROJETADO', 'deixa o terço inferior mais marcante', 'nos homens, foi o perfil preferido em um estudo'),
    (26.0, 8, 'MODERADAMENTE PROJETADO', 'empurra o lábio inferior à frente do superior', 'e deixa o perfil côncavo'),
    (30.1, 12, 'MUITO PROJETADO', 'avança bem à frente do terço médio', 'e os dentes de baixo passam à frente dos de cima'),
]
GRID_T = 35.8
MORPH = 0.5

def ease(t): t = min(max(t, 0), 1); return 4*t**3 if t < .5 else 1 - (-2*t + 2)**3 / 2
def eout(t): t = min(max(t, 0), 1); return 1 - (1 - t)**3
def clamp01(v): return min(max(v, 0.0), 1.0)

def mm_at(t):
    mm = 0.0
    prev = 0.0
    for (t0, v, *_) in LEVELS:
        if t >= t0:
            mm = prev + (v - prev) * ease((t - t0) / MORPH)
            prev = v
    return round(mm * 20) / 20

_cache = {}
def warped(mm):
    if mm not in _cache:
        dx = mm * W.PX_PER_MM * FD + FB
        img = cv2.remap(SRC, xx - dx, yy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        canvas = cv2.warpAffine(img, M, (CW, CH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        x, y, s = TH
        thumb = cv2.resize(img[y:y + s, x:x + s], (330, 330), interpolation=cv2.INTER_AREA)
        if len(_cache) > 40: _cache.clear()
        _cache[mm] = (Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)),
                      Image.fromarray(cv2.cvtColor(thumb, cv2.COLOR_BGR2RGB)))
    return _cache[mm]

def rounded(img, r):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), r, fill=255)
    out = img.convert('RGBA'); out.putalpha(m); return out

def shadow(size, r, blur=18, alpha=70, pad=40):
    sh = Image.new('RGBA', (size[0] + 2 * pad, size[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 8, pad + size[0], pad + size[1] + 8), r, fill=(60, 40, 25, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))

def fade_rgba(im, a):
    if a >= 1: return im
    im = im.copy(); al = im.getchannel('A').point(lambda v: int(v * a)); im.putalpha(al); return im

# ---------- título ----------
def title_layer():
    L = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    a, b = inter(54), serif_i(66)
    lines = [[('Veja como ficam os diferentes', a)], [('níveis de ', a), ('projeção do queixo', b)]]
    y = 300
    for ln in lines:
        w = sum(d.textlength(s, font=f) for s, f in ln); x = (CW - w) / 2
        for s, f in ln:
            d.text((x, y + (6 if f is a else 0)), s, font=f, fill=ESP + (255,), anchor='la'); x += d.textlength(s, font=f)
        y += 74
    return L
TITLE = title_layer()

def text_center(d, xy, s, f, fill, spacing=0):
    if not spacing:
        d.text(xy, s, font=f, fill=fill, anchor='mm'); return
    w = sum(d.textlength(c, font=f) for c in s) + spacing * (len(s) - 1); x = xy[0] - w / 2
    for c in s:
        d.text((x, xy[1]), c, font=f, fill=fill, anchor='lm'); x += d.textlength(c, font=f) + spacing

# ---------- legenda (pílula creme) ----------
def caption(name, line, a):
    if a <= 0: return None
    L = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    fn, fl = mono(28), serif_i(56)
    wl = d.textlength(line, font=fl); wn = d.textlength(name, font=fn) + 4 * len(name)
    w = int(max(wl, wn) + 90); h = 150 if name else 100
    x0, y0 = (CW - w) // 2, 1665
    L.alpha_composite(shadow((w, h), 40, 16, 55), (x0 - 40, y0 - 40))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 40, fill=CREAM + (236,))
    if name:
        text_center(d, (CW / 2, y0 + 42), name, fn, (150, 112, 80, 255), spacing=4)
        d.text((CW / 2, y0 + 100), line, font=fl, fill=ESP + (255,), anchor='mm')
    else:
        d.text((CW / 2, y0 + 50), line, font=fl, fill=ESP + (255,), anchor='mm')
    return fade_rgba(L, a)

CURSOR = [(0, 0), (0, 34), (9, 26), (15, 40), (21, 37), (15, 24), (27, 24)]
def cursor(L, x, y, sc, a):
    pts = [(x + px * 1.7 * sc, y + py * 1.7 * sc) for px, py in CURSOR]
    sh = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(px + 4, py + 6) for px, py in pts], fill=(40, 25, 15, int(90 * a)))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(L).polygon(pts, fill=(255, 255, 255, int(255 * a)), outline=(40, 30, 25, int(255 * a)), width=3)

def label_mm(v): return ('0 mm' if v == 0 else f'{v:+d} mm').replace('-', '−')

TX, TY = 720, 1115     # miniatura
def frame(t):
    mm = mm_at(t)
    base, thumb = warped(mm)
    im = base.convert('RGBA')
    g = clamp01((t - GRID_T) / 0.5)            # transição para a grade
    if g > 0:
        bg = Image.new('RGBA', (CW, CH), tuple(int(c) for c in np.array(base)[60, CW - 30]) + (255,))
        im = Image.blend(im, bg, ease(g))
    im.alpha_composite(fade_rgba(TITLE, clamp01(t / 0.5)))
    L = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # ----- miniatura + medida -----
    ta = clamp01((t - 2.45) / 0.3) * (1 - g)
    if ta > 0:
        sc = 0.92 + 0.08 * eout((t - 2.45) / 0.3)
        tw = int(330 * sc); th = rounded(thumb.resize((tw, tw)), 44)
        cx, cy = TX + 165, TY + 165
        L.alpha_composite(fade_rgba(shadow((tw, tw), 44), ta), (cx - tw // 2 - 40, cy - tw // 2 - 40))
        L.alpha_composite(fade_rgba(th, ta), (cx - tw // 2, cy - tw // 2))
        # medida (troca com fade/slide no clique)
        cur = 0; prev = None; k = -1
        for i, (t0, v, *_) in enumerate(LEVELS):
            if t >= t0: prev, cur, k = cur, v, i
        sw = eout((t - LEVELS[k][0]) / 0.35) if k >= 0 else 1
        lab = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
        if k >= 0 and sw < 1 and prev is not None:
            ld.text((cx, TY - 52 - 20 * sw), label_mm(prev), font=serif_i(62), fill=ESP + (int(255 * (1 - sw)),), anchor='mm')
        ld.text((cx, TY - 52 + 20 * (1 - sw)), label_mm(cur if k >= 0 else 0), font=serif_i(62), fill=ESP + (int(255 * sw),), anchor='mm')
        L.alpha_composite(fade_rgba(lab, ta))
        text_center(d, (cx, TY + 372), 'ALTERAÇÃO DIGITAL', mono(22), (120, 92, 70, int(255 * ta)), spacing=3)
        # escala de 7 pontos
        for i in range(7):
            px = cx - 3 * 34 + i * 34; on = i == k
            r = 8 if on else 5
            d.ellipse((px - r, TY + 410 - r, px + r, TY + 410 + r), fill=(ESP + (int(255 * ta),)) if on else (150, 120, 95, int(150 * ta)))
    # selo de transparência
    sa = clamp01((t - 0.6) / 0.5) * (1 - g)
    if sa > 0:
        for j, s in enumerate(('PESSOA FICTÍCIA', 'IMAGEM CRIADA POR IA')):
            text_center(d, (TX + 165, TY + 470 + j * 30), s, mono(20), (140, 108, 82, int(220 * sa)), spacing=2)
    im.alpha_composite(L)
    # ----- legenda -----
    cap = None
    if 0.3 <= t < LEVELS[0][0]:
        cap = caption('', 'do mais retraído ao mais projetado', clamp01((t - 0.3) / 0.3) * clamp01((LEVELS[0][0] - t) / 0.15))
    for i, (t0, v, name, l1, l2) in enumerate(LEVELS):
        t1 = LEVELS[i + 1][0] if i + 1 < len(LEVELS) else GRID_T
        mid = t0 + (t1 - t0) * 0.48
        if t0 <= t < t1:
            line = l1 if t < mid else l2
            a = clamp01((t - t0) / 0.2) * clamp01((t1 - t) / 0.15)
            if abs(t - mid) < 0.12: a *= abs(t - mid) / 0.12
            cap = caption(name, line, a)
    if t >= GRID_T + 0.6:
        tt = GRID_T + 0.6
        cap = caption('', 'e o seu queixo? comenta onde ele fica', clamp01((t - tt) / 0.3)) if t < 38.0 else \
              caption('', 'comenta aqui o seu número na escala', clamp01((t - 38.0) / 0.3))
    if cap: im.alpha_composite(cap)
    # ----- grade final -----
    if g > 0:
        G = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); gd = ImageDraw.Draw(G)
        sz, gap = 280, 34
        pos = [(r, c) for r in range(2) for c in range(3)] + [(2, 1)]
        for i, (r, c) in enumerate(pos):
            ti = clamp01((t - GRID_T - 0.15 - i * 0.09) / 0.3)
            if ti <= 0: continue
            v = LEVELS[i][1]
            _, th = warped(float(v))
            s2 = int(sz * (0.9 + 0.1 * eout(ti)))
            x = (CW - (3 * sz + 2 * gap)) // 2 + c * (sz + gap) + sz // 2
            y = 560 + r * (sz + 90) + sz // 2
            G.alpha_composite(fade_rgba(shadow((s2, s2), 38, 14, 50), ti), (x - s2 // 2 - 40, y - s2 // 2 - 40))
            G.alpha_composite(fade_rgba(rounded(th.resize((s2, s2)), 38), ti), (x - s2 // 2, y - s2 // 2))
            text_center(gd, (x, y + sz // 2 + 34), label_mm(v).upper(), mono(26), ESP + (int(255 * ti),), spacing=2)
        im.alpha_composite(G)
    # ----- cursor -----
    for i, (t0, *_r) in enumerate(LEVELS):
        if t0 - 1.0 <= t <= t0 + 0.7:
            cx, cy = TX + 205, TY + 215
            sx, sy = (1010, 1520) if i % 2 == 0 else (1030, 960)
            p = eout((t - (t0 - 1.0)) / 0.75)
            x = sx + (cx - sx) * p; y = sy + (cy - sy) * p
            if t > t0 + 0.15:
                q = eout((t - t0 - 0.15) / 0.55); x += 90 * q; y += 60 * q
            press = 0.86 if t0 - 0.08 <= t <= t0 + 0.06 else 1.0
            a = clamp01((t - (t0 - 1.0)) / 0.2) * clamp01((t0 + 0.7 - t) / 0.3)
            C = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); cursor(C, x, y, press, a)
            if t0 - 0.02 <= t <= t0 + 0.3:            # anel do clique
                rr = 14 + 40 * eout((t - t0 + 0.02) / 0.32); ra = 1 - clamp01((t - t0) / 0.3)
                ImageDraw.Draw(C).ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, int(200 * ra)), width=3)
            im.alpha_composite(C)
    return im.convert('RGB')

if __name__ == '__main__':
    only = [float(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    if only:
        for v in only: frame(v).save(f'{OUT}_{v:05.2f}.jpg', quality=90)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                          '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0: print('frame', i, '/', n, flush=True)
    p.stdin.close(); p.wait()
    ev = []
    for i, (t0, *_r) in enumerate(LEVELS):
        ev += [{'kind': 'click', 't': t0 - 0.02, 'gain': -17, 'seed': i}, {'kind': 'pop_c', 't': t0 + 0.06, 'gain': -21, 'seed': i}]
    ev += [{'kind': 'pop_c', 't': 2.45, 'gain': -20}, {'kind': 'whoosh_c', 't': GRID_T - 0.1, 'gain': -21, 'seed': 3}]
    ev += [{'kind': 'pop_c', 't': GRID_T + 0.15 + i * 0.09, 'gain': -25, 'seed': i} for i in range(7)]
    json.dump(ev, open(Q + '/sfx_events.json', 'w'))
