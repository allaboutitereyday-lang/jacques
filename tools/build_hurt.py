"""Tech (4), hurt (6), hurt_tumble (4), per docs/boards/hurt.png.
One tucked curl turned in exact quarter turns drives the tumble and the tech roll; the hurt poses are built upright and
turned whole where Kiryu's are (lying, upside down, doubled over). usage: build_hurt.py <idle1_dir> <crouch_dir> <out_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from jparts import W, H, C, ORDER, blank, shifted, legs, sword, save_frames
IDLE, CROUCH, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
S = lambda t, k: ('swing', t, k)
P = lambda dx: ('plant', dx, 49.0)


def head(dx=0, dy=0, hurt=False):
    im = shifted(f'{IDLE}/head.png', dx, dy)
    if hurt:                                                     # eye squeezed shut, mouth open
        px = im.load()
        for x, y, c in ((36, 17, 'A'), (37, 17, 'A'), (37, 16, 'A'), (35, 20, 'A'), (36, 20, 'A'), (36, 21, 'r')):
            px[x + dx, y + dy] = C[c] + (255,)
    return im


def turn_part(path, quarters_cw, pivot, dx=0, dy=0):
    """A part turned in exact quarter turns about a joint (used for the arm about the shoulder)."""
    im = shifted(path, dx, dy); return rot(im, -quarters_cw, pivot)


def rot(im, quarters_ccw, c):
    big = Image.new('RGBA', (W + 80, H + 80)); big.alpha_composite(im, (40, 40))
    cx, cy = c[0] + 40, c[1] + 40; r = 40
    tile = big.crop((cx - r, cy - r, cx + r, cy + r))
    for _ in range(quarters_ccw % 4): tile = tile.transpose(Image.Transpose.ROTATE_90)
    big = Image.new('RGBA', (W + 80, H + 80)); big.alpha_composite(tile, (cx - r, cy - r))
    return big.crop((40, 40, 40 + W, 40 + H))


def comp(parts):
    im = blank()
    for l in ORDER:
        if l in parts: im.alpha_composite(parts[l])
    return im


def place(im, cx=None, bottom=None, cy=None):
    bb = im.getbbox(); dx = dy = 0
    if cx is not None: dx = cx - (bb[0] + bb[2]) // 2
    if bottom is not None: dy = bottom - bb[3] + 1
    if cy is not None: dy = cy - (bb[1] + bb[3]) // 2
    out = blank(); out.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0))); return out


def single(im):
    f = {l: blank() for l in ORDER}; f['torso'] = im; return f


def ball(hurt):
    """The double jump's cape-wrapped ball. hurt: pained face, one boot kicked loose, cape corner flapping open."""
    import math
    from PIL import ImageDraw
    cx, cy, r = 32, 30, 10.5
    im = blank(); px = im.load()
    if hurt:                                                     # cape corner torn open behind him
        d = ImageDraw.Draw(im)
        d.polygon([(cx - 8, cy - 5), (cx - 17, cy - 9), (cx - 14, cy - 2), (cx - 18, cy + 3), (cx - 8, cy + 5)], fill=C['m'])
        d.line([(cx - 8, cy), (cx - 16, cy - 7)], fill=C['l']); d.line([(cx - 8, cy + 2), (cx - 16, cy + 3)], fill=C['l'])
        d.line([(cx + 5, cy + 6), (cx + 13, cy + 11)], fill=C['l'], width=3)          # leg flung out
        d.ellipse([cx + 11, cy + 9, cx + 16, cy + 13], fill=C['l']); d.point((cx + 14, cy + 10), fill=C['c'])
    for y in range(H):
        for x in range(W):
            dx, dy = x + .5 - cx, y + .5 - cy; dd = math.hypot(dx, dy)
            if dd <= r:
                ang = math.degrees(math.atan2(dy, dx)); col = 'm'
                if -150 < ang < -20 and dd > r - 4: col = 'l'
                if -110 < ang < -40 and dd > r - 2: col = 'c'
                if 100 < ang < 200 and dd > r - 2.2: col = 'O'
                if 100 < ang < 200 and r - 3.2 < dd <= r - 2.2: col = 'N'
                px[x, y] = (C[col] if col != 'N' else (150, 98, 24)) + (255,)
    im.alpha_composite(head(0, 0, hurt).crop((25, 11, 41, 24)), (cx - 3, cy - 14))
    d = ImageDraw.Draw(im)
    for bx, by in ((cx + 7, cy + 4),) + (() if hurt else ((cx + 4, cy + 8),)):
        d.ellipse([bx - 2, by - 2, bx + 2, by + 1], fill=C['l']); d.point((bx + 1, by - 1), fill=C['c'])
    d.rectangle([cx + 7, cy - 2, cx + 9, cy], fill=C['O']); d.point((cx + 9, cy - 2), fill=C['G'])
    pp = im.load(); add = []
    for y in range(H):
        for x in range(W):
            if pp[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and pp[x + a, y + b][3] and pp[x + a, y + b][:3] != C['A']
                                        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): add.append((x, y))
    for q in add: pp[q] = C['A'] + (255,)
    tip = (cx - 14, cy + 12) if not hurt else (cx - 6, cy + 20)  # hurt: the blade swings loose below him
    blade = blank(); ImageDraw.Draw(blade).line([(cx + 8, cy - 1), tip], fill=C['W']); bp = blade.load()
    for y in range(H - 1):
        for x in range(W):
            if bp[x, y][3]: pp[x, y] = C['W'] + (255,); pp[x + (1 if hurt else 0), y + (0 if hurt else 1)] = C['S'] + (255,)
    pp[tip[0] + (0 if hurt else -1), tip[1] + 1] = C['A'] + (255,)
    return im


def curl(hurt, near=None, far=None):
    """Knees pulled up in front of the chest (legs drawn over the torso), head ducked, blade held flat past the shins.
    hurt: legs looser, ponytail flung up, cape lifted, face pained."""
    i = lambda n, dx=0, dy=0: shifted(f'{IDLE}/{n}.png', dx, dy)
    near = near or (S(120, 120) if hurt else S(135, 150))
    far = far or (S(95, 85) if hurt else S(120, 145))
    im = blank()
    for part in (i('cape', -1, -2 if hurt else 0), i('ponytail', 0, -3 if hurt else 0), i('torso', 0, 1),
                 legs(((34, 36), (30, 36)), near, far), head(1, 3, hurt), i('arm', -1, 4),
                 sword((45, 33), 15 if hurt else 30, length=16)):
        im.alpha_composite(part)
    return im


def upright(dy=0, lean=0, near=P(5), far=P(-5), arm=None, hand=(47, 28), deg=0, cape=(0, 0), tail=0, hurt=True, hx=0, hy=0):
    i = lambda n, dx=0, ddy=0: shifted(f'{IDLE}/{n}.png', dx, dy + ddy)
    return {'cape': i('cape', *cape), 'legs': legs(((34, 35 + dy), (29, 35 + dy)), near, far), 'torso': i('torso', lean),
            'ponytail': i('ponytail', lean, tail), 'head': head(lean + hx, dy + hy, hurt),
            'sword': sword((hand[0] + lean, hand[1] + dy), deg), 'arm': arm if arm is not None else i('arm', lean)}


AIR = (32, 28)
CH, CT = curl(True), curl(False)
cc = lambda im: ((lambda b: ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2))(im.getbbox()))
TUMBLE = [single(place(rot(CH, q, cc(CH)), cx=AIR[0], cy=AIR[1])) for q in (0, 1, 2, 3)]

# hurt poses, matched to Kiryu's six
stagger = upright(dy=1, lean=-2, near=P(6), far=P(-8), hand=(45, 31), deg=40, cape=(2, -1), tail=-2, hx=-1)
arm_up = turn_part(f'{IDLE}/arm.png', -1, (36, 25))                       # forearm raised across the face
guard = upright(dy=2, lean=-1, near=P(5), far=P(-6), arm=arm_up, hand=(39, 14), deg=30, cape=(1, 0), tail=-1, hy=1)
lay_arm = turn_part(f'{IDLE}/arm.png', 1, (36, 25))                       # arm down at his side
flat = comp(upright(near=S(10, 15), far=S(-5, 10), arm=lay_arm, hand=(33, 36), deg=78, cape=(-1, 1)))
LYING = place(rot(flat, 1, (32, 32)), cx=34, bottom=51)                   # on his back, face up
upper = comp({'cape': shifted(f'{IDLE}/cape.png', 0, 0), 'torso': shifted(f'{IDLE}/torso.png', 0, 0),
              'ponytail': shifted(f'{IDLE}/ponytail.png', 0, -1), 'head': head(1, 1, True),
              'sword': sword((46, 30), -105, length=20), 'arm': shifted(f'{IDLE}/arm.png', 0, 1)})
fold = rot(upper, -1, (32, 35))                                           # doubled over forward from the hips
FOLDED = comp({'legs': legs(((34, 35), (29, 35)), P(4), P(-4)), 'torso': fold})
HURT = [single(place(CH, cx=AIR[0], cy=AIR[1])),                         # 1 curled, knocked back
        stagger,                                                         # 2 stagger
        single(place(rot(CH, 2, cc(CH)), cx=AIR[0], cy=AIR[1])),          # 3 upside down
        single(LYING),                                                   # 4 flat on his back
        single(FOLDED),                                                  # 5 doubled over
        guard]                                                           # 6 guarding the face

TECH = [single(place(rot(CT, q, cc(CT)), cx=33, bottom=51)) for q in (1, 2, 3)]   # back roll along the floor
TECH.append({l: Image.open(f'{CROUCH}/crouch2_{l}.png').convert('RGBA') for l in ORDER})
for name, fr in (('tech', TECH), ('hurt', HURT), ('tumble', TUMBLE)):
    save_frames(fr, OUT, name, crop=(0, 0, 80, 56))
    os.replace(f'{OUT}/strip.png', f'{OUT}/{name}_strip.png')
