"""Blood blade (Isaiah's pick: B, soaked tip, docs/boards/bloodblade_options.png): a second copy of every strip that
shows the rapier, its outer half coated in blood with drips hanging off it. update.gml swaps these in while Bloodlust
runs (init.gml maps each sprite to its copy).

The blade is found in each finished frame by how jparts.sword draws it: a straight line of white edge (or the blood
mark on it), steel beside it and the outline beyond that, all on the same side. Swing smears, thrust streaks, darts and
stars have no outline, so they are left alone. The point is the end nearest the blood mark on the blade (else the end
farther from his body).

Writes sprites/<name>_bl_strip<n>.png, and the generated blocks in scripts/load.gml (offsets) and scripts/init.gml
(the list of names). usage: build_bloodblade.py [--sheet <png>]"""
import sys, os, re, glob, math
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from jparts import C

ROOT = os.path.join(os.path.dirname(__file__), '..')
SPR = os.path.join(ROOT, 'sprites')
SKIP = re.compile(r'(_hurt_strip|^blood_splash|^bloodlust_|^nspecial_proj|_bl_strip|^plat)')
KEY = {v: k for k, v in C.items()}
COAT_FROM = 0.45                      # how far out along the blade the coat starts (0 = hand, 1 = point)
DARK = ('A', 'm', 'l')               # the outline beside the steel, or his dark coat where the blade crosses it
DRIPS = ((0.55, 2), (0.72, 3), (0.9, 2))


def fit(pts):
    """Fit a straight line through the run, dropping the worst-off pixel until every one lies within 1.3 px of it
    (a stray white pixel on the guard, say). Returns the kept pixels ordered along the line, or [] if too few."""
    while len(pts) >= 6:
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        sxx = sum((p[0] - cx) ** 2 for p in pts); syy = sum((p[1] - cy) ** 2 for p in pts)
        sxy = sum((p[0] - cx) * (p[1] - cy) for p in pts)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy); ux, uy = math.cos(ang), math.sin(ang)
        dev = [abs((p[0] - cx) * uy - (p[1] - cy) * ux) for p in pts]
        worst = max(range(len(pts)), key=dev.__getitem__)
        if dev[worst] <= 1.3: return sorted(pts, key=lambda p: (p[0] - cx) * ux + (p[1] - cy) * uy)
        pts = pts[:worst] + pts[worst + 1:]
    return []


def coat_frame(im):
    """Coat every blade in one frame in place; returns how many blade pixels it found."""
    px = im.load(); w, h = im.size
    key = lambda x, y: KEY.get(px[x, y][:3]) if 0 <= x < w and 0 <= y < h and px[x, y][3] else None
    found = 0
    for o in ((0, 1), (1, 0)):
        pp = (o[1], o[0])                                     # along the side: steel and outline may sit a pixel off
        near = lambda x, y, k, c: any((key(x + k * o[0] + e * pp[0], y + k * o[1] + e * pp[1]) or '') in c for e in (-1, 0, 1))
        cand = {(x, y) for y in range(h) for x in range(w)
                if key(x, y) in ('W', 'r') and near(x, y, 1, ('S',)) and (near(x, y, 2, DARK) or near(x, y, 3, DARK))}
        while cand:                                           # each straight run of edge pixels is one blade
            seed = cand.pop(); comp = {seed}; todo = [seed]
            while todo:
                x, y = todo.pop()
                for dx in (-2, -1, 0, 1, 2):
                    for dy in (-2, -1, 0, 1, 2):
                        q = (x + dx, y + dy)
                        if q in cand: cand.discard(q); comp.add(q); todo.append(q)
            if len(comp) < 6: continue
            pts = fit(list(comp))
            if not pts: continue
            a, b = pts[0], pts[-1]; L = math.dist(a, b)
            if L < 8: continue
            marks = [p for p in pts if key(*p) == 'r']
            if marks:
                mx, my = sum(p[0] for p in marks) / len(marks), sum(p[1] for p in marks) / len(marks)
                tip_end = a if math.dist(a, (mx, my)) < math.dist(b, (mx, my)) else b
            else:
                body = [(x, y) for y in range(0, h, 2) for x in range(0, w, 2) if px[x, y][3]]
                cx, cy = sum(p[0] for p in body) / len(body), sum(p[1] for p in body) / len(body)
                tip_end = a if math.dist(a, (cx, cy)) > math.dist(b, (cx, cy)) else b
            base = b if tip_end == a else a
            ux, uy = (tip_end[0] - base[0]) / L, (tip_end[1] - base[1]) / L
            nx, ny = -uy, ux
            side = 1 if nx * o[0] + ny * o[1] > 0 else -1           # which way the steel lies from the edge
            # follow the blade on toward the point past anything crossing it (nair's ring): edge pixels with the
            # outline beyond, up to five pixels of interruption
            last, miss, k = tip_end, 0, 1
            if marks:                                           # the mark on the blade sits 5 px short of the point
                far = max((p[0] - base[0]) * ux + (p[1] - base[1]) * uy for p in marks) + 5
                if far > L: last = (round(base[0] + ux * far), round(base[1] + uy * far))
                k = 99
            while miss <= 5 and k < 20:
                q = (tip_end[0] + ux * k, tip_end[1] + uy * k)
                hit = any(key(round(q[0] + e * nx * side), round(q[1] + e * ny * side)) in ('W', 'r')
                          and near(round(q[0] + e * nx * side), round(q[1] + e * ny * side), 2, DARK) for e in (-1, 0, 1))
                if hit: last, miss = (round(q[0]), round(q[1])), 0
                else: miss += 1
                k += 1
            if last != tip_end:
                tip_end = last; L = math.dist(base, tip_end); a, b = base, tip_end
            t_of = lambda x, y: ((x - base[0]) * ux + (y - base[1]) * uy + 2) / (L + 2)
            found += len(pts)
            # the band along the blade: edge, steel and blood mark between the coat line and the point
            lo_x, hi_x = min(a[0], b[0]) - 3, max(a[0], b[0]) + 4
            lo_y, hi_y = min(a[1], b[1]) - 3, max(a[1], b[1]) + 4
            for y in range(max(0, lo_y), min(h, hi_y)):
                for x in range(max(0, lo_x), min(w, hi_x)):
                    k = key(x, y)
                    if k not in ('W', 'r', 'S'): continue
                    t = t_of(x, y); d = side * ((x - base[0]) * nx + (y - base[1]) * ny)
                    if t < COAT_FROM or t > (L + 2.4) / (L + 2) or not -1.0 <= d <= 2.2: continue
                    px[x, y] = C['R' if k == 'W' and t < 0.92 else ('r' if t < 0.8 else 'X')] + (255,)
            if uy < -0.6: continue                              # pointing up: the blood runs down the blade, no drips
            for t0, n in DRIPS:
                p = min(pts, key=lambda p: abs(t_of(*p) - t0))
                x, y = p[0], p[1] + 1
                while key(x, y) is not None and y < p[1] + 5: y += 1
                if key(x, y) is not None: continue
                for k in range(n):
                    if 0 <= y + k < h and not px[x, y + k][3]: px[x, y + k] = C['r' if k < n - 1 else 'X'] + (255,)
    return found


def main():
    made = []
    for f in sorted(glob.glob(os.path.join(SPR, '*_strip*.png'))):
        base = os.path.basename(f)
        if SKIP.search(base): continue
        name, n = re.match(r'(.+)_strip(\d+)\.png$', base).groups(); n = int(n)
        st = Image.open(f).convert('RGBA'); w = st.width // n; hits = 0
        for i in range(n):
            fr = st.crop((i * w, 0, i * w + w, st.height))
            if coat_frame(fr): hits += 1
            st.paste(fr, (i * w, 0))
        if hits:
            st.save(os.path.join(SPR, f'{name}_bl_strip{n}.png')); made.append(name)
        print(f'{name:16s} blade coated in {hits}/{n} frames')
    # load.gml: the copies take their originals' offsets
    lp = os.path.join(ROOT, 'scripts', 'load.gml'); s = open(lp, encoding='utf-8').read()
    offs = dict((m[0], m[1]) for m in re.findall(r'sprite_change_offset\("([^"]+)",\s*([^)]*)\)', s))
    block = ('// BLOOD BLADE (generated by tools/build_bloodblade.py): each copy takes its original\'s offset\n'
             + ''.join(f'sprite_change_offset("{m}_bl", {offs[m]});\n' for m in made if m in offs)
             + '// END BLOOD BLADE\n')
    s = re.sub(r'// BLOOD BLADE.*?// END BLOOD BLADE\n', '', s, flags=re.S).rstrip('\n') + '\n\n' + block
    open(lp, 'w', encoding='utf-8').write(s)
    missing = [m for m in made if m not in offs]
    if missing: print('no offset in load.gml for:', missing)
    # init.gml: the names update.gml swaps
    ip = os.path.join(ROOT, 'scripts', 'init.gml'); s = open(ip, encoding='utf-8').read()
    block = ('// BLOOD BLADE (generated by tools/build_bloodblade.py): sprites with a blood-coated copy (<name>_bl)\n'
             'bl_names = [' + ', '.join(f'"{m}"' for m in made) + '];\n'
             'bl_count = array_length(bl_names);\n'
             'bl_from = array_create(bl_count);       // each sprite ...\n'
             'bl_to = array_create(bl_count);         // ... and its blood-coated copy (animation.gml swaps them)\n'
             'for (var i = 0; i < bl_count; i++) {\n'
             '    bl_from[i] = sprite_get(bl_names[i]);\n'
             '    bl_to[i] = sprite_get(bl_names[i] + "_bl");\n'
             '}\n// END BLOOD BLADE\n')
    s = re.sub(r'// BLOOD BLADE.*?// END BLOOD BLADE\n', '', s, flags=re.S).rstrip('\n') + '\n\n' + block
    open(ip, 'w', encoding='utf-8').write(s)
    print(len(made), 'coated strips')


if __name__ == '__main__':
    main()
