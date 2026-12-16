"""Option boards for the five aerials: Kiryu's move, the Workshop sword survey, then options A/B/C as key poses.
usage: board_aerial_options.py <kiryu_sprites_dir> <options_dir> <survey_dir>   (survey_dir holds sv_<move>.png and sv2_<move>.png)"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, SV = sys.argv[1:4]
N = {'nair': 10, 'fair': 13, 'bair': 10, 'uair': 16, 'dair': 13}
TEXT = {
    'nair': ('Nair: neutral aerial, combo starter', [
        ('A  Cape whirl', 'Tucks and spins, the cape fanning out flat around him like a wheel. Several light hits, no tipper, a combo starter (the kit\'s cape spin; Dracula).'),
        ('B  Blade pirouette', 'Turns once in the air with the rapier held flat, sweeping a ring round his waist. Multi-hit (Lyn, Toon Link).'),
        ('C  Full-circle cut', 'One big crescent all the way round him: over his head, under his feet and up behind. One hit, no tipper (Meta Knight).')]),
    'fair': ('Fair: forward aerial, main spacing tool, tipper', [
        ('A  Flying lunge', 'Body goes long and flat, legs trailing, arm dead straight: the air version of his lunge, tipper on the point (Undyne, Lyn).'),
        ('B  Angled thrust', 'The point drives down and forward at about 30 degrees: spacing on the way down and on landing (Hornet, Vergil).'),
        ('C  Crescent cut', 'Raises the blade and cuts a crescent down in front; the tipper is where the cut ends (Meta Knight, Roy, Toon Link).')]),
    'bair': ('Bair: back aerial, fast and strong, tipper', [
        ('A  Backhand cut', 'Snaps the blade round behind him in a backhand crescent, legs kicking forward to counter; tipper at the end of the cut (Hornet, Meta Knight).'),
        ('B  Reverse thrust', 'Stabs straight backward past his own hip without turning round, a fencer\'s trick; tipper on the point (Lyn, Undyne).'),
        ('C  Cape turn', 'Whips the cape across in front, then the cape and the blade swing round behind him together; tipper on the blade (Dracula).')]),
    'uair': ('Uair: up aerial, tipper juggles', [
        ('A  Rising thrust', 'Straight-up thrust with the legs hanging, burst lines and a tipper star for juggles (Toon Link, Undyne).'),
        ('B  Overhead arc', 'The point sweeps from in front, over his head, to behind: a wide juggle crescent with the tipper at the top (Lyn, Hornet).'),
        ('C  V stab', 'Two quick stabs, up-forward then up-back, like the jab flurry aimed upward: two hits, tipper on each point.')]),
    'dair': ('Dair: down aerial, tipper spikes, blade pops up', [
        ('A  Plunge', 'Pulls the knees up and drives the point straight down between his feet: the tipper spikes, the rest of the blade pops up (Undyne, Toon Link).'),
        ('B  Diagonal stab', 'Leans over and stabs down and forward at 55 degrees, legs swept back; the tipper spikes at an angle (Hornet).'),
        ('C  Under-cut', 'A crescent swept underneath him from front to back, the point passing straight below his feet; tipper at the bottom (Meta Knight, Roy).')]),
}
KEYS = ['1 wind-up', '2 strike (hit)', '3 follow-through']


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
        rows.append((f"Option {name}", [(KEYS[k], key(move, 'ABC'[o], k + 1)) for k in range(3)]))
    notes = [f'{n.split("  ")[0]} {n.split("  ")[1]}: {t}' for n, t in opts]
    sources = ["Kiryu sprites: Workshop mod 3793740733 by AnuraPixel",
               "Workshop survey: Dracula by Batit and VVizard (3357823813), Undyne by TheSmashWaffle (3819199916), Hornet by Nythless and NewFoundAbility (1873814192),",
               "Lyn by Kazun (1912328762), Meta Knight by ricE (2580068632), Roy by TheMH06 (3791348011), Vergil by Sydery (SAI) (2397076037), Smash Toon Link by FelixBlobDev (2426863058)"]
    board(f'docs/boards/{move}_options.png', f'Jacques: {title} (pick one)', rows, notes, sources, width=1900)
    print(move, 'ok')
