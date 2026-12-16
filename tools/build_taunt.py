"""Taunt per docs/boards/taunt_options.png (Isaiah's pick): A, the salut. The fencer's salute: blade raised straight
up before his face while a glint runs up it, then swept down and out to the side, and a small bow. Canvas 160x120,
origin (56,99). Writes per-layer PNGs named for the Aseprite layers, raw builder layers (for hurtboxes) and a
composite per frame. usage: build_taunt.py <idle1_dir> <out_dir>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import build_ground_options as G
from build_ground_options import K, pose, st, both, tip, along
from tiltkit import put, glint, crescent, blank
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(f'{OUT}/raw', exist_ok=True)

UP = dict(bent=(70, -85), stance=st(4, -5))          # the salute: blade straight up before his face


def shine(t, big=False):
    """A glint on the blade, t of the way from the hand to the point."""
    def f(s, h, d):
        if t >= 1: x, y = tip(h, d); glint(s, round(x), round(y) - 1, big)
        else:
            x, y = along(h, d, t); put(s, round(x) + 1, round(y), 'W'); put(s, round(x) + 1, round(y) - 1, 'W')
    return f


def smear(a0, w=3):
    """The sweep: a white smear behind the point, round the shoulder."""
    return lambda s, h, d: crescent(s, (38, 27), 36, a0, d, w)


TAUNT = [
    pose(0, 0, 4, arm=(0, 0), stance=st(6, -6)),                                       # 1 guard
    pose(0, 0, -50, bent=(60, -60), stance=st(5, -6)),                                 # 2 the blade comes up
    pose(0, 0, -90, **UP, fx=shine(0.3)),                                              # 3 the salute (key): a glint starts up the blade
    pose(0, 0, -90, **UP, fx=shine(0.7)),                                              # 4 it runs up
    pose(0, 0, -90, **UP, fx=shine(1, True)),                                          # 5 and flashes on the point
    pose(0, 0, -90, **UP, fx=shine(1)),                                                # 6 held a beat
    pose(1, 1, -30, ext=-10, stance=st(6, -7), flare=6, fx=smear(-90)),                # 7 the sweep
    pose(1, 1, 33, ext=28, stance=st(6, -7), flare=12, fx=smear(-40)),                 # 8 swept down and out (key)
    pose(2, 2, 32, ext=30, stance=st(6, -7), flare=18, tail=1, tilt=4),                # 9 he bows
    pose(3, 3, 28, ext=30, stance=st(6, -7), flare=24, tail=1, tilt=8),                # 10 the bow (key)
    pose(3, 3, 28, ext=30, stance=st(6, -7), flare=20, tail=1, tilt=8),                # 11 held
    pose(1, 1, 14, ext=12, stance=st(6, -6), flare=8, tilt=3),                         # 12 he straightens
    pose(0, 0, 4, arm=(0, 0), stance=st(6, -6)),                                       # 13 back to guard
]

LAYERS = ['cape', 'leg-far', 'torso', 'ponytail', 'leg-near', 'head', 'sword', 'arm-near']


def layer_map(fr):
    m = {l: blank() for l in LAYERS}
    m['cape'], m['leg-far'], m['torso'], m['ponytail'], m['head'] = fr['cape'], fr['legs'], fr['torso'], fr['ponytail'], fr['head']
    o = fr['_order']
    if o.index('arm') < o.index('head'):
        ln = blank(); ln.alpha_composite(fr['sword']); ln.alpha_composite(fr['arm']); m['leg-near'] = ln
    elif o.index('sword') < o.index('cape'):
        cp = blank(); cp.alpha_composite(fr['sword']); cp.alpha_composite(fr['cape']); m['cape'] = cp; m['arm-near'] = fr['arm']
    else:
        m['sword'], m['arm-near'] = fr['sword'], fr['arm']
    return m


for n, fr in enumerate(TAUNT):
    m = layer_map(fr); c = blank()
    for l in LAYERS:
        m[l].save(f'{OUT}/taunt{n + 1}_{l}.png'); c.alpha_composite(m[l])
    c.save(f'{OUT}/taunt{n + 1}.png')
    for l in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm', 'sword'): fr[l].save(f'{OUT}/raw/taunt{n + 1}_{l}.png')
    print(f'taunt {n + 1}: lowest row {c.getbbox()[3] - 1} (feet 99)')
print('taunt', len(TAUNT), 'frames')
