"""Jump start (2) and jump (8) frames, side view, from the approved keys plus blended in-betweens.
usage: build_jump.py <idle1_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build_dash_rig import solve, leg_pixels, to_img
IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
W, H = 80, 56
P = {'A': (25, 20, 24), 'H': (255, 244, 190), 'I': (232, 196, 112), 'J': (170, 128, 70), 'r': (200, 16, 46), 'X': (110, 10, 30)}
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']
NEAR_X, FAR_X = 34, 29
TAIL_BACK = ["...........AAAA...", "......AAAAAHHIIAA.", "..AAAJJIIIIHHIIIrA", "AAJJJIIIIIIIIIJJrr",
             ".AAJJJJIIIIIJJJJXX", "...AAAJJJJJJJJAAA.", "......AAAAAAAA...."]  # dash ponytail, tie at the idle tie
TAIL_UP = ["AAA.......", "AJIAA.....", "AJIIIAA...", ".AJIIHIA..", "..AJIIHA..", "...AJIIA..",
           "....AJIA..", "....ArrA..", "....AXXA..", ".....AA..."]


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


def pose(dy, cape, tail, near, far, cape_dx=0, tail_up=None, tail_back=False):
    hip = 35 + dy
    legs = to_img(leg_pixels(solve((FAR_X, hip), far), False, far[0] == 'plant'),
                  leg_pixels(solve((NEAR_X, hip), near), True, near[0] == 'plant'))
    return {'cape': part('cape', cape_dx, dy + cape), 'legs': legs, 'torso': part('torso', 0, dy),
            'ponytail': grid(18, tail_up, TAIL_UP) if tail_up is not None else grid(8, 14 + dy + tail, TAIL_BACK) if tail_back else part('ponytail', 0, dy + tail),
            'head': part('head', 0, dy), 'sword': part('sword', 0, dy), 'arm': part('arm', 0, dy)}


S = lambda t, k: ('swing', t, k)
JUMPSTART = [
    pose(1, 0, 0, ('plant', 3, 49.0), ('plant', -3, 49.0)),            # half crouch
    pose(3, -1, -1, ('plant', 3, 49.0), ('plant', -3, 49.0)),          # KEY crouch
]
JUMP = [
    pose(-2, 3, 2, S(-5, 8), S(-18, 14)),                              # KEY stretch
    pose(-3, 2, 2, S(20, 60), S(10, 55)),                              # knees coming up
    pose(-3, 1, 1, S(45, 120), S(35, 110)),                            # KEY tuck
    pose(-3, 0, 0, S(38, 90), S(18, 78)),                              # untucking
    pose(-3, -2, -2, S(30, 60), S(0, 45)),                             # KEY peak
    pose(-2, -3, -1, S(20, 40), S(-6, 40), tail_back=True),                            # tipping over
    pose(-1, -4, 0, S(12, 25), S(-12, 35), tail_up=7),                 # KEY fall
    pose(-1, -4, 0, S(10, 20), S(-14, 30), cape_dx=-1, tail_up=6),     # fall, hair/cape flutter (held)
]
bg = (110, 112, 128, 255)
for name, frames in (('jumpstart', JUMPSTART), ('jump', JUMP)):
    for i, layers in enumerate(frames):
        for l in ORDER: layers[l].save(f'{OUT}/{name}{i + 1}_{l}.png')
allf = JUMPSTART + JUMP
z = Image.new('RGBA', (len(allf) * 46, 50), bg)
for n, layers in enumerate(allf):
    comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for l in ORDER: comp.alpha_composite(layers[l])
    z.alpha_composite(comp.crop((12, 4, 58, 54)), (n * 46, 0))
z.resize((z.width * 3, z.height * 3), Image.NEAREST).save(OUT + '/strip.png')
