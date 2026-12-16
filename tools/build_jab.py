"""Jab (11), side view, per docs/boards/jab.png: one lunging thrust (hit 1), then a looping flurry of stabs high and low
with afterimage tips (frames 4-7 loop in game), a deep finishing thrust with a glint and the cape flaring back, recovery.
Canvas widened to 112 so the extended blade fits; origin stays (32,51). usage: build_jab.py <idle1_dir> <out_dir>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import jparts
jparts.W = 112
from jparts import C, shifted, legs, sword, glint, save_frames, blank
from jfront import rotsprite
IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
W, H = jparts.W, jparts.H
C = dict(C, N=(150, 98, 24))


def pad(im):
    out = blank(); out.alpha_composite(im); return out


def put(im, x, y, c):
    if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), C[c] + (255,))


def arm_ext(sh, ang, reach=10):
    """Sword arm straight out from the shoulder: lit sleeve top, shaded under, gold glove (as the idle glove), outline.
    Returns (image, sword hand point)."""
    im = blank(); a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    shade = {-1: 'c', 0: 'l', 1: 'l', 2: 'm'}
    t = 0.0
    while t <= reach:
        for k, col in shade.items(): put(im, round(sh[0] + ux * t + nx * k), round(sh[1] + uy * t + ny * k), col)
        t += 0.5
    glove = {-1: 'G', 0: 'O', 1: 'N'}
    for t in (reach + 1, reach + 2, reach + 3, reach + 4):
        for k, col in glove.items():
            put(im, round(sh[0] + ux * t + nx * (k + 0.5)), round(sh[1] + uy * t + ny * (k + 0.5)), 'O' if t == reach + 4 and col == 'G' else col)
    px = im.load(); add = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3] == 0 and any(0 <= x + p < W and 0 <= y + q < H and px[x + p, y + q][3] for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for q in add: px[q] = C['A'] + (255,)
    hx, hy = round(sh[0] + ux * (reach + 5)), round(sh[1] + uy * (reach + 5) + ny * -0.5)
    return im, (hx, hy)


def tip_of(hand, deg, length=26):
    a = math.radians(deg); return hand[0] + math.cos(a) * length, hand[1] + math.sin(a) * length, math.cos(a), math.sin(a)


def speed(im, hand, deg, offs, length, lead=0, bright=3):
    """Speed lines parallel to the blade, ending `lead` px beyond the tip: steel trail, white head. No outline (FX)."""
    tx, ty, ux, uy = tip_of(hand, deg); nx, ny = -uy, ux
    for o, back in offs:
        for t in range(length):
            d = lead - back - t
            put(im, round(tx + ux * d + nx * o), round(ty + uy * d + ny * o), 'W' if t < bright else 'S')


def tips(im, hand, deg, rows):
    """Afterimage points of the flurry (Undyne's jab): a short white dart with a steel shaft at each (perp offset, forward lead)."""
    tx, ty, ux, uy = tip_of(hand, deg); nx, ny = -uy, ux
    for o, f in rows:
        for t in range(10):
            d = f - t
            put(im, round(tx + ux * d + nx * o), round(ty + uy * d + ny * o), 'W' if t < 4 else 'S')
        put(im, round(tx + ux * (f + 3) + nx * o), round(ty + uy * (f + 3) + ny * o), 'S')


GARDE = (('plant', 5, 49.0), ('plant', -5, 49.0))
HALF = (('plant', 8, 49.0), ('plant', -6, 49.0))
LUNGE = (('plant', 11, 49.0), ('plant', -8, 49.0))
DEEP = (('plant', 13, 49.0), ('plant', -10, 49.0))


def pose(dy, lean, deg, ext=None, arm=(0, 0), stance=GARDE, cape=(0, 0), flare=0, tail=0, fx=None, spark=None):
    i = lambda n, dx=0, ddy=0: pad(shifted(f'{IDLE}/{n}.png', dx, dy + ddy))
    sh = (37 + lean // 2, 26 + dy)
    if ext is not None:
        a_im, hand = arm_ext(sh, ext)
    else:
        a_im, hand = i('arm', arm[0] + lean // 2, arm[1]), (47 + arm[0] + lean // 2, 28 + dy + arm[1])
    sw = sword(hand, deg)
    if fx: fx(sw, hand, deg)
    if spark:
        tx, ty, _, _ = tip_of(hand, deg); glint(sw, round(tx) + spark[0], round(ty) + spark[1], spark[2])
    cp = i('cape', *cape)
    if flare: cp = rotsprite(cp, flare, (31 + lean // 2, 26 + dy))
    return {'legs': pad(legs(((34 + lean // 2, 35 + dy), (29 + lean // 2, 35 + dy)), *stance)),
            'torso': i('torso', lean // 2), 'head': i('head', lean), 'arm': a_im, 'sword': sw,
            'ponytail': i('ponytail', lean // 2 - (1 if tail else 0), -tail), 'cape': cp}


thrust_lines = lambda s, h, d: speed(s, h, d, ((-3, 6), (3, 4)), 9)
thrust_fade = lambda s, h, d: speed(s, h, d, ((-3, 10), (3, 8)), 5, bright=0)
high = lambda s, h, d: tips(s, h, d, ((-7, 0), (-3, 5), (4, 2)))
low = lambda s, h, d: tips(s, h, d, ((7, 0), (3, 5), (-4, 2)))
pull_hi = lambda s, h, d: speed(s, h, d, ((-5, -3), (3, -5)), 5, lead=6, bright=1)
pull_lo = lambda s, h, d: speed(s, h, d, ((5, -3), (-3, -5)), 5, lead=6, bright=1)
finish_lines = lambda s, h, d: speed(s, h, d, ((-4, 8), (-1, 14), (3, 6)), 12)

FRAMES = [
    pose(1, -1, -6, arm=(-3, 0), cape=(1, 0)),                                         # 1 draw back
    pose(2, 2, 0, ext=0, stance=LUNGE, cape=(-1, 0), tail=1, fx=thrust_lines),        # 2 thrust: hit 1
    pose(2, 2, 0, ext=0, stance=LUNGE, cape=(-1, 0), tail=1, fx=thrust_fade),         # 3 hold
    pose(2, 2, -7, ext=-7, stance=LUNGE, cape=(-1, 0), tail=1, fx=high),              # 4 flurry: stab high  (loop 4-7)
    pose(2, 1, -2, arm=(1, 0), stance=LUNGE, cape=(-1, 0), fx=pull_hi),               # 5 pull
    pose(2, 2, 7, ext=7, stance=LUNGE, cape=(-1, 0), tail=1, fx=low),                 # 6 stab low
    pose(2, 1, 2, arm=(1, 0), stance=LUNGE, cape=(-1, 0), fx=pull_lo),                # 7 pull
    pose(3, 3, -1, ext=-1, stance=DEEP, flare=26, tail=1, fx=finish_lines, spark=(2, 0, True)),   # 8 finishing thrust
    pose(3, 3, -1, ext=-1, stance=DEEP, flare=16, tail=1, spark=(1, 0, False)),       # 9 hold
    pose(2, 1, 0, arm=(1, 0), stance=HALF, cape=(0, 1)),                              # 10 recover
    pose(1, 0, 0),                                                                     # 11 en garde
]
save_frames(FRAMES, OUT, 'jab', crop=(0, 0, 112, 56), scale=3)
