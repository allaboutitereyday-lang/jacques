"""Idea board for walkturn, dashturn, pratfall. usage: board_turns.py <kiryu_sprites_dir> <turn_frames_dir> <lugosi_screenshot>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, L = sys.argv[1:4]


def kiryu(strip, f, s=3):
    k = Image.open(f'{K}/{strip}.png').convert('RGBA')
    c = Image.new('RGBA', (70, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * 70, 0, f * 70 + 70, 48)))
    return c.resize((70 * s, 48 * s), Image.NEAREST)


def jac(name, n, s=3):
    c = Image.new('RGBA', (70, 56), PANEL + (255,)); c.alpha_composite(Image.open(f'{D}/{name}{n}.png').crop((0, 0, 70, 56)))
    return c.resize((70 * s, 56 * s), Image.NEAREST)


lug = Image.open(L).convert('RGBA').crop((19, 236, 268, 377)).resize((373, 211))
rows = [
    ("Kiryu (template): walkturn 3, dashturn 4, pratfall 2", [(f'walkturn {i + 1}', kiryu('walkturn_strip3', i)) for i in range(3)]),
    ("", [(f'dashturn {i + 1}', kiryu('dashturn_strip4', i)) for i in range(4)]),
    ("", [(f'pratfall {i + 1}', kiryu('pratfall_strip2', i)) for i in range(2)]),
    ("Costume reference", [('Bela Lugosi as Dracula: the high collar fanned behind the head, the cape wrapped round', lug)]),
    ("Jacques: walkturn", [('1 old facing, cape swinging', jac('walkturn', 1)), ('2 facing camera, cape swirled', jac('walkturn', 2)),
                           ('3 new facing, cape trailing', jac('walkturn', 3))]),
    ("Jacques: dashturn", [('1 skid, old facing', jac('dashturn', 1)), ('2 low cape swirl', jac('dashturn', 2)),
                           ('3 crouched, new facing', jac('dashturn', 3)), ('4 drive off', jac('dashturn', 4))]),
    ("Jacques: pratfall", [('1', jac('pratfall', 1)), ('2 cape and legs flutter', jac('pratfall', 2))]),
]
notes = [
    "Kiryu turns through a front view, so Jacques needs one. His front view is the classic vampire cape swirl: wrapped in the cape with the high collar fanned up behind his head, only the face, boots and rapier point showing. That is one new drawing that does the work of a whole turned body, and it is the most Dracula pose there is.",
    "Same counts and order as Kiryu: walkturn is old facing, front, new facing; dashturn adds a skid at the start and a drive-off at the end, reusing his approved dash-stop and dash-start frames.",
    "The cape swings a beat behind the body on both sides of the turn, the same lag rule as everywhere else.",
    "Pratfall (helpless after the up special) is a limp fall: pained face, arm hanging, blade trailing behind, and the drop blowing the cape and ponytail up over him. Two frames flutter between each other.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (walkturn_strip3, dashturn_strip4, pratfall_strip2)",
    "Bela Lugosi as Dracula: commons.wikimedia.org/wiki/File:Dracula_Cape.jpg (public domain in the US)",
]
board('docs/boards/turns.png', 'Jacques: turns and pratfall idea board', rows, notes, sources, width=1500)
