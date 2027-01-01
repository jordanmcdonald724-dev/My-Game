"""The finishes weapons are made in, drawn from nothing: five metals, grip leather. python3 tools/arms_skin.py <out folder>; then the two bows' own pictures: ... bow <picture in> <out.webp>"""
import sys, numpy as np; from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates
if sys.argv[1] == 'bow': Image.open(sys.argv[2]).convert('RGB').resize((1024, 1024), Image.LANCZOS).save(sys.argv[3], quality=82); sys.exit()
N = 512; R = np.random.default_rng(7); Y, X = np.mgrid[0:N, 0:N] / N; out = sys.argv[1]
def noise(s, q=0): a = blur(R.standard_normal((N, N)), s if not q else (s, q), mode='wrap'); return (a - a.mean()) / a.std()
def save(n, a): Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f'{out}/{n}.webp', quality=86)
mix = lambda a, b, k: np.asarray(a) * (1 - k[..., None]) + np.asarray(b) * k[..., None]; st = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
fine = noise(.7) * .5 + noise(1.6) * .5; brush = noise(9, .6); cloud = noise(26) * .6 + noise(9) * .4; pits = st(1.5, 2.6, noise(2.2))
def metal(c, cl, br, fi): return np.asarray(c)[None, None] * (1 + cloud * cl + brush * br + fine * fi)[..., None]
rust = st(.05, 1.1, noise(14) * .7 + noise(5) * .45 + noise(2) * .2); a = metal((.43, .41, .39), .07, .03, .05); a = mix(a, metal((.33, .17, .085), .18, .02, .16), rust * .9); a = mix(a, metal((.13, .085, .06), .1, 0, .1), st(1.1, 2, noise(7)) * .8); save('m0', a)
a = metal((.56, .565, .57), .055, .035, .03); a = mix(a, metal((.3, .29, .28), .1, 0, .05), pits * .7); save('m1', a)
save('m2', metal((.76, .775, .79), .025, .05, .012))
# pattern welded: twisted rods lie side by side along the blade, each a run of slanted, wandering bands
def welded(light, dark, rods, turns, wob):
    u = X * rods; k = np.floor(u); f = u - k - .5; w = blur(R.standard_normal((N, N)), 11, mode='wrap'); w /= w.std(); v = blur(R.standard_normal((N, N)), 4, mode='wrap'); v /= v.std(); d = np.where(k % 2 > 0, 1, -1); phase = Y * turns + d * f * 1.55 + w * wob + v * .05 + np.sin(f * np.pi) ** 2 * .35; s = np.sin(phase * 2 * np.pi); b = st(-.45, .5, s + noise(1.1) * .12); seam = np.exp(-((abs(f) - .5) / .035) ** 2)
    return mix(mix(metal(dark, .05, .01, .05), metal(light, .03, .02, .02), b), metal(np.asarray(dark) * .7, .03, 0, .04), seam * .8)
save('m3', welded((.73, .74, .75), (.55, .56, .575), 8, 22, .2)); save('m4', welded((.55, .58, .62), (.29, .305, .335), 10, 26, .26)); save('m5', mix(welded((.43, .5, .49), (.26, .31, .31), 6, 16, .3), metal((.2, .2, .17), .2, 0, .1), st(.9, 2, cloud) * .6))
# ash, with the grain running along the shaft
g = noise(30, 1.1) * .5 + noise(60, 2.4) * .5; line = st(.9, 2.1, noise(24, .7)); save('wood', mix(metal((.72, .58, .42), .04, .02, .03) * (1 + g * .1)[..., None], metal((.42, .3, .19), .05, 0, .03), line * .7))
w = (Y * 20 + X * 1.5) % 1; ridge = np.sin(w * np.pi) ** .6; g = .5 + .34 * ridge + noise(1.3) * .045 + noise(.7) * .03 + cloud * .05; save('grip', np.repeat(g[..., None], 3, 2) * (1, .97, .94))
