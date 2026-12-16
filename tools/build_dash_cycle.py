"""Leg PNGs for the 8-frame dash. Frames 1 and 8 are the approved keys (already in dash.aseprite);
this writes near/far leg layers for frames 2-7. Frames 4-7 reuse shapes with front/back legs swapped.
usage: build_dash_cycle.py <out_dir>"""
import sys, os, importlib.util
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
P = {'A': (25, 20, 24), 'C': (84, 84, 102), 'L': (50, 50, 64), 'M': (34, 32, 44)}

def load_keys():
    src = open(os.path.join(os.path.dirname(__file__), 'build_dash_keys.py')).read()
    ns = {}
    exec(src[src.index('LEGS = {'):src.index('\n\n\ndef sword2')], ns)  # LEGS + thicken
    return ns['LEGS'], ns['thicken']

LEGS, thicken = load_keys()
KEY = {'contact': {'near': LEGS['contact']['near'], 'far': thicken(LEGS['contact']['far'])},
       'flight': {'near': LEGS['flight']['near'], 'far': thicken(LEGS['flight']['far'])}}
NEW = {
 'passing': {'near': [  # support leg under the hips, knee flexed forward
    (38, 34, "AMLLCCA"), (39, 34, "AMLLCCA"), (40, 35, "AMLLCCA"), (41, 35, "AMLLCCA"), (42, 36, "AMLLCCA"),
    (43, 36, "AMLLCA"), (44, 35, "AMLLCA"), (45, 35, "AMLLCA"), (46, 34, "AMLLCA"), (47, 34, "AMLLCA"),
    (48, 34, "AMLLCA"), (49, 34, "AMLLLCCA"), (50, 34, "AMMLLLLCA"), (51, 34, "AAAAAAAAA")],
  'far': [  # swing leg: heel tucked under the seat, knee coming forward behind the support leg
    (37, 25, "AAAA"), (38, 24, "ALMMA"), (38, 30, "AMMMMMLA"), (39, 24, "ALMMMA"), (39, 31, "AMMMMMLA"),
    (40, 25, "AMMMMMMMMMMMLA"), (41, 26, "AMMMMMMMMMMMMLA"), (42, 27, "AAAAAMMMMMMMLA"), (43, 33, "AAAAAAAA")]},
 'pushoff': {'near': [  # support leg extended behind, pushing off the toe
    (37, 33, "AMLLCCA"), (38, 32, "AMLLCCA"), (39, 31, "AMLLCCA"), (40, 31, "AMLLCCA"), (41, 30, "AMLLCCA"),
    (42, 29, "AMLLCCA"), (43, 29, "AMLLCA"), (44, 28, "AMLLCA"), (45, 27, "AMLLCA"), (46, 27, "AMLLCA"),
    (47, 26, "AMLLCA"), (48, 25, "AMLLCA"), (49, 23, "AMLLLCCA"), (50, 22, "AMMLLLLCA"), (51, 22, "AAAAAAAAA")],
  'far': None},  # knee drive forward = flight key's front leg, in back-leg colours
}
NEW['pushoff']['far'] = 'flight-near'
TO_FAR = {'C': 'L', 'L': 'M', 'M': 'M', 'A': 'A'}
TO_NEAR = {'M': 'L', 'L': 'C', 'C': 'C', 'A': 'A'}

def recol(spec, m):
    return [(y, x, ''.join(m.get(c, c) for c in s)) for y, x, s in spec]

def img(spec):
    im = Image.new('RGBA', (80, 56), (0, 0, 0, 0))
    for y, x0, s in spec:
        for i, ch in enumerate(s):
            if ch in P: im.putpixel((x0 + i, y), P[ch] + (255,))
    return im

frames = {
    2: (NEW['passing']['near'], NEW['passing']['far']),
    3: (NEW['pushoff']['near'], recol(KEY['flight']['near'], TO_FAR)),
    4: (recol(KEY['flight']['far'], TO_NEAR), recol(KEY['flight']['near'], TO_FAR)),
    5: (recol(KEY['contact']['far'], TO_NEAR), recol(KEY['contact']['near'], TO_FAR)),
    6: (recol(NEW['passing']['far'], TO_NEAR), recol(NEW['passing']['near'], TO_FAR)),
    7: (recol(KEY['flight']['near'], TO_NEAR), recol(NEW['pushoff']['near'], TO_FAR)),
}
for f, (near, far) in frames.items():
    img(near).save(f'{OUT}/f{f}_near.png'); img(far).save(f'{OUT}/f{f}_far.png')
# preview legs-only strip incl. keys
bg = (110, 112, 128, 255); strip = Image.new('RGBA', (8 * 40, 18), bg)
allf = {1: (KEY['contact']['near'], KEY['contact']['far']), **frames, 8: (KEY['flight']['near'], KEY['flight']['far'])}
for f in range(1, 9):
    c = Image.new('RGBA', (80, 56), (0, 0, 0, 0)); c.alpha_composite(img(allf[f][1])); c.alpha_composite(img(allf[f][0]))
    strip.alpha_composite(c.crop((12, 35, 52, 53)), ((f - 1) * 40, 0))
strip.resize((strip.width * 4, strip.height * 4), Image.NEAREST).save(OUT + '/legs_strip.png')
