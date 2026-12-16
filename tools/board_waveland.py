"""Idea board for the waveland. usage: board_waveland.py <kiryu_sprites_dir> <waveland_frames_dir> <lunge_screenshot>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, L = sys.argv[1:4]


def kiryu(f, s=4):
    k = Image.open(f'{K}/waveland_strip4.png').convert('RGBA')
    c = Image.new('RGBA', (66, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * 70 + 2, 0, f * 70 + 68, 48)))
    return c.resize((66 * s, 48 * s), Image.NEAREST)


def jac(n, s=4):
    c = Image.new('RGBA', (76, 50), PANEL + (255,)); c.alpha_composite(Image.open(f'{D}/waveland{n}.png').crop((0, 4, 76, 54)))
    return c.resize((76 * s, 50 * s), Image.NEAREST)


lunge = Image.open(L).convert('RGBA').crop((570, 404, 767, 532)).resize((394, 256))
rows = [
    ("Kiryu (template): waveland, 4 frames", [(f'{i + 1}', kiryu(i)) for i in range(4)]),
    ("Fencing reference", [('a deep lunge (left fencer), 2013 World Championships', lunge)]),
    ("Jacques", [('1 slide: wide lunge, speed streaks', jac(1)), ('2 lunge held, cape and hair catch up', jac(2)),
                 ('3 forward recovery', jac(3)), ('4 en garde', jac(4))]),
]
notes = [
    "Same beats as Kiryu: a low slide with speed streaks, still low, rising, standing.",
    "For a fencer the slide is a lunge: the front foot reaches forward with the knee over the ankle, the back leg goes straight, and the back foot is allowed to drag forward a little (lunge coaching notes). It reads as his footwork, not a stumble.",
    "The recovery comes forward rather than back: the back foot is drawn up under him and he settles into en garde, the same guard he lands in.",
    "The streaks use his own colours (hair, coat, gold trim), as Kiryu's use his. The cape and ponytail are thrown back on frame 1 and drop back onto him over frames 2 and 3.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (waveland_strip4)",
    "Lunge photo and definition: en.wikipedia.org/wiki/Lunge_(fencing) (photo: 2013 World Fencing Championships, Wikimedia Commons)",
    "Back-foot drag in the lunge: houstonswords.com/?p=3367",
]
board('docs/boards/waveland.png', 'Jacques: waveland idea board', rows, notes, sources)
