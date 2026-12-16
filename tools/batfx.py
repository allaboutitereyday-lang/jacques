"""Jacques's bats, shared by moves on the attack canvases (tiltkit coordinates: put() adds the canvas offsets).
Same bat as the dodges (tools/build_dodge.py): front view, three wing phases, coat-coloured wings with a lit wing arm,
red eyes, dark outline."""
from tiltkit import put

def _rows(spec):
    return [(dx, dy) for dy, xs in spec.items() for dx in xs]


WINGS = {
    'up':     _rows({-5: [-4, -5], -4: [-3, -4, -5], -3: [-2, -3, -4, -5], -2: [-2, -3, -4], -1: [-2, -3], 0: [-2]}),
    'spread': _rows({-2: [-5, -6], -1: [-2, -3, -4, -5, -6, -7], 0: [-2, -3, -4, -5, -6, -7], 1: [-2, -3, -5, -7]}),
    'down':   _rows({0: [-2, -3], 1: [-2, -3, -4], 2: [-2, -3, -4, -5], 3: [-3, -5], 4: [-5]}),
}
RIB = {'up': [(-3, -3), (-4, -4)], 'spread': [(-3, -1), (-4, -1), (-5, -1), (-6, -1)], 'down': [(-3, 1), (-4, 2)]}
CYCLE = ['up', 'spread', 'down']
BODY = [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2), (-1, -2), (1, -2)]
EYES = [(-1, 0), (1, 0)]
SEEDS = [(-12, -10, 0), (4, -13, 1), (-3, -2, 2), (13, -3, 0), (-14, 6, 1), (4, 8, 2), (-7, 17, 0), (15, 15, 1)]


def bat(im, cx, cy, phase):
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
    for (x, y) in ring: put(im, x, y, 'A')
    for (x, y), c in pts.items(): put(im, x, y, c)


def swarm(im, center, spread, tick, seeds=SEEDS, stretch=(1.0, 1.0)):
    """A cloud of bats around center; spread scales it, stretch (sx, sy) pulls it out along an axis (a streaking swarm)."""
    for n, (sx, sy, ph) in enumerate(seeds):
        bob = (-1, 0, 1, 0)[(tick + n) % 4]
        bat(im, round(center[0] + sx * spread * stretch[0]), round(center[1] + sy * spread * stretch[1] + bob), CYCLE[(ph + tick) % 3])
