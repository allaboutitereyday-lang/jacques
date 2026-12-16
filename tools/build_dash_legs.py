"""Dash legs for all 8 frames taken straight from Kiryu's dash_strip8 (same method as idle/walk):
colour-remapped, stretched to Jacques's leg length (feet rows 1:1), with the thigh tops that Kiryu's
jacket hid filled in coat shadow so the legs join the coat hem with no holes.
usage: build_dash_legs.py <kiryu_sprites_dir> <key_layer_dir> <out_dir> [dx]"""
import sys, os
from PIL import Image
KDIR, LDIR, OUT = sys.argv[1:4]; DX = int(sys.argv[4]) if len(sys.argv) > 4 else -8
os.makedirs(OUT, exist_ok=True)
W, H = 80, 56
P = {'A': (25, 20, 24), 'C': (84, 84, 102), 'L': (50, 50, 64), 'M': (34, 32, 44)}
KMAP = {(0, 0, 0): 'A', (138, 80, 160): 'L', (200, 116, 233): 'C', (107, 62, 125): 'M', (66, 39, 79): 'M',
        (63, 107, 34): 'L', (146, 248, 79): 'C', (113, 191, 61): 'L'}
LEG = {(138, 80, 160), (200, 116, 233), (107, 62, 125), (66, 39, 79), (63, 107, 34), (146, 248, 79), (113, 191, 61)}
# Jacques row -> Kiryu row. Feet rows 1:1, shins/thighs stretched (as idle/walk), plus Kiryu rows 33-37
# so a knee raised up under the jacket is kept.
ROWS = {jy: ky for jy, ky in zip(range(32, 52), [33, 34, 35, 35, 36, 37, 38, 39, 39, 40, 40, 41, 41, 42, 43, 43, 44, 45, 46, 47])}
k = Image.open(KDIR + '/dash_strip8.png').convert('RGBA')


def frame_legs(f):
    g = {}
    for jy, ky in ROWS.items():
        for kx in range(70):
            p = k.getpixel((f * 70 + kx, ky))
            if p[3] and p[:3] in KMAP:
                g[(kx + DX, jy)] = KMAP[p[:3]]
    fill = {q for q, c in g.items() if c != 'A'}
    # drop outline that only belonged to the jacket (not touching any leg fill)
    g = {q: c for q, c in g.items() if c != 'A' or any((q[0] + a, q[1] + b) in fill for a in (-1, 0, 1) for b in (-1, 0, 1))}
    return g


def to_img(g):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for (x, y), c in g.items():
        if 0 <= x < W and 0 <= y < H:
            im.putpixel((x, y), P[c] + (255,))
    return im


def seal(g, torso):
    """Fill transparent pixels between the coat hem and the leg tops (holes Kiryu's jacket covered)."""
    t = {(x, y) for x in range(W) for y in range(H) if torso.getpixel((x, y))[3]}
    solid = set(g) | t
    ys = [y for (_, y) in g]
    hem = max(y for (_, y) in t)
    top = min(ys)
    # rows from the hem down to 3 rows under it: fill gaps that are bounded left and right by solid pixels
    for y in range(min(top, hem), hem + 4):
        xs = sorted(x for (x, yy) in solid if yy == y)
        if not xs:
            continue
        for x in range(xs[0], xs[-1] + 1):
            if (x, y) in solid:
                continue
            l = any((x - d, y) in solid for d in range(1, 4)); r = any((x + d, y) in solid for d in range(1, 4))
            up = any((x, y - d) in solid for d in range(1, 4))
            if l and r and up:
                g[(x, y)] = 'M'
    # re-outline open edges of the filled area
    fillset = {q for q, c in g.items() if c != 'A'}
    for (x, y) in list(fillset):
        for a, b in ((1, 0), (-1, 0), (0, 1)):
            q = (x + a, y + b)
            if q not in g and q not in t:
                g[q] = 'A'
    return g


bg = (110, 112, 128, 255)
sheet = Image.new('RGBA', (8 * 56, 44), bg)
for f in range(8):
    key = 'contact' if f in (0, 1, 4, 5) else 'flight'
    torso = Image.open(f'{LDIR}/{key}_torso.png').convert('RGBA')
    g = seal(frame_legs(f), torso)
    legs = to_img(g); legs.save(f'{OUT}/f{f + 1}_legs.png')
    comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cdy = {0: -1, 2: 1, 4: -1, 6: 1}.get(f, 0)
    for l in ['cape', 'torso', 'ponytail', 'legs', 'head', 'sword', 'arm']:
        im = legs if l == 'legs' else Image.open(f'{LDIR}/{key}_{l}.png').convert('RGBA')
        if l in ('cape', 'ponytail') and cdy:
            s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s.alpha_composite(im, (0, cdy)) if cdy > 0 else s.alpha_composite(im.crop((0, -cdy, W, H))); im = s
        comp.alpha_composite(im)
    sheet.alpha_composite(comp.crop((4, 10, 60, 54)), (f * 56, 0))
sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(OUT + '/preview.png')
