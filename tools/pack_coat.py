"""Pictures of an animal from the owner's Unity packs. python tools/pack_coat.py <base colour> <normal> <occlusion> <out stem> [size]
The colour keeps the strands of its fur in the alpha, and the colour under them: the skin and the layer of fur share one picture"""
import sys, os
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; B, N, O, OUT = sys.argv[1:5]; S = int(sys.argv[5]) if len(sys.argv) > 5 else 2048; z = (S, S)
c = Image.open(B).convert('RGBA'); a = c.getchannel('A').resize(z, Image.LANCZOS); rgb = np.asarray(c.convert('RGB').resize(z, Image.LANCZOS)) / 255.; ao = np.asarray(Image.open(O).convert('L').resize(z, Image.LANCZOS))[..., None] / 255.
im = Image.fromarray((np.clip(rgb * (.35 + .65 * ao), 0, 1) * 255).astype(np.uint8)); im.putalpha(a); im.save(OUT + '.webp', quality=86, method=6, alpha_quality=50, exact=True); Image.open(N).convert('RGB').resize(z, Image.LANCZOS).save(OUT + '_n.webp', quality=84, method=6)
for f in (OUT + '.webp', OUT + '_n.webp'): print(os.path.basename(f), os.path.getsize(f) // 1024, 'KB')
