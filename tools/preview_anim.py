"""Make a looping GIF and a numbered filmstrip from a horizontal strip.
usage: preview_anim.py strip.png frame_w n_frames ms out_prefix"""
import sys
from PIL import Image, ImageDraw
strip, fw, n, ms, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
s = Image.open(strip).convert('RGBA'); bg = (110, 112, 128, 255)
fr = [s.crop((i * fw, 0, i * fw + fw, s.height)) for i in range(n)]
box = (8, 8, fw, s.height - 2)
g = []
for f in fr:
    c = Image.new('RGBA', f.size, bg); c.alpha_composite(f); c = c.crop(box)
    g.append(c.resize((c.width * 6, c.height * 6), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
g[0].save(out + '_loop.gif', save_all=True, append_images=g[1:], duration=ms, loop=0, disposal=2)
W = box[2] - box[0]; st = Image.new('RGBA', (W * n, box[3] - box[1] + 4), bg)
for i, f in enumerate(fr):
    st.alpha_composite(f.crop(box), (i * W, 4)); ImageDraw.Draw(st).text((i * W + 2, 0), str(i + 1), fill=(230, 230, 230, 255))
st.resize((st.width * 3, st.height * 3), Image.NEAREST).save(out + '_filmstrip.png')
