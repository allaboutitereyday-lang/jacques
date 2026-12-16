"""Wall jump (8), side view, per docs/boards/walljump.png: tic-tac push off the wall behind him, tuck, the same
cape-wrapped roll as the double jump, then untuck into the peak. usage: build_walljump.py <idle1_dir> <djump_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build_dash_rig import solve, leg_pixels, to_img
IDLE, DJ, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 80, 56
P = {'A': (25, 20, 24), 'H': (255, 244, 190), 'I': (232, 196, 112), 'J': (170, 128, 70), 'r': (200, 16, 46), 'X': (110, 10, 30)}
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']
TAIL_BACK = ["...........AAAA...", "......AAAAAHHIIAA.", "..AAAJJIIIIHHIIIrA", "AAJJJIIIIIIIIIJJrr",
             ".AAJJJJIIIIIJJJJXX", "...AAAJJJJJJJJAAA.", "......AAAAAAAA...."]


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


def pose(dy, cape, tail, near, far, cape_dx=0, tail_back=False):
    hip = 35 + dy
    legs = to_img(leg_pixels(solve((29, hip), far), False, False), leg_pixels(solve((34, hip), near), True, False))
    return {'cape': part('cape', cape_dx, dy + cape), 'legs': legs, 'torso': part('torso', 0, dy),
            'ponytail': grid(8, 14 + dy + tail, TAIL_BACK) if tail_back else part('ponytail', 0, dy + tail),
            'head': part('head', 0, dy), 'sword': part('sword', 0, dy), 'arm': part('arm', 0, dy)}


def ball(n):
    return {l: Image.open(f'{DJ}/djump{n}_{l}.png').convert('RGBA') for l in ORDER}


S = lambda t, k: ('swing', t, k)
FRAMES = [
    pose(-1, 0, 0, S(-58, 28), S(78, 110), cape_dx=-1, tail_back=True),   # 1 tic-tac: near foot flat on the wall behind, far knee up, hair and cape thrown back
    pose(-2, 2, 2, S(30, 50), S(-10, 30)),                              # 2 push done: legs snapping through
    pose(-3, 1, 1, S(45, 120), S(35, 110)),                             # 3 tuck (same tuck as the jump)
    ball(3), ball(4), ball(5),                                          # 4-6 cape-wrapped roll (three quarter turns)
    pose(-3, 0, 0, S(38, 90), S(18, 78)),                               # 7 untucking
    pose(-3, -2, -2, S(30, 60), S(0, 45)),                              # 8 peak, hands off to the fall
]
bg = (110, 112, 128, 255)
z = Image.new('RGBA', (8 * 56, 50), bg)
for n, fr in enumerate(FRAMES):
    comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for l in ORDER:
        fr[l].save(f'{OUT}/walljump{n + 1}_{l}.png'); comp.alpha_composite(fr[l])
    comp.save(f'{OUT}/walljump{n + 1}.png'); z.alpha_composite(comp.crop((4, 4, 60, 54)), (n * 56, 0))
z.resize((z.width * 3, z.height * 3), Image.NEAREST).save(OUT + '/strip.png')
