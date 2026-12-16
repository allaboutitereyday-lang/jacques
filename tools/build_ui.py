"""Character select and HUD images, built from Jacques's own sprites (2x, like Kiryu's), plus a hand-drawn 15x15 stock icon.
Writes charselect, icon, hud, hurt, offscreen, result_small, portrait, preview .png into the repo root. Run from the repo root."""
from PIL import Image, ImageDraw
C = {'A': (25, 20, 24), 'H': (255, 244, 190), 'I': (232, 196, 112), 'J': (170, 128, 70), 'k': (248, 234, 228), 'K': (218, 196, 196),
     'r': (200, 16, 46), 'm': (34, 32, 44), 'l': (50, 50, 64), 'c': (84, 84, 102), 'G': (255, 222, 98), 'O': (220, 164, 40),
     'W': (255, 255, 255), 'S': (200, 206, 220)}
idle = Image.open('sprites/idle_strip10.png').convert('RGBA').crop((0, 0, 80, 56))
jab = Image.open('sprites/jab_strip11.png').convert('RGBA')
up = lambda im, s=2: im.resize((im.width * s, im.height * s), Image.NEAREST)

# select box: en garde bust, blade rising across the box with blood near the point
up(idle.crop((17, 7, 68, 43))).save('charselect.png')

# HUD face and its hurt version (eye shut, mouth open), same crop
face = idle.crop((19, 10, 43, 26)); up(face).save('hud.png')
hurt = idle.copy(); px = hurt.load()
for x, y, ch in ((36, 17, 'A'), (37, 17, 'A'), (36, 16, 'K'), (35, 20, 'A'), (36, 20, 'A'), (35, 21, 'r'), (36, 21, 'A')):
    px[x, y] = C[ch] + (255,)
up(hurt.crop((19, 10, 43, 26))).save('hurt.png')

# offscreen bubble: head in a ringed circle
head = up(idle.crop((24, 9, 41, 26)))
off = Image.new('RGBA', (34, 34)); mask = Image.new('L', (34, 34)); ImageDraw.Draw(mask).ellipse((1, 1, 32, 32), fill=255)
bg = Image.new('RGBA', (34, 34), C['c'] + (255,)); bg.alpha_composite(head)
off.paste(bg, (0, 0), mask); ImageDraw.Draw(off).ellipse((0, 0, 33, 33), outline=C['A'] + (255,), width=2); off.save('offscreen.png')

# results banner
up(idle.crop((12, 10, 52, 26))).crop((0, 0, 79, 31)).save('result_small.png')

# stock icon, 15x15, drawn by hand: blond head, red eye, black coat, gold belt, rapier up to the right
ICON = ["....AAAA.......",
        "...AHHHHA......",
        "..AHIIIkA......",
        "..AJIkrkA....A.",
        "..AJIkkA....AWA",
        "..AAArAA...AWA.",
        ".AmlmrlOAAAWA..",
        ".AmlmmAGGWWA...",
        ".AmlmmlAAAA....",
        ".AmlGGGlA......",
        ".AmmlmlmA......",
        "..AmlAmlA......",
        "..AmlAAmlA.....",
        "..AmmA.AmmA....",
        "..AAAA.AAAA...."]
icon = Image.new('RGBA', (15, 15))
for y, row in enumerate(ICON):
    assert len(row) == 15, (y, len(row))
    for x, ch in enumerate(row):
        if ch in C: icon.putpixel((x, y), C[ch] + (255,))
icon.save('icon.png')

# victory portrait and workshop preview: en garde and the finishing thrust, scaled up
body = idle.crop(idle.getbbox()); fin = jab.crop((7 * 112, 0, 8 * 112, 56)); fin = fin.crop(fin.getbbox())
por = Image.new('RGBA', (350, 350)); b5 = up(body, 5); por.alpha_composite(b5, ((350 - b5.width) // 2, 350 - b5.height - 20)); por.save('portrait.png')
pre = Image.new('RGBA', (960, 540), (34, 32, 44, 255)); b6 = up(body, 6); f6 = up(fin, 5)
pre.alpha_composite(b6, (40, 500 - b6.height)); pre.alpha_composite(f6, (960 - f6.width - 20, 500 - f6.height)); pre.save('preview.png')
print('ui ok')

# respawn platform: a short black slab with a gold top edge, under the boots (rows 52-55 below the origin row 51)
plat = Image.new('RGBA', (80, 56)); pp = plat.load()
for x in range(13, 52):
    for y, ch in ((52, 'A'), (53, 'G' if 15 <= x <= 49 else 'A'), (54, 'l' if 15 <= x <= 49 else 'A'), (55, 'A')):
        if (x in (13, 51)) and y in (52, 55): continue
        pp[x, y] = C[ch] + (255,)
for x in range(15, 50):
    if x % 6 == 2: pp[x, 54] = C['O'] + (255,)
plat.save('sprites/plat.png')
