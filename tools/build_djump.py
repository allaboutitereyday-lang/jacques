"""Double jump (8): stretch, tuck, cape-wrapped ball rolling forward (4 exact 90-degree turns),
unfurl with the cape opening into bat wings. usage: build_djump.py <idle1_dir> <jump_frames_dir> <out_dir>"""
import sys, os, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from build_dash_rig import solve, leg_pixels, to_img
IDLE, JUMP, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 80, 56
C = {'A': (25, 20, 24), 'C': (84, 84, 102), 'L': (50, 50, 64), 'M': (34, 32, 44), 'O': (220, 164, 40), 'G': (255, 222, 98),
     'N': (150, 98, 24), 'W': (255, 255, 255), 'S': (200, 206, 220), 'T': (118, 124, 146), 'r': (200, 16, 46)}
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']
blank = lambda: Image.new('RGBA', (W, H), (0, 0, 0, 0))


def shifted(path, dx, dy):
    im = Image.open(path).convert('RGBA'); out = blank()
    out.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0))); return out


def outline(im):
    px = im.load(); add = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and px[x + a, y + b][3] and px[x + a, y + b][:3] != C['A']
                                        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for q in add: px[q] = C['A'] + (255,)
    return im


def ball():
    """Jacques tucked and wrapped in the cape, facing right: hair crown top-right, boots bottom-right, rapier along the back."""
    cx, cy, r = 32, 30, 10.5
    im = blank(); px = im.load()
    for y in range(H):
        for x in range(W):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy)
            if d <= r:
                ang = math.degrees(math.atan2(dy, dx))          # 0 = right, -90 = up
                col = 'M'
                if -150 < ang < -20 and d > r - 4: col = 'L'     # light from upper right on the wrapped cape
                if -110 < ang < -40 and d > r - 2: col = 'C'
                if 100 < ang < 200 and d > r - 2.2: col = 'O'    # gold hem wrapping the lower back
                if (100 < ang < 200) and r - 3.2 < d <= r - 2.2: col = 'N'
                px[x, y] = C[col] + (255,)
    head = Image.open(f'{IDLE}/head.png').convert('RGBA').crop((25, 11, 41, 24))  # 16x13, face right
    im.alpha_composite(head, (cx - 3, cy - 14))                  # crown pokes out top-right, chin tucked
    d = ImageDraw.Draw(im)
    for bx, by in ((cx + 7, cy + 4), (cx + 4, cy + 8)):          # boots peeking out front-bottom
        d.ellipse([bx - 2, by - 2, bx + 2, by + 1], fill=C['L']); d.point((bx + 1, by - 1), fill=C['C'])
    d.rectangle([cx + 7, cy - 2, cx + 9, cy], fill=C['O']); d.point((cx + 9, cy - 2), fill=C['G'])   # gold glove at the knees
    outline(im)
    d = ImageDraw.Draw(im)                                       # rapier held flat along the back, tip trailing
    blade = blank(); ImageDraw.Draw(blade).line([(cx + 8, cy - 1), (cx - 14, cy + 12)], fill=C['W'])
    bp = blade.load(); pp = im.load()
    for y in range(H - 1):                                       # steel edge directly under each white pixel: a solid 2px blade
        for x in range(W):
            if bp[x, y][3]: pp[x, y] = C['W'] + (255,); pp[x, y + 1] = C['S'] + (255,)
    d.point((cx - 15, cy + 12), fill=C['A']); d.point((cx - 14, cy + 13), fill=C['A']); d.point((cx - 10, cy + 10), fill=C['r'])
    return im


def rotate_cw(im, quarter, cx=32, cy=30):
    """Exact quarter turns about the ball centre (forward roll = clockwise when facing right)."""
    box = (cx - 24, cy - 24, cx + 24, cy + 24); tile = im.crop(box)
    for _ in range(quarter): tile = tile.transpose(Image.Transpose.ROTATE_270)
    out = blank(); out.alpha_composite(tile, (box[0], box[1])); return out


def bat_cape(spread):
    """Cape opened behind him like a bat wing: ribs from the shoulders, scalloped hem with gold edge. spread 0..1"""
    sh = (28, 24)
    tips = [(sh[0] - 6 - 18 * spread, sh[1] - 6 * spread), (sh[0] - 8 - 16 * spread, sh[1] + 8 + 2 * spread),
            (sh[0] - 6 - 8 * spread, sh[1] + 17), (sh[0] + 1, sh[1] + 19)]
    hem = []
    for (x0, y0), (x1, y1) in zip(tips, tips[1:]):               # scallops bow in toward the shoulder between ribs
        for t in [i / 6 for i in range(7)]:
            mx, my = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            bow = math.sin(math.pi * t) * 4.6
            vx, vy = sh[0] - mx, sh[1] - my; n = math.hypot(vx, vy) or 1
            hem.append((mx + vx / n * bow, my + vy / n * bow))
    im = blank(); d = ImageDraw.Draw(im)
    d.polygon([sh] + hem + [(sh[0] + 6, sh[1] + 14)], fill=C['M'])
    for t in tips[:-1]: d.line([sh, t], fill=C['L'])
    px = im.load()
    for y in range(H):                                          # gold just inside the hem
        for x in range(W):
            if px[x, y][3] and any(not (0 <= x + a < W and 0 <= y + b < H) or px[x + a, y + b][3] == 0 for a, b in ((-1, 0), (0, 1), (-1, 1))):
                if y > sh[1] - 4 and x < sh[0] + 2: px[x, y] = C['O'] + (255,)
    return outline(im)


def legs(dy, near, far):
    hip = 35 + dy
    return to_img(leg_pixels(solve((29, hip), far), False, False), leg_pixels(solve((34, hip), near), True, False))


def body(dy, cape_img, near, far, tail=0):
    i = lambda n, d=0: shifted(f'{IDLE}/{n}.png', 0, dy + d)
    return {'cape': cape_img, 'legs': legs(dy, near, far), 'torso': i('torso'), 'ponytail': i('ponytail', tail),
            'head': i('head'), 'sword': i('sword'), 'arm': i('arm')}


def jumpframe(n):
    return {l: Image.open(f'{JUMP}/jump{n}_{l}.png').convert('RGBA') for l in ORDER}


def ballframe(q):
    f = {l: blank() for l in ORDER}; f['torso'] = rotate_cw(ball(), q); return f


S = lambda t, k: ('swing', t, k)
FRAMES = [
    jumpframe(1),                                               # 1 stretch: kick off the air
    jumpframe(3),                                               # 2 tuck
    ballframe(0), ballframe(1), ballframe(2), ballframe(3),     # 3-6 cape-wrapped roll, one quarter turn each
    body(-3, bat_cape(1.0), S(25, 55), S(-5, 40), tail=-2),     # 7 unfurl: cape snaps open into bat wings
    body(-3, bat_cape(0.6), S(20, 40), S(-6, 40), tail=-2),     # 8 wings folding, into the fall
]
bg = (110, 112, 128, 255)
z = Image.new('RGBA', (8 * 56, 50), bg)
for n, fr in enumerate(FRAMES):
    comp = blank()
    for l in ORDER:
        fr[l].save(f'{OUT}/djump{n + 1}_{l}.png'); comp.alpha_composite(fr[l])
    z.alpha_composite(comp.crop((4, 4, 60, 54)), (n * 56, 0))
z.resize((z.width * 3, z.height * 3), Image.NEAREST).save(OUT + '/strip.png')
