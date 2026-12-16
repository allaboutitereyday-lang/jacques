"""Tilt options: three takes on each tilt, three key poses each (wind-up, strike, follow-through), for Isaiah to pick from
before any in-betweens. usage: build_tilt_options.py <idle1_dir> <out_dir>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
from tiltkit import pose, comp, speed, crescent, ring, trail, blood, put
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)


def st(n, f, ny=49.0, fy=49.0):
    return (('plant', n, ny), ('plant', f, fy))


burst = lambda s, h, d: speed(s, h, d, ((-4, 8), (-2, 15), (0, 4), (2, 12), (4, 7)), 12)
lines = lambda s, h, d: speed(s, h, d, ((-3, 6), (3, 4)), 9)
fade = lambda s, h, d: speed(s, h, d, ((-3, 10), (3, 8)), 5, bright=0)


def both(*fs):
    def f(s, h, d):
        for g in fs: g(s, h, d)
    return f


def flick(pts):
    return lambda s, h, d: blood(s, pts)


OPTIONS = {
    'ftilt': [
        ('A  Fente (classic lunge)', 'Coils back, then the deepest step in the kit so far: arm dead straight, cape streaming back, thrust burst and a tipper glint (Lyn, Roy).', [
            pose(2, -2, -8, arm=(-4, -1), stance=st(4, -7), cape=(1, 0)),
            pose(5, 4, 0, ext=0, stance=st(12, -11), flare=30, tail=1, fx=burst, spark=(2, 0, True)),
            pose(3, 1, 4, arm=(2, 0), stance=st(8, -7), flare=10, fx=flick([(66, 30, True), (70, 27, False)])),
        ]),
        ('B  Cape veil', 'Whips the cape forward to hide the arm (Dracula), then the point lances out of it as the cape is flung back.', [
            pose(2, -1, 160, arm=(-7, 1), stance=st(4, -6), flare=-110, cape_front=True),
            pose(4, 3, 0, ext=0, stance=st(11, -10), flare=48, tail=1, fx=lines, spark=(2, 0, True)),
            pose(3, 1, 3, arm=(2, 0), stance=st(8, -7), flare=18, tail=1, fx=fade),
        ]),
        ('C  Coupé (cut into point)', 'Blade raised high, a crescent cut down in front, and it stops dead level as a thrust; tipper on the point (Meta Knight).', [
            pose(1, -1, -110, bent=(-110, -70), stance=st(5, -6), cape=(1, 0)),
            pose(4, 3, 28, ext=22, stance=st(10, -9), flare=20, tail=1,
                 fx=lambda s, h, d: crescent(s, (37, 24), 40, -95, 30, 6)),
            pose(4, 3, 0, ext=0, stance=st(10, -9), flare=24, tail=1, spark=(2, 0, True), fx=fade),
        ]),
    ],
    'utilt': [
        ('A  Arc flourish', 'Point starts low in front, sweeps over the head and finishes behind: a big anti-air crescent with the tipper at the top (Roy).', [
            pose(3, 0, 32, arm=(2, 3), stance=st(6, -6), cape=(1, 0)),
            pose(0, 0, -88, ext=-80, stance=st(5, -5), cape=(-1, -1), tail=2, spark=(0, -2, True),
                 fx=lambda s, h, d: crescent(s, (38, 27), 42, 25, -88, 6)),
            pose(1, -1, -150, ext=-112, stance=st(5, -5), flare=-12, tail=1, arm_back=True,
                 fx=lambda s, h, d: crescent(s, (36, 27), 40, -60, -150, 4)),
        ]),
        ('B  Moulinet (overhead spin)', 'Raises the rapier and twirls it flat above his head: a ring of hits over him, then a flick to finish (Undyne\'s spear spin).', [
            pose(2, 0, -60, bent=(-60, -95), stance=st(5, -5)),
            pose(0, 0, 0, ext=-86, stance=st(5, -5), tail=1, fx=lambda s, h, d: ring(s, (h[0] + 2, h[1] - 1), 27, 5, True)),
            pose(0, 0, 180, ext=-94, stance=st(5, -5), tail=1, sword_front=True,
                 fx=lambda s, h, d: ring(s, (h[0] - 2, h[1] - 1), 27, 5, False)),
        ]),
        ('C  Point rising', 'Quick, narrow straight-up thrust from a crouch with a tipper star on top (Meta Knight). Would mean Ustrong gets a different idea.', [
            pose(4, 0, 55, arm=(-2, 2), stance=st(6, -6), cape=(0, -1), tail=1),
            pose(0, 0, -90, ext=-90, stance=st(5, -5), cape=(-1, -1), tail=2, spark=(0, -2, True),
                 fx=lambda s, h, d: speed(s, h, d, ((-3, 6), (0, 12), (3, 4)), 10)),
            pose(1, 0, -55, bent=(-80, -40), stance=st(5, -5), tail=1),
        ]),
    ],
    'dtilt': [
        ('A  Low lunge', 'Drops into a crouch and lunges the point along the floor at shin height, cape flaring behind (Roy, Meta Knight).', [
            pose(6, -1, 10, arm=(-3, 4), stance=st(6, -6), cape=(0, -1), tail=1),
            pose(7, 3, 9, ext=22, stance=st(11, -11), flare=34, tail=2, fx=lines, spark=(2, 0, False)),
            pose(6, 1, 12, arm=(1, 4), stance=st(8, -8), flare=12, tail=1, fx=flick([(70, 45, True)])),
        ]),
        ('B  Passata sotto', 'The fencer\'s duck-under: body folds forward almost flat, back leg straight, the point goes in under the guard at the ankles.', [
            pose(5, 0, 10, arm=(0, 2), stance=st(7, -9), tilt=14, tail=1),
            pose(9, 2, 12, ext=28, stance=st(6, -13), tilt=44, tail=2, fx=lines, spark=(2, 0, False)),
            pose(6, 1, 10, arm=(1, 2), stance=st(7, -10), tilt=20, tail=1),
        ]),
        ('C  Sweep cut', 'From a crouch the blade skims the floor from behind to in front, leaving a ground trail, and ends on the point (Lyn, Vergil).', [
            pose(6, -1, 172, arm=(-6, 7), stance=st(6, -6), tail=1, sword_front=True),
            pose(7, 3, 6, ext=18, stance=st(10, -10), flare=24, tail=2, fx=lambda s, h, d: trail(s, 6, 72, 50)),
            pose(6, 2, 4, ext=14, stance=st(9, -9), flare=10, tail=1, spark=(2, 0, False),
                 fx=both(lambda s, h, d: trail(s, 44, 66, 50), flick([(74, 44, False)]))),
        ]),
    ],
}

for move, opts in OPTIONS.items():
    for o, (_, _, frames) in enumerate(opts):
        for k, fr in enumerate(frames):
            comp(fr).save(f'{OUT}/{move}_{"ABC"[o]}{k + 1}.png')
print('ok')
