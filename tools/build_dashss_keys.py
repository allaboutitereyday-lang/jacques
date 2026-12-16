"""Key poses for dashstart (2) and dashstop (2), from idle frame 1 / dash contact parts + the leg rig.
usage: build_dashss_keys.py <idle1_dir> <dash_key_dir> <kiryu_sprites_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build_dash_rig import solve, leg_pixels, to_img
from PIL import ImageDraw
P = {'A': (25, 20, 24), 'C': (84, 84, 102), 'L': (50, 50, 64), 'M': (34, 32, 44), 'H': (255, 244, 190),
     'I': (232, 196, 112), 'J': (170, 128, 70), 'r': (200, 16, 46), 'X': (110, 10, 30), 'O': (220, 164, 40)}
IDLE, DASH, KDIR, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
W, H = 80, 56
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']


def part(src, name, dx=0, dy=0):
    im = Image.open(src + '/' + name + '.png').convert('RGBA')
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0)))
    return out


def legs(near_hip, far_hip, near_phase, far_phase):
    n = leg_pixels(solve(near_hip, near_phase), True, near_phase[0] == 'plant')
    f = leg_pixels(solve(far_hip, far_phase), False, far_phase[0] == 'plant')
    return to_img(f, n)


def idle_body(dx, dy, cape=(0, 0), tail=(0, 0)):
    return {'cape': part(IDLE, 'cape', dx + cape[0], dy + cape[1]), 'torso': part(IDLE, 'torso', dx, dy),
            'ponytail': part(IDLE, 'ponytail', dx + tail[0], dy + tail[1]), 'head': part(IDLE, 'head', dx, dy),
            'sword': part(IDLE, 'sword', dx, dy), 'arm': part(IDLE, 'arm', dx, dy)}


def dash_body(dy, cape=(0, 0), tail=(0, 0)):
    m = {'cape': 'contact_cape', 'torso': 'contact_torso', 'ponytail': 'contact_ponytail', 'head': 'contact_head',
         'sword': 'contact_sword', 'arm': 'contact_arm'}
    off = {'cape': cape, 'ponytail': tail}
    return {k: part(DASH, v, off.get(k, (0, 0))[0], dy + off.get(k, (0, 0))[1]) for k, v in m.items()}


def grid(x0, y0, rows):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in P: im.putpixel((x0 + i, y0 + j), P[ch] + (255,))
    return im


def cape_forward(pts, hi):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon(pts, fill=P['M'] + (255,)); d.line(hi, fill=P['L'] + (255,))
    px = im.load(); edge = [(x, y) for y in range(H) for x in range(W) if px[x, y][3] and any(
        px[x + a, y + b][3] == 0 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for q in edge: px[q] = P['A'] + (255,)
    for y in range(H):   # gold hem just inside the bottom outline
        for x in range(W):
            if px[x, y][3] and px[x, y][:3] != P['A'] and px[x, y + 1][:3] == P['A'] and y > 38:
                px[x, y] = P['O'] + (255,)
    return im


TAIL_FLIP = [  # ponytail flipped up and over the crown by the sudden stop; tie at the back of the head
    "..........AAAAAA..",
    ".......AAAHHHIIIAA",
    ".....AAIIIIIIIIJJA",
    "....AJJIIIJJJAAAA.",
    "...AJJIIJAAA......",
    "...AJIIJA.........",
    "..AJJIJA..........",
    "..AJIIJA..........",
    "..AJJIIA..........",
    "...AJrrA..........",
    "...ArXXA..........",
    "....AAA...........",
]

KEYS = {}
# dashstart 1: crouch to launch - body drops 2, leans 1 forward, knees bend
b = idle_body(1, 2, tail=(0, -1)); b['legs'] = legs((35, 37), (30, 37), ('plant', 3, 49.0), ('plant', -4, 49.0)); KEYS['dashstart1'] = b
# dashstart 2: deep lunge - dash lean dropped 1, front knee deep, back leg stretched behind on its toes
b = dash_body(1, cape=(2, 3), tail=(0, 2)); b['legs'] = legs((35, 37), (31, 37), ('plant', 6, 49.0), ('plant', -10, 47.5)); KEYS['dashstart2'] = b
# dashstop 1: skid - upright body set back 2 and down 3, front leg braced forward, back knee deep; cape/hair carry forward
b = idle_body(-2, 3)
b['cape'] = cape_forward([(27, 26), (24, 30), (23, 36), (25, 41), (31, 45), (40, 47), (50, 46), (47, 42), (40, 40), (34, 37), (31, 30)],
                         [(26, 31), (27, 38), (34, 43), (46, 45)])
b['ponytail'] = grid(16, 9, TAIL_FLIP); b['legs'] = legs((32, 38), (27, 38), ('plant', 9, 49.0), ('plant', -1, 49.0)); KEYS['dashstop1'] = b
# dashstop 2: rise out of the skid - body down 1, feet closing, cape/hair settling
b = idle_body(0, 1, cape=(3, 0), tail=(2, -1)); b['legs'] = legs((34, 36), (29, 36), ('plant', 4, 49.0), ('plant', -3, 49.0)); KEYS['dashstop2'] = b

bg = (110, 112, 128, 255)
sheet = Image.new('RGBA', (4 * 2 * 60, 46), bg)
kiryu = {'dashstart1': ('dashstart_strip2', 0), 'dashstart2': ('dashstart_strip2', 1),
         'dashstop1': ('dashstop_strip2', 0), 'dashstop2': ('dashstop_strip2', 1)}
for n, (name, layers) in enumerate(KEYS.items()):
    comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for l in ORDER:
        layers[l].save(f'{OUT}/{name}_{l}.png'); comp.alpha_composite(layers[l])
    s, f = kiryu[name]; k = Image.open(f'{KDIR}/{s}.png').convert('RGBA')
    sheet.alpha_composite(k.crop((f * 70 + 8, 0, f * 70 + 68, 48)).crop((0, 2, 60, 48)), (n * 120, 0))
    sheet.alpha_composite(comp.crop((6, 8, 66, 54)), (n * 120 + 60, 0))
sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(OUT + '/keys.png')
