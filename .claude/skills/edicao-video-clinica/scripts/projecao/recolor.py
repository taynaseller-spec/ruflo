"""Troca a cor do fundo liso preservando luz, sombras e fios de cabelo."""
import sys, cv2, numpy as np
src, dst, hexcol = sys.argv[1], sys.argv[2], sys.argv[3]
img = cv2.imread(src).astype(np.float32)
H, W = img.shape[:2]
lab = cv2.cvtColor(img / 255, cv2.COLOR_BGR2LAB)
ref = np.median(lab[:, W - 60:], axis=1)                 # cor do fundo por linha
d = np.linalg.norm(lab - ref[:, None, :], axis=2)
fg = np.clip((d - 4) / 12, 0, 1)                          # alfa suave (0 = fundo)
fg = cv2.GaussianBlur(fg, (0, 0), 1.2)
# fundo antigo suave em toda a imagem (convolução normalizada)
w = (fg < 0.05).astype(np.float32)
num = cv2.GaussianBlur(img * w[..., None], (0, 0), 60)
den = cv2.GaussianBlur(w, (0, 0), 60)[..., None] + 1e-4
old = num / den
lum = old.mean(axis=2, keepdims=True)
r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
target = np.array([b, g, r], np.float32)
new = target * (lum / np.median(lum[w > 0]))              # mantém o degradê de luz
out = img + (1 - fg)[..., None] * (new - old)
# reflexos azulados do fundo antigo no cabelo: neutraliza o azul e aquece levemente
o = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
bl = np.clip((131 - o[..., 2]) / 5, 0, 1)           # b* negativo = azul
o[..., 2] = o[..., 2] * (1 - bl) + (o[..., 2] * 0.2 + 128 * 0.8 + 4) * bl
o[..., 1] = o[..., 1] * (1 - bl) + (o[..., 1] * 0.5 + 128 * 0.5 + 2) * bl
out = cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8))
