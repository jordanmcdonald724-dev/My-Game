"""The boar's pictures from the owner's set, and a tile of its fur for the deer. python tools/boar_coats.py <folder of BoarSculpt_*.png> <out folder>"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
IN, OUT = sys.argv[1:3]; rd = lambda n, m='RGB': Image.open(f'{IN}/{n}.png').convert(m)
op = rd('BoarSculpt_M_BoarBody_Opacity', 'L'); grey = rd('BoarSculpt_M_Colored_BaseColor'); white = np.asarray(rd('BoarSculpt_M_White_BaseColor')) / 255.; mask = np.asarray(rd('RGBColorMaskBoarSculpt')) / 255.
def save(a, n, size=2048, **k): a.resize((size, size), Image.LANCZOS).save(f'{OUT}/{n}.webp', method=6, **k); print(n, os.path.getsize(f'{OUT}/{n}.webp') // 1024, 'KB')
# red is fur, green the pale tips of it, blue the nose: another coat is the white skin under other dyes
fur, tip, nose = np.array([.30, .215, .15]), np.array([.86, .69, .50]), np.array([.34, .25, .23]); r, g, b = (mask[..., i:i + 1] for i in range(3)); own = np.asarray(grey) / 255.
g2 = np.clip(g * 1.5, 0, 1); dyed = white ** 1.5 * (fur * (1 - g2) + tip * g2) * 1.3; w = np.clip(r + 0 * b, 0, 1); brown = own * (1 - w) + dyed * w; brown = brown * (1 - b) + (white * nose) * b
for n, a in (('grey', grey), ('brown', Image.fromarray((np.clip(brown, 0, 1) * 255).astype(np.uint8)))): a = a.copy(); a.putalpha(op); save(a, 'boar_' + n, quality=84, alpha_quality=60)
save(rd('BoarSculpt_M_BoarBody_Normal'), 'boar_n', quality=86); save(rd('BoarSculpt_M_BoarBody_OcclusionRoughnessMetallic'), 'boar_orm', 1024, quality=80)
# ---- a square of the flank, its edges folded into each other so it can repeat, and its light taken out: only the lie of the hair is left
X, Y, N, F = 200, 830, 540, 110
def tile(a): a = np.asarray(a).astype(float)[Y:Y + N + F, X:X + N + F]; t = np.linspace(0, 1, F)[None, :, None]; a[:, :F] = a[:, :F] * t + a[:, N:N + F] * (1 - t); t = t.transpose(1, 0, 2); a[:F] = a[:F] * t + a[N:N + F] * (1 - t); return a[:N, :N]
c = tile(Image.fromarray((white * 255).astype(np.uint8))); soft = np.asarray(Image.fromarray(np.tile(c, (3, 3, 1)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(70))).astype(float)[N:2 * N, N:2 * N]; c = np.clip((c / soft - 1) * 3.2 + 1, .15, 1.9) * 128
save(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)), 'fur', 512, quality=88)
