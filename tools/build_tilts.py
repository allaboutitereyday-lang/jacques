"""Ftilt (option C, coupé), utilt (option A, arc flourish), dtilt (option A, low lunge), per docs/boards/*_options.png.
Canvas 112x80, origin (32,75). Writes per-layer PNGs named for the Aseprite layers, a composite per frame, a strip,
and prints each frame's blade tip in game pixels from the origin (for hitboxes). usage: build_tilts.py <idle1_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
from tiltkit import pose, comp, speed, crescent, blood, tip_of, blank, OY
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)


def st(n, f):
    return (('plant', n, 49.0), ('plant', f, 49.0))


lines = lambda s, h, d: speed(s, h, d, ((-3, 6), (3, 4)), 9)
burst = lambda s, h, d: speed(s, h, d, ((-4, 8), (-1, 14), (2, 6), (4, 11)), 12)
fade = lambda s, h, d: speed(s, h, d, ((-3, 10), (3, 8)), 5, bright=0)
arc = lambda c, r, a0, a1, w: (lambda s, h, d: crescent(s, c, r, a0, a1, w))
flick = lambda pts: (lambda s, h, d: blood(s, pts))
LUNGE = st(10, -9)

FTILT = [
    pose(1, -1, -30, arm=(-2, -2), stance=st(5, -6)),                                              # 1 blade lifts
    pose(1, -1, -75, bent=(-75, -45), stance=st(5, -6), cape=(1, 0)),                             # 2 raising
    pose(1, -1, -110, bent=(-110, -70), stance=st(5, -6), cape=(1, 0)),                           # 3 high guard (key)
    pose(2, 1, -40, ext=-40, stance=st(8, -8), flare=8, fx=arc((37, 24), 40, -110, -45, 3)),      # 4 cut begins
    pose(4, 3, 28, ext=22, stance=LUNGE, flare=20, tail=1, fx=arc((37, 24), 40, -95, 30, 6)),     # 5 cut (hit 1, key)
    pose(4, 3, 30, ext=24, stance=LUNGE, flare=18, tail=1, fx=arc((37, 24), 40, -10, 32, 3)),     # 6 cut follows through
    pose(4, 2, 2, arm=(-2, 1), stance=LUNGE, flare=14),                                            # 7 chamber
    pose(4, 3, 0, ext=0, stance=st(11, -10), flare=26, tail=1, fx=burst, spark=(2, 0, True)),     # 8 point (hit 2, tipper, key)
    pose(4, 3, 0, ext=0, stance=st(11, -10), flare=22, tail=1, fx=fade, spark=(1, 0, False)),     # 9 hold
    pose(3, 1, 3, arm=(1, 0), stance=st(8, -7), flare=12, fx=flick([(66, 30, True), (70, 27, False)])),  # 10 recover
    pose(2, 0, 2, arm=(0, 0), stance=st(6, -6), flare=5),                                          # 11 settle
    pose(1, 0, 0),                                                                                   # 12 en garde
]

UTILT = [
    pose(2, 0, 15, arm=(1, 2), stance=st(5, -6)),                                                   # 1 dip
    pose(3, 0, 32, arm=(2, 3), stance=st(6, -6), cape=(1, 0)),                                     # 2 point low (key)
    pose(2, 0, -25, ext=-20, stance=st(6, -6), cape=(0, -1), fx=arc((38, 27), 42, 25, -25, 3)),   # 3 rising
    pose(1, 0, -60, ext=-50, stance=st(5, -5), cape=(-1, -1), tail=1, fx=arc((38, 27), 42, 25, -60, 5)),  # 4 rising (hit, front)
    pose(0, 0, -88, ext=-80, stance=st(5, -5), cape=(-1, -1), tail=2, spark=(0, -2, True),
         fx=arc((38, 27), 42, 25, -88, 6)),                                                         # 5 apex (tipper, key)
    pose(0, -1, -125, ext=-100, stance=st(5, -5), cape=(-1, -1), tail=2, arm_back=True,
         fx=arc((37, 27), 41, -30, -125, 5)),                                                       # 6 over (hit, behind)
    pose(1, -1, -150, ext=-112, stance=st(5, -5), flare=-12, tail=1, arm_back=True,
         fx=arc((36, 27), 40, -60, -150, 4)),                                                       # 7 behind (key)
    pose(1, -1, -160, ext=-112, stance=st(5, -5), flare=-6, tail=1, arm_back=True,
         fx=arc((36, 27), 40, -115, -160, 2)),                                                      # 8 trail fades
    pose(1, 0, -115, bent=(-60, -100), stance=st(5, -5), arm_back=True),                           # 9 carry over the shoulder
    pose(1, 0, -45, arm=(0, -3), stance=st(5, -5)),                                                 # 10 lowering
    pose(1, 0, 0),                                                                                   # 11 en garde
]

DTILT = [
    pose(4, -1, 8, arm=(-1, 3), stance=st(6, -6)),                                                  # 1 drop
    pose(6, -1, 10, arm=(-3, 4), stance=st(6, -6), cape=(0, -1), tail=1),                          # 2 coil (key)
    pose(7, 3, 9, ext=22, stance=st(11, -11), flare=34, tail=2, fx=lines, spark=(2, 0, False)),    # 3 thrust (hit, key)
    pose(7, 3, 9, ext=22, stance=st(11, -11), flare=26, tail=2, fx=fade),                          # 4 hold
    pose(6, 1, 12, arm=(1, 4), stance=st(8, -8), flare=12, tail=1, fx=flick([(70, 45, True)])),    # 5 retract (key)
    pose(6, 1, 20, arm=(0, 3), stance=st(7, -7), flare=4, tail=1),                                 # 6 back to crouch
]

# Aseprite layers, bottom to top. Arm and sword go on leg-near (between ponytail and head) when they pass behind the head.
LAYERS = ['cape', 'leg-far', 'torso', 'ponytail', 'leg-near', 'head', 'sword', 'arm-near']
OX, OYG = 32, 75


def layer_map(fr):
    m = {l: blank() for l in LAYERS}
    m['cape'], m['leg-far'], m['torso'], m['ponytail'], m['head'] = fr['cape'], fr['legs'], fr['torso'], fr['ponytail'], fr['head']
    if 'head' in fr['_order'] and fr['_order'].index('arm') < fr['_order'].index('head'):
        ln = blank(); ln.alpha_composite(fr['sword']); ln.alpha_composite(fr['arm']); m['leg-near'] = ln
    else:
        m['sword'], m['arm-near'] = fr['sword'], fr['arm']
    return m


for name, frames in (('ftilt', FTILT), ('utilt', UTILT), ('dtilt', DTILT)):
    strip = Image.new('RGBA', (112 * len(frames), 80), (110, 112, 128, 255))
    for n, fr in enumerate(frames):
        m = layer_map(fr); c = blank()
        for l in LAYERS:
            m[l].save(f'{OUT}/{name}{n + 1}_{l}.png'); c.alpha_composite(m[l])
        c.save(f'{OUT}/{name}{n + 1}.png'); strip.alpha_composite(c, (112 * n, 0))
        os.makedirs(f'{OUT}/raw', exist_ok=True)
        for l in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm', 'sword'): fr[l].save(f'{OUT}/raw/{name}{n + 1}_{l}.png')
        tx, ty, _, _ = tip_of(fr['_hand'], fr['_deg'], 26)
        hx, hy = fr['_hand']
        print(f'{name} {n + 1:2d}: tip ({round((tx - OX) * 2)}, {round((ty + OY - OYG) * 2)})  hand ({round((hx - OX) * 2)}, {round((hy + OY - OYG) * 2)})')
    strip.resize((strip.width * 3, strip.height * 3), Image.NEAREST).save(f'{OUT}/{name}_strip.png')
    print(name, len(frames), 'frames')
