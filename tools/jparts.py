"""Shared Jacques part helpers: layer shifting, leg rig, procedural rapier, ponytail grids. Import only (no side effects)."""
import sys, os, math
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build_dash_rig import solve, leg_pixels, to_img
W, H = 80, 56
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']
C = {'A': (25, 20, 24), 'W': (255, 255, 255), 'S': (200, 206, 220), 'T': (118, 124, 146), 'r': (200, 16, 46), 'R': (255, 86, 98),
     'H': (255, 244, 190), 'I': (232, 196, 112), 'J': (170, 128, 70), 'X': (110, 10, 30),
     'c': (84, 84, 102), 'l': (50, 50, 64), 'm': (34, 32, 44), 'G': (255, 222, 98), 'O': (220, 164, 40)}
TAIL_BACK = ["...........AAAA...", "......AAAAAHHIIAA.", "..AAAJJIIIIHHIIIrA", "AAJJJIIIIIIIIIJJrr",
             ".AAJJJJIIIIIJJJJXX", "...AAAJJJJJJJJAAA.", "......AAAAAAAA...."]


def blank():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def shifted(path, dx, dy):
    im = Image.open(path).convert('RGBA'); out = blank()
    out.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0))); return out


def grid(x0, y0, rows):
    im = blank()
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in C and 0 <= x0 + i < W and 0 <= y0 + j < H: im.putpixel((x0 + i, y0 + j), C[ch] + (255,))
    return im


def legs(hips, near, far):
    (nx, ny), (fx, fy) = hips
    return to_img(leg_pixels(solve((fx, fy), far), False, far[0] == 'plant'), leg_pixels(solve((nx, ny), near), True, near[0] == 'plant'))


def sword(hand, deg, length=26):
    """Rapier from the glove: lit white edge on top, steel under, outline under that; blood near the tip; cup guard."""
    im = blank(); px = im.load()
    a = math.radians(deg); ux, uy = math.cos(a), math.sin(a)
    put = lambda x, y, c: (0 <= x < W and 0 <= y < H) and px.__setitem__((x, y), C[c] + (255,))
    blade = []
    for t in range(2, length + 1):
        p = (round(hand[0] + ux * t), round(hand[1] + uy * t))
        if p not in blade: blade.append(p)
    ox, oy = (1, 0) if abs(uy) > abs(ux) else (0, 1)                   # steel and outline sit beside a steep blade, under a flat one
    bset = set(blade)
    for n, (x, y) in enumerate(blade):
        put(x, y, 'r' if len(blade) - 8 <= n <= len(blade) - 6 else 'W')
    for x, y in blade:
        if (x + ox, y + oy) not in bset: put(x + ox, y + oy, 'S')
    for x, y in blade:
        q = (x + 2 * ox, y + 2 * oy)
        if q not in bset and 0 <= q[0] < W and 0 <= q[1] < H and px[q][3] == 0: put(*q, 'A')
    tx, ty = blade[-1]
    if ox: put(tx, ty - 1, 'A'); put(tx + 1, ty - 1, 'A')
    else: put(tx + 1, ty, 'A'); put(tx + 1, ty + 1, 'A')
    gx, gy = round(hand[0] + ux), round(hand[1] + uy)
    for s in (-3, -2, -1, 0, 1, 2, 3):
        x, y = round(gx - uy * s), round(gy + ux * s)
        for ox, oy in ((1, 0), (0, -1), (0, 1)):
            if 0 <= x + ox < W and 0 <= y + oy < H and px[x + ox, y + oy][3] == 0: put(x + ox, y + oy, 'A')
    for s in (-2, -1, 0, 1, 2):
        put(round(gx - uy * s), round(gy + ux * s), 'S' if s < 0 else 'T')
    for s in (-3, 3): put(round(gx - uy * s), round(gy + ux * s), 'A')
    return im


def save_frames(frames, out, prefix, crop=(4, 4, 76, 54), scale=4):
    bg = (110, 112, 128, 255); cw, ch = crop[2] - crop[0], crop[3] - crop[1]
    z = Image.new('RGBA', (len(frames) * cw, ch), bg)
    for n, fr in enumerate(frames):
        comp = blank()
        for l in ORDER:
            fr[l].save(f'{out}/{prefix}{n + 1}_{l}.png'); comp.alpha_composite(fr[l])
        comp.save(f'{out}/{prefix}{n + 1}.png'); z.alpha_composite(comp.crop(crop), (n * cw, 0))
    z.resize((z.width * scale, z.height * scale), Image.NEAREST).save(f'{out}/strip.png')


def glint(im, x, y, big=True):
    """A four-point sparkle where steel meets steel: white star, steel tips, dark rim so it reads on any background."""
    px = im.load()
    arm = 3 if big else 2
    star = {(0, 0): 'W', (1, 1): 'W', (-1, -1): 'W', (1, -1): 'W', (-1, 1): 'W'} if big else {(0, 0): 'W'}
    for k in range(1, arm + 1):
        for d in ((k, 0), (-k, 0), (0, k), (0, -k)): star[d] = 'W' if k < arm else 'S'
    for (dx, dy) in list(star):
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx + ex, y + dy + ey)
            if (dx + ex, dy + ey) not in star and 0 <= q[0] < W and 0 <= q[1] < H and px[q][3] == 0: px[q] = C['A'] + (255,)
    for (dx, dy), c in star.items():
        if 0 <= x + dx < W and 0 <= y + dy < H: px[x + dx, y + dy] = C[c] + (255,)
    return im
