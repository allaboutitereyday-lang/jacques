"""Special options: three takes on each special, three key poses each, for Isaiah to pick from before any in-betweens.
Blood and bat FX throughout (bloodfx.py, batfx.py). Canvas 160x120, origin (56,99), like the strongs.
usage: build_special_options.py <idle1_dir> <out_dir>"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import build_ground_options as G
from build_ground_options import (K, pose, st, CROUCH, LEAP, both, charge, tip, along, burst, big, lines, fade, GROUND,
                                  tipper_burst, geyser)
from bloodfx import Mask, disc, stroke, curve, band, drop, drip, spray, pool, shade
from tiltkit import comp, blank, put, glint
import batfx

# airborne legs (near, far)
TUCK = (('swing', 40, 100), ('swing', 25, 95))
DANGLE = (('swing', 10, 25), ('swing', -8, 30))
HOP = (('swing', 20, 60), ('swing', -10, 55))


def fxonly(draw, cape_draw=None):
    """A frame with no Jacques in it (he is bats or mist): every body layer blank, the effect on the sword layer."""
    fr = {k: blank() for k in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm', 'sword')}
    draw(fr['sword'])
    if cape_draw: cape_draw(fr['cape'])
    fr['_order'] = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']
    return fr


def post(fr, fn):
    fr['_post'] = fn; return fr


def compose(fr):
    im = comp(fr)
    if '_post' in fr: fr['_post'](im)
    return im


# ---- blood projectiles and ribbons ----

def crescent_proj(off, scale=1.0, trail=True):
    """NSpecial A (empowered): a crescent of blood flung off the point, flying forward."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); cx = tx + off
        band(m, (cx - 10 * scale, ty), 10 * scale, 15 * scale, -78, 78, 4.5 * scale, taper='both')
        if trail:
            for k, (dx, dy, r) in enumerate(((-6, -9, 1.2), (-10, 6, 1.0), (-15, -3, 0.9), (-3, 11, 0.8))):
                drop(m, cx + dx * scale, ty + dy * scale, r, 1, 0)
        shade(s, m)
    return f


def bolt(off, size, streak=10):
    """NSpecial B: a bolt of blood thrown off the blade: a heavy head with a streaming tail."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); a = math.radians(d); ux, uy = math.cos(a), math.sin(a)
        hx, hy = tx + ux * off, ty + uy * off
        stroke(m, (hx - ux * streak, hy - uy * streak), (hx, hy), 0.6, size); disc(m, hx + ux, hy + uy, size + 0.4)
        for k in range(3): drop(m, hx - ux * (streak + 3 + k * 4), hy - uy * (streak + 3 + k * 4) + (k % 2 * 2 - 1) * 2, 0.9, ux, uy)
        shade(s, m)
    return f


def bead(size):
    """Blood pooling into a big bead on the point while he winds up."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); disc(m, tx, ty + 1, size); drip(m, tx, ty + size, 3, 0.9)
        b = along(h, d, 0.6); drip(m, b[0], b[1] + 1, 2, 0.8)
        shade(s, m)
    return f


def drain(s, h, d):
    """NSpecial C: blood drawn out of the target and up the blade toward his hand, in a twisting ribbon."""
    m = Mask(); tx, ty = tip(h, d)
    pts = [(tx + 6 - (tx + 6 - h[0]) * i / 10, ty + math.sin(i * 1.2) * 3) for i in range(11)]
    curve(m, pts, 2.2, 0.8)
    disc(m, tx + 7, ty, 2.6)
    spray(m, tx + 8, ty, 0, 40, 6, 8, 51, 1.1)
    for k in range(3): drop(m, h[0] + 5 + k * 9, ty - 6 + k % 2 * 12, 1.0, -1, 0)
    shade(s, m)


def drink(s, h, d):
    """NSpecial C follow-through: the blade raised to his face, the drawn blood running down it."""
    m = Mask()
    for t in (0.35, 0.6, 0.85): b = along(h, d, t); drip(m, b[0] + 1, b[1], 3 + int(t * 4), 1.0)
    tx, ty = tip(h, d); disc(m, tx, ty, 1.5)
    shade(s, m)


def whip(length, amp, recoil=False):
    """FSpecial C: the blood on the blade lashes out as a whip; recoil coils it back toward him."""
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d)
        if not recoil:
            pts = [(tx + length * i / 14, ty + math.sin(i * 0.75) * amp * (i / 14)) for i in range(15)]
            curve(m, pts, 1.8, 0.8)
            ex, ey = pts[-1]; curve(m, [(ex, ey), (ex + 3, ey - 3), (ex + 1, ey - 6)], 1.4, 0.5)
            spray(m, ex, ey, 0, 50, 6, 9, 61, 1.1)
        else:
            pts = [(tx + 6 * math.cos(i * 0.6) + i * 1.5, ty - 6 * math.sin(i * 0.6)) for i in range(12)]
            curve(m, pts, 1.7, 0.7)
            for k in range(4): drop(m, tx + 6 + k * 5, ty + 4 + k % 2 * 3, 1.0, 1, 0.5)
        shade(s, m)
    return f


def mist(cx, cy, rx, ry, n, seed, rise=True):
    """USpecial A: Jacques as a cloud of blood: blobs and drops in an ellipse, streaming up (or settling)."""
    def f(img):
        m = Mask(); rnd = random.Random(seed)
        for k in range(n):
            a = rnd.uniform(0, math.tau); rr = rnd.uniform(0, 1) ** 0.6
            x, y = cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr
            if k % 3 == 0: disc(m, x, y, rnd.uniform(1.6, 3.0))
            else: drop(m, x, y, rnd.choice((0.9, 1.2)), rnd.uniform(-0.3, 0.3), -1 if rise else 1)
        shade(img, m)
    return f


def dissolve(amount, seed):
    """USpecial A start: the top of him breaks up into blood rising off his body."""
    def f(im):
        rnd = random.Random(seed); px = im.load(); W, H = im.size
        box = im.getbbox(); top, bot = box[1], box[3]
        m = Mask()
        for y in range(top, bot):
            p = amount * max(0.0, 1 - (y - top) / ((bot - top) * 0.75))
            for x in range(box[0], box[2]):
                if px[x, y][3] and rnd.random() < p:
                    px[x, y] = (0, 0, 0, 0)
                    if rnd.random() < 0.12: drop(m, x - K.OX + rnd.randint(-1, 1), y - K.OY - rnd.randint(3, 9), 1.0, 0, -1)
        shade(im, m)
    return f


def helix(cx, y0, y1, amp, turns, front):
    """USpecial C: a ribbon of blood spiralling up round him; front half over him, back half behind."""
    def build(img):
        m = Mask(); n = 60; seg = []
        for i in range(n + 1):
            t = i / n; ph = t * turns * math.tau
            p = (cx + math.sin(ph) * amp, y0 + (y1 - y0) * t)
            if (math.cos(ph) > 0) == front: seg.append((p, 1.0 + 1.4 * t))
            elif len(seg) > 1: curve(m, [q for q, _ in seg], seg[0][1], seg[-1][1]); seg = []
            else: seg = []
        if len(seg) > 1: curve(m, [q for q, _ in seg], seg[0][1], seg[-1][1])
        shade(img, m)
    return (lambda s, h, d: build(s)) if front else build


def parry_spark(s, h, d):
    """DSpecial A: the parry: a white flash where the blade catches the blow."""
    b = along(h, d, 0.55); x, y = round(b[0]) + 2, round(b[1])
    for ang in range(0, 360, 45):
        L = 7 if ang % 90 == 0 else 4; q = math.radians(ang)
        for r in range(2, L): put(s, round(x + math.cos(q) * r), round(y + math.sin(q) * r), 'W' if r < L - 1 else 'S')
    glint(s, x, y, True)


def ward(cx, cy, burst_out=False, w=2.6):
    """DSpecial C: a ring of blood drawn in the air in front of him; burst_out throws it out as spikes."""
    def f(s, h, d):
        m = Mask()
        if not burst_out:
            band(m, (cx, cy), 9, 16, 0, 360, w, taper='none')
            for k in range(4): drip(m, cx - 6 + k * 4, cy + 15, 2 + k % 2 * 3, 0.9)
        else:
            for k in range(10):
                a = math.radians(k * 36 + 10); stroke(m, (cx + math.cos(a) * 9, cy + math.sin(a) * 15), (cx + math.cos(a) * 22, cy + math.sin(a) * 30), 2.2, 0.3)
        shade(s, m)
    return f


def bats(center, spread, tick, stretch=(1.0, 1.0), seeds=batfx.SEEDS):
    return lambda s, h, d: batfx.swarm(s, center, spread, tick, seeds, stretch)


def def_options():
    return {
    'nspecial': [
        ('A  Saignée lunge', 'Charges coiled back as blood gathers on the blade, then a quick lunge. With 50 Bloodlust it flings a crescent of blood that flies on as a projectile (the kit\'s Saignée; Hornet, Undyne).', [
            pose(3, -3, -12, arm=(-6, -1), stance=st(4, -9), cape=(1, 0), fx=charge),
            pose(5, 4, 0, ext=0, stance=st(12, -11), flare=34, tail=1, fx=both(burst, crescent_proj(8))),
            pose(4, 3, 2, ext=2, stance=st(12, -11), flare=18, fx=crescent_proj(34, 0.85)),
        ]),
        ('B  Blood bolt', 'Cocks the blade over his shoulder while a bead of blood swells on the point, then whips it forward and the bead flies as a bolt; charging makes it bigger (Hornet\'s thrown needle, Lyn).', [
            pose(1, -2, -140, bent=(-120, -150), stance=st(5, -7), cape=(1, 0), fx=bead(2.6)),
            pose(3, 3, 2, ext=2, stance=st(10, -9), flare=26, tail=1, fx=both(lines, bolt(10, 2.8))),
            pose(3, 2, 4, ext=4, stance=st(10, -9), flare=12, fx=bolt(40, 2.4, 14)),
        ]),
        ('C  Drain', 'A short, quick stab; on a hit, blood is drawn out of the target and up the blade in a ribbon, feeding Bloodlust, and he raises the blade to his face as it runs down.', [
            pose(1, -1, -6, arm=(-3, 0), stance=st(5, -7)),
            pose(3, 3, 0, ext=0, stance=st(10, -9), flare=20, tail=1, fx=drain),
            pose(1, 0, -88, bent=(-30, -100), stance=st(6, -6), fx=drink),
        ]),
    ],
    'fspecial': [
        ('A  Balestra', 'The fencer\'s hop forward, both feet leaving the floor, then landing straight into a lunge; tipper on the point. Once in the air (the kit\'s Balestra; Lyn, Roy).', [
            pose(-4, 0, -6, arm=(-4, 0), stance=HOP, cape=(1, 1), flare=16),
            pose(5, 5, 0, ext=0, stance=st(13, -12), flare=36, tail=2, fx=burst, spark=(2, 0, True)),
            pose(4, 3, 2, ext=2, stance=st(13, -12), flare=18, fx=fade),
        ]),
        ('B  Bat lunge', 'Bursts into bats that streak forward, then re-forms mid-thrust at the front of the swarm (the dodges\' bats; Dracula).', [
            pose(3, 1, -8, arm=(-4, -1), stance=CROUCH, flare=14, fx=bats((24, 26), 0.45, 0, seeds=batfx.SEEDS[:3])),
            fxonly(lambda s: batfx.swarm(s, (52, 28), 0.85, 1, stretch=(2.0, 0.55))),
            pose(4, 5, 0, ext=0, stance=st(12, -11), flare=34, tail=1, fx=both(burst, bats((18, 28), 0.5, 2, seeds=batfx.SEEDS[3:6])), spark=(2, 0, True)),
        ]),
        ('C  Blood whip', 'The blood on the blade lashes out as a long whip, catching from a distance, then coils back (a vampire\'s reach; Toon Link\'s hookshot range).', [
            pose(2, -2, -130, bent=(-120, -150), stance=st(5, -8), cape=(1, 0), fx=bead(2.0)),
            pose(3, 4, 0, ext=0, stance=st(11, -10), flare=28, tail=1, fx=whip(56, 5)),
            pose(3, 2, 6, ext=6, stance=st(10, -9), flare=14, fx=whip(0, 0, True)),
        ]),
    ],
    'uspecial': [
        ('A  Sanguine mist', 'He dissolves into a cloud of blood, drifts in the chosen direction, and re-forms with a rising cut (the kit\'s Sanguine Mist; Dracula\'s dissolve).', [
            post(pose(-6, 0, -40, bent=(-60, -100), stance=TUCK), dissolve(0.55, 3)),
            fxonly(mist(33, 4, 14, 20, 34, 7)),
            pose(-10, 0, -80, ext=-75, stance=DANGLE, cape=(0, 1), tail=2, fx=both(G.arc((36, 18), 28, 40, -80, 5), lambda s, h, d: mist(33, 50, 16, 6, 14, 9, False)(s))),
        ]),
        ('B  Bat ascent', 'Bursts into a column of bats that flies up, and re-forms at the top in a rising thrust (the dodges\' bats; Dracula, Meta Knight).', [
            pose(3, 0, -30, arm=(0, -3), stance=CROUCH, fx=bats((32, 18), 0.4, 0, seeds=batfx.SEEDS[:3])),
            fxonly(lambda s: batfx.swarm(s, (33, 4), 0.85, 1, stretch=(0.55, 2.0))),
            pose(-10, 0, -90, ext=-88, stance=DANGLE, cape=(0, 1), tail=2, fx=both(burst, bats((32, 52), 0.55, 2, seeds=batfx.SEEDS[4:7])), spark=(0, -2, True)),
        ]),
        ('C  Crimson corkscrew', 'A rising thrust that spins straight up, a ribbon of blood spiralling round him; the point leads (Lyn, Roy).', [
            pose(3, 0, -60, bent=(-40, -100), stance=CROUCH, fx=charge),
            pose(-8, 0, -90, ext=-88, stance=DANGLE, tail=2, fx=both(helix(33, 52, -8, 12, 2.2, True), burst), cape_fx=helix(33, 52, -8, 12, 2.2, False), spark=(0, -2, True)),
            pose(-12, 0, -90, ext=-86, stance=DANGLE, tail=1, fx=geyser(12)),
        ]),
    ],
    'dspecial': [
        ('A  Parade', 'The fencer\'s parry: guard up, blade across his body. If struck, the blade catches the blow in a flash and he ripostes with a guaranteed tipper (the kit\'s Parade; Roy, Vergil).', [
            pose(1, -1, -80, bent=(-10, -95), stance=st(5, -6)),
            pose(1, -2, -60, bent=(-30, -100), stance=st(4, -7), fx=parry_spark),
            pose(5, 5, 0, ext=0, stance=st(13, -12), flare=36, tail=2, fx=tipper_burst(10)),
        ]),
        ('B  Cape veil', 'Raises the cape across his face. If struck, he bursts into bats behind the cape and re-forms stabbing through it (Dracula).', [
            pose(1, -1, 160, arm=(-7, 1), stance=st(5, -6), flare=-110, cape_front=True),
            pose(1, -1, 160, arm=(-7, 1), stance=st(5, -6), flare=-80, cape_front=True, fx=bats((34, 26), 0.75, 1)),
            pose(4, 5, 0, ext=0, stance=st(12, -11), flare=40, tail=1, fx=both(burst, bats((14, 24), 0.5, 2, seeds=batfx.SEEDS[:3])), spark=(2, 0, True)),
        ]),
        ('C  Blood ward', 'Draws a ring of blood in the air in front of him; a blow into the ring is caught, and the ring bursts out into thorns.', [
            pose(1, 0, -30, ext=-30, stance=st(5, -6), fx=lambda s, h, d: (lambda m: (band(m, (62, 26), 9, 16, -90, 120, 2.4, taper='tail'), shade(s, m)))(Mask())),
            pose(1, -1, 10, arm=(-1, 1), stance=st(5, -6), fx=ward(62, 26)),
            pose(2, 2, 0, ext=0, stance=st(8, -8), flare=18, fx=ward(62, 26, True)),
        ]),
    ],
    }


if __name__ == '__main__':
    K.IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
    for move, opts in def_options().items():
        for o, (_, _, frames) in enumerate(opts):
            for k, fr in enumerate(frames):
                compose(fr).save(f'{OUT}/{move}_{"ABC"[o]}{k + 1}.png')
    print('ok')
