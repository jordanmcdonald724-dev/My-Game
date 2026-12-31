"""Paints the coats of the horse. Its picture is cut into hundreds of scraps, so every pixel first learns where on the horse it lies,
and patches, socks, a blaze and a dark mane are painted there. Saddle, straps and buckles keep their own colours.
python tools/coats.py public/models/bought/horse.glb outdir   -> horse_bay.webp, horse_pied.webp, horse_grey.webp"""
import json, struct, io, sys
import numpy as np
from PIL import Image, ImageFilter
b = open(sys.argv[1], 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + L]); B = 28 + L
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = B + v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(b, t, a['count'] * n, o).reshape(-1, n)
P = J['meshes'][0]['primitives'][0]; A = P['attributes']; pos = acc(A['POSITION']); nor = acc(A['NORMAL']); uv = acc(A['TEXCOORD_0']); jn = acc(A['JOINTS_0']); wt = acc(A['WEIGHTS_0']).astype(float); wt = wt / wt.sum(1, keepdims=True); ix = acc(P['indices']).reshape(-1, 3)
names = [J['nodes'][j]['name'] for j in J['skins'][0]['joints']]; print(names); print('box', pos.min(0), pos.max(0))
def part(*keys): m = np.array([any(k in n for k in keys) for n in names]); return (wt * m[jn]).sum(1)
img = next(i for i in J['images'] if i['name'] == 'Image_0'); v = J['bufferViews'][img['bufferView']]; o = B + v.get('byteOffset', 0); src = np.asarray(Image.open(io.BytesIO(b[o:o + v['byteLength']])).convert('RGB')).astype(np.float32) / 255; N = src.shape[0]
V = np.column_stack([pos, nor, part('Tail'), part('Head'), part('Neck'), part('Cannon'), part('Foot'), part('Lower')]).astype(np.float32); M = np.zeros((N, N, V.shape[1]), np.float32); hit = np.zeros((N, N), bool); T = uv * N
for a, q, c in ix:
    p0, p1, p2 = T[a], T[q], T[c]; x0, x1 = int(max(0, min(p0[0], p1[0], p2[0]) - 1)), int(min(N - 1, max(p0[0], p1[0], p2[0]) + 1)); y0, y1 = int(max(0, min(p0[1], p1[1], p2[1]) - 1)), int(min(N - 1, max(p0[1], p1[1], p2[1]) + 1))
    d = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
    if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
    X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); u = ((p1[1] - p2[1]) * (X - p2[0]) + (p2[0] - p1[0]) * (Y - p2[1])) / d; w = ((p2[1] - p0[1]) * (X - p2[0]) + (p0[0] - p2[0]) * (Y - p2[1])) / d; r = 1 - u - w; k = (u > -.35) & (w > -.35) & (r > -.35); inn = (u >= 0) & (w >= 0) & (r >= 0); s = hit[y0:y1 + 1, x0:x1 + 1]; k &= ~s | inn
    M[y0:y1 + 1, x0:x1 + 1][k] = (u[k][:, None] * V[a] + w[k][:, None] * V[q] + r[k][:, None] * V[c]); s |= inn
np.save(sys.argv[2] + '/horse_map.npy', M); print('covered', hit.mean())
x, y, z, nx, ny, nz, tail, head, neck, cannon, foot, lower = [M[..., i] for i in range(12)]
mx, mn = src.max(2), src.min(2); sat = (mx - mn) / np.maximum(mx, .02); warm = src[..., 0] - src[..., 2]
tack = np.clip((sat - .17) / .1, 0, 1) * np.clip((warm - .035) / .03, 0, 1); tack = np.asarray(Image.fromarray((tack * 255).astype('u1')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1))).astype(np.float32) / 255
lum = src @ np.array([.3, .59, .11]); rng = np.random.default_rng(5); G = rng.random((24, 24, 24)).astype(np.float32)
def noise(f, s=0):
    q = [np.mod(c * f + 7.3 + s * 3.1, 23) for c in (x, y, z)]; i = [c.astype(int) for c in q]; t = [c - k for c, k in zip(q, i)]; t = [c * c * (3 - 2 * c) for c in t]; r = 0
    for a in (0, 1):
        for c in (0, 1):
            for e in (0, 1): r = r + G[(i[0] + a) % 24, (i[1] + c) % 24, (i[2] + e) % 24] * (t[0] if a else 1 - t[0]) * (t[1] if c else 1 - t[1]) * (t[2] if e else 1 - t[2])
    return r
ss = lambda a, c, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (c - a), 0, 1))
size = float(np.ptp(pos, 0).max()); detail = np.clip(.62 + (lum - np.asarray(Image.fromarray((lum * 255).astype('u1')).filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255) * 1.3 + (lum - .45) * .22, .3, 1.25)[..., None]
C = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
mix = lambda a, c, k: a + (c - a) * k[..., None]
points = np.clip(ss(.35, .75, cannon + foot) + tail, 0, 1); sock = ss(.45, .7, foot + cannon * .55)
hc = pos[part('Head') > .8]; hx = float(hc[:, 0].mean()); print('head', hc.min(0), hc.max(0))
W = float(np.ptp(hc[:, 0])); 
mane = np.clip(ss(.45, .7, neck) * ss(.0, .5, ny) * ss(.1, .02, np.abs(x) / W * .5), 0, 1)
def save(n, col): out = np.clip(mix(np.clip(col * detail, 0, 1), src, tack), 0, 1); Image.fromarray((out * 255).astype('u1')).save(f'{sys.argv[2]}/horse_{n}.webp', quality=82)
n1 = noise(5.5 / size); n2 = noise(13 / size, 2); full = np.ones((N, N, 3), np.float32)
bay = mix(full * C('74432a'), full * C('4c2a1a'), ss(.4, .75, n1)); bay = mix(bay, full * C('9a6a48'), ss(.0, -.8, ny) * .5); bay = mix(bay, full * C('1d1613'), np.maximum(points, mane)); save('bay', bay)
patch = ss(.48, .52, n1 * .72 + n2 * .28); pied = mix(full * C('f4eee4'), full * C('2b211c'), patch); pied = mix(pied, full * C('2b211c'), ss(.4, .7, head) * .95); pied = mix(pied, full * C('f4eee4'), np.maximum(sock, tail * .9)); save('pied', pied)
Image.fromarray((src * 255).astype('u1')).save(f'{sys.argv[2]}/horse_grey.webp', quality=82)
