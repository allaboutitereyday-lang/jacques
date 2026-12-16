"""Option boards for the three tilts: Kiryu's move, the Workshop sword survey, then options A/B/C as key poses.
usage: board_tilt_options.py <kiryu_sprites_dir> <options_dir> <survey_dir>   (survey_dir holds sv_<move>.png and sv2_<move>.png)"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
K, D, SV = sys.argv[1:4]
N = {'ftilt': 17, 'utilt': 14, 'dtilt': 9}
TEXT = {
    'ftilt': ('Ftilt: long lunge thrust, tipper at max range', [
        'A Fente (classic lunge): Coils back, then the deepest step so far: arm dead straight, cape streaming back, thrust burst and a tipper glint (Lyn, Roy).',
        'B Cape veil: Lifts the cape across his body to hide the arm (Dracula), then the point lances out as the cape is flung back. Same reach as A, a different wind-up.',
        'C Coupé (cut into point): Blade raised high, a crescent cut down in front, and it stops dead level as a thrust; two hits, tipper on the point (Meta Knight).']),
    'utilt': ('Utilt: overhead anti-air, tipper at the top', [
        'A Arc flourish: Point starts low in front, sweeps over the head and finishes behind; a big anti-air crescent with the tipper at the top (Roy).',
        'B Moulinet (overhead spin): Raises the rapier and twirls it flat above his head; a ring of hits over him, then a flick to finish (Undyne\'s spear spin).',
        'C Point rising: Quick, narrow straight-up thrust from a crouch with a tipper star on top (Meta Knight). Overlaps the Ustrong idea, so Ustrong would change.']),
    'dtilt': ('Dtilt: low-line poke at the shins, fast', [
        'A Low lunge: Drops into a crouch and lunges the point along the floor at shin height, cape flaring behind (Roy, Meta Knight).',
        'B Passata sotto: The fencer\'s duck-under. The body folds forward almost flat, back leg straight, and the point goes in under the guard at the ankles. Lowest profile of the three.',
        'C Sweep cut: From a crouch the blade skims the floor from behind to in front, leaving a ground trail, and ends on the point (Lyn, Vergil).']),
}
NAMES = ['A  Fente (classic lunge)', 'B  Cape veil', 'C  Coupé (cut into point)']
ROWNAMES = {
    'ftilt': ['A  Fente (classic lunge)', 'B  Cape veil', 'C  Coupé (cut into point)'],
    'utilt': ['A  Arc flourish', 'B  Moulinet (overhead spin)', 'C  Point rising'],
    'dtilt': ['A  Low lunge', 'B  Passata sotto', 'C  Sweep cut'],
}
KEYS = ['1 wind-up', '2 strike (hit)', '3 follow-through']


def fit(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.NEAREST) if im.width > w else im


def kiryu(move):
    n = N[move]; k = Image.open(f'{K}/{move}_strip{n}.png').convert('RGBA'); fw = k.width // n
    bg = Image.new('RGBA', k.size, PANEL + (255,)); bg.alpha_composite(k)
    return fit(bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST), 1840)


def key(move, opt, k):
    im = Image.open(f'{D}/{move}_{opt}{k}.png').convert('RGBA').crop((0, 4, 112, 80))
    c = Image.new('RGBA', im.size, PANEL + (255,)); c.alpha_composite(im)
    return c.resize((im.width * 3, im.height * 3), Image.NEAREST)


for move, (title, notes) in TEXT.items():
    rows = [(f"Kiryu (template): {move}, all {N[move]} frames", [('timing and body language', kiryu(move))]),
            ("Workshop survey: sword users", [('Dracula, Undyne, Hornet, Smash Toon Link', fit(Image.open(f'{SV}/sv_{move}.png').convert('RGBA'), 1840))]),
            ("", [('Lyn, Meta Knight, Roy, Vergil', fit(Image.open(f'{SV}/sv2_{move}.png').convert('RGBA'), 1840))])]
    for o, name in enumerate(ROWNAMES[move]):
        rows.append((f"Option {name}", [(KEYS[k], key(move, 'ABC'[o], k + 1)) for k in range(3)]))
    sources = ["Kiryu sprites: Workshop mod 3793740733 by AnuraPixel",
               "Workshop survey: Dracula by Batit and VVizard (3357823813), Undyne by TheSmashWaffle (3819199916), Hornet by Nythless and NewFoundAbility (1873814192),",
               "Smash Toon Link by FelixBlobDev (2426863058), Lyn by Kazun (1912328762), Meta Knight by ricE (2580068632), Roy by TheMH06 (3791348011), Vergil by Sydery (SAI) (2397076037)"]
    board(f'docs/boards/{move}_options.png', f'Jacques: {title} (pick one)', rows, notes, sources, width=1900)
    print(move, 'ok')
