"""Jump key poses (side view, Kiryu's beats): crouch, stretch, tuck, peak, fall.
Upper body from idle frame 1 parts, legs from the fixed-length rig.
usage: build_jump_keys.py <idle1_dir> <kiryu_sprites_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build_dash_rig import solve, leg_pixels, to_img
IDLE, KDIR, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 80, 56
P = {'A': (25, 20, 24), 'H': (255, 244, 190), 'I': (232, 196, 112), 'J': (170, 128, 70), 'r': (200, 16, 46), 'X': (110, 10, 30)}
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']
NEAR_X, FAR_X = 34, 29


def part(name, dx=0, dy=0):
    im = Image.open(IDLE + '/' + name + '.png').convert('RGBA')
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0)))
    return out


def grid(x0, y0, rows):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in P: im.putpixel((x0 + i, y0 + j), P[ch] + (255,))
    return im


TAIL_UP = [  # ponytail streaming up and back on the fall; tie at the back of the head
    "AAA.......",
    "AJIAA.....",
    "AJIIIAA...",
    ".AJIIHIA..",
    "..AJIIHA..",
    "...AJIIA..",
    "....AJIA..",
    "....ArrA..",
    "....AXXA..",
    ".....AA...",
]


def body(dy, cape=0, tail=0, legs=None, tail_img=None):
    hip = 35 + dy
    n, f = legs
    lp = to_img(leg_pixels(solve((FAR_X, hip), f), False, f[0] == 'plant'), leg_pixels(solve((NEAR_X, hip), n), True, n[0] == 'plant'))
    return {'cape': part('cape', 0, dy + cape), 'legs': lp, 'torso': part('torso', 0, dy),
            'ponytail': tail_img if tail_img is not None else part('ponytail', 0, dy + tail),
            'head': part('head', 0, dy), 'sword': part('sword', 0, dy), 'arm': part('arm', 0, dy)}


KEYS = {
    # crouch: body down 3, knees bent deep, cape/hair a pixel behind
    'crouch': body(3, cape=-1, tail=-1, legs=(('plant', 3, 49.0), ('plant', -3, 49.0))),
    # stretch: take-off, body up 2, both legs hang straight with toes pointed, cape/hair dragged down
    'stretch': body(-2, cape=3, tail=2, legs=(('swing', -5, 8), ('swing', -18, 14))),
    # tuck: knees pulled up, cape/hair catching up
    'tuck': body(-3, cape=1, tail=1, legs=(('swing', 45, 120), ('swing', 35, 110))),
    # peak: legs loosen, cape/hair float up
    'peak': body(-3, cape=-2, tail=-2, legs=(('swing', 30, 60), ('swing', 0, 45))),
    # fall: legs reach down, cape/hair stream up
    'fall': body(-1, cape=-4, legs=(('swing', 12, 25), ('swing', -12, 35)), tail_img=grid(18, 8, TAIL_UP)),
}

bg = (110, 112, 128, 255)
KIRYU = {'crouch': ('jumpstart_strip2', 1, 2), 'stretch': ('jump_strip8', 0, 8), 'tuck': ('jump_strip8', 2, 8),
         'peak': ('jump_strip8', 4, 8), 'fall': ('jump_strip8', 7, 8)}
sheet = Image.new('RGBA', (len(KEYS) * 120, 50), bg)
for n, (name, layers) in enumerate(KEYS.items()):
    comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for l in ORDER:
        layers[l].save(f'{OUT}/{name}_{l}.png'); comp.alpha_composite(layers[l])
    s, f, cnt = KIRYU[name]; k = Image.open(f'{KDIR}/{s}.png').convert('RGBA'); fw = k.width // cnt
    sheet.alpha_composite(k.crop((f * fw + 6, 0, f * fw + 66, 48)), (n * 120, 2))
    sheet.alpha_composite(comp.crop((4, 4, 64, 54)), (n * 120 + 60, 0))
sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(OUT + '/keys.png')
z = Image.new('RGBA', (len(KEYS) * 50, 50), bg)
for n, name in enumerate(KEYS):
    comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for l in ORDER: comp.alpha_composite(KEYS[name][l])
    z.alpha_composite(comp.crop((10, 4, 60, 54)), (n * 50, 0))
z.resize((z.width * 5, z.height * 5), Image.NEAREST).save(OUT + '/zoom.png')
