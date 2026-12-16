"""Jab and tilts, second pass (Isaiah: "upgrade the vfx and animations for his tilts and normals"): more anticipation
and lean, shaded smears that follow the point, pierce flashes on the thrusts, afterimage blades in the flurry, blood
thrown off the blade, dust at the feet (tools/swordfx.py). Same frame counts as the first pass, so the attack scripts'
windows and hitboxes still line up.
  jab (11): the thrust, the looping flurry (4-7), the finishing thrust. Canvas 112x56, origin (32,51).
  ftilt (12) coupé, utilt (11) arc flourish, dtilt (6) low lunge. Canvas 112x80, origin (32,75).
Writes per-layer PNGs named for the Aseprite layers, raw layers (for hurtboxes), a composite per frame, and prints each
frame's blade tip in game pixels from the origin (for hitboxes). usage: build_tilts.py <idle1_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
from tiltkit import pose, tip_of, blank, OY
from swordfx import both, smear, blood_arc, pierce, fading, ghosts, flick, shed, tipdrip, dust, skim, star, tip
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(f'{OUT}/raw', exist_ok=True)


def st(n, f):
    return (('plant', n, 49.0), ('plant', f, 49.0))


toe = lambda n: 39 + n            # front toe and back heel (builder x) for a stance st(n, f)
heel = lambda f: 28 + f
LUNGE = st(10, -9)


def apex_star(s, h, d):
    x, y = tip(h, d); star(s, x, y - 2, 9, 5)


JAB = [
    pose(1, -2, -8, arm=(-4, 0), stance=st(4, -7), cape=(1, 0), tilt=-5),                                  # 1 draws back
    pose(2, 3, 0, ext=0, stance=st(11, -8), cape=(-1, 0), flare=16, tail=1, tilt=4,
         fx=both(pierce(12), dust(toe(11), 0))),                                                           # 2 thrust: hit 1
    pose(2, 3, 0, ext=0, stance=st(11, -8), flare=12, tail=1, tilt=4, fx=both(fading(), flick(3, 30, 6, seed=2), dust(toe(11), 1))),  # 3 hold
    pose(2, 2, -7, ext=-7, stance=LUNGE, cape=(-1, 0), tail=1,
         tilt=3, fx=both(ghosts([(-6, -3), (5, -6)]), pierce(8, False, False, ((-3, 5),)), flick(2, 30, 5, seed=5))),      # 4 flurry: high (loop 4-7)
    pose(2, 1, -2, arm=(1, 0), stance=LUNGE, cape=(-1, 0), tilt=2, fx=ghosts([(-8, 2), (6, 0), (-3, -4)])),            # 5 pull
    pose(2, 2, 7, ext=7, stance=LUNGE, cape=(-1, 0), tail=1,
         tilt=3, fx=both(ghosts([(6, -3), (-5, -6)]), pierce(8, False, False, ((3, 5),)), flick(2, 30, 5, seed=6, a_off=12))),  # 6 low
    pose(2, 1, 2, arm=(1, 0), stance=LUNGE, cape=(-1, 0), tilt=2, fx=ghosts([(8, 2), (-6, 0), (3, -4)])),            # 7 pull
    pose(3, 3, -1, ext=-1, stance=st(13, -10), flare=30, tail=1, tilt=6,
         fx=both(pierce(18), flick(5, 35, 9, seed=8), dust(heel(-10), 0, back=True)), spark=(2, 0, True)),  # 8 finishing thrust
    pose(3, 3, -1, ext=-1, stance=st(13, -10), flare=22, tail=1, tilt=6, fx=both(fading(14), shed(9), dust(heel(-10), 1, back=True))),  # 9 hold
    pose(2, 1, 4, arm=(1, 1), stance=st(8, -6), cape=(0, 1), fx=tipdrip(4)),                                 # 10 recover
    pose(1, 0, 0),                                                                                            # 11 en garde
]

FTILT = [
    pose(1, -2, -30, arm=(-3, -2), stance=st(4, -6), tilt=-3),                                               # 1 blade lifts, leaning back
    pose(1, -2, -75, bent=(-75, -45), stance=st(4, -6), cape=(1, 0), tilt=-3),                               # 2 raising
    pose(0, -2, -110, bent=(-110, -70), stance=st(4, -6), cape=(1, 0), tilt=-4, spark=(0, -1, True)),        # 3 high guard, a glint (key)
    pose(2, 1, -40, ext=-40, stance=st(8, -8), flare=8, fx=smear(-110, 4)),                                  # 4 cut begins
    pose(4, 3, 28, ext=28, stance=LUNGE, flare=22, tail=1, tilt=3,
         fx=both(smear(-100, 6), blood_arc(-70, seed=1), dust(toe(10), 0))),                                 # 5 the cut: hit 1 (key)
    pose(4, 3, 32, ext=32, stance=LUNGE, flare=18, tail=1, tilt=2,
         fx=both(smear(-10, 3, fade=True), shed(3), dust(toe(10), 1))),                                      # 6 follows through
    pose(4, 1, 2, arm=(-4, 1), stance=LUNGE, flare=10, tilt=-2),                                             # 7 chamber: pulled back
    pose(4, 3, 0, ext=0, stance=st(12, -10), flare=28, tail=1, fx=both(pierce(16), dust(heel(-10), 0, back=True)),
         spark=(2, 0, True)),                                                                                 # 8 the point: hit 2, tipper (key)
    pose(4, 3, 0, ext=0, stance=st(12, -10), flare=22, tail=1, fx=both(fading(), flick(4, 35, 8, seed=7))),  # 9 hold
    pose(3, 1, 3, arm=(1, 0), stance=st(8, -7), flare=12, fx=tipdrip(4)),                                    # 10 recover
    pose(2, 0, 2, arm=(0, 0), stance=st(6, -6), flare=5),                                                     # 11 settle
    pose(1, 0, 0),                                                                                            # 12 en garde
]

UTILT = [
    pose(3, 0, 15, arm=(1, 2), stance=st(6, -6)),                                                             # 1 dip
    pose(4, 0, 32, arm=(2, 3), stance=st(7, -7), cape=(1, 0)),                                                # 2 point low (key)
    pose(2, 0, -25, ext=-25, stance=st(6, -6), cape=(0, -1), fx=both(smear(32, 3), dust(toe(6), 0))),         # 3 rising
    pose(1, 0, -60, ext=-60, stance=st(5, -5), cape=(-1, -1), tail=1,
         fx=both(smear(30, 5), blood_arc(15, seed=2))),                                                       # 4 rising: hit, in front
    pose(-1, 0, -88, ext=-80, stance=st(5, -5), cape=(-1, -1), tail=2,
         fx=both(smear(25, 6, arm=-80), blood_arc(-10, seed=3, arm=-80), apex_star)),                        # 5 apex: tipper (key)
    pose(0, -1, -125, ext=-100, stance=st(5, -5), cape=(-1, -1), tail=2, arm_back=True,
         fx=both(smear(-30, 5, arm=-100), blood_arc(-45, seed=4, arm=-100))),                                 # 6 over: hit, behind
    pose(1, -1, -150, ext=-112, stance=st(5, -5), flare=-12, tail=1, arm_back=True,
         fx=both(smear(-70, 4, arm=-112), shed(5, fwd=-1))),                                                 # 7 behind (key)
    pose(1, -1, -160, ext=-112, stance=st(5, -5), flare=-6, tail=1, arm_back=True,
         fx=smear(-120, 2, fade=True, arm=-112)),                                                            # 8 trail fades
    pose(1, 0, -115, bent=(-60, -100), stance=st(5, -5), arm_back=True),                                     # 9 carry over the shoulder
    pose(1, 0, -45, arm=(0, -3), stance=st(5, -5)),                                                           # 10 lowering
    pose(1, 0, 0),                                                                                            # 11 en garde
]

DTILT = [
    pose(5, -2, 8, arm=(-2, 3), stance=st(6, -6)),                                                            # 1 drop
    pose(7, -3, 10, arm=(-5, 4), stance=st(6, -7), cape=(0, -1), tail=1),                                    # 2 coil (key)
    pose(7, 3, 9, ext=22, stance=st(12, -11), flare=34, tail=2,
         fx=both(skim(36, 70), pierce(14), dust(toe(12), 0))),                                               # 3 thrust: hit (key)
    pose(7, 3, 9, ext=22, stance=st(12, -11), flare=26, tail=2, fx=both(fading(), flick(3, 30, 6, seed=11), dust(toe(12), 1))),  # 4 hold
    pose(6, 1, 12, arm=(1, 4), stance=st(8, -8), flare=12, tail=1, fx=both(tipdrip(3), dust(toe(12), 2))),  # 5 retract (key)
    pose(6, 1, 20, arm=(0, 3), stance=st(7, -7), flare=4, tail=1),                                           # 6 back to crouch
]

# Aseprite layers, bottom to top. Arm and sword go on leg-near (between ponytail and head) when they pass behind the head.
LAYERS = ['cape', 'leg-far', 'torso', 'ponytail', 'leg-near', 'head', 'sword', 'arm-near']
OX = 32


def layer_map(fr):
    m = {l: blank() for l in LAYERS}
    m['cape'], m['leg-far'], m['torso'], m['ponytail'], m['head'] = fr['cape'], fr['legs'], fr['torso'], fr['ponytail'], fr['head']
    if 'head' in fr['_order'] and fr['_order'].index('arm') < fr['_order'].index('head'):
        ln = blank(); ln.alpha_composite(fr['sword']); ln.alpha_composite(fr['arm']); m['leg-near'] = ln
    else:
        m['sword'], m['arm-near'] = fr['sword'], fr['arm']
    return m


for name, frames, crop, oyg in (('jab', JAB, (0, 24, 112, 80), 51), ('ftilt', FTILT, None, 75), ('utilt', UTILT, None, 75),
                                ('dtilt', DTILT, None, 75)):
    cut = (lambda im: im.crop(crop)) if crop else (lambda im: im)
    for n, fr in enumerate(frames):
        m = layer_map(fr); c = None
        for l in LAYERS:
            im = cut(m[l]); im.save(f'{OUT}/{name}{n + 1}_{l}.png')
            c = im.copy() if c is None else (c.alpha_composite(im) or c)
        c.save(f'{OUT}/{name}{n + 1}.png')
        for l in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm', 'sword'): cut(fr[l]).save(f'{OUT}/raw/{name}{n + 1}_{l}.png')
        tx, ty, _, _ = tip_of(fr['_hand'], fr['_deg'], 26)
        print(f'{name} {n + 1:2d}: tip ({round((tx - OX) * 2)}, {round((ty + OY - 75) * 2)})')
    print(name, len(frames), 'frames')
