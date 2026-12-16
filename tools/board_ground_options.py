"""Option boards for the dash attack and the three strongs: Kiryu's move, the Workshop sword survey, then options A/B/C as key poses.
usage: board_ground_options.py <kiryu_sprites_dir> <options_dir> <survey_dir>   (survey_dir holds sv_<move>.png and sv2_<move>.png)"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, SV = sys.argv[1:4]
N = {'dattack': 33, 'fstrong': 34, 'ustrong': 13, 'dstrong': 23}
TITLES = {'dattack': 'Dash attack: running lunge, tipper, crosses up', 'fstrong': 'Fstrong: kill move, longest tipper in the kit',
          'ustrong': 'Ustrong: vertical kill move', 'dstrong': 'Dstrong: hits both sides, covers rolls'}

import ast  # option names and notes come straight from build_ground_options.py
_tree = ast.parse(open(os.path.join(os.path.dirname(__file__), 'build_ground_options.py'), encoding='utf-8').read())
_opts = next(n for n in _tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'OPTIONS').value
TEXT = {ast.literal_eval(k): (TITLES[ast.literal_eval(k)], [(ast.literal_eval(o.elts[0]), ast.literal_eval(o.elts[1])) for o in v.elts])
        for k, v in zip(_opts.keys, _opts.values)}
KEYS = ['1 wind-up', '2 strike (hit)', '3 follow-through']
CHARGE = ['1 charge (hold)', '2 strike (hit)', '3 follow-through']


def fit(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.NEAREST) if im.width > w else im


def kiryu(move):
    n = N[move]; k = Image.open(f'{K}/{move}_strip{n}.png').convert('RGBA')
    bg = Image.new('RGBA', k.size, PANEL + (255,)); bg.alpha_composite(k)
    return fit(bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST), 1840)


def key(move, opt, k):
    im = Image.open(f'{D}/{move}_{opt}{k}.png').convert('RGBA')
    c = Image.new('RGBA', im.size, PANEL + (255,)); c.alpha_composite(im)
    return c.resize((im.width * 3, im.height * 3), Image.NEAREST)


for move, (title, opts) in TEXT.items():
    rows = [(f"Kiryu (template): {move}, all {N[move]} frames", [('timing and body language', kiryu(move))]),
            ("Workshop survey: sword users", [('Kiryu, Dracula, Undyne, Hornet', fit(Image.open(f'{SV}/sv_{move}.png').convert('RGBA'), 1840))]),
            ("", [('Lyn, Meta Knight, Roy, Vergil, Smash Toon Link (where they have the move)', fit(Image.open(f'{SV}/sv2_{move}.png').convert('RGBA'), 1840))])]
    for o, (name, _) in enumerate(opts):
        rows.append((f"Option {name}", [((CHARGE if 'strong' in move else KEYS)[k], key(move, 'ABC'[o], k + 1)) for k in range(3)]))
    notes = [f'{n.split("  ")[0]} {n.split("  ")[1]}: {t}' for n, t in opts]
    sources = ["Kiryu sprites: Workshop mod 3793740733 by AnuraPixel",
               "Workshop survey: Dracula by Batit and VVizard (3357823813), Undyne by TheSmashWaffle (3819199916), Hornet by Nythless and NewFoundAbility (1873814192),",
               "Lyn by Kazun (1912328762), Meta Knight by ricE (2580068632), Roy by TheMH06 (3791348011), Vergil by Sydery (SAI) (2397076037), Smash Toon Link by FelixBlobDev (2426863058)"]
    board(f'docs/boards/{move}_options.png', f'Jacques: {title} (pick one)', rows, notes, sources, width=1900)
    print(move, 'ok')
