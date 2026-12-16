"""Idea board for the wall jump. usage: board_walljump.py <kiryu_sprites_dir> <walljump_frames_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D = sys.argv[1:3]


def kiryu(f, s=2):
    k = Image.open(f'{K}/walljump_strip8.png').convert('RGBA')
    c = Image.new('RGBA', (60, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * 70 + 5, 0, f * 70 + 65, 48)))
    return c.resize((60 * s, 48 * s), Image.NEAREST)


def jac(n, s=2):
    c = Image.new('RGBA', (64, 50), PANEL + (255,)); c.alpha_composite(Image.open(f'{D}/walljump{n}.png').crop((0, 4, 64, 54)))
    return c.resize((64 * s, 50 * s), Image.NEAREST)


big = Image.new('RGBA', (64, 50), PANEL + (255,)); big.alpha_composite(Image.open(f'{D}/walljump1.png').crop((0, 4, 64, 54)))
rows = [
    ("Kiryu (template): wall jump, 8 frames", [(f'{i + 1}', kiryu(i)) for i in range(8)]),
    ("Jacques: the kick-off (new pose)", [('tic-tac: wall foot back, front knee up', big.resize((64 * 5, 50 * 5), Image.NEAREST))]),
    ("Jacques: all 8 frames", [(f'{i + 1}', jac(i + 1)) for i in range(8)]),
]
notes = [
    "Same beats as Kiryu: kick off, tuck, roll, open out at the top.",
    "Kick-off from parkour's tic-tac: one foot flat on the wall pushing up and away, the other knee driven up in front, eyes already on where he's going (parkour wikibook and training guides). The wall is behind him, so the wall leg reaches back and the hair and cape are thrown back toward it.",
    "The roll reuses the double jump's cape-wrapped ball (three quarter turns here) so his flips look the same everywhere. The start and end of the two moves are different, so they still tell apart in play.",
    "Ends on the jump's peak pose, so it flows straight into the jump's fall frames.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (walljump_strip8)",
    "Tic-tac technique: en.wikibooks.org/wiki/Parkour/Basic_Moves/Tic_Tac",
    "Tic-tac push-off and knee drive: 24hourfitness.com/24life/fitness/2017/try-this-parkour-move-tic-tac",
]
board('docs/boards/walljump.png', 'Jacques: wall jump idea board', rows, notes, sources)
