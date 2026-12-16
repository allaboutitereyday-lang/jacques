"""Idea board for the parry. usage: board_parry.py <kiryu_sprites_dir> <parry_frames_dir> <rondelle_screenshot>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, R = sys.argv[1:4]


def kiryu(f, s=3):
    k = Image.open(f'{K}/parry_strip7.png').convert('RGBA')
    c = Image.new('RGBA', (60, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * 70 + 5, 0, f * 70 + 65, 48)))
    return c.resize((60 * s, 48 * s), Image.NEAREST)


def jac(n, s=3):
    c = Image.new('RGBA', (66, 54), PANEL + (255,)); c.alpha_composite(Image.open(f'{D}/parry{n}.png').crop((10, 0, 76, 54)))
    return c.resize((66 * s, 54 * s), Image.NEAREST)


rondelle = Image.open(R).convert('RGBA').crop((568, 143, 770, 445))
rows = [
    ("Kiryu (template): parry, 7 frames", [(f'{i + 1}', kiryu(i)) for i in range(7)]),
    ("Fencing reference", [('the eight lines, Rondelle 1892: quarte = blade up, inside', rondelle)]),
    ("Jacques", [('1 en garde', jac(1)), ('2 blade rising', jac(2)), ('3 quarte + glint (beat)', jac(3)), ('4 held', jac(4)),
                 ('5 held', jac(5)), ('6 blade lowering', jac(6)), ('7 en garde', jac(7))]),
]
notes = [
    "Same 7-frame shape as Kiryu: a quick rise into the guard, the guard held through the middle frames (the parry window), then a recovery back to neutral.",
    "The pose is a real quarte parry: from en garde the point rises until the blade is nearly vertical, guard at chest height, so an incoming thrust gets knocked aside by the forte (the strong part near the hilt). The wrist pulls back 3 px and the body leans back 1 px, off the attack.",
    "A white four-point glint flashes on the blade on frame 3, where steel meets steel, and is smaller on frame 4. That makes a successful parry readable at a glance.",
    "Feet stay planted in the guard stance; only the cape and ponytail settle a pixel late, as everywhere else.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (parry_strip7)",
    "Parry lines and quarte: en.wikipedia.org/wiki/Parry_(fencing) (Rondelle 1892 plate)",
]
board('docs/boards/parry.png', 'Jacques: parry idea board', rows, notes, sources, width=1620)
