"""Does every NSpecial chain connect? Simulates all 27 routes (1 -> 2U/2F/2D -> 3U/3F/3D -> 4U/4F/4D) from the hitboxes
and windows in scripts/attacks/nspecial.gml, using RoA's knockback and hitstun formulas:
  knockback = BKB + KBS * percent * 0.12 * kb_adj
  hitstun   = (BKB * 4 * ((kb_adj - 1) * 0.6 + 1) + percent * 0.12 * KBS * 4 * 0.65 * kb_adj) * hitstun_multiplier
The target is a 36x64 box. It flies with hitstun_grav 0.5 and loses 0.04 hsp a frame in the air. DI turns the angle up to 18 degrees.
Jacques moves by his windows' HSPEED (ground friction 0.45 / air 0.04) and in the air falls at most 2 a frame
(attack_update.gml; 0.5 once a swing has hit). Worst case: every hit lands on its first active frame, so the next swing is
as far away as it can be. A link holds when the target is still in hitstun and overlaps the next swing's hitbox while it is out.
usage: sim_nspecial.py [--air] [--verbose]"""
import os, sys, math, itertools
sys.path.insert(0, os.path.dirname(__file__))
from framedata import parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
win, hb, att = parse(os.path.join(ROOT, 'scripts', 'attacks', 'nspecial.gml'))
HIT = {'1': 2, '2U': 5, '2F': 8, '2D': 11, '3U': 14, '3F': 17, '3D': 20, '4U': 23, '4F': 26, '4D': 29}
HW, HH = 18, 32                                   # target half-width, half-height (game px)
AIR = '--air' in sys.argv; VERB = '--verbose' in sys.argv


def boxes(w, frame=None):
    out = []
    for n, h in hb.items():
        if not isinstance(n, int) or h.get('HG_WINDOW') != w: continue
        f0 = h.get('HG_WINDOW_CREATION_FRAME', 0)
        if frame is not None and not (f0 <= frame < f0 + h.get('HG_LIFETIME', 1)): continue
        out.append(h)
    return sorted(out, key=lambda h: -h.get('HG_PRIORITY', 0))


def touching(h, ax, ay, tx, ty):
    x, y = ax + h['HG_HITBOX_X'], ay + h['HG_HITBOX_Y']
    return abs(tx - x) < h['HG_WIDTH'] / 2 + HW and abs(ty - y) < h['HG_HEIGHT'] / 2 + HH


def hsp_of(w):
    ww = win.get(w, {})
    return ww.get('AG_WINDOW_HSPEED', 0) if ww.get('AG_WINDOW_HSPEED_TYPE') else None


def run(route, pct, adj, di, d0):
    """Returns (hits landed, note). The target starts on the ground (or level with him in the air) d0 px in front."""
    ax, ay, avx, avy = 0.0, 0.0, 0.0, 0.0
    tx, ty, tvx, tvy, stun = d0, -HH, 0.0, 0.0, 0
    landed = 0
    for k, sw in enumerate(route):
        w = HIT[sw]
        # frames from the previous hit (or the start) to this swing's first active frame
        if k == 0: steps = [(1, 6)]                      # window 1: 6 frames of startup
        else: steps = [(None, 2), (None, 4), (w - 1, win[w - 1]['AG_WINDOW_LENGTH'])]   # rest of active, ending to chain, startup
        life = max(h.get('HG_WINDOW_CREATION_FRAME', 0) + h.get('HG_LIFETIME', 1) for h in boxes(w))
        hit = None
        for wnum, n in steps:
            if wnum and hsp_of(wnum) is not None: avx = hsp_of(wnum)
            for _ in range(n):
                ax, ay, avx, avy = move_attacker(ax, ay, avx, avy, landed)
                tx, ty, tvx, tvy, stun = move_target(tx, ty, tvx, tvy, stun)
        if k > 0 and stun <= 0: return landed, f'{sw}: hitstun ran out before it came out (target at {tx - ax:+.0f},{ty - ay:+.0f} from him)'
        for f in range(life):
            live = boxes(w, f)
            hit = next((h for h in live if touching(h, ax, ay, tx, ty)), None)
            if hit: break
            ax, ay, avx, avy = move_attacker(ax, ay, avx, avy, landed)
            tx, ty, tvx, tvy, stun = move_target(tx, ty, tvx, tvy, stun)
            if k > 0 and stun <= 0: return landed, f'{sw}: hitstun ran out while it was out (target at {tx - ax:+.0f},{ty - ay:+.0f} from him)'
        if not hit: return landed, f'{sw}: missed (target at {tx - ax:+.0f},{ty - ay:+.0f} from him)'
        landed += 1; pct += hit['HG_DAMAGE']
        bkb, kbs, ang = hit['HG_BASE_KNOCKBACK'], hit['HG_KNOCKBACK_SCALING'], hit['HG_ANGLE']
        mult = hit.get('HG_HITSTUN_MULTIPLIER', 1) or 1
        dimul = hit.get('HG_DRIFT_MULTIPLIER', 1)
        a = math.radians(ang + di * dimul)
        kb = bkb + kbs * pct * 0.12 * adj
        tvx, tvy = kb * math.cos(a), -kb * math.sin(a)
        stun = (bkb * 4 * ((adj - 1) * 0.6 + 1) + pct * 0.12 * kbs * 4 * 0.65 * adj) * mult
        # the hit happens this frame; the next swing's timing counts from here (steps above)
    return landed, 'all'


def move_attacker(ax, ay, avx, avy, landed):
    ax += avx
    if AIR:
        avx = math.copysign(max(0, abs(avx) - 0.04), avx) * 0.9      # attack_update damps it in the air
        avy = min(avy + 0.5, 0.5 if landed else 2); ay += avy
    else:
        avx = math.copysign(max(0, abs(avx) - 0.45), avx)
    return ax, ay, avx, avy


def move_target(tx, ty, tvx, tvy, stun):
    tx += tvx; ty += tvy; tvy += 0.5
    tvx = math.copysign(max(0, abs(tvx) - 0.04), tvx)
    if not AIR and ty > -HH: ty, tvy = -HH, 0          # on the floor
    return tx, ty, tvx, tvy, stun - 1


ROUTES = [('1', a, b, c) for a in ('2U', '2F', '2D') for b in ('3U', '3F', '3D') for c in ('4U', '4F', '4D')]
if __name__ == '__main__':
    pcts = range(0, 101, 10)
    print(('air' if AIR else 'ground') + ': routes that connect fully, by percent (out of 27 routes x 3 weights x 3 DI x spacings)')
    fails = {}
    for pct in pcts:
        ok = tot = 0
        for r in ROUTES:
            for adj, di, d0 in itertools.product((0.9, 1.0, 1.2), (-18, 0, 18), (50, 70, 90)):
                n, why = run(r, pct, adj, di, d0)
                if n == 0: continue                     # hit 1 never landed from that spacing: not a chain question
                tot += 1; ok += (n == 4)
                if n < 4: fails.setdefault(pct, []).append(('-'.join(r), adj, di, d0, why))
        print(f'  {pct:3}%: {ok}/{tot}')
    if VERB:
        for pct in pcts:
            for f in fails.get(pct, [])[:12]: print(pct, f)
    else:
        import collections
        c = collections.Counter(f[4].split(':')[0] + ':' + f[4].split(':')[1].split('(')[0] for p in pcts if p <= 80 for f in fails.get(p, []))
        for k, v in c.most_common(12): print('  ', v, k)
