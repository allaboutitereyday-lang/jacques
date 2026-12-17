"""Sword VFX for the normals (second pass), in tiltkit's builder coordinates (ground row 51; put() adds OX/OY):
shaded swing smears that follow the point, blood thrown off along the swing, pierce flashes for thrusts, afterimage
blades for the flurry, blood flicked or dripping off the point, dust kicked up at the feet, impact stars.
Every effect is fx(s, hand, deg) for pose(fx=...), and both() chains them. Import only."""
import math, random
from tiltkit import put, glint, crescent
from bloodfx import Mask, disc, stroke, band, drop, drip, spray, shade

ARM, BLADE = 15, 26          # shoulder to hand (arm_ext), hand to point


def both(*fs):
    def f(s, h, d):
        for g in fs:
            if g: g(s, h, d)
    return f


def tip(h, d, L=BLADE):
    a = math.radians(d); return h[0] + math.cos(a) * L, h[1] + math.sin(a) * L


def along(h, d, t):
    return tip(h, d, BLADE * t)


def shoulder(h, d):
    """Where a straight-armed swing turns: back up the arm from the hand."""
    a = math.radians(d); return h[0] - math.cos(a) * ARM, h[1] - math.sin(a) * ARM


def pivot(h, d, arm):
    """The swing's centre, radius and the point's angle now. arm: the straight arm's angle when it differs from the
    blade's (None: along the blade)."""
    c = shoulder(h, d if arm is None else arm); tx, ty = tip(h, d)
    return c, math.hypot(tx - c[0], ty - c[1]), math.degrees(math.atan2(ty - c[1], tx - c[0]))


def near(d, a0, way=0):
    """d moved by whole turns to lie within half a turn of a0, so a swing past 180 degrees sweeps the short way.
    way +1 / -1: the swing went clockwise / anticlockwise from a0, however far (the uair's arc over the head)."""
    if way > 0:
        while d <= a0: d += 360
        while d - a0 > 360: d -= 360
        return d
    if way < 0:
        while d >= a0: d -= 360
        while a0 - d > 360: d += 360
        return d
    while d - a0 > 180: d -= 360
    while d - a0 < -180: d += 360
    return d


def star(s, x, y, L=9, l=5):
    """Impact flash: four long rays and four short, white at the core, steel at the ends."""
    for ang in range(0, 360, 45):
        n = L if ang % 90 == 0 else l; q = math.radians(ang)
        for r in range(1, n):
            px, py, c = round(x + math.cos(q) * r), round(y + math.sin(q) * r), 'W' if r < n - 2 else 'S'
            put(s, px, py, c)
            if ang % 90: put(s, px + 1, py, c)
    glint(s, round(x), round(y), True)


def smear(a0, w=5, fade=False, arm=None, way=0):
    """The swing smear: the path the point took from a0 round to the blade now, white at the outer rim (where the point
    was), steel within; a thin echo line inside it for speed. fade: the tail end of a swing, thinner and broken."""
    def f(s, h, d):
        c, R, d = pivot(h, d, arm); R = round(R); d = near(d, a0, way)
        cols = ('W', 'W', 'S', 'S', 'S', 'S', 'S')[:max(2, w)]
        if fade:
            n = int(abs(d - a0) * R / 20) + 2
            for i in range(n + 1):
                if i % 3 == 2: continue
                a = math.radians(a0 + (d - a0) * i / n)
                for k in range(min(2, w)): put(s, round(c[0] + math.cos(a) * (R - k)), round(c[1] + math.sin(a) * (R - k)), 'S' if k else 'W')
            return
        crescent(s, c, R, a0, d, w, cols)
        n = int(abs(d - a0) * R / 20) + 2; re = R - w - 2
        for i in range(n // 3, n - 1):
            if i % 4 == 3: continue
            a = math.radians(a0 + (d - a0) * i / n); put(s, round(c[0] + math.cos(a) * re), round(c[1] + math.sin(a) * re), 'S')
    return f


def blood_arc(a0, w=2.2, flung=3, seed=0, lag=6, arm=None, way=0):
    """Blood thrown off the point along the swing: a tapered band just inside the smear, thickest near the blade,
    and drops flung outward."""
    def f(s, h, d):
        c, R, d = pivot(h, d, arm); R -= 4; d = near(d, a0, way); a1 = d - lag if d > a0 else d + lag
        m = Mask(); band(m, c, R, R, min(a0, a1), max(a0, a1), w, taper='tail' if d > a0 else 'both'); rnd = random.Random(seed)
        for k in range(flung):
            a = math.radians(a0 + (a1 - a0) * (0.3 + 0.25 * k)); rr = R + 6 + rnd.randint(0, 4)
            drop(m, c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr, 1.1, math.cos(a), math.sin(a))
        shade(s, m)
    return f


def pierce(L=14, wide=True, star_at=True, lines=((-4, 9), (4, 6))):
    """A thrust's flash: a white streak shooting on past the point (two pixels wide at the root, tapering), parallel
    speed lines along the blade, and a star on the point."""
    def f(s, h, d):
        a = math.radians(d); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; tx, ty = tip(h, d)
        for t in range(1, L):
            put(s, round(tx + ux * t), round(ty + uy * t), 'W' if t < L * 0.6 else 'S')
            if wide and t < L * 0.45: put(s, round(tx + ux * t + nx), round(ty + uy * t + ny), 'S')
        for o, ln in lines:
            for t in range(ln):
                dd = -4 - t
                put(s, round(tx + ux * dd + nx * o), round(ty + uy * dd + ny * o), 'W' if t < 3 else 'S')
        if star_at: star(s, tx + ux * 2, ty + uy * 2, 7, 4)
    return f


def fading(L=10, lines=((-4, 12), (4, 9))):
    """The streak left behind a thrust as it is held: steel lines broken into two-pixel dashes, no head."""
    def f(s, h, d):
        a = math.radians(d); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; tx, ty = tip(h, d)
        for t in range(2, L):
            if (t // 2) % 2 == 0: put(s, round(tx + ux * t), round(ty + uy * t), 'S')
        for o, ln in lines:
            for t in range(ln):
                if (t // 2) % 2 == 0: dd = -6 - t; put(s, round(tx + ux * dd + nx * o), round(ty + uy * dd + ny * o), 'S')
    return f


def ghosts(rows):
    """Afterimage points of the flurry: for each (perpendicular offset, lead), a dart parallel to the blade, a white
    head on a steel shaft, so the stabs read as many at once."""
    def f(s, h, d):
        a = math.radians(d); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; tx, ty = tip(h, d)
        for o, lead in rows:
            for t in range(11):
                dd = lead - t; put(s, round(tx + ux * dd + nx * o), round(ty + uy * dd + ny * o), 'W' if t < 3 else 'S')
    return f


def flick(n=4, spread=40, length=7, seed=1, at=1.0, a_off=0, r=1.1):
    """Blood flicked off the point (or at a fraction `at` along the blade), sprayed in the blade's direction."""
    def f(s, h, d):
        m = Mask(); x, y = along(h, d, at); spray(m, x, y, d + a_off, spread, n, length, seed, r); shade(s, m)
    return f


def shed(seed=4, fwd=1.0):
    """Follow-through: what is left on the blade flies off and falls."""
    def f(s, h, d):
        m = Mask(); rnd = random.Random(seed); a = math.radians(d)
        for t in (0.5, 0.75, 1.0):
            b = along(h, d, t); drop(m, b[0] + math.cos(a) * (4 + rnd.randint(0, 3)) * fwd, b[1] + 3 + rnd.randint(0, 2), 1.0, 0.8 * fwd, 0.7)
        shade(s, m)
    return f


def tipdrip(n=4, at=1.0):
    def f(s, h, d):
        m = Mask(); x, y = along(h, d, at); drip(m, x, y + 1, n, 1.0); shade(s, m)
    return f


def dust(x, k=0, back=False, y=51):
    """Dust kicked up at a foot (builder x, ground row y): k 0 = the puff, 1 = spreading, 2 = thinning. back: it
    sprays behind him (a push-off) instead of ahead."""
    sgn = -1 if back else 1
    def f(s, h, d):
        rnd = random.Random(int(x) * 7 + k)
        for i in range(4 + 2 * k):
            px = x + sgn * (rnd.uniform(0, 3 + 4 * k)); py = y - rnd.uniform(0, 2 + k) - (1 if i % 3 == 0 else 0)
            r = (2.2 - 0.5 * k) if i < 3 else 1.1
            if k == 2 and i >= 3: continue
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if dx * dx + dy * dy <= r * r:
                        put(s, round(px + dx), round(py + dy), 'W' if dy < 0 and k < 2 and i < 3 else 'S')
    return f


def skim(x0, x1, y=50):
    """A ground-skimming streak under a low thrust: white head, steel tail, flecks lifted behind."""
    def f(s, h, d):
        for x in range(x0, x1 + 1):
            put(s, x, y, 'W' if x > x1 - 8 else 'S')
            if x > x0 + (x1 - x0) // 3 and x % 3: put(s, x, y - 1, 'W' if x > x1 - 4 else 'S')
        for k in range(3): put(s, x0 + 3 + 5 * k, y - 3 - k % 2, 'S')
    return f


def whirl(c, rx, ry, front=True):
    """The nair's spin ring, solid so it reads at 1x: the half the blade is sweeping through now two pixels thick,
    white on the rim over dark steel (not the blade's pale steel, so build_bloodblade never takes it for the blade), the
    other half a single steel line. front: the blade is on the near (lower) half."""
    def f(s, h, d):
        done = set()
        for i in range(1440):
            a = math.radians(i / 4); sn = math.sin(a)
            x, y = round(c[0] + math.cos(a) * rx), round(c[1] + sn * ry)
            hot = (sn > 0) == front
            if (x, y) in done: continue
            done.add((x, y)); put(s, x, y, 'W' if hot else 'S')
            if hot: put(s, x, y + (1 if sn > 0 else -1), 'T')
    return f


def flat_sweep(seed, cx=30, ry=5, hot=110, faded=False):
    """A flat swing round him (chest or knee height), seen side-on: the far half of an ellipse from behind round to the
    point, steel and thin where it began, white and two pixels thick near the blade, blood thrown off the near edge.
    faded: the follow-through, only a thin steel trace of the front half."""
    import random
    from bloodfx import Mask, drop, shade
    def f(s, h, d):
        tx, ty = tip(h, d); rx = tx - cx; cy = ty - 1
        for i in range(90 if faded else 0, 181):
            a = math.radians(180 + i); x, y = round(cx + math.cos(a) * rx), round(cy + math.sin(a) * ry)
            if faded:
                if i % 6 < 4: put(s, x, y, 'S')
                continue
            hh = i > hot
            put(s, x, y, 'W' if hh else 'S')
            if hh: put(s, x, y + 1, 'S')
        if faded: return
        m = Mask(); rnd = random.Random(seed)
        for k in range(4):
            a = math.radians(300 + 14 * k); drop(m, cx + math.cos(a) * rx + rnd.randint(-2, 2), cy + 3 + rnd.randint(0, 2), 1.1, 0.8, 0.4)
        shade(s, m)
    return f
