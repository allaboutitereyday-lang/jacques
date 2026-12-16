"""Jacques front view and RotSprite-style rotation. Import only.
front_body(): full front-facing body, symmetric halves mirrored then the sword side drawn on top."""
import os, sys, math
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from jparts import W, H, blank
P = {'A': (25, 20, 24), 'H': (255, 244, 190), 'I': (232, 196, 112), 'J': (170, 128, 70),
     's': (218, 196, 196), 't': (248, 234, 228), 'u': (162, 136, 152), 'r': (200, 16, 46), 'g': (200, 16, 46), 'X': (110, 10, 30),
     'D': (34, 32, 44), 'L': (50, 50, 64), 'C': (84, 84, 102), 'O': (220, 164, 40), 'G': (255, 222, 98), 'N': (150, 98, 24),
     'W': (255, 255, 255), 'S': (200, 206, 220), 'T': (118, 124, 146)}
# left half incl. centre column (16 wide, centre = index 15); mirrored to give 31 columns. rows from y=11.
HALF = [
    "...........AAAAA",   # 11
    ".........AAHHHHH",
    "........AHHHHHHI",
    "........AHHIIIII",
    ".......AJHIIJIII",
    ".......AJJsstttt",   # 16 forehead
    ".......AJJsAAttt",   # brows
    ".......AJJsrsttt",   # eyes
    ".......AJJssttts",
    "........AJssttsu",   # nose
    "........AJsstttt",
    ".........AssttAr",   # mouth, red lip
    "..........AussAs",
    "...........AAAAA",   # 24 chin
    ".......AAAAAAArr",   # 25 shoulders, cravat knot
    "......ACLLDDDDOg",
    ".....ACLADDDDOLL",
    "....ADCLADDDDOLL",
    "....ADCLADDDDOLL",
    "....ADLLADDDDOLL",   # 30
    "....ADLLADDDDOLL",
    "...ADDLLADDDDOLL",
    "...ADDLLADDDDOLL",
    "...ADAOGAOOOOOOG",   # 34 glove at the hip, belt
    "...ADAONALDDDOLL",
    "...ADDAAALCCCOAD",   # 36 coat skirt opens over the legs
    "...ADDDDALCCCOAD",
    "..ADDDDALCCCOADD",
    "..ADDDDALCCCOADD",
    ".ADDDDALCCCCOADD",   # 40
    ".ADDDDALLCCCOADD",
    ".AODDDAOOOOOOADD",   # gold hem
    "..AOOAAAAAAAALDD",
    "........ALDDDDAA",   # 44 legs apart, Kiryu's stance
    "........ALDDDA..",
    ".......ALDDDA...",
    ".......ALDDDA...",
    "......ALDDDDA...",
    "......ALLLLLA...",
    ".....ALCCCCLA...",   # 50 boots
    ".....AAAAAAAA...",
]
X0 = 32 - 15


def _put(im, x, y, ch):
    if ch in P and 0 <= x < W and 0 <= y < H: im.putpixel((x, y), P[ch] + (255,))


def outline(im):
    px = im.load(); add = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and px[x + a, y + b][3] and px[x + a, y + b][:3] != P['A']
                                        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): add.append((x, y))
    for q in add: px[q] = P['A'] + (255,)
    return im


def front_body(dy=0, salute=True, head=True, right_arm=True):
    im = blank()
    for j, half in enumerate(HALF):
        full = half + half[:-1][::-1]
        for i, ch in enumerate(full):
            if not head and j < 14: continue
            _put(im, X0 + i, 11 + j + (dy if j < 32 else dy // 2 if j < 37 else 0), ch)
    if salute or not right_arm:                             # the screen-right arm leaves its hanging pose
        for y in range(32, 36):
            for x in (40, 41): _put(im, x, y + (dy if y < 43 else 0), 'D')
    if salute:                                              # forearm raised, blade upright beside the face: the fencer's salute
        for x, y, ch in ((40, 29, 'O'), (41, 29, 'G'), (42, 29, 'O'), (40, 30, 'N'), (41, 30, 'O'), (42, 30, 'O'), (40, 31, 'L'), (41, 31, 'L')):
            _put(im, x, y + dy, ch)
        for x in range(39, 44): _put(im, x, 28 + dy, 'T' if x in (39, 43) else 'S')     # cup guard
        for y in range(4, 28):
            _put(im, 41, y + dy, 'r' if y in (8, 9) else 'W'); _put(im, 42, y + dy, 'S')
        outline(im)
    return im


def mirror(im, cx=32):
    from PIL import ImageOps
    m = ImageOps.mirror(im); out = blank(); dx = 2 * cx - (W - 1)
    out.alpha_composite(m, (max(dx, 0), 0), (max(-dx, 0), 0)); return out


def _scale2x(im):
    w, h = im.size; s = im.load(); out = Image.new('RGBA', (w * 2, h * 2)); o = out.load()
    for y in range(h):
        for x in range(w):
            E = s[x, y]; B = s[x, max(y - 1, 0)]; D = s[max(x - 1, 0), y]; F = s[min(x + 1, w - 1), y]; Hh = s[x, min(y + 1, h - 1)]
            if B != Hh and D != F:
                e0 = D if D == B else E; e1 = F if B == F else E; e2 = D if D == Hh else E; e3 = F if Hh == F else E
            else:
                e0 = e1 = e2 = e3 = E
            o[2 * x, 2 * y] = e0; o[2 * x + 1, 2 * y] = e1; o[2 * x, 2 * y + 1] = e2; o[2 * x + 1, 2 * y + 1] = e3
    return out


def rotsprite(im, deg_cw, centre):
    """RotSprite-style: scale2x three times (8x), rotate nearest-neighbour, sample back down. Keeps pixel clusters clean."""
    big = Image.new('RGBA', (W + 80, H + 80)); big.alpha_composite(im, (40, 40))
    cx, cy = centre[0] + 40, centre[1] + 40; r = 40
    tile = big.crop((cx - r, cy - r, cx + r, cy + r))
    for _ in range(3): tile = _scale2x(tile)
    tile = tile.rotate(-deg_cw, resample=Image.NEAREST, center=(tile.width / 2, tile.height / 2))
    small = Image.new('RGBA', (2 * r, 2 * r)); sp = small.load(); tp = tile.load()
    for y in range(2 * r):
        for x in range(2 * r):
            p = tp[x * 8 + 4, y * 8 + 4]; sp[x, y] = p if p[3] == 255 else (0, 0, 0, 0)
    big = Image.new('RGBA', (W + 80, H + 80)); big.alpha_composite(small, (cx - r, cy - r))
    return big.crop((40, 40, 40 + W, 40 + H))
