"""Attack hurtbox strip: one plain rounded box per frame (Isaiah: hurtboxes are always simple rounded boxes).
The box fits the body (legs, torso, head; not the arm, cape, ponytail or blade) but never gets narrower than the
standing box, and trims the hair the same way, so an upright frame gives exactly the standing hurtbox (46x76).
Hurtbox sprites are not shrunk by small_sprites, so the strip is drawn at 2x; offset in load.gml = 2x the origin.
usage: build_hurt_strip.py <frames_dir> <prefix> <count> <out_png> <origin_y> [origin_x=32] [air]
With 'air' the box ends at his lowest foot instead of the ground (aerials: tucked legs shorten the box)."""
import sys
from PIL import Image, ImageDraw
D, P, N, OUT, OY = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
OX = int(sys.argv[6]) if len(sys.argv) > 6 else 32
AIR = 'air' in sys.argv[7:]
S, HALF, HAIR, R = 2, 23, 4, 8
first = Image.open(f'{D}/{P}1_torso.png'); w, h = first.size
strip = Image.new('RGBA', (w * S * N, h * S))
for n in range(1, N + 1):
    fr = Image.new('RGBA', (w, h))
    for l in ('legs', 'torso', 'head'):
        fr.alpha_composite(Image.open(f'{D}/{P}{n}_{l}.png').convert('RGBA'))
    l, t, r, b = fr.getbbox()
    x0, x1 = min(S * (l - OX), -HALF), max(S * (r - OX), HALF)
    y0 = S * (t - OY) + HAIR
    # within 6 px of the standing box counts as standing: snap to it so upright frames never wobble
    x0 = -HALF if x0 > -HALF - 6 else x0
    x1 = HALF if x1 < HALF + 6 else x1
    y0 = -76 if y0 <= -72 else y0
    y1 = min(S * (b - OY), 0) if AIR else 0
    y1 = 0 if y1 > -6 else y1
    cx, cy = (n - 1) * w * S + OX * S, OY * S
    ImageDraw.Draw(strip).rounded_rectangle((cx + x0, cy + y0, cx + x1 - 1, cy + y1), R, fill=(0, 255, 0, 255))
    print(f'{P}{n}: x {x0}..{x1}, y {y0}..{y1}')
strip.save(OUT); print(OUT, strip.size)
