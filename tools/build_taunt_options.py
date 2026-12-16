"""Taunt options: three takes, three key poses each, for Isaiah to pick from before any in-betweens. Canvas 160x120,
origin (56,99), like the strongs and specials; blood and bats from bloodfx.py and batfx.py.
usage: build_taunt_options.py <idle1_dir> <out_dir>"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import build_ground_options as G
from build_ground_options import K, pose, st, both, tip, along
from bloodfx import Mask, disc, drip, drop, shade
from tiltkit import put, glint, crescent, comp
import batfx

EYE, MOUTH = (37, 17), (36, 20)     # the red eye and lip pixels on the head layer (builder px, before the pose shifts it)


def blade_blood(s, h, d):
    """The blood still on the blade: a smear along it and a drip off the edge."""
    m = Mask()
    for t in (0.45, 0.6, 0.75): b = along(h, d, t); disc(m, b[0], b[1], 1.0)
    b = along(h, d, 0.6); drip(m, b[0] + 1, b[1] + 1, 3, 0.9)
    shade(s, m)


def tongue(dy=0, lean=0):
    """Licking the blade: a red tongue from the lip out to the flat of the blade."""
    def f(s, h, d):
        x, y = MOUTH[0] + lean + 2, MOUTH[1] + dy
        a = math.radians(d); ux, uy = math.cos(a), math.sin(a)
        bx = h[0] + ux * ((y - h[1]) / uy) if abs(uy) > 0.1 else h[0]      # where the blade crosses the mouth's row
        n = max(2, round(bx) - x)
        for k in range(n): put(s, x + k, y, 'R' if k == n - 1 else 'r')
        put(s, x + n - 1, y - 1, 'R'); put(s, x + 1, y + 1, 'X')
        m = Mask(); b = along(h, d, 0.35); drip(m, b[0] + 1, b[1] + 1, 5, 1.0); shade(s, m)
    return f


def eye_flare(dy=0, lean=0):
    """The eye flares red, the glow streaking off forward; a drop sits at the corner of his mouth; blood mist
    rises round him, clear of his body."""
    def f(s, h, d):
        ex, ey = EYE[0] + lean, EYE[1] + dy
        put(s, ex, ey, 'R'); put(s, ex + 1, ey, 'R')
        for k, c in enumerate('RRrX'): put(s, ex + 3 + k, ey - 1 - k // 2, c)     # the glow streaks off forward, past his face
        m = Mask(); drip(m, MOUTH[0] + lean + 1, MOUTH[1] + dy + 1, 2, 0.8)
        for k, a in enumerate((-160, -120, -60, -20, 200)):
            q = math.radians(a); drop(m, 32 + math.cos(q) * 22, 26 + dy + math.sin(q) * 20, 1.0 + (k % 2) * 0.3, 0, -1)
        shade(s, m)
    return f


def salute_glint(s, h, d):
    tx, ty = tip(h, d); glint(s, round(tx), round(ty) - 1, True)
    b = along(h, d, 0.5); put(s, round(b[0]) + 1, round(b[1]), 'W')


def sweep(s, h, d):
    """The salute's sweep: the point cuts down and out, a white smear behind it."""
    crescent(s, (38, 27), 36, -90, d, 3)


def perched(s, h, d):
    """One bat stays behind, perched on the point."""
    tx, ty = tip(h, d); batfx.bat(s, round(tx) - 1, round(ty) - 4, 'down')


def options():
    return {'taunt': [
        ('A  Salut', 'The fencer\'s salute: blade raised straight up before his face, a glint running up it, then swept down and out to the side, and a small bow (Hornet, Lyn).', [
            pose(0, 0, -90, bent=(70, -85), stance=st(4, -5), fx=salute_glint),
            pose(1, 1, 38, ext=30, stance=st(6, -7), flare=10, fx=sweep),
            pose(3, 3, 28, ext=30, stance=st(6, -7), flare=24, tail=1, tilt=8),
        ]),
        ('B  A taste', 'Raises the blade to his face and licks the blood off the flat; his eye flares red and blood mist rises round him (a vampire\'s tell).', [
            pose(0, 0, -100, bent=(60, -60), stance=st(4, -5), fx=blade_blood),
            pose(0, 0, -100, bent=(60, -60), stance=st(4, -5), fx=both(blade_blood, tongue())),
            pose(1, 1, 30, arm=(1, 1), stance=st(5, -6), flare=12, fx=eye_flare(1, 1)),
        ]),
        ('C  Bat flourish', 'Sweeps the cape round in front of him, throws it open and bats burst out of it; one stays, perched on his point (Dracula; the dodges\' bats).', [
            pose(1, -1, 160, arm=(-7, 1), stance=st(5, -6), flare=-110, cape_front=True),
            pose(0, 1, 40, ext=30, stance=st(6, -6), flare=45, tail=2, fx=lambda s, h, d: batfx.swarm(s, (22, -2), 0.9, 1)),
            pose(1, 2, 0, ext=0, stance=st(7, -7), flare=14, tail=1, fx=both(perched, lambda s, h, d: batfx.swarm(s, (24, -4), 0.6, 2, batfx.SEEDS[:4]))),
        ]),
    ]}


if __name__ == '__main__':
    K.IDLE, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
    for move, opts in options().items():
        for o, (_, _, frames) in enumerate(opts):
            for k, fr in enumerate(frames):
                comp(fr).save(f'{OUT}/{move}_{"ABC"[o]}{k + 1}.png')
    print('ok')
