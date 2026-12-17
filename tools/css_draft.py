"""Rough drafts of the character select card (102x72) from Isaiah's concept of Jacques (painting by Bulgakova Anastasia):
cut the figure off the grey backdrop, shrink a crop of it to the card, snap every pixel to Jacques' palette
(palettes/jacques.gpl) by material, and outline the silhouette as Kiryu's card does (AnuraPixel). These drafts are
only for picking a composition: the chosen one is redrawn and cleaned by hand. The concept is not kept in the repo.
usage: css_draft.py <concept.png> <out_dir>"""
import sys, os, colorsys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL = []
for line in open(os.path.join(ROOT, 'palettes', 'jacques.gpl')):
    p = line.split()
    if len(p) >= 3 and all(x.isdigit() for x in p[:3]): PAL.append(tuple(int(x) for x in p[:3]))
OUT_C = PAL[0]
W, H = 102, 72


def backdrop(a):
    """The grey backdrop as a smooth surface fitted to the image border (a quadratic in x and y per channel)."""
    h, w, _ = a.shape; ys, xs = np.mgrid[0:h, 0:w]
    edge = np.zeros((h, w), bool); edge[:6] = edge[-60:-40] = edge[:, :6] = edge[:, -6:] = True
    X = np.stack([np.ones(h * w), xs.ravel(), ys.ravel(), xs.ravel() ** 2, ys.ravel() ** 2, (xs * ys).ravel()], 1) / [1, w, h, w * w, h * h, w * h]
    out = np.zeros_like(a, dtype=float)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(X[edge.ravel()], a[..., c].ravel()[edge.ravel()], rcond=None)
        out[..., c] = (X @ coef).reshape(h, w)
    return out


def matte(img):
    a = np.asarray(img.convert('RGB'), float); bg = backdrop(a)
    d = np.abs(a - bg).max(2)
    m = Image.fromarray((d > 16).astype(np.uint8) * 255).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    return m


def classify(r, g, b):
    """Which ramp a painted colour belongs to: blood, gold trim, hair, skin, steel, or the black coat."""
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s > 0.45 and (h < 0.03 or h > 0.93) and v > 0.25: return 'blood'
    if s > 0.45 and 0.07 < h < 0.17 and v > 0.45: return 'trim'
    if s > 0.18 and 0.06 < h < 0.17 and v > 0.5: return 'hair'
    if v > 0.62 and s < 0.25 and (h < 0.1 or h > 0.85) and r > b: return 'skin'
    if v > 0.55 and s < 0.18: return 'steel'
    return 'coat'


RAMPS = {'steel': PAL[1:4], 'skin': PAL[4:7], 'hair': PAL[7:10], 'coat': PAL[10:13], 'trim': PAL[13:16], 'blood': PAL[16:19]}
CUTS = {'steel': (0.85, 0.62), 'skin': (0.8, 0.62), 'hair': (0.78, 0.55), 'coat': (0.30, 0.17), 'trim': (0.8, 0.55), 'blood': (0.6, 0.38)}


def snap(px):
    r, g, b = px; k = classify(r, g, b); v = max(r, g, b) / 255; hi, mid = CUTS[k]
    return RAMPS[k][0] if v >= hi else RAMPS[k][1] if v >= mid else RAMPS[k][2]


def draft(concept, box):
    crop = concept.crop(box); m = matte(concept).crop(box)
    small = crop.convert('RGB').resize((W, H), Image.LANCZOS); ms = m.resize((W, H), Image.BOX)
    out = Image.new('RGBA', (W, H)); px = out.load(); sp = small.load(); mp = ms.load()
    for y in range(H):
        for x in range(W):
            if mp[x, y] > 110: px[x, y] = snap(sp[x, y]) + (255,)
    # outline the silhouette
    o = out.copy(); op = o.load()
    for y in range(H):
        for x in range(W):
            if px[x, y][3]: continue
            if any(0 <= x + dx < W and 0 <= y + dy < H and px[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = OUT_C + (255,)
    return o


if __name__ == '__main__':
    concept = Image.open(sys.argv[1]).convert('RGB'); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    CROPS = {'A_bust_and_hilt': (170, 18, 500, 251), 'B_full_lunge': (0, 0, 500, 353), 'C_face_close': (262, 24, 472, 172)}
    for k, box in CROPS.items(): draft(concept, box).save(f'{out}/css_{k}.png')
    print('drafts', list(CROPS))
