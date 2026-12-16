"""Attack hurtbox strip from a builder's per-layer frames: every body pixel (all layers but the sword) becomes hurtbox,
so the blade stays disjointed. usage: build_hurt_strip.py <frames_dir> <prefix> <count> <out_png>"""
import sys
from PIL import Image
D, P, N, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
first = Image.open(f'{D}/{P}1_torso.png'); w, h = first.size
strip = Image.new('RGBA', (w * N, h))
for n in range(1, N + 1):
    fr = Image.new('RGBA', (w, h))
    for l in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm'):
        fr.alpha_composite(Image.open(f'{D}/{P}{n}_{l}.png').convert('RGBA'))
    a = fr.getchannel('A').point(lambda v: 255 if v else 0)
    solid = Image.new('RGBA', (w, h), (0, 200, 0, 255)); solid.putalpha(a)
    strip.alpha_composite(solid, ((n - 1) * w, 0))
strip.save(OUT); print(OUT, strip.size)
