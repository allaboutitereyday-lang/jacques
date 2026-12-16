"""walkturn (3), dashturn (4), pratfall (2), per docs/boards/turns.png.
Turns pass through one new front view: Jacques wrapped in his cape, high collar up (the Dracula cape swirl).
Pratfall: a limp fall, cape and ponytail blown up over him. usage: build_turns.py <idle1_dir> <out_dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from jparts import W, H, C, ORDER, blank, shifted, legs, sword, save_frames
from jfront import front_body, rotsprite, mirror as fmirror
IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
C = dict(C, k=(248, 234, 228), K=(218, 196, 196), q=(162, 136, 152))
S = lambda t, k: ('swing', t, k)
FACE = [  # front view head, 13 wide: swept-back blond hair, pale face, red eyes, fangs
    "....AAAAA....",
    "..AAHHHHHAA..",
    ".AHHHHIHHHHA.",
    ".AHIIIIIIIHA.",
    "AJIJJIIIJJIJA",
    "AJJkkkkkkkJJA",
    "AJkAAkkkAAkJA",
    "AJkrkkkkkrkJA",
    "AJkkkkKkkkkJA",
    ".AkkkkkkkkkA.",
    ".AKkkAAAkkKA.",
    "..AKkWkWkKA..",
    "...AAAAAAA...",
]


def put_grid(im, x0, y0, rows, pal=C):
    px = im.load()
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in pal and 0 <= x0 + i < W and 0 <= y0 + j < H: px[x0 + i, y0 + j] = pal[ch] + (255,)


def outline(im):
    px = im.load(); add = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and px[x + a, y + b][3] and px[x + a, y + b][:3] != C['A']
                                        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): add.append((x, y))
    for q in add: px[q] = C['A'] + (255,)
    return im


def front(dy=0, swirl=1):
    """Facing the camera, wrapped in the cape. swirl +1/-1: which way the fold lines sweep (the turn's direction)."""
    im = blank(); d = ImageDraw.Draw(im)
    for bx in (29, 35):                                          # boots
        d.rectangle([bx, 44 + dy // 2, bx + 3, 50], fill=C['l']); d.line([(bx, 50), (bx + 3, 50)], fill=C['m'])
        d.point((bx + 1, 45 + dy // 2), fill=C['c'])
    fan = [(25, 27), (20, 21), (22, 16), (27, 19), (39, 19), (44, 16), (46, 21), (41, 27)]   # high collar fanned behind the head
    d.polygon([(x, y + dy) for x, y in fan], fill=C['m'])
    for a, b in (((24, 25), (22, 18)), ((42, 25), (44, 18))): d.line([(a[0], a[1] + dy), (b[0], b[1] + dy)], fill=C['l'])
    d.polygon([(25, 25 + dy), (41, 25 + dy), (44, 30 + dy), (44, 46), (22, 46), (22, 30 + dy)], fill=C['m'])   # wrapped cape
    d.line([(25, 26 + dy), (40, 26 + dy)], fill=C['l'])                                                     # lit shoulder line
    for k in range(3):                                           # swirl folds, sweeping across the body
        x0 = 27 + k * 5
        d.line([(x0 - 3 * swirl, 28 + dy), (x0 + 4 * swirl, 44)], fill=C['l'])
    d.line([(22, 45), (44, 45)], fill=C['O']); d.line([(22, 44), (25, 44)], fill=C['O']) if swirl > 0 else d.line([(41, 44), (44, 44)], fill=C['O'])
    d.rectangle([31, 23 + dy, 35, 25 + dy], fill=C['k']); d.point((33, 25 + dy), fill=C['O'])  # neck, gold clasp
    put_grid(im, 27, 11 + dy, FACE)
    outline(im)
    px = im.load()                                               # rapier point peeking out under the hem
    for t in range(7):
        x, y = 43 + t, 41 + t
        if 0 <= x < W and y < H: px[x, y] = C['W'] + (255,); px[x, y + 1] = C['S'] + (255,) if y + 1 < 52 else px[x, y]
    return im


def single(im):
    f = {l: blank() for l in ORDER}; f['torso'] = im; return f


def mirror(im, cx=32):
    m = ImageOps.mirror(im); out = blank(); dx = (2 * cx + 1) - (W - 1) - 1
    out.alpha_composite(m, (max(dx, 0), 0), (max(-dx, 0), 0)); return out


def idle_frame(cape=(0, 0), tail=0):
    i = lambda n, dx=0, dy=0: shifted(f'{IDLE}/{n}.png', dx, dy)
    return {'cape': i('cape', *cape), 'legs': i('legs') if os.path.exists(f'{IDLE}/legs.png') else legs(((34, 35), (29, 35)), ('plant', 5, 49.0), ('plant', -5, 49.0)),
            'torso': i('torso'), 'ponytail': i('ponytail', 0, tail), 'head': i('head'), 'sword': i('sword'), 'arm': i('arm')}


def comp(f):
    im = blank()
    for l in ORDER: im.alpha_composite(f[l])
    return im


strip = lambda n: Image.open(f'sprites/{n}.png').convert('RGBA')
fr = lambda s, i: s.crop((i * 80, 0, i * 80 + 80, 56))
def three_quarter():
    """Body square to the camera, head and sword already turned to the new facing (Kiryu's walkturn 3)."""
    i = lambda n, dx=0, dy=0: shifted(f'{IDLE}/{n}.png', dx, dy)
    im = blank()
    for part in (i('ponytail', -1), front_body(salute=False, head=False, right_arm=False), i('head'), i('sword'), i('arm')): im.alpha_composite(part)
    return im


TQ = three_quarter()
WALKTURN = [single(fmirror(TQ)),                                 # 1 three-quarter, old facing (mirror of 3, as Kiryu)
            single(front_body()),                                # 2 square to the camera, blade up in salute
            single(TQ)]                                          # 3 three-quarter, new facing
ds, dst, dash = strip('dashstop_strip2'), strip('dashstart_strip2'), strip('dash_strip8')
DASHTURN = [single(mirror(fr(ds, 0))),                           # 1 skidding, still facing the old way
            single(front_body(dy=2)),                            # 2 low, square to the camera
            single(fr(dst, 0)),                                  # 3 crouched, now facing the new way
            single(fr(dst, 1))]                                  # 4 driving off into the dash


def prat(flap):
    """Kiryu's pratfall: a head-first dive about 25 degrees below horizontal, legs trailing up behind.
    Built upright (arm forward, blade hanging, legs straight back), then turned with RotSprite."""
    i = lambda n, dx=0, dy=0: shifted(f'{IDLE}/{n}.png', dx, dy)
    up = blank()
    for part in (i('cape', -flap, 0), legs(((34, 35), (29, 35)), S(8 + 6 * flap, 15), S(-14 + 4 * flap, 25)), i('torso'),
                 i('ponytail', -1, 0), i('head'), sword((47, 29), 95 - 6 * flap, length=22), i('arm')):
        up.alpha_composite(part)
    return single(place_mid(rotsprite(up, 115, (32, 33)), 34, 28))


def place_mid(im, cx, cy):
    bb = im.getbbox(); dx = cx - (bb[0] + bb[2]) // 2; dy = cy - (bb[1] + bb[3]) // 2
    return shifted_img(im, dx, dy)


def shifted_img(im, dx, dy):
    out = blank(); out.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0))); return out


def rotate_part(im, c):
    """Arm turned a quarter turn clockwise about the shoulder: hanging limp."""
    big = Image.new('RGBA', (W + 80, H + 80)); big.alpha_composite(im, (40, 40)); cx, cy = c[0] + 40, c[1] + 40
    tile = big.crop((cx - 40, cy - 40, cx + 40, cy + 40)).transpose(Image.Transpose.ROTATE_270)
    big = Image.new('RGBA', (W + 80, H + 80)); big.alpha_composite(tile, (cx - 40, cy - 40)); return big.crop((40, 40, 40 + W, 40 + H))


PRATFALL = [prat(0), prat(1)]
for name, frames in (('walkturn', WALKTURN), ('dashturn', DASHTURN), ('pratfall', PRATFALL)):
    save_frames(frames, OUT, name, crop=(0, 0, 80, 56)); os.replace(f'{OUT}/strip.png', f'{OUT}/{name}_strip.png')
