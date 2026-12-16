"""Idea board for the landing: Kiryu frames, 1763 smallsword guard, principles, Jacques pose plan.
usage: board_land.py <kiryu_sprites_dir> <angelo_screenshot>"""
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from make_board import board, PANEL
from build_dash_rig import solve
K, ANGELO = sys.argv[1:3]


def kiryu(name, cnt, f, s=3):
    k = Image.open(f'{K}/{name}_strip{cnt}.png').convert('RGBA'); fw = k.width // cnt
    c = Image.new('RGBA', (60, 48), PANEL + (255,)); c.alpha_composite(k.crop((f * fw + 5, 0, f * fw + 65, 48)))
    return c.resize((60 * s, 48 * s), Image.NEAREST)


def plan(hip_y, near, far, lean=0, sword='fwd', note=None):
    """Stick figure from the leg rig (same joints the pixels will use), 4x."""
    s = 4; c = Image.new('RGB', (60 * s, 48 * s), PANEL); d = ImageDraw.Draw(c)
    P = lambda p: ((p[0] - 10) * s, (p[1] - 6) * s)
    d.line([P((0 + 10, 51)), P((60 + 10, 51))], fill=(80, 82, 96), width=2)
    for hip, ph, col in (((29, hip_y), far, (60, 58, 80)), ((34, hip_y), near, (20, 18, 26))):
        h, k, a, t = solve(hip, ph)
        d.line([P(h), P(k), P(a), P(t)], fill=col, width=6, joint='curve')
        d.ellipse([P(k)[0] - 5, P(k)[1] - 5, P(k)[0] + 5, P(k)[1] + 5], fill=(220, 164, 40))
    neck = (32 + lean, hip_y - 12); hipc = (31.5, hip_y)
    d.line([P(hipc), P(neck)], fill=(20, 18, 26), width=10)
    d.ellipse([P(neck)[0] - 14, P(neck)[1] - 34, P(neck)[0] + 14, P(neck)[1] - 6], fill=(248, 234, 228))
    sh = (neck[0] + 1, neck[1] + 2)
    if sword == 'fwd':
        hand = (sh[0] + 10, sh[1] + 3); tip = (hand[0] + 24, hand[1] - 8)
    else:   # swung down-back after a hard landing
        hand = (sh[0] - 4, sh[1] + 10); tip = (hand[0] - 22, hand[1] + 7)
    d.line([P(sh), P(hand)], fill=(50, 50, 64), width=6); d.line([P(hand), P(tip)], fill=(230, 232, 240), width=2)
    if note: d.text((6, 4), note, fill=(255, 255, 255))
    return c


angelo = Image.open(ANGELO).convert('RGB').crop((205, 172, 596, 429))
rows = [
    ("Kiryu (template): land, hard landing (landinglag)", [
        ('land 1: wide squash', kiryu('land', 2, 0)), ('land 2: recover', kiryu('land', 2, 1)),
        ('lag 1: deep hunch', kiryu('landinglag', 3, 0)), ('lag 2: crouch', kiryu('landinglag', 3, 1)),
        ('lag 3: stand', kiryu('landinglag', 3, 2))]),
    ("Style reference: smallsword guard, Angelo's fencing manual (1763, public domain)", [
        ('right fencer: front foot forward, back foot turned out, knees bent, upright torso, free hand curled up behind', angelo)]),
    ("Jacques plan (stick figures from the leg rig; gold dots = knees)", [
        ('land 1: squash, feet wide', plan(38, ('plant', 5, 49.0), ('plant', -6, 49.0))),
        ('land 2: rise into en garde', plan(36, ('plant', 5, 49.0), ('plant', -5, 49.0))),
        ('lag 1: hunch, blade swung down', plan(39, ('plant', 6, 49.0), ('plant', -6, 49.0), lean=5, sword='back')),
        ('lag 2: crouch', plan(38, ('plant', 5, 49.0), ('plant', -5, 49.0), lean=2)),
        ('lag 3: guard', plan(36, ('plant', 5, 49.0), ('plant', -5, 49.0)))]),
]
notes = [
    "Squash on impact, then recover: a normal landing gets about 4-8 game frames of recovery, hard landings longer (MoCap Online platformer guide). Kiryu does it in 2 sprite frames (land) and 3 (landinglag).",
    "Overlap: the body stops first; the cape and ponytail keep falling, swing past rest and settle a frame later. Coming out of the fall they were streaming up, so on contact they swing down through 'straight back' and overshoot below rest.",
    "Soft knees absorb the hit, never stiff-legged (Human Kinetics landing guidance). Knees stay over the feet, both legs keep the rig lengths.",
    "End every landing in Jacques's guard, read from the 1763 print: front foot forward, back foot behind, knees bent, torso upright, rapier forward. Elegant, not a brawler's crouch, which separates him from Kiryu.",
    "Hard landing (after an aerial): deeper squash, torso folds forward, rapier swings down and back, then crouch, then guard.",
]
sources = [
    "Kiryu sprites: Workshop mod 3793740733 by AnuraPixel (land_strip2, landinglag_strip3)",
    "Angelo fencing print, 1763: en.wikipedia.org/wiki/Fencing (Wikimedia Commons, public domain)",
    "Platformer landing recovery: mocaponline.com/blogs/mocap-news/platformer-animation-guide",
    "Pose-to-pose jump/land timing: courses.cs.washington.edu/courses/cse459/03wi/Projects/Adam/symJump/symJump.html",
    "Soft-knee landing: us.humankinetics.com/blogs/excerpt/jumping-and-landing-position",
]
board('docs/boards/land.png', 'Jacques: landing idea board', rows, notes, sources)
