"""Crouch (3), side view, per docs/boards/crouch.png: half crouch, low octave guard, half crouch (RoA plays 1 down, 2 held, 3 up).
usage: build_crouch.py <idle1_dir> <out_dir>"""
import sys, os, math
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build_dash_rig import solve, leg_pixels, to_img
W, H = 80, 56
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']


def shifted(path, dx, dy):
    im = Image.open(path).convert('RGBA'); out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0))); return out


def legs(hips, near, far):
    (nx, ny), (fx, fy) = hips
    return to_img(leg_pixels(solve((fx, fy), far), False, True), leg_pixels(solve((nx, ny), near), True, True))
IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
C = {'A': (25, 20, 24), 'W': (255, 255, 255), 'S': (200, 206, 220), 'T': (118, 124, 146), 'r': (200, 16, 46), 'R': (255, 86, 98)}


def sword(hand, deg, length=26):
    """Rapier from the glove: lit white edge on top, steel under it, outline under that; blood near the tip; cup guard and pommel in dark steel."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); px = im.load()
    a = math.radians(deg); ux, uy = math.cos(a), math.sin(a)
    put = lambda x, y, c: (0 <= x < W and 0 <= y < H) and px.__setitem__((x, y), C[c] + (255,))
    blade = []
    for t in range(2, length + 1):
        p = (round(hand[0] + ux * t), round(hand[1] + uy * t))
        if p not in blade: blade.append(p)
    for n, (x, y) in enumerate(blade):
        put(x, y, 'r' if len(blade) - 8 <= n <= len(blade) - 6 else 'W'); put(x, y + 1, 'S')
    for x, y in blade:                                                   # outline under the steel
        if px[x, y + 2][3] == 0: put(x, y + 2, 'A')
    tx, ty = blade[-1]; put(tx + 1, ty, 'A'); put(tx + 1, ty + 1, 'A')
    gx, gy = round(hand[0] + ux), round(hand[1] + uy)            # cup guard across the blade
    for s in (-3, -2, -1, 0, 1, 2, 3):                                   # outline ring first, then the guard on top
        x, y = round(gx - uy * s), round(gy + ux * s)
        for ox, oy in ((1, 0), (0, -1), (0, 1)):
            if px[x + ox, y + oy][3] == 0: put(x + ox, y + oy, 'A')
    for s in (-2, -1, 0, 1, 2):
        put(round(gx - uy * s), round(gy + ux * s), 'S' if s < 0 else 'T')
    for s in (-3, 3): put(round(gx - uy * s), round(gy + ux * s), 'A')
    return im


def pose(dy, lean, arm_dy, deg, near, far, cape_dx=0, cape_dy=0, tail_dy=1):
    i = lambda n, dx=0, ddy=0: shifted(f'{IDLE}/{n}.png', dx, dy + ddy)
    hand = (47 + lean, 28 + dy + arm_dy)                                 # front of the idle glove
    return {'cape': i('cape', cape_dx, cape_dy), 'legs': legs(((34, 35 + dy), (29, 35 + dy)), ('plant', near, 49.0), ('plant', far, 49.0)),
            'torso': i('torso', lean // 2), 'ponytail': i('ponytail', lean // 2, tail_dy), 'head': i('head', lean),
            'sword': sword(hand, deg), 'arm': i('arm', lean, arm_dy)}


HALF = pose(3, 1, 1, 8, 6, -6, cape_dy=-1)                              # dropping: knees give, blade dips
LOW = pose(6, 2, 2, 26, 7, -7, cape_dx=-1, cape_dy=-1, tail_dy=2)        # held: deep knees, point low in octave at shin height
FRAMES = {'crouch1': HALF, 'crouch2': LOW, 'crouch3': HALF}
bg = (110, 112, 128, 255)
z = Image.new('RGBA', (3 * 64, 46), bg)
for n, (name, layers) in enumerate(FRAMES.items()):
    comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for l in ORDER:
        layers[l].save(f'{OUT}/{name}_{l}.png'); comp.alpha_composite(layers[l])
    comp.save(f'{OUT}/{name}.png'); z.alpha_composite(comp.crop((8, 8, 72, 54)), (n * 64, 0))
z.resize((z.width * 5, z.height * 5), Image.NEAREST).save(OUT + '/zoom.png')
