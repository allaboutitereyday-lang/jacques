"""Hitbox check board: for every attack, each frame where hitboxes come out, the sprite frame the game shows then with
the hitboxes drawn over it (red: blade, yellow: tipper, magenta outline: Bloodlust's blood edge, cyan: projectile spawn).
Labels give the hitbox ids, frames and damage. Reads scripts/attacks/*.gml, scripts/load.gml and sprites/*_strip*.png.
usage: board_hitboxes.py <out.png> [move ...]"""
import os, re, sys, glob
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from framedata import parse, ORDER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CW, CH, CX, CY, Z = 210, 150, 84, 118, 2          # cell (1x sprite pixels), origin in the cell, zoom
OFF = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in
       re.finditer(r'sprite_change_offset\("(\w+)",\s*(\d+),\s*(\d+)\)', open(os.path.join(ROOT, 'scripts', 'load.gml')).read())}


def strip(name):
    p = glob.glob(os.path.join(ROOT, 'sprites', f'{name}_strip*.png'))
    p = [q for q in p if re.search(rf'{name}_strip\d+\.png$', q)][0]
    n = int(re.search(r'strip(\d+)', p).group(1)); im = Image.open(p).convert('RGBA'); w = im.width // n
    return [im.crop((i * w, 0, i * w + w, im.height)) for i in range(n)]


def notes(path):
    return {int(m.group(1)): m.group(2) for m in re.finditer(r'^// (\d+): (.*)$', open(path, encoding='utf-8', errors='replace').read(), re.M)}


def cells(name):
    path = os.path.join(ROOT, 'scripts', 'attacks', f'{name}.gml')
    win, hb, att = parse(path); nt = notes(path); fr = strip(name); ox, oy = OFF[name]
    nw = att.get('AG_NUM_WINDOWS'); L, S, t = {}, {}, 0
    for w in range(1, nw + 1):
        L[w] = win[w]['AG_WINDOW_LENGTH']; S[w] = t; t += L[w]
    hits = []
    for n, h in hb.items():
        if not isinstance(n, int) or not h.get('HG_WINDOW'): continue
        w = h['HG_WINDOW']; f0 = S[w] + h.get('HG_WINDOW_CREATION_FRAME', 0)
        hits.append((n, w, f0, f0 + h.get('HG_LIFETIME', 1) - 1, h))
    out = []
    for f0 in sorted({x[2] for x in hits}):
        w = max(k for k in S if S[k] <= f0); tm = f0 - S[w]; ww = win[w]
        idx = ww.get('AG_WINDOW_ANIM_FRAME_START', 0) + int(tm * ww.get('AG_WINDOW_ANIM_FRAMES', 1) / ww['AG_WINDOW_LENGTH'])
        live = [x for x in hits if x[2] <= f0 <= x[3]]
        c = Image.new('RGBA', (CW, CH), (110, 112, 128, 255)); spr = fr[min(idx, len(fr) - 1)]
        c.alpha_composite(spr, (CX - ox, CY - oy))
        c = c.resize((CW * Z, CH * Z), Image.NEAREST); d = ImageDraw.Draw(c, 'RGBA')
        d.line((0, CY * Z, CW * Z, CY * Z), fill=(70, 72, 86)); d.line((CX * Z, 0, CX * Z, CH * Z), fill=(90, 92, 106))
        labels = []
        for n, w2, a, b, h in sorted(live, key=lambda x: ('81' in x[4], '80' in x[4])):
            edge, tipr = '81' in h, '80' in h
            x, y, W, H = h['HG_HITBOX_X'] / 2, h['HG_HITBOX_Y'] / 2, h['HG_WIDTH'] / 2, h['HG_HEIGHT'] / 2
            box = [(CX + x - W / 2) * Z, (CY + y - H / 2) * Z, (CX + x + W / 2) * Z, (CY + y + H / 2) * Z]
            col = (220, 40, 220) if edge else (255, 220, 40) if tipr else (255, 40, 40)
            fill = None if edge else col + (70,)
            sh = h.get('HG_SHAPE', 0)
            if sh == 0: d.ellipse(box, fill=fill, outline=col + (255,), width=2)
            elif sh == 1: d.rectangle(box, fill=fill, outline=col + (255,), width=2)
            else: d.rounded_rectangle(box, radius=min(W, H) * Z * 0.25, fill=fill, outline=col + (255,), width=2)
            if not edge: labels.append(f'#{n} {h.get("HG_DAMAGE")}%{" T" if tipr else ""}')
        d.text((4, 4), f'{name} f{f0 + 1}  (img {idx + 1})', fill=(255, 255, 255))
        d.text((4, 18), '  '.join(labels)[:60], fill=(255, 235, 160))
        out.append(c)
    return out


if __name__ == '__main__':
    names = sys.argv[2:] or ORDER
    rows = [(n, cells(n)) for n in names if os.path.exists(os.path.join(ROOT, 'scripts', 'attacks', f'{n}.gml'))]
    cols = 6
    blocks = []
    for n, cs in rows:
        for i in range(0, len(cs), cols): blocks.append(cs[i:i + cols])
    W, H = cols * (CW * Z + 6), len(blocks) * (CH * Z + 6)
    b = Image.new('RGBA', (W, H), (30, 31, 40, 255))
    for r, cs in enumerate(blocks):
        for c, im in enumerate(cs): b.alpha_composite(im, (c * (CW * Z + 6), r * (CH * Z + 6)))
    b.save(sys.argv[1]); print(len(blocks), 'rows', sum(len(c) for _, c in rows), 'cells')
