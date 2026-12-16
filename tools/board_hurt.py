"""Idea board for tech, hurt, hurt_tumble. usage: board_hurt.py <kiryu_sprites_dir> <hurt_frames_dir> <muybridge_screenshot>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, M = sys.argv[1:4]


def kiryu(strip, f, s=3):
    k = Image.open(f'{K}/{strip}.png').convert('RGBA')
    c = Image.new('RGBA', (70, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * 70, 0, f * 70 + 70, 48)))
    return c.resize((70 * s, 48 * s), Image.NEAREST)


def jac(name, n, s=3):
    c = Image.new('RGBA', (70, 56), PANEL + (255,)); c.alpha_composite(Image.open(f'{D}/{name}{n}.png').crop((0, 0, 70, 56)))
    return c.resize((70 * s, 56 * s), Image.NEAREST)


muy = Image.open(M).convert('RGBA').crop((38, 130, 750, 205)); muy = muy.resize((muy.width * 2, muy.height * 2))
HURT = ['curled, knocked back', 'stagger', 'upside down', 'flat on his back', 'doubled over', 'guarding the face']
rows = [
    ("Kiryu (template): tech 4, hurt 6, hurt_tumble 4", [(f'tech {i + 1}', kiryu('tech_strip4', i)) for i in range(4)]),
    ("", [(f'hurt {i + 1}', kiryu('hurt_strip6', i)) for i in range(6)]),
    ("", [(f'tumble {i + 1}', kiryu('hurt_tumble_strip4', i)) for i in range(4)]),
    ("Motion reference", [('Muybridge, Back somersault, 1887 (Animal Locomotion pl. 362): run up, tuck, quarter turns, land', muy)]),
    ("Jacques: tech (back roll into crouch)", [(f'{i + 1}', jac('tech', i + 1)) for i in range(4)]),
    ("Jacques: hurt", [(f'{i + 1} {HURT[i]}', jac('hurt', i + 1)) for i in range(6)]),
    ("Jacques: hurt_tumble", [(f'{i + 1}', jac('tumble', i + 1)) for i in range(4)]),
]
notes = [
    "One curl drives the tumble and the tech: knees pulled up in front of the chest, head ducked, the same body turned in exact quarter turns, as in Muybridge's somersault, where the tuck holds its shape while the body rotates.",
    "Tumble is the loose version: pained face (eye squeezed shut, mouth open), legs not fully pulled in, ponytail and cape flung up, rotating backward because he has been knocked back.",
    "Tech is the controlled version: a tight back roll along the floor, normal face, coming up into his crouch so he is ready in guard, like Kiryu's tech ending in a crouch.",
    "The six hurt poses follow Kiryu's six one for one, so the game picks the same pose for the same situation. Every hurt pose has the pained face, and he never lets go of the rapier.",
    "No bats here: bats stay the dodge's signature, so a hit Jacques never looks like he is dodging.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (tech_strip4, hurt_strip6, hurt_tumble_strip4)",
    "Muybridge, Back somersault, 1887: commons.wikimedia.org/wiki/File:Plate_362,_Back_somersault_(4057432143).jpg (no known copyright restrictions)",
]
board('docs/boards/hurt.png', 'Jacques: tech and hurt idea board', rows, notes, sources, width=1700)
