"""Waveland (4), side view, per docs/boards/waveland.png: land into a sliding lunge (speed streaks), hold the lunge
while the cape and hair catch up, forward recovery, en garde. usage: build_waveland.py <idle1_dir> <out_dir>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from jparts import shifted, grid, legs, sword, blank, save_frames, TAIL_BACK, C
from PIL import ImageDraw
IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)


def streaks(dy):
    """Speed lines trailing behind him, in his own colours (Kiryu's waveland does the same with his)."""
    im = blank(); d = ImageDraw.Draw(im)
    for x0, x1, y, col in ((0, 10, 15, 'I'), (3, 12, 17, 'J'), (0, 12, 26, 'c'), (2, 14, 29, 'l'), (0, 11, 33, 'c'),
                           (1, 14, 37, 'O'), (3, 16, 41, 'l'), (0, 13, 44, 'c')):
        d.line([(x0, y + dy), (x1, y + dy)], fill=C[col] + (255,))
    return im


def pose(dy, lean, deg, near, far, cape=None, tail=None, arm_dy=0):
    i = lambda n, dx=0, ddy=0: shifted(f'{IDLE}/{n}.png', dx, dy + ddy)
    f = {'legs': legs(((34 + lean // 2, 35 + dy), (29 + lean // 2, 35 + dy)), ('plant', near, 49.0), ('plant', far, 49.0)),
         'torso': i('torso', lean // 2), 'head': i('head', lean), 'arm': i('arm', lean, arm_dy),
         'sword': sword((47 + lean, 28 + dy + arm_dy), deg),
         'ponytail': grid(8 + lean // 2, 14 + dy, TAIL_BACK) if tail == 'back' else i('ponytail', lean // 2, tail or 0),
         'cape': i('cape', *cape) if cape else i('cape', 0, 0)}
    return f


wl1 = pose(7, 3, 4, 9, -13, cape=(-3, -3), tail='back')     # slide: wide lunge, everything thrown back, streaks
s = streaks(5); s.alpha_composite(wl1['cape']); wl1['cape'] = s
wl2 = pose(6, 3, 6, 9, -12, cape=(-1, -1), tail=1)           # held lunge: cape and hair dropping back onto him
wl3 = pose(3, 1, 4, 7, -8, cape=(1, 1), tail=1)            # forward recovery: back foot drawn up, cape swings past rest
wl4 = pose(1, 0, 0, 5, -5, cape=(0, 0), tail=0)            # en garde
save_frames([wl1, wl2, wl3, wl4], OUT, 'waveland', crop=(0, 4, 76, 54))
