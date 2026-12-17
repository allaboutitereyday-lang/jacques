"""Blood blade options (Isaiah: "Start the blood blade"): how his rapier looks while Bloodlust runs. Three takes on
four poses (en garde, ftilt cut, fair lunge, uair apex), next to the blade as it is now:
  A crimson steel: the whole blade turns blood red, edge bright, underside deep; swing smears and streaks go red too.
  B soaked tip: the outer half of the blade is coated, blood running down it and hanging in drips; the base stays steel.
  C bleeding glow: the steel stays, its outline burns blood red, and the point glows.
usage: board_bloodblade.py <idle1_dir> <out_png>"""
import sys, os, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
import jparts, jfront
jparts.H = jfront.H = K.H = 96
jparts.W = jfront.W = K.W = 136
K.OX = 24
from tiltkit import pose
from swordfx import both, smear, blood_arc, pierce, star, tip
K.IDLE, OUT = sys.argv[1:3]
C = K.C
RGB = {v: k for k, v in C.items()}
LOOK = None
_sword = jparts.sword


def coated(hand, deg, length=26):
    im = _sword(hand, deg, length)
    if LOOK in (None, 'A'): return im                     # A is a recolour of the whole layer, done after the fx
    px = im.load(); a = math.radians(deg); ux, uy = math.cos(a), math.sin(a)
    hx, hy = hand
    along = lambda x, y: (x - hx) * ux + (y - hy) * uy     # distance out along the blade from the hand
    pts = [(x, y) for y in range(im.height) for x in range(im.width) if px[x, y][3]]
    if LOOK == 'B':
        for x, y in pts:
            k = RGB.get(px[x, y][:3]); t = along(x, y) / length
            if t < 0.45: continue
            if k == 'W': px[x, y] = C['R' if t < 0.92 else 'r'] + (255,)
            elif k in ('S', 'r'): px[x, y] = C['r' if t < 0.8 else 'X'] + (255,)
        # drips hang straight down off the underside
        for t, n in ((0.55, 2), (0.72, 3), (0.9, 2)):
            bx, by = round(hx + ux * length * t), round(hy + uy * length * t)
            y = by + 1
            while y < im.height and px[bx, y][3]: y += 1
            for k in range(n): px[bx, y + k] = C['r' if k < n - 1 else 'X'] + (255,)
    if LOOK == 'C':
        for x, y in pts:
            k = RGB.get(px[x, y][:3])
            if k == 'A' and along(x, y) > 1: px[x, y] = C['X'] + (255,)
        g = blank_like(im); gp = g.load()
        for x, y in pts:                                     # a one-pixel red halo round the blade
            if along(x, y) <= 2: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if 0 <= q[0] < im.width and 0 <= q[1] < im.height and not px[q][3]: gp[q] = C['r'] + (255,)
        g.alpha_composite(im); im = g
        tx, ty = round(hx + ux * length), round(hy + uy * length)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (tx + 2 * dx, ty + 2 * dy)
            if 0 <= q[0] < im.width and 0 <= q[1] < im.height: im.putpixel(q, C['R'] + (255,))
    return im


def blank_like(im):
    return Image.new('RGBA', im.size, (0, 0, 0, 0))


jparts.sword = coated


def apex(s, h, d):
    x, y = tip(h, d); star(s, x, y - 2, 9, 5)


POSES = [
    ('en garde', lambda: pose(1, 0, 0)),
    ('ftilt cut', lambda: pose(4, 3, 28, ext=28, stance=(('plant', 10, 49.0), ('plant', -9, 49.0)), flare=22, tail=1, tilt=3,
                               fx=both(smear(-100, 6), blood_arc(-70, seed=1)))),
    ('fair lunge', lambda: pose(0, 4, 0, ext=0, stance=(('swing', -25, 30), ('swing', -45, 20)), flare=34, tail=1,
                                fx=pierce(18), spark=(2, 0, True))),
    ('uair apex', lambda: pose(0, 0, -88, ext=-80, stance=(('swing', 10, 25), ('swing', -8, 30)), tail=2, spark=(0, -2, True),
                               fx=both(smear(25, 6, arm=-80), blood_arc(-10, seed=52, arm=-80), apex))),
]
LOOKS = [(None, 'now'), ('A', 'A  crimson steel'), ('B', 'B  soaked tip'), ('C', 'C  bleeding glow')]
NOTES = {None: 'the blade today',
         'A': 'whole blade red; smears and streaks go red. Done in-engine as a colour swap: every animation at once',
         'B': 'outer half coated, drips hanging; the base stays steel. A second copy of every strip with a blade',
         'C': 'steel kept, outline and halo burn red, the point glows. A second copy of every strip with a blade'}


def recolour_A(im):
    px = im.load(); swap = {'W': 'R', 'S': 'r', 'T': 'X', 'r': 'X'}
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] and RGB.get(p[:3]) in swap: px[x, y] = C[swap[RGB[p[:3]]]] + (255,)
    return im


SC, CW, CH = 3, 136, 72
top = 12
board = Image.new('RGBA', (16 + 190 + len(POSES) * CW * SC, 40 + len(LOOKS) * (CH * SC + 30)), (30, 31, 40, 255))
d = ImageDraw.Draw(board)
d.text((8, 10), 'Jacques: blood blade while Bloodlust runs. Pick A, B or C', fill=(230, 200, 140))
for j, (name, _) in enumerate(POSES): d.text((206 + j * CW * SC, 26), name, fill=(200, 200, 200))
for i, (look, label) in enumerate(LOOKS):
    LOOK = look; y0 = 40 + i * (CH * SC + 30)
    d.text((8, y0 + 8), label, fill=(255, 255, 255))
    words, line, yy = NOTES[look].split(), '', y0 + 26
    for w in words:
        if len(line) + len(w) > 28: d.text((8, yy), line, fill=(170, 170, 180)); yy += 12; line = ''
        line += w + ' '
    d.text((8, yy), line, fill=(170, 170, 180))
    for j, (_, mk) in enumerate(POSES):
        fr = mk()
        if look == 'A': fr['sword'] = recolour_A(fr['sword'])
        im = K.comp(fr).crop((0, top, CW, top + CH))
        bg = Image.new('RGBA', im.size, (110, 112, 128, 255)); bg.alpha_composite(im)
        board.alpha_composite(bg.resize((CW * SC, CH * SC), Image.NEAREST), (200 + j * CW * SC, y0))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
board.save(OUT); print(OUT, board.size)
