"""Desloca queixo/mandíbula/lábio inferior horizontalmente (projeção em mm)."""
import sys, cv2, numpy as np
PX_PER_MM = 5.5
BASE_PX = 22

def ss(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def field(H, W, D):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    hx = ss(880, 1160, x)                       # mais forte na frente do rosto
    # na frente (boca) a transição é curta; atrás (bochecha) é longa
    # linha entre os lábios (medida no rosto original)
    yc = np.clip(1330 - (x - 1160) * 0.12, 1318, 1333)
    near = ss(1120, 1175, x)
    r = 9 * near + 120 * (1 - near)
    lip = 0.3 * ss(yc + 2 - r / 2, yc + 2 + r / 2, y)
    chin = 0.7 * ss(1340, 1455, y)
    fade = 1 - ss(1585, 1690, y)
    # base: no rosto original o queixo está ~4 mm atrás do lábio inferior;
    # o "0 mm" é o queixo alinhado ao lábio inferior
    base = BASE_PX * ss(1350, 1460, y) * fade * hx
    return D * (lip + chin) * fade * hx + base

def warp(img, mm):
    H, W = img.shape[:2]
    dx = field(H, W, mm * PX_PER_MM)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return cv2.remap(img, x - dx, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

if __name__ == '__main__':
    img = cv2.imread(sys.argv[1]); out = sys.argv[2]
    for mm in (-12, -8, -4, 0, 4, 8, 12):
        cv2.imwrite(f'{out}/lvl_{mm:+d}.png', warp(img, mm))
