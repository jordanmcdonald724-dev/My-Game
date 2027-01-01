"""Pictures for the farm pack's statues, out of the blend they came in. bpy's python for the first step, any python with Pillow for the second:
tools/statue_coat.py unpack <pack.blend> <folder>      then      tools/statue_coat.py coat <folder> <object> <out stem> [size] [red] [tint=r,g,b] [pale=r,g,b]
'red' turns black patches into red-brown, the colour of the old northern cattle; 'tint' dyes all of it, 'pale' only what is white"""
import sys, os
if sys.argv[1] == 'unpack':
    import bpy
    bpy.ops.wm.open_mainfile(filepath=sys.argv[2], use_scripts=False, load_ui=False)
    for i in bpy.data.images:
        if i.packed_file: n = os.path.basename(i.name); open(f"{sys.argv[3]}/{n if '.' in n else n + '.' + i.file_format.lower()}", 'wb').write(i.packed_file.data)
else:
    import glob; import numpy as np; from PIL import Image
    D, O, OUT = sys.argv[2:5]; z = int(sys.argv[5]) if len(sys.argv) > 5 else 2048; get = lambda k: Image.open(glob.glob(f'{D}/T_{O}_{k}.*')[0]).convert('RGB').resize((z, z), Image.LANCZOS); c = np.asarray(get('BaseColor')) / 255.
    if 'red' in sys.argv: l = c.max(2, keepdims=True); k = np.clip((.42 - l) / .2, 0, 1); c = c * (1 - k) + k * (l * .9 + .2) * np.array([.98, .52, .3]) * 1.05
    for o in sys.argv:
        if o[:5] in ('tint=', 'pale='): t = np.array([float(x) for x in o[5:].split(',')]); l = c.max(2, keepdims=True); k = np.clip((l - .42) / .2, 0, 1) * np.clip(1.5 - (l - c.min(2, keepdims=True)) / (l + .01) * 3, 0, 1) if o[0] == 'p' else 1; c = c * (1 - k) + c ** 1.25 * t * k
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(OUT + '.webp', quality=86, method=6); print(os.path.basename(OUT), os.path.getsize(OUT + '.webp') // 1024, 'KB', end=' ')
    n = get('Normal').resize((z // 2 if z > 1024 else z,) * 2, Image.LANCZOS); n.save(OUT + '_n.webp', quality=85, method=6); print('normal', os.path.getsize(OUT + '_n.webp') // 1024, 'KB')
