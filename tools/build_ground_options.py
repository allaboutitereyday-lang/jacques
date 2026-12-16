"""Dash attack and strong options: three takes each, three key poses (wind-up or charge, strike, follow-through), for
Isaiah to pick from before any in-betweens. Canvas 160x96, origin (56,75): room behind for the back half of dstrong
and above for ustrong. usage: build_ground_options.py <idle1_dir> <out_dir>"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
import jparts, jfront
jparts.H = jfront.H = K.H = 96
jparts.W = jfront.W = K.W = 160
K.OX = 24
from tiltkit import pose, comp, speed, crescent, ring, blood, band, put, tip_of
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
GROUND = 51               # ground row in builder coordinates (put() adds the canvas offsets)


def st(n, f, ny=49.0, fy=49.0):
    return (('plant', n, ny), ('plant', f, fy))


LEAP = (('swing', 55, 60), ('swing', -40, 25))     # flèche: front knee driving, back leg trailing
CROUCH = st(7, -7, 49.0, 49.0)
burst = lambda s, h, d: speed(s, h, d, ((-4, 8), (-1, 14), (2, 6), (4, 11)), 12)
big = lambda s, h, d: speed(s, h, d, ((-5, 10), (-2, 18), (0, 6), (2, 15), (5, 9)), 16)
lines = lambda s, h, d: speed(s, h, d, ((-3, 6), (3, 4)), 9)
fade = lambda s, h, d: speed(s, h, d, ((-3, 10), (3, 8)), 5, bright=0)
arc = lambda c, r, a0, a1, w: (lambda s, h, d: crescent(s, c, r, a0, a1, w))
flick = lambda pts: (lambda s, h, d: blood(s, pts))
CAPE = ('G', 'l', 'm', 'm', 'm', 'm')


def both(*fs):
    def f(s, h, d):
        for g in fs: g(s, h, d)
    return f


def charge(s, h, d):
    """Charging a strong: blood beads off the blade and the point glints red."""
    tx, ty, _, _ = tip_of(h, d, 26)
    rnd = random.Random(int(d) * 7 + 3)
    for k in range(5):
        t = 0.35 + 0.13 * k; x = h[0] + (tx - h[0]) * t; y = h[1] + (ty - h[1]) * t
        put(s, round(x + rnd.choice((-2, 2))), round(y + rnd.choice((-2, -1, 2))), rnd.choice('RRX'))
    put(s, round(tx), round(ty), 'R'); put(s, round(tx) + 1, round(ty), 'r')


def lance(length):
    """The blood on the blade flung forward off the point: a tapering streak past the tip (extra tipper reach)."""
    def f(s, h, d):
        tx, ty, _, _ = tip_of(h, d, 26); a = math.radians(d)
        for i in range(length):
            x, y = tx + math.cos(a) * (i + 2), ty + math.sin(a) * (i + 2)
            th = 1 if i > length * 0.6 else 2 if i > length * 0.25 else 3
            for k in range(-(th // 2), th - th // 2):
                put(s, round(x - math.sin(a) * k), round(y + math.cos(a) * k), 'X' if k == -(th // 2) and th > 1 else 'R' if i < length - 3 else 'r')
        rnd = random.Random(length)
        for i in range(6):
            t = rnd.uniform(0.2, 1.0) * length
            put(s, round(tx + math.cos(a) * t), round(ty + math.sin(a) * t + rnd.choice((-4, -3, 3, 4))), 'R')
    return f


def fountain(h, w=5):
    """A column of blood bursting up out of the floor where the blade goes in, h px tall, with a spray crown on top."""
    def f(s, hand, d):
        tx, _, _, _ = tip_of(hand, d, 26); x = round(hand[0] + (tx - hand[0]) * 0.75)
        rnd = random.Random(h * 31 + w)
        for y in range(GROUND, GROUND - h, -1):
            t = (GROUND - y) / h; half = max(1, round(w / 2 * (1 - 0.5 * t)) + rnd.choice((0, 0, 0, 1)))
            off = rnd.choice((0, 0, 0, -1, 1)) if t > 0.3 else 0
            for dx in range(-half, half + 1):
                put(s, x + dx + off, y, 'X' if abs(dx) == half else 'R')
        top = GROUND - h
        for i in range(9):                                  # crown: drops thrown up and outward
            a = math.radians(-90 + rnd.uniform(-70, 70)); r = rnd.uniform(3, 10)
            px, py = round(x + math.cos(a) * r), round(top + math.sin(a) * r * 0.8)
            put(s, px, py, 'R'); put(s, px, py + 1, 'X')
        for dx in range(-w - 2, w + 3):
            put(s, x + dx, GROUND, 'X')
            if abs(dx) < w + 1: put(s, x + dx, GROUND - 1, 'R')
    return f


def splash(x, spread, h):
    """Blood thrown up both sides of the stab point: two arcs of drops."""
    def f(s, hand, d):
        rnd = random.Random(spread * 13 + h)
        for side in (-1, 1):
            for i in range(30):
                t = i / 29; px = x + side * (3 + t * spread); py = GROUND - 1 - math.sin(t * math.pi * 0.9) * h
                put(s, round(px), round(py), 'R'); put(s, round(px), round(py) + 1, 'X')
                if i % 7 == 0: put(s, round(px) + side, round(py) - 2, 'R')
        for dx in range(-5, 6): put(s, x + dx, GROUND, 'X')
    return f


def stab(**kw):
    """A pose whose blade goes into the floor: the blade is cut off at the ground row so it reads as buried."""
    fr = pose(**kw); hy = fr['_hand'][1]; d = math.radians(kw['deg'])
    kw['sword_len'] = max(6, round((GROUND - hy) / math.sin(d)))
    return pose(**kw)


def lowsweep(front):
    """dstrong cape sweep: the cape flung flat along the floor, on one side or both."""
    def f(c):
        band(c, (31, GROUND - 5), 34, 5, 'front' if front else 'back', 4)
    return f


OPTIONS = {
    'dattack': [
        ('A  Flèche', 'Leaps off the run in a fencer\'s flèche: back leg swinging past the front, body flat, arm dead straight. Tipper on the point; on a whiff he sails through (Undyne, Hornet).', [
            pose(1, 2, -6, arm=(-3, 0), stance=st(9, -10), cape=(1, 0), flare=20),
            pose(-4, 5, 0, ext=0, stance=LEAP, flare=40, tail=2, fx=burst, spark=(2, 0, True)),
            pose(2, 3, 4, ext=4, stance=st(-3, 10), flare=22, tail=1, fx=fade),
        ]),
        ('B  Sliding lunge', 'Drops into the deepest lunge in the kit and slides along the floor on it, point level with the shins (Hornet, Lyn).', [
            pose(2, 2, -10, arm=(-4, -1), stance=st(7, -8), flare=14),
            pose(7, 5, 6, ext=6, stance=st(14, -14), flare=34, tail=1, fx=both(burst, lambda s, h, d: speed(s, (40, GROUND - 2), 180, ((0, 0), (-2, 0)), 10, bright=0)), spark=(2, 1, True)),
            pose(6, 4, 8, ext=8, stance=st(14, -14), flare=18, fx=fade),
        ]),
        ('C  Running cut', 'Runs through with a rising crescent from the floor to over his head: a launcher. Tipper at the top of the cut (Roy, Lyn).', [
            pose(2, 2, 120, arm=(-6, 3), stance=st(9, -10), flare=18),
            pose(1, 3, -60, ext=-55, stance=st(11, -10), flare=30, tail=1, fx=arc((38, 30), 34, 110, -60, 6), spark=(1, -1, True)),
            pose(0, 2, -100, bent=(-100, -60), stance=st(8, -8), flare=14, tail=1, fx=arc((38, 30), 34, -20, -100, 2)),
        ]),
    ],
    'fstrong': [
        ('A  Grand lunge', 'Charges coiled back with the blade beading blood, then the deepest, straightest lunge he has: the longest tipper in the kit (Lyn, Vergil).', [
            pose(3, -3, -12, arm=(-6, -1), stance=st(4, -9), cape=(1, 0), fx=charge),
            pose(6, 5, 0, ext=0, stance=st(15, -14), flare=40, tail=2, fx=big, spark=(3, 0, True)),
            pose(5, 4, 2, ext=2, stance=st(15, -14), flare=20, tail=1, fx=both(fade, flick([(84, 42, True), (90, 40, False)]))),
        ]),
        ('B  Crescent slash', 'Charges with the blade cocked behind his head, then steps into a huge crescent cut in front of him; tipper where the cut ends (Hornet, Roy, Meta Knight).', [
            pose(2, -2, -150, bent=(-120, -150), stance=st(4, -8), cape=(1, 0), fx=charge),
            pose(4, 4, 40, ext=30, stance=st(13, -11), flare=32, tail=1, fx=arc((40, 34), 44, -110, 40, 7), spark=(2, 1, True)),
            pose(4, 3, 70, ext=55, stance=st(13, -11), flare=16, fx=arc((40, 34), 44, -10, 70, 2)),
        ]),
        ('C  Blood lance', 'The grand lunge, but the blood on the blade flies off the point as a short red lance: the reach goes past the tip, a vampire\'s tipper.', [
            pose(3, -3, -12, arm=(-6, -1), stance=st(4, -9), cape=(1, 0), fx=charge),
            pose(6, 5, 0, ext=0, stance=st(14, -13), flare=40, tail=2, fx=lance(30), spark=(1, 0, False)),
            pose(5, 4, 2, ext=2, stance=st(14, -13), flare=20, tail=1, fx=lance(12)),
        ]),
    ],
    'ustrong': [
        ('A  Salute thrust', 'Charges in a fencer\'s salute, guard at his chin and the blade straight up, then thrusts it skyward: a vertical tipper (Undyne, Dracula).', [
            pose(3, 0, -90, bent=(-20, -110), stance=CROUCH, fx=charge),
            pose(-2, 0, -90, ext=-88, stance=st(5, -5), cape=(0, 1), tail=2, fx=big, spark=(0, -2, True)),
            pose(-1, 0, -90, ext=-86, stance=st(5, -5), tail=1, fx=fade),
        ]),
        ('B  Blood fountain', 'Charges with the point aimed down, stabs it into the floor in front, and a column of blood bursts straight up: hits above and in front (Undyne\'s ustrong pillar).', [
            pose(3, 1, 80, ext=70, stance=CROUCH, fx=charge),
            stab(dy=6, lean=3, deg=85, ext=75, stance=st(9, -8), flare=10, fx=fountain(50)),
            stab(dy=5, lean=2, deg=85, ext=75, stance=st(9, -8), fx=fountain(22, 3)),
        ]),
        ('C  Overhead whirl', 'Whirls the blade flat over his head like a crown, several hits, then a last thrust up through the middle (Hornet).', [
            pose(3, 0, -40, bent=(-60, -100), stance=CROUCH, fx=charge),
            pose(-1, 0, -100, ext=-100, stance=st(5, -5), tail=2, fx=lambda s, h, d: ring(s, (36, -1), 24, 5, True), spark=(0, -1, False)),
            pose(-2, 0, -90, ext=-88, stance=st(5, -5), tail=1, fx=both(lambda s, h, d: ring(s, (36, -1), 20, 4, False), burst), spark=(0, -2, True)),
        ]),
    ],
    'dstrong': [
        ('A  Cape sweep', 'Crouches holding the cape, then flings it flat across the floor in front and behind: one big low hit each side, no tipper, covers rolls (Dracula).', [
            pose(4, -1, 30, arm=(-2, 2), stance=CROUCH, cape=(1, 1), flare=-20),
            pose(6, 2, 20, arm=(0, 3), stance=st(10, -10), tail=1, cape_fx=lowsweep(False), fx=lambda s, h, d: band(s, (31, GROUND - 5), 34, 5, 'front', 4)),
            pose(6, -1, 160, arm=(-6, 3), stance=st(10, -10), tail=1, cape_fx=lowsweep(False)),
        ]),
        ('B  Split sweep', 'Drops into a split and sweeps the blade flat along the floor, front then behind: a tipper on both ends (Kiryu, Hornet).', [
            pose(4, 0, 160, arm=(-6, 2), stance=CROUCH, fx=charge),
            pose(8, 1, 8, ext=20, stance=st(14, -14), flare=20, tail=1, fx=lambda s, h, d: ring(s, (32, GROUND - 3), 44, 5, True), spark=(2, 0, True)),
            pose(8, -1, 172, ext=160, stance=st(14, -14), flare=-16, tail=1, fx=lambda s, h, d: ring(s, (32, GROUND - 3), 44, 5, False), spark=(-2, 0, True)),
        ]),
        ('C  Blood pool', 'Stabs straight down at his feet and blood splashes up on both sides: one hit each side, the strongest near him (Undyne).', [
            pose(2, 0, -95, bent=(-100, -60), stance=CROUCH, fx=charge),
            stab(dy=7, lean=1, deg=90, ext=88, stance=st(10, -10), flare=10, tail=1, fx=splash(43, 40, 20)),
            stab(dy=7, lean=1, deg=90, ext=88, stance=st(10, -10), fx=splash(43, 30, 8)),
        ]),
    ],
}

for move, opts in OPTIONS.items():
    for o, (_, _, frames) in enumerate(opts):
        for k, fr in enumerate(frames):
            comp(fr).save(f'{OUT}/{move}_{"ABC"[o]}{k + 1}.png')
print('ok')
