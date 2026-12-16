"""Idea board for the crouch. usage: board_crouch.py <kiryu_sprites_dir> <crouch_frames_dir> <marcelli_screenshot>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, M = sys.argv[1:4]


def kiryu(f, s=4):
    k = Image.open(f'{K}/crouch_strip3.png').convert('RGBA')
    c = Image.new('RGBA', (60, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * 70 + 5, 0, f * 70 + 65, 48)))
    return c.resize((60 * s, 48 * s), Image.NEAREST)


def jac(n, s=4):
    c = Image.new("RGBA", (72, 48), PANEL + (255,)); c.alpha_composite(Image.open(f"{D}/crouch{n}.png").crop((8, 6, 80, 54)))
    return c.resize((72 * s, 48 * s), Image.NEAREST)


marcelli = Image.open(M).convert('RGBA').crop((28, 20, 590, 332)).resize((450, 250))
rows = [
    ("Kiryu (template): crouch, 3 frames", [('1 going down', kiryu(0)), ('2 held', kiryu(1)), ('3 coming up', kiryu(2))]),
    ("Fencing reference", [('passata sotto, Marcelli 1686 (left fencer)', marcelli)]),
    ("Jacques", [('1 knees give, blade dips', jac(1)), ('2 held: low guard, point at the shins', jac(2)), ('3 rising (same as 1)', jac(3))]),
]
notes = [
    "Same timing as Kiryu: frame 1 on the way down, frame 2 is the held pose, frame 3 on the way up, and frames 1 and 3 are identical.",
    "Fencer's crouch, not a brawler's: the torso stays upright and the drop comes from the knees, as in the passata sotto, where the fencer goes under the opponent's line. I kept it compact (no hand on the floor, no long reverse lunge) so the crouch hurtbox stays small.",
    "The blade drops into octave, the low-line guard: point below the hand, angled down and out. The point ends at shin height, which is where his Dtilt (low-line thrust at the shins) comes from, so the crouch and Dtilt share a line.",
    "Cape and ponytail sit lower with the body and trail one pixel behind, matching the lag rule from the idle and the jump.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (crouch_strip3)",
    "Passata sotto, Marcelli 1686 print: benersonlittle.com/2017/07/24/the-night-thrust-or-more-politely-the-passata-soto/",
    "Octave guard: en.wikipedia.org/wiki/Parry_(fencing)",
]
board('docs/boards/crouch.png', 'Jacques: crouch idea board', rows, notes, sources)
