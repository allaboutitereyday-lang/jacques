"""Shaded blood FX for Jacques. Shapes are added to a Mask (a set of pixels in builder coordinates), then shade()
lights the whole mass at once from the top left: dark #6e0a1e (X) on the shadow edges, blood red #c8102e (r) for the
body, bright #ff5662 (R) on the lit rim, and a white glint (W) on the bigger blobs so it reads wet.
Drawing the whole effect as one mask keeps overlapping strokes from outlining each other."""
import math, random
from tiltkit import put


class Mask(set):
    pass


def disc(m, cx, cy, r):
    if r < 0.6:
        m.add((round(cx), round(cy))); return
    R = math.ceil(r) + 1
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            x, y = round(cx) + dx, round(cy) + dy
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.5: m.add((x, y))


def stroke(m, p0, p1, r0, r1):
    """Tapered stroke from p0 (radius r0) to p1 (radius r1)."""
    n = max(2, int(math.dist(p0, p1) * 2))
    for i in range(n + 1):
        t = i / n
        disc(m, p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, r0 + (r1 - r0) * t)


def curve(m, pts, r0, r1):
    """Tapered stroke along a polyline."""
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); acc = 0
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        stroke(m, a, b, r0 + (r1 - r0) * acc / L, r0 + (r1 - r0) * (acc + d) / L); acc += d


def band(m, c, rx, ry, a0, a1, w, taper='both', inward=True):
    """A crescent of blood along an ellipse from angle a0 to a1 (degrees, 0 = forward, 90 = down). Width w at its
    thickest; taper 'both' thins both ends (a moon), 'tail' thins only the start (a slash with a heavy head)."""
    n = max(8, int(abs(a1 - a0) * max(rx, ry) / 25))
    for i in range(n + 1):
        t = i / n; a = math.radians(a0 + (a1 - a0) * t)
        k = 1.0 if taper == 'none' else math.sin(math.pi * t) ** 0.6 if taper == 'both' else t ** 0.7
        th = max(0.5, w * k)
        for j in range(int(th * 2) + 1):
            off = j / 2 * (-1 if inward else 1)
            disc(m, c[0] + math.cos(a) * (rx + off), c[1] + math.sin(a) * (ry + off * ry / max(rx, 1)), 0.6)


def drop(m, x, y, r, vx=0.0, vy=1.0):
    """A droplet moving along (vx, vy): a round head with a short tail behind. Small drops are drawn as compact
    teardrops by hand, since a tiny disc plus a tiny stroke turns into a squiggle at 1x."""
    L = math.hypot(vx, vy) or 1; ux, uy = vx / L, vy / L
    if r <= 1.5:
        x, y = round(x), round(y)
        head = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)] if r >= 1.0 else [(x, y)]
        for p in head: m.add(p)
        if r >= 1.0:                                      # tail off the 2x2 head along the main direction of travel,
            if abs(ux) >= abs(uy):                         # sharing an edge with it so it never reads as a loose pixel
                bx, by = (x - 1 if ux > 0 else x + 2), (y if uy <= 0 else y + 1) if abs(uy) < 0.38 else (y + 1 if uy < 0 else y)
            else:
                bx, by = (x if ux <= 0 else x + 1) if abs(ux) < 0.38 else (x + 1 if ux < 0 else x), (y - 1 if uy > 0 else y + 2)
        else:
            bx, by = (x - (1 if ux > 0 else -1), y) if abs(ux) >= abs(uy) else (x, y - (1 if uy > 0 else -1))
        m.add((round(bx), round(by)))
        return
    disc(m, x, y, r)
    stroke(m, (x, y), (x - ux * (r * 2.5 + 1), y - uy * (r * 2.5 + 1)), r * 0.7, 0)


def profile(m, x0, x1, base, hfn):
    """Fill columns from the floor row up to hfn(t), t running 0..1 from x0 to x1: a solid wave or mound."""
    step = 1 if x1 >= x0 else -1
    for x in range(round(x0), round(x1) + step, step):
        t = (x - x0) / (x1 - x0); h = hfn(t)
        for k in range(max(1, round(h))): m.add((x, base - k))


def drip(m, x, y, length, r=1.0):
    """A strand hanging from (x, y) with a bead forming at its end."""
    stroke(m, (x, y), (x, y + length), r * 0.8, 0.5); disc(m, x, y + length + r * 0.6, r)


def spray(m, x, y, a_mid, spread, n, length, seed, r=1.2):
    """A fan of thin streaks and droplets thrown out from (x, y) around angle a_mid."""
    rnd = random.Random(seed)
    for i in range(n):
        a = math.radians(a_mid + rnd.uniform(-spread, spread)); L = length * rnd.uniform(0.45, 1.0)
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        if i % 4 == 1: stroke(m, (x + math.cos(a) * L * 0.4, y + math.sin(a) * L * 0.4), (ex, ey), r, 0.6)
        else: drop(m, ex, ey, rnd.choice((0.9, 1.1, 1.4)) * r, math.cos(a), math.sin(a))


def pool(m, x0, x1, y, th=2):
    """A puddle along the floor from x0 to x1: flat, thickest in the middle, rounded ends."""
    x0, x1 = round(x0), round(x1)
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1, x1 - x0); h = max(1, round(th * max(0.0, math.sin(math.pi * t)) ** 0.5))
        for k in range(h): m.add((x, y - k))


def shade(im, m, gloss=True, floor=None):
    """Paint the mask by distance to its edge: a dark X outline, a bright R streak one pixel in on the lit (top/left)
    side, r for the body; strands only one or two pixels thick are plain r so they don't turn to outline. One white
    glint per blob (more along long ones), near its lit side, so the blood reads wet."""
    dist = {}
    frontier = [p for p in m if any(n not in m for n in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)))]
    for p in frontier: dist[p] = 1
    k = 1
    while frontier:
        nxt = []
        for p in frontier:
            for n in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)):
                if n in m and n not in dist: dist[n] = k + 1; nxt.append(n)
        frontier = nxt; k += 1
    col = {}
    for (x, y), d in dist.items():
        nb = [dist.get((x + dx, y + dy), 0) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        if d == 1:
            col[(x, y)] = 'X' if max(nb) >= 2 else 'r'
        elif d == 2:
            lit = dist.get((x, y - 1), 0) == 1 or dist.get((x - 1, y), 0) == 1
            col[(x, y)] = 'R' if lit else 'r'
        else:
            col[(x, y)] = 'r'
    if gloss:
        seen = set()
        for p0 in sorted(m):
            if p0 in seen: continue
            comp, stack = [], [p0]; seen.add(p0)
            while stack:
                q = stack.pop(); comp.append(q)
                for n in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                    if n in m and n not in seen: seen.add(n); stack.append(n)
            cand = sorted((q for q in comp if col[q] == 'R'), key=lambda q: q[0] + q[1] * 1.4)
            if len(comp) < 14 or not cand: continue
            picks = [cand[0]]
            for q in cand:
                if len(picks) > len(comp) // 70: break
                if all(math.dist(q, g) > 14 for g in picks): picks.append(q)
            for g in picks: col[g] = 'W'
    for (x, y), c in col.items():
        if floor is None or y <= floor: put(im, x, y, c)
