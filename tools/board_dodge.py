"""Idea board for the bat dodges. usage: board_dodge.py <kiryu_sprites_dir> <dodge_frames_dir>"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D = sys.argv[1:3]
ORDER = ['cape', 'legs', 'torso', 'ponytail', 'head', 'sword', 'arm']


def kiryu(name, f, s=2):
    k = Image.open(f'{K}/{name}.png').convert('RGBA')
    c = Image.new('RGBA', (66, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * 70 + 2, 0, f * 70 + 68, 48)))
    return c.resize((66 * s, 48 * s), Image.NEAREST)


def jac(name, n, s=2):
    comp = Image.new('RGBA', (80, 56), (0, 0, 0, 0))
    for l in ORDER: comp.alpha_composite(Image.open(f'{D}/{name}{n}_{l}.png'))
    c = Image.new('RGBA', (76, 52), PANEL + (255,)); c.alpha_composite(comp.crop((0, 4, 76, 56)))
    return c.resize((76 * s, 52 * s), Image.NEAREST)


bats = Image.open(f'{D}/bats.png'); bc = Image.new('RGBA', bats.size, PANEL + (255,)); bc.alpha_composite(bats)
bat_panels = [(lab, bc.crop((i * 20, 0, i * 20 + 20, 16)).resize((160, 128), Image.NEAREST))
              for i, lab in enumerate(['upstroke: wings folded up', 'downstroke: wings spread', 'end of downstroke'])]
rows = [
    ("Kiryu (template): air dodge, 7 frames", [(f'{i + 1}', kiryu('airdodge_strip7', i)) for i in range(7)]),
    ("The bat, 3-frame wingbeat (shown 8x)", bat_panels),
    ("Jacques: air dodge", [(f'{i + 1}', jac('airdodge', i + 1)) for i in range(7)]),
    ("Jacques: forward roll (backward roll is the same with the swarm drifting back, 8 frames)", [(f'{i + 1}', jac('roll_forward', i + 1)) for i in range(9)]),
]
notes = [
    "Your direction: he turns into a cloud of bats and re-forms. This is kept apart from Up Special's blood mist, so the bats always mean 'dodge' and the red mist always means recovery.",
    "Timing follows Kiryu: his air dodge is a 1-frame wind-up, 5 frames spinning in a tuck, 1 frame opening out. Jacques uses the same slots: open the cape, go dark, swarm, swarm, swarm, bats fly back into his shape, re-formed. The swarm frames sit where the game makes him invincible.",
    "Going dark first: his whole silhouette turns coat-shadow with only the red eyes and the blood on the blade still showing, and the first bats tear off its edges. Re-forming runs the same in reverse, so the change reads both ways.",
    "Bats: each one is a dark body with two red eyes. The wings follow a real wingbeat: spread wide on the downstroke (that's where bats make lift), folded up on the upstroke until the tips nearly meet (bat flight studies). Every bat is on its own beat, so the cloud flickers instead of flapping in step.",
    "Air dodge opens from the double jump's bat-wing cape, so the cape becomes the bats. Rolls start and end in his crouch and guard; the swarm drifts the way he's rolling.",
    "Folklore: in Stoker's Dracula (1897) a bat at Lucy's window is the Count; later films made the bat-form his signature.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (airdodge_strip7, roll_forward_strip9, roll_backward_strip8)",
    "Bat downstroke lift: pmc.ncbi.nlm.nih.gov/articles/PMC3385481",
    "Bat upstroke wing folding and clap: arxiv.org/abs/2411.01434",
    "Dracula's bat at Lucy's window: litcharts.com/lit/dracula/symbols/bats",
]
board('docs/boards/dodge.png', 'Jacques: bat dodges idea board', rows, notes, sources, width=1620)
