"""Specials per docs/boards/*special_options.png (Isaiah's picks): NSpecial B blood bolt, FSpecial C blood whip,
USpecial C crimson corkscrew, DSpecial C blood ward. Canvas 160x120, origin (56,99), like the strongs. Writes per-layer
PNGs named for the Aseprite layers, raw builder layers (for hurtboxes), a composite per frame, the blood bolt
projectile strips, and prints each frame's blade tip in game pixels from the origin (for hitboxes).
usage: build_specials.py <idle1_dir> <out_dir>"""
import sys, os, math
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import build_ground_options as G           # sets the 160x120 canvas and holds the blood FX
from build_ground_options import K, pose, st, CROUCH, both, charge, geyser, lines, fade, burst, tip, along
from build_special_options import bead, bolt, whip, DANGLE, TUCK
from bloodfx import Mask, disc, stroke, curve, band, drop, drip, spray, shade
from tiltkit import tip_of, blank, put, glint
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(f'{OUT}/raw', exist_ok=True)

ch = lambda phase: (lambda s, h, d: charge(s, h, d, phase))


def tipdrip(n):
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); drip(m, tx, ty + 1, n, 1.0); shade(s, m)
    return f


# ---- NSpecial: blood bolt ----
NSPECIAL = [
    pose(1, 0, -60, bent=(-60, -110), stance=st(5, -7)),                                             # 1 blade comes up
    pose(1, -2, -140, bent=(-120, -150), stance=st(5, -7), cape=(1, 0), fx=bead(1.6)),               # 2 over the shoulder (key)
    pose(1, -2, -140, bent=(-120, -150), stance=st(5, -7), cape=(1, 0), fx=both(ch(0), bead(2.4))),  # 3 charge: the bead swells
    pose(1, -2, -140, bent=(-120, -150), stance=st(5, -7), cape=(1, 0), fx=both(ch(1), bead(2.8))),  # 4 charge, a beat later
    pose(2, 1, -40, ext=-40, stance=st(8, -8), flare=14, fx=lines),                                  # 5 whips forward
    pose(3, 3, 2, ext=2, stance=st(10, -9), flare=26, tail=1, fx=both(lines, bolt(10, 2.8))),        # 6 the bolt leaves the point (key)
    pose(3, 2, 4, ext=4, stance=st(10, -9), flare=14, fx=fade),                                      # 7 (the projectile flies on)
    pose(3, 1, 4, arm=(1, 0), stance=st(9, -8), flare=6, fx=tipdrip(2)),                             # 8 recover
    pose(2, 0, 2, arm=(0, 0), stance=st(7, -7)),                                                     # 9
    pose(1, 0, 0, arm=(0, 0), stance=st(6, -6)),                                                     # 10 back to guard
]


# ---- FSpecial: blood whip ----
def lash(length, amp, ph, hook=False):
    """The whip of blood off the point: a wave that grows toward the end; hook curls the end at full reach."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d)
        pts = [(tx + length * i / 14, ty + math.sin(i * 0.75 + ph) * amp * (i / 14)) for i in range(15)]
        curve(m, pts, 1.9, 0.9)
        ex, ey = pts[-1]
        if hook:
            curve(m, [(ex, ey), (ex + 3, ey - 3), (ex + 1, ey - 6)], 1.4, 0.5); spray(m, ex, ey, 0, 50, 6, 9, 61, 1.1)
        else:
            drop(m, ex + 3, ey, 1.2, 1, 0)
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


FSPECIAL = [
    pose(1, 0, -60, bent=(-60, -110), stance=st(5, -7)),                                             # 1 blade comes up
    pose(2, -2, -130, bent=(-120, -150), stance=st(5, -8), cape=(1, 0), fx=bead(2.0)),               # 2 cocked, blood gathering (key)
    pose(2, -2, -130, bent=(-120, -150), stance=st(5, -8), cape=(1, 0), fx=bead(2.6)),               # 3
    pose(3, 2, -30, ext=-30, stance=st(9, -9), flare=16, fx=lines),                                  # 4 brings it down
    pose(3, 4, 0, ext=0, stance=st(11, -10), flare=28, tail=1, fx=lash(26, 4, 0)),                   # 5 the whip lashes out (hit)
    pose(3, 4, 0, ext=0, stance=st(11, -10), flare=28, tail=1, fx=lash(46, 5, 0.8, True)),           # 6 full reach (hit, key)
    pose(3, 4, 0, ext=0, stance=st(11, -10), flare=22, tail=1, fx=lash(46, 5, 1.6, True)),           # 7 (hit)
    pose(3, 3, 4, ext=4, stance=st(10, -9), flare=14, fx=coil(6, 12)),                               # 8 coils back (key)
    pose(3, 2, 4, arm=(1, 0), stance=st(9, -8), flare=8, fx=coil(3, 7)),                             # 9
    pose(2, 1, 2, arm=(0, 0), stance=st(8, -7), fx=tipdrip(3)),                                      # 10
    pose(1, 0, 0, arm=(0, 0), stance=st(6, -6)),                                                     # 11 back to guard
]


# ---- USpecial: crimson corkscrew ----
def helix(dy, ph, front, y_top=-8, amp=12, turns=2.2, cx=33):
    """A ribbon of blood spiralling up round him: front half over him, back half behind. ph turns it, so the frames spin."""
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
        shade(img, m)
    return (lambda s, h, d: build(s)) if front else build


def rise(ph, spark=None):
    return pose(-8, 0, -90, ext=-88, stance=DANGLE, tail=2, fx=both(helix(-8, ph, True), burst if spark else fade),
                cape_fx=helix(-8, ph, False), spark=spark)


USPECIAL = [
    pose(3, 0, -60, bent=(-40, -100), stance=CROUCH),                                                # 1 crouches, blade up
    pose(3, 0, -60, bent=(-40, -100), stance=CROUCH, fx=ch(0)),                                      # 2 blood gathers (key)
    pose(-4, 0, -90, ext=-80, stance=DANGLE, tail=1, fx=both(burst, helix(-4, 0, True, y_top=30)),
         cape_fx=helix(-4, 0, False, y_top=30)),                                                      # 3 launches (hit)
    rise(0, spark=(0, -2, True)),                                                                     # 4 the corkscrew (hits, key)
    rise(math.pi / 2),                                                                                # 5
    rise(math.pi),                                                                                    # 6
    rise(3 * math.pi / 2),                                                                            # 7
    pose(-12, 0, -90, ext=-86, stance=DANGLE, tail=1, fx=geyser(12)),                                 # 8 the point bursts (finisher, key)
    pose(-10, 0, -88, ext=-84, stance=DANGLE, fx=geyser(16)),                                         # 9
    pose(-4, 0, -50, bent=(-40, -100), stance=TUCK, fx=tipdrip(3)),                                   # 10 spent: into pratfall
]


# ---- DSpecial: blood ward ----
RX, RY = 62, 26   # the ring's centre (builder px)


def ring(a1, w=2.6, drips=4, seed=0, fade_out=False):
    """The ring of blood he draws in the air in front of him, drawn from the top round to a1 degrees."""
    def f(s, h, d):
        m = Mask()
        band(m, (RX, RY), 9, 16, -90, a1, w, taper='none' if a1 >= 270 else 'tail')
        if a1 >= 270:
            for k in range(drips): drip(m, RX - 6 + k * 4, RY + 15, 2 + (k + seed) % 3 * 2, 0.9)
        if fade_out:
            for k in range(4): drop(m, RX - 10 + k * 7, RY + 20 + k % 2 * 4, 1.0, 0, 1)
        shade(s, m)
    return f


def flash(s, h, d):
    """Caught: the ring flares white where the blow lands."""
    ring(360, 2.8)(s, h, d)
    x, y = RX - 9, RY
    for ang in range(0, 360, 45):
        L = 9 if ang % 90 == 0 else 5; q = math.radians(ang)
        for r in range(2, L): put(s, round(x + math.cos(q) * r), round(y + math.sin(q) * r), 'W' if r < L - 2 else 'S')
    glint(s, x, y, True)


def thorns_out(r0, r1, w, spent=False):
    """The ring bursts out into a crown of thorns; spent: they break off into drops."""
    def f(s, h, d):
        m = Mask()
        for k in range(10):
            a = math.radians(k * 36 + 10); ca, sa = math.cos(a), math.sin(a)
            p0 = (RX + ca * 9 * r0, RY + sa * 16 * r0); p1 = (RX + ca * 9 * r1, RY + sa * 16 * r1)
            if not spent: stroke(m, p0, p1, w, 0.3)
            else: drop(m, p1[0], p1[1] + 3, 1.2, 0, 1)
        shade(s, m)
    return f


GUARD = dict(arm=(-1, 1), stance=st(5, -6))
DSPECIAL = [
    pose(1, 0, -30, ext=-30, stance=st(5, -6), fx=ring(40, 2.4)),                                     # 1 the point draws the ring
    pose(1, 0, -10, ext=-10, stance=st(5, -6), fx=ring(200, 2.4)),                                    # 2
    pose(1, -1, 10, **GUARD, fx=ring(360, 2.6, seed=0)),                                              # 3 the ward (counter, key)
    pose(1, -1, 10, **GUARD, fx=ring(360, 2.6, seed=1)),                                              # 4 (counter)
    pose(1, -1, 10, **GUARD, fx=ring(360, 1.6, 2, fade_out=True)),                                    # 5 nothing came: it runs down
    pose(1, 0, 4, arm=(0, 0), stance=st(6, -6), fx=tipdrip(2)),                                       # 6
    pose(1, -1, 10, **GUARD, fx=flash),                                                               # 7 caught (key)
    pose(2, 2, 0, ext=0, stance=st(8, -8), flare=18, fx=thorns_out(1.0, 2.2, 2.2)),                   # 8 the ring bursts into thorns (hit, key)
    pose(2, 2, 0, ext=0, stance=st(8, -8), flare=12, fx=thorns_out(1.6, 2.6, 1.8)),                   # 9 (hit)
    pose(2, 1, 2, arm=(1, 0), stance=st(7, -7), fx=thorns_out(1.2, 1.7, 1, True)),                    # 10 they break into drops
    pose(1, 0, 0, arm=(0, 0), stance=st(6, -6)),                                                      # 11 back to guard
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


def projectile(name, size, streak, w=48, h=20, ox=38, oy=10):
    """The blood bolt in flight: 3 frames, its tail wobbling. Origin at the head (ox, oy)."""
    saved = K.W, K.H, K.OX, K.OY
    K.W, K.H, K.OX, K.OY = w, h, 0, 0
    strip = Image.new('RGBA', (w * 3, h))
    for f in range(3):
        im = Image.new('RGBA', (w, h)); m = Mask()
        stroke(m, (ox - streak, oy + (f - 1)), (ox, oy), 0.6, size); disc(m, ox + 1, oy, size + 0.4)
        for k in range(3):
            drop(m, ox - streak - 3 - k * 4, oy + ((k + f) % 3 - 1) * 2, 0.9, 1, 0)
        shade(im, m); strip.alpha_composite(im, (f * w, 0))
    K.W, K.H, K.OX, K.OY = saved
    strip.save(f'{OUT}/{name}_strip3.png'); print(name, 'origin', (ox, oy))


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
    projectile('nspecial_proj', 2.2, 12)
    projectile('nspecial_proj_big', 3.4, 16, w=56, h=24, ox=44, oy=12)
