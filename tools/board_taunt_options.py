"""Option board for the taunt: Kiryu's taunt, the Workshop survey, then options A/B/C as key poses.
usage: board_taunt_options.py <kiryu_sprites_dir> <options_dir> <survey_dir>   (survey_dir holds sv_taunt.png and sv2_taunt.png)"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
import ast
K, D, SV = sys.argv[1:4]
_tree = ast.parse(open(os.path.join(os.path.dirname(__file__), 'build_taunt_options.py'), encoding='utf-8').read())
_opts = next(n for n in _tree.body if isinstance(n, ast.FunctionDef) and n.name == 'options').body[0].value.values[0]
OPTS = [(ast.literal_eval(o.elts[0]), ast.literal_eval(o.elts[1])) for o in _opts.elts]
KEYS = ['1 start', '2 the flourish', '3 the finish']


def fit(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.NEAREST) if im.width > w else im


def panel(im, scale):
    c = Image.new('RGBA', im.size, PANEL + (255,)); c.alpha_composite(im)
    return c.resize((im.width * scale, im.height * scale), Image.NEAREST)


k = Image.open(f'{K}/taunt_strip13.png').convert('RGBA')
rows = [("Kiryu (template): taunt, all 13 frames", [('timing and body language', fit(panel(k, 2), 1840))]),
        ("Workshop survey", [('Dracula, Undyne, Hornet, Lyn', fit(Image.open(f'{SV}/sv_taunt.png').convert('RGBA'), 1840))]),
        ("", [('Meta Knight, Roy, Vergil, Smash Toon Link', fit(Image.open(f'{SV}/sv2_taunt.png').convert('RGBA'), 1840))])]
for o, (name, _) in enumerate(OPTS):
    rows.append((f"Option {name}", [(KEYS[i], panel(Image.open(f'{D}/taunt_{"ABC"[o]}{i + 1}.png').convert('RGBA'), 3)) for i in range(3)]))
notes = [f'{n.split("  ")[0]} {n.split("  ")[1]}: {t}' for n, t in OPTS]
sources = ["Kiryu sprites: Workshop mod 3793740733 by AnuraPixel",
           "Workshop survey: Dracula by Batit and VVizard (3357823813), Undyne by TheSmashWaffle (3819199916), Hornet by Nythless and NewFoundAbility (1873814192),",
           "Lyn by Kazun (1912328762), Meta Knight by ricE (2580068632), Roy by TheMH06 (3791348011), Vergil by Sydery (SAI) (2397076037), Smash Toon Link by FelixBlobDev (2426863058)"]
board('docs/boards/taunt_options.png', 'Jacques: Taunt (pick one)', rows, notes, sources, width=1900)
print('taunt ok')
