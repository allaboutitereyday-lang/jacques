"""Specials per docs/boards/*special_options.png (Isaiah's picks): NSpecial B blood bolt, FSpecial C blood whip,
USpecial C crimson corkscrew, DSpecial C blood ward. Second pass (Isaiah: "improve the animation and vfx"): more
in-betweens, real anticipation and follow-through, smear arcs on the swings, more shaded blood, impact flashes, a bigger
4-frame bolt and a blood-splash hit effect. Canvas 160x120, origin (56,99), like the strongs. Writes per-layer PNGs
named for the Aseprite layers, raw builder layers (for hurtboxes), a composite per frame, the bolt and splash strips,
and prints each frame's blade tip in game pixels from the origin (for hitboxes).
usage: build_specials.py <idle1_dir> <out_dir>"""
import sys, os, math, random
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import build_ground_options as G           # sets the 160x120 canvas and holds the blood FX
from build_ground_options import K, pose, st, CROUCH, both, charge, geyser, rain, lines, fade, burst, tip, along, arc
from build_special_options import bead, bolt, DANGLE, TUCK
from bloodfx import Mask, disc, stroke, curve, band, drop, drip, spray, pool, shade
from tiltkit import tip_of, blank, put, glint, crescent
import tiltkit
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(f'{OUT}/raw', exist_ok=True)

ch = lambda phase: (lambda s, h, d: charge(s, h, d, phase))


def tipdrip(n):
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); drip(m, tx, ty + 1, n, 1.0); shade(s, m)
    return f


def star(s, x, y, L=9, l=5):
    """A white impact flash: four long rays and four short, white at the core, steel at the ends."""
    for ang in range(0, 360, 45):
        n = L if ang % 90 == 0 else l; q = math.radians(ang)
        for r in range(1, n):
            px, py, c = round(x + math.cos(q) * r), round(y + math.sin(q) * r), 'W' if r < n - 2 else 'S'
            put(s, px, py, c)
            if ang % 90: put(s, px + 1, py, c)       # diagonal rays two wide, so they read as lines, not dots
    glint(s, round(x), round(y), True)


def shoulder(h, d):
    """Where the straight arm swings from: back up the arm from the hand (frames with ext == the blade angle)."""
    a = math.radians(d); return h[0] - math.cos(a) * 10, h[1] - math.sin(a) * 10


def smear(a0, w=4):
    """White swing smear along the path the point took, from a0 round to where the blade is now."""
    def f(s, h, d):
        c = shoulder(h, d); crescent(s, c, 36, a0, d, w)
    return f


def trail_arc(a0, w=2.4, flung=3, seed=0, lag=4):
    """Blood thrown off the point along the swing: a tapered arc just inside the smear, thickening toward the blade,
    drops flung outward."""
    def f(s, h, d):
        c = shoulder(h, d); r = 33; a1 = d - lag
        m = Mask(); band(m, c, r, r, a0, a1, w, taper='tail'); rnd = random.Random(seed)
        for k in range(flung):
            a = math.radians(a0 + (a1 - a0) * (0.3 + 0.25 * k)); rr = r + 5 + rnd.randint(0, 4)
            drop(m, c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr, 1.0, math.cos(a), math.sin(a))
        shade(s, m)
    return f


# ---- NSpecial: blood bolt ----
def swirl(phase, r=9):
    """Charge: two crescents of blood orbiting the bead (phase turns them a quarter each beat)."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d)
        for a in (phase * 90, phase * 90 + 180): band(m, (tx, ty), r, r, a, a + 80, 1.8, taper='both')
        shade(s, m)
    return f


def bead_pulled(size):
    """Wind-up: the bead lags behind the point as he leans back, stretched into a teardrop."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); a = math.radians(d); ux, uy = math.cos(a), math.sin(a)
        stroke(m, (tx, ty), (tx + ux * 5, ty + uy * 5), size, 1.0); disc(m, tx, ty, size)
        b = along(h, d, 0.6); drip(m, b[0], b[1] + 1, 3, 0.9)
        shade(s, m)
    return f


def muzzle(s, h, d):
    """Release: the bolt tears off the point in a white flash and a cone of spray."""
    m = Mask(); tx, ty = tip(h, d)
    spray(m, tx + 3, ty, 0, 50, 7, 9, 23, 1.1)
    for k in range(3): drop(m, tx - 6 - k * 6, ty + 3 + k % 2 * 2, 1.0, -0.3, 1)
    shade(s, m); star(s, tx + 2, ty, 7, 4)


def shed(s, h, d):
    """Follow-through: what is left on the blade flies off forward and falls."""
    m = Mask(); rnd = random.Random(4)
    for t in (0.45, 0.7, 0.95):
        b = along(h, d, t); drop(m, b[0] + 4 + rnd.randint(0, 3), b[1] + 3 + rnd.randint(0, 2), 1.0, 0.8, 0.6)
    tx, ty = tip(h, d); drop(m, tx + 9, ty + 1, 1.3, 1, 0.2)
    shade(s, m)


# NSpecial (Isaiah: "a marth-like combo slash", 4 hits, branching; route idea after TheMH06's Workshop Roy): hit 1, then
# hits 2-4 each up, forward or down by the stick. Every swing is wind / strike / follow; the finishers run longer.
# Board: docs/boards/nspecial_combo_keys.png. The forward finisher flings the blood bolt while Bloodlust runs.
import swordfx as X
LIFT = (('swing', 40, 70), ('swing', -30, 30))
COCK = dict(bent=(-120, -150), cape=(1, 0))


def apex_star(s, h, d):
    x, y = X.tip(h, d); X.star(s, x, y, 9, 5)


def stab_n(deg, rows, seed):
    return pose(7, 4, deg, ext=deg, stance=st(13, -11), flare=24, tail=1, tilt=3,
                fx=both(X.ghosts(rows), X.pierce(10, False, False, ((3, 5),)), X.flick(3, 30, 6, seed=seed)))


NSPECIAL = [
    # hit 1: rising cut (frames 1-3)
    pose(1, -1, 24, ext=20, stance=st(7, -7), cape=(1, 0)),
    pose(2, 3, -25, ext=-25, stance=st(9, -8), flare=18, tail=1, tilt=2, fx=both(X.smear(26, 5), X.blood_arc(14, seed=1))),
    pose(2, 2, -42, ext=-40, stance=st(9, -8), flare=10, tail=1, fx=both(X.smear(-15, 2, fade=True), X.shed(31))),
    # 2 up: high cut (4-6)
    pose(2, 1, 32, ext=26, stance=st(8, -7), flare=6),
    pose(1, 2, -75, ext=-70, stance=st(8, -7), tail=1, fx=both(X.smear(15, 5, arm=-70), X.blood_arc(-5, seed=2, arm=-70))),
    pose(1, 1, -92, ext=-86, stance=st(8, -7), tail=1, fx=both(X.smear(-55, 2, fade=True, arm=-86), X.tipdrip(2))),
    # 2 forward: cut down (7-9)
    pose(1, 0, -78, ext=-72, stance=st(8, -7), cape=(1, 0)),
    pose(3, 3, 25, ext=25, stance=st(10, -9), flare=20, tilt=3, fx=both(X.smear(-55, 5), X.blood_arc(-35, seed=3))),
    pose(3, 3, 31, ext=30, stance=st(10, -9), flare=14, fx=both(X.smear(5, 2, fade=True), X.shed(32))),
    # 2 down: low stab (10-12)
    pose(4, 0, 15, arm=(-6, 1), stance=st(10, -9), cape=(1, 0)),
    pose(6, 3, 22, ext=18, stance=st(12, -10), flare=20, tail=1, tilt=3, fx=both(X.pierce(14), X.flick(3, 30, 6, seed=4)), spark=(2, 0, True)),
    pose(6, 3, 22, ext=18, stance=st(12, -10), flare=14, fx=X.fading(10, ())),
    # 3 up: over the top (13-15)
    pose(2, 2, 5, ext=5, stance=st(8, -7), flare=8),
    pose(0, -1, -115, ext=-100, stance=st(6, -6), tail=2, arm_back=True, fx=both(X.smear(-20, 5, arm=-100), X.blood_arc(-40, seed=5, arm=-100))),
    pose(0, -2, -140, ext=-122, stance=st(6, -6), tail=1, arm_back=True, fx=both(X.smear(-90, 2, fade=True, arm=-122), X.shed(33, fwd=-1))),
    # 3 forward: chest sweep (16-18)
    pose(2, -1, -150, stance=st(8, -8), **COCK),
    pose(3, 4, -4, ext=-4, stance=st(11, -9), flare=24, tilt=4, tail=1, fx=X.flat_sweep(6)),
    pose(3, 4, 4, ext=4, stance=st(11, -9), flare=16, fx=both(X.flat_sweep(6, faded=True), X.tipdrip(2))),
    # 3 down: floor sweep (19-21)
    pose(6, -1, -150, stance=st(11, -10), **COCK),
    pose(9, 4, 22, ext=5, stance=st(13, -11), flare=26, tilt=5, fx=both(X.flat_sweep(7), X.dust(52, 0))),
    pose(9, 4, 28, ext=12, stance=st(13, -11), flare=16, fx=both(X.flat_sweep(7, faded=True), X.dust(52, 1))),
    # 4 up: launcher (22-26)
    pose(5, 1, 16, ext=12, stance=st(11, -10), flare=8),
    pose(-3, 0, -105, ext=-95, stance=LIFT, tail=2, arm_back=True,
         fx=both(X.smear(30, 7, arm=-95), X.blood_arc(10, w=3, flung=5, seed=8, arm=-95), apex_star)),
    pose(-4, 0, -100, ext=-92, stance=LIFT, tail=2, arm_back=True, fx=both(X.smear(-40, 3, fade=True, arm=-92), X.shed(34, fwd=-1))),
    pose(1, 1, -70, bent=(-60, -110), stance=st(7, -7), tail=1, fx=X.tipdrip(3)),
    pose(1, 0, -25, arm=(0, -1), stance=st(6, -6)),
    # 4 forward: lunge, the tipper (27-31); attack_update flings the bolt off the point under Bloodlust
    pose(2, -2, 0, arm=(-8, 0), stance=st(8, -8), cape=(1, 0)),
    pose(4, 5, 0, ext=0, stance=st(14, -12), flare=36, tail=2, tilt=5,
         fx=both(X.pierce(22), X.flick(5, 30, 9, seed=9), X.dust(16, 0, back=True)), spark=(2, 0, True)),
    pose(4, 5, 0, ext=0, stance=st(14, -12), flare=28, tail=2, fx=both(X.fading(16), X.dust(16, 1, back=True))),
    pose(3, 3, 4, arm=(1, 0), stance=st(11, -10), flare=14, fx=X.tipdrip(3)),
    pose(2, 1, 2, arm=(0, 0), stance=st(8, -8), flare=4),
    # 4 down: stab flurry (32-38)
    pose(5, 0, 25, arm=(-6, 2), stance=st(12, -10), cape=(1, 0)),
    stab_n(20, [(-5, -3), (5, -6)], 10),
    stab_n(10, [(-9, -9), (4, 2)], 11),
    stab_n(24, [(-4, -12), (6, 6)], 12),
    stab_n(15, [(-5, -3), (5, -6), (-9, -9), (9, -10)], 13),
    pose(6, 3, 15, ext=14, stance=st(12, -10), flare=14, fx=both(X.fading(8), X.tipdrip(3))),
    pose(3, 1, 8, arm=(0, 0), stance=st(9, -8), flare=4),
]


# ---- FSpecial: blood whip ----
def lash(length, amp, ph, hook=False, fling=False):
    """The whip of blood off the point: a wave that grows toward the end; hook curls the end at full reach."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d)
        pts = [(tx + length * i / 14, ty + math.sin(i * 0.75 + ph) * amp * (i / 14)) for i in range(15)]
        curve(m, pts, 2.0, 0.9)
        ex, ey = pts[-1]
        if hook: curve(m, [(ex, ey), (ex + 3, ey - 3), (ex + 1, ey - 6)], 1.4, 0.5)
        else: disc(m, ex + 1, ey, 1.6)
        if fling:
            for i in (5, 8, 11): drop(m, pts[i][0], pts[i][1] + 4 + i % 2 * 2, 1.0, 0.4, 1)
        shade(s, m)
    return f


def crack(length):
    """Full reach: the whip cracks: a white flash at its end and a burst of spray."""
    def f(s, h, d):
        tx, ty = tip(h, d); ex, ey = tx + length, ty + math.sin(14 * 0.75 + 1.0) * 5
        m = Mask(); spray(m, ex + 2, ey, 0, 120, 8, 8, 77, 1.1); shade(s, m)
        star(s, ex + 2, ey - 2, 8, 5)
    return f


def snapback(length):
    """The whip snapping back: a loose S that shrinks toward the point, shedding drops."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d)
        pts = [(tx + length * i / 12, ty + math.sin(i * 0.55) * 6 * (i / 12)) for i in range(13)]
        curve(m, pts, 1.9, 0.6)
        for i in (4, 8, 12): drop(m, pts[i][0] + 1, pts[i][1] + 5, 1.0, 0, 1)
        shade(s, m)
    return f


def coil(r, n):
    """The whip coiling back toward the point, shedding drops."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d)
        pts = [(tx + r * math.cos(i * 0.6) + i * 1.2, ty - r * math.sin(i * 0.6)) for i in range(n)]
        curve(m, pts, 1.7, 0.7)
        for k in range(3): drop(m, tx + 5 + k * 5, ty + 4 + k % 2 * 3, 1.0, 1, 0.5)
        shade(s, m)
    return f


LUNGE = dict(ext=0, stance=st(11, -10))
FSPECIAL = [
    pose(1, 0, -60, bent=(-60, -110), stance=st(5, -7)),                                                 # 1 blade comes up
    pose(2, -1, -100, bent=(-95, -130), stance=st(5, -8), cape=(1, 0), fx=bead(1.4)),                    # 2
    pose(2, -2, -130, bent=(-120, -150), stance=st(5, -8), cape=(1, 0), fx=both(ch(0), bead(2.2))),      # 3 cocked, blood gathering (key)
    pose(2, -3, -148, bent=(-126, -158), stance=st(4, -8), cape=(1, 0), flare=-6, fx=both(ch(1), bead_pulled(2.8))),  # 4 anticipation
    pose(3, 2, -30, ext=-30, stance=st(9, -9), flare=16, fx=both(smear(-150), trail_arc(-140, seed=2))),  # 5 the swing (smear)
    pose(3, 4, 0, **LUNGE, flare=26, tail=1, fx=both(smear(-32, 3), lash(16, 2, 0))),          # 6 the whip unfurls (hit)
    pose(3, 4, 0, **LUNGE, flare=28, tail=1, fx=lash(32, 4, 0.5)),                                        # 7 (hit)
    pose(3, 4, 0, **LUNGE, flare=30, tail=2, fx=both(lash(46, 5, 1.0, True), crack(46))),                 # 8 full reach: the crack (hit, key)
    pose(3, 4, 0, **LUNGE, flare=24, tail=2, fx=lash(46, 4, 1.8, True, fling=True)),                      # 9 (hit)
    pose(3, 3, 3, ext=3, stance=st(10, -9), flare=18, tail=1, fx=snapback(30)),                          # 10 snaps back
    pose(3, 3, 4, ext=4, stance=st(10, -9), flare=14, tail=1, fx=coil(6, 12)),                           # 11 coils (key)
    pose(3, 2, 4, arm=(1, 0), stance=st(9, -8), flare=8, fx=coil(3, 7)),                                 # 12
    pose(2, 1, 2, arm=(0, 0), stance=st(8, -7), fx=tipdrip(3)),                                          # 13
    pose(1, 0, 0, arm=(0, 0), stance=st(6, -6)),                                                         # 14 back to guard
]


# ---- USpecial: crimson corkscrew ----
def helix(dy, ph, front, y_top=-8, amp=12, turns=2.2, cx=33, fling=False):
    """A ribbon of blood spiralling up round him: front half over him, back half behind. ph turns it, so the frames spin;
    fling throws drops off the outer edges of the spiral."""
    y0, y1 = 52 + dy, y_top + dy   # feet to above the point, moving with him

    def build(img):
        m = Mask(); n = 60; seg = []
        for i in range(n + 1):
            t = i / n; a = t * turns * math.tau + ph
            p = (cx + math.sin(a) * amp, y0 + (y1 - y0) * t)
            if (math.cos(a) > 0) == front: seg.append((p, 1.0 + 1.4 * t))
            elif len(seg) > 1: curve(m, [q for q, _ in seg], seg[0][1], seg[-1][1]); seg = []
            else: seg = []
        if len(seg) > 1: curve(m, [q for q, _ in seg], seg[0][1], seg[-1][1])
        if fling and front:
            for k, t in enumerate((0.25, 0.5, 0.75)):
                side = 1 if (k + int(ph / (math.pi / 2))) % 2 else -1
                drop(m, cx + side * (amp + 5 + k * 2), y0 + (y1 - y0) * t + 2, 1.0, side, 0.6)
        shade(img, m)
    return (lambda s, h, d: build(s)) if front else build


def downlines(dy, n=3):
    """Speed lines streaming down from his feet as he rises."""
    def f(s, h, d):
        for k, (x, back, L) in enumerate(((28, 0, 10), (33, 4, 14), (38, 1, 9))[:n]):
            for t in range(L): put(s, x, 53 + dy + back + t, 'W' if t < 3 else 'S')
    return f


def crown(s, h, d):
    """Launch: blood splashes up off the floor where he left it."""
    m = Mask(); pool(m, 20, 46, 51, 2)
    for a, L in ((-150, 10), (-120, 14), (-90, 16), (-60, 14), (-30, 10)):
        q = math.radians(a); stroke(m, (33 + math.cos(q) * 6, 50 + math.sin(q) * 2), (33 + math.cos(q) * L, 50 + math.sin(q) * L * 0.7), 1.8, 0.4)
    shade(s, m)


def puddle(s, h, d):
    """Crouch: blood gathers at his feet."""
    m = Mask(); pool(m, 24, 42, 51, 2); shade(s, m)


def rise(ph, spark=None):
    return pose(-8, 0, -90, ext=-88, stance=DANGLE, tail=2,
                fx=both(helix(-8, ph, True, fling=True), downlines(-8), burst if spark else fade),
                cape_fx=helix(-8, ph, False), spark=spark)


def apex(s, h, d):
    tx, ty = tip(h, d); star(s, tx, ty - 2, 10, 6)


USPECIAL = [
    pose(3, 0, -60, bent=(-40, -100), stance=CROUCH),                                                     # 1 crouches, blade up
    pose(4, 0, -70, bent=(-40, -105), stance=CROUCH, fx=both(ch(0), puddle)),                             # 2 coils, blood gathers (key)
    pose(-4, 0, -90, ext=-80, stance=DANGLE, tail=1, fx=both(burst, crown, helix(-4, 0, True, y_top=30)),
         cape_fx=helix(-4, 0, False, y_top=30)),                                                           # 3 launches (hit)
    rise(0, spark=(0, -2, True)),                                                                          # 4 the corkscrew (hits, key)
    rise(math.pi / 2),                                                                                     # 5
    rise(math.pi),                                                                                         # 6
    rise(3 * math.pi / 2),                                                                                 # 7
    pose(-12, 0, -90, ext=-86, stance=DANGLE, tail=1, fx=both(geyser(12), apex)),                          # 8 the point bursts (finisher, key)
    pose(-12, 0, -90, ext=-86, stance=DANGLE, tail=1, fx=geyser(18)),                                      # 9
    pose(-10, 0, -88, ext=-84, stance=DANGLE, fx=rain),                                                    # 10 it rains back down
    pose(-6, 0, -60, bent=(-40, -100), stance=TUCK, fx=tipdrip(3)),                                        # 11 spent
    pose(-4, 0, -40, bent=(-50, -90), stance=TUCK),                                                        # 12 into pratfall
]


# ---- DSpecial: blood ward ----
# The ring hangs on the point: centred where the blade tip rests in his guard. He paints it with the point, slowly,
# like a brush flourish: the point really travels round the ring, touching down at the top with a blob, the stroke
# swelling toward the head and dripping as it ages; then the point goes back to the centre and holds it there.
RX, RY = 72, 30          # the ring's centre = where the point rests in the ward (builder px)
RW, RH = 6, 12           # the ring's half-width and half-height (seen a little edge-on)
DRAW = [-90 + 60 * k for k in range(7)]   # where the point is on each painting frame: from the top, clockwise


def on_ring(a, k=1.0):
    q = math.radians(a); return RX + math.cos(q) * RW * k, RY + math.sin(q) * RH * k


_prev = [0, 10]


def aim(P, dy=1, lean=0, reset=False):
    """Arm angle, blade angle and blade length that put the point on P, as a wrist flourish: the straight arm stays
    within a narrow range (reach 15 to the hand), the blade may foreshorten (15-26: the point tipping toward us) as the point circles, and
    each frame stays close to the last one aimed."""
    if reset: _prev[:] = [0, 10]
    sh = (37 + lean // 2, 26 + dy); best = None
    for ext in range(-25, 26):
        a = math.radians(ext); hx, hy = sh[0] + math.cos(a) * 15, sh[1] + math.sin(a) * 15 + math.cos(a) * 0.5
        dist = math.hypot(P[0] - hx, P[1] - hy); deg = math.degrees(math.atan2(P[1] - hy, P[0] - hx))
        if abs(deg) > 60: continue
        L = min(26, max(15, dist)); err = abs(dist - L)
        cost = err * 10 + abs(ext - _prev[0]) * 0.06 + abs(deg - _prev[1]) * 0.03 + (26 - L) * 0.3
        if best is None or cost < best[0]: best = (cost, ext, round(deg), round(L))
    _prev[:] = [best[1], best[2]]
    return best[1], best[2], best[3]


def paint(a1, w=2.6, age=0):
    """The ring as painted so far, from the top round to a1: a blob where the brush touched down, the stroke thin at
    the start and swelling toward the head (the point), drips hanging off the older part, a flick of spray at the head."""
    def f(s, h, d):
        m = Mask(); x0, y0 = on_ring(-90); disc(m, x0, y0, 1.8)
        if a1 > -90:
            band(m, (RX, RY), RW, RH, -90, a1, w, taper='tail')
            hx, hy = on_ring(a1); disc(m, hx, hy, w * 0.75)
            for k, a in enumerate((0, 60, 120)):
                if a1 - a > 70: x, y = on_ring(a); drip(m, x, y + 2, 2 + (age + k) % 3, 0.9)
            q = math.radians(a1 + 90); spray(m, hx + math.cos(q) * 2, hy + math.sin(q) * 2, math.degrees(q), 40, 3, 5, 31 + age, 0.9)
        shade(s, m)
        hx, hy = on_ring(a1); glint(s, round(hx), round(hy), True)
    return f


def ward_ring(w=2.6, drips=3, seed=0, fade_out=False, shine=None):
    """The finished ring: even all round, drips hanging off its lower half; shine: a highlight running round it."""
    def f(s, h, d):
        m = Mask()
        band(m, (RX, RY), RW, RH, -90, 270, w, taper='none')
        for k in range(drips): drip(m, RX - 4 + k * 4, RY + RH - 1, 2 + (k + seed) % 3 * 2 + (3 if fade_out else 0), 0.9)
        if fade_out:
            for k in range(4): drop(m, RX - 8 + k * 6, RY + RH + 5 + k % 2 * 4, 1.0, 0, 1)
        shade(s, m)
        if shine is not None:
            for da in (-8, 0, 8):
                x, y = on_ring(shine + da, 1.05); put(s, round(x), round(y), 'W')
    return f


def collapse(s, h, d):
    """Nothing came: the ring falls apart into drops."""
    m = Mask()
    for k in range(9):
        x, y = on_ring(k * 40 - 90); drop(m, x, y + 6 + k % 3 * 2, 1.0 + (k % 2) * 0.3, 0, 1)
    shade(s, m)


def caught(s, h, d):
    """Caught: the ring flares white round the point."""
    ward_ring(2.8, shine=180)(s, h, d)
    star(s, RX, RY, 12, 7)


def shockwave(s, k):
    """A shockwave going out from the ring: a two-pixel ellipse broken into dashes, white outside, steel inside."""
    for i in range(720):
        a = i / 2
        if a % 40 >= 30: continue
        for dr, c in ((0, 'W'), (1, 'S')):
            q = math.radians(a)
            put(s, round(RX + math.cos(q) * (RW * k - dr)), round(RY + math.sin(q) * (RH * k - dr)), c)


def thorns_out(r0, r1, w, shock=None, spent=False):
    """The ring bursts out into a crown of thorns, with a shockwave ring; spent: they break off into drops."""
    def f(s, h, d):
        m = Mask()
        for k in range(10):
            a = k * 36 + 10; p0, p1 = on_ring(a, r0), on_ring(a, r1)
            if not spent: stroke(m, p0, p1, w, 0.3)
            else: drop(m, p1[0], p1[1] + 3, 1.2, 0, 1)
        shade(s, m)
        if shock: shockwave(s, shock)
    return f


def at(P, dy=1, lean=0, reset=False, **kw):
    """A pose with the point on P."""
    ext, deg, L = aim(P, dy, lean, reset); return pose(dy, lean, deg, ext=ext, stance=st(5, -6), sword_len=L, **kw)


HOLD = dict(dy=1, lean=0)
DSPECIAL = [
    at(on_ring(-90), reset=True, fx=paint(-90)),                                                          # 1 the point touches down at the top
] + [
    at(on_ring(a), fx=paint(a, age=k), flare=4 * (k % 2)) for k, a in enumerate(DRAW[1:], 1)              # 2-7 paints the ring round (counter)
] + [
    at((RX, RY), fx=ward_ring(seed=0, shine=-60)),                                                        # 8 the point goes to the centre: the ward (counter, key)
    at((RX, RY), fx=ward_ring(seed=1, shine=120)),                                                        # 9 nothing came yet
    at((RX, RY), fx=ward_ring(1.6, 2, fade_out=True)),                                                    # 10 it runs down
    pose(1, 0, 4, arm=(0, 0), stance=st(6, -6), fx=both(collapse, tipdrip(2))),                           # 11 it falls apart
    at((RX, RY), fx=caught),                                                                              # 12 caught (key)
    at((RX + 4, RY), dy=2, lean=2, flare=18, tail=1, fx=thorns_out(1.0, 1.7, 2.2, shock=1.3)),            # 13 the ring bursts (hit)
    at((RX + 6, RY), dy=2, lean=2, flare=20, tail=1, fx=thorns_out(1.0, 2.3, 2.4, shock=1.8)),            # 14 full (hit, key)
    at((RX + 6, RY), dy=2, lean=2, flare=12, fx=thorns_out(1.5, 2.7, 1.8, shock=2.3)),                    # 15
    pose(2, 1, 2, arm=(1, 0), stance=st(7, -7), fx=thorns_out(1.2, 1.7, 1, spent=True)),                  # 16 they break into drops
    pose(1, 0, 2, arm=(0, 0), stance=st(6, -6), fx=tipdrip(2)),                                           # 17
    pose(1, 0, 0, arm=(0, 0), stance=st(6, -6)),                                                          # 18 back to guard
]

LAYERS = ['cape', 'leg-far', 'torso', 'ponytail', 'leg-near', 'head', 'sword', 'arm-near']


def layer_map(fr):
    m = {l: blank() for l in LAYERS}
    m['cape'], m['leg-far'], m['torso'], m['ponytail'], m['head'] = fr['cape'], fr['legs'], fr['torso'], fr['ponytail'], fr['head']
    o = fr['_order']
    if o.index('arm') < o.index('head'):
        ln = blank(); ln.alpha_composite(fr['sword']); ln.alpha_composite(fr['arm']); m['leg-near'] = ln
    elif o.index('sword') < o.index('cape'):
        cp = blank(); cp.alpha_composite(fr['sword']); cp.alpha_composite(fr['cape']); m['cape'] = cp; m['arm-near'] = fr['arm']
    else:
        m['sword'], m['arm-near'] = fr['sword'], fr['arm']
    return m


class small_canvas:
    """Point tiltkit's put() at a small canvas with no offset (projectile and effect sprites), then put it back."""
    def __init__(self, w, h): self.size = (w, h)
    def __enter__(self):
        self.saved = K.W, K.H, K.OX, K.OY; K.W, K.H = self.size; K.OX = K.OY = 0
    def __exit__(self, *a): K.W, K.H, K.OX, K.OY = self.saved


def projectile(name, size, streak, w, h, ox, oy):
    """The blood bolt in flight, 4 frames: a shaded teardrop head with a glint, two strands of tail twisting round
    each other, drops peeling off behind. Origin at the head (ox, oy)."""
    strip = Image.new('RGBA', (w * 4, h))
    with small_canvas(w, h):
        for f in range(4):
            im = Image.new('RGBA', (w, h)); m = Mask(); ph = f * math.pi / 2
            wob = math.sin(ph) * size * 0.5
            disc(m, ox, oy, size)
            curve(m, [(ox, oy), (ox - streak * 0.35, oy + wob * 0.3), (ox - streak * 0.7, oy - wob * 0.6), (ox - streak, oy + wob)], size * 0.95, 0.5)
            for k in range(3):
                drop(m, ox - size - streak - 2 - k * 4 - (f % 2) * 2, oy + ((k + f) % 3 - 1) * 2, 0.9, 1, 0)
            shade(im, m); glint(im, round(ox + size * 0.2), round(oy - size * 0.4), False)
            strip.alpha_composite(im, (f * w, 0))
    strip.save(f'{OUT}/{name}_strip4.png'); print(name, 'origin', (ox, oy))


def splash(name, w=48, h=48, ox=24, oy=24):
    """Blood-splash hit effect, 6 frames: a burst of streaks and drops out from the point of impact, then falling."""
    strip = Image.new('RGBA', (w * 6, h)); rnd = random.Random(11)
    rays = [(rnd.uniform(0, 360), rnd.uniform(0.8, 1.2)) for _ in range(9)]
    with small_canvas(w, h):
        for f in range(6):
            im = Image.new('RGBA', (w, h)); m = Mask(); t = (f + 1) / 6
            if f < 3: disc(m, ox, oy, 4.5 - f * 1.4)
            for a, sp in rays:
                q = math.radians(a); r = 4 + 17 * sp * t ** 0.7; fall = 6 * t * t
                x, y = ox + math.cos(q) * r, oy + math.sin(q) * r + fall
                if f < 2: stroke(m, (ox + math.cos(q) * r * 0.45, oy + math.sin(q) * r * 0.45), (x, y), 0.6, 1.6 - f * 0.3)
                elif f < 5: drop(m, x, y, 1.8 if f < 4 else 1.3, math.cos(q) * 0.5, 1)
                elif sp > 0.95: drop(m, x, y + 2, 1.2, 0, 1)
            shade(im, m)
            if f == 0: star(im, ox, oy, 8, 5)
            strip.alpha_composite(im, (f * w, 0))
    strip.save(f'{OUT}/{name}_strip6.png'); print(name, 'origin', (ox, oy))


if __name__ == '__main__':
    for name, frames in (('nspecial', NSPECIAL), ('fspecial', FSPECIAL), ('uspecial', USPECIAL), ('dspecial', DSPECIAL)):
        for n, fr in enumerate(frames):
            m = layer_map(fr); c = blank()
            for l in LAYERS:
                m[l].save(f'{OUT}/{name}{n + 1}_{l}.png'); c.alpha_composite(m[l])
            c.save(f'{OUT}/{name}{n + 1}.png')
            for l in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm', 'sword'): fr[l].save(f'{OUT}/raw/{name}{n + 1}_{l}.png')
            tx, ty, _, _ = tip_of(fr['_hand'], fr['_deg'], 26); hx, hy = fr['_hand']
            print(f'{name} {n + 1}: tip ({round((tx - 32) * 2)}, {round((ty - 51) * 2)})  hand ({round((hx - 32) * 2)}, {round((hy - 51) * 2)})')
        print(name, len(frames), 'frames')
    projectile('nspecial_proj', 2.8, 14, 52, 22, 42, 11)
    projectile('nspecial_proj_big', 4.2, 20, 66, 28, 54, 14)
    splash('blood_splash')
