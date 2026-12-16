"""Aerial options: three takes on each aerial, three key poses each (wind-up, strike, follow-through), for Isaiah to pick
from before any in-betweens. Canvas 136x96 (origin (56,75)) so blades below the feet fit.
usage: build_aerial_options.py <idle1_dir> <out_dir>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
import jparts, jfront
jparts.H = jfront.H = K.H = 96
jparts.W = jfront.W = K.W = 136
K.OX = 24                                  # 24 px more room behind him: origin (56,75) on the 136x96 canvas
from tiltkit import pose, comp, speed, crescent, ring, blood, band
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)

# airborne legs, (near, far): ('swing', thigh degrees forward of straight down, knee flex)
TUCK = (('swing', 40, 100), ('swing', 25, 95))
HIGH = (('swing', 75, 125), ('swing', 60, 120))
TRAIL = (('swing', -25, 30), ('swing', -45, 20))
SPLIT = (('swing', 35, 50), ('swing', -30, 30))
KICKF = (('swing', 45, 40), ('swing', 20, 70))
DANGLE = (('swing', 10, 25), ('swing', -8, 30))

lines = lambda s, h, d: speed(s, h, d, ((-3, 6), (3, 4)), 9)
burst = lambda s, h, d: speed(s, h, d, ((-4, 8), (-1, 14), (2, 6), (4, 11)), 12)
fade = lambda s, h, d: speed(s, h, d, ((-3, 10), (3, 8)), 5, bright=0)
arc = lambda c, r, a0, a1, w: (lambda s, h, d: crescent(s, c, r, a0, a1, w))
spin = lambda c, rx, ry, front: (lambda s, h, d: ring(s, c, rx, ry, front))
flick = lambda pts: (lambda s, h, d: blood(s, pts))


def both(*fs):
    def f(s, h, d):
        for g in fs: g(s, h, d)
    return f


OPTIONS = {
    'nair': [
        ('A  Cape whirl', 'Tucks and spins the cape out around him like a wheel: several light hits, no tipper, a combo starter (Dracula, the kit\'s cape spin).', [
            pose(-1, 0, 50, arm=(-2, 2), stance=TUCK, flare=20, tail=1),
            pose(-1, 0, 40, arm=(-1, 2), stance=TUCK, tail=2,
                 fx=lambda s, h, d: band(s, (31, 35), 27, 8, 'front'), cape_fx=lambda c: band(c, (31, 35), 27, 8, 'back')),
            pose(-1, 0, 40, arm=(-1, 2), stance=TUCK, tail=1,
                 fx=lambda s, h, d: band(s, (31, 36), 21, 6, 'front', 3), cape_fx=lambda c: band(c, (31, 36), 21, 6, 'back', 3)),
        ]),
        ('B  Blade pirouette', 'Turns once in the air with the rapier held flat, sweeping a ring round his waist; multi-hit (Lyn, Toon Link).', [
            pose(-1, -1, 182, arm=(-8, 2), stance=SPLIT, cape=(1, 0)),
            pose(-1, 1, 4, ext=8, stance=SPLIT, flare=30, tail=1, fx=spin((33, 34), 36, 7, True)),
            pose(-1, -1, 178, ext=172, stance=SPLIT, flare=-20, tail=1, fx=spin((33, 34), 36, 7, False)),
        ]),
        ('C  Full-circle cut', 'One big crescent all the way round him, from over his head, under his feet and up behind (Meta Knight). One hit, no tipper.', [
            pose(-1, -1, -100, bent=(-100, -70), stance=TUCK, cape=(1, 0)),
            pose(-1, 1, 70, ext=60, stance=TUCK, flare=24, tail=1, fx=arc((33, 32), 32, -100, 200, 5)),
            pose(-1, 0, 160, arm=(-7, 4), stance=TUCK, flare=-10, fx=arc((33, 32), 32, 130, 215, 2)),
        ]),
    ],
    'fair': [
        ('A  Flying lunge', 'Body goes long and flat, legs trail behind, arm dead straight: the air version of his lunge, tipper on the point (Undyne, Lyn).', [
            pose(-1, -1, -10, arm=(-5, -1), stance=TUCK, cape=(1, 0)),
            pose(0, 4, 0, ext=0, stance=TRAIL, flare=34, tail=1, fx=burst, spark=(2, 0, True)),
            pose(-1, 1, 4, arm=(2, 0), stance=SPLIT, flare=12, fx=flick([(66, 30, True)])),
        ]),
        ('B  Angled thrust', 'The point drives down and forward at about 30 degrees: good for spacing on the way down and on landing (Hornet, Vergil).', [
            pose(-1, -1, -20, arm=(-4, -3), stance=TUCK),
            pose(0, 3, 28, ext=25, stance=TRAIL, flare=28, tail=1, fx=lines, spark=(2, 1, True)),
            pose(-1, 1, 25, arm=(1, 3), stance=DANGLE, flare=10, fx=flick([(68, 44, True)])),
        ]),
        ('C  Crescent cut', 'Raises the blade and cuts a crescent down in front of him; the tipper is where the cut ends (Meta Knight, Roy, Toon Link).', [
            pose(-1, -1, -110, bent=(-110, -70), stance=TUCK, cape=(1, 0)),
            pose(0, 2, 42, ext=32, stance=SPLIT, flare=20, tail=1, fx=arc((37, 25), 40, -100, 45, 6)),
            pose(0, 2, 45, ext=34, stance=SPLIT, flare=16, spark=(1, 1, True), fx=arc((37, 25), 40, 10, 48, 2)),
        ]),
    ],
    'bair': [
        ('A  Backhand cut', 'Snaps the blade round behind him in a backhand crescent, legs kicking forward to counter; tipper at the end of the cut (Hornet, Meta Knight).', [
            pose(-1, 1, 20, arm=(-3, 1), stance=TUCK, cape=(-1, 0)),
            pose(-1, -1, 188, ext=180, stance=KICKF, flare=-30, tail=1, spark=(-2, 0, True), fx=arc((32, 27), 40, 100, 188, 6)),
            pose(-1, -1, 205, ext=198, stance=KICKF, flare=-15, fx=arc((32, 27), 40, 150, 205, 2)),
        ]),
        ('B  Reverse thrust', 'Stabs straight backward past his own hip without turning round, a fencer\'s trick; tipper on the point (Lyn, Undyne).', [
            pose(-1, 1, 150, arm=(-2, 2), stance=TUCK),
            pose(-1, -1, 180, ext=176, stance=KICKF, flare=-24, tail=1, fx=lines, spark=(-2, 0, True)),
            pose(-1, 0, 172, ext=168, stance=TUCK, flare=-8, fx=fade),
        ]),
        ('C  Cape turn', 'Whips the cape forward, then flings it back as the blade cuts behind him through it (Dracula).', [
            pose(-1, 1, 30, arm=(-2, 2), stance=TUCK, fx=lambda s, h, d: crescent(s, (31, 30), 22, -40, 75, 8, ('G', 'l', 'm', 'm', 'm', 'm'))),
            pose(-1, -1, 200, ext=192, stance=KICKF, tail=1, spark=(-2, 1, False), fx=arc((32, 27), 40, 120, 200, 5),
                 cape_fx=lambda c: crescent(c, (31, 29), 30, 95, 250, 11, ('G', 'l', 'm', 'm', 'm', 'm'))),
            pose(-1, 0, 160, arm=(-7, 3), stance=TUCK, tail=1, cape_fx=lambda c: crescent(c, (31, 29), 28, 170, 255, 6, ('G', 'l', 'm', 'm', 'm', 'm'))),
        ]),
    ],
    'uair': [
        ('A  Rising thrust', 'Straight-up thrust with the legs hanging, burst lines and a tipper star for juggles (Toon Link, Undyne).', [
            pose(0, 0, 60, arm=(-2, 3), stance=TUCK),
            pose(0, 0, -90, ext=-88, stance=DANGLE, cape=(-1, 1), tail=2, fx=burst, spark=(0, -2, True)),
            pose(0, 0, -55, bent=(-80, -40), stance=DANGLE, tail=1),
        ]),
        ('B  Overhead arc', 'The point sweeps from in front, over his head, to behind: a wide juggle crescent with the tipper at the top (Lyn, Hornet).', [
            pose(0, 0, 20, arm=(2, 2), stance=TUCK, cape=(1, 0)),
            pose(0, 0, -88, ext=-80, stance=DANGLE, tail=2, spark=(0, -2, True), fx=arc((38, 27), 42, 10, -88, 6)),
            pose(0, -1, -150, ext=-112, stance=DANGLE, flare=-12, tail=1, arm_back=True, fx=arc((36, 27), 40, -60, -150, 4)),
        ]),
        ('C  V stab', 'Two quick stabs, up-forward then up-back, like the jab flurry pointed upward: two hits, tipper on each point.', [
            pose(0, 0, -60, bent=(-60, -95), stance=TUCK),
            pose(0, 0, -62, ext=-62, stance=DANGLE, tail=1, fx=lines, spark=(1, -1, False)),
            pose(0, 0, -118, ext=-112, stance=DANGLE, tail=2, arm_back=True, fx=lines, spark=(-1, -1, False)),
        ]),
    ],
    'dair': [
        ('A  Plunge', 'Pulls the knees up and drives the point straight down between his feet: the tipper spikes, the blade pops up (Undyne, Toon Link).', [
            pose(-1, 0, -95, bent=(-100, -60), stance=DANGLE, cape=(0, -1)),
            pose(-2, 0, 90, ext=90, stance=HIGH, cape=(0, -2), tail=2, fx=burst, spark=(0, 2, True)),
            pose(-2, 0, 90, ext=90, stance=HIGH, cape=(0, -1), tail=1, fx=fade),
        ]),
        ('B  Diagonal stab', 'Leans over and stabs down and forward at 55 degrees, legs swept back; tipper spikes at an angle (Hornet).', [
            pose(-1, -1, -40, bent=(-60, -100), stance=TUCK),
            pose(-1, 3, 55, ext=55, stance=TRAIL, flare=20, tail=1, fx=lines, spark=(1, 2, True)),
            pose(-1, 2, 52, ext=52, stance=TRAIL, flare=12, fx=fade),
        ]),
        ('C  Under-cut', 'A crescent swept underneath him from front to back, the point passing straight below his feet; tipper at the bottom (Meta Knight, Roy).', [
            pose(-1, 0, 0, ext=0, stance=TUCK, cape=(1, 0)),
            pose(-2, 0, 90, ext=90, stance=HIGH, tail=1, spark=(0, 2, True), fx=arc((34, 28), 40, 5, 92, 6)),
            pose(-2, -1, 150, ext=140, stance=HIGH, flare=-10, fx=arc((34, 28), 40, 70, 150, 3)),
        ]),
    ],
}

for move, opts in OPTIONS.items():
    for o, (_, _, frames) in enumerate(opts):
        for k, fr in enumerate(frames):
            comp(fr).save(f'{OUT}/{move}_{"ABC"[o]}{k + 1}.png')
print('ok')
