"""Option boards for the four specials: Kiryu's move, the Workshop survey, then options A/B/C as key poses.
usage: board_special_options.py <kiryu_sprites_dir> <options_dir> <survey_dir>   (survey_dir holds sv_<move>.png and sv2_<move>.png)"""
import sys, os, ast
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, SV = sys.argv[1:4]
N = {'nspecial': 103, 'fspecial': 55, 'uspecial': 50, 'dspecial': 43}
TITLES = {'nspecial': 'NSpecial (Saignée): the blood move, feeds Bloodlust', 'fspecial': 'FSpecial (Balestra): the horizontal approach',
          'uspecial': 'USpecial (Sanguine Mist): the recovery', 'dspecial': 'DSpecial (Parade): the counter'}
KEYS = {'nspecial': ['1 charge / wind-up', '2 release (hit)', '3 follow-through'], 'fspecial': ['1 start-up', '2 strike (hit)', '3 follow-through'],
        'uspecial': ['1 start-up', '2 travel', '3 re-form (hit)'], 'dspecial': ['1 guard', '2 struck: the catch', '3 riposte (hit)']}

# option names and notes come straight from build_special_options.py
_tree = ast.parse(open(os.path.join(os.path.dirname(__file__), 'build_special_options.py'), encoding='utf-8').read())
_opts = next(n for n in _tree.body if isinstance(n, ast.FunctionDef) and n.name == 'def_options').body[0].value
TEXT = {ast.literal_eval(k): [(ast.literal_eval(o.elts[0]), ast.literal_eval(o.elts[1])) for o in v.elts] for k, v in zip(_opts.keys, _opts.values)}


def fit(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.NEAREST) if im.width > w else im


def kiryu(move, most=26):
    n = N[move]; k = Image.open(f'{K}/{move}_strip{n}.png').convert('RGBA'); fw = k.width // n
    picks = [round(i * (n - 1) / (most - 1)) for i in range(most)] if n > most else list(range(n))
    strip = Image.new('RGBA', (fw * len(picks), k.height), PANEL + (255,))
    for j, i in enumerate(picks): strip.alpha_composite(k.crop((i * fw, 0, i * fw + fw, k.height)), (j * fw, 0))
    box = strip.getbbox(); strip = strip.crop((0, max(0, box[1] - 4), strip.width, min(strip.height, box[3] + 4)))
    return fit(strip.resize((strip.width * 2, strip.height * 2), Image.NEAREST), 1840), len(picks)


def key(move, opt, k):
    im = Image.open(f'{D}/{move}_{opt}{k}.png').convert('RGBA')
    c = Image.new('RGBA', im.size, PANEL + (255,)); c.alpha_composite(im)
    return c.resize((im.width * 3, im.height * 3), Image.NEAREST)


for move, opts in TEXT.items():
    kim, shown = kiryu(move)
    rows = [(f"Kiryu (template): {move}, {shown} of its {N[move]} frames", [('timing and body language', kim)]),
            ("Workshop survey", [('Dracula, Undyne, Hornet, Lyn', fit(Image.open(f'{SV}/sv_{move}.png').convert('RGBA'), 1840))]),
            ("", [('Meta Knight, Roy, Vergil, Smash Toon Link', fit(Image.open(f'{SV}/sv2_{move}.png').convert('RGBA'), 1840))])]
    for o, (name, _) in enumerate(opts):
        rows.append((f"Option {name}", [(KEYS[move][k], key(move, 'ABC'[o], k + 1)) for k in range(3)]))
    notes = [f'{n.split("  ")[0]} {n.split("  ")[1]}: {t}' for n, t in opts]
    sources = ["Kiryu sprites: Workshop mod 3793740733 by AnuraPixel",
               "Workshop survey: Dracula by Batit and VVizard (3357823813), Undyne by TheSmashWaffle (3819199916), Hornet by Nythless and NewFoundAbility (1873814192),",
               "Lyn by Kazun (1912328762), Meta Knight by ricE (2580068632), Roy by TheMH06 (3791348011), Vergil by Sydery (SAI) (2397076037), Smash Toon Link by FelixBlobDev (2426863058)"]
    board(f'docs/boards/{move}_options.png', f'Jacques: {TITLES[move]} (pick one)', rows, notes, sources, width=1900)
    print(move, 'ok')
