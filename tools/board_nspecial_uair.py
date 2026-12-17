"""Key-pose boards for two reworked moves (Isaiah, 2026-12-16):
  NSpecial -> a Marth-style combo slash: hit 1, then hits 2-4 each up, forward or down by the stick (Isaiah's pick:
  4 hits, branching). Forward 4 flings the blood bolt while Bloodlust runs. Route reference: TheMH06's Workshop Roy
  (3791348011), whose FSpecial chain branches the same way.
  UAir -> after MedK and tome123's Mechlair (Workshop 1924848558): curl into a ball with the blade low, then unfurl
  upright and sweep one tall arc over the head. Three takes.
Every pose is one strike frame (the blade where it lands, the smear behind it). Canvas 160x120, origin (56,99).
usage: board_nspecial_uair.py <idle1_dir> <out_dir>"""
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import build_ground_options as G
from build_ground_options import K, pose, st
from swordfx import both, smear, blood_arc, pierce, fading, ghosts, flick, shed, tipdrip, star, tip, dust
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)

TUCK = (('swing', 40, 100), ('swing', 25, 95))
DANGLE = (('swing', 10, 25), ('swing', -8, 30))


def apex_star(s, h, d):
    x, y = tip(h, d); star(s, x, y, 9, 5)


def flat_sweep(seed):
    """A flat swing round him at knee height, seen side-on: the far half of an ellipse from behind round to the point,
    steel and thin where it began, white and two pixels thick at the blade, blood thrown off the near edge."""
    import math, random
    from tiltkit import put
    from bloodfx import Mask, drop, shade
    def f(s, h, d):
        tx, ty = tip(h, d); cx = 30; rx = tx - cx; cy = ty - 1; ry = 5
        for i in range(0, 181):
            a = math.radians(180 + i); x, y = round(cx + math.cos(a) * rx), round(cy + math.sin(a) * ry)
            hot = i > 110
            put(s, x, y, 'W' if hot else 'S')
            if hot: put(s, x, y + 1, 'S')
        m = Mask(); rnd = random.Random(seed)
        for k in range(4):
            a = math.radians(300 + 14 * k); drop(m, cx + math.cos(a) * rx + rnd.randint(-2, 2), cy + 3 + rnd.randint(0, 2), 1.1, 0.8, 0.4)
        shade(s, m)
    return f


# ---- NSpecial: the strike frame of every swing ----
SWINGS = {
    '1': ('hit 1: rising cut', pose(2, 3, -25, ext=-25, stance=st(9, -8), flare=18, tail=1, tilt=2,
                                     fx=both(smear(26, 5), blood_arc(14, seed=1)))),
    '2U': ('2 up: high cut', pose(1, 2, -75, ext=-70, stance=st(8, -7), tail=1,
                                  fx=both(smear(15, 5, arm=-70), blood_arc(-5, seed=2, arm=-70)))),
    '2F': ('2 fwd: cut down', pose(3, 3, 25, ext=25, stance=st(10, -9), flare=20, tilt=3,
                                   fx=both(smear(-55, 5), blood_arc(-35, seed=3)))),
    '2D': ('2 down: low stab', pose(6, 3, 22, ext=18, stance=st(12, -10), flare=20, tail=1, tilt=3,
                                    fx=both(pierce(14), flick(3, 30, 6, seed=4)), spark=(2, 0, True))),
    '3U': ('3 up: over the top', pose(0, -1, -115, ext=-100, stance=st(6, -6), tail=2, arm_back=True,
                                      fx=both(smear(-20, 5, arm=-100), blood_arc(-40, seed=5, arm=-100)))),
    '3F': ('3 fwd: chest sweep', pose(3, 4, -4, ext=-4, stance=st(11, -9), flare=24, tilt=4, tail=1,
                                      fx=flat_sweep(6))),
    '3D': ('3 down: floor sweep', pose(9, 4, 22, ext=5, stance=st(13, -11), flare=26, tilt=5,
                                       fx=both(flat_sweep(7), dust(52, 0)))),
    '4U': ('4 up: launcher', pose(-3, 0, -105, ext=-95, stance=(('swing', 40, 70), ('swing', -30, 30)), tail=2, arm_back=True,
                                  fx=both(smear(30, 7, arm=-95), blood_arc(10, w=3, flung=5, seed=8, arm=-95), apex_star))),
    '4F': ('4 fwd: lunge (Bloodlust: bolt)', pose(4, 5, 0, ext=0, stance=st(14, -12), flare=36, tail=2, tilt=5,
                                                  fx=both(pierce(22), flick(5, 30, 9, seed=9), dust(28 - 12, 0, back=True)),
                                                  spark=(2, 0, True))),
    '4D': ('4 down: stab flurry', pose(7, 4, 28, ext=28, stance=st(13, -11), flare=24, tail=1, tilt=3,
                                       fx=both(ghosts([(-5, -3), (5, -6), (-9, -9), (9, -10)]), pierce(10, False, False, ((3, 5),)),
                                               flick(3, 30, 6, seed=10)))),
}

# ---- UAir: three takes, curl / unfurl strike / settle ----
UAIR = [
    ('A  unfurl, arc ends in front (Mechlair)', [
        pose(2, -2, 150, arm=(-6, 3), stance=TUCK, tilt=24, cape=(1, 0)),
        pose(-3, 0, 45, ext=40, stance=DANGLE, tilt=-6, tail=2, flare=-10,
             fx=both(smear(160, 7, arm=40, way=1), blood_arc(200, seed=21, arm=40, way=1))),
        pose(-1, 0, 25, arm=(1, 2), stance=TUCK, fx=tipdrip(3)),
    ]),
    ('B  unfurl, arc ends behind', [
        pose(2, -2, 40, arm=(0, 3), stance=TUCK, tilt=24, cape=(1, 0)),
        pose(-3, -1, 145, ext=150, stance=DANGLE, tilt=-6, tail=2, flare=-20, arm_back=True,
             fx=both(smear(20, 7, arm=150, way=-1), blood_arc(-20, seed=22, arm=150, way=-1))),
        pose(-1, 0, -40, arm=(0, -2), stance=TUCK, fx=shed(23, fwd=-1)),
    ]),
    ('C  as A, with a blood crown', [
        pose(2, -2, 150, arm=(-6, 3), stance=TUCK, tilt=24, cape=(1, 0)),
        pose(-3, 0, 45, ext=40, stance=DANGLE, tilt=-6, tail=2, flare=-10,
             fx=both(smear(160, 5, arm=40, way=1), blood_arc(185, w=3.2, flung=7, seed=24, lag=2, arm=40, way=1),
                     lambda s, h, d: star(s, 37 - 2, 26 - 3 - 41, 9, 5))),
        pose(-1, 0, 25, arm=(1, 2), stance=TUCK, fx=both(tipdrip(4), flick(4, 60, 8, seed=25, a_off=-70))),
    ]),
]


def cell(fr, crop=(0, 0, 160, 120)):
    im = K.comp(fr).crop(crop); bg = Image.new('RGBA', im.size, (110, 112, 128, 255)); bg.alpha_composite(im)
    return bg.resize((im.width * 2, im.height * 2), Image.NEAREST)


# NSpecial route map: columns = hits, rows = up / forward / down
CW, CH = 320, 240
b = Image.new('RGBA', (20 + 4 * (CW + 10), 50 + 3 * (CH + 24)), (30, 31, 40, 255)); d = ImageDraw.Draw(b)
d.text((10, 10), 'Jacques NSpecial: combo slash. Press B again in each swing\'s ending; hold up / forward / down to pick the '
       'next. 4 hits (route idea after TheMH06\'s Workshop Roy)', fill=(230, 200, 140))
for r, lab in enumerate(('up', 'forward', 'down')): d.text((10, 50 + r * (CH + 24) + CH // 2), '', fill=(200, 200, 200))
for c in range(4): d.text((10 + c * (CW + 10), 30), f'hit {c + 1}', fill=(220, 220, 220))
place = {'1': (0, 1)}
for k in range(2, 5):
    for r, s in enumerate('UFD'): place[f'{k}{s}'] = (k - 1, r)
for key, (col, row) in place.items():
    lab, fr = SWINGS[key]; x, y = 10 + col * (CW + 10), 46 + row * (CH + 24)
    b.alpha_composite(cell(fr), (x, y + 14)); d.text((x, y), lab, fill=(255, 255, 255))
b.save(f'{OUT}/nspecial_combo_keys.png')

# UAir options
u = Image.new('RGBA', (20 + 220 + 3 * (CW + 10), 40 + 3 * (CH + 20)), (30, 31, 40, 255)); d = ImageDraw.Draw(u)
d.text((10, 10), 'Jacques UAir after Mechlair (MedK and tome123, Workshop 1924848558): curl, unfurl into one tall arc, settle. '
       'Pick A, B or C', fill=(230, 200, 140))
for i, (lab, frs) in enumerate(UAIR):
    y = 34 + i * (CH + 20); d.text((10, y + 10), lab, fill=(255, 255, 255))
    for j, fr in enumerate(frs): u.alpha_composite(cell(fr), (230 + j * (CW + 10), y))
u.save(f'{OUT}/uair_mechlair_options.png')
print('boards written')
