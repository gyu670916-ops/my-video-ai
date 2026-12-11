# IG 限動圖（1080x1920）：上下各留 250/340px 安全區，中下方留空給 IG 投票貼紙
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
src, out = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
F = "/home/user/my-video-ai/fonts/NotoSansTC-Black.otf"; FB = "/home/user/my-video-ai/fonts/NotoSansTC-Bold.otf"
photo = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
bg = ImageOps.fit(photo, (W, H)).filter(ImageFilter.GaussianBlur(30))
bg = Image.blend(bg, Image.new("RGB", (W, H), (15, 15, 35)), 0.45)
card = ImageOps.fit(photo, (820, 940), centering=(0.5, 0.3))
m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, *card.size], 40, fill=255)
bg.paste(card, ((W - 820) // 2, 580), m)
d = ImageDraw.Draw(bg)
def center(t, y, f, fill="white", sw=8):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill, stroke_width=sw, stroke_fill=(20, 20, 40))
tag = ImageFont.truetype(FB, 46)
w = d.textlength("新影片", font=tag); d.rounded_rectangle([(W-w)/2-30, 270, (W+w)/2+30, 345], 38, fill=(255, 214, 90))
d.text(((W - w) / 2, 276), "新影片", font=tag, fill=(20, 20, 40))
f = ImageFont.truetype(F, 84)
center("沒學過英語", 365, f); 
center("也能參與英語音樂劇", 455, ImageFont.truetype(F, 72), fill=(255, 214, 90))
im = bg; im.save(out, quality=92)
