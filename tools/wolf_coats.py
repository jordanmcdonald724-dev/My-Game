"""The wolf's pictures, from the owner's three files. bpy's python: tools/wolf_coats.py <folder with Wolf_*.blend> <out folder>"""
import bpy, sys, os, glob, subprocess
IN, OUT = sys.argv[1:3]
for f in sorted(glob.glob(IN + '/Wolf_*.blend')):
    c = os.path.basename(f)[5:-6].lower(); bpy.ops.wm.open_mainfile(filepath=f, use_scripts=False, load_ui=False)
    for i in bpy.data.images:
        n = i.name.lower(); part = 'hair' if 'hair' in n else 'body'; kind = 'color' if 'basecolor' in n else 'normal' if 'normal' in n else None
        if not kind or not i.packed_file: continue
        p = f'{OUT}/{c}_{part}_{kind}.png'; open(p, 'wb').write(i.packed_file.data); print(p, i.depth, list(i.size))
