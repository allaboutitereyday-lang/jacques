"""Shared helpers for Jacques's tilts: a tall attack canvas (112x80, origin (32,75)) so overhead blades fit,
the straight sword arm from the jab, blade FX (speed lines, crescent arcs, spin ring, ground trail, blood flick),
and an upper-body lean done with RotSprite. All coordinates are given in the 56-high movement frame (ground row 51)
and lifted by OY here. Import only."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import jparts
jparts.W, jparts.H = 112, 80
from jparts import C, blank
import jparts as J
from jfront import rotsprite
W, H, OY = 112, 80, 24
OX = 0               # aerials widen the canvas to the left and set this so backward blades fit
C = dict(C, N=(150, 98, 24))
IDLE = None


def put(im, x, y, c):
    x += OX; y += OY
    if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), C[c] + (255,))


def part(name, dx=0, dy=0):
    return J.shifted(f'{IDLE}/{name}.png', dx + OX, dy + OY)


def legs(hips, near, far):
    im = J.legs(hips, near, far); out = blank(); out.alpha_composite(im, (OX, OY)); return out


def sword(hand, deg, length=26):
    return J.sword((hand[0] + OX, hand[1] + OY), deg, length)


def glint(im, x, y, big=True):
    return J.glint(im, x + OX, y + OY, big)


def rot(im, deg, centre):
    return rotsprite(im, deg, (centre[0] + OX, centre[1] + OY))


def rotpt(p, deg, centre):
    a = math.radians(deg); x, y = p[0] - centre[0], p[1] - centre[1]
    return (centre[0] + x * math.cos(a) - y * math.sin(a), centre[1] + x * math.sin(a) + y * math.cos(a))


def outline_new(im):
    px = im.load(); add = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3] == 0 and any(0 <= x + p < W and 0 <= y + q < H and px[x + p, y + q][3] for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for q in add: px[q] = C['A'] + (255,)


def arm_ext(sh, ang, reach=10):
    """Straight sword arm from the shoulder (as the jab): lit sleeve top, shaded under, gold glove, outline. Returns (image, hand)."""
    im = blank(); a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    t = 0.0
    while t <= reach:
        for k, col in {-1: 'c', 0: 'l', 1: 'l', 2: 'm'}.items():
            put(im, round(sh[0] + ux * t + nx * k), round(sh[1] + uy * t + ny * k), col)
        t += 0.5
    for t in (reach + 1, reach + 2, reach + 3, reach + 4):
        for k, col in {-1: 'G', 0: 'O', 1: 'N'}.items():
            put(im, round(sh[0] + ux * t + nx * (k + 0.5)), round(sh[1] + uy * t + ny * (k + 0.5)), 'O' if t == reach + 4 and col == 'G' else col)
    outline_new(im)
    return im, (round(sh[0] + ux * (reach + 5)), round(sh[1] + uy * (reach + 5) - ny * 0.5))


def arm_bent(sh, upper, fore, lu=7, lf=6):
    """Two-segment sword arm (elbow bent): upper arm then forearm at their own angles, glove at the end. Returns (image, hand)."""
    im = blank()
    def seg(p, ang, ln, cols):
        a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; t = 0.0
        while t <= ln:
            for k, col in cols.items(): put(im, round(p[0] + ux * t + nx * k), round(p[1] + uy * t + ny * k), col)
            t += 0.5
        return (p[0] + ux * ln, p[1] + uy * ln), (ux, uy, nx, ny)
    el, _ = seg(sh, upper, lu, {-1: 'c', 0: 'l', 1: 'l', 2: 'm'})
    wr, (ux, uy, nx, ny) = seg(el, fore, lf, {-1: 'c', 0: 'l', 1: 'm'})
    for t in (1, 2, 3, 4):
        for k, col in {-1: 'G', 0: 'O', 1: 'N'}.items():
            put(im, round(wr[0] + ux * t + nx * (k + 0.5)), round(wr[1] + uy * t + ny * (k + 0.5)), 'O' if t == 4 and col == 'G' else col)
    outline_new(im)
    return im, (round(wr[0] + ux * 5), round(wr[1] + uy * 5))


def tip_of(hand, deg, length=26):
    a = math.radians(deg); return hand[0] + math.cos(a) * length, hand[1] + math.sin(a) * length, math.cos(a), math.sin(a)


def speed(im, hand, deg, offs, length, lead=0, bright=3):
    tx, ty, ux, uy = tip_of(hand, deg); nx, ny = -uy, ux
    for o, back in offs:
        for t in range(length):
            d = lead - back - t
            put(im, round(tx + ux * d + nx * o), round(ty + uy * d + ny * o), 'W' if t < bright else 'S')


def crescent(im, c, r, a0, a1, w=3, cols=('W', 'S')):
    """Blade arc swept from a0 to a1 (screen degrees, 0 = forward, -90 = up) round centre c: thin tail, thick head,
    white rim on the outside, steel inside. FX, so no outline."""
    n = int(abs(a1 - a0) * r / 20) + 2
    for i in range(n + 1):
        t = i / n; a = math.radians(a0 + (a1 - a0) * t)
        th = max(1, round(w * min(1.0, t * 1.4) * (1 if t < 0.9 else (1 - t) * 10 + 0.3)))
        for k in range(th):
            rr = r - k
            put(im, round(c[0] + math.cos(a) * rr), round(c[1] + math.sin(a) * rr), cols[0] if k == 0 else cols[min(k, len(cols) - 1)])


def ring(im, c, rx, ry, front=True):
    """Flat spin ring (the moulinet): the near half white, the far half steel, broken into dashes."""
    for i in range(72):
        a = math.radians(i * 5)
        if i % 9 in (7, 8): continue
        x, y = c[0] + math.cos(a) * rx, c[1] + math.sin(a) * ry
        put(im, round(x), round(y), 'W' if (math.sin(a) > 0) == front else 'S')


def band(im, c, rx, ry, half, th=4):
    """The cape fanned out flat as he spins, seen edge-on: a dark disc th px thick with the gold edge along its rim.
    half='front' draws the near (lower) half, for the sword layer over the body; half='back' the far (upper) half,
    for the cape layer behind it."""
    cols = ['A'] + ['m'] * (th - 2) + ['l', 'G', 'A']
    for i in range(360):
        a = math.radians(i); sn = math.sin(a)
        if (sn > 0) != (half == 'front'): continue
        x, y = round(c[0] + math.cos(a) * rx), round(c[1] + sn * ry)
        for k, col in enumerate(cols): put(im, x, y - len(cols) // 2 + k, col)


def trail(im, x0, x1, y):
    """Ground-skimming streak behind a low blade: white head, steel tail, a lifted dust fleck."""
    for x in range(x0, x1 + 1):
        put(im, x, y, 'W' if x > x1 - 8 else 'S')
        if x > x0 + (x1 - x0) // 3: put(im, x, y - 1, 'W' if x > x1 - 4 else 'S')


def blood(im, pts):
    for x, y, big in pts:
        put(im, x, y, 'R'); put(im, x + 1, y, 'r')
        if big: put(im, x, y + 1, 'r'); put(im, x + 1, y + 1, 'X')


ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']
GARDE = (('plant', 5, 49.0), ('plant', -5, 49.0))


def pose(dy=0, lean=0, deg=0, ext=None, bent=None, arm=(0, 0), stance=GARDE, cape=(0, 0), flare=0, tail=0,
         tilt=0, fx=None, spark=None, sword_len=26, sword_front=False, cape_front=False, arm_back=False, cape_fx=None):
    """One frame. lean shifts the upper body forward; tilt rotates torso, head, ponytail and cape forward round the hips
    (degrees clockwise); ext = straight arm angle, bent = (upper, fore) angles, else the idle arm shifted by arm."""
    hip = (32, 36 + dy)
    up = lambda n, dx=0, ddy=0: part(n, dx, dy + ddy)
    torso, head, tailim = up('torso', lean // 2), up('head', lean), up('ponytail', lean // 2 - (1 if tail else 0), -tail)
    cp = up('cape', *cape)
    if flare: cp = rot(cp, flare, (31 + lean // 2, 26 + dy))
    if cape_fx: cape_fx(cp)
    sh = (37 + lean // 2, 26 + dy)
    if tilt:
        torso, head, tailim, cp = (rot(x, tilt, hip) for x in (torso, head, tailim, cp))
        sh = rotpt(sh, tilt, hip); sh = (round(sh[0]), round(sh[1]))
    if ext is not None: a_im, hand = arm_ext(sh, ext)
    elif bent is not None: a_im, hand = arm_bent(sh, *bent)
    else:
        a_im = up('arm', arm[0] + lean // 2, arm[1]); hand = (47 + arm[0] + lean // 2, 28 + dy + arm[1])
        if tilt:
            a_im = rot(a_im, tilt, hip); h = rotpt(hand, tilt, hip); hand = (round(h[0]), round(h[1]))
    sw = sword(hand, deg, sword_len)
    if fx: fx(sw, hand, deg)
    if spark:
        tx, ty, _, _ = tip_of(hand, deg, sword_len); glint(sw, round(tx) + spark[0], round(ty) + spark[1], spark[2])
    fr = {'legs': legs(((34 + lean // 2, 35 + dy), (29 + lean // 2, 35 + dy)), *stance),
          'torso': torso, 'head': head, 'arm': a_im, 'sword': sw, 'ponytail': tailim, 'cape': cp}
    fr['_hand'], fr['_deg'] = hand, deg
    fr['_order'] = (['sword', 'arm', 'legs', 'torso', 'ponytail', 'cape', 'head'] if cape_front else
                    ['cape', 'legs', 'torso', 'ponytail', 'sword', 'arm', 'head'] if arm_back else
                    ['sword', 'cape', 'legs', 'torso', 'ponytail', 'head', 'arm'] if not sword_front and deg > 100 else ORDER)
    return fr


def comp(fr):
    from PIL import Image
    out = blank()
    for l in fr.get('_order', ORDER): out.alpha_composite(fr[l])
    return out
