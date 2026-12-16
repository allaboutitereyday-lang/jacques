"""Bloodlust's art: the HUD vial (bloodlust_hud_strip3: 0 empty, 1 filled, 2 full and glowing; drawn at 2x by
draw_hud.gml, which lays frame 1 or 2 over frame 0 cut to the meter) and the blood drip that falls off him while it
is full (bloodlust_drip_strip6). Run from the repo root."""
import sys, os, math
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import tiltkit as K
from tiltkit import C
from bloodfx import Mask, disc, drop, stroke, shade

VW, VH = 52, 11           # vial: stopper x 0-5, glass x 5-51, liquid x 6-49, rows 3-7
LIQ = (6, 49)


class small_canvas:
    def __init__(self, w, h): self.size = (w, h)
    def __enter__(self): self.saved = K.W, K.H, K.OX, K.OY; K.W, K.H = self.size; K.OX = K.OY = 0
    def __exit__(self, *a): K.W, K.H, K.OX, K.OY = self.saved


def vial(fill):
    """fill: None (empty glass), 'blood' or 'glow'."""
    im = Image.new('RGBA', (VW, VH)); p = lambda x, y, c: im.putpixel((x, y), C[c] + (255,))
    for x in range(5, 51):                                   # glass outline, rounded at the right end
        p(x, 1, 'A'); p(x, 9, 'A')
    for y in range(2, 9): p(51, y, 'A') if 3 <= y <= 7 else None
    p(50, 2, 'A'); p(50, 8, 'A')
    for x in range(5, 50):
        for y in range(2, 9):
            if (x, y) in ((49, 2), (49, 8)): continue
            if fill is None: c = 'c' if y == 2 else ('l' if y < 8 else 'm')
            elif fill == 'blood': c = 'c' if y == 2 else ('R' if y == 3 else ('r' if y < 7 else 'X'))
            else: c = 'c' if y == 2 else ('W' if y == 3 and x % 7 else ('R' if y < 6 else 'r'))
            p(x, y, c)
    if fill is None:
        for x in range(8, 46, 9): p(x, 3, 'S')                  # glints on the empty glass
    else:
        for x in range(9, 48, 11): p(x, 3, 'W')                 # glints on the surface of the blood
    for y in range(0, 11):                                   # the stopper: gold cap, dark band
        for x in range(0, 5):
            edge = x == 0 or y in (0, 10) or (x, y) in ((1, 0), (1, 10))
            if (x, y) in ((0, 0), (0, 10)): continue
            p(x, y, 'A' if edge else ('G' if y < 4 else ('O' if y < 8 else 'N')))
    p(4, 1, 'A'); p(4, 9, 'A')
    return im


def drip(name='bloodlust_drip', w=8, h=24, ox=4, oy=2):
    """A drop that swells, stretches, lets go and falls, 6 frames."""
    strip = Image.new('RGBA', (w * 6, h))
    with small_canvas(w, h):
        for f in range(6):
            im = Image.new('RGBA', (w, h)); m = Mask()
            if f == 0: disc(m, ox, oy, 1.0)
            elif f == 1: drop(m, ox, oy + 1, 1.3, 0, 1)
            elif f == 2: stroke(m, (ox, oy), (ox, oy + 4), 0.6, 1.4)
            else:
                y = oy + 5 + (f - 2) ** 2 * 2.5; drop(m, ox, y, 2.0 - (f - 3) * 0.25, 0, 1)
            shade(im, m); strip.paste(im, (f * w, 0))
    strip.save(f'sprites/{name}_strip6.png')


if __name__ == '__main__':
    strip = Image.new('RGBA', (VW * 3, VH))
    for i, f in enumerate((None, 'blood', 'glow')): strip.paste(vial(f), (i * VW, 0))
    strip.save('sprites/bloodlust_hud_strip3.png'); drip()
    print('bloodlust art ok')
