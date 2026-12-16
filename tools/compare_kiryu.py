"""Render a Jacques frame beside Kiryu's idle frame 1, both at in-game 2x, on a grey stage bg, then upscale."""
import sys
from PIL import Image
kiryu_dir, jac_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
k = Image.open(kiryu_dir + '/idle_strip56.png').convert('RGBA').crop((0, 0, 70, 48))
j = Image.open(jac_path).convert('RGBA')
# align feet: kiryu ground row 47, jacques ground row 51
k2 = k.resize((140, 96), Image.NEAREST); j2 = j.resize((j.width * 2, j.height * 2), Image.NEAREST)
H = max(96 + 8, j2.height); W = 140 + j2.width + 10
c = Image.new('RGBA', (W, H), (110, 112, 128, 255))
c.alpha_composite(k2, (0, H - 96 - 8)); c.alpha_composite(j2, (150, H - j2.height))
c.resize((W * 3, H * 3), Image.NEAREST).save(out)
