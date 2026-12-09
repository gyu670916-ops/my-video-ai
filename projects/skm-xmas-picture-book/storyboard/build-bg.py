#!/usr/bin/env python3
"""把實拍素材剪成 30 秒、1080×1920、30fps 的背景影片 inputs/bg.mp4（無聲），段落之間加轉場。
HDR（HLG）素材先轉 SDR。用法：python3 storyboard/build-bg.py（在專案資料夾執行）"""
import subprocess, tempfile, glob, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
F = "inputs/footage/"
FIT = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
SDR = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", "-r", "30"]
tmp = tempfile.mkdtemp()
n = [0]

def run(args): subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)
def out(): n[0] += 1; return f"{tmp}/{n[0]:03d}.mp4"
def hdr(f): return b"b67" in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", f], capture_output=True).stdout

def clip(name, ss, d, slow=1.0):
    f = glob.glob(F + name + "*")[0]; o = out()
    rate = "framerate=30" if slow > 1.8 else "fps=30"   # 放很慢時用補格，動作比較順
    run(["-ss", str(ss), "-i", f, "-an", "-vf", f"{SDR if hdr(f) else ''}setpts={slow}*PTS,{rate},{FIT},format=yuv420p", "-t", str(d), *ENC, o]); return o

def img(f, d, z0, z1, fy=0.5):
    fr = round(d * 30); o = out()
    run(["-loop", "1", "-i", f, "-vf", f"scale=2160:3840,zoompan=z='{z0}+({z1}-{z0})*on/{fr}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*{fy}':d={fr}:s=1080x1920:fps=30,setsar=1,format=yuv420p", "-frames:v", str(fr), *ENC, o]); return o

def rev(p):
    o = out(); run(["-i", p, "-vf", "reverse", *ENC, o]); return o

def group(parts):
    if len(parts) == 1: return parts[0]
    o = out(); lst = f"{tmp}/l{n[0]}.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["-f", "concat", "-safe", "0", "-i", lst, *ENC, o]); return o

# 段落：（片段, 進入下一段的轉場, 轉場秒數, 換段時間點）
G = [
  (group([clip("f4f375cc", 1.9, 3.2)]),                                   "smoothleft", 0.4, 3.0),   # S1 媽媽直接對荳荳說悄悄話
  (group([clip("ce64af16", 0.2, 1.2), clip("8f924b95", 0.2, 0.55), clip("2fefdfe0", 0.5, 0.55),
          clip("97fe3f3b", 0.8, 0.55), clip("0124f023", 0.8, 0.55), clip("bf937505", 2.0, 0.8),
          img("inputs/kids-card.png", 1.45, 1.0, 1.0)]),                    "circleopen", 0.5, 8.2), # S2 門口＋快剪＋牽手 → S3 兒童卡
  (group([(b := clip("20ef5b90", 0, 2.85, 2.63)), rev(b)]),              "smoothup", 0.4, 13.0),  # S4 荳荳雙手捧繪本（慢動作，播完倒回來）
  (group([clip("fc952852", 0, 5.4, 1.65)]),                               "fadewhite", 0.4, 18.0), # S5 翻繪本
  (group([clip("e12c451a", 0, 1.55), clip("371449b6", 0.5, 1.85)]),        "radial", 0.5, 21.0),    # S6 星星
  (group([clip("0c5e8e61", 0, 3.35, 1.4)]),                               "smoothleft", 0.3, 24.0), # S7 荳荳比 YA（字在人後面）
  (group([clip("c187d506", 0, 3.3)]),                                     "smoothleft", 0.3, 27.0), # S8 耶誕樹全景
  (group([img("inputs/book-cover.jpg", 3.15, 1.0, 1.15, 0.7)]),          None, 0, 30.0),          # S9 結尾：拿繪本在耶誕樹前
]
inputs, chain, prev = [], [], "0:v"
for i, (p, *_ ) in enumerate(G): inputs += ["-i", p]
for i in range(len(G) - 1):
    _, tr, d, T = G[i]
    lab = f"v{i}"
    chain.append(f"[{prev}][{i+1}:v]xfade=transition={tr}:duration={d}:offset={T - d/2:.3f}[{lab}]")
    prev = lab
run([*inputs, "-filter_complex", ";".join(chain), "-map", f"[{prev}]", "-t", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", "inputs/bg.mp4"])
subprocess.run(["rm", "-r", tmp])
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "inputs/bg.mp4"], capture_output=True, text=True).stdout)
