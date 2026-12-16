"""Standing and crouching hurtboxes for Jacques, drawn like Kiryu's (sprites/hurtbox_spr.png in his mod): a rounded box
in game pixels (2x), sized to Jacques's body. Standing: 46 wide, 76 tall (his idle is 80 game px to the top of the hair).
Crouch: 48 wide, 60 tall. Offsets in load.gml: (23, 77) and (24, 61) (images are 2 rows taller than the box), the bottom row on the ground.
usage: build_hurtboxes.py"""
from PIL import Image, ImageDraw


def box(w, h, r, out):
    im = Image.new('RGBA', (w, h + 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 2, w - 1, h + 1), r, fill=(0, 255, 0, 255))
    im.save(out); print(out, im.size)


box(46, 76, 8, 'sprites/hurtbox.png')
box(48, 60, 8, 'sprites/hurtbox_crouch.png')
