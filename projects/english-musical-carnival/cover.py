# 做 IG 封面（1080x1920）；字放在 IG 個人頁格子（中間 3:4）看得到的範圍內
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
src, out, ypos = sys.argv[1], sys.argv[2], sys.argv[3]  # ypos: top / bottom
W, H = 1080, 1920
F = "/home/user/my-video-ai/fonts/NotoSansTC-Black.otf"; FB = "/home/user/my-video-ai/fonts/NotoSansTC-Bold.otf"
im = ImageOps.fit(ImageOps.exif_transpose(Image.open(src)).convert("RGB"), (W, H))
# 漸層暗角讓字清楚
g = Image.new("L", (1, H)); 
for y in range(H):
    t = (1 - y / H) if ypos == "top" else (y / H)
    g.putpixel((0, y), int(200 * max(0, (t - 0.45) / 0.55)))
im = Image.composite(Image.new("RGB", (W, H), (15, 15, 35)), im, g.resize((W, H)))
d = ImageDraw.Draw(im)
lines = ["沒學過英語", "也能參與", "英語音樂劇"]
f = ImageFont.truetype(F, 150); fs = ImageFont.truetype(FB, 54)
lh = 175; block = lh * len(lines) + 90
y = 300 if ypos == "top" else 1640 - block
for i, l in enumerate(lines):
    w = d.textlength(l, font=f)
    d.text(((W - w) / 2, y), l, font=f, fill=(255, 214, 90) if i == 2 else "white", stroke_width=12, stroke_fill=(20, 20, 40))
    y += lh
sub = "餅乾劇團 美語音樂劇嘉年華"
w = d.textlength(sub, font=fs)
d.text(((W - w) / 2, y + 20), sub, font=fs, fill="white", stroke_width=7, stroke_fill=(20, 20, 40))
im.save(out, quality=92)
