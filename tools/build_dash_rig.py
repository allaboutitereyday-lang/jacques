"""Dash legs as a fixed-length rig: thigh and shin keep the same length every frame and only rotate,
so the knee is always a real joint. The planted foot is solved with 2-bone IK so it stays on the ground;
the swing leg follows Kiryu's run phases. Both legs go on the leg-far layer (under the coat hem).
usage: build_dash_rig.py <key_layer_dir> <out_dir>"""
import sys, os, math
from PIL import Image
W, H = 80, 56
P = {'A': (25, 20, 24), 'C': (84, 84, 102), 'L': (50, 50, 64), 'M': (34, 32, 44)}
T = S = 7.5          # thigh, shin length
RT, RS, RB = 2.4, 2.0, 1.6   # thigh, shin, boot half-widths
ANKLE_Y = 49.0       # ankle height when planted (boot + sole below)

# run phase per leg: ('plant', foot x offset from hip) or ('swing', thigh deg fwd of vertical, knee flex deg, foot deg)
PHASES = [('plant', 5, 49.0), ('plant', 0, 49.0), ('plant', -8, 47.5), ('swing', -38, 35),
          ('swing', -25, 100), ('swing', 15, 125), ('swing', 60, 70), ('swing', 45, 30)]
HIP_Y = [36, 36, 35, 35, 36, 36, 35, 35]   # follows the coat hem (contact body 1px lower)
NEAR_HIP_X, FAR_HIP_X = 35, 31


def vec(deg, length):  # deg measured from straight down, positive = forward (+x)
    r = math.radians(deg); return math.sin(r) * length, math.cos(r) * length


def solve(hip, phase):
    hx, hy = hip
    if phase[0] == 'plant':
        ax, ay = hx + phase[1], phase[2]
        dx, dy = ax - hx, ay - hy; d = min(math.hypot(dx, dy), T + S - 0.01)
        base = math.degrees(math.atan2(dx, dy))
        bend = math.degrees(math.acos((T * T + d * d - S * S) / (2 * T * d)))
        ta = base + bend                         # knee forward
        kx, ky = hx + vec(ta, T)[0], hy + vec(ta, T)[1]
        sa = math.degrees(math.atan2(ax - kx, ay - ky))
        foot = 90 if ay >= 49 else 120           # flat, or toes down on the push-off
    else:
        _, ta, flex = phase
        kx, ky = hx + vec(ta, T)[0], hy + vec(ta, T)[1]
        sa = ta - flex
        ax, ay = kx + vec(sa, S)[0], ky + vec(sa, S)[1]
        foot = sa + 65                           # toes pointed, close to the shin line
    tx, ty = vec(foot, 4)
    return (hx, hy), (kx, ky), (ax, ay), (ax + tx, ay + ty)


def capsule(mask, a, b, r):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 3) + 1
    for i in range(n + 1):
        t = i / n; cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for y in range(int(cy - r) - 1, int(cy + r) + 2):
                if (x + 0.5 - cx - 0.5) ** 2 + (y + 0.5 - cy - 0.5) ** 2 <= r * r:
                    mask.add((x, y))


def leg_pixels(joints, near, planted):
    h, k, a, toe = joints
    m = set(); capsule(m, h, k, RT); capsule(m, k, a, RS); capsule(m, a, toe, RB)
    if planted:   # flatten the sole on the ground row
        m = {(x, y) for (x, y) in m if y <= 50}
        m |= {(x, 50) for (x, y) in m if y == 49}
    hi, base, sh = ('C', 'L', 'M') if near else ('L', 'M', 'M')
    out = {}
    for (x, y) in m:
        if (x + 1, y) not in m or (x + 1, y - 1) not in m and (x, y - 1) not in m: out[(x, y)] = hi
        elif (x - 1, y) not in m or (x, y + 1) not in m: out[(x, y)] = sh
        else: out[(x, y)] = base
    for (x, y) in m:
        for a2 in (-1, 0, 1):
            for b2 in (-1, 0, 1):
                q = (x + a2, y + b2)
                if q not in m and abs(a2) + abs(b2) == 1: out[q] = 'A'
    return out


def to_img(*layers):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for g in layers:
        for (x, y), c in g.items():
            if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), P[c] + (255,))
    return im


def main():
    LDIR, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
    bg = (110, 112, 128, 255)
    strip = Image.new('RGBA', (8 * 36, 22), bg); full = Image.new('RGBA', (8 * 56, 44), bg)
    for f in range(8):
        pa, pb = PHASES[f], PHASES[(f + 4) % 8]
        near = leg_pixels(solve((NEAR_HIP_X, HIP_Y[f]), pa), True, pa[0] == 'plant')
        far = leg_pixels(solve((FAR_HIP_X, HIP_Y[f]), pb), False, pb[0] == 'plant')
        legs = to_img(far, near); legs.save(f'{OUT}/f{f + 1}_legs.png')
        key = 'contact' if f in (0, 1, 4, 5) else 'flight'
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.alpha_composite(legs); c.alpha_composite(Image.open(f'{LDIR}/{key}_torso.png'))
        strip.alpha_composite(c.crop((14, 31, 50, 53)), (f * 36, 0))
        cdy = {0: -1, 2: 1, 4: -1, 6: 1}.get(f, 0); comp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for l in ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']:
            im = legs if l == 'legs' else Image.open(f'{LDIR}/{key}_{l}.png').convert('RGBA')
            if l in ('cape', 'ponytail') and cdy:
                s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s.alpha_composite(im, (0, max(cdy, 0)), (0, max(-cdy, 0))); im = s
            comp.alpha_composite(im)
        full.alpha_composite(comp.crop((4, 10, 60, 54)), (f * 56, 0))
    strip.resize((strip.width * 6, strip.height * 6), Image.NEAREST).save(OUT + '/legs_only.png')
    full.resize((full.width * 4, full.height * 4), Image.NEAREST).save(OUT + '/preview.png')


if __name__ == '__main__':
    main()
