"""Dash attack and strong options: three takes each, three key poses (wind-up or charge, strike, follow-through), for
Isaiah to pick from before any in-betweens. The strongs are all blood-themed (Isaiah, 2026-12-16), drawn with the
shaded blood kit in bloodfx.py. Canvas 160x120, origin (56,99): room behind for the back half of dstrong and above for
ustrong. usage: build_ground_options.py <idle1_dir> <out_dir>"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
import jparts, jfront
jparts.H = jfront.H = K.H = 120
jparts.W = jfront.W = K.W = 160
K.OX, K.OY = 24, 48                 # origin (56,99): headroom for ustrong's plume and fountain
from tiltkit import pose, comp, speed, crescent, ring, blood, put, tip_of
import tiltkit
from bloodfx import Mask, disc, stroke, curve, band, drop, drip, spray, pool, profile, shade
GROUND = 51               # ground row in builder coordinates (put() adds the canvas offsets)


def st(n, f, ny=49.0, fy=49.0):
    return (('plant', n, ny), ('plant', f, fy))


LEAP = (('swing', 55, 60), ('swing', -40, 25))     # flèche: front knee driving, back leg trailing
CROUCH = st(7, -7, 49.0, 49.0)
burst = lambda s, h, d: speed(s, h, d, ((-4, 8), (-1, 14), (2, 6), (4, 11)), 12)
big = lambda s, h, d: speed(s, h, d, ((-5, 10), (-2, 18), (0, 6), (2, 15), (5, 9)), 16)
lines = lambda s, h, d: speed(s, h, d, ((-3, 6), (3, 4)), 9)
fade = lambda s, h, d: speed(s, h, d, ((-3, 10), (3, 8)), 5, bright=0)
arc = lambda c, r, a0, a1, w: (lambda s, h, d: crescent(s, c, r, a0, a1, w))


def both(*fs):
    def f(s, h, d):
        for g in fs: g(s, h, d)
    return f


def tip(h, d, length=26):
    tx, ty, _, _ = tip_of(h, d, length); return tx, ty


def along(h, d, t, length=26):
    tx, ty = tip(h, d, length); return h[0] + (tx - h[0]) * t, h[1] + (ty - h[1]) * t


def stab(**kw):
    """A pose whose blade goes into the floor: the blade is cut off at the ground row so it reads as buried."""
    fr = pose(**kw); hy = fr['_hand'][1]; d = math.radians(kw['deg'])
    kw['sword_len'] = max(6, round((GROUND - hy) / math.sin(d)))
    return pose(**kw)


# ---- blood FX (each returns an fx(sword_img, hand, deg) or a cape_fx(cape_img)) ----

def charge(s, h, d, phase=0):
    """Charging: blood is drawn in onto the blade from the air round it, beads at the point and runs off the edge.
    phase 1 is the same moment a beat later (drops closer in), for the charge loop."""
    m = Mask(); a = math.radians(d); nx, ny = -math.sin(a), math.cos(a)
    for k, (t, off) in enumerate(((0.45, -7), (0.7, 6), (0.95, -6), (0.6, -11), (1.1, 9))):
        off = off * (1 - 0.4 * phase); t = t + 0.06 * phase
        bx, by = along(h, d, t); x, y = bx + nx * off, by + ny * off
        drop(m, x, y, 1.3 if k < 3 else 0.9, -nx * off, -ny * off)          # moving toward the blade
    tx, ty = tip(h, d); disc(m, tx + math.cos(a) * 1.5, ty + math.sin(a) * 1.5, 2.0)
    bx, by = along(h, d, 0.65); drip(m, bx, by + 1, 3 + 2 * phase, 0.9)
    shade(s, m)


def tipper_burst(size):
    """Fstrong A: the tipper lands and blood bursts off the point in a star with a forward spray."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); a = d
        for ang, L, r in ((a, size * 1.3, 2.0), (a - 50, size * 0.8, 1.6), (a + 50, size * 0.8, 1.6),
                          (a - 105, size * 0.55, 1.2), (a + 105, size * 0.55, 1.2)):
            q = math.radians(ang); stroke(m, (tx, ty), (tx + math.cos(q) * L, ty + math.sin(q) * L), r, 0.3)
        disc(m, tx, ty, 2.4)
        spray(m, tx + 3, ty, a, 30, 10, size * 1.6, 11)
        shade(s, m)
    return f


def tipper_after(s, h, d):
    """Fstrong A follow-through: the burst falls apart: drops arcing down, blood running off the point."""
    m = Mask(); tx, ty = tip(h, d)
    for x, y, r in ((tx + 9, ty + 3, 1.3), (tx + 15, ty + 7, 1.0), (tx + 6, ty + 9, 1.4), (tx + 19, ty + 13, 0.8), (tx + 12, ty - 3, 0.9)):
        drop(m, x, y, r, 0.6, 1.0)
    drip(m, tx - 1, ty + 1, 5, 1.1); bx, by = along(h, d, 0.6); drip(m, bx, by + 1, 3, 0.8)
    shade(s, m)


def blood_crescent(c, R, a0, a1, w, drips, seed):
    """Fstrong B: the cut leaves a crescent of blood, heavy at the blade end, dripping off its underside."""
    def f(s, h, d):
        m = Mask(); band(m, c, R, R, a0, a1, w, taper='tail')
        rnd = random.Random(seed)
        for k in range(drips):
            ang = math.radians(a0 + (a1 - a0) * rnd.uniform(0.45, 0.95))
            x, y = c[0] + math.cos(ang) * (R - 1), c[1] + math.sin(ang) * (R - 1)
            if math.sin(ang) > -0.3: drip(m, x, y + 1, rnd.randint(3, 7), rnd.choice((0.9, 1.2)))
        ang = math.radians(a1); hx, hy = c[0] + math.cos(ang) * R, c[1] + math.sin(ang) * R
        tang = a1 + 90 if a1 > a0 else a1 - 90
        spray(m, hx, hy, tang, 25, 7, 12, seed + 1, 1.1)
        shade(s, m)
    return f


def crescent_after(c, R, a0, a1, seed):
    """The crescent breaking up into falling beads."""
    def f(s, h, d):
        m = Mask(); rnd = random.Random(seed)
        for k in range(9):
            ang = math.radians(a0 + (a1 - a0) * k / 8)
            x, y = c[0] + math.cos(ang) * R, c[1] + math.sin(ang) * R + k * 0.8
            drop(m, x, y, 1.4 - k * 0.07 if k % 3 else 1.7, 0.2, 1.0)
        band(m, c, R, R, a1 - 25, a1, 2, taper='tail')
        shade(s, m)
    return f


def lance(length, gap=0):
    """Fstrong C: the blood on the blade flies off the point as a spear: a crown burst where it leaves the tip, a
    thick wavering body tapering to a point, a thin strand twisting round it, beads streaming off behind."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); a = math.radians(d); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
        P = lambda t, off: (tx + ux * (t + gap) + nx * off, ty + uy * (t + gap) + ny * off)
        stroke(m, P(2, 0), P(length * 0.62, 0), 1.8, 3.2)            # leaf-shaped spear: swells, then a long point
        stroke(m, P(length * 0.62, 0), P(length, 0), 3.2, 0.3)
        for off, t0, t1 in ((-5, 0.2, 0.75), (5, 0.3, 0.8)):          # clean blood streaks alongside
            stroke(m, P(length * t0, off), P(length * t1, off), 0.6, 0.6)
        for k in (-1, 1):                                    # crown: blood bursting back off the point
            for ang in (125, 155):
                q = math.radians(d + k * ang); stroke(m, P(3, 0), (tx + ux * 3 + math.cos(q) * 6, ty + uy * 3 + math.sin(q) * 6), 1.2, 0.3)
        for t, off, r in ((0.12, -8, 1.2), (0.45, 8, 1.3), (0.9, -7, 1.0), (0.05, 9, 0.9)):
            drop(m, *P(length * t, off), r, ux, uy)
        shade(s, m)
    return f


def lance_after(length):
    """The spear spent: a line of beads where it was, shrinking toward the end, dripping."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); a = math.radians(d); ux, uy = math.cos(a), math.sin(a)
        for k in range(7):
            t = 4 + k * length / 7; drop(m, tx + ux * t, ty + uy * t + k * 0.9, 1.8 - k * 0.18, ux * 0.6, 1.0)
        drip(m, tx, ty + 1, 4, 1.0)
        shade(s, m)
    return f


def geyser(height):
    """Ustrong A: blood erupts off the point straight up: a vase-shaped plume, narrow at the point and opening out,
    whose rim breaks into a ring of drops falling outward."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); tx = round(tx)
        for k in range(height):
            t = k / height; half = 1.2 + 4.5 * t ** 1.6
            for xx in range(round(-half), round(half) + 1): m.add((tx + xx, round(ty) - 1 - k))
        top = round(ty) - height
        for k in range(-4, 5):                              # rim breaking up: spikes up and out, drops beyond
            if k == 0: continue
            q = math.radians(-90 + k * 19); L = 7 - abs(k)
            stroke(m, (tx + k * 1.2, top + 1), (tx + k * 1.2 + math.cos(q) * L, top + 1 + math.sin(q) * L), 1.3, 0.3)
            drop(m, tx + k * 1.2 + math.cos(q) * (L + 4), top + 1 + math.sin(q) * (L + 4) + abs(k), 1.1, math.cos(q) * 0.5, 0.6)
        shade(s, m)
    return f


def rain(s, h, d):
    """Ustrong A follow-through: the plume comes down as drops around him."""
    m = Mask(); tx, ty = tip(h, d); rnd = random.Random(5)
    for k in range(11):
        drop(m, tx + rnd.uniform(-16, 16), ty + rnd.uniform(-10, 26), rnd.choice((0.8, 1.0, 1.3)), rnd.uniform(-0.2, 0.2), 1.0)
    drip(m, tx, ty + 1, 4, 1.0)
    shade(s, m)


def fountain(height, w, crown, seed):
    """Ustrong B: a column of blood bursting up where the blade went in: a wavering shaded column, wide at the base,
    a bulging head that splashes out and over, a splash at the base."""
    def f(s, h, d):
        m = Mask(); tx, _ = tip(h, d, 26); x = round(h[0] + (tx - h[0]) * 0.75)
        rnd = random.Random(seed)
        pts = [(x + (rnd.uniform(-1.4, 1.4) if 0 < i < 7 else 0), GROUND - height * i / 7) for i in range(8)]
        curve(m, pts, w + 1.2, w * 0.7)
        top = GROUND - height
        if crown:
            for yy in range(-6, 4):                           # mushroom: a flattened dome spreading over the column
                half = 9 * math.sqrt(max(0.0, 1 - ((yy + 1) / 5.5) ** 2))
                for xx in range(round(-half), round(half) + 1): m.add((x + xx, top + yy))
            for k, (dx, L) in enumerate(((-8, 6), (-5, 3), (-1, 7), (4, 4), (7, 6), (9, 3))):
                drip(m, x + dx, top + 3, L, 1.1)
            for ang, L in ((-90, 9), (-60, 7), (-120, 7), (-30, 5), (-150, 5)):
                q = math.radians(ang); stroke(m, (x + math.cos(q) * 4, top - 5 + math.sin(q) * 2), (x + math.cos(q) * (5 + L), top - 4 + math.sin(q) * (3 + L)), 1.7, 0.4)
            spray(m, x, top - 8, -90, 60, 7, crown, seed + 3, 1.2)
        pool(m, x - w * 3, x + w * 3, GROUND, 2)
        for k in (-1, 1): stroke(m, (x + k * w, GROUND - 1), (x + k * (w + 6), GROUND - 6), 1.3, 0.3)
        shade(s, m, floor=GROUND)
    return f


def halo(front, rx, ry, cy, w=2.2, fling=True):
    """Ustrong C: the whirl overhead leaves a ring of blood; front half over the blade, back half behind him."""
    def build(img):
        m = Mask()
        band(m, (36, cy), rx, ry, 0 if front else 180, 180 if front else 360, w, taper='both' if not fling else 'tail')
        if front and fling:
            rnd = random.Random(rx)
            for k in range(7):
                ang = math.radians(rnd.uniform(10, 170)); x, y = 36 + math.cos(ang) * (rx + 3), cy + math.sin(ang) * (ry + 2)
                drop(m, x + math.cos(ang) * 3, y + 2, rnd.choice((0.8, 1.1)), math.cos(ang), 0.4)
        shade(img, m)
    return (lambda s, h, d: build(s)) if front else build


def wave(side, reach, crest, collapse=False):
    """Dstrong A: the cape flung across the floor throws a low wave of blood; side +1 in front, -1 behind. A solid
    profile that swells toward the end and curls over at the crest, spray thrown off the lip."""
    def build(img):
        m = Mask(); x0 = 31 + side * 6; x1 = x0 + side * reach
        if not collapse:
            hw = lambda t: 1 + crest * ((t / 0.78) ** 2 if t < 0.78 else 1 - ((t - 0.78) / 0.22) ** 1.6 * 0.8)
            profile(m, x0, x1, GROUND, hw)                     # back slope rising, rounded front face
            xc = x0 + (x1 - x0) * 0.78; top = GROUND - crest - 1
            curve(m, [(xc - side * 3, top + 1), (xc + side * 2, top - 1), (xc + side * 7, top + 1), (xc + side * 10, top + 5)], 2.4, 0.9)
            drop(m, xc + side * 11, top + 10, 1.3, 0, 1); drop(m, xc + side * 8, top + 13, 1.0, 0, 1)
            spray(m, xc + side * 2, top - 2, -90 + side * 30, 28, 6, 10, 31 + side, 1.2)
        else:
            pool(m, min(x0, x1), max(x0, x1), GROUND, 2)
            for k in range(4): drop(m, x0 + side * reach * (0.45 + k * 0.16), GROUND - 5 - (k % 2) * 4, 1.2, 0, 1)
        shade(img, m, floor=GROUND)
    return (lambda s, h, d: build(s)) if side > 0 else build


def floor_ring(front, rx, ends):
    """Dstrong B: the blade's sweep leaves a ring of blood on the floor round him, splashing up at the tippers."""
    def build(img):
        m = Mask(); c = (32, GROUND - 4)
        band(m, c, rx, 6, 0 if front else 180, 180 if front else 360, 3.0, taper='both')
        if ends:
            for k in (-1, 1):
                if (k > 0) != front and front: continue
                ex = c[0] + k * rx
                for ang, L in ((-90, 11), (-90 + k * 35, 9), (-90 - k * 30, 7), (-90 + k * 65, 6)):
                    q = math.radians(ang); stroke(m, (ex, GROUND - 2), (ex + math.cos(q) * L, GROUND - 2 + math.sin(q) * L), 1.6, 0.3)
                drop(m, ex + k * 4, GROUND - 15, 1.2, 0, -1); drop(m, ex - k * 3, GROUND - 13, 1.0, 0, -1)
        shade(img, m, floor=GROUND)
    return (lambda s, h, d: build(s)) if front else build


def thorns(side, heights, spent=False):
    """Dstrong C: blood pools out both sides of the stab and erupts into thorns, biggest nearest him."""
    def build(img):
        m = Mask(); cx = 43
        pool(m, cx - 4 if side > 0 else cx - 42, cx + 38 if side > 0 else cx, GROUND, 3)
        for k, hgt in enumerate(heights):
            x = cx + side * (9 + k * 11); lean = side * hgt * 0.35
            if spent: hgt = hgt * 0.3
            stroke(m, (x, GROUND), (x + lean, GROUND - hgt), 2.8 - k * 0.4, 0.3)
            if not spent: drop(m, x + lean * 1.25, GROUND - hgt - 3, 0.9, side * 0.4, -1)
            else: drop(m, x + lean + side * 3, GROUND - 8 - k * 3, 1.0, 0, 1)
        shade(img, m, floor=GROUND)
    return (lambda s, h, d: build(s)) if side > 0 else build


def cape_band(half):
    return lambda img: tiltkit.band(img, (31, GROUND - 5), 34, 5, half, 4)


def build_options():
  return {
    'dattack': [
        ('A  Flèche', 'Leaps off the run in a fencer\'s flèche: back leg swinging past the front, body flat, arm dead straight. Tipper on the point; on a whiff he sails through (Undyne, Hornet).', [
            pose(1, 2, -6, arm=(-3, 0), stance=st(9, -10), cape=(1, 0), flare=20),
            pose(-4, 5, 0, ext=0, stance=LEAP, flare=40, tail=2, fx=burst, spark=(2, 0, True)),
            pose(2, 3, 4, ext=4, stance=st(-3, 10), flare=22, tail=1, fx=fade),
        ]),
        ('B  Sliding lunge', 'Drops into the deepest lunge in the kit and slides along the floor on it, point level with the shins (Hornet, Lyn).', [
            pose(2, 2, -10, arm=(-4, -1), stance=st(7, -8), flare=14),
            pose(7, 5, 6, ext=6, stance=st(14, -14), flare=34, tail=1, fx=both(burst, lambda s, h, d: speed(s, (40, GROUND - 2), 180, ((0, 0), (-2, 0)), 10, bright=0)), spark=(2, 1, True)),
            pose(6, 4, 8, ext=8, stance=st(14, -14), flare=18, fx=fade),
        ]),
        ('C  Running cut', 'Runs through with a rising crescent from the floor to over his head: a launcher. Tipper at the top of the cut (Roy, Lyn).', [
            pose(2, 2, 120, arm=(-6, 3), stance=st(9, -10), flare=18),
            pose(1, 3, -60, ext=-55, stance=st(11, -10), flare=30, tail=1, fx=arc((38, 30), 34, 110, -60, 6), spark=(1, -1, True)),
            pose(0, 2, -100, bent=(-100, -60), stance=st(8, -8), flare=14, tail=1, fx=arc((38, 30), 34, -20, -100, 2)),
        ]),
    ],
    'fstrong': [
        ('A  Crimson lunge', 'Charges coiled back while blood is drawn onto the blade, then his deepest, straightest lunge: the tipper lands in a starburst of blood. Longest tipper in the kit (Lyn, Vergil).', [
            pose(3, -3, -12, arm=(-6, -1), stance=st(4, -9), cape=(1, 0), fx=charge),
            pose(6, 5, 0, ext=0, stance=st(15, -14), flare=40, tail=2, fx=both(big, tipper_burst(12))),
            pose(5, 4, 2, ext=2, stance=st(15, -14), flare=20, tail=1, fx=both(fade, tipper_after)),
        ]),
        ('B  Blood crescent', 'Charges with the blade cocked behind his head, then cuts a huge crescent that leaves an arc of blood hanging in the air, dripping; tipper where the cut ends (Hornet, Roy, Meta Knight).', [
            pose(2, -2, -150, bent=(-120, -150), stance=st(4, -8), cape=(1, 0), fx=charge),
            pose(4, 4, 40, ext=30, stance=st(13, -11), flare=32, tail=1, fx=blood_crescent((40, 34), 44, -110, 40, 8, 5, 7)),
            pose(4, 3, 70, ext=55, stance=st(13, -11), flare=16, fx=crescent_after((40, 34), 44, -40, 40, 8)),
        ]),
        ('C  Blood lance', 'The lunge flings the blood off the blade as a spear: a burst where it leaves the point, a long red lance past the tip, beads streaming behind. Hits beyond the blade.', [
            pose(3, -3, -12, arm=(-6, -1), stance=st(4, -9), cape=(1, 0), fx=charge),
            pose(6, 5, 0, ext=0, stance=st(14, -13), flare=40, tail=2, fx=lance(36)),
            pose(5, 4, 2, ext=2, stance=st(14, -13), flare=20, tail=1, fx=lance_after(30)),
        ]),
    ],
    'ustrong': [
        ('A  Crimson geyser', 'Charges in a fencer\'s salute, guard at his chin, then thrusts straight up and blood erupts off the point in a plume that rains back down (Undyne, Dracula).', [
            pose(3, 0, -90, bent=(-20, -110), stance=CROUCH, fx=charge),
            pose(-2, 0, -90, ext=-88, stance=st(5, -5), cape=(0, 1), tail=2, fx=geyser(22)),
            pose(-1, 0, -90, ext=-86, stance=st(5, -5), tail=1, fx=rain),
        ]),
        ('B  Blood fountain', 'Charges with the point aimed down, stabs it into the floor in front, and a column of blood bursts up and curls over: hits above and in front (Undyne\'s ustrong pillar).', [
            pose(3, 1, 80, ext=70, stance=CROUCH, fx=charge),
            stab(dy=6, lean=3, deg=85, ext=75, stance=st(9, -8), flare=10, fx=fountain(50, 3.2, 12, 3)),
            stab(dy=5, lean=2, deg=85, ext=75, stance=st(9, -8), fx=fountain(20, 2.2, 0, 4)),
        ]),
        ('C  Blood halo', 'Whirls the blade flat over his head and it leaves a ring of blood, flinging drops (several hits), then a last thrust up through the middle (Hornet).', [
            pose(3, 0, -40, bent=(-60, -100), stance=CROUCH, fx=charge),
            pose(-1, 0, -100, ext=-100, stance=st(5, -5), tail=2, fx=halo(True, 24, 5, -1, 3.2), cape_fx=halo(False, 24, 5, -1, 3.2)),
            pose(-2, 0, -90, ext=-88, stance=st(5, -5), tail=1, fx=both(halo(True, 19, 4, -3, 1.4, False), geyser(12)),
                 cape_fx=halo(False, 19, 4, -3, 1.4, False)),
        ]),
    ],
    'dstrong': [
        ('A  Crimson tide', 'Crouches holding the cape, then flings it flat across the floor and it throws a low wave of blood out both sides: one big low hit each side, covers rolls (Dracula).', [
            pose(4, -1, 30, arm=(-2, 2), stance=CROUCH, cape=(1, 1), flare=-20, fx=charge),
            pose(6, 2, 20, arm=(0, 3), stance=st(10, -10), tail=1, fx=both(lambda s, h, d: tiltkit.band(s, (31, GROUND - 5), 34, 5, 'front', 4), wave(1, 40, 14)),
                 cape_fx=lambda c: (cape_band('back')(c), wave(-1, 40, 14)(c))),
            pose(6, -1, 160, arm=(-6, 3), stance=st(10, -10), tail=1, fx=wave(1, 36, 0, True), cape_fx=wave(-1, 36, 0, True)),
        ]),
        ('B  Blood ring', 'Drops into a split and sweeps the blade flat along the floor, front then behind, leaving a ring of blood round him that bursts at each tipper (Kiryu, Hornet).', [
            pose(4, 0, 160, arm=(-6, 2), stance=CROUCH, fx=charge),
            pose(8, 1, 8, ext=20, stance=st(14, -14), flare=20, tail=1, fx=floor_ring(True, 44, True), cape_fx=floor_ring(False, 44, False), spark=(2, 0, True)),
            pose(8, -1, 172, ext=160, stance=st(14, -14), flare=-16, tail=1, fx=floor_ring(True, 44, False), cape_fx=floor_ring(False, 44, True), spark=(-2, 0, True)),
        ]),
        ('C  Blood thorns', 'Stabs straight down at his feet; blood pools out both sides and erupts into thorns, the biggest nearest him (Undyne).', [
            pose(2, 0, -95, bent=(-100, -60), stance=CROUCH, fx=charge),
            stab(dy=7, lean=1, deg=90, ext=88, stance=st(10, -10), flare=10, tail=1, fx=thorns(1, (20, 14, 9)), cape_fx=thorns(-1, (20, 14, 9))),
            stab(dy=7, lean=1, deg=90, ext=88, stance=st(10, -10), fx=thorns(1, (20, 14, 9), True), cape_fx=thorns(-1, (20, 14, 9), True)),
        ]),
    ],
}

if __name__ == '__main__':
  K.IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
  OPTIONS = build_options()
  for move, opts in OPTIONS.items():
    for o, (_, _, frames) in enumerate(opts):
        for k, fr in enumerate(frames):
            comp(fr).save(f'{OUT}/{move}_{"ABC"[o]}{k + 1}.png')
  print('ok')
