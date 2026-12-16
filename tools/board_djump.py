"""Idea board for the double jump. usage: board_djump.py <kiryu_sprites_dir> <djump_frames_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D = sys.argv[1:3]
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']


def kiryu(f, s=3):
    k = Image.open(f'{K}/doublejump_strip8.png').convert('RGBA')
    c = Image.new('RGBA', (60, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * 70 + 5, 0, f * 70 + 65, 48)))
    return c.resize((60 * s, 48 * s), Image.NEAREST)


def jac(n, s=3):
    c = Image.new('RGBA', (60, 50), PANEL + (255,)); comp = Image.new('RGBA', (80, 56), (0, 0, 0, 0))
    for l in ORDER: comp.alpha_composite(Image.open(f'{D}/djump{n}_{l}.png'))
    c.alpha_composite(comp.crop((2, 4, 62, 54))); return c.resize((60 * s, 50 * s), Image.NEAREST)


rows = [
    ("Kiryu (template): front flip, 8 frames", [(f'{i + 1}', kiryu(i, 2)) for i in range(8)]),
    ("New shapes for Jacques", [('cape-wrapped ball (tuck)', jac(3)), ('ball, quarter turn', jac(4)),
                                ('cape opens as a bat wing', jac(7)), ('wing folding into the fall', jac(8))]),
]
notes = [
    "Same beats as Kiryu: kick, tuck, roll, open. Tuck fast and tight: rotation speeds up when the body is tucked (somersault biomechanics, Loughborough), so the ball frames are the quickest part.",
    "Use the whole body to start the flip, not just a knee tuck (Polycount front-flip critique): frame 1 is the full stretch, frame 2 pulls everything in.",
    "The roll is the same ball turned exactly 90 degrees per frame, so its silhouette never warps or changes size, and the rapier sweeps round with it like a spinning slash.",
    "Vampire flourish: the cape wraps him into a dark ball, then snaps open behind him. The curved scallops between the ribs are what make a cape read as bat wings (bat-cape sewing tutorial, H&M bat capes); gold stays on the hem so it matches his cape everywhere else.",
    "Hand-off: frame 8 folds the wings toward his normal cape so it flows into the jump's fall frames.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (doublejump_strip8)",
    "Somersault rotation while tucked: lboro.ac.uk/microsites/ssehs/biomechanics/papers/aerial00.pdf",
    "Front flip critique: polycount.com/discussion/comment/2652358/",
    "Bat-wing hem: makeit-loveit.com/sew-reversible-halloween-cape-perfect-bats-witches-vampires",
]
board('docs/boards/doublejump.png', 'Jacques: double jump idea board', rows, notes, sources)
