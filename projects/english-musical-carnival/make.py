import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
P = sys.argv[1]; I = f"{P}/inputs"; T = "/tmp/emc-build"; os.makedirs(T, exist_ok=True)
FONT = "/home/user/my-video-ai/fonts/NotoSansTC-Black.otf"; FONTR = "/home/user/my-video-ai/fonts/NotoSansTC-Bold.otf"
W, H, FPS = 1080, 1920, 30
# (素材, 起點, 長度, 是否照片, 字幕key)
clips = [
 ("b919837a.mp4", 7.0, 3.5, False, "t1"),
 ("06ab6522.mp4", 1.0, 2.5, False, "t2"),
 ("d141a586.mov", 0.0, 2.2, False, "t3"),
 ("bea9a92a.mov", 0.0, 0.95, False, "t4"),
 ("92a23c35.mov", 0.0, 0.85, False, "t4c"),
 ("0c22d4f0.mov", 7.5, 2.0, False, "t4c"),
 ("6c2fb538.mp4", 4.0, 2.2, False, "t5"),
 ("aa858846.mp4", 0.3, 1.8, False, "t5c"),
 ("p2-roman-soldier.jpg", 0, 2.2, True, "t6"),
 ("87555d6a.mp4", 1.0, 2.0, False, "t6c"),
 ("b919837a.mp4", 0.3, 2.5, False, "t6c"),
 ("1165f325.mp4", 1.0, 2.6, False, "t6c"),
 ("30e64951.mp4", 1.5, 2.0, False, None),
 ("p3-party-horn.jpg", 0, 1.3, True, None),
 ("f9e335b4.mp4", 0.0, 3.4, False, "t9"),
 ("END", 0, 2.0, True, "t10"),
 ("END", 0, 1.0, True, "t11"),
]
# 配音版：每句錄音對應一組畫面，畫面長度跟著錄音走（總長補到 35 秒）
VOICE = len(sys.argv) > 2 and sys.argv[2] == "voice"
GROUPS = [[0],[1],[2],[3,4,5],[6,7],[8,9,10,11],[12,13],[14],[15],[16]]
TOTAL = 35.0
if VOICE:
    import json
    vd = json.load(open(f"{P}/storyboard/voice-timing.json"))
    vd.append(TOTAL - sum(vd))  # 最後一段（追蹤字幕）無聲，補滿到 35 秒
    for g, d in zip(GROUPS, vd):
        old = sum(clips[i][2] for i in g)
        for i in g:
            c = list(clips[i]); c[2] = round(c[2] * d / old, 3); clips[i] = tuple(c)
texts = {
 "t1": (["沒學過英語", "也能參與英語音樂劇"], None),
 "t2": (["餅乾劇團", "美語音樂劇嘉年華"], "2026.12.6 臺北基督學院"),
 "t3": (["拿著闖關護照逛市集"], None),
 "t4": (["水果球池、小羊、氣墊城堡"], None),
 "t5": (["聽不懂英文也沒關係", "玩就對了"], None),
 "t6": (["戲裡的角色", "走下台來跟孩子玩"], None),
 "t9": (["全美語《小木偶》", "＋雙語《小毛驢》"], None),
 "t10": (["你家小孩", "敢上台說英語嗎？"], "留言告訴我"),
 "t11": (["追蹤我", "看更多親子活動"], None),
}
# 個別字卡的高度（畫面上方有人時改放下方）
YPOS = {"t2": 1420}
def card(key):
    lines, sub = texts[key]
    im = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(im)
    size = 92
    f = ImageFont.truetype(FONT, size)
    while max(d.textlength(l, font=f) for l in lines) > W - 120:
        size -= 4; f = ImageFont.truetype(FONT, size)
    y = YPOS.get(key, 150)
    for l in lines:
        w = d.textlength(l, font=f)
        d.text(((W-w)/2, y), l, font=f, fill="white", stroke_width=10, stroke_fill=(20,20,40))
        y += int(size*1.3)
    if sub:
        fs = ImageFont.truetype(FONTR, 52); w = d.textlength(sub, font=fs)
        d.text(((W-w)/2, y+20), sub, font=fs, fill=(255,214,90), stroke_width=7, stroke_fill=(20,20,40))
    p = f"{T}/{key}.png"; im.save(p); return p
segs = []
for n, (src, ss, dur, photo, key) in enumerate(clips):
    out = f"{T}/s{n:02d}.mp4"
    fill = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
    if src == "END":
        cmd = ["ffmpeg","-y","-v","error","-sseof","-0.1","-i",f"{I}/f9e335b4.mp4","-frames:v","1",f"{T}/last.png"]; subprocess.run(cmd, check=True)
        inp = ["-loop","1","-t",str(dur),"-i",f"{T}/last.png"]
        vf = fill + ",gblur=sigma=12,eq=brightness=-0.25"
    elif photo:
        inp = ["-loop","1","-framerate",str(FPS),"-t",str(dur),"-i",f"{I}/{src}"]
        nf = int(dur*FPS)
        vf = f"scale=2160:-2,zoompan=z='1+0.08*on/{nf}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps={FPS},setsar=1"
    else:
        inp = ["-ss",str(ss),"-t",str(dur),"-i",f"{I}/{src}"]
        vf = fill
    vf += f",fps={FPS},format=yuv420p,tpad=stop_mode=clone:stop_duration=1"
    if key and not key.endswith("c"):
        c = card(key)
        fc = f"[0:v]{vf}[b];[1:v]format=rgba," + ("null" if key=="t1" else "fade=in:st=0:d=0.3:alpha=1") + "[t];[b][t]overlay=0:0:eof_action=pass[v]"
        cmd = ["ffmpeg","-y","-v","error",*inp,"-loop","1","-t",str(dur),"-i",c,"-filter_complex",fc,"-map","[v]"]
    elif key:  # 延續上一張字卡（不淡入）
        c = f"{T}/{last_key}.png"
        fc = f"[0:v]{vf}[b];[b][1:v]overlay=0:0:eof_action=pass[v]"
        cmd = ["ffmpeg","-y","-v","error",*inp,"-loop","1","-t",str(dur),"-i",c,"-filter_complex",fc,"-map","[v]"]
    else:
        cmd = ["ffmpeg","-y","-v","error",*inp,"-vf",vf]
    if key and not key.endswith("c"): last_key = key
    cmd += ["-an","-t",str(dur),"-r",str(FPS),"-c:v","libx264","-crf","18","-preset","medium",out]
    subprocess.run(cmd, check=True); segs.append(out)
with open(f"{T}/list.txt","w") as fh:
    for s in segs: fh.write(f"file '{s}'\n")
os.makedirs(f"{P}/output", exist_ok=True)
name = "english-musical-carnival" if VOICE else "english-musical-carnival-silent"
vid = f"{T}/video.mp4" if VOICE else f"{P}/output/{name}.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{T}/list.txt","-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart",vid], check=True)
if VOICE:
    VO = "/tmp/emc-vo"
    with open(f"{T}/alist.txt","w") as fh:
        for n in range(1,10): fh.write(f"file '{VO}/v{n}.wav'\n")
    subprocess.run(["ffmpeg","-y","-v","error","-i",vid,"-f","concat","-safe","0","-i",f"{T}/alist.txt",
        "-filter_complex","[0:v]tpad=stop_mode=clone:stop_duration=1[v];[1:a]apad[a]","-map","[v]","-map","[a]","-t",str(TOTAL),"-c:v","libx264","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{P}/output/{name}.mp4"], check=True)
print("ok")
