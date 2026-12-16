"""Dash attack per docs/boards/dattack_options.png (Isaiah's pick: A, flèche). A fencer's running leap: the back leg
swings past the front, body flat, arm dead straight, tipper on the point; the speed carries him through on a whiff.
Canvas 160x120, origin (56,99), like the strongs. Writes per-layer PNGs named for the Aseprite layers, raw builder
layers (for hurtboxes), a composite per frame, and prints each frame's blade tip in game pixels from the origin.
usage: build_dattack.py <idle1_dir> <out_dir>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import build_ground_options as G
from build_ground_options import K, pose, st, LEAP, burst, fade, lines
from tiltkit import tip_of, blank
from swordfx import both, pierce, fading, flick, shed, tipdrip, dust
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(f'{OUT}/raw', exist_ok=True)

PUSH = (('swing', 40, 70), ('swing', -30, 30))     # just off the ground: front knee lifting, back leg driving
PASS = (('swing', -15, 45), ('swing', 45, 55))      # back leg swinging past the front as he comes down

DATTACK = [
    pose(1, 2, -6, arm=(-3, 0), stance=st(9, -10), cape=(1, 0), flare=20, tilt=-3,
         fx=dust(28 - 10, 0, back=True)),                                                             # 1 running gather (key)
    pose(3, 3, -8, arm=(-4, -1), stance=st(6, -9), flare=24, tilt=-5, spark=(0, -1, False),
         fx=dust(28 - 9, 1, back=True)),                                                              # 2 push-off, a glint
    pose(-2, 4, -2, ext=-2, stance=PUSH, flare=32, tail=1, fx=both(lines, dust(28 - 9, 2, back=True))),  # 3 leaving the ground
    pose(-4, 5, 0, ext=0, stance=LEAP, flare=40, tail=2, fx=both(pierce(20), flick(4, 30, 8, seed=71)),
         spark=(2, 0, True)),                                                                         # 4 flèche: tipper (hit, key)
    pose(-4, 5, 0, ext=0, stance=LEAP, flare=36, tail=2, fx=both(fading(16), flick(3, 35, 6, seed=72)),
         spark=(1, 0, False)),                                                                        # 5 held (late hit)
    pose(-2, 4, 2, ext=2, stance=PASS, flare=30, tail=1, fx=shed(73)),                                # 6 back leg swings through
    pose(2, 3, 4, ext=4, stance=st(-3, 10), flare=22, tail=1, fx=both(dust(39 - 3, 0), dust(28 + 10, 0))),  # 7 lands crossed over (key)
    pose(2, 1, 3, arm=(1, 0), stance=st(8, -4), flare=12, fx=both(dust(39 + 8, 1), tipdrip(4))),      # 8 recovers his feet
    pose(1, 0, 0, arm=(0, 0), stance=st(6, -6), flare=4, fx=dust(39 + 8, 2)),                         # 9 back to guard
]

LAYERS = ['cape', 'leg-far', 'torso', 'ponytail', 'leg-near', 'head', 'sword', 'arm-near']


def layer_map(fr):
    m = {l: blank() for l in LAYERS}
    m['cape'], m['leg-far'], m['torso'], m['ponytail'], m['head'] = fr['cape'], fr['legs'], fr['torso'], fr['ponytail'], fr['head']
    m['sword'], m['arm-near'] = fr['sword'], fr['arm']
    return m


for n, fr in enumerate(DATTACK):
    m = layer_map(fr); c = blank()
    for l in LAYERS:
        m[l].save(f'{OUT}/dattack{n + 1}_{l}.png'); c.alpha_composite(m[l])
    c.save(f'{OUT}/dattack{n + 1}.png')
    for l in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm', 'sword'): fr[l].save(f'{OUT}/raw/dattack{n + 1}_{l}.png')
    tx, ty, _, _ = tip_of(fr['_hand'], fr['_deg'], 26); hx, hy = fr['_hand']
    print(f'dattack {n + 1}: tip ({round((tx - 32) * 2)}, {round((ty - 51) * 2)})  hand ({round((hx - 32) * 2)}, {round((hy - 51) * 2)})')
print('dattack', len(DATTACK), 'frames')
