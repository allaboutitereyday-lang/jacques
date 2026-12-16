"""Air dodge (7), forward roll (9), backward roll (8): Jacques bursts into a swarm of bats and re-forms, per docs/boards/dodge.png.
usage: build_dodge.py <scratch_dir> <out_dir>   (scratch_dir holds jumpall/, djump/, crouch/, waveland/ layer PNGs)"""
import sys, os, math
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from jparts import blank, ORDER, C, W, H
S, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)

# One bat, front view, wings by phase. Lift comes on the downstroke with the wings spread; on the upstroke the
# wings fold in and rise until the tips nearly meet (bat flight studies). Offsets are the left wing; the right mirrors.
def _rows(spec):
    """spec: {dy: [dx, ...]} for the left wing -> offset list"""
    return [(dx, dy) for dy, xs in spec.items() for dx in xs]


WINGS = {
    'up':     _rows({-5: [-4, -5], -4: [-3, -4, -5], -3: [-2, -3, -4, -5], -2: [-2, -3, -4], -1: [-2, -3], 0: [-2]}),
    'spread': _rows({-2: [-5, -6], -1: [-2, -3, -4, -5, -6, -7], 0: [-2, -3, -4, -5, -6, -7], 1: [-2, -3, -5, -7]}),
    'down':   _rows({0: [-2, -3], 1: [-2, -3, -4], 2: [-2, -3, -4, -5], 3: [-3, -5], 4: [-5]}),
}
RIB = {'up': [(-3, -3), (-4, -4)], 'spread': [(-3, -1), (-4, -1), (-5, -1), (-6, -1)], 'down': [(-3, 1), (-4, 2)]}   # lit wing arm
CYCLE = ['up', 'spread', 'down']
BODY = [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2), (-1, -2), (1, -2)]
EYES = [(-1, 0), (1, 0)]


def put_bat(px, cx, cy, phase):
    pts = {}
    for dx, dy in WINGS[phase]:
        pts[(cx + dx, cy + dy)] = 'l'; pts[(cx - dx, cy + dy)] = 'l'
    for dx, dy in RIB[phase]:
        pts[(cx + dx, cy + dy)] = 'c'; pts[(cx - dx, cy + dy)] = 'c'
    for dx, dy in BODY: pts[(cx + dx, cy + dy)] = 'm'
    for dx, dy in EYES: pts[(cx + dx, cy + dy)] = 'r'
    ring = set()
    for (x, y) in pts:
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + ox, y + oy) not in pts: ring.add((x + ox, y + oy))
    for (x, y) in ring:
        if 0 <= x < W and 0 <= y < H: px[x, y] = C['A'] + (255,)
    for (x, y), c in pts.items():
        if 0 <= x < W and 0 <= y < H: px[x, y] = C[c] + (255,)


# Swarm seeds: (dx, dy) from the swarm centre at full spread, and a starting wing phase.
SEEDS = [(-12, -10, 0), (4, -13, 1), (-3, -2, 2), (13, -3, 0), (-14, 6, 1), (4, 8, 2), (-7, 17, 0), (15, 15, 1)]


def swarm(center, spread, tick, seeds=SEEDS, drift=0):
    im = blank(); px = im.load()
    for n, (sx, sy, ph) in enumerate(seeds):
        bob = (-1, 0, 1, 0)[(tick + n) % 4]                            # each bat bobs on its own wingbeat
        put_bat(px, round(center[0] + sx * spread + drift), round(center[1] + sy * spread + bob), CYCLE[(ph + tick) % 3])
    return im


def layers(d, name):
    return {l: Image.open(f'{S}/{d}/{name}_{l}.png').convert('RGBA') for l in ORDER}


def flat(fr):
    im = blank()
    for l in ORDER: im.alpha_composite(fr[l])
    return im


def silhouette(fr):
    """The pose gone dark: outline kept, everything else coat-shadow, only the red (eyes, blood) still showing."""
    im = flat(fr); px = im.load()
    for y in range(H):
        for x in range(W):
            p = px[x, y]
            if p[3] and p[:3] not in (C['A'], C['r'], C['X']): px[x, y] = C['m'] + (255,)
    return im


def only_torso(im):
    f = {l: blank() for l in ORDER}; f['torso'] = im; return f


def peel(fr, center, tick, seeds):
    """Silhouette with the first bats breaking away from its edge."""
    im = silhouette(fr); im.alpha_composite(swarm(center, 1.0, tick, seeds)); return only_torso(im)


def converge(fr, center, tick, spread):
    im = silhouette(fr); im.alpha_composite(swarm(center, spread, tick, SEEDS[:5])); return only_torso(im)


AIR_C, GROUND_C = (32, 29), (33, 32)
djump7, jump5 = layers('djump', 'djump7'), layers('jumpall', 'jump5')
crouch1, guard = layers('crouch', 'crouch1'), layers('waveland', 'waveland4')
EDGE = [(-14, -6, 0), (14, -4, 1), (-12, 8, 2), (10, 10, 0)]

AIRDODGE = [
    djump7,                                                             # 1 cape snaps open into bat wings
    peel(djump7, AIR_C, 0, EDGE),                                      # 2 he goes dark, bats tear off the edges
    only_torso(swarm(AIR_C, 0.7, 1)),                                  # 3 swarm, tight
    only_torso(swarm(AIR_C, 1.0, 2)),                                  # 4 swarm, spread
    only_torso(swarm(AIR_C, 0.95, 3)),                                 # 5 swarm, spread
    converge(jump5, AIR_C, 4, 0.8),                                    # 6 bats fly back into his shape
    jump5,                                                              # 7 re-formed
]


def roll(direction, n_swarm):
    out = [crouch1, peel(crouch1, GROUND_C, 0, EDGE)]
    for k in range(n_swarm):
        out.append(only_torso(swarm(GROUND_C, (0.75, 1.0, 1.0, 0.9)[k], k + 1, drift=direction * 2 * (k + 1))))
    out += [converge(crouch1, GROUND_C, n_swarm + 1, 0.8), crouch1, guard]
    return out


ROLL_F = roll(+1, 4)        # 9 frames: crouch, peel, 4 swarm drifting forward, converge, crouch, guard
ROLL_B = roll(-1, 3)        # 8 frames: crouch, peel, 3 swarm drifting back, converge, crouch, guard
bg = (110, 112, 128, 255)
for name, frames in (('airdodge', AIRDODGE), ('roll_forward', ROLL_F), ('roll_backward', ROLL_B)):
    z = Image.new('RGBA', (len(frames) * 76, 52), bg)
    for n, fr in enumerate(frames):
        for l in ORDER: fr[l].save(f'{OUT}/{name}{n + 1}_{l}.png')
        z.alpha_composite(flat(fr).crop((0, 4, 76, 56)), (n * 76, 0))
    z.resize((z.width * 2, z.height * 2), Image.NEAREST).save(f'{OUT}/{name}_strip.png')
# bat sheet for the board
sheet = blank().crop((0, 0, 60, 16)); px = sheet.load()
for i, ph in enumerate(CYCLE): put_bat(px, 10 + i * 20, 8, ph)
sheet.save(f'{OUT}/bats.png')
