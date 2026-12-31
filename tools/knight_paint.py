"""Paints the modular knight, who came without pictures. Real scans of mail, steel, leather and wool (CC0) are laid along each piece's own
layout; shading in the creases, wear on the edges, dirt from the ground up, woven borders, brass buckles and rims are painted over them.
Alpha is not see-through: it says how far a dye takes (255 not at all, 90 fully), so one knight can serve several lords.
python tools/knight_paint.py <work folder with kgeo.npz, ao_*.png, mat/> top|low|small"""
import sys
import numpy as np
from PIL import Image, ImageFilter
S, W = sys.argv[1], sys.argv[2]; G = np.load(S + '/kgeo.npz', allow_pickle=True); P = sorted({k.split('|')[0] for k in G.files}); rng = np.random.default_rng(3)
def raster(mat, N):
    B = {'id': np.full((N, N), -1, np.int16), 'pos': np.zeros((N, N, 3), np.float32), 'nor': np.zeros((N, N, 3), np.float32), 'mpu': np.ones((N, N), np.float32), 'comp': np.zeros((N, N), np.float32)}; hit = np.zeros((N, N), bool); names = []
    for n in P:
        ms = [str(x) for x in G[n + '|n']]
        if mat not in ms: continue
        V, NN, T, U, M = (G[f'{n}|{k}'] for k in 'VNTUM'); q = len(names); names.append(n); sel = M == ms.index(mat); T, U = T[sel], U[sel]
        a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum() / 2; d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; b = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2; mpu = np.sqrt(a / max(b, 1e-9))
        par = np.arange(len(V)); key = {}                                  # parts that hang together, by touching points
        for i, v in enumerate(np.round(V, 4)): par[i] = key.setdefault(tuple(v), i)
        def root(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for t in T: a0, b0, c0 = map(root, t); par[b0] = a0; par[root(c0)] = root(a0)
        R = np.array([root(i) for i in range(len(V))]); size = {r: float(np.ptp(V[R == r], 0).max()) for r in set(R[T].ravel())}
        X = np.column_stack([U[..., 0].ravel() % 1.00001, 1 - U[..., 1].ravel() % 1.00001]).reshape(-1, 3, 2) * N
        for k, t in enumerate(T):
            p0, p1, p2 = X[k]; x0, y0 = np.maximum(0, np.floor(X[k].min(0) - 2)).astype(int); x1, y1 = np.minimum(N - 1, np.ceil(X[k].max(0) + 2)).astype(int); d = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
            if abs(d) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); u = ((p1[1] - p2[1]) * (gx - p2[0]) + (p2[0] - p1[0]) * (gy - p2[1])) / d; w = ((p2[1] - p0[1]) * (gx - p2[0]) + (p0[0] - p2[0]) * (gy - p2[1])) / d; r = 1 - u - w; e = 2 / max(1, min(np.ptp(X[k], 0))); inn = (u >= 0) & (w >= 0) & (r >= 0); h = hit[y0:y1 + 1, x0:x1 + 1]; m = inn | ((u > -e) & (w > -e) & (r > -e) & ~h & (B['id'][y0:y1 + 1, x0:x1 + 1] < 0)); s = (slice(y0, y1 + 1), slice(x0, x1 + 1)); uu, ww, rr = u[m][:, None], w[m][:, None], r[m][:, None]
            B['id'][s][m] = q; q3 = uu * V[t[0]] + ww * V[t[1]] + rr * V[t[2]]; q3[:, 0] = np.abs(q3[:, 0]) if mat != 'face' else q3[:, 0]; B['pos'][s][m] = q3; B['nor'][s][m] = uu * NN[t[0]] + ww * NN[t[1]] + rr * NN[t[2]]; B['mpu'][s][m] = mpu; B['comp'][s][m] = size[R[t[0]]]; h |= inn
    B['hit'] = hit; B['names'] = names; return B
def tile(n, role, N, mpu, metres, rot=False):
    a = np.asarray(Image.open(f'{S}/mat/{n}_{role}.jpg').convert('RGB')).astype(np.float32) / 255; H, Wd = a.shape[:2]; y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; k = mpu / metres; fx, fy = x * k % 1 * Wd, y * k * Wd / H % 1 * H
    if rot: fx, fy = y * k % 1 * Wd, x * k % 1 * H
    s = float(np.median(mpu)) / metres * Wd / N                               # shrink first, or fine weaves turn to noise
    if s > 1.3: a = np.asarray(Image.fromarray((a * 255).astype('u1')).filter(ImageFilter.GaussianBlur(s * .42))).astype(np.float32) / 255
    i, j = fx.astype(int), fy.astype(int); u, v = (fx - i)[..., None], (fy - j)[..., None]; g = lambda q, r: a[r % H, q % Wd]
    o = g(i, j) * (1 - u) * (1 - v) + g(i + 1, j) * u * (1 - v) + g(i, j + 1) * (1 - u) * v + g(i + 1, j + 1) * u * v
    return o
lat = rng.random((32, 32, 32)).astype(np.float32)
def noise(p, f, s=0):
    q = np.mod(p * f + 5.1 + s * 3.7, 31); i = q.astype(int); t = q - i; t = t * t * (3 - 2 * t); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + lat[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + c) % 32] * (t[..., 0] if a else 1 - t[..., 0]) * (t[..., 1] if b else 1 - t[..., 1]) * (t[..., 2] if c else 1 - t[..., 2])
    return r
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def blur(a, r): # three box blurs make a fair Gaussian
    a = a.astype(np.float32); w = max(1, int(round(np.sqrt(4 * r * r + 1) / 2 - .5))); 
    for _ in range(3):
        for ax in (0, 1): b = np.concatenate([np.repeat(np.take(a, [0], ax), w + 1, ax), a, np.repeat(np.take(a, [-1], ax), w, ax)], ax); c = np.cumsum(b, ax, dtype=np.float64); n = a.shape[ax]; a = ((np.take(c, np.arange(2 * w + 1, 2 * w + 1 + n), ax) - np.take(c, np.arange(0, n), ax)) / (2 * w + 1)).astype(np.float32)
    return a
C = lambda h: np.array([(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)], np.float32); mix = lambda a, b, k: a + (b - a) * (k[..., None] if np.ndim(k) == np.ndim(a) - 1 and np.ndim(k) else k)
def rim(mask, px): # nearness to the border of a piece's islands
    m = mask.astype(np.float32); return np.clip(1 - (blur(m, px) - .5) * 2, 0, 1) * mask
def bump(h, k): gy, gx = np.gradient(h); return np.dstack([-gx * k, gy * k, np.zeros_like(h)])
def finish(name, B, col, rough, metal, nrm, dye, ao, size=None):
    N = col.shape[0]; un = B['id'] < 0; k = un.astype(np.float32); al = 255 - np.clip(dye, 0, 1) * 165; col = np.clip(col, 0, 1)
    f = [np.where(un, 0, c) for c in np.moveaxis(col, 2, 0)]; w = blur(1 - k, 6) + 1e-4; col = np.where(un[..., None], np.dstack([blur(c, 6) / w for c in f]), col)     # colour runs on past the edges
    n = nrm.copy(); n[..., 2] = 1; n[un] = (0, 0, 1); n /= np.linalg.norm(n, axis=2, keepdims=True); im = lambda a: Image.fromarray(np.clip(a * 255, 0, 255).astype('u1'))
    out = np.dstack([col * 255, al]).clip(0, 255).astype('u1'); I = Image.fromarray(out, 'RGBA'); J = im(np.dstack([ao, np.clip(rough, .05, 1), metal])); K = im(n * .5 + .5)
    if size: I, J, K = (x.resize((size, size), Image.LANCZOS) for x in (I, J, K))
    I.save(f'{S}/kt_{name}_c.png'); J.resize((I.size[0] // 2,) * 2, Image.LANCZOS).save(f'{S}/kt_{name}_r.png'); K.save(f'{S}/kt_{name}_n.png'); print(name, I.size)
def ground(B, ao): # shared by every cloth and leather: grime below the knee, soft unevenness
    p = B['pos']; g = ss(.62, .05, p[..., 2] + noise(p, 9) * .25 - .12) * (.35 + .5 * noise(p, 30, 1)); return g
def kit(which):
    mat = {'top': 'things_top', 'low': 'thihgs_down_shield'}[which]; N = 2048; B = raster(mat, N); p, nr, mpu = B['pos'], B['nor'], B['mpu']; ao = np.asarray(Image.open(f'{S}/ao_{mat}.png').convert('L').resize((N, N), Image.LANCZOS)).astype(np.float32) / 255; ao = blur(ao, 1.5)
    col = np.full((N, N, 3), .3, np.float32); rough = np.full((N, N), .8, np.float32); metal = np.zeros((N, N), np.float32); nrm = np.zeros((N, N, 3), np.float32); dye = np.zeros((N, N), np.float32); is_ = lambda *n: np.isin(B['id'], [B['names'].index(x) for x in n if x in B['names']]); n1, n2, n3 = noise(p, 6), noise(p, 22, 1), noise(p, 70, 2)
    def put(m, c, r, me, nn, k=1.0, d=None):
        col[m] = c[m]; rough[m] = (r[m] if np.ndim(r) else r); metal[m] = me; nrm[m] = nn[m] * k
        if d is not None: dye[m] = d[m]
    nmap = lambda *a, **k: tile(a[0], 'normal', *a[1:], **k) * 2 - 1
    def leather(m, base, metres=.16):
        t = tile('brown_leather', 'baseColor', N, mpu, metres); l = t.mean(2); l = l / l[m].mean(); c = C(base) * np.clip(l, .5, 1.6)[..., None]; e = rim(m, 7); c = mix(c, c * 1.75 + .05, e * ss(.35, .7, n2) * .6); c = mix(c, c * .55, ss(.55, .8, n1) * .5); put(m, c, .56 + .2 * n2, 0, nmap('brown_leather', N, mpu, metres), .9)
    def mail(m, tone=.62):
        t = tile('chainmail004', 'baseColor', N, mpu, .175); d = tile('chainmail004', 'displacement', N, mpu, .175).mean(2); c = np.clip(t * tone * (.5 + d[..., None] * .95), 0, 1); c = mix(c, C('4a3526') * (.4 + d[..., None]), ss(.58, .82, n1) * .45); put(m, c, .42 + .25 * n1, .85, nmap('chainmail004', N, mpu, .175), 1.1)
    def steel(m, tone=.62, brass=True, tint=(1, 1, 1)):
        t = tile('metal004', 'baseColor', N, mpu, .42); l = 1 + (t.mean(2) / t[m].mean() - 1) * .55; c = tone * np.clip(l, .55, 1.2)[..., None] * C('eef0f2') * np.array(tint, np.float32); ham = blur(noise(p, 58, 4), 2); e = rim(m, 9); c = mix(c, c * 1.35 + .04, e * ss(.4, .7, n3) * .7); c = mix(c, C('3a2a20'), np.clip(ss(.62, .85, n2) * .42 + (1 - ao) * .5 * ss(.3, .7, n2), 0, .8)); put(m, c, .3 + .2 * n1 + .22 * ss(.6, .85, n2), 1, nmap('metal004', N, mpu, .42) * .5 + bump(ham, 9), 1, np.full((N, N), 1., np.float32))
    def brass(m): c = C('a9833f') * (.72 + .5 * n2)[..., None]; c = mix(c, C('3c2b18'), (1 - ao) * .7); put(m, c, .36 + .2 * n1, 1, bump(blur(n3, 1), 4), 1); dye[m] = 0
    def wool(m, base, metres=.2, d=1.0):
        t = tile('caban', 'baseColor', N, mpu, metres).mean(2); t = t / t[m].mean(); h = tile('caban', 'displacement', N, mpu, metres).mean(2); c = C(base) * np.clip(t * (.82 + .36 * n1) * (.9 + .25 * (h - h[m].mean())), .3, 1.6)[..., None]; put(m, c, .93, 0, nmap('caban', N, mpu, metres), 1, np.full((N, N), d, np.float32))
    def band(m, v, lo, hi): # a tablet-woven border: gold thread on dark, in diamonds
        z = (v - lo) / (hi - lo); w = np.where(np.abs(nr[..., 1]) > np.abs(nr[..., 0]), p[..., 0], p[..., 1]) if v is p[..., 2] or True else 0; b = m & (z > 0) & (z < 1); q = (w / (hi - lo) * 1.0) % 1; di = np.abs(z - .5) + np.abs(q - .5); g = (di < .34) & (di > .2) | (di < .09) | (z < .1) | (z > .9); thread = .82 + .3 * ((z * 26 + q * 13) % 1 > .5); c = np.where(g[..., None], C('b08d4c'), C('2c2019')) * thread[..., None]; put(b, c, np.where(g, .55, .9), 0, bump(blur(g.astype(np.float32), 1.2), 3), 1); metal[b & g] = .35; dye[b] = 0
    small = B['comp'] < .062
    if which == 'top':
        mail(is_('SK_hauberk')); mail(is_('SK_hood'), .58); leather(is_('SK_gloves'), '4a2f1d'); leather(is_('SK_belt_1', 'SK_strap_1', 'SK_strap_2'), '3b2416', .12); leather(is_('SK_bag'), '6a4527'); m = is_('SK_cloak'); wool(m, 'b9b4ac'); z = p[..., 2]; lo = z[m].min(); hi = z[m].max(); x = np.abs(p[..., 0]); xm = x[m].max(); print('coat', lo, hi, xm); band(m, z, lo + .012, lo + .062); band(m & (z > lo + .3), x, xm - .055, xm - .008)
        brass(is_('SK_belt_1', 'SK_strap_1', 'SK_strap_2', 'SK_bag') & small)
    else:
        m = is_('SK_pants'); wool(m, '4a4038', .2, 0); leather(is_('SK_boots'), '3d2819'); leather(is_('SK_belt_3', 'SK_srtap_3'), '38220f', .12); brass(is_('SK_belt_3', 'SK_srtap_3') & small); steel(is_('SK_helmet', 'SK_shield_top', 'SK_shield_down')); steel(is_('SK_mask'), .5); h = is_('SK_helmet'); c = p[h].mean(0); r = np.hypot(p[..., 0] - c[0], p[..., 1] - c[1]); brass(h & (r > r[h].max() - .011)); s = B['mpu'] / N
        for n in ('SK_shield_top', 'SK_shield_down', 'SK_mask'): q = is_(n); brass(q & (rim(q, .009 / float(np.median(s[q]))) > .62))
        sole = is_('SK_boots') & (nr[..., 2] < -.6); col[sole] *= .45
    occ = np.clip(ao * 1.08, 0, 1) ** 1.35; g = ground(B, ao); cl = (metal < .5).astype(np.float32); col[:] = mix(col, C('54432f') * (.7 + .5 * n2)[..., None], g * (.3 + .5 * cl)); dye *= 1 - g * .5; rough[:] = np.clip(rough + g * .3, 0, 1); col *= mix(np.ones_like(col), C('7a6a5e') * 0 + occ[..., None], .82); finish(which, B, col, rough, metal, nrm, dye, occ)

# ---- skin: a townsman's face, moved over point by point. Pairs of points on both heads (front view, 0.5 mm steps from the tip of the nose)
PAIRS = [((232, 236), (240, 237)), ((260, 234), (262, 238)), ((290, 241), (283, 240)), ((320, 322), (320, 320)), ((320, 346), (320, 329)), ((286, 330), (290, 317)), ((263, 381), (274, 375)), ((290, 380), (296, 372)), ((320, 380), (320, 371)), ((320, 398), (320, 386)), ((320, 430), (320, 408)), ((320, 474), (320, 448)), ((320, 262), (320, 258)), ((320, 200), (320, 206)), ((240, 204), (240, 214)), ((280, 208), (284, 216)), ((320, 120), (320, 124)), ((240, 120), (240, 124)), ((210, 300), (222, 294)), ((215, 380), (228, 372)), ((250, 440), (258, 424)), ((250, 300), (256, 294)), ((205, 180), (215, 184)), ((320, 40), (320, 46)), ((260, 60), (262, 66))]
SIDE = [((234, 288), (226, 292)), ((352, 288), (318, 292)), ((290, 254), (270, 262)), ((290, 306), (270, 306)), ((100, 260), (105, 262)), ((200, 110), (200, 125)), ((60, 300), (66, 300)), ((300, 200), (285, 205)), ((420, 160), (400, 172)), ((420, 280), (400, 285)), ((400, 380), (380, 380))]
def skin():
    sys.path.insert(0, S); from scipy.spatial import cKDTree; F = np.load(S + '/m3head.npz'); KV, KT = G['SK_Head|V'], G['SK_Head|T']; kc, mc = np.array([0, -.0322, 1.7825]), np.array([0, .0474, 1.4725])
    def ray(V, T, o, d): # first thing met
        a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; e1, e2 = b - a, c - a; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s_ = o - a; u = f * (s_ * h).sum(1); q = np.cross(s_, e1); v = f * (q @ d); t = f * (e2 * q).sum(1); g = ok & (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & (t > 0); return None if not g.any() else o + d * t[g].min()
    A, B_ = [], []
    for (a, b), side in [(q, 0) for q in PAIRS] + [(q, 1) for q in SIDE]:
        for m in ((1, -1) if side or a[0] != 320 else (1,)):
            r = []
            for (V, T, c), q in (((KV, KT, kc), a), ((F['V'], F['T'], mc), b)):
                if side: o = np.array([m * 1., c[1] - (q[1] - 320) * .0005, c[2] - (q[0] - 320) * .0005]); d = np.array([-m * 1., 0, 0])
                else: o = np.array([m * (q[0] - 320) * .0005, -1., c[2] - (q[1] - 320) * .0005]); d = np.array([0, 1., 0])
                r.append(ray(V.astype(float), T, o, d))
            if r[0] is not None and r[1] is not None: A.append(r[0]); B_.append(r[1])
            else: print('missed', a, b, side, [x is None for x in r])
    A, B_ = np.array(A), np.array(B_); n = len(A); D = np.linalg.norm(A[:, None] - A[None], axis=2); L = np.block([[D + np.eye(n) * 1e-5, np.c_[np.ones(n), A]], [np.c_[np.ones(n), A].T, np.zeros((4, 4))]]); Wt = np.linalg.solve(L, np.r_[B_, np.zeros((4, 3))]); np.savez(S + '/warp.npz', A=A, B=B_)
    warp = lambda q: np.concatenate([np.linalg.norm(c[:, None] - A[None], axis=2) @ Wt[:n] + np.c_[np.ones(len(c)), c] @ Wt[n:] for c in np.array_split(q, max(1, len(q) // 40000))])
    print('pairs', n); R = raster('face', 1024); m = R['id'] >= 0; q = warp(R['pos'][m].astype(float))
    # dense points on the townsman's head, each knowing its place in his picture
    V, T, U = F['V'], F['T'], F['U']; w = np.random.default_rng(1).dirichlet((1, 1, 1), 260); pts = np.concatenate([(V[t][None] * w[..., None]).sum(1) for t in T]); uvs = np.concatenate([(u[None] * w[..., None]).sum(1) for u in U]); d, i = cKDTree(pts).query(q, k=4); wt = 1 / (d + 2e-4); uv0 = uvs[i[:, 0]]; far = np.abs(uvs[i] - uv0[:, None]).max(2) > .02; wt[far] = 0; uv = (uvs[i] * wt[..., None]).sum(1) / wt.sum(1, keepdims=True); print('gap mm', np.percentile(d[:, 0] * 1000, [50, 90, 99]).round(1))
    tex = np.asarray(Image.open(S + '/m3skin.png').convert('RGB')).astype(np.float32) / 255; H = tex.shape[0]; x, y = uv[:, 0] % 1 * H - .5, (1 - uv[:, 1] % 1) * H - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = (x - i)[:, None], (y - j)[:, None]; g = lambda a, b: tex[b % H, a % H]; c = g(i, j) * (1 - u) * (1 - v) + g(i + 1, j) * u * (1 - v) + g(i, j + 1) * (1 - u) * v + g(i + 1, j + 1) * u * v
    P3 = R['pos'][m]; ed = np.min([np.linalg.norm((P3 - A[k]) * np.array([1, .6, 1]), axis=1) for k in range(n) if abs(A[k][2] - 1.8235) < .0035 and abs(abs(A[k][0]) - .03) < .018 and A[k][1] < -.05], 0); red = c[:, 0] - c[:, 1]; base = np.median(c[(ed > .012) & (ed < .03)], 0); k = ss(.034, .014, ed) * ss(red[(ed > .012) & (ed < .03)].mean() - .02, red[(ed > .012) & (ed < .03)].mean() + .05, red); c = mix(c, base * np.array([.86, .74, .7]), k * .92); dark = c.mean(1) < base.mean() * .5; c[dark & (ed < .02)] = base * .55
    N = 1024; col = np.zeros((N, N, 3), np.float32); col[m] = c; p = R['pos']; ao = np.asarray(Image.open(S + '/ao_face.png').convert('L')).astype(np.float32) / 255; ao = blur(ao, 1.2); nz = noise(p, 260, 1) - .5; nz2 = noise(p, 90, 2) - .5; col *= (1 + nz2 * .1)[..., None]; col[:] = mix(col, C('8a3f2c'), ss(.5, .75, noise(p, 34, 3)) * .1); col *= mix(np.ones_like(col), np.dstack([ao ** .62, ao ** .7, ao ** .72]), .75); finish('face', R, col, .52 + nz * .15, np.zeros((N, N)), bump(blur(nz, .8), 2.2), np.zeros((N, N)), ao); tone = np.median(c[(R['pos'][m][:, 2] < 1.72)], 0); print('tone', tone)
    R = raster('body', 512); p = R['pos']; N = 512; ao = np.asarray(Image.open(S + '/ao_body.png').convert('L').resize((N, N))).astype(np.float32) / 255; col = np.ones((N, N, 3), np.float32) * tone * (1 + (noise(p, 60) - .5) * .16)[..., None]; col = mix(col, C('9a4c38'), ss(.5, .8, noise(p, 40, 2)) * .18); col *= mix(np.ones_like(col), ao[..., None], .7); finish('body', R, col, np.full((N, N), .55), np.zeros((N, N)), bump(noise(p, 260), 2), np.zeros((N, N)), ao)
    # eyes: distance from the axis of sight, measured on the ball itself
    R = raster('Eyes', 256); N = 256; p = R['pos']; m = R['id'] >= 0; q = p[m]; cx = (q[:, 0].min() + q[:, 0].max()) / 2; cz = (q[:, 2].min() + q[:, 2].max()) / 2; r = np.hypot(p[..., 0] - cx, p[..., 2] - cz) * 1000; front = p[..., 1] < np.median(q[:, 1]); a = np.arctan2(p[..., 2] - cz, p[..., 0] - cx); fib = .5 + .5 * np.sin(a * 37 + np.sin(a * 11) * 3); col = np.ones((N, N, 3), np.float32) * C('c9c3ba'); col = mix(col, C('b88a78'), ss(9, 15, r) * .35); iris = mix(np.ones((N, N, 3), np.float32) * C('4d6a78'), C('8fa9ac'), fib * .5); iris = mix(iris, C('8a7a4e'), ss(4, 2, r) * .6); iris = mix(iris, C('16202a'), ss(4.6, 5.8, r)); col = np.where(((r < 5.9) & front)[..., None], iris, col); col = np.where(((r < 2.3) & front)[..., None], C('050505'), col); print('eye r', np.percentile(r[m], [0, 50, 100]).round(1)); finish('eye', R, col, np.full((N, N), .08), np.zeros((N, N)), np.zeros((N, N, 3), np.float32), np.zeros((N, N)), np.ones((N, N)))
if W in ('top', 'low'): kit(W)
else: skin()
