"""Attack hurtbox strip from a builder's per-layer frames. Hurtbox sprites are NOT shrunk by small_sprites, so they are
drawn at 2x (game pixels), as Kiryu's are; set their offset to 2x the sprite origin in load.gml.
Only the body counts (legs, torso, head, sword arm): the cape and ponytail would make the box balloon whenever they
flare, and the blade stays disjointed. Small gaps are closed so the box reads as one solid shape.
usage: build_hurt_strip.py <frames_dir> <prefix> <count> <out_png>"""
import sys
from PIL import Image, ImageFilter
D, P, N, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
S = 2
first = Image.open(f'{D}/{P}1_torso.png'); w, h = first.size
strip = Image.new('RGBA', (w * S * N, h * S))
for n in range(1, N + 1):
    fr = Image.new('RGBA', (w, h))
    for l in ('legs', 'torso', 'head', 'arm'):
        fr.alpha_composite(Image.open(f'{D}/{P}{n}_{l}.png').convert('RGBA'))
    a = fr.getchannel('A').point(lambda v: 255 if v else 0)
    a = a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))       # close 1px gaps between parts
    a = a.resize((w * S, h * S), Image.NEAREST)
    solid = Image.new('RGBA', (w * S, h * S), (0, 255, 0, 255)); solid.putalpha(a)
    strip.alpha_composite(solid, ((n - 1) * w * S, 0))
strip.save(OUT); print(OUT, strip.size)
