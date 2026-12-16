"""Build Jacques dash key-pose layers (PNG per layer per key) and a preview.

Upper body comes from idle frame 1 layers (torso leaned by row shear, head offset as a unit);
legs come from Kiryu's dash frames mapped onto Jacques's leg length (same mapping as idle/walk).
usage: build_dash_keys.py <kiryu_sprites_dir> <idle_layer_dir> <out_dir>
"""
import sys, os
from PIL import Image, ImageDraw

KDIR, LDIR, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
W, H = 80, 56
P = {'A': (25, 20, 24), 'C': (84, 84, 102), 'L': (50, 50, 64), 'M': (34, 32, 44),
     'G': (255, 222, 98), 'O': (220, 164, 40), 'N': (150, 98, 24),
     'W': (255, 255, 255), 'S': (200, 206, 220), 'T': (118, 124, 146),
     'H': (255, 244, 190), 'I': (232, 196, 112), 'J': (170, 128, 70),
     'r': (200, 16, 46), 'X': (110, 10, 30), 'R': (255, 86, 98)}
KMAP = {(0, 0, 0): 'A', (0x8a, 0x50, 0xa0): 'L', (0xc8, 0x74, 0xe9): 'C', (0x6b, 0x3e, 0x7d): 'M',
        (0x42, 0x27, 0x4f): 'M', (0x3f, 0x6b, 0x22): 'L', (0x92, 0xf8, 0x4f): 'C', (0x71, 0xbf, 0x3d): 'L'}
ROWS = [38, 39, 39, 40, 40, 41, 41, 42, 43, 43, 44, 44, 45, 46, 47]  # Kiryu row for Jacques rows 37..51


def blank():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def grid(img, x0, y0, rows):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in P:
                img.putpixel((x0 + i, y0 + j), P[ch] + (255,))


def legs(kframe, dy):
    k = Image.open(KDIR + '/dash_strip8.png').convert('RGBA')
    rows = []
    for ky in ROWS:
        r = ''
        for x in range(4, 66):
            p = k.getpixel((kframe * 70 + x, ky))
            r += '.' if p[3] == 0 else KMAP.get(p[:3], '.')
        rows.append(list(r))
    h, w = len(rows), len(rows[0])
    fill = lambda y, x: 0 <= y < h and 0 <= x < w and rows[y][x] not in '.A'
    for y in range(h):
        for x in range(w):
            if rows[y][x] == 'A' and not any(fill(y + a, x + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                rows[y][x] = '.'
    img = blank(); grid(img, 0, 37 + dy, [''.join(r) for r in rows]); return img


def lean(src, base, k, pivot, dy):
    out = blank()
    for y in range(H):
        s = base + int(round((pivot - y) * k)) if y <= pivot else base
        for x in range(W):
            p = src.getpixel((x, y))
            if p[3] and 0 <= x + s < W and 0 <= y + dy < H:
                out.putpixel((x + s, y + dy), p)
    return out


def shift(src, dx, dy):
    out = blank(); out.alpha_composite(src, (dx, dy)); return out


def cape(dy):
    img = blank(); d = ImageDraw.Draw(img)
    pts = [(36, 23), (28, 24), (20, 25), (12, 27), (6, 28), (5, 31), (8, 33), (6, 36), (12, 35),
           (18, 37), (24, 35), (30, 37), (35, 35)]
    pts = [(x, y + dy) for x, y in pts]
    d.polygon(pts, fill=P['M'] + (255,))
    d.line([(33, 26 + dy), (12, 29 + dy)], fill=P['L'] + (255,))
    d.line([(30, 31 + dy), (14, 32 + dy)], fill=P['A'] + (255,))
    px = img.load()
    edge = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3] and any(not (0 <= x + a < W and 0 <= y + b < H) or px[x + a, y + b][3] == 0
                                   for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                edge.append((x, y))
    for x, y in edge:
        px[x, y] = P['A'] + (255,)
    for y in range(H):  # gold trailing edge just inside the outline
        for x in range(5, 9):
            if px[x, y][3] and px[x, y][:3] != P['A'] and px[x - 1, y][:3] == P['A']:
                px[x, y] = P['O'] + (255,)
    return img


def ponytail(dy):
    img = blank()
    grid(img, 16, 14 + dy, [
        "...........AAAA...",
        "......AAAAAHHIIAA.",
        "..AAAJJIIIIHHIIIrA",
        "AAJJJIIIIIIIIIJJrr",
        ".AAJJJJIIIIIJJJJXX",
        "...AAAJJJJJJJJAAA.",
        "......AAAAAAAA....",
    ])
    return img


def arm(dy):
    img = blank()
    grid(img, 29, 24 + dy, [
        "............AAAA",
        "...........ALCCA",
        "..........ALLCA.",
        ".........AMLCA..",
        "........AMLCA...",
        ".......AMLLA....",
        "......AMLLA.....",
        ".....AMLLA......",
        "....AMLLA.......",
        ".AGGONMA........",
        "AGOONAA.........",
        "AOONA...........",
        ".AAA............",
    ])
    return img


def sword(dy):
    img = blank(); d = ImageDraw.Draw(img)
    d.line([(27, 35 + dy), (6, 42 + dy)], fill=P['W'] + (255,))
    d.line([(27, 36 + dy), (5, 43 + dy)], fill=P['S'] + (255,))
    d.line([(27, 37 + dy), (5, 44 + dy)], fill=P['A'] + (255,))
    for (x, y, c) in [(4, 43, 'A'), (5, 42, 'A'), (9, 42, 'r'), (10, 41, 'r'), (12, 41, 'r'), (11, 41, 'R'),
                      (28, 32, 'A'), (28, 33, 'W'), (28, 34, 'S'), (28, 35, 'S'), (28, 36, 'T'), (28, 37, 'T'),
                      (28, 38, 'A'), (27, 33, 'A'), (27, 38, 'A')]:
        img.putpixel((x, y + dy), P[c] + (255,))
    return img



def rows(img, spec, dy=0):
    """spec: list of (y, x0, string) - one painted run per row."""
    for y, x0, st in spec:
        for i, ch in enumerate(st):
            if ch in P:
                img.putpixel((x0 + i, y + dy), P[ch] + (255,))
    return img


TORSO = [  # leaned coat, shoulders forward; y is for flight (dy=0)
    (24, 35, "AAAAAAAAAA"),
    (25, 34, "AMMLLLOrOCCA"),
    (26, 33, "AMMLLLOrOLCCA"),
    (27, 33, "AMMMLLOXOLCA"),
    (28, 32, "AMMMLLOLOLLCA"),
    (29, 31, "AMMMLLOLOLLCA"),
    (30, 31, "AMMMLLOLOLLCA"),
    (31, 30, "AMMMLLOLOLLCA"),
    (32, 29, "AMMMLLOLOLLCA"),
    (33, 29, "AMMMLLOLOLLLA"),
    (34, 28, "AONNNOOGOOOOA"),
    (35, 27, "AMMMMLLLLLLLLA"),
    (36, 27, "AAAAAAAAAAAAAA"),
]
ARM = [  # thick sword arm swept back, 4px fill + outline (idle arm thickness)
    (25, 41, "AAAAA"),
    (26, 40, "ALLCCA"),
    (27, 39, "AMLLCA"),
    (28, 38, "AMLLCA"),
    (29, 37, "AMLLCA"),
    (30, 36, "AMLLCA"),
    (31, 35, "AMLLCA"),
    (32, 34, "AMLLCA"),
    (33, 33, "AMLLCA"),
    (34, 32, "AMLLCA"),
    (35, 31, "ANOOGA"),
    (36, 30, "ANOOGGA"),
    (37, 30, "ANNOOA"),
    (38, 31, "AAAA"),
]
LEGS = {
 'contact': {'near': [
    (38, 34, "AMLLCCA"), (39, 35, "AMLLCCA"), (40, 36, "AMLLCCA"), (41, 37, "AMLLCCA"),
    (42, 38, "AMLLCCA"), (43, 39, "AMLLCA"), (44, 39, "AMLLCA"), (45, 39, "AMLLCA"),
    (46, 40, "AMLLCA"), (47, 40, "AMLLCA"), (48, 40, "AMLLCA"), (49, 40, "AMLLLCCA"),
    (50, 40, "AMMLLLLCA"), (51, 40, "AAAAAAAAA")],
  'far': [  # thigh back-down to knee, shin folds up behind, heel kicked toward the seat
    (37, 17, "AAA"),
    (38, 16, "ALLMA..........AMMMLA"),
    (39, 16, "ALMMMA........AMMMLA"),
    (40, 17, "AMMMMA.......AMMMLA"),
    (41, 18, "AMMMMA.....AMMMLA"),
    (42, 19, "AMMMMA...AMMMLA"),
    (43, 20, "AMMMMAAAMMMMLA"),
    (44, 21, "AMMMMMMMMMMA"),
    (45, 22, "AAAAAAAAAA")]},
 'flight': {'near': [
    (37, 33, "AMLLCCA"), (38, 33, "AMLLLLCCCCCA"), (39, 33, "AMLLLLLLCCCCA"), (40, 34, "AMMMMMMLLCCA"),
    (41, 35, "AAAAAAMLLCA"), (42, 40, "AMLLCA"), (43, 40, "AMLLCA"), (44, 39, "AMLLCA"),
    (45, 39, "AMLLCA"), (46, 39, "AMLLLCCA"), (47, 39, "AMMLLLLCA"), (48, 39, "AAAAAAAAA")],
  'far': [  # thigh trails back, slight knee bend, shin and foot trail with toes down
    (37, 29, "AMMMMA"),
    (38, 28, "AMMMMLA"),
    (39, 27, "AMMMMLA"),
    (40, 26, "AMMMMLA"),
    (41, 25, "AMMMMLA"),
    (42, 24, "AMMMMLA"),
    (43, 19, "AAAAAMMMMLA"),
    (44, 18, "ALMMMMMMMMA"),
    (45, 17, "ALMMMMMMMAA"),
    (46, 16, "ALMMAAAAAA"),
    (47, 16, "ALMA"),
    (48, 16, "AAAA")]},
}


def thicken(spec):
    """Widen every run by 1px on its left so the far leg matches the near leg's fill width."""
    out = []
    for y, x0, st in spec:
        segs, i = [], 0
        while i < len(st):
            if st[i] == '.':
                i += 1; continue
            j = i
            while j < len(st) and st[j] != '.':
                j += 1
            seg = st[i:j]
            seg = (seg[0] + seg[1] + seg[1:]) if len(seg) > 2 and set(seg) != {'A'} else 'A' + seg
            segs.append((x0 + i - 1, seg)); i = j
        for sx, seg in segs:
            out.append((y, sx, seg))
    return out


def sword2(dy):
    dy += 2; img = blank(); d = ImageDraw.Draw(img)
    d.line([(28, 35 + dy), (5, 42 + dy)], fill=P['W'] + (255,))
    d.line([(28, 36 + dy), (4, 43 + dy)], fill=P['S'] + (255,))
    d.line([(28, 37 + dy), (4, 44 + dy)], fill=P['A'] + (255,))
    for (x, y, c) in [(5, 43, 'A'), (6, 42, 'A'), (10, 42, 'r'), (11, 41, 'r'), (13, 41, 'r'), (12, 41, 'R'),
                      (31, 32, 'A'), (31, 33, 'W'), (31, 34, 'S'), (31, 35, 'S'), (31, 36, 'T'), (31, 37, 'T'),
                      (31, 38, 'A'), (30, 33, 'A'), (30, 38, 'A')]:
        img.putpixel((x - 2, y + dy), P[c] + (255,))
    return img


head = Image.open(LDIR + '/L_head.png').convert('RGBA')
keys = {'contact': 1, 'flight': 0}
order = ['cape', 'legfar', 'torso', 'ponytail', 'legs', 'head', 'sword', 'arm']
sheet = Image.new('RGBA', (W * len(keys), H), (110, 112, 128, 255))
for n, (name, dy) in enumerate(keys.items()):
    layers = {'cape': cape(dy), 'torso': rows(blank(), TORSO, dy), 'ponytail': ponytail(dy),
              'legfar': rows(blank(), thicken(LEGS[name]['far'])), 'legs': rows(blank(), LEGS[name]['near']),
              'head': shift(head, 8, dy), 'sword': sword2(dy), 'arm': rows(blank(), ARM, dy)}
    comp = blank()
    for l in order:
        layers[l].save(f'{OUT}/{name}_{l}.png'); comp.alpha_composite(layers[l])
    sheet.alpha_composite(comp, (n * W, 0))
sheet.resize((sheet.width * 5, sheet.height * 5), Image.NEAREST).save(OUT + '/preview.png')
