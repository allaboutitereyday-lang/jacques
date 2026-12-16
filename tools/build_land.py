"""Land (2) and landinglag (3), side view, per docs/boards/land.png.
usage: build_land.py <idle1_dir> <dash_key_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build_dash_rig import solve, leg_pixels, to_img
IDLE, DASH, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 80, 56
P = {'A': (25, 20, 24), 'H': (255, 244, 190), 'I': (232, 196, 112), 'J': (170, 128, 70), 'r': (200, 16, 46), 'X': (110, 10, 30)}
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']
TAIL_BACK = ["...........AAAA...", "......AAAAAHHIIAA.", "..AAAJJIIIIHHIIIrA", "AAJJJIIIIIIIIIJJrr",
             ".AAJJJJIIIIIJJJJXX", "...AAAJJJJJJJJAAA.", "......AAAAAAAA...."]


def shifted(path, dx, dy):
    im = Image.open(path).convert('RGBA'); out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0))); return out


def grid(x0, y0, rows):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in P: im.putpixel((x0 + i, y0 + j), P[ch] + (255,))
    return im


def legs(hips, near, far):
    (nx, ny), (fx, fy) = hips
    return to_img(leg_pixels(solve((fx, fy), far), False, True), leg_pixels(solve((nx, ny), near), True, True))


def idle_pose(dy, cape, tail, near=5, far=-5, tail_back=False):
    i = lambda n, dx=0, ddy=0: shifted(f'{IDLE}/{n}.png', dx, dy + ddy)
    return {'cape': i('cape', 0, cape), 'legs': legs(((34, 35 + dy), (29, 35 + dy)), ('plant', near, 49.0), ('plant', far, 49.0)),
            'torso': i('torso'), 'ponytail': grid(8, 14 + dy, TAIL_BACK) if tail_back else i('ponytail', 0, tail),
            'head': i('head'), 'sword': i('sword'), 'arm': i('arm')}


def hunch(dy):  # dash lean (contact key already sits 1 low) folded further down; cape and hair flop
    c = lambda n, dx=0, ddy=0: shifted(f'{DASH}/contact_{n}.png', dx, dy + ddy)
    i = lambda n, dx, ddy: shifted(f'{IDLE}/{n}.png', dx, dy + ddy)
    return {'cape': i('cape', 6, 2), 'legs': legs(((35, 36 + dy), (31, 36 + dy)), ('plant', 6, 49.0), ('plant', -6, 49.0)),
            'torso': c('torso'), 'ponytail': i('ponytail', 8, 2), 'head': c('head'), 'sword': c('sword'), 'arm': c('arm')}


FRAMES = {
    'land1': idle_pose(3, -1, 0, near=5, far=-6, tail_back=True),   # squash, cape/hair still coming down
    'land2': idle_pose(1, 2, 1),                                   # rise into guard, cape/hair overshoot below rest
    'landinglag1': hunch(3),                                       # hard landing: fold forward, blade swung down-back
    'landinglag2': idle_pose(2, 2, 1),                             # crouch, cape/hair settling
    'landinglag3': idle_pose(1, 1, 0),                             # guard
}
bg = (110, 112, 128, 255)
z = Image.new('RGBA', (len(FRAMES) * 52, 46), bg)
for n, (name, layers) in enumerate(FRAMES.items()):
    comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for l in ORDER:
        layers[l].save(f'{OUT}/{name}_{l}.png'); comp.alpha_composite(layers[l])
    z.alpha_composite(comp.crop((4, 8, 56, 54)), (n * 52, 0))
z.resize((z.width * 4, z.height * 4), Image.NEAREST).save(OUT + '/zoom.png')
