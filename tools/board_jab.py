"""Idea board for the jab. usage: board_jab.py <kiryu_sprites_dir> <jab_frames_dir> <workshop_jab_survey_png>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, SV = sys.argv[1:4]


def kiryu(f, s=3):
    k = Image.open(f'{K}/jab_strip32.png').convert('RGBA'); fw = k.width // 32
    c = Image.new('RGBA', (66, 42), PANEL + (255,)); c.alpha_composite(k.crop((f * fw + 6, 24, f * fw + 72, 66)))
    return c.resize((66 * s, 42 * s), Image.NEAREST)


def jac(n, s=2):
    c = Image.new('RGBA', (96, 46), PANEL + (255,)); c.alpha_composite(Image.open(f'{D}/jab{n}.png').crop((8, 8, 104, 54)))
    return c.resize((96 * s, 46 * s), Image.NEAREST)


sv = Image.open(SV).convert('RGBA'); sv = sv.crop((0, 0, 1760, 250))
labels = ['1 draw back', '2 thrust (hit 1)', '3 hold', '4 stab high (loop)', '5 pull (loop)', '6 stab low (loop)', '7 pull (loop)',
          '8 finishing thrust + glint', '9 hold', '10 recover', '11 en garde']
rows = [
    ("Kiryu (template): jab 1, frames 1-7", [(f'{i + 1}', kiryu(i)) for i in range(7)]),
    ("Workshop survey: multi-hit thrust jab", [('Undyne (spear thrust, then a looped stab flurry with afterimage tips)', sv)]),
    ("Jacques: jab, 11 frames (4-7 loop)", [(labels[n], jac(n + 1)) for n in range(6)]),
    ("", [(labels[n], jac(n + 1)) for n in range(6, 11)]),
]
notes = [
    "Timing follows Kiryu's first jab: two quick frames of startup, the hit on the extension, a short hold, then the recovery back into his stance.",
    "Hit 1 is a single thrust: the arm goes fully straight for the first time (the idle arm is always bent), the front foot steps into a lunge, and two speed lines trail the blade.",
    "The flurry copies how Undyne's Workshop jab sells a multi-hit stab: the point alternates out and back while three afterimage tips stack above and below the blade. Jacques alternates high and low (frames 4-7) and the game loops those four frames for as long as the multi-hit lasts.",
    "The finisher is the deepest lunge and the only frame with a glint at the point (the tipper). The cape swings back like Workshop Dracula's cape on his strikes, then settles over the hold and recovery.",
    "The canvas widens to 112 px for attacks so the extended blade fits; the origin stays at (32,51).",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (jab_strip32)",
    "Workshop survey: Undyne by TheSmashWaffle (3819199916), Dracula by Batit and VVizard (3357823813), Hornet by Nythless and NewFoundAbility (1873814192), Smash Toon Link by FelixBlobDev (2426863058)",
]
board('docs/boards/jab.png', 'Jacques: jab idea board', rows, notes, sources, width=1900)
