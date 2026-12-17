"""Character select card (102x72), redrawn after Isaiah's concept of Jacques (painting by Bulgakova Anastasia, the
1300x1300 version). Framed head and shoulders like Kiryu's card (AnuraPixel): the face large, the ponytail streaming back.
The face and hair come from the palette-snapped concept (css_draft.py), which Isaiah liked. The armour is drawn here as
clean shapes laid out in the concept's coordinates:
  glossy dark cuirass (gorget ridge, the chest plate's lower edge, the first belly plates) with the red fleur-de-lis,
  white ruff at the throat, steel pauldron with a lame under it, black puffed sleeve slashed with gold, the cape behind
  with its gold edge trim.
Each piece: 3 tones lit from the top left, glossy pieces with a pale sheen and spec. A dark line where a piece passes in
front of another, and a dark outline round the silhouette.
usage: css_card.py <concept.png> <out.png>"""
import sys, os, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import css_draft as CD

P = CD.PAL
OUT = P[0]; SPEC, STEEL, STEEL_D = P[1], P[2], P[3]
SKIN_HI, SKIN, SKIN_D = P[4], P[5], P[6]
COAT_HI, COAT, COAT_D = P[10], P[11], P[12]
TRIM_HI, TRIM, TRIM_D = P[13], P[14], P[15]
BL_HI, BL, BL_D = P[16], P[17], P[18]
ARMOR = (STEEL_D, COAT_HI, COAT)          # dark polished steel: lit plates read grey, the rest near black
PAULDRON = (STEEL, STEEL_D, COAT)          # the brighter steel of the shoulder
CLOTH = (COAT_HI, COAT, COAT_D)            # cape and sleeve
RUFF = (SPEC, SPEC, STEEL)

FRAME = (760, 70, 1200, 381)               # concept pixels shown on the card (102:72)

# back to front: (name, kind, shape, ramp, gloss)
PIECES = [
    ('cape', 'poly', [(984, 214), (1050, 226), (1130, 290), (1196, 372), (1210, 400), (1120, 400), (1080, 330), (1020, 268)], CLOTH, False),
    ('sleeve', 'poly', [(784, 320), (850, 314), (862, 400), (852, 400), (734, 400), (742, 380)], CLOTH, False),
    ('cuirass', 'poly', [(846, 262), (900, 244), (990, 246), (1056, 276), (1072, 400), (858, 400), (850, 330)], ARMOR, True),
    ('lame', 'poly', [(778, 322), (842, 318), (856, 346), (790, 360), (772, 346)], PAULDRON, True),
    ('pauldron', 'poly', [(772, 300), (806, 270), (848, 262), (870, 282), (862, 318), (820, 334), (780, 332)], PAULDRON, True),
    ('ruff', 'poly', [(896, 214), (950, 204), (988, 222), (984, 262), (962, 292), (928, 296), (900, 282), (888, 246)], RUFF, False),
]

# a fleur-de-lis, 11x12 card pixels: r blood base, h highlight, d shadow, o outline
FLEUR = ["    ooo    ",
         "   ohro    ",
         "   ohrro   ",
         " oo ohro oo",
         "ohrooorooro",
         "ohrrrrrrrdo",
         " oddrrrddo ",
         "  oooooooo ",
         "   ohrro   ",
         "  ohro oro ",
         "  oo    oo ",
         "           "]


class Card:
    def __init__(self):
        self.x0, self.y0, x1, _ = FRAME; self.s = CD.W / (x1 - self.x0)
        self.col = Image.new('RGBA', (CD.W, CD.H)); self.part = [[None] * CD.W for _ in range(CD.H)]

    def xy(self, X, Y): return ((X - self.x0) * self.s, (Y - self.y0) * self.s)
    def pix(self, X, Y): return tuple(map(round, self.xy(X, Y)))

    def mask(self, kind, shape):
        m = Image.new('L', (CD.W, CD.H)); ImageDraw.Draw(m).polygon([self.xy(*p) for p in shape], fill=255)
        return m

    def put(self, x, y, c, part=None):
        if 0 <= x < CD.W and 0 <= y < CD.H:
            self.col.putpixel((x, y), c + (255,))
            if part: self.part[y][x] = part

    def piece(self, name, kind, shape, ramp, gloss):
        m = self.mask(kind, shape).load(); hi, base, lo = ramp
        inside = lambda x, y: 0 <= x < CD.W and 0 <= y < CD.H and m[x, y]
        pts = [(x, y) for y in range(CD.H) for x in range(CD.W) if m[x, y]]
        if not pts: return
        bx0, bx1 = min(p[0] for p in pts), max(p[0] for p in pts); by0, by1 = min(p[1] for p in pts), max(p[1] for p in pts)
        for x, y in pts:
            u = (x - bx0) / max(1, bx1 - bx0); v = (y - by0) / max(1, by1 - by0)
            c = hi if u + v < (0.6 if name == 'cuirass' else 0.45) else lo if u + v > 1.15 else base             # the form: lit top left, shadow bottom right
            if not inside(x, y - 1) or not inside(x - 1, y): c = hi             # rim of light on the lit edges
            elif not inside(x, y + 1) or not inside(x + 1, y): c = lo
            self.put(x, y, c, name)
        if gloss:                                                               # a pale sheen across the plate and a spec
            for x, y in pts:
                u = (x - bx0) / max(1, bx1 - bx0); v = (y - by0) / max(1, by1 - by0)
                if 0.12 < u < 0.5 and abs(v - 0.18 - 0.2 * u) < 0.045: self.put(x, y, hi if hi != ramp[0] else STEEL, name)
            sx, sy = round(bx0 + (bx1 - bx0) * 0.22), round(by0 + (by1 - by0) * 0.2)
            self.put(sx, sy, SPEC); self.put(sx + 1, sy, STEEL)

    def line(self, pts, c, w=1, part=None, only=None):
        for (a, b), (c2, d) in zip(pts, pts[1:]):
            (x0, y0), (x1, y1) = self.xy(a, b), self.xy(c2, d); n = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) * 2))
            for i in range(n + 1):
                x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
                for k in range(w):
                    if only is None or (0 <= y < CD.H and 0 <= x + k < CD.W and self.part[y][x + k] in only): self.put(x + k, y, c, part)


def details(k):
    # cape: the gold trim down its front edge, lit on top
    k.line([(986, 222), (1046, 284), (1110, 344), (1150, 400)], TRIM, 2, 'trim')
    k.line([(986, 220), (1046, 282), (1110, 342)], TRIM_HI, 1, 'trim')
    # sleeve: puffs slashed with gold, each lit on its left
    for x0, x1 in ((776, 760), (806, 798), (836, 834)):
        k.line([(x0, 324), (x1, 400)], TRIM, 2, None, {'sleeve'}); k.line([(x0 - 3, 326), (x1 - 3, 400)], TRIM_HI, 1, None, {'sleeve'})
        k.line([(x0 + 7, 326), (x1 + 7, 400)], COAT_D, 1, None, {'sleeve'})
    # cuirass: the gorget ridge under the ruff, the chest plate's lower edge, the first belly plate
    k.line([(860, 276), (930, 300), (1000, 292), (1050, 280)], COAT_D, 1, None, {'cuirass'})
    k.line([(860, 279), (930, 303), (1000, 295)], STEEL_D, 1, None, {'cuirass'})
    k.line([(856, 356), (930, 372), (960, 384), (990, 372), (1064, 354)], COAT_D, 1, None, {'cuirass'})
    k.line([(856, 360), (930, 376), (960, 388), (990, 376), (1064, 358)], STEEL_D, 1, None, {'cuirass'})
    k.line([(958, 300), (960, 384)], COAT_D, 1, None, {'cuirass'})
    k.line([(870, 292), (880, 320), (900, 344)], STEEL, 1, None, {'cuirass'})          # the sheen on the lit side of the chest
    k.line([(872, 294), (884, 324)], SPEC, 1, None, {'cuirass'})
    k.line([(1000, 300), (1040, 312)], STEEL_D, 1, None, {'cuirass'})
    k.line([(864, 282), (930, 306), (1000, 298), (1050, 286)], STEEL, 1, None, {'cuirass'})   # the gorget's rolled edge, lit
    # the fleur-de-lis on his left breast
    fx, fy = k.pix(1012, 350); fx -= 5; fy -= 6
    cmap = {'r': BL, 'h': BL_HI, 'd': BL_D, 'o': OUT}
    for j, row in enumerate(FLEUR):
        for i, ch in enumerate(row):
            if ch in cmap: k.put(fx + i, fy + j, cmap[ch], 'fleur')
    # ruff: the folds
    for y in (232, 250, 268, 284):
        k.line([(898, y), (916, y + 4), (936, y - 2), (956, y + 4), (980, y - 2)], STEEL_D, 1, None, {'ruff'})


def head(k, concept):
    """Face, hair and ponytail from the concept, shrunk to the card and snapped by material: hair (warm, saturated) and
    skin (pale, its lavender shadows included) each to their 3 tones by value; the backdrop (dark, grey) dropped; dark
    lines kept only inside the head. Then the eye: a glowing yellow iris under a dark brow."""
    import colorsys
    small = concept.crop(FRAME).resize((CD.W, CD.H), Image.LANCZOS).load()
    got = {}
    for y in range(CD.H):
        for x in range(CD.W):
            X, Y = k.x0 + x / k.s, k.y0 + y / k.s
            if not (Y < 214 and 830 < X < 1000) and not (X >= 960 and Y < 270): continue
            r, g, b = small[x, y]; h, sa, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if 0.04 < h < 0.17 and sa > 0.28 and v > 0.4:
                got[x, y] = P[7] if v > 0.82 else P[8] if v > 0.7 else P[9]
            elif Y < 214 and sa < 0.32 and v > 0.5 and X < 985:
                got[x, y] = SKIN_HI if v > 0.83 else SKIN if v > 0.68 else SKIN_D
            elif Y < 214 and X < 985 and v < 0.36: got[x, y] = 'dark'
    for (x, y), c in list(got.items()):
        if c == 'dark':                             # a line inside the head, or backdrop
            n = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if got.get((x + dx, y + dy)) not in (None, 'dark'))
            if n >= 3: got[x, y] = OUT
            else: del got[x, y]
    for (x, y), c in got.items():                   # drop lone pixels
        if sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + dx, y + dy) in got) >= 1: k.put(x, y, c, 'head')
    # his pointed ear, swept up and back through the hair
    m = k.mask('poly', [(948, 160), (962, 142), (994, 104), (982, 150), (968, 178), (950, 176)]).load()
    ear = [(x, y) for y in range(CD.H) for x in range(CD.W) if m[x, y]]
    skin = {SKIN_HI, SKIN, SKIN_D}
    for x, y in ear:
        outside = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + dx, y + dy) not in ear]
        joins_face = any(k.col.getpixel(q)[:3] in skin for q in outside if 0 <= q[0] < CD.W and 0 <= q[1] < CD.H)
        k.put(x, y, SKIN_D if (outside and joins_face) else OUT if outside else SKIN if x % 2 else SKIN_HI, 'head')
    # the face: nose shadow, a thin smile, the chin's shadow on the ruff side
    for X, Y, c in ((880, 182, SKIN_D), (884, 184, SKIN_D), (886, 197, OUT), (893, 199, OUT), (900, 197, OUT), (903, 195, SKIN_D)):
        k.put(*k.pix(X, Y), c, 'head')
    k.line([(900, 214), (926, 212)], SKIN_D, 1, 'head')
    # the dark ribbon where the ponytail is tied
    for X, Y in ((986, 200), (990, 204), (986, 206)): k.put(*k.pix(X, Y), OUT, 'head')
    k.put(*k.pix(990, 198), COAT_HI, 'head')
    ex, ey = k.pix(912, 160)                        # his eye, glowing yellow, under a dark brow
    for dx, c in ((0, TRIM_HI), (1, TRIM)): k.put(ex + dx, ey, c, 'head')
    for dx in (-1, 0, 1, 2): k.put(ex + dx, ey - 1, OUT, 'head')


def outlines(k):
    """A dark line where a piece passes in front of another (on the piece behind), and round the silhouette."""
    order = {n: i for i, (n, *_) in enumerate(PIECES)}; order.update(trim=0.5, fleur=2.5, head=99)
    px = k.col.load(); add = []
    for y in range(CD.H):
        for x in range(CD.W):
            p = k.part[y][x]
            if p is None or p == 'head': continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = k.part[y + dy][x + dx] if 0 <= x + dx < CD.W and 0 <= y + dy < CD.H else None
                if q and q != p and q != 'fleur' and order.get(q, 0) > order.get(p, 0): add.append((x, y)); break
    for x, y in add: px[x, y] = OUT + (255,)
    o = k.col.copy(); op = o.load()
    for y in range(CD.H):
        for x in range(CD.W):
            if px[x, y][3]: continue
            if any(0 <= x + dx < CD.W and 0 <= y + dy < CD.H and px[x + dx, y + dy][3] and px[x + dx, y + dy][:3] != OUT
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = OUT + (255,)
    k.col = o


if __name__ == '__main__':
    concept = Image.open(sys.argv[1]).convert('RGB')
    k = Card()
    for pc in PIECES: k.piece(*pc)
    details(k)
    head(k, concept)
    outlines(k)
    k.col.save(sys.argv[2]); print('card', sys.argv[2])
