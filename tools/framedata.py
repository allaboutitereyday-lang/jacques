"""Frame data and hitboxes from a character's scripts/attacks/*.gml (ours or any Workshop character's).
Understands plain numbers and the counter style Kiryu uses (window_num = 1; window_num ++). For each attack: startup
(first active frame), active frames, total length, endlag after the last hitbox ends, landing lag, whifflag windows, and
every hitbox. Branching moves (NSpecial combo, counters) report the straight run through their windows: read those by hand.
usage: framedata.py <attacks_dir> [--hitboxes] [--json out.json]"""
import os, re, sys, json

CALL = re.compile(r'set_(window|hitbox|attack)_value\s*\(\s*([^,]+),\s*([^,]+)(?:,\s*([^,]+))?,\s*(.+?)\)\s*;?\s*(?://.*)?$')
NUM = re.compile(r'set_num_hitboxes\s*\(\s*[^,]+,\s*(.+?)\)')


def ev(expr, env):
    e = expr.strip()
    for k, v in sorted(env.items(), key=lambda kv: -len(kv[0])):
        e = re.sub(rf'\b{k}\b', str(v), e)
    try:
        return eval(e, {'__builtins__': {}}, {})
    except Exception:
        return expr.strip()


def parse(path):
    env, win, hb, att = {}, {}, {}, {}
    for raw in open(path, encoding='utf-8', errors='replace'):
        line = raw.split('//')[0].strip() if not raw.strip().startswith('set_') else raw.strip()
        if not line: continue
        m = re.match(r'^(?:var\s+)?(\w+)\s*=\s*([^;]+);?$', line)
        if m and not line.startswith('set_'):
            v = ev(m.group(2), env)
            if isinstance(v, (int, float)): env[m.group(1)] = v
            continue
        m = re.match(r'^(\w+)\s*\+\+', line) or re.match(r'^\+\+\s*(\w+)', line)
        if m: env[m.group(1)] = env.get(m.group(1), 0) + 1; continue
        m = re.match(r'^(\w+)\s*\+=\s*([^;]+)', line)
        if m: env[m.group(1)] = env.get(m.group(1), 0) + ev(m.group(2), env); continue
        m = CALL.match(line)
        if not m: continue
        kind, _, a, b, val = m.groups()
        if kind == 'attack':
            att[a.strip()] = ev(b if val is None else val, env) if val is not None else ev(b, env)
            if val is not None: att[a.strip()] = ev(val, env)
            continue
        if b is None: continue
        n = ev(a, env)
        d = (win if kind == 'window' else hb).setdefault(n, {})
        d[b.strip()] = ev(val, env)
    return win, hb, att


def frames(path):
    win, hb, att = parse(path)
    nw = att.get('AG_NUM_WINDOWS', max([k for k in win if isinstance(k, int)] or [0]))
    if not isinstance(nw, int): nw = max(k for k in win if isinstance(k, int))
    L = {w: win.get(w, {}).get('AG_WINDOW_LENGTH', 0) for w in range(1, nw + 1)}
    L = {w: (v if isinstance(v, (int, float)) else 0) for w, v in L.items()}
    start = {}; t = 0
    for w in range(1, nw + 1): start[w] = t; t += L[w]
    total = t
    hits = []
    for n, h in sorted((k, v) for k, v in hb.items() if isinstance(k, int)):
        w = h.get('HG_WINDOW', 0)
        if h.get('HG_HITBOX_TYPE', 1) == 2 and not w: continue
        if not isinstance(w, int) or w not in start: continue
        f0 = start[w] + h.get('HG_WINDOW_CREATION_FRAME', 0) + 1
        life = h.get('HG_LIFETIME', 1)
        hits.append(dict(n=n, win=w, start=f0, end=f0 + life - 1, dmg=h.get('HG_DAMAGE'), ang=h.get('HG_ANGLE'),
                         bkb=h.get('HG_BASE_KNOCKBACK'), kbs=h.get('HG_KNOCKBACK_SCALING'),
                         x=h.get('HG_HITBOX_X'), y=h.get('HG_HITBOX_Y'), w=h.get('HG_WIDTH'), h=h.get('HG_HEIGHT'),
                         shape=h.get('HG_SHAPE', 0), group=h.get('HG_HITBOX_GROUP'), type=h.get('HG_HITBOX_TYPE', 1)))
    whiff = [w for w in range(1, nw + 1) if win.get(w, {}).get('AG_WINDOW_HAS_WHIFFLAG')]
    charge = att.get('AG_STRONG_CHARGE_WINDOW')
    return dict(total=total, windows=L, hits=hits, landing=att.get('AG_LANDING_LAG'), whiff=whiff, charge=charge,
                cancel={w: win[w].get('AG_WINDOW_CANCEL_TYPE') for w in win if isinstance(w, int) and win[w].get('AG_WINDOW_CANCEL_TYPE')})


ORDER = ['jab', 'ftilt', 'utilt', 'dtilt', 'dattack', 'nair', 'fair', 'bair', 'uair', 'dair', 'fstrong', 'ustrong', 'dstrong',
         'nspecial', 'fspecial', 'uspecial', 'dspecial']

if __name__ == '__main__':
    d = sys.argv[1]; out = {}
    names = [n for n in ORDER if os.path.exists(os.path.join(d, n + '.gml'))]
    print(f'{"move":9} {"start":>5} {"active":>9} {"total":>5} {"endlag":>6} {"land":>4} {"dmg":>9}  whiff')
    for n in names:
        try: f = frames(os.path.join(d, n + '.gml'))
        except Exception as e: print(n, 'parse error', e); continue
        out[n] = f; hs = [h for h in f['hits'] if h['type'] != 2] or f['hits']
        if not hs: print(f'{n:9} (no hitboxes)'); continue
        s = min(h['start'] for h in hs); e = max(h['end'] for h in hs)
        dm = [h['dmg'] for h in hs if isinstance(h['dmg'], (int, float))]
        print(f'{n:9} {s:>5} {str(s) + "-" + str(e):>9} {f["total"]:>5} {f["total"] - e:>6} {str(f["landing"] or ""):>4} '
              f'{(str(min(dm)) + "-" + str(max(dm))) if dm else "":>9}  {f["whiff"] or ""}{"  charge w" + str(f["charge"]) if f["charge"] else ""}')
        if '--hitboxes' in sys.argv:
            for h in hs:
                print(f'    #{h["n"]:<2} w{h["win"]} f{h["start"]}-{h["end"]} {h["dmg"]}% {h["ang"]}deg bkb {h["bkb"]} kbs {h["kbs"]} '
                      f'at ({h["x"]},{h["y"]}) {h["w"]}x{h["h"]} shape {h["shape"]} group {h["group"]}')
    if '--json' in sys.argv: json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, default=str)
