"""Cloth, fur, leather and ring mail for the wardrobe. bpy's python first takes the owner's own pictures out of the file:
tools/wardrobe_skin.py take <wardrobe.blend> <expansion.blend> <folder>; then python3 tools/wardrobe_skin.py make <folder> <bought folder> <arms folder>"""
import sys, os
if sys.argv[1] == 'take':
    import bpy
    for f in sys.argv[2:4]:
        bpy.ops.wm.open_mainfile(filepath=f, use_scripts=False, load_ui=False)
        for i in bpy.data.images:
            if i.size[0]: i.filepath_raw = os.path.join(sys.argv[4], i.name.split('.')[0] + '.png'); i.file_format = 'PNG'; i.save()
    sys.exit()
import numpy as np; from PIL import Image
SRC, B, A = sys.argv[2:5]; rd = lambda n: np.asarray(Image.open(f'{SRC}/{n}.png').convert('RGB'), float) / 255; sv = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f, quality=86)
def grey(n, mean, keep=1): g = rd(n) @ (.3, .59, .11); g = (1 + (g / g.mean() - 1) * keep) * mean; sv(np.repeat(np.clip(g, 0, 1)[..., None], 3, 2), f'{B}/w_{n.split("_")[-1].lower()}.webp')
grey('Saltblue_Wool', .74); grey('Oat_Linen', .8); grey('Weathered_Leather', .62, .45); grey('Dark_Fur', .55); sv(rd('Woven_Interlace') if os.path.exists(f'{SRC}/Woven_Interlace.png') else rd('Tablet_Woven_Interlace'), f'{B}/w_band.webp')
sv(rd('Wool_Weave_Normal'), f'{B}/w_wool_n.webp'); sv(rd('Leather_Grain_Normal'), f'{B}/w_leather_n.webp')
# ring mail: every ring passes through four others. Rows lean one way and the other; a height field gives both the light and the bumps
N = 512; K = 12; ROW = 14; Y, X = np.mgrid[0:N, 0:N]; H = np.zeros((N, N)); px = N / K; py = N / ROW; R = px * .66; wire = px * .135
for row in range(-1, ROW + 1):
    for col in range(-1, K + 2):
        cx, cy = (col + (.5 if row % 2 else 0)) * px, (row + .5) * py; dx, dy = X - cx, (Y - cy) * 1.06; d = np.hypot(dx, dy); tilt = (dx / R) * (1 if row % 2 else -1) * .5 + dy / R * .45; h = np.sqrt(np.clip(1 - ((d - R * .78) / wire) ** 2, 0, 1)); z = np.where(h > 0, 1 + tilt + h * .75, 0); H = np.maximum(H, z)
H = H / H.max(); gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 5; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 5; n = np.dstack([-gx, gy, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True); sv(n * .5 + .5, f'{A}/mail_n.webp')
lit = np.clip(n @ np.array([-.35, .6, .72]), 0, 1); v = np.where(H > .02, .2 + .62 * lit ** 1.4 * (.45 + .55 * H) + .25 * lit ** 12, .05); sv(np.repeat(v[..., None], 3, 2), f'{A}/mail.webp')
