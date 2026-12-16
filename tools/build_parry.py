"""Parry (7), side view, per docs/boards/parry.png: from en garde the blade snaps up into quarte (point up, inside line),
body leans back off the attack, steel glints on the beat, then back to en garde. usage: build_parry.py <idle1_dir> <out_dir>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from jparts import shifted, legs, sword, glint, save_frames
IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)


def pose(dy, lean, deg, arm_dx=0, arm_dy=0, cape=(0, 0), tail=0, spark=None):
    i = lambda n, dx=0, ddy=0: shifted(f'{IDLE}/{n}.png', dx, dy + ddy)
    sw = sword((47 + arm_dx, 28 + dy + arm_dy), deg)
    if spark: glint(sw, *spark)
    return {'legs': legs(((34, 35 + dy), (29, 35 + dy)), ('plant', 5, 49.0), ('plant', -5, 49.0)),
            'torso': i('torso', lean // 2), 'head': i('head', lean), 'arm': i('arm', arm_dx, arm_dy), 'sword': sw,
            'ponytail': i('ponytail', lean // 2, tail), 'cape': i('cape', *cape)}


FRAMES = [
    pose(1, 0, 0),                                                       # 1 en garde
    pose(1, 0, -45, arm_dx=-1),                                          # 2 blade rising, wrist turning
    pose(2, -1, -82, arm_dx=-3, arm_dy=-1, cape=(1, 0), spark=(51, 15)), # 3 quarte: point up, weight back, glint (beat)
    pose(2, -1, -82, arm_dx=-3, arm_dy=-1, cape=(1, 1), tail=1, spark=(50, 15, False)),   # 4 held, glint fading
    pose(2, -1, -82, arm_dx=-3, arm_dy=-1, cape=(0, 1), tail=1),         # 5 held
    pose(1, 0, -35, arm_dx=-1, tail=1),                                  # 6 blade coming down
    pose(1, 0, 0),                                                       # 7 en garde
]
save_frames(FRAMES, OUT, 'parry', crop=(0, 0, 76, 54))
