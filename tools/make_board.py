"""Idea board builder: rows of (label, image) panels plus notes and sources, rendered to one PNG.
Use from other scripts: board(path, title, rows, notes, sources)."""
from PIL import Image, ImageDraw, ImageFont

BG, INK, SUB, PANEL = (36, 34, 44), (240, 236, 228), (190, 160, 110), (110, 112, 128)


def font(size):
    for f in ('arial.ttf', 'segoeui.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur] if cur else lines


def board(path, title, rows, notes, sources, width=1500):
    """rows: list of (row_title, [(caption, PIL image), ...])"""
    ft, fh, fb, fs = font(34), font(22), font(18), font(15)
    tmp = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    h = 70
    for _, panels in rows:
        h += 40 + max(im.height for _, im in panels) + 34
    note_lines = [l for n in notes for l in (wrap(tmp, '- ' + n, fb, width - 60) + [''])]
    h += 50 + len(note_lines) * 24 + 40 + len(sources) * 20 + 30
    img = Image.new('RGB', (width, h), BG); d = ImageDraw.Draw(img)
    d.text((30, 20), title, font=ft, fill=INK)
    y = 75
    for rt, panels in rows:
        d.text((30, y), rt, font=fh, fill=SUB); y += 34
        x = 30; ph = max(im.height for _, im in panels)
        for cap, im in panels:
            if x + im.width > width - 20:
                break
            img.paste(im.convert('RGB'), (x, y))
            d.text((x, y + ph + 6), cap, font=fs, fill=INK)
            x += im.width + 18
        y += ph + 34
    d.text((30, y + 10), 'What to take from it', font=fh, fill=SUB); y += 48
    for l in note_lines:
        d.text((30, y), l, font=fb, fill=INK); y += 24
    d.text((30, y + 6), 'Sources', font=fh, fill=SUB); y += 40
    for s in sources:
        d.text((30, y), s, font=fs, fill=(170, 170, 190)); y += 20
    img.save(path)
