"""Aerials per docs/boards/*_options.png (Isaiah's picks): nair B blade pirouette, fair A flying lunge, bair A backhand
cut, uair B overhead arc, dair B diagonal stab. Canvas 136x96, origin (56,75). Writes per-layer PNGs named for the
Aseprite layers, raw builder layers (for hurtboxes), a composite per frame, and prints each frame's blade tip in game
pixels from the origin (for hitboxes). usage: build_aerials.py <idle1_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
import jparts, jfront
jparts.H = jfront.H = K.H = 96
jparts.W = jfront.W = K.W = 136
K.OX = 24
from tiltkit import pose, speed, crescent, ring, blood, tip_of, blank
from swordfx import whirl, both, smear, blood_arc, pierce, fading, flick, shed, tipdrip, star, tip
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(f'{OUT}/raw', exist_ok=True)
W, H = 136, 96

TUCK = (('swing', 40, 100), ('swing', 25, 95))
TRAIL = (('swing', -25, 30), ('swing', -45, 20))
SPLIT = (('swing', 35, 50), ('swing', -30, 30))
KICKF = (('swing', 45, 40), ('swing', 20, 70))
DANGLE = (('swing', 10, 25), ('swing', -8, 30))

lines = lambda s, h, d: speed(s, h, d, ((-3, 6), (3, 4)), 9)
burst = lambda s, h, d: speed(s, h, d, ((-4, 8), (-1, 14), (2, 6), (4, 11)), 12)
fade = lambda s, h, d: speed(s, h, d, ((-3, 10), (3, 8)), 5, bright=0)
arc = lambda c, r, a0, a1, w: (lambda s, h, d: crescent(s, c, r, a0, a1, w))
spin = lambda c, rx, ry, front: (lambda s, h, d: ring(s, c, rx, ry, front))
RING = (33, 34)


def star_tip(s, h, d):
    x, y = tip(h, d); star(s, x, y, 7, 4)

ORBIT = lambda front, seed: both(whirl(RING, 36, 7, front), flick(3, 40, 6, seed=seed))
NAIR = [
    pose(-1, -1, 182, arm=(-8, 2), stance=SPLIT, cape=(1, 0), tilt=-4),                              # 1 blade back (key)
    pose(-1, 0, 95, arm=(0, 3), stance=SPLIT, sword_len=10, sword_front=True,
         fx=whirl(RING, 30, 6, False)),                                                              # 2 blade swings toward us
    pose(-1, 1, 4, ext=8, stance=SPLIT, flare=30, tail=1, fx=both(ORBIT(True, 21), star_tip)),     # 3 front (hit 1, key)
    pose(-1, -1, 178, ext=172, stance=SPLIT, flare=-20, tail=1, fx=ORBIT(False, 22)),              # 4 behind (hit 2)
    pose(-1, 1, 4, ext=8, stance=SPLIT, flare=26, tail=1, fx=ORBIT(True, 23)),                     # 5 front (hit 3)
    pose(-1, -1, 178, ext=172, stance=SPLIT, flare=-16, tail=1, fx=ORBIT(False, 24)),              # 6 behind (hit 4)
    pose(-1, 1, 18, ext=18, stance=SPLIT, flare=14, tail=1, spark=(1, 1, False),
         fx=both(pierce(14), flick(5, 35, 8, seed=25))),  # 7 finishing flick (hit 5)
    pose(-1, 0, 14, arm=(1, 1), stance=TUCK, flare=6, fx=shed(26)),                                 # 8 settle
    pose(-1, 0, 8, arm=(0, 1), stance=TUCK, fx=tipdrip(3)),                                          # 9 recover
]

FAIR = [
    pose(-1, 0, -4, arm=(-2, 0), stance=TUCK, tilt=-2),                                              # 1 gather
    pose(-1, -1, -10, arm=(-5, -1), stance=TUCK, cape=(1, 0), tilt=-5, spark=(0, -1, False)),        # 2 chamber, a glint (key)
    pose(0, 4, 0, ext=0, stance=TRAIL, flare=34, tail=1, fx=pierce(18), spark=(2, 0, True)),        # 3 flying lunge (hit, key)
    pose(0, 4, 0, ext=0, stance=TRAIL, flare=28, tail=1, fx=both(fading(14), flick(4, 35, 8, seed=31)),
         spark=(1, 0, False)),                                                                       # 4 hold
    pose(-1, 2, 2, arm=(1, 0), stance=SPLIT, flare=16, tail=1, fx=shed(32)),                         # 5 retract
    pose(-1, 1, 4, arm=(2, 0), stance=SPLIT, flare=10, fx=tipdrip(4)),                               # 6 (key)
    pose(-1, 0, 2, arm=(0, 0), stance=TUCK, flare=4),                                                # 7 settle
]

BAIR = [
    pose(-1, 1, 20, arm=(-3, 1), stance=TUCK, cape=(-1, 0), tilt=4),                                # 1 wind, leaning in (key)
    pose(-1, 0, 125, ext=125, stance=TUCK, cape=(-1, 0), fx=smear(60, 3)),                          # 2 blade swings under and back
    pose(-1, -1, 188, ext=180, stance=KICKF, flare=-30, tail=1, spark=(-2, 0, True),
         fx=both(smear(95, 6, arm=180), blood_arc(120, seed=41, arm=180), star_tip)),               # 3 backhand cut (hit, key)
    pose(-1, -1, 205, ext=198, stance=KICKF, flare=-15,
         fx=both(smear(160, 3, fade=True, arm=198), shed(42, fwd=-1))),                              # 4 follow-through (key)
    pose(-1, 0, -125, bent=(-100, -130), stance=TUCK, flare=-6, arm_back=True),                    # 5 blade over the shoulder
    pose(-1, 0, -40, arm=(0, -2), stance=TUCK),                                                      # 6 lowering
    pose(-1, 0, 10, arm=(0, 1), stance=TUCK, fx=tipdrip(3)),                                         # 7 recover
]

# UAir C after MedK and tome123's Mechlair (Workshop 1924848558): curl into a ball with the blade low behind, unfurl
# upright and sweep one tall arc from behind, over the head, to low in front; a crown of blood off the top of it.
def crown_star(s, h, d):
    star(s, 36, 26 - 3 - 38, 7, 4)                      # at the top of the arc, where the point passed


UAIR = [
    pose(1, -1, 105, arm=(-3, 2), stance=TUCK, tilt=12, cape=(1, 0)),                              # 1 curling in
    pose(2, -2, 150, arm=(-6, 3), stance=TUCK, tilt=24, cape=(1, 0)),                              # 2 a ball, blade low behind (key)
    pose(0, -1, 200, ext=195, stance=SPLIT, tilt=8, tail=1, arm_back=True,
         fx=smear(150, 3, arm=195, way=1)),                                                         # 3 unfurling, blade rising behind
    pose(-2, 0, -95, ext=-100, stance=DANGLE, tail=2, arm_back=True,
         fx=both(smear(160, 6, arm=-100, way=1), blood_arc(175, seed=51, arm=-100, way=1))),      # 4 over the top (hit)
    pose(-3, 0, 45, ext=40, stance=DANGLE, tilt=-6, tail=2, flare=-10,
         fx=both(smear(160, 5, arm=40, way=1), blood_arc(185, w=3.2, flung=7, seed=52, lag=2, arm=40, way=1),
                 crown_star)),                                                                      # 5 the arc lands in front (hit, key)
    pose(-2, 0, 55, ext=50, stance=DANGLE, tail=1, flare=-6,
         fx=both(smear(355, 2, fade=True, arm=50, way=1), shed(53))),                              # 6 follow-through, blood raining
    pose(-1, 0, 25, arm=(1, 2), stance=TUCK, fx=both(tipdrip(4), flick(4, 60, 8, seed=54, a_off=-70))),  # 7 settle (key)
    pose(-1, 0, 15, arm=(1, 1), stance=TUCK, fx=tipdrip(2)),                                         # 8
    pose(-1, 0, 8, arm=(0, 1), stance=TUCK),                                                         # 9 recover
]

DAIR = [
    pose(-1, -1, -40, bent=(-60, -100), stance=TUCK, tilt=-3),                                      # 1 raise (key)
    pose(-1, -2, -62, bent=(-80, -120), stance=TUCK, cape=(1, -1), tilt=-5, spark=(0, -1, True)),   # 2 coil, a glint
    pose(-1, 3, 55, ext=55, stance=TRAIL, flare=20, tail=1, fx=pierce(7, False, False, ()), spark=(1, 2, True)),  # 3 diagonal stab (hit, key)
    pose(-1, 3, 55, ext=55, stance=TRAIL, flare=16, tail=1, fx=both(fading(6, ()), flick(4, 35, 7, seed=61)),
         spark=(1, 2, False)),                                                                       # 4 hold
    pose(-1, 2, 52, ext=52, stance=TRAIL, flare=12, fx=shed(62)),                                    # 5 (key)
    pose(-1, 1, 40, arm=(1, 3), stance=SPLIT, flare=6, fx=tipdrip(3)),                               # 6 retract
    pose(-1, 0, 20, arm=(0, 2), stance=TUCK),                                                        # 7 recover
]

LAYERS = ['cape', 'leg-far', 'torso', 'ponytail', 'leg-near', 'head', 'sword', 'arm-near']


def layer_map(fr):
    m = {l: blank() for l in LAYERS}
    m['cape'], m['leg-far'], m['torso'], m['ponytail'], m['head'] = fr['cape'], fr['legs'], fr['torso'], fr['ponytail'], fr['head']
    o = fr['_order']
    if o.index('arm') < o.index('head'):                 # arm (and blade) pass behind the head: they share leg-near
        ln = blank(); ln.alpha_composite(fr['sword']); ln.alpha_composite(fr['arm']); m['leg-near'] = ln
    elif o.index('sword') < o.index('cape'):             # blade behind the whole body: under the cape on the cape layer
        cp = blank(); cp.alpha_composite(fr['sword']); cp.alpha_composite(fr['cape']); m['cape'] = cp; m['arm-near'] = fr['arm']
    else:
        m['sword'], m['arm-near'] = fr['sword'], fr['arm']
    return m


for name, frames in (('nair', NAIR), ('fair', FAIR), ('bair', BAIR), ('uair', UAIR), ('dair', DAIR)):
    for n, fr in enumerate(frames):
        m = layer_map(fr); c = blank()
        for l in LAYERS:
            m[l].save(f'{OUT}/{name}{n + 1}_{l}.png'); c.alpha_composite(m[l])
        c.save(f'{OUT}/{name}{n + 1}.png')
        for l in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm', 'sword'): fr[l].save(f'{OUT}/raw/{name}{n + 1}_{l}.png')
        tx, ty, _, _ = tip_of(fr['_hand'], fr['_deg'], 26); hx, hy = fr['_hand']
        print(f'{name} {n + 1}: tip ({round((tx - 32) * 2)}, {round((ty - 51) * 2)})  hand ({round((hx - 32) * 2)}, {round((hy - 51) * 2)})')
    print(name, len(frames), 'frames')
