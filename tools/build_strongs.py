"""Strongs per docs/boards/*strong_options.png (Isaiah's picks): fstrong C blood lance, ustrong A crimson geyser,
dstrong C blood thorns. Canvas 160x120, origin (56,99). Frames 2-3 of each are the charge loop (animation.gml plays
them while the strong is held). Writes per-layer PNGs named for the Aseprite layers, raw builder layers (for hurtboxes),
a composite per frame, and prints each frame's blade tip in game pixels from the origin (for hitboxes).
usage: build_strongs.py <idle1_dir> <out_dir>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import build_ground_options as G           # sets the 160x120 canvas and holds the blood FX
from build_ground_options import (K, pose, stab, st, CROUCH, both, charge, lance, lance_after, geyser, rain, thorns,
                                  fade, burst, Mask, drip, shade, tip)
from tiltkit import tip_of, blank
K.IDLE, OUT = sys.argv[1:3]; os.makedirs(f'{OUT}/raw', exist_ok=True)

ch = lambda phase: (lambda s, h, d: charge(s, h, d, phase))


def tipdrip(n):
    def f(s, h, d):
        m = Mask(); tx, ty = tip(h, d); drip(m, tx, ty + 1, n, 1.0); shade(s, m)
    return f


FSTRONG = [
    pose(1, -1, -6, arm=(-3, 0), stance=st(5, -7)),                                                  # 1 ready
    pose(2, -2, -10, arm=(-5, -1), stance=st(4, -8), cape=(1, 0)),                                   # 2 coiling
    pose(3, -3, -12, arm=(-6, -1), stance=st(4, -9), cape=(1, 0), fx=ch(0)),                         # 3 charge (key)
    pose(3, -3, -12, arm=(-6, -1), stance=st(4, -9), cape=(1, 0), fx=ch(1)),                         # 4 charge, a beat later
    pose(4, 1, -4, arm=(-1, 0), stance=st(9, -11), flare=20, tail=1, fx=fade),                       # 5 release
    pose(6, 5, 0, ext=0, stance=st(14, -13), flare=40, tail=2, fx=lance(36)),                        # 6 lunge: the lance (hit, key)
    pose(6, 5, 0, ext=0, stance=st(14, -13), flare=34, tail=2, fx=lance(36, 8)),                     # 7 the lance flies on (hit)
    pose(5, 4, 2, ext=2, stance=st(14, -13), flare=20, tail=1, fx=lance_after(30)),                  # 8 it breaks into beads (key)
    pose(5, 3, 3, arm=(2, 0), stance=st(12, -11), flare=12, fx=tipdrip(4)),                          # 9 recover
    pose(3, 1, 2, arm=(1, 0), stance=st(9, -8), flare=6, fx=tipdrip(2)),                             # 10
    pose(1, 0, 0, arm=(0, 0), stance=st(6, -6)),                                                     # 11 back to guard
]

USTRONG = [
    pose(1, 0, -50, bent=(-40, -100), stance=st(6, -6)),                                             # 1 blade comes up
    pose(3, 0, -90, bent=(-20, -110), stance=CROUCH, fx=ch(0)),                                      # 2 salute charge (key)
    pose(3, 0, -90, bent=(-20, -110), stance=CROUCH, fx=ch(1)),                                      # 3 charge, a beat later
    pose(0, 0, -90, ext=-70, stance=st(5, -5), cape=(0, 1), tail=1, fx=burst),                       # 4 rising thrust
    pose(-2, 0, -90, ext=-88, stance=st(5, -5), cape=(0, 1), tail=2, fx=geyser(22)),                 # 5 geyser (hit, key)
    pose(-2, 0, -90, ext=-88, stance=st(5, -5), cape=(0, 1), tail=2, fx=geyser(28)),                 # 6 geyser at full height (hit)
    pose(-1, 0, -90, ext=-86, stance=st(5, -5), tail=1, fx=rain),                                    # 7 rains down (key)
    pose(0, 0, -75, bent=(-55, -100), stance=st(5, -5), fx=tipdrip(3)),                              # 8 lowering
    pose(1, 0, -40, bent=(-40, -90), stance=st(6, -6)),                                              # 9
    pose(1, 0, -10, arm=(0, -2), stance=st(6, -6)),                                                  # 10 back to guard
]

DSTRONG = [
    pose(1, 0, -40, bent=(-60, -100), stance=st(6, -6)),                                             # 1 blade up
    pose(2, 0, -95, bent=(-100, -60), stance=CROUCH, fx=ch(0)),                                      # 2 charge (key)
    pose(2, 0, -95, bent=(-100, -60), stance=CROUCH, fx=ch(1)),                                      # 3 charge, a beat later
    stab(dy=5, lean=1, deg=90, ext=80, stance=st(9, -9), flare=6, fx=G.thorns(1, (5, 3, 2)), cape_fx=G.thorns(-1, (5, 3, 2))),     # 4 stab: pool spreads
    stab(dy=7, lean=1, deg=90, ext=88, stance=st(10, -10), flare=10, tail=1, fx=thorns(1, (13, 9, 6)), cape_fx=thorns(-1, (13, 9, 6))),   # 5 thorns rising (hit)
    stab(dy=7, lean=1, deg=90, ext=88, stance=st(10, -10), flare=10, tail=1, fx=thorns(1, (20, 14, 9)), cape_fx=thorns(-1, (20, 14, 9))),  # 6 full (hit, key)
    stab(dy=7, lean=1, deg=90, ext=88, stance=st(10, -10), fx=thorns(1, (20, 14, 9), True), cape_fx=thorns(-1, (20, 14, 9), True)),       # 7 thorns collapse (key)
    stab(dy=6, lean=1, deg=90, ext=80, stance=st(9, -9), fx=thorns(1, (8, 5, 3), True), cape_fx=thorns(-1, (8, 5, 3), True)),             # 8 pulling the blade out
    pose(2, 0, 30, arm=(0, 2), stance=st(8, -8), fx=tipdrip(3)),                                     # 9
    pose(1, 0, 10, arm=(0, 1), stance=st(6, -6)),                                                    # 10 back to guard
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


for name, frames in (('fstrong', FSTRONG), ('ustrong', USTRONG), ('dstrong', DSTRONG)):
    for n, fr in enumerate(frames):
        m = layer_map(fr); c = blank()
        for l in LAYERS:
            m[l].save(f'{OUT}/{name}{n + 1}_{l}.png'); c.alpha_composite(m[l])
        c.save(f'{OUT}/{name}{n + 1}.png')
        for l in ('cape', 'legs', 'torso', 'ponytail', 'head', 'arm', 'sword'): fr[l].save(f'{OUT}/raw/{name}{n + 1}_{l}.png')
        tx, ty, _, _ = tip_of(fr['_hand'], fr['_deg'], 26); hx, hy = fr['_hand']
        print(f'{name} {n + 1}: tip ({round((tx - 32) * 2)}, {round((ty - 51) * 2)})  hand ({round((hx - 32) * 2)}, {round((hy - 51) * 2)})')
    print(name, len(frames), 'frames')
