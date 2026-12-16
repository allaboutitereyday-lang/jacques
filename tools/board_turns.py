"""Idea board for walkturn, dashturn, pratfall. usage: board_turns.py <kiryu_sprites_dir> <turn_frames_dir> <workshop_survey_png>"""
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


sv = Image.open(L).convert('RGBA'); sv = sv.crop((0, 90, 870, sv.height)); sv = sv.resize((sv.width * 3 // 4, sv.height * 3 // 4), Image.NEAREST)
rows = [
    ("Kiryu (template): walkturn 3, dashturn 4, pratfall 2", [(f'walkturn {i + 1}', kiryu('walkturn_strip3', i)) for i in range(3)]),
    ("", [(f'dashturn {i + 1}', kiryu('dashturn_strip4', i)) for i in range(4)]),
    ("", [(f'pratfall {i + 1}', kiryu('pratfall_strip2', i)) for i in range(2)]),
    ("Workshop survey: walkturn (w) and pratfall (p) of other sword fighters", [('Dracula, Roy, Ike, Lyn, Ryu Hayabusa, Zero, Kris, Model Z', sv)]),
    ("Jacques: walkturn", [('1 three-quarter, old facing', jac('walkturn', 1)), ('2 square to the camera, salute', jac('walkturn', 2)),
                           ('3 three-quarter, new facing', jac('walkturn', 3))]),
    ("Jacques: dashturn", [('1 skid, old facing', jac('dashturn', 1)), ('2 low, square to the camera', jac('dashturn', 2)),
                           ('3 crouched, new facing', jac('dashturn', 3)), ('4 drive off', jac('dashturn', 4))]),
    ("Jacques: pratfall", [('1 head-first dive', jac('pratfall', 1)), ('2 legs and cape flutter', jac('pratfall', 2))]),
]
notes = [
    "Workshop survey: almost every humanoid fighter turns in 3 frames, old facing, square to the camera, new facing, with the feet planted in the stance and only the body and head turning (Kiryu, Roy, Ike, Ryu Hayabusa, Zero, Dracula). Kiryu's frame 1 is his frame 3 mirrored. Nobody hides the body: even Workshop Dracula's cape only frames him from behind.",
    "So Jacques gets a real front view, built to match his side design: gold placket trims and belt, red cravat, gold gloves, the coat skirt opening over his legs, cape showing behind both shoulders, legs apart in Kiryu's stance. In the middle frame he holds the rapier upright beside his face, the fencer's salute.",
    "Frames 1 and 3 are the three-quarter turn: body square, head and blade already turned to the new facing, frame 1 the mirror of frame 3 as Kiryu does it. Dashturn uses the same front body, crouched lower.",
    "Pratfall copies Kiryu's: a head-first dive about 25 degrees below horizontal, legs trailing up behind, cape and ponytail streaming back. The body is built upright and turned with RotSprite-style scaling so the pixels stay clean; the two frames flutter the legs and cape.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (walkturn_strip3, dashturn_strip4, pratfall_strip2)",
    "Workshop survey: Dracula (Batit and VVizard, 3357823813), Roy (TheMH06, 3791348011), Ike (AmberLearner, 2930520152), Lyn (Kazun, 1912328762),",
    "Ryu Hayabusa (VVizard and BeetleUD, 3732533009), Zero (Wabbletron, 2782253023), Kris DE (EquinoxDoodles, 1867608473), Model Z (Popkoji, 1945186164)",
]
board('docs/boards/turns.png', 'Jacques: turns and pratfall idea board', rows, notes, sources, width=1500)
